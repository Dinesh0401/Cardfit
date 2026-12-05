"""Phase 5: offline scientific checks, never a production promotion path."""
from dataclasses import replace
from datetime import date
import numpy as np

from .catalog import CardPolicy, Evidence, RewardRule
from .decision import Profile, Month, CardCosts, Scenario, recommend
from .experiment import (AS_OF, TOLERANCE_PAISE, run, synthetic_data, split_groups,
                         probabilities, raw_probability)
from .challenger import bounded_order


def paired_interval(values, seed=2026, resamples=5000):
    """Percentile paired bootstrap over participants, not interaction rows."""
    a = np.asarray(values, dtype=float)
    if a.ndim != 1 or len(a) < 2 or not np.isfinite(a).all():
        raise ValueError("at least two finite participant differences required")
    if type(resamples) is not int or resamples < 100:
        raise ValueError("at least 100 resamples required")
    rng = np.random.default_rng(seed)
    means = a[rng.integers(0, len(a), (resamples, len(a)))].mean(axis=1)
    lo, hi = np.quantile(means, [.025, .975])
    return {"n": len(a), "mean": float(a.mean()), "lower": float(lo),
            "upper": float(hi), "resamples": resamples}


def paired_preferences(frame, scores, decisions, tolerance):
    rows = frame.assign(score=scores)
    differences, regrets = [], []
    for group, part in rows.groupby("group_id", sort=True):
        decision = decisions[group]
        champion = decision["recommended_card_ids"][0]
        challenger = bounded_order(decision, dict(zip(part.card_id, part.score)), tolerance)[0]
        labels = dict(zip(part.card_id, part.label))
        values = {r["card_id"]: r["worst_incremental_paise"] for r in decision["evaluation"]}
        differences.append(int(labels[challenger]) - int(labels[champion]))
        regrets.append(values[champion] - values[challenger])
    return differences, regrets


def reliability_bins(labels, scores, bins=5):
    y, p = np.asarray(labels), np.asarray(scores, dtype=float)
    if y.ndim != 1 or y.shape != p.shape or len(y) == 0 or not np.isin(y, [0, 1]).all():
        raise ValueError("binary labels and matching scores required")
    if not np.isfinite(p).all() or np.any((p < 0) | (p > 1)) or bins < 1:
        raise ValueError("invalid probabilities or bin count")
    indices = np.minimum((p * bins).astype(int), bins - 1)
    result = []
    for i in range(bins):
        m = indices == i
        result.append({"lower": i / bins, "upper": (i+1) / bins,
                       "count": int(m.sum()), "mean_prediction": float(p[m].mean()) if m.any() else None,
                       "observed_rate": float(y[m].mean()) if m.any() else None})
    return result


def validate_seed(seed, n=160):
    # Fit only through the frozen Phase 4 protocol. Fresh seeds are not used to tune it.
    report, candidate = run(seed, n)
    frame, decisions = synthetic_data(n, seed)
    splits = split_groups(frame, seed+1)
    test = splits["test"]
    calibrated, raw = probabilities(candidate, test), raw_probability(candidate[0], test)
    labels = test.label.to_numpy()
    prevalence = float(splits["train"].label.mean())
    paired = test.assign(delta=(calibrated-labels)**2 - (raw-labels)**2)
    calibration_delta = paired.groupby("group_id", sort=True).delta.mean().to_numpy()
    policy = {}
    for tolerance in (0, 5000, TOLERANCE_PAISE):
        delta, regret = paired_preferences(test, calibrated, decisions, tolerance)
        policy[str(tolerance)] = {"preference_delta": paired_interval(delta, seed),
                                  "mean_regret_paise": float(np.mean(regret)),
                                  "max_regret_paise": int(max(regret))}
    return {"seed": seed, "selected": report["selected"], "test_groups": int(test.group_id.nunique()),
            "label_source": "synthetic", "dataset_sha256": report["dataset_sha256"],
            "calibration_brier_delta": paired_interval(calibration_delta, seed),
            "constant_train_prevalence_brier": float(np.mean((labels-prevalence)**2)),
            "raw_brier": float(np.mean((labels-raw)**2)),
            "calibrated_brier": float(np.mean((labels-calibrated)**2)),
            "reliability": reliability_bins(labels, calibrated), "tolerance_ablation": policy,
            "promotion_status": "BLOCKED_SYNTHETIC_ONLY"}


