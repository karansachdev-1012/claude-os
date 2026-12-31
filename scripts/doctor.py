"""claude-os doctor: reports setup health. Stdlib only. `--json` for machine output."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT = Path(os.environ.get("CLAUDE_OS_ROOT", Path(__file__).resolve().parent.parent))
HOME = Path.home()
CLAUDE_DIR = Path(os.environ.get("CLAUDE_CONFIG_DIR", HOME / ".claude"))
SETTINGS = CLAUDE_DIR / "settings.json"


def ver(cmd: list[str]) -> str | None:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20, shell=False)
        return (out.stdout or out.stderr).strip().splitlines()[0] if (out.stdout or out.stderr).strip() else None
    except Exception:
        return None


def semver_ok(s: str | None, minimum: str) -> bool:
    if not s:
        return False
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", s)
    if not m:
        return False
    have = tuple(int(x or 0) for x in m.groups())
    need = tuple(int(x) for x in minimum.split("."))
    return have >= need + (0,) * (3 - len(need))


def exe(name: str) -> str | None:
    return shutil.which(name) or shutil.which(name + ".exe") or shutil.which(name + ".cmd")


def installed_plugins() -> list[str] | None:
    c = exe("claude")
    if not c:
        return None
    try:
        out = subprocess.run([c, "plugin", "list"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        txt = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", out.stdout + out.stderr)
        names = re.findall(r"\b([A-Za-z0-9_.\-]+)@([A-Za-z0-9_.\-]+)\b", txt)
        return sorted({n for n, _m in names if n not in ("synced",)})
    except Exception:
        return None


def hooks_wired() -> dict:
    res = {"settings_exists": SETTINGS.exists(), "events": {}}
    if not SETTINGS.exists():
        return res
    try:
        s = json.loads(SETTINGS.read_text(encoding="utf-8"))
    except Exception as e:
        res["error"] = f"settings.json unreadable: {e}"
        return res
    hooks = s.get("hooks", {})
    for ev, script in (("PreToolUse", "guard.py"), ("PostToolUse", "audit_log.py"),
                       ("UserPromptSubmit", "prompt_router.py"), ("SessionStart", "session_start.py"),
                       ("Stop", "stop_check.py")):
        found = any(script in json.dumps(h) for h in hooks.get(ev, []))
        res["events"][ev] = found
    return res


def main() -> None:
    manifest = json.loads((ROOT / "plugins.json").read_text(encoding="utf-8"))
    report = {"root": str(ROOT), "claude_dir": str(CLAUDE_DIR), "checks": []}

    def add(name, ok, detail="", warn=False):
        report["checks"].append({"name": name, "ok": bool(ok), "warn": warn, "detail": detail})

    node = ver(["node", "--version"]) if exe("node") else None
    add("Node.js >= " + manifest["node_min"], semver_ok(node, manifest["node_min"]), node or "not found")
    py = sys.version.split()[0]
    add("Python >= " + manifest["python_min"], semver_ok(py, manifest["python_min"]), py)
    add("git on PATH", bool(exe("git")), exe("git") or "not found")
    add("claude CLI on PATH", bool(exe("claude")), ver(["claude", "--version"]) if exe("claude") else "not found")
    add("ffmpeg on PATH (shorts-studio)", bool(exe("ffmpeg")), exe("ffmpeg") or "not found", warn=True)

    # user-level wiring
    user_md = CLAUDE_DIR / "CLAUDE.md"
    add("~/.claude/CLAUDE.md imports claude-os", user_md.exists() and "claude-os" in user_md.read_text(encoding="utf-8", errors="ignore"),
        str(user_md))
    for sub in ("skills", "agents", "rules"):
        p = CLAUDE_DIR / sub
        names = os.listdir(ROOT / sub) if (ROOT / sub).exists() else []
        linked = p.exists() and any((p / x).exists() or (p / f"claude-os-{x}").exists() for x in names)
        add(f"~/.claude/{sub} has claude-os entries", linked, str(p))
    hw = hooks_wired()
    for ev, ok in hw.get("events", {}).items():
        add(f"hook wired: {ev}", ok, str(SETTINGS))
    if hw.get("error"):
        add("settings.json parse", False, hw["error"])

    plugs = installed_plugins()
    report["installed_plugins"] = plugs
    if plugs is None:
        add("plugin listing (claude plugin list)", False, "could not run or parse; plugin checks below are unknown")
    for p in manifest["plugins"]:
        if p.get("kind") in ("pip", "script", "mcp"):
            if p["id"] == "scrapling":
                ok = exe("scrapling") is not None
                add("scrapling installed", ok, exe("scrapling") or "not found", warn=True)
            elif p["id"] == "context7":
                cfg = Path.home() / ".claude.json"
                ok = cfg.exists() and "context7" in cfg.read_text(encoding="utf-8", errors="ignore")
                add("context7 MCP configured (user scope)", ok, str(cfg), warn=True)
            elif p["id"] == "shorts-studio":
                ok = (CLAUDE_DIR / "skills" / "captions").exists() or (CLAUDE_DIR / "skills" / "cartoon-3d-short").exists()
                add("shorts-studio skills present", ok, str(CLAUDE_DIR / "skills"), warn=True)
            continue
        if plugs is None:
            add(f"plugin: {p['id']}", False, "unknown (listing failed)", warn=True)
        else:
            # match loosely: 21st plugin may register under another name
            aliases = {"21st": ("21st", "21st-dev", "claude-code-plugin")}
            wanted = aliases.get(p["id"], (p["id"],))
            ok = any(name == w or name.startswith(w) for name in plugs for w in wanted)
            add(f"plugin: {p['id']}", ok, "installed" if ok else p["install"], warn=(p.get("name_confidence") == "medium"))

    pending = sorted((ROOT / "memory" / "proposals").glob("*.md")) if (ROOT / "memory" / "proposals").exists() else []
    add("pending /evolve proposals", not pending, ", ".join(x.name for x in pending) or "none", warn=True)

    # persist for diffing
    try:
        st = ROOT / "memory" / "state"; st.mkdir(parents=True, exist_ok=True)
        (st / "last-doctor.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    except Exception:
        pass

    if "--json" in sys.argv:
        print(json.dumps(report, indent=1)); return
    bad = 0
    for c in report["checks"]:
        mark = "OK " if c["ok"] else ("WARN" if c["warn"] else "FAIL")
        if not c["ok"] and not c["warn"]:
            bad += 1
        print(f"[{mark}] {c['name']}: {c['detail']}")
    print("\nHEALTHY" if bad == 0 else f"\nNEEDS ATTENTION: {bad} failing check(s)")


if __name__ == "__main__":
    main()
