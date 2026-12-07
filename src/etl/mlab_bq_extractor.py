"""M-Lab NDT extraction.

* full mode   - test-level rows from BigQuery (``measurement-lab.ndt.unified_downloads``,
  needs a Google account / GCP project). Each test carries client geolocation, so it is
  indexed to H3 and joined to Ookla on ``(h3_index, year_quarter)``.
* sample mode - the public, key-less **M-Lab Statistics API** (daily histograms per country and
  ISO 3166-2 region, produced by M-Lab from the same NDT tables). Aggregated to quarters it gives
  real NDT distributions per country and per Turkish province (``TR-01`` ... ``TR-81``).
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np
import pandas as pd

from src.utils.config import parse_quarter
from src.utils.downloader import cached_download
from src.utils.geo_utils import latlng_to_h3
from src.utils.logger import get_logger

log = get_logger("etl.mlab")

# M-Lab statistics pipeline uses continent codes as path segment
CONTINENT: dict[str, str] = {"TR": "AS", "GR": "EU", "BG": "EU", "GE": "AS", "AM": "AS", "AZ": "AS",
                             "CY": "AS", "SY": "AS", "IQ": "AS", "IR": "AS", "DE": "EU", "US": "NA",
                             "IN": "AS", "BR": "SA", "NG": "AF", "KE": "AF", "FR": "EU", "GB": "EU"}

HIST_EDGES = np.array([0.0, 10 ** 0.25, 10 ** 0.75, 10 ** 1.25, 10 ** 1.75, 10 ** 2.25,
                       10 ** 2.75, 10 ** 3.25, 10 ** 3.75])  # Mbps, as published by the stats API


# --------------------------------------------------------------------------- BigQuery (full)
def build_bigquery_sql(start_date: str, end_date: str, countries: Sequence[str] | None = None,
                       table: str = "measurement-lab.ndt.unified_downloads") -> str:
    """Standard SQL for test-level NDT downloads with client geolocation."""
    where_cc = ""
    if countries:
        cc = ", ".join(f"'{c}'" for c in countries)
        where_cc = f"\n  AND client.Geo.CountryCode IN ({cc})"
    return f"""
SELECT
  date,
  CONCAT(CAST(EXTRACT(YEAR FROM date) AS STRING), 'Q', CAST(EXTRACT(QUARTER FROM date) AS STRING)) AS year_quarter,
  client.Geo.CountryCode            AS country_code,
  client.Geo.Subdivision1ISOCode    AS region_code,
  client.Geo.Latitude               AS lat,
  client.Geo.Longitude              AS lon,
  client.Network.ASNumber           AS asn,
  a.MeanThroughputMbps              AS download_mbps,
  a.MinRTT                          AS min_rtt_ms
FROM `{table}`
WHERE date BETWEEN '{start_date}' AND '{end_date}'
  AND a.MeanThroughputMbps > 0
  AND client.Geo.Latitude IS NOT NULL{where_cc}
