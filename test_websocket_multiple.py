
import asyncio
import json
import os
import websockets

WS_URL = "ws://127.0.0.1:8001/voice/live"
AUDIO_FILE = "hindi_test.pcm"
TOTAL_TESTS = 3


async def run_single_test(number):
    print(f"\n========== REQUEST {number} ==========")

    transcript_received = False
    response_received = False
    audio_received = False

    try:
        async with websockets.connect(
            WS_URL,
            open_timeout=60,
            close_timeout=10
        ) as ws:

            print("Connected.")

            with open(AUDIO_FILE, "rb") as file:
                audio = file.read()

            await ws.send(audio)
            await ws.send(json.dumps({"event": "stop"}))

            print("Audio sent. Waiting for response...")

            while True:
                message = await asyncio.wait_for(
                    ws.recv(), timeout=180
                )

                if isinstance(message, bytes):
                    print(f"Binary audio received: {len(message)} bytes")
                    audio_received = True

                else:
                    data = json.loads(message)
                    print("Server:", data)

                    event_type = data.get("type")

                    if event_type == "transcript":
                        transcript_received = True

                    elif event_type == "response":
                        response_received = True

                    elif event_type == "error":
                        print("Server error received.")
                        break

                    elif event_type == "interrupted":
                        print("Unexpected interruption.")
                        break

                if transcript_received and response_received and audio_received:
                    print(f"REQUEST {number}: PASSED")
                    return True

            print(f"REQUEST {number}: INCOMPLETE")
            return False

    except Exception as error:
        print(f"REQUEST {number}: FAILED - {type(error).__name__}: {error}")
        return False


async def main():
    if not os.path.exists(AUDIO_FILE):
        print("ERROR: english_test.pcm not found.")
        return

    results = []

    for number in range(1, TOTAL_TESTS + 1):
        result = await run_single_test(number)
        results.append(result)
        await asyncio.sleep(3)

    print("\n========== FINAL RESULTS ==========")
    print(f"Passed: {sum(results)}/{TOTAL_TESTS}")
    print(f"Failed: {TOTAL_TESTS - sum(results)}/{TOTAL_TESTS}")


if __name__ == "__main__":
    asyncio.run(main())
