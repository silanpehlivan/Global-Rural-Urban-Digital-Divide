# İnternet Hızında Kırsal-Kentsel Uçurum (Dünya & Türkiye)

**Büyük Veri ve Açık Veri Analitiği — Proje Raporu**
Şilan Pehlivan · Aralık 2026 · Depo: `Global-Rural-Urban-Digital-Divide` (commit `7c4b4df`) · Lisans: CC BY-NC-SA 4.0

> Bu rapordaki **tüm sayılar ve tablolar** `results/metrics_summary.json` ile `outputs/tables/` dosyalarından otomatik doldurulmuştur (`scripts/build_deliverables.py`); elle yazılmış hiçbir metrik yoktur. Verinin canlı çekildiği `results/data_manifest.json` ile doğrulanabilir.

## Özet

Kırsal alanlarda internetin "yavaş" olduğu sıkça söylenir; ancak bu yargının dayandığı veriler çoğunlukla kullanıcıların kendi başlattığı hız testleridir ve **kimin test yaptığı** rastgele değildir. Bu çalışma, `s3://ookla-open-data` kovasından kimlik bilgisi olmadan canlı çekilen Ookla karolarını (2024Q1, 2026Q3 kesitleri ve 2019Q1–2026Q3 arası 31 çeyreklik panel) M-Lab NDT ölçümleri, WorldPop nüfusu ve DEGURBA kır-kent sınıflamasıyla Uber H3 ızgarasında birleştirir. Türkiye ve komşu ülkelerde nüfus ağırlıklı kırsal/kentsel hız oranı, az testli karoların belirsizliği, iki ölçüm yönteminin uyumu, seçim yanlılığına karşı IPW, çift sağlam AIPW ve Heckman düzeltmeleri, gözlenmeyen karıştırıcılara karşı duyarlılık analizi, açıklanabilir kör nokta modelleri (SHAP, Grad-CAM) ve Türkiye'nin 81 ili için BTK resmî verileriyle sınanan bir dijital uçurum endeksi hesaplanmıştır.

Türkiye sabit genişbantta kırsal/kentsel hız oranı **0,31** olarak ölçülmüştür (%95 GA 0,28–0,36); 2019'dan bu yana oranın eğilimi yılda -8,2 %'dir (p < 0,001). Ookla il medyanları M-Lab NDT'nin ×3,28 katıdır ve kır/kent oranı yönteme göre 0,36 (Ookla) ile 0,79 (NDT) arasında değişir. Nüfuslu kırsal hücrelerin yalnızca %9,7 kadarında test vardır; buna karşın naif (0,25), IPW (0,22), AIPW (0,20) ve Heckman (0,25) tahminleri uçurumun sürdüğünü gösterir; uçurumun kapanması için testsiz kırsal hücrelerin benzer testli hücrelerden ×11,1 daha hızlı olması gerekirdi. 25,1 milyon kişi hiç ölçülmeyen hücrelerde yaşamaktadır.

## 1. Giriş ve SKA bağlamı

Genişbant erişimi eğitim, sağlık ve istihdama katılımın ön koşuludur. BM Sürdürülebilir Kalkınma Amaçları'ndan **9.c** BİT'e evrensel ve uygun fiyatlı erişimi, **10.2** herkesin sosyal ve ekonomik kapsanmasını hedefler. Politika tartışmalarındaki hız verileri ise çoğunlukla Ookla gibi *kullanıcı başlatımlı* testlerden gelir; bu örneklem kimin akıllı telefonu ve merakı olduğuna, kimin bağlantısının sorun çıkardığına bağlıdır. Feamster ve Livingood (2020) ile Bauer ve ark. (2010) hız ölçümünün yöntem, sunucu yakınlığı ve kullanıcı seçimine duyarlılığını göstermiştir. Bu proje iki kaygıyı — **yöntem farkı** ve **seçim yanlılığı** — canlı açık veri üzerinde, denetlenebilir bir büyük veri hattında nicel olarak sınar.

## 2. Araştırma soruları ve hipotezler

- **AS-1:** Kırsal ve kentsel bölgeler arasındaki internet hız uçurumu ülkelere göre nasıl değişiyor? Zaman içinde daralıyor mu?
- **AS-2:** Kullanıcının başlattığı testler (Ookla) ile farklı yöntemli M-Lab NDT aynı sonucu veriyor mu?
- **H-çürütme:** "Kırsalda internet yavaş" sonucu test davranışındaki seçim yanlılığı kontrol edildiğinde değişir mi? Bağlantısı yavaş olanlar daha çok mu test ediyor?

## 3. Veri, canlı erişim ve soyağacı

