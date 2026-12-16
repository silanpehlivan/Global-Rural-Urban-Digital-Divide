# Proje günlüğü (GUNLUK)

Bu günlük, `python -m src.engineering --steps journal` ile git geçmişinden ve `results/experiment_log.jsonl` deney kayıtlarından üretilir. Her tarih bir commit ya da ölçüm kaydına dayanır; kaydı olmayan haftaya giriş yazılmamıştır.

**Kapsam:** Proje deposu 30.11.2026 tarihinde açıldı. Kayıtlı çalışma 3 takvim haftasına (ISO 49, 50, 51) yayılır. Teslim duyurusundaki “en az 5 farklı hafta” koşulu bu nedenle karşılanmamaktadır; geriye dönük giriş üretilmemiştir.

## 49. hafta (30.11.2026–06.12.2026)

- Proje iskeleti, yapılandırma dosyaları, CC BY-NC-SA 4.0 lisansı ve lisans koruyucusu kuruldu.
- ETL: Ookla S3 alıcısı, M-Lab NDT çıkarıcısı, WorldPop/DEGURBA nüfus ağırlıklandırması ve bölümlü Parquet yazıcısı yazıldı.
- Analiz: Ookla–NDT mekânsal-zamansal birleştirme, yöntem farkı, Empirical Bayes belirsizliği, Gini/Theil; seçim yanlılığı motoru (IPW, Heckman, hayal kırıklığı testi).
- Modeller: kovaryat raster yığını, MLlib GBT/RF hız regresyonu, kör noktalar için çok kanallı CNN (uzamsal blok çapraz doğrulama).
- Türkiye köprüsü: BTK il bülteni ayrıştırıcısı, TR-DDI endeksi, BTK tutarlılığı ve Moran's I.
- Gerçek Ookla 2024Q1/2026Q3 + M-Lab + BTK verisiyle uçtan uca örnek koşu; H3 katmanlı SVG'lerin boyutu 75 MB'tan 3,7 MB'a indirildi; README, rapor, sunum planı ve defterler eklendi.

| Tarih | Commit | Mesaj |
|---|---|---|
| 30.11.2026 19:27 | `1a2a12a` | chore: scaffold project structure, configs, CC BY-NC-SA 4.0 license and utils |
| 30.11.2026 19:32 | `ee0dcb9` | feat(etl): Ookla S3 ingestor, M-Lab NDT extractor, WorldPop/DEGURBA weighting, partition writer |
| 30.11.2026 19:35 | `b8e0d5b` | feat(spatial): Ookla-NDT spatio-temporal join, method divergence, EB uncertainty, Gini/Theil |
| 30.11.2026 19:46 | `4570c36` | feat(causal): selection-bias engine (IPW, Heckman two-step, frustration test) |
| 30.11.2026 19:46 | `93c43ab` | feat(ml): covariate raster stack and PySpark MLlib GBT/RF speed regression |
| 30.11.2026 19:46 | `9c1f966` | feat(dl): multi-channel CNN for zero-test blind spots with spatial block CV |
| 30.11.2026 19:52 | `41600ac` | feat(turkey): Türkiye bridge - BTK il bulletin parser, TR-DDI index, BTK consistency and Moran's I |
| 01.12.2026 01:57 | `1dba57a` | feat(viz): publication-quality 300 DPI figures, Folium/Plotly interactive maps |
| 01.12.2026 01:58 | `08634fc` | feat(pipeline): end-to-end sample run on real Ookla 2024Q1/2026Q3 + M-Lab NDT + BTK, outputs |
| 01.12.2026 02:02 | `252345b` | fix(viz): rasterize H3 hexagon layers inside SVGs (75 MB -> 3.7 MB), vector text kept |
| 01.12.2026 02:17 | `bab858d` | docs: README, academic report (md + docx), Canva presentation plan, executed notebooks |

## 50. hafta (07.12.2026–13.12.2026)

- Anonim s3://ookla-open-data istemcisi, maliyet denetimli M-Lab koşucusu ve veri manifestosu eklendi.
- AIPW, duyarlılık analizi, SHAP, Grad-CAM ve yakınsama paneli eklendi; blok tutarlı hedef gecikmesi ve sınır hücresi birleştirme hataları düzeltildi.
- S3 okumaları dayanıklı hâle getirildi (DuckDB HTTP yeniden denemeleri, zaman aşımı, dış yeniden deneme); adım bazlı metrik kontrol noktaları eklendi.
- Canlı tam koşu sonuçları, Streamlit inceleme panosu, DATASHEET ve MODEL_CARD üretildi; README ve proje rehberi yeniden düzenlendi.
- 13.12: YZ kullanım beyanı eklendi; rapor ve K4 planı H14/H15 gereksinimleriyle hizalandı.

