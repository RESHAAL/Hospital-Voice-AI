import os
from pathlib import Path

from deepgram import DeepgramClient
from dotenv import load_dotenv

load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")


def transcribe_audio(audio_file: str):
    if not DEEPGRAM_API_KEY:
        raise ValueError("DEEPGRAM_API_KEY is not configured.")

    audio_path = Path(audio_file)

    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_file}")

    client = DeepgramClient(api_key=DEEPGRAM_API_KEY)

    audio_bytes = audio_path.read_bytes()

    response = client.listen.v1.media.transcribe_file(
        request=audio_bytes,
        model="nova-3",
        smart_format=True,
        language="multi"
    )

    transcript = response.results.channels[0].alternatives[0].transcript

    return transcript.strip()