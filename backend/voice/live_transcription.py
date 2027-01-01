
import os
import threading
import time
from typing import Callable

from dotenv import load_dotenv
from deepgram import DeepgramClient
from deepgram.core.events import EventType

load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")


class LiveTranscription:
    def __init__(
        self,
        language="en",
        transcript_callback: Callable | None = None,
        error_callback: Callable | None = None
    ):
        if not DEEPGRAM_API_KEY:
            raise ValueError("DEEPGRAM_API_KEY is not configured.")

        self.client = DeepgramClient(api_key=DEEPGRAM_API_KEY)
        self.language = language
        self.transcripts = []
        self.errors = []
        self.transcript_callback = transcript_callback
        self.error_callback = error_callback
        self.socket = None
        self.context = None
        self.listener_thread = None
        self.ready = threading.Event()
        self.closed = threading.Event()

    def on_message(self, message):
        try:
            if getattr(message, "type", None) == "Results":
                transcript = message.channel.alternatives[0].transcript.strip()

                if transcript and message.is_final:
                    self.transcripts.append(transcript)
                    print("Transcript:", transcript)

                    if self.transcript_callback:
                        self.transcript_callback(transcript)

        except Exception as error:
            self.errors.append(str(error))
            print("Transcription callback error:", repr(error))

    def on_open(self, event):
        print("Deepgram WebSocket opened")
        self.ready.set()

    def on_error(self, error):
        self.errors.append(str(error))
        print("Deepgram error:", error)
        self.closed.set()

        if self.error_callback:
            self.error_callback(str(error))

    def on_close(self, event):
        print("Deepgram WebSocket closed")
        self.closed.set()

    def start(self):
        if self.socket:
            raise RuntimeError("Transcription is already running.")

        self.ready.clear()
        self.closed.clear()

        self.context = self.client.listen.v1.connect(
            model="nova-3",
            language="multi" if self.language == "multi" else self.language,
            smart_format=True,
            interim_results=True,
            vad_events=True,
            encoding="linear16",
            sample_rate=16000,
            channels=1
        )

        self.socket = self.context.__enter__()

        self.socket.on(EventType.OPEN, self.on_open)
        self.socket.on(EventType.MESSAGE, self.on_message)
        self.socket.on(EventType.ERROR, self.on_error)
        self.socket.on(EventType.CLOSE, self.on_close)

        self.listener_thread = threading.Thread(
            target=self.socket.start_listening,
            daemon=True
        )
        self.listener_thread.start()

        if not self.ready.wait(timeout=10):
            self.stop()
            raise TimeoutError("Deepgram connection did not become ready.")

        return "Live transcription started"

    def send_audio(self, audio_bytes):
        if not self.socket:
            raise RuntimeError("Start transcription before sending audio.")

        if self.closed.is_set():
            raise RuntimeError("Deepgram connection is already closed.")

        if not isinstance(audio_bytes, bytes) or not audio_bytes:
            raise ValueError("Audio data must be non-empty bytes.")

        print("DEBUG: Deepgram socket type:", type(self.socket).__name__)
        print("DEBUG: Audio transmission starting:", len(audio_bytes), "bytes")

        self.socket.send_media(audio_bytes)
        print("DEBUG: Deepgram connection state:", self.socket._websocket.state)

        print("DEBUG: Deepgram send_media completed successfully")

    def stop(self):
        if self.socket:
            try:
                self.socket.send_finalize()
                time.sleep(0.3)
                self.socket.send_close_stream()
            except Exception as error:
                self.errors.append(str(error))

            if self.listener_thread:
                self.listener_thread.join(timeout=5)

            try:
                self.context.__exit__(None, None, None)
            except Exception as error:
                self.errors.append(str(error))

            self.socket = None
            self.context = None
            self.listener_thread = None

        return self.transcripts
