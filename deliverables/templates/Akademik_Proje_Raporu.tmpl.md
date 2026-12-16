<!-- KAPAK proje_adi: İnternet Hızında Kırsal-Kentsel Uçurum; proje_no: 92; ogrenci: Şilan PEHLİVAN; yazar: Şilan Pehlivan; ogrenci_no: 23080410017; teslim_tarihi: 21.12.2026; sunum_tarihi: 22.12.2026; teslim_paketi: BMU1417_23080410017_92.zip -->
<!-- Bu dosya scripts/build_deliverables.py ile hocanın rapor şablonuna (docs/templates/PROJE-RAPOR-SABLONU.docx) yerleştirilir.
     Başlıklar şablondakiyle birebir aynıdır; her sayı results/ ve outputs/tables/ dosyalarından doldurulur. -->

# İnternet Hızında Kırsal-Kentsel Uçurum

## Özet

Kırsal ve kentsel bölgeler arasındaki internet hızı farkı, Sürdürülebilir Kalkınma Amaçlarının evrensel erişim hedefi için temel bir göstergedir; ancak bu fark çoğunlukla yalnız test yapan kullanıcıların ortalamasıyla ölçülür. Bu çalışmada Türkiye ve sekiz komşu ülkeyi kapsayan bölgede Ookla açık hız testi karoları, Measurement Lab ölçümleri, WorldPop nüfus ızgarası ve il düzeyindeki resmî altyapı istatistikleri birleştirilmiştir. Bulut deposundan kimlik bilgisi olmadan okunan {{manifest:totals.ookla_objects|int}} kaynak dosyadan ({{manifest:totals.ookla_bytes_source|gb1}} gigabayt) alınan {{manifest:totals.ookla_rows_raw|int}} satır {{eng:quality.n_rules|int}} kurallı bir kalite kapısından ve Delta Lake tablolarına idempotent bir birleştirme yüklemesinden geçirilmiş, Spark işinde ölçülen iyileştirme süreyi {{eng:bench.spark_speedup_A_to_D|1}} kat kısaltmıştır. Hızlar nüfusla ağırlıklandırılmış, belirsizlik uzamsal blok yeniden örneklemesiyle hesaplanmıştır. Türkiye'de sabit genişbantta kırsal hız kentsel hızın {{kf.rq1_tr_fixed_ratio_latest|2}} katıdır (%95 güven aralığı {{kf.rq1_tr_fixed_ratio_ci_low|2}}–{{kf.rq1_tr_fixed_ratio_ci_high|2}}). Kırsal hücrelerin yalnız {{kf.sel_observed_share_rural|pct1}} kadarında ölçüm bulunmasına karşın üç ayrı seçim yanlılığı düzeltmesi uçurumu kapatmamıştır; 2019'dan bu yana oran yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|pc1}} değişmiştir. Aynı uzamsal bölmede değerlendirilen derin öğrenme modeli, dağıtık ağaç tabanlı modellere üstünlük sağlamamıştır. Sonuç olarak uçurum, ölçüm davranışından kaynaklanmayan gerçek ve büyüyen bir farktır; izleme ortalama hız yerine nüfus ağırlıklı kırsal hız ve ölçülmeyen nüfus payıyla yapılmalıdır.

Anahtar Kelimeler: dijital uçurum, internet hızı, kırsal-kentsel eşitsizlik, seçim yanlılığı, büyük veri

## 1. Giriş

İnternet erişimi eğitim, sağlık, kamu hizmeti ve iş için temel bir altyapıdır ve erişimin varlığı kadar hızı da önemlidir: Aynı ülkede kırsal ve kentsel bölgeler arasındaki hız farkı dijital hizmetlerden yararlanmada eşitsizliğe dönüşür [@itu2023]. Bu proje söz konusu farkı açık veriyle, payda olarak nüfusu kullanarak ve ölçüm davranışından kaynaklanan yanlılığa karşı sınayarak ölçer. Başarı, Türkiye için nüfus ağırlıklı kır/kent hız oranının %95 güven aralığıyla verilmesi ve oranın seçim yanlılığı düzeltmelerinden sonra aynı yönde kalıp kalmadığıyla ölçülür (1.3).

Projenin katalogdaki başlığı “İnternet Hızında Kırsal-Kentsel Uçurum”dur (proje 92). Proje, Sürdürülebilir Kalkınma Amacı 9'un 9.c alt hedefiyle (bilgi ve iletişim teknolojilerine erişimin artırılması, internete evrensel ve uygun fiyatlı erişim) ilişkilidir [@un2015]; ölçülmeyen kırsal nüfus ayrıca SKA 10.2 alt hedefini (herkesin sosyal ve ekonomik hayata katılımı) ilgilendirir. Araştırma sorusu şudur: Kırsal ve kentsel bölgeler arasındaki internet hız uçurumu ülkelere göre nasıl değişiyor ve bu uçurum ölçüm yöntemine ve seçim yanlılığına dayanıklı mı?

### 1.1 Problem ve Motivasyon

Sorun, kırsalda yaşayan ve bağlantı hızı nedeniyle uzaktan eğitim, e-sağlık ya da e-devlet hizmetlerinden tam yararlanamayan nüfusun ve genişbant yatırımını planlayan kurumların (BTK, Ulaştırma ve Altyapı Bakanlığı) sorunudur. Resmî izleme bugün kapsama ve abonelik sayısı gibi göstergelere dayanır [@itu2023]; hız ise çoğunlukla hız testi hizmetlerinin test ağırlıklı ortalamalarıyla izlenir. Bu yaklaşımın iki zayıflığı vardır. Testler kentte yoğunlaştığı için test ağırlıklı ortalama kırsalı az temsil eder; hiç test yapılmayan yerlerin hızı ise bilinmez [@feamster2020], [@bauer2010]. “Kırsalda internet yavaş” yargısı bu nedenle yalnız ölçüm davranışının bir yansıması olabilir; proje bu olasılığı açıkça sınar.

### 1.2 Amaç ve Araştırma Sorusu

Amaç, kır/kent hız uçurumunu nüfus ağırlıklı, güven aralıklı ve yanlılığa dayanıklı biçimde ölçen, tek komutla yeniden üretilebilen bir büyük veri hattı kurmaktır. Araştırma sorusu üç alt soruya ayrılmıştır:

- **AS-1:** Uçurum ülkelere göre nasıl değişiyor ve 2019'dan bu yana daralıyor mu?
- **AS-2:** Kullanıcının başlattığı Ookla testleri ile farklı yöntemli M-Lab NDT ölçümleri aynı uçurumu veriyor mu?
- **Çürütme:** “Kırsalda internet yavaş” sonucu, test davranışındaki seçim yanlılığı düzeltildiğinde ortadan kalkıyor mu?

Sorular, her biri bir karar kuralıyla sınanan altı hipoteze çevrilmiştir (H1 uçurum var, H2 daralıyor, H3 yöntemden bağımsız, H4 seçime dayanıklı, H5 yavaş bağlantılı hücreler daha çok test eder, H6 resmî altyapı göstergeleriyle tutarlı); kararlar @REF:hipotez@'de verilmiştir.

### 1.3 Kapsam ve Başarı Ölçütü

Kapsam Türkiye'yi tamamen, sekiz komşu ülkeyi ise sınır bölgeleriyle içeren bir sınır kutusudur. Ookla sabit ve mobil karoları {{panel.quarters.0|raw}}–{{panel.quarters.1|raw}} arasındaki {{panel.n_quarters|raw}} çeyrekte okunmuş, kesit analizi {{run.quarters_cross_section.0|raw}} ve {{run.quarters_cross_section.1|raw}} çeyreklerinde yapılmıştır. Başarı ölçütleri sayısal olarak tanımlanmıştır; Heilmeier soruları ile her ölçütün eşiği ve ölçülen değeri `docs/ONERI_HEILMEIER.md` belgesindedir:

1. **Analitik:** Türkiye sabit genişbant oranının %95 güven aralığı 1'i içermemeli ve oran üç seçim düzeltmesinin (IPW, AIPW, Heckman) üçünde de 1'in altında kalmalıdır.
2. **Model:** Kör nokta modelleri uzamsal blok doğrulamada ortalama taban çizgisini yenmeli, derin öğrenme ile MLlib farkı aynı bölmede %95 güven aralığıyla verilmelidir.
3. **Mühendislik:** En az 12 kalite kuralı ve karantina oranı, en az iki hata enjeksiyonunun yakalanması, yeniden yüklemede sıfır değişiklik, Spark işinde birden büyük ölçülmüş hızlanma ve %1/%10/%100 ölçek merdiveni.
4. **Tekrar üretilebilirlik:** Tek komut, sabitlenmiş ortam ve her sayının bir sonuç dosyasından gelmesi.

## 2. Arka Plan ve İlgili Çalışmalar

İnternet hızı ölçümü yönteme duyarlıdır: Ookla yakındaki sunucuya çoklu bağlantıyla erişim hattının tavanını ölçerken M-Lab NDT tek bağlantıyla uçtan uca yolu ölçer; bu nedenle iki kaynağın düzeyleri farklıdır ve tek bir test ortalaması politika göstergesi olarak yanıltıcı olabilir [@feamster2020], [@bauer2010]. Kır/kent ayrımında Avrupa Komisyonu ve BM'nin önerdiği kentleşme derecesi (DEGURBA) yöntemi nüfus ızgarasıyla uygulanır [@eurostat2021]; bu projede ızgara WorldPop [@tatem2017], yapılaşma kanalı ise GHSL katmanıdır [@pesaresi2024].

Ölçülmeyen birimler sorunu istatistikte seçim yanlılığı olarak bilinir. Heckman'ın iki aşamalı modeli gözlenmeyen seçimi bir dışlama kısıtıyla modeller [@heckman1979]; eğilim skoru ağırlıklandırması gözlenen değişkenlere göre seçimi düzeltir [@rosenbaum1983]; çift sağlam AIPW tahmini ise iki modelden biri doğru olduğunda tutarlıdır ve çapraz uydurmayla birlikte kullanılır [@robins1994], [@chernozhukov2018]. Uzamsal veride rastgele çapraz doğrulama komşu hücreler arasında sızıntı yarattığından blok doğrulama önerilir [@roberts2017].

Büyük veri tarafında Apache Spark dağıtık işleme ve MLlib ile makine öğrenmesi sağlar [@zaharia2016], [@meng2016]; DuckDB tek makinede sütun tabanlı analitik ve nesne deposundan seçici okuma yapar [@raasveldt2019]; göl evi (lakehouse) yaklaşımı ise nesne deposundaki dosyalara ACID tablo işlemleri ekler [@armbrust2020], [@armbrust2021]. Konumlar H3 altıgen ızgarasında toplulaştırılır [@h3]. Belgelemede veri künyesi ve model kartı [@gebru2021], [@mitchell2019], açık veri için FAIR ilkeleri [@wilkinson2016] izlenmiştir.

