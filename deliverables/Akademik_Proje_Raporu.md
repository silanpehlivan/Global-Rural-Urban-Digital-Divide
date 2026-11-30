# İnternet Hızında Kırsal-Kentsel Uçurum (Dünya & Türkiye)

**Büyük Veri ve Açık Veri Analitiği — Proje Raporu**
Şilan Pehlivan · Aralık 2026 · Depo: `Global-Rural-Urban-Digital-Divide` · Lisans: CC BY-NC-SA 4.0

## Özet

Kırsal alanlarda internetin "yavaş" olduğu sıkça dile getirilir; ancak bu iddianın dayandığı veriler çoğunlukla kullanıcıların kendi başlattığı hız testleridir ve **kimin test yaptığı** rastgele değildir. Bu çalışma Ookla Open Data (2024Q1 ve 2026Q3, sabit ve mobil, 269 748 karo, 3,6 milyon test) ile M-Lab NDT ölçümlerini Uber H3 altıgen ızgarasında WorldPop nüfusu ve DEGURBA kır-kent sınıflamasıyla birleştirir. Türkiye ve sekiz komşu ülkede nüfus ağırlıklı kırsal/kentsel hız oranı, az testli karolar için Empirical Bayes belirsizlikleri, iki ölçüm yönteminin uyumu, seçim yanlılığına karşı IPW ve Heckman düzeltmeleri, kör noktalar için bir CNN ve Türkiye'nin 81 ili için BTK resmî verileriyle sınanan bir Dijital Uçurum Endeksi (TR-DDI) hesaplanmıştır.

Bulgular şöyledir. (i) Türkiye sabit genişbantta kırsal/kentsel hız oranı 0,31'dir (%95 GA 0,28–0,36); bu, incelenen bölgedeki en derin uçurumdur. (ii) Ookla il medyanları M-Lab NDT'nin ortalama 3,28 katıdır ve yöntemler uçurumun büyüklüğünde de ayrışır: kır/kent oranı Ookla'da 0,36, NDT'de 0,79'dur (GA 1'i kapsar). (iii) Nüfuslu kırsal hücrelerin yalnızca %9,7'sinde test vardır. Heckman düzeltmesi 2026Q3'te uçurumu değiştirmez (ρ = 0,03, p = 0,53); 2024Q1'de ise anlamlı bir seçim vardır (ρ = 0,12, p = 0,014) ve uçurum %71'den %66'ya iner. "Yavaş bağlantılar daha çok test eder" varsayımı veride desteklenmez. (iv) Türkiye nüfusunun %30,6'sı son çeyrekte hiç sabit test olmayan hücrelerde yaşar. (v) TR-DDI, BTK fiber yaygınlığıyla beklenen yönde ilişkilidir (ρ = −0,45). Kars, Ardahan, Tunceli ve Bayburt gibi iller ise resmî altyapı göstergeleri iyi olduğu hâlde ölçülen uçurumu yüksek olan "son-kilometre darboğazı" adaylarıdır.

Sonuç olarak "kırsalda internet yavaş" yargısı Ookla verisinde seçim düzeltmesinden sonra **büyük ölçüde ayakta kalır**. Ancak büyüklüğü ağırlıklandırmaya, çeyreğe ve özellikle **ölçüm yöntemine** duyarlıdır; seçim ve yöntem kontrol edilmeden verilen tek bir sayı güvenilir değildir.

## 1. Giriş ve SKA bağlamı

Genişbant erişimi eğitim, sağlık ve istihdama katılımın ön koşulu hâline gelmiştir. BM Sürdürülebilir Kalkınma Amaçları'nın **9.c** hedefi BİT'e evrensel ve uygun fiyatlı erişimi, **10.2** hedefi ise herkesin sosyal ve ekonomik hayata katılımını öngörür. Kırsal-kentsel hız farkı bu iki hedefin kesiştiği yerde durur. Politika tartışmalarında kullanılan hız verileri ise çoğunlukla Ookla gibi *kullanıcı başlatımlı* testlerden gelir. Bu testlerin örneklemi, kimin akıllı telefonu ve merakı olduğuna, kimin bağlantısının sorun çıkardığına bağlıdır. Feamster ve Livingood (2020) ile Bauer ve ark. (2010), hız ölçümünün yöntem, sunucu yakınlığı ve kullanıcı seçimine ne kadar duyarlı olduğunu göstermiştir. Bu proje söz konusu iki kaygıyı, **yöntem farkını** ve **seçim yanlılığını**, büyük veri ölçeğinde nicel olarak sınar.

