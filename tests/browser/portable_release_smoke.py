"""Verify portable static release at a non-root hosting path, with no live API."""
import json
import tempfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import copytree
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "frontend" / "build"

def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        copytree(BUILD, root / "cardfit")
        data = json.loads((BUILD / "issuer-sources.json").read_text())
        assert data["approved_policy_count"] == 0
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=tmp))
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            origin = f"http://127.0.0.1:{server.server_port}"
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page(viewport={"width": 390, "height": 844})
                requested = []
                errors = []
                page.on("request", lambda req: requested.append(req.url))
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(origin + "/cardfit/")
                expect(page.get_by_role("heading", name="Your monthly spending")).to_be_visible()
                expect(page.get_by_role("button", name="Compare cards")).to_be_disabled()
                page.get_by_role("button", name="Examples & sources").click()
                expect(page.get_by_text("Decision data: Offline build snapshot")).to_be_visible()
                expect(page.get_by_text("Saved source observations, not a live feed.", exact=False)).to_be_visible()
                expect(page.get_by_text("Approved real policies: 0", exact=False)).to_be_visible()
                expect(page.get_by_role("link", name="Official issuer page")).to_have_count(len(data["sources"]))
                expect(page.get_by_role("heading", name="Cashback comparison")).to_be_visible()
                expect(page.get_by_text("₹9,600.00", exact=True).first).to_be_visible()
                page.get_by_role("button", name="First card", exact=False).click()
                expect(page.get_by_text("No new card recommendation", exact=True)).to_be_visible()
                assert all(url.startswith(origin + "/cardfit/") for url in requested), requested
                assert not errors, errors
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                browser.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
    print("Portable browser release verified: timestamped issuer snapshot, relative paths, no API dependency or external requests.")

if __name__ == "__main__":
    main()
