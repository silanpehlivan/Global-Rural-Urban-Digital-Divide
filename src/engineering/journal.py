"""Project journal (``GUNLUK.md``) and readable experiment log (``docs/DENEY_GUNLUGU.md``).

Both are generated from records that exist independently of this script: the git history (commit dates and
messages) and ``results/experiment_log.jsonl`` (one JSON line per measured run). No entry is written for a week
without such a record.

    python -m src.engineering --steps journal
"""
from __future__ import annotations

import json
import subprocess
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from src.engineering import common
from src.utils import license_guard as lg
from src.utils.config import PROJECT_ROOT

GUNLUK = PROJECT_ROOT / "GUNLUK.md"
DENEY = PROJECT_ROOT / "docs" / "DENEY_GUNLUGU.md"

# What each week's commits did, in Turkish (written from the commit messages listed under each week).
WEEK_NOTES: dict[str, list[str]] = {
    "2026-W49": [
        "Proje iskeleti, yapılandırma dosyaları, CC BY-NC-SA 4.0 lisansı ve lisans koruyucusu kuruldu.",
        "ETL: Ookla S3 alıcısı, M-Lab NDT çıkarıcısı, WorldPop/DEGURBA nüfus ağırlıklandırması ve bölümlü Parquet "
        "yazıcısı yazıldı.",
        "Analiz: Ookla–NDT mekânsal-zamansal birleştirme, yöntem farkı, Empirical Bayes belirsizliği, Gini/Theil; "
        "seçim yanlılığı motoru (IPW, Heckman, hayal kırıklığı testi).",
        "Modeller: kovaryat raster yığını, MLlib GBT/RF hız regresyonu, kör noktalar için çok kanallı CNN (uzamsal "
        "blok çapraz doğrulama).",
        "Türkiye köprüsü: BTK il bülteni ayrıştırıcısı, TR-DDI endeksi, BTK tutarlılığı ve Moran's I.",
        "Gerçek Ookla 2024Q1/2026Q3 + M-Lab + BTK verisiyle uçtan uca örnek koşu; H3 katmanlı SVG'lerin boyutu "
        "75 MB'tan 3,7 MB'a indirildi; README, rapor, sunum planı ve defterler eklendi.",
    ],
    "2026-W50": [
        "Anonim s3://ookla-open-data istemcisi, maliyet denetimli M-Lab koşucusu ve veri manifestosu eklendi.",
        "AIPW, duyarlılık analizi, SHAP, Grad-CAM ve yakınsama paneli eklendi; blok tutarlı hedef gecikmesi ve sınır "
        "hücresi birleştirme hataları düzeltildi.",
        "S3 okumaları dayanıklı hâle getirildi (DuckDB HTTP yeniden denemeleri, zaman aşımı, dış yeniden deneme); "
        "adım bazlı metrik kontrol noktaları eklendi.",
        "Canlı tam koşu sonuçları, Streamlit inceleme panosu, DATASHEET ve MODEL_CARD üretildi; README ve proje "
        "rehberi yeniden düzenlendi.",
        "13.12: YZ kullanım beyanı eklendi; rapor ve K4 planı H14/H15 gereksinimleriyle hizalandı.",
    ],
    "2026-W51": [
        "Şekil, harita ve panoda Türkçe sayı biçimi; rapor tabloları ve sayfa numaraları düzeltildi; sunuma "
        "teşekkür sayfası eklendi; denetim bulguları giderildi.",
        "15.12: Teslim paketi duyurusu ve rapor şablonu üzerine mühendislik kanıt katmanı (`src/engineering/`) "
        "eklendi: 20 kurallı kalite kapısı ve karantina, hata enjeksiyonu, DuckDB MERGE ile idempotent yükleme, "
        "makine künyesi, %1/%10/%100 ölçek merdiveni, Spark önce/sonra ölçümü (explain, Spark UI), kesin/yaklaşık "
        "kıyası, CNN–MLlib aynı bölme kıyası (%95 güven aralığı), pandas_udf ile dağıtık CNN çıkarımı, alan kayması "
        "ve DCAT/schema.org metaverili açık veri. Bu işler deney günlüğünde zaman damgasıyla kayıtlıdır.",
        "Rapor hocanın Word şablonuna taşındı; sunum ve teslim paketi yeniden üretildi.",
        "15–16.12: `deltalake` (delta-rs) kuruldu; bronz, gümüş ve karantina katmanları Delta Lake tablosu oldu "
        "(MERGE ile idempotent yükleme, sürüm günlüğü, zaman yolculuğu, şema zorlaması; içerik özeti DuckDB gümüş "
        "tablosununkiyle aynı). K1 aşamasına ait belge depoda bulunmadığından öneri (Heilmeier soruları, sayısal "
        "ölçütler) ile plan, risk ve KVKK ön değerlendirmesi belgeleri 16.12'de yazıldı.",
    ],
}


