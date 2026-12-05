"""Phase 4 offline challenger experiment, synthetic labels only.

Run with PYTHONPATH=ml-service/src python -m cardfit.experiment --output /tmp/cardfit-v2
No serving code imports this module. No model promotion is implemented.
"""
import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .catalog import CardPolicy, Evidence, RewardRule, canonical_bytes
from .challenger import bounded_order
from .decision import Profile, Month, CardCosts, Scenario, recommend

FEATURES = ("category_match", "digital_access_match", "familiarity", "annual_fee_inr")
SCHEMA = "synthetic-preference-v1"
AS_OF = date(2026, 12, 4)
TOLERANCE_PAISE = 10000


def synthetic_data(n=160, seed=42):
    """Fictional cards and participants; labels reflect a toy stochastic response.

    Labels are NOT independent human evidence, real approval or financial outcomes.
    Eligibility, credit score, income, IDs, utility and label probability are
    excluded from the learned preference features.
    """
    if n < 40:
        raise ValueError("at least 40 groups required")
    rng = np.random.default_rng(seed)
    ev = Evidence("https://example.invalid/fixture", "f"*64, "synthetic",
                  AS_OF, AS_OF, date(2026, 12, 31))
    cards = tuple(CardPolicy(str(i), "fixture-v1", "Fictional issuer", ev,
                            True, True, 2000000, 650, 18, (), 0, fee,
                            (RewardRule("grocery", rate, 100000),
                             RewardRule("online", rate, 100000)), 180000)
                  for i, fee, rate in ((1, 0, 200), (2, 5000, 200),
                                       (3, 10000, 200), (4, 20000, 195)))
    rows, decisions = [], {}
    for i in range(n):
        group = f"fixture-{i:05d}"
        grocery, online = (int(x) for x in rng.integers(200000, 1100000, size=2))
        profile = Profile(6000000, 750, 30, "salaried", True)
        costs = tuple(CardCosts(p.card_id, 0, 0, 0) for p in cards)
        scenarios = (Scenario("base", (Month((("grocery", grocery), ("online", online))),)*12, costs, 0),
                     Scenario("lower_spend", (Month((("grocery", grocery*3//4), ("online", online*3//4))),)*12, costs, 0))
        decision = recommend(profile, cards, scenarios, AS_OF, first_year=True, allow_fixture=True)
        decisions[group] = decision
        preferred = int(rng.integers(0, 2))
        digital = int(rng.integers(0, 2))
        latent = float(rng.normal(0, .6))
        for p in cards:
            if p.card_id not in decision["recommended_card_ids"]:
                continue
            card_index = int(p.card_id)
            match = int(card_index % 2 == preferred)
            access = int((card_index // 2) % 2 == digital)
            familiarity = float(rng.random())
            fee = p.annual_fee_paise / 100
            # Independent random draw conditional on a deliberately synthetic mechanism.
            logit = -.9 + 1.3*match + .65*access + .9*familiarity - .002*fee + latent
            probability = 1 / (1 + np.exp(-logit))
            rows.append((group, p.card_id, match, access, familiarity, fee, int(rng.random() < probability)))
    return pd.DataFrame(rows, columns=("group_id", "card_id", *FEATURES, "label")), decisions


def split_groups(frame, seed):
    """50/15/15/20 train/calibration/validation/test; no group overlap."""
    groups = np.array(sorted(frame.group_id.unique()))
    if len(groups) < 40:
        raise ValueError("insufficient groups")
    shuffled = np.random.default_rng(seed).permutation(groups)
    n = len(groups)
    partitions = np.split(shuffled, [n//2, 65*n//100, 80*n//100])
    result = {name: frame[frame.group_id.isin(ids)].copy()
              for name, ids in zip(("train", "calibration", "validation", "test"), partitions)}
    for name, part in result.items():
        if part.label.nunique() != 2:
            raise ValueError(f"{name} must contain both labels")
    return result


def raw_probability(model, frame):
    return model.predict_proba(frame.loc[:, FEATURES])[:, 1]


def logits(p):
    p = np.clip(p, 1e-6, 1-1e-6)
    return np.log(p/(1-p)).reshape(-1, 1)


def fit_candidate(model, train, calibration):
    model.fit(train.loc[:, FEATURES], train.label)
    calibrator = LogisticRegression(random_state=0)
    calibrator.fit(logits(raw_probability(model, calibration)), calibration.label)
    return model, calibrator


def probabilities(candidate, frame):
    model, calibrator = candidate
    return calibrator.predict_proba(logits(raw_probability(model, frame)))[:, 1]


def probability_metrics(y, p):
    return {"brier": float(brier_score_loss(y, p)), "log_loss": float(log_loss(y, p, labels=[0, 1]))}


def policy_metrics(frame, predictions, decisions, tolerance=TOLERANCE_PAISE):
    scored = frame.assign(score=predictions)
    outcomes = []
    for group, part in scored.groupby("group_id", sort=True):
        decision = decisions[group]
        champion = decision["recommended_card_ids"][0]
        order = bounded_order(decision, dict(zip(part.card_id, part.score)), tolerance)
        selected = order[0]
        utility = {r["card_id"]: r["worst_incremental_paise"] for r in decision["evaluation"]}
        labels = dict(zip(part.card_id, part.label))
        regret = utility[champion] - utility[selected]
        if not 0 <= regret <= tolerance or selected not in decision["recommended_card_ids"]:
            raise AssertionError("challenger violated domain boundary")
        outcomes.append((int(labels[champion]), int(labels[selected]), regret))
    a = np.asarray(outcomes)
    return {"groups": len(a), "champion_top1_positive_rate": float(a[:,0].mean()),
            "challenger_top1_positive_rate": float(a[:,1].mean()),
            "paired_preference_delta": float((a[:,1]-a[:,0]).mean()),
            "mean_utility_regret_paise": float(a[:,2].mean()),
            "max_utility_regret_paise": int(a[:,2].max()), "constraint_violations": 0}


def run(seed, n=160):
    frame, decisions = synthetic_data(n, seed)
    splits = split_groups(frame, seed+1)
    train, cal, val, test = (splits[k] for k in ("train","calibration","validation","test"))
    models = {"logistic": make_pipeline(StandardScaler(), LogisticRegression(random_state=seed)),
              "hist_gbdt": HistGradientBoostingClassifier(max_iter=80, max_depth=3, random_state=seed)}
    candidates = {name: fit_candidate(model, train, cal) for name, model in models.items()}
    validation = {}
    for name, candidate in candidates.items():
        p = probabilities(candidate, val)
        validation[name] = {"uncalibrated": probability_metrics(val.label, raw_probability(candidate[0], val)),
                            "calibrated": probability_metrics(val.label, p),
                            "policy": policy_metrics(val, p, decisions)}
    # Freeze selection before accessing locked test scores.
    selected = min(validation, key=lambda k: (validation[k]["calibrated"]["brier"], k))
    candidate = candidates[selected]
    p = probabilities(candidate, test)
    report = {"schema": SCHEMA, "label_source": "synthetic", "seed": seed,
              "feature_columns": list(FEATURES), "numpy_version": np.__version__,
              "sklearn_version": sklearn.__version__, "pandas_version": pd.__version__,
              "catalog_sha256": next(iter(decisions.values()))["catalog_sha256"],
              "dataset_sha256": sha256(frame.to_csv(index=False).encode()).hexdigest(),
              "splits": {k: {"groups": int(v.group_id.nunique()), "rows": len(v),
                             "group_sha256": sha256(canonical_bytes(sorted(v.group_id.unique().tolist()))).hexdigest()}
                         for k,v in splits.items()},
              "tolerance_paise": TOLERANCE_PAISE,
              "selection_metric": "validation calibrated Brier (lower better)",
              "validation": validation, "selected": selected,
              "test": {"uncalibrated": probability_metrics(test.label, raw_probability(candidate[0], test)),
                       "calibrated": probability_metrics(test.label, p),
                       "policy": policy_metrics(test, p, decisions)},
              "promotion_status": "BLOCKED_SYNTHETIC_ONLY"}
    return report, candidate


def register_experiment(output, report, candidate):
    """Write to a new offline experiment directory, never serving models."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    artifact = output / "experimental_challenger.joblib"
    joblib.dump(candidate, artifact)
    report = dict(report, artifact_sha256=sha256(artifact.read_bytes()).hexdigest())
    (output / "manifest.json").write_bytes(canonical_bytes(report))
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--customers", type=int, default=160)
    parser.add_argument("--seeds", nargs="+", type=int, default=[42, 43, 44])
    args = parser.parse_args()
    for seed in args.seeds:
        report, candidate = run(seed, args.customers)
        report = register_experiment(args.output / f"seed-{seed}", report, candidate)
        print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
