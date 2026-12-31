"""Stop: refuse to end the turn if code/config was edited but the knowledge base was not
updated and the verifier was not run. Asks once; the second time it lets the session end
(stop_hook_active guards against loops).

Exit 2 + stderr = Claude continues working with the reason as feedback.
"""
from __future__ import annotations

import sys

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _common import read_input, load_state, save_state, block

CODE_EXT = (".py", ".sql", ".scala", ".ts", ".tsx", ".js", ".jsx", ".cs", ".yaml", ".yml",
            ".json", ".toml", ".tf", ".bicep", ".ps1", ".sh", ".ipynb")
IGNORE_IN_PATH = ("memory/", "memory\\", "/.claude/", "\\.claude\\", "test", "tests")


def main() -> None:
    d = read_input()
    sid = d.get("session_id", "")
    if d.get("stop_hook_active"):
        sys.exit(0)  # we already asked once this turn; do not loop
    st = load_state(sid)
    edited = [p for p in st.get("edited", []) if p.lower().endswith(CODE_EXT)
              and not any(x in p for x in IGNORE_IN_PATH)]
    if not edited:
        sys.exit(0)
    if st.get("nagged"):
        sys.exit(0)  # one reminder per session is enough
    missing = []
    if not st.get("kb_synced"):
        missing.append("knowledge-sync has not run (no docs/runbook/DECISIONS/README/memory file was updated)")
    st["nagged"] = True
    save_state(sid, st)
    if missing:
        block("claude-os Stop check: code/config was edited this session (" + ", ".join(edited[:5]) +
              (" …" if len(edited) > 5 else "") + ") but: " + "; ".join(missing) +
              ". Before finishing: (1) hand the diff + evidence to the verifier agent, "
              "(2) run /knowledge-sync so the change is recorded, (3) then finish with one line on what was verified. "
              "If this was throwaway work, say so explicitly and finish.")
    sys.exit(0)


if __name__ == "__main__":
    main()
