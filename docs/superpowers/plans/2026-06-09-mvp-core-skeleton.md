# MVP Core Skeleton Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first runnable ibanker-ai skeleton with CLI ingestion, SQLite storage, local search answer generation, digest generation, and a minimal stdlib web UI.

**Architecture:** Use a small Python package under `src/ibanker_ai`. Keep the first increment dependency-light so it runs on the user's M2 8GB Mac without network installs. External LLM, ASR, B站 download, and market data are explicit extension points after the local core is stable.

**Tech Stack:** Python 3.11+, stdlib `argparse`, `sqlite3`, `http.server`, `unittest`; optional PDF extraction via `pypdf` when installed.

---

## File Structure

- `pyproject.toml`: package metadata and `ra` CLI entry point.
- `README.md`: first-run commands and MVP scope.
- `src/ibanker_ai/models.py`: dataclasses shared across the app.
- `src/ibanker_ai/storage.py`: SQLite schema, document persistence, text search.
- `src/ibanker_ai/ingest.py`: text/PDF/transcript ingestion helpers.
- `src/ibanker_ai/query.py`: citation-backed local answer generation.
- `src/ibanker_ai/digest.py`: daily opportunity/risk digest generation.
- `src/ibanker_ai/cli.py`: command-line interface.
- `src/ibanker_ai/web.py`: minimal local web UI.
- `tests/`: stdlib unittest coverage for the core behavior.

## Task 1: Project Package And Models

**Files:**
- Create: `pyproject.toml`
- Create: `src/ibanker_ai/__init__.py`
- Create: `src/ibanker_ai/models.py`
- Create: `tests/test_models.py`

- [x] Step 1: Write failing dataclass tests in `tests/test_models.py`.
- [x] Step 2: Run `python -m unittest tests.test_models -v` and verify import failure.
- [x] Step 3: Add package metadata and shared dataclasses.
- [x] Step 4: Run `python -m unittest tests.test_models -v` and verify pass.

## Task 2: SQLite Storage

**Files:**
- Create: `src/ibanker_ai/storage.py`
- Create: `tests/test_storage.py`

- [x] Step 1: Write failing tests for adding, listing, and searching documents.
- [x] Step 2: Run `python -m unittest tests.test_storage -v` and verify failure.
- [x] Step 3: Implement SQLite schema and storage methods.
- [x] Step 4: Run `python -m unittest tests.test_storage -v` and verify pass.

## Task 3: Ingestion Helpers

**Files:**
- Create: `src/ibanker_ai/ingest.py`
- Create: `tests/test_ingest.py`

- [x] Step 1: Write failing tests for text file ingestion and PDF optional fallback behavior.
- [x] Step 2: Run `python -m unittest tests.test_ingest -v` and verify failure.
- [x] Step 3: Implement text ingestion, transcript ingestion, and PDF extraction with clear missing-dependency error.
- [x] Step 4: Run `python -m unittest tests.test_ingest -v` and verify pass.

## Task 4: Local Query And Digest

**Files:**
- Create: `src/ibanker_ai/query.py`
- Create: `src/ibanker_ai/digest.py`
- Create: `tests/test_query_digest.py`

- [x] Step 1: Write failing tests for citation-backed answers and risk/opportunity digest items.
- [x] Step 2: Run `python -m unittest tests.test_query_digest -v` and verify failure.
- [x] Step 3: Implement local search answer generation and digest ranking.
- [x] Step 4: Run `python -m unittest tests.test_query_digest -v` and verify pass.

## Task 5: CLI And Minimal Web UI

**Files:**
- Create: `src/ibanker_ai/cli.py`
- Create: `src/ibanker_ai/web.py`
- Create: `tests/test_cli_web.py`
- Create: `README.md`

- [x] Step 1: Write failing tests for CLI help and web HTML rendering.
- [x] Step 2: Run `python -m unittest tests.test_cli_web -v` and verify failure.
- [x] Step 3: Implement CLI commands `ingest text`, `ingest transcript`, `ingest pdf`, `ask`, `digest`, and `web`.
- [x] Step 4: Implement minimal HTML rendering for home, ask result, and digest pages.
- [x] Step 5: Run `python -m unittest discover -v` and verify all tests pass.

## Self-Review

- Spec coverage: Sprint 1 covers command line, simple web, local ingestion, knowledge search, and digest generation. It leaves LLM API, ASR, B站 dynamic polling, market factors, and WeChat push for following increments.
- Placeholder scan: No placeholder task is required to implement this sprint.
- Type consistency: `Document`, `Citation`, `Answer`, and `DigestItem` are the shared nouns used across modules.