Bu projeyi benzer çalışmalardan ayıran dört nokta vardır: (1) payda test değil nüfustur; (2) uçurum üç seçim düzeltmesi ve iki duyarlılık analiziyle sınanır; (3) Türkiye sonuçları BTK'nin il düzeyi altyapı istatistikleriyle karşılaştırılır; (4) hattın doğruluğu ve performansı kalite kapısı, idempotentlik, hata enjeksiyonu ve ölçek merdiveni ölçümleriyle kanıtlanır.

## 3. Veri, Gereksinimler ve Kaynaklar

**Gereksinimler.** İşlevsel gereksinimler şunlardır: açık verinin kimlik bilgisi olmadan programatik olarak çekilmesi, nüfus ağırlıklı ve güven aralıklı oranların hesaplanması, Türkiye için il katmanı ve sonuçların bir gösterge panelinde incelenebilmesi. İşlevsel olmayan gereksinimler ise tek bir dizüstü bilgisayarda çalışma ({{machine:logical_cores|int}} mantıksal çekirdek, {{machine:ram_gib|1}} GiB bellek), tek komutla yeniden üretim, lisans uyumu ve her sayının bir sonuç dosyasına dayanmasıdır.

### 3.1 Veri Künyesi ve Lisans Matrisi

Dünya kaynakları Ookla, M-Lab, WorldPop, GHSL, Natural Earth ve AWS Terrain Tiles; Türkiye kaynakları BTK il bülteni ve GADM il sınırlarıdır (@REF:kunye@); tam künyeleri Kaynaklar bölümündedir.

**Tablo @TABLO:kunye@.** Veri künyesi: kaynak, sürüm, erişim tarihi ve kullanım

| Kaynak | Sürüm ve dönem | Erişim tarihi | Bu projedeki rolü |
|---|---|---|---|
| Ookla Open Data [@ookla] | Çeyreklik karolar, {{panel.quarters.0|raw}}–{{panel.quarters.1|raw}} | {{manifest:datasets[dataset_id=ookla/fixed/2026Q3].fetched_at_utc|date}} | Sabit ve mobil hız (bronz katman) |
| M-Lab NDT [@mlab] | Statistics API, 2024 günlük histogramlar | {{manifest:datasets[dataset_id=mlab/ndt/statistics_api].fetched_at_utc|date}} | Yöntem karşılaştırması (AS-2) |
| WorldPop [@worldpop] | 2020, 1 km, BM'ye uyarlanmış | {{manifest:datasets[dataset_id=worldpop/TUR].fetched_at_utc|date}} | Nüfus ağırlığı, DEGURBA |
| GHSL [@ghsl] | R2023A, 2020 yapılaşmış alan | {{manifest:datasets[dataset_id=covariates/ghsl_built_s_2020].fetched_at_utc|date}} | Yapılaşma kovaryatı |
| Natural Earth [@naturalearth] | 1:10m yollar, 1:50m ülkeler | {{manifest:datasets[dataset_id=covariates/ne_roads_10m].fetched_at_utc|date}} | Yol yoğunluğu, ülke sınırı |
| AWS Terrain Tiles [@terrain] | Terrarium, yakınlaştırma 7 | {{manifest:datasets[dataset_id=covariates/aws_terrain_tiles].fetched_at_utc|date}} | Yükselti ve eğim |
| BTK il bülteni [@btk] | 2020–2025 il istatistikleri | {{manifest:datasets[dataset_id=turkey/btk_il_bulteni].fetched_at_utc|date}} | Türkiye köprüsü (81 il) |
| GADM [@gadm] | Sürüm 4.1, il sınırları | {{manifest:datasets[dataset_id=boundaries/gadm41_tur_l1].fetched_at_utc|date}} | İl ataması |

Lisans matrisi (@REF:lisans@) türetilmiş ürünlerin lisansını belirler: Ookla'nın ticari olmayan ve aynı lisansla paylaşma koşulu en kısıtlayıcı koşuldur; diğer kaynaklar bu koşulla uyumludur.

**Tablo @TABLO:lisans@.** Lisans matrisi

| Kaynak | Lisans | Ticari kullanım | Aynı lisans şartı | Atıf | Projeyle uyum |
|---|---|---|---|---|---|
| Ookla Open Data | CC BY-NC-SA 4.0 | Hayır | Evet | Zorunlu | Belirleyici lisans |
| M-Lab NDT | CC0 1.0 (atıf istenir) | Evet | Hayır | İstenir | Uyumlu |
| WorldPop, GHSL | CC BY 4.0 | Evet | Hayır | Zorunlu | Uyumlu |
| Natural Earth | Kamu malı | Evet | Hayır | İstenir | Uyumlu |
| AWS Terrain Tiles | Çok kaynaklı, atıflı | Evet | Hayır | Zorunlu | Uyumlu |
| BTK il bülteni | Resmî kamu verisi | Kaynak gösterilerek | Hayır | Zorunlu | Uyumlu |
| GADM 4.1 | Akademik, ticari olmayan | Hayır | Hayır | Zorunlu | Uyumlu (NC) |
| H3, Spark, DuckDB, PyTorch | Apache 2.0, MIT, BSD | Evet | Hayır | Lisans metni | Uyumlu |

### 3.2 Erişim Kanıtı ve Ölçek

Ookla nesneleri her çalıştırmada `s3://ookla-open-data` kovasından anonim olarak listelenir ve yalnız sınır kutusuna düşen satırlar seçici okumayla (predicate push-down) alınır. {{manifest:totals.ookla_objects|int}} kaynak nesnenin toplam boyutu **{{manifest:totals.ookla_bytes_source|gb1}} GB**'tır; bronz katmana {{manifest:totals.ookla_rows_raw|int}} satır alınmıştır. Soyağacında (`results/data_manifest.json`) {{data.n_datasets|raw}} veri seti URI, ETag ya da SHA-256 özeti, çekim zamanı, kaynak boyutu ve satır sayısıyla kayıtlıdır. İndirilen {{eng:raw_data.n_files|int}} ham dosyanın ({{eng:raw_data.total_bytes|gb2}} GB) SHA-256 özetleri `results/raw_data_sha256.csv` dosyasındadır ve `make verify-data` ile çevrim dışı doğrulanır.

## 4. Yöntem ve Tasarım

Çözüm bronz, gümüş ve altın katmanlı bir veri hattıdır. Bronz katman kaynaktaki değiştirilmemiş kayıtları, gümüş katman kalite kapısından geçmiş ve H3 hücresine bağlanmış kayıtları, altın katman ise analiz tablolarını ve tek sonuç dosyasını (`results/metrics_summary.json`) tutar. Analiz yöntemleri şunlardır: Karo hızları WorldPop nüfusuyla ağırlıklandırılır; az testli karolar Empirical Bayes ile büzülür [@morris1983]; kır/kent sınıfı DEGURBA'nın ilk aşamasıyla belirlenir; güven aralıkları H3-r4 blokları üzerinde uzamsal blok bootstrap ile hesaplanır [@efron1993]. Seçim yanlılığı IPW, AIPW ve Heckman ile düzeltilir; ölçülmeyen hücrelerin hızı MLlib ağaç modelleri ve 5 kanallı bir PyTorch CNN ile tahmin edilir [@paszke2019].

Alternatifler ve sınırlılıkları şöyledir: Test ağırlıklı ortalama kentin lehine yanlı olduğu için yalnız karşılaştırma amacıyla raporlanmıştır. TÜİK'in idari kır/kent tanımı ızgara düzeyinde bulunmadığından DEGURBA kullanılmıştır. Rastgele çapraz doğrulama uzamsal sızıntı yarattığı için yalnız sızıntının büyüklüğünü göstermek için hesaplanmıştır. Bronz ve gümüş katman için birincil anahtarlı bir DuckDB tablosu ile Delta Lake [@armbrust2020] karşılaştırılmıştır: İkisi de koşullu MERGE yapar, ama Delta Lake her yüklemeyi işlem günlüğüne bir sürüm olarak yazar ve eski sürümün okunmasını (zaman yolculuğu) sağlar. Bu nedenle katmanlar Delta Lake tablosudur; DuckDB tablosu içeriğin bağımsız denetimi için tutulmuştur.

### 4.1 Sistem Mimarisi

Veri akışı kaynaklardan panoya yedi bileşenden geçer (@REF:mimari@). Kaynaklar anonim S3 ve HTTPS ile okunur ve ETag denetimli önbelleğe alınır; bronz katman bu nesneleri değiştirmeden, kaynak yolu, SHA-256 özeti ve ETag'iyle bir Delta Lake tablosuna ekler. Kalite kapısı her nesneyi {{eng:quality.n_rules|int}} kurala göre denetler ve kuralı çiğneyen satırları karantina tablosuna ayırır. Gümüş katman `(net_type, year_quarter, quadkey)` anahtarlı bir Delta Lake tablosudur ve koşullu MERGE ile yüklenir; aynı içerik denetim için DuckDB'de birincil anahtarlı bir tabloda, analiz için de `year_quarter × country_code` düzeninde bölümlenmiş Parquet'te tutulur. Altın katmanda Spark toplulaştırmaları, analiz tabloları ve metrikler bulunur. Analiz katmanı seçim yanlılığı modellerini, MLlib ve CNN modellerini çalıştırır; sunum katmanı ise Streamlit panosunu, raporu, açık veri setini ve lisans damgalarını üretir.

![@SEKIL:mimari@ Sistem mimarisi: kaynaktan panoya veri akışı, katmanlar ve araçlar](canva_assets/00_sistem_mimarisi.png)

### 4.2 Yöntem ve Araç Seçimi

Araç seçimi aynı iş yükünün üç motorla ölçülmesine dayanır: Ookla karolarını H3-r7 hücresine çeviren ve hücre-çeyrek düzeyinde ağırlıklı ortalama alan toplulaştırma, %1, %10 ve %100 veriyle pandas, DuckDB ve Spark'ta {{eng:bench.repeat|int}} kez koşturulmuştur (@REF:merdiven@). Ölçümler {{machine:cpu|raw}} işlemcili ({{machine:physical_cores|int}} fiziksel, {{machine:logical_cores|int}} mantıksal çekirdek), {{machine:ram_gib|1}} GiB bellekli ve SSD diskli bir dizüstü bilgisayarda yapılmıştır (Windows 11, Python {{machine:python|raw}}, Spark {{machine:spark|raw}} `local[*]`, DuckDB {{machine:duckdb|raw}}; `results/machine_spec.json`).

