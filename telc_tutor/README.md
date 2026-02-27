# TELC Tutor – Personalized AI German Language System

A TELC/CEFR-aligned, Socratic AI tutor that uses your Anki vocabulary and theme-based curriculum. Supports text chat and optional voice (WebSocket + STT/TTS).

## Features

- **RAG over your curriculum**: Ingest theme TSVs from `anki_generator/anki_output`; retrieval is level- and theme-aware.
- **Anki personalization**: Sync with Anki via AnkiConnect; words with low intervals are flagged as “weak” and prioritized in retrieval.
- **Socratic tutor**: Asks clarifying questions and gives hints instead of direct corrections.
- **Text API**: `POST /chat` with `message`, `cefr`, optional `theme_id` and `history`.
- **Voice (optional)**: WebSocket `/ws` – send audio chunks, then `{"done": 1}` to get transcript + reply + TTS audio (base64).
- **Save to Anki**: `POST /save-cards` to create new cards from conversation.

## Setup

1. **Python 3.12+** and a virtualenv:

   ```bash
   cd telc_tutor
   python -m venv .venv
   source .venv/bin/activate   # or .venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

2. **Environment**

   - **Ollama (recommended, local, near-$0/month)**
     - `OLLAMA_ENABLED` – default `true`
     - `OLLAMA_BASE_URL` – default `http://127.0.0.1:11434`
     - `OLLAMA_MODEL` – default `llama2:13b` (≈13B-class).  
       Note: **Llama 3 does not have a 13B**; for “~13B” use `llama2:13b` or a ~14B model (e.g. `qwen2.5:14b`).
   - `OPENAI_API_KEY` – optional fallback LLM (only used if Ollama is off/unavailable) and optional for Whisper/TTS.
   - `GROQ_API_KEY` – optional; used for fast Whisper STT if set.
   - `ANKICONNECT_URL` – default `http://127.0.0.1:8765` (Anki + AnkiConnect running locally).
   - `ANKI_DECK_PREFIX` – deck name filter for sync (default `German`).

   Create a `.env` in `telc_tutor/` or export in shell.

3. **Ingest curriculum**

   From repo root:

   ```bash
   python -m telc_tutor.data.ingest_tsv
   ```

   This reads all `theme_*.tsv` from `anki_generator/anki_output` and fills the Chroma vector store under `telc_tutor/chroma_db/`.

4. **Optional: Anki sync**

   With Anki open and AnkiConnect installed:

   ```bash
   python -m telc_tutor.data.anki_sync
   ```

   This marks “weak” words (low interval) in the store so the tutor can prioritize them.

## Run the API

From repo root:

```bash
 python -m uvicorn telc_tutor.api.main:app --reload --host 0.0.0.0 --port 8000
```

- **Health**: `GET http://localhost:8000/health`
- **Chat**: `POST http://localhost:8000/chat` with JSON: `{"message": "Hallo", "cefr": "B1"}`
- **Ingest**: `POST http://localhost:8000/ingest`
- **Sync Anki**: `POST http://localhost:8000/sync-anki`
- **Save cards**: `POST http://localhost:8000/save-cards` with `{"deck": "German::TELC Tutor", "cards": [{"front": "...", "back": "..."}]}`
- **WebSocket**: `ws://localhost:8000/ws` – send binary audio; send text `{"done": 1}` to get transcript + reply + optional `audio_base64`.

## Voice (free STT + TTS)

- **STT**: Local **faster-whisper** (default, free). Default model is `small` for better accuracy; set `WHISPER_MODEL_SIZE=base` for faster/lighter. Hold the mic button to speak, then release to send.
- **TTS**: **Edge TTS** (default, free). Set `USE_EDGE_TTS=0` to use OpenAI TTS when `OPENAI_API_KEY` is set.

## Ollama setup (for your main laptop / RTX 4070 laptop)

1. Install Ollama: see `https://ollama.com/` (macOS/Windows/Linux).
2. Pull a ~13B-class model:

   ```bash
   ollama pull llama2:13b
   # or: ollama pull qwen2.5:14b
   ```

3. Run Ollama (it listens on `http://127.0.0.1:11434` by default).
4. Start the API and chat; the tutor will use Ollama automatically.

## Project layout

- `config.py` – paths, API keys, RAG/LLM settings.
- `curriculum/` – CEFR levels, theme IDs, grammar milestones.
- `data/` – `ingest_tsv.py` (load TSVs into Chroma), `anki_sync.py` (AnkiConnect sync + create_cards).
- `store/` – Chroma vector store.
- `agent/` – RAG retrieval, Socratic prompts, LangGraph tutor node.
- `api/` – FastAPI app (chat, ingest, sync, save-cards, WebSocket).
- `voice/` – STT (Whisper/Groq or OpenAI), TTS (OpenAI), simple VAD placeholder.

## Research reference

See `docs/TELC_AI_Pedagogical_System_Research_2025.md` for the full TELC/CEFR framework, RAG/agent design, STT/TTS benchmarks, and 90-day implementation plan.
