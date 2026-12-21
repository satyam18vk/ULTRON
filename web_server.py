"""ULTRON website server with protected access."""

from __future__ import annotations

import base64
import binascii
import hmac
import os
from pathlib import Path
from typing import Dict

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from AI.conversation_engine import ConversationEngine


BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "WEB"

app = FastAPI(
    title="ULTRON AI Assistant",
    version="1.0.0"
)

engine = ConversationEngine()


# --------------------------------------------------
# AUTHENTICATION
# --------------------------------------------------

@app.middleware("http")
async def protect_site(request: Request, call_next):

    # Render health check: no private information returned.
    if request.url.path == "/healthz" and request.method == "GET":
        return await call_next(request)

    username = os.getenv("ULTRON_ACCESS_USER", "")
    password = os.getenv("ULTRON_ACCESS_PASSWORD", "")
    require_auth = (
        os.getenv("ULTRON_REQUIRE_AUTH", "false").lower() == "true"
    )

    if not username and not password:
        if require_auth:
            return Response(
                "Access protection is not configured.",
                status_code=503
            )
        return await call_next(request)

    if not username or not password:
        return Response(
            "Access protection is misconfigured.",
            status_code=503
        )

    auth = request.headers.get("authorization", "")
    valid = False

    try:
        scheme, encoded = auth.split(" ", 1)

        if scheme.lower() != "basic":
            raise ValueError("Invalid authentication scheme")

        decoded = base64.b64decode(
            encoded,
            validate=True
        ).decode("utf-8")

        supplied_user, separator, supplied_password = decoded.partition(":")

        if not separator:
            raise ValueError("Invalid credentials")

        valid = (
            hmac.compare_digest(supplied_user, username)
            and hmac.compare_digest(supplied_password, password)
        )

    except (ValueError, UnicodeDecodeError, binascii.Error):
        valid = False

    if not valid:
        return Response(
            "ULTRON access required.",
            status_code=401,
            headers={
                "WWW-Authenticate": 'Basic realm="ULTRON", charset="UTF-8"',
                "Cache-Control": "no-store"
            }
        )

    return await call_next(request)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/healthz", include_in_schema=False)
def health_check():
    return {"status": "ok"}


# --------------------------------------------------
# STATIC WEBSITE FILES
# --------------------------------------------------

app.mount(
    "/assets",
    StaticFiles(directory=WEB_DIR),
    name="assets"
)


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    session_id: str = Field(min_length=1, max_length=100)


class NewSessionResponse(BaseModel):
    session_id: str


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(WEB_DIR / "index.html")


# --------------------------------------------------
# ULTRON STATUS (AUTHENTICATED)
# --------------------------------------------------

@app.get("/api/status")
def status() -> Dict:

    try:
        return engine.router.get_status()

    except Exception as exc:
        return {
            "error": type(exc).__name__,
            "mode": "UNKNOWN"
        }


# --------------------------------------------------
# CREATE CHAT SESSION
# --------------------------------------------------

@app.post("/api/session", response_model=NewSessionResponse)
def new_session():
    return {
        "session_id": engine.create_session_id()
    }


# --------------------------------------------------
# CHAT WITH ULTRON
# --------------------------------------------------

@app.post("/api/chat")
def chat(payload: ChatRequest):

    message = payload.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Please enter a message."
        )

    result = engine.send_message(
        message,
        session_id=payload.session_id
    )

    if not getattr(result, "success", False):
        raise HTTPException(
            status_code=503,
            detail=(
                getattr(result, "error", None)
                or "ULTRON could not generate a response."
            )
        )

    return {
        "reply": result.text,
        "provider": getattr(result, "provider", "unknown"),
        "session_id": payload.session_id,
    }


# --------------------------------------------------
# CLEAR CHAT SESSION
# --------------------------------------------------

@app.delete("/api/session/{session_id}")
def clear_session(session_id: str):

    engine.clear_session(session_id)

    return {
        "cleared": True
    }