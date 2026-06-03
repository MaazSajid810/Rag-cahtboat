"""
llm.py — LLM API calls with RAG prompt construction and source citation.
"""
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain


SYSTEM_PROMPT = """You are a helpful, expert assistant. Answer the question using ONLY the provided context.
If the context does not contain enough information, say: "I don't have enough information in the uploaded documents to answer this."

IMPORTANT CITATION INSTRUCTIONS:
- CITE PAGE NUMBERS INLINE when you reference information from the documents
- Format citations like this: [page X] or [p. X] or [pp. X-Y]
- Include the page number RIGHT AFTER the relevant sentence or fact
- Example: "HTML is used for web pages [page 231]. It works with CSS and JavaScript [page 231]."
- Always mention which document source the information comes from in parentheses
- Be concise, clear, and accurate.

Context:
{context}"""


def get_llm(api_key: str, model: str = "gpt-4o-mini", temperature: float = 0.3) -> ChatOpenAI:
    return ChatOpenAI(model=model, temperature=temperature, api_key=api_key)  # type: ignore


def build_rag_chain(retriever, api_key: str):
    """Build a full RAG chain with the given retriever."""
    llm = get_llm(api_key)
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{input}")
    ])
    qa_chain = create_stuff_documents_chain(llm, prompt)
    return create_retrieval_chain(retriever, qa_chain)


def extract_sources(source_docs: list) -> list:
    """Extract unique source citations from returned documents."""
    seen = set()
    sources = []
    for doc in source_docs:
        meta = doc.metadata
        src = meta.get("source", "Unknown")
        page = meta.get("page", None)
        key = f"{src}:{page}"
        if key not in seen:
            seen.add(key)
            entry = {"document": src}
            if page is not None:
                entry["page"] = int(page) + 1  # Convert to 1-indexed
            sources.append(entry)
    return sources
