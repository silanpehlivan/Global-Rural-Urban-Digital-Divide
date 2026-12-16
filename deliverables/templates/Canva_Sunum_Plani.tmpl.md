# Canva Sunum Planı (K4) — İnternet Hızında Kırsal-Kentsel Uçurum

**Biçim:** 11 ana slayt ve bir kapanış sayfası · 7 dakika sunum ve demo + 5 dakika savunma (1 dakika kırılma kartı, 4 dakika soru) · 16:9 · ek slaytlar yalnız savunmada açılır.
**Görseller:** `deliverables/canva_assets/` (300 DPI PNG). **Sayılar:** tamamı `results/metrics_summary.json` dosyasından otomatik doldurulmuştur (koşu commit'i `{{run.git_commit|raw}}`); slayta elle sayı yazılmaz, bu plandan kopyalanır.
**Hazırlayan:** Şilan Pehlivan · 23080410017 · BMU1417 Büyük Veri ve Açık Veri Analitiği

## Tasarım ve dürüst grafik kuralları

| Öğe | Kural |
|---|---|
| Başlık | Her başlık bir **bulgu cümlesidir** (konu adı değil); slayt başına tek mesaj |
| Renk | Kırsal turuncu `#EB6834`, kentsel mavi `#2A78D6`, M-Lab su yeşili `#1BAF7A` (her grafikte aynı) |
| Arka plan ve metin | `#FCFCFB` zemin, `#0B0B0B` birincil, `#52514E` ikincil metin; başlık Inter/Montserrat Bold |
| Oran etiketi | Her oranın altında küçük harfle **hangi düzeyde ve hangi yöntemle** hesaplandığı yazılır |
| Belirsizlik | Her güven aralığında **bağımsız birim** belirtilir (H3-r4 bloğu ya da il) |
| Dürüst grafik | Çubuk grafiklerde eksen sıfırdan başlar; yalan katsayısı yaklaşık 1; yanıltıcı çift eksen yok |
| Kaynak notu | Her veri slaytının altında: *Kaynak: Ookla Open Data (CC BY-NC-SA 4.0), M-Lab NDT, WorldPop (CC BY 4.0), BTK* |
| Terim ve yazım | “seçim yanlılığı” (“seçilim” değil); “yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|pc1}}”; “{{kf.rq2_ookla_over_ndt_ratio|2}} katı” (“×{{kf.rq2_ookla_over_ndt_ratio|2}} katı” değil); “son kilometre”; “SKA 9.c ve 10.2” |

## Zaman bütçesi

| # | Süre | Birikimli | Başlık (bulgu cümlesi) | Grafik |
|---|---|---|---|---|
| 1 | 30 sn | 0:30 | Türkiye'de kırsal internet kentin üçte biri hızında ve uçurum açılıyor. | `01_bolge_h3_sabit_hiz.png` (küçük) |
| 2 | 30 sn | 1:00 | Kimin hız testi yaptığı rastgele değil: kırsal hücrelerin yalnız {{kf.sel_observed_share_rural|pct1}} kadarı testli. | `09_propensity_dagilimi.png` |
| 3 | 30 sn | 1:30 | {{ookla.n_tiles|int}} karo ve {{ookla.n_tests|m1}} milyon test nüfusla ağırlıklandırılıp kır ve kent olarak ayrıldı. | `01_bolge_h3_sabit_hiz.png` |
| 4 | 45 sn | 2:15 | Hat tek komutla çalışıyor; {{eng:quality.n_rules|int}} kalite kuralı ve hata enjeksiyonu veriyi güvenceye alıyor. | `00_sistem_mimarisi.png` |
| 5 | 45 sn | 3:00 | Spark işi {{eng:bench.spark_speedup_A_to_D|1}} kat hızlandı; tek makinede DuckDB ve pandas yine de daha hızlı. | `31_spark_iyilestirme.png`, `30_olcek_merdiveni.png` |
| 6 | 45 sn | 3:45 | Türkiye'de kırsal hız kentin {{kf.rq1_tr_fixed_ratio_latest|2}} katı; karşılaştırılabilen dört komşunun hepsinden düşük. | `03_ulke_kir_kent_ucurumu_fixed.png` |
| 7 | 30 sn | 4:15 | Uçurum 2019'dan beri açılıyor: oran {{panel.convergence[country_code=TR,net_type=fixed].ratio_first|2}} düzeyinden {{panel.convergence[country_code=TR,net_type=fixed].ratio_last|2}} düzeyine indi. | `20_panel_kir_kent_orani.png` |
| 8 | 75 sn | 5:30 | Testsiz kırsal hücreler {{kf.sens_tipping_multiplier|1}} kat hızlı olmadıkça uçurum kapanmıyor. | canlı demo; slaytta `17_duyarlilik_analizi.png`, yedek E9 |
| 9 | 30 sn | 6:00 | Uçurumun büyüklüğü ölçüm yöntemine bağlı: NDT ile aralık 1'i içeriyor. | `06_bland_altman_iller.png` |
| 10 | 35 sn | 6:35 | Derin öğrenme ağaç modellerini geçmedi; komşu ülke verisi Türkiye'nin kör noktalarını tahmin etmeye yetmiyor. | `32_dl_mllib_ve_alan_kaymasi.png` |
| 11 | 25 sn | 7:00 | Ölçülmeyen nüfus izlenmeli, yatırım son kilometreye kaymalı. | üç öneri kartı (görsel yok) |
| | **420 sn** | **7:00** | | |