Sonuç seçimi belirlemiştir. %1 veride en hızlı motor pandas'tır; Spark'ın oturum açılışı ({{eng:bench.spark_session_start_s|1}} sn) ve görev planlaması küçük veride baskındır. %100 veride en hızlı motor DuckDB'dir ({{eng:bench.ladder.duckdb.100|1}} sn), ama süresi %1'den %100'e {{eng:bench.growth_1_to_100.duckdb|0}} kat artarken Spark'ta artış {{eng:bench.growth_1_to_100.spark|1}} kattır; yani Spark'ın sabit maliyeti büyük veride paylaştırılır ve aynı kod bir kümede değişmeden çalışır. Bu nedenle tek makinedeki seçici S3 okuma ve Delta tablolarının sorgulanması DuckDB'de, H3 toplulaştırması, MLlib modelleri ve DL çıkarımı Spark'ta, küçük analiz tabloları pandas'ta yapılmıştır. Üç motorun ve bütün Spark varyantlarının çıktıları satır satır aynıdır (en büyük göreli fark {{eng:bench.checks.pandas_vs_spark.max_rel_diff_speed|sci1}}).

## 5. Uygulama

Kod `src/` altında modüllere ayrılmıştır: `etl` (S3 okuyucu, M-Lab, WorldPop, kovaryatlar, bölümlü yazıcı), `spatial` (birleştirme, belirsizlik, eşitsizlik, yakınsama), `models` (seçim yanlılığı, MLlib, CNN, açıklanabilirlik), `turkey_bridge` (BTK, TR-DDI), `engineering` (kalite kapısı, Delta Lake ve MERGE, ölçümler, model kıyası, açık veri) ve `pipeline.py` (uçtan uca hat). Kurulum ve çalıştırma Ek A'dadır.

### 5.1 Kalite Kuralları ve Karantina

Kalite kapısı (`src/engineering/quality.py`) {{eng:quality.n_rules|int}} kuraldan oluşur. {{eng:quality.n_error_rules|int}} hata kuralı boş alanları, quadkey biçimini, anahtar tekilliğini, ağ türünü ve çeyrek aralığını, hız ve gecikmenin işaretini ve fiziksel üst sınırını, test ve cihaz sayılarının tutarlılığını ve karonun çalışma kutusunda olmasını denetler ve ihlal eden satırı karantinaya alır; {{eng:quality.n_warning_rules|int}} uyarı kuralı tek testli karoları, genişbant altı ve 1 Gbit/s üstü hızları ve olağan dışı gecikmeleri işaretler ama satırı tutar. Kurallar ve ihlal sayıları `outputs/tables/quality_rules.csv` dosyasındadır. Kapı S3 okuyucusuna bağlıdır; ihlal eden satırlar `data/processed/quarantine/` altına ihlal nedeniyle yazılır. {{eng:quality.n_objects|int}} nesnedeki {{eng:quality.n_rows|int}} satır {{eng:quality.seconds|1}} saniyede denetlenmiş, karantina oranı {{eng:quality.quarantine_rate|pct1}} çıkmıştır; kaynak temizdir ama kapının gerçekten çalıştığı 6.1'deki hata enjeksiyonuyla kanıtlanmıştır. Uyarılar arasında en sık olanı tek testli karolardır ({{eng:quality.single_test_share|pct1}}); bu satırlar silinmez, Empirical Bayes ile büzülür. Genişbant altı hızda {{csv:quality_rules.csv[kural=U02].ihlal|int}} karo vardır.

### 5.2 Delta Lake Katmanları ve İdempotent Yükleme

Bronz ve gümüş katman `deltalake` {{eng:delta.deltalake_version|raw}} (delta-rs) ile yazılan, ağ türü ve çeyreğe göre bölümlü Delta Lake tablolarıdır (`src/engineering/delta_lake.py`). Bronz tablo önbellekteki her Ookla nesnesini değiştirmeden ve soyağacı sütunlarıyla (kaynak yolu, SHA-256, ETag, çekim zamanı) ekler; SHA-256 özeti tabloda bulunan nesne yeniden eklenmez. Gümüş tablo bronz tablodan kalite kapısıyla üretilir ve `(net_type, year_quarter, quadkey)` anahtarlı, yalnız değişen satırları güncelleyen koşullu bir MERGE ile yüklenir:

```python
KEY = " AND ".join(f"t.{k} = s.{k}" for k in ("net_type", "year_quarter", "quadkey"))
CHANGED = " OR ".join(f"(t.{c} IS DISTINCT FROM s.{c})" for c in VALUE_COLS)
(DeltaTable(SILVER).merge(staging, predicate=KEY, source_alias="s", target_alias="t")
    .when_matched_update(updates={c: f"s.{c}" for c in VALUE_COLS}, predicate=CHANGED)
    .when_not_matched_insert_all().execute())
```

Bronz tabloya {{eng:delta.bronze_objects|int}} nesneden {{eng:delta.bronze_rows|int}} satır eklenmiş; aynı nesnelerle yeniden alım {{eng:delta.bronze_rerun_added|int}} satır eklemiş ve yeni sürüm yazmamıştır. Gümüş tabloya ilk MERGE {{eng:delta.silver_first_inserted|int}} satır eklemiş; aynı veriyle yeniden yükleme {{eng:delta.silver_rerun_inserted|int}} satır eklemiş, {{eng:delta.silver_rerun_updated|int}} satır güncellemiş, yeni sürüm yazmamış ve içerik özetini değiştirmemiştir (@REF:idempotent@). İçerik özeti satır karmalarının toplamıdır; XOR'dan farklı olarak yinelenen satırları da yakalar. Düzeltilmiş {{eng:delta.corrected_rows|int}} satır yalnız güncelleme olarak işlenmiş ve yalnız bu satırların bulunduğu {{eng:delta.corrected_files_rewritten|int}} dosya yeniden yazılmıştır. Zaman yolculuğuyla okunan {{eng:delta.time_travel_version|int}}. sürüm düzeltilmiş içeriği vermiş, sütun adı değişmiş bir nesne şema zorlamasıyla reddedilmiştir (sürümler: `outputs/tables/delta_history.csv`). Gümüş Delta tablosunun özeti DuckDB'deki birincil anahtarlı tablonunkiyle aynıdır. DuckDB deneyinde MERGE yerine yalnız ekleme yapan yükleme iki koşuda {{eng:idempotency.append_rows_after_two_loads|int}} satıra çıkmış, bölümlü Parquet yazımı ise yeniden yazıldığında bayt bayt aynı kalmıştır ({{eng:idempotency.parquet_files|int}} dosya).

**Tablo @TABLO:idempotent@.** Delta Lake bronz ve gümüş tablolarında idempotentlik deneyi; her adımda {{eng:delta.silver_rows|int}} satır (`outputs/tables/delta_lakehouse.csv`)

<!-- TABLE: delta_lakehouse.csv | adim,surum,eklenen,guncellenen,icerik_ozeti | int=surum,eklenen,guncellenen;headers=Adım,Sürüm,Eklenen,Güncellenen,İçerik özeti -->

### 5.3 Spark İş Yükü ve İyileştirme

Spark işi {{eng:bench.rows_100|int}} karonun quadkey'ini H3-r7 hücresine çevirir ve ağ türü, çeyrek ve hücre düzeyinde test ağırlıklı hızları toplar. İyileştirme dört adımda ölçülmüştür (@REF:spark@): (A) her satıra satır satır Python UDF, 200 karıştırma bölümü, AQE kapalı; (B) Arrow yığınlarıyla vektörel `pandas_udf`; (C) bölüm sayısının mantıksal çekirdek sayısına ({{machine:logical_cores|int}}) indirilmesi ve AQE; (D) H3 dönüşümünün yalnız ayrık karolara uygulanıp sonucun yayın (broadcast) birleştirmesiyle geri bağlanması. Fiziksel planlar `explain()` ile `outputs/spark/explain_once_A.txt` ve `explain_sonra_D.txt` dosyalarına yazılmıştır. A planında UDF her satıra `BatchEvalPython` ile uygulanır ve karıştırma 200 bölümlüdür (`hashpartitioning(…, 200)`). D planı `AdaptiveSparkPlan` altında önce ayrık quadkey'leri toplar, H3 dönüşümünü yalnız bunlara `ArrowEvalPython` ile uygular ve sonucu `BroadcastExchange` ile `BroadcastHashJoin` üzerinden ana tabloya bağlar; karıştırmalar {{machine:logical_cores|int}} bölümlüdür. Spark UI kayıtları (`spark_ui_kayitlari.json`) her varyantın görev sayısını, ekran görüntüleri (@REF:sparkui@) ise A ve D'nin SQL planlarını gösterir.

**Tablo @TABLO:spark@.** Spark iyileştirme adımları ({{eng:bench.repeat|int}} tekrar, %100 veri)

<!-- TABLE: spark_optimization.csv | varyant,kisa_ad,gorev_sayisi,medyan_sn,en_az_sn,en_cok_sn,hizlanma | nd=2;int=gorev_sayisi;headers=Varyant,Değişiklik,Görev,Medyan (sn),En az (sn),En çok (sn),Hızlanma (kat) -->

Ölçülen iyileştirme A'dan D'ye **{{eng:bench.spark_speedup_A_to_D|1}} kat**tır ({{eng:bench.spark_opt.A|1}} sn → {{eng:bench.spark_opt.D|1}} sn). Vektörel UDF (B) süreyi tek başına {{eng:bench.spark_speedup_A_to_B|1}} kat kısaltmıştır; bölüm sayısının azaltılması ve AQE (C) ise B'ye göre kazanç getirmemiştir (medyan {{eng:bench.spark_opt.C|1}} sn), yani karıştırma aşaması darboğaz değildir. Kazancın asıl kaynağı Python işçilerine giden iş miktarıdır: Windows'ta PySpark her Python görevi için yeni bir işçi süreci açar, bu nedenle UDF'li görev sayısı ve UDF'ye giden satır sayısı süreyi belirler. Karşı örnek X, ayrık karoları 200 bölüm ve kapalı AQE ile çalıştırır ve UDF'yi 200 göreve dağıttığı için {{eng:bench.spark_opt.X|1}} saniye sürer; yani aynı mantıksal iyileştirme, fiziksel planı yanlış ayarlandığında kazancı yok eder. Bütün varyantların çıktısı pandas sonucuyla aynıdır.

