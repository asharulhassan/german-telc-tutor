"""Text-to-speech: OpenAI TTS (reliable) or placeholder. Inworld can be added via env."""
import os
from typing import Optional


def speak(text: str, language: str = "de") -> Optional[bytes]:
    """
    Convert text to speech audio (e.g. MP3 or WAV bytes). Returns None if no TTS configured.
    """
    if not text or not text.strip():
        return None
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if api_key:
        return _tts_openai(text, api_key, language)
    return None


def _tts_openai(text: str, api_key: str, language: str) -> bytes:
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    # OpenAI TTS: alloy, echo, fable, onyx, nova, shimmer. For German, any is fine.
    r = client.audio.speech.create(model="tts-1", voice="alloy", input=text[:4096])
    return r.content
