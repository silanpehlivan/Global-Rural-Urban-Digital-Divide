# İnternet Hızında Kırsal-Kentsel Uçurum (Dünya ve Türkiye)

**BMU1417 Büyük Veri ve Açık Veri Analitiği — Dönem Projesi Raporu**
Şilan Pehlivan · Öğrenci no: 23080410017 · Aralık 2026
Depo: `Global-Rural-Urban-Digital-Divide` (koşu commit'i `7c4b4df`) · Lisans: CC BY-NC-SA 4.0

## Özet

Kırsal alanlarda internetin “yavaş” olduğu sıkça söylenir; ancak bu yargının dayandığı veriler çoğunlukla kullanıcıların kendi başlattığı hız testleridir ve **kimin test yaptığı** rastgele değildir. Bu çalışma, `s3://ookla-open-data` kovasından kimlik bilgisi olmadan canlı çekilen Ookla karolarını (2024Q1, 2026Q3 kesitleri ve 2019Q1–2026Q3 arası 31 çeyreklik panel) M-Lab NDT ölçümleri, WorldPop nüfusu ve DEGURBA kır-kent sınıflamasıyla Uber H3 ızgarasında birleştirir. Türkiye ve komşu ülkelerde nüfus ağırlıklı kırsal/kentsel hız oranı, az testli karoların belirsizliği, iki ölçüm yönteminin uyumu, seçim yanlılığına karşı IPW, çift sağlam AIPW ve Heckman düzeltmeleri, gözlenmeyen karıştırıcılara karşı duyarlılık analizi, açıklanabilir kör nokta modelleri (SHAP, Grad-CAM) ve Türkiye'nin 81 ili için BTK resmî verileriyle sınanan bir dijital uçurum endeksi hesaplanmıştır.

**Kapsam.** Bu rapordaki bütün bulgular projenin örneklem modundan (`--mode sample`) gelir: Türkiye ile sekiz komşusunun (Yunanistan, Bulgaristan, Gürcistan, Ermenistan, Azerbaycan, Suriye, Irak, İran) sınır kutusu içinde kalan bölümü. Başlıktaki “Dünya”, hattın küresel ölçeğe genişleyebilen tasarımını (tam mod: Spark ve BigQuery) anlatır; bu raporda küresel bir sonuç yoktur.

Türkiye sabit genişbantta kırsal/kentsel hız oranı **0,31** olarak ölçülmüştür (karo düzeyi, nüfus ağırlıklı, Empirical Bayes ile büzülmüş; %95 GA [0,28; 0,36], 2026Q3). Bu oran 2019'dan bu yana yılda %−8,2 değişmektedir (p < 0,001). Ookla il medyanları M-Lab NDT medyanlarının 3,28 katıdır. İl düzeyinde ve aynı ekolojik yöntemle (2024Q1) kır/kent oranı Ookla'da 0,36 [0,21; 0,60], NDT'de 0,79 [0,49; 1,35] çıkar; aralıklar örtüşür ve NDT'nin aralığı 1'i içerir. Bu ekolojik oranlar, karo düzeyindeki oranla aynı ölçekte değildir. Nüfuslu kırsal hücrelerin yalnızca %9,7 kadarında test vardır. Hücre düzeyindeki geometrik ortalamalarla naif (0,25), IPW (0,22), AIPW (0,20) ve Heckman (0,25) tahminlerinin hepsi uçurumun sürdüğünü gösterir; uçurumun kapanması için testsiz kırsal hücrelerin benzer testli hücrelerden 11,1 kat daha hızlı olması gerekirdi. 25,1 milyon kişi (%30,6) hiç sabit test olmayan hücrelerde yaşamaktadır. Ölçülen performansa dayalı Türkiye Dijital Uçurum Endeksi (TR-DDI) mekânsal olarak kümelenir (Moran's I = 0,142, p = 0,034) ve BTK fiber göstergeleriyle beklenen yönde ilişkilidir.

**Anahtar kelimeler:** dijital uçurum, genişbant hızı, seçim yanlılığı, Heckman, AIPW, Empirical Bayes, H3, açık veri, SKA 9.c

## Abstract

Claims that rural internet is “slow” usually rest on user-initiated speed tests, and who runs a test is not random. This project joins Ookla Open Data tiles, read live and without credentials from the public `s3://ookla-open-data` bucket (2024Q1, 2026Q3 cross-sections and a 31-quarter panel from 2019Q1 to 2026Q3), with M-Lab NDT statistics, WorldPop population and the DEGURBA rural-urban classification on the Uber H3 grid. All results come from the sample mode, which covers Türkiye and the parts of its eight neighbours inside a bounding box. In Türkiye's fixed broadband the population-weighted, Empirical-Bayes-shrunk rural/urban speed ratio is **0.31** (95% spatial block bootstrap CI [0.28, 0.36], 2026Q3), and it has changed by −8.2% per year since 2019. Only 9.7% of populated rural cells contain any test. Naive (0.25), IPW (0.22), doubly robust AIPW (0.20) and Heckman (0.25) estimates all keep the gap open; untested rural cells would have to be 11.1 times faster than comparable tested cells to close it. The size of the gap depends on the measurement method: at province level the ecological ratio is 0.36 with Ookla and 0.79 with NDT, whose interval includes 1. 25.1 million people (30.6%) live in cells with no fixed test at all. We recommend that the unmeasured population share be monitored as an SDG 10.2 indicator and that investment shift to the last mile.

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

**Tablo 1.** Araştırma soruları, hipotezler, yöntemler ve bulguların yeri

| Soru | Hipotez | Yöntem | Veri | Bölüm |
|---|---|---|---|---|
| AS-1 | H1, H2 | Nüfus ağırlıklı EB oranı, küme bootstrap, HAC eğilim, σ/β yakınsama | Ookla kesit ve panel, WorldPop, DEGURBA | 5.1, 5.2 |
| AS-2 | H3 | Bland-Altman, KS, Wasserstein-1, Goodman ekolojik regresyonu | Ookla, M-Lab NDT (il ve ülke) | 5.3 |
| H-çürütme | H4, H5 | IPW, AIPW, Heckman, δ ve ρ duyarlılığı, hayal kırıklığı testi | Nüfuslu H3 hücreleri ve kovaryatlar | 5.4 |
| Kör nokta | Model ölçütü | MLlib GBT/RF, CNN, SHAP, Saliency, Grad-CAM | H3-r7/r8 kovaryatları | 5.5 |
| Türkiye köprüsü | H6 | TR-DDI (PCA), Spearman/Pearson, Moran's I, LISA | Ookla il katmanı, BTK bülteni, GADM | 5.6 |

## 3. Veri, canlı erişim ve soyağacı

Ookla nesneleri her çalıştırmada kovadan anonim listelenir ve 380 MB'lık dosyaların yalnızca sınır kutusundaki satırları predicate push-down ile okunur. Bu koşuda yapılandırmadaki `"latest"` değeri en güncel çeyreğe (**2026Q3**) canlı olarak çözülmüştür; teslim sürümünde `config/pipeline_config.yaml` çeyreği 2026Q3 olarak sabitler, böylece Ookla yeni bir çeyrek yayımlasa da aynı komut aynı veriyi çeker. M-Lab için BigQuery yolu dry-run maliyet denetimiyle hazırdır; bu koşuda GCP kimlik bilgisi bulunmadığı için M-Lab'ın aynı NDT tablolarından ürettiği anahtarsız Statistics API'ye (ülke ve il düzeyinde günlük histogramlar) şeffaf biçimde geçilmiştir. Her veri seti `results/data_manifest.json`'da URI, UTC çekim zamanı, S3 ETag/SHA-256, ham ve temiz satır sayısı, temizlenen pay ve lisansla kayıtlıdır (78 veri seti, 36 canlı çekim). Seçili kayıtlar:

**Tablo 2.** Veri soyağacından seçili kayıtlar

| Veri seti | Çekim (UTC) | ETag / SHA-256 | Ham satır | Temiz satır | Temizlenen pay |
|---|---|---|---|---|---|
| M-Lab NDT (Statistics API) | 2026-12-07T01:44:57Z | 5e0fe991996867bb2e8d4a56c2d4c4f1ab220de70465a49d68e89d7aba1b379c | 522.810 | 522.810 | 0,0000 |
| Ookla sabit 2019Q1 | 2026-12-07T02:23:23Z | 921e7e414a81f5eb426810e73a3ee108-28 | 55.195 | 55.195 | 0,0000 |
| Ookla sabit 2024Q1 | 2026-12-07T01:35:44Z | e2e4bf7d1d3465e7b0270f7bea0e6f1d-44 | 78.579 | 78.579 | 0,0000 |
| Ookla sabit 2026Q3 | 2026-12-07T01:39:18Z | d08934cf5b828ef6ee0b8da6089b53c9 | 88.679 | 88.679 | 0,0000 |
| Ookla mobil 2026Q3 | 2026-12-07T01:40:26Z | f22f98824d61cd039c2cd57d3dea69b8 | 70.587 | 70.587 | 0,0000 |
| BTK il bülteni | 2026-11-30T16:49:56Z | 34b57a9c42845294261f88f796cfb6550bebb750980a2233fb7ddde81c0ff8af | 81 | 81 | 0,0000 |
| WorldPop Türkiye | 2026-11-30T16:37:43Z | 42c759fc3b19cc1dfbcec774adeb45d2fc382a37efcafd07e9c93d626cbfbfae | – | – | – |

**Tablo 3.** Veri kaynakları, kullanımları ve lisansları

| Kaynak | Kullanım | Lisans |
|---|---|---|
| Ookla Open Data | Sabit + mobil karolar, kesit ve 2019–bugün panel | CC BY-NC-SA 4.0 |
| M-Lab NDT | Ülke + il histogramları (2024Q1) | Açık veri (atıf) |
| WorldPop 2020, GHSL 2020, Natural Earth, AWS DEM | Nüfus, DEGURBA, kovaryatlar | CC BY 4.0 / kamu malı |
| Uber H3 | Altıgen ızgara (r4, r7, r8) | Apache 2.0 |
| BTK il bülteni | Sabit/fiber/xDSL abone, fiber km | Resmî kamu verisi |
| GADM 4.1 | 81 il sınırı | Akademik / ticari olmayan |

Bu kaynakların künyeleri Kaynakça'dadır: Ookla (2026), Measurement Lab (t.y.), Tatem (2017), European Commission, Joint Research Centre (2023), Natural Earth (t.y.), Mapzen (t.y.), Uber Technologies (t.y.), BTK (2026) ve GADM (2022).

### 3.1 Veri hacmi ve coğrafi kapsam

Kesit katmanında sınır kutusu içinde **269.748** Ookla karosu ve bu karolarda **3.615.859** test bulunur. Soyağacına kayıtlı bütün veri setlerinde toplam 4.381.320 ham satır okunmuş, temizlik sonrası 4.381.320 satır kalmıştır; yani geçersiz kayıt nedeniyle satır atılmamıştır. H3 toplulaştırması bölge için 76.867 r7 hücresi, Türkiye için 123.390 r8 hücresi üretir.

Sınır kutusu Türkiye'yi tamamen, komşuları ise yalnız kısmen içerir. Aşağıdaki tablo kutu içindeki nüfusu ve DEGURBA'ya göre kentsel nüfus payını gösterir; komşu ülkelerin karşılaştırmalı değerleri bu nedenle o ülkelerin sınır bölgelerine aittir.

**Tablo 4.** Sınır kutusu içindeki nüfus ve kentsel pay (WorldPop 2020, DEGURBA)

| Ülke | Kutu içi nüfus (milyon) | Kentsel nüfus payı |
|---|---|---|
| Türkiye | 84,34 | 0,78 |
| Irak | 8,88 | 0,58 |
| Suriye | 6,94 | 0,58 |
| Gürcistan | 2,95 | 0,64 |
| Ermenistan | 2,52 | 0,77 |
| İran | 0,99 | 0,38 |
| Yunanistan | 0,54 | 0,42 |
| Bulgaristan | 0,31 | 0,15 |
| Azerbaycan | 0,06 | 0,47 |

### 3.2 Kovaryatlar

Seçim modeli, MLlib ve CNN aynı beş kanaldan beslenir. Yapılaşma kanalı JRC'nin GHSL yapılaşmış alan katmanıdır (Pesaresi ve ark., 2024). Ücretsiz hesap gerektiren katmanların yerine açık erişimli eşdeğerleri kullanılmıştır:

**Tablo 5.** Kovaryat kanalları ve kaynakları

| Kanal | Kaynak | Not |
|---|---|---|
| Nüfus | WorldPop 2020, 1 km, BM tahminlerine uyarlanmış | Nüfus ağırlığı ve yoğunluk |
| Yapılaşma (kodda `ntl`) | JRC GHSL 2020 yapılaşmış alan | VIIRS gece ışığının yerine |
| Yol yoğunluğu | Natural Earth 1:10m yollar | OSM ana yol ağının yerine |
| Yükseklik | AWS Terrain Tiles (terrarium) | Arazi zorluğu |
| Eğim | Yükseklikten türetilmiş | Arazi zorluğu |

