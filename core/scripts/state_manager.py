#!/usr/bin/env python3
"""Atomic state manager for AgentDev docs/project-state.json."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def find_root(explicit_root: str | None) -> Path:
    if explicit_root:
        return Path(explicit_root).resolve()
    return Path.cwd().resolve()


def state_path(root: Path) -> Path:
    return root / "docs" / "project-state.json"


def load_models_tiers(root: Path) -> dict[str, str]:
    models_file = root / "config" / "models.json"
    if not models_file.exists():
        return {}
    try:
        data = json.loads(models_file.read_text(encoding="utf-8"))
        return {
            tier_id: tier_cfg.get("displayName", tier_id)
            for tier_id, tier_cfg in data.get("tiers", {}).items()
        }
    except (json.JSONDecodeError, OSError):
        return {}


def load_template(root: Path) -> dict[str, Any]:
    template_file = root / "core" / "templates" / "project-state.json"
    if template_file.exists():
        return json.loads(template_file.read_text(encoding="utf-8"))
    return {
        "schemaVersion": "1.0.0",
        "project": {
            "name": "Unnamed Project",
            "summary": "",
            "status": "idle",
            "activeAgent": "orchestrator",
            "activePhase": "discovery",
            "startedAt": None,
            "updatedAt": None,
        },
        "modelConfig": {"source": "config/models.json", "tiers": {}},
        "phases": [],
        "slices": [],
        "gates": [],
        "events": [],
    }


def load_state(root: Path) -> dict[str, Any]:
    path = state_path(root)
    if not path.exists():
        state = load_template(root)
    else:
        state = json.loads(path.read_text(encoding="utf-8"))
    tiers = load_models_tiers(root)
    if tiers:
        state.setdefault("modelConfig", {})["tiers"] = tiers
    return state


def save_state(root: Path, state: dict[str, Any]) -> Path:
    path = state_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    state.setdefault("project", {})["updatedAt"] = utc_now()
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)
    return path


def append_event(state: dict[str, Any], agent: str, level: str, message: str) -> None:
    events = state.setdefault("events", [])
    events.append(
        {
            "timestamp": utc_now(),
            "agent": agent,
            "level": level,
            "message": message,
        }
    )
    if len(events) > 200:
        del events[:-200]


def cmd_init(args: argparse.Namespace, root: Path) -> int:
    state = load_template(root)
    now = utc_now()
    state["project"]["name"] = args.name
    state["project"]["summary"] = args.summary
    state["project"]["status"] = "running"
    state["project"]["activeAgent"] = "orchestrator"
    state["project"]["activePhase"] = "discovery"
    state["project"]["startedAt"] = now
    state["project"]["updatedAt"] = now
    tiers = load_models_tiers(root)
    if tiers:
        state["modelConfig"]["tiers"] = tiers
    append_event(state, "orchestrator", "info", f"Initialized project '{args.name}'")
    out = save_state(root, state)
    print(f"Initialized state at {out}")
    return 0


def cmd_phase(args: argparse.Namespace, root: Path) -> int:
    state = load_state(root)
    now = utc_now()
    target = next((p for p in state.get("phases", []) if p["id"] == args.id), None)
    if target is None:
        print(f"Error: Unknown phase id '{args.id}'", file=sys.stderr)
        return 1

    target["status"] = args.status
    if args.agent:
        target["owner"] = args.agent
        state["project"]["activeAgent"] = args.agent
    if args.summary is not None:
        target["summary"] = args.summary
    if args.increment_retry:
        target["retries"] = int(target.get("retries", 0)) + 1

    if args.status == "in_progress":
        if not target.get("startedAt"):
            target["startedAt"] = now
        state["project"]["activePhase"] = args.id
        state["project"]["status"] = "running"
    elif args.status in ("completed", "skipped"):
        target["completedAt"] = now
        if all(p.get("status") in ("completed", "skipped") for p in state.get("phases", [])):
            state["project"]["status"] = "completed"
    elif args.status == "failed":
        if int(target.get("retries", 0)) >= int(target.get("maxRetries", 3)):
            state["project"]["status"] = "escalated"

    msg = f"Phase '{target['name']}' -> {args.status}"
    if args.summary:
        msg += f" ({args.summary})"
    append_event(state, args.agent or target.get("owner", "orchestrator"), "warn" if args.status == "failed" else "info", msg)
    save_state(root, state)
    print(msg)
    return 0


def cmd_slice(args: argparse.Namespace, root: Path) -> int:
    state = load_state(root)
    slices = state.setdefault("slices", [])
    existing = next((s for s in slices if s["id"] == args.id), None)
    now = utc_now()

    files = [f.strip() for f in args.files.split(",") if f.strip()] if args.files else None
    if existing is None:
        existing = {
            "id": args.id,
            "title": args.title or args.id,
            "status": args.status,
            "agent": args.agent or "developer",
            "files": files or [],
            "notes": args.notes or "",
            "updatedAt": now,
        }
        slices.append(existing)
    else:
        if args.title:
            existing["title"] = args.title
        existing["status"] = args.status
        if args.agent:
            existing["agent"] = args.agent
        if files is not None:
            existing["files"] = files
        if args.notes is not None:
            existing["notes"] = args.notes
        existing["updatedAt"] = now

    if args.status == "in_progress":
        state["project"]["activeAgent"] = existing["agent"]
        state["project"]["activePhase"] = "implementation"

    append_event(
        state,
        existing["agent"],
        "warn" if args.status == "blocked" else "info",
        f"Slice {existing['id']} ({existing['title']}) -> {args.status}",
    )
    save_state(root, state)
    print(f"Updated slice {existing['id']} -> {args.status}")
    return 0


def cmd_log(args: argparse.Namespace, root: Path) -> int:
    state = load_state(root)
    append_event(state, args.agent, args.level, args.message)
    save_state(root, state)
    print(f"[{args.level.upper()}] {args.agent}: {args.message}")
    return 0


def cmd_gate(args: argparse.Namespace, root: Path) -> int:
    state = load_state(root)
    checks: list[dict[str, Any]] = []
    if args.checks_json:
        checks = json.loads(args.checks_json)
    entry = {
        "timestamp": utc_now(),
        "mode": args.mode,
        "status": args.status,
        "summary": args.summary,
        "checks": checks,
    }
    gates = state.setdefault("gates", [])
    gates.append(entry)
    if len(gates) > 50:
        del gates[:-50]
    append_event(
        state,
        "gate-runner",
        "error" if args.status == "fail" else "info",
        f"Gate ({args.mode}) {args.status.upper()}: {args.summary}",
    )
    save_state(root, state)
    print(f"Recorded gate ({args.mode}): {args.status}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage docs/project-state.json for AgentDev.")
    parser.add_argument("--root", help="Project root directory (default: cwd)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize a new project state")
    p_init.add_argument("--name", required=True)
    p_init.add_argument("--summary", default="")
    p_init.set_defaults(func=cmd_init)

    p_phase = sub.add_parser("phase", help="Update a pipeline phase")
    p_phase.add_argument("--id", required=True)
    p_phase.add_argument("--status", required=True, choices=["pending", "in_progress", "completed", "failed", "skipped"])
    p_phase.add_argument("--agent", default="")
    p_phase.add_argument("--summary", default=None)
    p_phase.add_argument("--increment-retry", action="store_true")
    p_phase.set_defaults(func=cmd_phase)

    p_slice = sub.add_parser("slice", help="Create or update a vertical slice")
    p_slice.add_argument("--id", required=True)
    p_slice.add_argument("--title", default="")
    p_slice.add_argument("--status", required=True, choices=["pending", "in_progress", "review", "done", "blocked"])
    p_slice.add_argument("--agent", default="")
    p_slice.add_argument("--files", default="")
    p_slice.add_argument("--notes", default=None)
    p_slice.set_defaults(func=cmd_slice)

    p_log = sub.add_parser("log", help="Append an activity event")
    p_log.add_argument("--agent", required=True)
    p_log.add_argument("--level", default="info", choices=["info", "warn", "error"])
    p_log.add_argument("--message", required=True)
    p_log.set_defaults(func=cmd_log)

    p_gate = sub.add_parser("gate", help="Record a deterministic gate run")
    p_gate.add_argument("--mode", required=True, choices=["slice", "full"])
    p_gate.add_argument("--status", required=True, choices=["pass", "fail"])
    p_gate.add_argument("--summary", required=True)
    p_gate.add_argument("--checks-json", default="")
    p_gate.set_defaults(func=cmd_gate)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    root = find_root(args.root)
    return args.func(args, root)


if __name__ == "__main__":
    raise SystemExit(main())
