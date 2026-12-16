<div align="center">

# İnternet Hızında Kırsal-Kentsel Uçurum: Dünya & Türkiye

### Proje rehberi: veri, yöntem, bulgular ve kurulum

![Ookla Open Data](https://img.shields.io/badge/Ookla%20Open%20Data-0891b2?style=for-the-badge)
![M-Lab NDT](https://img.shields.io/badge/M--Lab%20NDT-1baf7a?style=for-the-badge)
![PySpark MLlib](https://img.shields.io/badge/PySpark%20MLlib-2563eb?style=for-the-badge)
![PyTorch CNN](https://img.shields.io/badge/PyTorch%20CNN-7c3aed?style=for-the-badge)

İnternet hızındaki kırsal-kentsel uçurumun canlı Ookla Open Data ve M-Lab NDT ölçümleriyle hesaplanması ve "kırsalda internet yavaş" yargısının seçim yanlılığına karşı sınanması.

[Projeye dön](README.md) · [Akademik rapor](deliverables/Akademik_Proje_Raporu.md) · [DATASHEET](docs/DATASHEET.md) · [Model kartı](docs/MODEL_CARD.md) · [Sunum planı](deliverables/Canva_Sunum_Plani.md)

</div>

---

## Bölümler

1. [Özet](#özet)
2. [Hızlı inceleme: Streamlit paneli](#hızlı-inceleme-streamlit-paneli)
3. [Araştırma soruları ve SKA bağlamı](#araştırma-soruları-ve-ska-bağlamı)
4. [Temel bulgular](#temel-bulgular)
5. [Sistem mimarisi](#sistem-mimarisi)
6. [Canlı veri ve denetlenebilir soyağacı](#canlı-veri-ve-denetlenebilir-soyağacı)
7. [Veri kaynakları ve lisanslar](#veri-kaynakları-ve-lisanslar)
8. [Kurulum ve çalıştırma](#kurulum-ve-çalıştırma)
9. [Depo yapısı ve modüller](#depo-yapısı-ve-modüller)
10. [Çıktılar ve teslimatlar](#çıktılar-ve-teslimatlar)
11. [Sınırlılıklar](#sınırlılıklar)
12. [Lisans ve atıf](#lisans-ve-atıf)
13. [YZ kullanım beyanı](#yz-kullanım-beyanı)

> Başlıklarına tıkladığınız ▸ bölümler açılır. Bu dosyadaki sayıların hiçbiri elle yazılmamıştır: hepsi `results/metrics_summary.json` dosyasından şablonla doldurulur (`scripts/build_deliverables.py`).

## Özet

Bu çalışmada internet hızındaki kırsal-kentsel uçurum, Ookla Open Data hız testi karoları ve M-Lab NDT ölçümleriyle Türkiye ve sekiz komşu ülkede ölçülmüştür. Ookla karoları kimlik bilgisi olmadan doğrudan `s3://ookla-open-data` kovasından okunmuş; en güncel çeyrek ({{run.quarters_cross_section.1|raw}}) kovadan otomatik bulunmuştur. Karolar H3 altıgenlerine (dünya res-7, Türkiye res-8) taşınmış, WorldPop nüfusuyla ağırlıklandırılmış ve DEGURBA sınıflamasıyla kır/kent olarak ayrılmıştır. Az testli karolar Empirical Bayes ile büzülmüş, güven aralıkları uzamsal küme bootstrap ile hesaplanmıştır.

Türkiye'de sabit genişbantta nüfus ağırlıklı kırsal/kentsel hız oranı **{{kf.rq1_tr_fixed_ratio_latest|2}}**'dir (%95 GA {{kf.rq1_tr_fixed_ratio_ci_low|2}}–{{kf.rq1_tr_fixed_ratio_ci_high|2}}). Ookla il medyanları M-Lab NDT'nin **{{kf.rq2_ookla_over_ndt_ratio|x1}}** katıdır ve uçurumun büyüklüğü ölçüm yöntemine bağlıdır (Ookla {{kf.rq2_ratio_ookla_ecological|2}}, NDT {{kf.rq2_ratio_ndt_ecological|2}}). Testli hücre payı kırsalda yalnızca {{kf.sel_observed_share_rural|pct1}}'dur; buna rağmen uçurum IPW, AIPW ve Heckman düzeltmelerinden sonra da sürmektedir.

## Hızlı inceleme: Streamlit paneli

```powershell
.venv\Scripts\python.exe -m streamlit run app/dashboard.py
```

<details>
<summary><strong>Panelin beş sekmesini aç</strong></summary>

<br />

| Sekme | Ne gösterir |
|---|---|
| 🛰️ **Canlı S3 ve Soyağacı** | Kovadaki en güncel çeyreği anlık sorgular, Türkiye kutusunu tek tıkla canlı çeker ve `data_manifest.json`'ı (URI, UTC zaman, ETag, satır, temizlenen pay, lisans) tablo olarak gösterir |
| 🌍 **Küresel ve Yöntem Farkı** | Ülke/çeyrek filtreli nüfus ağırlıklı uçurum, 2019–bugün panel, Ookla ile M-Lab Bland-Altman ve dağılım karşılaştırması |
| ⚖️ **Seçim Yanlılığı Laboratuvarı** | Naif / nüfus / IPW / AIPW / Heckman oranları ve güven aralıkları; δ kaydırıcısıyla gözlenmeyen karıştırıcı senaryosunda oranın canlı yeniden hesabı |
| 🗺️ **Türkiye Köprüsü (81 il)** | 81 il interaktif harita (TR-DDI, hız, kır/kent oranı, BTK, LISA), BTK tutarlılık grafiği, son km darboğazları |
| 🧠 **Modeller ve XAI** | Uzamsal doğrulama, SHAP, CNN Saliency/Grad-CAM, model kartı hata dilimleri |

</details>

## Araştırma soruları ve SKA bağlamı

| # | Soru | Yaklaşım |
|---|---|---|
| **AS-1** | Kırsal ve kentsel bölgeler arasındaki internet hız uçurumu ülkelere göre nasıl değişiyor? | DEGURBA kır/kent, nüfus ağırlıklı EB-düzeltilmiş hız, uzamsal küme bootstrap GA, Gini/Theil, 2019–bugün yakınsama |
| **AS-2** | Ookla ile M-Lab NDT aynı sonucu veriyor mu? | `(bölge, çeyrek)` birleşimi, Bland-Altman, KS, Wasserstein-1, yönteme göre kır/kent oranı |
| **Çürütme** | "Kırsalda internet yavaş" seçim yanlılığına dayanıklı mı? | Propensity/IPW, çift sağlam AIPW, Heckman (λ testi), δ- ve ρ-duyarlılık analizi, hayal kırıklığı testi |

**SKA 9.c** (BİT'e evrensel erişim) ve **SKA 10.2** (herkesin kapsanması) eşlemesi: [docs/DATASHEET.md](docs/DATASHEET.md#8-ska-eşlemesi).

## Temel bulgular

> Kesit çeyrekleri {{run.quarters_cross_section|raw}} (en güncel çeyrek kovadan canlı bulundu); panel {{panel.quarters.0|raw}}–{{panel.quarters.1|raw}}.

| Bulgu | Değer |
|---|---|
| **AS-1** Türkiye sabit kır/kent hız oranı | **{{kf.rq1_tr_fixed_ratio_latest|2}}** (%95 GA {{kf.rq1_tr_fixed_ratio_ci_low|2}}–{{kf.rq1_tr_fixed_ratio_ci_high|2}}); kırsal {{kf.rq1_tr_fixed_rural_mbps_latest|1}}, kentsel {{kf.rq1_tr_fixed_urban_mbps_latest|1}} Mbps |
| **Zaman içinde** oran eğilimi | Yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|1}} % (p = {{kf.panel_tr_fixed_trend_p|p}}): *{{panel.convergence[country_code=TR,net_type=fixed].verdict|raw}}*; kırsal büyüme {{kf.panel_tr_fixed_rural_cagr_pct|1}} %/yıl, kentsel {{kf.panel_tr_fixed_urban_cagr_pct|1}} %/yıl |
| **AS-2** Ookla / NDT | **{{kf.rq2_ookla_over_ndt_ratio|x2}}** ({{kf.rq2_n_provinces|raw}} il; uyum sınırları {{kf.rq2_loa_low|x2}}–{{kf.rq2_loa_high|x2}}; KS D = {{kf.rq2_ks_d_tr|2}}) |
| **AS-2** Yönteme göre kır/kent oranı | Ookla {{kf.rq2_ratio_ookla_ecological|2}} · NDT {{kf.rq2_ratio_ndt_ecological|2}} (GA {{kf.rq2_ndt_ratio_ci_low|2}}–{{kf.rq2_ndt_ratio_ci_high|2}}) |
| **Çürütme** testli hücre payı | Kırsal {{kf.sel_observed_share_rural|pct1}} · kentsel {{kf.sel_observed_share_urban|pct1}} |
| **Çürütme** düzeltilmiş kır/kent oranı | Naif {{kf.sel_naive_ratio|2}} · IPW {{kf.sel_ipw_ratio|2}} · AIPW {{kf.sel_aipw_ratio|2}} · Heckman {{kf.sel_heckman_ratio|2}} (ρ = {{kf.sel_heckman_rho|2}}, p = {{kf.sel_heckman_p|p}}) |
| **Duyarlılık** uçurumu kapatan eşik | Testsiz kırsal hücreler benzerlerinden **{{kf.sens_tipping_multiplier|x1}}** hızlı olmalı |
| **Kör noktalar** | {{kf.blindspot_population|m1}} milyon kişi ({{kf.blindspot_pop_share|pct1}}) testsiz hücrelerde; CNN uzamsal blok CV R² = {{kf.cnn_spatial_r2|2}} (rastgele CV {{kf.cnn_random_r2|2}}) |
| **Türkiye** TR-DDI | Moran's I = {{kf.tr_ddi_moran_I|2}} (p = {{kf.tr_ddi_moran_p|p}}); son-km adayları: {{turkey.last_mile_provinces|raw}} |

<p align="center"><img src="outputs/figures/03_ulke_kir_kent_ucurumu_fixed.png" alt="Ülkelere göre kır-kent sabit hız uçurumu" width="760" /><br /><sub><b>Şekil 1.</b> Ülkelere göre nüfus ağırlıklı kırsal ve kentsel sabit internet hızı</sub></p>

<p align="center"><img src="outputs/figures/08_secim_yanliligi_duzeltme.png" alt="Seçim yanlılığı düzeltmesi" width="760" /><br /><sub><b>Şekil 2.</b> Naif, IPW, AIPW ve Heckman tahminleriyle Türkiye kır/kent oranı</sub></p>

<details>
<summary><strong>Diğer şekilleri aç: panel, Ookla–NDT, kör noktalar, açıklanabilirlik, TR-DDI</strong></summary>

<br />

<p align="center"><img src="outputs/figures/20_panel_kir_kent_orani.png" alt="2019'dan bugüne kır/kent oranı" width="760" /><br /><sub><b>Şekil 3.</b> 2019–bugün kır/kent oranı paneli</sub></p>

<p align="center"><img src="outputs/figures/22_yakinsama_sigma_beta.png" alt="Sigma ve beta yakınsama" width="760" /><br /><sub><b>Şekil 4.</b> İller arası σ- ve β-yakınsama</sub></p>

<p align="center"><img src="outputs/figures/06_bland_altman_iller.png" alt="Ookla ve NDT Bland-Altman" width="620" /><br /><sub><b>Şekil 5.</b> İllere göre Ookla ve M-Lab NDT Bland-Altman grafiği</sub></p>

<p align="center"><img src="outputs/figures/09_propensity_dagilimi.png" alt="Propensity dağılımı" width="620" /><br /><sub><b>Şekil 6.</b> Testli olma eğiliminin kır ve kentte dağılımı</sub></p>

<p align="center"><img src="outputs/figures/17_duyarlilik_analizi.png" alt="Duyarlılık analizi" width="760" /><br /><sub><b>Şekil 7.</b> δ ve ρ duyarlılık analizi</sub></p>

<p align="center"><img src="outputs/figures/16_kor_nokta_cnn.png" alt="CNN kör nokta tahmini" width="620" /><br /><sub><b>Şekil 8.</b> Ölçülen ve CNN ile tahmin edilen kör nokta hızları</sub></p>

<p align="center"><img src="outputs/figures/19_cnn_saliency_gradcam.png" alt="CNN Saliency ve Grad-CAM" width="760" /><br /><sub><b>Şekil 9.</b> CNN Saliency ve Grad-CAM açıklamaları</sub></p>

<p align="center"><img src="outputs/figures/12_tr_ddi_haritasi.png" alt="TR-DDI haritası" width="760" /><br /><sub><b>Şekil 10.</b> 81 il için Dijital Uçurum Endeksi (TR-DDI, 0–100)</sub></p>

</details>

## Sistem mimarisi

<details>
<summary><strong>Veri akışı şemasını aç</strong></summary>

<br />

```mermaid
flowchart LR
    subgraph SRC[Açık veri - canlı]
        OK[(s3://ookla-open-data<br/>anonim, predicate push-down<br/>en güncel çeyrek otomatik)]
        ML[(M-Lab NDT<br/>BigQuery dry-run bütçeli<br/>yoksa Statistics API)]
        WP[(WorldPop · GHSL/VIIRS<br/>NE yollar · AWS DEM)]
        TR[(BTK il bülteni<br/>GADM il sınırları)]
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

</details>

## Canlı veri ve denetlenebilir soyağacı

- **Keşif:** `src/etl/live_s3.py` kovayı anonim listeler; `"latest"` yazılan çeyrek her çalıştırmada canlı çözülür; raporlanan koşuda bu değer **{{run.quarters_cross_section.1|raw}}** olmuş, teslim sürümü örneklem çeyreklerini yapılandırmada sabitlemiştir.
- **Push-down:** DuckDB `s3://` (row-group istatistikleri) veya `pyarrow.fs.S3FileSystem(anonymous=True)`. 2023+ dosyalarında `tile_x/tile_y` ile kutu filtresi uygulanır; tek row-group'lu 2019–2022 dosyaları paralel akışla çekilir.
- **Soyağacı:** `results/data_manifest.json` içinde {{data.n_datasets|raw}} veri seti, {{data.n_live_fetches|raw}} canlı çekim vardır. Her kayıtta S3 URI, UTC zaman, ETag/SHA-256, ham/temiz satır, temizlenen pay, lisans ve doğrulama komutu bulunur.
- **M-Lab:** BigQuery yolu dry-run ile maliyetini ölçer ve bütçeyi aşan sorguyu reddeder (`maximum_bytes_billed`). Bu çalıştırmada erişim modu **{{mlab_access.mode|raw}}** ({{mlab_access.reason|raw}}).

<details>
<summary><strong>Bir dosyayı kovadan kendiniz doğrulayın</strong></summary>

<br />

```powershell
aws s3api head-object --no-sign-request --bucket ookla-open-data --key parquet/performance/type=fixed/year=2026/quarter=3/2026-07-01_performance_fixed_tiles.parquet
```

Dönen `ETag`, `results/data_manifest.json` içindeki kayıtla aynı olmalıdır.

</details>

## Veri kaynakları ve lisanslar

| Kaynak | Kapsam | Erişim | Lisans |
|---|---|---|---|
| **Ookla Open Data** | Sabit ve mobil hız testi karoları (Parquet, zoom-16 quadkey), 2019Q1–{{run.quarters_cross_section.1|raw}} | Anonim S3 (`s3://ookla-open-data`) | **CC BY-NC-SA 4.0** |
| **M-Lab NDT** | ndt7 indirme ölçümleri | BigQuery (`measurement-lab.ndt.unified_downloads`) veya anahtarsız Statistics API | CC0 1.0 (atıf istenir) |
| **WorldPop** | 1 km nüfus 2020 (BM tahminlerine uyarlanmış) | Ülke rasterleri | CC BY 4.0 |
| **GHSL** | Yapılaşma yüzeyi 2020 (VIIRS yerine) | JRC | CC BY 4.0 |
| **Natural Earth** | Yol ağı, ülke sınırları | naciscdn | Kamu malı |
| **AWS Terrain Tiles** | Yükseklik, eğim | `s3://elevation-tiles-prod` | Açık (atıf) |
| **GADM 4.1** | 81 il sınırı | geodata.ucdavis.edu | Akademik / ticari olmayan |
| **BTK** | İl bazında yıllık istatistik bülteni 2020–2025 | Excel | Resmî kamu verisi |

Lisans kırılmasının ayrıntısı: [docs/DATASHEET.md §7](docs/DATASHEET.md#7-dağıtım-ve-lisans-kırılması-cc-by-nc-sa-40).

## Kurulum ve çalıştırma

Gereksinimler: Python 3.13 (sonuçların üretildiği sürüm), Java 17 (PySpark), ~3 GB disk. Sürümler `requirements.lock` dosyasında sabitlenmiştir.

```powershell
git clone https://github.com/silanpehlivan/Global-Rural-Urban-Digital-Divide.git
cd Global-Rural-Urban-Digital-Divide
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.lock
```

<details>
<summary><strong>Test, pipeline, panel ve teslim komutlarını aç</strong></summary>

<br />

```powershell
.venv\Scripts\python.exe -m pytest -q                                   # birim + geri kazanım + panel testleri
.venv\Scripts\python.exe -m pytest -q -m live                           # yalnızca canlı S3 testi
.venv\Scripts\python.exe -m src.pipeline --mode sample --quick          # 15-20 dk duman testi (tüm adımlar)
.venv\Scripts\python.exe -m src.pipeline --mode sample                  # tam canlı çalışma (~2 sa)
.venv\Scripts\python.exe -m src.engineering                           # mühendislik kanıtları (önbellekteki veriyle, ağsız)
.venv\Scripts\python.exe -m src.engineering --steps verify            # ham verinin SHA-256 doğrulaması
.venv\Scripts\python.exe -m streamlit run app/dashboard.py              # inceleme paneli
.venv\Scripts\python.exe scripts\build_deliverables.py                  # README, rehber, rapor, DATASHEET, MODEL_CARD (+ .docx)
.venv\Scripts\python.exe -m src.pipeline --mode full --dry-run          # küresel küme planı
```

`make` bulunan sistemlerde: `make setup | test | test-live | quick | run-sample | engineering | verify-data | dashboard | build-deliverables | license-audit | package`; hepsi birden `make all`.

</details>

## Depo yapısı ve modüller

<details>
<summary><strong>Klasörleri ve modülleri aç</strong></summary>

<br />

| Klasör | İçerik |
|---|---|
| `src/etl/` | Canlı S3 okuma, M-Lab, nüfus ağırlığı, kovaryatlar, bölümlü yazım, soyağacı |
| `src/spatial/` | Ookla–NDT birleşimi, yöntem farkı, belirsizlik, eşitsizlik, yakınsama paneli |
| `src/models/` | Seçim yanlılığı, MLlib, CNN, açıklanabilirlik |
| `src/turkey_bridge/` | 81 il, BTK, TR-DDI, Moran/LISA |
| `app/` | Streamlit inceleme paneli |
| `config/` | Pipeline, Spark ve Türkiye kaynak ayarları |
| `results/` | `metrics_summary.json`, `data_manifest.json` |
| `outputs/` | Tablolar, şekiller, haritalar |
| `docs/` | DATASHEET, MODEL_CARD, proje önerisi, plan ve risk belgesi ve tüm şablonlar |
| `deliverables/` | Akademik rapor, Canva sunum planı ve görselleri |
| `notebooks/` | Çalıştırılmış 3 analiz defteri |
| `tests/` | pytest testleri |

| Modül | İçerik |
|---|---|
| `src/etl/live_s3.py` | Anonim kova listeleme, `latest` çözümü, ETag'li önbellek, DuckDB/pyarrow push-down, paralel ön-çekim, `live_status` |
| `src/etl/provenance.py` | `DataManifest`: URI, UTC zaman, ETag/SHA-256, ham/temiz satır, temizlenen pay, lisans, doğrulama komutları |
| `src/etl/mlab_bq_extractor.py` | `BigQueryRunner` (dry-run bütçesi + `maximum_bytes_billed`), şeffaf Statistics API yedeği |
| `src/etl/worldpop_weighter.py` · `covariate_rasters.py` · `partition_writer.py` | DEGURBA, nüfus ağırlığı, 5 kanallı kovaryat yığını, Hive bölümleme |
| `src/spatial/*` | Yöntem birleşimi, Bland-Altman/KS/W1, Empirical Bayes + bootstrap, Gini/Theil, yakınsama paneli (trend, σ, β) |
| `src/models/selection_bias.py` | Propensity/IPW, AIPW (uzamsal çapraz uydurma), Heckman, δ- ve ρ-duyarlılık, hayal kırıklığı testi |
| `src/models/mllib_regressor.py` | GBT/RF, blok `foldCol` CV, blok-tutarlı hedef gecikmesi |
| `src/models/cnn_blindspot.py` · `xai.py` | CNN + uzamsal blok CV; TreeSHAP, Saliency, Grad-CAM, hata dilimleri |
| `src/turkey_bridge/*` | 81 il, BTK ayrıştırıcı, TR-DDI, Spearman/Pearson, Moran's I, LISA, son-km |
| `src/engineering/delta_lake.py` · `lakehouse.py` | Delta Lake bronz, gümüş ve karantina tabloları (MERGE, sürüm günlüğü, zaman yolculuğu, şema zorlaması); denetim için DuckDB gümüş tablosu |
| `src/utils/metrics_summary.py` · `report_fill.py` | Tek doğruluk kaynağı ve şablon doldurucu |
| `app/dashboard.py` | Streamlit inceleme paneli (5 sekme, `AppTest` ile test edilir) |

</details>

## Çıktılar ve teslimatlar

| Yol | İçerik |
|---|---|
| [`deliverables/Akademik_Proje_Raporu.md`](deliverables/Akademik_Proje_Raporu.md) · [`BMU1417_23080410017_92_Rapor.docx`](deliverables/BMU1417_23080410017_92_Rapor.docx) | Akademik proje raporu (Word sürümü hocanın rapor şablonunda) |
| [`deliverables/Canva_Sunum_Plani.md`](deliverables/Canva_Sunum_Plani.md) · `canva_assets/` | Sunum planı (11 ana slayt, ek slaytlar ve kapanış sayfası) ve 300 DPI görseller |
| [`docs/DATASHEET.md`](docs/DATASHEET.md) · [`docs/MODEL_CARD.md`](docs/MODEL_CARD.md) | Veri seti datasheet'i ve model kartı |
| [`docs/ONERI_HEILMEIER.md`](docs/ONERI_HEILMEIER.md) · [`docs/PLAN_RISK_KVKK.md`](docs/PLAN_RISK_KVKK.md) | Proje önerisi (Heilmeier soruları, sayısal ölçütler ve sonuçları); plan, risk kaydı ve KVKK ön değerlendirmesi |
| [`results/metrics_summary.json`](results/metrics_summary.json) | Tüm sayıların tek doğruluk kaynağı |
| [`results/data_manifest.json`](results/data_manifest.json) · [`results/raw_data_sha256.csv`](results/raw_data_sha256.csv) | Canlı veri soyağacı ve ham dosyaların SHA-256 özetleri |
| [`results/engineering_summary.json`](results/engineering_summary.json) · [`results/bench/`](results/bench) · [`results/machine_spec.json`](results/machine_spec.json) | Mühendislik kanıtlarının özeti, ham ölçümler ve makine künyesi |
| [`results/experiment_log.jsonl`](results/experiment_log.jsonl) · [`GUNLUK.md`](GUNLUK.md) | Deney günlüğü ve tarihli çalışma günlüğü |
| [`outputs/open_data/`](outputs/open_data) | Açık türetilmiş veri seti (CSV) ve DCAT metaverisi |
| `outputs/tables/` · `outputs/figures/` · `outputs/maps/` | CSV tablolar, 300 DPI şekiller, etkileşimli haritalar |
| `notebooks/` | Çalıştırılmış 3 analiz defteri |

## Sınırlılıklar

1. **Kapsam:** Sonuçlar örnek moddan gelir (Türkiye + 8 komşu ülke kutusu). Küresel tam modun kodu ve planı (`--mode full --dry-run`) hazırdır, ancak Spark kümesi ve BigQuery gerektirdiği için bu teslimde çalıştırılmamıştır.
2. **M-Lab:** GCP kimlik bilgisi olmadığından M-Lab il düzeyinde birleşir; NDT kır/kent oranı ekolojik çıkarımdır. NDT istatistik kapsamı {{run.join_quarter|raw}} ile sınırlıdır.
3. **Ookla:** Karo ortalamaları tekil test değildir; açık veri operatör, teknoloji ve paket bilgisi içermez.
4. **Kovaryatlar:** Gece ışığı kanalı {{covariate_sources.ntl|raw}}; yol kanalı {{covariate_sources.road|raw}}. İl kırsal payı TÜİK ADNKS yerine WorldPop + DEGURBA ile hesaplanmıştır.
5. **Seçim yanlılığı:** IPW/AIPW yalnızca gözlenen değişkenlere göre düzeltir; gözlenmeyenler için Heckman ve duyarlılık analizi kullanılır. Heckman'ın dışlama kısıtı (log nüfus) bir varsayımdır.
6. **Modeller:** Açıklama gücü sınırlıdır (bkz. [MODEL_CARD](docs/MODEL_CARD.md)); kör nokta tahminleri aralıklarla okunmalıdır.

## Lisans ve atıf

Ookla Open Data **CC BY-NC-SA 4.0** lisanslıdır; tüm türetilmiş haritalar, birleşik veri setleri ve tahminler **ticari olmayan** amaçla ve **aynı lisansla** yayımlanır ([LICENSE](LICENSE)). `license_guard` her çıktıyı damgalar ve denetler (son pipeline koşusunda {{license_audit.files|int}} dosya, damgasız {{license_audit.unstamped|int}}).

<details>
<summary><strong>BibTeX atfını aç</strong></summary>

<br />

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

</details>

## YZ kullanım beyanı

Kod yazımı, hata ayıklama ve rapor düzenleme süreçlerinde Claude Code ve ChatGPT'den yararlandım. Sonuçları kodları çalıştırarak ve analiz çıktılarıyla karşılaştırarak kontrol ettim. Çalışmanın akademik sorumluluğu tarafıma aittir.

Sayılar elle yazılmaz, `results/metrics_summary.json` dosyasından şablonla doldurulur ve Spark toplamları pandas ile çapraz doğrulanmıştır.

---

<div align="center">
<sub>© 2026 Şilan Pehlivan · <a href="LICENSE">CC BY-NC-SA 4.0</a> · <a href="README.md">Projeye dön</a></sub>
</div>
