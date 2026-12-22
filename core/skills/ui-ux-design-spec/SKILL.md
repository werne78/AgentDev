---
name: ui-ux-design-spec
description: >-
  Produces a concrete UI/UX specification with user flows, CSS/Tailwind design tokens,
  component state matrices, and a WCAG 2.1 AA accessibility checklist.
  Use during Phase 2/3 when the project includes a user interface or web/desktop frontend.
---

# UI/UX Design Specification

## Workflow
1. Read `docs/prd.md` and `docs/architecture.md`.
2. If the project has **no UI** (e.g., pure CLI/API library), mark the phase skipped via `python core/scripts/state_manager.py phase --id ui-ux --status skipped --agent ui-ux --summary "No UI component in scope"` and stop.
3. Load `core/templates/design-spec.md`.
4. Produce `docs/design-spec.md` with:
   - User flows (Mermaid flowchart) and responsive screen layout rules (desktop & mobile).
   - Concrete **Design Tokens** (colors with WCAG AA contrast >= 4.5:1, typography, spacing, radii, semantic status colors).
   - Component matrix specifying every required state: `default`, `hover`, `focus`, `disabled`, `loading`, `empty`, `error`.
   - Completed WCAG 2.1 AA accessibility checklist (keyboard navigation, semantic landmarks, ARIA labels, form error handling).
5. Post-implementation (optional): When the frontend is runnable, verify visual hierarchy, overflow, and responsive behavior in a browser and log any UI defects for `developer`.

## Verification Gate
- `docs/design-spec.md` contains concrete tokens and component states with no vague styling instructions.
- Update `docs/project-state.json` via `python core/scripts/state_manager.py phase --id ui-ux --status completed --agent ui-ux`.