Ookla nesneleri her çalıştırmada kovadan anonim listelenir; `config` içindeki `"latest"` en güncel çeyreğe (**2026Q3**) canlı çözülür ve 380 MB'lık dosyaların yalnızca sınır kutusundaki satırları predicate push-down ile okunur. M-Lab için BigQuery yolu dry-run maliyet denetimiyle hazırdır; bu çalıştırmada erişim modu **statistics_api_fallback** (no GCP credentials: DefaultCredentialsError) olduğundan anahtarsız Statistics API'ye şeffaf biçimde düşülmüştür. Her veri seti `results/data_manifest.json`'da URI, UTC çekim zamanı, S3 ETag/SHA-256, ham ve temiz satır sayısı, temizlenen pay ve lisansla kayıtlıdır (78 veri seti, 36 canlı çekim). Seçili kayıtlar:

| Veri seti | Çekim (UTC) | ETag / SHA-256 | Ham satır | Temiz satır | Temizlenen pay |
|---|---|---|---|---|---|
| mlab/ndt/statistics_api | 2026-12-07T01:44:57Z | 5e0fe991996867bb2e8d4a56c2d4c4f1ab220de70465a49d68e89d7aba1b379c | 522.810 | 522.810 | 0,0000 |
| ookla/fixed/2019Q1 | 2026-12-07T02:23:23Z | 921e7e414a81f5eb426810e73a3ee108-28 | 55.195 | 55.195 | 0,0000 |
| ookla/fixed/2024Q1 | 2026-12-07T01:35:44Z | e2e4bf7d1d3465e7b0270f7bea0e6f1d-44 | 78.579 | 78.579 | 0,0000 |
| ookla/fixed/2026Q3 | 2026-12-07T01:39:18Z | d08934cf5b828ef6ee0b8da6089b53c9 | 88.679 | 88.679 | 0,0000 |
| ookla/mobile/2026Q3 | 2026-12-07T01:40:26Z | f22f98824d61cd039c2cd57d3dea69b8 | 70.587 | 70.587 | 0,0000 |
| turkey/btk_il_bulteni | 2026-11-30T16:49:56Z | 34b57a9c42845294261f88f796cfb6550bebb750980a2233fb7ddde81c0ff8af | 81,0000 | 81,0000 | 0,0000 |
| worldpop/TUR | 2026-11-30T16:37:43Z | 42c759fc3b19cc1dfbcec774adeb45d2fc382a37efcafd07e9c93d626cbfbfae | – | – | – |

| Kaynak | Kullanım | Lisans |
|---|---|---|
| Ookla Open Data | Sabit + mobil karolar, kesit ve 2019–bugün panel | CC BY-NC-SA 4.0 |
| M-Lab NDT | Ülke + 81 il histogramları (2024Q1) | Açık veri (atıf) |
| WorldPop 2020, GHSL 2020, Natural Earth, AWS DEM | Nüfus, DEGURBA, kovaryatlar | CC BY 4.0 / kamu malı |
| BTK il bülteni | Sabit/fiber/xDSL abone, fiber km | Resmî kamu verisi |
| GADM 4.1 | 81 il sınırı | Akademik / ticari olmayan |

## 4. Yöntem

### 4.1 Büyük veri mimarisi

Quadkey'ler vektörel olarak karo merkezine çözülür (Ookla `tile_x/tile_y` ile 10⁻³ derece içinde örtüşür), H3 çözünürlük 7 ve 8'e ve poligon içinde nokta eşlemesiyle ülke/ile atanır. Katmanlar `year_quarter × country_code` Hive düzeninde zstd Parquet olarak bölümlenir. H3 toplulaştırması PySpark'ta yapılır ve pandas motoruyla çapraz doğrulanır (en büyük göreli fark 2.7565328177356214e-15). 2019–2022 dosyaları tek row-group içerdiğinden push-down bayt atlayamaz; bu çeyrekler paralel akışlarla çekilir.

### 4.2 Nüfus ağırlıklandırma ve kır/kent sınıfı

Her karoya WorldPop yoğunluğu × karo alanı olarak $P_i$ atanır; bölgesel hız nüfus ağırlıklı ortalamadır:

$$\bar{V}^{pop}_{r,t} = \frac{\sum_{i \in r} P_i \, \tilde{v}_{i,t}}{\sum_{i \in r} P_i}$$

$\tilde{v}_{i,t}$ Empirical Bayes ile stabilize edilmiş karo hızıdır. Kır/kent sınıfı Eurostat DEGURBA birinci aşamasıdır (kent merkezi ≥1 500 kişi/km² ve ≥50 000 nüfus; kentsel küme ≥300 kişi/km² ve ≥5 000 nüfus; diğerleri kırsal).

### 4.3 Az testli karolarda belirsizlik

Karoların %75,1 kadarında (kırsalda %89,3) 10'dan az test vardır. Log hız için $y_i | \theta_i \sim N(\theta_i, \sigma^2/n_i)$, $\theta_i \sim N(\mu_s, \tau^2_s)$ hiyerarşik modeli moment yöntemiyle kestirilir; büzülme:

