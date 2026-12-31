"""PostToolUse: append every file edit / shell command to the audit trail and mark the
session as 'dirty' so the Stop hook can require knowledge-sync.

Never blocks. Always exits 0.
"""
from __future__ import annotations

import sys

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _common import read_input, audit, now_iso, load_state, save_state

TRACKED_WRITE = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
KB_MARKERS = ("knowledge", "docs/", "runbook", "DECISIONS.md", "README", "memory/")


def main() -> None:
    d = read_input()
    tool = d.get("tool_name", "")
    ti = d.get("tool_input", {}) or {}
    sid = d.get("session_id", "")
    cwd = d.get("cwd", "")

    entry = {"ts": now_iso(), "session": sid, "cwd": cwd, "tool": tool}
    if tool in TRACKED_WRITE:
        path = str(ti.get("file_path") or ti.get("notebook_path") or "")
        entry["path"] = path
        st = load_state(sid)
        files = set(st.get("edited", []))
        files.add(path)
        st["edited"] = sorted(files)
        # Editing the KB itself counts as syncing it.
        if any(m.lower() in path.lower() for m in KB_MARKERS):
            st["kb_synced"] = True
        save_state(sid, st)
    elif tool in ("Bash", "PowerShell"):
        cmd = str(ti.get("command", ""))
        import re as _re
        entry["cmd"] = _re.sub(r"(--(?:api[-_]?key|token|password|secret)[=\s]+)\S+", r"\1<redacted>", cmd)[:500]
        if "knowledge-sync" in cmd or "knowledge_sync" in cmd:
            st = load_state(sid); st["kb_synced"] = True; save_state(sid, st)
    elif tool == "Skill":
        name = str(ti.get("skill", ""))
        entry["skill"] = name
        if "knowledge-sync" in name:
            st = load_state(sid); st["kb_synced"] = True; save_state(sid, st)
    else:
        # Keep the log small: other tools are counted, not detailed.
        entry["summary"] = "tool call"
    audit(entry)
    sys.exit(0)


if __name__ == "__main__":
    main()
