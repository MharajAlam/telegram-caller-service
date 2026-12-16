import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Query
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


@asynccontextmanager
async def lifespan(app: FastAPI):
    global client, call_py
    client = TelegramClient(StringSession(STRING_SESSION_2), API_ID, API_HASH)
    call_py = PyTgCalls(client)
    await client.start()
    await call_py.start()
    print(f"Caller ready! Target: {TARGET_USER}")
    yield
    await client.disconnect()


app = FastAPI(lifespan=lifespan)


@app.api_route("/call", methods=["GET", "POST"])
async def make_call(text: str = Query(default="New trade signal")):
    audio_path = "/tmp/alert.mp3"
    tts = gTTS(text=". ".join([text] * 6), lang="en")
    tts.save(audio_path)

    try:
        await call_py.leave_call(TARGET_USER)
    except Exception:
        pass

    await call_py.play(TARGET_USER, MediaStream(audio_path))
    await client.send_message(TARGET_USER, f"SIGNAL ALERT: {text}")
    return {"status": "calling", "target": TARGET_USER, "text": text}
