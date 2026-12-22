#!/usr/bin/env python3
"""Deterministic quality & security gate runner (Python 3 stdlib only)."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    "dist",
    "build",
    ".next",
    ".agents",
    ".opencode",
    ".claude",
}

TEXT_EXTS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".json", ".jsonc",
    ".yaml", ".yml", ".toml", ".env", ".ini", ".cfg", ".sh", ".ps1", ".md",
    ".html", ".css", ".sql", ".tf", ".go", ".rs", ".java", ".cs",
}

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("OpenAI / Anthropic Key", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9\-_]{24,}\b")),
    ("Private Key Block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    (
        "Hardcoded Secret Assignment",
        re.compile(
            r"""(?i)\b(?:api_key|apikey|secret_key|client_secret|access_token|db_password)\s*[:=]\s*["'][A-Za-z0-9_\-/+=]{16,}["']"""
        ),
    ),
]


def run_cmd(cmd: list[str], cwd: Path, timeout: int = 180) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False,
        )
        output = (proc.stdout + "\n" + proc.stderr).strip()
        if len(output) > 1200:
            output = output[-1200:]
        return proc.returncode, output
    except FileNotFoundError:
        return 127, f"Command not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, f"Command timed out after {timeout}s"


def scan_secrets(root: Path) -> dict[str, Any]:
    findings: list[str] = []
    scanned = 0
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file():
            continue
        if path.suffix.lower() not in TEXT_EXTS and not path.name.startswith(".env"):
            continue
        rel = path.relative_to(root).as_posix()
        if rel in ("core/scripts/gate_check.py", "config/models.json") or rel.endswith(".example"):
            continue
        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        scanned += 1
        for lineno, line in enumerate(content.splitlines(), start=1):
            if "llama-cpp-local" in line or "YOUR_" in line or "EXAMPLE" in line:
                continue
            for label, pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    findings.append(f"{rel}:{lineno} ({label})")

    if findings:
        return {
            "name": "secret-scan",
            "status": "fail",
            "detail": f"Found {len(findings)} potential secret(s): " + "; ".join(findings[:5]),
        }
    return {
        "name": "secret-scan",
        "status": "pass",
        "detail": f"Scanned {scanned} files, 0 secrets detected",
    }


def detect_and_run_checks(root: Path, mode: str) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []

    checks.append(scan_secrets(root))

    if mode == "full" and shutil.which("gitleaks") and (root / ".git").exists():
        code, out = run_cmd(["gitleaks", "detect", "--source", ".", "--no-banner"], root)
        checks.append(
            {
                "name": "gitleaks",
                "status": "pass" if code == 0 else "fail",
                "detail": "No leaks found" if code == 0 else out,
            }
        )

    pkg_json = root / "package.json"
    if pkg_json.exists() and shutil.which("npm"):
        try:
            pkg = json.loads(pkg_json.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pkg = {}
        scripts = pkg.get("scripts", {})
        npm_bin = shutil.which("npm") or "npm"

        for script_name in ("lint", "typecheck", "test", "build"):
            if script_name in scripts:
                if mode == "slice" and script_name == "build":
                    continue
                code, out = run_cmd([npm_bin, "run", script_name], root)
                checks.append(
                    {
                        "name": f"npm:{script_name}",
                        "status": "pass" if code == 0 else "fail",
                        "detail": "OK" if code == 0 else out,
                    }
                )

        if mode == "full" and (root / "package-lock.json").exists():
            code, out = run_cmd([npm_bin, "audit", "--audit-level=high"], root)
            checks.append(
                {
                    "name": "npm:audit",
                    "status": "pass" if code == 0 else "fail",
                    "detail": "No high/critical vulnerabilities" if code == 0 else out,
                }
            )

    has_python_project = (root / "pyproject.toml").exists() or (root / "tests").exists()
    if has_python_project:
        if shutil.which("ruff"):
            code, out = run_cmd(["ruff", "check", "."], root)
            checks.append(
                {
                    "name": "python:ruff",
                    "status": "pass" if code == 0 else "fail",
                    "detail": "OK" if code == 0 else out,
                }
            )
        if shutil.which("pytest") and (root / "tests").exists():
            code, out = run_cmd(["pytest", "-q"], root)
            checks.append(
                {
                    "name": "python:pytest",
                    "status": "pass" if code == 0 else "fail",
                    "detail": "OK" if code == 0 else out,
                }
            )
        elif (root / "tests").exists():
            code, out = run_cmd([sys.executable, "-m", "unittest", "discover", "-s", "tests"], root)
            checks.append(
                {
                    "name": "python:unittest",
                    "status": "pass" if code == 0 else "fail",
                    "detail": "OK" if code == 0 else out,
                }
            )
        if mode == "full" and shutil.which("pip-audit"):
            code, out = run_cmd(["pip-audit"], root)
            checks.append(
                {
                    "name": "python:pip-audit",
                    "status": "pass" if code == 0 else "fail",
                    "detail": "OK" if code == 0 else out,
                }
            )

    return checks


def record_in_state(root: Path, mode: str, passed: bool, summary: str, checks: list[dict[str, Any]]) -> None:
    state_mgr = root / "core" / "scripts" / "state_manager.py"
    if not state_mgr.exists():
        return
    subprocess.run(
        [
            sys.executable,
            str(state_mgr),
            "--root",
            str(root),
            "gate",
            "--mode",
            mode,
            "--status",
            "pass" if passed else "fail",
            "--summary",
            summary,
            "--checks-json",
            json.dumps(checks),
        ],
        check=False,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run deterministic quality & security gates.")
    parser.add_argument("--root", help="Project root directory (default: cwd)")
    parser.add_argument("--mode", choices=["slice", "full"], default="slice")
    parser.add_argument("--record-state", action="store_true", help="Write gate result into docs/project-state.json")
    parser.add_argument("--json", action="store_true", help="Output JSON only")
    args = parser.parse_args()

    root = Path(args.root).resolve() if args.root else Path.cwd().resolve()
    checks = detect_and_run_checks(root, args.mode)
    failed = [c for c in checks if c["status"] != "pass"]
    passed = len(failed) == 0
    summary = f"{len(checks) - len(failed)}/{len(checks)} checks passed"

    if args.record_state:
        record_in_state(root, args.mode, passed, summary, checks)

    if args.json:
        print(json.dumps({"mode": args.mode, "status": "pass" if passed else "fail", "summary": summary, "checks": checks}, indent=2))
    else:
        print(f"=== AgentDev Gate Check ({args.mode}) : {'PASS' if passed else 'FAIL'} ({summary}) ===")
        for chk in checks:
            badge = "[PASS]" if chk["status"] == "pass" else "[FAIL]"
            print(f"  {badge} {chk['name']}: {chk['detail']}")

    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