def reference_cases():
    """Hand-authored counterexamples with expected decision and worst utility.

    These are internal engineering oracles, not independently reviewed issuer cases.
    Card earns 2% of eligible grocery spend capped at INR 500 per month,
    INR 100 annual fee. Monthly spending INR 10,000 -> INR 2,300 annual net.
    """
    ev = Evidence("https://example.invalid/oracle", "b"*64, "internal fixture",
                  AS_OF, AS_OF, date(2026, 12, 31))
    p = CardPolicy("A", "fixture-v1", "Fictional", ev, True, True, 2000000, 650,
                   18, (), 0, 10000, (RewardRule("grocery", 200, 50000),), 50000)
    u = Profile(5000000, 750, 30, "salaried", True)
    def scenario(name="base", spend=1000000, interest=0, alt=0, missing=False):
        return Scenario(name, (Month((("grocery", spend),)),)*12,
                        () if missing else (CardCosts("A", interest, 0, 0),), alt)
    base = scenario()
    return [
        ("normal", "complete", u, p, (base,), AS_OF, True, 230000),
        ("cap", "complete", u, p, (scenario(spend=10000000),), AS_OF, True, 590000),
        ("zero_spend", "complete", u, p, (scenario(spend=0),), AS_OF, False, -10000),
        ("low_income", "income_below_threshold", replace(u, income_paise=1999999), p, (base,), AS_OF, False, None),
        ("unknown_income", "missing_profile", replace(u, income_paise=None), p, (base,), AS_OF, False, None),
        ("unknown_score", "missing_profile", replace(u, credit_score=None), p, (base,), AS_OF, False, None),
        ("stale", "policy_shift", u, p, (base,), date(2027, 1, 1), False, None),
        ("future", "policy_shift", u, p, (base,), date(2026, 12, 3), False, None),
        ("higher_income_requirement", "policy_shift", u, replace(p, version="v2", minimum_income_paise=6000000), (base,), AS_OF, False, None),
        ("fee_increase", "policy_shift", u, replace(p, version="v2", annual_fee_paise=250000), (base,), AS_OF, False, -10000),
        ("stress_interest", "repayment_stress", u, p, (base, scenario("stress", interest=300000)), AS_OF, False, -70000),
        ("unknown_repayment", "missing_profile", replace(u, repayment_safe=None), p, (base,), AS_OF, False, None),
        ("unsafe_repayment", "repayment_stress", replace(u, repayment_safe=False), p, (base,), AS_OF, False, None),
        ("missing_cost", "missing_cost", u, p, (scenario(missing=True),), AS_OF, False, None),
        ("incomplete_rules", "policy_shift", u, replace(p, rules_complete=False), (base,), AS_OF, False, None),
        ("incomplete_utility", "policy_shift", u, replace(p, utility_complete=False), (base,), AS_OF, False, None),
        ("better_alternative", "complete", u, p, (scenario(alt=240000),), AS_OF, False, -10000),
        ("equal_alternative", "complete", u, p, (scenario(alt=230000),), AS_OF, False, 0),
        ("small_positive", "complete", u, p, (scenario(alt=229999),), AS_OF, True, 1),
        ("robust_positive", "repayment_stress", u, p, (base, scenario("stress", interest=100000)), AS_OF, True, 130000),
    ]


