"""Configuration for TELC Tutor. Use env vars or .env file."""
import os
from pathlib import Path

from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent / ".env")

# Paths
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
STORE_DIR = ROOT / "chroma_db"  # Chroma persistence
ANKI_OUTPUT_DIR = ROOT.parent / "anki_generator" / "anki_output"

# AnkiConnect (default when Anki is running locally)
ANKICONNECT_URL = os.getenv("ANKICONNECT_URL", "http://127.0.0.1:8765")
ANKI_DECK_PREFIX = os.getenv("ANKI_DECK_PREFIX", "German")  # Decks to sync (name contains this)

# LLM
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")  # used only if Ollama is disabled/unavailable
# Ollama (local LLM)
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
# Note: Llama 3 does not have a 13B; for ~13B class use llama2:13b or a ~14B model (e.g., qwen2.5:14b).
# For C1-level tutoring, a stronger model (e.g. Llama 4 Scout, Qwen3-14B) is recommended if available.
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2:13b")
OLLAMA_ENABLED = os.getenv("OLLAMA_ENABLED", "true").lower() in ("1", "true", "yes", "y")

# Gemini (hybrid: use for teaching quality; our RAG + Anki + history = memory & personalization)
# Free tier: Gemini 2.0 Flash and 2.5 Pro via Google AI Studio. Set GEMINI_API_KEY to enable.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")  # or gemini-2.5-pro for stronger reasoning
USE_GEMINI = bool(GEMINI_API_KEY) and os.getenv("USE_GEMINI", "true").lower() in ("1", "true", "yes", "y")

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

# RAG
RAG_TOP_K = int(os.getenv("RAG_TOP_K", "5"))
RAG_MIN_SCORE = float(os.getenv("RAG_MIN_SCORE", "0.3"))

# Voice (Phase 3) - optional
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")  # Whisper via Groq
INWORLD_API_KEY = os.getenv("INWORLD_API_KEY", "")  # TTS
