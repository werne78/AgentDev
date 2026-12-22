---
trigger: always_on
description: AgentDev multi-agent orchestration rules, role mappings, and quality gate protocol.
---

# AgentDev Orchestration Rule (Generated)

Follow `AGENTS.md` as the master autonomous 6-phase workflow.

## Resolved Role & Model Tier Mapping

| Role | Tier | Antigravity Model Hint | Target Profile |
| :--- | :--- | :--- | :--- |
| `analyst` | `reasoning` | `pro` | Gemini (Cloud · Reasoning) |
| `architect` | `reasoning` | `pro` | Gemini (Cloud · Reasoning) |
| `developer` | `coding-local` | `inherit` | qwen3.6 (Local llama.cpp · Coding) |
| `docs` | `fast-local` | `flash` | gemma4 (Local llama.cpp · Fast) |
| `qa` | `coding-local` | `inherit` | qwen3.6 (Local llama.cpp · Coding) |
| `security` | `reasoning` | `pro` | Gemini (Cloud · Reasoning) |
| `ui-ux` | `reasoning` | `pro` | Gemini (Cloud · Reasoning) |

## Mandatory Commands
- Update live state: `python core/scripts/state_manager.py ...`
- Run deterministic gates: `python core/scripts/gate_check.py --mode <slice|full> --record-state`
- Launch orchestration dashboard: `python core/scripts/dashboard.py`
