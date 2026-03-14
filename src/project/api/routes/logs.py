from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter, Query
from pydantic import BaseModel

ROOT_DIR = Path(__file__).resolve().parents[4]
LOG_FILES = {
    "backbone": ROOT_DIR / "logs" / "kombee-execution.log",
    "restaurant": ROOT_DIR / "logs" / "restaurant-execution.log",
}


class LogEntry(BaseModel):
    line_number: int
    source: str
    log_file: str
    event: str | None = None
    timestamp_utc: str | None = None
    status: str | None = None
    request_id: str | None = None
    provider: str | None = None
    model_used: str | None = None
    total_tokens: int | None = None
    estimated_cost_usd: float | None = None
    preview: str | None = None
    payload: dict[str, Any]
    raw_line: str


class LogListResponse(BaseModel):
    source: str
    available: bool
    returned_entries: int
    total_available_entries: int
    log_files: dict[str, str]
    entries: list[LogEntry]


router = APIRouter(prefix="/api/v1/logs", tags=["logs"])


def _build_preview(payload: dict[str, Any], raw_line: str) -> str:
    for key in ("response_preview", "exception_message", "compiled_prompt_preview", "menu_preview", "user_prompt"):
        value = payload.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return raw_line.strip()


def _extract_total_tokens(payload: dict[str, Any]) -> int | None:
    token_usage = payload.get("token_usage")
    if isinstance(token_usage, dict):
        total_tokens = token_usage.get("total_tokens")
        if isinstance(total_tokens, (int, float)):
            return int(total_tokens)
    total_tokens = payload.get("total_tokens")
    if isinstance(total_tokens, (int, float)):
        return int(total_tokens)
    return None


def _extract_cost(payload: dict[str, Any]) -> float | None:
    cost = payload.get("estimated_cost_usd")
    if isinstance(cost, (int, float)):
        return float(cost)
    return None


def _parse_entry(source: str, log_path: Path, line_number: int, raw_line: str) -> LogEntry:
    try:
        payload = json.loads(raw_line)
        if not isinstance(payload, dict):
            payload = {"message": payload}
    except json.JSONDecodeError:
        payload = {"message": raw_line.strip()}

    inferred_source = payload.get("source") if isinstance(payload.get("source"), str) else source
    return LogEntry(
        line_number=line_number,
        source=inferred_source,
        log_file=str(log_path),
        event=payload.get("event"),
        timestamp_utc=payload.get("timestamp_utc"),
        status=payload.get("status"),
        request_id=payload.get("request_id"),
        provider=payload.get("provider"),
        model_used=payload.get("model_used"),
        total_tokens=_extract_total_tokens(payload),
        estimated_cost_usd=_extract_cost(payload),
        preview=_build_preview(payload, raw_line),
        payload=payload,
        raw_line=raw_line,
    )


def _sort_key(entry: LogEntry) -> tuple[str, int]:
    return (entry.timestamp_utc or "", entry.line_number)


@router.get("", response_model=LogListResponse)
async def list_logs(
    limit: int = Query(default=30, ge=1, le=200),
    source: Literal["all", "backbone", "restaurant"] = Query(default="all"),
    event: str | None = Query(default=None),
    status: str | None = Query(default=None),
    request_id: str | None = Query(default=None),
) -> LogListResponse:
    selected_sources = list(LOG_FILES.keys()) if source == "all" else [source]
    available = any(LOG_FILES[selected_source].exists() for selected_source in selected_sources)
    entries: list[LogEntry] = []

    for selected_source in selected_sources:
        log_path = LOG_FILES[selected_source]
        if not log_path.exists():
            continue
        for line_number, raw_line in enumerate(log_path.read_text(encoding="utf-8").splitlines(), start=1):
            stripped_line = raw_line.strip()
            if not stripped_line:
                continue
            entry = _parse_entry(selected_source, log_path, line_number, stripped_line)
            if event and entry.event != event:
                continue
            if status and entry.status != status:
                continue
            if request_id and entry.request_id != request_id:
                continue
            entries.append(entry)

    entries.sort(key=_sort_key, reverse=True)
    recent_entries = entries[:limit]
    return LogListResponse(
        source=source,
        available=available,
        returned_entries=len(recent_entries),
        total_available_entries=len(entries),
        log_files={name: str(path) for name, path in LOG_FILES.items() if source == "all" or name == source},
        entries=recent_entries,
    )
