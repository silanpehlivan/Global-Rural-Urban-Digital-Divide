# Canva Sunum Planı — İnternet Hızında Kırsal-Kentsel Uçurum

**Süre:** 15–18 dakika · **Slayt:** 16 · **Format:** 16:9 · **Görseller:** `deliverables/canva_assets/` (300 DPI PNG, sürükle-bırak)
**Sayılar:** tamamı `results/metrics_summary.json` dosyasından otomatik doldurulmuştur (commit `{{run.git_commit|raw}}`).

## Tasarım rehberi

| Öğe | Değer |
|---|---|
| Arka plan | `#FCFCFB`; başlık ve bölüm slaytları koyu `#0D1117` |
| Kentsel / Kırsal / M-Lab | Mavi `#2A78D6` / Turuncu `#EB6834` / Su yeşili `#1BAF7A` (her grafikte aynı) |
| Metin | `#0B0B0B` birincil, `#52514E` ikincil |
| Yazı tipi | Başlık Inter/Montserrat Bold, gövde Inter Regular |
| Kural | Başlık = bulgu cümlesi (konu adı değil); slayt başına tek mesaj |
| Lisans notu | Her veri slaytının altında: *Kaynak: Ookla Open Data (CC BY-NC-SA 4.0), M-Lab, WorldPop, BTK* |

## Slayt akışı

### 1 · Başlık
- **Başlık:** İnternet Hızında Kırsal-Kentsel Uçurum — Dünya & Türkiye
- **Alt başlık:** Canlı Ookla S3 × M-Lab NDT × WorldPop × BTK · {{run.quarters_cross_section.1|raw}}
- **Görsel:** `01_bolge_h3_sabit_hiz.png` (koyu zemin, %60 opaklık)

### 2 · Neden önemli? (SKA 9.c & 10.2)
- Hız verisi *kullanıcı başlatımlı* testlerden gelir; testi kimin yaptığı rastgele değildir.
- **Not:** Sunumun ana gerilimi: ölçtüğümüz şey uçurum mu, yoksa kimin test ettiği mi?

### 3 · Araştırma soruları
AS-1 ülkelere göre uçurum · AS-2 Ookla vs M-Lab · Çürütme: seçim yanlılığı (turuncu çerçeveli kart)

### 4 · Canlı veri: kimlik bilgisi yok, uydurma yok
- **Başlık:** "Veri, sunum anında kovadan doğrulanabilir"
- **Metin:** `s3://ookla-open-data` anonim · en güncel çeyrek otomatik ({{run.quarters_cross_section.1|raw}}) · predicate push-down · {{data.n_datasets|raw}} veri seti, {{data.n_live_fetches|raw}} canlı çekim, her biri ETag/SHA-256 ile `data_manifest.json`'da
- **Canlı demo:** Streamlit → *Canlı S3 & Soyağacı* sekmesi → "En güncel çeyreği şimdi sorgula"

### 5 · Yöntem: karodan altıgene, nüfus ağırlığı
- **Formül:** V̄ = Σ Pᵢ·ṽᵢ / Σ Pᵢ · DEGURBA kır/kent · Empirical Bayes
- **Görsel:** `02_belirsizlik_haritasi.png` (küçük, sağda)

### 6 · AS-1: Türkiye'de kırsal hız kentin {{kf.rq1_tr_fixed_ratio_latest|pct0}} kadarı
- **Görsel:** `03_ulke_kir_kent_ucurumu_fixed.png`
- **Vurgu:** oran {{kf.rq1_tr_fixed_ratio_latest|2}} (GA {{kf.rq1_tr_fixed_ratio_ci_low|2}}–{{kf.rq1_tr_fixed_ratio_ci_high|2}}) · kırsal {{kf.rq1_tr_fixed_rural_mbps_latest|0}} / kentsel {{kf.rq1_tr_fixed_urban_mbps_latest|0}} Mbps

### 7 · 2019'dan bugüne: uçurum daralıyor mu?
- **Başlık:** "{{panel.convergence[country_code=TR,net_type=fixed].verdict|raw}}"
- **Görsel:** `20_panel_kir_kent_orani.png` + küçük `21_panel_turkiye_hiz.png`
- **Metin:** Türkiye sabit oran eğilimi yılda {{kf.panel_tr_fixed_ratio_trend_pct_yr|1}} % (p = {{kf.panel_tr_fixed_trend_p|p}}) · kırsal büyüme {{kf.panel_tr_fixed_rural_cagr_pct|1}} %/yıl, kentsel {{kf.panel_tr_fixed_urban_cagr_pct|1}} %/yıl

