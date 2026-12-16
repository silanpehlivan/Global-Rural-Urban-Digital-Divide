"""Measured engineering evidence for the Spark job: before/after tuning, the plan (``explain``), Spark UI records,
a 1 % / 10 % / 100 % scale ladder across pandas, DuckDB and Spark, and exact versus approximate aggregation.

The job is the project's bronze -> gold step on the whole cached panel (62 bronze objects, 2019Q1-2026Q3, fixed
and mobile): keep valid tiles, decode quadkeys, index H3 res 7 and aggregate per (cell, quarter, network) with the
test-weighted log-mean speed used everywhere in the pipeline. All three engines compute the same table; the
outputs are compared before any time is reported.

    python -m src.engineering --steps bench
"""
from __future__ import annotations

import contextlib
import io
import json
import math
import os
import statistics
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

from src.engineering import common
from src.utils import license_guard as lg
from src.utils.config import PROJECT_ROOT
from src.utils.geo_utils import latlng_to_h3, quadkeys_to_lonlat

BENCH_DATA = common.PROCESSED / "bench"
FRACTIONS = (0.01, 0.10, 1.0)
KEYS = ["h3_r7", "year_quarter", "net_type"]
OUT_COLS = KEYS + ["tests", "devices", "n_tiles", "speed_mbps", "latency_ms"]
SCREENSHOTS = PROJECT_ROOT / "outputs" / "screenshots"
FIGURES = PROJECT_ROOT / "outputs" / "figures"


# ------------------------------------------------------------------------------------------------- inputs
def prepare_inputs(seed: int = 42) -> dict[float, Path]:
    """One Parquet file per fraction of the bronze panel (row samples with a fixed seed)."""
    BENCH_DATA.mkdir(parents=True, exist_ok=True)
    bronze = common.read_bronze()
    paths = {}
    for f in FRACTIONS:
        p = BENCH_DATA / f"bronze_{int(round(f * 100)):03d}pct.parquet"
        part = bronze if f == 1.0 else bronze.sample(frac=f, random_state=seed)
        # 50.000-row groups let Spark split the file across all cores (one row group cannot be split)
        part.reset_index(drop=True).to_parquet(p, index=False, row_group_size=50_000)
        paths[f] = p
    return paths


def h3_of_quadkeys(q: np.ndarray) -> np.ndarray:
    lon, lat = quadkeys_to_lonlat(np.asarray(q, dtype=str))
    return latlng_to_h3(lat, lon, 7).astype(str)


def h3_of_quadkey(q: str) -> str:
    """Row-at-a-time version of :func:`h3_of_quadkeys` (same tile-centre formula), used by the plain Python UDF."""
    import h3

    x = y = 0
    z = len(q)
    for i, ch in enumerate(q):
        d = ord(ch) - 48
        mask = 1 << (z - 1 - i)
        if d & 1:
            x |= mask
        if d & 2:
            y |= mask
    n = float(2 ** z)
    lon = (x + 0.5) / n * 360.0 - 180.0
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + 0.5) / n))))
    return h3.latlng_to_cell(lat, lon, 7)


# ------------------------------------------------------------------------------------------------- engines
def job_pandas(path: Path) -> pd.DataFrame:
    d = pd.read_parquet(path, columns=["quadkey", "avg_d_kbps", "avg_lat_ms", "tests", "devices", "net_type",
                                       "year_quarter"])
    d = d[(d["avg_d_kbps"] > 0) & (d["tests"] > 0)]
    keys = pd.unique(d["quadkey"])                        # H3 once per distinct tile (11 % of the rows at 100 %)
    h3_map = pd.Series(h3_of_quadkeys(keys), index=keys)
    d = d.assign(h3_r7=d["quadkey"].map(h3_map).to_numpy(),
                 _lt=np.log(d["avg_d_kbps"] / 1000.0) * d["tests"], _latt=d["avg_lat_ms"] * d["tests"])
    g = d.groupby(KEYS, as_index=False).agg(tests=("tests", "sum"), devices=("devices", "sum"),
                                            n_tiles=("quadkey", "size"), _lt=("_lt", "sum"), _latt=("_latt", "sum"))
    g["speed_mbps"] = np.exp(g["_lt"] / g["tests"])
    g["latency_ms"] = g["_latt"] / g["tests"]
    return g[OUT_COLS]