## 2. Araştırma soruları ve hipotezler

- **AS-1:** Kırsal ve kentsel bölgeler arasındaki internet hız uçurumu ülkelere göre nasıl değişiyor?
- **AS-2:** Kullanıcının başlattığı testler (Ookla) ile farklı yöntemli M-Lab NDT aynı sonucu veriyor mu?
- **H-çürütme:** "Kırsalda internet yavaş" sonucu, test yapma davranışındaki seçim yanlılığı kontrol edildiğinde değişir mi? Alt hipotez olarak, bağlantısı yavaş olanlar daha çok mu test ediyor?

## 3. Veri

| Kaynak | Kullanım | Ölçek (sample modu) | Lisans |
|---|---|---|---|
| Ookla Open Data | Sabit + mobil karolar, 2024Q1 ve 2026Q3 | 269 748 karo, 3 615 859 test, 9 ülke, 18 bölüm | CC BY-NC-SA 4.0 |
| M-Lab NDT | Statistics API günlük histogramları, 2024Q1 | 8 ülke + 73 il (≥30 test), 125 367 TR testi | Açık veri (atıf) |
| WorldPop 2020 (1 km) | Nüfus, DEGURBA | 107,6 M kişi (kutu içi), 177 121 H3-r7 hücresi, 948 094 TR H3-r8 hücresi | CC BY 4.0 |
| GHSL 2020, NE yollar, AWS DEM | CNN / ML kovaryatları | 30″ ızgara, 792 × 2 340 piksel | CC BY 4.0 / kamu malı |
| BTK il bülteni (2024) | Sabit/fiber/xDSL abone, fiber km | 81 il | Resmî kamu verisi |
| GADM 4.1, Natural Earth | İl ve ülke sınırları | 81 il, 9 ülke | Akademik / kamu malı |

Sample modu tek bir dizüstü bilgisayarda gerçek verilerle uçtan uca çalışır. Ookla dosyaları S3'ten anahtarsız okunur ve DuckDB `httpfs` ile yalnızca coğrafi kutu içindeki satırlar indirilir (çeyrek başına ~6 sn). Aynı kod tam modda Spark `s3a://` üzerinden 2019Q1–2026Q3 arasındaki 62 küresel dosyayı işler.

## 4. Yöntem

### 4.1 Büyük veri mimarisi

Zoom-16 quadkey'ler vektörel olarak karo merkezine çözülür; çözüm, Ookla'nın yayımladığı `tile_x/tile_y` değerleriyle 10⁻³ derece içinde örtüşür. Karolar H3 çözünürlük 7'ye (~5,2 km², küresel karşılaştırma) ve 8'e (~0,74 km², Türkiye) eşlenir. Ülke ve il, poligon içinde nokta eşlemesiyle atanır. İşlenmiş katmanlar `year_quarter × country_code` hiyerarşisinde zstd sıkıştırmalı Parquet olarak bölümlenir. H3 toplulaştırması PySpark'ta (`local[*]`) yapılır ve pandas motoruyla çapraz doğrulanır (en büyük göreli fark 2,8×10⁻¹⁵).

### 4.2 Nüfus ağırlıklandırma ve kır/kent sınıfı

Her karoya, bulunduğu WorldPop pikselinin yoğunluğu ile karo alanının çarpımı olan nüfus $P_i$ atanır. Bölgesel hız ham karo ortalaması yerine nüfus ağırlıklı ortalamadır:

$$\bar{V}^{pop}_{r,t} = \frac{\sum_{i \in r} P_i \, \tilde{v}_{i,t}}{\sum_{i \in r} P_i}$$

Burada $\tilde{v}_{i,t}$, Empirical Bayes ile stabilize edilmiş karo hızıdır (bkz. 4.3). Kır/kent sınıfı Eurostat DEGURBA birinci aşamasına göre belirlenir. Kent merkezi, ≥1 500 kişi/km² yoğunlukta ve ≥50 000 nüfuslu 4-komşulu kümelerdir; kentsel küme, ≥300 kişi/km² yoğunlukta ve ≥5 000 nüfuslu 8-komşulu kümelerdir; geri kalan hücreler kırsaldır. Bu tanımla Türkiye nüfusunun %78,3'ü kentsel hücrelerde yaşar.

