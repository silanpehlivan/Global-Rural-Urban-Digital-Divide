"""Qualitative claims in the report text, checked against the result files at build time.

The report's numbers are placeholders filled from the result files, but some sentences also state a direction
("C, B'ye göre kazanç getirmemiştir", "%1 veride en hızlı motor pandas'tır"). If a new measurement run turns
such a direction around, the build stops here instead of publishing a sentence the numbers no longer support.

    python scripts/report_claims.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs" / "tables"


def _eng() -> dict:
    return json.loads((ROOT / "results" / "engineering_summary.json").read_text(encoding="utf-8"))


def _row(df: pd.DataFrame, **cond) -> pd.Series:
    for k, v in cond.items():
        df = df[df[k] == v]
    if len(df) != 1:
        raise KeyError(f"{cond}: {len(df)} rows")
    return df.iloc[0]


def _width(ci: dict) -> float:
    return ci["high"] - ci["low"]


def claims() -> list[tuple[str, bool]]:
    e = _eng()
    q, f, i, b = e["quality"], e["fault_injection"], e["idempotency"], e["bench"]
    dl = e["delta"]
    m = e["models"]
    rules = pd.read_csv(TABLES / "quality_rules.csv")
    warn = rules[rules["onem"] == "uyarı"].sort_values("ihlal", ascending=False)
    approx = pd.DataFrame(b["exact_vs_approx"])
    cd = approx[approx["olcu"].str.startswith("Hücre sayısı")]
    pc = approx[approx["olcu"].str.startswith("Medyan indirme")]
    exact_cd = _row(cd, yontem="Kesin")["medyan_sn"]
    exact_pc = _row(pc, yontem="Kesin")["medyan_sn"]
    ladder = b["ladder"]
    same = pd.read_csv(TABLES / "dl_vs_mllib_same_split.csv")
    r2 = "R² (log hız)"
    cnn, gbt, rf, base = "CNN (derin öğrenme)", "MLlib GBT", "MLlib rastgele orman", "Ortalama (taban çizgisi)"

    summary = json.loads((ROOT / "results" / "metrics_summary.json").read_text(encoding="utf-8"))
    kf = {k["id"]: k["value"] for k in summary["key_findings"]}
    gap = pd.read_csv(TABLES / "rq1_country_rural_urban_gap.csv")
    fixed = gap[(gap["net_type"] == "fixed") & (gap["year_quarter"] == summary["run"]["quarters_cross_section"][1])]
    tr = _row(fixed, country_code="TR")
    slices = pd.read_csv(TABLES / "model_card_error_slices_CNN.csv")
    fiber = _row(pd.read_csv(TABLES / "turkey_btk_consistency_correlations.csv"), btk_gosterge="fiber_abone_100")

    ds = m["domain_shift"]
    nb, nbw = "Yalnız komşu ülkeler", "Yalnız komşu ülkeler, önem ağırlıklı"
    comb = "Komşu ülkeler + Türkiye eğitim blokları"

    def diff(other: str, metric: str = r2) -> pd.Series:
        return _row(same, yontem=f"Fark: {cnn} − {other}", olcu=metric)

    out = [
        # 5.1 quality gate
        ("5.1 kaynak temizdir: karantinaya alınan satır yok", q["n_quarantined"] == 0),
        ("5.1 en sık uyarı tek testli karolar (U01)", warn.iloc[0]["kural"] == "U01"),
        # 5.2 idempotent load
        ("5.2 yeniden yükleme 0 ekleme, 0 güncelleme, aynı özet",
         i["rerun_inserted"] == 0 and i["rerun_updated"] == 0 and i["rerun_same_fingerprint"]),
        ("5.2 düzeltilmiş satırlar yalnız güncelleme, satır sayısı korunur",
         i["corrected_updated"] == i["corrected_rows"] and i["corrected_row_count_same"]),
        ("5.2 yalnız ekleme iki koşuda satırı ikiye katlar", i["append_rows_after_two_loads"] == 2 * i["first_inserted"]),
        ("5.2 Parquet yeniden yazımı bayt bayt aynı", i["parquet_rewrite_identical"]),
        # 5.2 Delta Lake bronze and silver tables
        ("5.2 Delta bronz: aynı nesnelerle yeniden alım satır eklemez, yeni sürüm yazmaz",
         dl["bronze_rerun_added"] == 0 and not dl["bronze_rerun_new_version"]
         and dl["bronze_rerun_skipped_objects"] == dl["bronze_objects"]),
        ("5.2 Delta gümüş: ilk MERGE bronzdaki kapıdan geçen bütün satırları ekler",
         dl["silver_first_inserted"] == dl["silver_rows"] == dl["bronze_rows"] - dl["quarantine_rows"]),
        ("5.2 Delta gümüş: yeniden yükleme 0 ekleme, 0 güncelleme, yeni sürüm yok, aynı özet",
         dl["silver_rerun_inserted"] == 0 and dl["silver_rerun_updated"] == 0 and not dl["silver_rerun_new_version"]
         and dl["silver_rerun_same_fingerprint"]),
        ("5.2 Delta gümüş: düzeltilmiş satırlar yalnız güncelleme, satır sayısı korunur, dönüşte özgün özet",
         dl["corrected_updated"] == dl["corrected_rows"] and dl["corrected_row_count_same"] and dl["restored_same_fingerprint"]),
        ("5.2 Delta: zaman yolculuğu düzeltilmiş sürümü okur, şema kayması reddedilir",
         dl["time_travel_ok"] and dl["schema_drift_refused"]),
        ("5.2 Delta gümüş tablosunun içerik özeti DuckDB gümüş tablosununkiyle aynı", dl["silver_equals_duckdb"]),
        # 5.3 Spark tuning
        ("5.3 B, A'dan hızlı", b["spark_opt"]["B"] < b["spark_opt"]["A"]),
        ("5.3 C, B'ye göre kazanç getirmez", b["spark_opt"]["C"] >= b["spark_opt"]["B"]),
        ("5.3 D en hızlı varyant", b["spark_opt"]["D"] == min(b["spark_opt"].values())),
        ("5.3 X, A'dan da yavaş (yanlış fiziksel plan kazancı yok eder)", b["spark_opt"]["X"] > b["spark_opt"]["A"]),
        ("5.3 bütün varyantlar pandas sonucuyla aynı",
         all(c["unmatched"] == 0 and c["tests_equal"] and c["max_rel_diff_speed"] < 1e-9 for c in b["checks"].values())),
        # 5.4 inference
        ("5.4 dağıtık çıkarım tek makinede tek süreçten uzun sürer",
         m["inference"]["spark_median_s"] > m["inference"]["single_median_s"]),
        ("5.4 dağıtık tahminler kayıtlı tahminlerle aynı", m["inference"]["max_abs_diff_spark"] < 1e-5),
        # 6.1 fault injection
        ("6.1 enjekte edilen satırların tamamı yakalandı, yanlış alarm yok",
         f["detected_rows"] == f["injected_rows"] and f["false_positives"] == 0),
        ("6.1 şema kayması durduruldu, S3 hatası 3. denemede kurtarıldı",
         f["schema_drift_detected"] and f["s3_recovered"] and f["s3_retry_attempts"] == 3),
        # 4.2 / 6.2 scale ladder
        ("4.2 %1 veride en hızlı motor pandas", b["fastest_1"] == "pandas"),
        ("4.2 %100 veride en hızlı motor DuckDB", b["fastest_100"] == "duckdb"),
        ("4.2 Spark'ın büyüme katsayısı DuckDB'ninkinden küçük",
         b["growth_1_to_100"]["spark"] < b["growth_1_to_100"]["duckdb"]),
        ("6.2 Spark her ölçekte en yavaş motor",
         all(ladder["spark"][k] > max(ladder["pandas"][k], ladder["duckdb"][k]) for k in ("1", "10", "100"))),
        ("6.2 Spark %1 veride bile birkaç saniye sürer (1–10 sn)", 1 < ladder["spark"]["1"] < 10),
        # 6.4 research question
        ("6.4 Türkiye raporlanan ülkeler arasında en düşük kır/kent oranına sahip", tr["oran"] == fixed["oran"].min()),
        ("6.4 test ağırlıklı naif oran uçurumu küçük gösterir", tr["naif_test_agirlikli_oran"] > tr["oran"]),
        ("6.4 oran 2019'dan bu yana anlamlı biçimde düşer (uçurum açılır)",
         kf["panel_tr_fixed_ratio_trend_pct_yr"] < 0 and kf["panel_tr_fixed_trend_p"] < 0.05),
        ("6.4 AS-2: Ookla ve NDT aralıkları örtüşür, NDT aralığı 1'i içerir",
         kf["rq2_ookla_ratio_ci_high"] >= kf["rq2_ndt_ratio_ci_low"] and kf["rq2_ndt_ratio_ci_low"] < 1 < kf["rq2_ndt_ratio_ci_high"]),
        # 6.3 exact vs approximate
        ("6.3 yaklaşık ayrık sayım rsd 0,05'te kesinden hızlı",
         _row(cd, yontem="approx_count_distinct, rsd = 0,05")["medyan_sn"] < exact_cd),
        ("6.3 yaklaşık ayrık sayım rsd 0,01'de kesinden yavaş",
         _row(cd, yontem="approx_count_distinct, rsd = 0,01")["medyan_sn"] > exact_cd),
        ("6.3 yaklaşık yüzdelik her doğrulukta kesinin yarısından kısa", (pc[pc["yontem"] != "Kesin"]["medyan_sn"] < exact_pc / 2).all()),
        ("6.3 en doğru yaklaşık yüzdeliğin hatası binde birin altında",
         _row(pc, yontem="percentile_approx, doğruluk = 10.000")["en_buyuk_goreli_hata"] < 1e-3),
        # 6.5 DL vs MLlib on the same split
        ("6.5 bütün modeller taban çizgisini yener",
         all(_row(same, yontem=y, olcu=r2)["deger"] > _row(same, yontem=base, olcu=r2)["deger"] for y in (cnn, gbt, rf))
         and diff(base)["ga95_alt"] > 0),
        ("6.5 CNN ile GBT farkı anlamlı değil (R² GA sıfırı içerir)",
         diff(gbt)["ga95_alt"] < 0 < diff(gbt)["ga95_ust"]),
        ("6.5 rastgele orman R²'de CNN'den anlamlı biçimde iyi", diff(rf)["ga95_ust"] < 0),
        ("6.5 rastgele orman RMSE'de CNN'den anlamlı biçimde iyi", diff(rf, "RMSE (log hız)")["ga95_alt"] > 0),
        # 6.6 domain shift
        ("6.6 alan sınıflandırıcısı kaynağı ve hedefi ayırt eder (AUC > 0,7)", ds["domain_auc"] > 0.7),
        ("6.6 yalnız komşu ülkelerle eğitim anlamlı kayıp verir", ds["diff"][nb]["r2_log"]["low"] > 0),
        ("6.6 önem ağırlıklandırması aktarımı iyileştirmez ve aralığı genişletir",
         ds["ci"][nbw]["r2_log"]["value"] <= ds["ci"][nb]["r2_log"]["value"]
         and _width(ds["ci"][nbw]["r2_log"]) > _width(ds["ci"][nb]["r2_log"])),
        ("6.6 önem ağırlıklı R² aralığı sıfırı içerir", ds["ci"][nbw]["r2_log"]["low"] < 0 < ds["ci"][nbw]["r2_log"]["high"]),
        ("6.6 Türkiye blokları eklenince fark anlamsız (R² GA sıfırı içerir)",
         ds["diff"][comb]["r2_log"]["low"] < 0 < ds["diff"][comb]["r2_log"]["high"]),
        ("6.6 TR-DDI fiber abone yoğunluğuyla beklenen (negatif) yönde ve anlamlı ilişkili",
         fiber["spearman_rho"] < 0 and fiber["spearman_p"] < 0.05),
        ("6.6 TR-DDI uzamsal olarak kümelenir (Moran's I > 0, p < 0,05)",
         kf["tr_ddi_moran_I"] > 0 and kf["tr_ddi_moran_p"] < 0.05),
        # 6.7 refutation task
        ("6.7 IPW ve AIPW uçurumu naiften büyük gösterir, Heckman naife yakın (%5 içinde)",
         kf["sel_ipw_ratio"] < kf["sel_naive_ratio"] and kf["sel_aipw_ratio"] < kf["sel_naive_ratio"]
         and abs(kf["sel_heckman_ratio"] / kf["sel_naive_ratio"] - 1) < 0.05),
        ("6.7 hayal kırıklığı katsayısı pozitif (H5 reddedilir)", kf["frustration_beta"] > 0),
        # 8.4 model card slices
        ("8.4 CNN'in R² değeri kırsalda kentten düşük",
         _row(slices, dilim="Kırsal")["r2_log"] < _row(slices, dilim="Kentsel")["r2_log"]),
        ("8.4 en yüksek RMSE tek testli hücrelerde", slices.loc[slices["rmse_log"].idxmax(), "dilim"] == "1 test"),
        # 1.3 engineering success criteria (also the proposal, docs/ONERI_HEILMEIER.md)
        ("1.3 en az 12 kalite kuralı", q["n_rules"] >= 12),
        ("1.3 en az iki hata türü enjekte edildi, hepsi yakalandı",
         f["n_fault_types"] >= 2 and f["detection_rate"] == 1),
        ("1.3 Spark işinde ölçülmüş hızlanma 1'den büyük", b["spark_speedup_A_to_D"] > 1),
        ("1.3 ölçek merdiveni üç motorda %1, %10 ve %100 veriyle ölçüldü",
         all(set(ladder[k]) == {"1", "10", "100"} for k in ("pandas", "duckdb", "spark"))),
        # 9 success criterion 1
        ("9 Türkiye oranının GA'sı 1'i içermez, üç düzeltme de 1'in altında",
         kf["rq1_tr_fixed_ratio_ci_high"] < 1
         and all(kf[k] < 1 for k in ("sel_ipw_ratio", "sel_aipw_ratio", "sel_heckman_ratio"))),
    ]
    return out


def failures() -> list[str]:
    return [text for text, ok in claims() if not ok]


if __name__ == "__main__":
    bad = failures()
    for text, ok in claims():
        print(("ok    " if ok else "YANLIŞ ") + text)
    sys.exit(1 if bad else 0)
