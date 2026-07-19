"""
AI Chatbot API endpoints.
- Text chat
- Voice input (Whisper transcription)
- Voice output (gTTS synthesis)
- Session management
- Admin knowledge base management
"""
import base64
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, get_mongo_db
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/chatbot", tags=["AI Chatbot"])


# ─── Schemas ─────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None
    language: str = "en"
    voice_response: bool = False


class ChatResponse(BaseModel):
    response: str
    session_id: str
    intent: str
    confidence: float
    sources: list[str]
    suggestions: list[str]
    voice_b64: str | None = None  # Base64 encoded audio if requested


class KnowledgeBaseEntry(BaseModel):
    question: str
    answer: str
    category: str = "general"


# ─── Endpoints ────────────────────────────────────────────────────────────────

@router.post("/chat", response_model=ChatResponse)
async def chat(
    body: ChatRequest,
    mongo_db=Depends(get_mongo_db),
):
    """
    Main chat endpoint. Accepts text message, returns AI response.
    Maintains conversation history per session.
    """
    from app.ai.chatbot.rag_chatbot import chatbot
    from app.services.chatbot_service import (get_session_history,
                                               save_chat_message)

    # Create or retrieve session
    session_id = body.session_id or str(uuid.uuid4())
    history = await get_session_history(mongo_db, session_id)

    # Get AI response
    result = await chatbot.chat(
        user_message=body.message,
        session_history=history,
        language=body.language,
    )

    # Persist messages
    await save_chat_message(mongo_db, session_id, "user", body.message)
    await save_chat_message(mongo_db, session_id, "assistant", result["response"])

    # Generate voice response if requested
    voice_b64 = None
    if body.voice_response:
        voice_b64 = await _synthesize_speech(result["response"], body.language)

    return ChatResponse(
        response=result["response"],
        session_id=session_id,
        intent=result["intent"],
        confidence=result["confidence"],
        sources=result["sources"],
        suggestions=result["suggestions"],
        voice_b64=voice_b64,
    )


@router.post("/voice-input")
async def voice_input(
    audio: UploadFile = File(...),
    language: str = "en",
    mongo_db=Depends(get_mongo_db),
):
    """
    Accept voice input, transcribe with Whisper, and return chatbot response.
    """
    audio_bytes = await audio.read()
    transcript = await _transcribe_audio(audio_bytes)

    if not transcript:
        raise HTTPException(status_code=400, detail="Could not transcribe audio.")

    from app.ai.chatbot.rag_chatbot import chatbot
    result = await chatbot.chat(user_message=transcript, language=language)

    voice_b64 = await _synthesize_speech(result["response"], language)

    return {
        "transcript": transcript,
        "response": result["response"],
        "intent": result["intent"],
        "suggestions": result["suggestions"],
        "voice_b64": voice_b64,
    }


@router.get("/sessions/{session_id}/history")
async def get_history(
    session_id: str,
    mongo_db=Depends(get_mongo_db),
):
    """Get conversation history for a session."""
    from app.services.chatbot_service import get_session_history
    history = await get_session_history(mongo_db, session_id)
    return {"session_id": session_id, "messages": history}


@router.delete("/sessions/{session_id}")
async def clear_session(
    session_id: str,
    mongo_db=Depends(get_mongo_db),
):
    """Clear conversation history for a session."""
    from app.services.chatbot_service import clear_session
    await clear_session(mongo_db, session_id)
    return {"message": "Session cleared."}


@router.post("/knowledge")
async def add_knowledge(
    entry: KnowledgeBaseEntry,
    current_user=Depends(require_role("admin")),
):
    """Admin: Add a new Q&A entry to the chatbot knowledge base."""
    from app.ai.chatbot.rag_chatbot import chatbot
    await chatbot.add_qa(
        question=entry.question,
        answer=entry.answer,
        category=entry.category,
    )
    return {"message": "Knowledge base updated successfully."}


@router.get("/knowledge/categories")
async def get_categories(current_user=Depends(require_role("admin"))):
    """Get all available knowledge base categories."""
    from app.ai.chatbot.rag_chatbot import KNOWLEDGE_BASE
    return {"categories": list(KNOWLEDGE_BASE.keys())}


# ─── Utility Functions ────────────────────────────────────────────────────────

async def _transcribe_audio(audio_bytes: bytes) -> str | None:
    """Transcribe audio using OpenAI Whisper."""
    try:
        import tempfile
        import whisper
        import asyncio

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        loop = asyncio.get_event_loop()
        model = whisper.load_model("base")
        result = await loop.run_in_executor(None, lambda: model.transcribe(tmp_path))
        return result.get("text", "").strip()
    except ImportError:
        # Fallback: use SpeechRecognition library
        try:
            import speech_recognition as sr
            import io

            r = sr.Recognizer()
            audio_file = sr.AudioFile(io.BytesIO(audio_bytes))
            with audio_file as source:
                audio = r.record(source)
            return r.recognize_google(audio)
        except Exception:
            return None
    except Exception:
        return None


async def _synthesize_speech(text: str, language: str = "en") -> str | None:
    """Synthesize speech using gTTS and return base64-encoded MP3."""
    try:
        import io
        import asyncio
        from gtts import gTTS

        lang_map = {"en": "en", "hi": "hi", "ta": "ta", "te": "te"}
        lang = lang_map.get(language, "en")

        loop = asyncio.get_event_loop()

        def _generate():
            tts = gTTS(text=text[:500], lang=lang, slow=False)  # Limit text length
            buf = io.BytesIO()
            tts.write_to_fp(buf)
            buf.seek(0)
            return buf.read()

        audio_bytes = await loop.run_in_executor(None, _generate)
        return base64.b64encode(audio_bytes).decode("utf-8")
    except Exception:
        return None