| Tarih | Commit | Mesaj |
|---|---|---|
| 07.12.2026 04:09 | `4eaa507` | feat(live): anonymous s3://ookla-open-data client, cost-controlled M-Lab runner, data manifest |
| 07.12.2026 04:09 | `3e22a56` | feat(causal,xai,panel): AIPW, sensitivity analysis, SHAP, Grad-CAM, convergence panel |
| 07.12.2026 04:34 | `abe3fce` | fix(ml,xai): block-consistent target lag, border-cell merge, Grad-CAM example selection |
| 07.12.2026 04:38 | `1e55f68` | docs(templates): README, DATASHEET, MODEL_CARD, report and Canva plan rendered from metrics_summary |
| 07.12.2026 12:33 | `7e4b854` | fix(live): resilient S3 fetches (DuckDB http retries/timeouts, outer retry, skip-and-report) and per-step metrics checkpoints |
| 07.12.2026 13:39 | `7c4b4df` | fix(pipeline): re-render runs restore full-run metrics before checkpointing; f-string newline; manifest keeps run info |
| 07.12.2026 14:49 | `e9b50c8` | feat(results,app,docs): live full run results, Streamlit review panel, DATASHEET/MODEL_CARD, report from metrics_summary |
| 07.12.2026 18:57 | `8d26e18` | docs(readme): landing README with link buttons and PROJECT_GUIDE with collapsible sections |
| 13.12.2026 16:26 | `7a23809` | docs(readme): add AI usage statement (YZ Kullanım Beyanı) |
| 13.12.2026 21:24 | `e71b284` | docs(report,deck): align report and K4 plan with project outputs and H14/H15 requirements |

## 51. hafta (14.12.2026–20.12.2026)

- Şekil, harita ve panoda Türkçe sayı biçimi; rapor tabloları ve sayfa numaraları düzeltildi; sunuma teşekkür sayfası eklendi; denetim bulguları giderildi.
- 15.12: Teslim paketi duyurusu ve rapor şablonu üzerine mühendislik kanıt katmanı (`src/engineering/`) eklendi: 20 kurallı kalite kapısı ve karantina, hata enjeksiyonu, DuckDB MERGE ile idempotent yükleme, makine künyesi, %1/%10/%100 ölçek merdiveni, Spark önce/sonra ölçümü (explain, Spark UI), kesin/yaklaşık kıyası, CNN–MLlib aynı bölme kıyası (%95 güven aralığı), pandas_udf ile dağıtık CNN çıkarımı, alan kayması ve DCAT/schema.org metaverili açık veri. Bu işler deney günlüğünde zaman damgasıyla kayıtlıdır.
- Rapor hocanın Word şablonuna taşındı; sunum ve teslim paketi yeniden üretildi.
- 15–16.12: `deltalake` (delta-rs) kuruldu; bronz, gümüş ve karantina katmanları Delta Lake tablosu oldu (MERGE ile idempotent yükleme, sürüm günlüğü, zaman yolculuğu, şema zorlaması; içerik özeti DuckDB gümüş tablosununkiyle aynı). K1 aşamasına ait belge depoda bulunmadığından öneri (Heilmeier soruları, sayısal ölçütler) ile plan, risk ve KVKK ön değerlendirmesi belgeleri 16.12'de yazıldı.

| Tarih | Commit | Mesaj |
|---|---|---|
| 14.12.2026 00:43 | `720789f` | docs(report): drop source footer, page numbers, calmer tables |
| 14.12.2026 02:48 | `79f25de` | docs(report,figures,app): Turkish number format in figures, maps and panel |
| 14.12.2026 03:02 | `cc03962` | docs(readme,guide): move the AI usage statement to a YZ BEYANI button |
| 14.12.2026 03:33 | `604cb17` | docs(report): state the province count behind each β-convergence test |
| 14.12.2026 03:49 | `e9017f1` | docs(deck): add the thank-you closing page to the K4 plan |
| 14.12.2026 04:01 | `a15d7b4` | docs(guide): describe the deck plan by its real structure |
| 14.12.2026 04:10 | `fbf0628` | chore: remove the Claude Code preview config |
| 15.12.2026 01:23 | `ed637fd` | docs: fix audit findings in report, deck plan and project docs |

| Zaman (UTC) | Deney kaydı | Git sürümü |
|---|---|---|
| 15.12.2026 07:04 | quality_gate | `ed637fd-dirty` |
| 15.12.2026 07:04 | fault_injection | `ed637fd-dirty` |
| 15.12.2026 07:08 | idempotent_load | `ed637fd-dirty` |
| 15.12.2026 07:09 | idempotent_load | `ed637fd-dirty` |
| 15.12.2026 07:19 | open_data | `ed637fd-dirty` |
| 15.12.2026 07:20 | open_data | `ed637fd-dirty` |
| 15.12.2026 07:20 | open_data | `ed637fd-dirty` |
| 15.12.2026 07:25 | spark_bench | `ed637fd-dirty` |
| 15.12.2026 07:52 | spark_bench | `ed637fd-dirty` |
| 15.12.2026 08:10 | models | `ed637fd-dirty` |
| 15.12.2026 08:12 | checksums | `ed637fd-dirty` |
| 15.12.2026 08:45 | checksums | `ed637fd-dirty` |
| 15.12.2026 08:45 | checksums | `ed637fd-dirty` |
| 15.12.2026 08:46 | quality_gate | `ed637fd-dirty` |
| 15.12.2026 08:46 | fault_injection | `ed637fd-dirty` |
| 15.12.2026 08:46 | idempotent_load | `ed637fd-dirty` |
| 15.12.2026 21:33 | delta_lakehouse | `ed637fd-dirty` |
| 15.12.2026 21:35 | delta_lakehouse | `ed637fd-dirty` |

<!-- grudd_license: CC BY-NC-SA 4.0 -->
---
*Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: CC BY-NC-SA 4.0 - ticari olmayan, aynı lisansla paylaşım*
