# Proje Planı, Risk Kaydı ve KVKK Ön Değerlendirmesi

> Proje 92, “İnternet Hızında Kırsal-Kentsel Uçurum” · BMU1417 Büyük Veri ve Açık Veri Analitiği · Şilan Pehlivan, 23080410017
>
> Bu belge Ek C'deki 1d görevinin (plan, risk ve KVKK ön riski) kanıtıdır. K1 aşamasına ait ayrı bir plan belgesi depoda bulunmadığından 16.12.2026'da yazılmıştır. Planlanan tarihler dersin kilometre taşlarıdır; gerçekleşen tarihler depo geçmişinden (`git log`, Türkiye saati) ve deney günlüğünden (`results/experiment_log.jsonl`, UTC) alınmıştır. Sayılar şablonla `results/` dosyalarından doldurulur (`python scripts/build_deliverables.py`). Araştırma soruları ve sayısal başarı ölçütleri [`ONERI_HEILMEIER.md`](ONERI_HEILMEIER.md) dosyasındadır.

## 1. Kilometre taşları

| Kilometre taşı | Dersteki tanımı | Bu projedeki karşılığı |
|---|---|---|
| K1 · 15.11.2026 | Öneri, erişim kanıtı, plan | Araştırma soruları, Heilmeier yanıtları, sayısal ölçütler; anonim S3 ve anahtarsız API ile ilk okuma |
| K2 · 29.11.2026 | Bronz ve gümüş katman, kalite, ilk ölçümler | Delta Lake bronz ve gümüş tabloları, kalite kapısı ve karantina, makine künyesi ve ilk ölçümler |
| K3 · 08.12.2026 | Tek komutla hat, Spark işi, eğitilmiş DL modeli | `make all`, Spark toplulaştırması ve iyileştirmesi, MLlib ve CNN modelleri |
| K4 · 21.12.2026 17:00 | Proje paketi: kod, rapor, sunum | Rapor, sunum, pano, model kartı, açık veri seti; sunum 22.12.2026 |

## 2. İş paketleri: plan ve gerçekleşme

| İş paketi | İçerik | Planlanan (kilometre taşı) | Gerçekleşen | Sapma |
|---|---|---|---|---|
| İP1 Öneri ve erişim | Sorular, Heilmeier yanıtları, sayısal ölçütler; Ookla, M-Lab, WorldPop ve BTK'ye erişim | K1 · 15.11.2026 | Depo 30.11.2026'da kuruldu; canlı erişim 01.12.2026 örneklem koşusunda, veri soyağacı 07.12.2026'da; öneri belgesi 16.12.2026 | Depo kaydı K1'den sonra başlar |
| İP2 Veri hattı | S3 okuyucu, bronz ve gümüş katman, H3 toplulaştırması, kalite kapısı, MERGE | K2 · 29.11.2026 | Okuyucu ve H3 toplulaştırması 30.11–01.12.2026; kalite kapısı, karantina ve DuckDB MERGE 15.12.2026; Delta Lake bronz ve gümüş tabloları 15.12.2026 | Kalite ve tablo katmanı K4 haftasına kaldı |
| İP3 Analiz | Nüfus ağırlıklı oran, Empirical Bayes, blok bootstrap; Ookla ile NDT kıyası; IPW, Heckman, AIPW ve duyarlılık; panel | K3 · 08.12.2026 | IPW ve Heckman 30.11.2026; AIPW, duyarlılık ve yakınsama paneli 07.12.2026 | Zamanında |
| İP4 Modeller | MLlib GBT ve rastgele orman, CNN, açıklanabilirlik; aynı bölmede DL ile MLlib kıyası; alan kayması | K3 · 08.12.2026 | Modeller 30.11.2026, canlı koşu 07.12.2026; aynı bölme kıyası ve alan kayması 15.12.2026 | Kıyas K4 haftasına kaldı |
| İP5 Ölçüm ve iyileştirme | Makine künyesi, %1/%10/%100 ölçek merdiveni, Spark iyileştirmesi, `explain()` ve Spark UI | K2 ve K3 | 15.12.2026 | K4 haftasına kaldı |
| İP6 Türkiye köprüsü | BTK il bülteni, TR-DDI, Moran ve LISA | K3 · 08.12.2026 | 30.11–01.12.2026 | Zamanında |
| İP7 Sunum katmanı | Pano, model kartı, veri künyesi, açık veri seti, rapor ve sunum | K4 · 21.12.2026 | Pano ve model kartı 07.12.2026; açık veri seti 15.12.2026; şablona uygun rapor ve sunum 15–16.12.2026 | Teslim tarihinden önce |

