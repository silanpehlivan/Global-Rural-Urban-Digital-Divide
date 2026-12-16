"""Model evidence on the cached data, with no new data fetched:

* the blind-spot CNN and Spark MLlib (GBT, random forest) on the **same** spatial folds, with block-bootstrap
  95 % confidence intervals for every metric and for the paired differences;
* distributed CNN inference with a Spark ``pandas_udf`` (broadcast weights and covariates), checked against the
  stored predictions and timed against one process;
* the domain shift between the neighbouring countries and Turkey: feature drift (KS, PSI, a domain classifier)
  and what happens when a model trained on the neighbours is applied to Turkey.

    python -m src.engineering --steps models
"""
from __future__ import annotations

import json
import time
from types import SimpleNamespace
from typing import Any

import numpy as np
import pandas as pd

from src.engineering import common
from src.utils import license_guard as lg
from src.utils.config import PROJECT_ROOT, load_yaml

MODELS_DIR = PROJECT_ROOT / "outputs" / "models"
FIGURES = PROJECT_ROOT / "outputs" / "figures"
B_BOOT = 1000
SEED = 42
METRIC_NAMES = {"r2_log": "R² (log hız)", "rmse_log": "RMSE (log hız)", "mae_mbps": "MAE (Mbit/s)"}


# ------------------------------------------------------------------------------------------------- shared
def load_cfg() -> dict[str, Any]:
    return load_yaml("pipeline_config.yaml")


def load_stack():
    from src.etl import covariate_rasters as cov

    cache = common.PROCESSED / "covariates_sample.npz"
    if not cache.exists():
        raise SystemExit(f"Covariate cache missing: {cache} (run the pipeline once).")
    cfg = load_cfg()
    return cov.build_stack(None, cfg["sample"]["bbox"], cfg, PROJECT_ROOT / "data" / "raw", cache=cache)


def latest_quarter() -> str:
    m = json.loads((common.RESULTS / "metrics_summary.json").read_text(encoding="utf-8"))
    return m["run"]["quarters_cross_section"][-1]


def metrics(y: np.ndarray, p: np.ndarray) -> dict[str, float]:
    r = y - p
    return {"r2_log": float(1 - np.sum(r ** 2) / np.sum((y - y.mean()) ** 2)),
            "rmse_log": float(np.sqrt(np.mean(r ** 2))),
            "mae_mbps": float(np.mean(np.abs(np.exp(y) - np.exp(p))))}


def block_bootstrap(y: np.ndarray, preds: dict[str, np.ndarray], blocks: np.ndarray, b: int = B_BOOT,
                    seed: int = SEED) -> dict[str, dict[str, np.ndarray]]:
    """Replicates of each metric when whole spatial blocks are resampled with replacement (cells of one block are
    not independent, so a cell-level bootstrap would give too narrow intervals)."""
    codes, uniq = pd.factorize(pd.Series(blocks))
    nb = len(uniq)

    def per_block(v: np.ndarray) -> np.ndarray:
        return np.bincount(codes, weights=v, minlength=nb)

    n_b = np.bincount(codes, minlength=nb).astype(float)
    sy, syy = per_block(y), per_block(y * y)
    counts = np.random.default_rng(seed).multinomial(nb, np.full(nb, 1.0 / nb), size=b).astype(float)
    n, s1, s2 = counts @ n_b, counts @ sy, counts @ syy
    sst = s2 - s1 ** 2 / n
    out = {}
    for name, p in preds.items():
        sse = counts @ per_block((y - p) ** 2)
        ae = counts @ per_block(np.abs(np.exp(y) - np.exp(p)))
        out[name] = {"r2_log": 1 - sse / sst, "rmse_log": np.sqrt(sse / n), "mae_mbps": ae / n}
    return out


def ci(v: np.ndarray) -> tuple[float, float]:
    lo, hi = np.percentile(v, [2.5, 97.5])
    return float(lo), float(hi)


