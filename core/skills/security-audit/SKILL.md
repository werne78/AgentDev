---
name: security-audit
description: >-
  Performs STRIDE threat modeling, OWASP Top 10 code review, automated secret scanning,
  and dependency vulnerability auditing, producing docs/security-report.md.
  Use during Phase 5 (Security Audit) or whenever auth, persistence, or external inputs change.
---

# Security Audit & Release Gate

## Workflow
1. Read `docs/architecture.md` and inspect all system boundaries (HTTP/API routes, auth/sessions, database queries, file I/O, shell execution, env/config handling).
2. Load `core/templates/security-report.md`.
3. Run deterministic security checks:
   `python core/scripts/gate_check.py --mode full --record-state`
   Review secret scan output and dependency audit results.
4. Perform manual code audit covering **OWASP Top 10**:
   - **Injection:** Parameterized SQL/queries, safe shell invocation (no unsanitized interpolation), XSS escaping.
   - **Broken Access Control & Auth:** Authorization enforced server-side on every protected resource, safe token/password handling.
   - **Sensitive Data Exposure:** No hardcoded keys/tokens, no secrets in logs or error stack traces.
   - **Input Validation & SSRF:** Strict schema validation at boundaries, safe URL/path handling (no path traversal).
   - **Security Headers & Config:** Safe CORS, secure cookie flags, least-privilege defaults.
5. Write `docs/security-report.md` with STRIDE summary and findings table (`Critical`, `High`, `Medium`, `Low`, `Info`) including exact `file:line` references and remediation steps.

## Gate Decision
- **PASS:** Automated secret scan & audit pass AND zero unresolved `Critical` or `High` findings.
  Update phase: `python core/scripts/state_manager.py phase --id security --status completed --agent security`
- **FAIL:** Block release and route `Critical`/`High` findings back to `developer` (max 3 retry loops).