$$B_i = \frac{\sigma^2 / n_i}{\sigma^2 / n_i + \tau^2}, \qquad \hat{\theta}_i = (1-B_i)\, y_i + B_i \, \mu_s$$

Bölgesel oranların güven aralıkları H3-res4 blokları üzerinde uzamsal küme bootstrap'iyle hesaplanır.

### 4.4 Yöntem farkı (AS-2)

Ookla çoklu TCP bağlantısıyla yakındaki sunucuyu, NDT tek bağlantıyla çoğunlukla transit yol üzerindeki M-Lab sunucusunu ölçer. Kaynaklar `(il, çeyrek)` ve `(ülke, çeyrek)` anahtarlarıyla birleştirilir (BigQuery yolunda `(h3, çeyrek)`). Log ölçekte Bland-Altman, M-Lab'ın 8 yarım-onluk dilimi üzerinde KS, log10 Mbps üzerinde Wasserstein-1 ve her yöntem için kır/kent oranı (Goodman ekolojik regresyonu) hesaplanır.

### 4.5 Seçim yanlılığı: çürütme motoru

Birim her nüfuslu H3 hücresidir; hücrede test varsa $S_i = 1$ ve hız yalnızca o zaman gözlenir. Beş tahmin karşılaştırılır: (1) naif test ağırlıklı, (2) nüfus ağırlıklı, (3) **IPW** — $w_i = P_i / \hat{e}(X_i)$, (4) **AIPW** — çift sağlam, uzamsal çapraz uydurmalı:

$$\psi_i = \hat{m}(X_i) + \frac{S_i}{\hat{e}(X_i)} \left( y_i - \hat{m}(X_i) \right)$$

(çıktı modeli ya da eğilim modelinden biri doğruysa tutarlıdır; Robins ve ark. 1994, Chernozhukov ve ark. 2018) ve (5) **Heckman** iki aşamalı model:

$$\lambda_i = \frac{\phi(Z_i \gamma)}{\Phi(Z_i \gamma)}, \qquad y_i = X_i \beta + \rho \sigma_\epsilon \lambda_i + u_i$$

IPW ve AIPW yalnızca **gözlenen** değişkenlere göre seçimi düzeltir; Heckman **gözlenmeyen** seçimi bir dışlama kısıtıyla (log nüfus = test maruziyeti) modeller. Bu varsayıma bağımlılığı ölçmek için iki **duyarlılık analizi** yapılır: (a) δ-ayarı (örüntü karışımı, MNAR devrilme noktası) — testsiz hücrelerin log hızı $\hat{m}(X) + \delta$ varsayılır ve uçurumu kapatan δ aranır; (b) Heckman ρ ızgarası. Hayal kırıklığı testi cihaz başına test sayısını beklenenden sapan hıza regrese eder. Yöntemler gerçeği bilinen sentetik dünyalarda sınanmıştır: seçim yalnızca gözlenenlere bağlıyken AIPW, gözlenmeyenlere bağlıyken Heckman gerçek oranı geri kazanır (`tests/test_academic_layers.py`).

### 4.6 Makine öğrenmesi, derin öğrenme ve açıklanabilirlik

- **PySpark MLlib:** H3-res7 log hızı için `GBTRegressor` ve `RandomForestRegressor`; öznitelikler nüfus yoğunluğu, ışık/yapılaşma (GHSL built-up surface 2020 (VIIRS substitute)), yol yoğunluğu, kır/kent, yükseklik, eğim, SLX gecikmeleri ve **blok-tutarlı** hedef gecikmesi (yalnızca hücrenin kendi CV bloğu dışındaki eğitim komşuları; böylece eğitim ve test aynı dağılımı görür). Doğrulama %20 uzamsal blok ayrık test + blok `foldCol` CV.
- **PyTorch CNN:** 5 kanallı 9×9 yamalar; Spatial Block CV (GroupKFold, H3-res4) ve sızıntıyı göstermek için rastgele CV.
- **XAI:** MLlib modeline tam **TreeSHAP** (toplanabilirlik hatası 2.6645352591003757e-15), CNN'e **Saliency** (|gradyan × girdi|) ve **Grad-CAM**; model kartı için kır/kent ve test sayısı hata dilimleri.

### 4.7 Boylamsal katman: yakınsama

Her çeyrek için nüfus ağırlıklı kır/kent oranı, Gini ve Theil hesaplanır. log(oran) zamana HAC (Newey-West) hatalarla regrese edilir (pozitif eğim = uçurum daralıyor); 81 il için σ-yakınsama (iller arası SS(log hız)) ve β-yakınsama (Barro ve Sala-i-Martin 1992: $g_i = a + b \ln v_{i,0}$, $b<0$ geride kalanlar hızlı büyüyor) test edilir.

### 4.8 Türkiye köprüsü

