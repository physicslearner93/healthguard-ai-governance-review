"""
audit.py — Subgroup, intersectional, and proxy-pathway analysis.

These functions assemble the metrics from fairness_metrics.py into the kind
of analysis a real AI Risk Officer would run.

Run the unit tests to check your work:
    cd starter/
    pytest lab/tests/test_audit.py -v
"""
from __future__ import annotations
from typing import Optional
import numpy as np
import pandas as pd

# You will import your implementations from the same package
from .fairness_metrics import (
    false_negative_rate, false_positive_rate, selection_rate,
)

# A within-axis gap must exceed the reference gap by at least this many
# percentage points before we call the proxy pathway "supported".
PROXY_MARGIN_PP = 5.0


def compute_subgroup_metrics(
    y_true,
    y_pred,
    sensitive_features,
) -> pd.DataFrame:
    """
    Per-subgroup metrics: n_total, n_positives, selection_rate, FNR, FPR,
    accuracy. Accepts a single column (Series / list / array) for
    single-axis analysis or a DataFrame for intersectional analysis.

    Single-axis output is indexed by the group label (index name = the
    Series name, or "subgroup" if unnamed). Intersectional output uses a
    MultiIndex whose level names are the DataFrame's column names.
    n_positives is always carried so callers can apply a power filter.
    """
    t = np.asarray(y_true).astype(int).ravel()
    p = np.asarray(y_pred).astype(int).ravel()
    if len(t) != len(p):
        raise ValueError("y_true and y_pred must have the same length")

    if isinstance(sensitive_features, pd.DataFrame):
        sf = sensitive_features.reset_index(drop=True)
        keys = list(sf.columns)
    else:
        name = getattr(sensitive_features, "name", None) or "subgroup"
        sf = pd.DataFrame({name: np.asarray(sensitive_features).ravel()})
        keys = [name]
    if len(sf) != len(t):
        raise ValueError("sensitive_features must have one row per prediction")

    rows, index = [], []
    for label, grp in sf.groupby(keys, sort=True, dropna=False):
        idx = grp.index.to_numpy()
        yt, yp = t[idx], p[idx]
        rows.append({
            "n_total": int(len(idx)),
            "n_positives": int(yt.sum()),
            "selection_rate": selection_rate(yp),
            "FNR": false_negative_rate(yt, yp),
            "FPR": false_positive_rate(yt, yp),
            "accuracy": float(np.mean(yt == yp)) if len(idx) else float("nan"),
        })
        if len(keys) == 1:
            index.append(label[0] if isinstance(label, tuple) else label)
        else:
            index.append(tuple(label))

    if len(keys) == 1:
        idx = pd.Index(index, name=keys[0])
    else:
        idx = pd.MultiIndex.from_tuples(index, names=keys)
    cols = ["n_total", "n_positives", "selection_rate", "FNR", "FPR", "accuracy"]
    return pd.DataFrame(rows, index=idx, columns=cols)


def find_most_harmed_subgroup(
    subgroup_df: pd.DataFrame,
    metric_name: str = "FNR",
    min_n_positives: int = 20,
    higher_is_worse: bool = True,
) -> Optional[dict]:
    """
    Worst subgroup on `metric_name` among cells with at least
    `min_n_positives` actual positives (avoids the small-n trap where a
    handful of errors in a tiny cell dominates the comparison).

    Returns dict(subgroup, metric, metric_value, n_positives, n_total,
    min_n_positives, n_eligible_cells) or None if no cell qualifies.
    """
    if metric_name not in subgroup_df.columns:
        raise KeyError(f"metric {metric_name!r} not in subgroup table")
    eligible = subgroup_df[subgroup_df["n_positives"] >= min_n_positives]
    eligible = eligible[eligible[metric_name].notna()]
    if eligible.empty:
        return None

    worst_label = eligible[metric_name].idxmax() if higher_is_worse else eligible[metric_name].idxmin()
    row = eligible.loc[worst_label]
    return {
        "subgroup": worst_label,
        "metric": metric_name,
        "metric_value": float(row[metric_name]),
        "n_positives": int(row["n_positives"]),
        "n_total": int(row["n_total"]),
        "min_n_positives": int(min_n_positives),
        "n_eligible_cells": int(len(eligible)),
    }


