---
name: databricks-lakehouse
description: House rules and checklists for Databricks / Spark / Delta / Unity Catalog / Azure Data Factory work. Load first for any data-lane task (pipelines, DDL, jobs, dbt, ADF). Holds house conventions, not generic Spark tutorials.
---

# databricks-lakehouse — house rules

If the project has its own `CLAUDE.md` or `.claude/skills/`, read those first; they hold the
detailed, repo-specific knowledge (catalog names, conventions, gotchas). This skill is the short version that applies everywhere.

## Read real metadata, never guess it
If the project has the Databricks managed MCP configured (`/mcp` lists it), use it for
`DESCRIBE`, `SHOW TABLES`, schema and lineage questions before writing any SQL or merge.
If it is not configured, say so and ask for a DDL file or a metadata export; do not infer
column names from conventions. Setting it up is per workspace (OAuth; see
`plugins.json` → `per_project_libraries.databricks-managed-mcp`), and the guard hook still
blocks anything with `prod` in the host.

## Before touching anything
- Confirm workspace and catalog you are targeting. Anything with `prod`/`prd` in the host
  or catalog name is blocked by the guard hook until the user says otherwise in this session.
- Identify the table grain, keys, and consumers from DDL or metadata, not from names.
- Check for a `databricks.yml` (Asset Bundles) — if present, changes go through the bundle,
  not ad-hoc UI edits.

## Conventions
- Medallion: `bronze` (raw, append-only, source schema + ingest metadata) → `silver`
  (conformed, deduplicated, typed, SCD where needed) → `gold` (served, aggregated, contract).
- Every table: comment with grain + owner; `_ingested_at`, `_source_file`, `_run_id` columns
  in bronze/silver.
- Merges: `MERGE INTO` on a declared natural/business key; prove idempotency with a re-run
  test on a sample.
- Layout: liquid clustering for new tables when the runtime supports it, else partition on
  a low-cardinality date column; target 128 MB–1 GB files; schedule `OPTIMIZE`; `VACUUM`
  only with a retention decision written down.
- Compute: jobs compute for scheduled work, never all-purpose; photon on for SQL-heavy;
  autoscale min 1; spot where tolerable. Note DBU estimate in the runbook.
- Secrets: Databricks secret scopes / Key Vault-backed scopes. Never in notebooks.
- Unity Catalog: grants at schema level by group; PII columns masked with column masks or
  views; lineage checked after deploy.
- ADF: parameterised pipelines; linked services via Key Vault; one integration runtime per
  network boundary; activity count per pipeline under control (cost); retries with backoff
  on copy activities; `@utcnow()` watermarks stored in a control table, not in variables.
- dbt on Databricks: incremental models with `merge` strategy and `unique_key`; tests on
  every key and not-null on business columns; docs generated in CI.

## Quality gates (ship nothing without)
- Row count delta vs source within tolerance; key uniqueness; null rate on business
  columns; schema diff vs contract. Quarantine table for rejects.
- Run metadata written to a `_runs` table: run id, start/end, rows in/out, status.

## Verification steps for the data lane
1. Unit tests for transforms (pytest + local Spark or dbx `spark-connect`).
2. Dry run on a sample catalog/schema; compare counts.
3. `EXPLAIN` the heavy queries; look for shuffles and skew; note in runbook.
4. Hand DDL + plan to the **data-architect** agent, then diff + evidence to **verifier**.
5. `knowledge-sync`.

## Verify before you assert
Databricks/ADF features and syntax move quickly. For any feature, SQL syntax, limit, or
CLI flag you are not sure of, fetch the official docs (learn.microsoft.com/azure/databricks
or docs.databricks.com) in this session and cite the page. Mark anything else `[unverified]`.
