---
name: code-review-gate
description: >-
  Runs a multi-dimensional code review checking PRD scope fit, architectural alignment,
  type safety, maintainability, and error handling before release.
  Use during Phase 4 (QA & Code Review) alongside qa-verification.
---

# Multi-Dimensional Code Review Gate

## Review Lenses
Inspect the git diff or implemented modules across five explicit lenses:
1. **Scope Fit:** Does the implementation satisfy `docs/prd.md` without unrequested scope creep?
2. **Architecture Alignment:** Are module boundaries, interfaces, and data contracts from `docs/architecture.md` respected without circular dependencies?
3. **Correctness & Edge Cases:** Are null/empty states, timeouts, partial failures, and error paths handled cleanly?
4. **Maintainability:** Are functions concise, cohesive, well-typed, and free of dead code or magic constants?
5. **Performance & Resource Safety:** No obvious N+1 queries, unbounded memory growth, or leaked file/network handles.

## Output Format
List findings strictly ordered by severity (`Blocker`, `Major`, `Minor`, `Nit`) with exact `file:line` references and concrete fixes.
- If any `Blocker` or `Major` finding exists, return the list to `developer` for remediation and re-review (max 3 retries).
