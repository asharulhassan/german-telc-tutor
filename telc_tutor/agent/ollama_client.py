"""Minimal Ollama client for local chat completions."""

import json
from typing import List, Dict, Optional

import requests

from telc_tutor.config import OLLAMA_BASE_URL, OLLAMA_MODEL


def ollama_chat(
    system: str,
    messages: List[Dict[str, str]],
    model: Optional[str] = None,
    base_url: Optional[str] = None,
    temperature: float = 0.3,
) -> str:
    """
    Call Ollama `/api/chat`.

    messages: [{"role":"user"|"assistant", "content":"..."}]
    """
    base_url = (base_url or OLLAMA_BASE_URL).rstrip("/")
    model = model or OLLAMA_MODEL

    payload = {
        "model": model,
        "stream": False,
        "messages": [{"role": "system", "content": system}] + messages,
        "options": {"temperature": temperature},
    }
    r = requests.post(f"{base_url}/api/chat", json=payload, timeout=120)
    r.raise_for_status()
    data = r.json()
    msg = data.get("message") or {}
    return (msg.get("content") or "").strip()

