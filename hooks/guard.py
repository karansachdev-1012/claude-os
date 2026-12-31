"""PreToolUse guard: blocks secret leaks, destructive git, dangerous shell, prod hosts.

Fails OPEN on its own errors (never blocks because the hook crashed), but logs the error.
Exit 2 + stderr = block. Exit 0 = no objection (normal permission flow continues).
"""
from __future__ import annotations

import os
import re
import sys

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _common import read_input, block, audit, now_iso, ROOT

# --- patterns -----------------------------------------------------------------
SECRET_VALUE = re.compile(
    r"(AKIA[0-9A-Z]{16}"                      # AWS access key id
    r"|ghp_[A-Za-z0-9]{36}"                    # GitHub PAT
    r"|sk-[A-Za-z0-9]{20,}"                    # OpenAI-style
    r"|sk-ant-[A-Za-z0-9\-_]{20,}"             # Anthropic
    r"|xox[baprs]-[A-Za-z0-9\-]{10,}"          # Slack
    r"|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
    r"|(?i:(?:password|passwd|pwd|secret|token|api[_-]?key)\s*[:=]\s*['\"][^'\"\s]{8,}['\"])"
    r"|(?i:AccountKey=[A-Za-z0-9+/=]{40,})"     # Azure storage
    r"|(?i:SharedAccessSignature=sv=)"
    r")"
)
PROTECTED_FILES = re.compile(
    r"(^|[\\/])(\.env(?!\.(example|sample|template)$)(\.[^\\/]*)?|.*\.pem|.*\.key|id_rsa.*|.*credentials.*\.json|secrets?\.ya?ml)$", re.I)

# Where a command can start, so a word inside an option (--rm) or a message does not count.
# Each newline is a start, so the space after one stops at the next; \s* there rescans blank lines.
CMD = (r"(?:^|[;&|({\n]|\s-c\w*\s+[\"']?|\bcmd(?:\.exe)?\s+//?c\s+[\"']?"
       r"|\b(?:powershell|pwsh)(?:\.exe)?\s+(?:-\w+\s+(?:\w+\s+)?){0,10}[\"']?|\bssh\s+\S+\s+[\"']?"
       r"|\b(?:docker|podman|kubectl)\s+exec\s+(?:-\S+\s+){0,10}\S+\s+(?:--\s+)?"
       r"|\bxargs(?:\s+-\S+(?:\s+(?:\d+|\{\}|%))?){0,10}\s+|\bsudo(?:\s+-\S+(?:\s+\w+)?){0,5}\s+"
       r"|\b(?:time|nohup|command|wsl|exec|then|do|else|git)\s+|(?<![\w-])[A-Za-z_]\w{0,50}=\S{0,200}\s+)[^\S\n]*(?:/[^\s;|&]{0,100}/)?")
# The rest of that command. A backtick continues a PowerShell line; the limit keeps long input fast.
ARGS = r"(?:[^|;&\n]|>&|`\r?\n){0,500}?"
GIT = r"\bgit(?:\s+-[cC]\s+(?:\"[^\"]*\"|'[^']*'|[^\s\"']\S*))*\s+"
DELETE = r"(?:Remove-Item|rm|ri|del|erase|rd|rmdir)\b"

