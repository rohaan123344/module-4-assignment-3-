
"""Aicademy 360 | FastAPI backend for the Voice AI classroom demo.

Start with: python -m uvicorn app:app --reload --host 127.0.0.1 --port 8999
Try the API at: http://127.0.0.1:8999/docs
"""

import os
import json
import tempfile
from functools import lru_cache
from pathlib import Path
from time import perf_counter

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

# Load environment variables
load_dotenv()

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "tiny")
MAX_AUDIO_BYTES = 12 * 1024 * 1024

# Create FastAPI application
app = FastAPI(
    title="Aicademy 360 | Voice AI API",
    description="A REST API connecting Streamlit to Whisper and Groq AI.",
    version="1.0.0",
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1500)
    history: list[dict[str, str]] = Field(default_factory=list)


# Generate AI response using Groq
def generate_reply(message: str, history: list[dict[str, str]] | None = None) -> dict:
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="GROQ_API_KEY is missing. Check your .env file."
        )

    from groq import Groq

    messages = [
        {
            "role": "system",
            "content": (
                "You are Aicademy 360's friendly, accurate educational assistant. "
                "Answer clearly and briefly using simple words. "
                "You can respond in English or Roman Urdu."
            ),
        }
    ]

    for turn in (history or [])[-6:]:
        role = turn.get("role")
        content = turn.get("content")

        if role in ("user", "assistant") and isinstance(content, str):
            messages.append({
                "role": role,
                "content": content[:1500]
            })

    messages.append({"role": "user", "content": message})

    try:
        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            temperature=0.3,
            max_completion_tokens=500,
        )

        answer = response.choices[0].message.content or "I could not generate an answer."
        usage = getattr(response, "usage", None)

        return {
            "reply": answer,
            "model": GROQ_MODEL,
            "input_tokens": getattr(usage, "prompt_tokens", None),
            "output_tokens": getattr(usage, "completion_tokens", None),
        }

    except Exception as exc:
        # Print the actual error in the FastAPI terminal for debugging.
        print(f"\n{'=' * 50}")
        print(f"GROQ ERROR: {type(exc).__name__}: {exc}")
        print(f"{'=' * 50}\n")

        raise HTTPException(
            status_code=502,
            detail="AI provider failed. Check the FastAPI terminal."
        ) from exc


# Load Whisper speech recognition model
@lru_cache(maxsize=1)
def load_whisper_model():
    from faster_whisper import WhisperModel

    return WhisperModel(
        WHISPER_MODEL,
        device="cpu",
        compute_type="int8"
    )


# Convert audio to text
def speech_to_text(audio_bytes: bytes, suffix: str, language: str) -> tuple[str, str]:
    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=suffix,
            delete=False
        ) as temporary_file:
            temporary_file.write(audio_bytes)
            temporary_path = temporary_file.name

        whisper = load_whisper_model()

        segments, info = whisper.transcribe(
            temporary_path,
            beam_size=2,
            language=None if language == "auto" else language,
        )

        transcript = " ".join(
            segment.text.strip() for segment in segments
        ).strip()

        return transcript, info.language

    finally:
        if temporary_path:
            Path(temporary_path).unlink(missing_ok=True)


# Health check
@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "Aicademy 360 Voice AI API",
        "llm_configured": bool(os.getenv("GROQ_API_KEY")),
        "speech_model": f"Whisper {WHISPER_MODEL}",
    }


# Text chat endpoint
@app.post("/chat")
def chat(request: ChatRequest):
    start = perf_counter()

    result = generate_reply(
        request.message,
        request.history
    )

    result["elapsed_seconds"] = round(
        perf_counter() - start, 2
    )

    return result


# Voice chat endpoint
@app.post("/voice")
def voice(
    file: UploadFile = File(...),
    language: str = Form("auto"),
    history_json: str = Form("[]"),
):
    start = perf_counter()

    if language not in ("auto", "en", "ur"):
        raise HTTPException(
            status_code=422,
            detail="language must be auto, en, or ur"
        )

    supported_types = {
        "audio/wav",
        "audio/x-wav",
        "audio/wave",
        "audio/mpeg",
        "audio/mp3"
    }

    if file.content_type not in supported_types:
        raise HTTPException(
            status_code=415,
            detail="Send a WAV or MP3 audio file."
        )

    audio_bytes = file.file.read(MAX_AUDIO_BYTES + 1)

    if not audio_bytes:
        raise HTTPException(
            status_code=400,
            detail="The audio recording was empty."
        )

    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Audio is too large. Keep it below 12 MB."
        )

    try:
        history = json.loads(history_json)

        if not isinstance(history, list):
            raise ValueError("history must be a list")

    except (json.JSONDecodeError, ValueError):
        raise HTTPException(
            status_code=422,
            detail="history_json must be a JSON list."
        )

    suffix = (
        ".mp3"
        if file.content_type in ("audio/mpeg", "audio/mp3")
        else ".wav"
    )

    try:
        transcript, detected_language = speech_to_text(
            audio_bytes,
            suffix,
            language
        )

    except Exception as exc:
        print(f"\nWHISPER ERROR: {type(exc).__name__}: {exc}\n")

        raise HTTPException(
            status_code=500,
            detail="Speech recognition failed. Check the FastAPI terminal."
        ) from exc

    if not transcript:
        raise HTTPException(
            status_code=422,
            detail="No speech was detected. Please try a clearer recording."
        )

    result = generate_reply(
        transcript[:1500],
        history
    )

    result.update({
        "transcript": transcript,
        "detected_language": detected_language,
        "speech_model": WHISPER_MODEL,
        "elapsed_seconds": round(
            perf_counter() - start, 2
        ),
    })

    return result
