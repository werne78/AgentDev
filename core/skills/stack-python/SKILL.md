---
name: stack-python
description: >-
  Provides Python 3.11+ engineering conventions (pyproject.toml, type hints, pytest,
  ruff linting/formatting, clean package layout, and safe subprocess/path handling).
  Use when designing, implementing, or testing Python APIs, CLIs, services, or libraries.
---

# Stack Skill: Python 3.11+

## Invariants
- Use `pyproject.toml` for project metadata and dependencies; keep `src/` layout or clean top-level package with explicit `__init__.py`.
- Annotate public functions and data models with modern Python type hints (`str | None`, `list[...]`, `dataclasses` or `pydantic`).
- Use `pathlib.Path` for filesystem paths and parameterized arguments (`subprocess.run([...], shell=False)`) — never `shell=True` with untrusted input.
- Write tests with `pytest` (or `unittest` when zero-dependency is required) covering happy paths and edge cases.

## Verification Commands
- Lint/Format: `ruff check .` (if installed)
- Typecheck: `mypy src` (if configured)
- Tests: `pytest` (or `python -m unittest discover`)
- Dependency audit: `pip-audit` (if installed)