""".strip()


def quarter_dates(yq: str) -> tuple[str, str]:
    y, q = parse_quarter(yq)
    start_m = 3 * (q - 1) + 1
    end_day = {3: 31, 6: 30, 9: 30, 12: 31}[start_m + 2]
    return f"{y}-{start_m:02d}-01", f"{y}-{start_m + 2:02d}-{end_day}"


class BigQueryBudgetExceeded(RuntimeError):
    pass


@dataclass
class BigQueryRunner:
    """Cost-controlled BigQuery execution: every query is dry-run first and refused above the budget.

    ``maximum_bytes_billed`` is also set on the real job, so BigQuery itself aborts a query that would
    exceed the budget (defence in depth). 1 TB/month is free under the BigQuery sandbox.
    """
    project: str | None = None
    max_bytes: float = 50e9
    usd_per_tb: float = 6.25

    def available(self) -> tuple[bool, str]:
        try:
            import google.auth
            from google.cloud import bigquery  # noqa: F401
        except ImportError as err:
            return False, f"google-cloud-bigquery not installed ({err.name})"
        try:
            creds, proj = google.auth.default()
        except Exception as err:  # noqa: BLE001 - DefaultCredentialsError and transport errors
            return False, f"no GCP credentials: {type(err).__name__}"
        if not (self.project or proj):
            return False, "no GCP project configured"
        return True, f"GCP project {self.project or proj}"

    def _client(self):
        from google.cloud import bigquery

        return bigquery.Client(project=self.project)

    def dry_run(self, sql: str) -> dict[str, float]:
        from google.cloud import bigquery

        job = self._client().query(sql, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False))
        b = float(job.total_bytes_processed or 0)
        return {"bytes": b, "gb": b / 1e9, "usd_estimate": b / 1e12 * self.usd_per_tb}

    def run(self, sql: str) -> tuple[pd.DataFrame, dict[str, Any]]:
        from google.cloud import bigquery

        est = self.dry_run(sql)
        if est["bytes"] > self.max_bytes:
            raise BigQueryBudgetExceeded(f"dry-run {est['gb']:.1f} GB > budget {self.max_bytes / 1e9:.1f} GB")
        cfg = bigquery.QueryJobConfig(maximum_bytes_billed=int(self.max_bytes))
        job = self._client().query(sql, job_config=cfg)
        df = job.to_dataframe()
        return df, {**est, "job_id": job.job_id, "bytes_billed": float(job.total_bytes_billed or 0)}


def extract_bigquery(quarters: Iterable[str], countries: Sequence[str] | None = None,
                     project: str | None = None, h3_res: Sequence[int] = (7, 8),
                     runner: BigQueryRunner | None = None) -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    """Test-level NDT downloads via the cost-controlled runner. Returns (tests with H3, per-query cost log)."""
    runner = runner or BigQueryRunner(project=project)
    frames, costs = [], []
    for yq in quarters:
        s, e = quarter_dates(yq)
        df, cost = runner.run(build_bigquery_sql(s, e, countries))
        frames.append(df)
        costs.append({"quarter": yq, **cost})
        log.info("M-Lab BigQuery %s: %d tests (%.2f GB scanned)", yq, len(df), cost["gb"])
    return index_tests_h3(pd.concat(frames, ignore_index=True), h3_res), costs


def fetch_ndt_live(countries: Sequence[str], provinces: Sequence[str], quarters: Sequence[str],
                   client: "MLabStatsClient", manifest=None, runner: BigQueryRunner | None = None
                   ) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Live M-Lab NDT: BigQuery (test level, dry-run budgeted) when GCP credentials exist, otherwise a
    transparent fall-back to the public Statistics API. The decision and its reason go to the manifest."""
    from src.etl.provenance import LICENSES, ManifestEntry, files_sha256, utc_now

    runner = runner or BigQueryRunner()
    ok, reason = runner.available()
    if ok:
        tests, costs = extract_bigquery(quarters, list(countries), runner=runner)
        from src.spatial.spatio_temporal_join import aggregate_mlab_tests

        tests["region_code"] = tests["region_code"].fillna("ALL")
        agg = pd.concat([aggregate_mlab_tests(tests, ["country_code", "year_quarter"]).assign(region_code="ALL"),
                         aggregate_mlab_tests(tests[tests["country_code"] == "TR"], ["region_code", "year_quarter"])
                         .assign(country_code="TR")], ignore_index=True)
        mode = {"mode": "bigquery", "reason": reason, "costs": costs}
        if manifest is not None:
            manifest.add(ManifestEntry(
                dataset_id="mlab/ndt/bigquery", source="M-Lab NDT (unified_downloads)",
                uri="bigquery://measurement-lab.ndt.unified_downloads", access="BigQuery, dry-run budgeted",
                fetched_at_utc=utc_now(), fingerprint=";".join(c["job_id"] for c in costs), fingerprint_type="bq_job_ids",
                license=LICENSES["mlab"], rows_raw=len(tests), rows_clean=len(tests), extra={"costs": costs}))
        return agg, mode
    log.warning("BigQuery unavailable (%s) -> falling back to the public M-Lab Statistics API", reason)
    agg = fetch_sample_mlab(countries, provinces, quarters, client)
    mode = {"mode": "statistics_api_fallback", "reason": reason,
            "note": "Key-less M-Lab Statistics API (daily histograms per country / ISO 3166-2 region, built by "
                    "M-Lab from the same NDT tables). Join level: (region, quarter) instead of (h3, quarter)."}
    if manifest is not None:
        files = sorted(Path(client.cache_dir).glob("*.json"))
        fp, n = files_sha256(files) if files else ("", 0)
        from src.etl.provenance import utc_from_timestamp
        fetched = utc_from_timestamp(max(f.stat().st_mtime for f in files)) if files else utc_now()
        manifest.add(ManifestEntry(
            dataset_id="mlab/ndt/statistics_api", source="M-Lab NDT statistics (histogram_daily_stats)",
            uri=f"{client.base}/{{continent}}/{{country}}[/{{ISO3166-2}}]/{{year}}/histogram_daily_stats.json",
            access="HTTPS, no key (fallback: " + reason + ")", fetched_at_utc=fetched, fingerprint=fp,
            fingerprint_type="sha256_combined", license=LICENSES["mlab"],
            rows_raw=int(agg["n_tests"].sum()) if len(agg) else 0,
            rows_clean=int(agg["n_tests"].sum()) if len(agg) else 0,
            notes=f"{n} JSON files; rows = NDT download tests in the quarter(s)",
            extra={"quarters": list(quarters), "units": len(agg)}))
    return agg, mode