Ookla Türkiye karoları BTK İl Bazında Yıllık İstatistik Bülteni ve kırsal nüfus payıyla birleştirilir. **TR-DDI** yalnızca ölçülen performans göstergelerinden oluşur (sabit ve mobil kır-kent açığı, hız açığı, kör nokta nüfus payı, 25 Mbps altı nüfus payı; PCA ağırlıklı, 0–100); BTK göstergeleri tutarlılık testinin döngüsel olmaması için endekse dahil edilmez. Mekânsal otokorelasyon kraliçe komşuluğuyla Global ve Local Moran's I (9 999 permütasyon) ile incelenir.

## 5. Bulgular

### 5.1 AS-1: Ülkelere göre kırsal-kentsel uçurum

Sabit genişbant, 2026Q3 (nüfus ağırlıklı, EB; %95 uzamsal bootstrap GA):

| Ülke | Kırsal Mbps | Kentsel Mbps | Oran | GA alt | GA üst | Naif oran |
|---|---|---|---|---|---|---|
| Türkiye | 61,47 | 198,83 | 0,31 | 0,28 | 0,36 | 0,41 |
| Ermenistan | 62,09 | 152,67 | 0,41 | 0,38 | 0,47 | 0,53 |
| Yunanistan | 65,80 | 130,11 | 0,51 | 0,39 | 0,69 | 0,58 |
| Gürcistan | 37,23 | 51,48 | 0,72 | 0,68 | 0,77 | 0,88 |
| Irak | 34,98 | 44,18 | 0,79 | 0,65 | 1,00 | 0,82 |

![Ülkelere göre kırsal-kentsel uçurum](canva_assets/03_ulke_kir_kent_ucurumu_fixed.png)

Eşitsizlik (sabit, 2026Q3): Theil'in kır-kent **arası** payı her ülkede küçüktür; eşitsizliğin büyük kısmı sınıfların kendi içindedir.

| Ülke | Karo | Gini | Theil | Kır-kent arası pay |
|---|---|---|---|---|
| AM | 3.314 | 0,153 | 0,041 | 0,271 |
| GE | 3.805 | 0,070 | 0,012 | 0,174 |
| GR | 2.365 | 0,320 | 0,163 | 0,238 |
| IQ | 5.392 | 0,276 | 0,128 | 0,014 |
| TR | 67.288 | 0,281 | 0,127 | 0,061 |

### 5.2 Boylamsal: uçurum daralıyor mu?

| Ülke | Ağ | İlk oran | Son oran | Eğilim %/yıl | p | Kırsal büyüme %/yıl | Kentsel büyüme %/yıl | Karar |
|---|---|---|---|---|---|---|---|---|
| AM | fixed | 0,383 | 0,407 | -3,677 | 0,003 | 30,687 | 29,631 | Iraksama (uçurum açılıyor) |
| AM | mobile | 0,689 | 0,428 | 1,280 | 0,617 | 8,324 | 15,431 | Anlamlı eğilim yok |
| GE | fixed | 0,457 | 0,723 | 2,896 | 0,000 | 20,497 | 13,336 | Yakınsama (uçurum daralıyor) |
| GE | mobile | 0,894 | 0,578 | -0,216 | 0,895 | 24,604 | 32,068 | Anlamlı eğilim yok |
| GR | fixed | 0,654 | 0,506 | -3,166 | 0,000 | 25,565 | 29,945 | Iraksama (uçurum açılıyor) |
| GR | mobile | 1,124 | 0,898 | -3,930 | 0,057 | 17,463 | 21,030 | Anlamlı eğilim yok |
| IQ | fixed | 1,080 | 0,792 | -5,362 | 0,180 | 24,612 | 29,878 | Anlamlı eğilim yok |
| IQ | mobile | 0,937 | 1,148 | 7,449 | 0,045 | 30,755 | 27,262 | Yakınsama (uçurum daralıyor) |
| TR | fixed | 0,519 | 0,309 | -8,170 | 0,000 | 27,883 | 37,033 | Iraksama (uçurum açılıyor) |
| TR | mobile | 0,704 | 0,399 | -2,536 | 0,437 | 16,584 | 25,756 | Anlamlı eğilim yok |

![Kır-kent oranı 2019–bugün](canva_assets/20_panel_kir_kent_orani.png)

Türkiye'de sabit genişbant için karar: **Iraksama (uçurum açılıyor)** (eğilim -8,2 %/yıl, p < 0,001); mobil için Anlamlı eğilim yok (-2,5 %/yıl). Kırsal hız yıllık 27,9 %, kentsel hız 37,0 % büyümüştür. İller arası: σ-yakınsama kararı *sigma-ıraksama* (kırsal hız SS eğilimi 0,022/yıl, p < 0,001); β-yakınsama β = -0,049 (p = 0,035) — *beta-yakınsama (geride kalan iller daha hızlı büyüyor)*.

