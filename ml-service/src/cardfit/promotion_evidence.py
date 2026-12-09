"""Offline evidence screen. Never authorizes deployment or authenticates provenance."""
import re
from collections import Counter
from math import isfinite
from .validation import paired_interval

MIN_GROUPS = 200
MIN_SLICE = 30
MAX_REGRET_PAISE = 10000
MAX_MEAN_REGRET_PAISE = 5000
MAX_TV_DRIFT = .15
MIN_PREFERENCE_LIFT = .03
FIELDS = {"participant_id","slice","champion_preferred","challenger_preferred",
          "regret_paise","constraint_violation","label","raw_probability","calibrated_probability"}

def _digest(s):
    return isinstance(s,str) and re.fullmatch("[0-9a-f]{64}",s) is not None

def evaluate_holdout(rows, *, label_source, development_ids, reference_slice_counts,
                     model_sha256, policy_sha256):
    """One predeclared paired outcome and calibration observation per participant.
    Caller must keep pseudonymous data outside source control and independently verify
    consent, partition provenance, policy evidence, and frozen artifact identities.
    """
    rows=list(rows)
    if not rows:
        return {"status":"BLOCKED_NO_HOLDOUT","deployment_authorized":False}
    if len(rows)>100000 or label_source not in ("synthetic","consented_human"):
        raise ValueError("invalid evidence source or size")
    if not _digest(model_sha256) or not _digest(policy_sha256):
        raise ValueError("artifact digests required")
    ids=set()
    counts=Counter()
    delta=[]; regrets=[]; brier=[]
    for row in rows:
        if not isinstance(row,dict) or set(row)!=FIELDS:raise ValueError("unexpected evidence fields")
        i=row["participant_id"]; group=row["slice"]
        if not isinstance(i,str) or not re.fullmatch("[a-zA-Z0-9_-]{1,80}",i) or i in ids:
            raise ValueError("unique pseudonymous participant IDs required")
        if not isinstance(group,str) or not re.fullmatch("[a-zA-Z0-9_-]{1,60}",group):
            raise ValueError("invalid predeclared slice")
        for k in ("champion_preferred","challenger_preferred","label"):
            if type(row[k]) is not int or row[k] not in (0,1):raise ValueError("binary labels required")
        if type(row["constraint_violation"]) is not bool or type(row["regret_paise"]) is not int or row["regret_paise"]<0:
            raise ValueError("invalid constraint or regret evidence")
        for k in ("raw_probability","calibrated_probability"):
            v=row[k]
            if type(v) not in (int,float) or not isfinite(v) or not 0<=v<=1:raise ValueError("invalid probability")
        ids.add(i);counts[group]+=1
        delta.append(row["challenger_preferred"]-row["champion_preferred"])
        regrets.append(row["regret_paise"])
        brier.append((row["calibrated_probability"]-row["label"])**2-(row["raw_probability"]-row["label"])**2)
    development_ids=set(development_ids)
    if not development_ids:raise ValueError("development partition IDs required")
    if ids & development_ids:raise ValueError("participant leakage")
    if not reference_slice_counts or any(not isinstance(k,str) or type(v) is not int or v<=0 for k,v in reference_slice_counts.items()):
        raise ValueError("positive frozen reference slice counts required")
    n=len(rows); total=sum(reference_slice_counts.values())
    slices=set(counts)|set(reference_slice_counts)
    tv=.5*sum(abs(counts.get(s,0)/n-reference_slice_counts.get(s,0)/total) for s in slices)
    # Bound bootstrap memory; larger holdouts require a chunked protocol before assessment.
    if n>2000:raise ValueError("holdout exceeds preregistered bootstrap limit")
    interval=paired_interval(delta,seed=20261209,resamples=2000) if n>=2 else None
    cal_interval=paired_interval(brier,seed=20261210,resamples=2000) if n>=2 else None
    blockers=[]
    if label_source!="consented_human":blockers.append("SYNTHETIC_ONLY")
    if n<MIN_GROUPS:blockers.append("INSUFFICIENT_PARTICIPANTS")
    if any(counts.get(s,0)<MIN_SLICE for s in slices):blockers.append("INSUFFICIENT_SLICE_COVERAGE")
    if tv>MAX_TV_DRIFT:blockers.append("SLICE_DISTRIBUTION_DRIFT")
    violations=sum(r["constraint_violation"] for r in rows)
    if violations:blockers.append("OBSERVED_CONSTRAINT_VIOLATION")
    if max(regrets)>MAX_REGRET_PAISE or sum(regrets)/n>MAX_MEAN_REGRET_PAISE:blockers.append("UTILITY_REGRET")
    if interval is None or interval["mean"]<MIN_PREFERENCE_LIFT or interval["lower"]<=0:blockers.append("PREFERENCE_LIFT_NOT_ESTABLISHED")
    if cal_interval is None or cal_interval["upper"]>0:blockers.append("CALIBRATION_BENEFIT_NOT_ESTABLISHED")
    return {"schema":"offline-promotion-evidence-v1","status":"BLOCKED" if blockers else "ELIGIBLE_FOR_INDEPENDENT_REVIEW",
            "deployment_authorized":False,"label_source":label_source,"participants":n,
            "model_sha256":model_sha256,"policy_sha256":policy_sha256,"blockers":blockers,
            "preference_delta":interval,"calibration_brier_delta":cal_interval,
            "observed_constraint_violations":violations,"max_regret_paise":max(regrets),
            "mean_regret_paise":sum(regrets)/n,"slice_distribution_tv":tv,
            "slice_counts":dict(sorted(counts.items())),
            "notice":"Proposed offline engineering screen only. Provenance, consent, fairness, issuer terms and deployment authorization require independent review."}
