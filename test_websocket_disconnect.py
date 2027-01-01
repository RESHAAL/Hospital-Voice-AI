
import asyncio
import websockets
import json
import os

WS_URL = "ws://127.0.0.1:8001/voice/live"
AUDIO_FILE = "english_test.pcm"


async def test_disconnect():
    if not os.path.exists(AUDIO_FILE):
        print(f"ERROR: {AUDIO_FILE} not found.")
        return

    try:
        async with websockets.connect(WS_URL) as ws:
            print("Connected to WebSocket.")

            audio = open(AUDIO_FILE, "rb").read()
            await ws.send(audio)
            print("Audio sent.")

            await ws.send(json.dumps({"event": "stop"}))
            print("Stop event sent.")

            # Wait for transcript before disconnecting.
            while True:
                message = json.loads(
                    await asyncio.wait_for(ws.recv(), timeout=60)
                )
                print("Server:", message)

                if message.get("type") == "transcript":
                    print("Transcript received.")
                    break

            # Disconnect while AI response is being generated.
            print("Disconnecting client now...")
            await ws.close()

            print("Client disconnected successfully.")

    except Exception as e:
        print(f"TEST ERROR: {type(e).__name__}: {e}")


if __name__ == "__main__":
    asyncio.run(test_disconnect())
