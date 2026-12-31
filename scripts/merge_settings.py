"""Merge settings.fragment.json into ~/.claude/settings.json without clobbering.

Usage: python scripts/merge_settings.py <root-forward-slashes> [--uninstall]
- hooks: appends claude-os entries; removes previous claude-os entries first (idempotent).
- env: sets CLAUDE_OS_ROOT.
- permissions.deny: union. The rules we add are recorded in claude-os-added-deny.json next to
  settings.json, so uninstall removes those and never a rule the user already had.
Backs up the existing file to settings.json.bak-<timestamp>.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

ROOT = sys.argv[1].replace("\\", "/") if len(sys.argv) > 1 else None
UNINSTALL = "--uninstall" in sys.argv
CLAUDE_DIR = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
SETTINGS = CLAUDE_DIR / "settings.json"
ADDED_DENY = CLAUDE_DIR / "claude-os-added-deny.json"
MARK = "claude-os/hooks/"


def is_ours(entry: dict) -> bool:
    return MARK in json.dumps(entry).replace("\\\\", "/").replace("\\", "/") or "/hooks/guard.py" in json.dumps(entry) \
        or any(s in json.dumps(entry) for s in ("audit_log.py", "prompt_router.py", "session_start.py", "stop_check.py"))


def main() -> None:
    if not ROOT and not UNINSTALL:
        sys.exit("usage: merge_settings.py <root> [--uninstall]")
    CLAUDE_DIR.mkdir(parents=True, exist_ok=True)
    current: dict = {}
    if SETTINGS.exists():
        txt = SETTINGS.read_text(encoding="utf-8")
        try:
            current = json.loads(txt) if txt.strip() else {}
        except json.JSONDecodeError as e:
            sys.exit(f"Refusing to touch {SETTINGS}: it is not valid JSON ({e}). Fix it first.")
        SETTINGS.with_name(f"settings.json.bak-{int(time.time())}").write_text(txt, encoding="utf-8")

    try:
        added = json.loads(ADDED_DENY.read_text(encoding="utf-8")) if ADDED_DENY.exists() else []
    except ValueError as e:
        sys.exit(f"Settings not changed: {ADDED_DENY} is not valid JSON ({e}). Fix it, or delete it and "
                 "remove claude-os's deny rules from settings.json by hand.")
    hooks = current.setdefault("hooks", {})
    # strip previous claude-os entries
    for ev in list(hooks.keys()):
        hooks[ev] = [h for h in hooks[ev] if not is_ours(h)]
        if not hooks[ev]:
            del hooks[ev]

    if not UNINSTALL:
        frag = json.loads((Path(ROOT) / "settings.fragment.json").read_text(encoding="utf-8").replace("__ROOT__", ROOT))
        for ev, entries in frag["hooks"].items():
            hooks.setdefault(ev, []).extend(entries)
        current.setdefault("env", {}).update(frag.get("env", {}))
        perms = current.setdefault("permissions", {})
        deny = perms.setdefault("deny", [])
        for d in frag.get("permissions", {}).get("deny", []):
            if d not in deny:
                deny.append(d)
                added.append(d)
        if added:
            ADDED_DENY.write_text(json.dumps(added, indent=2), encoding="utf-8")
    else:
        current.get("env", {}).pop("CLAUDE_OS_ROOT", None)
        perms = current.get("permissions", {})
        if added:
            perms["deny"] = [d for d in perms.get("deny", []) if d not in added]
        elif perms.get("deny"):
            print("No record of which deny rules claude-os added, so permissions.deny was left as is. Review it by hand.")

    SETTINGS.write_text(json.dumps(current, indent=2), encoding="utf-8")
    if UNINSTALL:
        ADDED_DENY.unlink(missing_ok=True)
    print(f"{'Removed claude-os from' if UNINSTALL else 'Merged claude-os into'} {SETTINGS}")


if __name__ == "__main__":
    main()