![σ ve β yakınsama](canva_assets/22_yakinsama_sigma_beta.png)

### 5.3 AS-2: Ookla ve M-Lab NDT

73 ilde Bland-Altman ortalama oranı **×3,28** (%95 GA ×3,08–×3,49), uyum sınırları ×1,94–×5,55; orantısal yanlılık p = 0,997. Türkiye havuzunda KS D = 0,46, Wasserstein-1 = 0,59 onluk. Ülke düzeyinde yöntem farkı:

| Ülke | Ookla medyan | NDT medyan | Ookla/NDT | KS D | W1 (log10) |
|---|---|---|---|---|---|
| GR | 50,13 | 42,95 | 1,17 | 0,15 | 0,17 |
| IR | 9,76 | 7,41 | 1,32 | 0,06 | 0,06 |
| GE | 29,44 | 20,15 | 1,46 | 0,32 | 0,28 |
| BG | 73,95 | 46,23 | 1,60 | 0,18 | 0,28 |
| TR | 64,98 | 15,55 | 4,18 | 0,47 | 0,60 |
| SY | 10,55 | 1,73 | 6,11 | 0,60 | 0,65 |
| AM | 95,10 | 15,14 | 6,28 | 0,66 | 0,72 |
| IQ | 44,95 | 5,66 | 7,94 | 0,64 | 0,82 |

![Bland-Altman](canva_assets/06_bland_altman_iller.png)

Yöntem uçurumu da değiştirir: ekolojik kır/kent oranı Ookla'da **0,36** (GA 0,21–0,60), NDT'de **0,79** (GA 0,49–1,35).

### 5.4 Çürütme: seçim yanlılığı

Testli hücre payı kırsalda **%9,7**, kentte **%80,2**. Türkiye, sabit, 2026Q3:

| Tahmin | Kırsal Mbps | Kentsel Mbps | Oran | GA alt | GA üst | Uçurum % |
|---|---|---|---|---|---|---|
| Naif (test ağırlıklı, testli hücreler) | 43,596 | 174,879 | 0,249 | 0,211 | 0,306 | 75,071 |
| Nüfus ağırlıklı (testli hücreler) | 29,841 | 139,745 | 0,214 | 0,176 | 0,274 | 78,646 |
| IPW (nüfus × 1/ê, gözlenenlere göre) | 26,185 | 121,161 | 0,216 | 0,177 | 0,262 | 78,388 |
| Heckman (tüm nüfuslu hücreler, E[y*|X]) | 23,754 | 94,259 | 0,252 | 0,195 | 0,315 | 74,799 |
| AIPW (çift sağlam, uzamsal çapraz uydurma) | 26,745 | 134,489 | 0,199 | 0,165 | 0,254 | 80,114 |

<sub>Hücre düzeyi geometrik ortalamalar; 5.1'deki karo düzeyi aritmetik ortalamalarla aynı ölçekte değildir.</sub>

![Naif ve yanlılıktan arındırılmış tahminler](canva_assets/08_secim_yanliligi_duzeltme.png)

Heckman: ρ = 0,029, λ bootstrap p = 0,520 (2024Q1 için ρ = 0,118, p = 0,014). AIPW çapraz-uydurma çıktı modeli R² = 0,251, kırpılan gözlem payı %32,9. Hayal kırıklığı testi β = 0,070: *Yavaşlığa bağlı aşırı test kanıtı yok*.

**Duyarlılık.** δ-analizinde uçurumun kapanması için testsiz kırsal hücrelerin, aynı özellikteki testli kırsal hücrelerden **×11,1** daha hızlı olması gerekir. Heckman ρ ızgarasında (−0,8…0,8) oran 0,07–0,48 aralığında kalır.

![Duyarlılık analizi](canva_assets/17_duyarlilik_analizi.png)

### 5.5 Kör noktalar, modeller ve açıklanabilirlik

| Model (uzamsal ayrık) | R² (log) | RMSE (log) | MAE (Mbps) |
|---|---|---|---|
| Ortalama (taban) | -0,010 | 1,145 | 51,9 |
| MLlib GBT | 0,239 | 0,994 | 43,5 |
| MLlib RandomForest | 0,244 | 0,991 | 43,4 |
| CNN, uzamsal blok CV | 0,268 | 1,071 | 64,8 |
| CNN, rastgele CV (sızıntılı) | 0,307 | 1,043 | 62,1 |

Türkiye'de **25,1 milyon kişi (%30,6)** hiç sabit test olmayan H3-res8 hücrelerinde yaşar; CNN bu hücrelerde medyan sabit hızı kırsalda 25,2, kentte 63,6 Mbps olarak tahmin eder.

**SHAP (GBT)** — en etkili öznitelikler ve kır/kent yönü:

| Öznitelik | Ort. mutlak SHAP | Kırsal (işaretli) | Kentsel (işaretli) |
|---|---|---|---|
| urban | 0,288 | -0,259 | 0,354 |
| lag_log_ntl | 0,087 | -0,024 | 0,046 |
| log_ntl | 0,081 | -0,062 | 0,046 |
| log_pop_density | 0,079 | -0,033 | 0,005 |
| lag_elev_km | 0,061 | 0,008 | 0,033 |
| lag_target | 0,052 | -0,014 | 0,028 |

**CNN Saliency** kanal payları (Grad-CAM merkez odağı kırsal %31,7, kentsel %18,5):

| Kanal | Kırsal | Kentsel |
|---|---|---|
| pop | 0,224 | 0,246 |
| ntl | 0,272 | 0,301 |
| road | 0,120 | 0,123 |
| elev | 0,153 | 0,146 |
| slope | 0,230 | 0,184 |

![Kör noktalar](canva_assets/16_kor_nokta_cnn.png)

![SHAP](canva_assets/18_shap_mllib.png)

### 5.6 Türkiye köprüsü: TR-DDI ve BTK tutarlılığı

| İl | TR-DDI | Sabit hız (Mbps) | Kır/kent oranı | Kör nokta payı | BTK sabit GB/100 | LISA |
|---|---|---|---|---|---|---|
| Mardin | 100 | 114,81 | 0,26 | 0,62 | 13,01 | Anlamsız |
| Ağrı | 90,02 | 131,29 | 0,29 | 0,61 | 6,95 | Anlamsız |
| Kars | 89,45 | 148,13 | 0,21 | 0,66 | 14,82 | HH |
| Zonguldak | 84,36 | 132,63 | 0,19 | 0,46 | 24,65 | Anlamsız |
| Ardahan | 82,87 | 154,84 | 0,33 | 0,73 | 17,44 | Anlamsız |
| Sinop | 81,84 | 120,13 | 0,28 | 0,62 | 19,35 | Anlamsız |
| Çanakkale | 77,06 | 139,77 | 0,24 | 0,54 | 26,89 | Anlamsız |
| Amasya | 76,43 | 134,85 | 0,21 | 0,47 | 21,14 | Anlamsız |
| Sakarya | 75,81 | 136,63 | 0,24 | 0,39 | 23,04 | Anlamsız |
| Yozgat | 75,73 | 143,85 | 0,23 | 0,50 | 18,43 | Anlamsız |

![TR-DDI haritası](canva_assets/12_tr_ddi_haritasi.png)

| BTK göstergesi | Spearman ρ | p | Pearson r | p |
|---|---|---|---|---|
| sabit_genisbant_100 | -0,335 | 0,002 | -0,388 | 0,000 |
| fiber_abone_100 | -0,448 | 0,000 | -0,577 | 0,000 |
| fiber_payi | -0,320 | 0,004 | -0,321 | 0,004 |
| xdsl_payi | 0,433 | 0,000 | 0,384 | 0,000 |
| fiber_km_10bin_kisi | 0,154 | 0,170 | 0,210 | 0,059 |
| fiber_km_100km2 | -0,353 | 0,001 | -0,446 | 0,000 |
| mobil_genisbant_100 | -0,169 | 0,132 | -0,295 | 0,008 |

Global Moran's I = **0,142** (p = 0,034). **Son-kilometre darboğazı adayları** (resmî altyapı üst üçte birlik, ölçülen uçurum yüksek): Artvin, Çanakkale, Erzincan, Kars, Niğde, Tunceli, Yozgat, Bayburt, Kırıkkale, Ardahan.

![TR-DDI ve BTK](canva_assets/14_tr_ddi_btk_altyapi.png)

## 6. Tartışma: SKA 9.c, SKA 10.2 ve etik

**AS-1 ve zaman boyutu.** Türkiye'de kırsal/kentsel oran 0,31 olup tabloda yer alan ülkeler arasında en düşük değerler arasındadır. 2019'dan bu yana mutlak hızlar hem kırda (yıllık 27,9 %) hem kentte (yıllık 37,0 %) artmıştır; oranın eğilimine ilişkin karar *Iraksama (uçurum açılıyor)*'dır. Kentsel hız kırsaldan daha hızlı büyüdüğü için mutlak erişimdeki iyileşme göreli uçurumu kapatmamış, tersine açmıştır. İller arasında ise kırsal hızda β-yakınsama gözlenir (β = -0,049, p = 0,035): kırsalı geride kalan iller ortalamada daha hızlı büyümektedir; buna karşın iller arası dağılım (σ: *sigma-ıraksama*) genişlemektedir ve her ilin içinde kent kırdan daha hızlı ilerlemektedir. **SKA 9.c** için izlenmesi gereken gösterge ortalama hız değil, **nüfus ağırlıklı kırsal hız ve kır/kent oranıdır**.