DESTRUCTIVE_SHELL = [
    (re.compile(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f|\brm\s+-[a-zA-Z]*f[a-zA-Z]*r"), "rm -rf"),
    (re.compile(r"(?<![\w-])rm\s+(?=(?:-\S+\s+){0,6}-(?:v?rv?|re\w*|-recursive)(?![\w-]))"
                r"(?=(?:-\S+\s+){0,6}-(?:v?fv?|fo\w*|-force)(?![\w-]))", re.I), "rm -r -f"),
    (re.compile(r"\bRemove-Item\b(?=.{0,1000}-Recurse)(?=.{0,1000}-Force)", re.I), "Remove-Item -Recurse -Force"),
    (re.compile(rf"{CMD}{DELETE}(?={ARGS}\s-r(?:e\w*)?\b)(?={ARGS}\s-f(?:o\w*)?\b)", re.I), "recursive forced delete"),
    (re.compile(rf"\b(?:Get-ChildItem|gci|dir|ls)\b(?={ARGS}\s-r(?:e\w*)?\b){ARGS}\|\s*{DELETE}{ARGS}\s-f(?:o\w*)?\b", re.I), "recursive forced delete"),
    (re.compile(rf"\brmdir\s+/s|{CMD}(?:rmdir|rd)\b{ARGS}\s//?s\b", re.I), "rmdir /s"),
    (re.compile(rf"\bdel\s+/[fq]|{CMD}(?:del|erase)\b{ARGS}\s//?[fsq]\b", re.I), "del /f /s /q"),
    (re.compile(rf"{GIT}push\b{ARGS}\s[\"']?(?:--force|-[a-zA-Z]*f[a-zA-Z]*|\+[\w/]\S*)(?![\w-])"), "git push --force"),
    (re.compile(rf"{GIT}reset\s+--hard"), "git reset --hard"),
    (re.compile(rf"{GIT}clean\s+-[a-zA-Z]*f"), "git clean -f"),
    (re.compile(rf"{GIT}branch\s+-D\b"), "git branch -D"),
    (re.compile(rf"{GIT}checkout\s+--\s+\."), "git checkout -- ."),
    (re.compile(r"\bDROP\s+(TABLE|SCHEMA|DATABASE|CATALOG)\b", re.I), "DROP TABLE/SCHEMA/DATABASE"),
    (re.compile(r"\bTRUNCATE\s+TABLE\b", re.I), "TRUNCATE TABLE"),
    (re.compile(r"\bformat\s+[a-z]:", re.I), "format drive"),
    (re.compile(r"\bdiskpart\b|\bFormat-Volume\b|\bClear-Disk\b", re.I), "disk wipe"),
    (re.compile(r"\b(?:curl|wget)\b[^|]{0,2000}\|\s*(?:sudo\s+)?(?:ba|z)?sh\b|\|\s*iex\b|Invoke-Expression"
                rf"|(?:{CMD}|=\s*)iex\s*[(\"'$&]"
                r"|\[scriptblock\]::Create\b.{0,200}\b(?:irm|iwr|Invoke-RestMethod|Invoke-WebRequest|DownloadString)\b", re.I), "pipe-to-shell install"),
]

# Commands that print stored credentials into the transcript, or carry a literal secret value.
PS_ENV = r"(?:Get-ChildItem|gci|dir|ls|Get-Item|gi)\s+(?:-Path\s+)?env:[\\/*]*"
LEAKY_COMMANDS = [
    (re.compile(r"\bclaude\s+mcp\s+(list|get)\b"), "claude mcp list/get prints stored MCP credentials into the session"),
    (re.compile(r"--(api[-_]?key|token|password|secret)[=\s]+(?!\$env:|\$\{?[A-Z_]|%[A-Z_]+%)['\"]?[A-Za-z0-9_\-]{12,}", re.I),
     "a literal secret value on the command line (use an environment variable reference instead)"),
    (re.compile(rf"\b(?:printenv|{PS_ENV}|(?<!venv )(?<!ls )(?<!cd )(?<!mkdir )(?<!grep )(?<!rg )(?<!which )(?<!command -v )(?<!venv \.)env)\s*$"
                rf"|(?:\b{PS_ENV}|{CMD}(?<!rg -c )(?<!grep -c )(?:env|printenv))\s*\|\s*(?:sort|less|more|cat|head|tail|tee|ft|fl|Sort-Object|Format-\w+|Out-\w+)\b", re.I),
     "dumping the whole environment exposes keys"),
    (re.compile(r"\b(?:cat|gc|Get-Content)\b[^|]{0,2000}\.claude\.json|" + CMD + r"type\s+\S*\.claude\.json", re.I), "printing .claude.json exposes MCP credentials"),
]

# Hosts/keywords that mean production. Extend in projects.json later if needed.
PROD_MARKERS = re.compile(r"(?i)\b(prod|production|prd)[\w\-\.]*\.(databricks|azuredatabricks|snowflakecomputing|redshift|rds|windows\.net|amazonaws)\.", re.I)

OVERRIDE_ENV = "CLAUDE_OS_ALLOW_DESTRUCTIVE"   # set to 1 for one session when the user explicitly asks


def main() -> None:
    data = read_input()
    tool = data.get("tool_name", "")
    ti = data.get("tool_input", {}) or {}
    sid = data.get("session_id", "")

    try:
        if tool in ("Bash", "PowerShell"):
            cmd = str(ti.get("command", ""))
            check_shell(cmd, sid)
        elif tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
            path = str(ti.get("file_path") or ti.get("notebook_path") or "")
            content = str(ti.get("content") or ti.get("new_string") or ti.get("new_source") or "")
            check_write(path, content, sid)
    except SystemExit:
        raise
    except Exception as e:  # fail open, but record it
        audit({"ts": now_iso(), "hook": "guard", "error": repr(e), "session": sid})
    sys.exit(0)


def check_shell(cmd: str, sid: str) -> None:
    if SECRET_VALUE.search(cmd):
        audit({"ts": now_iso(), "hook": "guard", "blocked": "secret-in-command", "session": sid})
        block("BLOCKED by claude-os guard: the command contains what looks like a secret. "
              "Use an environment variable or the secret store; never put secrets on the command line.")
    for rx, label in DESTRUCTIVE_SHELL:
        if rx.search(cmd):
            if os.environ.get(OVERRIDE_ENV) == "1":
                audit({"ts": now_iso(), "hook": "guard", "allowed_override": label, "cmd": cmd[:300], "session": sid})
                break  # the credential and production checks below still apply
            audit({"ts": now_iso(), "hook": "guard", "blocked": label, "cmd": cmd[:300], "session": sid})
            block(f"BLOCKED by claude-os guard: '{label}' is destructive. Ask the user explicitly. "
                  f"If they confirm in this session, re-run Claude Code with {OVERRIDE_ENV}=1, "
                  "or do the safer equivalent (move to _trash/, git stash, --force-with-lease).")
    for rx, why in LEAKY_COMMANDS:
        if rx.search(cmd):
            audit({"ts": now_iso(), "hook": "guard", "blocked": "credential-leak", "cmd": cmd[:120], "session": sid})
            block(f"BLOCKED by claude-os guard: {why}. Check configuration by file names or key presence only; "
                  "never echo secret values into the session.")
    if PROD_MARKERS.search(cmd):
        audit({"ts": now_iso(), "hook": "guard", "blocked": "prod-host", "cmd": cmd[:300], "session": sid})
        block("BLOCKED by claude-os guard: this touches a production host. "
              "Production connections need an explicit, same-session go-ahead and a dry run first.")


def check_write(path: str, content: str, sid: str) -> None:
    if PROTECTED_FILES.search(path):
        audit({"ts": now_iso(), "hook": "guard", "blocked": "protected-file", "path": path, "session": sid})
        block(f"BLOCKED by claude-os guard: '{path}' is a secrets/credentials file. "
              "Write a `.env.example` with placeholder values instead, and tell the user which real values to set.")
    if SECRET_VALUE.search(content):
        audit({"ts": now_iso(), "hook": "guard", "blocked": "secret-in-content", "path": path, "session": sid})
        block("BLOCKED by claude-os guard: the content contains what looks like a real secret or private key. "
              "Replace with a placeholder and read the real value from the environment.")


if __name__ == "__main__":
    main()
