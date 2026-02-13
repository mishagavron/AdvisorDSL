"""
AdvisorDSL Chat API - NLP to DSL chatbot backend.
"""

import os
import sys
import uuid
from pathlib import Path

# Add project root to path so we can import src
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional

from .formatter import format_result

app = FastAPI(title="AdvisorDSL Chat", version="0.1.0")

# Serve web UI from project web/ directory
WEB_DIR = ROOT / "web"
if WEB_DIR.exists():
    app.mount("/web", StaticFiles(directory=str(WEB_DIR), html=True), name="web")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Session storage: session_id -> AdvisorDSLEngine (with _vars for multi-turn)
_sessions: dict = {}


def get_engine(session_id: Optional[str] = None):
    """Get or create engine for session."""
    if not session_id:
        session_id = str(uuid.uuid4())
    if session_id not in _sessions:
        from src.core import AdvisorDSLEngine
        _sessions[session_id] = AdvisorDSLEngine(ROOT)
    return _sessions[session_id], session_id


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    use_llm: bool = True


class ChatResponse(BaseModel):
    dsl: str
    result: Optional[object] = None
    result_type: Optional[str] = None
    html: Optional[str] = None
    error: Optional[str] = None
    session_id: Optional[str] = None


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """
    Process natural language query:
    1. LLM converts NL -> DSL
    2. Execute DSL via AdvisorDSLEngine
    3. Format and return result
    """
    engine, session_id = get_engine(req.session_id)

    # Option 1: User sent raw DSL (starts with CLIENT: or =)
    raw = req.message.strip()
    if raw.startswith("CLIENT:") or raw.startswith("=") or raw.startswith("CLIENTSET:") or raw.startswith("["):
        dsl = raw[1:].strip() if raw.startswith("=") else raw
    elif req.use_llm:
        # Option 2: NL -> DSL via LLM
        try:
            from .llm import nl_to_dsl
            api_key = os.environ.get("OPENAI_API_KEY")
            dsl = nl_to_dsl(req.message, api_key=api_key, base_path=ROOT)
        except ImportError as e:
            raise HTTPException(500, f"LLM not available: {e}")
        except Exception as e:
            return ChatResponse(
                dsl="",
                error=f"Could not interpret query: {e}",
                session_id=session_id,
            )
    else:
        return ChatResponse(
            dsl="",
            error="Use LLM or send DSL directly (e.g. CLIENT:Smith.NetWorth())",
            session_id=session_id,
        )

    # Execute DSL (engine parses internally)
    try:
        result = engine.execute(dsl)
    except Exception as e:
        return ChatResponse(
            dsl=dsl,
            error=str(e),
            session_id=session_id,
        )

    fmt = format_result(result)
    return ChatResponse(
        dsl=dsl,
        result=fmt.get("result"),
        result_type=fmt.get("result_type"),
        html=fmt.get("html"),
        session_id=session_id,
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/web/")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