def _duckdb_h3(q):
    import pyarrow as pa

    return pa.array(h3_of_quadkeys(q.to_numpy(zero_copy_only=False)))


def job_duckdb(path: Path) -> pd.DataFrame:
    import duckdb

    con = duckdb.connect()
    con.execute("SET enable_progress_bar = false")
    con.create_function("qk_h3", _duckdb_h3, ["VARCHAR"], "VARCHAR", type="arrow")
    sql = f"""WITH t AS (SELECT * FROM read_parquet('{Path(path).as_posix()}') WHERE avg_d_kbps > 0 AND tests > 0),
                   k AS (SELECT quadkey, qk_h3(quadkey) AS h3_r7 FROM (SELECT DISTINCT quadkey FROM t))
              SELECT k.h3_r7, t.year_quarter, t.net_type, sum(t.tests) AS tests, sum(t.devices) AS devices,
                     count(*) AS n_tiles, exp(sum(ln(t.avg_d_kbps / 1000.0) * t.tests) / sum(t.tests)) AS speed_mbps,
                     sum(t.avg_lat_ms * t.tests) / sum(t.tests) AS latency_ms
              FROM t JOIN k USING (quadkey)
              GROUP BY ALL"""
    out = con.execute(sql).df()
    con.close()
    return out[OUT_COLS]


