"""Read-only public issuer source monitor; never approves or ranks real cards."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from http.client import HTTPException
from urllib.error import HTTPError
import re
from threading import Lock
from time import monotonic
from urllib.request import Request, build_opener, HTTPRedirectHandler

@dataclass(frozen=True)
class Source:
    id: str
    name: str
    url: str
    marker: str

SOURCES = (
    Source("hdfc-millennia", "HDFC Millennia", "https://www.hdfc.bank.in/credit-cards/millennia-credit-card/fees-and-charges", "millennia"),
    Source("icici-amazon", "Amazon Pay ICICI", "https://www.icici.bank.in/personal-banking/cards/credit-card/amazon-pay-credit-card", "amazon pay"),
    Source("axis-ace", "Axis ACE", "https://www.axis.bank.in/cards/credit-card/axis-bank-ace-credit-card", "ace credit card"),
    Source("sbi-cashback", "CASHBACK SBI Card", "https://www.sbicard.com/en/personal/credit-cards/cashback-sbi-card.html", "cashback sbi card"),
)
MAX_BYTES = 2_000_000
TTL_SECONDS = 3600

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden = 0
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.hidden += 1
    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.hidden:
            self.hidden -= 1
    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)

def download(source):
    # Fixed, code-owned URLs; no user input, credentials, redirects or access-control bypass.
    if source not in SOURCES:
        raise ValueError("source not allowlisted")
    request = Request(source.url, headers={"User-Agent": "CardFitResearch/1.0 (public issuer evidence monitor)", "Accept": "text/html"})
    with build_opener(NoRedirect()).open(request, timeout=8) as response:
        if response.status != 200 or response.headers.get_content_type() != "text/html":
            raise ValueError("unexpected response")
        raw = response.read(MAX_BYTES + 1)
        if not raw or len(raw) > MAX_BYTES:
            raise ValueError("empty or oversized source")
        return raw

def observe(source, fetch=download):
    result = {"id": source.id, "name": source.name, "source_url": source.url,
              "checked_at": datetime.now(timezone.utc).isoformat(),
              "status": "UNAVAILABLE", "document_sha256": None,
              "annual_fee_observations_inr": [], "policy_status": "UNVERIFIED",
              "eligible_for_recommendation": False, "failure_reason": None}
    try:
        raw = fetch(source)
        if type(raw) is not bytes or not raw or len(raw) > MAX_BYTES:
            raise ValueError("invalid body")
        result["document_sha256"] = sha256(raw).hexdigest()
        parser = VisibleText()
        parser.feed(raw.decode("utf-8", errors="replace"))
        text = re.sub(r"\s+", " ", " ".join(parser.parts)).strip()
        if source.marker not in text.lower():
            result["status"] = "PRODUCT_NOT_CONFIRMED"
            return result
        # Narrow lexical observations only. A value is not a validated fee.
        pattern = r"(?:annual (?:membership )?fee|renewal fee)\s*(?:is|of|:|–|-)??\s*(?:₹|Rs\.?|INR)\s*([0-9][0-9,]{0,9})(?![0-9.,])"
        values = set()
        for match in re.finditer(pattern, text, re.I):
            try:
                values.add(int(match.group(1).replace(",", "")))
            except ValueError:
                continue
        result["annual_fee_observations_inr"] = sorted(values)
        result["status"] = "FETCHED_UNREVIEWED"
        return result
    except HTTPError as exc:
        result["failure_reason"] = f"HTTP_{exc.code}"
    except (OSError, ValueError, TimeoutError, HTTPException):
        result["failure_reason"] = "FETCH_OR_RESPONSE_ERROR"
    return result

def capture(fetch=download):
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(lambda s: observe(s, fetch), SOURCES))
    return {"schema": "issuer-source-monitor-v1", "captured_at": datetime.now(timezone.utc).isoformat(),
            "sources": rows, "approved_policy_count": 0,
            "notice": "Live public-page observations only; not verified policy terms. No real-card ranking."}

class SourceCache:
    def __init__(self, loader=capture, ttl=TTL_SECONDS, clock=monotonic):
        self.loader, self.ttl, self.clock = loader, ttl, clock
        self.lock, self.value, self.expires = Lock(), None, 0
    def get(self):
        with self.lock:
            if self.value is None or self.clock() >= self.expires:
                self.value = self.loader()
                self.expires = self.clock() + self.ttl
            return self.value

if __name__ == "__main__":
    import argparse
    from pathlib import Path
    from .catalog import canonical_bytes
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    result = capture()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as f:
        f.write(canonical_bytes(result))
    print("Live source results:", [(s["id"], s["status"], s["failure_reason"]) for s in result["sources"]])
