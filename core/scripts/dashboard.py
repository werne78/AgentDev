#!/usr/bin/env python3
"""Zero-dependency local HTTP server for the AgentDev Orchestration & Progress Dashboard."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


def check_llama_cpp(base_url: str) -> dict[str, Any]:
    url = base_url.rstrip("/") + "/models"
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=0.6) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
            models = [m.get("id", "") for m in data.get("data", []) if isinstance(m, dict)]
            return {"online": True, "url": base_url, "models": models}
    except Exception:
        return {"online": False, "url": base_url, "models": []}


def discover_artifacts(root: Path) -> list[str]:
    candidates: list[str] = []
    for top in ("README.md", "CHANGELOG.md", "AGENTS.md", "config/models.json", "opencode.jsonc"):
        if (root / top).is_file():
            candidates.append(top)
    docs_dir = root / "docs"
    if docs_dir.is_dir():
        for p in sorted(docs_dir.rglob("*.md")):
            candidates.append(p.relative_to(root).as_posix())
    return candidates


def make_handler(root: Path, dashboard_html: Path):
    class DashboardHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def send_json(self, payload: dict[str, Any], status: int = HTTPStatus.OK) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)

            if parsed.path in ("/", "/index.html"):
                if not dashboard_html.exists():
                    self.send_error(HTTPStatus.NOT_FOUND, "dashboard/index.html not found")
                    return
                raw = dashboard_html.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

            if parsed.path == "/api/state":
                state_file = root / "docs" / "project-state.json"
                template_file = root / "core" / "templates" / "project-state.json"
                models_file = root / "config" / "models.json"

                state: dict[str, Any] = {}
                if state_file.exists():
                    state = json.loads(state_file.read_text(encoding="utf-8"))
                elif template_file.exists():
                    state = json.loads(template_file.read_text(encoding="utf-8"))

                models_cfg: dict[str, Any] = {}
                if models_file.exists():
                    models_cfg = json.loads(models_file.read_text(encoding="utf-8"))

                llama_url = (
                    models_cfg.get("providers", {})
                    .get("llama_cpp", {})
                    .get("baseURL", "http://localhost:8080/v1")
                )

                self.send_json(
                    {
                        "state": state,
                        "models": models_cfg,
                        "llamaStatus": check_llama_cpp(llama_url),
                        "artifacts": discover_artifacts(root),
                        "root": str(root),
                    }
                )
                return

            if parsed.path == "/api/artifact":
                qs = urllib.parse.parse_qs(parsed.query)
                rel = qs.get("path", [""])[0]
                if not rel:
                    self.send_json({"error": "Missing path parameter"}, HTTPStatus.BAD_REQUEST)
                    return
                target = (root / rel).resolve()
                try:
                    target.relative_to(root.resolve())
                except ValueError:
                    self.send_json({"error": "Path outside workspace"}, HTTPStatus.FORBIDDEN)
                    return
                if not target.is_file():
                    self.send_json({"error": f"Artifact not found: {rel}"}, HTTPStatus.NOT_FOUND)
                    return
                content = target.read_text(encoding="utf-8", errors="replace")
                self.send_json({"path": rel, "content": content})
                return

            self.send_error(HTTPStatus.NOT_FOUND, "Not Found")

        def do_POST(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path == "/api/run-gate":
                gate_script = root / "core" / "scripts" / "gate_check.py"
                if not gate_script.exists():
                    self.send_json({"error": "gate_check.py not found"}, HTTPStatus.NOT_FOUND)
                    return
                proc = subprocess.run(
                    [sys.executable, str(gate_script), "--root", str(root), "--mode", "full", "--record-state", "--json"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                try:
                    result = json.loads(proc.stdout)
                except json.JSONDecodeError:
                    result = {"status": "fail", "summary": proc.stderr or proc.stdout}
                self.send_json(result)
                return

            self.send_error(HTTPStatus.NOT_FOUND, "Not Found")

    return DashboardHandler


def main() -> int:
    parser = argparse.ArgumentParser(description="Start the AgentDev Orchestration & Progress Dashboard.")
    parser.add_argument("--root", help="Project root directory (default: cwd)")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=4173, help="Bind port (default: 4173)")
    args = parser.parse_args()

    root = Path(args.root).resolve() if args.root else Path.cwd().resolve()
    dashboard_html = root / "dashboard" / "index.html"
    if not dashboard_html.exists():
        dashboard_html = Path(__file__).resolve().parent.parent.parent / "dashboard" / "index.html"

    server = ThreadingHTTPServer((args.host, args.port), make_handler(root, dashboard_html))
    print(f"AgentDev Orchestration Dashboard running at http://{args.host}:{args.port}")
    print(f"Watching project root: {root}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
