"""
reset_db.py — Clear all data & start fresh.
CAUTION: This will DELETE all chat history and reset the database!
Run: python reset_db.py
"""
import os
import shutil
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Get paths from config
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")
DATABASE_PATH = os.getenv("DATABASE_PATH", "../database/chat_history.db")
UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "./uploaded_docs")


def confirm_deletion():
    """Ask user to confirm before deleting everything"""
    print("\n" + "=" * 60)
    print("⚠️  WARNING: This will DELETE all data!")
    print("=" * 60)
    print(f"Files to be deleted:")
    print(f"  - ChromaDB vectors: {CHROMA_DB_PATH}")
    print(f"  - SQLite database: {DATABASE_PATH}")
    print(f"  - Uploaded files: {UPLOAD_FOLDER}")
    print("=" * 60)

    response = input("\nType 'yes' to confirm deletion: ").strip().lower()
    return response == "yes"


def reset_database():
    """Remove all database files and recreate directories"""
    if not confirm_deletion():
        print("❌ Cancelled.")
        return

    # Remove ChromaDB
    if Path(CHROMA_DB_PATH).exists():
        print(f"🗑️  Removing {CHROMA_DB_PATH}...")
        shutil.rmtree(CHROMA_DB_PATH)

    # Remove SQLite database
    if Path(DATABASE_PATH).exists():
        print(f"🗑️  Removing {DATABASE_PATH}...")
        Path(DATABASE_PATH).unlink()

    # Clear upload folder (keep directory)
    if Path(UPLOAD_FOLDER).exists():
        print(f"🗑️  Clearing {UPLOAD_FOLDER}...")
        shutil.rmtree(UPLOAD_FOLDER)

    # Recreate empty directories
    Path(CHROMA_DB_PATH).mkdir(parents=True, exist_ok=True)
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)

    print("\n✅ Database reset complete!")
    print("🔄 Directories recreated. Ready to start fresh.\n")


if __name__ == "__main__":
    reset_database()
