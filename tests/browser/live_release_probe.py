"""Bounded public production probe; synthetic inputs, no account or bank actions."""
import json
import os
from playwright.sync_api import sync_playwright, expect

ORIGIN="https://cardfit-ai.onrender.com"

def main():
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={"width":390,"height":844})
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        health=page.request.get(ORIGIN+"/api/v2/health",timeout=90000)
        assert health.ok, f"Health HTTP {health.status}"
        metadata=health.json()
        assert metadata["real_card_recommendations"] is False
        expected=os.environ.get("CARDFIT_EXPECTED_REVISION")
        if expected:
            assert metadata.get("release_revision")==expected, "Deployment revision not verified"
        response=page.goto(ORIGIN,timeout=90000)
        assert response and response.ok
        expect(page.get_by_role("heading",name="Your monthly spending")).to_be_visible(timeout=30000)
        expect(page.get_by_role("button",name="Compare cards")).to_be_enabled(timeout=30000)
        editorial=page.locator(".cf-editorial").count()==1 and page.locator(".cf-workspace").evaluate("(e)=>getComputedStyle(e).borderRadius")== "0px"
        if os.getenv("CARDFIT_REQUIRE_EDITORIAL")=="1":
            assert editorial, "Open editorial layout not deployed"
        immersive=page.locator(".cf-metal-card").count()==2
        print("Immersive UI deployed:",immersive,flush=True)
        for k,v in {"amazon_monthly_inr":"10000","other_online_monthly_inr":"30000","offline_monthly_inr":"10000"}.items():
            page.locator('[name="'+k+'"]').fill(v)
        for k,v in {"repayment":"full","prime":"yes","amazon_invite":"yes","existing_card":"none"}.items():
            page.locator('[name="'+k+'"]').select_option(v)
        page.get_by_label("I've left out excluded purchases.").check()
        with page.expect_response(lambda r:r.url==ORIGIN+"/api/v2/compare",timeout=30000) as response:
            page.get_by_role("button",name="Compare cards").click()
        result=response.value.json()
        assert response.value.ok and result["real_card_recommendations"] is False
        assert result["status"]=="CONDITIONAL_COMPARISON",result["status"]
        assert len(result["cards"])==5
        sbi=next(c for c in result["cards"] if c["card_id"]=="cashback-sbi")
        assert sbi["scenarios"][0]["net_paise"]==2402118
        expect(page.locator(".cf-product")).to_have_count(5)
        studio=page.get_by_role("region",name="Interactive card explorer")
        spatial=studio.count()==1
        if spatial:
            studio.get_by_role("button",name="Preview Amazon Pay ICICI",exact=True).click()
            expect(studio.locator(".cf-gallery-data")).to_have_attribute("data-card-id","amazon-pay-icici")
            studio.get_by_role("button",name="Preview CASHBACK SBI Card",exact=True).click()
            expect(studio.locator(".cf-gallery-value")).to_have_text("₹24,021.18")
        if os.getenv("CARDFIT_REQUIRE_SPATIAL")=="1":
            assert spatial, "Spatial Card Studio not deployed"
        page.get_by_role("button",name="Browse cards",exact=True).click()
        expect(page.get_by_role("heading",name="Browse credit cards")).to_be_visible()
        page.get_by_label("Search cards").fill("not present xyz")
        expect(page.get_by_text("No matching card listings.")).to_be_visible()
        page.get_by_role("button",name="Back to compare").click()
        page.get_by_role("button",name="Examples & sources").click()
        expect(page.get_by_role("heading",name="Cashback comparison")).to_be_visible()
        assert not errors,errors
        print(json.dumps({"health":"PASS","comparison":"PASS","catalog":"PASS","examples":"PASS","immersive_ui":immersive,"spatial_studio":spatial,"editorial_layout":editorial,"release_revision":metadata.get("release_revision"),"browser_errors":errors}))
        browser.close()
if __name__=="__main__":
    main()