def ci_table(y: np.ndarray, preds: dict[str, np.ndarray], blocks: np.ndarray, reference: str) -> pd.DataFrame:
    """Point estimate and 95 % CI per model and metric, plus each model's paired difference from ``reference``."""
    boot = block_bootstrap(y, preds, blocks)
    rows = []
    for name, p in preds.items():
        point = metrics(y, p)
        for m, label in METRIC_NAMES.items():
            lo, hi = ci(boot[name][m])
            rows.append({"yontem": name, "olcu": label, "deger": point[m], "ga95_alt": lo, "ga95_ust": hi})
    for name in preds:
        if name == reference:
            continue
        pr, pn = metrics(y, preds[reference]), metrics(y, preds[name])
        for m, label in METRIC_NAMES.items():
            lo, hi = ci(boot[reference][m] - boot[name][m])
            rows.append({"yontem": f"Fark: {reference} − {name}", "olcu": label, "deger": pr[m] - pn[m],
                         "ga95_alt": lo, "ga95_ust": hi, "anlamli": bool(lo > 0 or hi < 0)})
    t = pd.DataFrame(rows)
    t["anlamli"] = t.get("anlamli", pd.Series(dtype=object))
    return t


def spark_fit_predict(spark, train: pd.DataFrame, test: pd.DataFrame, feats: list[str], kind: str,
                      params: dict[str, Any]) -> np.ndarray:
    """Fit an MLlib regressor on ``train`` (label, weight, features) and predict ``test`` in its row order."""
    from pyspark.ml.feature import VectorAssembler
    from pyspark.ml.regression import GBTRegressor, RandomForestRegressor

    est_cls = GBTRegressor if kind == "GBT" else RandomForestRegressor
    va = VectorAssembler(inputCols=feats, outputCol="features")
    cols = ["label", "weight", *feats]
    tr = va.transform(spark.createDataFrame(train[cols])).select("label", "weight", "features")
    te = va.transform(spark.createDataFrame(test[feats].assign(rid=np.arange(len(test)))))
    model = est_cls(labelCol="label", weightCol="weight", seed=SEED, **params).fit(tr)
    p = model.transform(te).select("rid", "prediction").toPandas().sort_values("rid")
    return p["prediction"].to_numpy(float)


# ------------------------------------------------------------------------------------------------- 1. same split
def patch_features(stack, lon: np.ndarray, lat: np.ndarray, size: int = 9) -> pd.DataFrame:
    """Tabular summary of the CNN's own input patches: centre, 3x3 mean, 9x9 mean and 9x9 spread per channel."""
    from src.models.cnn_blindspot import PatchScaler

    q = PatchScaler.transform_raw(stack.patches(lon, lat, size))
    c = size // 2
    out = {}
    for k, name in enumerate(stack.channels):
        ch = q[:, k]
        out[f"{name}_merkez"] = ch[:, c, c]
        out[f"{name}_3x3"] = ch[:, c - 1:c + 2, c - 1:c + 2].mean(axis=(1, 2))
        out[f"{name}_9x9"] = ch.mean(axis=(1, 2))
        out[f"{name}_9x9_ss"] = ch.std(axis=(1, 2))
    return pd.DataFrame(out).astype(float)


