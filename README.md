<div align="center">

# 🌍 Global Rural-Urban Digital Divide

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=19&duration=3500&pause=2200&color=0EA5E9&background=0D1117&center=true&vCenter=true&width=760&height=76&lines=H%C4%B1z%C4%B1%20%C3%B6l%C3%A7.%20Yanl%C4%B1l%C4%B1%C4%9F%C4%B1%20s%C4%B1na.%20U%C3%A7urumu%20haritala." alt="Hızı ölç. Yanlılığı sına. Uçurumu haritala." width="760" />

<br />

<img alt="Python" src="https://img.shields.io/badge/Python%203.13-0ea5e9?style=for-the-badge" />
<img alt="PySpark MLlib" src="https://img.shields.io/badge/PySpark%20MLlib-0891b2?style=for-the-badge" />
<img alt="PyTorch CNN" src="https://img.shields.io/badge/PyTorch%20CNN-2563eb?style=for-the-badge" />
<img alt="Uber H3" src="https://img.shields.io/badge/Uber%20H3-334155?style=for-the-badge" />
<img alt="License" src="https://img.shields.io/badge/CC%20BY--NC--SA%204.0-f59e0b?style=for-the-badge" />

<br /><br />

**İnternet hızında kırsal-kentsel uçurumu (Dünya & Türkiye) Ookla Open Data ve M-Lab NDT ile ölçen; seçim yanlılığını nedensel yöntemlerle sınayan büyük veri projesi.**

Ookla'nın zoom-16 karolarını H3 altıgenlerine ve WorldPop/DEGURBA kır-kent sınıfına bağlar; nüfus ağırlıklı hızları, az testli karoların belirsizliğini, iki ölçüm yönteminin farkını, testi kimin yaptığından doğan yanlılığı ve Türkiye'de 81 ilin dijital uçurumunu BTK resmî verileriyle birlikte analiz eder.

<br />

**Nüfus ağırlıklı H3 analizi ve belirsizlik haritaları** &nbsp; · &nbsp; **IPW + Heckman ile "kırsalda internet yavaş" çürütme motoru** &nbsp; · &nbsp; **TR-DDI, BTK tutarlılığı ve Moran's I**

<br /><br />