![@SEKIL:sparkui@ Spark UI'da SQL planları: (a) A, satır satır Python değerlendirmesi (BatchEvalPython); (b) D, ayrık karolarda Arrow ile değerlendirme ve yayın birleştirmesi](canva_assets/33_spark_ui_once_sonra.png)

### 5.4 DL Çıkarımının pandas_udf ile Dağıtılması

Eğitilmiş CNN, Spark'ta bir `pandas_udf` içinde çalıştırılır. Kovaryat yığını, model ağırlıkları ve ölçekleyici bir kez yayınlanır; her Python işçisi modeli ilk yığında belleğe kurar ve tek iş parçacığıyla tahmin eder (`_worker_predict`):

```python
bc = spark.sparkContext.broadcast(payload)   # kovaryat yığını, CNN ağırlıkları, ölçekleyici

@pandas_udf("double")
def cnn_predict(lon: pd.Series, lat: pd.Series) -> pd.Series:
    return pd.Series(_worker_predict(bc.value, lon.to_numpy(float), lat.to_numpy(float)))

pred = sdf.select("h3", cnn_predict("lon", "lat").alias("pred"))
```

{{eng:models.inference.rows|int}} Türkiye hücresi {{eng:models.inference.partitions|int}} bölümde tahmin edilmiştir; dağıtık çıkarım medyan {{eng:models.inference.spark_median_s|1}} saniye, tek süreçli çıkarım {{eng:models.inference.single_median_s|1}} saniye sürmüştür. Dağıtık tahminler hattın kaydettiği tahminlerle aynıdır (en büyük mutlak fark {{eng:models.inference.max_abs_diff_spark|sci1}}). Tek makinede dağıtık çıkarım daha uzun sürer: Her Python işçisi başlatılır, yayınlanan model her işçide yeniden kurulur ve işçi başına tek iş parçacığı kullanılır; tek süreç ise bütün çekirdekleri aynı modelle kullanır. pandas_udf'nin kazancı bu ölçekte hız değil, çıkarımın Spark hattının içinde ve düğüm sayısıyla yatay ölçeklenebilir biçimde yapılmasıdır (`outputs/tables/dl_inference_pandas_udf.csv`).

### 5.5 Karşılaşılan Sorunlar ve Çözümleri

- **S3 okuma hataları:** Uzun okumalar zaman aşımına uğruyordu; HTTP ve dış yeniden deneme ile ETag denetimli önbellek eklendi (6.1'de sınanmıştır).
- **Kimlik bilgisi gerektiren kaynaklar:** BigQuery yerine M-Lab'ın anahtarsız Statistics API'si, VIIRS gece ışığı yerine GHSL yapılaşma katmanı kullanıldı.
- **Windows'ta Spark yazımı:** Hadoop yardımcıları (winutils) olmadığından bölümlü yazım pyarrow ile, sıralı ve bayt bayt tekrarlanabilir biçimde yapıldı.
- **İlk Spark ölçümünün geçersizliği:** Başka yük altında alınan ilk ölçüm atıldı; ölçüm yük olmadan ve {{eng:bench.repeat|int}} tekrarla yinelendi (`results/experiment_log.jsonl`).
- **Spark yayın zaman aşımı:** Karşı örnek X'in yayın tablosu UDF'nin arkasında kurulduğu için bir koşuda Spark'ın varsayılan yayın zaman aşımı aşıldı; sınır yükseltildi. Duran koşular, bilgisayarın uykuya geçtiği bir koşu da dâhil, `docs/DENEY_GUNLUGU.md` dosyasında saatleriyle kayıtlıdır.
- **İçerik özeti:** XOR tabanlı özet yinelenen satırları göremediği için satır karmalarının toplamına geçildi ve testle güvenceye alındı.

## 6. Test, Deney ve Bulgular

Birim ve tümleşik testler `tests/` klasöründedir (`make test`); mühendislik testleri kalite kurallarını, hata enjeksiyonunu, MERGE idempotentliğini, Delta Lake sürümlerini ve şema zorlamasını, bayt bayt yeniden yazımı ve motorların eşitliğini sınar. Bu bölümdeki her tablo bir ölçüm dosyasından (`outputs/tables/`, `results/`) doldurulmuştur; ölçüm koşulları `results/bench/olcum_kosulari.csv` ve `results/experiment_log.jsonl` dosyalarındadır.

### 6.1 Hata Enjeksiyonu

Temiz bir örneklemden alınan satırlara {{eng:fault_injection.n_row_fault_types|int}} tür satır hatası (her birinden {{eng:fault_injection.rows_per_fault|int}} satır), bir şema kayması ve iki kez başarısız olan bir S3 okuması enjekte edilmiştir (@REF:hata@). Enjekte edilen {{eng:fault_injection.injected_rows|int}} hatalı satırın tamamı beklenen kuralla yakalanmış ({{eng:fault_injection.detection_rate|pct0}}), temiz satırlarda yanlış alarm {{eng:fault_injection.false_positives|int}} olmuştur. Şema kayması okuma aşamasında durdurulmuş, S3 hatası ise {{eng:fault_injection.s3_retry_attempts|int}}. denemede kurtarılmıştır.

**Tablo @TABLO:hata@.** Hata enjeksiyonu sonuçları (`outputs/tables/fault_injection.csv`)

<!-- TABLE: fault_injection.csv | hata_turu,beklenen_kural,enjekte,beklenen_kuralla_yakalanan,yakalama_orani | int=enjekte,beklenen_kuralla_yakalanan;pct=yakalama_orani;headers=Hata türü,Beklenen kural,Enjekte,Yakalanan,Yakalama oranı -->

### 6.2 Ölçek Merdiveni

@REF:merdiven@ üç motorun %1, %10 ve %100 verideki medyan sürelerini verir. Pandas ve DuckDB'nin süresi veriyle birlikte belirgin biçimde artarken Spark'ın süresi %1 veride bile birkaç saniyedir: Bu, dağıtık motorun sabit maliyetidir. Tek makinede %100 veride en çok satırı saniyede DuckDB işler.

**Tablo @TABLO:merdiven@.** Ölçek merdiveni: medyan süre, saniye ({{eng:bench.repeat|int}} tekrar; %1, %10 ve %100 için {{csv:scale_ladder.csv[motor=duckdb,oran=0.01].satir|int}}, {{csv:scale_ladder.csv[motor=duckdb,oran=0.1].satir|int}} ve {{csv:scale_ladder.csv[motor=duckdb,oran=1.0].satir|int}} satır; `outputs/tables/scale_ladder.csv`)

| Motor | %1 | %10 | %100 | Artış, %1→%100 (kat) | Satır/sn (%100) |
|---|---|---|---|---|---|
| pandas | {{csv:scale_ladder.csv[motor=pandas,oran=0.01].medyan_sn|2}} | {{csv:scale_ladder.csv[motor=pandas,oran=0.1].medyan_sn|2}} | {{csv:scale_ladder.csv[motor=pandas,oran=1.0].medyan_sn|2}} | {{eng:bench.growth_1_to_100.pandas|1}} | {{csv:scale_ladder.csv[motor=pandas,oran=1.0].satir_per_sn|int}} |
| DuckDB | {{csv:scale_ladder.csv[motor=duckdb,oran=0.01].medyan_sn|2}} | {{csv:scale_ladder.csv[motor=duckdb,oran=0.1].medyan_sn|2}} | {{csv:scale_ladder.csv[motor=duckdb,oran=1.0].medyan_sn|2}} | {{eng:bench.growth_1_to_100.duckdb|1}} | {{csv:scale_ladder.csv[motor=duckdb,oran=1.0].satir_per_sn|int}} |
| Spark | {{csv:scale_ladder.csv[motor=spark,oran=0.01].medyan_sn|2}} | {{csv:scale_ladder.csv[motor=spark,oran=0.1].medyan_sn|2}} | {{csv:scale_ladder.csv[motor=spark,oran=1.0].medyan_sn|2}} | {{eng:bench.growth_1_to_100.spark|1}} | {{csv:scale_ladder.csv[motor=spark,oran=1.0].satir_per_sn|int}} |

### 6.3 Kesin ve Yaklaşık Kıyası

Ölçeklenebilir algoritma olarak Spark'ın yaklaşık ayrık sayım (HyperLogLog++) ve yaklaşık yüzdelik (Greenwald–Khanna özeti) işlevleri kesin karşılıklarıyla tam veride karşılaştırılmıştır [@heule2013], [@greenwald2001]. Yaklaşık yöntemlerin kazancı doğruluk parametresine bağlıdır (@REF:yaklasik@): Yaklaşık yüzdelik, en yüksek doğrulukta bile kesin hesabın yarısından kısa sürede ve binde birin altında göreli hatayla sonuç verir; yaklaşık ayrık sayım ise varsayılan hassasiyette (rsd = 0,05) daha hızlıdır, ama hassasiyet 0,01'e çıkarıldığında bu veri boyutunda kesin sayımdan yavaştır. Raporlanan sonuçlarda kesin değerler kullanılmış, yaklaşık işlevler daha büyük veride keşif ve pano için önerilmiştir.

**Tablo @TABLO:yaklasik@.** Kesin ve yaklaşık hesaplama (`outputs/tables/exact_vs_approx.csv`)

<!-- TABLE: exact_vs_approx.csv | olcu,yontem,medyan_sn,en_buyuk_goreli_hata,ortalama_goreli_hata,kesine_gore_sure | nd=3;pct=en_buyuk_goreli_hata,ortalama_goreli_hata;headers=Ölçü,Yöntem,Medyan (sn),En büyük göreli hata,Ortalama göreli hata,Kesine göre süre -->

### 6.4 Araştırma Sorusunun Sonucu

**AS-1.** Sabit genişbantta Türkiye, raporlanan ülkeler arasında en düşük kır/kent oranına sahiptir (@REF:ulkefig@; raporlama için her sınıfta en az 50 nüfuslu karo ve 5 H3-r4 blok gerekir, komşu ülke değerleri sınır bölgelerine aittir). Türkiye'de {{run.quarters_cross_section.1|raw}} için oran **{{kf.rq1_tr_fixed_ratio_latest|2}}**'dir (%95 GA {{kf.rq1_tr_fixed_ratio_ci_low|2}}–{{kf.rq1_tr_fixed_ratio_ci_high|2}}; kırsal {{kf.rq1_tr_fixed_rural_mbps_latest|1}}, kentsel {{kf.rq1_tr_fixed_urban_mbps_latest|1}} Mbit/s). Test ağırlıklı naif oran {{rq1.tr[net_type=fixed,year_quarter=@LATEST@].naif_test_agirlikli_oran|2}} ile uçurumu küçük gösterir. 2019'dan bu yana mutlak hızlar kırda yılda {{kf.panel_tr_fixed_rural_cagr_pct|pc1}}, kentte yılda {{kf.panel_tr_fixed_urban_cagr_pct|pc1}} artmış, oran ise yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|pc1}} değişmiştir (HAC eğim testi p = {{kf.panel_tr_fixed_trend_p|p}}): Uçurum daralmamakta, açılmaktadır.

![@SEKIL:ulkefig@ Sabit ağda ülkelere göre kırsal ve kentsel hız ile kır/kent oranı ({{run.quarters_cross_section.1|raw}})](canva_assets/03_ulke_kir_kent_ucurumu_fixed.png)

**AS-2.** Ookla il medyanları M-Lab NDT'nin {{kf.rq2_ookla_over_ndt_ratio|2}} katıdır ({{kf.rq2_n_provinces|raw}} il). Aynı ekolojik yöntemle kır/kent oranı Ookla'da {{kf.rq2_ratio_ookla_ecological|2}} [{{kf.rq2_ookla_ratio_ci_low|2}}; {{kf.rq2_ookla_ratio_ci_high|2}}], NDT'de {{kf.rq2_ratio_ndt_ecological|2}} [{{kf.rq2_ndt_ratio_ci_low|2}}; {{kf.rq2_ndt_ratio_ci_high|2}}] çıkar. Aralıklar örtüştüğü için iki yöntemin oranları ayırt edilemez; ancak NDT'nin aralığı 1'i içerdiğinden uçurumun varlığı NDT ile tek başına kanıtlanamaz. Uçurumun büyüklüğü ölçüm yöntemine bağlıdır.

### 6.5 MLlib ve DL Kıyası

CNN, MLlib GBT ve MLlib rastgele orman aynı Türkiye H3-r8 hücrelerinde, CNN'in eğitiminde kullanılan H3-r4 blok GroupKFold bölmesinin aynısıyla değerlendirilmiştir; bölmenin aynı olduğu, kat büyüklükleri ve CNN'in kat başarımları yeniden hesaplanarak doğrulanmıştır. MLlib modelleri CNN'in gördüğü 5 kanalın yama özetlerinden türetilen {{eng:models.same_split.n_features|int}} öznitelikle eğitilmiş, katlar dışı tahminlerin %95 güven aralığı {{eng:models.same_split.n_blocks|int}} blok üzerinde {{eng:models.same_split.bootstrap|int}} tekrarlı blok bootstrap ile hesaplanmıştır (@REF:dlml@). Üç model de ortalama taban çizgisini belirgin biçimde geçer (CNN'in taban çizgisine göre R² kazancı {{eng:models.same_split.diff.Ortalama (taban çizgisi).r2_log.value|3}}, %95 GA [{{eng:models.same_split.diff.Ortalama (taban çizgisi).r2_log.low|3}}; {{eng:models.same_split.diff.Ortalama (taban çizgisi).r2_log.high|3}}]). CNN ile MLlib GBT ayırt edilemez: CNN − GBT R² farkı {{eng:models.same_split.diff.MLlib GBT.r2_log.value|3}}, %95 güven aralığı [{{eng:models.same_split.diff.MLlib GBT.r2_log.low|3}}; {{eng:models.same_split.diff.MLlib GBT.r2_log.high|3}}] sıfırı içerir. MLlib rastgele orman ise CNN'den küçük ama anlamlı biçimde iyidir (CNN − rastgele orman R² farkı {{eng:models.same_split.diff.MLlib rastgele orman.r2_log.value|3}}, %95 GA [{{eng:models.same_split.diff.MLlib rastgele orman.r2_log.low|3}}; {{eng:models.same_split.diff.MLlib rastgele orman.r2_log.high|3}}]). Bu veri boyutunda ve bu kovaryatlarla derin öğrenme, dağıtık ağaç modellerine üstünlük sağlamamıştır; aynı düzeydeki başarıma elle tasarlanmış özet öznitelikler olmadan, doğrudan kovaryat yamalarından ulaşmıştır.

**Tablo @TABLO:dlml@.** Aynı uzamsal bölmede MLlib ve DL kıyası ({{eng:models.same_split.n_cells|int}} hücre; farklar ve MAE `outputs/tables/dl_vs_mllib_same_split.csv` dosyasında)

<!-- TABLE: dl_vs_mllib_same_split.csv | yontem,deger,ga95 | nd=3;filter=olcu:R² (log hız)&yontem:CNN (derin öğrenme)|MLlib GBT|MLlib rastgele orman|Ortalama (taban çizgisi);range=ga95:ga95_alt:ga95_ust;headers=Yöntem,R² (log hız),%95 güven aralığı -->

### 6.6 Türkiye Köprüsü ve Alan Kayması

**Türkiye köprüsü.** Ookla Türkiye karoları BTK il bülteniyle birleştirilerek 81 il için Türkiye Dijital Uçurum Endeksi (TR-DDI, 0–100) hesaplanmıştır (@REF:trddi@). Endeks yalnız ölçülen performans göstergelerinden oluşur; BTK göstergeleri dış geçerlilik testi için dışarıda tutulmuştur. TR-DDI, fiber abone yoğunluğuyla beklenen yönde ilişkilidir (Spearman ρ = {{csv:turkey_btk_consistency_correlations.csv[btk_gosterge=fiber_abone_100].spearman_rho|2}}, p = {{csv:turkey_btk_consistency_correlations.csv[btk_gosterge=fiber_abone_100].spearman_p|p}}) ve uzamsal olarak kümelenir (Moran's I = {{kf.tr_ddi_moran_I|3}}, p = {{kf.tr_ddi_moran_p|p}}). Resmî altyapı göstergeleri iyi olduğu hâlde uçurumu yüksek iller ({{turkey.last_mile_provinces|raw}}) son kilometre darboğazına işaret eder.

![@SEKIL:trddi@ 81 ilde Türkiye Dijital Uçurum Endeksi (TR-DDI, 0–100; {{turkey.quarter|raw}})](canva_assets/12_tr_ddi_haritasi.png)

**Alan kayması.** Komşu ülkelerde eğitilen bir modelin Türkiye'ye aktarılıp aktarılamayacağı sınanmıştır [@quinonero2009]. Kaynak ({{eng:models.domain_shift.n_source|int}} komşu ülke hücresi) ve hedef ({{eng:models.domain_shift.n_target|int}} Türkiye hücresi) dağılımları ayırt edilebilir: Alan sınıflandırıcısının AUC değeri {{eng:models.domain_shift.domain_auc|3}}, en büyük kayma {{eng:models.domain_shift.max_psi_feature|raw}} değişkenindedir (PSI = {{eng:models.domain_shift.max_psi|2}}). Önem ağırlıklandırması [@shimodaira2000] etkin örneklemi kaynağın {{eng:models.domain_shift.importance_ess_share|pct1}} kadarına indirir. @REF:kayma@ dört aktarım düzenini Türkiye blokları üzerinde karşılaştırır. Yalnız komşu ülkelerde eğitilen model Türkiye'de R² = {{eng:models.domain_shift.ci.Yalnız komşu ülkeler.r2_log.value|3}} verir; yalnız Türkiye bloklarıyla eğitilen modele göre kayıp {{eng:models.domain_shift.diff.Yalnız komşu ülkeler.r2_log.value|3}} (%95 GA [{{eng:models.domain_shift.diff.Yalnız komşu ülkeler.r2_log.low|3}}; {{eng:models.domain_shift.diff.Yalnız komşu ülkeler.r2_log.high|3}}]) ve anlamlıdır. Önem ağırlıklandırması aktarımı iyileştirmemiş (R² = {{eng:models.domain_shift.ci.Yalnız komşu ülkeler, önem ağırlıklı.r2_log.value|3}}, %95 GA [{{eng:models.domain_shift.ci.Yalnız komşu ülkeler, önem ağırlıklı.r2_log.low|3}}; {{eng:models.domain_shift.ci.Yalnız komşu ülkeler, önem ağırlıklı.r2_log.high|3}}]), etkin örneklemin küçülmesiyle belirsizliği artırmıştır. Türkiye eğitim blokları eklendiğinde başarım yalnız Türkiye modelinin düzeyine döner (R² farkı {{eng:models.domain_shift.diff.Komşu ülkeler + Türkiye eğitim blokları.r2_log.value|4}}, %95 GA [{{eng:models.domain_shift.diff.Komşu ülkeler + Türkiye eğitim blokları.r2_log.low|4}}; {{eng:models.domain_shift.diff.Komşu ülkeler + Türkiye eğitim blokları.r2_log.high|4}}] sıfırı içerir). Komşu ülke verisi Türkiye'deki kör noktaları tek başına tahmin etmeye yetmez; Türkiye'den ölçüm gerekir.

**Tablo @TABLO:kayma@.** Komşu ülkelerden Türkiye'ye aktarım (GBT, R² log hız; `outputs/tables/domain_shift_transfer.csv`)

<!-- TABLE: domain_shift_transfer.csv | yontem,deger,ga95 | nd=3;filter=olcu:R² (log hız)&yontem:Yalnız Türkiye (blok CV)|Yalnız komşu ülkeler|Yalnız komşu ülkeler, önem ağırlıklı|Komşu ülkeler + Türkiye eğitim blokları;range=ga95:ga95_alt:ga95_ust;headers=Eğitim düzeni,R² (log hız),%95 güven aralığı -->

### 6.7 Çürütme Görevinin Sonucu

Testli hücre payı kırsalda {{kf.sel_observed_share_rural|pct1}}, kentte {{kf.sel_observed_share_urban|pct1}} olduğundan çürütme görevi şu soruyu sorar: Uçurum yalnız seçimden mi kaynaklanıyor? @REF:secim@ beş tahmini güven aralıklarıyla verir. Heckman tahmini ({{kf.sel_heckman_ratio|2}}) naif tahmine ({{kf.sel_naive_ratio|2}}) çok yakındır; gözlenen değişkenlere göre düzelten IPW ({{kf.sel_ipw_ratio|2}}) ve AIPW ({{kf.sel_aipw_ratio|2}}) uçurumu daha da büyük gösterir, çünkü testsiz kırsal hücreler daha seyrek nüfuslu ve daha az yapılaşmıştır. Duyarlılık analizine göre uçurumun kapanması için testsiz kırsal hücrelerin benzer testli hücrelerden {{kf.sens_tipping_multiplier|1}} kat hızlı olması gerekir. Hayal kırıklığı testi “yavaş bağlantısı olan daha çok test eder” mekanizmasını desteklemez (β = {{kf.frustration_beta|3}}). Uçurumun yalnız seçimden kaynaklandığı biçimindeki güçlü iddia bu veride çürütülmüştür.

**Tablo @TABLO:secim@.** Türkiye sabit genişbantta naif ve yanlılıktan arındırılmış kır/kent oranları ({{run.quarters_cross_section.1|raw}})

<!-- TABLE: selection_bias_TR_@LATEST@.csv | yontem,kirsal_mbps,kentsel_mbps,oran_kirsal_kentsel,oran_ci_low,oran_ci_high | nd=3;headers=Tahmin,Kırsal (Mbit/s),Kentsel (Mbit/s),Oran,GA alt,GA üst -->

<sub>Not: Hücre düzeyi geometrik ortalamalardır; 6.4'teki karo düzeyi oranla aynı ölçekte değildir.</sub>

### 6.8 Gösterge Paneli

Streamlit panosu (`app/dashboard.py`) bütün sonuçları çevrim dışı, yerel dosyalardan okur ve beş sekmede sunar: canlı S3 ve soyağacı, küresel sonuçlar ve yöntem farkı, seçim yanlılığı laboratuvarı, Türkiye köprüsü (81 il), modeller ve açıklanabilirlik. Pano `make dashboard` ile `http://localhost:8501` adresinde açılır; ayrıca hat etkileşimli bir H3 haritası ve TR-DDI panosu (HTML) üretir.

## 7. Tartışma ve Sınırlılıklar

Bulgular araştırma sorusunu yanıtlar (@REF:hipotez@): Türkiye'de kır/kent uçurumu vardır, seçim yanlılığı düzeltmelerine dayanıklıdır ve 2019'dan bu yana açılmaktadır; ancak büyüklüğü ölçüm yöntemine bağlıdır ve NDT ile tek başına kanıtlanamaz. Kovaryatlar hızdaki değişkenliğin ancak bir bölümünü açıklar; kalan kısım operatör, teknoloji ve paket gibi açık veride bulunmayan etkenlere bağlıdır.

**Tablo @TABLO:hipotez@.** Hipotezler, kanıtlar ve kararlar

| Hipotez | Kanıt | Karar |
|---|---|---|
| H1 Uçurum var | Oran {{kf.rq1_tr_fixed_ratio_latest|2}} [{{kf.rq1_tr_fixed_ratio_ci_low|2}}; {{kf.rq1_tr_fixed_ratio_ci_high|2}}] | Desteklendi |
| H2 Uçurum daralıyor | Oran yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|pc1}} (p = {{kf.panel_tr_fixed_trend_p|p}}) | Reddedildi: Uçurum açılıyor |
| H3 Yöntemden bağımsız | Ookla {{kf.rq2_ratio_ookla_ecological|2}}, NDT {{kf.rq2_ratio_ndt_ecological|2}}; NDT aralığı 1'i içerir | Kısmen |
| H4 Seçime dayanıklı | IPW {{kf.sel_ipw_ratio|2}}, AIPW {{kf.sel_aipw_ratio|2}}, Heckman {{kf.sel_heckman_ratio|2}}; devrilme çarpanı {{kf.sens_tipping_multiplier|1}} | Desteklendi |
| H5 Hayal kırıklığı | β = {{kf.frustration_beta|3}} (pozitif) | Reddedildi |
| H6 Dış geçerlilik | TR-DDI ile fiber abone/100: ρ = {{csv:turkey_btk_consistency_correlations.csv[btk_gosterge=fiber_abone_100].spearman_rho|2}} | Desteklendi |

