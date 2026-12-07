# İnternet Hızında Kırsal-Kentsel Uçurum (Dünya & Türkiye)

**Büyük Veri ve Açık Veri Analitiği — Proje Raporu**
Şilan Pehlivan · Aralık 2026 · Depo: `Global-Rural-Urban-Digital-Divide` (commit `{{run.git_commit|raw}}`) · Lisans: CC BY-NC-SA 4.0

> Bu rapordaki **tüm sayılar ve tablolar** `results/metrics_summary.json` ile `outputs/tables/` dosyalarından otomatik doldurulmuştur (`scripts/build_deliverables.py`); elle yazılmış hiçbir metrik yoktur. Verinin canlı çekildiği `results/data_manifest.json` ile doğrulanabilir.

## Özet

Kırsal alanlarda internetin "yavaş" olduğu sıkça söylenir; ancak bu yargının dayandığı veriler çoğunlukla kullanıcıların kendi başlattığı hız testleridir ve **kimin test yaptığı** rastgele değildir. Bu çalışma, `s3://ookla-open-data` kovasından kimlik bilgisi olmadan canlı çekilen Ookla karolarını ({{run.quarters_cross_section|raw}} kesitleri ve {{panel.quarters.0|raw}}–{{panel.quarters.1|raw}} arası {{panel.n_quarters|raw}} çeyreklik panel) M-Lab NDT ölçümleri, WorldPop nüfusu ve DEGURBA kır-kent sınıflamasıyla Uber H3 ızgarasında birleştirir. Türkiye ve komşu ülkelerde nüfus ağırlıklı kırsal/kentsel hız oranı, az testli karoların belirsizliği, iki ölçüm yönteminin uyumu, seçim yanlılığına karşı IPW, çift sağlam AIPW ve Heckman düzeltmeleri, gözlenmeyen karıştırıcılara karşı duyarlılık analizi, açıklanabilir kör nokta modelleri (SHAP, Grad-CAM) ve Türkiye'nin 81 ili için BTK resmî verileriyle sınanan bir dijital uçurum endeksi hesaplanmıştır.

Türkiye sabit genişbantta kırsal/kentsel hız oranı **{{kf.rq1_tr_fixed_ratio_latest|2}}** olarak ölçülmüştür (%95 GA {{kf.rq1_tr_fixed_ratio_ci_low|2}}–{{kf.rq1_tr_fixed_ratio_ci_high|2}}); 2019'dan bu yana oranın eğilimi yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|1}} %'dir (p = {{kf.panel_tr_fixed_trend_p|p}}). Ookla il medyanları M-Lab NDT'nin {{kf.rq2_ookla_over_ndt_ratio|x2}} katıdır ve kır/kent oranı yönteme göre {{kf.rq2_ratio_ookla_ecological|2}} (Ookla) ile {{kf.rq2_ratio_ndt_ecological|2}} (NDT) arasında değişir. Nüfuslu kırsal hücrelerin yalnızca {{kf.sel_observed_share_rural|pct1}} kadarında test vardır; buna karşın naif ({{kf.sel_naive_ratio|2}}), IPW ({{kf.sel_ipw_ratio|2}}), AIPW ({{kf.sel_aipw_ratio|2}}) ve Heckman ({{kf.sel_heckman_ratio|2}}) tahminleri uçurumun sürdüğünü gösterir; uçurumun kapanması için testsiz kırsal hücrelerin benzer testli hücrelerden {{kf.sens_tipping_multiplier|x1}} daha hızlı olması gerekirdi. {{kf.blindspot_population|m1}} milyon kişi hiç ölçülmeyen hücrelerde yaşamaktadır.

## 1. Giriş ve SKA bağlamı

