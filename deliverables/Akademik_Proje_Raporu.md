<!-- KAPAK proje_adi: İnternet Hızında Kırsal-Kentsel Uçurum; proje_no: 92; ogrenci: Şilan PEHLİVAN; yazar: Şilan Pehlivan; ogrenci_no: 23080410017; teslim_tarihi: 21.12.2026; sunum_tarihi: 22.12.2026; teslim_paketi: BMU1417_23080410017_92.zip -->
<!-- Bu dosya scripts/build_deliverables.py ile hocanın rapor şablonuna (docs/templates/PROJE-RAPOR-SABLONU.docx) yerleştirilir.
     Başlıklar şablondakiyle birebir aynıdır; her sayı results/ ve outputs/tables/ dosyalarından doldurulur. -->

# İnternet Hızında Kırsal-Kentsel Uçurum

## Özet

Kırsal ve kentsel bölgeler arasındaki internet hızı farkı, Sürdürülebilir Kalkınma Amaçlarının evrensel erişim hedefi için temel bir göstergedir; ancak bu fark çoğunlukla yalnız test yapan kullanıcıların ortalamasıyla ölçülür. Bu çalışmada Türkiye ve sekiz komşu ülkeyi kapsayan bölgede Ookla açık hız testi karoları, Measurement Lab ölçümleri, WorldPop nüfus ızgarası ve il düzeyindeki resmî altyapı istatistikleri birleştirilmiştir. Bulut deposundan kimlik bilgisi olmadan okunan 62 kaynak dosyadan (15,7 gigabayt) alınan 3.858.348 satır 20 kurallı bir kalite kapısından ve Delta Lake tablolarına idempotent bir birleştirme yüklemesinden geçirilmiş, Spark işinde ölçülen iyileştirme süreyi 2,5 kat kısaltmıştır. Hızlar nüfusla ağırlıklandırılmış, belirsizlik uzamsal blok yeniden örneklemesiyle hesaplanmıştır. Türkiye'de sabit genişbantta kırsal hız kentsel hızın 0,31 katıdır (%95 güven aralığı 0,28–0,36). Kırsal hücrelerin yalnız %9,7 kadarında ölçüm bulunmasına karşın üç ayrı seçim yanlılığı düzeltmesi uçurumu kapatmamıştır; 2019'dan bu yana oran yılda %−8,2 değişmiştir. Aynı uzamsal bölmede değerlendirilen derin öğrenme modeli, dağıtık ağaç tabanlı modellere üstünlük sağlamamıştır. Sonuç olarak uçurum, ölçüm davranışından kaynaklanmayan gerçek ve büyüyen bir farktır; izleme ortalama hız yerine nüfus ağırlıklı kırsal hız ve ölçülmeyen nüfus payıyla yapılmalıdır.

Anahtar Kelimeler: dijital uçurum, internet hızı, kırsal-kentsel eşitsizlik, seçim yanlılığı, büyük veri

## 1. Giriş

İnternet erişimi eğitim, sağlık, kamu hizmeti ve iş için temel bir altyapıdır ve erişimin varlığı kadar hızı da önemlidir: Aynı ülkede kırsal ve kentsel bölgeler arasındaki hız farkı dijital hizmetlerden yararlanmada eşitsizliğe dönüşür [1]. Bu proje söz konusu farkı açık veriyle, payda olarak nüfusu kullanarak ve ölçüm davranışından kaynaklanan yanlılığa karşı sınayarak ölçer. Başarı, Türkiye için nüfus ağırlıklı kır/kent hız oranının %95 güven aralığıyla verilmesi ve oranın seçim yanlılığı düzeltmelerinden sonra aynı yönde kalıp kalmadığıyla ölçülür (1.3).

Projenin katalogdaki başlığı “İnternet Hızında Kırsal-Kentsel Uçurum”dur (proje 92). Proje, Sürdürülebilir Kalkınma Amacı 9'un 9.c alt hedefiyle (bilgi ve iletişim teknolojilerine erişimin artırılması, internete evrensel ve uygun fiyatlı erişim) ilişkilidir [2]; ölçülmeyen kırsal nüfus ayrıca SKA 10.2 alt hedefini (herkesin sosyal ve ekonomik hayata katılımı) ilgilendirir. Araştırma sorusu şudur: Kırsal ve kentsel bölgeler arasındaki internet hız uçurumu ülkelere göre nasıl değişiyor ve bu uçurum ölçüm yöntemine ve seçim yanlılığına dayanıklı mı?

### 1.1 Problem ve Motivasyon

Sorun, kırsalda yaşayan ve bağlantı hızı nedeniyle uzaktan eğitim, e-sağlık ya da e-devlet hizmetlerinden tam yararlanamayan nüfusun ve genişbant yatırımını planlayan kurumların (BTK, Ulaştırma ve Altyapı Bakanlığı) sorunudur. Resmî izleme bugün kapsama ve abonelik sayısı gibi göstergelere dayanır [1]; hız ise çoğunlukla hız testi hizmetlerinin test ağırlıklı ortalamalarıyla izlenir. Bu yaklaşımın iki zayıflığı vardır. Testler kentte yoğunlaştığı için test ağırlıklı ortalama kırsalı az temsil eder; hiç test yapılmayan yerlerin hızı ise bilinmez [3], [4]. “Kırsalda internet yavaş” yargısı bu nedenle yalnız ölçüm davranışının bir yansıması olabilir; proje bu olasılığı açıkça sınar.

### 1.2 Amaç ve Araştırma Sorusu

Amaç, kır/kent hız uçurumunu nüfus ağırlıklı, güven aralıklı ve yanlılığa dayanıklı biçimde ölçen, tek komutla yeniden üretilebilen bir büyük veri hattı kurmaktır. Araştırma sorusu üç alt soruya ayrılmıştır:

- **AS-1:** Uçurum ülkelere göre nasıl değişiyor ve 2019'dan bu yana daralıyor mu?
- **AS-2:** Kullanıcının başlattığı Ookla testleri ile farklı yöntemli M-Lab NDT ölçümleri aynı uçurumu veriyor mu?
- **Çürütme:** “Kırsalda internet yavaş” sonucu, test davranışındaki seçim yanlılığı düzeltildiğinde ortadan kalkıyor mu?

Sorular, her biri bir karar kuralıyla sınanan altı hipoteze çevrilmiştir (H1 uçurum var, H2 daralıyor, H3 yöntemden bağımsız, H4 seçime dayanıklı, H5 yavaş bağlantılı hücreler daha çok test eder, H6 resmî altyapı göstergeleriyle tutarlı); kararlar Tablo 11'de verilmiştir.

### 1.3 Kapsam ve Başarı Ölçütü

Kapsam Türkiye'yi tamamen, sekiz komşu ülkeyi ise sınır bölgeleriyle içeren bir sınır kutusudur. Ookla sabit ve mobil karoları 2019Q1–2026Q3 arasındaki 31 çeyrekte okunmuş, kesit analizi 2024Q1 ve 2026Q3 çeyreklerinde yapılmıştır. Başarı ölçütleri sayısal olarak tanımlanmıştır; Heilmeier soruları ile her ölçütün eşiği ve ölçülen değeri `docs/ONERI_HEILMEIER.md` belgesindedir:

1. **Analitik:** Türkiye sabit genişbant oranının %95 güven aralığı 1'i içermemeli ve oran üç seçim düzeltmesinin (IPW, AIPW, Heckman) üçünde de 1'in altında kalmalıdır.
2. **Model:** Kör nokta modelleri uzamsal blok doğrulamada ortalama taban çizgisini yenmeli, derin öğrenme ile MLlib farkı aynı bölmede %95 güven aralığıyla verilmelidir.
3. **Mühendislik:** En az 12 kalite kuralı ve karantina oranı, en az iki hata enjeksiyonunun yakalanması, yeniden yüklemede sıfır değişiklik, Spark işinde birden büyük ölçülmüş hızlanma ve %1/%10/%100 ölçek merdiveni.
4. **Tekrar üretilebilirlik:** Tek komut, sabitlenmiş ortam ve her sayının bir sonuç dosyasından gelmesi.

## 2. Arka Plan ve İlgili Çalışmalar

İnternet hızı ölçümü yönteme duyarlıdır: Ookla yakındaki sunucuya çoklu bağlantıyla erişim hattının tavanını ölçerken M-Lab NDT tek bağlantıyla uçtan uca yolu ölçer; bu nedenle iki kaynağın düzeyleri farklıdır ve tek bir test ortalaması politika göstergesi olarak yanıltıcı olabilir [3], [4]. Kır/kent ayrımında Avrupa Komisyonu ve BM'nin önerdiği kentleşme derecesi (DEGURBA) yöntemi nüfus ızgarasıyla uygulanır [5]; bu projede ızgara WorldPop [6], yapılaşma kanalı ise GHSL katmanıdır [7].

