"""Likeness monitor agent — HTTP worker; optional Supabase `agent_events` writes."""

from __future__ import annotations

import logging
import os
import ssl
import uuid
from pathlib import Path
from typing import Any, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

try:
    import certifi

    _SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    _SSL_CTX = ssl.create_default_context()

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

# Repo root: agents/likeness-monitor-agent/app/main.py → parents[3] = muhr_agents
if load_dotenv:
    _root_env = Path(__file__).resolve().parents[3] / ".env"
    if _root_env.is_file():
        load_dotenv(_root_env)

from fastapi import BackgroundTasks, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.supabase_client import get_supabase, record_task_queued, record_url_intake

log = logging.getLogger(__name__)

app = FastAPI(title="likeness-monitor-agent")

_cors = os.environ.get(
    "CORS_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001,http://127.0.0.1:3001",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _cors.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory MVP store (defined before routes that reference it)
_tasks: dict[str, dict[str, Any]] = {}


@app.get("/health")
def health() -> dict[str, Any]:
    """Verify process and whether Supabase env is present (no secrets returned)."""
    sb = get_supabase()
    return {
        "ok": True,
        "supabase_client": sb is not None,
        "in_memory_tasks": len(_tasks),
    }


@app.get("/")
def root() -> dict[str, Any]:
    """Browser-friendly entry; API lives under /tasks and /.well-known/."""
    return {
        "service": "likeness-monitor-agent",
        "health": "/health",
        "docs": "/docs",
        "agent_card": "/.well-known/agent.json",
        "tasks": "POST /tasks",
    }


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> Response:
    """Browsers request this automatically; avoid noisy 404s in logs."""
    return Response(status_code=204)


class MonitorTask(BaseModel):
    creator_id: str = Field(..., min_length=1)
    url: str = Field(..., min_length=1)
    # Optional: Muhr auth user id when the API knows it (for RLS + Realtime)
    user_id: Optional[str] = Field(default=None, description="auth.users UUID as string")


_INTAKE_READ_CAP = 512 * 1024
_UA = "likeness-monitor-agent/0.1 (+url-intake)"


def _run_url_intake(
    task_id: str,
    creator_id: str,
    url: str,
    user_id: Optional[str],
) -> None:
    """Fetch target URL (capped read); updates `_tasks` and optional `agent_events` row."""
    t = _tasks.get(task_id)
    if t is None:
        return
    t["status"] = "running"
    intake: dict[str, Any] = {"url": url}
    ok = False
    try:
        req = Request(url, headers={"User-Agent": _UA}, method="GET")
        ctx = _SSL_CTX
        with urlopen(req, timeout=20, context=ctx) as resp:
            intake["http_status"] = int(resp.status)
            intake["content_type"] = (resp.headers.get("Content-Type") or "")[:200]
            intake["final_url"] = resp.geturl()
            chunk = resp.read(_INTAKE_READ_CAP + 1)
            intake["bytes_read"] = min(len(chunk), _INTAKE_READ_CAP)
            intake["truncated"] = len(chunk) > _INTAKE_READ_CAP
        ok = True
        t["status"] = "completed"
        t["intake"] = intake
    except HTTPError as exc:
        intake["http_status"] = int(exc.code)
        reason = exc.reason
        intake["error"] = (
            (reason[:200] if isinstance(reason, str) else str(reason))[:200]
            if reason
            else str(exc)[:200]
        )
        t["status"] = "failed"
        t["intake"] = intake
    except (URLError, OSError, TimeoutError, ValueError) as exc:
        intake["error"] = str(exc)[:500]
        t["status"] = "failed"
        t["intake"] = intake
    try:
        record_url_intake(
            task_id=task_id,
            creator_id=creator_id,
            url=url,
            user_id=user_id,
            intake=intake,
            ok=ok,
        )
    except Exception:
        log.exception("record_url_intake failed")


def _agent_card_payload() -> dict[str, Any]:
    return {
        "name": "likeness-monitor-agent",
        "description": (
            "Detects whether online media may match a creator's approved "
            "facial/voice assets."
        ),
        "version": "0.1.0",
        "capabilities": [
            "url_intake",
            "media_frame_extraction",
            "face_embedding_match",
            "license_rule_check",
            "evidence_package_generation",
        ],
        "endpoints": {"tasks": "/tasks"},
    }


@app.get("/.well-known/agent.json")
def agent_card() -> dict[str, Any]:
    return _agent_card_payload()


@app.get("/.well-known/agent-card.json")
def agent_card_a2a() -> dict[str, Any]:
    """A2A-style card path (optional for K8s discovery tools)."""
    return _agent_card_payload()


@app.post("/tasks")
def create_task(task: MonitorTask, background_tasks: BackgroundTasks) -> dict[str, Any]:
    task_id = str(uuid.uuid4())
    body = {
        "task_id": task_id,
        "creator_id": task.creator_id,
        "url": task.url,
        "status": "queued",
    }
    _tasks[task_id] = body
    sb = get_supabase()
    if sb is None:
        body["supabase"] = "skipped_missing_env"
        body["supabase_hint"] = (
            "Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in muhr_agents/.env "
            "(repo root) and restart uvicorn."
        )
    else:
        try:
            record_task_queued(
                task_id=task_id,
                creator_id=task.creator_id,
                url=task.url,
                user_id=task.user_id,
            )
            body["supabase"] = "insert_ok"
        except Exception as exc:  # noqa: BLE001 — surface to caller for local dev
            log.exception("agent_events insert failed")
            body["supabase"] = "insert_failed"
            body["supabase_error"] = str(exc)[:500]
    background_tasks.add_task(
        _run_url_intake,
        task_id,
        task.creator_id,
        task.url,
        task.user_id,
    )
    return body


@app.get("/tasks/{task_id}")
def get_task(task_id: str) -> dict[str, Any]:
    if task_id not in _tasks:
        return {"task_id": task_id, "status": "not_found"}
    return _tasks[task_id]