def dl_vs_mllib(spark, stack) -> dict[str, Any]:
    from sklearn.model_selection import GroupKFold

    m = json.loads((common.RESULTS / "metrics_summary.json").read_text(encoding="utf-8"))
    obs = pd.read_parquet(common.PROCESSED / "cnn_observed_cells_tr.parquet")
    oof = pd.read_parquet(common.PROCESSED / "cnn_oof_tr.parquet")
    if not ((obs["h3"].to_numpy() == oof["h3"].to_numpy()).all() and np.allclose(obs["log_speed"], oof["y"])):
        raise SystemExit("cnn_oof_tr and cnn_observed_cells_tr are not in the same order")
    blocks = obs[["h3"]].merge(pd.read_parquet(common.PROCESSED / "population_h3_r8_tr.parquet",
                                               columns=["h3", "block"]), on="h3", how="left")["block"].to_numpy()
    y = obs["log_speed"].to_numpy(float)
    w = (obs["tests"] / (obs["tests"] + 5.0)).to_numpy(float)
    k = int(load_cfg()["models"]["cnn"]["folds"])
    fold = np.full(len(y), -1)
    for f, (_, te) in enumerate(GroupKFold(n_splits=k).split(np.zeros(len(y)), y, blocks)):
        fold[te] = f
    cnn = oof["oof_spatial"].to_numpy(float)
    stored = {f["fold"]: f for f in m["cnn"]["spatial_cv"]["folds"]}
    split_check = {"n_test": [int((fold == f).sum()) for f in range(k)],
                   "n_test_stored": [int(stored[f]["n_test"]) for f in range(k)],
                   "max_abs_r2_diff": float(max(abs(metrics(y[fold == f], cnn[fold == f])["r2_log"]
                                                    - stored[f]["r2_log"]) for f in range(k)))}
    if split_check["n_test"] != split_check["n_test_stored"] or split_check["max_abs_r2_diff"] > 1e-9:
        raise SystemExit(f"Could not reproduce the CNN folds: {split_check}")
    X = patch_features(stack, obs["lon"].to_numpy(), obs["lat"].to_numpy(), int(load_cfg()["models"]["cnn"]["patch"]))
    feats = list(X.columns)
    data = X.assign(label=y, weight=w)
    params = {"GBT": m["mllib"]["GBTRegressor"]["best_params"], "RF": m["mllib"]["RandomForestRegressor"]["best_params"]}
    preds = {"CNN (derin öğrenme)": cnn}
    fold_rows = []
    t0 = time.perf_counter()
    for kind, name in (("GBT", "MLlib GBT"), ("RF", "MLlib rastgele orman")):
        p = np.full(len(y), np.nan)
        for f in range(k):
            tr, te = fold != f, fold == f
            p[te] = spark_fit_predict(spark, data[tr], data[te], feats, kind, params[kind])
        preds[name] = p
    base = np.full(len(y), np.nan)
    for f in range(k):
        tr = fold != f
        base[fold == f] = np.average(y[tr], weights=w[tr])
    preds["Ortalama (taban çizgisi)"] = base
    fit_s = time.perf_counter() - t0
    for name, p in preds.items():
        for f in range(k):
            fold_rows.append({"yontem": name, "katman": f, "n_test": int((fold == f).sum()),
                              **metrics(y[fold == f], p[fold == f])})
    table = ci_table(y, preds, blocks, reference="CNN (derin öğrenme)")
    out1 = lg.write_csv(table, common.TABLES / "dl_vs_mllib_same_split.csv")
    out2 = lg.write_csv(pd.DataFrame(fold_rows), common.TABLES / "dl_vs_mllib_folds.csv")
    lg.write_parquet(obs[["h3"]].assign(blok=blocks, katman=fold, y=y, **{
        "pred_cnn": preds["CNN (derin öğrenme)"], "pred_gbt": preds["MLlib GBT"],
        "pred_rf": preds["MLlib rastgele orman"]}), common.PROCESSED / "dl_vs_mllib_oof.parquet")
    point = {name: metrics(y, p) for name, p in preds.items()}

    def row(name: str, metric: str) -> dict[str, Any]:
        r = table[(table["yontem"] == name) & (table["olcu"] == METRIC_NAMES[metric])].iloc[0]
        return {"value": float(r["deger"]), "low": float(r["ga95_alt"]), "high": float(r["ga95_ust"])}

    return {"n_cells": int(len(y)), "n_blocks": int(pd.Series(blocks).nunique()), "folds": k, "bootstrap": B_BOOT,
            "features": feats, "n_features": len(feats), "params": params, "fit_seconds": round(fit_s, 1),
            "split_check": split_check, "point": point,
            "ci": {name: {mm: row(name, mm) for mm in METRIC_NAMES} for name in preds},
            "diff": {name: {mm: row(f"Fark: CNN (derin öğrenme) − {name}", mm) for mm in METRIC_NAMES}
                     for name in preds if name != "CNN (derin öğrenme)"},
            "_files": [out1, out2]}


