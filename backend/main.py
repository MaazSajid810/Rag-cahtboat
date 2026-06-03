"""
main.py — FastAPI entry point for the RAG Chatbot.
Integrates: Auth, Document Management, Upload, Chat with source citations.

FIXES APPLIED:
1. Removed duplicate route definitions (/upload, /chat, /history defined twice)
2. Removed duplicate `if __name__ == "__main__"` blocks
3. Fixed ChatRequest model conflict (had two different ChatRequest models)
4. Fixed chat history endpoint to return proper conversation format for History page
5. Added missing /api/chat-history/{conversation_id} detail endpoint
6. Added proper conversation grouping so History page can show full messages
7. Fixed save_message calls to include conversation_id
"""

import os
import json
import uuid
import logging
from typing import List, Optional
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# === Load API Key ===
api_key = os.getenv("OPENAI_API_KEY", "").strip()
if not api_key:
    raise ValueError("❌ OPENAI_API_KEY not found. Add it to your .env file.")
OPENAI_API_KEY: str = api_key

# === Import local modules ===
from database import (
    init_db, verify_user, add_document, get_all_documents, #type: ignore
    delete_document_record, get_document_by_id, save_message, # type: ignore
    get_chat_history, get_chat_message_count, clear_chat_history, # type: ignore
    get_user_by_username, update_password # type: ignore
)
from ingestion import process_file
from embeddings import add_documents, delete_documents_by_source, get_all_sources
from retriever import get_retriever
from llm import build_rag_chain, extract_sources
from auth import create_access_token, verify_token, verify_admin_password, extract_token_from_header

# === Initialize DB on startup ===
init_db()

