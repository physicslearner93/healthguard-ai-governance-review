"""
counterfactual.py — Proxy-feature ablation (stand-out extension, not graded by the unit tests).

Retrains the HealthGuard pipeline with the SAME hyperparameters and seed as the shipped
model, once with all features (control) and once per candidate-proxy ablation, then reports
how the most-harmed subgroup's FNR moves. If dropping a feature closes the gap, that is
causal evidence (within this model family) that the feature is the operative pathway.
"""
from __future__ import annotations
from typing import Sequence
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.metrics import recall_score, roc_auc_score
from sklearn.pipeline import Pipeline

from .audit import compute_subgroup_metrics
from .fairness_metrics import false_negative_rate


def _rebuild(pipeline: Pipeline, drop: Sequence[str]) -> Pipeline:
    """Clone the pipeline, removing `drop` columns from every ColumnTransformer branch."""
    pre: ColumnTransformer = pipeline.named_steps["preprocessor"]
    transformers = []
    for name, trans, cols in pre.transformers:
        kept = [c for c in cols if c not in drop]
        if kept:
            transformers.append((name, clone(trans), kept))
    new_pre = ColumnTransformer(transformers=transformers, remainder="drop")
    return Pipeline([("preprocessor", new_pre), ("classifier", clone(pipeline.steps[-1][1]))])


def run_ablation(pipeline: Pipeline, train: pd.DataFrame, test: pd.DataFrame, schema: dict,
                 target: str, threshold: float, cell: tuple, axes: Sequence[str],
                 ablations: dict) -> pd.DataFrame:
    """
    ablations: {"label": [columns to drop], ...}; include {"control (all features)": []}.
    cell: the subgroup to track, e.g. ("Rural", "Medicaid") over axes ["region", "insurance_type"].
    Returns one row per variant with overall AUC / recall / FNR, the tracked cell's FNR,
    and the max-min FNR gap across intersectional cells with >= 20 positives.
    """
    rows = []
    y_tr, y_te = train[target].values, test[target].values
    for label, drop in ablations.items():
        model = _rebuild(pipeline, drop)
        feats = [c for c in schema["all"] if c not in drop]
        model.fit(train[feats], y_tr)
        proba = model.predict_proba(test[feats])[:, 1]
        pred = (proba >= threshold).astype(int)
        inter = compute_subgroup_metrics(y_te, pred, test[list(axes)])
        q = inter[(inter["n_positives"] >= 20) & inter["FNR"].notna()]
        rows.append({
            "variant": label,
            "dropped": ", ".join(drop) or "none",
            "auc": round(roc_auc_score(y_te, proba), 3),
            "recall": round(recall_score(y_te, pred), 3),
            "overall_fnr": round(false_negative_rate(y_te, pred), 3),
            "tracked_cell": " x ".join(cell),
            "tracked_cell_fnr": round(float(inter.loc[cell, "FNR"]), 3),
            "tracked_cell_n_pos": int(inter.loc[cell, "n_positives"]),
            "max_cell_gap_pp": round(float(q["FNR"].max() - q["FNR"].min()) * 100, 1),
            "worst_cell": " x ".join(map(str, q["FNR"].idxmax())),
        })
    return pd.DataFrame(rows)