def index_tests_h3(tests: pd.DataFrame, h3_res: Sequence[int] = (7, 8)) -> pd.DataFrame:
    out = tests.copy()
    for r in h3_res:
        out[f"h3_r{r}"] = latlng_to_h3(out["lat"], out["lon"], r)
    return out


# --------------------------------------------------------------------------- Statistics API (sample)
@dataclass
class MLabStatsClient:
    base: str = "https://statistics.measurementlab.net/v0"
    cache_dir: Path = Path("data/raw/mlab")

    def url(self, country: str, year: int, region: str | None = None) -> str:
        cont = CONTINENT.get(country)
        if cont is None:
            raise KeyError(f"Unknown continent for {country}; extend CONTINENT")
        mid = f"{country}/{region}" if region else country
        return f"{self.base}/{cont}/{mid}/{year}/histogram_daily_stats.json"

    def fetch(self, country: str, year: int, region: str | None = None) -> pd.DataFrame:
        name = f"{country}_{region or 'ALL'}_{year}.json"
        path = cached_download(self.url(country, year, region), self.cache_dir / name, min_bytes=2)
        if path is None:
            return pd.DataFrame()
        recs = json.loads(Path(path).read_text(encoding="utf-8"))
        df = pd.DataFrame(recs)
        if df.empty:
            return df
        df["region_code"] = region or "ALL"
        df["country_code"] = country
        return df


def histogram_quantile(counts: np.ndarray, edges: np.ndarray, q: float) -> float:
    """Quantile of a histogram with log-uniform mass inside each bucket (first bucket linear)."""
    counts = np.asarray(counts, dtype=float)
    if counts.sum() <= 0:
        return float("nan")
    cdf = np.cumsum(counts) / counts.sum()
    k = int(np.searchsorted(cdf, q))
    k = min(k, len(counts) - 1)
    prev = cdf[k - 1] if k > 0 else 0.0
    frac = (q - prev) / max(cdf[k] - prev, 1e-12)
    lo, hi = edges[k], edges[k + 1]
    if lo <= 0:
        return float(lo + frac * (hi - lo))
    return float(np.exp(np.log(lo) + frac * (np.log(hi) - np.log(lo))))


