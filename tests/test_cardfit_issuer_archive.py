import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"ml-service/src"))
from cardfit.issuer_archive import capture,collect,MAX_BYTES
from cardfit.issuer_documents import DOCUMENTS

class ArchiveTests(unittest.TestCase):
    def test_six_sources_five_review_queues(self):
        with TemporaryDirectory() as tmp:
            output=Path(tmp)/"capture"
            m=capture(output,lambda e:b"%PDF-1.7 fixture" if e[3]=="application/pdf" else b"<html>fixture</html>")
            self.assertEqual(len(m["documents"]),6)
            self.assertEqual(len(m["review_queue"]),5)
            self.assertEqual(m["approved_policy_count"],0)
            for d in m["documents"]:
                self.assertEqual(sha256((output/d["archive_path"]).read_bytes()).hexdigest(),d["sha256"])
                self.assertEqual(d["status"],"FETCHED_UNREVIEWED")
            self.assertEqual(len(list((output/"documents").iterdir())),2)
            self.assertTrue(all(q["independent_approvals"]==0 and set(q["field_checks"].values())=={"PENDING"} for q in m["review_queue"]))
            with self.assertRaises(FileExistsError):capture(output)
    def test_invalid_content_never_archived(self):
        for raw in (b"",b"not html",b"x"*(MAX_BYTES+1)):
            row,body=collect(DOCUMENTS[0],lambda _:raw)
            self.assertIsNone(body)
            self.assertIsNone(row["sha256"])
        row,body=collect(DOCUMENTS[1],lambda _:b"<html>error</html>")
        self.assertEqual(row["status"],"UNAVAILABLE")
    def test_partial_outage(self):
        def fetch(entry):
            if entry[0]=="cashback-sbi":raise OSError("fixture")
            return b"<html>fixture</html>"
        with TemporaryDirectory() as tmp:
            m=capture(Path(tmp)/"capture",fetch)
            self.assertEqual(sum(d["status"]=="UNAVAILABLE" for d in m["documents"]),2)
            self.assertEqual(next(q for q in m["review_queue"] if q["card_id"]=="cashback-sbi")["source_status"],"INCOMPLETE")
