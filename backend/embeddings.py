"""
embeddings.py — Embedding generation and ChromaDB vector store management.
"""
import os
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

CHROMA_DIR = "chroma_db"

_embeddings = None
_vectorstore = None


def get_embeddings(api_key: str) -> OpenAIEmbeddings:
    global _embeddings
    if _embeddings is None:
        _embeddings = OpenAIEmbeddings(api_key=api_key)  # type: ignore
    return _embeddings


def get_vectorstore(api_key: str) -> Chroma:
    global _vectorstore
    if _vectorstore is None:
        _vectorstore = Chroma(
            persist_directory=CHROMA_DIR,
            embedding_function=get_embeddings(api_key)
        )
    return _vectorstore


def add_documents(chunks: list, api_key: str):
    """Add chunked documents to the vector store."""
    vs = get_vectorstore(api_key)
    vs.add_documents(chunks)


def delete_documents_by_source(source_name: str, api_key: str):
    """Delete all chunks from the vector store that match a given source filename."""
    vs = get_vectorstore(api_key)
    # Get all docs matching this source
    results = vs.get(where={"source": source_name})
    ids = results.get("ids", [])
    if ids:
        vs.delete(ids=ids)
    return len(ids)


def get_all_sources(api_key: str) -> list:
    """Get list of unique source filenames stored in the vector store."""
    vs = get_vectorstore(api_key)
    results = vs.get()
    metadatas = results.get("metadatas", [])
    sources = list({m.get("source", "Unknown") for m in metadatas if m})
    return sorted(sources)