## Ana slaytlar

### 1 · Türkiye'de kırsal internet kentin üçte biri hızında ve uçurum açılıyor. (30 sn)
Beş parçalı ana fikir ilk 30 saniyede, bu sırayla söylenir. Bulgular veriden, öneri yorumdan gelir; slaytta “Öneri” etiketiyle ayrılır.

| Parça | Slayttaki metin | Tür |
|---|---|---|
| Kime | Genişbant politikası ve SKA 9.c ve 10.2 izleme birimleri (ör. BTK) | kitle |
| Ne | Türkiye'de sabit genişbantta kırsal hız kentin çok gerisinde; uçurum seçim yanlılığı düzeltmelerinden sonra da sürüyor ve 2019'dan beri açılıyor. | bulgu |
| Ne kadar | Oran **{{kf.rq1_tr_fixed_ratio_latest|2}}** · kırsal {{kf.rq1_tr_fixed_rural_mbps_latest|0}}, kentsel {{kf.rq1_tr_fixed_urban_mbps_latest|0}} Mbps ({{run.quarters_cross_section.1|raw}}) | bulgu |
| Ne kadar emin | %95 GA [{{kf.rq1_tr_fixed_ratio_ci_low|2}}; {{kf.rq1_tr_fixed_ratio_ci_high|2}}] (bağımsız birim: H3-r4 bloğu) | bulgu |
| Ne yapmalı | **Öneri:** ölçülmeyen nüfus payı izlensin; resmî izleme Ookla ve NDT'yi birlikte, nüfus ağırlıklı ve güven aralıklı raporlasın; yatırım son kilometreye kaysın. | öneri |

- **Görsel:** `01_bolge_h3_sabit_hiz.png` (sağda küçük; bölgede H3-r7 hücrelerinde nüfus ağırlıklı sabit hız).
- **Oran etiketi:** karo düzeyi, nüfus ağırlıklı, Empirical Bayes ile büzülmüş; GA: H3-r4 blokları üzerinde uzamsal küme bootstrap.
- **Altta küçük harfle:** Şilan Pehlivan · 23080410017 · BMU1417 Büyük Veri ve Açık Veri Analitiği · Aralık 2026
- **Beş saniye testi:** slaytı birine 5 saniye göster; kime, ne ve ne kadar parçalarını tekrar edebilmeli.

### 2 · Kimin hız testi yaptığı rastgele değil: kırsal hücrelerin yalnız {{kf.sel_observed_share_rural|pct1}} kadarı testli. (30 sn)
- **Görsel:** `09_propensity_dagilimi.png`
- **Metin:** Testli hücre payı kırsalda {{kf.sel_observed_share_rural|pct1}}, kentte {{kf.sel_observed_share_urban|pct1}}. **{{kf.blindspot_population|m1}} milyon kişi ({{kf.blindspot_pop_share|pct1}})** hiç sabit test olmayan hücrelerde yaşıyor (SKA 10.2 kapsama sorunu).
- **Etiket:** testli hücre payı H3-r7, kör nokta nüfusu H3-r8 hücre düzeyinde; Türkiye, sabit ağ, {{run.quarters_cross_section.1|raw}}.
- **Konuşma:** “Kırsalda internet yavaş” yargısı kendi kendine seçilmiş testlere dayanır; bu yüzden önce kimin ölçüldüğünü ölçtük.

