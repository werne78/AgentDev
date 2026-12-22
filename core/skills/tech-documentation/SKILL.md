---
name: tech-documentation
description: >-
  Writes and verifies project documentation including README.md, Keep-a-Changelog CHANGELOG.md,
  Mermaid architecture diagrams, and operational runbooks against the actual codebase.
  Use during Phase 6 (Documentation & Release Readiness).
---

# Technical Documentation & Release Readiness

## Workflow
1. Read `docs/prd.md`, `docs/architecture.md`, `docs/test-report.md`, `docs/security-report.md`, and inspect actual project configuration files (`package.json`, `pyproject.toml`, `.env.example`, etc.).
2. Update or create `README.md` covering:
   - Concise project summary & feature list
   - Prerequisites and exact setup/installation steps
   - Configuration / environment variables (without real secrets)
   - Verified commands to run, test, lint, and build
   - Architecture overview (with a clean Mermaid diagram)
3. Update `CHANGELOG.md` using **Keep a Changelog** format (`Added`, `Changed`, `Fixed`, `Security`).
4. Cross-check every documented file path, CLI flag, and endpoint against the actual repository — never document unimplemented behavior.
5. Run final check: `python core/scripts/gate_check.py --mode full --record-state`.
6. Mark phase complete:
   `python core/scripts/state_manager.py phase --id documentation --status completed --agent docs`
