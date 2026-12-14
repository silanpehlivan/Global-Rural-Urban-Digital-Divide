# DATASHEET — Kırsal-Kentsel İnternet Hızı Birleşik Veri Seti

> Gebru ve ark. (2021) *Datasheets for Datasets* şablonuna göre hazırlanmıştır. Bu dosyadaki tüm sayılar ve tablolar
> `results/metrics_summary.json`, `results/data_manifest.json` ve `outputs/tables/` dosyalarından **otomatik** doldurulur
> (`python scripts/build_deliverables.py`). Commit: `7c4b4df`.

## 1. Motivasyon

- **Amaç:** Kırsal ve kentsel bölgeler arasındaki internet hızı uçurumunu ülkelere göre ölçmek (AS-1), kullanıcı başlatımlı
  Ookla testleri ile M-Lab NDT'nin aynı sonucu verip vermediğini sınamak (AS-2) ve "kırsalda internet yavaş" yargısının
  seçim yanlılığına dayanıklılığını test etmek.
- **Oluşturan:** Büyük Veri ve Açık Veri Analitiği ders projesi; ticari olmayan akademik çalışma.
- **Finansman:** Yok. Tüm kaynaklar açık veridir; hiçbir ücretli API kullanılmadı.

## 2. Bileşim

| Katman | Birim | Kapsam |
|---|---|---|
| Ookla karoları | zoom-16 quadkey karosu × çeyrek × ağ türü | 269.748 karo, 3.615.859 test (kesit), Türkiye + komşular kutusu |
| Boylamsal panel | ülke × çeyrek × ağ türü | 31 çeyrek (2019Q1–2026Q3) |
| H3 hücreleri | res-7 (~5,2 km²), Türkiye res-8 (~0,74 km²) | WorldPop nüfuslu tüm hücreler |
| M-Lab NDT | (ülke / ISO 3166-2 il) × çeyrek histogramı | 73 il (≥30 test) |
| BTK il bülteni | il × yıl | 81 il |

- **Etiketler:** DEGURBA (Eurostat 2021) 1 km ızgara sınıfı → `Kentsel` (kent merkezi + kentsel küme) / `Kırsal`.
- **Kişisel veri:** Yok. Ookla ve M-Lab verileri kaynakta toplulaştırılmıştır; proje yalnızca karo, H3 ve il düzeyinde çalışır.
- **Eksik veri:** Karoların %75,1 kadarında (kırsal karolarda %89,3) 10'dan az test vardır;
  nüfuslu kırsal H3 hücrelerinin yalnızca %9,7 kadarında test bulunur (kentte %80,2).
  Bu eksiklik **rastgele değildir** (bkz. §5 ve seçim yanlılığı analizi).

## 3. Toplama süreci ve soyağacı (canlı)

Her kaynak `results/data_manifest.json` içinde URI, UTC çekim zamanı, S3 ETag / SHA-256 parmak izi, ham ve temiz satır
sayısı ve lisansıyla kayıtlıdır. Ookla nesneleri `s3://ookla-open-data` üzerinden **kimlik bilgisi olmadan** canlı okunur;
raporlanan koşuda en güncel çeyrek (2026Q3) kovadan otomatik keşfedilmiş, teslim sürümünde
`config/pipeline_config.yaml` içinde sabitlenmiştir; yalnızca sınır kutusundaki satırlar predicate push-down ile indirilir.
M-Lab erişim modu: **statistics_api_fallback** (no GCP credentials: DefaultCredentialsError).

| Veri seti | Çekim (UTC) | Parmak izi | Ham satır | Temiz satır | Temizlenen pay | Canlı |
|---|---|---|---|---|---|---|
| covariates/ghsl_built_s_2020 | 2026-11-30T16:38:24Z | sha256 | – | – | – | evet |
| mlab/ndt/statistics_api | 2026-12-07T01:44:57Z | sha256_combined | 522.810 | 522.810 | 0,0000 | evet |
| ookla/fixed/2024Q1 | 2026-12-07T01:35:44Z | s3_etag | 78.579 | 78.579 | 0,0000 | hayır |
| ookla/fixed/2026Q3 | 2026-12-07T01:39:18Z | s3_etag | 88.679 | 88.679 | 0,0000 | hayır |
| ookla/mobile/2026Q3 | 2026-12-07T01:40:26Z | s3_etag | 70.587 | 70.587 | 0,0000 | hayır |
| turkey/btk_il_bulteni | 2026-11-30T16:49:56Z | sha256 | 81 | 81 | 0,0000 | evet |
| worldpop/TUR | 2026-11-30T16:37:43Z | sha256 | – | – | – | evet |

*Canlı* sütunu, verinin kaynağından ağ üzerinden çekilip çekilmediğini gösterir. Ookla satırlarındaki “hayır”, son koşunun
aynı ETag'li önceki canlı çekimi yerel önbellekten okuduğu anlamına gelir; çekim zamanı o canlı çekimin zamanıdır.