# ------------------------------------------------------------------------------------------------- 2. pandas_udf
_WORKER: dict[str, Any] = {}


def _worker_predict(payload: dict[str, Any], lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """Runs inside a Spark Python worker: build the covariate stack and the CNN once per worker, then predict."""
    import torch

    from src.etl.covariate_rasters import CovariateStack
    from src.models.cnn_blindspot import BlindSpotCNN, PatchScaler

    if "model" not in _WORKER:
        from affine import Affine

        torch.set_num_threads(1)        # one thread per worker: Spark already runs one worker per core
        model = BlindSpotCNN(in_channels=len(payload["channels"]))
        model.load_state_dict({k: torch.from_numpy(np.asarray(v)) for k, v in payload["state"].items()})
        model.eval()
        _WORKER.update(stack=CovariateStack(payload["data"], Affine(*payload["transform"]), tuple(payload["channels"])),
                       model=model, scaler=PatchScaler(payload["mean"], payload["std"]))
    X = _WORKER["scaler"](_WORKER["stack"].patches(lon, lat, payload["patch"]))
    with torch.no_grad():
        return _WORKER["model"](torch.from_numpy(X)).numpy().astype(float)


def load_cnn():
    import torch

    from src.models.cnn_blindspot import BlindSpotCNN, PatchScaler

    model = BlindSpotCNN(in_channels=5)
    model.load_state_dict(torch.load(MODELS_DIR / "cnn_blindspot.pt", map_location="cpu", weights_only=True))
    model.eval()
    z = np.load(MODELS_DIR / "cnn_scaler.npz")
    return model, PatchScaler(z["mean"], z["std"])


def single_process_predict(stack, cells: pd.DataFrame, patch: int) -> np.ndarray:
    import torch

    model, scaler = load_cnn()
    X = stack.patches(cells["lon"].to_numpy(), cells["lat"].to_numpy(), patch)
    with torch.no_grad():
        out = [model(torch.from_numpy(scaler(X[i:i + 8192]))).numpy() for i in range(0, len(X), 8192)]
    return np.concatenate(out).astype(float)


def pandas_udf_inference(spark, stack, repeat: int = 3, partitions: int = 32) -> dict[str, Any]:
    import torch
    from pyspark.sql.functions import pandas_udf

    patch = int(load_cfg()["models"]["cnn"]["patch"])
    cells = pd.read_parquet(common.PROCESSED / "cnn_blindspot_predictions_tr.parquet",
                            columns=["h3", "lon", "lat", "pred_log_speed"])
    model, scaler = load_cnn()
    payload = {"data": stack.data, "transform": tuple(stack.transform)[:6], "channels": list(stack.channels),
               "state": {k: v.cpu().numpy() for k, v in model.state_dict().items()},
               "mean": scaler.mean, "std": scaler.std, "patch": patch}
    bc = spark.sparkContext.broadcast(payload)

    @pandas_udf("double")
    def cnn_predict(lon: pd.Series, lat: pd.Series) -> pd.Series:
        return pd.Series(_worker_predict(bc.value, lon.to_numpy(float), lat.to_numpy(float)))

    sdf = spark.createDataFrame(cells[["h3", "lon", "lat"]]).repartition(partitions).cache()
    sdf.count()
    spark_secs, spark_out = [], None
    for i in range(repeat):
        spark.sparkContext.setJobDescription(f"CNN çıkarımı pandas_udf, koşu {i + 1}")
        t0 = time.perf_counter()
        spark_out = sdf.select("h3", cnn_predict("lon", "lat").alias("pred")).toPandas()
        spark_secs.append(time.perf_counter() - t0)
    spark.sparkContext.setJobDescription(None)
    sdf.unpersist()
    bc.unpersist()
    single_secs, single = common.timed(lambda: single_process_predict(stack, cells, patch), repeat)
    m = cells.merge(spark_out, on="h3", how="left")
    diff_spark = np.abs(m["pred"].to_numpy() - m["pred_log_speed"].to_numpy())
    diff_single = np.abs(single - cells["pred_log_speed"].to_numpy())
    rows = [{"yontem": "Tek süreç (PyTorch, " + str(torch.get_num_threads()) + " iş parçacığı)",
             "satir": len(cells), "ilk_kosu_sn": round(single_secs[0], 2),
             "medyan_sn": round(float(np.median(single_secs)), 2),
             "satir_per_sn": len(cells) / float(np.median(single_secs)),
             "kayitli_tahminle_en_buyuk_fark": float(diff_single.max())},
            {"yontem": f"Spark pandas_udf (local[*], {partitions} bölüm, işçi başına 1 iş parçacığı)",
             "satir": len(cells), "ilk_kosu_sn": round(spark_secs[0], 2),
             "medyan_sn": round(float(np.median(spark_secs)), 2),
             "satir_per_sn": len(cells) / float(np.median(spark_secs)),
             "kayitli_tahminle_en_buyuk_fark": float(np.nanmax(diff_spark))}]
    table = pd.DataFrame(rows)
    out = lg.write_csv(table, common.TABLES / "dl_inference_pandas_udf.csv")
    return {"rows": int(len(cells)), "missing": int(m["pred"].isna().sum()), "partitions": partitions,
            "repeat": repeat, "broadcast_mb": round(stack.data.nbytes / 1e6, 1),
            "single_median_s": float(np.median(single_secs)), "spark_median_s": float(np.median(spark_secs)),
            "spark_first_s": float(spark_secs[0]), "max_abs_diff_spark": float(np.nanmax(diff_spark)),
            "max_abs_diff_single": float(diff_single.max()), "torch_threads_single": int(torch.get_num_threads()),
            "_files": [out]}


# ------------------------------------------------------------------------------------------------- 3. domain shift
def psi(source: np.ndarray, target: np.ndarray, bins: int = 10) -> float:
    edges = np.unique(np.quantile(source, np.linspace(0, 1, bins + 1)))
    if len(edges) < 3:                     # (nearly) constant or binary feature: use its own values as bins
        vals = np.unique(np.concatenate([source, target]))
        s = np.array([(source == v).mean() for v in vals])
        t = np.array([(target == v).mean() for v in vals])
    else:
        edges[0], edges[-1] = -np.inf, np.inf
        s = np.histogram(source, edges)[0] / len(source)
        t = np.histogram(target, edges)[0] / len(target)
    s, t = np.clip(s, 1e-4, None), np.clip(t, 1e-4, None)
    return float(np.sum((t - s) * np.log(t / s)))


def domain_shift(spark, stack) -> dict[str, Any]:
    from scipy.stats import ks_2samp
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import GroupKFold, cross_val_predict

    from src.models.mllib_regressor import BASE_FEATURES, block_fold
    from src.pipeline import _cells_with_speed

    q = latest_quarter()
    cells7 = pd.read_parquet(common.PROCESSED / "population_h3_r7.parquet")
    agg7 = pd.read_parquet(common.PROCESSED / "h3_r7_speed_flat.parquet")
    d = _cells_with_speed(SimpleNamespace(store={"stack": stack}), cells7[cells7["country_code"].notna()], agg7, q)
    obs = d[d["observed"] == 1].reset_index(drop=True)
    obs["weight"] = obs["tests"] / (obs["tests"] + 5.0)
    obs["label"] = obs["log_speed"]
    is_tr = (obs["country_code"] == "TR").to_numpy()
    src_, tgt = obs[~is_tr].reset_index(drop=True), obs[is_tr].reset_index(drop=True)
    names = {"log_pop_density": "log nüfus yoğunluğu", "log_ntl": "log yapılaşma (GHSL)", "log_road": "log yol yoğunluğu",
             "urban": "kentsel sınıf", "elev_km": "yükselti (km)", "slope": "eğim", "log_speed": "log indirme hızı (hedef)"}
    drift = []
    for f in [*BASE_FEATURES, "log_speed"]:
        a, b = src_[f].to_numpy(float), tgt[f].to_numpy(float)
        ks = ks_2samp(a, b)
        drift.append({"degisken": names[f], "kod": f, "komsu_ort": float(a.mean()), "tr_ort": float(b.mean()),
                      "smd": float((b.mean() - a.mean()) / np.sqrt((a.var() + b.var()) / 2)),
                      "ks_d": float(ks.statistic), "ks_p": float(ks.pvalue), "psi": psi(a, b)})
    drift_t = pd.DataFrame(drift)
    # domain classifier: how well do the covariates tell a Turkish cell from a neighbouring one?
    Xd, yd = obs[BASE_FEATURES].to_numpy(float), is_tr.astype(int)
    clf = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.1, random_state=SEED)
    pd_oof = cross_val_predict(clf, Xd, yd, groups=obs["block"].to_numpy(), cv=GroupKFold(5), method="predict_proba")[:, 1]
    auc = float(roc_auc_score(yd, pd_oof))
    p_src = np.clip(pd_oof[~is_tr], 1e-3, 1 - 1e-3)
    iw = (p_src / (1 - p_src)) * ((~is_tr).sum() / is_tr.sum())
    iw = np.clip(iw, None, np.quantile(iw, 0.99))
    iw = iw / iw.mean()
    ess = float(iw.sum() ** 2 / np.sum(iw ** 2))
    # transfer: every configuration is scored on the same Turkish block folds
    fold = block_fold(tgt["block"].tolist(), 5, seed=SEED)
    params = json.loads((common.RESULTS / "metrics_summary.json").read_text(encoding="utf-8"))["mllib"][
        "GBTRegressor"]["best_params"]
    feats = list(BASE_FEATURES)
    y = tgt["label"].to_numpy(float)
    preds: dict[str, np.ndarray] = {}
    t0 = time.perf_counter()
    preds["Yalnız Türkiye (blok CV)"] = np.full(len(tgt), np.nan)
    preds["Komşu ülkeler + Türkiye eğitim blokları"] = np.full(len(tgt), np.nan)
    for f in range(5):
        tr, te = fold != f, fold == f
        preds["Yalnız Türkiye (blok CV)"][te] = spark_fit_predict(spark, tgt[tr], tgt[te], feats, "GBT", params)
        both = pd.concat([src_, tgt[tr]], ignore_index=True)
        preds["Komşu ülkeler + Türkiye eğitim blokları"][te] = spark_fit_predict(spark, both, tgt[te], feats, "GBT",
                                                                                 params)
    preds["Yalnız komşu ülkeler"] = spark_fit_predict(spark, src_, tgt, feats, "GBT", params)
    preds["Yalnız komşu ülkeler, önem ağırlıklı"] = spark_fit_predict(
        spark, src_.assign(weight=src_["weight"] * iw), tgt, feats, "GBT", params)
    fit_s = time.perf_counter() - t0
    order = ["Yalnız Türkiye (blok CV)", "Yalnız komşu ülkeler", "Yalnız komşu ülkeler, önem ağırlıklı",
             "Komşu ülkeler + Türkiye eğitim blokları"]
    table = ci_table(y, {k: preds[k] for k in order}, tgt["block"].to_numpy(), reference="Yalnız Türkiye (blok CV)")
    out1 = lg.write_csv(drift_t, common.TABLES / "domain_shift_features.csv")
    out2 = lg.write_csv(table, common.TABLES / "domain_shift_transfer.csv")

    def row(name: str, metric: str) -> dict[str, Any]:
        r = table[(table["yontem"] == name) & (table["olcu"] == METRIC_NAMES[metric])].iloc[0]
        return {"value": float(r["deger"]), "low": float(r["ga95_alt"]), "high": float(r["ga95_ust"])}

    top = drift_t.sort_values("psi", ascending=False).iloc[0]
    return {"quarter": q, "n_source": int(len(src_)), "n_target": int(len(tgt)),
            "n_source_countries": int(src_["country_code"].nunique()), "n_target_blocks": int(tgt["block"].nunique()),
            "domain_auc": auc, "importance_ess": ess, "importance_ess_share": ess / len(src_),
            "max_psi_feature": str(top["degisken"]), "max_psi": float(top["psi"]),
            "target_shift_smd": float(drift_t.loc[drift_t["kod"] == "log_speed", "smd"].iloc[0]),
            "target_shift_psi": float(drift_t.loc[drift_t["kod"] == "log_speed", "psi"].iloc[0]),
            "fit_seconds": round(fit_s, 1), "params": params,
            "ci": {name: {mm: row(name, mm) for mm in METRIC_NAMES} for name in order},
            "diff": {name: {mm: row(f"Fark: Yalnız Türkiye (blok CV) − {name}", mm) for mm in METRIC_NAMES}
                     for name in order[1:]},
            "_files": [out1, out2]}