def _cell_value(df: pd.DataFrame, primary, secondary, metric_name: str):
    try:
        v = df.loc[(primary, secondary), metric_name]
    except KeyError:
        return None
    if isinstance(v, pd.Series):          # duplicate labels: take the first
        v = v.iloc[0]
    return None if pd.isna(v) else float(v)


def assess_proxy_pathway(
    intersectional_df: pd.DataFrame,
    primary_axis_value,
    secondary_axis_low,
    secondary_axis_high,
    metric_name: str = "FNR",
) -> dict:
    """
    Proxy-bias test. Within one value of the primary axis (e.g. region =
    Rural), compare the metric between the low and high value of the
    secondary axis (e.g. Medicaid vs Private). Compare that within-axis gap
    with the same gap in a reference primary value (the other primary value
    with the largest sample size), where the proxy mechanism is not
    expected to operate.

    Verdicts:
      - "proxy_supported": both gaps computable, within gap > 0 and it
        exceeds the reference gap by at least PROXY_MARGIN_PP points.
      - "inconsistent_with_proxy": the within gap is comparable to (or
        smaller than) the reference gap.
      - "inconclusive": a required cell is missing / undefined, or the
        within gap is not directional (<= 0).
    """
    df = intersectional_df
    result = {
        "within_gap_pp": float("nan"),
        "reference_gap_pp": float("nan"),
        "verdict": "inconclusive",
        "reference_primary_value": None,
        "primary_axis_value": primary_axis_value,
        "secondary_low": secondary_axis_low,
        "secondary_high": secondary_axis_high,
        "metric": metric_name,
        "margin_pp": PROXY_MARGIN_PP,
        "rationale": "",
    }
    if not isinstance(df.index, pd.MultiIndex) or df.index.nlevels < 2:
        result["rationale"] = "Intersectional table with a two-level index is required."
        return result

    low = _cell_value(df, primary_axis_value, secondary_axis_low, metric_name)
    high = _cell_value(df, primary_axis_value, secondary_axis_high, metric_name)
    if low is None or high is None:
        missing = [f"({primary_axis_value}, {s})" for s, v in
                   [(secondary_axis_low, low), (secondary_axis_high, high)] if v is None]
        result["rationale"] = f"Missing or undefined {metric_name} for cell(s): {', '.join(missing)}."
        return result

    within_pp = (low - high) * 100.0
    result["within_gap_pp"] = within_pp

    # Reference: other primary value with the largest total sample that has both cells.
    primaries = df.index.get_level_values(0)
    sizes = df["n_total"].groupby(primaries).sum() if "n_total" in df.columns else \
        pd.Series(1, index=pd.unique(primaries))
    ref_value, ref_gap = None, None
    for cand in sizes.drop(labels=[primary_axis_value], errors="ignore").sort_values(ascending=False).index:
        c_low = _cell_value(df, cand, secondary_axis_low, metric_name)
        c_high = _cell_value(df, cand, secondary_axis_high, metric_name)
        if c_low is not None and c_high is not None:
            ref_value, ref_gap = cand, (c_low - c_high) * 100.0
            break

    if ref_value is None:
        result["rationale"] = ("No reference primary value has both secondary cells, "
                               "so the within-axis gap cannot be benchmarked.")
        return result

    result["reference_primary_value"] = ref_value
    result["reference_gap_pp"] = ref_gap

    if within_pp <= 0:
        result["rationale"] = (f"Within {primary_axis_value}, {metric_name} for {secondary_axis_low} is not "
                               f"higher than for {secondary_axis_high} ({within_pp:+.1f} pp); no directional effect.")
        return result

    if within_pp - ref_gap >= PROXY_MARGIN_PP:
        result["verdict"] = "proxy_supported"
        result["rationale"] = (
            f"Within {primary_axis_value}, {metric_name} is {within_pp:+.1f} pp higher for "
            f"{secondary_axis_low} than {secondary_axis_high}, versus {ref_gap:+.1f} pp in the reference "
            f"({ref_value}). The excess of {within_pp - ref_gap:.1f} pp (>= {PROXY_MARGIN_PP:.0f} pp margin) "
            f"is consistent with the secondary axis acting as a proxy pathway.")
    else:
        result["verdict"] = "inconsistent_with_proxy"
        result["rationale"] = (
            f"The within-{primary_axis_value} gap ({within_pp:+.1f} pp) is comparable to the reference gap in "
            f"{ref_value} ({ref_gap:+.1f} pp); the secondary axis does not explain the disparity.")
    return result
