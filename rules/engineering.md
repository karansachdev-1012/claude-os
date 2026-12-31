# Engineering rules

## Code
- Python: 3.11+, type hints, `ruff` clean, `pytest`. No bare `except`. Logging, not prints,
  in anything that runs unattended.
- SQL/Spark: explicit column lists, no `SELECT *` in production code; partition and
  z-order/cluster decisions written down in the knowledge base with the reason.
- Notebooks are for exploration. Anything scheduled lives in `.py` modules with tests.
- Config in files (`yaml`/`json`/`toml`), secrets in a secret store or env, never in code.
- Every new script gets: `--help`, a dry-run flag when it mutates anything, and a test.

## Git
- Branch per task, worktree for anything beyond a quick fix. Small commits, imperative
  messages, body says *why*.
- Never commit generated artifacts, data, or `.env`. `.gitignore` is part of the task.
- PR description: what, why, how verified, what was not verified.

## Installers and public releases
- Scripts that change user config: read and check every input before the first write, stop on
  any failed step, and undo only what the script recorded adding. Test install, re-install,
  uninstall, and a damaged config in a throwaway folder.
- Before a repo goes public: fresh history, a personal-data scan, a licence, and every claim
  about someone else's project checked at its source.

## Hook patterns
- Before changing a guard regex, add samples that must block, everyday commands that must pass, and
  long repetitive input (repeated options, quotes, blank lines) that must finish well under the hook timeout.
- Bound every repeat, and make alternatives inside a repeat unable to match the same text.
- Compare old and new patterns on past audit-log commands; explain every difference.

## Data engineering specifics
- Medallion by default (bronze raw → silver conformed → gold served). State the grain of
  every table in its DDL comment.
- Idempotent loads. Re-running a job must not duplicate rows. Prove it with a test.
- Cost is a requirement: note cluster size/DBUs or Glue DPUs and runtime in the runbook.
- Schema changes: additive first; destructive changes need a migration note and a checkpoint.
- Data quality checks (null rate, row count delta, key uniqueness) ship with every pipeline.

## Unstructured data
- Keep provenance: every chunk/field carries source doc id, page, byte offsets, parser
  version, timestamp.
- Separate parsing, enrichment, and serving layers; make the parser version a column so
  re-parses are diffable.
- Evaluate retrieval with a held-out set and a fixed metric before changing chunking or
  embeddings. Record the metric in the knowledge base.

## Documentation
- Every flow gets a runbook: purpose, inputs, outputs, schedule, failure modes, how to
  re-run, owner. HTML runbooks via the `docs-writer` agent; diagrams via `diagram-design`.
- Decisions go in `docs/DECISIONS.md` of the project as dated ADR-style entries.