### 8 · İller birbirine yaklaşıyor mu? (σ / β-yakınsama)
- **Görsel:** `22_yakinsama_sigma_beta.png`
- **Metin:** β = {{panel.beta_convergence_tr_fixed.kirsal.beta|3}} (p = {{panel.beta_convergence_tr_fixed.kirsal.p_value|p}}) — *{{panel.beta_convergence_tr_fixed.kirsal.verdict|raw}}*

### 9 · AS-2: İki yöntem, iki farklı gerçek
- **Başlık:** "Ookla, NDT'nin {{kf.rq2_ookla_over_ndt_ratio|x1}} katı ölçüyor"
- **Görsel:** `06_bland_altman_iller.png` + `07_ookla_ndt_dagilim.png`
- **Vurgu:** {{kf.rq2_n_provinces|raw}} il · uyum sınırları {{kf.rq2_loa_low|x2}}–{{kf.rq2_loa_high|x2}} · KS D = {{kf.rq2_ks_d_tr|2}}

### 10 · Yöntem uçurumu da değiştiriyor
- **İki büyük sayı:** Ookla kır/kent **{{kf.rq2_ratio_ookla_ecological|2}}** | NDT **{{kf.rq2_ratio_ndt_ecological|2}}** (GA {{kf.rq2_ndt_ratio_ci_low|2}}–{{kf.rq2_ndt_ratio_ci_high|2}})

### 11 · Kırsalın büyük kısmı hiç ölçülmüyor
- **Başlık:** "Testli kırsal hücre payı {{kf.sel_observed_share_rural|pct1}} (kent {{kf.sel_observed_share_urban|pct1}})"
- **Görsel:** `09_propensity_dagilimi.png`

### 12 · Çürütme motoru: naif → IPW → AIPW → Heckman
- **Görsel:** `08_secim_yanliligi_duzeltme.png`
- **Metin:** oranlar naif {{kf.sel_naive_ratio|2}} · IPW {{kf.sel_ipw_ratio|2}} · AIPW {{kf.sel_aipw_ratio|2}} · Heckman {{kf.sel_heckman_ratio|2}} (ρ = {{kf.sel_heckman_rho|2}}, p = {{kf.sel_heckman_p|p}})
- **Kutu:** "Yavaş olan daha çok test eder" — hayal kırıklığı β = {{kf.frustration_beta|3}} (pozitif: hızlı hücreler daha çok test ediyor)

### 13 · Duyarlılık: uçurumu ne kapatırdı?
- **Başlık:** "Testsiz kırsal, benzerlerinden {{kf.sens_tipping_multiplier|x1}} hızlı olmalı ki uçurum kapansın"
- **Görsel:** `17_duyarlilik_analizi.png`
- **Canlı demo:** Streamlit → *Seçim Yanlılığı Laboratuvarı* → δ kaydırıcısı

### 14 · Kör noktalar ve açıklanabilir yapay zekâ
- **Başlık:** "{{kf.blindspot_population|m1}} milyon kişi hiç ölçülmüyor"
- **Görsel:** `16_kor_nokta_cnn.png` (üst) + `19_cnn_saliency_gradcam.png` veya `18_shap_mllib.png` (alt)
- **Metin:** CNN uzamsal blok CV R² {{kf.cnn_spatial_r2|2}} (rastgele CV {{kf.cnn_random_r2|2}}: sızıntı) · SHAP & Grad-CAM modelin neye baktığını gösterir

### 15 · Türkiye köprüsü: TR-DDI ve son kilometre
- **Görsel:** `12_tr_ddi_haritasi.png` + `14_tr_ddi_btk_altyapi.png`
- **Metin:** Moran's I = {{kf.tr_ddi_moran_I|2}} (p = {{kf.tr_ddi_moran_p|p}}) · Son-km adayları: {{turkey.last_mile_provinces|raw}}
- **Canlı demo:** Streamlit → *Türkiye Köprüsü* (harita değişkeni seçimi)

### 16 · Sonuç ve politika önerileri
1. Uçurum gerçek ve seçim düzeltmesine dayanıklı; büyüklüğü yönteme bağlı.
2. Resmî izleme Ookla + NDT'yi birlikte ve nüfus ağırlıklı raporlamalı; kör nokta payı ayrı gösterge olmalı.
3. Son-km illerinde yatırım köy erişim ağına; bakırdan fibere geçiş.
- **Kapanış:** GitHub QR + "Tüm sayılar `results/metrics_summary.json`'dan" + CC BY-NC-SA 4.0

## Kontrol listesi
- [ ] Kırsal = turuncu, kentsel = mavi her grafikte
- [ ] Her veri slaytında kaynak ve lisans notu
- [ ] Canlı demo için `streamlit run app/dashboard.py` sunumdan önce açık
- [ ] Slayt 12–13 ana mesaj; en çok zaman burada

<!-- grudd_license: CC BY-NC-SA 4.0 -->
---
*Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: CC BY-NC-SA 4.0 - ticari olmayan, aynı lisansla paylaşım*
