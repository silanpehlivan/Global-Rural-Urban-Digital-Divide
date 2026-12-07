<div align="center">

# 🌍 Global Rural-Urban Digital Divide

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=19&duration=3500&pause=2200&color=0EA5E9&background=0D1117&center=true&vCenter=true&width=760&height=76&lines=H%C4%B1z%C4%B1%20%C3%B6l%C3%A7.%20Yanl%C4%B1l%C4%B1%C4%9F%C4%B1%20s%C4%B1na.%20U%C3%A7urumu%20haritala." alt="Hızı ölç. Yanlılığı sına. Uçurumu haritala." width="760" />

<br />

<img alt="Python" src="https://img.shields.io/badge/Python%203.13-0ea5e9?style=for-the-badge" />
<img alt="Live S3" src="https://img.shields.io/badge/Canl%C4%B1%20S3%20(anonim)-0891b2?style=for-the-badge" />
<img alt="PySpark MLlib" src="https://img.shields.io/badge/PySpark%20MLlib%20%2B%20SHAP-2563eb?style=for-the-badge" />
<img alt="PyTorch CNN" src="https://img.shields.io/badge/PyTorch%20CNN%20%2B%20Grad--CAM-334155?style=for-the-badge" />
<img alt="Streamlit" src="https://img.shields.io/badge/Streamlit%20panel-1baf7a?style=for-the-badge" />
<img alt="License" src="https://img.shields.io/badge/CC%20BY--NC--SA%204.0-f59e0b?style=for-the-badge" />

<br /><br />

**İnternet hızında kırsal-kentsel uçurumu (Dünya & Türkiye) canlı Ookla Open Data ve M-Lab NDT ile ölçen; seçim yanlılığını nedensel yöntemlerle sınayan, denetlenebilir soyağaçlı büyük veri projesi.**

`s3://ookla-open-data` kovasına kimlik bilgisi olmadan bağlanır, en güncel çeyreği kendisi bulur, yalnızca sınır kutusundaki karoları predicate push-down ile çeker; her veri setini ETag/SHA-256 parmak iziyle `results/data_manifest.json`'a kaydeder ve tüm sayıları tek doğruluk kaynağı `results/metrics_summary.json`'a yazar.

<br />

**Canlı veri ve soyağacı** &nbsp; · &nbsp; **IPW · AIPW · Heckman · duyarlılık analizi** &nbsp; · &nbsp; **SHAP · Grad-CAM · 2019–bugün yakınsama** &nbsp; · &nbsp; **Streamlit inceleme paneli**

<br /><br />