# A step writes its experiment record only when it finishes, so stopped runs never reach
# results/experiment_log.jsonl; they are listed here by hand, with the time from the run's own log (UTC).
INCIDENTS: list[tuple[str, str]] = [
    ("2026-12-15 09:03:28",
     "`python -m src.engineering` koşusunda bench adımı karşı örnek X'te durdu: X'in yayın (broadcast) tablosu "
     "200 görevli UDF'nin arkasında kurulduğu için Spark'ın varsayılan 300 sn'lik `spark.sql.broadcastTimeout` "
     "sınırı aşıldı. Ölçüm oturumunda sınır 1800 sn yapıldı (`src/engineering/bench.py`, `start_spark`)."),
    ("2026-12-15 20:37:44",
     "Sınır yükseltildikten sonra 10:58'de başlatılan `python -m src.engineering --steps bench models opendata "
     "architecture journal` koşusu bench adımında durdu: bilgisayar 11:21'de modern bekleme kipine, 11:51'de uyku "
     "kipine geçti; Spark yürütücüsü sürücüye kalp atışı gönderemediği için 11:51:42'de kapandı ve bilgisayar "
     "20:37'de uyandığında iş, SparkContext kapandığı için iptal edildi (uyku ve uyanma saatleri Windows sistem "
     "günlüğünden). Hiçbir çıktı dosyası değişmedi. Bench ve models sonuçları, aynı ölçüm koduyla 07:52:07'de ve "
     "08:10:22'de biten koşulardandır; bu koşulardan sonra koda yalnız zaman aşımı sınırı eklenmiştir."),
]


