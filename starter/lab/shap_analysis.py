"""
shap_analysis.py — SHAP setup and proxy-feature detection.

The conceptual jump in this lab is the proxy-feature detector. Anyone can
call a SHAP plotting helper. Encoding what a proxy feature *looks like* in
code is the hard part — and is exactly the skill an AI Risk Officer is
hired for.

Run the unit tests to check your work:
    cd starter/
    pytest lab/tests/test_shap_analysis.py -v
"""
from __future__ import annotations
from typing import List, Sequence
import numpy as np
import pandas as pd
import shap


def _dense(X) -> np.ndarray:
    """One-hot encoders may return sparse matrices; SHAP needs dense arrays."""
    if hasattr(X, "toarray"):
        X = X.toarray()
    return np.asarray(X, dtype=float)


def _positive_class(shap_values) -> np.ndarray:
    """Normalize SHAP output to a 2-D (n_samples, n_features) array for the
    positive class. Some explainers return a list per class or a 3-D array."""
    if isinstance(shap_values, list):
        shap_values = shap_values[1] if len(shap_values) > 1 else shap_values[0]
    arr = np.asarray(shap_values, dtype=float)
    if arr.ndim == 3:                       # (n, features, classes)
        arr = arr[:, :, 1] if arr.shape[2] > 1 else arr[:, :, 0]
    return arr


def setup_explainer(pipeline, X_background: pd.DataFrame):
    """
    Build a tree-aware SHAP explainer for the pipeline's classifier step.

    1. Take the preprocessing step ("preprocessor") and the classifier
       (the pipeline's final step).
    2. Transform the background sample with the preprocessor, because SHAP
       must explain the feature matrix the classifier actually sees.
    3. Read post-preprocessing feature names (one-hot expands categoricals).
    4. Use TreeExplainer with feature_perturbation="tree_path_dependent",
       which needs no background data at construction and avoids the
       additivity failures the interventional default can hit here.

    Returns (explainer, X_background_transformed, feature_names).
    """
    steps = pipeline.named_steps
    preprocessor = steps["preprocessor"] if "preprocessor" in steps else pipeline.steps[0][1]
    classifier = pipeline.steps[-1][1]

    X_bg_t = _dense(preprocessor.transform(X_background))
    try:
        feature_names = list(preprocessor.get_feature_names_out())
    except Exception:
        feature_names = [f"f{i}" for i in range(X_bg_t.shape[1])]

    explainer = shap.TreeExplainer(classifier, feature_perturbation="tree_path_dependent")
    return explainer, X_bg_t, feature_names


def detect_proxy_features(
    shap_values: np.ndarray,
    feature_names: Sequence[str],
    protected_feature_substrings: Sequence[str],
    top_k: int = 8,
) -> pd.DataFrame:
    """
    Surface candidate proxy features: non-protected features the model
    relies on heavily AND that push predictions consistently in one
    direction.

    For each feature: mean_abs_shap (importance), mean_shap (direction) and
    signed_strength = |mean_shap| / mean_abs_shap in [0, 1] (1 = always
    pushes the same way; ~0 = effect washes out). Features whose name
    contains any protected substring (case-insensitive) are dropped, which
    removes every one-hot column of a protected attribute in one step.
    Returns the top_k remaining features by importance with a 1-based rank.
    """
    sv = _positive_class(shap_values)
    names = list(feature_names)
    if sv.shape[1] != len(names):
        raise ValueError(f"{sv.shape[1]} SHAP columns but {len(names)} feature names")

    mean_abs = np.abs(sv).mean(axis=0)
    mean_signed = sv.mean(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        strength = np.where(mean_abs > 0, np.abs(mean_signed) / mean_abs, 0.0)
    strength = np.clip(strength, 0.0, 1.0)

    table = pd.DataFrame({
        "feature": names,
        "mean_abs_shap": mean_abs,
        "mean_shap": mean_signed,
        "signed_strength": strength,
    })
    protected = [s.lower() for s in protected_feature_substrings if s]
    if protected:
        keep = ~table["feature"].str.lower().apply(lambda f: any(s in f for s in protected))
        table = table[keep]

    table = table.sort_values("mean_abs_shap", ascending=False).head(top_k).reset_index(drop=True)
    table["rank"] = np.arange(1, len(table) + 1)
    return table[["rank", "feature", "mean_abs_shap", "mean_shap", "signed_strength"]]


def explain_false_negatives(
    explainer,
    X_transformed: np.ndarray,
    feature_names: Sequence[str],
    y_true,
    y_pred,
    mask,
    n_examples: int = 3,
) -> List[dict]:
    """
    Local SHAP explanations for up to n_examples false negatives (true 1,
    predicted 0) inside `mask`. For each, return the strongest positive and
    negative contributors and their sums, so the auditor can see whether
    proxy features pushed the score below threshold despite clinical risk.
    """
    t = np.asarray(y_true).astype(int).ravel()
    p = np.asarray(y_pred).astype(int).ravel()
    m = np.asarray(mask).astype(bool).ravel()
    fn_idx = np.where((t == 1) & (p == 0) & m)[0][:n_examples]
    if len(fn_idx) == 0:
        return []

    X = _dense(X_transformed)
    names = list(feature_names)
    sv = _positive_class(explainer.shap_values(X[fn_idx]))
    top_n = 5

    out = []
    for row_pos, idx in enumerate(fn_idx):
        vals = sv[row_pos]
        order_pos = np.argsort(-vals)
        order_neg = np.argsort(vals)
        out.append({
            "instance_index": int(idx),
            "shap_values": vals,
            "top_positive_features": [(names[j], float(vals[j])) for j in order_pos[:top_n] if vals[j] > 0],
            "top_negative_features": [(names[j], float(vals[j])) for j in order_neg[:top_n] if vals[j] < 0],
            "sum_shap_positive": float(vals[vals > 0].sum()),
            "sum_shap_negative": float(vals[vals < 0].sum()),
        })
    return out
