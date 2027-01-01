
import asyncio
import time
import websockets


async def test():
    start_time = time.time()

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

        await ws.send('{"event":"stop"}')

        print("Waiting for English AI response...")

        try:
            while True:
                message = await asyncio.wait_for(
                    ws.recv(),
                    timeout=300
                )

                print("Elapsed:", round(time.time() - start_time, 2), "seconds")

                if isinstance(message, bytes):
                    with open("english_live_response.mp3", "wb") as audio:
                        audio.write(message)

                    print("English MP3 saved successfully.")

                else:
                    print("Server:", message)

                    if '"type":"error"' in message:
                        break

        except asyncio.TimeoutError:
            print("Timed out waiting for AI response.")

        except websockets.exceptions.ConnectionClosed as error:
            print("Connection closed:", error)


asyncio.run(test())