Genişbant erişimi eğitim, sağlık ve istihdama katılımın ön koşuludur. BM Sürdürülebilir Kalkınma Amaçları'ndan **9.c** BİT'e evrensel ve uygun fiyatlı erişimi, **10.2** herkesin sosyal ve ekonomik kapsanmasını hedefler. Politika tartışmalarındaki hız verileri ise çoğunlukla Ookla gibi *kullanıcı başlatımlı* testlerden gelir; bu örneklem kimin akıllı telefonu ve merakı olduğuna, kimin bağlantısının sorun çıkardığına bağlıdır. Feamster ve Livingood (2020) ile Bauer ve ark. (2010) hız ölçümünün yöntem, sunucu yakınlığı ve kullanıcı seçimine duyarlılığını göstermiştir. Bu proje iki kaygıyı — **yöntem farkı** ve **seçim yanlılığı** — canlı açık veri üzerinde, denetlenebilir bir büyük veri hattında nicel olarak sınar.

## 2. Araştırma soruları ve hipotezler

- **AS-1:** Kırsal ve kentsel bölgeler arasındaki internet hız uçurumu ülkelere göre nasıl değişiyor? Zaman içinde daralıyor mu?
- **AS-2:** Kullanıcının başlattığı testler (Ookla) ile farklı yöntemli M-Lab NDT aynı sonucu veriyor mu?
- **H-çürütme:** "Kırsalda internet yavaş" sonucu test davranışındaki seçim yanlılığı kontrol edildiğinde değişir mi? Bağlantısı yavaş olanlar daha çok mu test ediyor?

## 3. Veri, canlı erişim ve soyağacı

Ookla nesneleri her çalıştırmada kovadan anonim listelenir; `config` içindeki `"latest"` en güncel çeyreğe (**{{run.quarters_cross_section.1|raw}}**) canlı çözülür ve 380 MB'lık dosyaların yalnızca sınır kutusundaki satırları predicate push-down ile okunur. M-Lab için BigQuery yolu dry-run maliyet denetimiyle hazırdır; bu çalıştırmada erişim modu **{{mlab_access.mode|raw}}** ({{mlab_access.reason|raw}}) olduğundan anahtarsız Statistics API'ye şeffaf biçimde düşülmüştür. Her veri seti `results/data_manifest.json`'da URI, UTC çekim zamanı, S3 ETag/SHA-256, ham ve temiz satır sayısı, temizlenen pay ve lisansla kayıtlıdır ({{data.n_datasets|raw}} veri seti, {{data.n_live_fetches|raw}} canlı çekim). Seçili kayıtlar:

<!-- TABLE: manifest | dataset_id,fetched_at_utc,fingerprint,rows_raw,rows_clean,cleaned_share | nd=4;filter=dataset_id:ookla/fixed/@JOIN@|ookla/fixed/@LATEST@|ookla/mobile/@LATEST@|ookla/fixed/@FIRST@|mlab/ndt/statistics_api|turkey/btk_il_bulteni|worldpop/TUR;headers=Veri seti,Çekim (UTC),ETag / SHA-256,Ham satır,Temiz satır,Temizlenen pay -->

| Kaynak | Kullanım | Lisans |
|---|---|---|
| Ookla Open Data | Sabit + mobil karolar, kesit ve 2019–bugün panel | CC BY-NC-SA 4.0 |
| M-Lab NDT | Ülke + 81 il histogramları ({{run.join_quarter|raw}}) | Açık veri (atıf) |
| WorldPop 2020, GHSL 2020, Natural Earth, AWS DEM | Nüfus, DEGURBA, kovaryatlar | CC BY 4.0 / kamu malı |
| BTK il bülteni | Sabit/fiber/xDSL abone, fiber km | Resmî kamu verisi |
| GADM 4.1 | 81 il sınırı | Akademik / ticari olmayan |

## 4. Yöntem

### 4.1 Büyük veri mimarisi

Quadkey'ler vektörel olarak karo merkezine çözülür (Ookla `tile_x/tile_y` ile 10⁻³ derece içinde örtüşür), H3 çözünürlük 7 ve 8'e ve poligon içinde nokta eşlemesiyle ülke/ile atanır. Katmanlar `year_quarter × country_code` Hive düzeninde zstd Parquet olarak bölümlenir. H3 toplulaştırması PySpark'ta yapılır ve pandas motoruyla çapraz doğrulanır (en büyük göreli fark {{aggregation.spark_vs_pandas_max_rel_diff|raw}}). 2019–2022 dosyaları tek row-group içerdiğinden push-down bayt atlayamaz; bu çeyrekler paralel akışlarla çekilir.

