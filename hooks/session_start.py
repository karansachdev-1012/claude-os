"""SessionStart: inject the lessons that matter, the project context, and setup health.

Plain stdout is added to Claude's context. Keep it under ~60 lines. Never fails the session.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _common import read_input, ROOT, LESSONS, MEMORY

MAX_LESSONS = 8


def top_lessons() -> list[str]:
    if not LESSONS.exists():
        return []
    out = []
    for line in LESSONS.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("- ") and not s.startswith("- [x]"):
            out.append(s[2:])
        if len(out) >= MAX_LESSONS:
            break
    return out


def project_for(cwd: str) -> dict | None:
    try:
        reg = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
    except Exception:
        return None
    cwd_n = cwd.replace("\\", "/").lower()
    for p in reg.get("projects", []):
        path = str(p.get("path", "")).replace("\\", "/").lower()
        if path and not path.startswith("unset") and cwd_n.startswith(path):
            return p
    return None


def health() -> list[str]:
    issues = []
    for exe, why in (("node", "Node.js (plugins, shorts-studio)"), ("python", "Python (hooks, scripts)"),
                     ("git", "git"), ("claude", "Claude Code CLI")):
        if not shutil.which(exe) and not shutil.which(exe + ".exe"):
            issues.append(f"{exe} not on PATH ({why})")
    proposals = MEMORY / "proposals"
    if proposals.exists():
        pending = [p.name for p in proposals.glob("*.md") if not p.name.endswith(".applied.md")]
        if pending:
            issues.append(f"{len(pending)} /evolve proposal(s) waiting for the user: {', '.join(pending[:3])}")
    return issues


def main() -> None:
    d = read_input()
    source = d.get("source", "startup")
    cwd = d.get("cwd", "")
    lines = ["<claude-os session context>"]
    if source == "compact":
        lines.append("Context was compacted. Re-read CLAUDE.md §1 Truth Protocol and §2 pipeline before continuing.")
    proj = project_for(cwd)
    if proj:
        lines.append(f"Project: {proj['name']} (id={proj['id']}, lane={proj.get('lane')}, stack={', '.join(proj.get('stack', []))})")
        if proj.get("client"):
            lines.append("Constraint: client work — no client data to third-party services; claude-mem must be disabled here.")
        if proj.get("local_only"):
            lines.append("Constraint: local_only — no external accounts, APIs, or cloud services.")
        if proj.get("notes"):
            lines.append(f"Notes: {proj['notes']}")
    else:
        lines.append("No registered project matches this folder. If this is one of your projects, run /project-onboard.")
    lessons = top_lessons()
    if lessons:
        lines.append("Lessons (do not repeat):")
        lines += [f"  - {l}" for l in lessons]
    h = health()
    if h:
        lines.append("Setup health:")
        lines += [f"  - {x}" for x in h]
    lines.append("Front door for any task: state `Lane: … · Skills: … · Verify: …` in your first reply. Use /task if unsure.")
    lines.append("</claude-os session context>")
    print("\n".join(lines))
    sys.exit(0)


if __name__ == "__main__":
    main()
