---
name: qa-verification
description: >-
  Executes comprehensive QA verification against PRD acceptance criteria, writes missing
  integration/E2E/edge-case tests, runs the deterministic gate runner, and outputs docs/test-report.md.
  Use during Phase 4 (QA & Code Review) or when verifying bug fixes.
---

# QA & Acceptance Verification

## Workflow
1. Read `docs/prd.md` (all `AC-*` items) and `core/templates/test-report.md`.
2. Build a traceability check mapping every Must-Have acceptance criterion to existing automated tests.
3. Write missing tests for uncovered acceptance criteria, boundary values, malformed inputs, and error paths.
4. Execute the full verification suite:
   `python core/scripts/gate_check.py --mode full --record-state`
5. Inspect real command outputs (exit codes, pass/fail counts). Never assume success without running the suite.
6. Write `docs/test-report.md` with exact commands, traceability matrix, and any defects (reproduction steps, expected vs. actual, file/line references).

## Gate Decision
- **PASS:** All Must-Have criteria covered, zero failing tests, `gate_check.py` exits `0`.
  Update phase: `python core/scripts/state_manager.py phase --id qa-review --status completed --agent qa`
- **FAIL:** Log findings and return concrete reproduction details to `developer` (max 3 retry loops).
