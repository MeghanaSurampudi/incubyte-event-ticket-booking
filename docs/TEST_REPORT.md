# Test report

**Latest GitHub Actions result: PASS**  
**Run date:** 2026-12-13  
**Workflow:** [CI run #9 — commit 0d748611](https://github.com/MeghanaSurampudi/incubyte-event-ticket-booking/actions/runs/49087832521)

## Backend

- Environment: GitHub-hosted Ubuntu runner, Python 3.11.
- Command: `python -m pytest -q` (working directory: `backend/`).
- Result: **13 passed, 1 warning in 0.64s**.
- Warning: Starlette TestClient emits an AnyIO BlockingPortal deprecation warning; it did not fail the test run.

## Frontend production build

- Environment: GitHub-hosted Ubuntu runner, Node.js 20.
- Commands: `npm install` and `npm run build` (working directory: `frontend/`).
- Result: **Passed**.

## Scope and limitations

This is a CI verification on the commit linked above. The candidate should still clone the repository, run both commands locally, and manually verify browser flows. CI does not replace manual verification of authentication, booking, cancellation, and admin interactions.

## Manual verification

Record local browser/API checks, date, environment versions, and screenshots here after completing them. Add screenshots under `screenshots/`.
