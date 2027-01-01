
import asyncio
import json
import time
import websockets


async def test():
    start_time = time.time()
    interruption_sent = False
    response_received = False
    audio_received = False

    try:
        async with websockets.connect(
            "ws://127.0.0.1:8001/voice/live",
            open_timeout=30,
            close_timeout=30,
            ping_interval=20,
            ping_timeout=60
        ) as ws:

            print("Connected:", await ws.recv())

            with open("english_test.pcm", "rb") as audio:
                await ws.send(audio.read())

            print("English audio sent.")

            await ws.send(json.dumps({"event": "stop"}))
            print("Stop event sent. Waiting for AI transcript...")

            while True:
                message = await asyncio.wait_for(
                    ws.recv(),
                    timeout=300
                )

                print(
                    "Elapsed:",
                    round(time.time() - start_time, 2),
                    "seconds"
                )

                if isinstance(message, bytes):
                    audio_received = True
                    print("Unexpected: AI audio received.")

                else:
                    data = json.loads(message)
                    print("Server:", data)

                    if data.get("type") == "transcript":
                        print("Transcript received.")

                        await asyncio.sleep(1)

                        await ws.send(
                            json.dumps({"event": "interrupt"})
                        )

                        interruption_sent = True
                        print("Interruption event sent.")

                    elif data.get("type") == "interrupted":
                        print("SUCCESS: Interruption acknowledged.")
                        break

                    elif data.get("type") == "response":
                        response_received = True
                        print("AI response completed before interruption.")
                        break

                    elif data.get("type") == "error":
                        print("Server reported an error.")
                        break

    except asyncio.TimeoutError:
        print("Test timed out.")

    except websockets.exceptions.ConnectionClosed as error:
        print("Connection closed:", error)

    print("\n---------- TEST RESULT ----------")

    print("Interruption sent:", interruption_sent)
    print("AI response received:", response_received)
    print("Audio received:", audio_received)

    if interruption_sent and not response_received and not audio_received:
        print("INTERRUPTION TEST PASSED")

    else:
        print("INTERRUPTION TEST NEEDS INVESTIGATION")


asyncio.run(test())