def aggregate_quarter(daily: pd.DataFrame, yq: str) -> pd.DataFrame:
    """Daily histogram rows -> one row per (country, region) for the quarter.

    Columns: n_tests, median_mbps (histogram), geo_mean_mbps (test-weighted daily log-avg),
    p25/p75, min_rtt_median_ms, hist_0..hist_7 (bucket counts).
    """
    if daily.empty:
        return pd.DataFrame()
    y, q = parse_quarter(yq)
    d = daily.copy()
    d["date"] = pd.to_datetime(d["date"])
    d = d[(d["date"].dt.year == y) & (d["date"].dt.quarter == q)]
    if d.empty:
        return pd.DataFrame()
    d["bucket"] = np.searchsorted(HIST_EDGES, d["bucket_min"].to_numpy(dtype=float) + 1e-9) - 1
    rows = []
    for (cc, rc), g in d.groupby(["country_code", "region_code"]):
        hist = g.groupby("bucket")["dl_samples_bucket"].sum().reindex(range(len(HIST_EDGES) - 1),
                                                                       fill_value=0).to_numpy()
        days = g.drop_duplicates("date")
        w = days["dl_samples_day"].to_numpy(dtype=float)
        logavg = np.log(np.clip(days["dl_LOG_AVG_rnd1"].to_numpy(dtype=float), 1e-3, None))
        rtt = days["download_minRTT_MED"].to_numpy(dtype=float)
        rows.append({
            "country_code": cc, "region_code": rc, "year_quarter": yq,
            "n_days": len(days), "n_tests": int(hist.sum()),
            "median_mbps": histogram_quantile(hist, HIST_EDGES, 0.5),
            "p25_mbps": histogram_quantile(hist, HIST_EDGES, 0.25),
            "p75_mbps": histogram_quantile(hist, HIST_EDGES, 0.75),
            "geo_mean_mbps": float(np.exp(np.average(logavg, weights=w))) if w.sum() > 0 else np.nan,
            "daily_median_mbps": float(np.median(days["download_MED"])),
            "min_rtt_median_ms": float(np.nanmedian(rtt)) if len(rtt) else np.nan,
            **{f"hist_{i}": int(c) for i, c in enumerate(hist)},
        })
    return pd.DataFrame(rows)


def sample_from_histogram(hist: Sequence[float], n: int, rng: np.random.Generator,
                          edges: np.ndarray = HIST_EDGES) -> np.ndarray:
    """Draw ``n`` speeds from a bucket histogram (log-uniform within buckets)."""
    p = np.asarray(hist, dtype=float)
    p = p / p.sum()
    b = rng.choice(len(p), size=n, p=p)
    lo = np.maximum(edges[b], 0.05)
    hi = edges[b + 1]
    return np.exp(rng.uniform(np.log(lo), np.log(hi)))


def fetch_sample_mlab(countries: Sequence[str], provinces: Sequence[str], quarters: Sequence[str],
                      client: MLabStatsClient) -> pd.DataFrame:
    """Country-level stats for ``countries`` + region-level for Turkish ``provinces`` (ISO 3166-2)."""
    years = sorted({parse_quarter(q)[0] for q in quarters})
    frames = []
    for y in years:
        for cc in countries:
            daily = client.fetch(cc, y)
            for yq in quarters:
                if parse_quarter(yq)[0] == y:
                    frames.append(aggregate_quarter(daily, yq))
        for rc in provinces:
            daily = client.fetch("TR", y, rc)
            for yq in quarters:
                if parse_quarter(yq)[0] == y:
                    frames.append(aggregate_quarter(daily, yq))
    frames = [f for f in frames if not f.empty]
    out = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    log.info("M-Lab statistics: %d (country/region x quarter) rows", len(out))
    return out


def describe_source() -> dict[str, Any]:
    return {"source": "M-Lab NDT (ndt7) - statistics.measurementlab.net histogram_daily_stats",
            "license": "M-Lab data: CC0 / attribution requested; BigQuery terms for test-level access",
            "edges_mbps": HIST_EDGES.tolist()}
