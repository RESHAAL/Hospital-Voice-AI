import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")

VOICES = {
    "en": "flux-rohan-en",
    "hi": "flux-anjali-hi"
}


def generate_speech(
    text: str,
    output_file: str = "response.mp3",
    language: str = "en"
):
    if not DEEPGRAM_API_KEY:
        raise ValueError("DEEPGRAM_API_KEY is not configured.")

    if not text.strip():
        raise ValueError("Text cannot be empty.")

    if language not in VOICES:
        raise ValueError("Language must be 'en' or 'hi'.")

    url = "https://api.deepgram.com/v2/speak"

    headers = {
        "Authorization": f"Token {DEEPGRAM_API_KEY}",
        "Content-Type": "application/json"
    }

    params = {
        "model": VOICES[language],
        "encoding": "mp3"
    }

    payload = {"text": text}

    with httpx.Client(timeout=60.0) as client:
        response = client.post(
            url,
            headers=headers,
            params=params,
            json=payload
        )
        response.raise_for_status()

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(response.content)

    return str(output_path)