**Geçerlilik tehditleri.** *Yapı:* Ookla karo ortalaması test yapanların ölçtüğü hızdır, erişilebilir hız değildir; DEGURBA sınıfı TÜİK'in idari tanımından farklılaşabilir. *İç:* Düzeltmeler gözlenen kovaryatlara ve Heckman'da dışlama kısıtına dayanır; sonuç bu yüzden üç düzeltme ile iki duyarlılık analizinin ortak yönüne dayandırılmıştır. *Dış:* Komşu ülke değerleri yalnız sınır bölgelerini temsil eder ve Türkiye'ye doğrudan aktarılamaz (6.6). *İstatistiksel sonuç:* Güven aralıkları uzamsal bloklarla hesaplanmıştır; il düzeyi oranlar ekolojik yanılgı riski taşır.

**Sınırlılıklar.** (1) Hat örneklem kipinde, Türkiye ve komşularının sınır kutusunda çalıştırılmıştır; küresel tam kip kodda hazırdır ama koşturulmamıştır. (2) NDT, GCP kimlik bilgisi olmadığından il düzeyinde birleştirilmiştir. (3) Ookla karoları tekil test değildir ve operatör bilgisi içermez. (4) Yapılaşma kanalı gece ışığı yerine GHSL, yol kanalı OSM yerine Natural Earth'tür. (5) Ölçümler tek makinede yapılmıştır; küme ölçeklenmesi ölçülmemiştir.

