"""
retriever.py — Similarity search logic with optional document filtering.
"""
from embeddings import get_vectorstore


def get_retriever(api_key: str, selected_sources: list = None, k: int = 6):
    """
    Build a retriever. If selected_sources is provided, only search those documents.
    """
    vs = get_vectorstore(api_key)

    search_kwargs = {"k": k}

    if selected_sources and len(selected_sources) > 0:
        if len(selected_sources) == 1:
            search_kwargs["filter"] = {"source": selected_sources[0]}
        else:
            # Chroma supports $in for multiple values
            search_kwargs["filter"] = {"source": {"$in": selected_sources}}

    return vs.as_retriever(search_kwargs=search_kwargs)
