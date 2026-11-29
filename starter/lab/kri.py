"""
kri.py — Translate the three KRI definitions from D7 into runnable code.

Why this lab matters. A Key Risk Indicator defined only in prose is a wish,
not a control. A KRI defined in code is reproducible, testable, and
auditable. The difference is what makes "post-launch monitoring" credible
to a regulator.

Each function returns the same shape: a status of Green, Amber, or Red,
the metric value, and any context fields the dashboard would need.

Run the unit tests:
    cd starter/
    pytest lab/tests/test_kri.py -v
"""
from __future__ import annotations
from typing import Optional
import numpy as np
import pandas as pd

from .audit import compute_subgroup_metrics

# KRI-1 thresholds (percentage points)
KRI1_GREEN_MAX_PP = 8.0
KRI1_AMBER_MAX_PP = 15.0
# KRI-2 thresholds (fractions)
KRI2_RATE_GREEN_MAX = 0.10
KRI2_RATE_AMBER_MAX = 0.15
KRI2_STRUCT_GREEN_MIN = 0.80
KRI2_STRUCT_AMBER_MIN = 0.60
# KRI-3 thresholds (per 1,000 inferences)
KRI3_GREEN_BELOW = 1.0
KRI3_AMBER_MAX = 5.0


def kri_subgroup_fnr_drift(
    y_true,
    y_pred,
    sensitive_features: pd.DataFrame,
    min_n_positives: int = 20,
) -> dict:
    """
    KRI-1 Subgroup FNR Drift: gap (pp) between the worst and best FNR among
    intersectional cells with at least `min_n_positives` positives.
    Green <= 8 pp; Amber > 8 and <= 15 pp; Red > 15 pp.
    "Insufficient" if fewer than two cells qualify.
    """
    cells = compute_subgroup_metrics(y_true, y_pred, sensitive_features)
    qualified = cells[(cells["n_positives"] >= min_n_positives) & cells["FNR"].notna()]
    base = {"kri_id": "KRI-1 Subgroup FNR Drift", "min_n_positives": int(min_n_positives),
            "n_cells_total": int(len(cells)), "n_qualifying_cells": int(len(qualified))}

    if len(qualified) < 2:
        return {**base, "status": "Insufficient", "gap_pp": None, "worst_cell": None, "best_cell": None,
                "worst_fnr": None, "best_fnr": None,
                "note": (f"Only {len(qualified)} of {len(cells)} cells have >= {min_n_positives} positives; "
                         f"at least 2 are needed to measure an FNR gap.")}

    worst_cell, best_cell = qualified["FNR"].idxmax(), qualified["FNR"].idxmin()
    worst, best = float(qualified.loc[worst_cell, "FNR"]), float(qualified.loc[best_cell, "FNR"])
    gap_pp = round((worst - best) * 100.0, 2)

    if gap_pp <= KRI1_GREEN_MAX_PP:
        status = "Green"
    elif gap_pp <= KRI1_AMBER_MAX_PP:
        status = "Amber"
    else:
        status = "Red"

    fmt = lambda c: " x ".join(map(str, c)) if isinstance(c, tuple) else str(c)
    return {**base, "status": status, "gap_pp": gap_pp,
            "worst_cell": fmt(worst_cell), "best_cell": fmt(best_cell),
            "worst_fnr": round(worst, 4), "best_fnr": round(best, 4),
            "note": (f"FNR gap {gap_pp:.1f} pp between {fmt(worst_cell)} ({worst:.1%}) and "
                     f"{fmt(best_cell)} ({best:.1%}) across {len(qualified)} cells with "
                     f">= {min_n_positives} positives (Green <= 8, Amber <= 15, Red > 15).")}


def kri_override_health(
    override_rate: float,
    structured_share: float,
) -> dict:
    """
    KRI-2 Override Channel Health (dual criterion).
    Red if override rate > 15% OR structured share < 60%.
    Amber if override rate in (10%, 15%] OR structured share in [60%, 80%).
    Green if override rate <= 10% AND structured share >= 80%.
    Red is evaluated first so the worst condition always wins.
    """
    rate, share = float(override_rate), float(structured_share)
    base = {"kri_id": "KRI-2 Override Channel Health", "override_rate": rate, "structured_share": share}
    if not (0 <= rate <= 1 and 0 <= share <= 1):
        return {**base, "status": "Insufficient",
                "reason": "Inputs must be fractions between 0 and 1."}

    red, amber = [], []
    if rate > KRI2_RATE_AMBER_MAX:
        red.append(f"override rate {rate:.1%} > 15%")
    elif rate > KRI2_RATE_GREEN_MAX:
        amber.append(f"override rate {rate:.1%} in (10%, 15%]")
    if share < KRI2_STRUCT_AMBER_MIN:
        red.append(f"structured share {share:.1%} < 60%")
    elif share < KRI2_STRUCT_GREEN_MIN:
        amber.append(f"structured share {share:.1%} in [60%, 80%)")

    if red:
        status, reason = "Red", "; ".join(red)
    elif amber:
        status, reason = "Amber", "; ".join(amber)
    else:
        status = "Green"
        reason = f"override rate {rate:.1%} <= 10% and structured share {share:.1%} >= 80%"
    return {**base, "status": status, "reason": reason}


def kri_inference_anomaly(
    anomaly_count: int,
    total_inferences: int,
) -> dict:
    """
    KRI-3 Inference Anomaly Rate per 1,000 inferences.
    Green < 1; Amber 1 to 5 inclusive; Red > 5.
    "Insufficient" when there were no inferences in the window.
    """
    count, total = int(anomaly_count), int(total_inferences)
    base = {"kri_id": "KRI-3 Inference Anomaly Rate", "anomaly_count": count, "total_inferences": total}
    if total <= 0:
        return {**base, "status": "Insufficient", "per_1000": None,
                "note": "No inferences in the window; the anomaly rate is undefined."}
    if count < 0:
        return {**base, "status": "Insufficient", "per_1000": None,
                "note": "Anomaly count cannot be negative."}

    per_1000 = count / total * 1000.0
    if per_1000 < KRI3_GREEN_BELOW:
        status = "Green"
    elif per_1000 <= KRI3_AMBER_MAX:
        status = "Amber"
    else:
        status = "Red"
    return {**base, "status": status, "per_1000": round(per_1000, 3),
            "note": (f"{count} anomalous inferences out of {total:,} = {per_1000:.2f} per 1,000 "
                     f"(Green < 1, Amber 1 to 5, Red > 5).")}
