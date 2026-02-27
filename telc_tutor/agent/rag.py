"""RAG: retrieve curriculum chunks by level, weak-word priority, and Anki mastery (PMS)."""
import re
from typing import Optional

from telc_tutor.config import RAG_TOP_K
from telc_tutor.store.vector_store import VectorStore


def _normalize_front(front: str) -> str:
    return re.sub(r"<[^>]+>", "", (front or "")).strip()[:200]


def retrieve_context(
    query: str,
    cefr: str,
    theme_id: Optional[int] = None,
    prefer_weak: bool = True,
    top_k: Optional[int] = None,
    filter_mastered: bool = True,
) -> str:
    """
    Retrieve curriculum chunks. Uses Anki mastery (PMS): high-mastery chunks are excluded
    so the tutor does not drill known words. Weak/due words are prioritised.
    """
    top_k = top_k or RAG_TOP_K
    store = VectorStore()
    where = {"cefr": cefr}
    if theme_id is not None:
        where["theme_id"] = theme_id
    try:
        results = store.query(query, top_k=top_k * 3 if (prefer_weak or filter_mastered) else top_k, where=where)
    except Exception:
        results = store.query(query, top_k=top_k)
    if not results:
        return ""

    mastered_fronts = set()
    if filter_mastered:
        try:
            from telc_tutor.data.anki_sync import get_front_mastery_scores
            scores = get_front_mastery_scores()
            mastered_fronts = {f for f, s in scores.items() if s >= 0.85}
        except Exception:
            pass

    filtered = []
    for r in results:
        front = (r.get("metadata") or {}).get("front", "")
        front_plain = _normalize_front(front)
        if mastered_fronts and front_plain and (front_plain in mastered_fronts or any(m in front_plain for m in mastered_fronts)):
            continue
        filtered.append(r)
    results = filtered if filtered else results

    if prefer_weak:
        weak_first = sorted(results, key=lambda r: (1 - (r["metadata"].get("weak") or 0), r["distance"]))
        results = weak_first[:top_k]
    else:
        results = results[:top_k]
    return "\n\n---\n\n".join(r["document"] for r in results)
