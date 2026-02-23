"""RAG: retrieve curriculum chunks by level and optionally boost weak-word chunks."""
from typing import Optional
from telc_tutor.config import RAG_TOP_K
from telc_tutor.store.vector_store import VectorStore


def retrieve_context(
    query: str,
    cefr: str,
    theme_id: Optional[int] = None,
    prefer_weak: bool = True,
    top_k: Optional[int] = None,
) -> str:
    """
    Retrieve curriculum chunks. Optionally filter by cefr/theme; if prefer_weak, fetch extra and sort weak first.
    Returns concatenated document text for the LLM.
    """
    top_k = top_k or RAG_TOP_K
    store = VectorStore()
    # Chroma where: cefr and optionally theme_id
    where = {"cefr": cefr}
    if theme_id is not None:
        where["theme_id"] = theme_id
    try:
        results = store.query(query, top_k=top_k * 2 if prefer_weak else top_k, where=where)
    except Exception:
        results = store.query(query, top_k=top_k)
    if not results:
        return ""
    if prefer_weak:
        weak_first = sorted(results, key=lambda r: (1 - (r["metadata"].get("weak") or 0), r["distance"]))
        results = weak_first[:top_k]
    else:
        results = results[:top_k]
    return "\n\n---\n\n".join(r["document"] for r in results)
