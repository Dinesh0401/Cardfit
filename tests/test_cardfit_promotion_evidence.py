import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"ml-service/src"))
from cardfit.promotion_evidence import evaluate_holdout

def rows(n=200):
    return [dict(participant_id=f"test_{i}",slice="a" if i%2 else "b",champion_preferred=0,
        challenger_preferred=1,regret_paise=100,constraint_violation=False,label=i%2,
        raw_probability=.5,calibrated_probability=.8 if i%2 else .2) for i in range(n)]

def screen(data,source="synthetic",**kwargs):
    params=dict(label_source=source,development_ids=["train_1"],reference_slice_counts={"a":100,"b":100},
                model_sha256="a"*64,policy_sha256="b"*64)
    params.update(kwargs)
    return evaluate_holdout(data,**params)

class EvidenceTests(unittest.TestCase):
    def test_synthetic_never_promotes(self):
        r=screen(rows())
        self.assertEqual(r["status"],"BLOCKED")
        self.assertIn("SYNTHETIC_ONLY",r["blockers"])
        self.assertFalse(r["deployment_authorized"])
    def test_contract_fixture_not_actual_human_evidence(self):
        # A claimed source in a fabricated unit-test fixture is not provenance.
        r=screen(rows(),"consented_human")
        self.assertEqual(r["status"],"ELIGIBLE_FOR_INDEPENDENT_REVIEW")
        self.assertFalse(r["deployment_authorized"])
    def test_no_rows(self):
        self.assertEqual(screen([])["status"],"BLOCKED_NO_HOLDOUT")
    def test_leakage(self):
        with self.assertRaisesRegex(ValueError,"leakage"):
            screen(rows(),development_ids=["test_0"])
    def test_duplicate(self):
        data=rows();data[1]["participant_id"]=data[0]["participant_id"]
        with self.assertRaisesRegex(ValueError,"unique"):screen(data)
    def test_invalid_probability(self):
        data=rows();data[0]["raw_probability"]=float("nan")
        with self.assertRaisesRegex(ValueError,"probability"):screen(data)
    def test_violation_regret_and_drift(self):
        data=rows();data[0]["constraint_violation"]=True;data[0]["regret_paise"]=10001
        r=screen(data,reference_slice_counts={"a":99,"b":1})
        self.assertTrue({"OBSERVED_CONSTRAINT_VIOLATION","UTILITY_REGRET","SLICE_DISTRIBUTION_DRIFT"}<=set(r["blockers"]))
    def test_small_slice_and_no_lift(self):
        data=rows(20)
        for row in data:row["challenger_preferred"]=0;row["calibrated_probability"]=.5
        r=screen(data)
        self.assertTrue({"INSUFFICIENT_PARTICIPANTS","INSUFFICIENT_SLICE_COVERAGE","PREFERENCE_LIFT_NOT_ESTABLISHED"}<=set(r["blockers"]))
