"""Bronze quality gate for Ookla tiles: 20 rules, quarantine and fault injection.

Rules with severity ``hata`` send a row to quarantine; ``uyarı`` rules only flag rows for later steps (for example
single-test tiles, which the Empirical Bayes step shrinks). The gate runs inside the ingestion path
(:meth:`src.etl.ookla_s3_ingestor.OoklaS3Ingestor.read_bbox`) and offline on the cached bronze objects:

    python -m src.engineering --steps quality
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass
from typing import Any, Callable, Sequence

import numpy as np
import pandas as pd

from src.engineering import common
from src.utils import license_guard as lg
from src.utils.config import load_yaml
from src.utils.geo_utils import quadkeys_to_lonlat

SCHEMA: dict[str, str] = {"quadkey": "string", "avg_d_kbps": "integer", "avg_u_kbps": "integer",
                          "avg_lat_ms": "integer", "tests": "integer", "devices": "integer"}
KEY = ["net_type", "year_quarter", "quadkey"]
QUARTER = re.compile(r"^(\d{4})Q([1-4])$")


@dataclass(frozen=True)
class Rule:
    rule_id: str
    name: str
    severity: str                                   # "hata" -> quarantine, "uyarı" -> flag only
    check: Callable[[pd.DataFrame, dict[str, Any]], np.ndarray]   # True = violation


def _num(d: pd.DataFrame, col: str) -> pd.Series:
    return pd.to_numeric(d[col], errors="coerce")


def _qk(d: pd.DataFrame) -> pd.Series:
    return d["quadkey"].astype("string")


def _centre(d: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Tile centres for the well-formed quadkeys (16 digits 0-3); others get NaN."""
    qk = _qk(d)
    ok = (qk.str.len() == 16).fillna(False).to_numpy() & qk.str.fullmatch("[0-3]+").fillna(False).to_numpy()
    lon = np.full(len(d), np.nan)
    lat = np.full(len(d), np.nan)
    if ok.any():
        lon[ok], lat[ok] = quadkeys_to_lonlat(qk[ok].to_numpy(dtype=str))
    return lon, lat, ok


def _quarter_ok(q: pd.Series, first: str, last: str) -> np.ndarray:
    s = q.astype("string")
    fmt = s.str.fullmatch(QUARTER.pattern).fillna(False).to_numpy()
    in_range = (s >= first).fillna(False).to_numpy() & (s <= last).fillna(False).to_numpy()
    return fmt & in_range


RULES: list[Rule] = [
    Rule("Q01", "Zorunlu alanlarda boş değer yok", "hata",
         lambda d, c: d[list(SCHEMA) + ["net_type", "year_quarter"]].isna().any(axis=1).to_numpy()),
    Rule("Q02", "quadkey 16 haneli (yakınlaştırma düzeyi 16)", "hata",
         lambda d, c: ~(_qk(d).str.len() == 16).fillna(False).to_numpy()),
    Rule("Q03", "quadkey yalnız 0–3 rakamlarından oluşur", "hata",
         lambda d, c: ~_qk(d).str.fullmatch("[0-3]+").fillna(False).to_numpy()),
    Rule("Q04", "Anahtar tekil (ağ türü, çeyrek, quadkey)", "hata",
         lambda d, c: d.duplicated(KEY, keep="first").to_numpy()),
    Rule("Q05", "Ağ türü sabit ya da mobil", "hata",
         lambda d, c: ~d["net_type"].isin(["fixed", "mobile"]).to_numpy()),
    Rule("Q06", "Çeyrek biçimi YYYYQn ve 2019Q1–2026Q3 aralığında", "hata",
         lambda d, c: ~_quarter_ok(d["year_quarter"], c["first_quarter"], c["last_quarter"])),
    Rule("Q07", "İndirme hızı pozitif", "hata", lambda d, c: ~(_num(d, "avg_d_kbps") > 0).to_numpy()),
    Rule("Q08", "Yükleme hızı negatif değil", "hata", lambda d, c: ~(_num(d, "avg_u_kbps") >= 0).to_numpy()),
    Rule("Q09", "Gecikme negatif değil", "hata", lambda d, c: ~(_num(d, "avg_lat_ms") >= 0).to_numpy()),
    Rule("Q10", "Test sayısı en az 1", "hata", lambda d, c: ~(_num(d, "tests") >= 1).to_numpy()),
    Rule("Q11", "Cihaz sayısı en az 1", "hata", lambda d, c: ~(_num(d, "devices") >= 1).to_numpy()),
    Rule("Q12", "Cihaz sayısı test sayısını aşmaz", "hata",
         lambda d, c: (_num(d, "devices") > _num(d, "tests")).fillna(False).to_numpy()),
    Rule("Q13", "İndirme hızı 10 Gbit/s fiziksel üst sınırının altında", "hata",
         lambda d, c: (_num(d, "avg_d_kbps") > 10_000_000).fillna(False).to_numpy()),
    Rule("Q14", "Gecikme 10.000 ms üst sınırının altında", "hata",
         lambda d, c: (_num(d, "avg_lat_ms") > 10_000).fillna(False).to_numpy()),
    Rule("Q15", "Karo merkezi çalışma kutusunun içinde", "hata",
         lambda d, c: _outside_bbox(d, c["bbox"])),
    Rule("U01", "Tek testli karo (güvenilirlik düşük, EB ile büzülür)", "uyarı",
         lambda d, c: (_num(d, "tests") == 1).fillna(False).to_numpy()),
    Rule("U02", "İndirme hızı 256 kbit/s altında (genişbant altı)", "uyarı",
         lambda d, c: (_num(d, "avg_d_kbps") < 256).fillna(False).to_numpy()),
    Rule("U03", "İndirme hızı 1 Gbit/s üstünde (doğrulanmalı)", "uyarı",
         lambda d, c: (_num(d, "avg_d_kbps") > 1_000_000).fillna(False).to_numpy()),
    Rule("U04", "Gecikme 0 ms (yuvarlama ya da yerel sunucu)", "uyarı",
         lambda d, c: (_num(d, "avg_lat_ms") == 0).fillna(False).to_numpy()),
    Rule("U05", "Gecikme 2.000 ms üstünde", "uyarı",
         lambda d, c: (_num(d, "avg_lat_ms") > 2_000).fillna(False).to_numpy()),
]