**AS-2 ve ölçüm yöntemi.** Ookla ile NDT aynı olguyu ölçmez: Ookla yakın sunucuya çoklu bağlantıyla erişim hattının tavanını, NDT tek bağlantıyla uçtan uca yolu ölçer. İki yöntem arasındaki fark (×3,28) yalnızca bir düzey farkı değildir; kır/kent oranını da değiştirir (Ookla 0,36, NDT 0,79). Tek bir yönteme dayanan politika hedefi bu nedenle kırılgandır.

**Seçim yanlılığı.** Kırsal nüfusun büyük kısmı hiç ölçülmemektedir (testli hücre payı %9,7). Bu, başlı başına bir **SKA 10.2** kapsama sorunudur: ölçülmeyen ihtiyaç planlamaya girmez. Ancak hiçbir düzeltme uçurumu kapatmaz: Heckman (0,25) naif tahminle (0,25) neredeyse aynıdır; gözlenen değişkenlere göre düzelten IPW (0,22) ve AIPW (0,20) ise uçurumu daha da **büyük** gösterir, çünkü testsiz kırsal hücreler testli kırsal hücrelerden daha seyrek nüfuslu ve daha az yapılaşmıştır. Duyarlılık analizi uçurumun kapanması için testsiz kırsal hücrelerin benzer testli hücrelerden ×11,1 daha hızlı olması gerektiğini gösterir — olağan dışı güçlü bir varsayım. "Kırsalda internet yavaş" yargısının **güçlü biçimi** (uçurum yalnızca seçim yanlılığından ibarettir) bu veride **çürütülür**; **naif biçimi** (tek bir test ortalaması uçurumu doğru verir) de çürütülür, çünkü büyüklük ağırlıklandırmaya, çeyreğe ve yönteme duyarlıdır. Hayal kırıklığı testi "yavaş bağlantısı olan daha çok test eder" mekanizmasını desteklemez (β = 0,070).

**Kör noktalar ve açıklanabilirlik.** 25,1 milyon kişinin yaşadığı hücrelerde hiç ölçüm yoktur. CNN tahminleri bu boşluğu bir öncül olarak doldurur. SHAP'e göre MLlib modelinde en güçlü etken kır/kent sınıfıdır, onu hücrenin ve çevresinin yapılaşması ile nüfus yoğunluğu izler; CNN Saliency'de de yapılaşma ve nüfus kanalları baskındır, eğim ise kırsalda daha belirleyicidir. Model kartındaki kır/kent hata dilimleri kırsal tahminlerin daha belirsiz olduğunu ve tek testli hücrelerde hatanın en yüksek olduğunu açıkça raporlar; tahminler ölçümün yerine geçmez.

**Türkiye köprüsü.** TR-DDI'nin BTK fiber yaygınlığıyla beklenen yönde ilişkili olması endeksin dış geçerliliğini destekler. Resmî altyapı göstergeleri iyi olduğu hâlde ölçülen uçurumu yüksek iller (Artvin, Çanakkale, Erzincan, Kars, Niğde, Tunceli, Yozgat, Bayburt, Kırıkkale, Ardahan) son kilometre (il merkezinden köye erişim ağı) darboğazına işaret eder.

**Etik.** Tüm veriler toplulaştırılmıştır; kişisel veri yoktur. Az testli karolar büzülme ve güven aralıklarıyla sunulur, ölçülen ve tahmin edilen değerler ayrı katmanlardadır. Ookla lisansı gereği tüm türetilmiş ürünler ticari olmayan ve aynı lisanslıdır; `license_guard` son denetimde 107 dosyada 0 damgasız dosya bulmuştur. Verinin nereden ve ne zaman geldiği `results/data_manifest.json` ile bağımsız olarak doğrulanabilir.

## 7. Sınırlılıklar

1. Sample modu Türkiye ve 8 komşu ülkenin kutu içindeki bölümünü kapsar; küresel karşılaştırma tam modda (Spark + BigQuery) yapılır.
2. GCP kimlik bilgisi bulunmadığından M-Lab il düzeyinde birleştirilmiştir; NDT kır/kent oranı ekolojik çıkarımdır ve NDT istatistik kapsamı 2024Q1 ile sınırlıdır.
3. Ookla karo ortalamaları tekil test değildir; açık veri operatör, teknoloji ve paket bilgisi içermez.
4. Gece ışığı kanalı GHSL built-up surface 2020 (VIIRS substitute); yol kanalı Natural Earth 10m roads (OSM-class major network); kırsal pay TÜİK idari tanımı yerine DEGURBA'dır.
5. Heckman tanımlaması dışlama kısıtına dayanır; bu nedenle δ- ve ρ-duyarlılık analizleri raporlanmıştır. IPW/AIPW için eğilim skoru örtüşmesi zayıftır: AIPW'de gözlemlerin %32,9 kadarının eğilim skoru 0,02 sınırında kırpılmıştır; kırsal hücrelerin büyük kısmı için bu tahminler model dışa değerlemesine dayanır.
6. Model açıklama gücü sınırlıdır (MODEL_CARD); kör nokta tahminleri ölçüm değildir.