Ölçülmeyen birimler sorunu istatistikte seçim yanlılığı olarak bilinir. Heckman'ın iki aşamalı modeli gözlenmeyen seçimi bir dışlama kısıtıyla modeller [8]; eğilim skoru ağırlıklandırması gözlenen değişkenlere göre seçimi düzeltir [9]; çift sağlam AIPW tahmini ise iki modelden biri doğru olduğunda tutarlıdır ve çapraz uydurmayla birlikte kullanılır [10], [11]. Uzamsal veride rastgele çapraz doğrulama komşu hücreler arasında sızıntı yarattığından blok doğrulama önerilir [12].

Büyük veri tarafında Apache Spark dağıtık işleme ve MLlib ile makine öğrenmesi sağlar [13], [14]; DuckDB tek makinede sütun tabanlı analitik ve nesne deposundan seçici okuma yapar [15]; göl evi (lakehouse) yaklaşımı ise nesne deposundaki dosyalara ACID tablo işlemleri ekler [16], [17]. Konumlar H3 altıgen ızgarasında toplulaştırılır [18]. Belgelemede veri künyesi ve model kartı [19], [20], açık veri için FAIR ilkeleri [21] izlenmiştir.

Bu projeyi benzer çalışmalardan ayıran dört nokta vardır: (1) payda test değil nüfustur; (2) uçurum üç seçim düzeltmesi ve iki duyarlılık analiziyle sınanır; (3) Türkiye sonuçları BTK'nin il düzeyi altyapı istatistikleriyle karşılaştırılır; (4) hattın doğruluğu ve performansı kalite kapısı, idempotentlik, hata enjeksiyonu ve ölçek merdiveni ölçümleriyle kanıtlanır.

## 3. Veri, Gereksinimler ve Kaynaklar

**Gereksinimler.** İşlevsel gereksinimler şunlardır: açık verinin kimlik bilgisi olmadan programatik olarak çekilmesi, nüfus ağırlıklı ve güven aralıklı oranların hesaplanması, Türkiye için il katmanı ve sonuçların bir gösterge panelinde incelenebilmesi. İşlevsel olmayan gereksinimler ise tek bir dizüstü bilgisayarda çalışma (16 mantıksal çekirdek, 31,7 GiB bellek), tek komutla yeniden üretim, lisans uyumu ve her sayının bir sonuç dosyasına dayanmasıdır.

### 3.1 Veri Künyesi ve Lisans Matrisi

Dünya kaynakları Ookla, M-Lab, WorldPop, GHSL, Natural Earth ve AWS Terrain Tiles; Türkiye kaynakları BTK il bülteni ve GADM il sınırlarıdır (Tablo 1); tam künyeleri Kaynaklar bölümündedir.

**Tablo 1.** Veri künyesi: kaynak, sürüm, erişim tarihi ve kullanım

| Kaynak | Sürüm ve dönem | Erişim tarihi | Bu projedeki rolü |
|---|---|---|---|
| Ookla Open Data [22] | Çeyreklik karolar, 2019Q1–2026Q3 | 07.12.2026 | Sabit ve mobil hız (bronz katman) |
| M-Lab NDT [23] | Statistics API, 2024 günlük histogramlar | 07.12.2026 | Yöntem karşılaştırması (AS-2) |
| WorldPop [24] | 2020, 1 km, BM'ye uyarlanmış | 30.11.2026 | Nüfus ağırlığı, DEGURBA |
| GHSL [25] | R2023A, 2020 yapılaşmış alan | 30.11.2026 | Yapılaşma kovaryatı |
| Natural Earth [26] | 1:10m yollar, 1:50m ülkeler | 30.11.2026 | Yol yoğunluğu, ülke sınırı |
| AWS Terrain Tiles [27] | Terrarium, yakınlaştırma 7 | 30.11.2026 | Yükselti ve eğim |
| BTK il bülteni [28] | 2020–2025 il istatistikleri | 30.11.2026 | Türkiye köprüsü (81 il) |
| GADM [29] | Sürüm 4.1, il sınırları | 30.11.2026 | İl ataması |

Lisans matrisi (Tablo 2) türetilmiş ürünlerin lisansını belirler: Ookla'nın ticari olmayan ve aynı lisansla paylaşma koşulu en kısıtlayıcı koşuldur; diğer kaynaklar bu koşulla uyumludur.

**Tablo 2.** Lisans matrisi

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

Ookla nesneleri her çalıştırmada `s3://ookla-open-data` kovasından anonim olarak listelenir ve yalnız sınır kutusuna düşen satırlar seçici okumayla (predicate push-down) alınır. 62 kaynak nesnenin toplam boyutu **15,7 GB**'tır; bronz katmana 3.858.348 satır alınmıştır. Soyağacında (`results/data_manifest.json`) 78 veri seti URI, ETag ya da SHA-256 özeti, çekim zamanı, kaynak boyutu ve satır sayısıyla kayıtlıdır. İndirilen 261 ham dosyanın (0,34 GB) SHA-256 özetleri `results/raw_data_sha256.csv` dosyasındadır ve `make verify-data` ile çevrim dışı doğrulanır.

## 4. Yöntem ve Tasarım

Çözüm bronz, gümüş ve altın katmanlı bir veri hattıdır. Bronz katman kaynaktaki değiştirilmemiş kayıtları, gümüş katman kalite kapısından geçmiş ve H3 hücresine bağlanmış kayıtları, altın katman ise analiz tablolarını ve tek sonuç dosyasını (`results/metrics_summary.json`) tutar. Analiz yöntemleri şunlardır: Karo hızları WorldPop nüfusuyla ağırlıklandırılır; az testli karolar Empirical Bayes ile büzülür [30]; kır/kent sınıfı DEGURBA'nın ilk aşamasıyla belirlenir; güven aralıkları H3-r4 blokları üzerinde uzamsal blok bootstrap ile hesaplanır [31]. Seçim yanlılığı IPW, AIPW ve Heckman ile düzeltilir; ölçülmeyen hücrelerin hızı MLlib ağaç modelleri ve 5 kanallı bir PyTorch CNN ile tahmin edilir [32].

Alternatifler ve sınırlılıkları şöyledir: Test ağırlıklı ortalama kentin lehine yanlı olduğu için yalnız karşılaştırma amacıyla raporlanmıştır. TÜİK'in idari kır/kent tanımı ızgara düzeyinde bulunmadığından DEGURBA kullanılmıştır. Rastgele çapraz doğrulama uzamsal sızıntı yarattığı için yalnız sızıntının büyüklüğünü göstermek için hesaplanmıştır. Bronz ve gümüş katman için birincil anahtarlı bir DuckDB tablosu ile Delta Lake [16] karşılaştırılmıştır: İkisi de koşullu MERGE yapar, ama Delta Lake her yüklemeyi işlem günlüğüne bir sürüm olarak yazar ve eski sürümün okunmasını (zaman yolculuğu) sağlar. Bu nedenle katmanlar Delta Lake tablosudur; DuckDB tablosu içeriğin bağımsız denetimi için tutulmuştur.

### 4.1 Sistem Mimarisi

Veri akışı kaynaklardan panoya yedi bileşenden geçer (Şekil 1). Kaynaklar anonim S3 ve HTTPS ile okunur ve ETag denetimli önbelleğe alınır; bronz katman bu nesneleri değiştirmeden, kaynak yolu, SHA-256 özeti ve ETag'iyle bir Delta Lake tablosuna ekler. Kalite kapısı her nesneyi 20 kurala göre denetler ve kuralı çiğneyen satırları karantina tablosuna ayırır. Gümüş katman `(net_type, year_quarter, quadkey)` anahtarlı bir Delta Lake tablosudur ve koşullu MERGE ile yüklenir; aynı içerik denetim için DuckDB'de birincil anahtarlı bir tabloda, analiz için de `year_quarter × country_code` düzeninde bölümlenmiş Parquet'te tutulur. Altın katmanda Spark toplulaştırmaları, analiz tabloları ve metrikler bulunur. Analiz katmanı seçim yanlılığı modellerini, MLlib ve CNN modellerini çalıştırır; sunum katmanı ise Streamlit panosunu, raporu, açık veri setini ve lisans damgalarını üretir.

![Şekil 1. Sistem mimarisi: kaynaktan panoya veri akışı, katmanlar ve araçlar](canva_assets/00_sistem_mimarisi.png)

### 4.2 Yöntem ve Araç Seçimi

Araç seçimi aynı iş yükünün üç motorla ölçülmesine dayanır: Ookla karolarını H3-r7 hücresine çeviren ve hücre-çeyrek düzeyinde ağırlıklı ortalama alan toplulaştırma, %1, %10 ve %100 veriyle pandas, DuckDB ve Spark'ta 5 kez koşturulmuştur (Tablo 6). Ölçümler 12th Gen Intel(R) Core(TM) i5-12500H işlemcili (12 fiziksel, 16 mantıksal çekirdek), 31,7 GiB bellekli ve SSD diskli bir dizüstü bilgisayarda yapılmıştır (Windows 11, Python 3.13.7, Spark 4.2.0 `local[*]`, DuckDB 2.0.1; `results/machine_spec.json`).

