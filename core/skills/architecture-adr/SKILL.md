---
name: architecture-adr
description: >-
  Designs system architecture, selects proven tech stacks, defines data/API contracts,
  writes Architecture Decision Records (ADRs), and breaks work into atomic vertical slices.
  Use during Phase 2 (Architecture & Slices) after docs/prd.md is complete.
---

# Architecture & ADR Design

## Workflow
1. Read `docs/prd.md` thoroughly and inspect any existing codebase files or constraints.
2. Load `core/templates/architecture.md` and `core/templates/adr.md`.
3. Design the system prioritizing **simplicity, clear module boundaries, and zero circular dependencies**:
   - Choose a proven, well-supported tech stack and document tradeoffs in `docs/adrs/ADR-001-tech-stack.md`.
   - Define exact directory structure, module interfaces, data schemas, API contracts, and error-handling conventions in `docs/architecture.md`.
   - Identify trust boundaries for `security` (auth, external inputs, storage).
4. Decompose all Must-Have requirements into **atomic vertical slices** (`S1`, `S2`, ...):
   - Each slice must touch **1–3 files** (plus its test file) and deliver a verifiable increment — keeping context compact for local coding models (`qwen3.6`).
   - Register every slice in `docs/project-state.json` using `python core/scripts/state_manager.py slice --id S1 --title "..." --status pending --agent developer`.

## Verification Gate
Before completing Phase 2, verify:
- 100% of Must-Have requirements in `docs/prd.md` map to at least one slice.
- No circular module dependencies exist in the design.
- Update `docs/project-state.json` via `python core/scripts/state_manager.py phase --id architecture --status completed --agent architect`.
