# Spec: <Feature Name>

- **Status:** Draft | Approved | Implemented
- **Owner:**
- **Date:** YYYY-MM-DD

## 1. Goal

One short paragraph describing the user problem and desired outcome.

## 2. Non-Goals

Explicitly list what is out of scope to prevent over-engineering or unrelated refactors:
- ...

## 3. User Flows & Acceptance Criteria

Observable behaviors and edge cases:
- [ ] ...
- [ ] ...

## 4. Data Model & Migration

- **Tables / Columns / Constraints / Indexes:**
  - ...
- **Alembic Migration Notes:** (batch-safe for SQLite, backfill/defaults if any)

## 5. API Contract

Endpoints under `/api/v1/...`, request/response shapes, status codes, and streaming format (if applicable):

- `METHOD /api/v1/...`
  - Request:
  - Response (`200`):
  - Errors (`400` / `404` / `422` / ...):

## 6. Agent Design *(omit if not applicable)*

- **Model / Provider:**
- **Dependencies & Tools:**
- **Structured Output Schema:**
- **Error / Retry / Timeout Handling:**

## 7. Frontend & UI States

- **Routes / Components:**
- **States:** loading, empty, error, streaming/optimistic updates

## 8. Implementation Slices

Ordered, verifiable vertical slices:
1. Database models (`backend/src/__PACKAGE_NAME__/db/models/`) + Alembic revision (`just revision "..."`)
2. Repository / service / agent + API endpoint + `pytest` coverage
3. Frontend API client + UI + `pnpm typecheck` / `pnpm lint`

## 9. Verification Plan

- Automated tests to add (`backend/tests/...`):
  - ...
- Commands to run: `just check`, `just migrate`
- Manual smoke checks (if any):
  - ...