### 4.3 Az testli karolarda belirsizlik

Karoların %75'inde, kırsal karoların ise %89'unda 10'dan az test vardır. Log hız için hiyerarşik model kurulur: $y_i | \theta_i \sim N(\theta_i, \sigma^2/n_i)$ ve $\theta_i \sim N(\mu_s, \tau^2_s)$. Burada $s$, ülke × kır/kent katmanıdır. Varyans bileşenleri, $(y_i-\mu)^2$ değerinin $1/n_i$ üzerine ağırlıklı regresyonuyla moment yöntemiyle bulunur. Büzülme katsayısı:

$$B_i = \frac{\sigma^2 / n_i}{\sigma^2 / n_i + \tau^2}, \qquad \hat{\theta}_i = (1-B_i)\, y_i + B_i \, \mu_s$$

Sonsal %95 aralığının göreli genişliği belirsizlik haritasında gösterilir. Bölgesel oranlar için H3-res4 blokları üzerinde uzamsal küme bootstrap'i (1 000 tekrar) kullanılır. Sentetik geri kazanım testinde EB, ham ortalamaya göre ortalama kare hatayı %40'tan fazla düşürür ve %95 aralıkların kapsama oranı 0,90–0,98 arasında kalır.

### 4.4 Yöntem farkı (AS-2)

Ookla çoklu TCP bağlantısıyla yakındaki bir sunucuyu ölçer; NDT ise tek bağlantıyla, çoğunlukla transit ağ üzerindeki M-Lab sunucusunu ölçer. İki kaynak `(il, çeyrek)` ve `(ülke, çeyrek)` anahtarlarıyla birleştirilir; tam modda anahtar `(h3, çeyrek)` olur. Karşılaştırmada şu araçlar kullanılır: log ölçekte Bland-Altman (çarpımsal yanlılık, uyum sınırları, orantısal yanlılık), M-Lab'ın 8 yarım-onluk dilimi üzerinde KS, log10 Mbps üzerinde Wasserstein-1 ve her yöntem için kır/kent oranı. Kır/kent oranı Ookla'da doğrudan, NDT'de ise il kentsel payı üzerinden Goodman ekolojik regresyonuyla hesaplanır.

### 4.5 Seçim yanlılığı: çürütme motoru

Analiz birimi her nüfuslu H3 hücresidir. Hücrede en az bir Ookla testi varsa $S_i=1$ kabul edilir; hız yalnızca bu durumda gözlenir. Dört tahmin karşılaştırılır:

1. **Naif:** Test ağırlıklı ortalama, yalnızca testli hücreler (manşetlerdeki sayı).
2. **Nüfus ağırlıklı:** Denklem 1, yine yalnızca testli hücreler.
3. **IPW:** Lojistik eğilim skoru $\hat{e}(X_i)=P(S_i=1|X_i)$ ile ağırlık $w_i = P_i / \hat{e}(X_i)$; gözlenen değişkenlere göre seçimi düzeltir.
4. **Heckman iki aşamalı model:** Probit seçim denklemi ve ters Mills oranı:

$$\lambda_i = \frac{\phi(Z_i \gamma)}{\Phi(Z_i \gamma)}, \qquad y_i = X_i \beta + \rho \sigma_\epsilon \lambda_i + u_i$$

$\lambda$ katsayısı ($\rho\sigma_\epsilon$), gözlenmeyen değişkenlere göre seçimi ölçer; p-değeri uzamsal blok bootstrap'iyle hesaplanır. Ardından tüm nüfuslu hücreler için $E[y^*|X]=X\beta$ tahmin edilir. Dışlama kısıtı log nüfustur (test *maruziyeti*). **Hayal kırıklığı testi** ise testli hücrelerde cihaz başına test sayısını, beklenenden sapan hız artığına regrese eder; negatif katsayı "yavaş olan daha çok test eder" anlamına gelir. Yöntemlerin doğruluğu, gerçeği bilinen sentetik bir dünyada sınanmıştır ($\rho=-0{,}6$). Orada Heckman gerçek oranı (0,375) 0,373 olarak bulur; naif tahmin ise uçurumu 7 puan abartır.

