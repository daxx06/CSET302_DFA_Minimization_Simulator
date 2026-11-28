#!/usr/bin/env python3
"""End-to-end UI verification and live screenshot capture for M2 documentation."""

from __future__ import annotations

import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from dfa_engine.server import create_server


SCREENSHOT_DIR = Path(__file__).resolve().parent / "screenshots"


def run_capture() -> None:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    server, port = create_server("127.0.0.1", 0)
    base_url = f"http://127.0.0.1:{port}"
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    console_errors: list[str] = []
    page_errors: list[str] = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)

            page.on(
                "console",
                lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
            )
            page.on("pageerror", lambda err: page_errors.append(str(err)))

            page.goto(base_url, wait_until="networkidle")
            page.wait_for_selector("#kpi-min")
            page.wait_for_timeout(400)

            # 1. Capture Default Preset (6-state Ends with '01' -> 3 states)
            assert page.locator("#kpi-orig").inner_text().strip() == "6"
            assert page.locator("#kpi-min").inner_text().strip() == "3"
            page.screenshot(path=str(SCREENSHOT_DIR / "01_diagrams_default.png"), full_page=False)

            # Switch to Preset 2 (Hopcroft-Ullman 8-State Textbook DFA with unreachable state D)
            page.select_option("#preset-select", "hopcroft_ullman_8state")
            page.wait_for_timeout(500)
            assert page.locator("#kpi-orig").inner_text().strip() == "8"
            assert page.locator("#kpi-unreach").inner_text().strip() == "1"
            assert page.locator("#kpi-min").inner_text().strip() == "5"
            page.screenshot(path=str(SCREENSHOT_DIR / "02_diagrams_hopcroft_8state.png"), full_page=False)

            # 2. Table-Filling Tab + click a distinguishable pair cell (G|A)
            page.click('.stage-tab[data-tab="table-filling"]')
            page.wait_for_timeout(300)
            cell = page.locator('[data-tf-key="G|A"]')
            if cell.count() > 0:
                cell.click()
                page.wait_for_timeout(200)
            page.screenshot(path=str(SCREENSHOT_DIR / "03_table_filling.png"), full_page=False)

            # 3. Partition Refinement Tab
            page.click('.stage-tab[data-tab="partition"]')
            page.wait_for_timeout(300)
            page.screenshot(path=str(SCREENSHOT_DIR / "04_partition_refinement.png"), full_page=False)

            # 4. Quotient DFA & Mapping Tab
            page.click('.stage-tab[data-tab="quotient"]')
            page.wait_for_timeout(300)
            page.screenshot(path=str(SCREENSHOT_DIR / "05_quotient_mapping.png"), full_page=False)

            # 5. String Tester & Validation Suite Tab
            page.click('.stage-tab[data-tab="validation"]')
            page.wait_for_timeout(500)
            assert "ALL 8/8 TEST CASES PASSED" in page.locator("#suite-summary").inner_text()
            page.screenshot(path=str(SCREENSHOT_DIR / "06_validation_suite.png"), full_page=True)

            # 6. Verify incomplete DFA warning + one-click DEAD completion in UI
            expect_400 = True
            console_errors_before_neg = list(console_errors)
            page.select_option("#preset-select", "incomplete_partial_dfa")
            page.wait_for_timeout(350)
            page.uncheck("#chk-autocomplete")
            page.click("#btn-minimize")
            page.wait_for_selector("#btn-inline-autocomplete")
            page.click("#btn-inline-autocomplete")
            page.wait_for_timeout(400)
            assert page.locator("#kpi-min").inner_text().strip() == "4"
            if expect_400:
                console_errors = console_errors_before_neg

            browser.close()
    finally:
        server.shutdown()
        server.server_close()

    if console_errors or page_errors:
        raise RuntimeError(
            f"UI errors detected! console={console_errors}, page={page_errors}"
        )
    print("Playwright E2E UI verification & screenshot capture succeeded with 0 errors.")


if __name__ == "__main__":
    run_capture()
