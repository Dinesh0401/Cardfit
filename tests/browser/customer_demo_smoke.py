"""Browser acceptance of the built fictional-only demo; not a human study."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "frontend" / "build"


def main():
    if not (BUILD / "customer-journeys.json").is_file():
        raise RuntimeError("Generate the production build before testing")
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(BUILD)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    origin = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 390, "height": 844})
            unexpected = []
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            def route_request(route):
                if route.request.url.startswith(origin + "/"):
                    route.continue_()
                else:
                    unexpected.append(route.request.url)
                    route.abort()
            page.route("**/*", route_request)
            page.goto(origin + "/")
            expect(page.get_by_role("heading", name="Cashback comparison")).to_be_visible()
            expect(page.get_by_text("₹9,600.00", exact=True).first).to_be_visible()
            expect(page.get_by_text("₹6,020.00", exact=True).first).to_be_visible()
            page.get_by_role("button", name="First card", exact=False).click()
            expect(page.get_by_text("No new card recommendation", exact=True)).to_be_visible()
            expect(page.get_by_text("Credit score required by this policy is unknown; this is not a rejection.").first).to_be_visible()
            page.get_by_role("button", name="Repayment uncertainty", exact=False).click()
            expect(page.get_by_text("Repayment needs review", exact=True).first).to_be_visible()
            page.get_by_role("button", name="Existing card", exact=False).click()
            expect(page.get_by_text("No new card recommendation", exact=True)).to_be_visible()
            expect(page.get_by_text("base: ₹8,000.00 annual net", exact=True)).to_be_visible()
            page.get_by_role("button", name="Variable spending", exact=False).click()
            expect(page.get_by_text("₹720.00", exact=True).first).to_be_visible()
            expect(page.get_by_text("Not calculated: low. Missing information is not zero cost.")).to_be_visible()
            expect(page.locator("input")).to_have_count(0)
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "mobile layout overflows"
            assert not unexpected, unexpected
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    print("Five fictional customer journeys passed browser acceptance; zero external requests.")


if __name__ == "__main__":
    main()
