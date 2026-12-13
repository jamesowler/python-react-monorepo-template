# Spec: Repeatable setup and verification

- **Status:** Implemented
- **Date:** 2026-12-12

## 1. Goal
A freshly generated project should install, pass checks, and show live API and database status through nginx.

## 2. Non-goals
Keep SQLite, two independent dependency environments and just. No new deployment service or application state framework.

## 3. User flows and acceptance criteria
- Generate with defaults, an import name override, optional AI or punctuation in display text.
- Fail on invalid inputs before creating a destination.
- Validate fresh dependency resolution in the generator and locked installs in each generated repository.

## 4. Data model and migration
Normalize timestamps to UTC on write and restore the offset on read. The template starts with no application tables.

## 5. API contract
GET /api/v1/health returns HealthResponse for 200 and 503. Keep network failures distinct from a database error.

## 6. Frontend and UI states
Show loading, healthy, degraded and unavailable states. Generate the client types from FastAPI.

## 7. Implementation slices
1. Validate and encode inputs, fix packaging and align tool versions.
2. Add database and API tests, typed client and component tests.
3. Verify migrations, builds, the production proxy and browser behavior in CI.

## 8. Verification
Run generator tests, render a project, run just check, build a wheel and run Playwright against the production stack.
