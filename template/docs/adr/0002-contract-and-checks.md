# ADR 0002 — Shared API contract and reproducible checks

- **Status:** Accepted
- **Date:** __CREATED_DATE__

## Context

The generator resolves dependencies for a new project. Subsequent checkouts need the same packages and API types.

## Decision

Commit both application lockfiles and the TypeScript schema. Use openapi-fetch with generated paths, including documented error responses. Check schema drift and migration state in CI. Use Vitest for UI states and Playwright against nginx for an integration check.

SQLite stores UTC without offsets. The timestamp type normalizes aware inputs to UTC and restores UTC on read.

## Consequences

Regenerate the schema after API changes. Review lockfile diffs on upgrades. Browser binaries are only needed for the smoke test.