### 3.3 Veri kalitesi

Ookla karolarının %75,1 kadarında, kırsal karoların ise %89,3 kadarında 10'dan az test vardır; bu karolar tek bir hanenin bağlantısını yansıtabilir ve 4.3'teki büzülmenin gerekçesidir. M-Lab Statistics API'nin veri döndürmediği iller doldurulmadan dışarıda bırakılmıştır; bu nedenle Ookla–NDT karşılaştırması 81 değil **73 il** üzerindedir. Panel için 31 çeyreğin hepsi çekilmiş, atlanan nesne olmamıştır. Spark ile yapılan H3 toplamları pandas motoruyla çapraz doğrulanmıştır (en büyük göreli fark 2,8 × 10⁻¹⁵).

### 3.4 Lisans ve açık veri durumu

Ookla verisi “Open Data” adını taşısa da CC BY-NC-SA 4.0 lisanslıdır. Ticari kullanımı yasaklayan NC koşulu nedeniyle Açık Tanım'a (Open Definition 2.1; Open Knowledge Foundation, t.y.) göre tam anlamıyla açık veri değil, *ticari olmayan açık erişimli* veridir. GADM'nin ticari olmayan koşulu bu kısıtla çatışmaz; WorldPop ve GHSL (CC BY 4.0) ile Natural Earth (kamu malı) uyumludur. Bu nedenle projenin bütün türetilmiş ürünleri (haritalar, tablolar, tahminler) CC BY-NC-SA 4.0 ile yayımlanır ve `license_guard` her dosyaya lisans damgası basar (son koşuda 107 dosyada 0 damgasız dosya).

## 4. Yöntem

### 4.1 Büyük veri mimarisi

Quadkey'ler vektörel olarak karo merkezine çözülür (Ookla `tile_x/tile_y` ile 10⁻³ derece içinde örtüşür), H3 çözünürlük 7 ve 8'e, poligon içinde nokta eşlemesiyle de ülkeye ve ile atanır. Katmanlar `year_quarter × country_code` Hive düzeninde zstd Parquet olarak bölümlenir. H3 toplulaştırması PySpark'ta (Spark 4.2.0 local[*], 15,7 sn) yapılır ve pandas motoruyla çapraz doğrulanır (en büyük göreli fark 2,8 × 10⁻¹⁵). 2019–2022 dosyaları tek row-group içerdiğinden push-down bayt atlayamaz; bu çeyrekler paralel akışlarla çekilir. Hat, durağan şekillerin yanında iki etkileşimli HTML çıktısı (Leaflet ile H3 hız haritası ve Plotly ile TR-DDI panosu) ve bütün metrikleri tek ekranda gösteren bir Streamlit inceleme paneli de üretir; bu raporda bunların ekran görüntüleri kullanılmıştır (bkz. 5.1, 5.6 ve Ek A).

Veri, bronz/gümüş/altın katmanlarıyla düzenlenir; her katmanın bir kalite ölçütü vardır:

**Tablo 6.** Veri katmanları ve kalite ölçütleri

| Katman | İçerik | Kalite ölçütü ve değeri |
|---|---|---|
| Bronz | S3'teki değiştirilmemiş Ookla Parquet dosyaları, M-Lab API yanıtları, BTK bülteni | URI ve ETag/SHA-256 soyağacında; 4.381.320 ham satır |
| Gümüş | Quadkey → karo merkezi → H3-r7/r8; Hive bölümlü zstd Parquet | 4.381.320 temiz satır; karoların %75,1 kadarında 10'dan az test → EB büzülmesi |
| Altın | Nüfus ağırlıklı oranlar, TR-DDI, `metrics_summary.json` | 76.867 r7 ve 123.390 Türkiye r8 hücresi; Spark–pandas farkı 2,8 × 10⁻¹⁵ |

### 4.2 Nüfus ağırlıklandırma ve kır/kent sınıfı

Her karoya WorldPop yoğunluğu × karo alanı olarak $P_i$ atanır; bölgesel hız nüfus ağırlıklı ortalamadır:

$$\bar{V}^{pop}_{r,t} = \frac{\sum_{i \in r} P_i \, \tilde{v}_{i,t}}{\sum_{i \in r} P_i}$$

$\tilde{v}_{i,t}$ Empirical Bayes ile stabilize edilmiş karo hızıdır. Kır/kent sınıfı DEGURBA yönteminin birinci aşamasıdır (Eurostat, 2021): kent merkezi ≥1.500 kişi/km² ve ≥50.000 nüfus, kentsel küme ≥300 kişi/km² ve ≥5.000 nüfus ister; kalan hücreler kırsaldır. Kır/kent oranı kırsal ve kentsel nüfus ağırlıklı hızların oranıdır; 1 eşitliği, 1'in altındaki değerler kırsalın geride kaldığını gösterir. Ookla'nın yayımladığı özetler test ağırlıklıdır; test kentte yoğunlaştığı için test ağırlıklı oran ayrıca “naif oran” olarak raporlanır.

### 4.3 Az testli karolarda belirsizlik

Karoların %75,1 kadarında (kırsalda %89,3) 10'dan az test vardır. Log hız için $y_i | \theta_i \sim N(\theta_i, \sigma^2/n_i)$, $\theta_i \sim N(\mu_s, \tau^2_s)$ hiyerarşik modeli moment yöntemiyle kestirilir; büzülme:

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
- **XAI:** MLlib modeline tam **TreeSHAP** (toplanabilirlik hatası 2,7 × 10⁻¹⁵), CNN'e **Saliency** (|gradyan × girdi|) ve **Grad-CAM**; model kartı için kır/kent ve test sayısı hata dilimleri.

### 4.7 Boylamsal katman: yakınsama

Her çeyrek için nüfus ağırlıklı kır/kent oranı, Gini ve Theil hesaplanır. Log(oran), HAC (Newey-West) hatalarıyla zamana regrese edilir (pozitif eğim = uçurum daralıyor); iller arasında σ-yakınsama (81 ilde SS(log hız)) ve β-yakınsama ($g_i = a + b \ln v_{i,0}$; $b<0$ ise geride kalanlar daha hızlı büyür; Barro ve Sala-i-Martin, 1992) test edilir. β testi il genel hızında 81 ille, kırsal hızda ise 2019Q1 ve 2026Q3 çeyreklerinin ikisinde de kırsal verisi olan 80 ille yapılır.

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

**Tablo 7.** Örneklem koşusunda hat adımlarının süreleri (saniye)

| Adım | Süre (sn) | Adım | Süre (sn) |
|---|---|---|---|
| Sınırlar | 0,8 | Seçim yanlılığı | 816,9 |
| Nüfus | 2,2 | MLlib | 655,5 |
| Kovaryatlar | 0,6 | CNN | 1.562,8 |
| Ookla çekimi | 12,3 | Açıklanabilirlik | 255,9 |
| H3 toplulaştırma | 34,9 | Türkiye köprüsü | 7,2 |
| AS-1 | 1,9 | Panel | 205,5 |
| AS-2 (yöntem) | 12,0 | Şekiller | 78,7 |

## 5. Bulgular

### 5.1 AS-1: Ülkelere göre kırsal-kentsel uçurum

Sabit genişbant, 2026Q3 (nüfus ağırlıklı, EB; %95 uzamsal bootstrap GA):

**Tablo 8.** Sabit genişbantta ülkelere göre kır/kent hız oranı (2026Q3)

| Ülke | Kırsal Mbps | Kentsel Mbps | Oran | GA alt | GA üst | Naif oran |
|---|---|---|---|---|---|---|
| Türkiye | 61,47 | 198,83 | 0,31 | 0,28 | 0,36 | 0,41 |
| Ermenistan | 62,09 | 152,67 | 0,41 | 0,38 | 0,47 | 0,53 |
| Yunanistan | 65,80 | 130,11 | 0,51 | 0,39 | 0,69 | 0,58 |
| Gürcistan | 37,23 | 51,48 | 0,72 | 0,68 | 0,77 | 0,88 |
| Irak | 34,98 | 44,18 | 0,79 | 0,65 | 1,00 | 0,82 |

<sub>Not: Sınır kutusundaki sekiz komşudan yalnız dördü tabloda yer alır. Bir ülke-çeyrek ancak kırsal ve kentsel sınıfların her birinde en az 50 nüfuslu karo ve en az 5 H3-r4 blok bulunduğunda raporlanır; bu eşik uzamsal küme bootstrap'inin anlamlı olması içindir (`src/pipeline.py`, `step_rq1`). 2026Q3 sabit ağda Bulgaristan kentsel karolarının dağıldığı blok sayısı 5'in altında kalır; Azerbaycan, İran ve Suriye için kutu içindeki nüfuslu karo sayısı eşiğin altındadır. 5.3'teki ülke karşılaştırması kır/kent ayrımı gerektirmediği için yedi komşuyu içerir; Azerbaycan orada da yoktur, çünkü 2024Q1 çeyreğinde kutu içinde sabit Ookla karosu bulunmaz.</sub>

![Şekil 1. Sabit ağda ülkelere göre nüfus ağırlıklı kırsal ve kentsel hız ile kır/kent oranı (2026Q3)](canva_assets/03_ulke_kir_kent_ucurumu_fixed.png)

Türkiye, tabloda yer alan ülkeler arasında en düşük orana sahiptir. 2024Q1 ile 2026Q3 arasında kırsal sabit hız 26,2 Mbps'ten 61,5 Mbps'e, kentsel hız 73,2 Mbps'ten 198,8 Mbps'e çıkmış, oran ise 0,36 düzeyinden 0,31 düzeyine inmiştir. Mutlak hızlar iki sınıfta da artarken göreli uçurum açılmıştır.

**Payda etkisi.** Ookla'nın test ağırlıklı özetiyle hesaplanan naif oran Türkiye'de 2024Q1 için 0,42, 2026Q3 için 0,41 olup nüfus ağırlıklı orandan yüksektir. Testler kentte ve kentin hızlı bölgelerinde yoğunlaştığı için test ağırlığı uçurumu küçük gösterir; soru “bir kişinin yaşadığı hız” olduğunda doğru payda nüfustur. Türkiye'de kırsal karoların %87,8 kadarında 10'dan az test bulunması, EB büzülmesinin neden gerekli olduğunu da gösterir.

![Şekil 2. Bölgede H3-r7 hücrelerinde nüfus ağırlıklı sabit indirme hızı](canva_assets/01_bolge_h3_sabit_hiz.png)

![Şekil 3. Az testli hücrelerde %95 güven aralığının göreli genişliği](canva_assets/02_belirsizlik_haritasi.png)

İlk harita hızın kentlerde ve kıyı kuşağında yoğunlaştığını gösterir. Belirsizlik haritasında ise az testli hücrelerin neredeyse tamamı renk ölçeğinin üst ucundadır, yani güven aralığı tahminin kendisine göre çok geniştir; aralık yalnız büyük kent merkezlerinde belirgin biçimde daralır. Ölçüm kent merkezlerinin dışında her yerde zayıftır ve uçurumun en derin olduğu kırsal alanlar bu zayıf ölçümün içinde kalır.

Aynı H3-r7 katmanı hat tarafından etkileşimli bir Leaflet haritası olarak da yazılır (`outputs/maps/turkiye_h3_sabit_hiz_interaktif.html`). Haritada bir altıgenin üzerine gelindiğinde H3 kimliği, nüfus ağırlıklı sabit hız ve test sayısı görünür; renk ölçeği 2–300 Mbps aralığının log10 değeridir (0,3–2,5). Türkiye görünümünde ölçümlerin kıyı kuşağında, büyükşehirlerde ve ana ulaşım koridorlarında yoğunlaştığı, İç Anadolu ile Doğu Anadolu'nun geniş bölümlerinde ise hücrelerin seyrekleştiği görülür. Ankara yakın planı aynı örüntüyü il ölçeğinde gösterir: Kent merkezinde bitişik ve koyu (hızlı) hücrelerden oluşan bir çekirdek, çevresinde ise yollar ve küçük yerleşimler boyunca dizilen, hızı hücreden hücreye çok değişen dağınık tekil hücreler vardır. Hücreler arasındaki boşluklar, nüfus olduğu hâlde sabit test bulunmayan alanlardır; 5.4'te incelenen seçim sorunu ve 5.5'teki kör noktalar haritada doğrudan görülür.

![Şekil 4. Etkileşimli H3 sabit hız haritası, Türkiye görünümü (2026Q3; ekran görüntüsü)](canva_assets/23_interaktif_h3_harita_turkiye.png)

![Şekil 5. Etkileşimli H3 sabit hız haritası, Ankara ve çevresi yakın planı (2026Q3; ekran görüntüsü)](canva_assets/24_interaktif_h3_harita_ankara.png)

<sub>Altlık harita: © OpenStreetMap katkıcıları (ODbL). Hücre değerleri: Ookla Open Data (CC BY-NC-SA 4.0), WorldPop nüfus ağırlığıyla.</sub>