Çalışma günlüğü ([`GUNLUK.md`](../GUNLUK.md)) {{eng:journal.n_commits|int}} kayıtlı değişikliği ve {{eng:journal.n_experiments|int}} deney kaydını {{eng:journal.n_weeks|int}} takvim haftasına göre listeler.

## 3. Risk kaydı

Olasılık ve etki bu belgenin yazıldığı tarihteki değerlendirmedir (D: düşük, O: orta, Y: yüksek).

| No | Risk | Olasılık | Etki | Önlem ya da B planı | Ne oldu |
|---|---|---|---|---|---|
| R1 | M-Lab test düzeyi verisi için GCP kimlik bilgisi yok | Y | O | Anahtarsız M-Lab Statistics API (il ve ülke histogramları) | Gerçekleşti, B planı uygulandı; NDT oranı il düzeyinde ekolojik yöntemle hesaplandı |
| R2 | Gece ışığı (VIIRS) ve OSM yolları hesap ya da büyük indirme gerektirir | O | D | GHSL yapılaşma katmanı ve Natural Earth yolları | Gerçekleşti, B planı uygulandı; kanallar raporda ve model kartında belirtildi |
| R3 | S3 okumalarında zaman aşımı ve bağlantı hatası | O | O | Yeniden deneme, ETag denetimli önbellek | Önlem 07.12.2026'da eklendi; hata enjeksiyonunda S3 hatası {{eng:fault_injection.s3_retry_attempts|int}}. denemede kurtarıldı |
| R4 | Windows'ta Spark'ın dosya yazamaması (winutils) | Y | D | pyarrow ile bölümlü Parquet yazımı | Gerçekleşti, B planı uygulandı; yazım bayt bayt tekrarlanabilir |
| R5 | Delta Lake kitaplığının kurulamaması | O | O | DuckDB'de birincil anahtarlı tablo ve koşullu MERGE | Önce B planı uygulandı; `deltalake` {{eng:delta.deltalake_version|raw}} kuruldu, bronz ve gümüş tablolar Delta Lake'e taşındı; DuckDB tablosu denetim için tutuldu |
| R6 | Küresel tam kip için hesaplama kaynağı yok | Y | O | Türkiye ve komşularıyla örneklem kipi | Gerçekleşti; tam kip kodu hazır, koşturulmadı |
| R7 | Testler rastgele değil (seçim yanlılığı) | Y | Y | IPW, AIPW, Heckman ve iki duyarlılık analizi | Uygulandı; üç düzeltmede de oran 1'in altında kaldı (raporun 6.7 bölümü) |
| R8 | Ookla ile NDT'nin farklı hız düzeyleri vermesi | Y | O | Aynı ekolojik çerçevede kıyas, Bland-Altman | Gerçekleşti; sonuç “yönteme bağlı” olarak raporlandı (AS-2) |
| R9 | Az testli karolarda bir hanenin yeniden tanımlanması (KVKK) | D | O | H3 toplulaştırması, Empirical Bayes, açık veride en az {{eng:open_data.min_devices|int}} cihaz koşulu | Önlem uygulandı (4. bölüm) |
| R10 | Ookla lisansının ticari olmayan kullanım koşulu | D | O | Türetilmiş çıktıların CC BY-NC-SA 4.0 ile yayımlanması, lisans damgası | Uygulandı; lisans denetimi her derlemede çalışır |
| R11 | Takvim gecikmesi | O | Y | Örneklem kipi, tek komutla hat, raporun şablonla sonuç dosyalarından doldurulması | Gerçekleşti; K2 ve K3 işlerinin bir bölümü K4 haftasına kaldı, paket teslimden önce tamamlandı |