### 4.6 Makine öğrenmesi ve derin öğrenme

- **PySpark MLlib:** H3-res7 log hızı GBTRegressor ve RandomForestRegressor ile tahmin edilir. Öznitelikler nüfus yoğunluğu, ışık/yapılaşma, yol yoğunluğu, kent sınıfı, yükseklik ve eğimdir; her biri için SLX mekânsal gecikmesi ve yalnızca eğitim hücrelerinden hesaplanan hedef gecikmesi eklenir. %20 uzamsal blok test kümesi ayrılır ve CrossValidator blok tabanlı `foldCol` ile çalışır.
- **PyTorch CNN:** 5 kanallı 9×9 yamalar (~9 km pencere) kullanılır: nüfus, ışık, yol, yükseklik, eğim. Doğrulama, GroupKFold ile H3-res4 bloklarında **Spatial Block CV**'dir; sızıntıyı göstermek için rastgele CV ile karşılaştırılır. Model, hiç testi olmayan nüfuslu hücrelerde sabit hız tahmin eder.

### 4.7 Türkiye köprüsü

Ookla Türkiye karoları, BTK İl Bazında Yıllık İstatistik Bülteni (2024; sabit, fiber, xDSL ve mobil genişbant abone sayıları, fiber km) ve kırsal nüfus payıyla birleştirilir. TÜİK ADNKS kır/kent CSV'si bulunmadığından kırsal pay WorldPop + DEGURBA ile tahmin edilmiştir. **TR-DDI** beş ölçülen göstergeden oluşur: sabit ve mobil kır-kent açığı, hız açığı, kör nokta nüfus payı ve 25 Mbps altı nüfus payı. Göstergeler min-max ile normalize edilir, PCA ağırlıklarıyla 0–100 aralığına ölçeklenir ve eşit ağırlıkla duyarlılık analizi yapılır. BTK göstergeleri, tutarlılık testinin döngüsel olmaması için endekse **dahil edilmemiştir**. Mekânsal otokorelasyon kraliçe komşuluğuyla Global ve Local Moran's I (9 999 permütasyon) üzerinden incelenir.

## 5. Bulgular

### 5.1 AS-1: Ülkelere göre kırsal-kentsel uçurum

Sabit genişbantta nüfus ağırlıklı kırsal/kentsel hız oranları (2026Q3, %95 uzamsal bootstrap GA):

| Ülke | Kırsal Mbps | Kentsel Mbps | Oran | %95 GA | Naif (test ağırlıklı) oran |
|---|---|---|---|---|---|
| Türkiye | 61,5 | 198,8 | 0,31 | 0,28–0,36 | 0,41 |
| Ermenistan | 62,1 | 152,7 | 0,41 | 0,38–0,47 | 0,53 |
| Yunanistan* | 65,8 | 130,1 | 0,51 | 0,39–0,69 | 0,58 |
| Gürcistan | 37,2 | 51,5 | 0,72 | 0,68–0,77 | 0,88 |
| Irak* | 35,0 | 44,2 | 0,79 | 0,65–1,00 | 0,82 |

<sub>* Yalnızca kutu içindeki bölge (Yunanistan: Doğu Ege/Trakya; Irak: kuzey).</sub>

![Ülkelere göre kırsal-kentsel uçurum (sabit, 2026Q3)](canva_assets/03_ulke_kir_kent_ucurumu_fixed.png)

Türkiye'de uçurum 2024Q1'de 0,36 (GA 0,31–0,44) iken 2026Q3'te 0,31'e inmiştir: kentsel hız 73'ten 199 Mbps'e çıkarken kırsal hız 26'dan 61 Mbps'e çıkmıştır. Mutlak hızlar artarken oran açılmaktadır. Mobilde de aynı eğilim görülür (0,92 → 0,40). Naif test ağırlıklı oranlar her ülkede nüfus ağırlıklı orandan yüksektir; manşet ortalamalar uçurumu *küçük* gösterir. Bunun nedeni, kırsalda test yapanların daha iyi bağlantılı yerlerde yoğunlaşmasıdır.