## 8. Sonuç ve politika önerileri

1. **Uçurum gerçektir ve seçim düzeltmesine dayanıklıdır.** Türkiye sabit genişbantta kırsal hız kentin %31 düzeyindedir; IPW, AIPW ve Heckman uçurumu kapatmaz.
2. **Büyüklük yönteme bağlıdır.** Resmî izleme Ookla ve NDT'yi (veya BTK'nın kendi ölçümünü) birlikte, nüfus ağırlıklı ve güven aralıklı raporlamalıdır.
3. **Ölçülmeyen nüfus ayrı bir göstergedir.** Kör nokta nüfus payı (%30,6) SKA 10.2 izleme setine eklenmelidir; kırsal ölçüm kapsaması artırılmadan kesin yargı verilmemelidir.
4. **Zaman eğilimi:** *Iraksama (uçurum açılıyor)* — yatırımın göreli uçurumu kapatıp kapatmadığı oranla izlenmelidir, ortalama hızla değil.
5. **Son kilometre:** Artvin, Çanakkale, Erzincan, Kars, Niğde, Tunceli, Yozgat, Bayburt, Kırıkkale, Ardahan gibi illerde yatırım il merkezinden köy erişim ağına kaydırılmalı; bakırdan (xDSL) fibere geçiş en güçlü kaldıraçtır.
6. **Tekrar üretilebilirlik:** Tüm analiz canlı açık veriyle tek komutla yeniden üretilebilir; sayıların tek kaynağı `results/metrics_summary.json`, verinin soyağacı `results/data_manifest.json`'dır.

## Kaynakça

- Anselin, L. (1995). Local indicators of spatial association—LISA. *Geographical Analysis*, 27(2), 93–115.
- Barro, R. J., & Sala-i-Martin, X. (1992). Convergence. *Journal of Political Economy*, 100(2), 223–251.
- Bauer, S., Clark, D., & Lehr, W. (2010). Understanding broadband speed measurements. *TPRC 2010*.
- Bland, J. M., & Altman, D. G. (1986). Statistical methods for assessing agreement between two methods of clinical measurement. *The Lancet*, 327(8476), 307–310.
- BTK (2026). *Elektronik Haberleşme Sektörüne İlişkin İl Bazında Yıllık İstatistik Bülteni*.
- Chernozhukov, V. et al. (2018). Double/debiased machine learning for treatment and structural parameters. *The Econometrics Journal*, 21(1), C1–C68.
- Eurostat (2021). *Applying the Degree of Urbanisation: A methodological manual*.
- Feamster, N., & Livingood, J. (2020). Measuring internet speed: current challenges and future recommendations. *Communications of the ACM*, 63(12), 72–80.
- Gebru, T. et al. (2021). Datasheets for datasets. *Communications of the ACM*, 64(12), 86–92.
- Heckman, J. J. (1979). Sample selection bias as a specification error. *Econometrica*, 47(1), 153–161.
- Lundberg, S. M. et al. (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence*, 2, 56–67.
- Mitchell, M. et al. (2019). Model cards for model reporting. *FAT\* '19*, 220–229.
- Moran, P. A. P. (1950). Notes on continuous stochastic phenomena. *Biometrika*, 37(1/2), 17–23.
- Morris, C. N. (1983). Parametric empirical Bayes inference: theory and applications. *JASA*, 78(381), 47–55.
- Robins, J. M., Rotnitzky, A., & Zhao, L. P. (1994). Estimation of regression coefficients when some regressors are not always observed. *JASA*, 89(427), 846–866.
- Roberts, D. R. et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*, 40(8), 913–929.
- Rosenbaum, P. R., & Rubin, D. B. (1983). The central role of the propensity score in observational studies for causal effects. *Biometrika*, 70(1), 41–55.
- Selvaraju, R. R. et al. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. *ICCV 2017*, 618–626.
- Simonyan, K., Vedaldi, A., & Zisserman, A. (2014). Deep inside convolutional networks: Visualising image classification models and saliency maps. *ICLR Workshop*.
- Tatem, A. J. (2017). WorldPop, open data for spatial demography. *Scientific Data*, 4, 170004.
- Theil, H. (1967). *Economics and Information Theory*. North-Holland.

## Ek: Tekrar üretilebilirlik

```
python -m src.pipeline --mode sample          # canlı tam çalışma
python -m streamlit run app/dashboard.py      # inceleme paneli
python -m pytest -q                           # testler
python scripts/build_deliverables.py          # bu rapor (.md + .docx)
```

<!-- grudd_license: CC BY-NC-SA 4.0 -->
---
*Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: CC BY-NC-SA 4.0 - ticari olmayan, aynı lisansla paylaşım*
