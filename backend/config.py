"""
config.py — Centralized configuration from environment variables.
All settings loaded from .env file in one place.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# ==================== PATHS ====================
BASE_DIR = Path(__file__).parent

# Database paths
DATABASE_PATH = os.getenv(
    "DATABASE_PATH",
    str(BASE_DIR.parent / "database" / "chat_history.db")
)
CHROMA_DB_PATH = os.getenv(
    "CHROMA_DB_PATH",
    str(BASE_DIR / "chroma_db")
)
UPLOAD_FOLDER = os.getenv(
    "UPLOAD_FOLDER",
    str(BASE_DIR / "uploaded_docs")
)

# Create directories if they don't exist
Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
Path(CHROMA_DB_PATH).mkdir(parents=True, exist_ok=True)
Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)


# ==================== API KEYS & SECRETS ====================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
if not OPENAI_API_KEY or OPENAI_API_KEY == "your_key_here":
    raise ValueError(
        "❌ OPENAI_API_KEY not set in .env file. "
        "Get one from https://platform.openai.com/api-keys"
    )

SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key-in-production")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

# ==================== LLM CONFIGURATION ====================
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "2000"))

# ==================== EMBEDDINGS CONFIGURATION ====================
EMBEDDINGS_MODEL = os.getenv("EMBEDDINGS_MODEL", "text-embedding-3-small")
EMBEDDINGS_DIM = int(os.getenv("EMBEDDINGS_DIM", "1536"))

# ==================== CHUNKING CONFIGURATION ====================
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))

# ==================== RETRIEVER CONFIGURATION ====================
RETRIEVER_TOP_K = int(os.getenv("RETRIEVER_TOP_K", "5"))
RELEVANCE_THRESHOLD = float(os.getenv("RELEVANCE_THRESHOLD", "0.3"))

# ==================== SERVER CONFIGURATION ====================
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# ==================== CORS CONFIGURATION ====================
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
CORS_ORIGINS = [origin.strip() for origin in CORS_ORIGINS]

# ==================== FILE UPLOAD LIMITS ====================
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", "50")) * 1024 * 1024  # MB to bytes
ALLOWED_EXTENSIONS = {"pdf", "txt", "docx", "doc", "xlsx", "xls"}

# ==================== LOGGING ====================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# ==================== SUMMARY ====================
CONFIG_SUMMARY = f"""
{'='*50}
📋 RAG Chatbot Configuration
{'='*50}
📁 Paths:
  - Database: {DATABASE_PATH}
  - ChromaDB: {CHROMA_DB_PATH}
  - Uploads: {UPLOAD_FOLDER}

🔑 LLM:
  - Model: {LLM_MODEL}
  - Temperature: {TEMPERATURE}
  - Max Tokens: {MAX_TOKENS}

🧠 Embeddings:
  - Model: {EMBEDDINGS_MODEL}
  - Dimension: {EMBEDDINGS_DIM}

📄 Chunking:
  - Chunk Size: {CHUNK_SIZE}
  - Overlap: {CHUNK_OVERLAP}

🔍 Retrieval:
  - Top K: {RETRIEVER_TOP_K}
  - Threshold: {RELEVANCE_THRESHOLD}

🌐 Server:
  - Host: {HOST}
  - Port: {PORT}
  - Debug: {DEBUG}

{'='*50}
"""

if __name__ == "__main__":
    print(CONFIG_SUMMARY)