Eşitsizlik metrikleri (Türkiye, sabit, 2026Q3) Gini 0,28 ve Theil 0,127'dir. Theil'in yalnızca **%6'sı** kır-kent *arası* farktan gelir; eşitsizliğin büyük kısmı kentlerin ve köylerin kendi içindedir. Kır-kent ikiliği önemli bir eksen olsa da hız eşitsizliğinin tamamını açıklamaz.

![Belirsizlik haritası: az testli hücrelerde %95 aralığın göreli genişliği](canva_assets/02_belirsizlik_haritasi.png)

### 5.2 AS-2: Ookla ve M-Lab NDT aynı sonucu veriyor mu?

**Hayır.** 73 ilin tamamında (≥30 test/yöntem) Ookla medyanı NDT'den yüksektir. Bland-Altman ortalama oranı **×3,28** (%95 GA ×3,08–×3,49), uyum sınırları **×1,94 – ×5,55**'tir. Orantısal yanlılık yoktur (p = 0,997); fark hız düzeyinden bağımsız ve çarpımsaldır. Dağılımlar her ilde farklıdır (73/73 ilde KS p < 0,001). Türkiye havuzunda KS D = 0,46 ve Wasserstein-1 = 0,59 onluktur; yani tipik bir test yaklaşık 3,9 kat farklı hız aralığına düşer. Sabit+mobil birleşik duyarlılık analizi sonucu değiştirmez (×3,19).

![Bland-Altman: 73 il](canva_assets/06_bland_altman_iller.png)

Yöntem farkı ülkeden ülkeye büyük değişkenlik gösterir: Yunanistan ×1,17, Bulgaristan ×1,60, Gürcistan ×1,46; buna karşılık Türkiye ×4,18, Irak ×7,9, Ermenistan ×6,3. Uluslararası transit kapasitesi sınırlı ülkelerde tek bağlantılı NDT çok daha düşük ölçer; bu, iki yöntemin aynı olguyu (erişim hattı vs uçtan uca yol) ölçmediğini gösterir.

Kritik nokta şudur: **yöntem, uçurumun kendisini de değiştirir.** İl düzeyi ekolojik regresyonla kır/kent oranı Ookla'da **0,36** (GA 0,21–0,60), NDT'de **0,79**'dur (GA 0,49–1,35; 1'i kapsar). NDT'ye göre kırsal-kentsel fark istatistiksel olarak ayırt edilemez. Yakın sunucuya çoklu bağlantıyla ölçen Ookla, kentteki yüksek kapasiteli fiber hatların tavanını görür. NDT ise iki ortamda da benzer biçimde transit darboğazına takılır.

![Hız dağılımları: Ookla vs M-Lab NDT](canva_assets/07_ookla_ndt_dagilim.png)

### 5.3 Çürütme: "Kırsalda internet yavaş" seçim yanlılığına dayanıklı mı?

Testli hücre payı kırsalda **%9,7**, kentte **%80,3**'tür. Eğilim skoru modeli bunu güçlü biçimde öngörür (AUC 0,89). Kırsal internetle ilgili her yargı, nüfusun gözlenmeyen %90'ına yapılan bir genellemedir.

| Tahmin (Türkiye, sabit, 2026Q3) | Kırsal Mbps | Kentsel Mbps | Oran | %95 GA | Uçurum |
|---|---|---|---|---|---|
| Naif (test ağırlıklı) | 43,6 | 174,9 | 0,25 | 0,21–0,31 | %75 |
| Nüfus ağırlıklı | 29,9 | 139,6 | 0,21 | 0,18–0,27 | %79 |
| IPW | 26,2 | 121,0 | 0,22 | 0,18–0,26 | %78 |
| Heckman | 23,8 | 94,2 | 0,25 | 0,20–0,32 | %75 |

<sub>Hücre düzeyi geometrik ortalamalardır; 5.1'deki karo düzeyi aritmetik ortalamalarla aynı ölçekte değildir.</sub>

![Naif ve yanlılıktan arındırılmış tahminler](canva_assets/08_secim_yanliligi_duzeltme.png)