## 8. Etik, Hukuki ve Toplumsal Etki

### 8.1 KVKK Değerlendirmesi ve Uygulanan Önlem

6698 sayılı Kişisel Verilerin Korunması Kanunu açısından [@kvkk] proje kişisel veri işlemez: Ookla karoları yakınlaştırma düzeyi 16 karolarında (ekvatorda yaklaşık 610 m) toplulaştırılmış özetlerdir ve kullanıcı kimliği içermez. Yine de iki risk değerlendirilmiştir. (1) Az testli bir karo tek bir hanenin bağlantısını yansıtabilir; bu yüzden haritalarda H3 hücresi ve büzülmüş değerler kullanılmış, açık veri setinde {{eng:open_data.min_devices|int}} cihazdan az ölçümü olan hücreler gizlenmiştir (8.5). (2) M-Lab'ın test düzeyi tabloları istemci IP adresi içerir; proje yalnız toplulaştırılmış Statistics API histogramlarını kullandığı için bu risk doğmamıştır.

### 8.2 Lisans Uyumu

Ookla verisi CC BY-NC-SA 4.0 lisanslıdır; ticari olmayan kullanım koşulu nedeniyle Açık Tanım'a göre tam açık veri değildir. Lisans matrisi (@REF:lisans@) gereği projenin bütün türetilmiş ürünleri CC BY-NC-SA 4.0 ile yayımlanır. `license_guard` her türetilmiş dosyaya lisans damgası basar ve denetler (son denetimde {{license_audit.files|int}} dosyada {{license_audit.unstamped|int}} damgasız dosya). Ookla'nın istediği atıf metni Kaynaklar'daki [@ookla] künyesindedir.

### 8.3 SKA Etki Formu

Projenin SKA hedeflerine etkisi ölçülebilir bir gösterge önerisi üzerinden tanımlanmıştır (@REF:ska@).

**Tablo @TABLO:ska@.** SKA etki formu

| Alan | İçerik |
|---|---|
| Hedef | SKA 9.c (internete evrensel erişim) ve SKA 10.2 (herkesin kapsanması) |
| Önerilen gösterge | Nüfus ağırlıklı kırsal/kentsel sabit hız oranı ve ölçülmeyen nüfus payı (çeyreklik, il ve ülke düzeyinde) |
| Bugünkü değer (Türkiye) | Oran {{kf.rq1_tr_fixed_ratio_latest|2}} [{{kf.rq1_tr_fixed_ratio_ci_low|2}}; {{kf.rq1_tr_fixed_ratio_ci_high|2}}]; ölçümsüz hücrelerde yaşayan nüfus {{kf.blindspot_population|m1}} milyon ({{kf.blindspot_pop_share|pct1}}) |
| Eğilim | Oran yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|pc1}}; kırsal hız yılda {{kf.panel_tr_fixed_rural_cagr_pct|pc1}}, kentsel hız yılda {{kf.panel_tr_fixed_urban_cagr_pct|pc1}} |
| Kullanıcı | BTK ve genişbant yatırım programları; SKA ilerleme raporları |
| Beklenen etki | Yatırımın ortalama hız yerine oranı ve ölçülmeyen nüfusu izlemesi; son kilometre illerinin önceliklendirilmesi |
| Risk | Gösterge ölçüm yöntemine duyarlıdır; Ookla ve NDT birlikte raporlanmalıdır |

### 8.4 Model Kartı ve Alt Grup Sonuçları

Model kartı (`docs/MODEL_CARD.md`) [@mitchell2019] modellerin amacını, verisini, doğrulamasını ve sınırlılıklarını belgeler. Alt grup sonuçları kırsal tahminlerin daha belirsiz olduğunu gösterir: CNN'in R² değeri kırsalda {{csv:model_card_error_slices_CNN.csv[dilim=Kırsal].r2_log|3}}, kentte {{csv:model_card_error_slices_CNN.csv[dilim=Kentsel].r2_log|3}}'dir; log hız hatası (RMSE) tek testli hücrelerde en yüksektir ({{csv:model_card_error_slices_CNN.csv[dilim=1 test].rmse_log|2}}; on ve daha çok testli hücrelerde {{csv:model_card_error_slices_CNN.csv[dilim=10+ test].rmse_log|2}}). Bu nedenle tahminler ölçümün yerine geçmez; kör nokta haritasında tahmin ve ölçüm ayrı katmanlarda gösterilir.

### 8.5 Açık Türetilmiş Veri Seti

Türetilmiş veri seti `outputs/open_data/` altındadır: H3-r7 hız paneli ({{eng:open_data.h3_rows|int}} satır) ve 81 ilin dijital uçurum tablosu. Gizlilik için {{eng:open_data.min_devices|int}} cihazdan az ölçümü olan hücreler çıkarılmıştır; bu, satırların {{eng:open_data.suppressed_share|pct1}} kadarını ama testlerin yalnız {{eng:open_data.suppressed_tests_share|pct1}} kadarını etkiler. Metaveri schema.org Dataset ve W3C DCAT sözlükleriyle `metadata.jsonld` dosyasındadır [@dcat]; her dosyanın SHA-256 özeti, zaman kapsamı, lisansı ve dayandığı {{eng:open_data.sources|int}} kaynak bu dosyada kayıtlıdır.

## 9. Sonuç ve Gelecek Çalışmalar

Başarı ölçütlerinin dördü de karşılanmıştır. (1) Türkiye sabit genişbantta kırsal hız kentsel hızın {{kf.rq1_tr_fixed_ratio_latest|2}} katıdır; güven aralığı 1'i içermez ve üç seçim düzeltmesi de uçurumu kapatmaz. (2) Bütün modeller taban çizgisini yener ve DL ile MLlib farkı aynı bölmede %95 güven aralığıyla raporlanmıştır. (3) {{eng:quality.n_rules|int}} kalite kuralı, {{eng:fault_injection.detection_rate|pct0}} oranında yakalanan hata enjeksiyonları, sıfır değişiklikli yeniden yükleme, {{eng:bench.spark_speedup_A_to_D|1}} kat ölçülmüş Spark iyileştirmesi ve ölçek merdiveni elde edilmiştir. (4) Hat `make all` ile tek komutla çalışır, ortam `requirements.lock` ile sabitlenmiştir ve rapordaki her sayı bir sonuç dosyasından doldurulur.

Öğrenilenler şunlardır: Payda seçimi sonucu değiştirir; test ağırlıklı ortalama uçurumu küçük gösterir. Seçim yanlılığı düzeltmeleri bir yargıyı çürütmenin yanında güçlendirebilir de. İyileştirmenin kanıtı ancak tekrarlı ve başka yük olmadan yapılan ölçümdür; yanlış ayarlanmış fiziksel plan doğru bir mantıksal iyileştirmenin kazancını yok edebilir. Dağıtık araç her ölçekte hızlı değildir: Tek makinede Spark'ın sabit maliyeti baskındır, avantajı süresinin veriyle daha yavaş artmasıdır.

Gelecek çalışmalar: hattın Spark kümesinde ve BigQuery ile küresel ölçekte çalıştırılıp küme ölçeklenmesinin ölçülmesi; NDT testlerinin H3 hücresine bağlanması; kır/kent sınıfının TÜİK tanımıyla yeniden hesaplanması; operatör bilgisi içeren bir kaynakla mobil ağın incelenmesi.

## Kaynaklar

