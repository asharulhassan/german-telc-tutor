"""FastAPI app: text chat and WebSocket voice with TELC tutor."""
from contextlib import asynccontextmanager
import json
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

# Serve UI from telc_tutor/static (resolve to absolute)
STATIC_DIR = (Path(__file__).resolve().parent.parent / "static").resolve()

from telc_tutor.agent.graph import run_tutor
from telc_tutor.data.ingest_tsv import run_ingest, run_ingest_grammar, run_ingest_grammar_pdf
from telc_tutor.data.anki_sync import run_sync_and_reindex
from telc_tutor.config import ANKI_OUTPUT_DIR
from telc_tutor.voice.stt import transcribe_audio
from telc_tutor.voice.tts import speak
from telc_tutor.data.anki_sync import create_cards
from telc_tutor.store.vector_store import VectorStore
from telc_tutor.agent.session_eval import extract_struggle_terms
import re


def _strip_emote_tags(text: str) -> str:
    """Remove *smile*, *curious*, etc. from tutor output."""
    if not text:
        return text
    return re.sub(r"\s*\*[a-z]+\*\s*", " ", text, flags=re.IGNORECASE).strip()


def _strip_markdown_for_tts(text: str) -> str:
    """Remove markdown/asterisks so TTS does not say 'Stern' or 'asterisk'. Keeps display reply unchanged."""
    if not text:
        return text
    t = text
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", t)
    t = re.sub(r"\*([^*]+)\*", r"\1", t)
    t = re.sub(r"`([^`]+)`", r"\1", t)
    t = re.sub(r"^#+\s*", "", t, flags=re.MULTILINE)
    t = re.sub(r"\s+", " ", t).strip()
    return t


class ChatRequest(BaseModel):
    message: str = ""
    cefr: str = "B1"
    theme_id: Optional[int] = None
    history: Optional[List[dict]] = None  # [{"role":"user"|"assistant","content":"..."}]


class ChatResponse(BaseModel):
    reply: str


class SaveCardsRequest(BaseModel):
    deck: str = "German::TELC Tutor"
    cards: list[dict]  # [{"front": "word", "back": "translation"}]


class SessionSummaryRequest(BaseModel):
    history: List[dict]  # [{"role": "user"|"assistant", "content": "..."}]
    add_to_anki: bool = True  # if True, create cards for extracted terms in deck German::TELC Tutor


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: ensure store exists (optional: run ingest if empty)
    yield
    # Shutdown
    pass


