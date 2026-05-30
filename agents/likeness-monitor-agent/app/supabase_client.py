"""Optional Supabase client for writing agent_events (service role on server only)."""

from __future__ import annotations

import os
from typing import Any, Optional

_client: Any = None


def _env(name: str) -> str:
    """Read env and strip wrapping quotes (common in .env files)."""
    raw = os.environ.get(name, "")
    if raw is None:
        return ""
    v = raw.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in ('"', "'"):
        v = v[1:-1].strip()
    return v


def get_supabase():
    """Return Supabase client or None if env is not configured."""
    global _client
    if _client is not None:
        return _client
    url = _env("SUPABASE_URL")
    key = _env("SUPABASE_SERVICE_ROLE_KEY")
    if not url or not key:
        return None
    from supabase import create_client

    _client = create_client(url, key)
    return _client


def record_task_queued(
    *,
    task_id: str,
    creator_id: str,
    url: str,
    user_id: Optional[str] = None,
) -> None:
    sb = get_supabase()
    if sb is None:
        return
    row: dict[str, Any] = {
        "task_id": task_id,
        "creator_id": creator_id,
        "agent_name": "likeness-monitor-agent",
        "event_type": "task_queued",
        "status": "queued",
        "title": "Likeness monitor task queued",
        "source_url": url,
        "payload": {"url": url, "task_id": task_id},
    }
    if user_id:
        row["user_id"] = user_id
    sb.table("agent_events").insert(row).execute()


def record_url_intake(
    *,
    task_id: str,
    creator_id: str,
    url: str,
    user_id: Optional[str],
    intake: dict[str, Any],
    ok: bool,
) -> None:
    """Second event after HTTP fetch of `url` (demo / MVP pipeline step)."""
    sb = get_supabase()
    if sb is None:
        return
    row: dict[str, Any] = {
        "task_id": task_id,
        "creator_id": creator_id,
        "agent_name": "likeness-monitor-agent",
        "event_type": "url_intake_complete" if ok else "url_intake_failed",
        "status": "completed" if ok else "failed",
        "title": (
            "URL fetched for likeness scan"
            if ok
            else "URL fetch failed (network or HTTP error)"
        ),
        "source_url": url,
        "payload": intake,
    }
    if user_id:
        row["user_id"] = user_id
    sb.table("agent_events").insert(row).execute()
