# İnternet Hızında Kırsal-Kentsel Uçurum (Dünya ve Türkiye)

**BMU1417 Büyük Veri ve Açık Veri Analitiği — Dönem Projesi Raporu**
Şilan Pehlivan · Öğrenci no: 23080410017 · Aralık 2026
Depo: `Global-Rural-Urban-Digital-Divide` (koşu commit'i `{{run.git_commit|raw}}`) · Lisans: CC BY-NC-SA 4.0

## Özet

Kırsal alanlarda internetin “yavaş” olduğu sıkça söylenir; ancak bu yargının dayandığı veriler çoğunlukla kullanıcıların kendi başlattığı hız testleridir ve **kimin test yaptığı** rastgele değildir. Bu çalışma, `s3://ookla-open-data` kovasından kimlik bilgisi olmadan canlı çekilen Ookla karolarını ({{run.quarters_cross_section|raw}} kesitleri ve {{panel.quarters.0|raw}}–{{panel.quarters.1|raw}} arası {{panel.n_quarters|raw}} çeyreklik panel) M-Lab NDT ölçümleri, WorldPop nüfusu ve DEGURBA kır-kent sınıflamasıyla Uber H3 ızgarasında birleştirir. Türkiye ve komşu ülkelerde nüfus ağırlıklı kırsal/kentsel hız oranı, az testli karoların belirsizliği, iki ölçüm yönteminin uyumu, seçim yanlılığına karşı IPW, çift sağlam AIPW ve Heckman düzeltmeleri, gözlenmeyen karıştırıcılara karşı duyarlılık analizi, açıklanabilir kör nokta modelleri (SHAP, Grad-CAM) ve Türkiye'nin 81 ili için BTK resmî verileriyle sınanan bir dijital uçurum endeksi hesaplanmıştır.

**Kapsam.** Bu rapordaki bütün bulgular projenin örneklem modundan (`--mode sample`) gelir: Türkiye ile sekiz komşusunun ({{country_names.GR|raw}}, {{country_names.BG|raw}}, {{country_names.GE|raw}}, {{country_names.AM|raw}}, {{country_names.AZ|raw}}, {{country_names.SY|raw}}, {{country_names.IQ|raw}}, {{country_names.IR|raw}}) sınır kutusu içinde kalan bölümü. Başlıktaki “Dünya”, hattın küresel ölçeğe genişleyebilen tasarımını (tam mod: Spark ve BigQuery) anlatır; bu raporda küresel bir sonuç yoktur.

Türkiye sabit genişbantta kırsal/kentsel hız oranı **{{kf.rq1_tr_fixed_ratio_latest|2}}** olarak ölçülmüştür (karo düzeyi, nüfus ağırlıklı, Empirical Bayes ile büzülmüş; %95 GA [{{kf.rq1_tr_fixed_ratio_ci_low|2}}; {{kf.rq1_tr_fixed_ratio_ci_high|2}}], {{run.quarters_cross_section.1|raw}}). Bu oran 2019'dan bu yana yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|pc1}} değişmektedir (p = {{kf.panel_tr_fixed_trend_p|p}}). Ookla il medyanları M-Lab NDT medyanlarının {{kf.rq2_ookla_over_ndt_ratio|2}} katıdır. İl düzeyinde ve aynı ekolojik yöntemle ({{run.join_quarter|raw}}) kır/kent oranı Ookla'da {{kf.rq2_ratio_ookla_ecological|2}} [{{kf.rq2_ookla_ratio_ci_low|2}}; {{kf.rq2_ookla_ratio_ci_high|2}}], NDT'de {{kf.rq2_ratio_ndt_ecological|2}} [{{kf.rq2_ndt_ratio_ci_low|2}}; {{kf.rq2_ndt_ratio_ci_high|2}}] çıkar; aralıklar örtüşür ve NDT'nin aralığı 1'i içerir. Bu ekolojik oranlar, karo düzeyindeki oranla aynı ölçekte değildir. Nüfuslu kırsal hücrelerin yalnızca {{kf.sel_observed_share_rural|pct1}} kadarında test vardır. Hücre düzeyindeki geometrik ortalamalarla naif ({{kf.sel_naive_ratio|2}}), IPW ({{kf.sel_ipw_ratio|2}}), AIPW ({{kf.sel_aipw_ratio|2}}) ve Heckman ({{kf.sel_heckman_ratio|2}}) tahminlerinin hepsi uçurumun sürdüğünü gösterir; uçurumun kapanması için testsiz kırsal hücrelerin benzer testli hücrelerden {{kf.sens_tipping_multiplier|1}} kat daha hızlı olması gerekirdi. {{kf.blindspot_population|m1}} milyon kişi ({{kf.blindspot_pop_share|pct1}}) hiç sabit test olmayan hücrelerde yaşamaktadır. Ölçülen performansa dayalı Türkiye Dijital Uçurum Endeksi (TR-DDI) mekânsal olarak kümelenir (Moran's I = {{kf.tr_ddi_moran_I|3}}, p = {{kf.tr_ddi_moran_p|p}}) ve BTK fiber göstergeleriyle beklenen yönde ilişkilidir.

**Anahtar kelimeler:** dijital uçurum, genişbant hızı, seçim yanlılığı, Heckman, AIPW, Empirical Bayes, H3, açık veri, SKA 9.c

## Abstract

Claims that rural internet is “slow” usually rest on user-initiated speed tests, and who runs a test is not random. This project joins Ookla Open Data tiles, read live and without credentials from the public `s3://ookla-open-data` bucket ({{run.quarters_cross_section|raw}} cross-sections and a {{panel.n_quarters|raw}}-quarter panel from {{panel.quarters.0|raw}} to {{panel.quarters.1|raw}}), with M-Lab NDT statistics, WorldPop population and the DEGURBA rural-urban classification on the Uber H3 grid. All results come from the sample mode, which covers Türkiye and the parts of its eight neighbours inside a bounding box. In Türkiye's fixed broadband the population-weighted, Empirical-Bayes-shrunk rural/urban speed ratio is **{{kf.rq1_tr_fixed_ratio_latest|en2}}** (95% spatial block bootstrap CI [{{kf.rq1_tr_fixed_ratio_ci_low|en2}}, {{kf.rq1_tr_fixed_ratio_ci_high|en2}}], {{run.quarters_cross_section.1|raw}}), and it has changed by {{kf.panel_tr_fixed_ratio_trend_pct_yr|en1}}% per year since 2019. Only {{kf.sel_observed_share_rural|enpct1}} of populated rural cells contain any test. Naive ({{kf.sel_naive_ratio|en2}}), IPW ({{kf.sel_ipw_ratio|en2}}), doubly robust AIPW ({{kf.sel_aipw_ratio|en2}}) and Heckman ({{kf.sel_heckman_ratio|en2}}) estimates all keep the gap open; untested rural cells would have to be {{kf.sens_tipping_multiplier|en1}} times faster than comparable tested cells to close it. The size of the gap depends on the measurement method: at province level the ecological ratio is {{kf.rq2_ratio_ookla_ecological|en2}} with Ookla and {{kf.rq2_ratio_ndt_ecological|en2}} with NDT, whose interval includes 1. {{kf.blindspot_population|enm1}} million people ({{kf.blindspot_pop_share|enpct1}}) live in cells with no fixed test at all. We recommend that the unmeasured population share be monitored as an SDG 10.2 indicator and that investment shift to the last mile.

**Keywords:** digital divide, broadband speed, selection bias, Heckman, AIPW, Empirical Bayes, H3, open data, SDG 9.c

<!-- TOC -->

## 1. Giriş ve SKA bağlamı

### 1.1 Problem ve motivasyon

Genişbant erişimi eğitim, sağlık ve istihdama katılımın ön koşuludur. BM Sürdürülebilir Kalkınma Amaçları'ndan **9.c** BİT'e evrensel ve uygun fiyatlı erişimi, **10.2** herkesin sosyal ve ekonomik kapsanmasını hedefler. Politika tartışmalarındaki hız verileri ise çoğunlukla Ookla gibi *kullanıcı başlatımlı* testlerden gelir; bu örneklem kimin akıllı telefonu ve merakı olduğuna, kimin bağlantısının sorun çıkardığına bağlıdır. Feamster ve Livingood (2020) ile Bauer ve ark. (2010) hız ölçümünün yöntem, sunucu yakınlığı ve kullanıcı seçimine duyarlılığını göstermiştir. Bu proje iki kaygıyı, yani **yöntem farkını** ve **seçim yanlılığını**, canlı açık veri üzerinde, denetlenebilir bir büyük veri hattında nicel olarak sınar.

SKA'nın resmî göstergeleri de bu boşluğu doldurmaz: 9.c.1 göstergesi mobil ağın kapsadığı nüfus payını (teknolojiye göre), 17.6.1 göstergesi ise 100 kişi başına sabit genişbant aboneliğini ölçer (ITU, 2023). İkisi de “bir kişinin gerçekte hangi hızı yaşadığı” sorusunu yanıtlamaz. Bu rapor, kapsama ve abonelik göstergelerinin yanında **nüfus ağırlıklı ölçülen hızın** ve **hiç ölçülmeyen nüfusun** izlenmesi gerektiğini savunur ve bu iki göstergeyi açık veriden üretir.

### 1.2 İlgili çalışmalar

**Hız ölçümü.** Bauer ve ark. (2010) genişbant hız ölçümünün test yöntemine, sunucunun konumuna ve ev içi ağ koşullarına duyarlı olduğunu gösterir. Feamster ve Livingood (2020), erişim hızları arttıkça darboğazın erişim hattından ev içi kablosuz ağa, cihaza ve uzak sunucuya kaydığını; tek bağlantılı testlerin yüksek hızları olduğundan düşük ölçebildiğini tartışır. Bu nedenle çoklu bağlantılı Ookla ile tek bağlantılı M-Lab NDT'nin aynı düzeyi vermesi beklenmez; asıl soru, **kır/kent oranının** yönteme dayanıklı olup olmadığıdır (AS-2).

**Seçim yanlılığı ve eksik veri.** Rubin (1976) eksikliğin gözlenen değişkenlere bağlı olduğu (rastgele eksiklik, MAR) durumla bu koşulun bozulduğu durumu ayırır. Rosenbaum ve Rubin (1983) eğilim skorunu, Robins ve ark. (1994) çift sağlam (AIPW) tahmini, Chernozhukov ve ark. (2018) çapraz uydurmayı tanımlar; bu yöntemler yalnız gözlenen değişkenlere göre seçimi düzeltir. Heckman (1979) seçimin gözlenmeyen etkenlere bağlı olduğu durum için iki aşamalı modeli önerir. Little'ın (1993) örüntü karışımı modelleri, bu raporda kullanılan δ-duyarlılık analizinin dayanağıdır: Eksik birimlerin dağılımı gözlenenlerden bir δ kadar kaydırılır ve sonucun hangi δ'da değiştiği aranır.

**Küçük alan tahmini ve mekânsal istatistik.** Az testli karoların gürültüsü Empirical Bayes büzülmesiyle (Morris, 1983) azaltılır. Mekânsal otokorelasyon Moran (1950) ve yerel göstergeler Anselin (1995) ile ölçülür. Komşu birimler birbirine benzediği için rastgele çapraz doğrulama iyimser sonuç verir; Roberts ve ark. (2017) uzamsal blok çapraz doğrulamayı önerir. Sonucun seçilen alan birimine bağlı olması (MAUP; Openshaw, 1984) nedeniyle analiz iki H3 çözünürlüğünde yapılır.

**Ekolojik çıkarım.** İl düzeyi toplamlardan birey ya da alt birim düzeyinde sonuç çıkarmak ekolojik yanılgıya yol açabilir (Robinson, 1950). Goodman (1953) ekolojik regresyonu, grup paylarındaki değişimden grup ortalamalarını tahmin eder; NDT için kır/kent ayrımı yalnız bu yolla yapılabildiğinden sonuçlar bu sınırla okunmalıdır.

**Yakınsama ve eşitsizlik.** Barro ve Sala-i-Martin (1992) β- ve σ-yakınsama kavramlarını tanımlar; eşitsizlik Theil (1967) endeksiyle sınıf içi ve sınıflar arası bileşenlere ayrılır. Eğilim testlerinde Newey ve West (1987) HAC hataları kullanılır.

**Açıklanabilirlik ve belgeleme.** Ağaç modelleri için TreeSHAP (Lundberg ve ark., 2020), evrişimli ağlar için Saliency (Simonyan ve ark., 2014) ve Grad-CAM (Selvaraju ve ark., 2017) kullanılır. Veri künyesi (Gebru ve ark., 2021), model kartı (Mitchell ve ark., 2019) ve FAIR ilkeleri (Wilkinson ve ark., 2016) yeniden kullanılabilirliğin çerçevesini verir. Bu proje söz konusu yöntemleri yeni bir yöntem önermeden, tek bir yeniden üretilebilir hatta ve aynı veri üzerinde birleştirir.

### 1.3 Katkılar

- **Canlı ve denetlenebilir veri hattı:** Ookla nesneleri her koşuda kimlik bilgisi olmadan çekilir; her veri setinin adresi, çekim zamanı ve ETag/SHA-256 özeti soyağacı dosyasına yazılır.
- **Doğru payda:** Ookla'nın test ağırlıklı özeti yerine nüfus ağırlıklı ve az testli karolar için büzülmüş kır/kent oranı, uzamsal küme bootstrap güven aralığıyla raporlanır.
- **Çürütme motoru:** Naif, nüfus ağırlıklı, IPW, AIPW ve Heckman tahminleri aynı birimde karşılaştırılır; sonuç δ ve ρ duyarlılık analizleriyle sınanır.
- **Yöntem karşılaştırması:** Ookla ve M-Lab NDT aynı ekolojik çerçevede, Bland-Altman, KS ve Wasserstein ölçütleriyle karşılaştırılır.
- **Kör nokta modelleri:** Hiç test olmayan hücreler için MLlib ve CNN tahminleri, uzamsal blok doğrulama, hata dilimleri ve açıklanabilirlik çıktılarıyla birlikte verilir.
- **Türkiye köprüsü:** 81 il için yalnız ölçülen performanstan kurulan TR-DDI endeksi BTK resmî altyapı verileriyle sınanır.
- **Tek doğruluk kaynağı:** Rapor, sunum planı, veri künyesi ve model kartındaki her sayı aynı metrik dosyasından şablonla doldurulur.

### 1.4 Kapsam