- **2026Q3:** Heckman λ katsayısı anlamsızdır (ρ = 0,03; bootstrap p = 0,53). Düzeltilmiş oran naif tahminle aynıdır (0,25). Gözlenmeyen değişkenlere göre seçim saptanmamıştır.
- **2024Q1:** Anlamlı pozitif seçim vardır (ρ = 0,12; p = 0,014). Testli hücreler, benzer gözlenebilir özelliklerdeki testsiz hücrelerden daha hızlıdır. Düzeltme sonrası uçurum %71'den %66'ya iner; naif uçurumun yaklaşık %7'si seçimden kaynaklanır.
- **Bölge (9 ülke, 2026Q3):** ρ = 0,10 (p = 0,094); düzeltme uçurumu 72'den 73 puana taşır, yani değişiklik ihmal edilebilir düzeydedir.
- **Hayal kırıklığı testi:** Beklenenden *hızlı* hücreler cihaz başına daha çok test üretir (β = +0,07; p < 10⁻⁴⁰). "Yavaş bağlantısı olan daha çok test eder" mekanizması desteklenmez. Hızlı bağlantıya sahip ve teknolojiye ilgili kullanıcılar daha çok test eder; bu da test ağırlıklı ortalamaları yukarı çeker.

**Değerlendirme.** "Kırsalda internet yavaş" yargısı Ookla verisinde seçim düzeltmesinden sonra da geçerlidir; büyük, istatistiksel olarak sağlam bir uçurum vardır. Ancak tek bir sayı olarak sunulduğunda güvenilir değildir: (a) ağırlıklandırma oranı 0,21 ile 0,25 arasında oynatır; (b) seçim bazı çeyreklerde anlamlıdır; (c) kırsal nüfusun %90'ı gözlenmez; (d) yöntem değiştiğinde (NDT) uçurum istatistiksel olarak kaybolabilir. Hipotezin güçlü biçimi, yani "kırsal uçurum yalnızca seçim yanlılığından ibarettir", **çürütülmüştür**. Naif biçimi, yani "test ortalamaları kırsal uçurumu doğru gösterir", de çürütülmüştür.

### 5.4 Kör noktalar: ML ve CNN

| Model (uzamsal ayrık test) | R² (log) | RMSE (log) | MAE (Mbps) |
|---|---|---|---|
| Ortalama (taban çizgisi) | −0,01 | 1,14 | 51,9 |
| MLlib GBTRegressor (H3-r7) | 0,09 | 1,09 | 48,7 |
| MLlib RandomForest (H3-r7) | 0,16 | 1,04 | 47,2 |
| CNN, uzamsal blok CV (H3-r8) | 0,27 | 1,07 | 64,8 |
| CNN, rastgele CV (sızıntılı) | 0,31 | 1,04 | 62,1 |

MLlib'de en önemli öznitelik, eğitim hücrelerinden hesaplanan komşu hız gecikmesidir (0,46); onu nüfus yoğunluğu (0,16) izler. Açık kovaryatların hücre düzeyindeki hızı açıklama gücü sınırlıdır; operatör, teknoloji ve abonelik paketi gibi belirleyiciler açık veride yoktur. Rastgele CV, CNN başarımını uzamsal bloklara göre 0,04 R² puanı abartır.

Türkiye'de **25,1 milyon kişi (%30,6)** son çeyrekte hiç sabit test olmayan H3-r8 hücrelerinde yaşar. CNN bu hücreler için medyan sabit hızı kırsalda **25 Mbps**, kentte **64 Mbps** olarak tahmin eder; gözlenen hücrelerin medyanı 46 Mbps'tir. Kör noktalar en yoğun biçimde Güneydoğu Anadolu kırsalında, Karadeniz kıyısındaki dağınık yerleşimlerde ve Ege'nin kırsal kesiminde toplanır.

![Kör noktalar: ölçülen ve CNN tahmini](canva_assets/16_kor_nokta_cnn.png)

### 5.5 Türkiye köprüsü: TR-DDI ve BTK tutarlılığı

TR-DDI'ye göre en derin uçurum Mardin (100), Ağrı (90), Kars (89), Zonguldak (84), Ardahan (83) ve Sinop'tadır (82). En düşük değerler İstanbul (0), Ankara (12) ve İzmir'dedir (15). PCA ilk bileşeni varyansın %44'ünü açıklar. PCA ve eşit ağırlıklı endekslerin sıra korelasyonu 0,98'dir; bir göstergenin çıkarılması durumunda bile 0,81'in altına düşmez.

