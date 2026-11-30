# Canva Sunum Planı — İnternet Hızında Kırsal-Kentsel Uçurum

**Süre:** 12–15 dakika · **Slayt:** 14 · **Format:** 16:9 · **Görseller:** `deliverables/canva_assets/` içindeki 300 DPI PNG'ler, Canva'ya sürükle-bırakla eklenir.

## Tasarım rehberi

| Öğe | Değer |
|---|---|
| Arka plan | `#FCFCFB` (açık yüzey), başlık slaytı için koyu `#0D1117` |
| Kentsel (her grafikte aynı) | Mavi `#2A78D6` |
| Kırsal (her grafikte aynı) | Turuncu `#EB6834` |
| M-Lab NDT | Su yeşili `#1BAF7A` |
| Metin | Birincil `#0B0B0B`, ikincil `#52514E` |
| Yazı tipi | Başlık: Inter / Montserrat Bold; gövde: Inter Regular |
| Kural | Slayt başına tek mesaj; başlık bir cümlelik bulgu olsun ("Ookla, NDT'nin 3,3 katı ölçüyor"), konu adı değil |
| Lisans | Her veri slaytının altına küçük not: *Kaynak: Ookla Open Data (CC BY-NC-SA 4.0), M-Lab, WorldPop, BTK* |

## Slayt akışı

### 1 · Başlık
- **Başlık:** İnternet Hızında Kırsal-Kentsel Uçurum
- **Alt başlık:** Dünya & Türkiye · Ookla × M-Lab × WorldPop × BTK
- **Görsel:** `01_bolge_h3_sabit_hiz.png` (koyu arka plan üzerine, %60 opaklık)
- **Konuşmacı notu:** "Kırsalda internet yavaş" cümlesini hepimiz duyduk. Bu cümlenin hangi veriye dayandığını ve o veriye ne kadar güvenebileceğimizi sınadık.

### 2 · Neden önemli? (SKA 9.c & 10.2)
- **Metin:** SKA 9.c, BİT'e evrensel erişim · SKA 10.2, herkesin kapsanması · Hız verisi çoğunlukla *kullanıcı başlatımlı testlerden* gelir.
- **Görsel:** İki SKA ikonu (Canva Elements: "SDG 9", "SDG 10")
- **Not:** Testi kimin yaptığı rastgele değildir. Bu, sunumun ana gerilimi.

### 3 · Araştırma soruları
- AS-1: Uçurum ülkelere göre nasıl değişiyor?
- AS-2: Ookla ile M-Lab NDT aynı sonucu veriyor mu?
- Çürütme: Uçurum, seçim yanlılığından mı ibaret?
- **Tasarım:** Üç numaralı kart; çürütme kartı turuncu çerçeveli.

### 4 · Veri ve büyük veri mimarisi
- **Metin:** 269 748 karo · 3,6 M test · 9 ülke · 2 çeyrek · 81 il BTK · 948 bin H3 hücresi
- **Görsel:** README'deki Mermaid diyagramının ekran görüntüsü (GitHub'da render edilmiş hâli) veya Canva akış diyagramı: S3 → DuckDB/Spark → H3 → Parquet (yıl_çeyrek × ülke) → Modeller
- **Not:** Aynı kod tam modda 62 küresel dosyayı Spark kümesinde işler. Sample modu dizüstünde gerçek veriyle çalışır.

### 5 · Yöntem: Karodan altıgene, nüfus ağırlığı
- **Formül (Canva "Math" öğesi):** V̄ = Σ Pᵢ·ṽᵢ / Σ Pᵢ
- **Metin:** Zoom-16 quadkey → H3 r7/r8 · WorldPop nüfusu · DEGURBA kır/kent
- **Görsel:** `05_turkiye_lorenz.png` (küçük, sağda)
- **Not:** Ham ortalama İstanbul'daki bir test ile köydeki bir testi eşit sayar. Biz insanları sayıyoruz.

### 6 · AS-1: Türkiye bölgenin en derin uçurumuna sahip
- **Başlık:** "Kırsal hız, kentin yalnızca %31'i"
- **Görsel:** `03_ulke_kir_kent_ucurumu_fixed.png` (tam genişlik)
- **Vurgu kutusu:** 2024Q1 → 2026Q3: kent 73 → 199 Mbps, kır 26 → 61 Mbps; oran 0,36 → 0,31
- **Not:** Mutlak hız artıyor, göreli uçurum açılıyor.

