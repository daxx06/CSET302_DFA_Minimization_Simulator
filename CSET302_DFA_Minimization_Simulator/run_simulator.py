#!/usr/bin/env python3
"""Launcher for the CSET302 DFA Minimization Simulator."""

from __future__ import annotations

import argparse
import threading
import webbrowser

from dfa_engine.server import create_server


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the CSET302 DFA Minimization Interactive Simulator."
    )
    parser.add_argument("--host", default="127.0.0.1", help="Bind address (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Preferred port (default: 8765)")
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Start server without automatically opening a browser tab",
    )
    args = parser.parse_args()

    server, bound_port = create_server(host=args.host, port=args.port)
    url = f"http://{args.host}:{bound_port}/"
    print(f"CSET302 DFA Minimization Simulator running at: {url}")
    print("Press Ctrl+C to stop.")

    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down simulator server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
