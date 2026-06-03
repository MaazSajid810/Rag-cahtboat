"""
ingestion.py — Document loading and chunking logic.
Supports: PDF, DOCX, XLSX/XLS, TXT files.
"""
import os
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, UnstructuredExcelLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def load_document(file_path: str) -> list:
    """Load a document from a file path and return list of Document objects."""
    filename_lower = file_path.lower()

    if filename_lower.endswith(".pdf"):
        loader = PyPDFLoader(file_path)
    elif filename_lower.endswith(".docx"):
        loader = Docx2txtLoader(file_path)
    elif filename_lower.endswith((".xlsx", ".xls")):
        loader = UnstructuredExcelLoader(file_path)
    else:
        loader = TextLoader(file_path, encoding="utf-8")

    return loader.load()


def chunk_documents(docs: list, chunk_size: int = 1000, chunk_overlap: int = 200) -> list:
    """Split documents into smaller chunks for embedding."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    return splitter.split_documents(docs)


def process_file(file_path: str, source_name: str) -> list:
    """
    Load a file, chunk it, and tag each chunk with source metadata.
    Returns list of chunked Document objects.
    """
    docs = load_document(file_path)

    # Tag each document with the original filename as source
    for doc in docs:
        doc.metadata["source"] = source_name

    return chunk_documents(docs)
