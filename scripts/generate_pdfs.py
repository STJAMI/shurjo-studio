#!/usr/bin/env python3
r"""
Shurjo Studio v1.1.0 — Headless Chrome PDF Specimen & Combination Verification Generator.

Starts a temporary local HTTP server serving C:\dev\shurjo-studio so Chromium loads
all 18 WOFF2/TTF fonts with full HarfBuzz Bengali (bng2) OpenType shaping, then renders
both PDF proofs into docs/.
"""

from __future__ import annotations

import functools
import http.server
import subprocess
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def find_browser() -> Path:
    for p in CHROME_CANDIDATES:
        if p.exists():
            return p
    raise FileNotFoundError("No Chromium/Chrome/Edge browser found for PDF generation.")


def render_pdf(browser: Path, url: str, out_pdf: Path):
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={out_pdf}",
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0 or not out_pdf.exists() or out_pdf.stat().st_size < 10_000:
        raise RuntimeError(f"Failed rendering {out_pdf.name}: rc={res.returncode}\n{res.stderr}")
    print(f"Rendered {out_pdf} ({out_pdf.stat().st_size / 1024:.1f} KB)")


def main():
    browser = find_browser()
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        render_pdf(
            browser,
            f"http://127.0.0.1:{port}/scripts/templates/specimen.html",
            DOCS_DIR / "Shurjo_Studio_Specimen_Sheet.pdf",
        )
        render_pdf(
            browser,
            f"http://127.0.0.1:{port}/scripts/templates/combination_verification.html",
            DOCS_DIR / "Shurjo_Studio_Bangla_Combination_Verification.pdf",
        )
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
