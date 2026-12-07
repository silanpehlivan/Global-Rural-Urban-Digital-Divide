"""H3-level speed regression with PySpark MLlib (GBTRegressor & RandomForestRegressor).

Features: population density, night lights (VIIRS / GHSL substitute), road density, urban/rural class,
terrain, plus SLX spatial lags of every covariate and the *training-set-only* spatial lag of the target
(no label leakage across the spatial hold-out). Validation is spatial: H3 res-4 blocks are split into
a hold-out test set, and CrossValidator uses a block-based ``foldCol`` for hyper-parameter search.
"""
from __future__ import annotations

from typing import Any, Sequence

import numpy as np
import pandas as pd

from src.utils.geo_utils import h3_neighbor_pairs, spatial_lag
from src.utils.logger import get_logger

log = get_logger("models.mllib")

BASE_FEATURES: list[str] = ["log_pop_density", "log_ntl", "log_road", "urban", "elev_km", "slope"]


def block_fold(blocks: Sequence[str], k: int, seed: int = 42) -> np.ndarray:
    """Deterministic block -> fold id mapping (all cells of a block share a fold)."""
    uniq = np.array(sorted(pd.unique(pd.Series(list(blocks)))))
    rng = np.random.default_rng(seed)
    folds = dict(zip(uniq, rng.permutation(np.arange(len(uniq)) % k)))
    return np.array([folds[b] for b in blocks], dtype=int)


def target_lag_from(df: pd.DataFrame, cell_col: str, y_col: str, available: np.ndarray, k: int = 1,
                    block_col: str | None = None) -> np.ndarray:
    """Mean target of k-ring neighbours that are in ``available`` (e.g. training cells only).

    With ``block_col`` only neighbours in a *different* spatial block count. Training and held-out cells then see
    the feature in the same way (a held-out block never has same-block training neighbours), which removes the
    train/test distribution shift that a plain train-only lag would create.
    """
    src = df.loc[available, [cell_col, y_col]].rename(columns={cell_col: "neighbor"})
    pairs = h3_neighbor_pairs(df[cell_col], k=k).merge(src, on="neighbor", how="inner")
    if block_col is not None:
        blk = df.drop_duplicates(cell_col).set_index(cell_col)[block_col]
        pairs = pairs[pairs["cell"].map(blk).to_numpy() != pairs["neighbor"].map(blk).to_numpy()]
    lag = pairs.groupby("cell")[y_col].mean()
    return df[cell_col].map(lag).to_numpy(float)


def build_features(cells: pd.DataFrame, cell_col: str = "h3", y_col: str = "log_speed",
                   test_mask: np.ndarray | None = None, block_col: str | None = "block",
                   target_k: int = 2) -> tuple[pd.DataFrame, list[str]]:
    """Add SLX covariate lags and the block-consistent, train-only target lag. Returns (frame, feature list)."""
    d = spatial_lag(cells, cell_col, BASE_FEATURES, k=1)
    for f in BASE_FEATURES:
        d[f"lag_{f}"] = d[f"lag_{f}"].fillna(d[f])
    avail = d[y_col].notna().to_numpy() & (~test_mask if test_mask is not None else True)
    bc = block_col if block_col in d.columns else None
    d["lag_target"] = target_lag_from(d, cell_col, y_col, avail, k=target_k if bc else 1, block_col=bc)
    d["has_lag_target"] = d["lag_target"].notna().astype(float)
    d["lag_target"] = d["lag_target"].fillna(np.nanmean(d.loc[avail, y_col]))
    feats = BASE_FEATURES + [f"lag_{f}" for f in BASE_FEATURES] + ["lag_target", "has_lag_target"]
    return d, feats


def _metrics(y: np.ndarray, p: np.ndarray) -> dict[str, float]:
    resid = y - p
    ss_res, ss_tot = float(np.sum(resid ** 2)), float(np.sum((y - y.mean()) ** 2))
    return {"rmse_log": float(np.sqrt(np.mean(resid ** 2))), "mae_log": float(np.mean(np.abs(resid))),
            "r2_log": 1 - ss_res / ss_tot,
            "rmse_mbps": float(np.sqrt(np.mean((np.exp(y) - np.exp(p)) ** 2))),
            "mae_mbps": float(np.mean(np.abs(np.exp(y) - np.exp(p)))),
            "mape_pct": float(np.mean(np.abs(np.exp(p) / np.exp(y) - 1)) * 100)}