## 4. KVKK ön değerlendirmesi

**Kapsam.** 6698 sayılı Kişisel Verilerin Korunması Kanunu'nun 3. maddesine göre kişisel veri, kimliği belirli ya da belirlenebilir gerçek kişiye ilişkin her türlü bilgidir; anonim hâle getirilmiş veri ise başka verilerle eşleştirilse bile bir kişiyle ilişkilendirilemeyen veridir.

**Veri envanteri.**

| Kaynak | Birim | Kişisel veri | Değerlendirme |
|---|---|---|---|
| Ookla Open Data | Yakınlaştırma düzeyi 16 karosu (ekvatorda yaklaşık 610 m); ortalama hız, gecikme, test ve cihaz sayısı | Yok | Toplulaştırılmış özet; az testli karoda dolaylı yeniden tanımlama riski var |
| M-Lab NDT | Statistics API'de il ve ülke düzeyinde günlük histogramlar | Yok | Test düzeyi tablolar istemci IP adresi içerir; kullanılmadı |
| WorldPop | 1 km nüfus ızgarası | Yok | Modellenmiş nüfus sayısı |
| GHSL, Natural Earth, AWS Terrain Tiles | Yapılaşma, yol ve yükseklik ızgaraları | Yok | Coğrafi veri |
| BTK il bülteni | İl düzeyinde abone sayısı ve fiber uzunluğu | Yok | Resmî toplu istatistik |
| GADM 4.1 | İl ve ülke sınırları | Yok | Coğrafi veri |

**Riskler.**

1. *Yeniden tanımlama.* Karoların {{eng:quality.single_test_share|pct1}} kadarında tek test vardır (kalite kapısının U01 uyarısı); kırsalda böyle bir karo tek bir hanenin bağlantısını yansıtabilir.
2. *Test düzeyi veri.* M-Lab'ın test düzeyi tabloları istemci IP adresi içerir; bu tablolar indirilmedi.
3. *Yayım.* Ham Ookla karolarının yeniden yayımlanması 1. riski taşır.
4. *Yapay zekâ araçları.* Kod ve metin için kullanılan araçlara (Ek B) kişisel veri verilmedi; projede kişisel veri bulunmaz.

**Önlemler.**

- Veri en aza indirme (6698 sayılı Kanun, 4. madde: amaçla bağlantılı, sınırlı ve ölçülü işleme): yalnız sınır kutusundaki satırlar seçici okumayla alınır; analiz H3 hücrelerinde yapılır, az testli değerler Empirical Bayes ile büzülür.
- Açık veri setinde {{eng:open_data.min_devices|int}} cihazdan az ölçümü olan hücreler çıkarılır; bu, satırların {{eng:open_data.suppressed_share|pct1}} kadarını ama testlerin yalnız {{eng:open_data.suppressed_tests_share|pct1}} kadarını etkiler (`outputs/open_data/README.md`).
- Ham veri teslim paketinde yoktur; ham dosyalar SHA-256 özetleriyle doğrulanır (`results/raw_data_sha256.csv`).
- Kişisel veri işlenmediği için 9. madde kapsamında yurt dışına kişisel veri aktarımı yoktur; veri yurt dışındaki açık kaynaklardan okunur.

**Sonuç.** Proje kişisel veri işlemez. Kalan risk az testli karolardaki dolaylı yeniden tanımlamadır; toplulaştırma ve cihaz eşiğiyle düşük düzeye indirilmiştir. Değerlendirme raporun 8.1 bölümüyle aynıdır.
