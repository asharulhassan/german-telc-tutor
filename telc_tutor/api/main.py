"""FastAPI app: text chat and WebSocket voice with TELC tutor."""
from contextlib import asynccontextmanager
import json
from typing import List, Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from telc_tutor.agent.graph import run_tutor
from telc_tutor.data.ingest_tsv import run_ingest
from telc_tutor.data.anki_sync import run_sync_and_reindex
from telc_tutor.config import ANKI_OUTPUT_DIR
from telc_tutor.voice.stt import transcribe_audio
from telc_tutor.voice.tts import speak
from telc_tutor.data.anki_sync import create_cards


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
        return ChatResponse(reply=reply or "")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingest")
def ingest():
    """Re-run TSV ingestion into the vector store."""
    try:
        n = run_ingest(ANKI_OUTPUT_DIR)
        return {"status": "ok", "chunks_ingested": n}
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


@app.get("/health")
def health():
    return {"status": "ok"}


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
                            reply = run_tutor(transcript, cefr=cefr, history=history)
                            history.append({"role": "user", "content": transcript})
                            history.append({"role": "assistant", "content": reply})
                            audio_b64 = None
                            audio_bytes = speak(reply, language="de")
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