app = FastAPI(title="TELC Tutor API", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def index():
    """Serve the chat UI."""
    index_path = STATIC_DIR / "index.html"
    if not index_path.is_file():
        raise HTTPException(status_code=404, detail="UI not found")
    return FileResponse(str(index_path), media_type="text/html")


def _history_to_messages(history: Optional[List[dict]]):
    from langchain_core.messages import AIMessage, HumanMessage
    out = []
    for h in history or []:
        role = h.get("role", "")
        content = h.get("content", "")
        if role == "user":
            out.append(HumanMessage(content=content))
        elif role == "assistant":
            out.append(AIMessage(content=content))
    return out


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """Send a message and get the Socratic tutor reply."""
    try:
        history = _history_to_messages(req.history)
        reply = run_tutor(
            user_message=req.message or "",
            cefr=req.cefr,
            theme_id=req.theme_id,
            history=history,
        )
        reply = _strip_emote_tags(reply or "")
        return ChatResponse(reply=reply)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingest")
def ingest():
    """Re-run TSV + grammar reference + grammar PDF ingestion into the vector store."""
    try:
        n = run_ingest(ANKI_OUTPUT_DIR)
        g = run_ingest_grammar()
        p = run_ingest_grammar_pdf()
        return {"status": "ok", "chunks_ingested": n, "grammar_chunks": g, "grammar_pdf_chunks": p}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/sync-anki")
def sync_anki():
    """Sync Anki decks and re-index weak words in the vector store."""
    try:
        run_sync_and_reindex()
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/save-cards")
def save_cards(req: SaveCardsRequest):
    """Create Anki cards from conversation (e.g. new words identified by tutor)."""
    try:
        ids = create_cards(req.deck, req.cards)
        return {"status": "ok", "note_ids": ids}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/session-summary")
def session_summary(req: SessionSummaryRequest):
    """
    Evaluate last N turns of conversation: extract up to 3 terms the learner struggled with.
    Returns short summary and suggested terms; optionally adds them as Anki cards to German::TELC Tutor.
    """
    try:
        terms = extract_struggle_terms(req.history or [], last_n_turns=10)
        note_ids: List[int] = []
        if req.add_to_anki and terms:
            note_ids = create_cards("German::TELC Tutor", terms)
        summary = f"Session ausgewertet. {len(terms)} Vokabel(n) erkannt."
        return {
            "summary": summary,
            "terms": terms,
            "note_ids": note_ids,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
def health():
    return {"status": "ok"}


def _parse_lookup_document(doc: str, front: str) -> dict:
    """Extract article, plural, meaning from curriculum chunk document."""
    out = {"word": front.split("|")[0].strip() if "|" in front else front, "meaning": "", "article": "", "plural": "", "example": ""}
    if not doc:
        return out
    # Document format: "front | english. ENGLISH TRANSLATION: ... Article: der X Plural: die Y ..."
    m = re.search(r"\|\s*([^.|]+)", doc)
    if m:
        out["meaning"] = m.group(1).strip()
    art = re.search(r"<b>Article:</b>\s*([^<\n]+)", doc, re.IGNORECASE)
    if not art:
        art = re.search(r"Article:\s*([^\n<]+)", doc, re.IGNORECASE)
    if art:
        out["article"] = art.group(1).strip()
    pl = re.search(r"<b>Plural:</b>\s*([^<\n]+)", doc, re.IGNORECASE)
    if not pl:
        pl = re.search(r"Plural:\s*([^\n<]+)", doc, re.IGNORECASE)
    if pl:
        out["plural"] = pl.group(1).strip()
    ex = re.search(r"EXAM-FOCUSED SENTENCE:\s*([^\n]+)", doc, re.IGNORECASE)
    if ex:
        out["example"] = re.sub(r"<[^>]+>", "", ex.group(1)).strip()
    return out


@app.get("/lookup")
def lookup(word: str):
    """Look up a German word in the curriculum: article, plural, meaning, example. Returns empty fields if not found."""
    word = (word or "").strip()
    if not word or len(word) > 80:
        return {"word": word, "meaning": "", "article": "", "plural": "", "example": ""}
    try:
        store = VectorStore()
        results = store.query(word, top_k=5)
        for r in results:
            doc = r.get("document") or ""
            front = (r.get("metadata") or {}).get("front") or ""
            if word.lower() in (doc + " " + front).lower():
                return _parse_lookup_document(doc, front)
        if results:
            return _parse_lookup_document(results[0]["document"], results[0].get("metadata", {}).get("front", ""))
    except Exception:
        pass
    return {"word": word, "meaning": "", "article": "", "plural": "", "example": ""}


@app.websocket("/ws")
async def websocket_voice(ws: WebSocket):
    """
    WebSocket: send binary audio chunks; send text '{"done":1}' to end utterance.
    Receive: {"transcript":"...", "reply":"...", "audio_base64":"..."} (audio optional).
    """
    await ws.accept()
    cefr = "B1"
    history: list = []
    buffer = b""
    try:
        while True:
            msg = await ws.receive()
            if "text" in msg:
                data = json.loads(msg["text"])
                if data.get("done"):
                    if buffer:
                        transcript = transcribe_audio(buffer, language="de")
                        buffer = b""
                        if transcript:
                            reply = _strip_emote_tags(run_tutor(transcript, cefr=cefr, history=history) or "")
                            history.append({"role": "user", "content": transcript})
                            history.append({"role": "assistant", "content": reply})
                            audio_b64 = None
                            audio_bytes = speak(_strip_markdown_for_tts(reply), language="de")
                            if audio_bytes:
                                import base64
                                audio_b64 = base64.b64encode(audio_bytes).decode()
                            await ws.send_json({
                                "transcript": transcript,
                                "reply": reply,
                                "audio_base64": audio_b64,
                            })
                    continue
                cefr = data.get("cefr", cefr)
            if "bytes" in msg:
                buffer += msg["bytes"]
    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await ws.send_json({"error": str(e)})
        except Exception:
            pass


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