### 4.2 Nüfus ağırlıklandırma ve kır/kent sınıfı

Her karoya WorldPop yoğunluğu × karo alanı olarak $P_i$ atanır; bölgesel hız nüfus ağırlıklı ortalamadır:

$$\bar{V}^{pop}_{r,t} = \frac{\sum_{i \in r} P_i \, \tilde{v}_{i,t}}{\sum_{i \in r} P_i}$$

$\tilde{v}_{i,t}$ Empirical Bayes ile stabilize edilmiş karo hızıdır. Kır/kent sınıfı Eurostat DEGURBA birinci aşamasıdır (kent merkezi ≥1 500 kişi/km² ve ≥50 000 nüfus; kentsel küme ≥300 kişi/km² ve ≥5 000 nüfus; diğerleri kırsal).

### 4.3 Az testli karolarda belirsizlik

Karoların {{ookla.share_tiles_lt10_tests|pct1}} kadarında (kırsalda {{ookla.share_rural_tiles_lt10_tests|pct1}}) 10'dan az test vardır. Log hız için $y_i | \theta_i \sim N(\theta_i, \sigma^2/n_i)$, $\theta_i \sim N(\mu_s, \tau^2_s)$ hiyerarşik modeli moment yöntemiyle kestirilir; büzülme:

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

- **PySpark MLlib:** H3-res7 log hızı için `GBTRegressor` ve `RandomForestRegressor`; öznitelikler nüfus yoğunluğu, ışık/yapılaşma ({{covariate_sources.ntl|raw}}), yol yoğunluğu, kır/kent, yükseklik, eğim, SLX gecikmeleri ve **blok-tutarlı** hedef gecikmesi (yalnızca hücrenin kendi CV bloğu dışındaki eğitim komşuları; böylece eğitim ve test aynı dağılımı görür). Doğrulama %20 uzamsal blok ayrık test + blok `foldCol` CV.
- **PyTorch CNN:** 5 kanallı 9×9 yamalar; Spatial Block CV (GroupKFold, H3-res4) ve sızıntıyı göstermek için rastgele CV.
- **XAI:** MLlib modeline tam **TreeSHAP** (toplanabilirlik hatası {{xai.shap_GBT.additivity_max_abs_err|raw}}), CNN'e **Saliency** (|gradyan × girdi|) ve **Grad-CAM**; model kartı için kır/kent ve test sayısı hata dilimleri.

### 4.7 Boylamsal katman: yakınsama

Her çeyrek için nüfus ağırlıklı kır/kent oranı, Gini ve Theil hesaplanır. log(oran) zamana HAC (Newey-West) hatalarla regrese edilir (pozitif eğim = uçurum daralıyor); 81 il için σ-yakınsama (iller arası SS(log hız)) ve β-yakınsama (Barro ve Sala-i-Martin 1992: $g_i = a + b \ln v_{i,0}$, $b<0$ geride kalanlar hızlı büyüyor) test edilir.

### 4.8 Türkiye köprüsü

Ookla Türkiye karoları BTK İl Bazında Yıllık İstatistik Bülteni ve kırsal nüfus payıyla birleştirilir. **TR-DDI** yalnızca ölçülen performans göstergelerinden oluşur (sabit ve mobil kır-kent açığı, hız açığı, kör nokta nüfus payı, 25 Mbps altı nüfus payı; PCA ağırlıklı, 0–100); BTK göstergeleri tutarlılık testinin döngüsel olmaması için endekse dahil edilmez. Mekânsal otokorelasyon kraliçe komşuluğuyla Global ve Local Moran's I (9 999 permütasyon) ile incelenir.