- [@itu2023] International Telecommunication Union, *Measuring Digital Development: Facts and Figures 2023*. Cenevre: ITU, 2023.
- [@un2015] Birleşmiş Milletler Genel Kurulu, “Transforming our world: The 2030 Agenda for Sustainable Development,” A/RES/70/1, 2015.
- [@feamster2020] N. Feamster ve J. Livingood, “Measuring internet speed: Current challenges and future recommendations,” *Commun. ACM*, c. 63, s. 12, ss. 72–80, 2020.
- [@bauer2010] S. Bauer, D. Clark ve W. Lehr, “Understanding broadband speed measurements,” *TPRC 2010*, 2010.
- [@eurostat2021] Eurostat, *Applying the Degree of Urbanisation: A Methodological Manual to Define Cities, Towns and Rural Areas for International Comparisons*. Lüksemburg: Publications Office of the European Union, 2021.
- [@tatem2017] A. J. Tatem, “WorldPop, open data for spatial demography,” *Sci. Data*, c. 4, 170004, 2017.
- [@pesaresi2024] M. Pesaresi vd., “Advances on the Global Human Settlement Layer by joint assessment of Earth Observation and population survey data,” *Int. J. Digit. Earth*, c. 17, s. 1, 2024.
- [@heckman1979] J. J. Heckman, “Sample selection bias as a specification error,” *Econometrica*, c. 47, s. 1, ss. 153–161, 1979.
- [@rosenbaum1983] P. R. Rosenbaum ve D. B. Rubin, “The central role of the propensity score in observational studies for causal effects,” *Biometrika*, c. 70, s. 1, ss. 41–55, 1983.
- [@robins1994] J. M. Robins, A. Rotnitzky ve L. P. Zhao, “Estimation of regression coefficients when some regressors are not always observed,” *J. Amer. Statist. Assoc.*, c. 89, s. 427, ss. 846–866, 1994.
- [@chernozhukov2018] V. Chernozhukov vd., “Double/debiased machine learning for treatment and structural parameters,” *Econom. J.*, c. 21, s. 1, ss. C1–C68, 2018.
- [@roberts2017] D. R. Roberts vd., “Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure,” *Ecography*, c. 40, s. 8, ss. 913–929, 2017.
- [@zaharia2016] M. Zaharia vd., “Apache Spark: A unified engine for big data processing,” *Commun. ACM*, c. 59, s. 11, ss. 56–65, 2016.
- [@meng2016] X. Meng vd., “MLlib: Machine learning in Apache Spark,” *J. Mach. Learn. Res.*, c. 17, s. 34, ss. 1–7, 2016.
- [@raasveldt2019] M. Raasveldt ve H. Mühleisen, “DuckDB: An embeddable analytical database,” *Proc. ACM SIGMOD*, ss. 1981–1984, 2019.
- [@armbrust2020] M. Armbrust vd., “Delta Lake: High-performance ACID table storage over cloud object stores,” *Proc. VLDB Endow.*, c. 13, s. 12, ss. 3411–3424, 2020.
- [@armbrust2021] M. Armbrust, A. Ghodsi, R. Xin ve M. Zaharia, “Lakehouse: A new generation of open platforms that unify data warehousing and advanced analytics,” *CIDR*, 2021.
- [@h3] Uber Technologies, “H3: A hexagonal hierarchical geospatial indexing system,” sürüm 4, 2018. [Çevrimiçi]. Erişim: https://h3geo.org. Lisans: Apache 2.0.
- [@gebru2021] T. Gebru vd., “Datasheets for datasets,” *Commun. ACM*, c. 64, s. 12, ss. 86–92, 2021.
- [@mitchell2019] M. Mitchell vd., “Model cards for model reporting,” *Proc. FAT\* '19*, ss. 220–229, 2019.
- [@wilkinson2016] M. D. Wilkinson vd., “The FAIR Guiding Principles for scientific data management and stewardship,” *Sci. Data*, c. 3, 160018, 2016.
- [@ookla] Ookla, “Speedtest by Ookla Global Fixed and Mobile Network Performance Maps,” {{panel.quarters.0|raw}}–{{panel.quarters.1|raw}}, 2026. [Çevrimiçi]. Erişim: s3://ookla-open-data (erişim tarihi: {{manifest:datasets[dataset_id=ookla/fixed/2026Q3].fetched_at_utc|date}}). Lisans: CC BY-NC-SA 4.0. Atıf: “Based on Şilan Pehlivan's analysis of Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps for {{panel.quarters.0|raw}}–{{panel.quarters.1|raw}}. Ookla trademarks used under license and reprinted with permission.”
- [@mlab] Measurement Lab, “NDT statistics (histogram_daily_stats),” 2024. [Çevrimiçi]. Erişim: https://statistics.measurementlab.net (erişim tarihi: {{manifest:datasets[dataset_id=mlab/ndt/statistics_api].fetched_at_utc|date}}). Lisans: CC0 1.0.
- [@worldpop] WorldPop, “Global 1km population, UN-adjusted, 2020,” 2020. [Çevrimiçi]. Erişim: https://data.worldpop.org (erişim tarihi: {{manifest:datasets[dataset_id=worldpop/TUR].fetched_at_utc|date}}). Lisans: CC BY 4.0.
- [@ghsl] European Commission, Joint Research Centre, “GHS-BUILT-S R2023A: GHS built-up surface grid, 2020, 30 arc-sec,” 2023. [Çevrimiçi]. Erişim: https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/ (erişim tarihi: {{manifest:datasets[dataset_id=covariates/ghsl_built_s_2020].fetched_at_utc|date}}). Lisans: CC BY 4.0.
- [@naturalearth] Natural Earth, “1:10m Cultural Vectors: Roads; 1:50m Admin 0 Countries,” sürüm 5. [Çevrimiçi]. Erişim: https://www.naturalearthdata.com (erişim tarihi: {{manifest:datasets[dataset_id=covariates/ne_roads_10m].fetched_at_utc|date}}). Lisans: kamu malı.
- [@terrain] Mapzen, “Terrain Tiles (terrarium),” AWS Open Data Registry. [Çevrimiçi]. Erişim: https://registry.opendata.aws/terrain-tiles/ (erişim tarihi: {{manifest:datasets[dataset_id=covariates/aws_terrain_tiles].fetched_at_utc|date}}). Lisans: çok kaynaklı, atıflı.
- [@btk] Bilgi Teknolojileri ve İletişim Kurumu, “Elektronik Haberleşme Sektörüne İlişkin İl Bazında Yıllık İstatistik Bülteni (2020–2025),” 2026. [Çevrimiçi]. Erişim: https://www.btk.gov.tr (erişim tarihi: {{manifest:datasets[dataset_id=turkey/btk_il_bulteni].fetched_at_utc|date}}). Lisans: resmî kamu verisi, kaynak gösterilerek.
- [@gadm] GADM, “GADM database of Global Administrative Areas,” sürüm 4.1, 2022. [Çevrimiçi]. Erişim: https://gadm.org (erişim tarihi: {{manifest:datasets[dataset_id=boundaries/gadm41_tur_l1].fetched_at_utc|date}}). Lisans: akademik ve ticari olmayan kullanım.
- [@morris1983] C. N. Morris, “Parametric empirical Bayes inference: Theory and applications,” *J. Amer. Statist. Assoc.*, c. 78, s. 381, ss. 47–55, 1983.
- [@efron1993] B. Efron ve R. J. Tibshirani, *An Introduction to the Bootstrap*. New York: Chapman & Hall, 1993.
- [@paszke2019] A. Paszke vd., “PyTorch: An imperative style, high-performance deep learning library,” *NeurIPS*, ss. 8024–8035, 2019.
- [@heule2013] S. Heule, M. Nunkesser ve A. Hall, “HyperLogLog in practice: Algorithmic engineering of a state of the art cardinality estimation algorithm,” *Proc. EDBT*, ss. 683–692, 2013.
- [@greenwald2001] M. Greenwald ve S. Khanna, “Space-efficient online computation of quantile summaries,” *Proc. ACM SIGMOD*, ss. 58–66, 2001.
- [@quinonero2009] J. Quiñonero-Candela, M. Sugiyama, A. Schwaighofer ve N. D. Lawrence, *Dataset Shift in Machine Learning*. Cambridge, MA: MIT Press, 2009.
- [@shimodaira2000] H. Shimodaira, “Improving predictive inference under covariate shift by weighting the log-likelihood function,” *J. Stat. Plan. Inference*, c. 90, s. 2, ss. 227–244, 2000.
- [@kvkk] “6698 sayılı Kişisel Verilerin Korunması Kanunu,” *Resmî Gazete*, s. 29677, 07.04.2016.
- [@dcat] W3C, “Data Catalog Vocabulary (DCAT), Version 3,” W3C Recommendation, 2024. [Çevrimiçi]. Erişim: https://www.w3.org/TR/vocab-dcat-3/.

## Ek A. Kurulum ve Çalıştırma

| Alan | İçerik |
|---|---|
| Kod klasörü | `src/` (hat ve modüller), `src/engineering/` (kalite, Delta Lake ve MERGE, ölçümler, model kıyası, açık veri), `app/` (pano), `scripts/` (teslimat), `tests/`, `config/`, `results/` (metrikler, soyağacı, ölçümler), `outputs/` (tablolar, şekiller, açık veri), `docs/` (künye, model kartı, öneri, plan ve risk belgesi, deney günlüğü), `GUNLUK.md` |
| Ortam | Python {{machine:python|raw}}; bağımlılıklar `requirements.txt`, sürümleri sabitlenmiş `requirements.lock`; Spark {{machine:spark|raw}} için Java 17 |
| Tek komut | `make all` (Windows'ta Makefile'daki komutlar sırayla); yalnız mühendislik kanıtları için `python -m src.engineering` |
| Veri indirme | Hat ilk adımlarında indirir (`src/etl/`, `src/pipeline.py`; S3 ve HTTPS, anahtarsız). Ham veri pakette değildir; {{eng:raw_data.n_files|int}} ham dosyanın SHA-256 özeti `results/raw_data_sha256.csv`, kaynak ETag'leri `results/data_manifest.json` içindedir; doğrulama `make verify-data` |
| Donanım ve süre | {{machine:cpu|raw}}, {{machine:logical_cores|int}} mantıksal çekirdek, {{machine:ram_gib|1}} GiB RAM, SSD; hat {{run.timings_s|sum0}} sn (`results/metrics_summary.json`); mühendislik adımlarının süreleri `results/engineering_summary.json` dosyasındadır |
| Gösterge paneli | `make dashboard` (ya da `streamlit run app/dashboard.py`), adres `http://localhost:8501`; çevrim dışı çalışır |

## Ek B. Yapay Zekâ Kullanım Beyanı

Projede yapay zekâ araçlarından yararlandım; kullandığım araçlar ve kullanım yerleri aşağıdadır. Rapordaki sayıların hiçbiri yapay zekâ tarafından yazılmamıştır; hepsi şablonla sonuç dosyalarından doldurulur.

