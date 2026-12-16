<div align="center">

# İnternet Hızında Kırsal-Kentsel Uçurum: Dünya & Türkiye

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=19&duration=3500&pause=2200&color=0EA5E9&background=0D1117&center=true&vCenter=true&width=760&height=76&lines=Canl%C4%B1%20Ookla%20S3%20%C2%B7%20M-Lab%20NDT%20%C2%B7%202019Q1%E2%80%93{{run.quarters_cross_section.1|raw}}%20%C2%B7%20T%C3%BCrkiye%20%2B%208%20kom%C5%9Fu;T%C3%BCrkiye%20sabit%20k%C4%B1r%2Fkent%20h%C4%B1z%20oran%C4%B1%20{{kf.rq1_tr_fixed_ratio_latest|2}}%20%28GA%20{{kf.rq1_tr_fixed_ratio_ci_low|2}}%E2%80%93{{kf.rq1_tr_fixed_ratio_ci_high|2}}%29;Se%C3%A7im%20d%C3%BCzeltmesi%3A%20naif%20{{kf.sel_naive_ratio|2}}%20%C2%B7%20AIPW%20{{kf.sel_aipw_ratio|2}}%20%C2%B7%20Heckman%20{{kf.sel_heckman_ratio|2}}" alt="Canlı Ookla S3 · M-Lab NDT · 2019Q1–{{run.quarters_cross_section.1|raw}} · Türkiye + 8 komşu / Türkiye sabit kır/kent hız oranı {{kf.rq1_tr_fixed_ratio_latest|2}} (GA {{kf.rq1_tr_fixed_ratio_ci_low|2}}–{{kf.rq1_tr_fixed_ratio_ci_high|2}}) / Seçim düzeltmesi: naif {{kf.sel_naive_ratio|2}} · AIPW {{kf.sel_aipw_ratio|2}} · Heckman {{kf.sel_heckman_ratio|2}}" width="760" />

<br />

<img alt="Ookla Open Data" src="https://img.shields.io/badge/Ookla%20Open%20Data-0891b2?style=for-the-badge" />
<img alt="M-Lab NDT" src="https://img.shields.io/badge/M--Lab%20NDT-1baf7a?style=for-the-badge" />
<img alt="PySpark MLlib" src="https://img.shields.io/badge/PySpark%20MLlib-2563eb?style=for-the-badge" />
<img alt="PyTorch CNN" src="https://img.shields.io/badge/PyTorch%20CNN-7c3aed?style=for-the-badge" />
<img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-334155?style=for-the-badge" />
<img alt="CC BY-NC-SA 4.0" src="https://img.shields.io/badge/CC%20BY--NC--SA%204.0-f59e0b?style=for-the-badge" />

<br /><br />

**İnternet hızındaki kırsal-kentsel uçurumu canlı Ookla Open Data ve M-Lab NDT ölçümleriyle hesaplayan, "kırsalda internet yavaş" yargısını seçim yanlılığına karşı sınayan büyük veri projesi.**

Ookla karoları kimlik bilgisi olmadan doğrudan `s3://ookla-open-data` kovasından okunmuş, WorldPop nüfusuyla ağırlıklandırılmış ve DEGURBA ile kır/kent olarak ayrılmıştır. Türkiye'de sabit genişbantta kırsal hız kentin **{{kf.rq1_tr_fixed_ratio_latest|2}}** katıdır (kırsal {{kf.rq1_tr_fixed_rural_mbps_latest|0}}, kentsel {{kf.rq1_tr_fixed_urban_mbps_latest|0}} Mbps). Uçurum IPW, AIPW ve Heckman düzeltmelerinden sonra da sürmektedir; kapanması için testsiz kırsal hücrelerin benzerlerinden **{{kf.sens_tipping_multiplier|x1}}** hızlı olması gerekir.

<br />

**Ülkelere göre uçurum (AS-1)** &nbsp; · &nbsp; **Ookla ile M-Lab NDT karşılaştırması (AS-2)** &nbsp; · &nbsp; **Seçim yanlılığı çürütme motoru**

<br /><br />

