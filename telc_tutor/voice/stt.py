"""Speech-to-text: Whisper via Groq (fast, cheap) or OpenAI. Fallback: return empty if no key."""
import os
from pathlib import Path

# Optional: groq for Whisper
try:
    from groq import Groq
except ImportError:
    Groq = None


def transcribe_audio(audio_bytes: bytes, language: str = "de") -> str:
    """
    Transcribe audio to text. Prefer Groq Whisper if GROQ_API_KEY set; else OpenAI Whisper.
    """
    if not audio_bytes or len(audio_bytes) < 100:
        return ""

    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if api_key and Groq is not None:
        return _transcribe_groq(audio_bytes, api_key, language)
    api_key_openai = os.getenv("OPENAI_API_KEY", "").strip()
    if api_key_openai:
        return _transcribe_openai(audio_bytes, api_key_openai, language)
    return ""


def _transcribe_groq(audio_bytes: bytes, api_key: str, language: str) -> str:
    client = Groq(api_key=api_key)
    # Groq expects file path or file-like; write to temp then call
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
        f.write(audio_bytes)
        path = f.name
    try:
        with open(path, "rb") as f:
            transcript = client.audio.transcriptions.create(
                file=f,
                model="whisper-large-v3-turbo",
                language=language,
                response_format="text",
            )
        return (transcript if isinstance(transcript, str) else getattr(transcript, "text", "")) or ""
    finally:
        Path(path).unlink(missing_ok=True)


def _transcribe_openai(audio_bytes: bytes, api_key: str, language: str) -> str:
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
        f.write(audio_bytes)
        path = f.name
    try:
        with open(path, "rb") as f:
            r = client.audio.transcriptions.create(model="whisper-1", file=f, language=language)
        return (r.text if hasattr(r, "text") else str(r)) or ""
    finally:
        Path(path).unlink(missing_ok=True)
