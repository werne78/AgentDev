---
name: tdd-slice-implementation
description: >-
  Enforces strict Red-Green-Refactor Test-Driven Development for small vertical slices (1-3 files)
  with deterministic gate verification. Use during Phase 3 (Implementation) for every feature slice or bug fix.
---

# TDD Vertical Slice Implementation (Iron Law)

## Iron Law
Never write production logic for a slice before a failing test proves the requirement is not yet met.

## Workflow (Per Slice)
1. Read only the focused context needed for the active slice:
   - Slice entry in `docs/architecture.md`
   - Relevant acceptance criteria in `docs/prd.md`
   - Relevant UI tokens/states in `docs/design-spec.md` (if UI slice)
   - Target files (1–3 files max)
2. Mark slice active:
   `python core/scripts/state_manager.py slice --id <SLICE_ID> --status in_progress --agent developer`
3. **RED:** Write automated unit/integration test(s) covering the slice's acceptance criteria and edge cases. Run the test runner and confirm the new test fails for the expected reason.
4. **GREEN:** Write the minimal, clean production code adhering to `docs/architecture.md` to make all tests pass.
5. **REFACTOR:** Clean up duplication, naming, and types while keeping all tests green.
6. **GATE CHECK:** Run `python core/scripts/gate_check.py --mode slice --record-state`.
   - If it fails, read the exact error output and fix iteratively (max 3 attempts).
   - If still failing after 3 attempts, mark slice `blocked` and escalate to `orchestrator`.
7. Mark slice done:
   `python core/scripts/state_manager.py slice --id <SLICE_ID> --status done --agent developer`

## Invariants
- Never disable linter rules or skip tests to force a green build.
- Keep changes strictly scoped to the assigned slice.