**Mobil ağ.** Mobil genişbantta Türkiye'nin oranı 2026Q3 için 0,40 [0,37; 0,44] olup 2024Q1 değerinin (0,92) çok altındadır; bu sıçrama 5.2'de panel üzerinde incelenir. Irak mobil ağda kırsal hızın kentselden yüksek olduğu (oran 1,15) tek ülkedir.

**Tablo 9.** Mobil genişbantta ülkelere göre kır/kent hız oranı (2026Q3)

| Ülke | Kırsal Mbps | Kentsel Mbps | Oran | GA alt | GA üst | Naif oran |
|---|---|---|---|---|---|---|
| Türkiye | 66,99 | 167,83 | 0,40 | 0,37 | 0,44 | 0,39 |
| Ermenistan | 32,07 | 74,93 | 0,43 | 0,41 | 0,47 | 0,63 |
| Gürcistan | 106,09 | 183,54 | 0,58 | 0,54 | 0,65 | 0,71 |
| Yunanistan | 123,03 | 137,06 | 0,90 | 0,84 | 0,96 | 1,00 |
| Irak | 49,03 | 42,70 | 1,15 | 1,09 | 1,19 | 1,16 |

![Şekil 6. Mobil ağda ülkelere göre nüfus ağırlıklı kırsal ve kentsel hız ile kır/kent oranı (2026Q3)](canva_assets/03_ulke_kir_kent_ucurumu_mobile.png)

**Eşitsizlik.** Sabit ağda, 2026Q3: Theil'in kır-kent **arası** payı bütün ülkelerde %50'nin altındadır; yani eşitsizliğin büyük kısmı sınıfların kendi içindedir. Arası pay Türkiye'de (%6,1) ve Irak'ta (%1,4) küçüktür; tablodaki diğer ülkelerde %17,4 ile %27,1 arasındadır. Şekildeki en yüksek paylar, kutu içinde çok az nüfusu ve karosu olan Azerbaycan (65 karo) ile Bulgaristan'a (673 karo) aittir (bkz. 3.1). Türkiye'de Gini katsayısı 0,281 düzeyindedir ve arası payın küçük olması, kırsalın kendi içinde de çok farklı bağlantı koşulları barındırdığını, tek bir “kırsal ortalama”nın bu çeşitliliği gizlediğini gösterir.

**Tablo 10.** Sabit ağda hız eşitsizliği ve Theil ayrışması (2026Q3)

| Ülke | Karo | Gini | Theil | Kır-kent arası pay |
|---|---|---|---|---|
| Ermenistan | 3.314 | 0,153 | 0,041 | 0,271 |
| Gürcistan | 3.805 | 0,070 | 0,012 | 0,174 |
| Yunanistan | 2.365 | 0,320 | 0,163 | 0,238 |
| Irak | 5.392 | 0,276 | 0,128 | 0,014 |
| Türkiye | 67.288 | 0,281 | 0,127 | 0,061 |

