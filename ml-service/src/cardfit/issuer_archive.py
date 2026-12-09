"""Bounded public-document capture for offline review. Never approves issuer terms."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, build_opener
from .issuer_documents import DOCUMENTS
from .live_sources import NoRedirect

MAX_BYTES=5_000_000
MAX_WORKERS=3
CHECKS=("identity_and_availability","eligibility","reward_rules","reward_caps","fees",
        "tax_interest_other_charges","redemption_exclusions_rounding","effective_dates","reference_calculation")

def download(entry):
    if entry not in DOCUMENTS:raise ValueError("not allowlisted")
    request=Request(entry[2],headers={"User-Agent":"CardFitResearch/1.0 (public terms evidence)","Accept":entry[3]})
    with build_opener(NoRedirect()).open(request,timeout=10) as response:
        if response.status!=200 or response.headers.get_content_type()!=entry[3]:
            raise ValueError("unexpected media type or status")
        return response.read(MAX_BYTES+1)

def collect(entry,fetch):
    card,key,url,media=entry
    row={"card_id":card,"document_id":key,"source_url":url,"media_type":media,
         "checked_at":datetime.now(timezone.utc).isoformat(),"status":"UNAVAILABLE",
         "sha256":None,"bytes":0,"archive_path":None,"policy_status":"UNVERIFIED","failure_reason":None}
    try:
        raw=fetch(entry)
        if type(raw) is not bytes or not raw or len(raw)>MAX_BYTES:raise ValueError("invalid size")
        if media=="application/pdf" and not raw.startswith(b"%PDF-"):raise ValueError("invalid PDF signature")
        if media=="text/html" and b"<" not in raw[:4096]:raise ValueError("invalid HTML signature")
        digest=sha256(raw).hexdigest()
        row.update(status="FETCHED_UNREVIEWED",sha256=digest,bytes=len(raw),archive_path="documents/"+digest+".bin")
        return row,raw
    except HTTPError as exc:
        row["failure_reason"]="HTTP_"+str(exc.code)
    except (OSError,ValueError,TimeoutError,HTTPException):
        row["failure_reason"]="FETCH_OR_RESPONSE_ERROR"
    return row,None

def capture(output,fetch=download):
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    (output/"documents").mkdir()
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        results=list(pool.map(lambda entry:collect(entry,fetch),DOCUMENTS))
    rows=[]
    for row,raw in results:
        rows.append(row)
        if raw is not None:
            path=output/row["archive_path"]
            if not path.exists():
                with path.open("xb") as handle:handle.write(raw)
            elif sha256(path.read_bytes()).hexdigest()!=row["sha256"]:
                raise ValueError("archive integrity mismatch")
    queue=[]
    for card in sorted({d[0] for d in DOCUMENTS}):
        docs=[d for d in rows if d["card_id"]==card]
        queue.append({"card_id":card,"source_status":"READY_FOR_REVIEW" if all(d["sha256"] for d in docs) else "INCOMPLETE",
                      "documents":[d["document_id"] for d in docs],
                      "field_checks":{k:"PENDING" for k in CHECKS},"independent_approvals":0})
    manifest={"schema":"issuer-document-archive-v1","captured_at":datetime.now(timezone.utc).isoformat(),
              "approved_policy_count":0,"documents":rows,"review_queue":queue,
              "notice":"Raw public responses, not authenticated policy semantics. Do not execute archived content."}
    with (output/"manifest.json").open("x",encoding="utf-8") as handle:json.dump(manifest,handle,indent=2,sort_keys=True)
    return manifest

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    m=capture(args.output)
    print(json.dumps({"documents":[{k:d[k] for k in ("document_id","status","sha256","bytes","failure_reason")} for d in m["documents"]],"approved_policy_count":0}),flush=True)
if __name__=="__main__":main()