| Araç ve sürüm | Nerede (dosya ya da bölüm) | Ne için | Nasıl doğruladım |
|---|---|---|---|
| Claude Code (Anthropic, Claude Opus 5.5) | `src/etl`, `src/spatial`, `src/models`, `src/turkey_bridge`, `src/pipeline.py` | Veri hattı ve analiz kodunun yazımı, hata ayıklama | Birim testleri (`tests/`), Spark ve pandas sonuçlarının çapraz doğrulanması, çıktıların kaynak dosyalarla karşılaştırılması |
| Claude Code (Anthropic, Claude Opus 5.5) | `src/engineering`, `tests/test_engineering.py`, `Makefile` | Kalite kapısı, Delta Lake tabloları ve MERGE, hata enjeksiyonu, ölçek merdiveni, Spark iyileştirmesi, model kıyası ve açık veri kodu | Hata enjeksiyonu testleri, motor sonuçlarının satır satır eşitliği, ölçümlerin tekrarlanması |
| Claude Code (Anthropic, Claude Opus 5.5) | Bu rapor, README, sunum planı, öneri ve plan belgeleri (`docs/`), `scripts/build_deliverables.py` | Metin taslağı, düzenleme ve şablona uygun Word çıktısı | Metni okuyup bulgularımla karşılaştırdım; sayılar şablonla dosyalardan doldurulur |
| ChatGPT (OpenAI) | Kod ve rapor | Kod yazımı, hata ayıklama ve rapor düzenleme | Kodu çalıştırarak ve çıktılarla karşılaştırarak |

## Ek C. Görev ve Kanıt Tablosu

Her görevin durumu ve kanıtın yeri aşağıdadır; dosya yolları 1-Kod klasörüne göredir.

| Kod | Görev | Durum | Kanıtın yeri |
|---|---|---|---|
| 1a | İndirme betiği ve ilk çalışma | Tam | `src/etl/`, `src/pipeline.py`; `results/data_manifest.json`, `results/raw_data_sha256.csv`; Bölüm 3.2 |
| 1b | Veri künyesi | Tam | Bölüm 3.1 (@REF:kunye@); `docs/DATASHEET.md` |
| 1c | Heilmeier soruları, sayısal ölçüt | Tam | `docs/ONERI_HEILMEIER.md` (sekiz Heilmeier sorusu; on sayısal ölçüt, eşikleri ve ölçülen değerleri); Bölüm 1.1–1.3 |
| 1d | Plan, risk ve KVKK ön riski | Tam | `docs/PLAN_RISK_KVKK.md` (iş paketlerinin planı ve gerçekleşmesi, risk kaydı, KVKK ön değerlendirmesi); Ek D, Bölüm 8.1 |
| 2a | Programatik ve kibar edinim | Tam | `src/etl/live_s3.py` (anonim S3, seçici okuma, ETag'li önbellek, yeniden deneme); Bölüm 3.2, 6.1 |
| 2b | Türkiye kaynağı | Tam | BTK il bülteni, GADM; `src/turkey_bridge/`; Bölüm 3.1, 6.6 |
| 2c | Lisans matrisi | Tam | Bölüm 3.1 (@REF:lisans@); `README.md`, `PROJECT_GUIDE.md` |
| 2d | Bronz ve gümüş katman (Delta) | Tam | `src/engineering/delta_lake.py` (Delta Lake bronz, gümüş ve karantina tabloları; MERGE, sürüm günlüğü, zaman yolculuğu, şema zorlaması), `outputs/tables/delta_lakehouse.csv`, `delta_history.csv`, `tests/test_engineering.py`; Bölüm 4.1, 5.2 |
| 2e | ≥12 kalite kuralı, karantina | Tam | `src/engineering/quality.py`, `outputs/tables/quality_rules.csv`; Bölüm 5.1 |
| 2f | Hata enjeksiyonu (en az 2) | Tam | `outputs/tables/fault_injection.csv`, `tests/test_engineering.py`; Bölüm 6.1 |
| 2g | İdempotentlik kanıtı | Tam | `outputs/tables/delta_lakehouse.csv`, `idempotency.csv`; Bölüm 5.2 |
| 2h | Mimari şema | Tam | @REF:mimari@, `outputs/figures/00_sistem_mimarisi.png`; Bölüm 4.1 |
| 2i | İlk ölçümler ve makine künyesi | Tam | `results/machine_spec.json`, `results/bench/olcum_kosulari.csv`; Bölüm 4.2 |
| 2j | Ölçüme dayalı araç seçimi | Tam | Bölüm 4.2, 6.2 (@REF:merdiven@) |
| 4a | Uçtan uca hat, tek komut | Tam | `Makefile` (`make all`), `src/pipeline.py`, `src/engineering/`; Ek A |
| 4b | explain() ve Spark UI kanıtı | Tam | `outputs/spark/explain_once_A.txt`, `explain_sonra_D.txt`, `spark_ui_kayitlari.json`, `outputs/screenshots/27–29`; Bölüm 5.3 |
| 4c | Ölçülmüş iyileştirme | Tam | `outputs/tables/spark_optimization.csv`; Bölüm 5.3 (@REF:spark@) |
| 4d | Ölçek merdiveni %1/%10/%100 | Tam | `outputs/tables/scale_ladder.csv`; Bölüm 6.2 |
| 4e | DL çıkarımı pandas_udf ile | Tam | `src/engineering/models.py`, `outputs/tables/dl_inference_pandas_udf.csv`; Bölüm 5.4 |
| 4f | MLlib modeli, doğru ayrım | Tam | `src/models/mllib_regressor.py`; uzamsal blok bölme; Bölüm 6.5 |
| 4g | DL kıyası, %95 güven aralığı | Tam | `outputs/tables/dl_vs_mllib_same_split.csv`; Bölüm 6.5 (@REF:dlml@) |
| 4h | Ölçeklenebilir algoritma | Tam | `outputs/tables/exact_vs_approx.csv`; Bölüm 6.3 |
| 4i | Türkiye köprüsü, alan kayması | Tam | `src/turkey_bridge/`, `outputs/tables/domain_shift_*.csv`; Bölüm 6.6 |
| 4j | Çürütme / kırılma görevi | Tam | `src/models/selection_bias.py`; Bölüm 6.7 |
| 4k | KVKK riski ve önlem | Tam | Bölüm 8.1; `outputs/open_data/README.md` |
| 4l | Açık türetilmiş veri, metaveri | Tam | `outputs/open_data/` (CSV, `metadata.jsonld`); Bölüm 8.5 |
| 4m | SKA etkisi, gösterge | Tam | Bölüm 8.3 (@REF:ska@) |
| 4n | Model kartı, alt gruplar | Tam | `docs/MODEL_CARD.md`; Bölüm 8.4 |
| 4o | Gösterge paneli | Tam | `app/dashboard.py`; Bölüm 6.8 |
| 4p | Rapor, README, YZ beyanı | Tam | Bu rapor, `README.md`, Ek B |
| 4q | Plan kıyası, düzenli günlük | Kısmi | Ek D, `docs/PLAN_RISK_KVKK.md`, `GUNLUK.md`; günlük çalışmanın yapıldığı {{eng:journal.n_weeks|int}} haftayı kapsar (istenen en az 5 hafta) |

## Ek D. Plan ve Gerçekleşme

K1 aşamasında yazılmış bir plan belgesi depoda bulunmadığından “Planlanan” sütununda dersin kilometre taşı tanımları yer alır; “Gerçekleşen” sütunundaki tarihler depo geçmişinden ve çalışma günlüğünden (`GUNLUK.md`) alınmıştır. İş paketlerine göre plan ve gerçekleşme, olasılık ve etkisiyle risk kaydı ve KVKK ön değerlendirmesi `docs/PLAN_RISK_KVKK.md` belgesindedir. Risk tablosunda proje sırasında karşılaşılan ve kodda kayıtlı riskler verilmiştir.

| Kilometre taşı | Planlanan (K1) | Gerçekleşen | Sapma ve nedeni |
|---|---|---|---|
| K1 · 15.11.2026 | Öneri, erişim kanıtı, plan | Depo 30.11.2026'da kuruldu; canlı Ookla, M-Lab ve BTK erişimi 01.12.2026 örneklem koşusunda, veri soyağacı 07.12.2026'da | Depo kaydı plandan sonra başlar; öneri belgesi 16.12.2026'da yazıldı (`docs/ONERI_HEILMEIER.md`) |
| K2 · 29.11.2026 | Bronz ve gümüş katman, kalite, ilk ölçümler | Bronz ve gümüş katman, H3 toplulaştırması 30.11–01.12.2026; kalite kapısı, karantina, MERGE, Delta Lake tabloları ve ölçek merdiveni 15.12.2026 | Kalite, tablo ve ölçüm katmanı K4 öncesine kaldı; gümüş katman önce DuckDB, sonra Delta Lake ile kuruldu |
| K3 · 08.12.2026 | Tek komutla hat, Spark işi, eğitilmiş DL modeli | `make all` hattı, Spark toplulaştırması, MLlib ve CNN 07.12.2026 canlı koşusunda | Zamanında; Spark iyileştirmesi ve pandas_udf çıkarımı 15.12.2026'da eklendi |
| K4 · 21.12.2026 17:00 | Proje paketi: kod, rapor, sunum; pano, model kartı, açık veri | Pano ve model kartı 07.12.2026; açık veri seti, mühendislik kanıtları ve şablona uygun rapor 15.12.2026 | Teslim tarihinden önce tamamlandı |

Riskler

| Risk (K1'de yazılan) | B planı | Ne oldu |
|---|---|---|
| M-Lab test düzeyi verisi için GCP kimlik bilgisi yok | Anahtarsız M-Lab Statistics API (il ve ülke histogramları) | B planı uygulandı; NDT oranı il düzeyinde ekolojik yöntemle hesaplandı |
| Gece ışığı (VIIRS) ve OSM yol verisi hesap ya da büyük indirme gerektirir | GHSL yapılaşma katmanı ve Natural Earth yolları | B planı uygulandı; kanallar raporda ve model kartında belirtildi |
| S3 okumalarında zaman aşımı ve bağlantı hataları | Yeniden deneme, ETag denetimli önbellek | 07.12.2026'da eklendi; hata enjeksiyonunda S3 hatası {{eng:fault_injection.s3_retry_attempts|int}}. denemede kurtarıldı |
| Windows'ta Spark'ın dosya yazamaması (winutils) | pyarrow ile bölümlü yazım | B planı uygulandı; yazım bayt bayt tekrarlanabilir |
| Delta Lake kitaplığının kurulamaması | DuckDB MERGE ile gümüş tablo | Önce B planı uygulandı; kitaplık kurulunca bronz ve gümüş katman Delta Lake'e taşındı, DuckDB tablosu denetim için tutuldu |
| Küresel tam kip için hesaplama kaynağı yok | Türkiye ve komşularıyla örneklem kipi | Tam kip kodu hazır, koşturulmadı |

## Ek E. Program Çıktıları

Bu ek şablondaki resmî metinle aynen korunur.

<!-- grudd_license: CC BY-NC-SA 4.0 -->
---
*Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: CC BY-NC-SA 4.0 - ticari olmayan, aynı lisansla paylaşım*