def start_spark(app: str = "GRUDD-bench"):
    """Local Spark with the web UI on 127.0.0.1 (the pipeline's own session keeps the UI off)."""
    os.environ["PYSPARK_PYTHON"] = sys.executable
    os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
    os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, [str(PROJECT_ROOT), os.environ.get("PYTHONPATH")]))
    from pyspark.sql import SparkSession

    t0 = time.perf_counter()
    spark = (SparkSession.builder.master("local[*]").appName(app)
             .config("spark.driver.memory", "6g").config("spark.ui.enabled", "true")
             .config("spark.ui.port", "4040").config("spark.driver.host", "127.0.0.1")
             .config("spark.driver.bindAddress", "127.0.0.1").config("spark.ui.showConsoleProgress", "false")
             .config("spark.sql.session.timeZone", "UTC").config("spark.sql.execution.arrow.pyspark.enabled", "true")
             .config("spark.sql.execution.pythonUDF.arrow.enabled", "false")
             # the counter-example X builds its broadcast table behind a 200-task UDF; that takes about the
             # default 300 s limit, so a slow repetition would abort the whole run instead of being measured
             .config("spark.sql.broadcastTimeout", "1800")
             .getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    return spark, time.perf_counter() - t0


VARIANTS: dict[str, dict[str, Any]] = {
    "A": {"ad": "Önce: her satıra satır satır Python UDF, 200 karıştırma bölümü, AQE kapalı",
          "udf": "row", "distinct": False, "partitions": 200, "aqe": False},
    "B": {"ad": "A + vektörel pandas_udf (Arrow yığınları)",
          "udf": "pandas", "distinct": False, "partitions": 200, "aqe": False},
    "C": {"ad": "B + 16 karıştırma bölümü (çekirdek sayısı) + AQE açık",
          "udf": "pandas", "distinct": False, "partitions": 16, "aqe": True},
    "D": {"ad": "Sonra: C + H3 yalnız ayrık karolara, yayın (broadcast) birleştirmesiyle",
          "udf": "pandas", "distinct": True, "partitions": 16, "aqe": True},
    # negative control, measured once: the distinct step alone moves the UDF behind a 200-partition shuffle
    "X": {"ad": "Karşı örnek: B + ayrık karolar, 200 bölüm, AQE kapalı (UDF 200 görevde)",
          "udf": "pandas", "distinct": True, "partitions": 200, "aqe": False, "repeat": 1},
}


def spark_job(spark, path: Path, variant: str):
    """Lazy Spark plan of the job for one tuning variant (the session settings are applied here)."""
    from pyspark.sql import functions as F
    from pyspark.sql.functions import pandas_udf, udf

    v = VARIANTS[variant]
    spark.conf.set("spark.sql.shuffle.partitions", str(v["partitions"]))
    spark.conf.set("spark.sql.adaptive.enabled", "true" if v["aqe"] else "false")
    if v["udf"] == "row":
        to_h3 = udf(h3_of_quadkey, "string", useArrow=False)     # pickled rows, one Python call per row
    else:
        @pandas_udf("string")
        def to_h3(q: pd.Series) -> pd.Series:
            return pd.Series(h3_of_quadkeys(q.to_numpy()))
    df = spark.read.parquet(str(path)).where((F.col("avg_d_kbps") > 0) & (F.col("tests") > 0))
    if v["distinct"]:   # the UDF runs once per distinct tile; the small key table is broadcast to every task
        keys = df.select("quadkey").distinct().withColumn("h3_r7", to_h3("quadkey"))
        df = df.join(F.broadcast(keys), "quadkey")
    else:
        df = df.withColumn("h3_r7", to_h3("quadkey"))
    return (df.groupBy(*KEYS).agg(
        F.sum("tests").alias("tests"), F.sum("devices").alias("devices"), F.count("quadkey").alias("n_tiles"),
        F.exp(F.sum(F.log(F.col("avg_d_kbps") / 1000.0) * F.col("tests")) / F.sum("tests")).alias("speed_mbps"),
        (F.sum(F.col("avg_lat_ms") * F.col("tests")) / F.sum("tests")).alias("latency_ms")))


def explain_text(df) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        df.explain(mode="formatted")
    return buf.getvalue()


def run_spark(spark, path: Path, variant: str, label: str) -> pd.DataFrame:
    spark.sparkContext.setJobDescription(label)
    out = spark_job(spark, path, variant).toPandas()
    spark.sparkContext.setJobDescription(None)
    return out[OUT_COLS]


# ------------------------------------------------------------------------------------------------- checks
def compare(a: pd.DataFrame, b: pd.DataFrame) -> dict[str, Any]:
    m = a.merge(b, on=KEYS, suffixes=("", "_b"), how="outer", indicator=True)
    both = m["_merge"] == "both"
    rel = (m.loc[both, "speed_mbps"] - m.loc[both, "speed_mbps_b"]).abs() / m.loc[both, "speed_mbps_b"]
    return {"rows_a": len(a), "rows_b": len(b), "unmatched": int((~both).sum()),
            "max_rel_diff_speed": float(rel.max()) if len(rel) else 0.0,
            "tests_equal": bool((m.loc[both, "tests"] == m.loc[both, "tests_b"]).all())}


def _ui_get(base: str, path: str) -> Any:
    with urllib.request.urlopen(f"{base}/api/v1/{path}", timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def _shoot(url: str, out: Path, size: tuple[int, int]) -> bool:
    """Headless Edge/Chrome screenshot of a Spark UI page (throwaway profile, local address only)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("capture_screenshots", PROJECT_ROOT / "scripts" / "capture_screenshots.py")
    cs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cs)
    try:
        cs.shoot(cs.find_browser(), url, out, size, budget_ms=8000)
        cs.crop_to_content(out)
        lg.stamp_file(out)
        return True
    except (SystemExit, Exception) as err:  # noqa: BLE001 - the measurement stands without the picture
        print(f"Spark UI screenshot skipped: {err}")
        return False


def median(xs: list[float]) -> float:
    return float(statistics.median(xs))


# ------------------------------------------------------------------------------------------------- figures
def _figures(ladder: pd.DataFrame, opt: pd.DataFrame, repeat: int) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from src.visualization import style

    style.apply_style()
    paths = []
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    names = {"pandas": "pandas (tek süreç)", "duckdb": "DuckDB (SQL + Arrow UDF)", "spark": "Spark local[*] (sonra)"}
    for eng, color in zip(("pandas", "duckdb", "spark"), (style.ORANGE, style.AQUA, style.BLUE)):
        d = ladder[ladder["motor"] == eng].sort_values("satir")
        ax.plot(d["satir"], d["medyan_sn"], marker="o", color=color, label=names[eng], linewidth=2)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Bronz satır sayısı (%1, %10, %100; log ölçek)")
    ax.set_ylabel(f"Uçtan uca süre, sn ({repeat} koşunun medyanı; log)")
    ax.set_title("Ölçek merdiveni: aynı bronz → altın işi üç motorda", loc="left")
    ax.legend(frameon=False)
    paths += style.save_figure(fig, FIGURES / "30_olcek_merdiveni.png")
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    o = opt[opt["varyant"] != "X"].iloc[::-1]      # the single-run counter-example is reported in the table
    colors = [style.BLUE if k == "D" else (style.ORANGE if k == "A" else style.MUTED) for k in o["varyant"]]
    ax.barh([f"{k}: {a}" for k, a in zip(o["varyant"], o["kisa_ad"])], o["medyan_sn"], color=colors)
    for y, (s, x) in enumerate(zip(o["medyan_sn"], o["hizlanma"])):
        ax.text(s, y, f"  {s:.1f} sn  (×{x:.2f})", va="center", fontsize=9, color=style.INK)
    ax.set_xlabel(f"%100 veride uçtan uca süre, sn ({repeat} koşunun medyanı)")
    ax.set_title("Spark işi: önce ve sonra", loc="left")
    ax.set_xlim(0, float(o["medyan_sn"].max()) * 1.35)
    paths += style.save_figure(fig, FIGURES / "31_spark_iyilestirme.png")
    plt.close(fig)
    return [p for p in paths if str(p).endswith(".png")]


UI_PLAN_FILL = (160, 223, 255)     # Spark UI's light-blue fill of the plan graph's stage boxes


def spark_ui_figure() -> Path | None:
    """Spark UI SQL plans of variant A (before) and D (after) side by side, cut from the saved screenshots under
    each plan graph (the job list below it is dropped); ``None`` when a screenshot is missing."""
    from matplotlib import font_manager
    from PIL import Image, ImageDraw, ImageFont

    srcs = [SCREENSHOTS / "27_spark_ui_plan_once.png", SCREENSHOTS / "28_spark_ui_plan_sonra.png"]
    if not all(p.exists() for p in srcs):
        return None
    crops = []
    for p in srcs:
        im = Image.open(p).convert("RGB")
        # the plan graph is drawn in the middle of the page; its stage boxes fill wide runs of a row with the light
        # blue, while the job list under it has the colour only in thin text edges and in its progress bars (x > 1190)
        graph = np.asarray(im).astype(int)[320:, 300:1150]
        rows = np.where((np.abs(graph - np.array(UI_PLAN_FILL)) < 12).all(axis=2).sum(axis=1) >= 60)[0]
        bottom = min(im.height, 320 + int(rows.max()) + 30) if len(rows) else im.height
        crops.append(im.crop((0, 0, min(im.width, 1232), bottom)))   # up to the duration column
    font_path = font_manager.findfont(font_manager.FontProperties(family="DejaVu Sans"))
    big, small = ImageFont.truetype(font_path, 34), ImageFont.truetype(font_path, 22)
    gap, top, foot = 40, 64, 46
    height = max(c.height for c in crops)
    out = Image.new("RGB", (sum(c.width for c in crops) + gap, top + height + foot), "white")
    draw = ImageDraw.Draw(out)
    x = 0
    for crop, label in zip(crops, ("(a) A: önce", "(b) D: sonra")):
        out.paste(crop, (x, top))
        draw.rectangle([x, top, x + crop.width - 1, top + crop.height - 1], outline=(190, 190, 190), width=2)
        draw.text((x + 6, 12), label, fill=(17, 17, 17), font=big)
        x += crop.width + gap
    note = (f"Kaynak: Spark UI ekran görüntüleri (yerel koşu), veri: Ookla Open Data | Lisans: {lg.LICENSE_ID}"
            " - ticari olmayan, aynı lisansla paylaşım")
    draw.text((out.width - 6, top + height + 12), note, fill=(85, 85, 85), font=small, anchor="ra")
    path = FIGURES / "33_spark_ui_once_sonra.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path, dpi=(200, 200))
    lg.stamp_file(path)
    return path


def redraw_figures() -> list[Path]:
    """Figures 30, 31 and 33 again from the saved tables and screenshots (no new measurement)."""
    lad = pd.read_csv(common.TABLES / "scale_ladder.csv")
    opt = pd.read_csv(common.TABLES / "spark_optimization.csv")
    ui = spark_ui_figure()
    return _figures(lad, opt, int(common.load_summary()["bench"]["repeat"])) + ([ui] if ui else [])


# ------------------------------------------------------------------------------------------------- run
def run_bench(repeat: int = 5) -> dict[str, Any]:
    paths = prepare_inputs()
    rows_of = {f: int(pd.read_parquet(p, columns=["tests"]).shape[0]) for f, p in paths.items()}
    runs: list[dict[str, Any]] = []
    results: dict[tuple[str, float], pd.DataFrame] = {}

    def measure(engine: str, frac: float, fn: Callable[[], pd.DataFrame]) -> None:
        secs, out = common.timed(fn, repeat)
        results[(engine, frac)] = out
        for i, s in enumerate(secs, 1):
            runs.append({"deney": "olcek_merdiveni", "motor": engine, "oran": frac, "satir": rows_of[frac],
                         "kosu": i, "sure_sn": round(s, 3)})

    for f in FRACTIONS:
        measure("pandas", f, lambda f=f: job_pandas(paths[f]))
        measure("duckdb", f, lambda f=f: job_duckdb(paths[f]))
    spark, start_s = start_spark()
    sc = spark.sparkContext
    ui = sc.uiWebUrl.replace(sc.uiWebUrl.split("://")[1].split(":")[0], "127.0.0.1") if sc.uiWebUrl else None
    run_spark(spark, paths[0.01], "D", "ısınma (JVM ve Python işçileri)")
    for f in FRACTIONS:
        measure("spark", f, lambda f=f: run_spark(spark, paths[f], "D", f"ölçek merdiveni %{int(f * 100)}"))
    checks = {"pandas_vs_duckdb": compare(results[("pandas", 1.0)], results[("duckdb", 1.0)]),
              "pandas_vs_spark": compare(results[("pandas", 1.0)], results[("spark", 1.0)])}
    # ---- before / after tuning on 100 %
    explain = {}
    opt_runs: dict[str, list[float]] = {}
    for k in VARIANTS:
        explain[k] = explain_text(spark_job(spark, paths[1.0], k))
        secs, out = common.timed(lambda k=k: run_spark(spark, paths[1.0], k, f"{k}: {VARIANTS[k]['ad']}"),
                                 VARIANTS[k].get("repeat", repeat))
        opt_runs[k] = secs
        checks[f"variant_{k}_vs_pandas"] = compare(results[("pandas", 1.0)], out)
        for i, s in enumerate(secs, 1):
            runs.append({"deney": "spark_iyilestirme", "motor": f"spark_{k}", "oran": 1.0, "satir": rows_of[1.0],
                         "kosu": i, "sure_sn": round(s, 3)})
    common.SPARK_OUT.mkdir(parents=True, exist_ok=True)
    (common.SPARK_OUT / "explain_once_A.txt").write_text(explain["A"], encoding="utf-8")
    (common.SPARK_OUT / "explain_sonra_D.txt").write_text(explain["D"], encoding="utf-8")
    # ---- exact versus approximate aggregation (cached silver with H3)
    from pyspark.sql import functions as F

    spark.conf.set("spark.sql.shuffle.partitions", "16")      # the tuned settings of variant D
    spark.conf.set("spark.sql.adaptive.enabled", "true")
    silver = (spark.read.parquet(str(paths[1.0])).where((F.col("avg_d_kbps") > 0) & (F.col("tests") > 0)))
    from pyspark.sql.functions import pandas_udf

    @pandas_udf("string")
    def to_h3(q: pd.Series) -> pd.Series:
        return pd.Series(h3_of_quadkeys(q.to_numpy()))

    silver = silver.withColumn("h3_r7", to_h3("quadkey")).cache()
    silver.count()
    g = ["year_quarter", "net_type"]
    exact_specs = {
        "Hücre sayısı (count distinct)": (F.countDistinct("h3_r7"),
                                         [("approx_count_distinct, rsd = 0,05", F.approx_count_distinct("h3_r7", 0.05)),
                                          ("approx_count_distinct, rsd = 0,01", F.approx_count_distinct("h3_r7", 0.01))]),
        "Medyan indirme hızı (percentile)": (F.percentile("avg_d_kbps", 0.5),
                                            [("percentile_approx, doğruluk = 100", F.percentile_approx("avg_d_kbps", 0.5, 100)),
                                             ("percentile_approx, doğruluk = 1.000", F.percentile_approx("avg_d_kbps", 0.5, 1000)),
                                             ("percentile_approx, doğruluk = 10.000", F.percentile_approx("avg_d_kbps", 0.5, 10000))]),
    }
    ea_rows = []
    for metric, (exact_expr, approx) in exact_specs.items():
        sc.setJobDescription(f"kesin: {metric}")
        secs, ex = common.timed(lambda e=exact_expr: silver.groupBy(*g).agg(e.alias("v")).toPandas(), repeat)
        ea_rows.append({"olcu": metric, "yontem": "Kesin", "medyan_sn": round(median(secs), 3),
                        "en_buyuk_goreli_hata": 0.0, "ortalama_goreli_hata": 0.0, "grup": len(ex)})
        for name, expr in approx:
            sc.setJobDescription(f"yaklaşık: {name}")
            secs, ap = common.timed(lambda e=expr: silver.groupBy(*g).agg(e.alias("v")).toPandas(), repeat)
            m = ex.merge(ap, on=g, suffixes=("_k", "_y"))
            rel = (m["v_y"].astype(float) - m["v_k"].astype(float)).abs() / m["v_k"].astype(float)
            ea_rows.append({"olcu": metric, "yontem": name, "medyan_sn": round(median(secs), 3),
                            "en_buyuk_goreli_hata": float(rel.max()), "ortalama_goreli_hata": float(rel.mean()),
                            "grup": len(m)})
    sc.setJobDescription(None)
    silver.unpersist()
    # ---- Spark UI: REST records and screenshots of the A and D plans
    ui_files: list[Path] = []
    ui_record: dict[str, Any] = {}
    tasks_per_run: dict[str, float] = {}
    if ui:
        app = sc.applicationId
        sql = _ui_get(ui, f"applications/{app}/sql?details=true&planDescription=false&offset=0&length=500")
        jobs = _ui_get(ui, f"applications/{app}/jobs")
        stages = _ui_get(ui, f"applications/{app}/stages")

        def last_exec(prefix: str) -> dict[str, Any] | None:
            hits = [e for e in sql if str(e.get("description", "")).startswith(prefix)]
            return max(hits, key=lambda e: e["id"]) if hits else None

        picked = {k: last_exec(f"{k}: ") for k in ("A", "D")}
        for k in VARIANTS:      # Spark tasks per measured run (each Python UDF task starts a worker process)
            js = [j for j in jobs if str(j.get("description", "")).startswith(f"{k}: ")]
            if js:
                tasks_per_run[k] = sum(int(j.get("numTasks", 0)) for j in js) / len(opt_runs[k])
        ui_record = {"application": "GRUDD-bench", "spark": spark.version,
                     "sql_executions": [{k: e.get(k) for k in ("id", "status", "description", "duration")} for e in sql],
                     "jobs": [{k: j.get(k) for k in ("jobId", "name", "description", "status", "numTasks",
                                                     "submissionTime", "completionTime")} for j in jobs],
                     "stages": [{k: s.get(k) for k in ("stageId", "name", "numTasks", "executorRunTime", "inputBytes",
                                                       "shuffleReadBytes", "shuffleWriteBytes")} for s in stages],
                     "plans": {k: {"id": e["id"], "duration_ms": e.get("duration"),
                                   "nodes": [{"name": n.get("nodeName"), "metrics": n.get("metrics")}
                                             for n in e.get("nodes", [])]} for k, e in picked.items() if e}}
        ui_json = lg.write_json(ui_record, common.SPARK_OUT / "spark_ui_kayitlari.json")
        ui_files.append(ui_json)
        SCREENSHOTS.mkdir(parents=True, exist_ok=True)
        for k, name in (("A", "27_spark_ui_plan_once.png"), ("D", "28_spark_ui_plan_sonra.png")):
            if picked.get(k) and _shoot(f"{ui}/SQL/execution/?id={picked[k]['id']}", SCREENSHOTS / name, (1500, 2200)):
                ui_files.append(SCREENSHOTS / name)
        if _shoot(f"{ui}/jobs/", SCREENSHOTS / "29_spark_ui_isler.png", (1600, 1400)):
            ui_files.append(SCREENSHOTS / "29_spark_ui_isler.png")
    spark.stop()
    # ---- tables
    raw = pd.DataFrame(runs)
    common.BENCH.mkdir(parents=True, exist_ok=True)
    raw_path = lg.write_csv(raw, common.BENCH / "olcum_kosulari.csv")
    lad = (raw[raw["deney"] == "olcek_merdiveni"].groupby(["motor", "oran", "satir"], as_index=False)
           .agg(medyan_sn=("sure_sn", "median"), en_az_sn=("sure_sn", "min"), en_cok_sn=("sure_sn", "max"),
                kosu=("sure_sn", "size")))
    lad["satir_per_sn"] = lad["satir"] / lad["medyan_sn"]
    lad = lad.sort_values(["oran", "motor"]).reset_index(drop=True)
    ladder_path = lg.write_csv(lad, common.TABLES / "scale_ladder.csv")
    short = {"A": "satır UDF, 200 bölüm", "B": "+ pandas_udf", "C": "+ 16 bölüm, AQE",
             "D": "+ ayrık karo, yayın", "X": "ayrık karo, 200 bölüm"}
    opt = pd.DataFrame([{"varyant": k, "ad": v["ad"], "kisa_ad": short[k], "udf": v["udf"], "ayrik": v["distinct"],
                         "karistirma_bolumu": v["partitions"], "aqe": v["aqe"], "olcum": len(opt_runs[k]),
                         "medyan_sn": round(median(opt_runs[k]), 3), "en_az_sn": round(min(opt_runs[k]), 3),
                         "en_cok_sn": round(max(opt_runs[k]), 3), "gorev_sayisi": tasks_per_run.get(k)}
                        for k, v in VARIANTS.items()])
    opt["hizlanma"] = opt.loc[opt["varyant"] == "A", "medyan_sn"].iloc[0] / opt["medyan_sn"]
    opt_path = lg.write_csv(opt, common.TABLES / "spark_optimization.csv")
    ea = pd.DataFrame(ea_rows)
    ea_kesin = ea[ea["yontem"] == "Kesin"].set_index("olcu")["medyan_sn"]
    ea["kesine_gore_sure"] = ea.apply(lambda r: r["medyan_sn"] / ea_kesin[r["olcu"]], axis=1)
    ea_path = lg.write_csv(ea, common.TABLES / "exact_vs_approx.csv")
    figs = _figures(lad, opt, repeat)
    ui_fig = spark_ui_figure()
    figs += [ui_fig] if ui_fig else []
    sp = lad[lad["motor"] == "spark"].set_index("oran")
    pdx = lad[lad["motor"] == "pandas"].set_index("oran")
    dk = lad[lad["motor"] == "duckdb"].set_index("oran")
    summary = {
        "rows_100": rows_of[1.0], "rows_10": rows_of[0.10], "rows_1": rows_of[0.01], "repeat": repeat,
        "spark_session_start_s": round(start_s, 1),
        "ladder": {eng: {f"{int(f * 100)}": float(d.loc[f, "medyan_sn"]) for f in FRACTIONS}
                   for eng, d in (("pandas", pdx), ("duckdb", dk), ("spark", sp))},
        "ladder_rows_per_s_100": {eng: float(d.loc[1.0, "satir_per_sn"]) for eng, d in
                                  (("pandas", pdx), ("duckdb", dk), ("spark", sp))},
        "growth_1_to_100": {eng: float(d.loc[1.0, "medyan_sn"] / d.loc[0.01, "medyan_sn"]) for eng, d in
                            (("pandas", pdx), ("duckdb", dk), ("spark", sp))},
        "fastest_100": str(lad[lad["oran"] == 1.0].sort_values("medyan_sn")["motor"].iloc[0]),
        "fastest_1": str(lad[lad["oran"] == 0.01].sort_values("medyan_sn")["motor"].iloc[0]),
        "spark_opt": {k: float(opt.loc[opt["varyant"] == k, "medyan_sn"].iloc[0]) for k in VARIANTS},
        "spark_speedup_A_to_D": float(opt.loc[opt["varyant"] == "D", "hizlanma"].iloc[0]),
        "spark_speedup_A_to_B": float(opt.loc[opt["varyant"] == "B", "hizlanma"].iloc[0]),
        "spark_tasks_per_run": tasks_per_run,
        "checks": checks,
        "exact_vs_approx": ea.to_dict("records"),
        "spark_ui": {"screenshots": [p.name for p in ui_files if p.suffix == ".png"],
                     "sql_executions": len(ui_record.get("sql_executions", [])),
                     "plan_A_ms": (ui_record.get("plans", {}).get("A") or {}).get("duration_ms"),
                     "plan_D_ms": (ui_record.get("plans", {}).get("D") or {}).get("duration_ms")},
    }
    common.update_summary("bench", summary)
    common.log_experiment("spark_bench", "python -m src.engineering --steps bench",
                          {"fractions": list(FRACTIONS), "repeat": repeat, "variants": VARIANTS},
                          [raw_path, ladder_path, opt_path, ea_path, *figs, *ui_files,
                           common.SPARK_OUT / "explain_once_A.txt", common.SPARK_OUT / "explain_sonra_D.txt"],
                          {k: summary[k] for k in ("ladder", "spark_opt", "spark_speedup_A_to_D", "fastest_100")})
    return summary