![TR-DDI haritası](canva_assets/12_tr_ddi_haritasi.png)

**BTK tutarlılığı.** TR-DDI, resmî altyapı göstergeleriyle beklenen yönde ilişkilidir:

| BTK göstergesi | Spearman ρ | p |
|---|---|---|
| Fiber abone / 100 kişi | −0,45 | <0,001 |
| xDSL payı | +0,43 | <0,001 |
| Fiber km / 100 km² | −0,35 | 0,001 |
| Sabit genişbant / 100 kişi | −0,33 | 0,002 |
| Fiber payı | −0,32 | 0,004 |
| Fiber km / 10 bin kişi | +0,15 | 0,170 |

Bakır (xDSL) payı yüksek iller uçurumu derin illerdir. Kişi başına fiber kilometresi ise uçurumla ilişkili değildir: seyrek nüfuslu doğu illerinde kilometre yüksektir, ama bu ağ hanelere ulaşmamaktadır. Son-kilometre darboğazının açık işareti budur.

**Mekânsal yapı.** TR-DDI için Global Moran's I = 0,14 (z = 2,14; p = 0,034), yani zayıf ama anlamlı bir kümelenme vardır. LISA, Kars ve Iğdır'ı **Yüksek–Yüksek** (kuzeydoğu uçurum kümesi), İstanbul, Kocaeli, Yalova ve Kahramanmaraş'ı **Düşük–Düşük** küme olarak işaretler.

**Son-kilometre darboğazı adayları.** BTK altyapı endeksi üst üçte birlikte olduğu hâlde ölçülen uçurumu da yüksek olan veya regresyon artığı z > 1 olan iller şunlardır: **Kars, Ardahan, Tunceli, Bayburt, Artvin, Çanakkale, Erzincan, Niğde, Yozgat, Kırıkkale.** Bu illerde resmî abone ve fiber göstergeleri ortalamanın üzerindedir; ölçülen kırsal hızlar ve test kapsaması ise düşüktür. Altyapı il merkezine kadar gelmiş, köylere ulaşmamış görünmektedir.

![TR-DDI ve BTK altyapı endeksi](canva_assets/14_tr_ddi_btk_altyapi.png)

## 6. Tartışma: SKA 9.c, SKA 10.2 ve etik

**SKA 9.c.** Türkiye'de kentsel hız iki yılda neredeyse üç katına çıkarken kırsal/kentsel oran 0,36'dan 0,31'e düşmüştür. Fiber yatırımı mutlak erişimi iyileştirmekte, göreli uçurumu ise açmaktadır. Politika hedefi ortalama hız değil, **kırsal nüfus ağırlıklı hız** ve **kör nokta nüfus payı** olmalıdır.

**SKA 10.2.** Kırsal nüfusun %90'ının hiç ölçülmemesi başlı başına bir dışlanma göstergesidir: ölçülmeyen ihtiyaç planlamaya da girmez. Önerilen göstergeler (TR-DDI, kör nokta payı, son-km bayrağı) evrensel hizmet fonu önceliklendirmesinde kullanılabilir.

**Etik.** Veriler toplulaştırılmıştır (karo, H3 ve il düzeyi); kişisel veri içermez. Az testli karolar, büzülme ve güven aralıklarıyla birlikte sunulur; tek testli bir karo "yavaş köy" olarak damgalanmaz. Haritalar *ölçülen* ve *tahmin edilen* değerleri ayrı katmanlarda gösterir. Ookla lisansı gereği bütün türetilmiş ürünler ticari olmayan ve aynı lisanslıdır; `license_guard` modülü her çıktıya lisans damgası basar; son denetimde damgasız dosya kalmamıştır.

## 7. Sınırlılıklar

