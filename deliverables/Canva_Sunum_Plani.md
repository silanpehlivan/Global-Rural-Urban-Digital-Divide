# Canva Sunum Planı (K4) — İnternet Hızında Kırsal-Kentsel Uçurum

**Biçim:** 11 ana slayt ve bir kapanış sayfası · 7 dakika sunum ve demo + 5 dakika savunma (1 dakika kırılma kartı, 4 dakika soru) · 16:9 · ek slaytlar yalnız savunmada açılır.
**Görseller:** `deliverables/canva_assets/` (300 DPI PNG). **Sayılar:** tamamı `results/metrics_summary.json` dosyasından otomatik doldurulmuştur (koşu commit'i `7c4b4df`); slayta elle sayı yazılmaz, bu plandan kopyalanır.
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
| Terim ve yazım | “seçim yanlılığı” (“seçilim” değil); “yılda %−8,2”; “3,28 katı” (“×3,28 katı” değil); “son kilometre”; “SKA 9.c ve 10.2” |

## Zaman bütçesi

| # | Süre | Birikimli | Başlık (bulgu cümlesi) | Grafik |
|---|---|---|---|---|
| 1 | 30 sn | 0:30 | Türkiye'de kırsal internet kentin üçte biri hızında ve uçurum açılıyor. | `01_bolge_h3_sabit_hiz.png` (küçük) |
| 2 | 30 sn | 1:00 | Kimin hız testi yaptığı rastgele değil: kırsal hücrelerin yalnız %9,7 kadarı testli. | `09_propensity_dagilimi.png` |
| 3 | 30 sn | 1:30 | 269.748 karo ve 3,6 milyon test nüfusla ağırlıklandırılıp kır ve kent olarak ayrıldı. | `01_bolge_h3_sabit_hiz.png` |
| 4 | 45 sn | 2:15 | Hat tek komutla çalışıyor; 20 kalite kuralı ve hata enjeksiyonu veriyi güvenceye alıyor. | `00_sistem_mimarisi.png` |
| 5 | 45 sn | 3:00 | Spark işi 2,5 kat hızlandı; tek makinede DuckDB ve pandas yine de daha hızlı. | `31_spark_iyilestirme.png`, `30_olcek_merdiveni.png` |
| 6 | 45 sn | 3:45 | Türkiye'de kırsal hız kentin 0,31 katı; karşılaştırılabilen dört komşunun hepsinden düşük. | `03_ulke_kir_kent_ucurumu_fixed.png` |
| 7 | 30 sn | 4:15 | Uçurum 2019'dan beri açılıyor: oran 0,52 düzeyinden 0,31 düzeyine indi. | `20_panel_kir_kent_orani.png` |
| 8 | 75 sn | 5:30 | Testsiz kırsal hücreler 11,1 kat hızlı olmadıkça uçurum kapanmıyor. | canlı demo; slaytta `17_duyarlilik_analizi.png`, yedek E9 |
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
| Ne kadar | Oran **0,31** · kırsal 61, kentsel 199 Mbps (2026Q3) | bulgu |
| Ne kadar emin | %95 GA [0,28; 0,36] (bağımsız birim: H3-r4 bloğu) | bulgu |
| Ne yapmalı | **Öneri:** ölçülmeyen nüfus payı izlensin; resmî izleme Ookla ve NDT'yi birlikte, nüfus ağırlıklı ve güven aralıklı raporlasın; yatırım son kilometreye kaysın. | öneri |

- **Görsel:** `01_bolge_h3_sabit_hiz.png` (sağda küçük; bölgede H3-r7 hücrelerinde nüfus ağırlıklı sabit hız).
- **Oran etiketi:** karo düzeyi, nüfus ağırlıklı, Empirical Bayes ile büzülmüş; GA: H3-r4 blokları üzerinde uzamsal küme bootstrap.
- **Altta küçük harfle:** Şilan Pehlivan · 23080410017 · BMU1417 Büyük Veri ve Açık Veri Analitiği · Aralık 2026
- **Beş saniye testi:** slaytı birine 5 saniye göster; kime, ne ve ne kadar parçalarını tekrar edebilmeli.

### 2 · Kimin hız testi yaptığı rastgele değil: kırsal hücrelerin yalnız %9,7 kadarı testli. (30 sn)
- **Görsel:** `09_propensity_dagilimi.png`
- **Metin:** Testli hücre payı kırsalda %9,7, kentte %80,2. **25,1 milyon kişi (%30,6)** hiç sabit test olmayan hücrelerde yaşıyor (SKA 10.2 kapsama sorunu).
- **Etiket:** testli hücre payı H3-r7, kör nokta nüfusu H3-r8 hücre düzeyinde; Türkiye, sabit ağ, 2026Q3.
- **Konuşma:** “Kırsalda internet yavaş” yargısı kendi kendine seçilmiş testlere dayanır; bu yüzden önce kimin ölçüldüğünü ölçtük.

### 3 · 269.748 karo ve 3,6 milyon test nüfusla ağırlıklandırılıp kır ve kent olarak ayrıldı. (30 sn)
- **Görsel:** `01_bolge_h3_sabit_hiz.png`
- **Akış (tek satır):** Ookla karoları `s3://ookla-open-data` kovasından anonim ve push-down ile → M-Lab NDT → WorldPop nüfusu → DEGURBA kır/kent → Uber H3 r7/r8 → 31 çeyreklik panel (2019Q1–2026Q3).
- **Akış kartları ve formül:** Ookla quadkey → H3 r7/r8 → WorldPop nüfus ağırlığı → DEGURBA kır/kent → Empirical Bayes büzülmesi · V̄ = Σ Pᵢ·ṽᵢ / Σ Pᵢ (eski E4'ün içeriği bu slayta taşındı).
- **Metin:** 78 veri seti, 36 canlı çekim; her biri ETag/SHA-256 ile `results/data_manifest.json` dosyasında.
- **Kapsam notu (küçük):** örneklem modu: Türkiye ve sekiz komşunun sınır kutusu; küresel sonuç yok.

### 4 · Hat tek komutla çalışıyor; 20 kalite kuralı ve hata enjeksiyonu veriyi güvenceye alıyor. (45 sn)
- **Görsel:** `00_sistem_mimarisi.png` (tam genişlik).
- **Metin:** Kalite kapısı 3.858.348 satırı 15 hata ve 5 uyarı kuralıyla denetledi; karantina oranı %0,0. Enjekte edilen 1.800 hatalı satırın 1.800'ü beklenen kuralla yakalandı, yanlış alarm 0; şema kayması durduruldu, iki kez başarısız olan S3 okuması 3. denemede kurtarıldı. Bronz ve gümüş katman Delta Lake tablosu: Gümüş tabloya MERGE ile yeniden yükleme 0 satır ekledi, 0 satır güncelledi, yeni sürüm yazmadı.
- **Etiket:** tek komut `make all`; mühendislik kanıtları `python -m src.engineering` · `outputs/tables/quality_rules.csv`, `fault_injection.csv`, `delta_lakehouse.csv`.
- **Konuşma:** Kaynak temiz olduğu için kapının çalıştığını hata enjekte ederek kanıtladık.

### 5 · Spark işi 2,5 kat hızlandı; tek makinede DuckDB ve pandas yine de daha hızlı. (45 sn)
- **Görsel:** `31_spark_iyilestirme.png` (sol) ve `30_olcek_merdiveni.png` (sağ); savunmada Spark UI planları için `33_spark_ui_once_sonra.png`.
- **Metin:** 3.858.348 karo satırı (bütün çeyrekler), 5 tekrarın medyanı: A (satır UDF, 200 bölüm) 36,9 sn → D (pandas_udf, H3 yalnız ayrık karolarda, yayın birleştirmesi) 15,0 sn. Ölçek merdiveni: %1 veride en hızlı pandas, %100 veride DuckDB (2,6 sn); Spark'ın süresi %1'den %100'e 5,7 kat, DuckDB'ninki 12,2 kat artıyor.
- **Etiket:** 12th Gen Intel(R) Core(TM) i5-12500H · 16 mantıksal çekirdek · 31,7 GiB · Spark 4.2.0 `local[*]` · `outputs/tables/spark_optimization.csv`, `scale_ladder.csv`.
- **Konuşma:** Kazanç Python işçilerine giden işi azaltmaktan geliyor; bölüm sayısını azaltmak ve AQE (C) B'ye göre kazanç getirmedi (30,9 sn). Spark'ın avantajı süresinin veriyle daha yavaş artması.

### 6 · Türkiye'de kırsal hız kentin 0,31 katı; karşılaştırılabilen dört komşunun hepsinden düşük. (45 sn)
- **Görsel:** `03_ulke_kir_kent_ucurumu_fixed.png`
- **Büyük sayı:** 0,31 [0,28; 0,36] · kırsal 61 / kentsel 199 Mbps
- **Komşular:** Ermenistan 0,41 · Yunanistan 0,51 · Gürcistan 0,72 · Irak 0,79
- **Etiket (oranın altında):** karo düzeyi, nüfus ağırlıklı, EB; GA: H3-r4 blokları üzerinde uzamsal küme bootstrap. Yalnız her sınıfta en az 50 nüfuslu karo ve 5 blok olan komşular gösterilir.

### 7 · Uçurum 2019'dan beri açılıyor: oran 0,52 düzeyinden 0,31 düzeyine indi. (30 sn)
- **Görsel:** `20_panel_kir_kent_orani.png`
- **Metin:** Oranın eğilimi yılda **%−8,2** (p < 0,001). Kırsal hız yılda %27,9, kentsel hız yılda %37,0 büyüyor: kent daha hızlı büyüdüğü için mutlak iyileşme göreli uçurumu kapatmıyor.
- **Etiket:** ülke düzeyi, nüfus ağırlıklı, 31 çeyrek; eğilim log(oran) üzerine HAC (Newey-West) regresyonu.

### 8 · Testsiz kırsal hücreler 11,1 kat hızlı olmadıkça uçurum kapanmıyor. (75 sn, canlı demo)
- **Tek soru:** “Testsiz kırsal hücreler ne kadar hızlı olsaydı uçurum kapanırdı?”
- **Demo yolu:** Streamlit → *Seçim Yanlılığı Laboratuvarı* → δ kaydırıcısını oran 1'e ulaşana kadar sağa çek → yanıt: **11,1 kat**.
- **Ekrandaki oranlar:** naif 0,25 · IPW 0,22 · AIPW 0,20 · Heckman 0,25
- **Etiket:** hücre düzeyi, geometrik ortalama; slayt 6'daki 0,31 ile aynı ölçekte değil.
- **Görsel:** `17_duyarlilik_analizi.png` (δ ve ρ duyarlılığı).
- **Yedek (demo açılmazsa):** bu slayttaki grafik, ek slayt E9 (`08_secim_yanliligi_duzeltme.png`) ve panelin açılış ekranı için `26_streamlit_inceleme_paneli.png`.

### 9 · Uçurumun büyüklüğü ölçüm yöntemine bağlı: NDT ile aralık 1'i içeriyor. (30 sn)
- **Görsel:** `06_bland_altman_iller.png`
- **Metin:** Ookla il medyanları NDT'nin 3,28 katı (73 il). Aynı ekolojik yöntemle kır/kent oranı Ookla'da **0,36** [0,21; 0,60], NDT'de **0,79** [0,49; 1,35]; aralıklar örtüşüyor ve NDT'nin aralığı 1'i içeriyor.
- **Etiket:** il düzeyi, ekolojik (Goodman) regresyon, 2024Q1; bağımsız birim: il.

### 10 · Derin öğrenme ağaç modellerini geçmedi; komşu ülke verisi Türkiye'nin kör noktalarını tahmin etmeye yetmiyor. (35 sn)
- **Görsel:** `32_dl_mllib_ve_alan_kaymasi.png`
- **Metin:** Aynı uzamsal bölmede (35.497 Türkiye H3-r8 hücresi, log hız) R²: CNN 0,27, MLlib GBT 0,26, rastgele orman 0,28; CNN − GBT farkı 0,006 [−0,003; 0,015] sıfırı içeriyor. Türkiye'de R², Türkiye verisiyle (blok CV) 0,242, yalnız komşu ülkelerde eğitilen modelle 0,047; önem ağırlıklandırması düzeltmiyor (R² 0,011).
- **Etiket:** %95 GA: 474 H3-r4 bloğu üzerinde 1.000 tekrarlı blok bootstrap · `outputs/tables/dl_vs_mllib_same_split.csv`, `domain_shift_transfer.csv`.
- **Konuşma:** Model ölçümün yerini tutmuyor; bu yüzden ilk öneri Türkiye'de ölçümü genişletmek.

### 11 · Ölçülmeyen nüfus izlenmeli, yatırım son kilometreye kaymalı. (25 sn)
- **Görsel:** yok; üç numaralı öneri kartı (01 Ölçümü genişlet · 02 Yöntemi açıkla · 03 Son kilometreyi hedefle). TR-DDI haritası ek slayt E8'dedir.
- **Öneri (yorum):** (1) kör nokta nüfus payı (%30,6) SKA 10.2 izleme setine eklensin; (2) resmî izleme Ookla ve NDT'yi birlikte, nüfus ağırlıklı ve güven aralıklı raporlasın; (3) son kilometre adayı illerde yatırım köy erişim ağına kaysın: Artvin, Çanakkale, Erzincan, Kars, Niğde, Tunceli, Yozgat, Bayburt, Kırıkkale, Ardahan.
- **Sınırlar:** örneklem modu (Türkiye ve sekiz komşu); NDT il düzeyinde (ekolojik çıkarım); karo ortalaması tekil test değil.
- **Kapanış satırı:** github.com/silanpehlivan/Global-Rural-Urban-Digital-Divide · sayılar `results/metrics_summary.json` dosyasından · CC BY-NC-SA 4.0
- **YZ Kullanım Beyanı (tek satır):** Kod, hata ayıklama ve metin düzenlemede Claude Code ve ChatGPT kullanıldı; bütün sayılar koddan üretildi ve çıktılarla denetlendi.

## Ek slaytlar (savunma)

### E1 · Kırılma kartı (savunmanın ilk dakikası)
**Soru:** “Bu sonuç en çok hangi varsayım yanlışsa çöker?”
1. **Testsiz kırsal hücreler**, gözlenen özellikleri benzer testli hücrelerle aynı hız dağılımına sahiptir. Uçurumun kapanması için testsizlerin 11,1 kat hızlı olması gerekir; Heckman ρ = 0,03 (p = 0,520).
2. **Ölçüm yöntemi:** NDT ile oran 0,79 [0,49; 1,35]; aralık 1'i içeriyor.
- **Sınama planı:** BigQuery erişimiyle NDT'yi H3 düzeyinde birleştirmek; testsiz kırsal hücrelerden ölçüm örneklemi almak.

### E2 · Hazır yanıtlar
| Soru | Yanıt |
|---|---|
| Neden nüfus ağırlıklı ortalama? | Soru “bir kişinin yaşadığı hız”dır. Testler kentte yoğunlaştığı için test ağırlıklı oran uçurumu küçük gösterir: 2024Q1 için test ağırlıklı 0,42, nüfus ağırlıklı 0,36. |
| Neden uzamsal blok bootstrap ve blok CV? | Komşu hücreler birbirine benzer (TR-DDI Moran's I = 0,14, p = 0,034); satırı bağımsız saymak aralığı yapay olarak daraltır. Rastgele CV, CNN'in R²'sini 0,27 yerine 0,31 gösterir (sızıntı). |
| IPW ve AIPW uçurumu neden büyüttü? | Testsiz kırsal hücreler testlilerden daha seyrek nüfuslu ve daha az yapılaşmış; düzeltme bu hücrelere daha düşük hız atar. Örtüşme zayıf: AIPW'de gözlemlerin %32,9 kadarı kırpıldı. |
| Ookla ile NDT neden farklı ölçüyor? | Ookla yakın sunucuya çoklu TCP bağlantısıyla hattın tavanını, NDT tek bağlantıyla uçtan uca yolu ölçer. Fark 3,28 kat; uyum sınırları 1,94–5,55 kat. |
| CC BY-NC-SA 4.0 neyi gerektiriyor? | Atıf (Ookla'nın önerdiği cümle), ticari olmayan kullanım ve türetilmiş ürünlerin aynı lisansla paylaşımı. `license_guard` son pipeline koşusunda 107 dosyada 0 damgasız dosya buldu. |

### E3 · Veri, sunum anında kovadan doğrulanabilir
- **Akış kartları:** Canlı kova → Sürüm / bölüm → Dönüşüm kaydı → Sunum çıktısı · kimlik bilgisi yok · uydurma sayı yok · izlenebilir veri soyağacı
- `s3://ookla-open-data` anonim · çeyrek sabit: 2026Q3 · predicate push-down · 78 veri seti, 36 canlı çekim · ETag/SHA-256 ile `data_manifest.json` · Streamlit → *Canlı S3 ve Soyağacı*

### E4 · Destede yok
- İçeriği (akış kartları ve nüfus ağırlıklı ortalama formülü) ana slayt 3'e taşındı; diğer ek slaytların numaraları değişmesin diye E4 numarası boş bırakıldı.

### E5 · Geride kalan iller hızlı büyüyor ama iller arası fark açılıyor
- **Görsel:** `22_yakinsama_sigma_beta.png`
- **Metin:** β = −0,049 (p = 0,035): β-yakınsama · iller arası dağılım eğilimi yılda 0,022 (p < 0,001): σ-ıraksama
- **Etiket:** il düzeyi kırsal hız · σ: 81 il · β: 2019Q1 ve 2026Q3'te verisi olan 80 il.

### E6 · Aynı ekolojik yöntemle Ookla 0,36, NDT 0,79; aralıklar örtüşüyor
- **Büyük sayılar:** Ookla kır/kent oranı **0,36** (%95 GA [0,21; 0,60]) · M-Lab NDT kır/kent oranı **0,79** (%95 GA [0,49; 1,35])
- **Etiket:** il düzeyi, ekolojik (Goodman) regresyon, 2024Q1; bağımsız birim: il. Karo düzeyi 0,31 ile karıştırılmamalı.
- **Bland-Altman:** 73 il · ortalama oran 3,28 [3,08; 3,49] · uyum sınırları 1,94–5,55 · orantısal yanlılık p = 0,997 · KS D = 0,46

### E7 · 25,1 milyon kişi hiç ölçülmüyor
- **Görsel:** `16_kor_nokta_cnn.png` (tam genişlik)
- **Metin:** Nüfusun %30,6 kadarı testsiz hücrelerde. CNN uzamsal blok CV R² 0,27 (rastgele CV 0,31: sızıntı). Aynı uzamsal bölmede MLlib ile kıyası ana slayt 10'dadır. Tahminler ölçümün yerine geçmez.

### E8 · TR-DDI son kilometre darboğazını görünür kılıyor
- **Görsel:** `12_tr_ddi_haritasi.png`
- **Metin:** Moran's I = 0,14 (p = 0,034): mekânsal kümelenme · son kilometre adayları: Artvin, Çanakkale, Erzincan, Kars, Niğde, Tunceli, Yozgat, Bayburt, Kırıkkale, Ardahan

### E9 · Demo yedeği: dört düzeltme yöntemi de uçurumu kapatmıyor
- **Görsel:** `08_secim_yanliligi_duzeltme.png`
- **Metin:** Kır/kent oranı (hücre düzeyi, geometrik ortalama): naif 0,25 · nüfus ağırlıklı 0,21 · IPW 0,22 · AIPW 0,20 · Heckman 0,25 (ρ = 0,03, p = 0,520). Hayal kırıklığı β = 0,070: beklenenden hızlı hücrelerde daha çok test yapılıyor.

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
