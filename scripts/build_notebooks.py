"""Generate (and optionally execute) the three analysis notebooks from pipeline outputs.

    python scripts/build_notebooks.py --execute
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
NB_DIR = ROOT / "notebooks"

SETUP = """import os, sys, json
from pathlib import Path
ROOT = Path.cwd() if (Path.cwd() / 'src').exists() else Path.cwd().parent
os.chdir(ROOT); sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from IPython.display import Image, display, Markdown
pd.set_option('display.width', 200); pd.set_option('display.max_columns', 30)
M = json.load(open('results/metrics_summary.json', encoding='utf-8'))   # single source of truth
MAN = json.load(open('results/data_manifest.json', encoding='utf-8'))
def show(name, width=900):
    display(Image(filename=f'outputs/figures/{name}.png', width=width))"""

LICENSE_MD = ("> **Lisans:** Ookla Open Data türetilmiş çalışmasıdır — **CC BY-NC-SA 4.0** "
              "(ticari olmayan, aynı lisansla paylaşım). Kaynaklar: Ookla, M-Lab NDT, WorldPop, GADM, Natural Earth, BTK.")


def nb(cells: list[tuple[str, str]]) -> nbf.NotebookNode:
    book = nbf.v4.new_notebook()
    book.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    book.cells = [nbf.v4.new_markdown_cell(src) if kind == "md" else nbf.v4.new_code_cell(src) for kind, src in cells]
    return book


def notebook_01() -> nbf.NotebookNode:
    return nb([
        ("md", "# 01 · Keşifsel Analiz ve Mekânsal-Zamansal Join\n\nOokla karoları → H3, WorldPop/DEGURBA kır-kent etiketi, "
               "nüfus ağırlıklı hız (denklem 1), Ookla × M-Lab NDT birleşimi ve yöntem farkı (AS-2).\n\n" + LICENSE_MD),
        ("code", SETUP),
        ("md", "## 0. Canlı veri soyağacı (`results/data_manifest.json`)\nHer veri seti URI, UTC çekim zamanı, S3 ETag / SHA-256, ham ve temiz satır sayısıyla kayıtlıdır."),
        ("code", "print(MAN['summary']); print('M-Lab erişimi:', M['mlab_access'].get('mode'), '-', M['mlab_access'].get('reason'))\n"
                 "pd.DataFrame(MAN['datasets'])[['dataset_id','uri','fetched_at_utc','fingerprint','rows_raw','rows_clean','cleaned_share','live']].head(20)"),
        ("md", "## 1. Bölümlenmiş veri katmanı (`year_quarter × country_code`)"),
        ("code", "from src.etl.partition_writer import list_partitions, read_partitioned\n"
                 "parts = pd.DataFrame(list_partitions('data/processed/ookla_tiles'))\n"
                 "print(len(parts), 'bölüm'); parts.head(12)"),
        ("code", "tiles = read_partitioned('data/processed/ookla_tiles', filters=[('country_code','==','TR')])\n"
                 "tiles.groupby(['year_quarter','net_type','urban_rural']).agg(karo=('quadkey','size'), test=('tests','sum'),\n"
                 "    medyan_test=('tests','median'), lt10=('tests', lambda s: (s<10).mean())).round(3)"),
        ("md", "## 2. Az testli karolar: Empirical Bayes büzülmesi\nTek-iki testli kırsal karolarda ham ortalama gürültülüdür; "
               "EB tahmini kendi katmanının ortalamasına doğru çekilir (B = büzülme katsayısı)."),
        ("code", "t = tiles[(tiles.net_type=='fixed') & (tiles.year_quarter==tiles.year_quarter.max())]\n"
                 "t.assign(test_grubu=pd.cut(t.tests,[0,1,3,10,50,1e9],labels=['1','2-3','4-10','11-50','50+']))\\\n"
                 " .groupby('test_grubu', observed=True)[['shrink_B','ci_rel_width']].median().round(3)"),
        ("code", "show('02_belirsizlik_haritasi')"),
        ("md", "## 3. AS-1: Ülkelere göre kır-kent uçurumu"),
        ("code", "rq1 = pd.read_csv('outputs/tables/rq1_country_rural_urban_gap.csv')\n"
                 "rq1[['country_name','net_type','year_quarter','kirsal_mbps','kentsel_mbps','oran','oran_ci_low','oran_ci_high','naif_test_agirlikli_oran']].round(3)"),
        ("code", "show('03_ulke_kir_kent_ucurumu_fixed'); show('04_esitsizlik_gini_theil')"),
        ("md", "## 3b. Boylamsal katman: 2019 → bugün yakınsama"),
        ("code", "pd.read_csv('outputs/tables/panel_convergence_tests.csv').round(3)"),
        ("code", "print('sigma:', M['panel']['sigma_convergence_tr_fixed']['kirsal']); print('beta:', M['panel']['beta_convergence_tr_fixed']['kirsal'])\n"
                 "show('20_panel_kir_kent_orani'); show('22_yakinsama_sigma_beta')"),
        ("md", "## 4. AS-2: Ookla ve M-Lab NDT aynı sonucu veriyor mu?"),
        ("code", "r2 = M['rq2']['fixed']\n"
                 "ba = r2['bland_altman_province']\n"
                 "print(f\"Bland-Altman (73 il, log ölçek): Ookla/NDT = x{np.exp(ba['bias']):.2f}  \"\n"
                 "      f\"[%95 GA x{np.exp(ba['bias_ci_low']):.2f}-x{np.exp(ba['bias_ci_high']):.2f}], uyum sınırları \"\n"
                 "      f\"x{np.exp(ba['loa_low']):.2f}-x{np.exp(ba['loa_high']):.2f}, orantısal yanlılık p={ba['prop_p']:.2f}\")\n"
                 "print('KS (Türkiye havuz):', r2['ks_tr_pooled'], ' Wasserstein (log10):', round(r2['wasserstein_tr_pooled_log10'],3))\n"
                 "pd.DataFrame(M['rq2']['rural_urban_ratio_by_method']).T"),
        ("code", "show('06_bland_altman_iller'); show('07_ookla_ndt_dagilim')"),
    ])


def notebook_02() -> nbf.NotebookNode:
    return nb([
        ("md", "# 02 · ML (Spark MLlib), DL (CNN) ve Seçim Yanlılığı Düzeltmesi\n\n" + LICENSE_MD),
        ("code", SETUP),
        ("md", "## 1. Seçim yanlılığı: 'Kırsalda internet yavaş' çürütme motoru"),
        ("code", "sb = M['selection_bias']\n"
                 "pd.concat([pd.DataFrame(v['table']) for v in sb.values()]).round(3)"),
        ("code", "pd.DataFrame({k: {'rho': v['heckman']['rho'], 'lambda (rho*sigma)': v['heckman']['lambda_coef'],\n"
                 "    'p (bootstrap)': v['heckman']['lambda_p_bootstrap'], 'AUC': v['propensity_auc'],\n"
                 "    'gözlenen pay kırsal': v['observed_share_rural'], 'gözlenen pay kentsel': v['observed_share_urban'],\n"
                 "    'hayal kırıklığı beta': v['frustration']['beta_speed_resid'], 'hayal kırıklığı p': v['frustration']['p_value']}\n"
                 "    for k, v in sb.items()}).round(4)"),
        ("code", "show('08_secim_yanliligi_duzeltme'); show('09_propensity_dagilimi', 650)"),
        ("md", "### Duyarlılık analizi (gözlenmeyen karıştırıcılar)\nδ: testsiz kırsal hücrelerin MAR tahmininden log-hız sapması; ρ: Heckman seçim korelasyonu."),
        ("code", "k = [k for k in sb if k.startswith('TR')][0]; print(k, sb[k]['sensitivity'])\nshow('17_duyarlilik_analizi')"),
        ("md", "### Sentetik geri kazanım (recovery) testi\nGerçeği bilinen bir dünyada Heckman doğru oranı bulurken naif tahmin uçurumu abartır:"),
        ("code", "from src.models.selection_bias import simulate_selection, analyse_selection\n"
                 "df, truth = simulate_selection(n=15000, rho=-0.6, seed=0)\n"
                 "res = analyse_selection(df, n_boot=30)\n"
                 "print('Gerçek oran:', round(truth['ratio'],3)); res.table[['yontem','oran_kirsal_kentsel','oran_ci_low','oran_ci_high']].round(3)"),
        ("md", "## 2. Spark MLlib: GBT ve RandomForest (uzamsal blok doğrulama)"),
        ("code", "ml = M['mllib']\n"
                 "pd.DataFrame({k: ml[k]['metrics'] for k in ['GBTRegressor','RandomForestRegressor']} | {'Ortalama': ml['baseline_mean']}).T.round(3)"),
        ("code", "show('10_mllib_oznitelik_onemi', 650)"),
        ("md", "### SHAP (TreeSHAP, PySpark GBT)"),
        ("code", "print('toplanabilirlik hatası:', M['xai']['shap_GBT']['additivity_max_abs_err'])\n"
                 "pd.read_csv('outputs/tables/xai_shap_slices_GBT.csv').round(4).head(10)"),
        ("code", "show('18_shap_mllib')"),
        ("md", "## 3. CNN ile kör nokta tahmini (Spatial Block CV)"),
        ("code", "c = M['cnn']\n"
                 "print('Uzamsal blok CV:', {k: round(v,3) for k,v in c['spatial_cv']['overall'].items()})\n"
                 "print('Rastgele CV    :', {k: round(v,3) for k,v in c['random_cv']['overall'].items()})\n"
                 "print('Sızıntı kaynaklı R² şişmesi:', round(c['leakage_r2_inflation'],3)); c['blindspot_summary']"),
        ("code", "show('11_model_dogrulama', 650); show('16_kor_nokta_cnn')"),
        ("md", "### CNN Saliency + Grad-CAM ve model kartı hata dilimleri"),
        ("code", "pd.read_csv('outputs/tables/xai_cnn_channel_attribution.csv').round(4)"),
        ("code", "pd.read_csv('outputs/tables/model_card_error_slices_CNN.csv').round(3)"),
        ("code", "show('19_cnn_saliency_gradcam')"),
    ])


def notebook_03() -> nbf.NotebookNode:
    return nb([
        ("md", "# 03 · Türkiye Köprüsü: TR-DDI, BTK Tutarlılığı ve Moran's I\n\n" + LICENSE_MD),
        ("code", SETUP),
        ("code", "tr = pd.read_csv('outputs/tables/turkey_province_master_tr_ddi.csv')\n"
                 "tr.sort_values('tr_ddi', ascending=False)[['il_adi','tr_ddi','fixed_pop_w_mbps','fixed_kir_kent_orani',\n"
                 "  'kor_nokta_nufus_payi','sabit_genisbant_100','fiber_payi','lisa','son_km_darbogazi']].head(15).round(3)"),
        ("code", "T = M['turkey']; print('Ağırlıklar (PCA):', T['ddi_meta']['weights_pca'])\n"
                 "print('PCA vs eşit ağırlık Spearman:', round(T['ddi_meta']['spearman_pca_vs_equal'],3))\n"
                 "print('Global Moran I (TR-DDI):', T['moran_tr_ddi'])\n"
                 "pd.DataFrame(T['correlations']).round(4)"),
        ("code", "show('12_tr_ddi_haritasi'); show('13_tr_ddi_lisa'); show('14_tr_ddi_btk_altyapi', 750)"),
        ("md", "## Son-kilometre darboğazı adayları\nResmî altyapısı güçlü (BTK endeksi üst üçte birlik) olduğu hâlde ölçülen uçurumu da yüksek olan iller:"),
        ("code", "tr[tr.son_km_darbogazi][['il_adi','btk_altyapi_endeksi','tr_ddi','ddi_artik_z','fixed_kir_kent_orani']].round(3)"),
        ("code", "show('15_il_kir_kent_ucurumu', 700)"),
    ])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--execute", action="store_true")
    args = ap.parse_args(argv)
    NB_DIR.mkdir(exist_ok=True)
    books = {"01_eda_spatial_join.ipynb": notebook_01(), "02_ml_dl_bias.ipynb": notebook_02(),
             "03_turkey_bridge.ipynb": notebook_03()}
    for name, book in books.items():
        path = NB_DIR / name
        if args.execute:
            from nbconvert.preprocessors import ExecutePreprocessor

            ExecutePreprocessor(timeout=900, kernel_name="python3").preprocess(book, {"metadata": {"path": str(ROOT)}})
        nbf.write(book, path)
        print("wrote", path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