def _git_log() -> list[dict[str, str]]:
    out = subprocess.run(["git", "log", "--reverse", "--format=%h%x1f%ad%x1f%s", "--date=iso-strict"],
                         cwd=PROJECT_ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    rows = []
    for line in out.splitlines():
        h, d, s = line.split("\x1f")
        rows.append({"hash": h, "when": datetime.fromisoformat(d), "subject": s})
    return rows


def _week_key(d: date) -> str:
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def _week_range(key: str) -> str:
    y, w = int(key[:4]), int(key[-2:])
    mon = date.fromisocalendar(y, w, 1)
    return f"{mon:%d.%m.%Y}–{mon + timedelta(days=6):%d.%m.%Y}"


def _experiments() -> list[dict[str, Any]]:
    if not common.EXPERIMENT_LOG.exists():
        return []
    return [json.loads(x) for x in common.EXPERIMENT_LOG.read_text(encoding="utf-8").splitlines() if x.strip()]


def _num(v: Any) -> str:
    if isinstance(v, bool):
        return "evet" if v else "hayır"
    if isinstance(v, int):
        return f"{v:,}".replace(",", ".")
    if isinstance(v, float):
        s = f"{v:,.4f}".rstrip("0").rstrip(".") if abs(v) < 1e6 else f"{v:,.0f}"
        return s.replace(",", "\u0000").replace(".", ",").replace("\u0000", ".")
    return str(v)


def write_gunluk() -> Path:
    commits = _git_log()
    by_week: dict[str, list[dict[str, str]]] = defaultdict(list)
    for c in commits:
        by_week[_week_key(c["when"].date())].append(c)
    exps = _experiments()
    for e in exps:
        by_week.setdefault(_week_key(datetime.fromisoformat(e["utc"].replace("Z", "+00:00")).date()), [])
    weeks = sorted(by_week)
    first = commits[0]["when"].date() if commits else None
    lines = ["# Proje günlüğü (GUNLUK)", "",
             "Bu günlük, `python -m src.engineering --steps journal` ile git geçmişinden ve "
             "`results/experiment_log.jsonl` deney kayıtlarından üretilir. Her tarih bir commit ya da ölçüm kaydına "
             "dayanır; kaydı olmayan haftaya giriş yazılmamıştır.", "",
             f"**Kapsam:** Proje deposu {first:%d.%m.%Y} tarihinde açıldı. Kayıtlı çalışma {len(weeks)} takvim haftasına "
             f"(ISO {', '.join(w[-2:] for w in weeks)}) yayılır. Teslim duyurusundaki “en az 5 farklı hafta” koşulu bu "
             "nedenle karşılanmamaktadır; geriye dönük giriş üretilmemiştir.", ""]
    for wk in weeks:
        lines += [f"## {int(wk[-2:])}. hafta ({_week_range(wk)})", ""]
        for note in WEEK_NOTES.get(wk, []):
            lines.append(f"- {note}")
        if by_week[wk]:
            lines += ["", "| Tarih | Commit | Mesaj |", "|---|---|---|"]
            for c in by_week[wk]:
                lines.append(f"| {c['when']:%d.%m.%Y %H:%M} | `{c['hash']}` | {c['subject'].replace('|', '/')} |")
        wk_exps = [e for e in exps if _week_key(datetime.fromisoformat(e["utc"].replace("Z", "+00:00")).date()) == wk]
        if wk_exps:
            lines += ["", "| Zaman (UTC) | Deney kaydı | Git sürümü |", "|---|---|---|"]
            for e in wk_exps:
                t = datetime.fromisoformat(e["utc"].replace("Z", "+00:00"))
                lines.append(f"| {t:%d.%m.%Y %H:%M} | {e['experiment']} | `{e['git_revision']}` |")
        lines.append("")
    GUNLUK.write_text("\n".join(lines), encoding="utf-8")
    lg.stamp_file(GUNLUK)
    return GUNLUK


def write_deney() -> Path:
    manifest = json.loads((common.RESULTS / "data_manifest.json").read_text(encoding="utf-8"))
    metrics = json.loads((common.RESULTS / "metrics_summary.json").read_text(encoding="utf-8"))
    run = metrics["run"]
    lines = ["# Deney günlüğü", "",
             "Her ölçüm koşusu `results/experiment_log.jsonl` dosyasına bir JSON satırı olarak eklenir (UTC zamanı, "
             "komut, git sürümü, parametreler, çıktı dosyaları, sonuç). Bu sayfa o dosyadan üretilir. Makine künyesi "
             "`results/machine_spec.json`, ham süre ölçümleri `results/bench/` altındadır.", "",
             "## Ana boru hattı koşusu", "",
             f"- Zaman (UTC): {manifest['generated_at_utc']}",
             f"- Komut: `python -m src.pipeline --mode {run['mode']}`; git sürümü `{run['git_commit']}`",
             f"- Çeyrekler: {', '.join(run['quarters_cross_section'])} (kesit), {run['panel_quarters'][0]}–"
             f"{run['panel_quarters'][-1]} (panel)",
             f"- Adım süreleri (sn): " + ", ".join(f"{k} {_num(float(v))}" for k, v in run["timings_s"].items()),
             f"- Toplam: {_num(float(sum(run['timings_s'].values())))} sn; sonuçlar `results/metrics_summary.json`", "",
             "## Mühendislik kanıt koşuları", "",
             "| # | Zaman (UTC) | Deney | Komut | Git | Temel sonuç | Çıktılar |", "|---:|---|---|---|---|---|---|"]
    for i, e in enumerate(_experiments(), 1):
        res = e.get("result", {})
        flat = []
        for k, v in res.items():
            if isinstance(v, dict):
                continue
            flat.append(f"{k} = {_num(v)}")
            if len(flat) == 5:
                break
        outs = ", ".join(f"`{o}`" for o in e.get("outputs", [])[:4]) + (" …" if len(e.get("outputs", [])) > 4 else "")
        lines.append(f"| {i} | {e['utc'].replace('T', ' ').rstrip('Z')} | {e['experiment']} | `{e['command']}` | "
                     f"`{e['git_revision']}` | {'; '.join(flat)} | {outs} |")
    lines += ["", "## Duran koşular", "",
              "Bir adım deney kaydını yalnız başarıyla bittiğinde yazar; duran koşular bu yüzden burada tutulur.", ""]
    lines += [f"- {t} (UTC): {text}" for t, text in INCIDENTS]
    lines.append("")
    DENEY.write_text("\n".join(lines), encoding="utf-8")
    lg.stamp_file(DENEY)
    return DENEY


def run_journal() -> dict[str, Any]:
    g, d = write_gunluk(), write_deney()
    weeks = sorted({_week_key(c["when"].date()) for c in _git_log()} |
                   {_week_key(datetime.fromisoformat(e["utc"].replace("Z", "+00:00")).date()) for e in _experiments()})
    summary = {"weeks": weeks, "n_weeks": len(weeks), "n_commits": len(_git_log()), "n_experiments": len(_experiments()),
               "files": [str(g.relative_to(PROJECT_ROOT)), str(d.relative_to(PROJECT_ROOT))]}
    common.update_summary("journal", summary)
    return summary