**Kapsam.** Hat küresel ölçekte çalışacak biçimde tasarlanmıştır (tam mod: Spark ve BigQuery), ancak bu rapordaki bulgular örneklem modundan gelir ve Türkiye ile sekiz komşusunun sınır kutusu içindeki bölümünü kapsar. Ülke karşılaştırmalarında yalnız yeterli kırsal ve kentsel karosu olan ülkeler yer alır (bkz. 5.1'in altındaki not); dolayısıyla sonuçlar küresel bir genelleme değil, Türkiye ve bölgesi için geçerlidir. Komşu ülkelerin değerleri de o ülkenin tamamını değil, yalnız kutu içinde kalan sınır bölgelerini temsil eder (bkz. 3.1).

## 2. Araştırma soruları ve hipotezler

- **AS-1:** Kırsal ve kentsel bölgeler arasındaki internet hız uçurumu ülkelere göre nasıl değişiyor? Zaman içinde daralıyor mu?
- **AS-2:** Kullanıcının başlattığı testler (Ookla) ile farklı yöntemli M-Lab NDT aynı sonucu veriyor mu?
- **H-çürütme:** “Kırsalda internet yavaş” sonucu test davranışındaki seçim yanlılığı kontrol edildiğinde değişir mi? Bağlantısı yavaş olanlar daha çok mu test ediyor?

Sorular, sonuçlar görülmeden önce yazılmış karar kurallarıyla sınanabilir hipotezlere çevrilmiştir:

- **H1 (uçurum var):** Türkiye sabit genişbantta nüfus ağırlıklı kır/kent oranı 1'den küçüktür ve %95 güven aralığı 1'i içermez.
- **H2 (uçurum daralıyor):** 2019'dan bu yana log(oran) zamanla artar; HAC eğim testinde pozitif ve anlamlı eğim beklenir.
- **H3 (yöntemden bağımsız):** Aynı ekolojik yöntemle Ookla ve NDT kır/kent oranları birbirinden ayırt edilemez ve her ikisi de 1'den küçüktür.
- **H4 (seçime dayanıklı):** IPW, AIPW ve Heckman düzeltmelerinin üçünde de oran 1'den küçük kalır; uçurumu kapatmak için gereken δ olağan dışı büyüktür.
- **H5 (hayal kırıklığı):** Bağlantısı beklenenden yavaş olan hücrelerde cihaz başına test sayısı daha yüksektir (hayal kırıklığı testinde negatif β).
- **H6 (dış geçerlilik):** TR-DDI, BTK fiber göstergeleriyle negatif ilişkilidir (fiber yaygın illerde uçurum düşük).
- **Model ölçütü:** Kör nokta modelleri uzamsal ayrık testte ortalama taban çizgisini yenmelidir; yenemezse bu da bir sonuç olarak raporlanır.

**Tablo @TABLO@.** Araştırma soruları, hipotezler, yöntemler ve bulguların yeri

| Soru | Hipotez | Yöntem | Veri | Bölüm |
|---|---|---|---|---|
| AS-1 | H1, H2 | Nüfus ağırlıklı EB oranı, küme bootstrap, HAC eğilim, σ/β yakınsama | Ookla kesit ve panel, WorldPop, DEGURBA | 5.1, 5.2 |
| AS-2 | H3 | Bland-Altman, KS, Wasserstein-1, Goodman ekolojik regresyonu | Ookla, M-Lab NDT (il ve ülke) | 5.3 |
| H-çürütme | H4, H5 | IPW, AIPW, Heckman, δ ve ρ duyarlılığı, hayal kırıklığı testi | Nüfuslu H3 hücreleri ve kovaryatlar | 5.4 |
| Kör nokta | Model ölçütü | MLlib GBT/RF, CNN, SHAP, Saliency, Grad-CAM | H3-r7/r8 kovaryatları | 5.5 |
| Türkiye köprüsü | H6 | TR-DDI (PCA), Spearman/Pearson, Moran's I, LISA | Ookla il katmanı, BTK bülteni, GADM | 5.6 |

## 3. Veri, canlı erişim ve soyağacı

Ookla nesneleri her çalıştırmada kovadan anonim listelenir ve 380 MB'lık dosyaların yalnızca sınır kutusundaki satırları predicate push-down ile okunur. Bu koşuda yapılandırmadaki `"latest"` değeri en güncel çeyreğe (**{{run.quarters_cross_section.1|raw}}**) canlı olarak çözülmüştür; teslim sürümünde `config/pipeline_config.yaml` çeyreği {{run.quarters_cross_section.1|raw}} olarak sabitler, böylece Ookla yeni bir çeyrek yayımlasa da aynı komut aynı veriyi çeker. M-Lab için BigQuery yolu dry-run maliyet denetimiyle hazırdır; bu koşuda GCP kimlik bilgisi bulunmadığı için M-Lab'ın aynı NDT tablolarından ürettiği anahtarsız Statistics API'ye (ülke ve il düzeyinde günlük histogramlar) şeffaf biçimde geçilmiştir. Her veri seti `results/data_manifest.json`'da URI, UTC çekim zamanı, S3 ETag/SHA-256, ham ve temiz satır sayısı, temizlenen pay ve lisansla kayıtlıdır ({{data.n_datasets|raw}} veri seti, {{data.n_live_fetches|raw}} canlı çekim). Seçili kayıtlar:

**Tablo @TABLO@.** Veri soyağacından seçili kayıtlar

<!-- TABLE: manifest | dataset_id,fetched_at_utc,fingerprint,rows_raw,rows_clean,cleaned_share | nd=4;labels=dataset_id;int=rows_raw,rows_clean;filter=dataset_id:ookla/fixed/@JOIN@|ookla/fixed/@LATEST@|ookla/mobile/@LATEST@|ookla/fixed/@FIRST@|mlab/ndt/statistics_api|turkey/btk_il_bulteni|worldpop/TUR;headers=Veri seti,Çekim (UTC),ETag / SHA-256,Ham satır,Temiz satır,Temizlenen pay -->

**Tablo @TABLO@.** Veri kaynakları, kullanımları ve lisansları

| Kaynak | Kullanım | Lisans |
|---|---|---|
| Ookla Open Data | Sabit + mobil karolar, kesit ve 2019–bugün panel | CC BY-NC-SA 4.0 |
| M-Lab NDT | Ülke + il histogramları ({{run.join_quarter|raw}}) | Açık veri (atıf) |
| WorldPop 2020, GHSL 2020, Natural Earth, AWS DEM | Nüfus, DEGURBA, kovaryatlar | CC BY 4.0 / kamu malı |
| Uber H3 | Altıgen ızgara (r4, r7, r8) | Apache 2.0 |
| BTK il bülteni | Sabit/fiber/xDSL abone, fiber km | Resmî kamu verisi |
| GADM 4.1 | 81 il sınırı | Akademik / ticari olmayan |

Bu kaynakların künyeleri Kaynakça'dadır: Ookla (2026), Measurement Lab (t.y.), Tatem (2017), European Commission, Joint Research Centre (2023), Natural Earth (t.y.), Mapzen (t.y.), Uber Technologies (t.y.), BTK (2026) ve GADM (2022).

### 3.1 Veri hacmi ve coğrafi kapsam

Kesit katmanında sınır kutusu içinde **{{ookla.n_tiles|int}}** Ookla karosu ve bu karolarda **{{ookla.n_tests|int}}** test bulunur. Soyağacına kayıtlı bütün veri setlerinde toplam {{data.total_rows_raw|int}} ham satır okunmuş, temizlik sonrası {{data.total_rows_clean|int}} satır kalmıştır; yani geçersiz kayıt nedeniyle satır atılmamıştır. H3 toplulaştırması bölge için {{aggregation.rows_r7|int}} r7 hücresi, Türkiye için {{aggregation.rows_r8_tr|int}} r8 hücresi üretir.

Sınır kutusu Türkiye'yi tamamen, komşuları ise yalnız kısmen içerir. Aşağıdaki tablo kutu içindeki nüfusu ve DEGURBA'ya göre kentsel nüfus payını gösterir; komşu ülkelerin karşılaştırmalı değerleri bu nedenle o ülkelerin sınır bölgelerine aittir.

**Tablo @TABLO@.** Sınır kutusu içindeki nüfus ve kentsel pay (WorldPop 2020, DEGURBA)

<!-- TABLE: population_degurba_summary.csv | country_code,nufus_milyon,kentsel_pay | nd=2;labels=country_code;sort=-nufus_milyon;headers=Ülke,Kutu içi nüfus (milyon),Kentsel nüfus payı -->

### 3.2 Kovaryatlar

Seçim modeli, MLlib ve CNN aynı beş kanaldan beslenir. Yapılaşma kanalı JRC'nin GHSL yapılaşmış alan katmanıdır (Pesaresi ve ark., 2024). Ücretsiz hesap gerektiren katmanların yerine açık erişimli eşdeğerleri kullanılmıştır:

**Tablo @TABLO@.** Kovaryat kanalları ve kaynakları

| Kanal | Kaynak | Not |
|---|---|---|
| Nüfus | WorldPop 2020, 1 km, BM tahminlerine uyarlanmış | Nüfus ağırlığı ve yoğunluk |
| Yapılaşma (kodda `ntl`) | JRC GHSL 2020 yapılaşmış alan | VIIRS gece ışığının yerine |
| Yol yoğunluğu | Natural Earth 1:10m yollar | OSM ana yol ağının yerine |
| Yükseklik | AWS Terrain Tiles (terrarium) | Arazi zorluğu |
| Eğim | Yükseklikten türetilmiş | Arazi zorluğu |

### 3.3 Veri kalitesi

Ookla karolarının {{ookla.share_tiles_lt10_tests|pct1}} kadarında, kırsal karoların ise {{ookla.share_rural_tiles_lt10_tests|pct1}} kadarında 10'dan az test vardır; bu karolar tek bir hanenin bağlantısını yansıtabilir ve 4.3'teki büzülmenin gerekçesidir. M-Lab Statistics API'nin veri döndürmediği iller doldurulmadan dışarıda bırakılmıştır; bu nedenle Ookla–NDT karşılaştırması 81 değil **{{kf.rq2_n_provinces|raw}} il** üzerindedir. Panel için {{panel.n_quarters|raw}} çeyreğin hepsi çekilmiş, atlanan nesne olmamıştır. Spark ile yapılan H3 toplamları pandas motoruyla çapraz doğrulanmıştır (en büyük göreli fark {{aggregation.spark_vs_pandas_max_rel_diff|sci1}}).

### 3.4 Lisans ve açık veri durumu

Ookla verisi “Open Data” adını taşısa da CC BY-NC-SA 4.0 lisanslıdır. Ticari kullanımı yasaklayan NC koşulu nedeniyle Açık Tanım'a (Open Definition 2.1; Open Knowledge Foundation, t.y.) göre tam anlamıyla açık veri değil, *ticari olmayan açık erişimli* veridir. GADM'nin ticari olmayan koşulu bu kısıtla çatışmaz; WorldPop ve GHSL (CC BY 4.0) ile Natural Earth (kamu malı) uyumludur. Bu nedenle projenin bütün türetilmiş ürünleri (haritalar, tablolar, tahminler) CC BY-NC-SA 4.0 ile yayımlanır ve `license_guard` her dosyaya lisans damgası basar (son koşuda {{license_audit.files|int}} dosyada {{license_audit.unstamped|int}} damgasız dosya).

## 4. Yöntem

### 4.1 Büyük veri mimarisi

Quadkey'ler vektörel olarak karo merkezine çözülür (Ookla `tile_x/tile_y` ile 10⁻³ derece içinde örtüşür), H3 çözünürlük 7 ve 8'e, poligon içinde nokta eşlemesiyle de ülkeye ve ile atanır. Katmanlar `year_quarter × country_code` Hive düzeninde zstd Parquet olarak bölümlenir. H3 toplulaştırması PySpark'ta ({{aggregation.engine|raw}}, {{aggregation.spark_seconds|1}} sn) yapılır ve pandas motoruyla çapraz doğrulanır (en büyük göreli fark {{aggregation.spark_vs_pandas_max_rel_diff|sci1}}). 2019–2022 dosyaları tek row-group içerdiğinden push-down bayt atlayamaz; bu çeyrekler paralel akışlarla çekilir. Hat, durağan şekillerin yanında iki etkileşimli HTML çıktısı (Leaflet ile H3 hız haritası ve Plotly ile TR-DDI panosu) ve bütün metrikleri tek ekranda gösteren bir Streamlit inceleme paneli de üretir; bu raporda bunların ekran görüntüleri kullanılmıştır (bkz. 5.1, 5.6 ve Ek A).

Veri, bronz/gümüş/altın katmanlarıyla düzenlenir; her katmanın bir kalite ölçütü vardır:

**Tablo @TABLO@.** Veri katmanları ve kalite ölçütleri

| Katman | İçerik | Kalite ölçütü ve değeri |
|---|---|---|
| Bronz | S3'teki değiştirilmemiş Ookla Parquet dosyaları, M-Lab API yanıtları, BTK bülteni | URI ve ETag/SHA-256 soyağacında; {{data.total_rows_raw|int}} ham satır |
| Gümüş | Quadkey → karo merkezi → H3-r7/r8; Hive bölümlü zstd Parquet | {{data.total_rows_clean|int}} temiz satır; karoların {{ookla.share_tiles_lt10_tests|pct1}} kadarında 10'dan az test → EB büzülmesi |
| Altın | Nüfus ağırlıklı oranlar, TR-DDI, `metrics_summary.json` | {{aggregation.rows_r7|int}} r7 ve {{aggregation.rows_r8_tr|int}} Türkiye r8 hücresi; Spark–pandas farkı {{aggregation.spark_vs_pandas_max_rel_diff|sci1}} |

### 4.2 Nüfus ağırlıklandırma ve kır/kent sınıfı

Her karoya WorldPop yoğunluğu × karo alanı olarak $P_i$ atanır; bölgesel hız nüfus ağırlıklı ortalamadır:

$$\bar{V}^{pop}_{r,t} = \frac{\sum_{i \in r} P_i \, \tilde{v}_{i,t}}{\sum_{i \in r} P_i}$$

$\tilde{v}_{i,t}$ Empirical Bayes ile stabilize edilmiş karo hızıdır. Kır/kent sınıfı DEGURBA yönteminin birinci aşamasıdır (Eurostat, 2021): kent merkezi ≥1.500 kişi/km² ve ≥50.000 nüfus, kentsel küme ≥300 kişi/km² ve ≥5.000 nüfus ister; kalan hücreler kırsaldır. Kır/kent oranı kırsal ve kentsel nüfus ağırlıklı hızların oranıdır; 1 eşitliği, 1'in altındaki değerler kırsalın geride kaldığını gösterir. Ookla'nın yayımladığı özetler test ağırlıklıdır; test kentte yoğunlaştığı için test ağırlıklı oran ayrıca “naif oran” olarak raporlanır.

### 4.3 Az testli karolarda belirsizlik

Karoların {{ookla.share_tiles_lt10_tests|pct1}} kadarında (kırsalda {{ookla.share_rural_tiles_lt10_tests|pct1}}) 10'dan az test vardır. Log hız için $y_i | \theta_i \sim N(\theta_i, \sigma^2/n_i)$, $\theta_i \sim N(\mu_s, \tau^2_s)$ hiyerarşik modeli moment yöntemiyle kestirilir; büzülme:

$$B_i = \frac{\sigma^2 / n_i}{\sigma^2 / n_i + \tau^2}, \qquad \hat{\theta}_i = (1-B_i)\, y_i + B_i \, \mu_s$$

Bölgesel oranların güven aralıkları H3-r4 blokları üzerinde uzamsal küme bootstrap'iyle hesaplanır. Bağımsız birim karo değil bloktur; komşu karolar birbirine benzediği için karo düzeyinde yeniden örnekleme güven aralığını yapay olarak daraltırdı.

### 4.4 Yöntem farkı (AS-2)

Ookla çoklu TCP bağlantısıyla yakındaki sunucuyu, NDT tek bağlantıyla çoğunlukla transit yol üzerindeki M-Lab sunucusunu ölçer. Kaynaklar `(il, çeyrek)` ve `(ülke, çeyrek)` anahtarlarıyla birleştirilir (BigQuery yolunda `(h3, çeyrek)`). Log ölçekte Bland-Altman (Bland ve Altman, 1986), M-Lab'ın sekiz yarım onluk dilimi üzerinde KS, log10 Mbps üzerinde Wasserstein-1 ve her yöntem için kır/kent oranı (Goodman ekolojik regresyonu) hesaplanır. Bland-Altman farkı ve uyum sınırları log ölçekte tanımlanır, sonra çarpan olarak geri çevrilir:

$$d_j = \log v^{O}_j - \log v^{N}_j, \qquad \mathrm{oran} = e^{\bar{d}}, \qquad \mathrm{uyum} = e^{\bar{d} \pm 1{,}96\, s_d}$$

Ekolojik regresyonda il $j$'nin log medyan hızı ilin kentsel nüfus payı $u_j$ üzerine regrese edilir; $u_j$ 0'dan 1'e çıkarken beklenen log hız farkı eğimdir ve kır/kent oranı bu eğimden elde edilir:

$$\log \bar{v}_j = a + b\, u_j + \varepsilon_j, \qquad \mathrm{oran}_{\text{kır/kent}} = e^{-b}$$

### 4.5 Seçim yanlılığı: çürütme motoru

Birim her nüfuslu H3-r7 hücresidir; hücrede test varsa $S_i = 1$ ve hız yalnızca o zaman gözlenir. Beş tahmin karşılaştırılır: (1) naif test ağırlıklı, (2) nüfus ağırlıklı, (3) **IPW** ($w_i = P_i / \hat{e}(X_i)$), (4) çift sağlam ve uzamsal çapraz uydurmalı **AIPW**:

$$\psi_i = \hat{m}(X_i) + \frac{S_i}{\hat{e}(X_i)} \left( y_i - \hat{m}(X_i) \right)$$

(çıktı modeli ya da eğilim modelinden biri doğruysa tutarlıdır; Robins ve ark., 1994; Chernozhukov ve ark., 2018) ve (5) **Heckman** iki aşamalı model:

$$\lambda_i = \frac{\phi(Z_i \gamma)}{\Phi(Z_i \gamma)}, \qquad y_i = X_i \beta + \rho \sigma_\epsilon \lambda_i + u_i$$

IPW ve AIPW yalnızca **gözlenen** değişkenlere göre seçimi düzeltir; Heckman **gözlenmeyen** seçimi bir dışlama kısıtıyla (log nüfus = test maruziyeti) modeller. Bu varsayıma bağımlılığı ölçmek için iki **duyarlılık analizi** yapılır: (a) δ-ayarında (örüntü karışımı, MNAR devrilme noktası) testsiz hücrelerin log hızı $\hat{m}(X) + \delta$ varsayılır ve uçurumu kapatan δ aranır; (b) Heckman ρ ızgarasında oran, ρ'nun sabit tutulan değerleri için yeniden hesaplanır. Hayal kırıklığı testi cihaz başına test sayısını beklenenden sapan hıza regrese eder. Yöntemler gerçeği bilinen sentetik dünyalarda sınanmıştır: Seçim yalnızca gözlenenlere bağlıyken AIPW, gözlenmeyenlere bağlıyken Heckman gerçek oranı geri kazanır (`tests/test_academic_layers.py`).

δ-ayarında testsiz kırsal hücreler için varsayılan log hız ve uçurumu kapatan çarpan:

$$\tilde{y}_i = \hat{m}(X_i) + \delta \quad (S_i = 0), \qquad c^{*} = e^{\delta^{*}}$$

$\delta^{*}$ oranın 1'e ulaştığı δ değeridir; devrilme çarpanı $c^{*}$, testsiz kırsal hücrelerin aynı özellikteki testli hücrelerden kaç kat hızlı olması gerektiğini söyler.

### 4.6 Makine öğrenmesi, derin öğrenme ve açıklanabilirlik

- **PySpark MLlib:** H3-r7 log hızı için `GBTRegressor` ve `RandomForestRegressor`; öznitelikler nüfus yoğunluğu, yapılaşma (JRC GHSL 2020 yapılaşmış alan katmanı; VIIRS gece ışığı verisinin yerine kullanıldı, kodda `ntl` adını taşır), yol yoğunluğu, kır/kent, yükseklik, eğim, SLX gecikmeleri ve **blok-tutarlı** hedef gecikmesi (yalnızca hücrenin kendi CV bloğu dışındaki eğitim komşuları; böylece eğitim ve test aynı dağılımı görür). Doğrulama %20 uzamsal blok ayrık test + blok `foldCol` CV.
- **PyTorch CNN:** 5 kanallı 9×9 yamalar; uzamsal blok CV (GroupKFold, H3-r4) ve sızıntıyı göstermek için rastgele CV.
- **XAI:** MLlib modeline tam **TreeSHAP** (toplanabilirlik hatası {{xai.shap_GBT.additivity_max_abs_err|sci1}}), CNN'e **Saliency** (|gradyan × girdi|) ve **Grad-CAM**; model kartı için kır/kent ve test sayısı hata dilimleri.

### 4.7 Boylamsal katman: yakınsama

Her çeyrek için nüfus ağırlıklı kır/kent oranı, Gini ve Theil hesaplanır. Log(oran), HAC (Newey-West) hatalarıyla zamana regrese edilir (pozitif eğim = uçurum daralıyor); iller arasında σ-yakınsama (81 ilde SS(log hız)) ve β-yakınsama ($g_i = a + b \ln v_{i,0}$; $b<0$ ise geride kalanlar daha hızlı büyür; Barro ve Sala-i-Martin, 1992) test edilir. β testi il genel hızında {{panel.beta_convergence_tr_fixed.genel.n|raw}} ille, kırsal hızda ise {{panel.beta_convergence_tr_fixed.kirsal.start|raw}} ve {{panel.beta_convergence_tr_fixed.kirsal.end|raw}} çeyreklerinin ikisinde de kırsal verisi olan {{panel.beta_convergence_tr_fixed.kirsal.n|raw}} ille yapılır.

### 4.8 Türkiye köprüsü

Ookla Türkiye karoları BTK İl Bazında Yıllık İstatistik Bülteni ve kırsal nüfus payıyla birleştirilir. **TR-DDI** yalnızca ölçülen performans göstergelerinden oluşur (sabit ve mobil kır-kent açığı, hız açığı, kör nokta nüfus payı, 25 Mbps altı nüfus payı; PCA ağırlıklı, 0–100); BTK göstergeleri tutarlılık testinin döngüsel olmaması için endekse dâhil edilmez. Mekânsal otokorelasyon kraliçe komşuluğuyla genel (Global) ve yerel (Local) Moran's I (9.999 permütasyon) ile incelenir.

### 4.9 Doğrulama ve değerlendirme ölçütleri

- **Oranlar:** Nokta tahmini ve H3-r4 blokları üzerinde uzamsal küme bootstrap ile %95 güven aralığı. Karar kuralı: Aralık 1'i içermiyorsa fark vardır.
- **Yöntem uyumu:** Bland-Altman ortalama farkı (çarpan), %95 uyum sınırları ve orantısal yanlılık testi (farkın ortalamaya regresyonu); dağılım farkı için KS D ve Wasserstein-1 (log10 Mbps, “onluk” birimi).
- **Modeller:** Log hız üzerinde R², RMSE ve MAE (Mbps); her model ortalama taban çizgisiyle karşılaştırılır. Test kümesi eğitimden uzamsal olarak ayrıktır; rastgele CV yalnız sızıntının büyüklüğünü göstermek için raporlanır.
- **Adalet dilimleri:** Hatalar kır/kent ve test sayısı (1, 2–9, 10+) dilimlerinde ayrı raporlanır; yanlılık çarpanı, log ölçekteki ortalama tahmin hatasının üstel değeridir ve tahminin ortalamada kaç kat yüksek ya da düşük olduğunu gösterir.
- **Mekânsal yapı:** Moran's I ve LISA için 9.999 permütasyonlu sözde p değerleri.

### 4.10 Hesaplama ortamı ve adım süreleri

Örneklem koşusu tek makinede, Spark `local[*]` kipinde çalışmıştır. Adım süreleri darboğazın veri okumada değil modellemede olduğunu gösterir:

**Tablo @TABLO@.** Örneklem koşusunda hat adımlarının süreleri (saniye)

| Adım | Süre (sn) | Adım | Süre (sn) |
|---|---|---|---|
| Sınırlar | {{run.timings_s.boundaries|1}} | Seçim yanlılığı | {{run.timings_s.selection|1}} |
| Nüfus | {{run.timings_s.population|1}} | MLlib | {{run.timings_s.ml|1}} |
| Kovaryatlar | {{run.timings_s.covariates|1}} | CNN | {{run.timings_s.cnn|1}} |
| Ookla çekimi | {{run.timings_s.ookla|1}} | Açıklanabilirlik | {{run.timings_s.xai|1}} |
| H3 toplulaştırma | {{run.timings_s.aggregate|1}} | Türkiye köprüsü | {{run.timings_s.turkey|1}} |
| AS-1 | {{run.timings_s.rq1|1}} | Panel | {{run.timings_s.panel|1}} |
| AS-2 (yöntem) | {{run.timings_s.methods|1}} | Şekiller | {{run.timings_s.figures|1}} |

## 5. Bulgular

### 5.1 AS-1: Ülkelere göre kırsal-kentsel uçurum

Sabit genişbant, {{run.quarters_cross_section.1|raw}} (nüfus ağırlıklı, EB; %95 uzamsal bootstrap GA):

**Tablo @TABLO@.** Sabit genişbantta ülkelere göre kır/kent hız oranı ({{run.quarters_cross_section.1|raw}})

<!-- TABLE: rq1_country_rural_urban_gap.csv | country_name,kirsal_mbps,kentsel_mbps,oran,oran_ci_low,oran_ci_high,naif_test_agirlikli_oran | nd=2;filter=net_type:fixed&year_quarter:@LATEST@;sort=oran;headers=Ülke,Kırsal Mbps,Kentsel Mbps,Oran,GA alt,GA üst,Naif oran -->

<sub>Not: Sınır kutusundaki sekiz komşudan yalnız dördü tabloda yer alır. Bir ülke-çeyrek ancak kırsal ve kentsel sınıfların her birinde en az 50 nüfuslu karo ve en az 5 H3-r4 blok bulunduğunda raporlanır; bu eşik uzamsal küme bootstrap'inin anlamlı olması içindir (`src/pipeline.py`, `step_rq1`). {{run.quarters_cross_section.1|raw}} sabit ağda {{country_names.BG|raw}} kentsel karolarının dağıldığı blok sayısı 5'in altında kalır; {{country_names.AZ|raw}}, {{country_names.IR|raw}} ve {{country_names.SY|raw}} için kutu içindeki nüfuslu karo sayısı eşiğin altındadır. 5.3'teki ülke karşılaştırması kır/kent ayrımı gerektirmediği için yedi komşuyu içerir; {{country_names.AZ|raw}} orada da yoktur, çünkü {{run.join_quarter|raw}} çeyreğinde kutu içinde sabit Ookla karosu bulunmaz.</sub>

![Sabit ağda ülkelere göre nüfus ağırlıklı kırsal ve kentsel hız ile kır/kent oranı ({{run.quarters_cross_section.1|raw}})](canva_assets/03_ulke_kir_kent_ucurumu_fixed.png)

Türkiye, tabloda yer alan ülkeler arasında en düşük orana sahiptir. {{run.quarters_cross_section.0|raw}} ile {{run.quarters_cross_section.1|raw}} arasında kırsal sabit hız {{rq1.tr[net_type=fixed,year_quarter=@CS0@].kirsal_mbps|1}} Mbps'ten {{kf.rq1_tr_fixed_rural_mbps_latest|1}} Mbps'e, kentsel hız {{rq1.tr[net_type=fixed,year_quarter=@CS0@].kentsel_mbps|1}} Mbps'ten {{kf.rq1_tr_fixed_urban_mbps_latest|1}} Mbps'e çıkmış, oran ise {{kf.rq1_tr_fixed_ratio_join_quarter|2}} düzeyinden {{kf.rq1_tr_fixed_ratio_latest|2}} düzeyine inmiştir. Mutlak hızlar iki sınıfta da artarken göreli uçurum açılmıştır.

**Payda etkisi.** Ookla'nın test ağırlıklı özetiyle hesaplanan naif oran Türkiye'de {{run.quarters_cross_section.0|raw}} için {{rq1.tr[net_type=fixed,year_quarter=@CS0@].naif_test_agirlikli_oran|2}}, {{run.quarters_cross_section.1|raw}} için {{rq1.tr[net_type=fixed,year_quarter=@LATEST@].naif_test_agirlikli_oran|2}} olup nüfus ağırlıklı orandan yüksektir. Testler kentte ve kentin hızlı bölgelerinde yoğunlaştığı için test ağırlığı uçurumu küçük gösterir; soru “bir kişinin yaşadığı hız” olduğunda doğru payda nüfustur. Türkiye'de kırsal karoların {{rq1.tr[net_type=fixed,year_quarter=@LATEST@].kirsal_tile_payi_lt10_test|pct1}} kadarında 10'dan az test bulunması, EB büzülmesinin neden gerekli olduğunu da gösterir.

![Bölgede H3-r7 hücrelerinde nüfus ağırlıklı sabit indirme hızı](canva_assets/01_bolge_h3_sabit_hiz.png)

![Az testli hücrelerde %95 güven aralığının göreli genişliği](canva_assets/02_belirsizlik_haritasi.png)

İlk harita hızın kentlerde ve kıyı kuşağında yoğunlaştığını gösterir. Belirsizlik haritasında ise az testli hücrelerin neredeyse tamamı renk ölçeğinin üst ucundadır, yani güven aralığı tahminin kendisine göre çok geniştir; aralık yalnız büyük kent merkezlerinde belirgin biçimde daralır. Ölçüm kent merkezlerinin dışında her yerde zayıftır ve uçurumun en derin olduğu kırsal alanlar bu zayıf ölçümün içinde kalır.

Aynı H3-r7 katmanı hat tarafından etkileşimli bir Leaflet haritası olarak da yazılır (`outputs/maps/turkiye_h3_sabit_hiz_interaktif.html`). Haritada bir altıgenin üzerine gelindiğinde H3 kimliği, nüfus ağırlıklı sabit hız ve test sayısı görünür; renk ölçeği 2–300 Mbps aralığının log10 değeridir (0,3–2,5). Türkiye görünümünde ölçümlerin kıyı kuşağında, büyükşehirlerde ve ana ulaşım koridorlarında yoğunlaştığı, İç Anadolu ile Doğu Anadolu'nun geniş bölümlerinde ise hücrelerin seyrekleştiği görülür. Ankara yakın planı aynı örüntüyü il ölçeğinde gösterir: Kent merkezinde bitişik ve koyu (hızlı) hücrelerden oluşan bir çekirdek, çevresinde ise yollar ve küçük yerleşimler boyunca dizilen, hızı hücreden hücreye çok değişen dağınık tekil hücreler vardır. Hücreler arasındaki boşluklar, nüfus olduğu hâlde sabit test bulunmayan alanlardır; 5.4'te incelenen seçim sorunu ve 5.5'teki kör noktalar haritada doğrudan görülür.

![Etkileşimli H3 sabit hız haritası, Türkiye görünümü ({{run.quarters_cross_section.1|raw}}; ekran görüntüsü)](canva_assets/23_interaktif_h3_harita_turkiye.png)

![Etkileşimli H3 sabit hız haritası, Ankara ve çevresi yakın planı ({{run.quarters_cross_section.1|raw}}; ekran görüntüsü)](canva_assets/24_interaktif_h3_harita_ankara.png)

<sub>Altlık harita: © OpenStreetMap katkıcıları (ODbL). Hücre değerleri: Ookla Open Data (CC BY-NC-SA 4.0), WorldPop nüfus ağırlığıyla.</sub>

**Mobil ağ.** Mobil genişbantta Türkiye'nin oranı {{run.quarters_cross_section.1|raw}} için {{rq1.tr[net_type=mobile,year_quarter=@LATEST@].oran|2}} [{{rq1.tr[net_type=mobile,year_quarter=@LATEST@].oran_ci_low|2}}; {{rq1.tr[net_type=mobile,year_quarter=@LATEST@].oran_ci_high|2}}] olup {{run.quarters_cross_section.0|raw}} değerinin ({{rq1.tr[net_type=mobile,year_quarter=@CS0@].oran|2}}) çok altındadır; bu sıçrama 5.2'de panel üzerinde incelenir. {{country_names.IQ|raw}} mobil ağda kırsal hızın kentselden yüksek olduğu (oran {{csv:rq1_country_rural_urban_gap.csv[country_code=IQ,net_type=mobile,year_quarter=@LATEST@].oran|2}}) tek ülkedir.

**Tablo @TABLO@.** Mobil genişbantta ülkelere göre kır/kent hız oranı ({{run.quarters_cross_section.1|raw}})

<!-- TABLE: rq1_country_rural_urban_gap.csv | country_name,kirsal_mbps,kentsel_mbps,oran,oran_ci_low,oran_ci_high,naif_test_agirlikli_oran | nd=2;filter=net_type:mobile&year_quarter:@LATEST@;sort=oran;headers=Ülke,Kırsal Mbps,Kentsel Mbps,Oran,GA alt,GA üst,Naif oran -->

![Mobil ağda ülkelere göre nüfus ağırlıklı kırsal ve kentsel hız ile kır/kent oranı ({{run.quarters_cross_section.1|raw}})](canva_assets/03_ulke_kir_kent_ucurumu_mobile.png)

**Eşitsizlik.** Sabit ağda, {{run.quarters_cross_section.1|raw}}: Theil'in kır-kent **arası** payı bütün ülkelerde %50'nin altındadır; yani eşitsizliğin büyük kısmı sınıfların kendi içindedir. Arası pay Türkiye'de ({{csv:inequality_gini_theil.csv[country_code=TR,net_type=fixed,year_quarter=@LATEST@].between_share|pct1}}) ve {{country_names.IQ|raw}}'ta ({{csv:inequality_gini_theil.csv[country_code=IQ,net_type=fixed,year_quarter=@LATEST@].between_share|pct1}}) küçüktür; tablodaki diğer ülkelerde {{csv:inequality_gini_theil.csv[country_code=GE,net_type=fixed,year_quarter=@LATEST@].between_share|pct1}} ile {{csv:inequality_gini_theil.csv[country_code=AM,net_type=fixed,year_quarter=@LATEST@].between_share|pct1}} arasındadır. Şekildeki en yüksek paylar, kutu içinde çok az nüfusu ve karosu olan {{country_names.AZ|raw}} ({{csv:inequality_gini_theil.csv[country_code=AZ,net_type=fixed,year_quarter=@LATEST@].n|int}} karo) ile {{country_names.BG|raw}}'a ({{csv:inequality_gini_theil.csv[country_code=BG,net_type=fixed,year_quarter=@LATEST@].n|int}} karo) aittir (bkz. 3.1). Türkiye'de Gini katsayısı {{csv:inequality_gini_theil.csv[country_code=TR,net_type=fixed,year_quarter=@LATEST@].gini|3}} düzeyindedir ve arası payın küçük olması, kırsalın kendi içinde de çok farklı bağlantı koşulları barındırdığını, tek bir “kırsal ortalama”nın bu çeşitliliği gizlediğini gösterir.

**Tablo @TABLO@.** Sabit ağda hız eşitsizliği ve Theil ayrışması ({{run.quarters_cross_section.1|raw}})

<!-- TABLE: inequality_gini_theil.csv | country_code,n,gini,theil,between_share | nd=3;labels=country_code;filter=net_type:fixed&year_quarter:@LATEST@&country_code:TR|GR|GE|AM|IQ;headers=Ülke,Karo,Gini,Theil,Kır-kent arası pay -->

![Sabit ağda sınır kutusundaki dokuz ülkenin Gini katsayısı (solda) ve Theil'in kır-kent arası payı (sağda) ({{run.quarters_cross_section.1|raw}})](canva_assets/04_esitsizlik_gini_theil.png)

![Türkiye'de kırsal ve kentsel sabit hız için Lorenz eğrileri](canva_assets/05_turkiye_lorenz.png)

Lorenz eğrisinde kırsal eğri, nüfusun bütün dilimlerinde kentsel eğrinin altında kalır: Kırsalda hız, nüfus içinde kentten daha eşitsiz dağılmıştır ve “hız kütlesinin” büyük kısmı kırsal nüfusun en hızlı küçük diliminde toplanır.

### 5.2 Boylamsal: uçurum daralıyor mu?

**Tablo @TABLO@.** Ülkelere göre kır/kent oranının eğilimi ve yakınsama kararı ({{panel.quarters.0|raw}}–{{panel.quarters.1|raw}})

<!-- TABLE: panel_convergence_tests.csv | country_code,net_type,ratio_first,ratio_last,ratio_trend_pct_per_year,trend_p,rural_cagr_pct,urban_cagr_pct,verdict | nd=3;labels=country_code,net_type;p=trend_p;headers=Ülke,Ağ,İlk oran,Son oran,Yıllık eğilim (%),p,Kırsal yıllık büyüme (%),Kentsel yıllık büyüme (%),Karar -->

![Ülkelere göre kır/kent hız oranı, {{panel.quarters.0|raw}}–{{panel.quarters.1|raw}} (sabit ve mobil; Türkiye için %95 GA bandı)](canva_assets/20_panel_kir_kent_orani.png)

Türkiye'de sabit genişbant için karar: **{{panel.convergence[country_code=TR,net_type=fixed].verdict|raw}}** (eğilim yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|pc1}}, p = {{kf.panel_tr_fixed_trend_p|p}}; log eğimin %95 GA [{{csv:panel_convergence_tests.csv[country_code=TR,net_type=fixed].trend_ci_low|3}}; {{csv:panel_convergence_tests.csv[country_code=TR,net_type=fixed].trend_ci_high|3}}]); mobil için *{{panel.convergence[country_code=TR,net_type=mobile].verdict|raw}}* (yılda {{kf.panel_tr_mobile_ratio_trend_pct_yr|pc1}}). Kırsal hız yılda {{kf.panel_tr_fixed_rural_cagr_pct|pc1}}, kentsel hız yılda {{kf.panel_tr_fixed_urban_cagr_pct|pc1}} büyümüştür. İller arası: σ-yakınsama kararı *{{panel.sigma_convergence_tr_fixed.kirsal.verdict|raw}}* (kırsal hız SS eğilimi {{panel.sigma_convergence_tr_fixed.kirsal.slope_per_year|3}}/yıl, p = {{panel.sigma_convergence_tr_fixed.kirsal.p_value|p}}); β-yakınsama β = {{panel.beta_convergence_tr_fixed.kirsal.beta|3}} (p = {{panel.beta_convergence_tr_fixed.kirsal.p_value|p}}), karar: *{{panel.beta_convergence_tr_fixed.kirsal.verdict|raw}}*.

Türkiye'nin yıllık seyri (her yılın ilk çeyreği ve son çeyrek):

**Tablo @TABLO@.** Türkiye sabit genişbantta yıllara göre kır/kent oranı

<!-- TABLE: panel_country_rural_urban_ratio.csv | year_quarter,n_tiles,tests,kirsal_mbps,kentsel_mbps,oran,oran_ci_low,oran_ci_high,gini | nd=2;int=n_tiles,tests;filter=country_code:TR&net_type:fixed&year_quarter:2019Q1|2020Q1|2021Q1|2022Q1|2023Q1|2024Q1|2025Q1|2026Q1|@LATEST@;headers=Çeyrek,Karo,Test,Kırsal Mbps,Kentsel Mbps,Oran,GA alt,GA üst,Gini -->

**Tablo @TABLO@.** Türkiye mobil genişbantta yıllara göre kır/kent oranı

<!-- TABLE: panel_country_rural_urban_ratio.csv | year_quarter,n_tiles,tests,kirsal_mbps,kentsel_mbps,oran,oran_ci_low,oran_ci_high,gini | nd=2;int=n_tiles,tests;filter=country_code:TR&net_type:mobile&year_quarter:2019Q1|2020Q1|2021Q1|2022Q1|2023Q1|2024Q1|2025Q1|2026Q1|@LATEST@;headers=Çeyrek,Karo,Test,Kırsal Mbps,Kentsel Mbps,Oran,GA alt,GA üst,Gini -->

<sub>Not: Panel güven aralıkları kesit analizinden ayrı ve daha az bootstrap tekrarıyla hesaplanır; bu yüzden son çeyreğin sınırları 5.1'deki kesit tablolarından ikinci ondalıkta ayrılabilir.</sub>

![Türkiye'de kırsal ve kentsel hız, 2019–bugün (sabit ve mobil)](canva_assets/21_panel_turkiye_hiz.png)

Sabit ağda düşüş 2022'den sonra başlar: Oran 2019Q1–2021Q1 arasında {{csv:panel_country_rural_urban_ratio.csv[country_code=TR,net_type=fixed,year_quarter=2019Q1].oran|2}}–{{csv:panel_country_rural_urban_ratio.csv[country_code=TR,net_type=fixed,year_quarter=2020Q1].oran|2}} aralığında kalmış, 2022Q1'de {{csv:panel_country_rural_urban_ratio.csv[country_code=TR,net_type=fixed,year_quarter=2022Q1].oran|2}}, 2024Q1'de {{csv:panel_country_rural_urban_ratio.csv[country_code=TR,net_type=fixed,year_quarter=2024Q1].oran|2}} düzeyine inmiştir; bu dönemde kentsel hız kırsaldan belirgin biçimde hızlı büyümüştür. Son iki yılda düşüş yavaşlamıştır (2025Q1 {{csv:panel_country_rural_urban_ratio.csv[country_code=TR,net_type=fixed,year_quarter=2025Q1].oran|2}}, 2026Q1 {{csv:panel_country_rural_urban_ratio.csv[country_code=TR,net_type=fixed,year_quarter=2026Q1].oran|2}}). Mobil ağda ise tablo farklıdır: Oran 2024Q1'e kadar yükselmiş ({{csv:panel_country_rural_urban_ratio.csv[country_code=TR,net_type=mobile,year_quarter=2019Q1].oran|2}} → {{csv:panel_country_rural_urban_ratio.csv[country_code=TR,net_type=mobile,year_quarter=2024Q1].oran|2}}), kentsel mobil hız 2025Q1'de {{csv:panel_country_rural_urban_ratio.csv[country_code=TR,net_type=mobile,year_quarter=2025Q1].kentsel_mbps|1}} Mbps iken 2026Q1'de {{csv:panel_country_rural_urban_ratio.csv[country_code=TR,net_type=mobile,year_quarter=2026Q1].kentsel_mbps|1}} Mbps'e sıçramış ve oran {{csv:panel_country_rural_urban_ratio.csv[country_code=TR,net_type=mobile,year_quarter=2025Q1].oran|2}} düzeyinden {{csv:panel_country_rural_urban_ratio.csv[country_code=TR,net_type=mobile,year_quarter=2026Q1].oran|2}} düzeyine inmiştir. Bu kırılma nedeniyle mobil oranı tek bir doğrusal eğilimle özetlemek yanıltıcıdır; nitekim mobil eğilim testi anlamlı değildir. Kırılmanın kaynağı (yeni bir mobil teknolojinin kentlerde yaygınlaşması, test uygulamasının değişmesi ya da başka bir etken) bu veriyle belirlenemez; mobil sonuçlar bu nedenle sabit ağa göre daha temkinli okunmalıdır.

**Komşu ülkeler.** {{country_names.GE|raw}} sabit ağda anlamlı yakınsama gösteren tek ülkedir (oran {{csv:panel_convergence_tests.csv[country_code=GE,net_type=fixed].ratio_first|2}} → {{csv:panel_convergence_tests.csv[country_code=GE,net_type=fixed].ratio_last|2}}); burada kırsal hız kentselden hızlı büyümüştür. {{country_names.AM|raw}} ve {{country_names.GR|raw}} sabit ağda Türkiye gibi ıraksama gösterir. Mobil ağda anlamlı eğilim yalnız {{country_names.IQ|raw}} için vardır ve yönü yakınsamadır (yılda {{csv:panel_convergence_tests.csv[country_code=IQ,net_type=mobile].ratio_trend_pct_per_year|pc1}}, p = {{csv:panel_convergence_tests.csv[country_code=IQ,net_type=mobile].trend_p|p}}); diğer ülkelerin mobil eğilimleri anlamlı değildir. Komşu ülke değerlerinin yalnız kutu içindeki sınır bölgelerine ait olduğu hatırlanmalıdır (3.1).

**İller arası yakınsama.** Kırsal hızda iller arası standart sapma {{panel.sigma_convergence_tr_fixed.kirsal.first|3}} değerinden {{panel.sigma_convergence_tr_fixed.kirsal.last|3}} değerine çıkmıştır (σ-ıraksama); il genel hızında da aynı yön görülür (eğim {{panel.sigma_convergence_tr_fixed.genel.slope_per_year|3}}/yıl, p = {{panel.sigma_convergence_tr_fixed.genel.p_value|p}}). Kırsal hızdaki β-yakınsama zayıftır: β'nın %95 GA [{{panel.beta_convergence_tr_fixed.kirsal.ci_low|3}}; {{panel.beta_convergence_tr_fixed.kirsal.ci_high|3}}], R² = {{panel.beta_convergence_tr_fixed.kirsal.r2|3}}, ima edilen yarı ömür {{panel.beta_convergence_tr_fixed.kirsal.half_life_years|1}} yıldır. İl genel hızında ise β-yakınsama yoktur (β = {{panel.beta_convergence_tr_fixed.genel.beta|3}}, p = {{panel.beta_convergence_tr_fixed.genel.p_value|p}}). Kısacası geride kalan illerin kırsalı ortalamada biraz daha hızlı büyüse de iller arası dağılım genişlemektedir.

![Türkiye'de iller arası σ-yakınsama (kırsal ve il genel hızının standart sapması) ve kırsal hızda β-yakınsama](canva_assets/22_yakinsama_sigma_beta.png)

### 5.3 AS-2: Ookla ve M-Lab NDT

Bland-Altman ortalama oranı {{kf.rq2_n_provinces|raw}} ilde **{{kf.rq2_ookla_over_ndt_ratio|x2}}** (%95 GA [{{kf.rq2_ba_ci_low|x2}}; {{kf.rq2_ba_ci_high|x2}}]), uyum sınırları {{kf.rq2_loa_low|x2}}–{{kf.rq2_loa_high|x2}}; orantısal yanlılık p = {{kf.rq2_prop_bias_p|p}}. Türkiye havuzunda KS D = {{kf.rq2_ks_d_tr|2}}, Wasserstein-1 = {{kf.rq2_w1_tr|2}} onluk. İl başına yapılan KS testlerinde iki dağılım arasındaki farkın p < 0,001 düzeyinde anlamlı olduğu illerin payı {{rq2.fixed.share_provinces_ks_p_lt_0_001|pct0}} olarak bulunmuştur. Ülke düzeyinde yöntem farkı:

**Tablo @TABLO@.** Ülke düzeyinde Ookla ve M-Lab NDT medyan hızları ({{run.join_quarter|raw}})

<!-- TABLE: rq2_ookla_vs_ndt_countries_fixed.csv | country_code,median_mbps_ookla,median_mbps_ndt,oran_ookla_ndt,ks_d,wasserstein_log10 | nd=2;labels=country_code;sort=oran_ookla_ndt;headers=Ülke,Ookla medyan,NDT medyan,Ookla/NDT,KS D,W1 (log10) -->

![Ookla ve M-Lab NDT il medyanları için Bland-Altman grafiği ({{kf.rq2_n_provinces|raw}} il, {{run.join_quarter|raw}})](canva_assets/06_bland_altman_iller.png)

![Türkiye'de Ookla ve M-Lab NDT hız dağılımları](canva_assets/07_ookla_ndt_dagilim.png)

Dağılım grafiği farkın kaynağını gösterir: Ookla testleri (test ağırlıklı karolar) 56–178 Mbps diliminde yoğunlaşırken NDT testleri bir ile iki dilim aşağıda toplanır. Fark sabit bir çarpan gibi davranır; orantısal yanlılığın anlamsız olması, düşük ve yüksek hızlı illerde farkın aynı kaldığını gösterir.

**Dayanıklılık.** Ookla tarafında mobil karolar da eklendiğinde ve karşılaştırma ülke düzeyinde yapıldığında sonuç değişmez:

**Tablo @TABLO@.** Ookla–NDT uyumunun dayanıklılığı (il ve ülke düzeyi)

| Ölçüt | Ookla sabit | Ookla sabit + mobil |
|---|---|---|
| İl düzeyi Bland-Altman oranı | {{rq2.fixed.bland_altman_province.ratio|x2}} | {{rq2.fixed+mobile.bland_altman_province.ratio|x2}} |
| İl düzeyi orantısal yanlılık p | {{rq2.fixed.bland_altman_province.prop_p|p}} | {{rq2.fixed+mobile.bland_altman_province.prop_p|p}} |
| Ülke düzeyi Bland-Altman oranı | {{rq2.fixed.bland_altman_country.ratio|x2}} (n = {{rq2.fixed.n_countries|int}}) | {{rq2.fixed+mobile.bland_altman_country.ratio|x2}} (n = {{rq2.fixed+mobile.n_countries|int}}) |
| Ülke düzeyi uyum sınırları (log) | {{rq2.fixed.bland_altman_country.loa_low|2}}; {{rq2.fixed.bland_altman_country.loa_high|2}} | {{rq2.fixed+mobile.bland_altman_country.loa_low|2}}; {{rq2.fixed+mobile.bland_altman_country.loa_high|2}} |
| Türkiye havuzu KS D | {{rq2.fixed.ks_tr_pooled.ks_d|2}} | {{rq2.fixed+mobile.ks_tr_pooled.ks_d|2}} |
| Türkiye havuzu W1 (log10) | {{rq2.fixed.wasserstein_tr_pooled_log10|2}} | {{rq2.fixed+mobile.wasserstein_tr_pooled_log10|2}} |

<sub>Ülke düzeyinde örneklem küçük olduğundan uyum sınırları geniştir ve log ölçekte 0'ı içerir; ülke düzeyindeki ortalama oran il düzeyindekiyle aynı yöndedir.</sub>

Aynı ekolojik yöntemle (il düzeyi, il kentsel payı üzerine Goodman regresyonu, {{run.join_quarter|raw}}) kır/kent oranı Ookla'da **{{kf.rq2_ratio_ookla_ecological|2}}** (%95 GA [{{kf.rq2_ookla_ratio_ci_low|2}}; {{kf.rq2_ookla_ratio_ci_high|2}}]), NDT'de **{{kf.rq2_ratio_ndt_ecological|2}}** (%95 GA [{{kf.rq2_ndt_ratio_ci_low|2}}; {{kf.rq2_ndt_ratio_ci_high|2}}]) çıkar. Aralıklar örtüşür; NDT'nin aralığı 1'i de içerir, yani NDT ölçümüyle uçurum tek başına ayırt edilemez. İki ekolojik oranın farkı {{rq2.rural_urban_ratio_by_method.difference_ookla_minus_ndt|2}} birimdir. Karşılaştırma için Ookla karolarından doğrudan, test ağırlıklı hesaplanan oran {{run.join_quarter|raw}} için {{rq2.rural_urban_ratio_by_method.ookla_direct_test_weighted.ratio|2}} [{{rq2.rural_urban_ratio_by_method.ookla_direct_test_weighted.ci_low|2}}; {{rq2.rural_urban_ratio_by_method.ookla_direct_test_weighted.ci_high|2}}] olup ekolojik Ookla oranının güven aralığı içinde kalır; ekolojik yöntem Ookla'da doğrudan ölçümle tutarlı sonuç vermektedir.

<sub>Not: Bu ekolojik oranlar il düzeyindedir; 5.1'deki karo düzeyi, nüfus ağırlıklı ve EB ile büzülmüş oranla ({{kf.rq1_tr_fixed_ratio_latest|2}}) aynı ölçekte değildir.</sub>

### 5.4 Çürütme: seçim yanlılığı

Testli hücre payı kırsalda **{{kf.sel_observed_share_rural|pct1}}**, kentte **{{kf.sel_observed_share_urban|pct1}}**. Türkiye, sabit, {{run.quarters_cross_section.1|raw}}:

**Tablo @TABLO@.** Türkiye sabit genişbantta naif ve yanlılıktan arındırılmış kır/kent oranları ({{run.quarters_cross_section.1|raw}})

<!-- TABLE: selection_bias_TR_@LATEST@.csv | yontem,kirsal_mbps,kentsel_mbps,oran_kirsal_kentsel,oran_ci_low,oran_ci_high,ucurum_yuzde | nd=3;headers=Tahmin,Kırsal Mbps,Kentsel Mbps,Oran,GA alt,GA üst,Uçurum (%) -->

<sub>Hücre düzeyi geometrik ortalamalar; 5.1'deki karo düzeyi aritmetik ortalamalarla aynı ölçekte değildir.</sub>

![Türkiye sabit ağda naif ve yanlılıktan arındırılmış kır/kent oranları, %95 GA ile ({{run.quarters_cross_section.1|raw}})](canva_assets/08_secim_yanliligi_duzeltme.png)

Heckman: ρ = {{kf.sel_heckman_rho|3}}, λ bootstrap p = {{kf.sel_heckman_p|p}} ({{run.join_quarter|raw}} için ρ = {{kf.sel_heckman_rho_join_quarter|3}}, p = {{kf.sel_heckman_p_join_quarter|p}}). AIPW'nin çapraz uydurmalı çıktı modelinde R² = {{selection_bias.TR @LATEST@.aipw.outcome_r2_oof|3}}, kırpılan gözlem payı {{selection_bias.TR @LATEST@.aipw.trimmed_share|pct1}}. Hayal kırıklığı testi β = {{kf.frustration_beta|3}}: *{{selection_bias.TR @LATEST@.frustration.interpretation|raw}}*.

![Kırsal ve kentsel hücrelerde test yapılma eğilimi (propensity) dağılımı](canva_assets/09_propensity_dagilimi.png)

Eğilim skoru dağılımı seçimin ne kadar güçlü olduğunu gösterir: Kırsal hücrelerin büyük kısmı 0'a yakın, kentsel hücrelerin büyük kısmı 1'e yakın eğilim skoruna sahiptir (eğilim modelinin AUC değeri {{selection_bias.TR @LATEST@.propensity_auc|3}}). İki dağılımın az örtüşmesi, IPW ve AIPW'nin kırsal tahminlerinin model dışa değerlemesine dayandığı anlamına gelir; bu yüzden aşırı ağırlıklar kırpılmış ve sonuç Heckman ile duyarlılık analizleriyle birlikte okunmuştur.

**Seçim ve çıktı denklemleri.** Heckman modelinin katsayıları hangi özelliklerin test yapılmasını, hangilerinin hızı belirlediğini ayırır ({{run.quarters_cross_section.1|raw}}, Türkiye):

**Tablo @TABLO@.** Heckman iki aşamalı modelin katsayıları (Türkiye, {{run.quarters_cross_section.1|raw}})

| Değişken | Seçim denklemi γ (probit) | Çıktı denklemi β (log hız) |
|---|---|---|
| Sabit | {{selection_bias.TR @LATEST@.heckman.gamma.const|3}} | {{selection_bias.TR @LATEST@.heckman.beta.const|3}} |
| Log nüfus (dışlama kısıtı) | {{selection_bias.TR @LATEST@.heckman.gamma.log_pop|3}} | – |
| Yapılaşma (log, GHSL) | {{selection_bias.TR @LATEST@.heckman.gamma.log_ntl|3}} | {{selection_bias.TR @LATEST@.heckman.beta.log_ntl|3}} |
| Yol yoğunluğu (log) | {{selection_bias.TR @LATEST@.heckman.gamma.log_road|3}} | {{selection_bias.TR @LATEST@.heckman.beta.log_road|3}} |
| Eğim | {{selection_bias.TR @LATEST@.heckman.gamma.slope|3}} | {{selection_bias.TR @LATEST@.heckman.beta.slope|3}} |
| Kentsel sınıf | {{selection_bias.TR @LATEST@.heckman.gamma.urban|3}} | {{selection_bias.TR @LATEST@.heckman.beta.urban|3}} |
| Yükseklik (km) | – | {{selection_bias.TR @LATEST@.heckman.beta.elev_km|3}} |
| λ katsayısı (ρσ) | – | {{selection_bias.TR @LATEST@.heckman.lambda_coef|3}} |

<sub>Seçim denkleminde {{selection_bias.TR @LATEST@.heckman.n_total|int}} nüfuslu hücre, çıktı denkleminde {{selection_bias.TR @LATEST@.heckman.n_obs|int}} testli hücre; probit sözde R² = {{selection_bias.TR @LATEST@.heckman.probit_pseudo_r2|3}}; λ için {{selection_bias.TR @LATEST@.heckman.n_boot_ok|int}} bootstrap tekrarı.</sub>

Seçim denkleminde katsayısı en büyük değişken yapılaşmadır ({{selection_bias.TR @LATEST@.heckman.gamma.log_ntl|3}}), onu nüfus izler ({{selection_bias.TR @LATEST@.heckman.gamma.log_pop|3}}); ikisi de logaritmik ölçekte olduğu için bu sıralama yaklaşık bir karşılaştırmadır. Kentsel sınıfın seçim üzerindeki ek etkisi bunlar kontrol edildiğinde küçüktür ({{selection_bias.TR @LATEST@.heckman.gamma.urban|3}}). Hız denkleminde ise en büyük katsayı kentsel sınıfındır ({{selection_bias.TR @LATEST@.heckman.beta.urban|3}}). λ katsayısının küçük ve bootstrap ile anlamsız olması, bu koşuda gözlenen kovaryatlar verildiğinde gözlenmeyen seçimin uçurumu belirgin biçimde değiştirmediği anlamına gelir.

**Duyarlılık.** δ-analizinde uçurumun kapanması için testsiz kırsal hücrelerin, aynı özellikteki testli kırsal hücrelerden **{{kf.sens_tipping_multiplier|1}} kat** daha hızlı olması gerekir. Heckman ρ ızgarasında (−0,8…0,8) oran {{selection_bias.TR @LATEST@.sensitivity.ratio_range_rho.0|2}}–{{selection_bias.TR @LATEST@.sensitivity.ratio_range_rho.1|2}} aralığında kalır.

**Tablo @TABLO@.** δ-duyarlılık analizinden seçili değerler (Türkiye, {{run.quarters_cross_section.1|raw}})

<!-- TABLE: sensitivity_delta_TR_@LATEST@.csv | delta_log,carpan_exp_delta,rural_mbps,urban_mbps,ratio,gap_pct | nd=2;filter=delta_log:-0.5|-0.0|0.5|1.0|1.5|2.0|2.5|3.0;headers=δ (log),Çarpan,Kırsal Mbps,Kentsel Mbps,Oran,Uçurum (%) -->

**Tablo @TABLO@.** Heckman ρ ızgarasından seçili değerler (Türkiye, {{run.quarters_cross_section.1|raw}})

<!-- TABLE: sensitivity_rho_TR_@LATEST@.csv | rho,rural_mbps,urban_mbps,ratio,gap_pct | nd=2;filter=rho:-0.8|-0.4|-0.0|0.4|0.8;headers=ρ,Kırsal Mbps,Kentsel Mbps,Oran,Uçurum (%) -->

![Duyarlılık analizi: δ-ayarında oranın değişimi (MNAR devrilme noktası) ve Heckman ρ ızgarası](canva_assets/17_duyarlilik_analizi.png)

**Kapsam ve çeyreğe göre dayanıklılık.** Aynı çürütme motoru {{run.quarters_cross_section.0|raw}} çeyreğine ve dokuz ülkenin tamamını içeren bölge havuzuna da uygulanmıştır:

**Tablo @TABLO@.** Çürütme motorunun kapsam ve çeyreğe göre sonuçları

| Ölçüt | Türkiye {{run.quarters_cross_section.0|raw}} | Türkiye {{run.quarters_cross_section.1|raw}} | Bölge (9 ülke) {{run.quarters_cross_section.1|raw}} |
|---|---|---|---|
| Nüfuslu hücre | {{selection_bias.TR @CS0@.n_cells|int}} | {{selection_bias.TR @LATEST@.n_cells|int}} | {{selection_bias.Bölge (9 ülke) @LATEST@.n_cells|int}} |
| Testli hücre payı, kırsal | {{selection_bias.TR @CS0@.observed_share_rural|pct1}} | {{selection_bias.TR @LATEST@.observed_share_rural|pct1}} | {{selection_bias.Bölge (9 ülke) @LATEST@.observed_share_rural|pct1}} |
| Testli hücre payı, kentsel | {{selection_bias.TR @CS0@.observed_share_urban|pct1}} | {{selection_bias.TR @LATEST@.observed_share_urban|pct1}} | {{selection_bias.Bölge (9 ülke) @LATEST@.observed_share_urban|pct1}} |
| Eğilim modeli AUC | {{selection_bias.TR @CS0@.propensity_auc|3}} | {{selection_bias.TR @LATEST@.propensity_auc|3}} | {{selection_bias.Bölge (9 ülke) @LATEST@.propensity_auc|3}} |
| Naif oran | {{selection_bias.TR @CS0@.table.0.oran_kirsal_kentsel|2}} | {{selection_bias.TR @LATEST@.table.0.oran_kirsal_kentsel|2}} | {{selection_bias.Bölge (9 ülke) @LATEST@.table.0.oran_kirsal_kentsel|2}} |
| IPW oranı | {{selection_bias.TR @CS0@.table.2.oran_kirsal_kentsel|2}} | {{selection_bias.TR @LATEST@.table.2.oran_kirsal_kentsel|2}} | {{selection_bias.Bölge (9 ülke) @LATEST@.table.2.oran_kirsal_kentsel|2}} |
| Heckman oranı | {{selection_bias.TR @CS0@.table.3.oran_kirsal_kentsel|2}} | {{selection_bias.TR @LATEST@.table.3.oran_kirsal_kentsel|2}} | {{selection_bias.Bölge (9 ülke) @LATEST@.table.3.oran_kirsal_kentsel|2}} |
| AIPW oranı | {{selection_bias.TR @CS0@.table.4.oran_kirsal_kentsel|2}} | {{selection_bias.TR @LATEST@.table.4.oran_kirsal_kentsel|2}} | {{selection_bias.Bölge (9 ülke) @LATEST@.table.4.oran_kirsal_kentsel|2}} |
| Heckman ρ | {{selection_bias.TR @CS0@.heckman.rho|3}} | {{selection_bias.TR @LATEST@.heckman.rho|3}} | {{selection_bias.Bölge (9 ülke) @LATEST@.heckman.rho|3}} |
| λ bootstrap p | {{selection_bias.TR @CS0@.heckman.lambda_p_bootstrap|p}} | {{selection_bias.TR @LATEST@.heckman.lambda_p_bootstrap|p}} | {{selection_bias.Bölge (9 ülke) @LATEST@.heckman.lambda_p_bootstrap|p}} |
| AIPW kırpılan pay | {{selection_bias.TR @CS0@.aipw.trimmed_share|pct1}} | {{selection_bias.TR @LATEST@.aipw.trimmed_share|pct1}} | {{selection_bias.Bölge (9 ülke) @LATEST@.aipw.trimmed_share|pct1}} |
| δ devrilme çarpanı | {{selection_bias.TR @CS0@.sensitivity.tipping_multiplier|x1}} | {{selection_bias.TR @LATEST@.sensitivity.tipping_multiplier|x1}} | {{selection_bias.Bölge (9 ülke) @LATEST@.sensitivity.tipping_multiplier|x1}} |
| Hayal kırıklığı β | {{selection_bias.TR @CS0@.frustration.beta_speed_resid|3}} | {{selection_bias.TR @LATEST@.frustration.beta_speed_resid|3}} | {{selection_bias.Bölge (9 ülke) @LATEST@.frustration.beta_speed_resid|3}} |

Üç kapsamda da bütün düzeltilmiş oranlar 1'in çok altında kalır ve devrilme çarpanı büyüktür. {{run.quarters_cross_section.0|raw}} çeyreğinde Heckman λ katsayısı anlamlıdır ve bu çeyrekte düzeltilmiş oranlar naif orandan biraz yüksektir; yani o çeyrekte seçim uçurumu bir miktar büyütmüştür, ama kapatacak ölçüde değil. {{run.quarters_cross_section.1|raw}} çeyreğinde ise IPW ve AIPW naif orandan düşüktür. Seçimin yönü çeyreğe göre değişebilir; uçurumun varlığı değişmez. Hayal kırıklığı katsayısı her kapsamda pozitiftir; beklenenden hızlı hücrelerde daha çok test yapılır, yavaşlığa bağlı aşırı test kanıtı yoktur.

### 5.5 Kör noktalar, modeller ve açıklanabilirlik

**Tablo @TABLO@.** Kör nokta modellerinin doğrulama sonuçları (rastgele CV satırı yalnız sızıntıyı göstermek içindir)

| Model ve doğrulama düzeni | R² (log) | RMSE (log) | MAE (Mbps) |
|---|---|---|---|
| Ortalama (taban) | {{mllib.baseline_mean.r2_log|3}} | {{mllib.baseline_mean.rmse_log|3}} | {{mllib.baseline_mean.mae_mbps|1}} |
| MLlib GBT | {{mllib.GBTRegressor.metrics.r2_log|3}} | {{mllib.GBTRegressor.metrics.rmse_log|3}} | {{mllib.GBTRegressor.metrics.mae_mbps|1}} |
| MLlib RandomForest | {{mllib.RandomForestRegressor.metrics.r2_log|3}} | {{mllib.RandomForestRegressor.metrics.rmse_log|3}} | {{mllib.RandomForestRegressor.metrics.mae_mbps|1}} |
| CNN, uzamsal blok CV | {{cnn.spatial_cv.overall.r2_log|3}} | {{cnn.spatial_cv.overall.rmse_log|3}} | {{cnn.spatial_cv.overall.mae_mbps|1}} |
| CNN, rastgele CV (sızıntılı) | {{cnn.random_cv.overall.r2_log|3}} | {{cnn.random_cv.overall.rmse_log|3}} | {{cnn.random_cv.overall.mae_mbps|1}} |

<sub>Not: MLlib ve CNN satırları doğrudan karşılaştırılamaz. MLlib modelleri H3-r7 çözünürlüğünde, sınır kutusundaki bütün ülkelerin hücrelerinde ve tek bir uzamsal ayrık test kümesinde ölçülmüştür (eğitim {{mllib.n_train|int}}, test {{mllib.n_test|int}} hücre). CNN ise yalnız Türkiye'nin H3-r8 hücrelerinde ({{cnn.n_train|int}} hücre) H3-r4 blokları üzerinde 5 katlı GroupKFold ile, katlar dışı tahminlerin tamamı üzerinden ölçülmüştür ve eğitimde test sayısına göre ağırlık kullanır. R² her düzenin kendi hedef varyansına göre hesaplanır; ince çözünürlükteki CNN hedefinin varyansı daha büyük olduğundan CNN'in R²'si daha yüksekken RMSE ve MAE değerlerinin daha kötü olması çelişki değildir.</sub>

Bütün modeller ortalama taban çizgisini yener, ama açıklama gücü sınırlıdır: Kovaryatlar hızdaki değişkenliğin ancak dörtte biri kadarını açıklar; kalan kısım operatör, teknoloji ve paket gibi açık veride bulunmayan etkenlere bağlıdır. MLlib'de blok CV ile seçilen hiperparametreler GBT için en büyük derinlik {{mllib.GBTRegressor.best_params.maxDepth|int}} ve {{mllib.GBTRegressor.best_params.maxIter|int}} yineleme, RandomForest için {{mllib.RandomForestRegressor.best_params.numTrees|int}} ağaç ve en büyük derinlik {{mllib.RandomForestRegressor.best_params.maxDepth|int}} olarak bulunmuştur. Taban çizgisine göre MAE GBT'de {{mllib.baseline_mean.mae_mbps|1}} Mbps'ten {{mllib.GBTRegressor.metrics.mae_mbps|1}} Mbps'e iner.

![Model başarımı: uzamsal blok CV ve rastgele CV](canva_assets/11_model_dogrulama.png)

**Sızıntı.** CNN'de rastgele CV, uzamsal blok CV'ye göre R²'yi {{cnn.leakage_r2_inflation|3}} birim yüksek gösterir. Komşu hücreler birbirine benzediğinden rastgele bölmede test hücresinin komşusu eğitimde kalır; bu fark, uzamsal veride rastgele doğrulamanın ne kadar iyimser olduğunun ölçüsüdür. Katlara göre sonuçlar:

**Tablo @TABLO@.** CNN'in katlara göre doğrulama sonuçları

| Kat | Uzamsal blok R² | Uzamsal blok MAE (Mbps) | Rastgele R² | Rastgele MAE (Mbps) |
|---|---|---|---|---|
| 1 | {{cnn.spatial_cv.folds.0.r2_log|3}} | {{cnn.spatial_cv.folds.0.mae_mbps|1}} | {{cnn.random_cv.folds.0.r2_log|3}} | {{cnn.random_cv.folds.0.mae_mbps|1}} |
| 2 | {{cnn.spatial_cv.folds.1.r2_log|3}} | {{cnn.spatial_cv.folds.1.mae_mbps|1}} | {{cnn.random_cv.folds.1.r2_log|3}} | {{cnn.random_cv.folds.1.mae_mbps|1}} |
| 3 | {{cnn.spatial_cv.folds.2.r2_log|3}} | {{cnn.spatial_cv.folds.2.mae_mbps|1}} | {{cnn.random_cv.folds.2.r2_log|3}} | {{cnn.random_cv.folds.2.mae_mbps|1}} |
| 4 | {{cnn.spatial_cv.folds.3.r2_log|3}} | {{cnn.spatial_cv.folds.3.mae_mbps|1}} | {{cnn.random_cv.folds.3.r2_log|3}} | {{cnn.random_cv.folds.3.mae_mbps|1}} |
| 5 | {{cnn.spatial_cv.folds.4.r2_log|3}} | {{cnn.spatial_cv.folds.4.mae_mbps|1}} | {{cnn.random_cv.folds.4.r2_log|3}} | {{cnn.random_cv.folds.4.mae_mbps|1}} |

**Hata dilimleri.** Modeller en çok ihtiyaç duyulan yerde en zayıftır:

**Tablo @TABLO@.** MLlib GBT hata dilimleri (uzamsal ayrık test)

<!-- TABLE: model_card_error_slices_GBTRegressor.csv | dilim,n,rmse_log,mae_mbps,bias_carpan,r2_log | nd=3;int=n;headers=Dilim,Hücre,RMSE (log),MAE (Mbps),Yanlılık çarpanı,R² (log) -->

**Tablo @TABLO@.** CNN hata dilimleri (uzamsal blok CV)

<!-- TABLE: model_card_error_slices_CNN.csv | dilim,n,rmse_log,mae_mbps,bias_carpan,r2_log | nd=3;int=n;headers=Dilim,Hücre,RMSE (log),MAE (Mbps),Yanlılık çarpanı,R² (log) -->

Kırsal dilimde R² iki modelde de kentsel dilimin çok altındadır. Tek testli hücrelerde R² negatiftir ve yanlılık çarpanı 1'in üstündedir: Bu hücrelerin “gözlenen” hızı tek bir testin gürültüsünü taşır. On ve daha çok testli hücrelerde ise çarpan 1'in altına iner; model hızlı ve çok ölçülen hücreleri biraz düşük tahmin eder. Bu dilimler model kartında da yer alır ve tahminlerin hane ya da abone düzeyinde karar için kullanılamayacağını gösterir.

Türkiye'de **{{kf.blindspot_population|m1}} milyon kişi ({{kf.blindspot_pop_share|pct1}})** hiç sabit test olmayan H3-r8 hücrelerinde yaşar ({{cnn.n_zero_test|int}} hücre); CNN bu hücrelerde medyan sabit hızı kırsalda {{cnn.blindspot_summary.pred_median_mbps_rural|1}}, kentte {{cnn.blindspot_summary.pred_median_mbps_urban|1}} Mbps olarak tahmin eder. Karşılaştırma için testli hücrelerin gözlenen medyanı {{cnn.blindspot_summary.observed_median_mbps|1}} Mbps'tir.

**SHAP (GBT).** En etkili öznitelikler ve bunların kır/kent yönü (modelin beklenen değeri {{xai.shap_GBT.base_value_mbps|1}} Mbps; {{xai.shap_GBT.n_explained|int}} test hücresi açıklandı):

**Tablo @TABLO@.** MLlib GBT için TreeSHAP değerleri (ilk altı öznitelik)

<!-- TABLE: xai_shap_slices_GBT.csv | feature,mean_abs,Kırsal,Kentsel | nd=3;head=6;labels=feature;headers=Öznitelik,Ort. mutlak SHAP,Kırsal (işaretli),Kentsel (işaretli) -->

**Tablo @TABLO@.** MLlib RandomForest için TreeSHAP değerleri (ilk altı öznitelik)

<!-- TABLE: xai_shap_slices_RF.csv | feature,mean_abs,Kırsal,Kentsel | nd=3;head=6;labels=feature;headers=Öznitelik,Ort. mutlak SHAP,Kırsal (işaretli),Kentsel (işaretli) -->

İki ağaç modeli de aynı etkenleri öne çıkarır, ama sıralama farklıdır: GBT'de kentsel sınıf tek başına baskınken RandomForest etkiyi nüfus yoğunluğu, kentsel sınıf ve komşu kentsel pay arasında paylaştırır. Bu, ilişkili özniteliklerde tek bir “en önemli değişken” yorumunun modele bağlı olduğunu gösterir. Kırsal hücrelerde bütün yerleşim öznitelikleri tahmini aşağı çeker (işaretli SHAP negatif), kentsel hücrelerde yukarı iter.

![MLlib GBT öznitelik önemi (H3-r7)](canva_assets/10_mllib_oznitelik_onemi.png)

**CNN Saliency** kanal payları (Grad-CAM merkez odağı kırsal {{xai.cnn.gradcam_centre_focus_rural|pct1}}, kentsel {{xai.cnn.gradcam_centre_focus_urban|pct1}}):

**Tablo @TABLO@.** CNN Saliency kanal payları

<!-- TABLE: xai_cnn_channel_attribution.csv | kanal,Kırsal,Kentsel | nd=3;labels=kanal;headers=Kanal,Kırsal,Kentsel -->

Grad-CAM haritası örneklerin kırsalda {{xai.cnn.gradcam_zero_map_share_rural|pct1}}, kentte {{xai.cnn.gradcam_zero_map_share_urban|pct1}} kadarında tamamen sıfır çıkar: Kırsal yamaların çoğunda son evrişim katmanı tahmini yükselten bir bölge bulamaz. Bu nedenle CNN için Saliency birlikte raporlanmıştır; Saliency'ye göre kırsalda eğim kanalının payı kentseldekinden yüksektir.

![Kör noktalar: Türkiye H3-r8 hücrelerinde Ookla ile ölçülen sabit hız (üstte) ve hiç test olmayan nüfuslu hücrelerde CNN tahmini (altta)](canva_assets/16_kor_nokta_cnn.png)

![MLlib GBT için TreeSHAP: özniteliklerin ortalama mutlak katkısı (solda) ve kırsal ile kentsel hücrelerdeki yönü (sağda)](canva_assets/18_shap_mllib.png)

![CNN açıklanabilirliği: kırsal ve kentsel hücrelerde Saliency kanal payları (solda) ile örnek 9×9 km pencerelerde nüfus kanalı ve Grad-CAM haritaları (sağda)](canva_assets/19_cnn_saliency_gradcam.png)

### 5.6 Türkiye köprüsü: TR-DDI ve BTK tutarlılığı

**Tablo @TABLO@.** TR-DDI'ye göre dijital uçurumu en yüksek on il ({{turkey.quarter|raw}})

<!-- TABLE: turkey_province_master_tr_ddi.csv | il_adi,tr_ddi,fixed_pop_w_mbps,fixed_kir_kent_orani,kor_nokta_nufus_payi,sabit_genisbant_100,lisa | nd=2;labels=lisa;sort=-tr_ddi;head=10;headers=İl,TR-DDI,Sabit hız (Mbps),Kır/kent oranı,Kör nokta payı,BTK sabit GB/100,LISA -->

**Tablo @TABLO@.** TR-DDI'ye göre dijital uçurumu en düşük beş il ({{turkey.quarter|raw}})

<!-- TABLE: turkey_province_master_tr_ddi.csv | il_adi,tr_ddi,fixed_pop_w_mbps,fixed_kir_kent_orani,kor_nokta_nufus_payi,fiber_payi | nd=2;sort=tr_ddi;head=5;headers=İl,TR-DDI,Sabit hız (Mbps),Kır/kent oranı,Kör nokta payı,Fiber payı -->

Uçurumun en yüksek olduğu on ilin dördü Doğu ve Güneydoğu Anadolu'dan (Mardin, Ağrı, Kars, Ardahan), üçü Karadeniz'den (Zonguldak, Sinop, Amasya), ikisi Marmara'dan (Çanakkale, Sakarya), biri İç Anadolu'dandır (Yozgat). En düşük beş ilin dördü en büyük dört kenttir (İstanbul, Ankara, İzmir, Bursa); beşincisi Yalova'dır. Dikkat çekici olan, bu dört büyük kentte sabit kır/kent oranının Türkiye geneli oranından ({{kf.rq1_tr_fixed_ratio_latest|2}}) bile düşük olmasıdır: Büyük kentlerde endeksi düşüren, yüksek ortalama hız ile düşük kör nokta ve yavaş nüfus paylarıdır, kırsal hücrelerin hızlı olması değil.

![81 ilde Türkiye Dijital Uçurum Endeksi (TR-DDI, 0–100; {{turkey.quarter|raw}})](canva_assets/12_tr_ddi_haritasi.png)

**Endeksin yapısı ve dayanıklılığı.** İlk temel bileşen beş göstergedeki varyansın {{turkey.ddi_meta.pc1_variance_explained|pct1}} kadarını açıklar. PCA ağırlıklı endeks ile eşit ağırlıklı endeksin il sıralamaları neredeyse aynıdır (Spearman ρ = {{turkey.ddi_meta.spearman_pca_vs_equal|3}}); herhangi bir gösterge çıkarıldığında da sıralama büyük ölçüde korunur (bir gösterge dışarıda bırakıldığında Spearman ρ {{turkey.ddi_meta.leave_one_out_spearman.blind_spot_share|2}} ile {{turkey.ddi_meta.leave_one_out_spearman.mobile_rural_gap|2}} arasındadır). Hiçbir ilde eksik gösterge doldurulmamıştır ({{turkey.ddi_meta.n_imputed_provinces|int}} il).

**Tablo @TABLO@.** TR-DDI bileşenleri, PCA ağırlıkları ve tek bileşen çıkarma testi

| Bileşen | PCA ağırlığı | Bileşen çıkarıldığında sıralama uyumu (Spearman ρ) |
|---|---|---|
| Sabit ağ kır-kent açığı | {{turkey.ddi_meta.weights_pca.fixed_rural_gap|3}} | {{turkey.ddi_meta.leave_one_out_spearman.fixed_rural_gap|3}} |
| Mobil ağ kır-kent açığı | {{turkey.ddi_meta.weights_pca.mobile_rural_gap|3}} | {{turkey.ddi_meta.leave_one_out_spearman.mobile_rural_gap|3}} |
| Hız açığı | {{turkey.ddi_meta.weights_pca.speed_deficit|3}} | {{turkey.ddi_meta.leave_one_out_spearman.speed_deficit|3}} |
| Kör nokta nüfus payı | {{turkey.ddi_meta.weights_pca.blind_spot_share|3}} | {{turkey.ddi_meta.leave_one_out_spearman.blind_spot_share|3}} |
| 25 Mbps altı nüfus payı | {{turkey.ddi_meta.weights_pca.slow_share|3}} | {{turkey.ddi_meta.leave_one_out_spearman.slow_share|3}} |

**BTK ile tutarlılık (H6).** TR-DDI resmî altyapı göstergeleriyle beklenen yönde, negatif ilişkilidir:

**Tablo @TABLO@.** TR-DDI ile BTK göstergeleri arasındaki ilişki (81 il)

<!-- TABLE: turkey_btk_consistency_correlations.csv | btk_gosterge,spearman_rho,spearman_p,pearson_r,pearson_p | nd=3;labels=btk_gosterge;p=spearman_p,pearson_p;headers=BTK göstergesi,Spearman ρ,p,Pearson r,p -->

Ölçülen il hızı da BTK göstergeleriyle tutarlıdır: Fiber payı yüksek illerde nüfus ağırlıklı sabit hız yüksektir. Fiber hat uzunluğunun nüfusa oranı ise hızla anlamlı ilişki göstermez; hattın varlığı, abonenin fibere bağlanmış olması kadar belirleyici değildir.

**Tablo @TABLO@.** İl düzeyinde ölçülen sabit hız ile BTK göstergeleri arasındaki ilişki (81 il)

<!-- TABLE: turkey_speed_vs_btk_correlations.csv | btk_gosterge,spearman_rho,spearman_p,pearson_r,pearson_p | nd=3;labels=btk_gosterge;p=spearman_p,pearson_p;headers=BTK göstergesi,Spearman ρ,p,Pearson r,p -->

![TR-DDI ile BTK altyapı endeksinin karşılaştırması (81 il; turuncu = son km adayı)](canva_assets/14_tr_ddi_btk_altyapi.png)

Aynı karşılaştırma etkileşimli bir Plotly panosu olarak da üretilir (`outputs/maps/turkiye_dijital_ucurum_panosu.html`). Panonun solunda 81 ilin TR-DDI haritası, sağında TR-DDI ile BTK altyapı endeksinin saçılım grafiği yer alır; bir ilin üzerine gelindiğinde TR-DDI, nüfus ağırlıklı sabit hız, kır/kent oranı, 100 kişi başına sabit genişbant abonesi ve fiber payı birlikte görünür. Turuncu noktalar son kilometre darboğazı adaylarıdır: Bu iller saçılım grafiğinin sağ üst bölgesinde, yani resmî altyapı göstergeleri ortalamanın üstünde olduğu hâlde ölçülen uçurumu yüksek konumdadır.

![Etkileşimli Türkiye dijital uçurum panosu: TR-DDI haritası ve BTK altyapı endeksiyle saçılım ({{turkey.quarter|raw}}; ekran görüntüsü, turuncu = son km adayı)](canva_assets/25_interaktif_tr_ddi_panosu.png)

**Mekânsal yapı.** Global Moran's I = **{{kf.tr_ddi_moran_I|3}}** (beklenen değer {{turkey.moran_tr_ddi.expected_I|3}}, z = {{turkey.moran_tr_ddi.z_sim|2}}, p = {{kf.tr_ddi_moran_p|p}}); sabit kır/kent oranı da benzer bir kümelenme gösterir (I = {{turkey.moran_fixed_rural_urban_ratio.I|3}}, p = {{turkey.moran_fixed_rural_urban_ratio.p_sim|p}}). Yerel analizde {{turkey.lisa_counts.Anlamsız|int}} il anlamsız çıkar; anlamlı iller şunlardır:

**Tablo @TABLO@.** TR-DDI için anlamlı yerel Moran (LISA) kümeleri

<!-- TABLE: turkey_province_master_tr_ddi.csv | il_adi,lisa,tr_ddi,fixed_kir_kent_orani,p_sim | nd=3;labels=lisa;filter=lisa:HH|HL|LH|LL;sort=lisa;headers=İl,Küme,TR-DDI,Sabit kır/kent oranı,Sözde p -->

![TR-DDI için yerel Moran (LISA) kümeleri (81 il, 9.999 permütasyon)](canva_assets/13_tr_ddi_lisa.png)

Yüksek–Yüksek (uçurum kümesi) iller kuzeydoğuda yan yanadır; Düşük–Düşük kümesi ağırlıkla İstanbul ve Doğu Marmara'da toplanır. Bu yapı, bölgesel bir yatırım programının il sınırları yerine komşu illeri birlikte ele alması gerektiğini düşündürür. Yerel test 81 ilin her biri için ayrı yapıldığından (çoklu karşılaştırma) %5 düzeyinde yalnız şans eseri birkaç yanlış pozitif beklenebilir; bu nedenle tek tek iller değil, küme örüntüsü yorumlanmalıdır.

![Kır-kent uçurumu en derin 15 ilde nüfus ağırlıklı kırsal ve kentsel sabit hız (EB)](canva_assets/15_il_kir_kent_ucurumu.png)

**Son kilometre darboğazı adayları** (resmî altyapı üst üçte birlik, ölçülen uçurum yüksek): {{turkey.last_mile_provinces|raw}}.

### 5.7 Hipotezlerin değerlendirilmesi

**Tablo @TABLO@.** Hipotezler, kanıtlar ve kararlar

| Hipotez | Kanıt | Karar |
|---|---|---|
| H1 Uçurum var | Oran {{kf.rq1_tr_fixed_ratio_latest|2}} [{{kf.rq1_tr_fixed_ratio_ci_low|2}}; {{kf.rq1_tr_fixed_ratio_ci_high|2}}] | Desteklendi |
| H2 Uçurum daralıyor | Sabit ağda yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|pc1}} (p = {{kf.panel_tr_fixed_trend_p|p}}) | Reddedildi: Uçurum açılıyor. |
| H3 Yöntemden bağımsız | Ookla {{kf.rq2_ratio_ookla_ecological|2}} [{{kf.rq2_ookla_ratio_ci_low|2}}; {{kf.rq2_ookla_ratio_ci_high|2}}], NDT {{kf.rq2_ratio_ndt_ecological|2}} [{{kf.rq2_ndt_ratio_ci_low|2}}; {{kf.rq2_ndt_ratio_ci_high|2}}] | Kısmen: Oranlar ayırt edilemez, ama NDT ile uçurum kanıtlanamaz. |
| H4 Seçime dayanıklı | IPW {{kf.sel_ipw_ratio|2}}, AIPW {{kf.sel_aipw_ratio|2}}, Heckman {{kf.sel_heckman_ratio|2}}; devrilme çarpanı {{kf.sens_tipping_multiplier|x1}} | Desteklendi |
| H5 Hayal kırıklığı | β = {{kf.frustration_beta|3}} (pozitif) | Reddedildi |
| H6 Dış geçerlilik | TR-DDI ile fiber abone/100: ρ = {{csv:turkey_btk_consistency_correlations.csv[btk_gosterge=fiber_abone_100].spearman_rho|2}} (p = {{csv:turkey_btk_consistency_correlations.csv[btk_gosterge=fiber_abone_100].spearman_p|p}}) | Desteklendi |
| Model ölçütü | GBT R² {{mllib.GBTRegressor.metrics.r2_log|3}}, taban {{mllib.baseline_mean.r2_log|3}} | Karşılandı; açıklama gücü sınırlı |

## 6. Tartışma: SKA 9.c, SKA 10.2 ve etik

**AS-1 ve zaman boyutu.** Türkiye'de kırsal/kentsel oran {{kf.rq1_tr_fixed_ratio_latest|2}} olup tabloda yer alan ülkeler arasındaki en düşük orandır. 2019'dan bu yana mutlak hızlar hem kırda (yılda {{kf.panel_tr_fixed_rural_cagr_pct|pc1}}) hem kentte (yılda {{kf.panel_tr_fixed_urban_cagr_pct|pc1}}) artmıştır; oranın eğilimine ilişkin karar şudur: *{{panel.convergence[country_code=TR,net_type=fixed].verdict|raw}}*. Kentsel hız kırsaldan daha hızlı büyüdüğü için mutlak erişimdeki iyileşme göreli uçurumu kapatmamış, tersine açmıştır. İller arasında ise kırsal hızda β-yakınsama gözlenir (β = {{panel.beta_convergence_tr_fixed.kirsal.beta|3}}, p = {{panel.beta_convergence_tr_fixed.kirsal.p_value|p}}): Kırsalı geride kalan iller ortalamada daha hızlı büyümektedir; buna karşın iller arası dağılım (σ: *{{panel.sigma_convergence_tr_fixed.kirsal.verdict|raw}}*) genişlemektedir ve her ilin içinde kent kırdan daha hızlı ilerlemektedir. **SKA 9.c** için izlenmesi gereken gösterge ortalama hız değil, **nüfus ağırlıklı kırsal hız ve kır/kent oranıdır**.

**AS-2 ve ölçüm yöntemi.** Ookla ile NDT aynı olguyu ölçmez: Ookla yakın sunucuya çoklu bağlantıyla erişim hattının tavanını, NDT tek bağlantıyla uçtan uca yolu ölçer. İki yöntem arasında belirgin bir düzey farkı vardır (Ookla il medyanları NDT'nin {{kf.rq2_ookla_over_ndt_ratio|2}} katı). Kır/kent oranı için tablo daha az kesindir: Aynı ekolojik yöntemle oran Ookla'da {{kf.rq2_ratio_ookla_ecological|2}} [{{kf.rq2_ookla_ratio_ci_low|2}}; {{kf.rq2_ookla_ratio_ci_high|2}}], NDT'de {{kf.rq2_ratio_ndt_ecological|2}} [{{kf.rq2_ndt_ratio_ci_low|2}}; {{kf.rq2_ndt_ratio_ci_high|2}}] çıkar. Aralıklar örtüştüğü için iki yöntemin oranları arasında istatistiksel olarak ayırt edilebilir bir fark gösterilemez; ancak NDT'nin aralığı 1'i içerdiğinden uçurumun varlığı NDT ölçümüyle tek başına kanıtlanamaz. Uçurumun büyüklüğü ve kesinliği bu nedenle ölçüm yöntemine bağlıdır; tek bir yönteme dayanan politika hedefi kırılgandır.

**Seçim yanlılığı.** Kırsal nüfusun büyük kısmı hiç ölçülmemektedir (testli hücre payı {{kf.sel_observed_share_rural|pct1}}). Bu, başlı başına bir **SKA 10.2** kapsama sorunudur: Ölçülmeyen ihtiyaç planlamaya girmez. Ancak hiçbir düzeltme uçurumu kapatmaz: Heckman ({{kf.sel_heckman_ratio|2}}) naif tahminle ({{kf.sel_naive_ratio|2}}) neredeyse aynıdır; gözlenen değişkenlere göre düzelten IPW ({{kf.sel_ipw_ratio|2}}) ve AIPW ({{kf.sel_aipw_ratio|2}}) ise uçurumu daha da **büyük** gösterir, çünkü testsiz kırsal hücreler testli kırsal hücrelerden daha seyrek nüfuslu ve daha az yapılaşmıştır. Duyarlılık analizi uçurumun kapanması için testsiz kırsal hücrelerin benzer testli hücrelerden {{kf.sens_tipping_multiplier|1}} kat daha hızlı olması gerektiğini gösterir; bu, olağan dışı güçlü bir varsayımdır. “Kırsalda internet yavaş” yargısının **güçlü biçimi** (uçurum yalnızca seçim yanlılığından ibarettir) bu veride **çürütülür**; **naif biçimi** (tek bir test ortalaması uçurumu doğru verir) de çürütülür, çünkü büyüklük ağırlıklandırmaya, çeyreğe ve yönteme duyarlıdır. Hayal kırıklığı testi “yavaş bağlantısı olan daha çok test eder” mekanizmasını desteklemez (β = {{kf.frustration_beta|3}}).

**Kör noktalar ve açıklanabilirlik.** {{kf.blindspot_population|m1}} milyon kişinin yaşadığı hücrelerde hiç ölçüm yoktur. CNN tahminleri bu boşluğu bir öncül olarak doldurur. SHAP'e göre MLlib modelinde en güçlü etken kır/kent sınıfıdır, onu hücrenin ve çevresinin yapılaşması ile nüfus yoğunluğu izler; CNN Saliency'de de yapılaşma ve nüfus kanalları baskındır, eğim ise kırsalda daha belirleyicidir. Model kartındaki kır/kent hata dilimleri kırsal tahminlerin daha belirsiz olduğunu ve tek testli hücrelerde hatanın en yüksek olduğunu açıkça raporlar; tahminler ölçümün yerine geçmez.

**Türkiye köprüsü.** TR-DDI'nin BTK fiber yaygınlığıyla beklenen yönde ilişkili olması endeksin dış geçerliliğini destekler. Resmî altyapı göstergeleri iyi olduğu hâlde ölçülen uçurumu yüksek iller ({{turkey.last_mile_provinces|raw}}) son kilometre (il merkezinden köye erişim ağı) darboğazına işaret eder.

**Resmî göstergelerle ilişki.** BTK'nın 100 kişi başına sabit genişbant aboneliği, SKA 17.6.1 göstergesinin il düzeyindeki yakın karşılığıdır. Bu gösterge TR-DDI ile negatif ilişkilidir (Spearman ρ = {{csv:turkey_btk_consistency_correlations.csv[btk_gosterge=sabit_genisbant_100].spearman_rho|2}}), ancak ilişki fiber abone sayısındaki kadar güçlü değildir (ρ = {{csv:turkey_btk_consistency_correlations.csv[btk_gosterge=fiber_abone_100].spearman_rho|2}}). Abonelik sayısı bağlantının *var olup olmadığını*, ölçülen hız ise *ne kadar iyi* olduğunu söyler; iki gösterge birbirinin yerine geçmez. Önerilen nüfus ağırlıklı kırsal hız ve kör nokta nüfus payı, mevcut kapsama (9.c.1) ve abonelik (17.6.1) göstergelerinin bıraktığı boşluğu doldurmaya adaydır.

**Açık veri ve veri yönetişimi.** Proje FAIR ilkelerini şöyle karşılar: Veri *bulunabilir* (her veri setinin S3 adresi ve özeti soyağacındadır), *erişilebilir* (Ookla kovası kimlik bilgisi olmadan okunur), *birlikte çalışabilir* (Parquet, H3 ve ISO 3166-2 kodları kullanılır) ve *yeniden kullanılabilir* (lisans damgası, veri künyesi ve model kartı vardır). Bütün metriklerin değeri tek bir dosyada (`metrics_summary.json`) tutulur ve rapor, sunum ile belgeler bu dosyadan doldurulur. Bu yapı, paydası ve filtresi bir kez tanımlanan bir *anlam katmanı* işlevi görür: Aynı “kır/kent oranı” her belgede aynı tanımla ve aynı değerle görünür. Ookla'nın ticari olmayan kullanım koşulu ise bir veri alanında makinece okunur bir kullanım politikasıyla (ör. ODRL) ifade edilebilir; bu, türetilmiş ürünlerin lisans zincirinin otomatik izlenmesini sağlardı.

**Etik.** Tüm veriler toplulaştırılmıştır; kişisel veri yoktur. Az testli karolar büzülme ve güven aralıklarıyla sunulur, ölçülen ve tahmin edilen değerler ayrı katmanlardadır. Ookla lisansı gereği tüm türetilmiş ürünler ticari olmayan ve aynı lisanslıdır; `license_guard` son pipeline koşusunda {{license_audit.files|int}} dosyada {{license_audit.unstamped|int}} damgasız dosya bulmuştur. Verinin nereden ve ne zaman geldiği `results/data_manifest.json` ile bağımsız olarak doğrulanabilir. M-Lab'ın ham ölçüm tabloları istemci IP adresini içerir; proje yalnız toplulaştırılmış Statistics API histogramlarını kullandığı için bu risk doğmamıştır. Az testli bir karo tek bir hanenin bağlantısını yansıtabileceğinden harita ve tablolarda karo yerine H3 hücresi ve büzülmüş değerler kullanılmıştır.

### 6.1 Geçerlilik tehditleri

- **Yapı geçerliliği:** Ookla karo ortalaması “erişilebilir hız” değil, test yapan kullanıcıların ölçtüğü hızdır; NDT ise uçtan uca yolu ölçer. Kır/kent tanımı DEGURBA'dır; TÜİK'in idari tanımıyla sonuçlar farklılaşabilir. Yapılaşma kanalı gece ışığı değil GHSL yapılaşmış alanıdır.
- **İç geçerlilik:** Seçim yanlılığı düzeltmeleri gözlenen kovaryatlara ve Heckman'da dışlama kısıtına dayanır. Nüfus yoğunluğu hızı doğrudan etkiliyorsa dışlama kısıtı zayıflar; bu nedenle sonuç tek bir modele değil, beş tahmin ile iki duyarlılık analizinin birlikte gösterdiği yöne dayandırılmıştır.
- **Dış geçerlilik:** Örneklem modu Türkiye ve komşularının sınır kutusuyla sınırlıdır; komşu ülke değerleri sınır bölgelerini temsil eder. Sonuçlar küresel ölçeğe genellenmemelidir.
- **İstatistiksel sonuç geçerliliği:** Güven aralıkları uzamsal bloklarla hesaplanmıştır; yine de 81 ilde yapılan yerel testler çoklu karşılaştırma içerir. Ekolojik oranlar il düzeyi ilişkilerden türetildiği için ekolojik yanılgı riski taşır.
- **Zaman geçerliliği:** Mobil ağdaki tek çeyreklik kırılma eğilim testlerini etkiler; sabit ağ sonuçları bu açıdan daha sağlamdır.

<!-- PAGEBREAK -->

### 6.2 Uçtan uca proje akışının değerlendirmesi

Bir açık veri projesi sorudan iletişime kadar sekiz adımda ele alınabilir; her adımın kendine ait bir ölçütü vardır. Aşağıdaki tablo, bu projenin her adımda neyi ölçtüğünü ve sonucun raporun hangi bölümünde bulunduğunu özetler.

**Tablo @TABLO@.** Uçtan uca proje akışı: adımlar, ölçütler ve projedeki karşılıkları

| Adım | Ölçüt | Projedeki karşılığı | Bölüm |
|---|---|---|---|
| 1. Soru ve payda | Önceden yazılmış karar kuralı; doğru payda | Oran < 1 ve %95 GA 1'i içermiyorsa uçurum vardır; yargı üç düzeltmede de aynı yönde kalmalıdır. Payda nüfustur: Türkiye {{run.quarters_cross_section.1|raw}} naif test ağırlıklı oran {{rq1.tr[net_type=fixed,year_quarter=@LATEST@].naif_test_agirlikli_oran|2}}, nüfus ağırlıklı oran {{kf.rq1_tr_fixed_ratio_latest|2}} | 2, 4.2, 5.1 |
| 2. Kaynak, lisans ve metaveri | Lisans uyumu; soyağacı | Türetilmiş ürünler CC BY-NC-SA 4.0; {{data.n_datasets|raw}} veri seti, {{data.n_live_fetches|raw}} canlı çekim; son koşuda {{license_audit.files|int}} dosyada {{license_audit.unstamped|int}} damgasız dosya; veri künyesi ve model kartı | 3, 3.4 |
| 3. Katmanlar ve kalite | Bronz/gümüş/altın; tamlık ve geçerlilik | {{data.total_rows_raw|int}} ham satır; karoların {{ookla.share_tiles_lt10_tests|pct1}} kadarında 10'dan az test (EB büzülmesi); NDT verisi dönmeyen iller doldurulmadı, karşılaştırma {{kf.rq2_n_provinces|raw}} il üzerinde | 3.3, 4.1 |
| 4. Ölçek | Adım süreleri; darboğaz | Spark toplulaştırması {{aggregation.spark_seconds|1}} sn; en uzun adım CNN ({{run.timings_s.cnn|1}} sn): Darboğaz veri okuma değil modellemedir. | 4.10 |
| 5. Yöntem | Seçim düzeltmesi; sızıntı denetimi | Naif {{kf.sel_naive_ratio|2}}, IPW {{kf.sel_ipw_ratio|2}}, AIPW {{kf.sel_aipw_ratio|2}}, Heckman {{kf.sel_heckman_ratio|2}}; δ eşiği {{kf.sens_tipping_multiplier|x1}}; CNN R² rastgele CV'de {{cnn.random_cv.overall.r2_log|3}}, uzamsal blok CV'de {{cnn.spatial_cv.overall.r2_log|3}} | 4.5, 5.4, 5.5 |
| 6. Gizlilik ve adalet | Toplulaştırma; grup bazında hata | Kişisel veri yok; CNN R² kırsalda {{csv:model_card_error_slices_CNN.csv[dilim=Kırsal].r2_log|3}}, kentte {{csv:model_card_error_slices_CNN.csv[dilim=Kentsel].r2_log|3}}; tahminler ölçümün yerine geçmez | 5.5, 6 |
| 7. Güven aralığı ve görselleştirme | Bağımsız birim; dürüst ölçek | H3-r4 blok bootstrap: {{kf.rq1_tr_fixed_ratio_latest|2}} [{{kf.rq1_tr_fixed_ratio_ci_low|2}}; {{kf.rq1_tr_fixed_ratio_ci_high|2}}]; NDT ile {{kf.rq2_ratio_ndt_ecological|2}} [{{kf.rq2_ndt_ratio_ci_low|2}}; {{kf.rq2_ndt_ratio_ci_high|2}}]; Ookla/NDT farkı log ölçekte Bland-Altman ile | 4.9, 5.1, 5.3 |
| 8. Tekrar üretilebilirlik | Tek kaynak; sabit ortam ve veri | Sayılar `results/metrics_summary.json` dosyasından; `requirements.lock`; çeyrek ve tohum yapılandırmada sabit; tek komut `make all` | Ek A |

## 7. Sınırlılıklar

1. Örneklem modu (`--mode sample`) Türkiye ve sekiz komşu ülkenin sınır kutusu içindeki bölümünü kapsar; küresel karşılaştırma tam modda (Spark ve BigQuery) yapılır ve bu raporda yer almaz. Komşu ülkelerin kutu içindeki nüfusu bazı ülkelerde çok küçüktür (bkz. 3.1); bu ülkelerin değerleri ülke ortalaması olarak okunmamalıdır.
2. GCP kimlik bilgisi bulunmadığından M-Lab il düzeyinde birleştirilmiştir; NDT kır/kent oranı ekolojik çıkarımdır ve NDT istatistik kapsamı {{run.join_quarter|raw}} ile sınırlıdır. Statistics API'nin veri döndürmediği iller nedeniyle karşılaştırma {{kf.rq2_n_provinces|raw}} il üzerindedir.
3. Ookla karo ortalamaları tekil test değildir; açık veri operatör, teknoloji ve paket bilgisi içermez.
4. Kodda `ntl` adını taşıyan kanal gece ışığı değildir: VIIRS verisi ücretsiz hesap gerektirdiği için yerine JRC GHSL 2020 yapılaşmış alan katmanı kullanılmıştır. Yol kanalı, OSM ana yol ağı yerine Natural Earth 1:10m yollarıdır. Kırsal pay TÜİK idari tanımı yerine DEGURBA'dır.
5. Heckman tanımlaması dışlama kısıtına dayanır; bu nedenle δ- ve ρ-duyarlılık analizleri raporlanmıştır. IPW/AIPW için eğilim skoru örtüşmesi zayıftır: AIPW'de eğilim skoru 0,02 sınırında kırpılmış ve bu kırpma gözlemlerin {{selection_bias.TR @LATEST@.aipw.trimmed_share|pct1}} kadarını etkilemiştir; kırsal hücrelerin büyük kısmı için bu tahminler model dışa değerlemesine dayanır.
6. Model açıklama gücü sınırlıdır (MODEL_CARD); kör nokta tahminleri ölçüm değildir. Grad-CAM haritası kırsal örneklerin çoğunda sıfır çıktığı için CNN açıklamaları kırsalda Saliency'ye dayanır.
7. Mobil panelde 2026'daki kentsel hız sıçramasının nedeni açık veriden belirlenemez; mobil eğilim sonuçları bu kırılmaya duyarlıdır.

## 8. Sonuç ve politika önerileri

**Ana fikir.** Çalışmanın sonucu beş parçada özetlenebilir:

- **Kime:** Genişbant politikasını yürüten ve SKA 9.c ile 10.2'yi izleyen birimlere (ör. BTK).
- **Ne:** Türkiye'de kırsal sabit internet hızı kentin çok gerisindedir; uçurum seçim yanlılığı düzeltmelerinden sonra da sürer ve 2019'dan bu yana açılmaktadır.
- **Ne kadar:** Kır/kent oranı {{kf.rq1_tr_fixed_ratio_latest|2}} (kırsal {{kf.rq1_tr_fixed_rural_mbps_latest|1}}, kentsel {{kf.rq1_tr_fixed_urban_mbps_latest|1}} Mbps; {{run.quarters_cross_section.1|raw}}); oran yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|pc1}} değişmektedir.
- **Ne kadar emin:** %95 GA [{{kf.rq1_tr_fixed_ratio_ci_low|2}}; {{kf.rq1_tr_fixed_ratio_ci_high|2}}] (uzamsal blok bootstrap). IPW, AIPW ve Heckman düzeltmelerinde oran {{kf.sel_aipw_ratio|2}}–{{kf.sel_heckman_ratio|2}} aralığında, 1'in çok altında kalır (hücre düzeyi geometrik ortalama; {{kf.rq1_tr_fixed_ratio_latest|2}} ile aynı ölçekte değildir). Belirsizliğin ana kaynağı ölçüm yöntemidir: NDT ile oranın güven aralığı 1'i içerir.
- **Ne yapmalı (yorum):** Ölçülmeyen nüfus izlenmeli ({{kf.blindspot_pop_share|pct1}}); resmî izleme Ookla ve NDT'yi birlikte raporlamalı; yatırım son kilometreye kaydırılmalıdır.

Ayrıntılı sonuçlar ve öneriler:

1. **Uçurum gerçektir ve seçim düzeltmesine dayanıklıdır.** Türkiye sabit genişbantta kırsal hız kentin {{kf.rq1_tr_fixed_ratio_latest|pct0}} düzeyindedir; IPW, AIPW ve Heckman uçurumu kapatmaz.
2. **Büyüklük yönteme bağlıdır.** Resmî izleme Ookla ve NDT'yi (veya BTK'nın kendi ölçümünü) birlikte, nüfus ağırlıklı ve güven aralıklı raporlamalıdır.
3. **Ölçülmeyen nüfus ayrı bir göstergedir.** Kör nokta nüfus payı ({{kf.blindspot_pop_share|pct1}}) SKA 10.2 izleme setine eklenmelidir; kırsal ölçüm kapsaması artırılmadan kesin yargı verilmemelidir.
4. **Zaman eğilimi:** *{{panel.convergence[country_code=TR,net_type=fixed].verdict|raw}}*. Yatırımın göreli uçurumu kapatıp kapatmadığı ortalama hızla değil, oranla izlenmelidir.
5. **Son kilometre:** {{turkey.last_mile_provinces|raw}} gibi illerde yatırım il merkezinden köy erişim ağına kaydırılmalı; bakırdan (xDSL) fibere geçiş en güçlü kaldıraçtır.
6. **Bölgesel programlar:** TR-DDI kuzeydoğuda komşu illerde kümelenir; yatırım programları il sınırı yerine bu kümeleri birlikte hedeflemelidir.
7. **Tekrar üretilebilirlik:** Tüm analiz canlı açık veriyle tek komutla (`make all`) yeniden üretilebilir; sayıların tek kaynağı `results/metrics_summary.json`, verinin soyağacı ise `results/data_manifest.json` dosyasıdır (ayrıntı: Ek A).

### 8.1 Gelecek çalışmalar

- **Küresel tam mod:** Aynı hattın Spark kümesi ve BigQuery ile bütün ülkelerde çalıştırılması; ülke karşılaştırmalarının sınır bölgeleri yerine ülkelerin tamamıyla yapılması.
- **Test düzeyinde NDT:** GCP erişimiyle NDT testlerinin H3 hücresine bağlanması; böylece NDT kır/kent oranının ekolojik regresyon yerine doğrudan hesaplanması.
- **Tanım duyarlılığı:** Kır/kent sınıfının TÜİK idari tanımıyla yeniden hesaplanması ve VIIRS gece ışığı ile OSM yol ağının eklenmesi.
- **Mobil kırılmanın incelenmesi:** Operatör ve teknoloji bilgisi içeren bir kaynakla 2026 mobil sıçramasının nedeninin araştırılması.
- **Yazılım altyapısı:** Kapsayıcı (Docker) görüntüsü, sürekli tümleştirme ile testlerin her değişiklikte çalıştırılması ve sürümlü bir yayın.

## Lisans ve atıf

- **Bu çalışmanın lisansı:** Rapor, haritalar, tablolar, tahminler ve kod CC BY-NC-SA 4.0 ile paylaşılır (depodaki `LICENSE` dosyası). Bu lisans atıf yapılmasını, ticari olmayan kullanımı ve türetilmiş ürünlerin aynı lisansla paylaşılmasını gerektirir. Ookla verisinin lisansı türetilmiş ürünlere de geçtiği için daha serbest bir lisans seçilemez (bkz. 3.4).
- **Veri atfı:** Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps (Ookla Open Data, CC BY-NC-SA 4.0); Measurement Lab NDT; WorldPop; GADM; Natural Earth; Mapzen/AWS Terrain Tiles. GHSL yapılaşma katmanı ve WorldPop nüfusu CC BY 4.0, H3 kitaplığı Apache 2.0 lisanslıdır; kaynakların tam künyesi Kaynakça bölümündedir.
- **Bu çalışmaya atıf:** Pehlivan, Ş. (2026). *İnternet Hızında Kırsal-Kentsel Uçurum: Dünya ve Türkiye* (sürüm 1.0.0) [yazılım ve rapor]. BMU1417 Büyük Veri ve Açık Veri Analitiği. https://github.com/silanpehlivan/Global-Rural-Urban-Digital-Divide. Makinece okunur künye depodaki `CITATION.cff` dosyasındadır.
- **Lisans damgası:** `license_guard` her türetilmiş dosyaya lisans bilgisini işler: PNG ve Parquet dosyalarında meta veriye, HTML, SVG ve Markdown dosyalarında metne, JSON dosyalarında `_license` alanına yazar; CSV tablolarının yanına ise lisans ve atıf metnini içeren bir `.LICENSE.txt` dosyası koyar. Denetim damgasız dosyaları ayrıca raporlar.

## YZ Kullanım Beyanı

Kod yazımı, hata ayıklama ve rapor düzenleme süreçlerinde Claude Code ve ChatGPT'den yararlandım. Sonuçları kodları çalıştırarak ve analiz çıktılarıyla karşılaştırarak kontrol ettim. Çalışmanın akademik sorumluluğu tarafıma aittir.

Bu rapordaki sayılar elle yazılmamış, `results/metrics_summary.json` dosyasından şablonla doldurulmuştur ve Spark toplamları pandas ile çapraz doğrulanmıştır.

## Kaynakça

- Anselin, L. (1995). Local indicators of spatial association—LISA. *Geographical Analysis*, 27(2), 93–115.
- Barro, R. J., & Sala-i-Martin, X. (1992). Convergence. *Journal of Political Economy*, 100(2), 223–251.
- Bauer, S., Clark, D., & Lehr, W. (2010). Understanding broadband speed measurements. *TPRC 2010*.
- Bland, J. M., & Altman, D. G. (1986). Statistical methods for assessing agreement between two methods of clinical measurement. *The Lancet*, 327(8476), 307–310.
- BTK (2026). *Elektronik Haberleşme Sektörüne İlişkin İl Bazında Yıllık İstatistik Bülteni*.
- Chernozhukov, V. et al. (2018). Double/debiased machine learning for treatment and structural parameters. *The Econometrics Journal*, 21(1), C1–C68.
- European Commission, Joint Research Centre (2023). *GHS-BUILT-S R2023A – GHS built-up surface grid, derived from Sentinel2 composite and Landsat, multitemporal (1975-2030)* [veri seti; 2020 dönemi, 30 açı saniyesi]. Lisans: CC BY 4.0.
- Eurostat (2021). *Applying the Degree of Urbanisation: A methodological manual*.
- Feamster, N., & Livingood, J. (2020). Measuring internet speed: current challenges and future recommendations. *Communications of the ACM*, 63(12), 72–80.
- GADM (2022). *GADM database of Global Administrative Areas*, sürüm 4.1 [veri seti]. https://gadm.org (akademik ve ticari olmayan kullanım serbest; yeniden dağıtım ve ticari kullanım izne bağlı).
- Gebru, T. et al. (2021). Datasheets for datasets. *Communications of the ACM*, 64(12), 86–92.
- Goodman, L. A. (1953). Ecological regressions and behavior of individuals. *American Sociological Review*, 18(6), 663–664.
- Heckman, J. J. (1979). Sample selection bias as a specification error. *Econometrica*, 47(1), 153–161.
- ITU (2023). *Measuring digital development: Facts and Figures 2023*. International Telecommunication Union, Cenevre.
- Little, R. J. A. (1993). Pattern-mixture models for multivariate incomplete data. *Journal of the American Statistical Association*, 88(421), 125–134.
- Lundberg, S. M. et al. (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence*, 2, 56–67.
- Mapzen (t.y.). *Terrain Tiles* [veri seti, terrarium biçimi]. AWS Open Data Registry. https://registry.opendata.aws/terrain-tiles/
- Measurement Lab (t.y.). *The M-Lab NDT Data Set*, {{run.join_quarter|raw}} çeyreği. https://measurementlab.net/tests/ndt
- Mitchell, M. et al. (2019). Model cards for model reporting. *FAT\* '19*, 220–229.
- Moran, P. A. P. (1950). Notes on continuous stochastic phenomena. *Biometrika*, 37(1/2), 17–23.
- Morris, C. N. (1983). Parametric empirical Bayes inference: theory and applications. *JASA*, 78(381), 47–55.
- Natural Earth (t.y.). *1:10m Cultural Vectors: Roads* [veri seti, kamu malı]. “Made with Natural Earth. Free vector and raster map data @ naturalearthdata.com.”
- Newey, W. K., & West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. *Econometrica*, 55(3), 703–708.
- Ookla (2026). *Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps* [veri seti]. https://github.com/teamookla/ookla-open-data. Lisans: CC BY-NC-SA 4.0. Lisansın istediği atıf: “Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps was accessed on 7 December 2026 from AWS. Based on Şilan Pehlivan’s analysis of Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps for {{panel.quarters.0|raw}}–{{panel.quarters.1|raw}}. Ookla trademarks used under license and reprinted with permission.”
- Open Knowledge Foundation (t.y.). *The Open Definition*, sürüm 2.1. https://opendefinition.org/od/2.1/
- Openshaw, S. (1984). *The Modifiable Areal Unit Problem*. Concepts and Techniques in Modern Geography 38. Geo Books, Norwich.
- Pesaresi, M. et al. (2024). Advances on the Global Human Settlement Layer by joint assessment of Earth Observation and population survey data. *International Journal of Digital Earth*, 17(1). https://doi.org/10.1080/17538947.2024.2390454
- Robins, J. M., Rotnitzky, A., & Zhao, L. P. (1994). Estimation of regression coefficients when some regressors are not always observed. *JASA*, 89(427), 846–866.
- Roberts, D. R. et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*, 40(8), 913–929.
- Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. *American Sociological Review*, 15(3), 351–357.
- Rosenbaum, P. R., & Rubin, D. B. (1983). The central role of the propensity score in observational studies for causal effects. *Biometrika*, 70(1), 41–55.
- Rubin, D. B. (1976). Inference and missing data. *Biometrika*, 63(3), 581–592.
- Selvaraju, R. R. et al. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. *ICCV 2017*, 618–626.
- Simonyan, K., Vedaldi, A., & Zisserman, A. (2014). Deep inside convolutional networks: Visualising image classification models and saliency maps. *ICLR Workshop*.
- Tatem, A. J. (2017). WorldPop, open data for spatial demography. *Scientific Data*, 4, 170004.
- Theil, H. (1967). *Economics and Information Theory*. North-Holland.
- Uber Technologies (t.y.). *H3: A Hexagonal Hierarchical Geospatial Indexing System*. https://h3geo.org (Apache 2.0 lisansı).
- Wilkinson, M. D. et al. (2016). The FAIR Guiding Principles for scientific data management and stewardship. *Scientific Data*, 3, 160018.

## Ek A: Kurulum, çalıştırma ve tekrar üretilebilirlik

**Kurulum.** Sonuçlar Windows üzerinde Python 3.13 ile üretilmiştir. Depo klonlandıktan sonra ortam kilit dosyasından kurulur:

```
git clone https://github.com/silanpehlivan/Global-Rural-Urban-Digital-Divide.git
cd Global-Rural-Urban-Digital-Divide
uv venv
uv pip sync requirements.lock
```

Canlı koşu için kimlik bilgisi gerekmez: Ookla kovası anonim okunur, M-Lab verisi anahtarsız Statistics API'den gelir. BigQuery yolu yalnız GCP kimlik bilgisi tanımlıysa kullanılır.

**Çalıştırma.** Komutlar bu ekin sonundaki kod bloğundadır; `make all` bütün adımları sırayla çalıştırır. Aşağıdaki maddeler aynı sonuçların nasıl yeniden elde edildiğini açıklar.

- **Tek komut:** `make all` sırasıyla testleri, canlı örneklem koşusunu, defterleri, etkileşimli çıktıların ekran görüntülerini, bu raporu ve lisans denetimini çalıştırır. `make` bulunmayan Windows'ta `Makefile` içindeki komutlar aynı sırayla çalıştırılır.
- **Kilit dosyası:** `requirements.lock`, sonuçları üreten `.venv` ortamındaki sürümler kısıt olarak verilerek `uv pip compile --universal` ile üretilmiştir; platformdan bağımsızdır (Windows'a özgü paketler ortam işaretleyicisiyle sınırlanır). Kurulum: `uv venv` ve ardından `uv pip sync requirements.lock`. `requirements.txt` yalnız alt sınırları tutar.
- **Sabit tohum:** `config/pipeline_config.yaml` içinde `models.seed: 42`; bootstrap ve çapraz doğrulama tohumları kodda sabittir.
- **Sabit çeyrek:** Kesit çeyrekleri {{run.quarters_cross_section.0|raw}} ve {{run.quarters_cross_section.1|raw}}, panel {{panel.quarters.0|raw}}–{{panel.quarters.1|raw}} olarak yapılandırmada sabitlenmiştir.
- **Veri künyesi ve model kartı:** `docs/DATASHEET.md` (verinin kaynağı, lisansı, temizliği, sınırları) ve `docs/MODEL_CARD.md` (modellerin amacı, doğrulama düzeni, hata dilimleri). Atıf künyesi: `CITATION.cff`.
- **Soyağacı:** Her veri setinin URI'si, UTC çekim zamanı ve ETag/SHA-256 özeti `results/data_manifest.json` dosyasındadır.
- **İnceleme paneli:** `app/dashboard.py` (Streamlit) beş sekmede canlı S3 bağlantısını ve veri soyağacını, ülke ve yöntem karşılaştırmalarını, seçim yanlılığı laboratuvarını, Türkiye köprüsünü ve modelleri gösterir. Paneldeki bütün sayılar da `results/metrics_summary.json` dosyasından okunur; üst satırdaki beş temel metrik bu raporun Özet bölümündeki değerlerle aynıdır.
- **Etkileşimli çıktıların görüntüleri:** Rapordaki ekran görüntüleri `scripts/capture_screenshots.py` ile, Edge ya da Chrome'un başsız (headless) kipinde ve geçici bir tarayıcı profiliyle alınır (`outputs/screenshots/`). Betik hiçbir veri kaynağına bağlanmaz; yalnız haritaların JavaScript kitaplıklarını ve OpenStreetMap altlığını yükler.
- **Belge üretimi:** Bu raporun `.md` ve `.docx` sürümleri `deliverables/templates/` altındaki şablondan üretilir; şablonda sayı yerine `results/metrics_summary.json` yolunu gösteren yer tutucular bulunur ve çözülemeyen bir yer tutucu derlemeyi durdurur.

```
make all                                      # tek komut: test -> canlı koşu -> defterler -> ekran görüntüleri -> rapor -> lisans denetimi
python -m src.pipeline --mode sample          # yalnız canlı örneklem koşusu
python -m streamlit run app/dashboard.py      # inceleme paneli
python -m pytest -q -m "not slow"             # hızlı testler (make test-fast)
python scripts/capture_screenshots.py --dashboard-url http://localhost:8501   # etkileşimli çıktıların görüntüleri
python scripts/build_deliverables.py          # bu rapor (.md + .docx)
```

![Streamlit inceleme panelinin açılış ekranı: temel metrikler ve canlı veri soyağacı (ekran görüntüsü)](canva_assets/26_streamlit_inceleme_paneli.png)

## Ek B: Değişken ve kavram sözlüğü

**Tablo @TABLO@.** Raporda kullanılan değişkenler ve kavramlar

| Terim | Tanım |
|---|---|
| Kır/kent oranı | Nüfus ağırlıklı kırsal hızın nüfus ağırlıklı kentsel hıza oranı; 1 eşitlik, 1'in altı kırsalın geride kalması |
| Naif oran | Ookla'nın test ağırlıklı ortalamalarıyla hesaplanan oran |
| Uçurum (%) | (1 − oran) × 100 |
| EB büzülmesi | Az testli karoların log hızının bölge ortalamasına doğru, test sayısıyla ters orantılı çekilmesi |
| H3-r4 / r7 / r8 | Uber H3 altıgen ızgarasının çözünürlükleri (ortalama hücre alanı yaklaşık 1.770 km², 5,2 km² ve 0,74 km²) |
| DEGURBA | Eurostat kentleşme derecesi sınıflaması (kent merkezi, kentsel küme, kırsal) |
| Testli hücre payı | Nüfuslu H3 hücrelerinden en az bir Ookla testi içerenlerin payı |
| ê(X) | Eğilim skoru: hücrede test olma olasılığının kovaryatlardan tahmini |
| IPW / AIPW | Ters olasılık ağırlıklandırma / çift sağlam, artırılmış ters olasılık ağırlıklandırma |
| λ, ρ | Heckman modelinde ters Mills oranı ve seçim ile çıktı hatalarının korelasyonu |
| δ, devrilme çarpanı | Testsiz hücrelerin log hızına eklenen kayma; oranı 1'e çıkaran kaymanın üstel değeri |
| Hayal kırıklığı β | Cihaz başına test sayısının beklenenden sapan hıza göre eğimi |
| Kör nokta | Nüfuslu olduğu hâlde hiç sabit test içermeyen H3-r8 hücresi |
| TR-DDI | Türkiye Dijital Uçurum Endeksi: beş ölçülen göstergenin PCA ağırlıklı, 0–100 ölçekli bileşimi (yüksek değer = derin uçurum) |
| LISA kümeleri | Yüksek–Yüksek: yüksek endeksli il, yüksek endeksli komşular; Düşük–Düşük: tersi; Düşük–Yüksek ve Yüksek–Düşük: aykırı iller |
| Son km adayı | BTK altyapı göstergeleri üst üçte birlikte olduğu hâlde ölçülen uçurumu yüksek il |
| KS D, W1 | Kolmogorov-Smirnov istatistiği; log10 Mbps üzerinde Wasserstein-1 uzaklığı (onluk birimi) |

## Ek C: 81 ilin TR-DDI tablosu

**Tablo @TABLO@.** 81 il için TR-DDI, ölçülen hız göstergeleri ve BTK fiber payı ({{turkey.quarter|raw}}; TR-DDI'ye göre azalan)

<!-- TABLE: turkey_province_master_tr_ddi.csv | il_adi,tr_ddi,fixed_pop_w_mbps,fixed_kir_kent_orani,mobile_kir_kent_orani,kor_nokta_nufus_payi,fiber_payi,lisa,son_km_darbogazi | nd=2;labels=lisa;sort=-tr_ddi;headers=İl,TR-DDI,Sabit hız (Mbps),Sabit kır/kent,Mobil kır/kent,Kör nokta payı,Fiber payı,LISA,Son km adayı -->

<sub>LISA sütununda “Anlamsız”, %5 düzeyinde anlamlı bir yerel küme bulunmadığını gösterir.</sub>

<!-- grudd_license: CC BY-NC-SA 4.0 -->