Sonuç seçimi belirlemiştir. %1 veride en hızlı motor pandas'tır; Spark'ın oturum açılışı (10,0 sn) ve görev planlaması küçük veride baskındır. %100 veride en hızlı motor DuckDB'dir (2,6 sn), ama süresi %1'den %100'e 12 kat artarken Spark'ta artış 5,7 kattır; yani Spark'ın sabit maliyeti büyük veride paylaştırılır ve aynı kod bir kümede değişmeden çalışır. Bu nedenle tek makinedeki seçici S3 okuma ve Delta tablolarının sorgulanması DuckDB'de, H3 toplulaştırması, MLlib modelleri ve DL çıkarımı Spark'ta, küçük analiz tabloları pandas'ta yapılmıştır. Üç motorun ve bütün Spark varyantlarının çıktıları satır satır aynıdır (en büyük göreli fark 2,8 × 10⁻¹⁵).

## 5. Uygulama

Kod `src/` altında modüllere ayrılmıştır: `etl` (S3 okuyucu, M-Lab, WorldPop, kovaryatlar, bölümlü yazıcı), `spatial` (birleştirme, belirsizlik, eşitsizlik, yakınsama), `models` (seçim yanlılığı, MLlib, CNN, açıklanabilirlik), `turkey_bridge` (BTK, TR-DDI), `engineering` (kalite kapısı, Delta Lake ve MERGE, ölçümler, model kıyası, açık veri) ve `pipeline.py` (uçtan uca hat). Kurulum ve çalıştırma Ek A'dadır.

### 5.1 Kalite Kuralları ve Karantina

Kalite kapısı (`src/engineering/quality.py`) 20 kuraldan oluşur. 15 hata kuralı boş alanları, quadkey biçimini, anahtar tekilliğini, ağ türünü ve çeyrek aralığını, hız ve gecikmenin işaretini ve fiziksel üst sınırını, test ve cihaz sayılarının tutarlılığını ve karonun çalışma kutusunda olmasını denetler ve ihlal eden satırı karantinaya alır; 5 uyarı kuralı tek testli karoları, genişbant altı ve 1 Gbit/s üstü hızları ve olağan dışı gecikmeleri işaretler ama satırı tutar. Kurallar ve ihlal sayıları `outputs/tables/quality_rules.csv` dosyasındadır. Kapı S3 okuyucusuna bağlıdır; ihlal eden satırlar `data/processed/quarantine/` altına ihlal nedeniyle yazılır. 62 nesnedeki 3.858.348 satır 9,3 saniyede denetlenmiş, karantina oranı %0,0 çıkmıştır; kaynak temizdir ama kapının gerçekten çalıştığı 6.1'deki hata enjeksiyonuyla kanıtlanmıştır. Uyarılar arasında en sık olanı tek testli karolardır (%33,4); bu satırlar silinmez, Empirical Bayes ile büzülür. Genişbant altı hızda 14.796 karo vardır.

### 5.2 Delta Lake Katmanları ve İdempotent Yükleme

Bronz ve gümüş katman `deltalake` 1.7.0 (delta-rs) ile yazılan, ağ türü ve çeyreğe göre bölümlü Delta Lake tablolarıdır (`src/engineering/delta_lake.py`). Bronz tablo önbellekteki her Ookla nesnesini değiştirmeden ve soyağacı sütunlarıyla (kaynak yolu, SHA-256, ETag, çekim zamanı) ekler; SHA-256 özeti tabloda bulunan nesne yeniden eklenmez. Gümüş tablo bronz tablodan kalite kapısıyla üretilir ve `(net_type, year_quarter, quadkey)` anahtarlı, yalnız değişen satırları güncelleyen koşullu bir MERGE ile yüklenir:

```python
KEY = " AND ".join(f"t.{k} = s.{k}" for k in ("net_type", "year_quarter", "quadkey"))
CHANGED = " OR ".join(f"(t.{c} IS DISTINCT FROM s.{c})" for c in VALUE_COLS)
(DeltaTable(SILVER).merge(staging, predicate=KEY, source_alias="s", target_alias="t")
    .when_matched_update(updates={c: f"s.{c}" for c in VALUE_COLS}, predicate=CHANGED)
    .when_not_matched_insert_all().execute())
```

Bronz tabloya 62 nesneden 3.858.348 satır eklenmiş; aynı nesnelerle yeniden alım 0 satır eklemiş ve yeni sürüm yazmamıştır. Gümüş tabloya ilk MERGE 3.858.348 satır eklemiş; aynı veriyle yeniden yükleme 0 satır eklemiş, 0 satır güncellemiş, yeni sürüm yazmamış ve içerik özetini değiştirmemiştir (Tablo 3). İçerik özeti satır karmalarının toplamıdır; XOR'dan farklı olarak yinelenen satırları da yakalar. Düzeltilmiş 100 satır yalnız güncelleme olarak işlenmiş ve yalnız bu satırların bulunduğu 50 dosya yeniden yazılmıştır. Zaman yolculuğuyla okunan 2. sürüm düzeltilmiş içeriği vermiş, sütun adı değişmiş bir nesne şema zorlamasıyla reddedilmiştir (sürümler: `outputs/tables/delta_history.csv`). Gümüş Delta tablosunun özeti DuckDB'deki birincil anahtarlı tablonunkiyle aynıdır. DuckDB deneyinde MERGE yerine yalnız ekleme yapan yükleme iki koşuda 7.716.696 satıra çıkmış, bölümlü Parquet yazımı ise yeniden yazıldığında bayt bayt aynı kalmıştır (62 dosya).

**Tablo 3.** Delta Lake bronz ve gümüş tablolarında idempotentlik deneyi; her adımda 3.858.348 satır (`outputs/tables/delta_lakehouse.csv`)

| Adım | Sürüm | Eklenen | Güncellenen | İçerik özeti |
|---|---|---|---|---|
| 1. Bronz: ilk alım (62 nesne, ekleme) | 0 | 3.858.348 | 0 | 3cab05c176afff21 |
| 2. Bronz: aynı nesnelerle yeniden alım | 0 | 0 | 0 | 3cab05c176afff21 |
| 3. Gümüş: ilk yükleme (MERGE) | 1 | 3.858.348 | 0 | ed5333023f0c602e |
| 4. Gümüş: aynı veriyle yeniden yükleme (MERGE) | 1 | 0 | 0 | ed5333023f0c602e |
| 5. Gümüş: düzeltilmiş nesne (100 satır değişti, MERGE) | 2 | 0 | 100 | 2ec691779476981c |
| 6. Gümüş: özgün değerlere dönüş (MERGE) | 3 | 0 | 100 | ed5333023f0c602e |
| 7. Zaman yolculuğu: sürüm 2 okundu | 2 | 0 | 0 | 2ec691779476981c |
| 8. Şema zorlaması: sütun adı değişmiş nesne reddedildi | 0 | 0 | 0 | 3cab05c176afff21 |
| 9. Denetim: DuckDB gümüş tablosu (lakehouse adımı) | – | 0 | 0 | ed5333023f0c602e |

### 5.3 Spark İş Yükü ve İyileştirme

Spark işi 3.858.348 karonun quadkey'ini H3-r7 hücresine çevirir ve ağ türü, çeyrek ve hücre düzeyinde test ağırlıklı hızları toplar. İyileştirme dört adımda ölçülmüştür (Tablo 4): (A) her satıra satır satır Python UDF, 200 karıştırma bölümü, AQE kapalı; (B) Arrow yığınlarıyla vektörel `pandas_udf`; (C) bölüm sayısının mantıksal çekirdek sayısına (16) indirilmesi ve AQE; (D) H3 dönüşümünün yalnız ayrık karolara uygulanıp sonucun yayın (broadcast) birleştirmesiyle geri bağlanması. Fiziksel planlar `explain()` ile `outputs/spark/explain_once_A.txt` ve `explain_sonra_D.txt` dosyalarına yazılmıştır. A planında UDF her satıra `BatchEvalPython` ile uygulanır ve karıştırma 200 bölümlüdür (`hashpartitioning(…, 200)`). D planı `AdaptiveSparkPlan` altında önce ayrık quadkey'leri toplar, H3 dönüşümünü yalnız bunlara `ArrowEvalPython` ile uygular ve sonucu `BroadcastExchange` ile `BroadcastHashJoin` üzerinden ana tabloya bağlar; karıştırmalar 16 bölümlüdür. Spark UI kayıtları (`spark_ui_kayitlari.json`) her varyantın görev sayısını, ekran görüntüleri (Şekil 2) ise A ve D'nin SQL planlarını gösterir.

**Tablo 4.** Spark iyileştirme adımları (5 tekrar, %100 veri)

