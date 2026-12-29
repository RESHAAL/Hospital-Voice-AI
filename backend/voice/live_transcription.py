import os
import threading

from dotenv import load_dotenv
from deepgram import DeepgramClient
from deepgram.core.events import EventType

load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")


class LiveTranscription:
    def __init__(self, language="en"):
        if not DEEPGRAM_API_KEY:
            raise ValueError("DEEPGRAM_API_KEY is not configured.")

        self.client = DeepgramClient(api_key=DEEPGRAM_API_KEY)
        self.language = language
        self.transcripts = []
        self.errors = []
        self.socket = None
        self.context = None
        self.listener_thread = None

    def on_message(self, message):
        try:
            if getattr(message, "type", None) == "Results":
                transcript = message.channel.alternatives[0].transcript.strip()

                if transcript and message.is_final:
                    self.transcripts.append(transcript)
                    print("Transcript:", transcript)

        except Exception as error:
            self.errors.append(str(error))

    def on_error(self, error):
        self.errors.append(str(error))
        print("Deepgram error:", error)

    def start(self):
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

        self.socket.on(EventType.MESSAGE, self.on_message)
        self.socket.on(EventType.ERROR, self.on_error)

        self.listener_thread = threading.Thread(
            target=self.socket.start_listening,
            daemon=True
        )
        self.listener_thread.start()

        return "Live transcription started"

    def send_audio(self, audio_bytes):
        if not self.socket:
            raise RuntimeError("Start transcription before sending audio.")

        self.socket.send_media(audio_bytes)

    def stop(self):
        if self.socket:
            try:
                self.socket.send_finalize()
                self.socket.send_close_stream()
            except Exception as error:
                self.errors.append(str(error))

            if self.listener_thread:
                self.listener_thread.join(timeout=5)

            self.context.__exit__(None, None, None)

            self.socket = None
            self.context = None

        return self.transcripts