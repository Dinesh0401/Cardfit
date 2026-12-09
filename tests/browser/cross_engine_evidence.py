"""Cross-engine acceptance and bounded network emulation; not physical Safari testing."""
import json
import os
import socket
import sys
from pathlib import Path
from threading import Thread
from time import monotonic,sleep
import uvicorn
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"ml-service"/"src"))
from cardfit.api_v2 import create_app
from cardfit.live_sources import SourceCache,capture
from cardfit.card_directory import capture_directory

def unavailable(_):
    raise OSError("fixture unavailable")

def exercise(p,engine,origin):
    browser=getattr(p,engine).launch()
    context=browser.new_context(viewport={"width":390,"height":844},reduced_motion="reduce")
    page=context.new_page()
    errors=[]
    external=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    def route(r):
        if r.request.url.startswith(origin+"/"):
            r.continue_()
        else:
            external.append(r.request.url)
            r.abort()
    page.route("**/*",route)
    if engine=="chromium":
        cdp=context.new_cdp_session(page)
        cdp.send("Network.enable")
        cdp.send("Network.setCacheDisabled",{"cacheDisabled":True})
        cdp.send("Network.emulateNetworkConditions",{"offline":False,"latency":150,"downloadThroughput":187500,"uploadThroughput":93750})
    start=monotonic()
    page.goto(origin+"/",timeout=45000)
    expect(page.get_by_role("button",name="Compare cards")).to_be_enabled(timeout=30000)
    ready=round((monotonic()-start)*1000)
    for width in (320,390,768,1280,1600):
        page.set_viewport_size({"width":width,"height":844})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),f"{engine}: overflow at {width}"
    page.set_viewport_size({"width":390,"height":844})
    page.get_by_role("button",name="Start comparison").click()
    expect(page.locator("#compare-title")).to_be_focused()
    for k,v in {"amazon_monthly_inr":"10000","other_online_monthly_inr":"30000","offline_monthly_inr":"10000"}.items():
        page.locator('[name="'+k+'"]').fill(v)
    for k,v in {"repayment":"full","prime":"yes","amazon_invite":"yes","existing_card":"none"}.items():
        page.locator('[name="'+k+'"]').select_option(v)
    page.get_by_label("I've left out excluded purchases.").check()
    start=monotonic()
    page.get_by_role("button",name="Compare cards").click()
    studio=page.get_by_role("region",name="Interactive card explorer")
    expect(studio).to_be_visible(timeout=30000)
    comparison=round((monotonic()-start)*1000)
    expect(page.locator(".cf-product")).to_have_count(5)
    expect(studio.locator(".cf-gallery-rail button")).to_have_count(5)
    for item in studio.locator(".cf-gallery-rail button").all():
        item.focus()
        page.keyboard.press("Enter")
        expect(item).to_have_attribute("aria-pressed","true")
    studio.get_by_role("button",name="Preview CASHBACK SBI Card",exact=True).click()
    expect(studio.locator(".cf-gallery-value")).to_have_text("₹24,021.18")
    for width in (320,390,768,1280,1600):
        page.set_viewport_size({"width":width,"height":844})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),f"{engine}: result overflow at {width}"
    for selector in (".cf-workspace",".cf-gallery",".cf-gallery-data",".cf-pair"):
        assert page.locator(selector).evaluate("(e)=>getComputedStyle(e).borderRadius")=="0px"
    assert page.locator(".cf-gallery-front").evaluate("(e)=>getComputedStyle(e).animationName")=="none"
    page.get_by_role("button",name="Browse cards",exact=True).click()
    page.get_by_label("Only cards with savings estimates").check()
    expect(page.locator(".cf-listing")).to_have_count(5)
    page.get_by_role("button",name="Back to compare").click()
    page.get_by_role("button",name="Reset comparison").click()
    expect(page.locator('[name="amazon_monthly_inr"]')).to_have_value("")
    assert not errors,errors
    assert not external,external
    sizes=page.evaluate("performance.getEntriesByType('resource').map(r=>({name:new URL(r.name).pathname,transfer_bytes:r.transferSize})).filter(r=>r.transfer_bytes>0)")
    result={"engine":engine,"version":browser.version,"ready_ms":ready,"comparison_ms":comparison,"network_emulation":engine=="chromium","network_profile": "150ms latency, 1.5 Mbps down, 0.75 Mbps up" if engine=="chromium" else "local unthrottled","resource_transfer_samples":sizes,"browser_errors":errors,"external_requests":external,"status":"PASS"}
    context.close()
    browser.close()
    return result

def main():
    engine=os.environ.get("CARDFIT_BROWSER","chromium")
    if engine not in ("chromium","firefox","webkit"):raise ValueError("unsupported engine")
    app=create_app(SourceCache(lambda:capture(unavailable)),str(ROOT/"frontend"/"build"),catalog_cache=SourceCache(lambda:capture_directory(unavailable)))
    sock=socket.socket()
    sock.bind(("127.0.0.1",0))
    origin=f"http://127.0.0.1:{sock.getsockname()[1]}"
    server=uvicorn.Server(uvicorn.Config(app,log_level="warning"))
    thread=Thread(target=lambda:server.run(sockets=[sock]),daemon=True)
    thread.start()
    try:
        until=monotonic()+10
        while not server.started and thread.is_alive() and monotonic()<until:sleep(.05)
        assert server.started
        with sync_playwright() as p:
            report=exercise(p,engine,origin)
        output=Path("browser-evidence")
        output.mkdir(exist_ok=True)
        (output/(engine+".json")).write_text(json.dumps(report,indent=2),encoding="utf-8")
        print(json.dumps(report),flush=True)
    finally:
        server.should_exit=True
        thread.join(timeout=10)
        sock.close()

if __name__=="__main__":main()