### 7 · Az testli karolar: belirsizliği göstermek
- **Başlık:** "Kırsal karoların %89'unda 10'dan az test var"
- **Görsel:** `02_belirsizlik_haritasi.png`
- **Metin:** Empirical Bayes büzülmesi + %95 bootstrap güven aralığı
- **Not:** Etik nokta: tek testli bir köyü "yavaş" diye damgalamıyoruz.

### 8 · AS-2: İki yöntem, iki farklı gerçek
- **Başlık:** "Ookla, NDT'nin 3,3 katı ölçüyor"
- **Görsel:** `06_bland_altman_iller.png` (sol) + `07_ookla_ndt_dagilim.png` (sağ)
- **Vurgu:** 73/73 ilde dağılımlar farklı (KS p < 0,001) · Yunanistan ×1,2, Türkiye ×4,2, Irak ×7,9
- **Not:** Çoklu bağlantı ve yakın sunucu (Ookla), tek bağlantı ve transit yol (NDT) ile karşılaştırıldığında farklı şeyler ölçülüyor.

### 9 · Yöntem uçurumu da değiştiriyor
- **Büyük iki sayı (hero):** Ookla kır/kent **0,36** | NDT kır/kent **0,79** (GA 1'i kapsıyor)
- **Not:** NDT'ye göre kırsal-kentsel fark istatistiksel olarak ayırt edilemiyor. Tek yöntemle politika yapmak risklidir.

### 10 · Çürütme motoru: Seçim yanlılığı
- **Başlık:** "Kırsal hücrelerin %90'ında hiç test yok"
- **Görsel:** `09_propensity_dagilimi.png`
- **Metin:** Testli hücre payı: kır %9,7 · kent %80,3 · AUC 0,89
- **Not:** Kırsal hakkında söylediğimiz her şey, görmediğimiz %90'a yapılan bir genelleme.

### 11 · Naif ve düzeltilmiş tahminler
- **Görsel:** `08_secim_yanliligi_duzeltme.png`
- **Metin:** Heckman 2026Q3: ρ = 0,03 (p = 0,53) · 2024Q1: ρ = 0,12 (p = 0,014), uçurum %71 → %66
- **Kutu (turuncu):** "Yavaş olan daha çok test eder" desteklenmedi; hızlı hücreler daha çok test ediyor.
- **Sonuç cümlesi:** Uçurum gerçek, ama tek bir sayı olarak güvenilmez.

### 12 · Kör noktalar: CNN ile tahmin
- **Başlık:** "25 milyon kişi hiç ölçülmüyor"
- **Görsel:** `16_kor_nokta_cnn.png`
- **Metin:** Spatial Block CV R² 0,27 (rastgele CV 0,31, sızıntı) · Kırsal kör nokta tahmini medyan 25 Mbps
- **Ek görsel (isteğe bağlı):** `11_model_dogrulama.png`

### 13 · Türkiye köprüsü: TR-DDI ve son kilometre
- **Görsel:** `12_tr_ddi_haritasi.png` (üst) + `14_tr_ddi_btk_altyapi.png` (alt, küçük)
- **Metin:** BTK fiber/100 kişi ile ρ = −0,45 · Moran's I = 0,14 (p = 0,034) · Son-km adayları: Kars, Ardahan, Tunceli, Bayburt, Artvin…
- **Not:** Altyapı il merkezine gelmiş, köye gelmemiş. Kişi başı fiber km uçurumla ilişkisiz.
- **Canlı demo (isteğe bağlı):** `outputs/maps/turkiye_dijital_ucurum_panosu.html`

### 14 · Sonuç ve politika önerileri
1. Uçurum gerçek ve Türkiye'de en derin.
2. Ölçüm yöntemini ve seçimi birlikte raporla.
3. Hedef ortalama hız değil; **kırsal nüfus ağırlıklı hız + kör nokta payı** olmalı.
4. Son-km illerinde yatırım köy erişim ağına; bakırdan fibere geçiş.
- **Kapanış:** GitHub QR kodu (Canva "QR code" uygulaması) + lisans notu: CC BY-NC-SA 4.0

## Kontrol listesi
- [ ] Her grafikte kırsal = turuncu, kentsel = mavi
- [ ] Her veri slaytında kaynak ve lisans notu
- [ ] Sayılar `outputs/metrics_sample.json` ile tutarlı
- [ ] Slayt 9 ve 11 sunumun ana mesajı; en çok zaman bunlara ayrılmalı

<!-- grudd_license: CC BY-NC-SA 4.0 -->
---
*Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: CC BY-NC-SA 4.0 - ticari olmayan, aynı lisansla paylaşım*