## 4. Ön işleme ve temizleme

1. **Temizleme kuralı:** `avg_d_kbps <= 0` veya `tests <= 0` olan karolar atılır; her çekim için oran manifestte `cleaned_share` sütunundadır.
2. **Konumlama:** Quadkey → karo merkezi (Ookla `tile_x/tile_y` ile 10⁻³ derece içinde örtüşür) → H3 ve ülke/il poligonu.
3. **Nüfus ağırlığı:** Karonun WorldPop yoğunluğu × karo alanı = $P_i$; bölgesel hız $\sum P_i \tilde v_i / \sum P_i$.
4. **Az testli karolar:** Empirical Bayes büzülmesi (ülke × kır/kent katmanı); %95 sonsal aralık her karoda saklanır.
5. **Bölümleme:** `year_quarter × country_code` Hive düzeninde zstd Parquet.

## 5. Az testli karolarda belirsizlik

Tek-iki testli bir kırsal karonun ham ortalaması tek bir kullanıcının anlık deneyimidir. Bu yüzden:

- Hız, karo ve hücre düzeyinde **EB-stabilize** değerle raporlanır; ham değer de saklanır.
- Bölgesel oranlar H3-res4 bloklarında **uzamsal küme bootstrap** ile güven aralığı taşır
  (Türkiye sabit, son çeyrek: 0,31 [0,28–0,36]).
- Haritalarda belirsizlik ayrı bir katmandır (`outputs/figures/02_belirsizlik_haritasi.png`): tek testli bir köy "yavaş köy" olarak damgalanmaz.
- Hiç testi olmayan nüfuslu hücreler (25,1 milyon kişi, nüfusun %30,6 kadarı) CNN ile
  **tahmin** edilir ve ölçülen değerlerden ayrı bir katmanda, aralıklarla gösterilir.

## 6. Kullanımlar

- **Uygun:** Akademik analiz, kamu politikası tartışması, evrensel hizmet önceliklendirmesi için *göreli* karşılaştırma.
- **Uygun olmayan:** Tekil hane/abone düzeyinde hüküm; operatör performans reklamı (ticari kullanım lisansa aykırıdır);
  tek bir sayıyı (ör. ortalama hız) bağlamsız sunmak — ölçüm yöntemi uçurumun büyüklüğünü değiştirir
  (kır/kent oranı Ookla 0,36, NDT 0,79).

## 7. Dağıtım ve lisans kırılması (CC BY-NC-SA 4.0)

| Girdi | Lisans | Türetilmiş çıktıya etkisi |
|---|---|---|
| Ookla Open Data | **CC BY-NC-SA 4.0** | Belirleyici: tüm birleşik veri, harita ve tahminler **ticari olmayan** ve **aynı lisansla** dağıtılır |
| M-Lab NDT | Açık (CC0), atıf istenir | Atıf |
| WorldPop / GHSL | CC BY 4.0 | Atıf (NC-SA ile uyumlu) |
| Natural Earth | Kamu malı | — |
| GADM 4.1 | Akademik/ticari olmayan | NC ile uyumlu |
| BTK il bülteni | Resmî kamu verisi | Kaynak gösterimi |

`src/utils/license_guard.py` her çıktıya lisans damgası basar (Parquet şema üst verisi, PNG tEXt, SVG/HTML/MD altbilgi,
JSON `_license`, CSV yan dosyası, DOCX özellikleri) ve denetler: son pipeline koşusunda 107 dosya, damgasız 0.

## 8. SKA eşlemesi

| Gösterge (bu veri setinden) | SKA hedefi | Neden |
|---|---|---|
| Nüfus ağırlıklı kırsal hız ve kır/kent oranı | **9.c** BİT'e evrensel erişim | Erişimin *kalitesini* nüfusa göre ölçer |
| Kör nokta nüfus payı | **9.c** | Ölçülmeyen = planlanmayan nüfus |
| Gini / Theil (kır-kent arası pay) | **10.2** sosyal-ekonomik kapsama | Dağılımsal eşitsizlik |
| TR-DDI, son-km darboğazı illeri | **10.2**, **9.c** | Kaynak tahsisi için il önceliklendirmesi |

## 9. Bakım

- Yeni bir Ookla çeyreğini izlemek için `config/pipeline_config.yaml` içindeki `sample.quarters` listesine `"latest"` yazılır;
  `python -m src.pipeline --mode sample` bu çeyreği kovadan keşfeder ve ETag değiştiği için yeniden çeker.
- M-Lab için GCP kimlik bilgisi tanımlanırsa (`GOOGLE_APPLICATION_CREDENTIALS`) BigQuery yolu dry-run bütçesiyle otomatik devreye girer.
- Hata/düzeltme: depo Issues.

<!-- grudd_license: CC BY-NC-SA 4.0 -->
---
*Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: CC BY-NC-SA 4.0 - ticari olmayan, aynı lisansla paylaşım*
