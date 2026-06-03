"""
models.py — Pydantic data models & request/response schemas.
Defines all data structures used in the RAG Chatbot API.
"""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


# ==================== AUTH MODELS ====================

class LoginRequest(BaseModel):
    """Login request with username and password."""
    username: str = Field(..., description="Username (admin or user_id)")
    password: str = Field(..., description="Password")


class LoginResponse(BaseModel):
    """Login response with JWT token."""
    token: str = Field(..., description="JWT access token")
    user_type: str = Field(..., description="admin or user")
    username: str = Field(..., description="Username")


class TokenPayload(BaseModel):
    """JWT token payload."""
    sub: str = Field(..., description="Subject (username)")
    type: str = Field(..., description="Token type (admin or user)")
    exp: datetime = Field(..., description="Expiration time")
    iat: datetime = Field(..., description="Issued at time")


# ==================== DOCUMENT MODELS ====================

class DocumentUploadRequest(BaseModel):
    """Request to upload a document."""
    filename: str = Field(..., description="Original filename")


class DocumentInfo(BaseModel):
    """Information about a stored document."""
    id: int = Field(..., description="Document ID in database")
    filename: str = Field(..., description="Original filename")
    upload_date: str = Field(..., description="Upload timestamp")
    chunk_count: int = Field(..., description="Number of chunks created")
    uploaded_by: str = Field(..., description="Username who uploaded")


class DocumentListResponse(BaseModel):
    """List of documents."""
    documents: List[DocumentInfo] = Field(..., description="List of documents")
    count: int = Field(..., description="Total document count")


# ==================== CHAT MODELS ====================

class MessageSource(BaseModel):
    """Source citation for a message."""
    document: str = Field(..., description="Document filename")
    page: Optional[int] = Field(None, description="Page number if available")
    chunk_id: Optional[str] = Field(None, description="ChromaDB chunk ID")
    relevance_score: Optional[float] = Field(None, description="Similarity score 0-1")


class ChatMessage(BaseModel):
    """Single chat message."""
    id: Optional[int] = Field(None, description="Message ID in database")
    role: str = Field(..., description="'user' or 'assistant'")
    content: str = Field(..., description="Message text")
    timestamp: Optional[str] = Field(None, description="When message was created")
    sources: Optional[List[MessageSource]] = Field(None, description="Source documents used")


class ChatRequest(BaseModel):
    """Request to chat."""
    message: str = Field(..., description="User message/question")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")
    use_documents: bool = Field(True, description="Whether to use uploaded documents")
    top_k: int = Field(5, description="Number of relevant chunks to retrieve")


class ChatResponse(BaseModel):
    """Response from chat endpoint."""
    message: ChatMessage = Field(..., description="The AI response")
    conversation_id: str = Field(..., description="Conversation ID")
    sources: List[MessageSource] = Field(..., description="Documents used for answer")


class ConversationHistory(BaseModel):
    """Full chat conversation history."""
    conversation_id: str = Field(..., description="Conversation ID")
    messages: List[ChatMessage] = Field(..., description="All messages in conversation")
    created_at: str = Field(..., description="When conversation started")
    message_count: int = Field(..., description="Total messages")


# ==================== SEARCH MODELS ====================

class SearchQuery(BaseModel):
    """Search query in documents."""
    query: str = Field(..., description="Search text")
    top_k: int = Field(5, description="Number of results to return")


class SearchResult(BaseModel):
    """Single search result."""
    document: str = Field(..., description="Source document")
    chunk_text: str = Field(..., description="Relevant text excerpt")
    relevance_score: float = Field(..., description="Similarity score 0-1")
    chunk_id: str = Field(..., description="ChromaDB chunk ID")


class SearchResponse(BaseModel):
    """Search results."""
    results: List[SearchResult] = Field(..., description="Search results")
    query: str = Field(..., description="Original query")
    count: int = Field(..., description="Number of results")


# ==================== HEALTH CHECK ====================

class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="'ok' or 'error'")
    version: str = Field(..., description="API version")
    documents_indexed: int = Field(..., description="Total documents in ChromaDB")
    chat_messages_stored: int = Field(..., description="Total messages in database")