## 5. Bulgular

### 5.1 AS-1: Ülkelere göre kırsal-kentsel uçurum

Sabit genişbant, {{run.quarters_cross_section.1|raw}} (nüfus ağırlıklı, EB; %95 uzamsal bootstrap GA):

<!-- TABLE: rq1_country_rural_urban_gap.csv | country_name,kirsal_mbps,kentsel_mbps,oran,oran_ci_low,oran_ci_high,naif_test_agirlikli_oran | nd=2;filter=net_type:fixed&year_quarter:@LATEST@;sort=oran;headers=Ülke,Kırsal Mbps,Kentsel Mbps,Oran,GA alt,GA üst,Naif oran -->

![Ülkelere göre kırsal-kentsel uçurum](canva_assets/03_ulke_kir_kent_ucurumu_fixed.png)

Eşitsizlik (sabit, {{run.quarters_cross_section.1|raw}}): Theil'in kır-kent **arası** payı her ülkede küçüktür; eşitsizliğin büyük kısmı sınıfların kendi içindedir.

<!-- TABLE: inequality_gini_theil.csv | country_code,n,gini,theil,between_share | nd=3;filter=net_type:fixed&year_quarter:@LATEST@&country_code:TR|GR|GE|AM|IQ;headers=Ülke,Karo,Gini,Theil,Kır-kent arası pay -->

### 5.2 Boylamsal: uçurum daralıyor mu?

<!-- TABLE: panel_convergence_tests.csv | country_code,net_type,ratio_first,ratio_last,ratio_trend_pct_per_year,trend_p,rural_cagr_pct,urban_cagr_pct,verdict | nd=3;headers=Ülke,Ağ,İlk oran,Son oran,Eğilim %/yıl,p,Kırsal büyüme %/yıl,Kentsel büyüme %/yıl,Karar -->

![Kır-kent oranı 2019–bugün](canva_assets/20_panel_kir_kent_orani.png)

Türkiye'de sabit genişbant için karar: **{{panel.convergence[country_code=TR,net_type=fixed].verdict|raw}}** (eğilim {{kf.panel_tr_fixed_ratio_trend_pct_yr|1}} %/yıl, p = {{kf.panel_tr_fixed_trend_p|p}}); mobil için {{panel.convergence[country_code=TR,net_type=mobile].verdict|raw}} ({{kf.panel_tr_mobile_ratio_trend_pct_yr|1}} %/yıl). Kırsal hız yıllık {{kf.panel_tr_fixed_rural_cagr_pct|1}} %, kentsel hız {{kf.panel_tr_fixed_urban_cagr_pct|1}} % büyümüştür. İller arası: σ-yakınsama kararı *{{panel.sigma_convergence_tr_fixed.kirsal.verdict|raw}}* (kırsal hız SS eğilimi {{panel.sigma_convergence_tr_fixed.kirsal.slope_per_year|3}}/yıl, p = {{panel.sigma_convergence_tr_fixed.kirsal.p_value|p}}); β-yakınsama β = {{panel.beta_convergence_tr_fixed.kirsal.beta|3}} (p = {{panel.beta_convergence_tr_fixed.kirsal.p_value|p}}) — *{{panel.beta_convergence_tr_fixed.kirsal.verdict|raw}}*.

![σ ve β yakınsama](canva_assets/22_yakinsama_sigma_beta.png)

### 5.3 AS-2: Ookla ve M-Lab NDT

{{kf.rq2_n_provinces|raw}} ilde Bland-Altman ortalama oranı **{{kf.rq2_ookla_over_ndt_ratio|x2}}** (%95 GA {{kf.rq2_ba_ci_low|x2}}–{{kf.rq2_ba_ci_high|x2}}), uyum sınırları {{kf.rq2_loa_low|x2}}–{{kf.rq2_loa_high|x2}}; orantısal yanlılık p = {{kf.rq2_prop_bias_p|p}}. Türkiye havuzunda KS D = {{kf.rq2_ks_d_tr|2}}, Wasserstein-1 = {{kf.rq2_w1_tr|2}} onluk. Ülke düzeyinde yöntem farkı:

<!-- TABLE: rq2_ookla_vs_ndt_countries_fixed.csv | country_code,median_mbps_ookla,median_mbps_ndt,oran_ookla_ndt,ks_d,wasserstein_log10 | nd=2;sort=oran_ookla_ndt;headers=Ülke,Ookla medyan,NDT medyan,Ookla/NDT,KS D,W1 (log10) -->

![Bland-Altman](canva_assets/06_bland_altman_iller.png)

Yöntem uçurumu da değiştirir: ekolojik kır/kent oranı Ookla'da **{{kf.rq2_ratio_ookla_ecological|2}}** (GA {{kf.rq2_ookla_ratio_ci_low|2}}–{{kf.rq2_ookla_ratio_ci_high|2}}), NDT'de **{{kf.rq2_ratio_ndt_ecological|2}}** (GA {{kf.rq2_ndt_ratio_ci_low|2}}–{{kf.rq2_ndt_ratio_ci_high|2}}).

### 5.4 Çürütme: seçim yanlılığı

Testli hücre payı kırsalda **{{kf.sel_observed_share_rural|pct1}}**, kentte **{{kf.sel_observed_share_urban|pct1}}**. Türkiye, sabit, {{run.quarters_cross_section.1|raw}}:

<!-- TABLE: selection_bias_TR_@LATEST@.csv | yontem,kirsal_mbps,kentsel_mbps,oran_kirsal_kentsel,oran_ci_low,oran_ci_high,ucurum_yuzde | nd=3;headers=Tahmin,Kırsal Mbps,Kentsel Mbps,Oran,GA alt,GA üst,Uçurum % -->

<sub>Hücre düzeyi geometrik ortalamalar; 5.1'deki karo düzeyi aritmetik ortalamalarla aynı ölçekte değildir.</sub>

![Naif ve yanlılıktan arındırılmış tahminler](canva_assets/08_secim_yanliligi_duzeltme.png)

Heckman: ρ = {{kf.sel_heckman_rho|3}}, λ bootstrap p = {{kf.sel_heckman_p|p}} ({{run.join_quarter|raw}} için ρ = {{kf.sel_heckman_rho_join_quarter|3}}, p = {{kf.sel_heckman_p_join_quarter|p}}). AIPW çapraz-uydurma çıktı modeli R² = {{selection_bias.TR @LATEST@.aipw.outcome_r2_oof|3}}, kırpılan gözlem payı {{selection_bias.TR @LATEST@.aipw.trimmed_share|pct1}}. Hayal kırıklığı testi β = {{kf.frustration_beta|3}}: *{{selection_bias.TR @LATEST@.frustration.interpretation|raw}}*.

**Duyarlılık.** δ-analizinde uçurumun kapanması için testsiz kırsal hücrelerin, aynı özellikteki testli kırsal hücrelerden **{{kf.sens_tipping_multiplier|x1}}** daha hızlı olması gerekir. Heckman ρ ızgarasında (−0,8…0,8) oran {{selection_bias.TR @LATEST@.sensitivity.ratio_range_rho.0|2}}–{{selection_bias.TR @LATEST@.sensitivity.ratio_range_rho.1|2}} aralığında kalır.

![Duyarlılık analizi](canva_assets/17_duyarlilik_analizi.png)

### 5.5 Kör noktalar, modeller ve açıklanabilirlik