# ------------------------------------------------------------------------------------------------- figures
def _figure(same: pd.DataFrame, shift: pd.DataFrame) -> list:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from src.visualization import style

    style.apply_style()
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0), gridspec_kw={"width_ratios": [1, 1.25]})
    for ax, t, title, ref in ((axes[0], same, "Aynı uzamsal bölme (Türkiye, H3 r8)", "CNN (derin öğrenme)"),
                              (axes[1], shift, "Alan kayması (Türkiye blokları üzerinde)", "Yalnız Türkiye (blok CV)")):
        r = t[(t["olcu"] == METRIC_NAMES["r2_log"]) & ~t["yontem"].str.startswith("Fark")].iloc[::-1]
        ys = np.arange(len(r))
        colors = [style.BLUE if n == ref else style.ORANGE for n in r["yontem"]]
        ax.errorbar(r["deger"], ys, xerr=[r["deger"] - r["ga95_alt"], r["ga95_ust"] - r["deger"]], fmt="none",
                    ecolor=style.MUTED, capsize=3, linewidth=1.2)
        ax.scatter(r["deger"], ys, color=colors, zorder=3, s=36)
        ax.set_yticks(ys, r["yontem"])
        ax.axvline(0, color=style.AXIS, linewidth=0.8)
        ax.set_xlabel("R² (log hız), %95 blok bootstrap güven aralığı")
        ax.set_title(title, loc="left")
    fig.tight_layout()
    paths = style.save_figure(fig, FIGURES / "32_dl_mllib_ve_alan_kaymasi.png")
    plt.close(fig)
    return [p for p in paths if str(p).endswith(".png")]