[![Projeyi keşfet](https://img.shields.io/badge/PROJEYİ_KEŞFET-0891b2?style=for-the-badge)](https://github.com/silanpehlivan/Global-Rural-Urban-Digital-Divide/tree/main)
[![Rapor](https://img.shields.io/badge/AKADEMİK_RAPOR-334155?style=for-the-badge)](deliverables/Akademik_Proje_Raporu.md)
[![Pano](https://img.shields.io/badge/TÜRKİYE_PANOSU-2563eb?style=for-the-badge)](outputs/maps/turkiye_dijital_ucurum_panosu.html)

<br />

<sub>Büyük Veri ve Açık Veri Analitiği ders projesi · Ookla × M-Lab × WorldPop × BTK · Spark + PyTorch · SKA 9.c & 10.2</sub>

</div>

---

## İçindekiler

1. [Özet](#özet)
2. [Araştırma soruları ve SKA bağlamı](#araştırma-soruları-ve-ska-bağlamı)
3. [Temel bulgular (sample modu)](#temel-bulgular-sample-modu)
4. [Sistem mimarisi](#sistem-mimarisi)
5. [Veri kaynakları ve lisanslar](#veri-kaynakları-ve-lisanslar)
6. [Kurulum ve çalıştırma](#kurulum-ve-çalıştırma)
7. [Modül detayları](#modül-detayları)
8. [Çıktılar ve teslimatlar](#çıktılar-ve-teslimatlar)
9. [Metodolojik sınırlılıklar](#metodolojik-sınırlılıklar)
10. [Lisans ve akademik atıf](#lisans-ve-akademik-atıf)

## Özet

Bu depo; kullanıcı başlatımlı hız testlerinden (Ookla Speedtest®) ve farklı yöntemli M-Lab NDT ölçümlerinden kırsal-kentsel internet hızı uçurumunu hesaplayan, uçtan uca çalışan ve test edilmiş bir mühendislik projesidir. İki çalışma modu vardır:

| Mod | Ne yapar | Nerede çalışır |
|---|---|---|
| `--mode sample` | **Gerçek** Ookla S3 verisi (Türkiye + 8 komşu ülke kutusu, 2024Q1 ve 2026Q3, sabit+mobil, 269 748 karo, 3,6 milyon test), **gerçek** M-Lab NDT istatistikleri (ülke + 81 il), **gerçek** BTK il bülteni (2024), WorldPop, GHSL, Natural Earth, AWS arazi karoları | Dizüstü bilgisayar (16 çekirdek, 32 GB RAM, ~80 dk; Spark `local[*]`) |
| `--mode full` | 2019Q1–2026Q3 küresel Ookla (62 dosya, `s3a://`), M-Lab test düzeyi BigQuery, Spark kümesi | EMR / Dataproc + GCP kimlik bilgileri |

## Araştırma soruları ve SKA bağlamı

| # | Soru | Yaklaşım |
|---|---|---|
| **AS-1** | Kırsal ve kentsel bölgeler arasındaki internet hız uçurumu ülkelere göre nasıl değişiyor? | DEGURBA kır/kent sınıfı, nüfus ağırlıklı EB-düzeltilmiş hız (denklem 1), uzamsal küme bootstrap GA, Gini ve ayrıştırılabilir Theil |
| **AS-2** | Kullanıcı başlatımlı Ookla testleri ile M-Lab NDT aynı sonucu veriyor mu? | `(bölge, çeyrek)` birleşimi, Bland-Altman, KS, Wasserstein-1, yönteme göre kır/kent oranı |
| **Çürütme** | "Kırsalda internet yavaş" sonucu, kimin test yaptığından doğan **seçim yanlılığına** dayanıklı mı? | Propensity + IPW, Heckman iki aşamalı model (λ testi), "hayal kırıklığı testi", sentetik geri kazanım testleri |

- **SKA 9.c** — BİT'e evrensel ve uygun fiyatlı erişim: hız uçurumu, kör noktalar (hiç testi olmayan nüfus) ve son-kilometre darboğazları.
- **SKA 10.2** — herkesin sosyal/ekonomik kapsanması: kırsal nüfusun dijital dışlanması, il düzeyinde eşitsizlik (Gini, Theil, TR-DDI).

## Temel bulgular (sample modu)

> Sayılar `outputs/metrics_sample.json` ve `outputs/tables/` dosyalarından gelir; ayrıntı ve yorum için [akademik rapor](deliverables/Akademik_Proje_Raporu.md).

- **AS-1:** Türkiye sabit genişbantta nüfus ağırlıklı kırsal/kentsel hız oranı **0,31** (%95 GA 0,28–0,36; 2026Q3). Bölgede uçurum en derin Türkiye'de; Ermenistan 0,41, Yunanistan 0,51, Gürcistan 0,72, Irak 0,79.
- **Eşitsizlik:** Türkiye'de Theil eşitsizliğinin yalnızca **%3–6'sı** kır-kent *arası* farktan kaynaklanıyor; büyük kısmı her iki sınıfın kendi içinde.
- **AS-2:** Ookla il medyanları M-Lab NDT'nin **×3,28** katı (73 il, Bland-Altman %95 uyum sınırları ×1,94–×5,55); 73 ilin tamamında dağılımlar farklı (KS p < 0,001). Yönteme göre kır/kent oranı da değişiyor: Ookla **0,36** vs NDT **0,79** (GA 0,49–1,35).
- **Çürütme motoru:** Nüfuslu kırsal hücrelerin yalnızca **%9,7'sinde** test var (kentte %80). Heckman düzeltmesi 2026Q3'te uçurumu değiştirmiyor (ρ = 0,03, p = 0,53); 2024Q1'de anlamlı seçim var (ρ = 0,12, p = 0,014) ve uçurum %71'den %66'ya iniyor. "Yavaş bağlantılar daha çok test eder" varsayımı **desteklenmiyor**: beklenenden hızlı hücreler cihaz başına daha çok test ediyor.
- **Kör noktalar:** Türkiye nüfusunun **%30,6'sı** (≈25,1 milyon kişi) son çeyrekte hiç sabit test olmayan H3-res8 hücrelerinde yaşıyor. CNN'in bu hücreler için tahmini medyanı kırsalda 25 Mbps, kentte 64 Mbps (uzamsal blok CV R² = 0,27; rastgele CV 0,31).
- **Türkiye:** TR-DDI ile BTK fiber abone/100 kişi arasında Spearman ρ = **−0,45** (p < 0,001); global Moran's I = 0,14 (p = 0,034). Son-kilometre darboğazı adayları: Kars, Ardahan, Tunceli, Bayburt, Artvin, Çanakkale, Erzincan, Niğde, Yozgat, Kırıkkale.

## Sistem mimarisi

```mermaid
flowchart LR
    subgraph SRC[Açık veri kaynakları]
        OK[(Ookla Open Data<br/>s3://ookla-open-data<br/>Parquet, zoom-16 quadkey)]
        ML[(M-Lab NDT<br/>BigQuery / Statistics API)]
        WP[(WorldPop 1 km<br/>GHSL / VIIRS<br/>NE yollar, AWS DEM)]
        TR[(BTK il bülteni<br/>TÜİK ADNKS<br/>GADM 81 il)]
    end
    subgraph ETL[src/etl]
        I1[ookla_s3_ingestor<br/>DuckDB httpfs / Spark s3a]
        I2[mlab_bq_extractor]
        I3[worldpop_weighter<br/>DEGURBA + denklem 1]
        I4[covariate_rasters]
        PW[partition_writer<br/>year_quarter × country_code]
    end
    subgraph SP[src/spatial]
        J[spatio_temporal_join<br/>h3/il × çeyrek]
        D[method_divergence<br/>BA · KS · W1]
        U[uncertainty<br/>Empirical Bayes · bootstrap]
        G[inequality_metrics<br/>Gini · Theil]
    end
    subgraph MOD[src/models]
        S[selection_bias<br/>IPW · Heckman]
        R[mllib_regressor<br/>GBT · RF]
        C[cnn_blindspot<br/>Spatial Block CV]
    end
    subgraph TRB[src/turkey_bridge]
        T1[tr_data_integrator]
        T2[tr_ddi_index]
        T3[btk_consistency<br/>Moran's I · LISA]
    end
    LG{{license_guard<br/>CC BY-NC-SA 4.0}}
    V[src/visualization<br/>300 DPI PNG/SVG · Folium · Plotly]
    OK --> I1 --> I3 --> PW --> J
    ML --> I2 --> J
    WP --> I3
    WP --> I4
    PW --> U --> G
    J --> D
    I4 --> R & C & S
    PW --> S & R & C
    TR --> T1 --> T2 --> T3
    U --> T1
    D & G & S & R & C & T3 --> V --> LG
```

## Veri kaynakları ve lisanslar

| Kaynak | Kapsam / format | Ölçek ve erişim | Lisans ve koşullar |
|---|---|---|---|
| **Ookla Open Data** | Sabit ve mobil hız testi karoları (Parquet, zoom-16 quadkey) | 2019Q1–2026Q3; çeyrek başına küresel milyonlarca satır; anahtarsız S3 (`s3://ookla-open-data`) | **CC BY-NC-SA 4.0** — ticari olmayan, aynı lisansla paylaş |
| **M-Lab NDT** | ndt7 indirme ölçümleri | Milyarlarca test; BigQuery (`measurement-lab.ndt.unified_downloads`) veya anahtarsız [Statistics API](https://statistics.measurementlab.net) (ülke + ISO 3166-2 il histogramları) | Açık veri (atıf), BigQuery kullanım koşulları |
| **WorldPop** | 1 km nüfus (2020, UN-adjusted) | Ülke rasterleri, anahtarsız | CC BY 4.0 |
| **GHSL / VIIRS** | Yapılaşma yüzeyi 2020 (VIIRS VNL yoksa ikame) | JRC, anahtarsız; VIIRS için EOG hesabı | CC BY 4.0 / EOG koşulları |
| **OSM / Natural Earth** | Yol ağı (tam modda OSM PBF, sample'da NE 10 m ana yollar) | Geofabrik / naciscdn | ODbL / kamu malı |
| **AWS Terrain Tiles** | Yükseklik (terrarium), eğim türetilir | `s3://elevation-tiles-prod` | Açık (çok kaynaklı atıf) |
| **GADM 4.1 / Natural Earth** | İl ve ülke sınırları | geodata.ucdavis.edu, GitHub | Akademik kullanım / kamu malı |
| **BTK** | İl bazında yıllık istatistik bülteni (2020–2025): sabit/fiber/xDSL/kablo/mobil genişbant, fiber km, 4.5G | Excel, [btk.gov.tr](https://www.btk.gov.tr/yillik-il-istatistikleri) | Resmî kamu verisi, atıflı kullanım |
| **TÜİK ADNKS** | İl nüfusu (BTK bülteninde) ve kır/kent ayrımı (`data/raw/turkey/tuik_adnks_il.csv` eklenirse) | 81 il, yıllık | Resmî kamu verisi, atıflı kullanım |

## Kurulum ve çalıştırma

Gereksinimler: Python 3.11+, Java 17/21 (PySpark için), ~2 GB disk (ham veri önbelleği).

```powershell
git clone https://github.com/silanpehlivan/Global-Rural-Urban-Digital-Divide.git
cd Global-Rural-Urban-Digital-Divide
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```powershell
.venv\Scripts\python.exe -m pytest -q                                   # 70 birim + geri kazanım testi
.venv\Scripts\python.exe -m pytest -q -m "not slow"                     # Spark/CNN'siz hızlı set
.venv\Scripts\python.exe -m src.pipeline --mode sample                  # uçtan uca gerçek veri (~80 dk)
.venv\Scripts\python.exe -m src.pipeline --mode sample --steps figures finalize   # yalnız grafikler
.venv\Scripts\python.exe -m src.pipeline --mode full --dry-run          # küme planı + BigQuery SQL
.venv\Scripts\python.exe scripts\build_notebooks.py --execute
.venv\Scripts\python.exe scripts\build_deliverables.py
.venv\Scripts\python.exe -m src.utils.license_guard --audit outputs deliverables
```

`make` bulunan sistemlerde: `make setup`, `make test`, `make run-sample`, `make run-full`, `make notebooks`, `make build-deliverables`, `make license-audit`.

> **Windows notu:** Spark'ın dosya yazması `winutils.exe` ister. Bölümlenmiş Parquet'i bu yüzden aynı Hive düzeninde `pyarrow` yazar; H3 toplulaştırması ve MLlib Spark'ta çalışır. Spark ve pandas sonuçları birbirini tutar (en büyük göreli fark 2,8×10⁻¹⁵).

## Modül detayları

| Modül | İçerik |
|---|---|
| `src/utils/geo_utils.py` | Vektörel quadkey → karo merkezi (Ookla `tile_x/tile_y` ile birebir), H3 indeksleme, k-halka mekânsal gecikme (SLX), poligon eşleme |
| `src/utils/license_guard.py` | Parquet şema metadata, PNG tEXt, SVG yorumu, HTML altbilgisi, JSON `_license`, CSV yan dosyası, DOCX özellikleri; `--audit` / `--stamp` |
| `src/etl/ookla_s3_ingestor.py` | DuckDB httpfs ile bbox yüklem itmesi (sample); Spark `s3a` + pandas UDF (full); 2019–2022 dosyaları için quadkey önek filtresi |
| `src/etl/mlab_bq_extractor.py` | BigQuery SQL üretimi + test düzeyi H3; Statistics API günlük histogramlarının çeyrek toplulaştırması |
| `src/etl/worldpop_weighter.py` | DEGURBA (kent merkezi / kentsel küme / kırsal), denklem 1 nüfus ağırlığı, pandas ve Spark H3 toplulaştırması |
| `src/etl/covariate_rasters.py` | 30″ hizalı yığın: nüfus, gece ışığı/GHSL, yol yoğunluğu, yükseklik, eğim; CNN yamaları |
| `src/etl/partition_writer.py` | `year_quarter × country_code` Hive bölümleme (Spark veya pyarrow), zstd |
| `src/spatial/*` | Yöntem birleşimi, Bland-Altman/KS/W1, Empirical Bayes + bootstrap, Gini/Theil |
| `src/models/selection_bias.py` | Propensity/IPW, Heckman iki aşama (ρσ, bootstrap p), hayal kırıklığı testi, sentetik dünya |
| `src/models/mllib_regressor.py` | GBTRegressor ve RandomForestRegressor, blok tabanlı `foldCol` CrossValidator, uzamsal ayrık test |
| `src/models/cnn_blindspot.py` | 5×9×9 çok kanallı CNN, GroupKFold ile Spatial Block CV ve rastgele CV karşılaştırması |
| `src/turkey_bridge/*` | 81 il kanonik tablosu, BTK Excel ayrıştırıcı, TR-DDI (PCA/eşit ağırlık), Spearman/Pearson, Moran's I, LISA, son-km bayrakları |
| `src/visualization/*` | CVD-doğrulanmış palet, 300 DPI PNG+SVG, Folium hex haritası, Plotly Türkiye panosu |

## Çıktılar ve teslimatlar

| Yol | İçerik |
|---|---|
| `data/processed/ookla_tiles/` | `year_quarter=…/country_code=…/part-0.parquet` (git dışı, yeniden üretilir) |
| `outputs/tables/` | AS-1, AS-2, seçim yanlılığı, eşitsizlik, TR-DDI ve BTK tabloları (CSV + lisans dosyası) |
| `outputs/figures/` | 16 figür × (PNG 300 DPI + SVG) |
| `outputs/maps/` | `turkiye_h3_sabit_hiz_interaktif.html`, `turkiye_dijital_ucurum_panosu.html`, il GeoJSON |
| `notebooks/` | `01_eda_spatial_join`, `02_ml_dl_bias`, `03_turkey_bridge` (çalıştırılmış) |
| `deliverables/` | `Akademik_Proje_Raporu.md/.docx`, `Canva_Sunum_Plani.md`, `canva_assets/` (sürükle-bırak PNG'ler) |

## Metodolojik sınırlılıklar

1. **Sample modu küresel değildir:** Türkiye + komşu ülke kutusu; komşu ülkelerin yalnızca kutu içindeki kısmı vardır (ör. İran ve Suriye'nin küçük dilimleri; az örneklemli birimler AS-1'den çıkarılır).
2. **M-Lab sample modunda il düzeyindedir:** Anahtarsız istatistik API'si test konumu vermez; birleşim `(il, çeyrek)` düzeyinde yapılır, kır/kent oranı ekolojik regresyonla (Goodman) türetilir. Tam modda `(h3, çeyrek)` birleşimi BigQuery ile yapılır. NDT kapsamı 2024Q1'de biter.
3. **Ookla karo ortalamaları tekil test değildir:** Dağılım karşılaştırmaları test ağırlıklı karo ortalamalarıyla yapılır; bu dağılımı daraltır.
4. **VIIRS yerine GHSL:** EOG oturum açma gerektirdiğinden gece ışığı kanalı yapılaşma yüzeyiyle ikame edilir; `data/raw/viirs/*.tif` eklendiğinde otomatik olarak VIIRS kullanılır.
5. **Yol ağı:** Sample modunda Natural Earth ana yolları (OSM'nin yalnızca ana ağı); yerel yollar tam modda OSM PBF ile gelir.
6. **TÜİK kır/kent:** CSV yoksa kırsal pay WorldPop + DEGURBA ile tahmin edilir (uluslararası tanım; TÜİK'in idari tanımından farklıdır). Bu durum çıktıdaki `rural_share_source` sütununda belirtilir.
7. **Heckman tanımlaması:** Dışlama kısıtı log nüfustur (test *maruziyeti*), yani nüfus hızı yalnızca kent sınıfı ve ışık üzerinden etkiler. Bu bir varsayımdır; sonuçlar ρ'nun işaretine ve büyüklüğüne duyarlıdır.
8. **Model başarımı mütevazıdır:** H3 düzeyindeki hız, açık kovaryatlarla sınırlı açıklanır (MLlib R² 0,09–0,16; CNN 0,27). Tahminler belirsizlik aralıklarıyla birlikte okunmalıdır.

## Lisans ve akademik atıf

Ookla Open Data **CC BY-NC-SA 4.0** lisanslıdır. Bu depodaki tüm türetilmiş haritalar, birleştirilmiş veri setleri ve tahminler **ticari olmayan** amaçla ve **aynı lisansla** yayımlanır (tam metin: [LICENSE](LICENSE)). `license_guard` her çıktıya lisans damgası basar ve denetler.

> Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps. Measurement Lab NDT (ndt7). WorldPop (2020). JRC GHSL (2023). GADM 4.1. Natural Earth. BTK İl Bazında Yıllık İstatistik Bülteni.

```bibtex
@misc{pehlivan2026digitaldivide,
  author       = {Pehlivan, Şilan},
  title        = {Global Rural-Urban Digital Divide: Ookla and M-Lab Based Measurement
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
