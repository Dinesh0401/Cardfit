"""Bronze capture, Silver quarantine, Gold reviewed snapshots.

No historical CSV row becomes a verified policy automatically. An evidence reviewer
must construct a structured CardPolicy after checking the original issuer document.
"""
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
from .catalog import canonical_bytes, snapshot


def ingest_legacy_csv(raw: bytes):
    bronze = {"sha256": sha256(raw).hexdigest(), "byte_count": len(raw)}
    reader = csv.DictReader(StringIO(raw.decode("utf-8-sig")))
    required = {"card_id", "issuer", "source_url", "last_verified"}
    if not required.issubset(reader.fieldnames or []) or len(set(reader.fieldnames or [])) != len(reader.fieldnames or []):
        raise ValueError("invalid legacy CSV header")
    rows = []
    seen = set()
    for row in reader:
        if None in row or any(v is None for v in row.values()):
            raise ValueError("malformed legacy CSV row")
        key = row["card_id"].strip()
        if not key or key in seen:
            raise ValueError("blank or duplicate card id")
        seen.add(key)
        rows.append({"card_id": key, "status": "QUARANTINED",
                     "reason": "issuer evidence and structured rules require review", "raw": row})
    return bronze, canonical_bytes({"schema": "legacy-quarantine-v1",
                                    "bronze_sha256": bronze["sha256"], "rows": rows})


def publish_gold(policies, as_of, allow_fixture=False):
    """Reject stale or incomplete policies; fixtures require explicit opt-in."""
    items = tuple(policies)
    if not items:
        raise ValueError("empty Gold publication is not an approval")
    if any(not p.evidence.fixture for p in items):
        raise ValueError("live policy requires publish_reviewed_gold")
    if any(not p.evidence.usable(as_of, allow_fixture) or not p.rules_complete
           or not p.utility_complete for p in items):
        raise ValueError("unusable or incomplete policy cannot enter Gold")
    return snapshot(items)


def export_legacy(source: Path, output: Path):
    raw = source.read_bytes()
    bronze, silver = ingest_legacy_csv(raw)
    output.mkdir(parents=True, exist_ok=True)
    (output / (bronze["sha256"] + ".csv")).write_bytes(raw)
    (output / (bronze["sha256"] + ".quarantine.json")).write_bytes(silver)
    return bronze


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Capture legacy catalog without granting verification")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(export_legacy(args.source, args.output))