| Model (uzamsal ayrık) | R² (log) | RMSE (log) | MAE (Mbps) |
|---|---|---|---|
| Ortalama (taban) | {{mllib.baseline_mean.r2_log|3}} | {{mllib.baseline_mean.rmse_log|3}} | {{mllib.baseline_mean.mae_mbps|1}} |
| MLlib GBT | {{mllib.GBTRegressor.metrics.r2_log|3}} | {{mllib.GBTRegressor.metrics.rmse_log|3}} | {{mllib.GBTRegressor.metrics.mae_mbps|1}} |
| MLlib RandomForest | {{mllib.RandomForestRegressor.metrics.r2_log|3}} | {{mllib.RandomForestRegressor.metrics.rmse_log|3}} | {{mllib.RandomForestRegressor.metrics.mae_mbps|1}} |
| CNN, uzamsal blok CV | {{cnn.spatial_cv.overall.r2_log|3}} | {{cnn.spatial_cv.overall.rmse_log|3}} | {{cnn.spatial_cv.overall.mae_mbps|1}} |
| CNN, rastgele CV (sızıntılı) | {{cnn.random_cv.overall.r2_log|3}} | {{cnn.random_cv.overall.rmse_log|3}} | {{cnn.random_cv.overall.mae_mbps|1}} |

Türkiye'de **{{kf.blindspot_population|m1}} milyon kişi ({{kf.blindspot_pop_share|pct1}})** hiç sabit test olmayan H3-res8 hücrelerinde yaşar; CNN bu hücrelerde medyan sabit hızı kırsalda {{cnn.blindspot_summary.pred_median_mbps_rural|1}}, kentte {{cnn.blindspot_summary.pred_median_mbps_urban|1}} Mbps olarak tahmin eder.

**SHAP (GBT)** — en etkili öznitelikler ve kır/kent yönü:

<!-- TABLE: xai_shap_slices_GBT.csv | feature,mean_abs,Kırsal,Kentsel | nd=3;head=6;headers=Öznitelik,Ort. mutlak SHAP,Kırsal (işaretli),Kentsel (işaretli) -->

**CNN Saliency** kanal payları (Grad-CAM merkez odağı kırsal {{xai.cnn.gradcam_centre_focus_rural|pct1}}, kentsel {{xai.cnn.gradcam_centre_focus_urban|pct1}}):

<!-- TABLE: xai_cnn_channel_attribution.csv | kanal,Kırsal,Kentsel | nd=3;headers=Kanal,Kırsal,Kentsel -->

![Kör noktalar](canva_assets/16_kor_nokta_cnn.png)

![SHAP](canva_assets/18_shap_mllib.png)

### 5.6 Türkiye köprüsü: TR-DDI ve BTK tutarlılığı

<!-- TABLE: turkey_province_master_tr_ddi.csv | il_adi,tr_ddi,fixed_pop_w_mbps,fixed_kir_kent_orani,kor_nokta_nufus_payi,sabit_genisbant_100,lisa | nd=2;sort=-tr_ddi;head=10;headers=İl,TR-DDI,Sabit hız (Mbps),Kır/kent oranı,Kör nokta payı,BTK sabit GB/100,LISA -->

![TR-DDI haritası](canva_assets/12_tr_ddi_haritasi.png)

<!-- TABLE: turkey_btk_consistency_correlations.csv | btk_gosterge,spearman_rho,spearman_p,pearson_r,pearson_p | nd=3;headers=BTK göstergesi,Spearman ρ,p,Pearson r,p -->

Global Moran's I = **{{kf.tr_ddi_moran_I|3}}** (p = {{kf.tr_ddi_moran_p|p}}). **Son-kilometre darboğazı adayları** (resmî altyapı üst üçte birlik, ölçülen uçurum yüksek): {{turkey.last_mile_provinces|raw}}.

![TR-DDI ve BTK](canva_assets/14_tr_ddi_btk_altyapi.png)

## 6. Tartışma: SKA 9.c, SKA 10.2 ve etik

