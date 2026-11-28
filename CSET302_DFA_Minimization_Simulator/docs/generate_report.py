#!/usr/bin/env python3
"""Generate M2_Technical_Report.pdf from M2_Technical_Report.html via Chrome headless."""

from __future__ import annotations

from pathlib import Path
from playwright.sync_api import sync_playwright


DOCS_DIR = Path(__file__).resolve().parent
HTML_PATH = DOCS_DIR / "M2_Technical_Report.html"
PDF_PATH = DOCS_DIR / "M2_Technical_Report.pdf"


def build_pdf() -> None:
    if not HTML_PATH.is_file():
        raise FileNotFoundError(f"Missing HTML template: {HTML_PATH}")

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.goto(HTML_PATH.as_uri(), wait_until="networkidle")
        page.pdf(
            path=str(PDF_PATH),
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template='<div style="font-size:8px;color:#64748b;width:100%;text-align:right;padding-right:15mm;">CSET302 — Automata Theory &amp; Computability | DFA Minimization Simulator</div>',
            footer_template='<div style="font-size:8px;color:#64748b;width:100%;text-align:center;">Page <span class="pageNumber"></span> of <span class="totalPages"></span></div>',
            margin={"top": "18mm", "bottom": "18mm", "left": "15mm", "right": "15mm"},
        )
        browser.close()

    print(f"Generated {PDF_PATH} ({PDF_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    build_pdf()
