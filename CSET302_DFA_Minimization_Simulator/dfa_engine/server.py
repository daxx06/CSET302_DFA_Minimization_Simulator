"""Lightweight zero-dependency HTTP server for the DFA Minimization Simulator."""

from __future__ import annotations

import json
import mimetypes
import socket
from functools import partial
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Tuple
from urllib.parse import urlparse

from .equivalence import trace_string_comparison
from .models import DFAValidationError, parse_dfa_input, parse_text_dsl
from .presets import get_presets_summary, run_validation_suite
from .quotient import minimize_dfa


STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


class SimulatorRequestHandler(BaseHTTPRequestHandler):
    """Serves the web frontend and JSON API endpoints."""

    def log_message(self, format: str, *args: Any) -> None:
        # Keep console logs clean during tests unless overridden.
        return

    def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or "0")
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise DFAValidationError(f"Malformed JSON body: {exc}") from exc
        if not isinstance(data, dict):
            raise DFAValidationError("Request body must be a JSON object.")
        return data

    def _serve_static(self, rel_path: str) -> None:
        clean = rel_path.lstrip("/") or "index.html"
        target = (STATIC_DIR / clean).resolve()
        static_root = STATIC_DIR.resolve()
        if target != static_root and static_root not in target.parents:
            self._send_json(HTTPStatus.FORBIDDEN, {"error": "Access denied."})
            return
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file():
            self._send_json(HTTPStatus.NOT_FOUND, {"error": f"File not found: {clean}"})
            return

        content_type, _ = mimetypes.guess_type(str(target))
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{content_type or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/favicon.ico":
            self.send_response(HTTPStatus.NO_CONTENT)
            self.end_headers()
            return
        if path == "/api/health":
            self._send_json(HTTPStatus.OK, {"status": "ok"})
            return
        if path == "/api/presets":
            self._send_json(HTTPStatus.OK, {"presets": get_presets_summary()})
            return
        if path == "/api/validate-suite":
            self._send_json(HTTPStatus.OK, run_validation_suite())
            return

        self._serve_static(path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json_body()
            if path == "/api/parse-dsl":
                dfa_dict = parse_text_dsl(str(body.get("text") or ""))
                self._send_json(HTTPStatus.OK, {"dfa": dfa_dict})
                return

            if path == "/api/minimize":
                dfa_payload = body.get("dfa", body)
                auto_complete = bool(body.get("auto_complete", False))
                result = minimize_dfa(dfa_payload, auto_complete=auto_complete)
                self._send_json(HTTPStatus.OK, result)
                return

            if path == "/api/trace":
                dfa_payload = body.get("dfa", {})
                auto_complete = bool(body.get("auto_complete", False))
                input_str = str(body.get("input_string") or "")
                min_res = minimize_dfa(dfa_payload, auto_complete=auto_complete)
                orig_dfa = parse_dfa_input(dfa_payload, auto_complete=auto_complete)
                min_dfa = parse_dfa_input(min_res["minimized_dfa"], auto_complete=False)
                trace = trace_string_comparison(
                    orig_dfa,
                    min_dfa,
                    input_str,
                    min_res["quotient"]["orig_to_min"],
                )
                self._send_json(HTTPStatus.OK, trace)
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": f"Unknown endpoint: {path}"})
        except DFAValidationError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, exc.to_dict())
        except Exception as exc:
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})


def find_available_port(host: str, preferred_port: int) -> int:
    """Return preferred_port if bindable, otherwise ask the OS for an ephemeral free port."""
    if preferred_port > 0:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind((host, preferred_port))
                return preferred_port
            except OSError:
                pass
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, 0))
        return int(sock.getsockname()[1])


def create_server(host: str = "127.0.0.1", port: int = 8765) -> Tuple[ThreadingHTTPServer, int]:
    """Instantiate the simulator HTTP server bound to an available port."""
    chosen_port = find_available_port(host, port)
    server = ThreadingHTTPServer((host, chosen_port), partial(SimulatorRequestHandler))
    return server, int(server.server_address[1])