| Varyant | Değişiklik | Görev | Medyan (sn) | En az (sn) | En çok (sn) | Hızlanma (kat) |
|---|---|---|---|---|---|---|
| A | satır UDF, 200 bölüm | 217 | 36,95 | 25,48 | 42,42 | 1,00 |
| B | + pandas_udf | 217 | 21,20 | 20,76 | 26,61 | 1,74 |
| C | + 16 bölüm, AQE | 49 | 30,94 | 20,04 | 35,96 | 1,19 |
| D | + ayrık karo, yayın | 92 | 15,04 | 14,99 | 15,44 | 2,46 |
| X | ayrık karo, 200 bölüm | 433 | 301,43 | 301,43 | 301,43 | 0,12 |

Ölçülen iyileştirme A'dan D'ye **2,5 kat**tır (36,9 sn → 15,0 sn). Vektörel UDF (B) süreyi tek başına 1,7 kat kısaltmıştır; bölüm sayısının azaltılması ve AQE (C) ise B'ye göre kazanç getirmemiştir (medyan 30,9 sn), yani karıştırma aşaması darboğaz değildir. Kazancın asıl kaynağı Python işçilerine giden iş miktarıdır: Windows'ta PySpark her Python görevi için yeni bir işçi süreci açar, bu nedenle UDF'li görev sayısı ve UDF'ye giden satır sayısı süreyi belirler. Karşı örnek X, ayrık karoları 200 bölüm ve kapalı AQE ile çalıştırır ve UDF'yi 200 göreve dağıttığı için 301,4 saniye sürer; yani aynı mantıksal iyileştirme, fiziksel planı yanlış ayarlandığında kazancı yok eder. Bütün varyantların çıktısı pandas sonucuyla aynıdır.

