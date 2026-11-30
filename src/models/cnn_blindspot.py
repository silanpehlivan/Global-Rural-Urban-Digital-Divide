"""Zero-test (blind-spot) speed estimation with a multi-channel CNN (PyTorch).

Input  : 5 x 9 x 9 patches (~9 km window) of [population, night lights, road density, elevation, slope]
         centred on every H3 cell (CovariateStack.patches).
Target : log fixed-broadband speed of cells that *have* Ookla tests; prediction for populated cells with
         no tests at all.
Validation: **Spatial Block CV** - folds are whole H3 res-4 blocks (GroupKFold), so neighbouring,
spatially autocorrelated cells never sit on both sides of a split. A random K-fold run is reported
next to it to quantify how much naive CV would overstate skill (leakage).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
import torch
from torch import nn

from src.utils.logger import get_logger

log = get_logger("models.cnn")


class BlindSpotCNN(nn.Module):
    def __init__(self, in_channels: int = 5, width: int = 32, dropout: float = 0.2):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(in_channels, width, 3, padding=1), nn.BatchNorm2d(width), nn.ReLU(),
            nn.Conv2d(width, 2 * width, 3, padding=1), nn.BatchNorm2d(2 * width), nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(2 * width, 2 * width, 3, padding=1), nn.BatchNorm2d(2 * width), nn.ReLU(),
            nn.AdaptiveAvgPool2d(1),
        )
        # centre-pixel skip connection keeps the local signal next to the context summary
        self.head = nn.Sequential(nn.Linear(2 * width + in_channels, 64), nn.ReLU(), nn.Dropout(dropout),
                                  nn.Linear(64, 1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        c = x.shape[-1] // 2
        z = self.features(x).flatten(1)
        return self.head(torch.cat([z, x[:, :, c, c]], dim=1)).squeeze(1)


@dataclass
class PatchScaler:
    mean: np.ndarray
    std: np.ndarray

    @staticmethod
    def transform_raw(p: np.ndarray) -> np.ndarray:
        q = p.astype(np.float32).copy()
        q[:, 0] = np.log1p(np.clip(q[:, 0], 0, None))          # population
        q[:, 1] = np.log1p(np.clip(q[:, 1], 0, None))          # lights / built-up
        q[:, 2] = np.log1p(np.clip(q[:, 2], 0, None) * 10)     # road density
        q[:, 3] = np.clip(q[:, 3], -100, None) / 1000.0        # elevation km
        q[:, 4] = q[:, 4] / 10.0                               # slope
        return q

    @classmethod
    def fit(cls, patches: np.ndarray) -> "PatchScaler":
        q = cls.transform_raw(patches)
        return cls(q.mean(axis=(0, 2, 3)), q.std(axis=(0, 2, 3)) + 1e-6)

    def __call__(self, patches: np.ndarray) -> np.ndarray:
        q = self.transform_raw(patches)
        return (q - self.mean[None, :, None, None]) / self.std[None, :, None, None]


def _set_seed(seed: int) -> None:
    torch.manual_seed(seed)
    np.random.seed(seed)


def train_cnn(X: np.ndarray, y: np.ndarray, w: np.ndarray | None, cfg: dict[str, Any], seed: int = 42,
              augment: bool = True) -> tuple[BlindSpotCNN, PatchScaler]:
    _set_seed(seed)
    scaler = PatchScaler.fit(X)
    Xs = torch.from_numpy(scaler(X))
    yt = torch.from_numpy(y.astype(np.float32))
    wt = torch.from_numpy((w if w is not None else np.ones_like(y)).astype(np.float32))
    model = BlindSpotCNN(X.shape[1])
    opt = torch.optim.AdamW(model.parameters(), lr=cfg["lr"], weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=cfg["epochs"])
    n, bs = len(y), cfg["batch_size"]
    y_mean = float(np.average(y, weights=w))
    with torch.no_grad():
        model.head[-1].bias.fill_(y_mean)
    for _ in range(cfg["epochs"]):
        model.train()
        perm = torch.randperm(n)
        for i in range(0, n, bs):
            idx = perm[i:i + bs]
            xb = Xs[idx]
            if augment:   # rotations/flips: the map has no preferred orientation
                k = int(torch.randint(0, 4, (1,)))
                xb = torch.rot90(xb, k, dims=(2, 3))
                if torch.rand(1) < 0.5:
                    xb = torch.flip(xb, dims=(3,))
            loss = (wt[idx] * (model(xb) - yt[idx]) ** 2).sum() / wt[idx].sum()
            opt.zero_grad()
            loss.backward()
            opt.step()
        sched.step()
    return model, scaler


@torch.no_grad()
def predict_cnn(model: BlindSpotCNN, scaler: PatchScaler, X: np.ndarray, chunk: int = 8192) -> np.ndarray:
    model.eval()
    out = [model(torch.from_numpy(scaler(X[i:i + chunk]))).numpy() for i in range(0, len(X), chunk)]
    return np.concatenate(out) if out else np.array([])


def _metrics(y: np.ndarray, p: np.ndarray) -> dict[str, float]:
    r = y - p
    return {"rmse_log": float(np.sqrt(np.mean(r ** 2))), "mae_log": float(np.mean(np.abs(r))),
            "r2_log": float(1 - np.sum(r ** 2) / np.sum((y - y.mean()) ** 2)),
            "mae_mbps": float(np.mean(np.abs(np.exp(y) - np.exp(p))))}


def cross_validate(X: np.ndarray, y: np.ndarray, w: np.ndarray, groups: np.ndarray | None, cfg: dict[str, Any],
                   seed: int = 42) -> dict[str, Any]:
    """Spatial block CV (``groups`` = block ids) or random K-fold when ``groups`` is None."""
    from sklearn.model_selection import GroupKFold, KFold

    k = cfg["folds"]
    splitter = GroupKFold(n_splits=k) if groups is not None else KFold(n_splits=k, shuffle=True, random_state=seed)
    split_iter = splitter.split(X, y, groups) if groups is not None else splitter.split(X, y)
    oof = np.full(len(y), np.nan)
    folds = []
    for f, (tr, te) in enumerate(split_iter):
        model, scaler = train_cnn(X[tr], y[tr], w[tr], cfg, seed + f)
        oof[te] = predict_cnn(model, scaler, X[te])
        folds.append({"fold": f, "n_test": int(len(te)), **_metrics(y[te], oof[te])})
    return {"folds": folds, "overall": _metrics(y, oof), "oof": oof}


def run_blindspot(stack, observed: pd.DataFrame, zero_test: pd.DataFrame, cfg: dict[str, Any],
                  seed: int = 42, max_train: int | None = None) -> dict[str, Any]:
    """observed: h3, lat, lon, log_speed, tests, block ; zero_test: h3, lat, lon, population."""
    ccfg = cfg["models"]["cnn"]
    obs = observed.reset_index(drop=True)
    if max_train and len(obs) > max_train:
        obs = obs.sample(max_train, random_state=seed).reset_index(drop=True)
    X = stack.patches(obs["lon"].to_numpy(), obs["lat"].to_numpy(), ccfg["patch"])
    y = obs["log_speed"].to_numpy(float)
    w = (obs["tests"] / (obs["tests"] + 5.0)).to_numpy(float)
    spatial = cross_validate(X, y, w, obs["block"].to_numpy(), ccfg, seed)
    random_cv = cross_validate(X, y, w, None, ccfg, seed)
    log.info("CNN spatial-block CV R2=%.3f vs random CV R2=%.3f", spatial["overall"]["r2_log"],
             random_cv["overall"]["r2_log"])
    model, scaler = train_cnn(X, y, w, ccfg, seed)
    Xz = stack.patches(zero_test["lon"].to_numpy(), zero_test["lat"].to_numpy(), ccfg["patch"])
    pz = predict_cnn(model, scaler, Xz)
    sd = spatial["overall"]["rmse_log"]
    preds = zero_test.assign(pred_log_speed=pz, pred_mbps=np.exp(pz), pred_low=np.exp(pz - 1.96 * sd),
                             pred_high=np.exp(pz + 1.96 * sd))
    return {"spatial_cv": {k: v for k, v in spatial.items() if k != "oof"},
            "random_cv": {k: v for k, v in random_cv.items() if k != "oof"},
            "leakage_r2_inflation": random_cv["overall"]["r2_log"] - spatial["overall"]["r2_log"],
            "n_train": int(len(obs)), "n_zero_test": int(len(zero_test)), "predictions": preds,
            "oof": obs[["h3"]].assign(y=y, oof_spatial=spatial["oof"]), "model": model, "scaler": scaler}