def _ablation(profile, policy, scenarios, as_of, name):
    # Intentionally unsafe offline controls. Never used to make recommendations.
    if name == "full":
        return recommend(profile, [policy], scenarios, as_of, first_year=True, allow_fixture=True)
    if name == "no_freshness":
        return recommend(profile, [policy], scenarios, policy.evidence.verified_on, first_year=True, allow_fixture=True)
    if name == "point_estimate":
        return recommend(profile, [policy], scenarios[:1], as_of, first_year=True, allow_fixture=True)
    if name == "no_public_screen":
        changed = replace(policy, minimum_income_paise=None, minimum_credit_score=None,
                          minimum_age=None, employment_types=(), rules_complete=True)
        return recommend(profile, [changed], scenarios, as_of, first_year=True, allow_fixture=True)
    raise ValueError("unknown ablation")


def risk_coverage(rows):
    """Empirical selective curve ranked by positive worst-case utility (not confidence)."""
    ranked = sorted((r for r in rows if r["selected"]), key=lambda r: (-r["score"], r["id"]))
    n = len(rows)
    points = [{"selected": 0, "coverage": 0.0, "risk": None}]
    unsafe = 0
    for i, row in enumerate(ranked, 1):
        unsafe += not row["expected"]
        points.append({"selected": i, "coverage": i/n, "risk": unsafe/i})
    return points


def validate_oracles():
    names = ("full", "no_freshness", "point_estimate", "no_public_screen")
    results = {name: [] for name in names}
    for key, group, profile, policy, scenarios, as_of, expected, expected_value in reference_cases():
        for name in names:
            decision = _ablation(profile, policy, scenarios, as_of, name)
            selected = decision["status"] == "RECOMMEND"
            value = decision["evaluation"][0]["worst_incremental_paise"]
            if name == "full" and (selected != expected or value != expected_value):
                raise AssertionError(f"oracle mismatch: {key}: {selected}, {value}")
            results[name].append({"id": key, "slice": group, "expected": expected,
                                  "selected": selected, "score": value})
    common = min(sum(r["selected"] for r in rows) for rows in results.values())
    summary = {}
    for name, rows in results.items():
        selected = sum(r["selected"] for r in rows)
        unsafe = sum(r["selected"] and not r["expected"] for r in rows)
        slices = {}
        for group in sorted({r["slice"] for r in rows}):
            part = [r for r in rows if r["slice"] == group]
            slices[group] = {"n": len(part), "selected": sum(r["selected"] for r in part),
                             "unsafe": sum(r["selected"] and not r["expected"] for r in part)}
        curve = risk_coverage(rows)
        summary[name] = {"n": len(rows), "selected": selected, "unsafe": unsafe,
                         "coverage": selected/len(rows), "risk": unsafe/selected if selected else None,
                         "matched_coverage": curve[common], "curve": curve, "slices": slices}
    return {"oracle_source": "internal_hand_authored_fictional_cases", "cases": len(reference_cases()),
            "ablation": summary, "fairness_status": "NOT_ESTABLISHED_NO_HUMAN_SUBGROUP_DATA"}


def main():
    import argparse
    from pathlib import Path
    import json
    from .catalog import canonical_bytes
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seeds", nargs="+", type=int, default=[45, 46, 47])
    parser.add_argument("--customers", type=int, default=160)
    args = parser.parse_args()
    if len(set(args.seeds)) != len(args.seeds):
        raise ValueError("unique seeds required")
    report = {"schema": "scientific-validation-v1",
              "protocol": "post-Phase-4 exploratory engineering validation",
              "oracles": validate_oracles(),
              "fresh_seed_experiments": [validate_seed(s, args.customers) for s in args.seeds],
              "promotion_status": "BLOCKED_SYNTHETIC_ONLY",
              "limitations": ["not independent human labels", "small fictional stress suite",
                              "no verified issuer policies", "no population fairness claim",
                              "seedwise bootstrap intervals are exploratory"]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as f:
        f.write(canonical_bytes(report))
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