def run_models(steps: tuple[str, ...] = ("same_split", "inference", "domain_shift")) -> dict[str, Any]:
    from src.engineering.bench import start_spark

    stack = load_stack()
    spark, _ = start_spark("GRUDD-models")
    summary: dict[str, Any] = {}
    files: list = []
    try:
        if "same_split" in steps:
            summary["same_split"] = dl_vs_mllib(spark, stack)
        if "inference" in steps:
            summary["inference"] = pandas_udf_inference(spark, stack)
        if "domain_shift" in steps:
            summary["domain_shift"] = domain_shift(spark, stack)
    finally:
        spark.stop()
    for part in summary.values():
        files += part.pop("_files", [])
    if {"same_split", "domain_shift"} <= set(summary):
        files += _figure(pd.read_csv(common.TABLES / "dl_vs_mllib_same_split.csv"),
                         pd.read_csv(common.TABLES / "domain_shift_transfer.csv"))
    prev = common.load_summary().get("models", {})
    common.update_summary("models", {**prev, **summary})
    common.log_experiment("models", "python -m src.engineering --steps models", {"steps": list(steps),
                          "bootstrap": B_BOOT, "seed": SEED}, files,
                          {k: {kk: vv for kk, vv in v.items() if not isinstance(vv, (dict, list))}
                           for k, v in summary.items()})
    return summary
