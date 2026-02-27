"""Gemini API client for hybrid mode: same (system, messages) interface as Ollama."""

from typing import List, Dict, Optional

import requests

from telc_tutor.config import GEMINI_API_KEY, GEMINI_MODEL


def gemini_chat(
    system: str,
    messages: List[Dict[str, str]],
    model: Optional[str] = None,
    temperature: float = 0.3,
) -> str:
    """
    Call Gemini generateContent (REST). Same interface as ollama_chat.
    messages: [{"role": "user"|"assistant", "content": "..."}]
    """
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not set")
    model = model or GEMINI_MODEL
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"

    # Map our roles to Gemini: user -> user, assistant -> model
    contents = []
    for m in messages:
        role = (m.get("role") or "user").lower()
        content = (m.get("content") or "").strip()
        if not content:
            continue
        gemini_role = "user" if role == "user" else "model"
        contents.append({"role": gemini_role, "parts": [{"text": content}]})

    if not contents or contents[-1].get("role") != "user":
        return ""

    payload = {
        "system_instruction": {"parts": [{"text": system}]},
        "contents": contents,
        "generation_config": {
            "temperature": temperature,
            "max_output_tokens": 4096,
        },
    }

    r = requests.post(url, json=payload, timeout=60)
    r.raise_for_status()
    data = r.json()
    candidates = data.get("candidates") or []
    if not candidates:
        return ""
    parts_out = candidates[0].get("content", {}).get("parts") or []
    if not parts_out:
        return ""
    return (parts_out[0].get("text") or "").strip()
