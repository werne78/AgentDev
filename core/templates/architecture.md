# System Architecture

**Project:** `<Project Name>`  
**Owner:** `architect`  
**PRD Reference:** `docs/prd.md`  
**Last Updated:** `<YYYY-MM-DD>`

---

## 1. Tech Stack & Rationale
| Layer | Choice | Rationale |
| :--- | :--- | :--- |
| Language / Runtime | ... | ... |
| Framework | ... | ... |
| Storage / DB | ... | ... |
| Testing | ... | ... |

## 2. High-Level Architecture
```mermaid
flowchart LR
    Client["Client / UI"] --> API["Application / API"]
    API --> Domain["Domain Services"]
    Domain --> Store["Persistence"]
```

## 3. Module Boundaries & Directory Layout
- `src/...` — responsibility and allowed dependencies (no circular imports).

## 4. Data Model & Contracts
- Core entities, schemas, validation rules, and API endpoints (method, path, request/response, status codes).

## 5. Error Handling, Logging & Security Boundaries
- Input validation at boundaries, structured error format, authentication/authorization enforcement points.

## 6. Vertical Implementation Slices
| Slice ID | Title | Target Files (1–3) | PRD Refs | Verification |
| :--- | :--- | :--- | :--- | :--- |
| `S1` | ... | `src/...`, `tests/...` | REQ-001 | Unit test + gate check |