app = FastAPI(title="RAG Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===================== PYDANTIC MODELS =====================
# Define all models once at the top — no duplicates

class LoginRequest(BaseModel):
    username: str
    password: str


class ChangePasswordRequest(BaseModel):
    """Request to change password (requires old password)."""
    old_password: str
    new_password: str


class ForgotPasswordRequest(BaseModel):
    """Request to reset forgotten password."""
    username: str
    new_password: str
    admin_token: str  # Admin token for verification


class ChatRequest(BaseModel):
    """Single unified ChatRequest model."""
    message: str
    conversation_id: Optional[str] = None      # Track which conversation this belongs to
    selected_documents: Optional[List[str]] = None  # Filter by specific filenames
    use_documents: bool = True
    top_k: int = 5


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


# ===================== AUTH HELPERS =====================

def get_current_user(authorization: Optional[str] = Header(None)):
    """Extract and verify JWT token from Authorization header."""
    token = extract_token_from_header(authorization)
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated. Please log in.")

    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")

    return {
        "username": payload.get("sub"),
        "user_type": payload.get("type")
    }


def require_admin(user: dict = Depends(get_current_user)):
    """Dependency to require admin role."""
    if user["user_type"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required.")
    return user


# ===================== AUTH ROUTES =====================

@app.post("/api/login")
async def login(req: LoginRequest):
    """Login endpoint — returns JWT token."""
    user = verify_user(req.username, req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password.")

    user_type = "admin" if user["role"] == "admin" else "user"
    token = create_access_token(username=user["username"], user_type=user_type)

    return {
        "token": token,
        "username": user["username"],
        "user_type": user_type
    }


@app.post("/api/change-password")
async def change_password(req: ChangePasswordRequest, user: dict = Depends(get_current_user)):
    """Change password endpoint — requires old password."""
    username = user["username"]
    
    # Verify old password
    verify = verify_user(username, req.old_password)
    if not verify:
        raise HTTPException(status_code=401, detail="Old password is incorrect.")
    
    # Update to new password
    if update_password(username, req.new_password):
        return {
            "status": "success",
            "message": f"✅ Password updated successfully for {username}"
        }
    else:
        raise HTTPException(status_code=500, detail="Failed to update password.")


@app.post("/api/forgot-password")
async def forgot_password(req: ForgotPasswordRequest):
    """Forgot password endpoint — user provides new password with admin approval."""
    # Verify admin token
    admin_payload = verify_token(req.admin_token)
    if not admin_payload or admin_payload.get("type") != "admin":
        raise HTTPException(status_code=403, detail="Admin token required to reset password.")
    
    # Check if user exists
    user = get_user_by_username(req.username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    
    # Update password
    if update_password(req.username, req.new_password):
        return {
            "status": "success",
            "message": f"✅ Password reset successfully for {req.username}"
        }
    else:
        raise HTTPException(status_code=500, detail="Failed to reset password.")


# ===================== HEALTH =====================

@app.get("/api/health")
async def health():
    """Health check — also returns document and message counts for admin dashboard."""
    try:
        return {
            "status": "ok",
            "message": "✅ Backend is running",
            "documents_indexed": len(get_all_documents()),
            "chat_messages_stored": get_chat_message_count()
        }
    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        return {
            "status": "error",
            "message": f"❌ Error: {str(e)}",
            "documents_indexed": 0,
            "chat_messages_stored": 0
        }


# ===================== DOCUMENTS =====================

@app.get("/api/documents")
async def list_documents(user: dict = Depends(get_current_user)):
    """Return all uploaded documents from DB."""
    try:
        docs = get_all_documents()
        return {
            "documents": docs,
            "count": len(docs)
        }
    except Exception as e:
        logger.error(f"Error fetching documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch documents: {str(e)}")


@app.delete("/api/documents/{filename}")
async def delete_document(filename: str, user: dict = Depends(require_admin)):
    """Delete a document from ChromaDB and SQLite (Admin only)."""
    try:
        deleted_count = delete_documents_by_source(filename, OPENAI_API_KEY)
        delete_document_record(filename)
        logger.info(f"Deleted '{filename}' ({deleted_count} chunks removed).")
        return {
            "message": f"✅ '{filename}' deleted successfully ({deleted_count} chunks removed)."
        }
    except Exception as e:
        logger.error(f"Delete error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete: {str(e)}")


# ===================== UPLOAD =====================

@app.post("/api/upload")
async def upload_file(
    file: UploadFile = File(...),
    user: dict = Depends(require_admin)
):
    """
    Upload and process a single document (Admin only).
    Saves chunks to ChromaDB and records metadata in SQLite.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided.")

    safe_filename = os.path.basename(file.filename)
    temp_path = f"temp_{safe_filename}"

    try:
        content = await file.read()

        # Check file size — 50MB limit
        if len(content) > 50 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File too large. Max size is 50MB.")

        with open(temp_path, "wb") as f:
            f.write(content)

        logger.info(f"Processing: {safe_filename}")
        chunks = process_file(temp_path, safe_filename)
        add_documents(chunks, OPENAI_API_KEY)

        # Save record with uploader's username
        add_document(safe_filename, len(chunks), user["username"])

        logger.info(f"✅ '{safe_filename}' — {len(chunks)} chunks added.")
        return {
            "message": f"✅ '{safe_filename}' uploaded successfully ({len(chunks)} chunks)!",
            "filename": safe_filename,
            "chunk_count": len(chunks)
        }

    except HTTPException:
        raise  # Re-raise HTTP exceptions as-is

    except Exception as e:
        logger.error(f"Upload error for {safe_filename}: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

    finally:
        # Always clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)


# ===================== CHAT =====================

@app.post("/api/chat")
async def chat(request: ChatRequest, user: dict = Depends(get_current_user)):
    """
    Main chat endpoint with RAG.
    Retrieves relevant document chunks and generates an answer.
    Saves messages to SQLite with conversation_id for history tracking.
    """
    try:
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty.")

        # Generate a conversation ID if not provided
        conversation_id = request.conversation_id or str(uuid.uuid4())

        # Get retriever — optionally filtered to selected documents
        retriever = get_retriever(
            OPENAI_API_KEY,
            selected_sources=request.selected_documents # type: ignore
        )

        # Build and run the RAG chain
        chain = build_rag_chain(retriever, OPENAI_API_KEY)
        response = chain.invoke({"input": request.message})

        answer = response.get("answer", "No answer generated.")
        source_docs = response.get("context", [])
        sources = extract_sources(source_docs)

        # Save both messages to DB with conversation_id and username
        save_message(
            role="user",
            content=request.message,
            sources=None,
            conversation_id=conversation_id,
            username=user["username"]
        )
        save_message(
            role="assistant",
            content=answer,
            sources=json.dumps(sources),
            conversation_id=conversation_id,
            username=user["username"]
        )

        return {
            "message": {
                "role": "assistant",
                "content": answer
            },
            "sources": sources,
            "conversation_id": conversation_id
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ===================== SEARCH =====================

@app.post("/api/search")
async def search(request: SearchRequest, user: dict = Depends(get_current_user)):
    """Search documents by query and return relevant chunks."""
    try:
        retriever = get_retriever(OPENAI_API_KEY)
        results = retriever.get_relevant_documents(request.query)[:request.top_k] # type: ignore

        return {
            "results": [
                {
                    "content": doc.page_content,
                    "source": doc.metadata.get("source", "Unknown"),
                    "page": doc.metadata.get("page", "?")
                }
                for doc in results
            ],
            "query": request.query,
            "count": len(results)
        }

    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ===================== CHAT HISTORY =====================

@app.get("/api/chat-history")
async def chat_history_list(user: dict = Depends(get_current_user)):
    """
    Return all conversations grouped by conversation_id.
    This fixes the History page — each conversation is a clickable item
    that shows the full message thread on the right panel.
    """
    messages = get_chat_history(limit=500)

    if not messages:
        return {"conversations": []}

    # Group messages by conversation_id
    conversations = {}
    for msg in messages:
        cid = msg.get("conversation_id", "default")
        if cid not in conversations:
            conversations[cid] = {
                "conversation_id": cid,
                "messages": [],
                "created_at": msg.get("timestamp"),
                "username": msg.get("username", "user")
            }
        conversations[cid]["messages"].append(msg)

    # Build list sorted by newest first
    conversation_list = []
    for cid, conv in conversations.items():
        msgs = conv["messages"]

        # Get the first user message as the conversation title
        first_user_msg = next(
            (m["content"] for m in msgs if m["role"] == "user"), 
            "Conversation"
        )
        title = first_user_msg[:60] + "..." if len(first_user_msg) > 60 else first_user_msg

        conversation_list.append({
            "conversation_id": cid,
            "title": title,
            "message_count": len(msgs),
            "created_at": conv["created_at"],
            "username": conv["username"],
            "messages": msgs   # Full messages included for detail view
        })

    # Sort by newest first
    conversation_list.sort(key=lambda x: x["created_at"] or "", reverse=True)

    return {"conversations": conversation_list}


@app.get("/api/chat-history/{conversation_id}")
async def chat_history_detail(
    conversation_id: str,
    user: dict = Depends(get_current_user)
):
    """
    Return full messages for a specific conversation.
    Called when admin clicks a conversation in the History page sidebar.
    This is what was MISSING — causing the right panel to stay blank.
    """
    messages = get_chat_history(limit=500)

    # Filter to just this conversation
    conv_messages = [
        m for m in messages
        if m.get("conversation_id") == conversation_id
    ]

    if not conv_messages:
        raise HTTPException(status_code=404, detail="Conversation not found.")

    first_user_msg = next(
        (m["content"] for m in conv_messages if m["role"] == "user"),
        "Conversation"
    )
    title = first_user_msg[:60] + "..." if len(first_user_msg) > 60 else first_user_msg

    return {
        "conversation_id": conversation_id,
        "title": title,
        "message_count": len(conv_messages),
        "created_at": conv_messages[0].get("timestamp"),
        "messages": conv_messages
    }


@app.delete("/api/chat-history/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    user: dict = Depends(require_admin)
):
    """Delete a specific conversation (Admin only)."""
    clear_chat_history(conversation_id=conversation_id)
    return {"message": f"✅ Conversation '{conversation_id}' deleted."}


@app.delete("/api/chat-history")
async def clear_all_history(user: dict = Depends(require_admin)):
    """Clear ALL chat history (Admin only)."""
    clear_chat_history()
    return {"message": "✅ All chat history cleared."}


# ===================== RUN =====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
