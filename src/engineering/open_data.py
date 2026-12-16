"""Open derived dataset with schema.org + DCAT metadata (JSON-LD), SHA-256 checksums and a disclosure rule.

Published files (``outputs/open_data/``):

* ``h3_r7_hiz_paneli.csv``: H3 res-7 gold layer (cell, quarter, network type, tests, devices, speed, latency);
  cells measured by fewer than ``MIN_DEVICES`` devices are suppressed, so no published value can describe a
  single household's connection (the KVKK measure of the project);
* ``tr_il_dijital_ucurum.csv``: the 81-province TR-DDI table (measured indicators and index; no boundary
  geometry, because the GADM licence does not allow redistribution);
* ``metadata.jsonld`` and ``README.md``.

    python -m src.engineering --steps opendata
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.engineering import common
from src.utils import license_guard as lg
from src.utils.config import PROJECT_ROOT, load_yaml

OPEN = PROJECT_ROOT / "outputs" / "open_data"
MIN_DEVICES = 3
LICENSE_URL = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
REPO_URL = "https://github.com/silanpehlivan/Global-Rural-Urban-Digital-Divide"

H3_COLUMNS = {
    "h3": ("H3 hücre kimliği (çözünürlük 7, yaklaşık 5,2 km²)", None),
    "country_code": ("ISO 3166-1 alfa-2 ülke kodu", None),
    "year_quarter": ("Ookla yayın çeyreği (YYYYQn)", None),
    "net_type": ("Ağ türü: fixed (sabit) ya da mobile (mobil)", None),
    "tests": ("Hücredeki toplam test sayısı", "test"),
    "devices": ("Hücredeki toplam benzersiz cihaz sayısı", "cihaz"),
    "n_tiles": ("Hücreye düşen Ookla karosu sayısı", "karo"),
    "speed_mbps": ("Test ağırlıklı geometrik ortalama indirme hızı", "Mbit/s"),
    "latency_ms": ("Test ağırlıklı ortalama gecikme", "ms"),
}
PROVINCE_COLUMNS = {
    "il_kodu": ("Plaka kodu", None), "il_adi": ("İl adı", None), "nuts1": ("İBBS-1 bölgesi", None),
    "fixed_pop_w_mbps": ("Nüfus ağırlıklı sabit indirme hızı", "Mbit/s"),
    "fixed_kirsal_mbps": ("Kırsal hücrelerde sabit indirme hızı (medyan)", "Mbit/s"),
    "fixed_kentsel_mbps": ("Kentsel hücrelerde sabit indirme hızı (medyan)", "Mbit/s"),
    "fixed_kir_kent_orani": ("Sabit hızda kırsal/kentsel oranı", "oran"),
    "mobile_pop_w_mbps": ("Nüfus ağırlıklı mobil indirme hızı", "Mbit/s"),
    "mobile_kir_kent_orani": ("Mobil hızda kırsal/kentsel oranı", "oran"),
    "kor_nokta_nufus_payi": ("Hiç test olmayan hücrelerde yaşayan nüfus payı", "oran"),
    "yavas_nufus_payi": ("25 Mbit/s altı hücrelerde yaşayan nüfus payı", "oran"),
    "tr_ddi": ("Türkiye Dijital Uçurum Endeksi (0–100, yüksek = büyük uçurum)", "endeks"),
    "tr_ddi_rank": ("TR-DDI sırası (1 = en büyük uçurum)", "sıra"),
    "lisa": ("Yerel Moran (LISA) kümesi", None),
    "son_km_darbogazi": ("Altyapı iyi, ölçülen uçurum yüksek (son kilometre darboğazı)", None),
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _distribution(path: Path, title: str, columns: dict[str, tuple[str, str | None]], rows: int) -> dict[str, Any]:
    size = path.stat().st_size
    return {"@type": ["DataDownload", "dcat:Distribution"], "name": title, "contentUrl": path.name,
            "dcat:downloadURL": path.name, "encodingFormat": "text/csv", "dcat:mediaType": "text/csv",
            "contentSize": f"{size} B", "dcat:byteSize": size, "license": LICENSE_URL,
            "spdx:checksum": {"spdx:algorithm": "spdx:checksumAlgorithm_sha256", "spdx:checksumValue": sha256(path)},
            "description": f"{rows} satır",
            "variableMeasured": [{"@type": "PropertyValue", "name": c, "description": d,
                                  **({"unitText": u} if u else {})} for c, (d, u) in columns.items()]}


def _int_tr(n: int) -> str:
    return f"{int(n):,}".replace(",", ".")


def _quarter_interval(first: str, last: str) -> str:
    """'2024Q1', '2026Q3' -> '2024-01-01/2026-09-30' (ISO 8601 interval)."""
    y0, q0 = int(first[:4]), int(first[-1])
    y1, q1 = int(last[:4]), int(last[-1])
    end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[q1]
    return f"{y0}-{3 * q0 - 2:02d}-01/{y1}-{end}"


def run_open_data() -> dict[str, Any]:
    OPEN.mkdir(parents=True, exist_ok=True)
    cfg = load_yaml("pipeline_config.yaml")
    agg = pd.read_parquet(common.PROCESSED / "h3_r7_speed_flat.parquet")
    keep = agg["devices"] >= MIN_DEVICES
    h3 = agg.loc[keep, list(H3_COLUMNS)].copy()
    h3["speed_mbps"] = h3["speed_mbps"].round(3)
    h3["latency_ms"] = h3["latency_ms"].round(1)
    h3 = h3.sort_values(["year_quarter", "net_type", "country_code", "h3"]).reset_index(drop=True)
    p1 = lg.write_csv(h3, OPEN / "h3_r7_hiz_paneli.csv", index=False)
    prov = pd.read_csv(common.TABLES / "turkey_province_master_tr_ddi.csv")[list(PROVINCE_COLUMNS)]
    p2 = lg.write_csv(prov, OPEN / "tr_il_dijital_ucurum.csv", index=False)
    manifest = json.loads((common.RESULTS / "data_manifest.json").read_text(encoding="utf-8"))
    sources = {}
    for d in manifest["datasets"]:
        fam = d["dataset_id"].split("/")[0]
        if fam in ("ookla", "worldpop", "covariates", "turkey") and fam not in sources:
            sources[fam] = {"@type": "Dataset", "name": d["source"], "url": d["uri"], "license": d["license"]}
    quarters = sorted(h3["year_quarter"].unique())
    bbox = cfg["sample"]["bbox"]
    meta = {
        "@context": {"@vocab": "https://schema.org/", "dcat": "http://www.w3.org/ns/dcat#",
                     "dct": "http://purl.org/dc/terms/", "spdx": "http://spdx.org/rdf/terms#"},
        "@type": ["Dataset", "dcat:Dataset"],
        "name": "İnternet Hızında Kırsal-Kentsel Uçurum: H3 hız paneli ve il düzeyi TR-DDI",
        "description": ("Ookla Speedtest açık verisinden türetilmiş, H3 çözünürlük 7 hücrelerinde sabit ve mobil indirme "
                        "hızı ile 81 il için Türkiye Dijital Uçurum Endeksi. Karolar hücrelere test ağırlıklı geometrik "
                        f"ortalamayla toplulaştırılmıştır; {MIN_DEVICES} cihazdan az ölçülen hücreler yayımlanmaz."),
        "inLanguage": "tr", "version": "1.0.0", "dateCreated": common.utc_now()[:10],
        "dct:issued": common.utc_now()[:10], "license": LICENSE_URL, "dct:license": LICENSE_URL,
        "isAccessibleForFree": True, "url": REPO_URL,
        "creator": {"@type": "Person", "name": "Şilan Pehlivan"},
        "keywords": ["dijital uçurum", "kırsal", "kentsel", "internet hızı", "Ookla", "H3", "SKA 9.c", "SKA 10.2"],
        "temporalCoverage": _quarter_interval(quarters[0], quarters[-1]),
        "spatialCoverage": {"@type": "Place", "name": "Türkiye ve komşu ülkeler (çalışma kutusu)",
                            "geo": {"@type": "GeoShape", "box": f"{bbox[1]} {bbox[0]} {bbox[3]} {bbox[2]}"}},
        "measurementTechnique": "Ookla Speedtest karoları (yakınlaştırma 16) → H3 r7, test ağırlıklı log ortalama",
        "isBasedOn": list(sources.values()),
        "conditionsOfAccess": ("Ticari olmayan kullanım, aynı lisansla paylaşım (Ookla açık veri lisansı gereği). "
                               f"Gizlilik önlemi: {MIN_DEVICES} cihazdan az ölçülen hücreler çıkarılmıştır."),
        "distribution": [_distribution(p1, "H3 r7 hız paneli (CSV)", H3_COLUMNS, len(h3)),
                         _distribution(p2, "81 il TR-DDI tablosu (CSV)", PROVINCE_COLUMNS, len(prov))],
    }
    p3 = OPEN / "metadata.jsonld"
    p3.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    suppressed = int((~keep).sum())
    cls = pd.read_parquet(common.PROCESSED / "population_h3_r7.parquet", columns=["h3", "urban_rural"]).drop_duplicates("h3")
    by_class = agg.assign(bastirilan=~keep).merge(cls, on="h3", how="left").groupby("urban_rural")["bastirilan"].mean()
    tests_share = float(agg.loc[~keep, "tests"].sum() / agg["tests"].sum())
    lines = ["# Açık türetilmiş veri seti", "",
             "İnternet Hızında Kırsal-Kentsel Uçurum projesinin yayımlanan türetilmiş verisidir. Metaveri "
             "`metadata.jsonld` dosyasındadır (schema.org Dataset ve DCAT, dosya başına SHA-256).", "",
             "| Dosya | Satır | Bayt | SHA-256 |", "|---|---:|---:|---|"]
    for p, n in ((p1, len(h3)), (p2, len(prov))):
        lines.append(f"| `{p.name}` | {_int_tr(n)} | {_int_tr(p.stat().st_size)} | `{sha256(p)}` |")
    pct = lambda v: "%" + f"{100 * v:.1f}".replace(".", ",")          # TDK: %57,8
    lines += ["", f"**Gizlilik (KVKK):** Veri kişisel veri içermez; Ookla karoları zaten toplulaştırılmıştır. Yine de tek bir "
              f"hanenin bağlantısını yansıtabilecek değerleri yayımlamamak için {MIN_DEVICES} cihazdan az ölçülen "
              f"hücreler çıkarılmıştır: {_int_tr(suppressed)} hücre-çeyrek-ağ satırı (satır payı {pct(suppressed / len(agg))}, "
              f"test payı {pct(tests_share)}). Bastırma kırsal hücreleri daha çok etkiler (kırsal satırlarda pay "
              f"{pct(by_class.get('Kırsal', float('nan')))}, kentsel satırlarda {pct(by_class.get('Kentsel', float('nan')))}); "
              "analizler bastırılmamış veriyle yapılmıştır, eşik yalnız yayımlanan dosyaya uygulanır.",
              "", "**Lisans:** CC BY-NC-SA 4.0 (Ookla Open Data türetilmiş çalışma). İl sınır geometrisi GADM lisansı "
              "gereği dağıtılmaz; il kodları plaka kodudur.", ""]
    p4 = OPEN / "README.md"
    p4.write_text("\n".join(lines), encoding="utf-8")
    lg.stamp_file(p4)
    summary = {"min_devices": MIN_DEVICES, "h3_rows": int(len(h3)), "h3_rows_before": int(len(agg)),
               "suppressed_rows": suppressed, "suppressed_share": suppressed / len(agg),
               "suppressed_tests_share": tests_share,
               "suppressed_share_rural": float(by_class.get("Kırsal", float("nan"))),
               "suppressed_share_urban": float(by_class.get("Kentsel", float("nan"))),
               "province_rows": int(len(prov)), "files": [p.name for p in (p1, p2, p3, p4)],
               "h3_sha256": sha256(p1), "province_sha256": sha256(p2), "h3_bytes": p1.stat().st_size,
               "province_bytes": p2.stat().st_size, "quarters": quarters, "sources": len(sources)}
    common.update_summary("open_data", summary)
    common.log_experiment("open_data", "python -m src.engineering --steps opendata", {"min_devices": MIN_DEVICES},
                          [p1, p2, p3, p4], {k: v for k, v in summary.items() if k not in ("files", "quarters")})
    return summary
