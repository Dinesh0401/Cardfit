"""Browser acceptance of the built fictional-only demo; not a human study."""
import os
import re
import socket
import sys
import uvicorn
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "frontend" / "build"
SCREENSHOTS = os.environ.get("CARDFIT_SCREENSHOTS")

def screenshot(page, name):
    if SCREENSHOTS:
        directory = Path(SCREENSHOTS)
        directory.mkdir(parents=True, exist_ok=True)
        page.evaluate("async () => { await Promise.all(document.getAnimations().map(a => a.finished.catch(() => {}))); }")
        page.screenshot(path=str(directory / (name + ".png")), animations="disabled")
sys.path.insert(0, str(ROOT / "ml-service" / "src"))
from cardfit.api_v2 import create_app
from cardfit.live_sources import SourceCache, capture
from cardfit.card_directory import capture_directory, ISSUERS


def main():
    if not (BUILD / "customer-journeys.json").is_file():
        raise RuntimeError("Generate the production build before testing")
    # Deterministic source transport: no issuer traffic from acceptance tests.
    cache = SourceCache(loader=lambda: capture(lambda s: (s.marker + " Annual fee: Rs. 100").encode()))
    def listing(entry):
        if entry==ISSUERS[0]:
            return b'<a href="/cards/credit-card/axis-bank-ace-credit-card">Axis ACE Credit Card</a>'
        raise OSError("unavailable")
    catalog=SourceCache(loader=lambda:capture_directory(listing))
    app = create_app(cache, str(BUILD), catalog_cache=catalog)
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    origin = f"http://127.0.0.1:{sock.getsockname()[1]}"
    server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
    thread = Thread(target=lambda: server.run(sockets=[sock]), daemon=True)
    thread.start()
    from time import monotonic, sleep
    until = monotonic() + 10
    while not server.started and thread.is_alive() and monotonic() < until:
        sleep(.05)
    if not server.started:
        server.should_exit = True
        thread.join(timeout=5)
        sock.close()
        raise RuntimeError("API server did not start")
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
            expect(page.get_by_role("heading", name="Your monthly spending")).to_be_visible()
            expect(page.get_by_text("Decision data: Runtime Python API")).to_have_count(0)
            expect(page.get_by_role("heading", name="Public issuer source monitor")).to_have_count(0)
            expect(page.get_by_role("button", name="Compare cards")).to_be_enabled()
            expect(page.locator(".cf-metal-card")).to_have_count(2)
            expect(page.locator(".cf-scene")).to_be_visible()
            # Open layout must not regress to enclosed white panels.
            for selector in (".cf-immersive",".cf-workspace",".cf-spend-summary",".cf-experience-steps>div"):
                el=page.locator(selector).first
                style=el.evaluate("(e)=>{const s=getComputedStyle(e);return [s.borderRadius,s.boxShadow,s.borderLeftWidth,s.borderRightWidth]}")
                assert style==["0px","none","0px","0px"],(selector,style)
            for width in (320,390,768,1280,1600):
                page.set_viewport_size({"width":width,"height":900})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),f"home overflow at {width}px"
            page.set_viewport_size({"width":390,"height":844})
            expect(page.locator(".cf-scene > .cf-scene-tag")).to_have_count(1)
            page.emulate_media(reduced_motion="reduce")
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            assert page.locator(".cf-scene-caption").evaluate("(el)=>el.getBoundingClientRect().top > document.querySelector('.cf-scene-tag').getBoundingClientRect().bottom"), "scene caption overlaps tag"
            assert page.locator(".cf-scene-caption").evaluate("(el)=>el.getBoundingClientRect().top > Math.max(...Array.from(document.querySelectorAll('.cf-metal-card'), c=>c.getBoundingClientRect().bottom))"), "scene caption overlaps card art"
            screenshot(page, "01-mobile-home")
            page.emulate_media(reduced_motion="no-preference")
            page.get_by_role("button", name="Online shopping", exact=True).click()
            expect(page.locator('[name="other_online_monthly_inr"]')).to_be_focused()
            page.get_by_role("button", name="Start comparison").click()
            expect(page.locator("#compare-title")).to_be_focused()
            page.emulate_media(reduced_motion="reduce")
            page.evaluate("document.getElementById('compare-title').scrollIntoView({block:'start',behavior:'instant'})")
            assert page.locator("#compare-title").evaluate("(e)=>e.getBoundingClientRect().top >= 0 && e.getBoundingClientRect().top < 150")
            screenshot(page, "06-mobile-open-form")
            page.emulate_media(reduced_motion="no-preference")
            page.set_viewport_size({"width": 1280, "height": 900})
            page.evaluate("window.scrollTo(0,0)")
            scene = page.locator(".cf-scene")
            scene.scroll_into_view_if_needed()
            bounds = scene.bounding_box()
            assert bounds
            page.mouse.move(bounds["x"]+bounds["width"]*.8, bounds["y"]+bounds["height"]*.3)
            expect(scene).to_have_attribute("style", re.compile(r"--ry: [1-9]"))
            page.mouse.move(0, 0)
            expect(scene).to_have_attribute("style", re.compile(r"--ry: 0deg"))
            page.emulate_media(reduced_motion="reduce")
            assert page.locator(".cf-metal-card").first.evaluate("(el)=>getComputedStyle(el).animationName") == "none"
            assert page.locator(".cf-scene-stage").evaluate("(el)=>getComputedStyle(el).transform") == "none"
            page.evaluate("window.scrollTo(0,0)")
            assert page.locator(".cf-scene-caption").evaluate("(el)=>el.getBoundingClientRect().top > document.querySelector('.cf-scene-tag').getBoundingClientRect().bottom"), "scene caption overlaps tag"
            assert page.locator(".cf-scene-caption").evaluate("(el)=>el.getBoundingClientRect().top > Math.max(...Array.from(document.querySelectorAll('.cf-metal-card'), c=>c.getBoundingClientRect().bottom))"), "scene caption overlaps card art"
            page.evaluate("document.activeElement.blur()")
            screenshot(page, "02-desktop-home")
            page.emulate_media(reduced_motion="no-preference")
            page.set_viewport_size({"width": 390, "height": 844})
            page.get_by_role("button", name="Browse all credit cards").click()
            expect(page.get_by_role("heading", name="Browse credit cards")).to_be_visible()
            page.get_by_role("button", name="CardFit AI home").click()
            expect(page.get_by_role("heading", name="Your monthly spending")).to_be_visible()
            page.get_by_role("button", name="Browse cards").click()
            expect(page.get_by_role("heading", name="Browse credit cards")).to_be_visible()
            expect(page.locator(".cf-listing")).to_have_count(51)
            expect(page.get_by_text("Savings estimate available", exact=True)).to_have_count(5)
            page.get_by_label("Only cards with savings estimates").check()
            expect(page.locator(".cf-listing")).to_have_count(5)
            page.get_by_role("button", name="Clear filters").click()
            expect(page.locator(".cf-listing")).to_have_count(51)
            page.get_by_label("Search cards").fill("not present")
            expect(page.get_by_text("No matching card listings.")).to_be_visible()
            page.get_by_label("Search cards").fill("ACE")
            expect(page.get_by_role("heading", name="Axis Bank ACE", exact=True)).to_be_visible()
            page.get_by_label("Search cards").fill("")
            page.get_by_label("Bank", exact=True).select_option("HSBC")
            expect(page.locator(".cf-listing")).to_have_count(7)
            page.get_by_text("All issuer websites", exact=True).click()
            expect(page.locator(".cf-bank-links a")).to_have_count(7)
            assert page.locator(".cf-listing a").first.get_attribute("href").startswith("https://")
            page.get_by_role("button", name="Back to compare").click()
            page.get_by_text("Privacy & important information", exact=True).click()
            expect(page.get_by_text("Hosting may retain request metadata.", exact=False)).to_be_visible()
            page.get_by_role("button", name="Examples & sources").click()
            expect(page.get_by_role("heading", name="Cashback comparison")).to_be_visible()
            expect(page.get_by_role("heading", name="Bank websites")).to_be_visible()
            expect(page.get_by_text("Page reached", exact=True)).to_have_count(4)
            expect(page.get_by_text("FETCHED UNREVIEWED", exact=True)).to_have_count(0)
            expect(page.get_by_text("₹9,600.00", exact=True).first).to_be_visible()
            expect(page.get_by_text("₹6,020.00", exact=True).first).to_be_visible()
            page.get_by_role("button", name="First card", exact=False).click()
            expect(page.get_by_text("No new card suggested", exact=True)).to_be_visible()
            expect(page.get_by_text("A missing credit score", exact=False)).to_be_visible()
            page.get_by_role("button", name="Repayment uncertainty", exact=False).click()
            expect(page.get_by_text("interest can outweigh rewards", exact=False)).to_be_visible()
            page.get_by_role("button", name="Existing card", exact=False).click()
            expect(page.get_by_text("No new card suggested", exact=True)).to_be_visible()
            expect(page.get_by_text("You may save more by keeping your current card.", exact=True)).to_be_visible()
            page.get_by_role("button", name="Variable spending", exact=False).click()
            expect(page.get_by_text("₹720.00", exact=True).first).to_be_visible()
            expect(page.get_by_text("Not enough information to calculate.", exact=True)).to_be_visible()
            # Return to the normal customer view and exercise actual visitor-entered data.
            page.get_by_role("button", name="Back to compare").click()
            page.locator('[name="amazon_monthly_inr"]').fill("10000")
            page.locator('[name="other_online_monthly_inr"]').fill("30000")
            page.locator('[name="offline_monthly_inr"]').fill("10000")
            expect(page.locator(".cf-summary-total")).to_have_text("₹50,000")
            page.set_viewport_size({"width": 1280, "height": 900})
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "desktop layout overflows"
            page.set_viewport_size({"width": 390, "height": 844})
            page.get_by_text("Shopping on specific apps?", exact=True).click()
            expect(page.locator('[name="flipkart_monthly_inr"]')).to_be_visible()
            page.get_by_text("See all exclusions", exact=True).click()
            expect(page.get_by_text("Only count regular eligible shopping", exact=False)).to_be_visible()
            page.get_by_text("More options", exact=True).click()
            page.locator('[name="low_spend_percent"]').fill("50")
            page.locator('[name="repayment"]').select_option("full")
            page.locator('[name="prime"]').select_option("yes")
            page.locator('[name="amazon_invite"]').select_option("yes")
            page.locator('[name="existing_card"]').select_option("none")
            page.get_by_label("I've left out excluded purchases.").check()
            page.get_by_role("button", name="Compare cards").click()
            expect(page.get_by_role("heading", name="Estimated yearly savings")).to_be_visible()
            expect(page.get_by_text("₹24,021.18", exact=True).first).to_be_visible()
            expect(page.get_by_role("heading", name="Compare any two cards")).to_be_visible()
            expect(page.get_by_role("heading", name="All calculated cards")).to_be_visible()
            expect(page.locator(".cf-product")).to_have_count(5)
            gallery = page.get_by_role("region", name="Interactive card explorer")
            expect(gallery.get_by_role("button", name=re.compile("^Preview "))).to_have_count(5)
            for selector in (".cf-gallery",".cf-gallery-data",".cf-pair",".cf-product"):
                el=page.locator(selector).first
                style=el.evaluate("(e)=>{const s=getComputedStyle(e);return [s.borderRadius,s.boxShadow,s.borderLeftWidth,s.borderRightWidth]}")
                assert style==["0px","none","0px","0px"],(selector,style)
            for width in (320,390,768,1280,1600):
                page.set_viewport_size({"width":width,"height":900})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),f"result overflow at {width}px"
            page.set_viewport_size({"width":390,"height":844})
            for card_id, name in [("cashback-sbi","CASHBACK SBI Card"),("amazon-pay-icici","Amazon Pay ICICI"),("axis-ace","Axis Bank ACE"),("axis-flipkart","Flipkart Axis Bank"),("axis-cashback","Axis Bank Cashback")]:
                button = gallery.get_by_role("button", name="Preview "+name, exact=True)
                button.click()
                expect(button).to_have_attribute("aria-pressed","true")
                expect(gallery.locator(".cf-gallery-data")).to_have_attribute("data-card-id",card_id)
                heading = gallery.locator(".cf-gallery-data h4").inner_text()
                expected = page.locator(".cf-product").filter(has=page.get_by_role("heading",name=heading,exact=True)).locator(".cf-savings").inner_text()
                expect(gallery.locator(".cf-gallery-value")).to_have_text(expected)
            gallery.get_by_role("button",name="Next card preview").click()
            expect(gallery.locator(".cf-gallery-rail button[aria-pressed=true]")).to_have_count(1)
            gallery.get_by_role("button",name="Previous card preview").click()
            expect(gallery.locator(".cf-gallery-data")).to_have_attribute("data-card-id","axis-cashback")
            expect(gallery.get_by_label("Why not shortlisted")).to_contain_text("Age or residency needs confirmation")
            page.emulate_media(reduced_motion="reduce")
            assert gallery.locator(".cf-gallery-front").evaluate("(el)=>getComputedStyle(el).animationName") == "none"
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            gallery.scroll_into_view_if_needed()
            page.evaluate("document.querySelector('.cf-gallery').scrollIntoView({block:'start'})")
            screenshot(page, "05-mobile-card-studio")
            page.emulate_media(reduced_motion="no-preference")
            page.set_viewport_size({"width": 1280, "height": 900})
            page.locator(".cf-result").scroll_into_view_if_needed()
            page.evaluate("document.querySelector('.cf-result').scrollIntoView({block:'start'})")
            screenshot(page, "03-desktop-results")
            gallery.scroll_into_view_if_needed()
            page.evaluate("document.querySelector('.cf-gallery').scrollIntoView({block:'start'})")
            screenshot(page, "04-desktop-card-studio")
            page.set_viewport_size({"width": 390, "height": 844})
            page.get_by_label("Card 1", exact=True).select_option("axis-ace")
            expect(page.get_by_label("Card 1", exact=True)).to_have_value("axis-ace")
            page.get_by_label("Card 2", exact=True).select_option("axis-cashback")
            expect(page.get_by_label("Card 2", exact=True)).to_have_value("axis-cashback")
            page.locator(".cf-product summary").first.click()
            expect(page.locator(".cf-product").first.get_by_text("Total rewards", exact=True).first).to_be_visible()
            assert page.locator(".cf-product a").first.get_attribute("href").startswith("https://")
            page.get_by_text("How savings are estimated", exact=True).click()
            expect(page.get_by_text("First year only; 12 equal statement cycles", exact=False)).to_be_visible()
            page.get_by_role("button", name="Browse all card listings").click()
            expect(page.get_by_role("heading", name="Browse credit cards")).to_be_visible()
            page.get_by_role("button", name="Back to compare").click()
            page.locator('[name="existing_card"]').select_option("unknown")
            page.get_by_role("button", name="Compare cards").click()
            expect(page.get_by_text("We won\'t assume it\'s zero.", exact=False)).to_be_visible()
            expect(page.get_by_role("heading", name="Estimated yearly savings")).to_have_count(0)
            page.locator('[name="existing_card"]').select_option("none")
            page.locator('[name="repayment"]').select_option("not_full")
            page.get_by_role("button", name="Compare cards").click()
            expect(page.get_by_text("Rewards may not cover interest.", exact=False)).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "mobile layout overflows"
            page.get_by_role("button", name="Reset comparison").click()
            expect(page.locator('[name="amazon_monthly_inr"]')).to_have_value("")
            expect(page.get_by_role("heading", name="Estimated yearly savings")).to_have_count(0)
            for k in ("amazon_monthly_inr","other_online_monthly_inr","offline_monthly_inr"):
                page.locator('[name="'+k+'"]').fill("100")
            page.locator('[name="repayment"]').select_option("full")
            page.locator('[name="existing_card"]').select_option("none")
            page.get_by_label("I've left out excluded purchases.").check()
            page.route("**/api/v2/compare", lambda route: route.fulfill(json={"schema":"conditional-product-comparison-v1","real_card_recommendations":False,"cards":[{}]}))
            page.get_by_role("button", name="Compare cards").click()
            expect(page.get_by_role("alert")).to_have_text("Comparison data could not be verified. Please try again.")
            expect(page.get_by_role("button", name="Compare cards")).to_be_enabled()
            expect(page.get_by_role("heading", name="Estimated yearly savings")).to_have_count(0)
            page.unroute("**/api/v2/compare")
            assert not unexpected, unexpected
            assert not errors, errors
            # API and static data both unavailable: no permanent loading state.
            offline = browser.new_page()
            offline.route("**/api/v2/journeys", lambda route: route.fulfill(status=503, body="unavailable"))
            offline.route("**/customer-journeys.json", lambda route: route.fulfill(status=503, body="unavailable"))
            offline.goto(origin + "/")
            expect(offline.get_by_text("Comparison unavailable offline.", exact=False)).to_be_visible()
            expect(offline.get_by_role("button", name="Compare cards")).to_be_disabled()
            offline.get_by_role("button", name="Examples & sources").click()
            expect(offline.get_by_text("Examples unavailable.", exact=True)).to_be_visible()
            expect(offline.get_by_text("Bank page checks unavailable.", exact=True)).to_be_visible()
            offline.close()
            # An untrusted discovery payload cannot mark an unmodeled card calculable.
            tampered = browser.new_page()
            tampered.route("**/api/v2/catalog", lambda route: route.fulfill(json={
                "schema":"issuer-directory-v1","captured_at":"2026-12-09T00:00:00Z","issuers":[
                    {"issuer":"Axis Bank","products":[
                        {"name":"Unmodeled demo card","issuer":"Axis Bank","url":"https://www.axis.bank.in/cards/credit-card/unmodeled-demo-card","calculable":True},
                        {"name":"Mismatched issuer","issuer":"ICICI Bank","url":"https://www.icici.bank.in/personal-banking/cards/credit-card/mismatch"}]}]}))
            tampered.goto(origin + "/")
            expect(tampered.get_by_role("button",name="Compare cards")).to_be_enabled()
            tampered.get_by_role("button",name="Browse cards",exact=True).click()
            expect(tampered.get_by_role("heading",name="Unmodeled demo card")).to_be_visible()
            expect(tampered.get_by_role("heading",name="Mismatched issuer")).to_have_count(0)
            tampered.get_by_label("Only cards with savings estimates").check()
            expect(tampered.locator(".cf-listing")).to_have_count(5)
            tampered.close()
            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=10)
        sock.close()
    print("Customer-first interface, five examples and personal comparison passed browser acceptance; zero external requests.")


if __name__ == "__main__":
    main()
