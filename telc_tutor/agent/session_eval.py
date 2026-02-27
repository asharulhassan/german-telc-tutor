"""Session summary evaluator: extract terms the learner struggled with for Anki."""

import json
import re
from typing import List, Dict, Any

from telc_tutor.agent.ollama_client import ollama_chat


SESSION_EVAL_SYSTEM = """Du bist ein TELC-Sprachlehrer. Analysiere die Konversation zwischen Lernendem und Tutor.
Deine Aufgabe: Identifiziere bis zu 3 deutsche Wörter oder kurze Phrasen, bei denen der Lernende unsicher war, Fehler gemacht hat oder die korrigiert wurden.
Antworte NUR mit einem JSON-Array. Jedes Element: {"front": "<deutsches Wort/Phrase>", "back": "<kurze Bedeutung oder Beispiel auf Deutsch/Englisch>"}.
Keine Erklärungen außerhalb des JSON. Beispiel: [{"front": "sich freuen", "back": "to be glad; Ich freue mich auf das Wochenende."}]"""


def extract_struggle_terms(history: List[Dict[str, str]], last_n_turns: int = 10) -> List[Dict[str, str]]:
    """
    Use LLM to extract up to 3 terms the learner struggled with.
    history: list of {"role": "user"|"assistant", "content": "..."}
    Returns list of {"front": str, "back": str}.
    """
    if not history:
        return []
    turns = history[-(last_n_turns * 2) :]  # pairs of user/assistant
    conv = "\n".join(f"{t['role']}: {t.get('content', '')}" for t in turns)
    user_msg = f"Konversation:\n{conv}\n\nGib das JSON-Array mit bis zu 3 Vokabeln."
    try:
        out = ollama_chat(SESSION_EVAL_SYSTEM, [{"role": "user", "content": user_msg}], temperature=0.2)
    except Exception:
        return []
    # Parse JSON array from output (allow surrounding text)
    out = out.strip()
    start = out.find("[")
    end = out.rfind("]") + 1
    if start == -1 or end <= start:
        return []
    try:
        arr = json.loads(out[start:end])
    except json.JSONDecodeError:
        return []
    result = []
    for item in arr if isinstance(arr, list) else []:
        if isinstance(item, dict) and item.get("front"):
            front = str(item["front"]).strip()[:200]
            back = str(item.get("back", "")).strip()[:500]
            if front:
                result.append({"front": front, "back": back or front})
        if len(result) >= 3:
            break
    return result