**AS-1 ve zaman boyutu.** Türkiye'de kırsal/kentsel oran {{kf.rq1_tr_fixed_ratio_latest|2}} olup tabloda yer alan ülkeler arasında en düşük değerler arasındadır. 2019'dan bu yana mutlak hızlar hem kırda (yıllık {{kf.panel_tr_fixed_rural_cagr_pct|1}} %) hem kentte (yıllık {{kf.panel_tr_fixed_urban_cagr_pct|1}} %) artmıştır; oranın eğilimine ilişkin karar *{{panel.convergence[country_code=TR,net_type=fixed].verdict|raw}}*'dır. Kentsel hız kırsaldan daha hızlı büyüdüğü için mutlak erişimdeki iyileşme göreli uçurumu kapatmamış, tersine açmıştır. İller arasında ise kırsal hızda β-yakınsama gözlenir (β = {{panel.beta_convergence_tr_fixed.kirsal.beta|3}}, p = {{panel.beta_convergence_tr_fixed.kirsal.p_value|p}}): kırsalı geride kalan iller ortalamada daha hızlı büyümektedir; buna karşın iller arası dağılım (σ: *{{panel.sigma_convergence_tr_fixed.kirsal.verdict|raw}}*) genişlemektedir ve her ilin içinde kent kırdan daha hızlı ilerlemektedir. **SKA 9.c** için izlenmesi gereken gösterge ortalama hız değil, **nüfus ağırlıklı kırsal hız ve kır/kent oranıdır**.

**AS-2 ve ölçüm yöntemi.** Ookla ile NDT aynı olguyu ölçmez: Ookla yakın sunucuya çoklu bağlantıyla erişim hattının tavanını, NDT tek bağlantıyla uçtan uca yolu ölçer. İki yöntem arasındaki fark ({{kf.rq2_ookla_over_ndt_ratio|x2}}) yalnızca bir düzey farkı değildir; kır/kent oranını da değiştirir (Ookla {{kf.rq2_ratio_ookla_ecological|2}}, NDT {{kf.rq2_ratio_ndt_ecological|2}}). Tek bir yönteme dayanan politika hedefi bu nedenle kırılgandır.

**Seçim yanlılığı.** Kırsal nüfusun büyük kısmı hiç ölçülmemektedir (testli hücre payı {{kf.sel_observed_share_rural|pct1}}). Bu, başlı başına bir **SKA 10.2** kapsama sorunudur: ölçülmeyen ihtiyaç planlamaya girmez. Ancak hiçbir düzeltme uçurumu kapatmaz: Heckman ({{kf.sel_heckman_ratio|2}}) naif tahminle ({{kf.sel_naive_ratio|2}}) neredeyse aynıdır; gözlenen değişkenlere göre düzelten IPW ({{kf.sel_ipw_ratio|2}}) ve AIPW ({{kf.sel_aipw_ratio|2}}) ise uçurumu daha da **büyük** gösterir, çünkü testsiz kırsal hücreler testli kırsal hücrelerden daha seyrek nüfuslu ve daha az yapılaşmıştır. Duyarlılık analizi uçurumun kapanması için testsiz kırsal hücrelerin benzer testli hücrelerden {{kf.sens_tipping_multiplier|x1}} daha hızlı olması gerektiğini gösterir — olağan dışı güçlü bir varsayım. "Kırsalda internet yavaş" yargısının **güçlü biçimi** (uçurum yalnızca seçim yanlılığından ibarettir) bu veride **çürütülür**; **naif biçimi** (tek bir test ortalaması uçurumu doğru verir) de çürütülür, çünkü büyüklük ağırlıklandırmaya, çeyreğe ve yönteme duyarlıdır. Hayal kırıklığı testi "yavaş bağlantısı olan daha çok test eder" mekanizmasını desteklemez (β = {{kf.frustration_beta|3}}).

**Kör noktalar ve açıklanabilirlik.** {{kf.blindspot_population|m1}} milyon kişinin yaşadığı hücrelerde hiç ölçüm yoktur. CNN tahminleri bu boşluğu bir öncül olarak doldurur. SHAP'e göre MLlib modelinde en güçlü etken kır/kent sınıfıdır, onu hücrenin ve çevresinin yapılaşması ile nüfus yoğunluğu izler; CNN Saliency'de de yapılaşma ve nüfus kanalları baskındır, eğim ise kırsalda daha belirleyicidir. Model kartındaki kır/kent hata dilimleri kırsal tahminlerin daha belirsiz olduğunu ve tek testli hücrelerde hatanın en yüksek olduğunu açıkça raporlar; tahminler ölçümün yerine geçmez.

