import tempfile
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4
from starlette.background import BackgroundTask

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from pydantic import BaseModel, Field

from backend.app.database_routes import router as database_router
from backend.app.rag_retrieval import search_knowledge
from backend.agent.agent_runner import ask_adk_agent
from backend.voice.speech_to_text import transcribe_audio
from backend.voice.text_to_speech import generate_speech

app = FastAPI(
    title="Hospital Voice AI",
    description="AI-powered hospital voice assistant",
    version="1.0.0"
)

app.include_router(database_router)


class SearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=1000)
    session_id: str | None = None


class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    language: str = Field(default="en", pattern="^(en|hi)$")


@app.get("/")
def home():
    return {"message": "Hospital Voice AI is running"}


@app.get("/health")
def health():
    return {"status": "healthy", "service": "hospital-voice-ai"}


@app.post("/knowledge/search")
def knowledge_search(request: SearchRequest):
    results = search_knowledge(request.query)

    return {
        "query": request.query,
        "results": results,
        "result_count": len(results)
    }


@app.post("/chat")
async def chat(request: ChatRequest):
    result = await ask_adk_agent(
        message=request.message,
        session_id=request.session_id
    )

    return {
        "question": request.message,
        "answer": result["answer"],
        "session_id": result["session_id"]
    }


@app.post("/voice/transcribe")
async def voice_transcribe(audio: UploadFile = File(...)):
    if not audio.filename:
        raise HTTPException(status_code=400, detail="Audio filename is required.")

    audio_bytes = await audio.read()

    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Uploaded audio is empty.")

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=Path(audio.filename).suffix or ".wav",
            delete=False
        ) as temp_file:
            temp_file.write(audio_bytes)
            temp_path = temp_file.name

        transcript = transcribe_audio(temp_path)

        return {
            "filename": audio.filename,
            "transcript": transcript
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Speech transcription failed: {error}"
        )

    finally:
        if temp_path:
            Path(temp_path).unlink(missing_ok=True)


@app.post("/voice/speak")
def voice_speak(request: SpeechRequest):
    try:
        output_path = generate_speech(
            request.text,
            "voice_outputs/response.mp3",
            request.language
        )

        return FileResponse(
            path=output_path,
            media_type="audio/mpeg",
            filename="hospital_voice_response.mp3"
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Speech generation failed: {error}"
        )


@app.post("/voice/assistant")
async def voice_assistant(
    audio: UploadFile = File(...),
    language: str = Form("en"),
    session_id: str | None = Form(None)
):
    if language not in ["en", "hi"]:
        raise HTTPException(
            status_code=400,
            detail="Language must be 'en' or 'hi'."
        )

    if not audio.filename:
        raise HTTPException(status_code=400, detail="Audio filename is required.")

    audio_bytes = await audio.read()

    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Uploaded audio is empty.")

    input_path = None
    output_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=Path(audio.filename).suffix or ".wav",
            delete=False
        ) as temp_file:
            temp_file.write(audio_bytes)
            input_path = temp_file.name

        transcript = transcribe_audio(input_path)

        if not transcript:
            raise HTTPException(
                status_code=422,
                detail="No speech could be detected."
            )

        agent_result = await ask_adk_agent(
            message=transcript,
            session_id=session_id
        )

        answer = agent_result["answer"]
        returned_session_id = agent_result["session_id"]

        output_path = str(
            Path(tempfile.gettempdir()) / f"hospital_voice_{uuid4().hex}.mp3"
        )

        generate_speech(
            answer,
            output_path,
            language
        )

        return FileResponse(
            path=output_path,
            media_type="audio/mpeg",
            filename="hospital_voice_response.mp3",
            headers={
                "X-Transcript": quote(transcript),
                "X-Assistant-Response": quote(answer),
                "X-Session-ID": returned_session_id
            },
            background=BackgroundTask(
                Path(output_path).unlink,
                missing_ok=True
            )
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Voice assistant failed: {error}"
        )

    finally:
        if input_path:
            Path(input_path).unlink(missing_ok=True)