def _outside_bbox(d: pd.DataFrame, bbox: Sequence[float]) -> np.ndarray:
    lon, lat, ok = _centre(d)
    lon0, lat0, lon1, lat1 = bbox
    inside = ok & (lon >= lon0) & (lon <= lon1) & (lat >= lat0) & (lat <= lat1)
    return ok & ~inside            # malformed quadkeys are caught by Q02/Q03


def gate_context(cfg: dict[str, Any] | None = None) -> dict[str, Any]:
    cfg = cfg or load_yaml("pipeline_config.yaml")
    return {"bbox": list(cfg["sample"]["bbox"]), "first_quarter": cfg["ookla"]["first_quarter"],
            "last_quarter": cfg["ookla"]["last_quarter"]}


def schema_problems(df: pd.DataFrame) -> list[str]:
    """Batch-level check (schema drift): missing columns or wrong types make the whole batch fail."""
    problems = []
    for col, kind in SCHEMA.items():
        if col not in df.columns:
            problems.append(f"eksik sütun: {col}")
        elif kind == "integer" and not pd.api.types.is_integer_dtype(df[col]) and not pd.api.types.is_float_dtype(df[col]):
            problems.append(f"{col} sayısal değil ({df[col].dtype})")
        elif kind == "string" and pd.api.types.is_numeric_dtype(df[col]):
            problems.append(f"{col} metin değil ({df[col].dtype})")
    return problems


def evaluate(df: pd.DataFrame, ctx: dict[str, Any]) -> pd.DataFrame:
    """Boolean violation matrix (rows x rules)."""
    return pd.DataFrame({r.rule_id: np.asarray(r.check(df, ctx), dtype=bool) for r in RULES}, index=df.index)


