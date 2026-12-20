"""DSV AI Voice Assistant V1 - backend.

Keeps OPENAI_API_KEY on the server and gives the browser only a short-lived
Realtime client secret. Optionally serves the built frontend (frontend/dist).
"""

import os
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from prompts import MODES

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
REALTIME_MODEL = os.getenv("REALTIME_MODEL", "gpt-realtime-2.1")
REALTIME_VOICE = os.getenv("REALTIME_VOICE", "marin")
TRANSCRIBE_MODEL = os.getenv("TRANSCRIBE_MODEL", "gpt-4o-transcribe")
APP_ACCESS_CODE = os.getenv("APP_ACCESS_CODE", "")  # optional simple gate
ALLOWED_ORIGINS = [
    o.strip()
    for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
    if o.strip()
]

app = FastAPI(title="DSV AI Voice Assistant V1")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Access-Code"],
)


class SessionRequest(BaseModel):
    mode: str = "personal"


@app.get("/api/health")
def health():
    return {
        "ok": True,
        "model": REALTIME_MODEL,
        "key_configured": bool(OPENAI_API_KEY),
        "access_code_required": bool(APP_ACCESS_CODE),
    }


@app.post("/api/session")
async def create_session(req: SessionRequest, x_access_code: str = Header(default="")):
    if APP_ACCESS_CODE and x_access_code != APP_ACCESS_CODE:
        raise HTTPException(status_code=401, detail="அணுகல் குறியீடு தவறு")
    if not OPENAI_API_KEY:
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY .env-ல் அமைக்கப்படவில்லை")
    instructions = MODES.get(req.mode)
    if instructions is None:
        raise HTTPException(status_code=400, detail="தெரியாத mode")

    body = {
        "expires_after": {"anchor": "created_at", "seconds": 600},
        "session": {
            "type": "realtime",
            "model": REALTIME_MODEL,
            "instructions": instructions,
            "audio": {
                "input": {
                    "transcription": {"model": TRANSCRIBE_MODEL, "language": "ta"},
                    "turn_detection": {"type": "server_vad", "silence_duration_ms": 700},
                },
                "output": {"voice": REALTIME_VOICE},
            },
        },
    }
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.post(
            "https://api.openai.com/v1/realtime/client_secrets",
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
            json=body,
        )
    if r.status_code >= 400:
        # Do not leak the key; pass back OpenAI's error message only.
        try:
            msg = r.json().get("error", {}).get("message", r.text)
        except ValueError:
            msg = r.text
        raise HTTPException(status_code=502, detail=f"OpenAI: {msg}")

    data = r.json()
    secret = data.get("value") or data.get("client_secret", {}).get("value")
    if not secret:
        raise HTTPException(status_code=502, detail="Client secret கிடைக்கவில்லை")
    return {"client_secret": secret, "expires_at": data.get("expires_at"), "model": REALTIME_MODEL}


# Serve the production build if present (npm run build -> frontend/dist)
DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if DIST.is_dir():
    app.mount("/", StaticFiles(directory=DIST, html=True), name="frontend")
