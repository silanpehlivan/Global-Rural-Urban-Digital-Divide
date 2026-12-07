# Canva Sunum Planı — İnternet Hızında Kırsal-Kentsel Uçurum

**Süre:** 15–18 dakika · **Slayt:** 16 · **Format:** 16:9 · **Görseller:** `deliverables/canva_assets/` (300 DPI PNG, sürükle-bırak)
**Sayılar:** tamamı `results/metrics_summary.json` dosyasından otomatik doldurulmuştur (commit `7c4b4df`).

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
- **Alt başlık:** Canlı Ookla S3 × M-Lab NDT × WorldPop × BTK · 2026Q3
- **Görsel:** `01_bolge_h3_sabit_hiz.png` (koyu zemin, %60 opaklık)

### 2 · Neden önemli? (SKA 9.c & 10.2)
- Hız verisi *kullanıcı başlatımlı* testlerden gelir; testi kimin yaptığı rastgele değildir.
- **Not:** Sunumun ana gerilimi: ölçtüğümüz şey uçurum mu, yoksa kimin test ettiği mi?

### 3 · Araştırma soruları
AS-1 ülkelere göre uçurum · AS-2 Ookla vs M-Lab · Çürütme: seçim yanlılığı (turuncu çerçeveli kart)

### 4 · Canlı veri: kimlik bilgisi yok, uydurma yok
- **Başlık:** "Veri, sunum anında kovadan doğrulanabilir"
- **Metin:** `s3://ookla-open-data` anonim · en güncel çeyrek otomatik (2026Q3) · predicate push-down · 78 veri seti, 36 canlı çekim, her biri ETag/SHA-256 ile `data_manifest.json`'da
- **Canlı demo:** Streamlit → *Canlı S3 & Soyağacı* sekmesi → "En güncel çeyreği şimdi sorgula"

### 5 · Yöntem: karodan altıgene, nüfus ağırlığı
- **Formül:** V̄ = Σ Pᵢ·ṽᵢ / Σ Pᵢ · DEGURBA kır/kent · Empirical Bayes
- **Görsel:** `02_belirsizlik_haritasi.png` (küçük, sağda)

### 6 · AS-1: Türkiye'de kırsal hız kentin %31 kadarı
- **Görsel:** `03_ulke_kir_kent_ucurumu_fixed.png`
- **Vurgu:** oran 0,31 (GA 0,28–0,36) · kırsal 61 / kentsel 199 Mbps

### 7 · 2019'dan bugüne: uçurum daralıyor mu?
- **Başlık:** "Iraksama (uçurum açılıyor)"
- **Görsel:** `20_panel_kir_kent_orani.png` + küçük `21_panel_turkiye_hiz.png`
- **Metin:** Türkiye sabit oran eğilimi yılda -8,2 % (p < 0,001) · kırsal büyüme 27,9 %/yıl, kentsel 37,0 %/yıl

### 8 · İller birbirine yaklaşıyor mu? (σ / β-yakınsama)
- **Görsel:** `22_yakinsama_sigma_beta.png`
- **Metin:** β = -0,049 (p = 0,035) — *beta-yakınsama (geride kalan iller daha hızlı büyüyor)*

### 9 · AS-2: İki yöntem, iki farklı gerçek
- **Başlık:** "Ookla, NDT'nin ×3,3 katı ölçüyor"
- **Görsel:** `06_bland_altman_iller.png` + `07_ookla_ndt_dagilim.png`
- **Vurgu:** 73 il · uyum sınırları ×1,94–×5,55 · KS D = 0,46

### 10 · Yöntem uçurumu da değiştiriyor
- **İki büyük sayı:** Ookla kır/kent **0,36** | NDT **0,79** (GA 0,49–1,35)

### 11 · Kırsalın büyük kısmı hiç ölçülmüyor
- **Başlık:** "Testli kırsal hücre payı %9,7 (kent %80,2)"
- **Görsel:** `09_propensity_dagilimi.png`

### 12 · Çürütme motoru: naif → IPW → AIPW → Heckman
- **Görsel:** `08_secim_yanliligi_duzeltme.png`
- **Metin:** oranlar naif 0,25 · IPW 0,22 · AIPW 0,20 · Heckman 0,25 (ρ = 0,03, p = 0,520)
- **Kutu:** "Yavaş olan daha çok test eder" — hayal kırıklığı β = 0,070 (pozitif: hızlı hücreler daha çok test ediyor)

### 13 · Duyarlılık: uçurumu ne kapatırdı?
- **Başlık:** "Testsiz kırsal, benzerlerinden ×11,1 hızlı olmalı ki uçurum kapansın"
- **Görsel:** `17_duyarlilik_analizi.png`
- **Canlı demo:** Streamlit → *Seçim Yanlılığı Laboratuvarı* → δ kaydırıcısı

### 14 · Kör noktalar ve açıklanabilir yapay zekâ
- **Başlık:** "25,1 milyon kişi hiç ölçülmüyor"
- **Görsel:** `16_kor_nokta_cnn.png` (üst) + `19_cnn_saliency_gradcam.png` veya `18_shap_mllib.png` (alt)
- **Metin:** CNN uzamsal blok CV R² 0,27 (rastgele CV 0,31: sızıntı) · SHAP & Grad-CAM modelin neye baktığını gösterir

### 15 · Türkiye köprüsü: TR-DDI ve son kilometre
- **Görsel:** `12_tr_ddi_haritasi.png` + `14_tr_ddi_btk_altyapi.png`
- **Metin:** Moran's I = 0,14 (p = 0,034) · Son-km adayları: Artvin, Çanakkale, Erzincan, Kars, Niğde, Tunceli, Yozgat, Bayburt, Kırıkkale, Ardahan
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
