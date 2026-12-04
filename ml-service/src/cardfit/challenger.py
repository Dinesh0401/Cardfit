"""Offline challenger boundary. Never modifies a domain decision or promotes a model."""
from math import isfinite
from .catalog import nonnegative


def bounded_order(decision, preference_scores, tolerance_paise=0):
    """Reorder only the utility band near the champion.

    Missing/nonfinite scores fall back to deterministic order. All candidates
    must already be positive eligible passes in the domain decision. The
    regret bound concerns the top choice and the enumerated scenario set only.
    This function is experimental and must not be exposed to untrusted inputs.
    """
    nonnegative(tolerance_paise, "utility tolerance")
    ids = tuple(decision["recommended_card_ids"])
    if decision["status"] == "ABSTAIN":
        if ids:
            raise ValueError("abstention cannot contain recommendations")
        return ()
    if decision["status"] != "RECOMMEND" or not ids or len(set(ids)) != len(ids):
        raise ValueError("invalid champion result")
    eligible = {}
    for row in decision["evaluation"]:
        if row["eligibility"] == "PASS" and row["decision_reason"] == "POSITIVE_CONSERVATIVE_VALUE":
            value = row["worst_incremental_paise"]
            if type(value) is not int or value <= 0 or row["card_id"] in eligible:
                raise ValueError("invalid eligible candidate")
            eligible[row["card_id"]] = value
    if set(ids) != set(eligible) or ids != tuple(sorted(eligible, key=lambda k: (-eligible[k], k))):
        raise ValueError("inconsistent champion candidate set")
    top = eligible[ids[0]]
    band = tuple(k for k in ids if top - eligible[k] <= tolerance_paise)
    try:
        scores = {k: float(preference_scores[k]) for k in band}
    except (KeyError, TypeError, ValueError, OverflowError):
        return ids
    if any(not isfinite(v) or not 0 <= v <= 1 for v in scores.values()):
        return ids
    return tuple(sorted(band, key=lambda k: (-scores[k], -eligible[k], k))) + tuple(k for k in ids if k not in band)
