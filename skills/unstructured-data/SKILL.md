---
name: unstructured-data
description: Working method for unstructured-data engineering — document parsing, OCR, chunking, enrichment, classification, embeddings and retrieval evaluation. Load for any task involving PDFs, Office docs, emails, images-of-text, chunking, RAG, or document pipelines.
---

# unstructured-data — method and checklists

Assume the user knows structured pipelines but is new to this domain. Explain the *why* of each
choice briefly, name the standard terms, and point to where they can read more (fetched, not
remembered).

## Mental model (map it onto medallion)
- **Bronze**: the original bytes + manifest (doc id, source, checksum, mime, size, received
  at). Immutable. Never parse in place.
- **Silver**: parsed representations — text with layout (blocks, pages, bbox), tables,
  images, metadata; one row per (doc, parser, parser_version). Keep offsets so every later
  field can point back to its evidence.
- **Gold**: enriched/served — chunks, embeddings, extracted fields, classifications, with
  provenance columns (doc id, page, char span, model + version, confidence, timestamp).
- Treat the parser and the model as *versions of a dependency*. A re-parse or re-embed is a
  new partition, diffable against the old one.

## Pipeline checklist
1. **Ingest**: dedupe by content hash; detect mime by sniffing, not extension; record
   encryption/password/corruption as a status, not an exception.
2. **Parse** (choose by document type; verify each tool's current API in its docs):
   PDF-native → layout-aware text extraction; scanned → OCR with per-word confidence;
   Office → native parsers; email → headers + body + attachments as child docs. On
   Databricks, check whether `ai_parse_document` fits before adding a library; record the
   decision.
3. **Normalize**: Unicode NFC, hyphenation repair, header/footer removal with evidence,
   reading order fixed from layout. Keep a "raw text" column too.
4. **Chunk**: start structure-aware (headings/sections/tables stay whole), then size-cap
   with overlap. Store `chunk_index`, `parent_section`, `char_start/end`, `page`. Never
   chunk before you have an evaluation set.
5. **Enrich/extract**: classification, entities, key fields. Store model name + version +
   prompt hash + confidence. Low confidence → human review queue, not silent acceptance.
6. **Embed/index**: embedding model + version column; one index per (model, chunking
   config). Hybrid (BM25 + vector) by default; rerank when precision matters.
7. **Serve**: every answer carries citations to chunk ids → page → span. If a system cannot
   show its evidence, it is not done.

## Evaluation before any change
- Build a small labelled set first (50–200 questions with gold chunks/answers). Metrics:
  recall@k / MRR for retrieval; exact match or rubric score for extraction; precision/recall
  per class for classification. Baseline, then change one thing (chunking, embeddings,
  reranker) at a time — use `spark-tune-loop` with the metric swapped in.
- Record every run in `docs/evals/<date>.md`. Regressions block merge.

## Data handling
- Client documents never leave the approved environment. No pasting content into
  third-party tools; no public LLM APIs unless the project explicitly allows them.
- PII: detect and tag at silver; mask in gold views; log access.

## Learning aids
When a term is new to the user (bbox, reading order, RAG, reranker, MRR, OCR confidence),
define it in one line the first time it appears in a deliverable.
