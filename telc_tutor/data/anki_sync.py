"""Sync Anki deck via AnkiConnect: fetch cards, compute mastery, flag weak words in vector store."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import requests

from telc_tutor.config import ANKICONNECT_URL, ANKI_DECK_PREFIX
from telc_tutor.store.vector_store import VectorStore


def anki_request(method: str, **params) -> dict:
    resp = requests.post(
        ANKICONNECT_URL,
        json={"action": method, "version": 6, "params": params},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    if len(data) != 2:
        raise RuntimeError(f"Unexpected AnkiConnect response: {data}")
    err = data.get("error")
    if err:
        raise RuntimeError(f"AnkiConnect error: {err}")
    return data.get("result")


def get_deck_names() -> list[str]:
    return anki_request("deckNames")


def find_cards_in_decks(deck_names: list[str]) -> list[int]:
    """Card IDs that belong to any of the given decks."""
    all_ids = []
    for name in deck_names:
        ids = anki_request("findCards", query=f"deck:{name}")
        all_ids.extend(ids)
    return list(set(all_ids))


def simple_sync() -> list[tuple[str, float]]:
    """
    Fetch German decks from Anki, get card intervals, return list of (front_text, mastery_score).
    mastery_score: 0 = weak (low interval), 1 = strong (high interval).
    """
    decks = get_deck_names()
    german_decks = [d for d in decks if ANKI_DECK_PREFIX.lower() in d.lower()]
    if not german_decks:
        return []
    card_ids = find_cards_in_decks(german_decks)
    if not card_ids:
        return []
    # cardsInfo returns cardId, question, answer, interval, easeFactor, note, etc.
    cards_info = anki_request("cardsInfo", cards=card_ids)
    front_to_best_interval = {}
    for card in cards_info:
        front = card.get("question", "") or card.get("fields", {}).get("Front", {}).get("value", "")
        if isinstance(front, dict):
            front = front.get("value", "")
        # Strip HTML for matching
        front = re.sub(r"<[^>]+>", "", str(front)).strip()[:200]
        interval = card.get("interval", 0) or 0
        if front and (front not in front_to_best_interval or front_to_best_interval[front] < interval):
            front_to_best_interval[front] = interval
    # Normalize to 0..1 (interval in days: 0-21 -> 0..1) as Personalized Mastery Score (PMS)
    out = []
    for front, interval in front_to_best_interval.items():
        score = min(1.0, interval / 21.0) if isinstance(interval, (int, float)) else 0.0
        out.append((front, score))
    return out


def get_front_mastery_scores() -> dict[str, float]:
    """
    Returns dict front_text -> mastery score (0..1). High = mastered.
    Empty dict if Anki not available. Used by RAG to down-rank or filter mastered words.
    """
    try:
        pairs = simple_sync()
        return dict(pairs)
    except Exception:
        return {}


def run_sync_and_reindex() -> None:
    """Compute mastery from Anki, then set weak=1 in vector store for chunks whose front matches low-mastery cards."""
    try:
        front_scores = simple_sync()
    except Exception as e:
        print(f"Anki sync failed (is Anki running with AnkiConnect?): {e}")
        return
    if not front_scores:
        print("No Anki cards found for German decks.")
        return
    weak_fronts = {f for f, s in front_scores if s < 0.5}
    print(f"Anki: {len(front_scores)} cards, {len(weak_fronts)} weak (score < 0.5)")
    store = VectorStore()
    # Get all chunk metadatas to find which have front in weak_fronts
    all_data = store.collection.get(include=["metadatas"])
    ids_list = all_data["ids"]
    metas_list = all_data.get("metadatas") or [{}] * len(ids_list)
    ids_to_weak = []
    for id_, meta in zip(ids_list, metas_list):
        front = (meta or {}).get("front", "")
        if not front:
            continue
        front_plain = re.sub(r"<[^>]+>", "", front).strip()
        if any(w in front_plain or w in front for w in weak_fronts):
            ids_to_weak.append(id_)
    if ids_to_weak:
        store.collection.update(ids=ids_to_weak, metadatas=[{"weak": 1} for _ in ids_to_weak])
        print(f"Marked {len(ids_to_weak)} chunks as weak for RAG priority.")
    rest = [i for i in ids_list if i not in ids_to_weak]
    if rest:
        store.collection.update(ids=rest, metadatas=[{"weak": 0} for _ in rest])


def create_cards(deck: str, cards: list[dict]) -> list[int]:
    """
    Create Anki cards. Each card: {"front": "German", "back": "English"}.
    Returns list of note IDs. Uses default model "Basic" if available.
    """
    if not cards:
        return []
    model = "Basic"
    note_ids = []
    for c in cards:
        front = (c.get("front") or "").strip()
        back = (c.get("back") or "").strip()
        if not front:
            continue
        note = anki_request(
            "addNote",
            note={
                "deckName": deck,
                "modelName": model,
                "fields": {"Front": front, "Back": back},
            },
        )
        if note:
            note_ids.append(note)
    return note_ids


if __name__ == "__main__":
    run_sync_and_reindex()