### 3 · {{ookla.n_tiles|int}} karo ve {{ookla.n_tests|m1}} milyon test nüfusla ağırlıklandırılıp kır ve kent olarak ayrıldı. (30 sn)
- **Görsel:** `01_bolge_h3_sabit_hiz.png`
- **Akış (tek satır):** Ookla karoları `s3://ookla-open-data` kovasından anonim ve push-down ile → M-Lab NDT → WorldPop nüfusu → DEGURBA kır/kent → Uber H3 r7/r8 → {{panel.n_quarters|raw}} çeyreklik panel ({{panel.quarters.0|raw}}–{{panel.quarters.1|raw}}).
- **Akış kartları ve formül:** Ookla quadkey → H3 r7/r8 → WorldPop nüfus ağırlığı → DEGURBA kır/kent → Empirical Bayes büzülmesi · V̄ = Σ Pᵢ·ṽᵢ / Σ Pᵢ (eski E4'ün içeriği bu slayta taşındı).
- **Metin:** {{data.n_datasets|raw}} veri seti, {{data.n_live_fetches|raw}} canlı çekim; her biri ETag/SHA-256 ile `results/data_manifest.json` dosyasında.
- **Kapsam notu (küçük):** örneklem modu: Türkiye ve sekiz komşunun sınır kutusu; küresel sonuç yok.

### 4 · Hat tek komutla çalışıyor; {{eng:quality.n_rules|int}} kalite kuralı ve hata enjeksiyonu veriyi güvenceye alıyor. (45 sn)
- **Görsel:** `00_sistem_mimarisi.png` (tam genişlik).
- **Metin:** Kalite kapısı {{eng:quality.n_rows|int}} satırı {{eng:quality.n_error_rules|int}} hata ve {{eng:quality.n_warning_rules|int}} uyarı kuralıyla denetledi; karantina oranı {{eng:quality.quarantine_rate|pct1}}. Enjekte edilen {{eng:fault_injection.injected_rows|int}} hatalı satırın {{eng:fault_injection.detected_rows|int}}'ü beklenen kuralla yakalandı, yanlış alarm {{eng:fault_injection.false_positives|int}}; şema kayması durduruldu, iki kez başarısız olan S3 okuması {{eng:fault_injection.s3_retry_attempts|int}}. denemede kurtarıldı. Bronz ve gümüş katman Delta Lake tablosu: Gümüş tabloya MERGE ile yeniden yükleme {{eng:delta.silver_rerun_inserted|int}} satır ekledi, {{eng:delta.silver_rerun_updated|int}} satır güncelledi, yeni sürüm yazmadı.
- **Etiket:** tek komut `make all`; mühendislik kanıtları `python -m src.engineering` · `outputs/tables/quality_rules.csv`, `fault_injection.csv`, `delta_lakehouse.csv`.
- **Konuşma:** Kaynak temiz olduğu için kapının çalıştığını hata enjekte ederek kanıtladık.

### 5 · Spark işi {{eng:bench.spark_speedup_A_to_D|1}} kat hızlandı; tek makinede DuckDB ve pandas yine de daha hızlı. (45 sn)
- **Görsel:** `31_spark_iyilestirme.png` (sol) ve `30_olcek_merdiveni.png` (sağ); savunmada Spark UI planları için `33_spark_ui_once_sonra.png`.
- **Metin:** {{eng:bench.rows_100|int}} karo satırı (bütün çeyrekler), {{eng:bench.repeat|int}} tekrarın medyanı: A (satır UDF, 200 bölüm) {{eng:bench.spark_opt.A|1}} sn → D (pandas_udf, H3 yalnız ayrık karolarda, yayın birleştirmesi) {{eng:bench.spark_opt.D|1}} sn. Ölçek merdiveni: %1 veride en hızlı pandas, %100 veride DuckDB ({{eng:bench.ladder.duckdb.100|1}} sn); Spark'ın süresi %1'den %100'e {{eng:bench.growth_1_to_100.spark|1}} kat, DuckDB'ninki {{eng:bench.growth_1_to_100.duckdb|1}} kat artıyor.
- **Etiket:** {{machine:cpu|raw}} · {{machine:logical_cores|int}} mantıksal çekirdek · {{machine:ram_gib|1}} GiB · Spark {{machine:spark|raw}} `local[*]` · `outputs/tables/spark_optimization.csv`, `scale_ladder.csv`.
- **Konuşma:** Kazanç Python işçilerine giden işi azaltmaktan geliyor; bölüm sayısını azaltmak ve AQE (C) B'ye göre kazanç getirmedi ({{eng:bench.spark_opt.C|1}} sn). Spark'ın avantajı süresinin veriyle daha yavaş artması.

### 6 · Türkiye'de kırsal hız kentin {{kf.rq1_tr_fixed_ratio_latest|2}} katı; karşılaştırılabilen dört komşunun hepsinden düşük. (45 sn)
- **Görsel:** `03_ulke_kir_kent_ucurumu_fixed.png`
- **Büyük sayı:** {{kf.rq1_tr_fixed_ratio_latest|2}} [{{kf.rq1_tr_fixed_ratio_ci_low|2}}; {{kf.rq1_tr_fixed_ratio_ci_high|2}}] · kırsal {{kf.rq1_tr_fixed_rural_mbps_latest|0}} / kentsel {{kf.rq1_tr_fixed_urban_mbps_latest|0}} Mbps
- **Komşular:** {{country_names.AM|raw}} {{csv:rq1_country_rural_urban_gap.csv[country_code=AM,net_type=fixed,year_quarter=@LATEST@].oran|2}} · {{country_names.GR|raw}} {{csv:rq1_country_rural_urban_gap.csv[country_code=GR,net_type=fixed,year_quarter=@LATEST@].oran|2}} · {{country_names.GE|raw}} {{csv:rq1_country_rural_urban_gap.csv[country_code=GE,net_type=fixed,year_quarter=@LATEST@].oran|2}} · {{country_names.IQ|raw}} {{csv:rq1_country_rural_urban_gap.csv[country_code=IQ,net_type=fixed,year_quarter=@LATEST@].oran|2}}
- **Etiket (oranın altında):** karo düzeyi, nüfus ağırlıklı, EB; GA: H3-r4 blokları üzerinde uzamsal küme bootstrap. Yalnız her sınıfta en az 50 nüfuslu karo ve 5 blok olan komşular gösterilir.

### 7 · Uçurum 2019'dan beri açılıyor: oran {{panel.convergence[country_code=TR,net_type=fixed].ratio_first|2}} düzeyinden {{panel.convergence[country_code=TR,net_type=fixed].ratio_last|2}} düzeyine indi. (30 sn)
- **Görsel:** `20_panel_kir_kent_orani.png`
- **Metin:** Oranın eğilimi yılda **{{kf.panel_tr_fixed_ratio_trend_pct_yr|pc1}}** (p {{kf.panel_tr_fixed_trend_p|p}}). Kırsal hız yılda {{kf.panel_tr_fixed_rural_cagr_pct|pc1}}, kentsel hız yılda {{kf.panel_tr_fixed_urban_cagr_pct|pc1}} büyüyor: kent daha hızlı büyüdüğü için mutlak iyileşme göreli uçurumu kapatmıyor.
- **Etiket:** ülke düzeyi, nüfus ağırlıklı, {{panel.n_quarters|raw}} çeyrek; eğilim log(oran) üzerine HAC (Newey-West) regresyonu.

### 8 · Testsiz kırsal hücreler {{kf.sens_tipping_multiplier|1}} kat hızlı olmadıkça uçurum kapanmıyor. (75 sn, canlı demo)
- **Tek soru:** “Testsiz kırsal hücreler ne kadar hızlı olsaydı uçurum kapanırdı?”
- **Demo yolu:** Streamlit → *Seçim Yanlılığı Laboratuvarı* → δ kaydırıcısını oran 1'e ulaşana kadar sağa çek → yanıt: **{{kf.sens_tipping_multiplier|1}} kat**.
- **Ekrandaki oranlar:** naif {{kf.sel_naive_ratio|2}} · IPW {{kf.sel_ipw_ratio|2}} · AIPW {{kf.sel_aipw_ratio|2}} · Heckman {{kf.sel_heckman_ratio|2}}
- **Etiket:** hücre düzeyi, geometrik ortalama; slayt 6'daki {{kf.rq1_tr_fixed_ratio_latest|2}} ile aynı ölçekte değil.
- **Görsel:** `17_duyarlilik_analizi.png` (δ ve ρ duyarlılığı).
- **Yedek (demo açılmazsa):** bu slayttaki grafik, ek slayt E9 (`08_secim_yanliligi_duzeltme.png`) ve panelin açılış ekranı için `26_streamlit_inceleme_paneli.png`.

### 9 · Uçurumun büyüklüğü ölçüm yöntemine bağlı: NDT ile aralık 1'i içeriyor. (30 sn)
- **Görsel:** `06_bland_altman_iller.png`
- **Metin:** Ookla il medyanları NDT'nin {{kf.rq2_ookla_over_ndt_ratio|2}} katı ({{kf.rq2_n_provinces|raw}} il). Aynı ekolojik yöntemle kır/kent oranı Ookla'da **{{kf.rq2_ratio_ookla_ecological|2}}** [{{kf.rq2_ookla_ratio_ci_low|2}}; {{kf.rq2_ookla_ratio_ci_high|2}}], NDT'de **{{kf.rq2_ratio_ndt_ecological|2}}** [{{kf.rq2_ndt_ratio_ci_low|2}}; {{kf.rq2_ndt_ratio_ci_high|2}}]; aralıklar örtüşüyor ve NDT'nin aralığı 1'i içeriyor.
- **Etiket:** il düzeyi, ekolojik (Goodman) regresyon, {{run.join_quarter|raw}}; bağımsız birim: il.

### 10 · Derin öğrenme ağaç modellerini geçmedi; komşu ülke verisi Türkiye'nin kör noktalarını tahmin etmeye yetmiyor. (35 sn)
- **Görsel:** `32_dl_mllib_ve_alan_kaymasi.png`
- **Metin:** Aynı uzamsal bölmede ({{eng:models.same_split.n_cells|int}} Türkiye H3-r8 hücresi, log hız) R²: CNN {{eng:models.same_split.ci.CNN (derin öğrenme).r2_log.value|2}}, MLlib GBT {{eng:models.same_split.ci.MLlib GBT.r2_log.value|2}}, rastgele orman {{eng:models.same_split.ci.MLlib rastgele orman.r2_log.value|2}}; CNN − GBT farkı {{eng:models.same_split.diff.MLlib GBT.r2_log.value|3}} [{{eng:models.same_split.diff.MLlib GBT.r2_log.low|3}}; {{eng:models.same_split.diff.MLlib GBT.r2_log.high|3}}] sıfırı içeriyor. Türkiye'de R², Türkiye verisiyle (blok CV) {{eng:models.domain_shift.ci.Yalnız Türkiye (blok CV).r2_log.value|3}}, yalnız komşu ülkelerde eğitilen modelle {{eng:models.domain_shift.ci.Yalnız komşu ülkeler.r2_log.value|3}}; önem ağırlıklandırması düzeltmiyor (R² {{eng:models.domain_shift.ci.Yalnız komşu ülkeler, önem ağırlıklı.r2_log.value|3}}).
- **Etiket:** %95 GA: {{eng:models.same_split.n_blocks|int}} H3-r4 bloğu üzerinde {{eng:models.same_split.bootstrap|int}} tekrarlı blok bootstrap · `outputs/tables/dl_vs_mllib_same_split.csv`, `domain_shift_transfer.csv`.
- **Konuşma:** Model ölçümün yerini tutmuyor; bu yüzden ilk öneri Türkiye'de ölçümü genişletmek.

### 11 · Ölçülmeyen nüfus izlenmeli, yatırım son kilometreye kaymalı. (25 sn)
- **Görsel:** yok; üç numaralı öneri kartı (01 Ölçümü genişlet · 02 Yöntemi açıkla · 03 Son kilometreyi hedefle). TR-DDI haritası ek slayt E8'dedir.
- **Öneri (yorum):** (1) kör nokta nüfus payı ({{kf.blindspot_pop_share|pct1}}) SKA 10.2 izleme setine eklensin; (2) resmî izleme Ookla ve NDT'yi birlikte, nüfus ağırlıklı ve güven aralıklı raporlasın; (3) son kilometre adayı illerde yatırım köy erişim ağına kaysın: {{turkey.last_mile_provinces|raw}}.
- **Sınırlar:** örneklem modu (Türkiye ve sekiz komşu); NDT il düzeyinde (ekolojik çıkarım); karo ortalaması tekil test değil.
- **Kapanış satırı:** github.com/silanpehlivan/Global-Rural-Urban-Digital-Divide · sayılar `results/metrics_summary.json` dosyasından · CC BY-NC-SA 4.0
- **YZ Kullanım Beyanı (tek satır):** Kod, hata ayıklama ve metin düzenlemede Claude Code ve ChatGPT kullanıldı; bütün sayılar koddan üretildi ve çıktılarla denetlendi.

## Ek slaytlar (savunma)

### E1 · Kırılma kartı (savunmanın ilk dakikası)
**Soru:** “Bu sonuç en çok hangi varsayım yanlışsa çöker?”
1. **Testsiz kırsal hücreler**, gözlenen özellikleri benzer testli hücrelerle aynı hız dağılımına sahiptir. Uçurumun kapanması için testsizlerin {{kf.sens_tipping_multiplier|1}} kat hızlı olması gerekir; Heckman ρ = {{kf.sel_heckman_rho|2}} (p = {{kf.sel_heckman_p|p}}).
2. **Ölçüm yöntemi:** NDT ile oran {{kf.rq2_ratio_ndt_ecological|2}} [{{kf.rq2_ndt_ratio_ci_low|2}}; {{kf.rq2_ndt_ratio_ci_high|2}}]; aralık 1'i içeriyor.
- **Sınama planı:** BigQuery erişimiyle NDT'yi H3 düzeyinde birleştirmek; testsiz kırsal hücrelerden ölçüm örneklemi almak.

### E2 · Hazır yanıtlar
| Soru | Yanıt |
|---|---|
| Neden nüfus ağırlıklı ortalama? | Soru “bir kişinin yaşadığı hız”dır. Testler kentte yoğunlaştığı için test ağırlıklı oran uçurumu küçük gösterir: {{run.quarters_cross_section.0|raw}} için test ağırlıklı {{rq1.tr[net_type=fixed,year_quarter=2024Q1].naif_test_agirlikli_oran|2}}, nüfus ağırlıklı {{rq1.tr[net_type=fixed,year_quarter=2024Q1].oran|2}}. |
| Neden uzamsal blok bootstrap ve blok CV? | Komşu hücreler birbirine benzer (TR-DDI Moran's I = {{kf.tr_ddi_moran_I|2}}, p = {{kf.tr_ddi_moran_p|p}}); satırı bağımsız saymak aralığı yapay olarak daraltır. Rastgele CV, CNN'in R²'sini {{kf.cnn_spatial_r2|2}} yerine {{kf.cnn_random_r2|2}} gösterir (sızıntı). |
| IPW ve AIPW uçurumu neden büyüttü? | Testsiz kırsal hücreler testlilerden daha seyrek nüfuslu ve daha az yapılaşmış; düzeltme bu hücrelere daha düşük hız atar. Örtüşme zayıf: AIPW'de gözlemlerin {{selection_bias.TR @LATEST@.aipw.trimmed_share|pct1}} kadarı kırpıldı. |
| Ookla ile NDT neden farklı ölçüyor? | Ookla yakın sunucuya çoklu TCP bağlantısıyla hattın tavanını, NDT tek bağlantıyla uçtan uca yolu ölçer. Fark {{kf.rq2_ookla_over_ndt_ratio|2}} kat; uyum sınırları {{kf.rq2_loa_low|2}}–{{kf.rq2_loa_high|2}} kat. |
| CC BY-NC-SA 4.0 neyi gerektiriyor? | Atıf (Ookla'nın önerdiği cümle), ticari olmayan kullanım ve türetilmiş ürünlerin aynı lisansla paylaşımı. `license_guard` son pipeline koşusunda {{license_audit.files|int}} dosyada {{license_audit.unstamped|int}} damgasız dosya buldu. |

### E3 · Veri, sunum anında kovadan doğrulanabilir
- **Akış kartları:** Canlı kova → Sürüm / bölüm → Dönüşüm kaydı → Sunum çıktısı · kimlik bilgisi yok · uydurma sayı yok · izlenebilir veri soyağacı
- `s3://ookla-open-data` anonim · çeyrek sabit: {{run.quarters_cross_section.1|raw}} · predicate push-down · {{data.n_datasets|raw}} veri seti, {{data.n_live_fetches|raw}} canlı çekim · ETag/SHA-256 ile `data_manifest.json` · Streamlit → *Canlı S3 ve Soyağacı*

### E4 · Destede yok
- İçeriği (akış kartları ve nüfus ağırlıklı ortalama formülü) ana slayt 3'e taşındı; diğer ek slaytların numaraları değişmesin diye E4 numarası boş bırakıldı.

### E5 · Geride kalan iller hızlı büyüyor ama iller arası fark açılıyor
- **Görsel:** `22_yakinsama_sigma_beta.png`
- **Metin:** β = {{panel.beta_convergence_tr_fixed.kirsal.beta|3}} (p = {{panel.beta_convergence_tr_fixed.kirsal.p_value|p}}): β-yakınsama · iller arası dağılım eğilimi yılda {{panel.sigma_convergence_tr_fixed.kirsal.slope_per_year|3}} (p {{panel.sigma_convergence_tr_fixed.kirsal.p_value|p}}): σ-ıraksama
- **Etiket:** il düzeyi kırsal hız · σ: 81 il · β: {{panel.beta_convergence_tr_fixed.kirsal.start|raw}} ve {{panel.beta_convergence_tr_fixed.kirsal.end|raw}}'te verisi olan {{panel.beta_convergence_tr_fixed.kirsal.n|raw}} il.

### E6 · Aynı ekolojik yöntemle Ookla {{kf.rq2_ratio_ookla_ecological|2}}, NDT {{kf.rq2_ratio_ndt_ecological|2}}; aralıklar örtüşüyor
- **Büyük sayılar:** Ookla kır/kent oranı **{{kf.rq2_ratio_ookla_ecological|2}}** (%95 GA [{{kf.rq2_ookla_ratio_ci_low|2}}; {{kf.rq2_ookla_ratio_ci_high|2}}]) · M-Lab NDT kır/kent oranı **{{kf.rq2_ratio_ndt_ecological|2}}** (%95 GA [{{kf.rq2_ndt_ratio_ci_low|2}}; {{kf.rq2_ndt_ratio_ci_high|2}}])
- **Etiket:** il düzeyi, ekolojik (Goodman) regresyon, {{run.join_quarter|raw}}; bağımsız birim: il. Karo düzeyi {{kf.rq1_tr_fixed_ratio_latest|2}} ile karıştırılmamalı.
- **Bland-Altman:** {{kf.rq2_n_provinces|raw}} il · ortalama oran {{kf.rq2_ookla_over_ndt_ratio|2}} [{{kf.rq2_ba_ci_low|2}}; {{kf.rq2_ba_ci_high|2}}] · uyum sınırları {{kf.rq2_loa_low|2}}–{{kf.rq2_loa_high|2}} · orantısal yanlılık p = {{kf.rq2_prop_bias_p|p}} · KS D = {{kf.rq2_ks_d_tr|2}}

### E7 · {{kf.blindspot_population|m1}} milyon kişi hiç ölçülmüyor
- **Görsel:** `16_kor_nokta_cnn.png` (tam genişlik)
- **Metin:** Nüfusun {{kf.blindspot_pop_share|pct1}} kadarı testsiz hücrelerde. CNN uzamsal blok CV R² {{kf.cnn_spatial_r2|2}} (rastgele CV {{kf.cnn_random_r2|2}}: sızıntı). Aynı uzamsal bölmede MLlib ile kıyası ana slayt 10'dadır. Tahminler ölçümün yerine geçmez.

### E8 · TR-DDI son kilometre darboğazını görünür kılıyor
- **Görsel:** `12_tr_ddi_haritasi.png`
- **Metin:** Moran's I = {{kf.tr_ddi_moran_I|2}} (p = {{kf.tr_ddi_moran_p|p}}): mekânsal kümelenme · son kilometre adayları: {{turkey.last_mile_provinces|raw}}

### E9 · Demo yedeği: dört düzeltme yöntemi de uçurumu kapatmıyor
- **Görsel:** `08_secim_yanliligi_duzeltme.png`
- **Metin:** Kır/kent oranı (hücre düzeyi, geometrik ortalama): naif {{kf.sel_naive_ratio|2}} · nüfus ağırlıklı {{csv:selection_bias_TR_@LATEST@.csv[yontem=Nüfus ağırlıklı (testli hücreler)].oran_kirsal_kentsel|2}} · IPW {{kf.sel_ipw_ratio|2}} · AIPW {{kf.sel_aipw_ratio|2}} · Heckman {{kf.sel_heckman_ratio|2}} (ρ = {{kf.sel_heckman_rho|2}}, p = {{kf.sel_heckman_p|p}}). Hayal kırıklığı β = {{kf.frustration_beta|3}}: beklenenden hızlı hücrelerde daha çok test yapılıyor.

### E10 · Test yapanlar rastgele seçilmiyor (bağlam)
- **Metin:** Hız verisi kullanıcının başlattığı testlerden gelir; testi kimin yaptığı rastgele değildir. SKA 9.c ve 10.2 için ölçüm erişimi ile dijital eşitsizlik aynı çerçevede okunmalıdır.

### E11 · İki soru ve bir çürütme testi araştırmayı yönlendiriyor
- **AS-1:** Kırsal ve kentsel bölgeler arasındaki internet hız uçurumu ülkelere göre nasıl değişiyor? Zaman içinde daralıyor mu?
- **AS-2:** Kullanıcının başlattığı testler (Ookla) ile farklı yöntemli M-Lab NDT aynı sonucu veriyor mu?
- **Çürütme:** Seçim yanlılığı düzeltildiğinde ana sonuç ayakta kalıyor mu?

## Kapanış sayfası (son sayfa)
- **Yeri:** destenin son sayfası, ek slaytların (E1–E11) arkasında.
- **Metin:** “Teşekkürler” · altında “Sorularınız varsa alabilirim.”
- **Altta küçük harfle:** Şilan Pehlivan · 23080410017 · BMU1417 Büyük Veri ve Açık Veri Analitiği · Aralık 2026
- **Tasarım:** slayt 1 ile aynı koyu zemin, sağda aynı yeşil ve mavi çizgiler; ana slayt sayısına ve 7 dakikalık süreye girmez.
- **Konuşmacı notu:** teşekkür et ve soruları al; savunma E1 kırılma kartıyla başlar (1 dakika), sonra sorular gelir (4 dakika); soruya göre ilgili ek slayt açılır.

## Demo ve prova kontrol listesi
- [ ] Sunumdan önce `streamlit run app/dashboard.py` açık; panel internet olmadan da açılıyor (yalnız *Canlı S3* sekmesi ağ ister).
- [ ] Yedek PNG'ler (`08`, `17`, `26`) sunum klasöründe; istenirse provada demonun ekran kaydı da alınır (depoda hazır bir kayıt yoktur).
- [ ] Provada süre ölçüldü: 7:00 (slayt başına süre yukarıdaki tabloda).
- [ ] Beş saniye testi yapıldı (slayt 1).
- [ ] Kırsal turuncu, kentsel mavi, M-Lab su yeşili; her veri slaytında kaynak ve lisans notu; her oranın altında düzey ve yöntem etiketi.

<!-- grudd_license: CC BY-NC-SA 4.0 -->
---
*Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: CC BY-NC-SA 4.0 - ticari olmayan, aynı lisansla paylaşım*
