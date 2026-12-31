"""Shared helpers for claude-os hooks. Python 3.9+, stdlib only."""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Windows consoles default to cp1252; hooks must never die on a non-ASCII character.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT = Path(os.environ.get("CLAUDE_OS_ROOT", Path(__file__).resolve().parent.parent))
MEMORY = ROOT / "memory"
AUDIT_DIR = MEMORY / "audit"
STATE_DIR = MEMORY / "state"
LESSONS = MEMORY / "lessons.md"


def read_input() -> dict:
    """Parse the JSON Claude Code sends on stdin. Never raise."""
    try:
        raw = sys.stdin.read()
        return json.loads(raw) if raw.strip() else {}
    except Exception:
        return {}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def session_state_path(session_id: str) -> Path:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    safe = "".join(c for c in (session_id or "unknown") if c.isalnum() or c in "-_")[:64]
    return STATE_DIR / f"{safe}.json"


def load_state(session_id: str) -> dict:
    p = session_state_path(session_id)
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except Exception:
        return {}


def save_state(session_id: str, state: dict) -> None:
    try:
        session_state_path(session_id).write_text(json.dumps(state, indent=1), encoding="utf-8")
    except Exception:
        pass


def audit(event: dict) -> None:
    """Append one JSON line to today's audit log."""
    try:
        AUDIT_DIR.mkdir(parents=True, exist_ok=True)
        day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        with (AUDIT_DIR / f"{day}.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")
    except Exception:
        pass


def block(reason: str) -> None:
    """Exit 2 with a reason on stderr: Claude Code blocks the action and shows Claude why."""
    sys.stderr.write(reason.strip() + "\n")
    sys.exit(2)


def allow_with_context(text: str, event_name: str) -> None:
    """Exit 0 and inject text into Claude's context (UserPromptSubmit / SessionStart)."""
    if event_name == "UserPromptSubmit":
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event_name,
                                                 "additionalContext": text}}))
    else:
        # SessionStart: plain stdout is added to context.
        print(text)
    sys.exit(0)
