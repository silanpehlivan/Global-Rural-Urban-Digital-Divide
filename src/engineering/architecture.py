"""System architecture figure (report Şekil 1): sources -> bronze -> quality gate -> silver -> gold -> models -> panel.

    python -m src.engineering --steps architecture
"""
from __future__ import annotations

from pathlib import Path

from src.utils.config import PROJECT_ROOT

OUT = PROJECT_ROOT / "outputs" / "figures" / "00_sistem_mimarisi.png"

def columns() -> list[tuple[str, list[tuple[str, str]]]]:
    """Box texts; the counts come from the data manifest and the quality step (never typed by hand)."""
    from src.engineering import common
    from src.utils.report_fill import manifest_view

    n_objects = manifest_view(PROJECT_ROOT / "results")["totals"]["ookla_objects"]
    q = common.load_summary()["quality"]
    cols = [list(c) for c in COLUMNS]
    cols[0][1] = [("Ookla açık verisi", f"s3://ookla-open-data\n(dünya, {n_objects} nesne)")] + COLUMNS[0][1][1:]
    cols[2][1] = [(f"{q['n_rules']} kural\n({q['n_error_rules']} hata, {q['n_warning_rules']} uyarı)",
                   COLUMNS[2][1][0][1])] + COLUMNS[2][1][1:]
    return [tuple(c) for c in cols]


COLUMNS = [
    ("Kaynaklar", [
        ("Ookla açık verisi", "s3://ookla-open-data\n(dünya)"),
        ("M-Lab NDT", "Statistics API\n(ülke ve il)"),
        ("WorldPop, GHSL,\narazi", "nüfus ve kovaryatlar"),
        ("BTK il bülteni,\nGADM", "Türkiye kaynağı"),
    ]),
    ("Bronz", [
        ("Ham Parquet\nönbelleği", "ETag + kutu doğrulamalı\nyeniden deneme"),
        ("Delta Lake tablosu", "kaynak SHA-256 ile\nekleme, sürümlü"),
        ("Veri manifestosu", "URI, zaman, ETag ya da\nSHA-256, satır, lisans"),
    ]),
    ("Kalite kapısı", [
        ("Kurallar", "şema, anahtar, aralık,\nkutu, tutarlılık"),
        ("Karantina", "ihlal edilen kural\nsatırla saklanır"),
    ]),
    ("Gümüş", [
        ("Delta Lake MERGE", "anahtar: ağ türü,\nçeyrek, quadkey"),
        ("Sürüm günlüğü", "zaman yolculuğu,\nşema zorlaması"),
        ("DuckDB ve Parquet", "aynı içerik özeti,\nbölümlü yazım"),
    ]),
    ("Altın", [
        ("H3 r7/r8 hücreleri", "Spark local[*]:\npandas_udf + AQE"),
        ("İl tablosu, TR-DDI", "81 il, BTK ile\ntutarlılık"),
    ]),
    ("Analiz ve modeller", [
        ("Kır/kent uçurumu", "bootstrap %95 GA,\nGini/Theil, panel"),
        ("Çürütme motoru", "IPW, AIPW, Heckman,\nduyarlılık"),
        ("MLlib GBT/RF, CNN", "aynı bölme, pandas_udf\nçıkarım, alan kayması"),
    ]),
    ("Sunum", [
        ("Streamlit panosu", "çevrim dışı çalışır"),
        ("Rapor ve sunum", "her sayı ölçüm\ndosyasından"),
        ("Açık veri", "schema.org + DCAT,\nmodel kartı"),
    ]),
]


def draw(out: Path = OUT) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    from src.visualization import style

    style.apply_style()
    fills = ["#eef1f4", "#fde7dc", "#fff4d6", "#e3eefc", "#dff3ea", "#ece9fb", "#f0efec"]
    edges = [style.MUTED, style.ORANGE, style.YELLOW, style.BLUE, style.AQUA, style.VIOLET, style.INK]
    fig, ax = plt.subplots(figsize=(11.0, 4.9))
    ax.set_xlim(0, 7)
    ax.set_ylim(0, 1)
    ax.axis("off")
    col_w, gap = 0.86, 0.14
    cols = columns()
    for c, (title, boxes) in enumerate(cols):
        x0 = c + 0.07
        ax.text(x0 + col_w / 2, 0.965, title, ha="center", va="center", fontsize=10.5, fontweight="bold",
                color=style.INK)
        n = len(boxes)
        h = min(0.25, (0.86 - (n - 1) * 0.035) / n)
        top = 0.915
        for i, (head, body) in enumerate(boxes):
            y = top - (i + 1) * h - i * 0.035
            ax.add_patch(FancyBboxPatch((x0, y), col_w, h, boxstyle="round,pad=0.004,rounding_size=0.03",
                                        facecolor=fills[c], edgecolor=edges[c], linewidth=1.1))
            ax.text(x0 + col_w / 2, y + h * 0.71, head, ha="center", va="center", fontsize=7.3,
                    fontweight="bold", color=style.INK, linespacing=1.05)
            ax.text(x0 + col_w / 2, y + h * 0.30, body, ha="center", va="center", fontsize=6.5,
                    color="#3b3b3b", linespacing=1.15)
        if c < len(cols) - 1:
            ax.add_patch(FancyArrowPatch((x0 + col_w + 0.005, 0.5), (x0 + col_w + gap + 0.002, 0.5),
                                         arrowstyle="-|>", mutation_scale=13, color=style.INK, linewidth=1.3))
    ax.text(3.5, 0.015, "Tek komut: make all  ·  python -m src.engineering  ·  kanıt: results/, outputs/tables/",
            ha="center", va="bottom", fontsize=7.4, color=style.MUTED)
    paths = style.save_figure(fig, out)
    plt.close(fig)
    return [p for p in paths if str(p).endswith(".png")]