def train_mllib(spark, cells: pd.DataFrame, cfg: dict[str, Any], cell_col: str = "h3", y_col: str = "log_speed",
                block_col: str = "block", test_share: float = 0.2) -> dict[str, Any]:
    """Spatial hold-out + block-CV hyper-parameter search for GBT and RF. Returns metrics, importances, preds."""
    from pyspark.ml import Pipeline
    from pyspark.ml.evaluation import RegressionEvaluator
    from pyspark.ml.feature import VectorAssembler
    from pyspark.ml.regression import GBTRegressor, RandomForestRegressor
    from pyspark.ml.tuning import CrossValidator, ParamGridBuilder

    mcfg, seed = cfg["models"]["ml"], cfg["models"]["seed"]
    obs = cells[cells[y_col].notna()].reset_index(drop=True)
    n_test_folds = max(int(round(1 / test_share)), 2)
    is_test = block_fold(obs[block_col], n_test_folds, seed) == 0
    feat_df, feats = build_features(obs, cell_col, y_col, test_mask=is_test)
    feat_df["fold"] = block_fold(feat_df[block_col], mcfg["cv_folds"], seed + 1)
    feat_df["weight"] = feat_df["tests"] / (feat_df["tests"] + 5.0)
    cols = [cell_col, y_col, "fold", "weight", *feats]
    train_sdf = spark.createDataFrame(feat_df.loc[~is_test, cols]).cache()
    test_sdf = spark.createDataFrame(feat_df.loc[is_test, cols]).cache()

    assembler = VectorAssembler(inputCols=feats, outputCol="features")
    evaluator = RegressionEvaluator(labelCol=y_col, predictionCol="prediction", metricName="rmse")
    gbt = GBTRegressor(labelCol=y_col, weightCol="weight", seed=seed)
    rf = RandomForestRegressor(labelCol=y_col, weightCol="weight", seed=seed)
    grids = {
        "GBTRegressor": (gbt, ParamGridBuilder().addGrid(gbt.maxDepth, mcfg["gbt"]["maxDepth"])
                         .addGrid(gbt.maxIter, mcfg["gbt"]["maxIter"]).build()),
        "RandomForestRegressor": (rf, ParamGridBuilder().addGrid(rf.numTrees, mcfg["rf"]["numTrees"])
                                  .addGrid(rf.maxDepth, mcfg["rf"]["maxDepth"]).build()),
    }
    results: dict[str, Any] = {"features": feats, "n_train": int((~is_test).sum()), "n_test": int(is_test.sum()),
                               "validation": f"spatial hold-out ({n_test_folds} block groups) + {mcfg['cv_folds']}-fold block CV"}
    keep = [c for c in (cell_col, y_col, "urban", "tests") if c in feat_df.columns]
    preds = feat_df.loc[is_test, keep].copy()
    models: dict[str, Any] = {}
    baseline = float(np.average(feat_df.loc[~is_test, y_col]))
    results["baseline_mean"] = _metrics(preds[y_col].to_numpy(), np.full(len(preds), baseline))
    for name, (est, grid) in grids.items():
        cv = CrossValidator(estimator=Pipeline(stages=[assembler, est]), estimatorParamMaps=grid,
                            evaluator=evaluator, foldCol="fold", numFolds=mcfg["cv_folds"], parallelism=2, seed=seed)
        model = cv.fit(train_sdf)
        best = model.bestModel
        pdf = best.transform(test_sdf).select(cell_col, "prediction").toPandas()
        p = preds[[cell_col]].merge(pdf, on=cell_col, how="left")["prediction"].to_numpy()
        m = _metrics(preds[y_col].to_numpy(), p)
        stage = best.stages[-1]
        imp = dict(zip(feats, stage.featureImportances.toArray().round(5).tolist()))
        params = {p_.name: stage.getOrDefault(p_.name) for p_ in grid[0].keys()}
        results[name] = {"metrics": m, "best_params": params, "cv_rmse": [float(x) for x in model.avgMetrics],
                         "feature_importance": dict(sorted(imp.items(), key=lambda kv: -kv[1]))}
        preds[f"pred_{name}"] = p
        models[name] = stage
        log.info("%s spatial hold-out: R2(log)=%.3f RMSE(log)=%.3f MAE=%.1f Mbps", name, m["r2_log"],
                 m["rmse_log"], m["mae_mbps"])
    train_sdf.unpersist()
    test_sdf.unpersist()
    results["predictions"] = preds
    # not JSON-serialisable: popped by the pipeline before metrics are written
    results["_models"] = models
    results["_test_features"] = feat_df.loc[is_test, [cell_col, *feats]].reset_index(drop=True)
    results["_train_features"] = feat_df.loc[~is_test, [cell_col, *feats]].reset_index(drop=True)
    return results