**Türkiye köprüsü.** TR-DDI'nin BTK fiber yaygınlığıyla beklenen yönde ilişkili olması endeksin dış geçerliliğini destekler. Resmî altyapı göstergeleri iyi olduğu hâlde ölçülen uçurumu yüksek iller ({{turkey.last_mile_provinces|raw}}) son kilometre (il merkezinden köye erişim ağı) darboğazına işaret eder.

**Etik.** Tüm veriler toplulaştırılmıştır; kişisel veri yoktur. Az testli karolar büzülme ve güven aralıklarıyla sunulur, ölçülen ve tahmin edilen değerler ayrı katmanlardadır. Ookla lisansı gereği tüm türetilmiş ürünler ticari olmayan ve aynı lisanslıdır; `license_guard` son denetimde {{license_audit.files|int}} dosyada {{license_audit.unstamped|int}} damgasız dosya bulmuştur. Verinin nereden ve ne zaman geldiği `results/data_manifest.json` ile bağımsız olarak doğrulanabilir.

## 7. Sınırlılıklar

1. Sample modu Türkiye ve 8 komşu ülkenin kutu içindeki bölümünü kapsar; küresel karşılaştırma tam modda (Spark + BigQuery) yapılır.
2. GCP kimlik bilgisi bulunmadığından M-Lab il düzeyinde birleştirilmiştir; NDT kır/kent oranı ekolojik çıkarımdır ve NDT istatistik kapsamı {{run.join_quarter|raw}} ile sınırlıdır.
3. Ookla karo ortalamaları tekil test değildir; açık veri operatör, teknoloji ve paket bilgisi içermez.
4. Gece ışığı kanalı {{covariate_sources.ntl|raw}}; yol kanalı {{covariate_sources.road|raw}}; kırsal pay TÜİK idari tanımı yerine DEGURBA'dır.
5. Heckman tanımlaması dışlama kısıtına dayanır; bu nedenle δ- ve ρ-duyarlılık analizleri raporlanmıştır. IPW/AIPW için eğilim skoru örtüşmesi zayıftır: AIPW'de gözlemlerin {{selection_bias.TR @LATEST@.aipw.trimmed_share|pct1}} kadarının eğilim skoru 0,02 sınırında kırpılmıştır; kırsal hücrelerin büyük kısmı için bu tahminler model dışa değerlemesine dayanır.
6. Model açıklama gücü sınırlıdır (MODEL_CARD); kör nokta tahminleri ölçüm değildir.

## 8. Sonuç ve politika önerileri

1. **Uçurum gerçektir ve seçim düzeltmesine dayanıklıdır.** Türkiye sabit genişbantta kırsal hız kentin {{kf.rq1_tr_fixed_ratio_latest|pct0}} düzeyindedir; IPW, AIPW ve Heckman uçurumu kapatmaz.
2. **Büyüklük yönteme bağlıdır.** Resmî izleme Ookla ve NDT'yi (veya BTK'nın kendi ölçümünü) birlikte, nüfus ağırlıklı ve güven aralıklı raporlamalıdır.
3. **Ölçülmeyen nüfus ayrı bir göstergedir.** Kör nokta nüfus payı ({{kf.blindspot_pop_share|pct1}}) SKA 10.2 izleme setine eklenmelidir; kırsal ölçüm kapsaması artırılmadan kesin yargı verilmemelidir.
4. **Zaman eğilimi:** *{{panel.convergence[country_code=TR,net_type=fixed].verdict|raw}}* — yatırımın göreli uçurumu kapatıp kapatmadığı oranla izlenmelidir, ortalama hızla değil.
5. **Son kilometre:** {{turkey.last_mile_provinces|raw}} gibi illerde yatırım il merkezinden köy erişim ağına kaydırılmalı; bakırdan (xDSL) fibere geçiş en güçlü kaldıraçtır.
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
