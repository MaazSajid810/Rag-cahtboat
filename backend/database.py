"""SQLite persistence for chat history, document metadata, and user accounts."""
import sqlite3
import hashlib
from datetime import datetime
from typing import List, Dict, Optional

DB_PATH = "rag_chatbot.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize SQLite database with all required tables"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Users table (Admin + User roles)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    """)

    # Documents table (tracks uploaded files)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT UNIQUE NOT NULL,
            upload_date TEXT NOT NULL,
            chunk_count INTEGER DEFAULT 0,
            uploaded_by TEXT DEFAULT 'admin'
        )
    """)
    
    # Chat history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            sources TEXT,
            conversation_id TEXT DEFAULT 'default',
            username TEXT DEFAULT 'user',
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Seed default Admin and User accounts
    admin_hash = hash_password("admin123")
    user_hash = hash_password("user123")
    cursor.execute("INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
              ("admin", admin_hash, "admin"))
    cursor.execute("INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
              ("user", user_hash, "user"))
    
    conn.commit()
    conn.close()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_user(username: str, password: str) -> Optional[Dict]:
    """Verify user credentials and return user dict if valid."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ? AND password_hash = ?",
              (username, hash_password(password)))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_user_by_username(username: str) -> Optional[Dict]:
    """Get user by username (for password reset verification)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def update_password(username: str, new_password: str) -> bool:
    """Update user password. Returns True if successful."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        new_hash = hash_password(new_password)
        cursor.execute("UPDATE users SET password_hash = ? WHERE username = ?", 
                      (new_hash, username))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        if success:
            print(f"✅ Password updated for user: {username}")
        return success
    except Exception as e:
        print(f"❌ Error updating password: {str(e)}")
        return False

def add_document(filename: str, chunk_count: int, uploaded_by: str = "admin") -> None:
    """Add document record to database."""
    conn = get_connection()
    cursor = conn.cursor()
    # Remove existing record for the same filename before re-inserting
    cursor.execute("DELETE FROM documents WHERE filename = ?", (filename,))
    cursor.execute("INSERT INTO documents (filename, upload_date, chunk_count, uploaded_by) VALUES (?, ?, ?, ?)",
              (filename, datetime.now().isoformat(), chunk_count, uploaded_by))
    conn.commit()
    conn.close()

def get_all_documents() -> List[Dict]:
    """Get all documents from database."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, filename, upload_date, chunk_count, COALESCE(uploaded_by, 'admin') as uploaded_by FROM documents ORDER BY upload_date DESC")
        rows = cursor.fetchall()
        conn.close()
        
        # Convert sqlite3.Row to dict
        documents = []
        for row in rows:
            documents.append({
                'id': row['id'],
                'filename': row['filename'],
                'upload_date': row['upload_date'],
                'chunk_count': row['chunk_count'],
                'uploaded_by': row['uploaded_by']
            })
        return documents
    except Exception as e:
        print(f"❌ Error getting documents: {str(e)}")
        return []

def get_document_by_id(doc_id: int) -> Optional[Dict]:
    """Get document by ID to retrieve filename"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT filename FROM documents WHERE id = ?", (doc_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def delete_document_record(filename: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM documents WHERE filename = ?", (filename,))
    conn.commit()
    conn.close()

def save_message(role: str, content: str, sources: str = "", conversation_id: str = "default", username: str = "user"):
    """Save chat conversation to database"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO chat_history (role, content, sources, conversation_id, username, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (role, content, sources, conversation_id, username, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Error saving chat history: {str(e)}")
        return False

def get_chat_history(limit: int = 100) -> List[Dict]:
    """Retrieve chat history"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, role, content, timestamp, sources, conversation_id, username 
            FROM chat_history 
            ORDER BY timestamp ASC 
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    except Exception as e:
        print(f"❌ Error retrieving chat history: {str(e)}")
        return []

def clear_chat_history(conversation_id: str = None): # type: ignore
    """Clear chat history — optionally for a specific conversation"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        if conversation_id:
            # Delete only this conversation
            cursor.execute("DELETE FROM chat_history WHERE conversation_id = ?", (conversation_id,))
        else:
            # Delete all chat history
            cursor.execute("DELETE FROM chat_history")
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Error clearing chat history: {str(e)}")
        return False


def get_chat_message_count() -> int:
    """Get total count of chat messages"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM chat_history")
        result = cursor.fetchone()
        conn.close()
        return int(result['count']) if result and result['count'] else 0
    except Exception as e:
        print(f"❌ Error counting messages: {str(e)}")
        return 0
