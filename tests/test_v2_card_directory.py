import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"ml-service/src"))
from cardfit.card_directory import ISSUERS,extract,capture_directory
from cardfit.live_sources import SourceCache
from cardfit.api_v2 import create_app
from fastapi.testclient import TestClient

class DirectoryTests(unittest.TestCase):
    def test_parse_safe_links_and_dedup(self):
        issuer,url,prefix=ISSUERS[0]
        raw=b'<a href="/cards/credit-card/axis-ace?tracking=1">Axis ACE Credit Card</a><a href="/cards/credit-card/axis-ace">Axis ACE Credit Card</a><a href="https://evil.test/cards/credit-card/x">Fake Credit Card</a><a href="/cards/credit-card/faq">Credit Card FAQ</a><a href="javascript:alert(1)">Bad Credit Card</a>'
        rows=extract(issuer,url,prefix,raw)
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["url"],"https://www.axis.bank.in/cards/credit-card/axis-ace")
        self.assertEqual(rows[0]["status"],"TERMS_NOT_CHECKED")
    def test_catalog_api_partial_outage(self):
        def fetch(entry):
            if entry==ISSUERS[0]:
                return b'<a href="/cards/credit-card/axis-ace">Axis ACE Credit Card</a>'
            raise OSError("unavailable")
        snapshot=capture_directory(fetch)
        self.assertEqual(snapshot["discovered_link_count"],1)
        self.assertEqual(len(snapshot["issuers"]),7)
        r=TestClient(create_app(catalog_cache=SourceCache(lambda:snapshot))).get("/api/v2/catalog")
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["issuers"][1]["status"],"UNAVAILABLE")