1. Sample modu Türkiye ve 8 komşu ülkenin kutu içindeki bölümünü kapsar; "dünya" karşılaştırması için tam mod (Spark + BigQuery) gerekir.
2. M-Lab'ın anahtarsız istatistikleri test konumu vermez; birleşim il düzeyindedir ve NDT kır/kent oranı ekolojik çıkarımdır (ekolojik yanılgı riski taşır). NDT kapsamı 2024Q1'de bittiğinden AS-2 bu çeyreğe dayanır.
3. Ookla karo ortalamaları tekil test değildir. Ayrıca açık verideki hız, abonelik paketini değil ölçülen performansı yansıtır.
4. VIIRS yerine GHSL yapılaşma yüzeyi kullanılmıştır (EOG oturum açma gerektirir). Yollar Natural Earth ana ağıdır. Kırsal pay TÜİK idari tanımı yerine DEGURBA'dır.
5. Heckman tanımlaması dışlama kısıtına (log nüfus) dayanır; bu kısıt ihlal edilirse ρ tahmini yanlı olur.
6. MLlib ve CNN açıklama gücü mütevazıdır; kör nokta tahminleri belirsizlik aralıklarıyla okunmalıdır.

## 8. Sonuç ve politika önerileri

1. Kırsal-kentsel uçurum gerçektir ve Türkiye'de bölgenin en derin uçurumudur. Seçim yanlılığı düzeltmeleri onu ortadan kaldırmaz.
2. Uçurumun büyüklüğü ölçüm yöntemine bağlıdır. Resmî izleme Ookla ile NDT'yi (veya BTK'nın kendi ölçümünü) birlikte raporlamalıdır.
3. Tek başına ortalama hız yanıltıcıdır. Nüfus ağırlıklı kırsal hız, kör nokta nüfus payı ve belirsizlik aralıkları birlikte verilmelidir.
4. Kars, Ardahan, Tunceli, Bayburt ve diğer son-km adaylarında yatırım il merkezinden köy erişim ağına kaydırılmalıdır; bakırdan fibere geçiş (xDSL payı) en güçlü kaldıraçtır.
5. Kırsal ölçüm kapsamı (%9,7) artırılmadan kırsal internet hakkında kesin yargı verilmemelidir; sabit noktalı panel ölçümleri önerilir.

## Kaynakça

- Anselin, L. (1995). Local indicators of spatial association—LISA. *Geographical Analysis*, 27(2), 93–115.
- Bauer, S., Clark, D., & Lehr, W. (2010). Understanding broadband speed measurements. *TPRC 2010*.
- Bland, J. M., & Altman, D. G. (1986). Statistical methods for assessing agreement between two methods of clinical measurement. *The Lancet*, 327(8476), 307–310.
- BTK (2026). *Elektronik Haberleşme Sektörüne İlişkin İl Bazında Yıllık İstatistik Bülteni*. Bilgi Teknolojileri ve İletişim Kurumu.
- Eurostat (2021). *Applying the Degree of Urbanisation: A methodological manual*. Publications Office of the EU.
- Feamster, N., & Livingood, J. (2020). Measuring internet speed: current challenges and future recommendations. *Communications of the ACM*, 63(12), 72–80.
- Heckman, J. J. (1979). Sample selection bias as a specification error. *Econometrica*, 47(1), 153–161.
- Measurement Lab. *NDT (Network Diagnostic Tool) data*. https://www.measurementlab.net
- Moran, P. A. P. (1950). Notes on continuous stochastic phenomena. *Biometrika*, 37(1/2), 17–23.
- Morris, C. N. (1983). Parametric empirical Bayes inference: theory and applications. *JASA*, 78(381), 47–55.
- Ookla (2026). *Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps*. https://github.com/teamookla/ookla-open-data
- Roberts, D. R. et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*, 40(8), 913–929.
- Rosenbaum, P. R., & Rubin, D. B. (1983). The central role of the propensity score in observational studies for causal effects. *Biometrika*, 70(1), 41–55.
- Tatem, A. J. (2017). WorldPop, open data for spatial demography. *Scientific Data*, 4, 170004.
- Theil, H. (1967). *Economics and Information Theory*. North-Holland.

## Ek: Tekrar üretilebilirlik

```
python -m src.pipeline --mode sample          # ~80 dk, 16 çekirdek / 32 GB
python -m pytest -q                           # 70 test
python scripts/build_notebooks.py --execute
python scripts/build_deliverables.py
```

Tüm sayılar `outputs/metrics_sample.json` ve `outputs/tables/*.csv` dosyalarından alınmıştır.

<!-- grudd_license: CC BY-NC-SA 4.0 -->
---
*Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: CC BY-NC-SA 4.0 - ticari olmayan, aynı lisansla paylaşım*
