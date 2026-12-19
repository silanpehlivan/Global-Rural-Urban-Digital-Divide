<div align="center">

# İnternet Hızında Kırsal-Kentsel Uçurum

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=19&duration=3500&pause=2200&color=38bdf8&background=0D1117&center=true&vCenter=true&width=760&height=76&lines=K%C4%B1rsal%20ile%20kent%20aras%C4%B1ndaki%20internet%20h%C4%B1z%C4%B1%20u%C3%A7urumunu%20%C3%B6l%C3%A7." alt="Kırsal ile kent arasındaki internet hızı uçurumunu ölç." width="760" />

<br />

<img alt="Python" src="https://img.shields.io/badge/Python-38bdf8?style=for-the-badge" />
<img alt="PySpark" src="https://img.shields.io/badge/PySpark-0891b2?style=for-the-badge" />
<img alt="PyTorch" src="https://img.shields.io/badge/PyTorch-2563eb?style=for-the-badge" />
<img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-7c3aed?style=for-the-badge" />

<br /><br />

İnternet hızındaki kırsal-kentsel uçurumu canlı Ookla Open Data ve M-Lab NDT ölçümleriyle hesaplayan, “kırsalda internet yavaş” yargısını seçim yanlılığına karşı sınayan büyük veri projesi. Büyük Veri ve Açık Veri Analitiği dersi için geliştirildi.

<br />

**Canlı Ookla ve M-Lab verisiyle Spark hattı** &nbsp; · &nbsp; **IPW, AIPW ve Heckman ile seçim yanlılığı düzeltmesi** &nbsp; · &nbsp; **CNN ile kör nokta haritası ve gösterge paneli**

<br /><br />

[![Projeyi keşfet](https://img.shields.io/badge/PROJEYİ_KEŞFET-0891b2?style=for-the-badge)](https://github.com/silanpehlivan/Global-Rural-Urban-Digital-Divide/tree/main)
[![Kurulum](https://img.shields.io/badge/KURULUM_&_TEKNİK_NOTLAR-334155?style=for-the-badge)](PROJECT_GUIDE.md)

</div>

<details>
<summary><b>Kurulum ve tek komut</b></summary>

Gereksinimler: Python 3.13 (sonuçlar bu sürümle üretildi), PySpark için Java 17 ve yaklaşık 3 GB disk. Ortam `requirements.lock` dosyasında sürümleriyle sabitlenmiştir.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.lock
make all
```

`make all` sırasıyla testleri, canlı veri hattını, mühendislik kanıtlarını, defterleri ve teslimatları çalıştırır; `make` bulunmayan Windows'ta [`Makefile`](Makefile) içindeki komutlar aynı sırayla çalıştırılır. Ham veri pakette yoktur: hat ilk adımlarında indirir (`src/etl/`, anahtarsız S3 ve HTTPS), indirilen dosyaların SHA-256 özetleri [`results/raw_data_sha256.csv`](results/raw_data_sha256.csv) dosyasındadır ve `make verify-data` diskteki dosyaları bu listeyle karşılaştırır. Önbellekteki veriyle yalnız mühendislik kanıtlarını üretmek için `python -m src.engineering`, panoyu açmak için `make dashboard` (`http://localhost:8501`, çevrim dışı) yeterlidir.

</details>

<details>
<summary><b>Veri kaynakları ve lisans matrisi</b></summary>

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

</details>

<details>
<summary><b>Kanıt dosyaları</b></summary>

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

</details>

<details>
<summary><b>Yapay zekâ kullanım beyanı</b></summary>

Kod yazımı, hata ayıklama ve rapor düzenleme süreçlerinde Claude Code ve ChatGPT'den yararlandım. Sonuçları kodları çalıştırarak ve analiz çıktılarıyla karşılaştırarak kontrol ettim. Çalışmanın akademik sorumluluğu tarafıma aittir. Araç, kullanım yeri ve doğrulama yöntemine göre döküm raporun Ek B bölümündedir.

</details>

---

<div align="center">
<sub>© 2026 Şilan PEHLİVAN · <a href="LICENSE">CC BY-NC-SA 4.0 lisansı</a></sub>
</div>
