r"""Explainable AI for the speed models.

* **SHAP (MLlib)** - exact TreeSHAP (Lundberg et al. 2020) on the fitted PySpark ``GBTRegressionModel`` /
  ``RandomForestRegressionModel``: per-cell additive attributions phi_j with
  f(x) = E[f] + sum_j phi_j. Summaries: mean |phi_j| (global importance), signed mean by rural/urban
  slice (what pushes rural predictions down), and dependence data for the top features.
* **Saliency (CNN)** - gradient x input per channel (Simonyan et al. 2014; Shrikumar et al. 2017),
  aggregated to the share of attribution carried by population / lights / roads / elevation / slope.
* **Grad-CAM (CNN)** - class-activation map of the last convolutional block (Selvaraju et al. 2017):
  where in the ~9 km window the network looks when it predicts a cell's speed.
* **Error slices** - RMSE / MAE / bias of hold-out predictions by rural/urban and by test-count band
  (feeds ``docs/MODEL_CARD.md``).
"""
from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd
import torch

from src.etl.covariate_rasters import CHANNELS
from src.utils.logger import get_logger

log = get_logger("models.xai")


# --------------------------------------------------------------------------- SHAP for MLlib trees
def shap_mllib(stage, features: pd.DataFrame, feature_names: Sequence[str], max_rows: int = 3000,
               seed: int = 0) -> dict:
    """Exact TreeSHAP on a fitted PySpark tree ensemble. Returns values, base value and additivity check."""
    import shap

    X = features[list(feature_names)]
    if len(X) > max_rows:
        X = X.sample(max_rows, random_state=seed)
    explainer = shap.TreeExplainer(stage)
    sv = np.asarray(explainer.shap_values(X.to_numpy(float)))
    base = float(np.ravel(explainer.expected_value)[0])
    recon = sv.sum(axis=1) + base
    return {"values": pd.DataFrame(sv, columns=list(feature_names), index=X.index), "X": X, "base_value": base,
            "reconstruction": recon,
            "mean_abs": pd.Series(np.abs(sv).mean(axis=0), index=list(feature_names)).sort_values(ascending=False)}


def shap_slices(shap_res: dict, urban: pd.Series) -> pd.DataFrame:
    """Signed mean SHAP per feature for rural vs urban cells (log-speed units; exp() = multiplicative effect)."""
    v = shap_res["values"]
    u = urban.reindex(v.index)
    out = pd.DataFrame({"Kırsal": v[u == 0].mean(), "Kentsel": v[u == 1].mean(), "mean_abs": v.abs().mean()})
    out["fark_kirsal_eksi_kentsel"] = out["Kırsal"] - out["Kentsel"]
    return out.sort_values("mean_abs", ascending=False)


# --------------------------------------------------------------------------- CNN attributions
def _forward_prep(model, scaler, X: np.ndarray) -> torch.Tensor:
    model.eval()
    return torch.from_numpy(scaler(X)).requires_grad_(True)


def saliency_channels(model, scaler, X: np.ndarray, chunk: int = 2048) -> np.ndarray:
    """|gradient x input| summed over pixels -> (N, C) channel attribution, rows normalised to 1."""
    out = []
    for i in range(0, len(X), chunk):
        x = _forward_prep(model, scaler, X[i:i + chunk])
        model(x).sum().backward()
        a = (x.grad * x).abs().sum(dim=(2, 3)).detach().numpy()
        out.append(a / np.clip(a.sum(axis=1, keepdims=True), 1e-12, None))
    return np.concatenate(out)


def grad_cam(model, scaler, X: np.ndarray, layer_index: int = 9) -> np.ndarray:
    """Grad-CAM maps (N, H, W) upsampled to the patch size from ``model.features[layer_index]`` (last ReLU)."""
    acts: dict[str, torch.Tensor] = {}

    def hook(_m, _i, o):
        o.retain_grad()
        acts["a"] = o

    h = model.features[layer_index].register_forward_hook(hook)
    try:
        x = _forward_prep(model, scaler, X)
        model(x).sum().backward()
        A, G = acts["a"], acts["a"].grad
        w = G.mean(dim=(2, 3), keepdim=True)
        cam = torch.relu((w * A).sum(dim=1, keepdim=True))
        cam = torch.nn.functional.interpolate(cam, size=X.shape[-2:], mode="bilinear", align_corners=False)
        cam = cam.squeeze(1).detach().numpy()
    finally:
        h.remove()
    mx = cam.reshape(len(cam), -1).max(axis=1)[:, None, None]
    return cam / np.clip(mx, 1e-12, None)


def cnn_attribution_summary(sal: np.ndarray, urban: np.ndarray) -> pd.DataFrame:
    df = pd.DataFrame(sal, columns=list(CHANNELS))
    return pd.DataFrame({"Tümü": df.mean(), "Kırsal": df[urban == 0].mean(), "Kentsel": df[urban == 1].mean()})


def informative(cams: np.ndarray) -> np.ndarray:
    """Grad-CAM maps that are not identically zero (all-negative gradients are zeroed by the ReLU)."""
    return cams.reshape(len(cams), -1).max(axis=1) > 0


def centre_focus(cams: np.ndarray, radius: int = 1) -> float:
    """Share of Grad-CAM mass within ``radius`` pixels of the centre (1 = looks only at the cell itself),
    averaged over informative (non-zero) maps."""
    cams = cams[informative(cams)]
    if len(cams) == 0:
        return float("nan")
    c = cams.shape[-1] // 2
    inner = cams[:, c - radius:c + radius + 1, c - radius:c + radius + 1].sum(axis=(1, 2))
    return float(np.mean(inner / cams.sum(axis=(1, 2))))


# --------------------------------------------------------------------------- error slices (model card)
def error_slices(y: np.ndarray, p: np.ndarray, urban: np.ndarray, tests: np.ndarray | None = None) -> pd.DataFrame:
    rows = []

    def add(name: str, m: np.ndarray) -> None:
        if m.sum() < 5:
            return
        r = y[m] - p[m]
        rows.append({"dilim": name, "n": int(m.sum()), "rmse_log": float(np.sqrt(np.mean(r ** 2))),
                     "mae_log": float(np.mean(np.abs(r))), "bias_log": float(np.mean(p[m] - y[m])),
                     "bias_carpan": float(np.exp(np.mean(p[m] - y[m]))),
                     "mae_mbps": float(np.mean(np.abs(np.exp(y[m]) - np.exp(p[m])))),
                     "r2_log": float(1 - np.sum(r ** 2) / np.sum((y[m] - y[m].mean()) ** 2))})

    ok = np.isfinite(y) & np.isfinite(p)
    add("Tümü", ok)
    add("Kırsal", ok & (urban == 0))
    add("Kentsel", ok & (urban == 1))
    if tests is not None:
        for lab, lo, hi in (("1 test", 1, 1), ("2–9 test", 2, 9), ("10+ test", 10, 10 ** 9)):
            add(lab, ok & (tests >= lo) & (tests <= hi))
    return pd.DataFrame(rows)
