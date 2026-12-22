# Security Audit Report

**Project:** `<Project Name>`  
**Owner:** `security`  
**Date:** `<YYYY-MM-DD>`  
**Release Gate Verdict:** PASS | FAIL (Blocked by Critical/High findings)

---

## 1. Threat Model Summary (STRIDE)
| Asset / Trust Boundary | Threat Category | Risk | Mitigation |
| :--- | :--- | :--- | :--- |
| API Input Boundary | Tampering / Injection | Medium | Strict schema validation |

## 2. Automated Scanner Results
- **Secret Scan:** PASS | FAIL (`core/scripts/gate_check.py`)
- **Dependency Audit:** PASS | FAIL
- **Static Analysis / Lint:** PASS | FAIL

## 3. Findings
| ID | Severity | Category (OWASP) | Location | Status | Remediation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SEC-001` | High | ... | `src/...:L10` | Open / Fixed | ... |

## 4. Sign-Off Criteria
- [ ] Zero unresolved `Critical` or `High` findings
- [ ] No hardcoded secrets or credentials in repo or git history
- [ ] External inputs validated at all system boundaries