[![Projeyi keşfet](https://img.shields.io/badge/PROJEYİ_KEŞFET-0891b2?style=for-the-badge)](PROJECT_GUIDE.md)
[![Kurulum](https://img.shields.io/badge/KURULUM_%26_TEKNİK_NOTLAR-334155?style=for-the-badge)](PROJECT_GUIDE.md#kurulum-ve-çalıştırma)
[![Rapor](https://img.shields.io/badge/AKADEMİK_RAPOR-2563eb?style=for-the-badge)](deliverables/Akademik_Proje_Raporu.md)

[![Bulgular](https://img.shields.io/badge/TEMEL_BULGULAR-7c3aed?style=for-the-badge)](PROJECT_GUIDE.md#temel-bulgular)
[![Veri ve lisanslar](https://img.shields.io/badge/VERİ_%26_LİSANSLAR-1baf7a?style=for-the-badge)](PROJECT_GUIDE.md#veri-kaynakları-ve-lisanslar)
[![Model kartı](https://img.shields.io/badge/MODEL_KARTI-f59e0b?style=for-the-badge)](docs/MODEL_CARD.md)
[![YZ kullanım beyanı](https://img.shields.io/badge/YZ_BEYANI-db2777?style=for-the-badge)](PROJECT_GUIDE.md#yz-kullanım-beyanı)

<br />

<sub>Büyük Veri ve Açık Veri Analitiği ders projesi · Ookla × M-Lab × WorldPop × BTK · SKA 9.c & 10.2 · Tüm sayılar <code>results/metrics_summary.json</code> dosyasından</sub>

</div>

## Kurulum ve tek komut

Gereksinimler: Python 3.13 (sonuçlar bu sürümle üretildi), PySpark için Java 17 ve yaklaşık 3 GB disk. Ortam `requirements.lock` dosyasında sürümleriyle sabitlenmiştir.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.lock
make all
```

`make all` sırasıyla testleri, canlı veri hattını, mühendislik kanıtlarını, defterleri ve teslimatları çalıştırır; `make` bulunmayan Windows'ta [`Makefile`](Makefile) içindeki komutlar aynı sırayla çalıştırılır. Ham veri pakette yoktur: hat ilk adımlarında indirir (`src/etl/`, anahtarsız S3 ve HTTPS), indirilen dosyaların SHA-256 özetleri [`results/raw_data_sha256.csv`](results/raw_data_sha256.csv) dosyasındadır ve `make verify-data` diskteki dosyaları bu listeyle karşılaştırır. Önbellekteki veriyle yalnız mühendislik kanıtlarını üretmek için `python -m src.engineering`, panoyu açmak için `make dashboard` (`http://localhost:8501`, çevrim dışı) yeterlidir.

## Veri kaynakları ve lisans matrisi

| Kaynak | Erişim | Lisans | Ticari kullanım | Aynı lisans şartı | Projeyle uyum |
|---|---|---|---|---|---|
| Ookla Open Data | Anonim S3, `s3://ookla-open-data` | CC BY-NC-SA 4.0 | Hayır | Evet | Belirleyici lisans |
| M-Lab NDT | Statistics API (anahtarsız) | CC0 1.0 (atıf istenir) | Evet | Hayır | Uyumlu |
| WorldPop | `data.worldpop.org` | CC BY 4.0 | Evet | Hayır | Uyumlu |
| GHSL (JRC) | `jeodpp.jrc.ec.europa.eu` | CC BY 4.0 | Evet | Hayır | Uyumlu |
| Natural Earth | `naturalearthdata.com` | Kamu malı | Evet | Hayır | Uyumlu |
| AWS Terrain Tiles | Anonim S3, `s3://elevation-tiles-prod` | Çok kaynaklı, atıflı | Evet | Hayır | Uyumlu |
| BTK il bülteni | `btk.gov.tr` (Excel) | Resmî kamu verisi | Kaynak gösterilerek | Hayır | Uyumlu |
| GADM 4.1 | `gadm.org` | Akademik, ticari olmayan | Hayır | Hayır | Uyumlu (NC) |

En kısıtlayıcı koşul Ookla'nınkidir; bu yüzden türetilmiş bütün çıktılar CC BY-NC-SA 4.0 ile yayımlanır. Kaynakların tam künyesi ve erişim tarihleri raporun 3.1 bölümünde ve [`results/data_manifest.json`](results/data_manifest.json) soyağacındadır.

## Kanıt dosyaları

| Ne | Nerede |
|---|---|
| Testler | [`tests/`](tests) (`make test`) |
| Ölçüm betikleri, ham ölçümler, makine künyesi | [`src/engineering/`](src/engineering), [`results/bench/`](results/bench), [`results/machine_spec.json`](results/machine_spec.json) |
| Delta Lake bronz ve gümüş tabloları | [`src/engineering/delta_lake.py`](src/engineering/delta_lake.py), [`outputs/tables/delta_lakehouse.csv`](outputs/tables/delta_lakehouse.csv), [`outputs/tables/delta_history.csv`](outputs/tables/delta_history.csv) |
| Deney günlüğü | [`results/experiment_log.jsonl`](results/experiment_log.jsonl), [`docs/DENEY_GUNLUGU.md`](docs/DENEY_GUNLUGU.md) |
| Öneri, plan, risk ve KVKK ön değerlendirmesi | [`docs/ONERI_HEILMEIER.md`](docs/ONERI_HEILMEIER.md), [`docs/PLAN_RISK_KVKK.md`](docs/PLAN_RISK_KVKK.md) |
| Çalışma günlüğü | [`GUNLUK.md`](GUNLUK.md) |
| Model kartı ve veri künyesi | [`docs/MODEL_CARD.md`](docs/MODEL_CARD.md), [`docs/DATASHEET.md`](docs/DATASHEET.md) |
| Eğitilmiş DL modeli | `outputs/models/cnn_blindspot.pt` ve `cnn_scaler.npz` (teslim paketinde bulunur; depoda yoktur, `make all` yeniden üretir) |
| Açık türetilmiş veri ve metaveri | [`outputs/open_data/`](outputs/open_data) (CSV ve DCAT `metadata.jsonld`) |
| Gösterge paneli | [`app/dashboard.py`](app/dashboard.py) |
| Rapor (hocanın şablonunda) | [`deliverables/BMU1417_23080410017_92_Rapor.docx`](deliverables/BMU1417_23080410017_92_Rapor.docx), Markdown sürümü [`deliverables/Akademik_Proje_Raporu.md`](deliverables/Akademik_Proje_Raporu.md) |

## Yapay zekâ kullanım beyanı

Kod yazımı, hata ayıklama ve rapor düzenleme süreçlerinde Claude Code ve ChatGPT'den yararlandım. Sonuçları kodları çalıştırarak ve analiz çıktılarıyla karşılaştırarak kontrol ettim. Çalışmanın akademik sorumluluğu tarafıma aittir. Araç, kullanım yeri ve doğrulama yöntemine göre döküm raporun Ek B bölümündedir.

---

<div align="center">
<sub>© 2026 Şilan Pehlivan · <a href="LICENSE">CC BY-NC-SA 4.0</a> · Ookla Open Data türetilmiş çalışma, ticari olmayan kullanım</sub>
</div>