![Şekil 7. Sabit ağda sınır kutusundaki dokuz ülkenin Gini katsayısı (solda) ve Theil'in kır-kent arası payı (sağda) (2026Q3)](canva_assets/04_esitsizlik_gini_theil.png)

![Şekil 8. Türkiye'de kırsal ve kentsel sabit hız için Lorenz eğrileri](canva_assets/05_turkiye_lorenz.png)

Lorenz eğrisinde kırsal eğri, nüfusun bütün dilimlerinde kentsel eğrinin altında kalır: Kırsalda hız, nüfus içinde kentten daha eşitsiz dağılmıştır ve “hız kütlesinin” büyük kısmı kırsal nüfusun en hızlı küçük diliminde toplanır.

### 5.2 Boylamsal: uçurum daralıyor mu?

**Tablo 11.** Ülkelere göre kır/kent oranının eğilimi ve yakınsama kararı (2019Q1–2026Q3)

| Ülke | Ağ | İlk oran | Son oran | Yıllık eğilim (%) | p | Kırsal yıllık büyüme (%) | Kentsel yıllık büyüme (%) | Karar |
|---|---|---|---|---|---|---|---|---|
| Ermenistan | Sabit | 0,383 | 0,407 | −3,677 | 0,003 | 30,687 | 29,631 | Iraksama (uçurum açılıyor) |
| Ermenistan | Mobil | 0,689 | 0,428 | 1,280 | 0,617 | 8,324 | 15,431 | Anlamlı eğilim yok |
| Gürcistan | Sabit | 0,457 | 0,723 | 2,896 | < 0,001 | 20,497 | 13,336 | Yakınsama (uçurum daralıyor) |
| Gürcistan | Mobil | 0,894 | 0,578 | −0,216 | 0,895 | 24,604 | 32,068 | Anlamlı eğilim yok |
| Yunanistan | Sabit | 0,654 | 0,506 | −3,166 | < 0,001 | 25,565 | 29,945 | Iraksama (uçurum açılıyor) |
| Yunanistan | Mobil | 1,124 | 0,898 | −3,930 | 0,057 | 17,463 | 21,030 | Anlamlı eğilim yok |
| Irak | Sabit | 1,080 | 0,792 | −5,362 | 0,180 | 24,612 | 29,878 | Anlamlı eğilim yok |
| Irak | Mobil | 0,937 | 1,148 | 7,449 | 0,045 | 30,755 | 27,262 | Yakınsama (uçurum daralıyor) |
| Türkiye | Sabit | 0,519 | 0,309 | −8,170 | < 0,001 | 27,883 | 37,033 | Iraksama (uçurum açılıyor) |
| Türkiye | Mobil | 0,704 | 0,399 | −2,536 | 0,437 | 16,584 | 25,756 | Anlamlı eğilim yok |

![Şekil 9. Ülkelere göre kır/kent hız oranı, 2019Q1–2026Q3 (sabit ve mobil; Türkiye için %95 GA bandı)](canva_assets/20_panel_kir_kent_orani.png)

Türkiye'de sabit genişbant için karar: **Iraksama (uçurum açılıyor)** (eğilim yılda %−8,2, p < 0,001; log eğimin %95 GA [−0,098; −0,072]); mobil için *Anlamlı eğilim yok* (yılda %−2,5). Kırsal hız yılda %27,9, kentsel hız yılda %37,0 büyümüştür. İller arası: σ-yakınsama kararı *sigma-ıraksama* (kırsal hız SS eğilimi 0,022/yıl, p < 0,001); β-yakınsama β = −0,049 (p = 0,035), karar: *beta-yakınsama (geride kalan iller daha hızlı büyüyor)*.

Türkiye'nin yıllık seyri (her yılın ilk çeyreği ve son çeyrek):

**Tablo 12.** Türkiye sabit genişbantta yıllara göre kır/kent oranı

| Çeyrek | Karo | Test | Kırsal Mbps | Kentsel Mbps | Oran | GA alt | GA üst | Gini |
|---|---|---|---|---|---|---|---|---|
| 2019Q1 | 40.103 | 726.358 | 9,72 | 18,72 | 0,52 | 0,50 | 0,55 | 0,16 |
| 2020Q1 | 34.980 | 626.372 | 10,78 | 20,40 | 0,53 | 0,51 | 0,56 | 0,18 |
| 2021Q1 | 36.911 | 723.318 | 13,85 | 26,64 | 0,52 | 0,50 | 0,55 | 0,17 |
| 2022Q1 | 50.971 | 1.323.366 | 18,28 | 36,77 | 0,50 | 0,46 | 0,55 | 0,22 |
| 2023Q1 | 51.510 | 1.106.811 | 20,39 | 49,32 | 0,41 | 0,37 | 0,48 | 0,26 |
| 2024Q1 | 54.829 | 1.237.888 | 26,17 | 73,16 | 0,36 | 0,31 | 0,44 | 0,33 |
| 2025Q1 | 52.079 | 977.242 | 38,26 | 112,94 | 0,34 | 0,29 | 0,42 | 0,35 |
| 2026Q1 | 57.237 | 1.261.042 | 60,27 | 178,30 | 0,34 | 0,30 | 0,40 | 0,30 |
| 2026Q3 | 67.288 | 1.205.746 | 61,47 | 198,83 | 0,31 | 0,27 | 0,36 | 0,28 |

**Tablo 13.** Türkiye mobil genişbantta yıllara göre kır/kent oranı

| Çeyrek | Karo | Test | Kırsal Mbps | Kentsel Mbps | Oran | GA alt | GA üst | Gini |
|---|---|---|---|---|---|---|---|---|
| 2019Q1 | 31.931 | 156.695 | 21,19 | 30,09 | 0,70 | 0,68 | 0,73 | 0,09 |
| 2020Q1 | 36.383 | 211.171 | 22,17 | 28,76 | 0,77 | 0,74 | 0,82 | 0,13 |
| 2021Q1 | 39.250 | 217.479 | 25,52 | 32,02 | 0,80 | 0,76 | 0,84 | 0,12 |
| 2022Q1 | 30.635 | 133.937 | 28,74 | 35,19 | 0,82 | 0,79 | 0,85 | 0,12 |
| 2023Q1 | 33.720 | 138.865 | 27,35 | 33,00 | 0,83 | 0,79 | 0,88 | 0,16 |
| 2024Q1 | 33.274 | 125.585 | 35,21 | 38,27 | 0,92 | 0,89 | 0,97 | 0,15 |
| 2025Q1 | 31.308 | 113.959 | 44,72 | 51,84 | 0,86 | 0,83 | 0,90 | 0,13 |
| 2026Q1 | 46.080 | 291.725 | 61,40 | 141,36 | 0,43 | 0,38 | 0,51 | 0,29 |
| 2026Q3 | 53.259 | 247.608 | 66,99 | 167,83 | 0,40 | 0,37 | 0,43 | 0,22 |

<sub>Not: Panel güven aralıkları kesit analizinden ayrı ve daha az bootstrap tekrarıyla hesaplanır; bu yüzden son çeyreğin sınırları 5.1'deki kesit tablolarından ikinci ondalıkta ayrılabilir.</sub>

![Şekil 10. Türkiye'de kırsal ve kentsel hız, 2019–bugün (sabit ve mobil)](canva_assets/21_panel_turkiye_hiz.png)

Sabit ağda düşüş 2022'den sonra başlar: Oran 2019Q1–2021Q1 arasında 0,52–0,53 aralığında kalmış, 2022Q1'de 0,50, 2024Q1'de 0,36 düzeyine inmiştir; bu dönemde kentsel hız kırsaldan belirgin biçimde hızlı büyümüştür. Son iki yılda düşüş yavaşlamıştır (2025Q1 0,34, 2026Q1 0,34). Mobil ağda ise tablo farklıdır: Oran 2024Q1'e kadar yükselmiş (0,70 → 0,92), kentsel mobil hız 2025Q1'de 51,8 Mbps iken 2026Q1'de 141,4 Mbps'e sıçramış ve oran 0,86 düzeyinden 0,43 düzeyine inmiştir. Bu kırılma nedeniyle mobil oranı tek bir doğrusal eğilimle özetlemek yanıltıcıdır; nitekim mobil eğilim testi anlamlı değildir. Kırılmanın kaynağı (yeni bir mobil teknolojinin kentlerde yaygınlaşması, test uygulamasının değişmesi ya da başka bir etken) bu veriyle belirlenemez; mobil sonuçlar bu nedenle sabit ağa göre daha temkinli okunmalıdır.

**Komşu ülkeler.** Gürcistan sabit ağda anlamlı yakınsama gösteren tek ülkedir (oran 0,46 → 0,72); burada kırsal hız kentselden hızlı büyümüştür. Ermenistan ve Yunanistan sabit ağda Türkiye gibi ıraksama gösterir. Mobil ağda anlamlı eğilim yalnız Irak için vardır ve yönü yakınsamadır (yılda %7,4, p = 0,045); diğer ülkelerin mobil eğilimleri anlamlı değildir. Komşu ülke değerlerinin yalnız kutu içindeki sınır bölgelerine ait olduğu hatırlanmalıdır (3.1).

**İller arası yakınsama.** Kırsal hızda iller arası standart sapma 0,179 değerinden 0,307 değerine çıkmıştır (σ-ıraksama); il genel hızında da aynı yön görülür (eğim 0,015/yıl, p < 0,001). Kırsal hızdaki β-yakınsama zayıftır: β'nın %95 GA [−0,095; −0,003], R² = 0,050, ima edilen yarı ömür 11,3 yıldır. İl genel hızında ise β-yakınsama yoktur (β = 0,043, p = 0,178). Kısacası geride kalan illerin kırsalı ortalamada biraz daha hızlı büyüse de iller arası dağılım genişlemektedir.

![Şekil 11. Türkiye'de iller arası σ-yakınsama (kırsal ve il genel hızının standart sapması) ve kırsal hızda β-yakınsama](canva_assets/22_yakinsama_sigma_beta.png)

### 5.3 AS-2: Ookla ve M-Lab NDT

Bland-Altman ortalama oranı 73 ilde **×3,28** (%95 GA [×3,08; ×3,49]), uyum sınırları ×1,94–×5,55; orantısal yanlılık p = 0,997. Türkiye havuzunda KS D = 0,46, Wasserstein-1 = 0,59 onluk. İl başına yapılan KS testlerinde iki dağılım arasındaki farkın p < 0,001 düzeyinde anlamlı olduğu illerin payı %100 olarak bulunmuştur. Ülke düzeyinde yöntem farkı:

**Tablo 14.** Ülke düzeyinde Ookla ve M-Lab NDT medyan hızları (2024Q1)

| Ülke | Ookla medyan | NDT medyan | Ookla/NDT | KS D | W1 (log10) |
|---|---|---|---|---|---|
| Yunanistan | 50,13 | 42,95 | 1,17 | 0,15 | 0,17 |
| İran | 9,76 | 7,41 | 1,32 | 0,06 | 0,06 |
| Gürcistan | 29,44 | 20,15 | 1,46 | 0,32 | 0,28 |
| Bulgaristan | 73,95 | 46,23 | 1,60 | 0,18 | 0,28 |
| Türkiye | 64,98 | 15,55 | 4,18 | 0,47 | 0,60 |
| Suriye | 10,55 | 1,73 | 6,11 | 0,60 | 0,65 |
| Ermenistan | 95,10 | 15,14 | 6,28 | 0,66 | 0,72 |
| Irak | 44,95 | 5,66 | 7,94 | 0,64 | 0,82 |

![Şekil 12. Ookla ve M-Lab NDT il medyanları için Bland-Altman grafiği (73 il, 2024Q1)](canva_assets/06_bland_altman_iller.png)

![Şekil 13. Türkiye'de Ookla ve M-Lab NDT hız dağılımları](canva_assets/07_ookla_ndt_dagilim.png)

Dağılım grafiği farkın kaynağını gösterir: Ookla testleri (test ağırlıklı karolar) 56–178 Mbps diliminde yoğunlaşırken NDT testleri bir ile iki dilim aşağıda toplanır. Fark sabit bir çarpan gibi davranır; orantısal yanlılığın anlamsız olması, düşük ve yüksek hızlı illerde farkın aynı kaldığını gösterir.

**Dayanıklılık.** Ookla tarafında mobil karolar da eklendiğinde ve karşılaştırma ülke düzeyinde yapıldığında sonuç değişmez:

**Tablo 15.** Ookla–NDT uyumunun dayanıklılığı (il ve ülke düzeyi)

| Ölçüt | Ookla sabit | Ookla sabit + mobil |
|---|---|---|
| İl düzeyi Bland-Altman oranı | ×3,28 | ×3,19 |
| İl düzeyi orantısal yanlılık p | 0,997 | 0,503 |
| Ülke düzeyi Bland-Altman oranı | ×2,87 (n = 8) | ×3,54 (n = 9) |
| Ülke düzeyi uyum sınırları (log) | −0,53; 2,64 | −0,05; 2,58 |
| Türkiye havuzu KS D | 0,46 | 0,44 |
| Türkiye havuzu W1 (log10) | 0,59 | 0,57 |

<sub>Ülke düzeyinde örneklem küçük olduğundan uyum sınırları geniştir ve log ölçekte 0'ı içerir; ülke düzeyindeki ortalama oran il düzeyindekiyle aynı yöndedir.</sub>

Aynı ekolojik yöntemle (il düzeyi, il kentsel payı üzerine Goodman regresyonu, 2024Q1) kır/kent oranı Ookla'da **0,36** (%95 GA [0,21; 0,60]), NDT'de **0,79** (%95 GA [0,49; 1,35]) çıkar. Aralıklar örtüşür; NDT'nin aralığı 1'i de içerir, yani NDT ölçümüyle uçurum tek başına ayırt edilemez. İki ekolojik oranın farkı −0,43 birimdir. Karşılaştırma için Ookla karolarından doğrudan, test ağırlıklı hesaplanan oran 2024Q1 için 0,42 [0,35; 0,52] olup ekolojik Ookla oranının güven aralığı içinde kalır; ekolojik yöntem Ookla'da doğrudan ölçümle tutarlı sonuç vermektedir.

<sub>Not: Bu ekolojik oranlar il düzeyindedir; 5.1'deki karo düzeyi, nüfus ağırlıklı ve EB ile büzülmüş oranla (0,31) aynı ölçekte değildir.</sub>

### 5.4 Çürütme: seçim yanlılığı

Testli hücre payı kırsalda **%9,7**, kentte **%80,2**. Türkiye, sabit, 2026Q3:

**Tablo 16.** Türkiye sabit genişbantta naif ve yanlılıktan arındırılmış kır/kent oranları (2026Q3)

| Tahmin | Kırsal Mbps | Kentsel Mbps | Oran | GA alt | GA üst | Uçurum (%) |
|---|---|---|---|---|---|---|
| Naif (test ağırlıklı, testli hücreler) | 43,596 | 174,879 | 0,249 | 0,211 | 0,306 | 75,071 |
| Nüfus ağırlıklı (testli hücreler) | 29,841 | 139,745 | 0,214 | 0,176 | 0,274 | 78,646 |
| IPW (nüfus × 1/ê, gözlenenlere göre) | 26,185 | 121,161 | 0,216 | 0,177 | 0,262 | 78,388 |
| Heckman (tüm nüfuslu hücreler, E[y*∣X]) | 23,754 | 94,259 | 0,252 | 0,195 | 0,315 | 74,799 |
| AIPW (çift sağlam, uzamsal çapraz uydurma) | 26,745 | 134,489 | 0,199 | 0,165 | 0,254 | 80,114 |

<sub>Hücre düzeyi geometrik ortalamalar; 5.1'deki karo düzeyi aritmetik ortalamalarla aynı ölçekte değildir.</sub>

![Şekil 14. Türkiye sabit ağda naif ve yanlılıktan arındırılmış kır/kent oranları, %95 GA ile (2026Q3)](canva_assets/08_secim_yanliligi_duzeltme.png)

Heckman: ρ = 0,029, λ bootstrap p = 0,520 (2024Q1 için ρ = 0,118, p = 0,014). AIPW'nin çapraz uydurmalı çıktı modelinde R² = 0,251, kırpılan gözlem payı %32,9. Hayal kırıklığı testi β = 0,070: *Yavaşlığa bağlı aşırı test kanıtı yok*.

![Şekil 15. Kırsal ve kentsel hücrelerde test yapılma eğilimi (propensity) dağılımı](canva_assets/09_propensity_dagilimi.png)

Eğilim skoru dağılımı seçimin ne kadar güçlü olduğunu gösterir: Kırsal hücrelerin büyük kısmı 0'a yakın, kentsel hücrelerin büyük kısmı 1'e yakın eğilim skoruna sahiptir (eğilim modelinin AUC değeri 0,894). İki dağılımın az örtüşmesi, IPW ve AIPW'nin kırsal tahminlerinin model dışa değerlemesine dayandığı anlamına gelir; bu yüzden aşırı ağırlıklar kırpılmış ve sonuç Heckman ile duyarlılık analizleriyle birlikte okunmuştur.

**Seçim ve çıktı denklemleri.** Heckman modelinin katsayıları hangi özelliklerin test yapılmasını, hangilerinin hızı belirlediğini ayırır (2026Q3, Türkiye):

**Tablo 17.** Heckman iki aşamalı modelin katsayıları (Türkiye, 2026Q3)

| Değişken | Seçim denklemi γ (probit) | Çıktı denklemi β (log hız) |
|---|---|---|
| Sabit | −3,365 | 2,825 |
| Log nüfus (dışlama kısıtı) | 0,350 | – |
| Yapılaşma (log, GHSL) | 0,531 | 0,225 |
| Yol yoğunluğu (log) | 0,075 | 0,026 |
| Eğim | 0,027 | 0,011 |
| Kentsel sınıf | 0,017 | 0,700 |
| Yükseklik (km) | – | 0,031 |
| λ katsayısı (ρσ) | – | 0,030 |

<sub>Seçim denkleminde 137.300 nüfuslu hücre, çıktı denkleminde 18.131 testli hücre; probit sözde R² = 0,391; λ için 200 bootstrap tekrarı.</sub>

Seçim denkleminde katsayısı en büyük değişken yapılaşmadır (0,531), onu nüfus izler (0,350); ikisi de logaritmik ölçekte olduğu için bu sıralama yaklaşık bir karşılaştırmadır. Kentsel sınıfın seçim üzerindeki ek etkisi bunlar kontrol edildiğinde küçüktür (0,017). Hız denkleminde ise en büyük katsayı kentsel sınıfındır (0,700). λ katsayısının küçük ve bootstrap ile anlamsız olması, bu koşuda gözlenen kovaryatlar verildiğinde gözlenmeyen seçimin uçurumu belirgin biçimde değiştirmediği anlamına gelir.

**Duyarlılık.** δ-analizinde uçurumun kapanması için testsiz kırsal hücrelerin, aynı özellikteki testli kırsal hücrelerden **11,1 kat** daha hızlı olması gerekir. Heckman ρ ızgarasında (−0,8…0,8) oran 0,07–0,48 aralığında kalır.

**Tablo 18.** δ-duyarlılık analizinden seçili değerler (Türkiye, 2026Q3)

| δ (log) | Çarpan | Kırsal Mbps | Kentsel Mbps | Oran | Uçurum (%) |
|---|---|---|---|---|---|
| −0,50 | 0,61 | 19,14 | 134,14 | 0,14 | 85,73 |
| 0,00 | 1,00 | 26,75 | 134,14 | 0,20 | 80,06 |
| 0,50 | 1,65 | 37,40 | 134,14 | 0,28 | 72,12 |
| 1,00 | 2,72 | 52,29 | 134,14 | 0,39 | 61,02 |
| 1,50 | 4,48 | 73,09 | 134,14 | 0,54 | 45,51 |
| 2,00 | 7,39 | 102,19 | 134,14 | 0,76 | 23,82 |
| 2,50 | 12,18 | 142,86 | 134,14 | 1,06 | −6,50 |
| 3,00 | 20,09 | 199,71 | 134,14 | 1,49 | −48,89 |

**Tablo 19.** Heckman ρ ızgarasından seçili değerler (Türkiye, 2026Q3)

| ρ | Kırsal Mbps | Kentsel Mbps | Oran | Uçurum (%) |
|---|---|---|---|---|
| −0,80 | 70,78 | 147,90 | 0,48 | 52,14 |
| −0,40 | 42,14 | 140,66 | 0,30 | 70,04 |
| 0,00 | 25,09 | 133,79 | 0,19 | 81,24 |
| 0,40 | 14,94 | 127,24 | 0,12 | 88,26 |
| 0,80 | 8,90 | 121,02 | 0,07 | 92,65 |

![Şekil 16. Duyarlılık analizi: δ-ayarında oranın değişimi (MNAR devrilme noktası) ve Heckman ρ ızgarası](canva_assets/17_duyarlilik_analizi.png)

**Kapsam ve çeyreğe göre dayanıklılık.** Aynı çürütme motoru 2024Q1 çeyreğine ve dokuz ülkenin tamamını içeren bölge havuzuna da uygulanmıştır:

**Tablo 20.** Çürütme motorunun kapsam ve çeyreğe göre sonuçları

| Ölçüt | Türkiye 2024Q1 | Türkiye 2026Q3 | Bölge (9 ülke) 2026Q3 |
|---|---|---|---|
| Nüfuslu hücre | 137.300 | 137.300 | 172.524 |
| Testli hücre payı, kırsal | %6,8 | %9,7 | %9,5 |
| Testli hücre payı, kentsel | %76,7 | %80,2 | %68,2 |
| Eğilim modeli AUC | 0,919 | 0,894 | 0,882 |
| Naif oran | 0,29 | 0,25 | 0,28 |
| IPW oranı | 0,34 | 0,22 | 0,26 |
| Heckman oranı | 0,34 | 0,25 | 0,27 |
| AIPW oranı | 0,31 | 0,20 | 0,24 |
| Heckman ρ | 0,118 | 0,029 | 0,099 |
| λ bootstrap p | 0,014 | 0,520 | 0,093 |
| AIPW kırpılan pay | %51,2 | %32,9 | %24,8 |
| δ devrilme çarpanı | ×4,9 | ×11,1 | ×7,4 |
| Hayal kırıklığı β | 0,061 | 0,070 | 0,061 |

Üç kapsamda da bütün düzeltilmiş oranlar 1'in çok altında kalır ve devrilme çarpanı büyüktür. 2024Q1 çeyreğinde Heckman λ katsayısı anlamlıdır ve bu çeyrekte düzeltilmiş oranlar naif orandan biraz yüksektir; yani o çeyrekte seçim uçurumu bir miktar büyütmüştür, ama kapatacak ölçüde değil. 2026Q3 çeyreğinde ise IPW ve AIPW naif orandan düşüktür. Seçimin yönü çeyreğe göre değişebilir; uçurumun varlığı değişmez. Hayal kırıklığı katsayısı her kapsamda pozitiftir; beklenenden hızlı hücrelerde daha çok test yapılır, yavaşlığa bağlı aşırı test kanıtı yoktur.

### 5.5 Kör noktalar, modeller ve açıklanabilirlik

**Tablo 21.** Kör nokta modellerinin doğrulama sonuçları (rastgele CV satırı yalnız sızıntıyı göstermek içindir)

| Model ve doğrulama düzeni | R² (log) | RMSE (log) | MAE (Mbps) |
|---|---|---|---|
| Ortalama (taban) | −0,010 | 1,145 | 51,9 |
| MLlib GBT | 0,239 | 0,994 | 43,5 |
| MLlib RandomForest | 0,244 | 0,991 | 43,4 |
| CNN, uzamsal blok CV | 0,268 | 1,071 | 64,8 |
| CNN, rastgele CV (sızıntılı) | 0,307 | 1,043 | 62,1 |

<sub>Not: MLlib ve CNN satırları doğrudan karşılaştırılamaz. MLlib modelleri H3-r7 çözünürlüğünde, sınır kutusundaki bütün ülkelerin hücrelerinde ve tek bir uzamsal ayrık test kümesinde ölçülmüştür (eğitim 17.872, test 4.377 hücre). CNN ise yalnız Türkiye'nin H3-r8 hücrelerinde (35.497 hücre) H3-r4 blokları üzerinde 5 katlı GroupKFold ile, katlar dışı tahminlerin tamamı üzerinden ölçülmüştür ve eğitimde test sayısına göre ağırlık kullanır. R² her düzenin kendi hedef varyansına göre hesaplanır; ince çözünürlükteki CNN hedefinin varyansı daha büyük olduğundan CNN'in R²'si daha yüksekken RMSE ve MAE değerlerinin daha kötü olması çelişki değildir.</sub>

Bütün modeller ortalama taban çizgisini yener, ama açıklama gücü sınırlıdır: Kovaryatlar hızdaki değişkenliğin ancak dörtte biri kadarını açıklar; kalan kısım operatör, teknoloji ve paket gibi açık veride bulunmayan etkenlere bağlıdır. MLlib'de blok CV ile seçilen hiperparametreler GBT için en büyük derinlik 3 ve 80 yineleme, RandomForest için 120 ağaç ve en büyük derinlik 10 olarak bulunmuştur. Taban çizgisine göre MAE GBT'de 51,9 Mbps'ten 43,5 Mbps'e iner.

![Şekil 17. Model başarımı: uzamsal blok CV ve rastgele CV](canva_assets/11_model_dogrulama.png)

**Sızıntı.** CNN'de rastgele CV, uzamsal blok CV'ye göre R²'yi 0,038 birim yüksek gösterir. Komşu hücreler birbirine benzediğinden rastgele bölmede test hücresinin komşusu eğitimde kalır; bu fark, uzamsal veride rastgele doğrulamanın ne kadar iyimser olduğunun ölçüsüdür. Katlara göre sonuçlar:

**Tablo 22.** CNN'in katlara göre doğrulama sonuçları

| Kat | Uzamsal blok R² | Uzamsal blok MAE (Mbps) | Rastgele R² | Rastgele MAE (Mbps) |
|---|---|---|---|---|
| 1 | 0,315 | 67,1 | 0,279 | 63,0 |
| 2 | 0,257 | 58,5 | 0,310 | 61,3 |
| 3 | 0,213 | 66,7 | 0,312 | 62,1 |
| 4 | 0,266 | 61,6 | 0,306 | 61,5 |
| 5 | 0,265 | 70,0 | 0,325 | 62,7 |

**Hata dilimleri.** Modeller en çok ihtiyaç duyulan yerde en zayıftır:

**Tablo 23.** MLlib GBT hata dilimleri (uzamsal ayrık test)

| Dilim | Hücre | RMSE (log) | MAE (Mbps) | Yanlılık çarpanı | R² (log) |
|---|---|---|---|---|---|
| Tümü | 4.377 | 0,994 | 43,498 | 1,006 | 0,239 |
| Kırsal | 3.044 | 1,047 | 35,701 | 1,004 | 0,044 |
| Kentsel | 1.333 | 0,860 | 61,303 | 1,011 | 0,231 |
| 1 test | 1.146 | 1,139 | 34,575 | 1,178 | −0,018 |
| 2–9 test | 1.677 | 1,022 | 37,895 | 1,087 | 0,028 |
| 10+ test | 1.554 | 0,835 | 56,125 | 0,823 | 0,245 |

**Tablo 24.** CNN hata dilimleri (uzamsal blok CV)

| Dilim | Hücre | RMSE (log) | MAE (Mbps) | Yanlılık çarpanı | R² (log) |
|---|---|---|---|---|---|
| Tümü | 35.497 | 1,071 | 64,778 | 1,150 | 0,268 |
| Kırsal | 17.532 | 1,110 | 44,592 | 1,132 | 0,059 |
| Kentsel | 17.965 | 1,032 | 84,477 | 1,167 | 0,150 |
| 1 test | 9.306 | 1,283 | 51,205 | 1,486 | −0,123 |
| 2–9 test | 13.264 | 1,112 | 60,503 | 1,242 | 0,049 |
| 10+ test | 12.927 | 0,835 | 78,935 | 0,883 | 0,266 |

Kırsal dilimde R² iki modelde de kentsel dilimin çok altındadır. Tek testli hücrelerde R² negatiftir ve yanlılık çarpanı 1'in üstündedir: Bu hücrelerin “gözlenen” hızı tek bir testin gürültüsünü taşır. On ve daha çok testli hücrelerde ise çarpan 1'in altına iner; model hızlı ve çok ölçülen hücreleri biraz düşük tahmin eder. Bu dilimler model kartında da yer alır ve tahminlerin hane ya da abone düzeyinde karar için kullanılamayacağını gösterir.

Türkiye'de **25,1 milyon kişi (%30,6)** hiç sabit test olmayan H3-r8 hücrelerinde yaşar (280.142 hücre); CNN bu hücrelerde medyan sabit hızı kırsalda 25,2, kentte 63,6 Mbps olarak tahmin eder. Karşılaştırma için testli hücrelerin gözlenen medyanı 45,6 Mbps'tir.

**SHAP (GBT).** En etkili öznitelikler ve bunların kır/kent yönü (modelin beklenen değeri 44,7 Mbps; 3.000 test hücresi açıklandı):

**Tablo 25.** MLlib GBT için TreeSHAP değerleri (ilk altı öznitelik)

| Öznitelik | Ort. mutlak SHAP | Kırsal (işaretli) | Kentsel (işaretli) |
|---|---|---|---|
| Kentsel sınıf (DEGURBA) | 0,288 | −0,259 | 0,354 |
| Komşu yapılaşma (log, GHSL) | 0,087 | −0,024 | 0,046 |
| Yapılaşma (log, GHSL) | 0,081 | −0,062 | 0,046 |
| Nüfus yoğunluğu (log) | 0,079 | −0,033 | 0,005 |
| Komşu yükseklik (km) | 0,061 | 0,008 | 0,033 |
| Komşu hız (blok dışı hedef gecikmesi) | 0,052 | −0,014 | 0,028 |

**Tablo 26.** MLlib RandomForest için TreeSHAP değerleri (ilk altı öznitelik)

| Öznitelik | Ort. mutlak SHAP | Kırsal (işaretli) | Kentsel (işaretli) |
|---|---|---|---|
| Nüfus yoğunluğu (log) | 0,149 | −0,129 | 0,132 |
| Kentsel sınıf (DEGURBA) | 0,107 | −0,094 | 0,134 |
| Komşu kentsel pay | 0,105 | −0,067 | 0,106 |
| Yapılaşma (log, GHSL) | 0,089 | −0,067 | 0,030 |
| Komşu nüfus yoğunluğu (log) | 0,069 | −0,051 | 0,056 |
| Komşu yapılaşma (log, GHSL) | 0,064 | −0,044 | 0,015 |

İki ağaç modeli de aynı etkenleri öne çıkarır, ama sıralama farklıdır: GBT'de kentsel sınıf tek başına baskınken RandomForest etkiyi nüfus yoğunluğu, kentsel sınıf ve komşu kentsel pay arasında paylaştırır. Bu, ilişkili özniteliklerde tek bir “en önemli değişken” yorumunun modele bağlı olduğunu gösterir. Kırsal hücrelerde bütün yerleşim öznitelikleri tahmini aşağı çeker (işaretli SHAP negatif), kentsel hücrelerde yukarı iter.

![Şekil 18. MLlib GBT öznitelik önemi (H3-r7)](canva_assets/10_mllib_oznitelik_onemi.png)

**CNN Saliency** kanal payları (Grad-CAM merkez odağı kırsal %31,7, kentsel %18,5):

**Tablo 27.** CNN Saliency kanal payları

| Kanal | Kırsal | Kentsel |
|---|---|---|
| Nüfus | 0,224 | 0,246 |
| Yapılaşma (GHSL) | 0,272 | 0,301 |
| Yol yoğunluğu | 0,120 | 0,123 |
| Yükseklik | 0,153 | 0,146 |
| Eğim | 0,230 | 0,184 |

Grad-CAM haritası örneklerin kırsalda %59,2, kentte %5,3 kadarında tamamen sıfır çıkar: Kırsal yamaların çoğunda son evrişim katmanı tahmini yükselten bir bölge bulamaz. Bu nedenle CNN için Saliency birlikte raporlanmıştır; Saliency'ye göre kırsalda eğim kanalının payı kentseldekinden yüksektir.

![Şekil 19. Kör noktalar: Türkiye H3-r8 hücrelerinde Ookla ile ölçülen sabit hız (üstte) ve hiç test olmayan nüfuslu hücrelerde CNN tahmini (altta)](canva_assets/16_kor_nokta_cnn.png)

![Şekil 20. MLlib GBT için TreeSHAP: özniteliklerin ortalama mutlak katkısı (solda) ve kırsal ile kentsel hücrelerdeki yönü (sağda)](canva_assets/18_shap_mllib.png)

![Şekil 21. CNN açıklanabilirliği: kırsal ve kentsel hücrelerde Saliency kanal payları (solda) ile örnek 9×9 km pencerelerde nüfus kanalı ve Grad-CAM haritaları (sağda)](canva_assets/19_cnn_saliency_gradcam.png)

### 5.6 Türkiye köprüsü: TR-DDI ve BTK tutarlılığı

**Tablo 28.** TR-DDI'ye göre dijital uçurumu en yüksek on il (2026Q3)

| İl | TR-DDI | Sabit hız (Mbps) | Kır/kent oranı | Kör nokta payı | BTK sabit GB/100 | LISA |
|---|---|---|---|---|---|---|
| Mardin | 100 | 114,81 | 0,26 | 0,62 | 13,01 | Anlamsız |
| Ağrı | 90,02 | 131,29 | 0,29 | 0,61 | 6,95 | Anlamsız |
| Kars | 89,45 | 148,13 | 0,21 | 0,66 | 14,82 | Yüksek–Yüksek |
| Zonguldak | 84,36 | 132,63 | 0,19 | 0,46 | 24,65 | Anlamsız |
| Ardahan | 82,87 | 154,84 | 0,33 | 0,73 | 17,44 | Anlamsız |
| Sinop | 81,84 | 120,13 | 0,28 | 0,62 | 19,35 | Anlamsız |
| Çanakkale | 77,06 | 139,77 | 0,24 | 0,54 | 26,89 | Anlamsız |
| Amasya | 76,43 | 134,85 | 0,21 | 0,47 | 21,14 | Anlamsız |
| Sakarya | 75,81 | 136,63 | 0,24 | 0,39 | 23,04 | Anlamsız |
| Yozgat | 75,73 | 143,85 | 0,23 | 0,50 | 18,43 | Anlamsız |

**Tablo 29.** TR-DDI'ye göre dijital uçurumu en düşük beş il (2026Q3)

| İl | TR-DDI | Sabit hız (Mbps) | Kır/kent oranı | Kör nokta payı | Fiber payı |
|---|---|---|---|---|---|
| İstanbul | 0,00 | 248,39 | 0,26 | 0,13 | 0,47 |
| Ankara | 11,70 | 230,69 | 0,22 | 0,16 | 0,52 |
| İzmir | 14,64 | 221,66 | 0,24 | 0,21 | 0,43 |
| Bursa | 24,18 | 199,83 | 0,23 | 0,23 | 0,33 |
| Yalova | 27,62 | 132,05 | 0,43 | 0,16 | 0,25 |

Uçurumun en yüksek olduğu on ilin dördü Doğu ve Güneydoğu Anadolu'dan (Mardin, Ağrı, Kars, Ardahan), üçü Karadeniz'den (Zonguldak, Sinop, Amasya), ikisi Marmara'dan (Çanakkale, Sakarya), biri İç Anadolu'dandır (Yozgat). En düşük beş ilin dördü en büyük dört kenttir (İstanbul, Ankara, İzmir, Bursa); beşincisi Yalova'dır. Dikkat çekici olan, bu dört büyük kentte sabit kır/kent oranının Türkiye geneli oranından (0,31) bile düşük olmasıdır: Büyük kentlerde endeksi düşüren, yüksek ortalama hız ile düşük kör nokta ve yavaş nüfus paylarıdır, kırsal hücrelerin hızlı olması değil.

![Şekil 22. 81 ilde Türkiye Dijital Uçurum Endeksi (TR-DDI, 0–100; 2026Q3)](canva_assets/12_tr_ddi_haritasi.png)

**Endeksin yapısı ve dayanıklılığı.** İlk temel bileşen beş göstergedeki varyansın %43,8 kadarını açıklar. PCA ağırlıklı endeks ile eşit ağırlıklı endeksin il sıralamaları neredeyse aynıdır (Spearman ρ = 0,984); herhangi bir gösterge çıkarıldığında da sıralama büyük ölçüde korunur (bir gösterge dışarıda bırakıldığında Spearman ρ 0,81 ile 0,92 arasındadır). Hiçbir ilde eksik gösterge doldurulmamıştır (0 il).

**Tablo 30.** TR-DDI bileşenleri, PCA ağırlıkları ve tek bileşen çıkarma testi

| Bileşen | PCA ağırlığı | Bileşen çıkarıldığında sıralama uyumu (Spearman ρ) |
|---|---|---|
| Sabit ağ kır-kent açığı | 0,189 | 0,871 |
| Mobil ağ kır-kent açığı | 0,172 | 0,919 |
| Hız açığı | 0,297 | 0,875 |
| Kör nokta nüfus payı | 0,186 | 0,812 |
| 25 Mbps altı nüfus payı | 0,156 | 0,903 |

**BTK ile tutarlılık (H6).** TR-DDI resmî altyapı göstergeleriyle beklenen yönde, negatif ilişkilidir:

**Tablo 31.** TR-DDI ile BTK göstergeleri arasındaki ilişki (81 il)

| BTK göstergesi | Spearman ρ | p | Pearson r | p |
|---|---|---|---|---|
| Sabit genişbant abone / 100 kişi | −0,335 | 0,002 | −0,388 | < 0,001 |
| Fiber abone / 100 kişi | −0,448 | < 0,001 | −0,577 | < 0,001 |
| Fiber payı | −0,320 | 0,004 | −0,321 | 0,004 |
| xDSL payı | 0,433 | < 0,001 | 0,384 | < 0,001 |
| Fiber km / 10.000 kişi | 0,154 | 0,170 | 0,210 | 0,059 |
| Fiber km / 100 km² | −0,353 | 0,001 | −0,446 | < 0,001 |
| Mobil genişbant abone / 100 kişi | −0,169 | 0,132 | −0,295 | 0,008 |

Ölçülen il hızı da BTK göstergeleriyle tutarlıdır: Fiber payı yüksek illerde nüfus ağırlıklı sabit hız yüksektir. Fiber hat uzunluğunun nüfusa oranı ise hızla anlamlı ilişki göstermez; hattın varlığı, abonenin fibere bağlanmış olması kadar belirleyici değildir.

**Tablo 32.** İl düzeyinde ölçülen sabit hız ile BTK göstergeleri arasındaki ilişki (81 il)

| BTK göstergesi | Spearman ρ | p | Pearson r | p |
|---|---|---|---|---|
| Sabit genişbant abone / 100 kişi | 0,266 | 0,017 | 0,385 | < 0,001 |
| Fiber payı | 0,470 | < 0,001 | 0,446 | < 0,001 |
| Fiber km / 10.000 kişi | −0,183 | 0,102 | −0,202 | 0,071 |

![Şekil 23. TR-DDI ile BTK altyapı endeksinin karşılaştırması (81 il; turuncu = son km adayı)](canva_assets/14_tr_ddi_btk_altyapi.png)

Aynı karşılaştırma etkileşimli bir Plotly panosu olarak da üretilir (`outputs/maps/turkiye_dijital_ucurum_panosu.html`). Panonun solunda 81 ilin TR-DDI haritası, sağında TR-DDI ile BTK altyapı endeksinin saçılım grafiği yer alır; bir ilin üzerine gelindiğinde TR-DDI, nüfus ağırlıklı sabit hız, kır/kent oranı, 100 kişi başına sabit genişbant abonesi ve fiber payı birlikte görünür. Turuncu noktalar son kilometre darboğazı adaylarıdır: Bu iller saçılım grafiğinin sağ üst bölgesinde, yani resmî altyapı göstergeleri ortalamanın üstünde olduğu hâlde ölçülen uçurumu yüksek konumdadır.

![Şekil 24. Etkileşimli Türkiye dijital uçurum panosu: TR-DDI haritası ve BTK altyapı endeksiyle saçılım (2026Q3; ekran görüntüsü, turuncu = son km adayı)](canva_assets/25_interaktif_tr_ddi_panosu.png)

**Mekânsal yapı.** Global Moran's I = **0,142** (beklenen değer −0,013, z = 2,14, p = 0,034); sabit kır/kent oranı da benzer bir kümelenme gösterir (I = 0,139, p = 0,036). Yerel analizde 72 il anlamsız çıkar; anlamlı iller şunlardır:

**Tablo 33.** TR-DDI için anlamlı yerel Moran (LISA) kümeleri

| İl | Küme | TR-DDI | Sabit kır/kent oranı | Sözde p |
|---|---|---|---|---|
| Kars | Yüksek–Yüksek | 89,449 | 0,214 | 0,024 |
| Iğdır | Yüksek–Yüksek | 63,040 | 0,328 | 0,002 |
| Çorum | Düşük–Yüksek | 53,623 | 0,270 | 0,020 |
| Erzurum | Düşük–Yüksek | 52,303 | 0,460 | 0,002 |
| Düzce | Düşük–Yüksek | 54,911 | 0,281 | 0,043 |
| İstanbul | Düşük–Düşük | 0,000 | 0,256 | 0,035 |
| Kocaeli | Düşük–Düşük | 33,645 | 0,237 | 0,006 |
| Kahramanmaraş | Düşük–Düşük | 51,381 | 0,239 | 0,024 |
| Yalova | Düşük–Düşük | 27,619 | 0,428 | 0,021 |

![Şekil 25. TR-DDI için yerel Moran (LISA) kümeleri (81 il, 9.999 permütasyon)](canva_assets/13_tr_ddi_lisa.png)

Yüksek–Yüksek (uçurum kümesi) iller kuzeydoğuda yan yanadır; Düşük–Düşük kümesi ağırlıkla İstanbul ve Doğu Marmara'da toplanır. Bu yapı, bölgesel bir yatırım programının il sınırları yerine komşu illeri birlikte ele alması gerektiğini düşündürür. Yerel test 81 ilin her biri için ayrı yapıldığından (çoklu karşılaştırma) %5 düzeyinde yalnız şans eseri birkaç yanlış pozitif beklenebilir; bu nedenle tek tek iller değil, küme örüntüsü yorumlanmalıdır.

![Şekil 26. Kır-kent uçurumu en derin 15 ilde nüfus ağırlıklı kırsal ve kentsel sabit hız (EB)](canva_assets/15_il_kir_kent_ucurumu.png)

**Son kilometre darboğazı adayları** (resmî altyapı üst üçte birlik, ölçülen uçurum yüksek): Artvin, Çanakkale, Erzincan, Kars, Niğde, Tunceli, Yozgat, Bayburt, Kırıkkale, Ardahan.

### 5.7 Hipotezlerin değerlendirilmesi

**Tablo 34.** Hipotezler, kanıtlar ve kararlar

| Hipotez | Kanıt | Karar |
|---|---|---|
| H1 Uçurum var | Oran 0,31 [0,28; 0,36] | Desteklendi |
| H2 Uçurum daralıyor | Sabit ağda yılda %−8,2 (p < 0,001) | Reddedildi: Uçurum açılıyor. |
| H3 Yöntemden bağımsız | Ookla 0,36 [0,21; 0,60], NDT 0,79 [0,49; 1,35] | Kısmen: Oranlar ayırt edilemez, ama NDT ile uçurum kanıtlanamaz. |
| H4 Seçime dayanıklı | IPW 0,22, AIPW 0,20, Heckman 0,25; devrilme çarpanı ×11,1 | Desteklendi |
| H5 Hayal kırıklığı | β = 0,070 (pozitif) | Reddedildi |
| H6 Dış geçerlilik | TR-DDI ile fiber abone/100: ρ = −0,45 (p < 0,001) | Desteklendi |
| Model ölçütü | GBT R² 0,239, taban −0,010 | Karşılandı; açıklama gücü sınırlı |

## 6. Tartışma: SKA 9.c, SKA 10.2 ve etik

**AS-1 ve zaman boyutu.** Türkiye'de kırsal/kentsel oran 0,31 olup tabloda yer alan ülkeler arasındaki en düşük orandır. 2019'dan bu yana mutlak hızlar hem kırda (yılda %27,9) hem kentte (yılda %37,0) artmıştır; oranın eğilimine ilişkin karar şudur: *Iraksama (uçurum açılıyor)*. Kentsel hız kırsaldan daha hızlı büyüdüğü için mutlak erişimdeki iyileşme göreli uçurumu kapatmamış, tersine açmıştır. İller arasında ise kırsal hızda β-yakınsama gözlenir (β = −0,049, p = 0,035): Kırsalı geride kalan iller ortalamada daha hızlı büyümektedir; buna karşın iller arası dağılım (σ: *sigma-ıraksama*) genişlemektedir ve her ilin içinde kent kırdan daha hızlı ilerlemektedir. **SKA 9.c** için izlenmesi gereken gösterge ortalama hız değil, **nüfus ağırlıklı kırsal hız ve kır/kent oranıdır**.

**AS-2 ve ölçüm yöntemi.** Ookla ile NDT aynı olguyu ölçmez: Ookla yakın sunucuya çoklu bağlantıyla erişim hattının tavanını, NDT tek bağlantıyla uçtan uca yolu ölçer. İki yöntem arasında belirgin bir düzey farkı vardır (Ookla il medyanları NDT'nin 3,28 katı). Kır/kent oranı için tablo daha az kesindir: Aynı ekolojik yöntemle oran Ookla'da 0,36 [0,21; 0,60], NDT'de 0,79 [0,49; 1,35] çıkar. Aralıklar örtüştüğü için iki yöntemin oranları arasında istatistiksel olarak ayırt edilebilir bir fark gösterilemez; ancak NDT'nin aralığı 1'i içerdiğinden uçurumun varlığı NDT ölçümüyle tek başına kanıtlanamaz. Uçurumun büyüklüğü ve kesinliği bu nedenle ölçüm yöntemine bağlıdır; tek bir yönteme dayanan politika hedefi kırılgandır.

**Seçim yanlılığı.** Kırsal nüfusun büyük kısmı hiç ölçülmemektedir (testli hücre payı %9,7). Bu, başlı başına bir **SKA 10.2** kapsama sorunudur: Ölçülmeyen ihtiyaç planlamaya girmez. Ancak hiçbir düzeltme uçurumu kapatmaz: Heckman (0,25) naif tahminle (0,25) neredeyse aynıdır; gözlenen değişkenlere göre düzelten IPW (0,22) ve AIPW (0,20) ise uçurumu daha da **büyük** gösterir, çünkü testsiz kırsal hücreler testli kırsal hücrelerden daha seyrek nüfuslu ve daha az yapılaşmıştır. Duyarlılık analizi uçurumun kapanması için testsiz kırsal hücrelerin benzer testli hücrelerden 11,1 kat daha hızlı olması gerektiğini gösterir; bu, olağan dışı güçlü bir varsayımdır. “Kırsalda internet yavaş” yargısının **güçlü biçimi** (uçurum yalnızca seçim yanlılığından ibarettir) bu veride **çürütülür**; **naif biçimi** (tek bir test ortalaması uçurumu doğru verir) de çürütülür, çünkü büyüklük ağırlıklandırmaya, çeyreğe ve yönteme duyarlıdır. Hayal kırıklığı testi “yavaş bağlantısı olan daha çok test eder” mekanizmasını desteklemez (β = 0,070).

**Kör noktalar ve açıklanabilirlik.** 25,1 milyon kişinin yaşadığı hücrelerde hiç ölçüm yoktur. CNN tahminleri bu boşluğu bir öncül olarak doldurur. SHAP'e göre MLlib modelinde en güçlü etken kır/kent sınıfıdır, onu hücrenin ve çevresinin yapılaşması ile nüfus yoğunluğu izler; CNN Saliency'de de yapılaşma ve nüfus kanalları baskındır, eğim ise kırsalda daha belirleyicidir. Model kartındaki kır/kent hata dilimleri kırsal tahminlerin daha belirsiz olduğunu ve tek testli hücrelerde hatanın en yüksek olduğunu açıkça raporlar; tahminler ölçümün yerine geçmez.

**Türkiye köprüsü.** TR-DDI'nin BTK fiber yaygınlığıyla beklenen yönde ilişkili olması endeksin dış geçerliliğini destekler. Resmî altyapı göstergeleri iyi olduğu hâlde ölçülen uçurumu yüksek iller (Artvin, Çanakkale, Erzincan, Kars, Niğde, Tunceli, Yozgat, Bayburt, Kırıkkale, Ardahan) son kilometre (il merkezinden köye erişim ağı) darboğazına işaret eder.

**Resmî göstergelerle ilişki.** BTK'nın 100 kişi başına sabit genişbant aboneliği, SKA 17.6.1 göstergesinin il düzeyindeki yakın karşılığıdır. Bu gösterge TR-DDI ile negatif ilişkilidir (Spearman ρ = −0,33), ancak ilişki fiber abone sayısındaki kadar güçlü değildir (ρ = −0,45). Abonelik sayısı bağlantının *var olup olmadığını*, ölçülen hız ise *ne kadar iyi* olduğunu söyler; iki gösterge birbirinin yerine geçmez. Önerilen nüfus ağırlıklı kırsal hız ve kör nokta nüfus payı, mevcut kapsama (9.c.1) ve abonelik (17.6.1) göstergelerinin bıraktığı boşluğu doldurmaya adaydır.

**Açık veri ve veri yönetişimi.** Proje FAIR ilkelerini şöyle karşılar: Veri *bulunabilir* (her veri setinin S3 adresi ve özeti soyağacındadır), *erişilebilir* (Ookla kovası kimlik bilgisi olmadan okunur), *birlikte çalışabilir* (Parquet, H3 ve ISO 3166-2 kodları kullanılır) ve *yeniden kullanılabilir* (lisans damgası, veri künyesi ve model kartı vardır). Bütün metriklerin değeri tek bir dosyada (`metrics_summary.json`) tutulur ve rapor, sunum ile belgeler bu dosyadan doldurulur. Bu yapı, paydası ve filtresi bir kez tanımlanan bir *anlam katmanı* işlevi görür: Aynı “kır/kent oranı” her belgede aynı tanımla ve aynı değerle görünür. Ookla'nın ticari olmayan kullanım koşulu ise bir veri alanında makinece okunur bir kullanım politikasıyla (ör. ODRL) ifade edilebilir; bu, türetilmiş ürünlerin lisans zincirinin otomatik izlenmesini sağlardı.

**Etik.** Tüm veriler toplulaştırılmıştır; kişisel veri yoktur. Az testli karolar büzülme ve güven aralıklarıyla sunulur, ölçülen ve tahmin edilen değerler ayrı katmanlardadır. Ookla lisansı gereği tüm türetilmiş ürünler ticari olmayan ve aynı lisanslıdır; `license_guard` son pipeline koşusunda 107 dosyada 0 damgasız dosya bulmuştur. Verinin nereden ve ne zaman geldiği `results/data_manifest.json` ile bağımsız olarak doğrulanabilir. M-Lab'ın ham ölçüm tabloları istemci IP adresini içerir; proje yalnız toplulaştırılmış Statistics API histogramlarını kullandığı için bu risk doğmamıştır. Az testli bir karo tek bir hanenin bağlantısını yansıtabileceğinden harita ve tablolarda karo yerine H3 hücresi ve büzülmüş değerler kullanılmıştır.

### 6.1 Geçerlilik tehditleri

- **Yapı geçerliliği:** Ookla karo ortalaması “erişilebilir hız” değil, test yapan kullanıcıların ölçtüğü hızdır; NDT ise uçtan uca yolu ölçer. Kır/kent tanımı DEGURBA'dır; TÜİK'in idari tanımıyla sonuçlar farklılaşabilir. Yapılaşma kanalı gece ışığı değil GHSL yapılaşmış alanıdır.
- **İç geçerlilik:** Seçim yanlılığı düzeltmeleri gözlenen kovaryatlara ve Heckman'da dışlama kısıtına dayanır. Nüfus yoğunluğu hızı doğrudan etkiliyorsa dışlama kısıtı zayıflar; bu nedenle sonuç tek bir modele değil, beş tahmin ile iki duyarlılık analizinin birlikte gösterdiği yöne dayandırılmıştır.
- **Dış geçerlilik:** Örneklem modu Türkiye ve komşularının sınır kutusuyla sınırlıdır; komşu ülke değerleri sınır bölgelerini temsil eder. Sonuçlar küresel ölçeğe genellenmemelidir.
- **İstatistiksel sonuç geçerliliği:** Güven aralıkları uzamsal bloklarla hesaplanmıştır; yine de 81 ilde yapılan yerel testler çoklu karşılaştırma içerir. Ekolojik oranlar il düzeyi ilişkilerden türetildiği için ekolojik yanılgı riski taşır.
- **Zaman geçerliliği:** Mobil ağdaki tek çeyreklik kırılma eğilim testlerini etkiler; sabit ağ sonuçları bu açıdan daha sağlamdır.

<!-- PAGEBREAK -->

### 6.2 Uçtan uca proje akışının değerlendirmesi

Bir açık veri projesi sorudan iletişime kadar sekiz adımda ele alınabilir; her adımın kendine ait bir ölçütü vardır. Aşağıdaki tablo, bu projenin her adımda neyi ölçtüğünü ve sonucun raporun hangi bölümünde bulunduğunu özetler.

**Tablo 35.** Uçtan uca proje akışı: adımlar, ölçütler ve projedeki karşılıkları

| Adım | Ölçüt | Projedeki karşılığı | Bölüm |
|---|---|---|---|
| 1. Soru ve payda | Önceden yazılmış karar kuralı; doğru payda | Oran < 1 ve %95 GA 1'i içermiyorsa uçurum vardır; yargı üç düzeltmede de aynı yönde kalmalıdır. Payda nüfustur: Türkiye 2026Q3 naif test ağırlıklı oran 0,41, nüfus ağırlıklı oran 0,31 | 2, 4.2, 5.1 |
| 2. Kaynak, lisans ve metaveri | Lisans uyumu; soyağacı | Türetilmiş ürünler CC BY-NC-SA 4.0; 78 veri seti, 36 canlı çekim; son koşuda 107 dosyada 0 damgasız dosya; veri künyesi ve model kartı | 3, 3.4 |
| 3. Katmanlar ve kalite | Bronz/gümüş/altın; tamlık ve geçerlilik | 4.381.320 ham satır; karoların %75,1 kadarında 10'dan az test (EB büzülmesi); NDT verisi dönmeyen iller doldurulmadı, karşılaştırma 73 il üzerinde | 3.3, 4.1 |
| 4. Ölçek | Adım süreleri; darboğaz | Spark toplulaştırması 15,7 sn; en uzun adım CNN (1.562,8 sn): Darboğaz veri okuma değil modellemedir. | 4.10 |
| 5. Yöntem | Seçim düzeltmesi; sızıntı denetimi | Naif 0,25, IPW 0,22, AIPW 0,20, Heckman 0,25; δ eşiği ×11,1; CNN R² rastgele CV'de 0,307, uzamsal blok CV'de 0,268 | 4.5, 5.4, 5.5 |
| 6. Gizlilik ve adalet | Toplulaştırma; grup bazında hata | Kişisel veri yok; CNN R² kırsalda 0,059, kentte 0,150; tahminler ölçümün yerine geçmez | 5.5, 6 |
| 7. Güven aralığı ve görselleştirme | Bağımsız birim; dürüst ölçek | H3-r4 blok bootstrap: 0,31 [0,28; 0,36]; NDT ile 0,79 [0,49; 1,35]; Ookla/NDT farkı log ölçekte Bland-Altman ile | 4.9, 5.1, 5.3 |
| 8. Tekrar üretilebilirlik | Tek kaynak; sabit ortam ve veri | Sayılar `results/metrics_summary.json` dosyasından; `requirements.lock`; çeyrek ve tohum yapılandırmada sabit; tek komut `make all` | Ek A |

## 7. Sınırlılıklar

1. Örneklem modu (`--mode sample`) Türkiye ve sekiz komşu ülkenin sınır kutusu içindeki bölümünü kapsar; küresel karşılaştırma tam modda (Spark ve BigQuery) yapılır ve bu raporda yer almaz. Komşu ülkelerin kutu içindeki nüfusu bazı ülkelerde çok küçüktür (bkz. 3.1); bu ülkelerin değerleri ülke ortalaması olarak okunmamalıdır.
2. GCP kimlik bilgisi bulunmadığından M-Lab il düzeyinde birleştirilmiştir; NDT kır/kent oranı ekolojik çıkarımdır ve NDT istatistik kapsamı 2024Q1 ile sınırlıdır. Statistics API'nin veri döndürmediği iller nedeniyle karşılaştırma 73 il üzerindedir.
3. Ookla karo ortalamaları tekil test değildir; açık veri operatör, teknoloji ve paket bilgisi içermez.
4. Kodda `ntl` adını taşıyan kanal gece ışığı değildir: VIIRS verisi ücretsiz hesap gerektirdiği için yerine JRC GHSL 2020 yapılaşmış alan katmanı kullanılmıştır. Yol kanalı, OSM ana yol ağı yerine Natural Earth 1:10m yollarıdır. Kırsal pay TÜİK idari tanımı yerine DEGURBA'dır.
5. Heckman tanımlaması dışlama kısıtına dayanır; bu nedenle δ- ve ρ-duyarlılık analizleri raporlanmıştır. IPW/AIPW için eğilim skoru örtüşmesi zayıftır: AIPW'de eğilim skoru 0,02 sınırında kırpılmış ve bu kırpma gözlemlerin %32,9 kadarını etkilemiştir; kırsal hücrelerin büyük kısmı için bu tahminler model dışa değerlemesine dayanır.
6. Model açıklama gücü sınırlıdır (MODEL_CARD); kör nokta tahminleri ölçüm değildir. Grad-CAM haritası kırsal örneklerin çoğunda sıfır çıktığı için CNN açıklamaları kırsalda Saliency'ye dayanır.
7. Mobil panelde 2026'daki kentsel hız sıçramasının nedeni açık veriden belirlenemez; mobil eğilim sonuçları bu kırılmaya duyarlıdır.

## 8. Sonuç ve politika önerileri

**Ana fikir.** Çalışmanın sonucu beş parçada özetlenebilir:

- **Kime:** Genişbant politikasını yürüten ve SKA 9.c ile 10.2'yi izleyen birimlere (ör. BTK).
- **Ne:** Türkiye'de kırsal sabit internet hızı kentin çok gerisindedir; uçurum seçim yanlılığı düzeltmelerinden sonra da sürer ve 2019'dan bu yana açılmaktadır.
- **Ne kadar:** Kır/kent oranı 0,31 (kırsal 61,5, kentsel 198,8 Mbps; 2026Q3); oran yılda %−8,2 değişmektedir.
- **Ne kadar emin:** %95 GA [0,28; 0,36] (uzamsal blok bootstrap). IPW, AIPW ve Heckman düzeltmelerinde oran 0,20–0,25 aralığında, 1'in çok altında kalır (hücre düzeyi geometrik ortalama; 0,31 ile aynı ölçekte değildir). Belirsizliğin ana kaynağı ölçüm yöntemidir: NDT ile oranın güven aralığı 1'i içerir.
- **Ne yapmalı (yorum):** Ölçülmeyen nüfus izlenmeli (%30,6); resmî izleme Ookla ve NDT'yi birlikte raporlamalı; yatırım son kilometreye kaydırılmalıdır.

Ayrıntılı sonuçlar ve öneriler:

1. **Uçurum gerçektir ve seçim düzeltmesine dayanıklıdır.** Türkiye sabit genişbantta kırsal hız kentin %31 düzeyindedir; IPW, AIPW ve Heckman uçurumu kapatmaz.
2. **Büyüklük yönteme bağlıdır.** Resmî izleme Ookla ve NDT'yi (veya BTK'nın kendi ölçümünü) birlikte, nüfus ağırlıklı ve güven aralıklı raporlamalıdır.
3. **Ölçülmeyen nüfus ayrı bir göstergedir.** Kör nokta nüfus payı (%30,6) SKA 10.2 izleme setine eklenmelidir; kırsal ölçüm kapsaması artırılmadan kesin yargı verilmemelidir.
4. **Zaman eğilimi:** *Iraksama (uçurum açılıyor)*. Yatırımın göreli uçurumu kapatıp kapatmadığı ortalama hızla değil, oranla izlenmelidir.
5. **Son kilometre:** Artvin, Çanakkale, Erzincan, Kars, Niğde, Tunceli, Yozgat, Bayburt, Kırıkkale, Ardahan gibi illerde yatırım il merkezinden köy erişim ağına kaydırılmalı; bakırdan (xDSL) fibere geçiş en güçlü kaldıraçtır.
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
- Measurement Lab (t.y.). *The M-Lab NDT Data Set*, 2024Q1 çeyreği. https://measurementlab.net/tests/ndt
- Mitchell, M. et al. (2019). Model cards for model reporting. *FAT\* '19*, 220–229.
- Moran, P. A. P. (1950). Notes on continuous stochastic phenomena. *Biometrika*, 37(1/2), 17–23.
- Morris, C. N. (1983). Parametric empirical Bayes inference: theory and applications. *JASA*, 78(381), 47–55.
- Natural Earth (t.y.). *1:10m Cultural Vectors: Roads* [veri seti, kamu malı]. “Made with Natural Earth. Free vector and raster map data @ naturalearthdata.com.”
- Newey, W. K., & West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. *Econometrica*, 55(3), 703–708.
- Ookla (2026). *Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps* [veri seti]. https://github.com/teamookla/ookla-open-data. Lisans: CC BY-NC-SA 4.0. Lisansın istediği atıf: “Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps was accessed on 7 December 2026 from AWS. Based on Şilan Pehlivan’s analysis of Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps for 2019Q1–2026Q3. Ookla trademarks used under license and reprinted with permission.”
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
- **Sabit çeyrek:** Kesit çeyrekleri 2024Q1 ve 2026Q3, panel 2019Q1–2026Q3 olarak yapılandırmada sabitlenmiştir.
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

![Şekil 27. Streamlit inceleme panelinin açılış ekranı: temel metrikler ve canlı veri soyağacı (ekran görüntüsü)](canva_assets/26_streamlit_inceleme_paneli.png)

## Ek B: Değişken ve kavram sözlüğü

**Tablo 36.** Raporda kullanılan değişkenler ve kavramlar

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

**Tablo 37.** 81 il için TR-DDI, ölçülen hız göstergeleri ve BTK fiber payı (2026Q3; TR-DDI'ye göre azalan)

| İl | TR-DDI | Sabit hız (Mbps) | Sabit kır/kent | Mobil kır/kent | Kör nokta payı | Fiber payı | LISA | Son km adayı |
|---|---|---|---|---|---|---|---|---|
| Mardin | 100 | 114,81 | 0,26 | 0,28 | 0,62 | 0,43 | Anlamsız | hayır |
| Ağrı | 90,02 | 131,29 | 0,29 | 0,23 | 0,61 | 0,35 | Anlamsız | hayır |
| Kars | 89,45 | 148,13 | 0,21 | 0,21 | 0,66 | 0,38 | Yüksek–Yüksek | evet |
| Zonguldak | 84,36 | 132,63 | 0,19 | 0,28 | 0,46 | 0,16 | Anlamsız | hayır |
| Ardahan | 82,87 | 154,84 | 0,33 | 0,25 | 0,73 | 0,26 | Anlamsız | evet |
| Sinop | 81,84 | 120,13 | 0,28 | 0,39 | 0,62 | 0,19 | Anlamsız | hayır |
| Çanakkale | 77,06 | 139,77 | 0,24 | 0,29 | 0,54 | 0,26 | Anlamsız | evet |
| Amasya | 76,43 | 134,85 | 0,21 | 0,31 | 0,47 | 0,22 | Anlamsız | hayır |
| Sakarya | 75,81 | 136,63 | 0,24 | 0,25 | 0,39 | 0,27 | Anlamsız | hayır |
| Yozgat | 75,73 | 143,85 | 0,23 | 0,28 | 0,50 | 0,32 | Anlamsız | evet |
| Tunceli | 75,02 | 123,66 | 0,34 | 0,32 | 0,64 | 0,33 | Anlamsız | evet |
| Şırnak | 74,56 | 129,89 | 0,31 | 0,36 | 0,55 | 0,38 | Anlamsız | hayır |
| Ordu | 74,13 | 167,71 | 0,17 | 0,22 | 0,46 | 0,30 | Anlamsız | hayır |
| Hatay | 73,71 | 114,02 | 0,29 | 0,33 | 0,28 | 0,17 | Anlamsız | hayır |
| Bayburt | 71,27 | 144,76 | 0,29 | 0,20 | 0,51 | 0,28 | Anlamsız | evet |
| Diyarbakır | 70,68 | 180,39 | 0,23 | 0,17 | 0,54 | 0,58 | Anlamsız | hayır |
| Kırıkkale | 70,67 | 119,25 | 0,46 | 0,50 | 0,55 | 0,38 | Anlamsız | evet |
| Giresun | 70,16 | 171,52 | 0,18 | 0,24 | 0,45 | 0,21 | Anlamsız | hayır |
| Bingöl | 69,81 | 155,78 | 0,25 | 0,26 | 0,54 | 0,37 | Anlamsız | hayır |
| Kütahya | 68,88 | 144,39 | 0,24 | 0,31 | 0,50 | 0,28 | Anlamsız | hayır |
| Artvin | 68,26 | 149,89 | 0,33 | 0,30 | 0,67 | 0,27 | Anlamsız | evet |
| Niğde | 68,21 | 171,65 | 0,20 | 0,27 | 0,50 | 0,47 | Anlamsız | evet |
| Kastamonu | 67,54 | 145,22 | 0,30 | 0,29 | 0,52 | 0,33 | Anlamsız | hayır |
| Aksaray | 67,19 | 141,46 | 0,24 | 0,28 | 0,40 | 0,36 | Anlamsız | hayır |
| Şanlıurfa | 65,86 | 126,38 | 0,28 | 0,45 | 0,51 | 0,40 | Anlamsız | hayır |
| Erzincan | 65,03 | 142,67 | 0,28 | 0,26 | 0,43 | 0,21 | Anlamsız | evet |
| Manisa | 63,95 | 181,31 | 0,17 | 0,22 | 0,37 | 0,25 | Anlamsız | hayır |
| Rize | 63,93 | 138,44 | 0,25 | 0,38 | 0,38 | 0,30 | Anlamsız | hayır |
| Çankırı | 63,64 | 143,61 | 0,40 | 0,22 | 0,52 | 0,29 | Anlamsız | hayır |
| Bartın | 63,33 | 138,24 | 0,32 | 0,41 | 0,58 | 0,29 | Anlamsız | hayır |
| Iğdır | 63,04 | 173,82 | 0,33 | 0,19 | 0,59 | 0,41 | Yüksek–Yüksek | hayır |
| Afyonkarahisar | 62,81 | 159,11 | 0,24 | 0,29 | 0,46 | 0,34 | Anlamsız | hayır |
| Burdur | 62,57 | 127,59 | 0,32 | 0,29 | 0,35 | 0,22 | Anlamsız | hayır |
| Elazığ | 61,27 | 156,85 | 0,25 | 0,21 | 0,38 | 0,50 | Anlamsız | hayır |
| Konya | 60,96 | 138,54 | 0,24 | 0,30 | 0,34 | 0,20 | Anlamsız | hayır |
| Edirne | 60,34 | 150,66 | 0,22 | 0,34 | 0,43 | 0,23 | Anlamsız | hayır |
| Kırklareli | 59,16 | 169,03 | 0,22 | 0,28 | 0,47 | 0,39 | Anlamsız | hayır |
| Uşak | 59,08 | 148,79 | 0,22 | 0,29 | 0,30 | 0,40 | Anlamsız | hayır |
| Siirt | 59,03 | 156,02 | 0,28 | 0,36 | 0,65 | 0,47 | Anlamsız | hayır |
| Bolu | 58,26 | 142,17 | 0,30 | 0,30 | 0,35 | 0,24 | Anlamsız | hayır |
| Karaman | 57,38 | 145,43 | 0,21 | 0,29 | 0,31 | 0,19 | Anlamsız | hayır |
| Karabük | 57,14 | 140,74 | 0,26 | 0,31 | 0,33 | 0,45 | Anlamsız | hayır |
| Balıkesir | 55,90 | 160,47 | 0,21 | 0,31 | 0,41 | 0,24 | Anlamsız | hayır |
| Tokat | 55,21 | 142,14 | 0,30 | 0,36 | 0,46 | 0,22 | Anlamsız | hayır |
| Denizli | 55,10 | 159,59 | 0,17 | 0,27 | 0,24 | 0,18 | Anlamsız | hayır |
| Bitlis | 55,07 | 153,25 | 0,41 | 0,34 | 0,64 | 0,55 | Anlamsız | hayır |
| Trabzon | 54,96 | 169,62 | 0,21 | 0,28 | 0,34 | 0,47 | Anlamsız | hayır |
| Düzce | 54,91 | 148,25 | 0,28 | 0,28 | 0,28 | 0,27 | Düşük–Yüksek | hayır |
| Nevşehir | 54,81 | 126,25 | 0,32 | 0,39 | 0,35 | 0,26 | Anlamsız | hayır |
| Çorum | 53,62 | 141,33 | 0,27 | 0,36 | 0,40 | 0,31 | Düşük–Yüksek | hayır |
| Kilis | 53,50 | 101,73 | 0,49 | 0,37 | 0,40 | 0,30 | Anlamsız | hayır |
| Mersin | 53,06 | 147,79 | 0,23 | 0,32 | 0,28 | 0,37 | Anlamsız | hayır |
| Osmaniye | 52,45 | 145,95 | 0,27 | 0,25 | 0,25 | 0,29 | Anlamsız | hayır |
| Erzurum | 52,30 | 143,33 | 0,46 | 0,36 | 0,69 | 0,20 | Düşük–Yüksek | hayır |
| Kahramanmaraş | 51,38 | 172,79 | 0,24 | 0,25 | 0,36 | 0,48 | Düşük–Düşük | hayır |
| Samsun | 48,34 | 196,96 | 0,19 | 0,25 | 0,39 | 0,40 | Anlamsız | hayır |
| Gaziantep | 47,87 | 148,72 | 0,28 | 0,27 | 0,24 | 0,40 | Anlamsız | hayır |
| Aydın | 47,78 | 175,92 | 0,21 | 0,32 | 0,34 | 0,33 | Anlamsız | hayır |
| Isparta | 47,67 | 164,94 | 0,20 | 0,26 | 0,23 | 0,33 | Anlamsız | hayır |
| Adıyaman | 47,05 | 158,82 | 0,36 | 0,34 | 0,50 | 0,39 | Anlamsız | hayır |
| Bilecik | 46,15 | 156,17 | 0,40 | 0,36 | 0,50 | 0,39 | Anlamsız | hayır |
| Sivas | 45,58 | 171,45 | 0,22 | 0,35 | 0,40 | 0,39 | Anlamsız | hayır |
| Adana | 45,41 | 163,29 | 0,35 | 0,31 | 0,44 | 0,34 | Anlamsız | hayır |
| Batman | 44,18 | 138,92 | 0,50 | 0,21 | 0,34 | 0,42 | Anlamsız | hayır |
| Antalya | 42,65 | 174,31 | 0,23 | 0,25 | 0,20 | 0,42 | Anlamsız | hayır |
| Hakkari | 41,91 | 153,59 | 0,53 | 0,37 | 0,66 | 0,44 | Anlamsız | hayır |
| Muş | 41,33 | 150,80 | 0,59 | 0,28 | 0,62 | 0,33 | Anlamsız | hayır |
| Muğla | 39,07 | 139,58 | 0,38 | 0,36 | 0,29 | 0,22 | Anlamsız | hayır |
| Van | 38,74 | 154,64 | 0,46 | 0,37 | 0,51 | 0,61 | Anlamsız | hayır |
| Kırşehir | 37,45 | 155,72 | 0,22 | 0,48 | 0,38 | 0,27 | Anlamsız | hayır |
| Tekirdağ | 34,92 | 177,36 | 0,27 | 0,33 | 0,33 | 0,42 | Anlamsız | hayır |
| Kayseri | 34,29 | 176,78 | 0,28 | 0,30 | 0,28 | 0,52 | Anlamsız | hayır |
| Kocaeli | 33,64 | 189,85 | 0,24 | 0,29 | 0,28 | 0,38 | Düşük–Düşük | hayır |
| Gümüşhane | 30,15 | 128,23 | 0,61 | 0,51 | 0,64 | 0,25 | Anlamsız | hayır |
| Eskişehir | 28,26 | 195,46 | 0,20 | 0,32 | 0,22 | 0,37 | Anlamsız | hayır |
| Malatya | 28,24 | 160,58 | 0,43 | 0,35 | 0,37 | 0,52 | Anlamsız | hayır |
| Yalova | 27,62 | 132,05 | 0,43 | 0,37 | 0,16 | 0,25 | Düşük–Düşük | hayır |
| Bursa | 24,18 | 199,83 | 0,23 | 0,32 | 0,23 | 0,33 | Anlamsız | hayır |
| İzmir | 14,64 | 221,66 | 0,24 | 0,32 | 0,21 | 0,43 | Anlamsız | hayır |
| Ankara | 11,70 | 230,69 | 0,22 | 0,30 | 0,16 | 0,52 | Anlamsız | hayır |
| İstanbul | 0,00 | 248,39 | 0,26 | 0,31 | 0,13 | 0,47 | Düşük–Düşük | hayır |

<sub>LISA sütununda “Anlamsız”, %5 düzeyinde anlamlı bir yerel küme bulunmadığını gösterir.</sub>

<!-- grudd_license: CC BY-NC-SA 4.0 -->
