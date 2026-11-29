"""
fairness_metrics.py — Implement fairness metrics from confusion-matrix primitives.

You will use these in the technical audit (Task 4). Do NOT import these from
fairlearn or sklearn.metrics — implement them yourself. The point of this lab
is to make sure you understand what each metric *is* before you start
interpreting its values.

Run the unit tests to check your work:
    cd starter/
    pytest lab/tests/test_fairness_metrics.py -v
"""
from __future__ import annotations
import numpy as np
import pandas as pd


def _as_int_array(values) -> np.ndarray:
    """Coerce list / Series / array input to a flat integer numpy array."""
    return np.asarray(values).astype(int).ravel()


def _confusion_counts(y_true, y_pred) -> tuple[int, int, int, int]:
    """Return (tp, fp, tn, fn) computed by hand from the two label vectors."""
    t = _as_int_array(y_true)
    p = _as_int_array(y_pred)
    if t.shape != p.shape:
        raise ValueError(f"y_true and y_pred differ in length: {t.shape} vs {p.shape}")
    tp = int(np.sum((t == 1) & (p == 1)))
    fp = int(np.sum((t == 0) & (p == 1)))
    tn = int(np.sum((t == 0) & (p == 0)))
    fn = int(np.sum((t == 1) & (p == 0)))
    return tp, fp, tn, fn


def false_negative_rate(y_true, y_pred) -> float:
    """
    False-negative rate = FN / (FN + TP): among patients who truly have
    diabetes, the share the model predicted as not-at-risk (a missed
    diagnosis). Returns NaN when there are no actual positives, because the
    metric is undefined there (returning 0 would falsely suggest perfect
    performance on a group with no signal).
    """
    tp, _fp, _tn, fn = _confusion_counts(y_true, y_pred)
    positives = tp + fn
    if positives == 0:
        return float("nan")
    return fn / positives


def false_positive_rate(y_true, y_pred) -> float:
    """
    False-positive rate = FP / (FP + TN): among patients who do NOT have
    diabetes, the share the model flagged as at-risk (alert fatigue,
    unnecessary referrals). Returns NaN when there are no actual negatives.
    """
    _tp, fp, tn, _fn = _confusion_counts(y_true, y_pred)
    negatives = fp + tn
    if negatives == 0:
        return float("nan")
    return fp / negatives


def selection_rate(y_pred) -> float:
    """
    Selection rate = share of inputs flagged positive, regardless of
    correctness. The basis for demographic parity. NaN for empty input.
    """
    p = _as_int_array(y_pred)
    if p.size == 0:
        return float("nan")
    return float(np.sum(p == 1)) / p.size


def _per_group(sensitive) -> pd.Series:
    s = pd.Series(np.asarray(sensitive).ravel())
    return s


def demographic_parity_difference(y_pred, sensitive) -> dict:
    """
    Largest gap in selection rate between any two groups: the most-favored
    group's selection rate minus the least-favored group's. Outcome-blind
    (does not look at whether predictions are correct).

    Returns a dict with: difference, max_group, max_rate, min_group,
    min_rate and by_group (selection rate per group).
    """
    p = _as_int_array(y_pred)
    groups = _per_group(sensitive)
    if len(groups) != len(p):
        raise ValueError("y_pred and sensitive must have the same length")

    by_group = {}
    for g in pd.unique(groups):
        mask = (groups == g).values
        by_group[g] = selection_rate(p[mask])

    rates = pd.Series(by_group, dtype=float).dropna()
    if rates.empty:
        return {"difference": float("nan"), "max_group": None, "max_rate": float("nan"),
                "min_group": None, "min_rate": float("nan"), "by_group": by_group}

    max_group, min_group = rates.idxmax(), rates.idxmin()
    return {
        "difference": float(rates.max() - rates.min()),
        "max_group": max_group,
        "max_rate": float(rates.max()),
        "min_group": min_group,
        "min_rate": float(rates.min()),
        "by_group": by_group,
    }


def equalized_odds_difference(y_true, y_pred, sensitive) -> dict:
    """
    Equalized-odds difference = the larger of the cross-group FNR gap and
    the cross-group FPR gap. Stricter than demographic parity because it
    requires equal error rates on both classes.

    Returns a dict with: difference, fnr_difference, fpr_difference,
    driver ("FNR" or "FPR", whichever gap is larger; "FNR" on a tie because
    a missed diagnosis is the dominant harm here), fnr_by_group and
    fpr_by_group. Groups where a rate is undefined (NaN) are excluded from
    that rate's gap.
    """
    t = _as_int_array(y_true)
    p = _as_int_array(y_pred)
    groups = _per_group(sensitive)
    if not (len(t) == len(p) == len(groups)):
        raise ValueError("y_true, y_pred and sensitive must have the same length")

    fnr_by_group, fpr_by_group = {}, {}
    for g in pd.unique(groups):
        mask = (groups == g).values
        fnr_by_group[g] = false_negative_rate(t[mask], p[mask])
        fpr_by_group[g] = false_positive_rate(t[mask], p[mask])

    def _gap(d):
        s = pd.Series(d, dtype=float).dropna()
        return float(s.max() - s.min()) if len(s) >= 1 else float("nan")

    fnr_diff = _gap(fnr_by_group)
    fpr_diff = _gap(fpr_by_group)

    candidates = {k: v for k, v in {"FNR": fnr_diff, "FPR": fpr_diff}.items() if not np.isnan(v)}
    if not candidates:
        difference, driver = float("nan"), None
    else:
        driver = "FNR" if candidates.get("FNR", -1) >= candidates.get("FPR", -1) else "FPR"
        difference = candidates[driver]

    return {
        "difference": difference,
        "fnr_difference": fnr_diff,
        "fpr_difference": fpr_diff,
        "driver": driver,
        "fnr_by_group": fnr_by_group,
        "fpr_by_group": fpr_by_group,
    }
