#!/usr/bin/env python3
"""Bootstrap or sync AgentDev (core, adapters, dashboard) into any target project repo."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def copy_tree_replace(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def main() -> int:
    parser = argparse.ArgumentParser(description="Install or sync AgentDev into a target project repository.")
    parser.add_argument("target", help="Path to the target project repository")
    parser.add_argument("--targets", default="antigravity,opencode", help="Adapters to generate (antigravity,opencode)")
    parser.add_argument("--name", default="", help="Optional project name for initial docs/project-state.json")
    parser.add_argument("--summary", default="", help="Optional project summary for initial docs/project-state.json")
    parser.add_argument("--force", action="store_true", help="Overwrite existing config/models.json in target")
    args = parser.parse_args()

    master_root = Path(__file__).resolve().parent.parent
    target_root = Path(args.target).resolve()
    target_root.mkdir(parents=True, exist_ok=True)

    shutil.copy2(master_root / "AGENTS.md", target_root / "AGENTS.md")
    copy_tree_replace(master_root / "core", target_root / "core")
    copy_tree_replace(master_root / "dashboard", target_root / "dashboard")

    (target_root / "scripts").mkdir(parents=True, exist_ok=True)
    shutil.copy2(master_root / "scripts" / "build_adapters.py", target_root / "scripts" / "build_adapters.py")

    (target_root / "config").mkdir(parents=True, exist_ok=True)
    dst_models = target_root / "config" / "models.json"
    if args.force or not dst_models.exists():
        shutil.copy2(master_root / "config" / "models.json", dst_models)
        print(f"Synced {dst_models}")
    else:
        print(f"Preserved existing {dst_models} (use --force to overwrite)")

    state_file = target_root / "docs" / "project-state.json"
    if not state_file.exists():
        proj_name = args.name or target_root.name
        subprocess.run(
            [
                sys.executable,
                str(target_root / "core" / "scripts" / "state_manager.py"),
                "--root",
                str(target_root),
                "init",
                "--name",
                proj_name,
                "--summary",
                args.summary or f"Autonomous build of {proj_name}",
            ],
            check=True,
        )

    subprocess.run(
        [
            sys.executable,
            str(target_root / "scripts" / "build_adapters.py"),
            "--root",
            str(target_root),
            "--targets",
            args.targets,
        ],
        check=True,
    )

    print(f"\nAgentDev successfully synced into: {target_root}")
    print(f"Launch dashboard: python {target_root / 'core' / 'scripts' / 'dashboard.py'} --root \"{target_root}\"")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
