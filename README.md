# AgentDev – Portables Multi-Agenten-Framework für autonome Softwareentwicklung

**AgentDev** ist ein wiederverwendbares **Core + Adapter-Framework**, mit dem ein autonomes Multi-Agenten-Team (Business/Requirements-Analyse, Architektur, UI/UX, TDD-Implementierung, QA, Security-Audit und Dokumentation) komplette Softwareprojekte umsetzt – inklusive **Multi-LLM-Routing** (Gemini Cloud + lokales `llama.cpp` mit `qwen3.6` & `gemma4`) und einer **Live-Orchestrierungs-UI**.

---

## Architektur auf einen Blick

```mermaid
flowchart LR
    Core["core/ (Roles, Skills, Templates, Scripts)"] --> Build["scripts/build_adapters.py"]
    Models["config/models.json (Tiers: Gemini + llama.cpp:8080)"] --> Build
    Build --> AGY[".agents/ (Antigravity)"]
    Build --> OC[".opencode/ + opencode.jsonc (OpenChamber / OpenCode)"]
    Core --> State["docs/project-state.json"]
    State --> UI["Live Orchestration Dashboard (http://127.0.0.1:4173)"]
```

### Modell-Tier-Zuordnung (Hybrid Cloud + Lokal)

Konfiguriert an einer zentralen Stelle in [`config/models.json`](config/models.json):

| Tier | Ziel-Modell | Zugeordnete Rollen |
| :--- | :--- | :--- |
| `reasoning` | **Gemini (Cloud)** | `orchestrator`, `analyst`, `architect`, `ui-ux`, `security` |
| `coding-local` | **`qwen3.6`** (`llama.cpp` auf `localhost:8080`) | `developer`, `qa` |
| `fast-local` | **`gemma4`** (`llama.cpp` auf `localhost:8080`) | `docs` |

---

## Schnellstart

### 1. Adapter im Master-Repo generieren
```powershell
python scripts/build_adapters.py --targets antigravity,opencode
```

### 2. Framework in ein neues Softwareprojekt installieren / aktualisieren
```powershell
python scripts/init_project.py "E:\dev\MeinNeuesProjekt" --name "Mein Projekt" --summary "Beschreibung des Ziels"
```
Das Skript kopiert `AGENTS.md`, `core/`, `dashboard/` und `config/models.json` (schützt bestehende lokale Änderungen ohne `--force`), initialisiert `docs/project-state.json` und erzeugt `.agents/` sowie `.opencode/` + `opencode.jsonc`.

### 3. Live Orchestrierungs-Dashboard starten
```powershell
python core/scripts/dashboard.py
```
Danach im Browser öffnen: `http://127.0.0.1:4173`

Das Dashboard zeigt in Echtzeit:
- den 7-Phasen-Orchestrierungsfluss inkl. zuständigem Agenten, LLM-Tier & Retry-Zähler,
- den Live-Status deines lokalen `llama.cpp`-Servers (`localhost:8080`),
- alle vertikalen Feature-Slices (`S1`, `S2`, …),
- Ergebnisse der deterministischen Quality- & Security-Gates (inkl. Button **Run Full Gate**),
- die Agenten-Handoff-Timeline sowie einen integrierten **Artifact-Viewer** für `docs/prd.md`, `docs/architecture.md`, `docs/security-report.md` usw.

### 4. Deterministischen Quality- & Security-Gate manuell ausführen
```powershell
python core/scripts/gate_check.py --mode full --record-state
```

---

## Enthaltene Skills (`core/skills/`)

Alle Skills folgen dem offenen **Agent Skills Standard (`SKILL.md`)** mit Progressive Disclosure und expliziten Verifikations-Loops:

- **Core SDLC:** `requirements-prd`, `architecture-adr`, `ui-ux-design-spec`, `tdd-slice-implementation`, `qa-verification`, `code-review-gate`, `security-audit`, `tech-documentation`
- **Modulare Stack-Skills:** `stack-typescript-web`, `stack-python`
