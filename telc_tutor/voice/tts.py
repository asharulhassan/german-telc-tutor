"""Text-to-speech: Edge TTS (free) first, then OpenAI if env set."""
import os
from typing import Optional

# German voice: de-DE-ConradNeural (male), de-DE-KatjaNeural (female)
EDGE_VOICE_DE = "de-DE-ConradNeural"


def speak(text: str, language: str = "de") -> Optional[bytes]:
    """
    Convert text to speech. Order: Edge TTS (free) -> OpenAI if USE_EDGE_TTS=0 or edge fails.
    """
    if not text or not text.strip():
        return None
    use_edge = os.getenv("USE_EDGE_TTS", "true").lower() in ("1", "true", "yes", "y")
    if use_edge:
        out = _tts_edge(text)
        if out:
            return out
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if api_key:
        return _tts_openai(text, api_key, language)
    return None


def _tts_edge(text: str) -> Optional[bytes]:
    """Free TTS via Microsoft Edge. Returns MP3 bytes."""
    try:
        import edge_tts
        communicate = edge_tts.Communicate(text[:4096], EDGE_VOICE_DE)
        chunks = []
        for chunk in communicate.stream_sync():
            if chunk.get("type") == "audio" and chunk.get("data"):
                chunks.append(chunk["data"])
        return b"".join(chunks) if chunks else None
    except Exception:
        return None


def _tts_openai(text: str, api_key: str, language: str) -> bytes:
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    r = client.audio.speech.create(model="tts-1", voice="alloy", input=text[:4096])
    return r.content
