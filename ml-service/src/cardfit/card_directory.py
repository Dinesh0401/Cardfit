"""Public card directory discovery. Links are not verified current product policies."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
from http.client import HTTPException
from hashlib import sha256
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import Request, build_opener
from .live_sources import NoRedirect, MAX_BYTES, SourceCache

# Fixed official listing URLs. No arbitrary URL input or follow-up requests.
ISSUERS = (
    ("Axis Bank","https://www.axis.bank.in/cards/credit-card","/cards/credit-card/"),
    ("HDFC Bank","https://www.hdfc.bank.in/credit-cards","/credit-cards/"),
    ("ICICI Bank","https://www.icici.bank.in/personal-banking/cards/credit-card","/personal-banking/cards/credit-card/"),
    ("SBI Card","https://www.sbicard.com/en/personal/credit-cards.html","/en/personal/credit-cards/"),
    ("HSBC","https://www.hsbc.bank.in/credit-cards/","/credit-cards/products/"),
    ("YES BANK","https://www.yes.bank.in/personal-banking/yes-individual/cards/credit-cards","/personal-banking/yes-individual/cards/credit-cards/"),
    ("American Express","https://www.americanexpress.com/in/credit-cards/all-cards/?filter=credit-cards","/in/credit-cards/"),
)
EXCLUDE = ("apply","compare","faq","service","eligibility","document","fees","terms","benefits","offer","category","payment","all-cards","card-types","credit-card-online","credit-cards-online","how-to","what-is","interest","login","contact","sitemap","blog","charge-card","business","support","customer","credit-card-limit","virtual-credit-card")
class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links=[]
        self.href=None
        self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            self.href=dict(attrs).get("href")
            self.parts=[]
    def handle_data(self,data):
        if self.href:
            self.parts.append(data)
    def handle_endtag(self,tag):
        if tag=="a" and self.href:
            self.links.append((self.href," ".join(" ".join(self.parts).split())))
            self.href=None
            self.parts=[]

def extract(issuer, url, prefix, raw):
    parser=Links()
    parser.feed(raw.decode("utf-8",errors="replace"))
    host=urlsplit(url).hostname
    found={}
    for href,label in parser.links:
        try:
            u=urlsplit(urljoin(url,href))
            if u.scheme!="https" or u.hostname!=host or u.username or u.password or u.port not in (None,443):
                continue
        except ValueError:
            continue
        if not u.path.startswith(prefix):
            continue
        slug=u.path.rstrip("/").split("/")[-1].lower()
        # Only identifiable product links; exclude generic navigation and document links.
        if not slug or "." in slug.replace(".page","").replace(".html","") or any(x in slug for x in EXCLUDE+("loan","referral","against-fixed-deposit")):
            continue
        if len(label)>100 or "credit card" not in label.lower() and "sbi card" not in label.lower():
            continue
        if label.lower() in ("credit card","credit cards","apply credit card","sbi card"):
            continue
        clean=urlunsplit(("https",host,u.path,"",""))
        found[clean]={"name":label,"issuer":issuer,"url":clean,"status":"TERMS_NOT_CHECKED"}
        if len(found)>=100:
            break
    return sorted(found.values(),key=lambda x:(x["name"].lower(),x["url"]))

def fetch_listing(entry):
    issuer,url,prefix=entry
    if entry not in ISSUERS:
        raise ValueError("unlisted issuer")
    with build_opener(NoRedirect()).open(Request(url,headers={"User-Agent":"CardFitResearch/1.0 (public product directory)","Accept":"text/html"}),timeout=8) as response:
        if response.status!=200 or response.headers.get_content_type()!="text/html":
            raise ValueError("unexpected source")
        raw=response.read(MAX_BYTES+1)
        if not raw or len(raw)>MAX_BYTES:
            raise ValueError("invalid source size")
        return raw

def capture_directory(fetch=fetch_listing):
    def collect(entry):
        issuer,url,prefix=entry
        row={"issuer":issuer,"url":url,"status":"UNAVAILABLE","products":[]}
        try:
            raw=fetch(entry)
            if type(raw) is not bytes or not raw or len(raw)>MAX_BYTES:
                raise ValueError("invalid source")
            row["products"]=extract(issuer,url,prefix,raw)
            row["status"]="DISCOVERED" if row["products"] else "NO_PRODUCT_LINKS"
            row["sha256"]=sha256(raw).hexdigest()
        except (OSError,ValueError,TimeoutError,HTTPException):
            pass
        return row
    with ThreadPoolExecutor(max_workers=7) as pool:
        rows=list(pool.map(collect,ISSUERS))
    return {"schema":"issuer-directory-v1","captured_at":datetime.now(timezone.utc).isoformat(),
            "issuers":rows,"discovered_link_count":sum(len(r["products"]) for r in rows),
            "notice":"Links found on public issuer pages, not a complete market inventory or confirmed available products."}

def directory_cache():
    return SourceCache(loader=capture_directory,ttl=3600)

if __name__=="__main__":
    import argparse
    from pathlib import Path
    from .catalog import canonical_bytes
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    result=capture_directory()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("xb") as file:
        file.write(canonical_bytes(result))
    print("Directory capture:", [(r["issuer"],r["status"],len(r["products"])) for r in result["issuers"]])
    print("Total discovered product links:",result["discovered_link_count"])
