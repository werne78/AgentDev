---
name: requirements-prd
description: >-
  Creates a spec-driven Product Requirements Document (PRD) with prioritized user stories,
  testable Given/When/Then acceptance criteria, NFRs, and explicit out-of-scope boundaries.
  Use during Phase 1 (Discovery & Requirements) when turning a project idea or change request into docs/prd.md.
---

# Requirements & PRD Authoring (Spec-Driven)

## Workflow
1. Read any existing project files, briefs, or prior `docs/prd.md`.
2. Load `core/templates/prd.md` as the mandatory structure.
3. Decompose the user's goal into:
   - Clear problem statement & measurable success criteria.
   - Target personas and core user journeys.
   - Numbered requirements (`REQ-001`, `REQ-002`, ...) grouped by priority (`Must`, `Should`, `Could`).
   - Objective **Given / When / Then** acceptance criteria (`AC-001.1`, ...) for every Must-Have requirement, including at least one negative/error case per critical flow.
   - Non-functional requirements (performance, security, privacy, accessibility).
   - Explicit **Out of Scope** list and documented autonomous assumptions.
4. Write the result to `docs/prd.md`.

## Verification Gate
Before completing Phase 1, verify:
- Zero "TBD" or ambiguous filler statements remain.
- Every Must-Have requirement has testable acceptance criteria that QA can turn into automated tests.
- Update `docs/project-state.json` via `python core/scripts/state_manager.py phase --id discovery --status completed --agent analyst`.
