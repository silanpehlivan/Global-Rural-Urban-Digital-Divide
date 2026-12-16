# Deney günlüğü

Her ölçüm koşusu `results/experiment_log.jsonl` dosyasına bir JSON satırı olarak eklenir (UTC zamanı, komut, git sürümü, parametreler, çıktı dosyaları, sonuç). Bu sayfa o dosyadan üretilir. Makine künyesi `results/machine_spec.json`, ham süre ölçümleri `results/bench/` altındadır.

## Ana boru hattı koşusu

- Zaman (UTC): 2026-12-13T23:17:02Z
- Komut: `python -m src.pipeline --mode sample`; git sürümü `7c4b4df`
- Çeyrekler: 2024Q1, 2026Q3 (kesit), 2019Q1–2026Q3 (panel)
- Adım süreleri (sn): boundaries 0,8, population 2,2, covariates 0,6, ookla 12,3, aggregate 34,9, rq1 1,9, methods 12, selection 816,9, ml 655,5, cnn 1.562,8, xai 255,9, turkey 7,2, panel 205,5, figures 78,7
- Toplam: 3.647,2 sn; sonuçlar `results/metrics_summary.json`

## Mühendislik kanıt koşuları

| # | Zaman (UTC) | Deney | Komut | Git | Temel sonuç | Çıktılar |
|---:|---|---|---|---|---|---|
| 1 | 2026-12-15 07:04:53 | quality_gate | `python -m src.engineering --steps quality` | `ed637fd-dirty` | n_rules = 20; n_error_rules = 15; n_warning_rules = 5; n_objects = 62; n_rows = 3.858.348 | `outputs/tables/quality_rules.csv` |
| 2 | 2026-12-15 07:04:55 | fault_injection | `python -m src.engineering --steps faults` | `ed637fd-dirty` | sample_rows = 20.000; rows_per_fault = 200; n_fault_types = 11; n_row_fault_types = 9; injected_rows = 1.800 | `outputs/tables/fault_injection.csv` |
| 3 | 2026-12-15 07:08:18 | idempotent_load | `python -m src.engineering --steps lakehouse` | `ed637fd-dirty` | silver_rows = 3.858.348; silver_build_seconds = 22,6; first_inserted = 3.858.348; rerun_inserted = 0; rerun_updated = 0 | `outputs/tables/idempotency.csv` |
| 4 | 2026-12-15 07:09:56 | idempotent_load | `python -m src.engineering --steps lakehouse` | `ed637fd-dirty` | silver_rows = 3.858.348; silver_build_seconds = 23,3; first_inserted = 3.858.348; rerun_inserted = 0; rerun_updated = 0 | `outputs/tables/idempotency.csv` |
| 5 | 2026-12-15 07:19:39 | open_data | `python -m src.engineering --steps opendata` | `ed637fd-dirty` | min_devices = 3; h3_rows = 32.400; h3_rows_before = 76.867; suppressed_rows = 44.467; suppressed_share = 0,5785 | `outputs/open_data/h3_r7_hiz_paneli.csv`, `outputs/open_data/tr_il_dijital_ucurum.csv`, `outputs/open_data/metadata.jsonld`, `outputs/open_data/README.md` |
| 6 | 2026-12-15 07:20:14 | open_data | `python -m src.engineering --steps opendata` | `ed637fd-dirty` | min_devices = 3; h3_rows = 32.400; h3_rows_before = 76.867; suppressed_rows = 44.467; suppressed_share = 0,5785 | `outputs/open_data/h3_r7_hiz_paneli.csv`, `outputs/open_data/tr_il_dijital_ucurum.csv`, `outputs/open_data/metadata.jsonld`, `outputs/open_data/README.md` |
| 7 | 2026-12-15 07:20:31 | open_data | `python -m src.engineering --steps opendata` | `ed637fd-dirty` | min_devices = 3; h3_rows = 32.400; h3_rows_before = 76.867; suppressed_rows = 44.467; suppressed_share = 0,5785 | `outputs/open_data/h3_r7_hiz_paneli.csv`, `outputs/open_data/tr_il_dijital_ucurum.csv`, `outputs/open_data/metadata.jsonld`, `outputs/open_data/README.md` |
| 8 | 2026-12-15 07:25:34 | spark_bench | `python -m src.engineering --steps bench` | `ed637fd-dirty` | spark_speedup_A_to_D = 0,7291; fastest_100 = duckdb | `results/bench/olcum_kosulari.csv`, `outputs/tables/scale_ladder.csv`, `outputs/tables/spark_optimization.csv`, `outputs/tables/exact_vs_approx.csv` … |
| 9 | 2026-12-15 07:52:07 | spark_bench | `python -m src.engineering --steps bench` | `ed637fd-dirty` | spark_speedup_A_to_D = 2,4564; fastest_100 = duckdb | `results/bench/olcum_kosulari.csv`, `outputs/tables/scale_ladder.csv`, `outputs/tables/spark_optimization.csv`, `outputs/tables/exact_vs_approx.csv` … |
| 10 | 2026-12-15 08:10:22 | models | `python -m src.engineering --steps models` | `ed637fd-dirty` |  | `outputs/tables/dl_vs_mllib_same_split.csv`, `outputs/tables/dl_vs_mllib_folds.csv`, `outputs/tables/dl_inference_pandas_udf.csv`, `outputs/tables/domain_shift_features.csv` … |
| 11 | 2026-12-15 08:12:41 | checksums | `python -m src.engineering --steps checksums` | `ed637fd-dirty` | n_files = 261; total_bytes = 336.926.589; ookla_source_bytes = 15.684.184.784 | `results/raw_data_sha256.csv` |
| 12 | 2026-12-15 08:45:42 | checksums | `python -m src.engineering --steps checksums` | `ed637fd-dirty` | n_files = 261; total_bytes = 336.926.589; ookla_source_bytes = 15.684.184.784 | `results/raw_data_sha256.csv` |
| 13 | 2026-12-15 08:45:59 | checksums | `python -m src.engineering --steps checksums` | `ed637fd-dirty` | n_files = 261; total_bytes = 336.926.589; ookla_source_bytes = 15.684.184.784 | `results/raw_data_sha256.csv` |
| 14 | 2026-12-15 08:46:09 | quality_gate | `python -m src.engineering --steps quality` | `ed637fd-dirty` | n_rules = 20; n_error_rules = 15; n_warning_rules = 5; n_objects = 62; n_rows = 3.858.348 | `outputs/tables/quality_rules.csv` |
| 15 | 2026-12-15 08:46:11 | fault_injection | `python -m src.engineering --steps faults` | `ed637fd-dirty` | sample_rows = 20.000; rows_per_fault = 200; n_fault_types = 11; n_row_fault_types = 9; injected_rows = 1.800 | `outputs/tables/fault_injection.csv` |
| 16 | 2026-12-15 08:46:54 | idempotent_load | `python -m src.engineering --steps lakehouse` | `ed637fd-dirty` | silver_rows = 3.858.348; silver_build_seconds = 16,9; first_inserted = 3.858.348; rerun_inserted = 0; rerun_updated = 0 | `outputs/tables/idempotency.csv` |
| 17 | 2026-12-15 21:33:41 | delta_lakehouse | `python -m src.engineering --steps delta` | `ed637fd-dirty` | deltalake_version = 1.7.0; bronze_table = data/processed/delta/bronze_ookla; silver_table = data/processed/delta/silver_ookla; quarantine_table = data/processed/delta/quarantine_ookla; partition_columns = ['net_type', 'year_quarter'] | `outputs/tables/delta_lakehouse.csv`, `outputs/tables/delta_history.csv` |
| 18 | 2026-12-15 21:35:03 | delta_lakehouse | `python -m src.engineering --steps delta` | `ed637fd-dirty` | deltalake_version = 1.7.0; bronze_table = data/processed/delta/bronze_ookla; silver_table = data/processed/delta/silver_ookla; quarantine_table = data/processed/delta/quarantine_ookla; partition_columns = ['net_type', 'year_quarter'] | `outputs/tables/delta_lakehouse.csv`, `outputs/tables/delta_history.csv` |

