
import asyncio
import json
import re
import tempfile
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from starlette.background import BackgroundTask
from fastapi import (
    FastAPI, File, Form, HTTPException,
    UploadFile, WebSocket, WebSocketDisconnect
)
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from backend.app.database_routes import router as database_router
from backend.app.rag_retrieval import search_knowledge
from backend.agent.agent_runner import ask_adk_agent
from backend.voice.speech_to_text import transcribe_audio
from backend.voice.text_to_speech import generate_speech
from backend.voice.live_transcription import LiveTranscription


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
        raise HTTPException(
            status_code=400,
            detail="Audio filename is required."
        )

    audio_bytes = await audio.read()

    if not audio_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded audio is empty."
        )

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
        raise HTTPException(
            status_code=400,
            detail="Audio filename is required."
        )

    audio_bytes = await audio.read()

    if not audio_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded audio is empty."
        )

    input_path = None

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
            Path(tempfile.gettempdir())
            / f"hospital_voice_{uuid4().hex}.mp3"
        )

        clean_answer = clean_tts_text(answer)

        generate_speech(
            clean_answer,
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


def detect_tts_language(transcript: str) -> str:
    for character in transcript:
        if "\u0900" <= character <= "\u097F":
            return "hi"

    return "en"


def clean_tts_text(text: str) -> str:
    """
    Clean Markdown, punctuation and time expressions
    before generating spoken audio.
    """

    text = re.sub(
        r"सोमवार\s*,\s*बुधवार\s*,?\s*शुक्रवार\s*को\s*नहीं\s*,?\s*बल्कि\s*",
        "",
        text
    )

    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"__(.*?)__", r"\1", text)
    text = re.sub(r"~~(.*?)~~", r"\1", text)

    text = re.sub(r"(?m)^\s*#{1,6}\s*", "", text)
    text = re.sub(r"(?m)^\s*[-*]\s+", "", text)

    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)

    text = re.sub(
        r"सुबह\s*(\d{1,2})(?::00)?",
        r"\1 AM",
        text
    )

    text = re.sub(
        r"दोपहर\s*(\d{1,2})(?::00)?",
        r"\1 PM",
        text
    )

    text = re.sub(
        r"(\d{1,2}):00\s*(AM|PM)",
        r"\1 \2",
        text,
        flags=re.IGNORECASE
    )

    # Remove repeated AM/PM markers.
    # Example: 10 AM AM becomes 10 AM.
    text = re.sub(
        r"\b(\d{1,2})\s*(AM|PM)(?:\s+\2)+\b",
        r"\1 \2",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(r"\s*बजे तक", " तक", text)
    text = re.sub(r"\s*बजे", "", text)

    text = re.sub(r"[📞✉️☎️📧⭐]", "", text)
    text = re.sub(r"[`*_#]", "", text)

    text = re.sub(r"[\r\n]+", ". ", text)

    text = re.sub(r"।\s*\.", "।", text)
    text = re.sub(r"\.\s*\.", ".", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip(" .")


@app.websocket("/voice/live")
async def live_voice(websocket: WebSocket):
    await websocket.accept()

    session_id = None
    send_lock = asyncio.Lock()
    transcriber = None

    stt_language = "multi"
    transcript_segments = []

    stop_requested = False
    client_disconnected = False
    response_task = None

    async def send_event(data):
        async with send_lock:
            await websocket.send_json(data)

    async def generate_response(transcript):
        output_path = None

        try:
            print("DEBUG: Complete transcript:", transcript)

            await send_event({
                "type": "transcript",
                "text": transcript
            })

            print("DEBUG: Calling ADK agent")

            result = await ask_adk_agent(
                message=transcript,
                session_id=session_id
            )

            answer = result["answer"]
            returned_session_id = result["session_id"]

            print("DEBUG: ADK response received")

            tts_language = detect_tts_language(transcript)
            clean_answer = clean_tts_text(answer)

            print("DEBUG: Selected TTS language:", tts_language)
            print("DEBUG: Cleaned TTS text:", clean_answer)

            output_path = str(
                Path(tempfile.gettempdir())
                / f"live_voice_{uuid4().hex}.mp3"
            )

            await asyncio.to_thread(
                generate_speech,
                clean_answer,
                output_path,
                tts_language
            )

            print("DEBUG: TTS generation completed")

            audio_bytes = Path(output_path).read_bytes()

            async with send_lock:
                await websocket.send_json({
                    "type": "response",
                    "text": clean_answer,
                    "session_id": returned_session_id,
                    "audio_format": "mp3",
                    "language": tts_language
                })

                await websocket.send_bytes(audio_bytes)

            print("DEBUG: Response and audio sent")

        except asyncio.CancelledError:
            print("DEBUG: Response task cancelled")
            raise

        except Exception as error:
            print(
                "DEBUG: Response generation failed:",
                repr(error)
            )

            try:
                await send_event({
                    "type": "error",
                    "message": str(error)
                })
            except Exception:
                pass

        finally:
            if output_path:
                Path(output_path).unlink(missing_ok=True)

    async def cancel_response_task():
        nonlocal response_task

        if response_task and not response_task.done():
            response_task.cancel()

            try:
                await response_task
            except asyncio.CancelledError:
                pass

        response_task = None

    try:
        await send_event({
            "type": "connected",
            "session_id": session_id,
            "message": "Live voice connection established."
        })

        def transcript_callback(transcript):
            if transcript and transcript.strip():
                print(
                    "DEBUG: Transcript segment received:",
                    transcript
                )

                transcript_segments.append(transcript.strip())

        transcriber = LiveTranscription(
            language=stt_language,
            transcript_callback=transcript_callback
        )

        transcriber.start()

        print("DEBUG: Live transcription initialized")

        while True:
            message = await websocket.receive()

            if message["type"] == "websocket.disconnect":
                print("DEBUG: Client disconnected")
                client_disconnected = True
                break

            if message.get("bytes") is not None:
                print(
                    "Received audio message:",
                    len(message["bytes"]),
                    "bytes"
                )

                transcriber.send_audio(message["bytes"])

            elif message.get("text") is not None:
                try:
                    control = json.loads(message["text"])

                except json.JSONDecodeError:
                    await send_event({
                        "type": "error",
                        "message": "Invalid JSON control message."
                    })
                    continue

                if control.get("event") == "interrupt":
                    transcript_segments.clear()

                    await send_event({
                        "type": "interrupted",
                        "message": "Current input interrupted."
                    })

                elif control.get("event") == "stop":
                    print("DEBUG: Stop event received")
                    stop_requested = True
                    break

        if stop_requested and transcriber:
            print("DEBUG: Finalizing Deepgram transcription")

            await asyncio.to_thread(transcriber.stop)
            transcriber = None

            print("DEBUG: Deepgram transcription finalized")

            complete_transcript = " ".join(
                transcript_segments
            ).strip()

            if not complete_transcript:
                await send_event({
                    "type": "error",
                    "message": "No speech could be detected."
                })

            else:
                print(
                    "DEBUG: Combined transcript:",
                    complete_transcript
                )

                response_task = asyncio.create_task(
                    generate_response(complete_transcript)
                )

                print("DEBUG: AI response task started")

                while not response_task.done():
                    receive_task = asyncio.create_task(
                        websocket.receive()
                    )

                    done, pending = await asyncio.wait(
                        {response_task, receive_task},
                        return_when=asyncio.FIRST_COMPLETED
                    )

                    if response_task in done:
                        receive_task.cancel()

                        try:
                            await receive_task
                        except asyncio.CancelledError:
                            pass

                        break

                    incoming = receive_task.result()

                    if incoming["type"] == "websocket.disconnect":
                        print(
                            "DEBUG: Client disconnected "
                            "during AI response"
                        )

                        client_disconnected = True
                        await cancel_response_task()
                        break

                    if incoming.get("text") is not None:
                        try:
                            control = json.loads(incoming["text"])
                        except json.JSONDecodeError:
                            await send_event({
                                "type": "error",
                                "message": "Invalid JSON control message."
                            })
                            continue

                        if control.get("event") == "interrupt":
                            print(
                                "DEBUG: Interrupt received "
                                "during AI response"
                            )

                            await cancel_response_task()

                            await send_event({
                                "type": "interrupted",
                                "message": "AI response cancelled."
                            })

                            break

                        else:
                            print(
                                "DEBUG: Ignoring control event "
                                "during AI response:",
                                control.get("event")
                            )

                if response_task and not response_task.cancelled():
                    await response_task

                print("DEBUG: AI response handling completed")

    except WebSocketDisconnect:
        client_disconnected = True
        print("DEBUG: WebSocket disconnected")

    except Exception as error:
        print("DEBUG: WebSocket error:", repr(error))

        try:
            await send_event({
                "type": "error",
                "message": str(error)
            })
        except Exception:
            pass

    finally:
        if transcriber:
            try:
                await asyncio.to_thread(transcriber.stop)
            except Exception as error:
                print(
                    "DEBUG: Transcriber cleanup error:",
                    repr(error)
                )

        if response_task and not response_task.done():
            await cancel_response_task()

        try:
            await websocket.close()
        except Exception:
            pass

        print("DEBUG: Live voice connection cleanup completed")