def gate(df: pd.DataFrame, ctx: dict[str, Any] | None = None) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Split a bronze batch into (passed, quarantined, stats). A schema problem quarantines the whole batch."""
    ctx = ctx or gate_context()
    problems = schema_problems(df)
    if problems:
        q = df.assign(ihlal="SCHEMA: " + "; ".join(problems))
        return df.iloc[0:0], q, {"rows": len(df), "quarantined": len(df), "schema_problems": problems}
    v = evaluate(df, ctx)
    hard = [r.rule_id for r in RULES if r.severity == "hata"]
    bad = v[hard].any(axis=1).to_numpy()
    q = df.loc[bad].copy()
    if len(q):
        q["ihlal"] = v.loc[bad, hard].apply(lambda r: ",".join(r.index[r.to_numpy()]), axis=1).to_numpy()
    stats = {"rows": len(df), "quarantined": int(bad.sum()),
             "violations": {k: int(n) for k, n in v.sum().items() if n}}
    return df.loc[~bad], q, stats


# --------------------------------------------------------------------------------------- offline run
def run_quality() -> dict[str, Any]:
    """Gate every cached bronze object; write the rule table, the quarantine and the summary."""
    ctx = gate_context()
    t0 = time.perf_counter()
    files = common.bronze_files()
    bronze = common.read_bronze(files)
    v = evaluate(bronze, ctx)
    secs = time.perf_counter() - t0
    hard = [r.rule_id for r in RULES if r.severity == "hata"]
    bad = v[hard].any(axis=1).to_numpy()
    quarantine = bronze.loc[bad].copy()
    if len(quarantine):
        quarantine["ihlal"] = v.loc[bad, hard].apply(lambda r: ",".join(r.index[r.to_numpy()]), axis=1).to_numpy()
    qdir = common.PROCESSED / "quarantine"
    qdir.mkdir(parents=True, exist_ok=True)
    lg.write_parquet(quarantine if len(quarantine) else bronze.iloc[0:0].assign(ihlal=pd.Series(dtype=str)),
                     qdir / "ookla_bronze_quarantine.parquet")
    n = len(bronze)
    rows = [{"kural": r.rule_id, "tanim": r.name, "onem": r.severity, "kontrol_edilen": n,
             "ihlal": int(v[r.rule_id].sum()), "ihlal_orani": float(v[r.rule_id].mean())} for r in RULES]
    table = pd.DataFrame(rows)
    out = lg.write_csv(table, common.TABLES / "quality_rules.csv")
    summary = {"n_rules": len(RULES), "n_error_rules": len(hard), "n_warning_rules": len(RULES) - len(hard),
               "n_objects": len(files), "n_rows": n, "n_quarantined": int(bad.sum()),
               "quarantine_rate": float(bad.mean()), "n_flagged_warning": int(v[[r.rule_id for r in RULES
                                                                                  if r.severity == "uyarı"]].any(axis=1).sum()),
               "single_test_share": float(v["U01"].mean()), "seconds": round(secs, 2),
               "rows_per_second": round(n / secs, 0)}
    common.update_summary("quality", summary)
    common.log_experiment("quality_gate", "python -m src.engineering --steps quality",
                          {"rules": len(RULES), "bbox": ctx["bbox"]}, [out], summary)
    return summary


# --------------------------------------------------------------------------------------- fault injection
OUTSIDE_QUADKEY = "1202022300000000"     # a zoom-16 tile in northern France (~1.4° E, ~49.8° N): outside the box


def inject_faults(clean: pd.DataFrame, n: int = 200, seed: int = 7) -> tuple[pd.DataFrame, dict[str, np.ndarray]]:
    """Corrupt ``n`` distinct rows per fault type; return the faulty batch and the injected row labels."""
    rng = np.random.default_rng(seed)
    d = clean.copy().reset_index(drop=True)
    d["quadkey"] = d["quadkey"].astype(object)
    d["tests"] = d["tests"].astype(float)          # allows a missing value
    picks = rng.permutation(len(d))
    faults: dict[str, np.ndarray] = {}

    def take(name: str) -> np.ndarray:
        k = len(faults)
        idx = d.index[picks[k * n:(k + 1) * n]].to_numpy()
        faults[name] = idx
        return idx

    i = take("negatif_indirme")
    d.loc[i, "avg_d_kbps"] = -d.loc[i, "avg_d_kbps"]
    i = take("gecersiz_quadkey_rakami")
    d.loc[i, "quadkey"] = [q[:5] + "7" + q[6:] for q in d.loc[i, "quadkey"]]
    i = take("kisaltilmis_quadkey")
    d.loc[i, "quadkey"] = [q[:-1] for q in d.loc[i, "quadkey"]]
    i = take("cihaz_test_tutarsizligi")
    d.loc[i, "devices"] = d.loc[i, "tests"] + 3
    i = take("eksik_deger")
    d.loc[i, "tests"] = np.nan
    i = take("kutu_disi_karo")
    d.loc[i, "quadkey"] = OUTSIDE_QUADKEY
    i = take("gercek_disi_hiz")
    d.loc[i, "avg_d_kbps"] = 50_000_000
    i = take("gecersiz_ceyrek")
    d.loc[i, "year_quarter"] = "2031Q5"
    # duplicates: copies of n clean rows appended at the end
    dup_src = d.index[picks[len(faults) * n:(len(faults) + 1) * n]]
    dups = d.loc[dup_src].copy()
    start = len(d)
    d = pd.concat([d, dups], ignore_index=True)
    faults["yinelenen_kayit"] = np.arange(start, start + len(dups))
    return d, faults


EXPECTED = {"negatif_indirme": "Q07", "gecersiz_quadkey_rakami": "Q03", "kisaltilmis_quadkey": "Q02",
            "cihaz_test_tutarsizligi": "Q12", "eksik_deger": "Q01", "kutu_disi_karo": "Q15",
            "gercek_disi_hiz": "Q13", "gecersiz_ceyrek": "Q06", "yinelenen_kayit": "Q04"}
LABELS = {"negatif_indirme": "Negatif indirme hızı", "gecersiz_quadkey_rakami": "quadkey içinde geçersiz rakam",
          "kisaltilmis_quadkey": "Kısaltılmış quadkey", "cihaz_test_tutarsizligi": "Cihaz sayısı > test sayısı",
          "eksik_deger": "Eksik test sayısı", "kutu_disi_karo": "Kutu dışında karo",
          "gercek_disi_hiz": "Gerçek dışı hız (50 Gbit/s)", "gecersiz_ceyrek": "Geçersiz çeyrek (2031Q5)",
          "yinelenen_kayit": "Yinelenen kayıt", "sema_kaymasi": "Şema kayması (sütun adı değişti)",
          "s3_gecici_hata": "S3 okuma hatası (2 kez)"}


def _s3_retry_probe() -> dict[str, Any]:
    """Infrastructure fault: the S3 read fails twice, the client must retry and succeed (no network used)."""
    import tempfile
    from pathlib import Path
    from unittest import mock

    from src.etl import live_s3

    calls = {"n": 0}

    def flaky(_uri, _bbox):
        calls["n"] += 1
        if calls["n"] <= 2:
            raise ConnectionError("injected S3 read failure")
        return pd.DataFrame({"quadkey": ["1220"], "avg_d_kbps": [1], "avg_u_kbps": [1], "avg_lat_ms": [1],
                             "tests": [1], "devices": [1]})

    meta = live_s3.ObjectMeta(key="k", s3_uri="s3://b/k", https_url="https://b/k", size=1, etag="e" * 32,
                              last_modified="-")
    with tempfile.TemporaryDirectory() as tmp, \
            mock.patch.object(live_s3, "head_object", return_value=meta), \
            mock.patch.object(live_s3.LiveOoklaClient, "_duckdb", staticmethod(flaky)), \
            mock.patch.object(live_s3.time, "sleep", lambda s: None):
        raw = live_s3.LiveOoklaClient(Path(tmp)).fetch_bbox("fixed", "2024Q1", [0, 0, 1, 1])
    return {"attempts": calls["n"], "recovered": bool(len(raw) == 1)}


def run_fault_injection(sample_rows: int = 20_000, n: int = 200, seed: int = 7) -> dict[str, Any]:
    ctx = gate_context()
    bronze = common.read_bronze()
    clean_pool = bronze.sample(sample_rows, random_state=seed).reset_index(drop=True)
    _, q0, s0 = gate(clean_pool, ctx)
    faulty, faults = inject_faults(clean_pool, n=n, seed=seed)
    v = evaluate(faulty, ctx)
    hard = [r.rule_id for r in RULES if r.severity == "hata"]
    quarantined = v[hard].any(axis=1).to_numpy()
    injected = np.zeros(len(faulty), dtype=bool)
    rows = []
    for name, idx in faults.items():
        injected[idx] = True
        rows.append({"hata_turu": LABELS[name], "beklenen_kural": EXPECTED[name], "enjekte": len(idx),
                     "beklenen_kuralla_yakalanan": int(v.loc[idx, EXPECTED[name]].sum()),
                     "karantinaya_alinan": int(quarantined[idx].sum())})
    # batch-level schema drift
    drift = clean_pool.rename(columns={"avg_d_kbps": "download_kbps"})
    _, qd, sd = gate(drift, ctx)
    rows.append({"hata_turu": LABELS["sema_kaymasi"], "beklenen_kural": "Şema", "enjekte": len(drift),
                 "beklenen_kuralla_yakalanan": len(qd) if sd.get("schema_problems") else 0,
                 "karantinaya_alinan": len(qd)})
    probe = _s3_retry_probe()
    rows.append({"hata_turu": LABELS["s3_gecici_hata"], "beklenen_kural": "Yeniden deneme", "enjekte": 2,
                 "beklenen_kuralla_yakalanan": 2 if probe["recovered"] else 0, "karantinaya_alinan": 0})
    table = pd.DataFrame(rows)
    table["yakalama_orani"] = table["beklenen_kuralla_yakalanan"] / table["enjekte"]
    out = lg.write_csv(table, common.TABLES / "fault_injection.csv")
    false_pos = int((quarantined & ~injected).sum())
    summary = {"sample_rows": sample_rows, "rows_per_fault": n, "n_fault_types": len(table),
               "n_row_fault_types": len(faults), "injected_rows": int(injected.sum()),
               "detected_rows": int((quarantined & injected).sum()),
               "detection_rate": float((quarantined & injected).sum() / injected.sum()),
               "false_positives": false_pos, "clean_pool_quarantined": int(s0["quarantined"]),
               "schema_drift_detected": bool(sd.get("schema_problems")), "s3_retry_attempts": probe["attempts"],
               "s3_recovered": probe["recovered"]}
    common.update_summary("fault_injection", summary)
    common.log_experiment("fault_injection", "python -m src.engineering --steps faults",
                          {"sample_rows": sample_rows, "rows_per_fault": n, "seed": seed}, [out], summary)
    return summary