## Duran koşular

Bir adım deney kaydını yalnız başarıyla bittiğinde yazar; duran koşular bu yüzden burada tutulur.

- 2026-12-15 09:03:28 (UTC): `python -m src.engineering` koşusunda bench adımı karşı örnek X'te durdu: X'in yayın (broadcast) tablosu 200 görevli UDF'nin arkasında kurulduğu için Spark'ın varsayılan 300 sn'lik `spark.sql.broadcastTimeout` sınırı aşıldı. Ölçüm oturumunda sınır 1800 sn yapıldı (`src/engineering/bench.py`, `start_spark`).
- 2026-12-15 20:37:44 (UTC): Sınır yükseltildikten sonra 10:58'de başlatılan `python -m src.engineering --steps bench models opendata architecture journal` koşusu bench adımında durdu: bilgisayar 11:21'de modern bekleme kipine, 11:51'de uyku kipine geçti; Spark yürütücüsü sürücüye kalp atışı gönderemediği için 11:51:42'de kapandı ve bilgisayar 20:37'de uyandığında iş, SparkContext kapandığı için iptal edildi (uyku ve uyanma saatleri Windows sistem günlüğünden). Hiçbir çıktı dosyası değişmedi. Bench ve models sonuçları, aynı ölçüm koduyla 07:52:07'de ve 08:10:22'de biten koşulardandır; bu koşulardan sonra koda yalnız zaman aşımı sınırı eklenmiştir.

<!-- grudd_license: CC BY-NC-SA 4.0 -->
---
*Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: CC BY-NC-SA 4.0 - ticari olmayan, aynı lisansla paylaşım*
