
import asyncio
import websockets
import json


WS_URL = "ws://127.0.0.1:8001/voice/live"


async def test_empty_audio():
    try:
        async with websockets.connect(
            WS_URL,
            open_timeout=30
        ) as ws:

            print("Connected to WebSocket.")

            connected = json.loads(await ws.recv())
            print("Server:", connected)

            # Send stop without sending any audio.
            await ws.send(json.dumps({"event": "stop"}))

            print("Empty audio test started.")

            while True:
                message = await asyncio.wait_for(
                    ws.recv(),
                    timeout=60
                )

                if isinstance(message, bytes):
                    print("Unexpected audio received.")
                    print("EMPTY AUDIO TEST FAILED")
                    return

                data = json.loads(message)
                print("Server:", data)

                if data.get("type") == "error":
                    print("\nEMPTY AUDIO TEST PASSED")
                    print("Server correctly handled empty audio.")
                    return

                if data.get("type") == "response":
                    print("\nEMPTY AUDIO TEST FAILED")
                    print("AI generated a response without audio.")
                    return

    except Exception as error:
        print(
            f"TEST ERROR: {type(error).__name__}: {error}"
        )


if __name__ == "__main__":
    asyncio.run(test_empty_audio())