[![Projeyi keşfet](https://img.shields.io/badge/PROJEYİ_KEŞFET-0891b2?style=for-the-badge)](https://github.com/silanpehlivan/Global-Rural-Urban-Digital-Divide/tree/main)
[![Rapor](https://img.shields.io/badge/AKADEMİK_RAPOR-334155?style=for-the-badge)](deliverables/Akademik_Proje_Raporu.md)
[![Datasheet](https://img.shields.io/badge/DATASHEET-2563eb?style=for-the-badge)](docs/DATASHEET.md)
[![Model card](https://img.shields.io/badge/MODEL_CARD-1baf7a?style=for-the-badge)](docs/MODEL_CARD.md)

<br />

<sub>Büyük Veri ve Açık Veri Analitiği ders projesi · Ookla × M-Lab × WorldPop × BTK · Spark + PyTorch · SKA 9.c & 10.2 · commit {{run.git_commit|raw}}</sub>

</div>

---

## İçindekiler

1. [Hoca için 3 dakikalık inceleme](#hoca-için-3-dakikalık-inceleme)
2. [Araştırma soruları ve SKA bağlamı](#araştırma-soruları-ve-ska-bağlamı)
3. [Temel bulgular](#temel-bulgular)
4. [Sistem mimarisi](#sistem-mimarisi)
5. [Canlı veri ve denetlenebilir soyağacı](#canlı-veri-ve-denetlenebilir-soyağacı)
6. [Veri kaynakları ve lisanslar](#veri-kaynakları-ve-lisanslar)
7. [Kurulum ve çalıştırma](#kurulum-ve-çalıştırma)
8. [Modül detayları](#modül-detayları)
9. [Çıktılar ve teslimatlar](#çıktılar-ve-teslimatlar)
10. [Metodolojik sınırlılıklar](#metodolojik-sınırlılıklar)
11. [Lisans ve akademik atıf](#lisans-ve-akademik-atıf)

## Hoca için 3 dakikalık inceleme

```powershell
.venv\Scripts\python.exe -m streamlit run app/dashboard.py
```

| Sekme | Ne gösterir |
|---|---|
| 🛰️ **Canlı S3 & Soyağacı** | Kovadaki en güncel çeyreği anlık sorgular, Türkiye kutusunu tek tıkla canlı çeker ve `data_manifest.json`'ı (URI, UTC zaman, ETag, satır, temizlenen pay, lisans) tablo olarak gösterir |
| 🌍 **Küresel & Yöntem Farkı** | Ülke/çeyrek filtreli nüfus ağırlıklı uçurum, 2019–bugün panel, Ookla vs M-Lab Bland-Altman ve dağılım karşılaştırması |
| ⚖️ **Seçim Yanlılığı Laboratuvarı** | Naif / nüfus / IPW / AIPW / Heckman oranları ve GA'ları; δ kaydırıcısıyla gözlenmeyen karıştırıcı senaryosunda oranın canlı yeniden hesabı |
| 🇹🇷 **Türkiye Köprüsü** | 81 il interaktif harita (TR-DDI, hız, kır/kent oranı, BTK, LISA), BTK tutarlılık grafiği, son-km darboğazları |
| 🧠 **Modeller & XAI** | Uzamsal doğrulama, SHAP, CNN Saliency/Grad-CAM, model kartı hata dilimleri |

Sayıların hiçbiri elle yazılmadı: rapor, sunum planı, README, DATASHEET ve MODEL_CARD şablonlardan `results/metrics_summary.json` ile doldurulur; çözülemeyen bir yer tutucu derlemeyi durdurur.

## Araştırma soruları ve SKA bağlamı

| # | Soru | Yaklaşım |
|---|---|---|
| **AS-1** | Kırsal ve kentsel bölgeler arasındaki internet hız uçurumu ülkelere göre nasıl değişiyor? | DEGURBA kır/kent, nüfus ağırlıklı EB-düzeltilmiş hız, uzamsal küme bootstrap GA, Gini/Theil, 2019–bugün yakınsama |
| **AS-2** | Ookla ile M-Lab NDT aynı sonucu veriyor mu? | `(bölge, çeyrek)` birleşimi, Bland-Altman, KS, Wasserstein-1, yönteme göre kır/kent oranı |
| **Çürütme** | "Kırsalda internet yavaş" seçim yanlılığına dayanıklı mı? | Propensity/IPW, çift sağlam AIPW, Heckman (λ testi), δ- ve ρ-duyarlılık analizi, hayal kırıklığı testi |

**SKA 9.c** (BİT'e evrensel erişim) ve **SKA 10.2** (herkesin kapsanması) eşlemesi: [docs/DATASHEET.md](docs/DATASHEET.md#8-ska-eşlemesi).

## Temel bulgular

> Kaynak: `results/metrics_summary.json` (çeyrekler canlı keşfedildi: {{run.quarters_cross_section|raw}}; panel {{panel.quarters.0|raw}}–{{panel.quarters.1|raw}}).

- **AS-1:** Türkiye sabit genişbantta nüfus ağırlıklı kırsal/kentsel hız oranı **{{kf.rq1_tr_fixed_ratio_latest|2}}** (%95 GA {{kf.rq1_tr_fixed_ratio_ci_low|2}}–{{kf.rq1_tr_fixed_ratio_ci_high|2}}; kırsal {{kf.rq1_tr_fixed_rural_mbps_latest|1}}, kentsel {{kf.rq1_tr_fixed_urban_mbps_latest|1}} Mbps).
- **Zaman içinde:** Türkiye sabit oranının eğilimi yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|1}} % (p = {{kf.panel_tr_fixed_trend_p|p}}) — *{{panel.convergence[country_code=TR,net_type=fixed].verdict|raw}}*; kırsal hız yıllık {{kf.panel_tr_fixed_rural_cagr_pct|1}} %, kentsel {{kf.panel_tr_fixed_urban_cagr_pct|1}} % büyüdü.
- **AS-2:** Ookla il medyanları M-Lab NDT'nin **{{kf.rq2_ookla_over_ndt_ratio|x2}}** katı ({{kf.rq2_n_provinces|raw}} il; uyum sınırları {{kf.rq2_loa_low|x2}}–{{kf.rq2_loa_high|x2}}). Kır/kent oranı yönteme göre: Ookla {{kf.rq2_ratio_ookla_ecological|2}}, NDT {{kf.rq2_ratio_ndt_ecological|2}} (GA {{kf.rq2_ndt_ratio_ci_low|2}}–{{kf.rq2_ndt_ratio_ci_high|2}}).
- **Çürütme motoru:** testli hücre payı kırsalda {{kf.sel_observed_share_rural|pct1}}, kentte {{kf.sel_observed_share_urban|pct1}}. Kır/kent oranı: naif {{kf.sel_naive_ratio|2}}, IPW {{kf.sel_ipw_ratio|2}}, AIPW {{kf.sel_aipw_ratio|2}}, Heckman {{kf.sel_heckman_ratio|2}} (ρ = {{kf.sel_heckman_rho|2}}, p = {{kf.sel_heckman_p|p}}). Duyarlılık: uçurumun kapanması için testsiz kırsal hücrelerin benzer testli hücrelerden **{{kf.sens_tipping_multiplier|x1}}** daha hızlı olması gerekir.
- **Kör noktalar:** {{kf.blindspot_population|m1}} milyon kişi ({{kf.blindspot_pop_share|pct1}}) hiç sabit test olmayan H3-res8 hücrelerinde; CNN uzamsal blok CV R² = {{kf.cnn_spatial_r2|2}} (rastgele CV {{kf.cnn_random_r2|2}}).
- **Türkiye:** TR-DDI Global Moran's I = {{kf.tr_ddi_moran_I|2}} (p = {{kf.tr_ddi_moran_p|p}}); son-km darboğazı adayları: {{turkey.last_mile_provinces|raw}}.

## Sistem mimarisi

```mermaid
flowchart LR
    subgraph SRC[Açık veri - canlı]
        OK[(s3://ookla-open-data<br/>anonim, predicate push-down<br/>en güncel çeyrek otomatik)]
        ML[(M-Lab NDT<br/>BigQuery dry-run bütçeli<br/>yoksa Statistics API)]
        WP[(WorldPop · GHSL/VIIRS<br/>NE yollar · AWS DEM)]
        TR[(BTK il bülteni<br/>TÜİK · GADM)]
    end
    PV[(provenance<br/>results/data_manifest.json)]
    subgraph ETL[src/etl]
        I1[live_s3 + ookla_s3_ingestor]
        I2[mlab_bq_extractor]
        I3[worldpop_weighter<br/>DEGURBA + nüfus ağırlığı]
        PW[partition_writer<br/>year_quarter × country_code]
    end
    subgraph SP[src/spatial]
        J[spatio_temporal_join]
        D[method_divergence]
        U[uncertainty · EB]
        G[inequality · Gini/Theil]
        CV[convergence · panel]
    end
    subgraph MOD[src/models]
        S[selection_bias<br/>IPW · AIPW · Heckman · duyarlılık]
        R[mllib_regressor]
        C[cnn_blindspot]
        X[xai · SHAP · Grad-CAM]
    end
    subgraph TRB[src/turkey_bridge]
        T[TR-DDI · BTK · Moran/LISA]
    end
    MS[(results/metrics_summary.json<br/>tek doğruluk kaynağı)]
    APP[app/dashboard.py<br/>Streamlit]
    DOC[rapor · Canva · README<br/>DATASHEET · MODEL_CARD]
    OK --> I1 --> I3 --> PW --> U --> G
    ML --> I2 --> J --> D
    WP --> I3
    TR --> T
    I1 & I2 & WP & TR -.-> PV
    PW --> S & R & C & CV
    R & C --> X
    D & G & S & X & CV & T --> MS --> APP & DOC
    PV --> APP
```

## Canlı veri ve denetlenebilir soyağacı

- **Keşif:** `src/etl/live_s3.py` kovayı anonim listeler; `config` içindeki `"latest"` her çalıştırmada canlı çözülür (bu çalıştırma: **{{run.quarters_cross_section.1|raw}}**).
- **Push-down:** DuckDB `s3://` (row-group istatistikleri) veya `pyarrow.fs.S3FileSystem(anonymous=True)`. 2023+ dosyalarında `tile_x/tile_y` ile kutu filtresi; 2019–2022 dosyaları tek row-group olduğundan paralel akışla çekilir.
- **Soyağacı:** `results/data_manifest.json` — {{data.n_datasets|raw}} veri seti, {{data.n_live_fetches|raw}} canlı çekim. Her kayıtta S3 URI, UTC zaman, ETag/SHA-256, ham/temiz satır, temizlenen pay, lisans ve doğrulama komutu bulunur.
- **M-Lab:** BigQuery yolu dry-run ile maliyetini ölçer, bütçeyi aşan sorguyu reddeder (`maximum_bytes_billed`). Bu çalıştırmada erişim modu **{{mlab_access.mode|raw}}** ({{mlab_access.reason|raw}}).

```powershell
aws s3api head-object --no-sign-request --bucket ookla-open-data --key parquet/performance/type=fixed/year=2026/quarter=3/2026-07-01_performance_fixed_tiles.parquet
```

## Veri kaynakları ve lisanslar

| Kaynak | Kapsam / format | Ölçek ve erişim | Lisans ve koşullar |
|---|---|---|---|
| **Ookla Open Data** | Sabit ve mobil hız testi karoları (Parquet, zoom-16 quadkey) | 2019Q1–{{run.quarters_cross_section.1|raw}}; anonim S3 (`s3://ookla-open-data`) | **CC BY-NC-SA 4.0** |
| **M-Lab NDT** | ndt7 indirme ölçümleri | BigQuery (`measurement-lab.ndt.unified_downloads`) veya anahtarsız Statistics API | Açık veri (atıf), BigQuery koşulları |
| **WorldPop** | 1 km nüfus 2020 (UN-adjusted) | Ülke rasterleri | CC BY 4.0 |
| **GHSL / VIIRS** | Yapılaşma yüzeyi 2020 (VIIRS VNL yoksa ikame) | JRC / EOG | CC BY 4.0 / EOG koşulları |
| **Natural Earth / OSM** | Yol ağı, ülke sınırları | naciscdn, GitHub, Geofabrik | Kamu malı / ODbL |
| **AWS Terrain Tiles** | Yükseklik, eğim | `s3://elevation-tiles-prod` | Açık (atıf) |
| **GADM 4.1** | 81 il sınırı | geodata.ucdavis.edu | Akademik / ticari olmayan |
| **BTK** | İl bazında yıllık istatistik bülteni 2020–2025 | Excel | Resmî kamu verisi |
| **TÜİK ADNKS** | İl nüfusu (BTK bülteninde), kır/kent (CSV eklenirse) | 81 il | Resmî kamu verisi |

Lisans kırılması ayrıntısı: [docs/DATASHEET.md §7](docs/DATASHEET.md#7-dağıtım-ve-lisans-kırılması-cc-by-nc-sa-40).

## Kurulum ve çalıştırma

Gereksinimler: Python 3.11+, Java 17/21 (PySpark), ~3 GB disk.

```powershell
git clone https://github.com/silanpehlivan/Global-Rural-Urban-Digital-Divide.git
cd Global-Rural-Urban-Digital-Divide
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```powershell
.venv\Scripts\python.exe -m pytest -q                                   # birim + geri kazanım + panel testleri
.venv\Scripts\python.exe -m pytest -q -m live                           # yalnızca canlı S3 testi
.venv\Scripts\python.exe -m src.pipeline --mode sample --quick          # 15-20 dk duman testi (tüm adımlar)
.venv\Scripts\python.exe -m src.pipeline --mode sample                  # tam canlı çalışma (~2 sa)
.venv\Scripts\python.exe -m streamlit run app/dashboard.py              # inceleme paneli
.venv\Scripts\python.exe scripts\build_deliverables.py                  # rapor/README/DATASHEET/MODEL_CARD (+ .docx)
.venv\Scripts\python.exe -m src.pipeline --mode full --dry-run          # küresel küme planı
```

`make` bulunan sistemlerde: `make setup | test | test-live | quick | run-sample | dashboard | build-deliverables | license-audit`.

## Modül detayları

| Modül | İçerik |
|---|---|
| `src/etl/live_s3.py` | Anonim kova listeleme, `latest` çözümü, ETag'li önbellek, DuckDB/pyarrow push-down, paralel ön-çekim, `live_status` |
| `src/etl/provenance.py` | `DataManifest`: URI, UTC zaman, ETag/SHA-256, ham/temiz satır, temizlenen pay, lisans, doğrulama komutları |
| `src/etl/mlab_bq_extractor.py` | `BigQueryRunner` (dry-run bütçesi + `maximum_bytes_billed`), şeffaf Statistics API yedeği |
| `src/etl/worldpop_weighter.py` · `covariate_rasters.py` · `partition_writer.py` | DEGURBA, nüfus ağırlığı, 5 kanallı kovaryat yığını, Hive bölümleme |
| `src/spatial/*` | Yöntem birleşimi, Bland-Altman/KS/W1, Empirical Bayes + bootstrap, Gini/Theil, **yakınsama paneli** (trend, σ, β) |
| `src/models/selection_bias.py` | Propensity/IPW, **AIPW** (uzamsal çapraz uydurma), Heckman, **δ- ve ρ-duyarlılık**, hayal kırıklığı testi |
| `src/models/mllib_regressor.py` | GBT/RF, blok `foldCol` CV, blok-tutarlı hedef gecikmesi |
| `src/models/cnn_blindspot.py` · `xai.py` | CNN + Spatial Block CV; **TreeSHAP**, **Saliency**, **Grad-CAM**, hata dilimleri |
| `src/turkey_bridge/*` | 81 il, BTK ayrıştırıcı, TR-DDI, Spearman/Pearson, Moran's I, LISA, son-km |
| `src/utils/metrics_summary.py` · `report_fill.py` | Tek doğruluk kaynağı ve şablon doldurucu (yer tutucu + tablo yönergeleri) |
| `app/dashboard.py` | Streamlit inceleme paneli (5 sekme, `AppTest` ile test edilir) |

## Çıktılar ve teslimatlar

| Yol | İçerik |
|---|---|
| `results/metrics_summary.json` | Tüm sayıların tek doğruluk kaynağı (`key_findings` + ayrıntı blokları) |
| `results/data_manifest.json` | Canlı veri soyağacı |
| `outputs/tables/` · `outputs/figures/` · `outputs/maps/` | CSV tablolar, 22 figür (300 DPI PNG + SVG), Folium/Plotly haritalar |
| `docs/DATASHEET.md` · `docs/MODEL_CARD.md` | Veri seti datasheet'i ve model kartı (otomatik dolgu) |
| `deliverables/` | `Akademik_Proje_Raporu.md/.docx`, `Canva_Sunum_Plani.md`, `canva_assets/` |
| `notebooks/` | Çalıştırılmış 3 analiz defteri |

## Metodolojik sınırlılıklar

1. Sample modu Türkiye + 8 komşu ülke kutusudur; küresel karşılaştırma tam modda (Spark + BigQuery) yapılır.
2. GCP kimlik bilgisi yoksa M-Lab il düzeyinde birleşir; NDT kır/kent oranı ekolojik çıkarımdır. NDT istatistik kapsamı {{run.join_quarter|raw}} ile sınırlıdır.
3. Ookla karo ortalamaları tekil test değildir; açık veri operatör/teknoloji/paket bilgisi içermez.
4. Gece ışığı kanalı: {{covariate_sources.ntl|raw}}. Yol kanalı: {{covariate_sources.road|raw}}.
5. IPW/AIPW yalnızca gözlenen değişkenlere göre seçimi düzeltir; gözlenmeyenler için Heckman ve duyarlılık analizi kullanılır — Heckman'ın dışlama kısıtı (log nüfus) bir varsayımdır.
6. Model açıklama gücü sınırlıdır (bkz. [MODEL_CARD](docs/MODEL_CARD.md)); kör nokta tahminleri aralıklarla okunmalıdır.

## Lisans ve akademik atıf

Ookla Open Data **CC BY-NC-SA 4.0** lisanslıdır; tüm türetilmiş haritalar, birleşik veri setleri ve tahminler **ticari olmayan** amaçla ve **aynı lisansla** yayımlanır ([LICENSE](LICENSE)). `license_guard` her çıktıyı damgalar ve denetler (son denetim: {{license_audit.files|int}} dosya, damgasız {{license_audit.unstamped|int}}).

```bibtex
@misc{pehlivan2026digitaldivide,
  author       = {Pehlivan, Şilan},
  title        = {Global Rural-Urban Digital Divide: Live Ookla and M-Lab Based Measurement
                  of the Rural-Urban Internet Speed Gap (World and Türkiye)},
  year         = {2026},
  howpublished = {\url{https://github.com/silanpehlivan/Global-Rural-Urban-Digital-Divide}},
  note         = {Büyük Veri ve Açık Veri Analitiği ders projesi. CC BY-NC-SA 4.0}
}
```

---

<div align="center">
<sub>© 2026 Şilan Pehlivan · <a href="LICENSE">CC BY-NC-SA 4.0</a> · Ookla Open Data türetilmiş çalışma — ticari olmayan kullanım</sub>
</div>
