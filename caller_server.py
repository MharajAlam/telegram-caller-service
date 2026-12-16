import os
import asyncio
from aiohttp import web
from gtts import gTTS
from telethon import TelegramClient
from telethon.sessions import StringSession
from pytgcalls import PyTgCalls
from pytgcalls.types import MediaStream

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
STRING_SESSION_2 = os.environ["STRING_SESSION_2"]
TARGET_USER = os.environ.get("TARGET_USER", "@Raj_212")

client = None
call_py = None


async def handle_call(request):
    text = request.query.get("text", "New trade signal")
    audio_path = "/tmp/alert.mp3"
    tts = gTTS(text=". ".join([text] * 6), lang="en")
    tts.save(audio_path)

    try:
        await call_py.leave_call(TARGET_USER)
    except Exception:
        pass

    await call_py.play(TARGET_USER, MediaStream(audio_path))
    await client.send_message(TARGET_USER, f"SIGNAL ALERT: {text}")
    return web.json_response({"status": "calling", "target": TARGET_USER, "text": text})


async def main():
    global client, call_py
    client = TelegramClient(StringSession(STRING_SESSION_2), API_ID, API_HASH)
    call_py = PyTgCalls(client)
    await client.start()
    await call_py.start()
    print(f"Caller ready! Target: {TARGET_USER}")

    app = web.Application()
    app.router.add_get("/call", handle_call)
    app.router.add_post("/call", handle_call)

    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    print(f"Server running on port {port}")

    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
