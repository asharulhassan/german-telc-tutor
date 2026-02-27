"""Speech-to-text: local faster-whisper (free) first, then Groq/OpenAI if no local or env set."""
import os
import tempfile
from pathlib import Path

# Optional: groq for Whisper
try:
    from groq import Groq
except ImportError:
    Groq = None

# Lazy load faster_whisper (heavier import)
_whisper_model = None


def _transcribe_local(audio_bytes: bytes, language: str) -> str:
    """Use faster-whisper on CPU (free). Default 'small' for better accuracy; set WHISPER_MODEL_SIZE=base for speed."""
    global _whisper_model
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return ""
    if _whisper_model is None:
        model_size = os.getenv("WHISPER_MODEL_SIZE", "small")
        _whisper_model = WhisperModel(model_size, device="cpu", compute_type="int8")
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
        f.write(audio_bytes)
        path = f.name
    try:
        segments, _ = _whisper_model.transcribe(
            path,
            language=language,
            condition_on_previous_text=True,
            vad_filter=True,
        )
        return " ".join(s.text for s in segments).strip()
    except Exception:
        return ""
    finally:
        Path(path).unlink(missing_ok=True)


def transcribe_audio(audio_bytes: bytes, language: str = "de") -> str:
    """
    Transcribe audio to text. Order: local faster-whisper (free) -> Groq -> OpenAI.
    Set USE_LOCAL_WHISPER=0 to skip local and use API only.
    """
    if not audio_bytes or len(audio_bytes) < 100:
        return ""

    use_local = os.getenv("USE_LOCAL_WHISPER", "true").lower() in ("1", "true", "yes", "y")
    if use_local:
        text = _transcribe_local(audio_bytes, language)
        if text:
            return text
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if api_key and Groq is not None:
        return _transcribe_groq(audio_bytes, api_key, language)
    api_key_openai = os.getenv("OPENAI_API_KEY", "").strip()
    if api_key_openai:
        return _transcribe_openai(audio_bytes, api_key_openai, language)
    return ""


def _transcribe_groq(audio_bytes: bytes, api_key: str, language: str) -> str:
    client = Groq(api_key=api_key)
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