![Şekil 2. Spark UI'da SQL planları: (a) A, satır satır Python değerlendirmesi (BatchEvalPython); (b) D, ayrık karolarda Arrow ile değerlendirme ve yayın birleştirmesi](canva_assets/33_spark_ui_once_sonra.png)

### 5.4 DL Çıkarımının pandas_udf ile Dağıtılması

Eğitilmiş CNN, Spark'ta bir `pandas_udf` içinde çalıştırılır. Kovaryat yığını, model ağırlıkları ve ölçekleyici bir kez yayınlanır; her Python işçisi modeli ilk yığında belleğe kurar ve tek iş parçacığıyla tahmin eder (`_worker_predict`):

```python
bc = spark.sparkContext.broadcast(payload)   # kovaryat yığını, CNN ağırlıkları, ölçekleyici

@pandas_udf("double")
def cnn_predict(lon: pd.Series, lat: pd.Series) -> pd.Series:
    return pd.Series(_worker_predict(bc.value, lon.to_numpy(float), lat.to_numpy(float)))

pred = sdf.select("h3", cnn_predict("lon", "lat").alias("pred"))
```

280.142 Türkiye hücresi 32 bölümde tahmin edilmiştir; dağıtık çıkarım medyan 59,4 saniye, tek süreçli çıkarım 10,1 saniye sürmüştür. Dağıtık tahminler hattın kaydettiği tahminlerle aynıdır (en büyük mutlak fark 2,4 × 10⁻⁷). Tek makinede dağıtık çıkarım daha uzun sürer: Her Python işçisi başlatılır, yayınlanan model her işçide yeniden kurulur ve işçi başına tek iş parçacığı kullanılır; tek süreç ise bütün çekirdekleri aynı modelle kullanır. pandas_udf'nin kazancı bu ölçekte hız değil, çıkarımın Spark hattının içinde ve düğüm sayısıyla yatay ölçeklenebilir biçimde yapılmasıdır (`outputs/tables/dl_inference_pandas_udf.csv`).

### 5.5 Karşılaşılan Sorunlar ve Çözümleri

- **S3 okuma hataları:** Uzun okumalar zaman aşımına uğruyordu; HTTP ve dış yeniden deneme ile ETag denetimli önbellek eklendi (6.1'de sınanmıştır).
- **Kimlik bilgisi gerektiren kaynaklar:** BigQuery yerine M-Lab'ın anahtarsız Statistics API'si, VIIRS gece ışığı yerine GHSL yapılaşma katmanı kullanıldı.
- **Windows'ta Spark yazımı:** Hadoop yardımcıları (winutils) olmadığından bölümlü yazım pyarrow ile, sıralı ve bayt bayt tekrarlanabilir biçimde yapıldı.
- **İlk Spark ölçümünün geçersizliği:** Başka yük altında alınan ilk ölçüm atıldı; ölçüm yük olmadan ve 5 tekrarla yinelendi (`results/experiment_log.jsonl`).
- **Spark yayın zaman aşımı:** Karşı örnek X'in yayın tablosu UDF'nin arkasında kurulduğu için bir koşuda Spark'ın varsayılan yayın zaman aşımı aşıldı; sınır yükseltildi. Duran koşular, bilgisayarın uykuya geçtiği bir koşu da dâhil, `docs/DENEY_GUNLUGU.md` dosyasında saatleriyle kayıtlıdır.
- **İçerik özeti:** XOR tabanlı özet yinelenen satırları göremediği için satır karmalarının toplamına geçildi ve testle güvenceye alındı.

## 6. Test, Deney ve Bulgular

Birim ve tümleşik testler `tests/` klasöründedir (`make test`); mühendislik testleri kalite kurallarını, hata enjeksiyonunu, MERGE idempotentliğini, Delta Lake sürümlerini ve şema zorlamasını, bayt bayt yeniden yazımı ve motorların eşitliğini sınar. Bu bölümdeki her tablo bir ölçüm dosyasından (`outputs/tables/`, `results/`) doldurulmuştur; ölçüm koşulları `results/bench/olcum_kosulari.csv` ve `results/experiment_log.jsonl` dosyalarındadır.

### 6.1 Hata Enjeksiyonu

Temiz bir örneklemden alınan satırlara 9 tür satır hatası (her birinden 200 satır), bir şema kayması ve iki kez başarısız olan bir S3 okuması enjekte edilmiştir (Tablo 5). Enjekte edilen 1.800 hatalı satırın tamamı beklenen kuralla yakalanmış (%100), temiz satırlarda yanlış alarm 0 olmuştur. Şema kayması okuma aşamasında durdurulmuş, S3 hatası ise 3. denemede kurtarılmıştır.

**Tablo 5.** Hata enjeksiyonu sonuçları (`outputs/tables/fault_injection.csv`)

| Hata türü | Beklenen kural | Enjekte | Yakalanan | Yakalama oranı |
|---|---|---|---|---|
| Negatif indirme hızı | Q07 | 200 | 200 | %100,0 |
| quadkey içinde geçersiz rakam | Q03 | 200 | 200 | %100,0 |
| Kısaltılmış quadkey | Q02 | 200 | 200 | %100,0 |
| Cihaz sayısı > test sayısı | Q12 | 200 | 200 | %100,0 |
| Eksik test sayısı | Q01 | 200 | 200 | %100,0 |
| Kutu dışında karo | Q15 | 200 | 200 | %100,0 |
| Gerçek dışı hız (50 Gbit/s) | Q13 | 200 | 200 | %100,0 |
| Geçersiz çeyrek (2031Q5) | Q06 | 200 | 200 | %100,0 |
| Yinelenen kayıt | Q04 | 200 | 200 | %100,0 |
| Şema kayması (sütun adı değişti) | Şema | 20.000 | 20.000 | %100,0 |
| S3 okuma hatası (2 kez) | Yeniden deneme | 2 | 2 | %100,0 |

### 6.2 Ölçek Merdiveni

Tablo 6 üç motorun %1, %10 ve %100 verideki medyan sürelerini verir. Pandas ve DuckDB'nin süresi veriyle birlikte belirgin biçimde artarken Spark'ın süresi %1 veride bile birkaç saniyedir: Bu, dağıtık motorun sabit maliyetidir. Tek makinede %100 veride en çok satırı saniyede DuckDB işler.

**Tablo 6.** Ölçek merdiveni: medyan süre, saniye (5 tekrar; %1, %10 ve %100 için 38.583, 385.835 ve 3.858.348 satır; `outputs/tables/scale_ladder.csv`)

| Motor | %1 | %10 | %100 | Artış, %1→%100 (kat) | Satır/sn (%100) |
|---|---|---|---|---|---|
| pandas | 0,14 | 0,88 | 4,55 | 31,4 | 847.989 |
| DuckDB | 0,22 | 0,67 | 2,65 | 12,2 | 1.456.530 |
| Spark | 3,13 | 4,55 | 17,85 | 5,7 | 216.190 |

### 6.3 Kesin ve Yaklaşık Kıyası

Ölçeklenebilir algoritma olarak Spark'ın yaklaşık ayrık sayım (HyperLogLog++) ve yaklaşık yüzdelik (Greenwald–Khanna özeti) işlevleri kesin karşılıklarıyla tam veride karşılaştırılmıştır [33], [34]. Yaklaşık yöntemlerin kazancı doğruluk parametresine bağlıdır (Tablo 7): Yaklaşık yüzdelik, en yüksek doğrulukta bile kesin hesabın yarısından kısa sürede ve binde birin altında göreli hatayla sonuç verir; yaklaşık ayrık sayım ise varsayılan hassasiyette (rsd = 0,05) daha hızlıdır, ama hassasiyet 0,01'e çıkarıldığında bu veri boyutunda kesin sayımdan yavaştır. Raporlanan sonuçlarda kesin değerler kullanılmış, yaklaşık işlevler daha büyük veride keşif ve pano için önerilmiştir.

**Tablo 7.** Kesin ve yaklaşık hesaplama (`outputs/tables/exact_vs_approx.csv`)

| Ölçü | Yöntem | Medyan (sn) | En büyük göreli hata | Ortalama göreli hata | Kesine göre süre |
|---|---|---|---|---|---|
| Hücre sayısı (count distinct) | Kesin | 0,782 | %0,0 | %0,0 | 1,000 |
| Hücre sayısı (count distinct) | approx_count_distinct, rsd = 0,05 | 0,289 | %9,7 | %3,4 | 0,370 |
| Hücre sayısı (count distinct) | approx_count_distinct, rsd = 0,01 | 1,562 | %1,5 | %0,4 | 1,997 |
| Medyan indirme hızı (percentile) | Kesin | 1,332 | %0,0 | %0,0 | 1,000 |
| Medyan indirme hızı (percentile) | percentile_approx, doğruluk = 100 | 0,510 | %3,1 | %1,2 | 0,383 |
| Medyan indirme hızı (percentile) | percentile_approx, doğruluk = 1.000 | 0,541 | %0,3 | %0,1 | 0,406 |
| Medyan indirme hızı (percentile) | percentile_approx, doğruluk = 10.000 | 0,555 | %0,1 | %0,0 | 0,417 |

### 6.4 Araştırma Sorusunun Sonucu

**AS-1.** Sabit genişbantta Türkiye, raporlanan ülkeler arasında en düşük kır/kent oranına sahiptir (Şekil 3; raporlama için her sınıfta en az 50 nüfuslu karo ve 5 H3-r4 blok gerekir, komşu ülke değerleri sınır bölgelerine aittir). Türkiye'de 2026Q3 için oran **0,31**'dir (%95 GA 0,28–0,36; kırsal 61,5, kentsel 198,8 Mbit/s). Test ağırlıklı naif oran 0,41 ile uçurumu küçük gösterir. 2019'dan bu yana mutlak hızlar kırda yılda %27,9, kentte yılda %37,0 artmış, oran ise yılda %−8,2 değişmiştir (HAC eğim testi p < 0,001): Uçurum daralmamakta, açılmaktadır.

![Şekil 3. Sabit ağda ülkelere göre kırsal ve kentsel hız ile kır/kent oranı (2026Q3)](canva_assets/03_ulke_kir_kent_ucurumu_fixed.png)

**AS-2.** Ookla il medyanları M-Lab NDT'nin 3,28 katıdır (73 il). Aynı ekolojik yöntemle kır/kent oranı Ookla'da 0,36 [0,21; 0,60], NDT'de 0,79 [0,49; 1,35] çıkar. Aralıklar örtüştüğü için iki yöntemin oranları ayırt edilemez; ancak NDT'nin aralığı 1'i içerdiğinden uçurumun varlığı NDT ile tek başına kanıtlanamaz. Uçurumun büyüklüğü ölçüm yöntemine bağlıdır.

### 6.5 MLlib ve DL Kıyası

CNN, MLlib GBT ve MLlib rastgele orman aynı Türkiye H3-r8 hücrelerinde, CNN'in eğitiminde kullanılan H3-r4 blok GroupKFold bölmesinin aynısıyla değerlendirilmiştir; bölmenin aynı olduğu, kat büyüklükleri ve CNN'in kat başarımları yeniden hesaplanarak doğrulanmıştır. MLlib modelleri CNN'in gördüğü 5 kanalın yama özetlerinden türetilen 20 öznitelikle eğitilmiş, katlar dışı tahminlerin %95 güven aralığı 474 blok üzerinde 1.000 tekrarlı blok bootstrap ile hesaplanmıştır (Tablo 8). Üç model de ortalama taban çizgisini belirgin biçimde geçer (CNN'in taban çizgisine göre R² kazancı 0,357, %95 GA [0,326; 0,391]). CNN ile MLlib GBT ayırt edilemez: CNN − GBT R² farkı 0,006, %95 güven aralığı [−0,003; 0,015] sıfırı içerir. MLlib rastgele orman ise CNN'den küçük ama anlamlı biçimde iyidir (CNN − rastgele orman R² farkı −0,010, %95 GA [−0,019; −0,001]). Bu veri boyutunda ve bu kovaryatlarla derin öğrenme, dağıtık ağaç modellerine üstünlük sağlamamıştır; aynı düzeydeki başarıma elle tasarlanmış özet öznitelikler olmadan, doğrudan kovaryat yamalarından ulaşmıştır.

**Tablo 8.** Aynı uzamsal bölmede MLlib ve DL kıyası (35.497 hücre; farklar ve MAE `outputs/tables/dl_vs_mllib_same_split.csv` dosyasında)

| Yöntem | R² (log hız) | %95 güven aralığı |
|---|---|---|
| CNN (derin öğrenme) | 0,268 | [0,224; 0,307] |
| MLlib GBT | 0,262 | [0,219; 0,301] |
| MLlib rastgele orman | 0,278 | [0,234; 0,318] |
| Ortalama (taban çizgisi) | −0,089 | [−0,142; −0,048] |

### 6.6 Türkiye Köprüsü ve Alan Kayması

**Türkiye köprüsü.** Ookla Türkiye karoları BTK il bülteniyle birleştirilerek 81 il için Türkiye Dijital Uçurum Endeksi (TR-DDI, 0–100) hesaplanmıştır (Şekil 4). Endeks yalnız ölçülen performans göstergelerinden oluşur; BTK göstergeleri dış geçerlilik testi için dışarıda tutulmuştur. TR-DDI, fiber abone yoğunluğuyla beklenen yönde ilişkilidir (Spearman ρ = −0,45, p < 0,001) ve uzamsal olarak kümelenir (Moran's I = 0,142, p = 0,034). Resmî altyapı göstergeleri iyi olduğu hâlde uçurumu yüksek iller (Artvin, Çanakkale, Erzincan, Kars, Niğde, Tunceli, Yozgat, Bayburt, Kırıkkale, Ardahan) son kilometre darboğazına işaret eder.

![Şekil 4. 81 ilde Türkiye Dijital Uçurum Endeksi (TR-DDI, 0–100; 2026Q3)](canva_assets/12_tr_ddi_haritasi.png)

**Alan kayması.** Komşu ülkelerde eğitilen bir modelin Türkiye'ye aktarılıp aktarılamayacağı sınanmıştır [35]. Kaynak (4.118 komşu ülke hücresi) ve hedef (18.131 Türkiye hücresi) dağılımları ayırt edilebilir: Alan sınıflandırıcısının AUC değeri 0,829, en büyük kayma yükselti (km) değişkenindedir (PSI = 0,27). Önem ağırlıklandırması [36] etkin örneklemi kaynağın %19,6 kadarına indirir. Tablo 9 dört aktarım düzenini Türkiye blokları üzerinde karşılaştırır. Yalnız komşu ülkelerde eğitilen model Türkiye'de R² = 0,047 verir; yalnız Türkiye bloklarıyla eğitilen modele göre kayıp 0,195 (%95 GA [0,172; 0,222]) ve anlamlıdır. Önem ağırlıklandırması aktarımı iyileştirmemiş (R² = 0,011, %95 GA [−0,030; 0,047]), etkin örneklemin küçülmesiyle belirsizliği artırmıştır. Türkiye eğitim blokları eklendiğinde başarım yalnız Türkiye modelinin düzeyine döner (R² farkı 0,0044, %95 GA [−0,0004; 0,0098] sıfırı içerir). Komşu ülke verisi Türkiye'deki kör noktaları tek başına tahmin etmeye yetmez; Türkiye'den ölçüm gerekir.

**Tablo 9.** Komşu ülkelerden Türkiye'ye aktarım (GBT, R² log hız; `outputs/tables/domain_shift_transfer.csv`)

| Eğitim düzeni | R² (log hız) | %95 güven aralığı |
|---|---|---|
| Yalnız Türkiye (blok CV) | 0,242 | [0,206; 0,279] |
| Yalnız komşu ülkeler | 0,047 | [0,017; 0,073] |
| Yalnız komşu ülkeler, önem ağırlıklı | 0,011 | [−0,030; 0,047] |
| Komşu ülkeler + Türkiye eğitim blokları | 0,238 | [0,202; 0,273] |

### 6.7 Çürütme Görevinin Sonucu

Testli hücre payı kırsalda %9,7, kentte %80,2 olduğundan çürütme görevi şu soruyu sorar: Uçurum yalnız seçimden mi kaynaklanıyor? Tablo 10 beş tahmini güven aralıklarıyla verir. Heckman tahmini (0,25) naif tahmine (0,25) çok yakındır; gözlenen değişkenlere göre düzelten IPW (0,22) ve AIPW (0,20) uçurumu daha da büyük gösterir, çünkü testsiz kırsal hücreler daha seyrek nüfuslu ve daha az yapılaşmıştır. Duyarlılık analizine göre uçurumun kapanması için testsiz kırsal hücrelerin benzer testli hücrelerden 11,1 kat hızlı olması gerekir. Hayal kırıklığı testi “yavaş bağlantısı olan daha çok test eder” mekanizmasını desteklemez (β = 0,070). Uçurumun yalnız seçimden kaynaklandığı biçimindeki güçlü iddia bu veride çürütülmüştür.

**Tablo 10.** Türkiye sabit genişbantta naif ve yanlılıktan arındırılmış kır/kent oranları (2026Q3)

| Tahmin | Kırsal (Mbit/s) | Kentsel (Mbit/s) | Oran | GA alt | GA üst |
|---|---|---|---|---|---|
| Naif (test ağırlıklı, testli hücreler) | 43,596 | 174,879 | 0,249 | 0,211 | 0,306 |
| Nüfus ağırlıklı (testli hücreler) | 29,841 | 139,745 | 0,214 | 0,176 | 0,274 |
| IPW (nüfus × 1/ê, gözlenenlere göre) | 26,185 | 121,161 | 0,216 | 0,177 | 0,262 |
| Heckman (tüm nüfuslu hücreler, E[y*∣X]) | 23,754 | 94,259 | 0,252 | 0,195 | 0,315 |
| AIPW (çift sağlam, uzamsal çapraz uydurma) | 26,745 | 134,489 | 0,199 | 0,165 | 0,254 |

<sub>Not: Hücre düzeyi geometrik ortalamalardır; 6.4'teki karo düzeyi oranla aynı ölçekte değildir.</sub>

### 6.8 Gösterge Paneli

Streamlit panosu (`app/dashboard.py`) bütün sonuçları çevrim dışı, yerel dosyalardan okur ve beş sekmede sunar: canlı S3 ve soyağacı, küresel sonuçlar ve yöntem farkı, seçim yanlılığı laboratuvarı, Türkiye köprüsü (81 il), modeller ve açıklanabilirlik. Pano `make dashboard` ile `http://localhost:8501` adresinde açılır; ayrıca hat etkileşimli bir H3 haritası ve TR-DDI panosu (HTML) üretir.

## 7. Tartışma ve Sınırlılıklar

Bulgular araştırma sorusunu yanıtlar (Tablo 11): Türkiye'de kır/kent uçurumu vardır, seçim yanlılığı düzeltmelerine dayanıklıdır ve 2019'dan bu yana açılmaktadır; ancak büyüklüğü ölçüm yöntemine bağlıdır ve NDT ile tek başına kanıtlanamaz. Kovaryatlar hızdaki değişkenliğin ancak bir bölümünü açıklar; kalan kısım operatör, teknoloji ve paket gibi açık veride bulunmayan etkenlere bağlıdır.

**Tablo 11.** Hipotezler, kanıtlar ve kararlar

| Hipotez | Kanıt | Karar |
|---|---|---|
| H1 Uçurum var | Oran 0,31 [0,28; 0,36] | Desteklendi |
| H2 Uçurum daralıyor | Oran yılda %−8,2 (p < 0,001) | Reddedildi: Uçurum açılıyor |
| H3 Yöntemden bağımsız | Ookla 0,36, NDT 0,79; NDT aralığı 1'i içerir | Kısmen |
| H4 Seçime dayanıklı | IPW 0,22, AIPW 0,20, Heckman 0,25; devrilme çarpanı 11,1 | Desteklendi |
| H5 Hayal kırıklığı | β = 0,070 (pozitif) | Reddedildi |
| H6 Dış geçerlilik | TR-DDI ile fiber abone/100: ρ = −0,45 | Desteklendi |

**Geçerlilik tehditleri.** *Yapı:* Ookla karo ortalaması test yapanların ölçtüğü hızdır, erişilebilir hız değildir; DEGURBA sınıfı TÜİK'in idari tanımından farklılaşabilir. *İç:* Düzeltmeler gözlenen kovaryatlara ve Heckman'da dışlama kısıtına dayanır; sonuç bu yüzden üç düzeltme ile iki duyarlılık analizinin ortak yönüne dayandırılmıştır. *Dış:* Komşu ülke değerleri yalnız sınır bölgelerini temsil eder ve Türkiye'ye doğrudan aktarılamaz (6.6). *İstatistiksel sonuç:* Güven aralıkları uzamsal bloklarla hesaplanmıştır; il düzeyi oranlar ekolojik yanılgı riski taşır.

**Sınırlılıklar.** (1) Hat örneklem kipinde, Türkiye ve komşularının sınır kutusunda çalıştırılmıştır; küresel tam kip kodda hazırdır ama koşturulmamıştır. (2) NDT, GCP kimlik bilgisi olmadığından il düzeyinde birleştirilmiştir. (3) Ookla karoları tekil test değildir ve operatör bilgisi içermez. (4) Yapılaşma kanalı gece ışığı yerine GHSL, yol kanalı OSM yerine Natural Earth'tür. (5) Ölçümler tek makinede yapılmıştır; küme ölçeklenmesi ölçülmemiştir.

## 8. Etik, Hukuki ve Toplumsal Etki

### 8.1 KVKK Değerlendirmesi ve Uygulanan Önlem

6698 sayılı Kişisel Verilerin Korunması Kanunu açısından [37] proje kişisel veri işlemez: Ookla karoları yakınlaştırma düzeyi 16 karolarında (ekvatorda yaklaşık 610 m) toplulaştırılmış özetlerdir ve kullanıcı kimliği içermez. Yine de iki risk değerlendirilmiştir. (1) Az testli bir karo tek bir hanenin bağlantısını yansıtabilir; bu yüzden haritalarda H3 hücresi ve büzülmüş değerler kullanılmış, açık veri setinde 3 cihazdan az ölçümü olan hücreler gizlenmiştir (8.5). (2) M-Lab'ın test düzeyi tabloları istemci IP adresi içerir; proje yalnız toplulaştırılmış Statistics API histogramlarını kullandığı için bu risk doğmamıştır.

### 8.2 Lisans Uyumu

Ookla verisi CC BY-NC-SA 4.0 lisanslıdır; ticari olmayan kullanım koşulu nedeniyle Açık Tanım'a göre tam açık veri değildir. Lisans matrisi (Tablo 2) gereği projenin bütün türetilmiş ürünleri CC BY-NC-SA 4.0 ile yayımlanır. `license_guard` her türetilmiş dosyaya lisans damgası basar ve denetler (son denetimde 107 dosyada 0 damgasız dosya). Ookla'nın istediği atıf metni Kaynaklar'daki [22] künyesindedir.

### 8.3 SKA Etki Formu

Projenin SKA hedeflerine etkisi ölçülebilir bir gösterge önerisi üzerinden tanımlanmıştır (Tablo 12).

**Tablo 12.** SKA etki formu

| Alan | İçerik |
|---|---|
| Hedef | SKA 9.c (internete evrensel erişim) ve SKA 10.2 (herkesin kapsanması) |
| Önerilen gösterge | Nüfus ağırlıklı kırsal/kentsel sabit hız oranı ve ölçülmeyen nüfus payı (çeyreklik, il ve ülke düzeyinde) |
| Bugünkü değer (Türkiye) | Oran 0,31 [0,28; 0,36]; ölçümsüz hücrelerde yaşayan nüfus 25,1 milyon (%30,6) |
| Eğilim | Oran yılda %−8,2; kırsal hız yılda %27,9, kentsel hız yılda %37,0 |
| Kullanıcı | BTK ve genişbant yatırım programları; SKA ilerleme raporları |
| Beklenen etki | Yatırımın ortalama hız yerine oranı ve ölçülmeyen nüfusu izlemesi; son kilometre illerinin önceliklendirilmesi |
| Risk | Gösterge ölçüm yöntemine duyarlıdır; Ookla ve NDT birlikte raporlanmalıdır |

### 8.4 Model Kartı ve Alt Grup Sonuçları

Model kartı (`docs/MODEL_CARD.md`) [20] modellerin amacını, verisini, doğrulamasını ve sınırlılıklarını belgeler. Alt grup sonuçları kırsal tahminlerin daha belirsiz olduğunu gösterir: CNN'in R² değeri kırsalda 0,059, kentte 0,150'dir; log hız hatası (RMSE) tek testli hücrelerde en yüksektir (1,28; on ve daha çok testli hücrelerde 0,84). Bu nedenle tahminler ölçümün yerine geçmez; kör nokta haritasında tahmin ve ölçüm ayrı katmanlarda gösterilir.

### 8.5 Açık Türetilmiş Veri Seti

Türetilmiş veri seti `outputs/open_data/` altındadır: H3-r7 hız paneli (32.400 satır) ve 81 ilin dijital uçurum tablosu. Gizlilik için 3 cihazdan az ölçümü olan hücreler çıkarılmıştır; bu, satırların %57,8 kadarını ama testlerin yalnız %3,4 kadarını etkiler. Metaveri schema.org Dataset ve W3C DCAT sözlükleriyle `metadata.jsonld` dosyasındadır [38]; her dosyanın SHA-256 özeti, zaman kapsamı, lisansı ve dayandığı 4 kaynak bu dosyada kayıtlıdır.

## 9. Sonuç ve Gelecek Çalışmalar

Başarı ölçütlerinin dördü de karşılanmıştır. (1) Türkiye sabit genişbantta kırsal hız kentsel hızın 0,31 katıdır; güven aralığı 1'i içermez ve üç seçim düzeltmesi de uçurumu kapatmaz. (2) Bütün modeller taban çizgisini yener ve DL ile MLlib farkı aynı bölmede %95 güven aralığıyla raporlanmıştır. (3) 20 kalite kuralı, %100 oranında yakalanan hata enjeksiyonları, sıfır değişiklikli yeniden yükleme, 2,5 kat ölçülmüş Spark iyileştirmesi ve ölçek merdiveni elde edilmiştir. (4) Hat `make all` ile tek komutla çalışır, ortam `requirements.lock` ile sabitlenmiştir ve rapordaki her sayı bir sonuç dosyasından doldurulur.

Öğrenilenler şunlardır: Payda seçimi sonucu değiştirir; test ağırlıklı ortalama uçurumu küçük gösterir. Seçim yanlılığı düzeltmeleri bir yargıyı çürütmenin yanında güçlendirebilir de. İyileştirmenin kanıtı ancak tekrarlı ve başka yük olmadan yapılan ölçümdür; yanlış ayarlanmış fiziksel plan doğru bir mantıksal iyileştirmenin kazancını yok edebilir. Dağıtık araç her ölçekte hızlı değildir: Tek makinede Spark'ın sabit maliyeti baskındır, avantajı süresinin veriyle daha yavaş artmasıdır.

Gelecek çalışmalar: hattın Spark kümesinde ve BigQuery ile küresel ölçekte çalıştırılıp küme ölçeklenmesinin ölçülmesi; NDT testlerinin H3 hücresine bağlanması; kır/kent sınıfının TÜİK tanımıyla yeniden hesaplanması; operatör bilgisi içeren bir kaynakla mobil ağın incelenmesi.

## Kaynaklar

[1] International Telecommunication Union, *Measuring Digital Development: Facts and Figures 2023*. Cenevre: ITU, 2023.

[2] Birleşmiş Milletler Genel Kurulu, “Transforming our world: The 2030 Agenda for Sustainable Development,” A/RES/70/1, 2015.

[3] N. Feamster ve J. Livingood, “Measuring internet speed: Current challenges and future recommendations,” *Commun. ACM*, c. 63, s. 12, ss. 72–80, 2020.

[4] S. Bauer, D. Clark ve W. Lehr, “Understanding broadband speed measurements,” *TPRC 2010*, 2010.

[5] Eurostat, *Applying the Degree of Urbanisation: A Methodological Manual to Define Cities, Towns and Rural Areas for International Comparisons*. Lüksemburg: Publications Office of the European Union, 2021.

[6] A. J. Tatem, “WorldPop, open data for spatial demography,” *Sci. Data*, c. 4, 170004, 2017.

[7] M. Pesaresi vd., “Advances on the Global Human Settlement Layer by joint assessment of Earth Observation and population survey data,” *Int. J. Digit. Earth*, c. 17, s. 1, 2024.

[8] J. J. Heckman, “Sample selection bias as a specification error,” *Econometrica*, c. 47, s. 1, ss. 153–161, 1979.

[9] P. R. Rosenbaum ve D. B. Rubin, “The central role of the propensity score in observational studies for causal effects,” *Biometrika*, c. 70, s. 1, ss. 41–55, 1983.

[10] J. M. Robins, A. Rotnitzky ve L. P. Zhao, “Estimation of regression coefficients when some regressors are not always observed,” *J. Amer. Statist. Assoc.*, c. 89, s. 427, ss. 846–866, 1994.

[11] V. Chernozhukov vd., “Double/debiased machine learning for treatment and structural parameters,” *Econom. J.*, c. 21, s. 1, ss. C1–C68, 2018.

[12] D. R. Roberts vd., “Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure,” *Ecography*, c. 40, s. 8, ss. 913–929, 2017.

[13] M. Zaharia vd., “Apache Spark: A unified engine for big data processing,” *Commun. ACM*, c. 59, s. 11, ss. 56–65, 2016.

[14] X. Meng vd., “MLlib: Machine learning in Apache Spark,” *J. Mach. Learn. Res.*, c. 17, s. 34, ss. 1–7, 2016.

[15] M. Raasveldt ve H. Mühleisen, “DuckDB: An embeddable analytical database,” *Proc. ACM SIGMOD*, ss. 1981–1984, 2019.

[16] M. Armbrust vd., “Delta Lake: High-performance ACID table storage over cloud object stores,” *Proc. VLDB Endow.*, c. 13, s. 12, ss. 3411–3424, 2020.

[17] M. Armbrust, A. Ghodsi, R. Xin ve M. Zaharia, “Lakehouse: A new generation of open platforms that unify data warehousing and advanced analytics,” *CIDR*, 2021.

[18] Uber Technologies, “H3: A hexagonal hierarchical geospatial indexing system,” sürüm 4, 2018. [Çevrimiçi]. Erişim: https://h3geo.org. Lisans: Apache 2.0.

[19] T. Gebru vd., “Datasheets for datasets,” *Commun. ACM*, c. 64, s. 12, ss. 86–92, 2021.

[20] M. Mitchell vd., “Model cards for model reporting,” *Proc. FAT\* '19*, ss. 220–229, 2019.

[21] M. D. Wilkinson vd., “The FAIR Guiding Principles for scientific data management and stewardship,” *Sci. Data*, c. 3, 160018, 2016.

[22] Ookla, “Speedtest by Ookla Global Fixed and Mobile Network Performance Maps,” 2019Q1–2026Q3, 2026. [Çevrimiçi]. Erişim: s3://ookla-open-data (erişim tarihi: 07.12.2026). Lisans: CC BY-NC-SA 4.0. Atıf: “Based on Şilan Pehlivan's analysis of Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps for 2019Q1–2026Q3. Ookla trademarks used under license and reprinted with permission.”

[23] Measurement Lab, “NDT statistics (histogram_daily_stats),” 2024. [Çevrimiçi]. Erişim: https://statistics.measurementlab.net (erişim tarihi: 07.12.2026). Lisans: CC0 1.0.

[24] WorldPop, “Global 1km population, UN-adjusted, 2020,” 2020. [Çevrimiçi]. Erişim: https://data.worldpop.org (erişim tarihi: 30.11.2026). Lisans: CC BY 4.0.

[25] European Commission, Joint Research Centre, “GHS-BUILT-S R2023A: GHS built-up surface grid, 2020, 30 arc-sec,” 2023. [Çevrimiçi]. Erişim: https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/ (erişim tarihi: 30.11.2026). Lisans: CC BY 4.0.

[26] Natural Earth, “1:10m Cultural Vectors: Roads; 1:50m Admin 0 Countries,” sürüm 5. [Çevrimiçi]. Erişim: https://www.naturalearthdata.com (erişim tarihi: 30.11.2026). Lisans: kamu malı.

[27] Mapzen, “Terrain Tiles (terrarium),” AWS Open Data Registry. [Çevrimiçi]. Erişim: https://registry.opendata.aws/terrain-tiles/ (erişim tarihi: 30.11.2026). Lisans: çok kaynaklı, atıflı.

[28] Bilgi Teknolojileri ve İletişim Kurumu, “Elektronik Haberleşme Sektörüne İlişkin İl Bazında Yıllık İstatistik Bülteni (2020–2025),” 2026. [Çevrimiçi]. Erişim: https://www.btk.gov.tr (erişim tarihi: 30.11.2026). Lisans: resmî kamu verisi, kaynak gösterilerek.

[29] GADM, “GADM database of Global Administrative Areas,” sürüm 4.1, 2022. [Çevrimiçi]. Erişim: https://gadm.org (erişim tarihi: 30.11.2026). Lisans: akademik ve ticari olmayan kullanım.

[30] C. N. Morris, “Parametric empirical Bayes inference: Theory and applications,” *J. Amer. Statist. Assoc.*, c. 78, s. 381, ss. 47–55, 1983.

[31] B. Efron ve R. J. Tibshirani, *An Introduction to the Bootstrap*. New York: Chapman & Hall, 1993.

[32] A. Paszke vd., “PyTorch: An imperative style, high-performance deep learning library,” *NeurIPS*, ss. 8024–8035, 2019.

[33] S. Heule, M. Nunkesser ve A. Hall, “HyperLogLog in practice: Algorithmic engineering of a state of the art cardinality estimation algorithm,” *Proc. EDBT*, ss. 683–692, 2013.

[34] M. Greenwald ve S. Khanna, “Space-efficient online computation of quantile summaries,” *Proc. ACM SIGMOD*, ss. 58–66, 2001.

[35] J. Quiñonero-Candela, M. Sugiyama, A. Schwaighofer ve N. D. Lawrence, *Dataset Shift in Machine Learning*. Cambridge, MA: MIT Press, 2009.

[36] H. Shimodaira, “Improving predictive inference under covariate shift by weighting the log-likelihood function,” *J. Stat. Plan. Inference*, c. 90, s. 2, ss. 227–244, 2000.

[37] “6698 sayılı Kişisel Verilerin Korunması Kanunu,” *Resmî Gazete*, s. 29677, 07.04.2016.

[38] W3C, “Data Catalog Vocabulary (DCAT), Version 3,” W3C Recommendation, 2024. [Çevrimiçi]. Erişim: https://www.w3.org/TR/vocab-dcat-3/.

## Ek A. Kurulum ve Çalıştırma

| Alan | İçerik |
|---|---|
| Kod klasörü | `src/` (hat ve modüller), `src/engineering/` (kalite, Delta Lake ve MERGE, ölçümler, model kıyası, açık veri), `app/` (pano), `scripts/` (teslimat), `tests/`, `config/`, `results/` (metrikler, soyağacı, ölçümler), `outputs/` (tablolar, şekiller, açık veri), `docs/` (künye, model kartı, öneri, plan ve risk belgesi, deney günlüğü), `GUNLUK.md` |
| Ortam | Python 3.13.7; bağımlılıklar `requirements.txt`, sürümleri sabitlenmiş `requirements.lock`; Spark 4.2.0 için Java 17 |
| Tek komut | `make all` (Windows'ta Makefile'daki komutlar sırayla); yalnız mühendislik kanıtları için `python -m src.engineering` |
| Veri indirme | Hat ilk adımlarında indirir (`src/etl/`, `src/pipeline.py`; S3 ve HTTPS, anahtarsız). Ham veri pakette değildir; 261 ham dosyanın SHA-256 özeti `results/raw_data_sha256.csv`, kaynak ETag'leri `results/data_manifest.json` içindedir; doğrulama `make verify-data` |
| Donanım ve süre | 12th Gen Intel(R) Core(TM) i5-12500H, 16 mantıksal çekirdek, 31,7 GiB RAM, SSD; hat 3.647 sn (`results/metrics_summary.json`); mühendislik adımlarının süreleri `results/engineering_summary.json` dosyasındadır |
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
| 1b | Veri künyesi | Tam | Bölüm 3.1 (Tablo 1); `docs/DATASHEET.md` |
| 1c | Heilmeier soruları, sayısal ölçüt | Tam | `docs/ONERI_HEILMEIER.md` (sekiz Heilmeier sorusu; on sayısal ölçüt, eşikleri ve ölçülen değerleri); Bölüm 1.1–1.3 |
| 1d | Plan, risk ve KVKK ön riski | Tam | `docs/PLAN_RISK_KVKK.md` (iş paketlerinin planı ve gerçekleşmesi, risk kaydı, KVKK ön değerlendirmesi); Ek D, Bölüm 8.1 |
| 2a | Programatik ve kibar edinim | Tam | `src/etl/live_s3.py` (anonim S3, seçici okuma, ETag'li önbellek, yeniden deneme); Bölüm 3.2, 6.1 |
| 2b | Türkiye kaynağı | Tam | BTK il bülteni, GADM; `src/turkey_bridge/`; Bölüm 3.1, 6.6 |
| 2c | Lisans matrisi | Tam | Bölüm 3.1 (Tablo 2); `README.md`, `PROJECT_GUIDE.md` |
| 2d | Bronz ve gümüş katman (Delta) | Tam | `src/engineering/delta_lake.py` (Delta Lake bronz, gümüş ve karantina tabloları; MERGE, sürüm günlüğü, zaman yolculuğu, şema zorlaması), `outputs/tables/delta_lakehouse.csv`, `delta_history.csv`, `tests/test_engineering.py`; Bölüm 4.1, 5.2 |
| 2e | ≥12 kalite kuralı, karantina | Tam | `src/engineering/quality.py`, `outputs/tables/quality_rules.csv`; Bölüm 5.1 |
| 2f | Hata enjeksiyonu (en az 2) | Tam | `outputs/tables/fault_injection.csv`, `tests/test_engineering.py`; Bölüm 6.1 |
| 2g | İdempotentlik kanıtı | Tam | `outputs/tables/delta_lakehouse.csv`, `idempotency.csv`; Bölüm 5.2 |
| 2h | Mimari şema | Tam | Şekil 1, `outputs/figures/00_sistem_mimarisi.png`; Bölüm 4.1 |
| 2i | İlk ölçümler ve makine künyesi | Tam | `results/machine_spec.json`, `results/bench/olcum_kosulari.csv`; Bölüm 4.2 |
| 2j | Ölçüme dayalı araç seçimi | Tam | Bölüm 4.2, 6.2 (Tablo 6) |
| 4a | Uçtan uca hat, tek komut | Tam | `Makefile` (`make all`), `src/pipeline.py`, `src/engineering/`; Ek A |
| 4b | explain() ve Spark UI kanıtı | Tam | `outputs/spark/explain_once_A.txt`, `explain_sonra_D.txt`, `spark_ui_kayitlari.json`, `outputs/screenshots/27–29`; Bölüm 5.3 |
| 4c | Ölçülmüş iyileştirme | Tam | `outputs/tables/spark_optimization.csv`; Bölüm 5.3 (Tablo 4) |
| 4d | Ölçek merdiveni %1/%10/%100 | Tam | `outputs/tables/scale_ladder.csv`; Bölüm 6.2 |
| 4e | DL çıkarımı pandas_udf ile | Tam | `src/engineering/models.py`, `outputs/tables/dl_inference_pandas_udf.csv`; Bölüm 5.4 |
| 4f | MLlib modeli, doğru ayrım | Tam | `src/models/mllib_regressor.py`; uzamsal blok bölme; Bölüm 6.5 |
| 4g | DL kıyası, %95 güven aralığı | Tam | `outputs/tables/dl_vs_mllib_same_split.csv`; Bölüm 6.5 (Tablo 8) |
| 4h | Ölçeklenebilir algoritma | Tam | `outputs/tables/exact_vs_approx.csv`; Bölüm 6.3 |
| 4i | Türkiye köprüsü, alan kayması | Tam | `src/turkey_bridge/`, `outputs/tables/domain_shift_*.csv`; Bölüm 6.6 |
| 4j | Çürütme / kırılma görevi | Tam | `src/models/selection_bias.py`; Bölüm 6.7 |
| 4k | KVKK riski ve önlem | Tam | Bölüm 8.1; `outputs/open_data/README.md` |
| 4l | Açık türetilmiş veri, metaveri | Tam | `outputs/open_data/` (CSV, `metadata.jsonld`); Bölüm 8.5 |
| 4m | SKA etkisi, gösterge | Tam | Bölüm 8.3 (Tablo 12) |
| 4n | Model kartı, alt gruplar | Tam | `docs/MODEL_CARD.md`; Bölüm 8.4 |
| 4o | Gösterge paneli | Tam | `app/dashboard.py`; Bölüm 6.8 |
| 4p | Rapor, README, YZ beyanı | Tam | Bu rapor, `README.md`, Ek B |
| 4q | Plan kıyası, düzenli günlük | Kısmi | Ek D, `docs/PLAN_RISK_KVKK.md`, `GUNLUK.md`; günlük çalışmanın yapıldığı 3 haftayı kapsar (istenen en az 5 hafta) |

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
| S3 okumalarında zaman aşımı ve bağlantı hataları | Yeniden deneme, ETag denetimli önbellek | 07.12.2026'da eklendi; hata enjeksiyonunda S3 hatası 3. denemede kurtarıldı |
| Windows'ta Spark'ın dosya yazamaması (winutils) | pyarrow ile bölümlü yazım | B planı uygulandı; yazım bayt bayt tekrarlanabilir |
| Delta Lake kitaplığının kurulamaması | DuckDB MERGE ile gümüş tablo | Önce B planı uygulandı; kitaplık kurulunca bronz ve gümüş katman Delta Lake'e taşındı, DuckDB tablosu denetim için tutuldu |
| Küresel tam kip için hesaplama kaynağı yok | Türkiye ve komşularıyla örneklem kipi | Tam kip kodu hazır, koşturulmadı |

## Ek E. Program Çıktıları

Bu ek şablondaki resmî metinle aynen korunur.

<!-- grudd_license: CC BY-NC-SA 4.0 -->
---
*Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: CC BY-NC-SA 4.0 - ticari olmayan, aynı lisansla paylaşım*
