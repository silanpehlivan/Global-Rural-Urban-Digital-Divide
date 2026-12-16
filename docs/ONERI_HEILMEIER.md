# Proje Önerisi: Heilmeier Soruları ve Sayısal Başarı Ölçütleri

> Proje 92, “İnternet Hızında Kırsal-Kentsel Uçurum” · BMU1417 Büyük Veri ve Açık Veri Analitiği · Şilan Pehlivan, 23080410017
>
> Bu belge Ek C'deki 1c görevinin (Heilmeier soruları, sayısal ölçüt) kanıtıdır. K1 aşamasına ait ayrı bir öneri belgesi depoda bulunmadığından 16.12.2026'da yazılmıştır. Depo geçmişine göre araştırma soruları ve çürütme görevi ilk kez 01.12.2026'da, ilk örneklem koşusuyla aynı gün kaydedilmiştir (`bab858d`); karar kurallı altı hipotez 13.12.2026'da (`e71b284`), sayısal başarı ölçütleri 15.12.2026'da eklenmiştir. Ölçütler bu nedenle sonuçlardan önce kaydedilmiş bir ön kayıt değildir; sonuçların hangi eşiğe göre değerlendirildiğini gösterir. 3. bölümdeki “Sonuç” sütunu `results/` ve `outputs/tables/` dosyalarından şablonla doldurulur (`python scripts/build_deliverables.py`). Plan, risk kaydı ve KVKK ön değerlendirmesi [`PLAN_RISK_KVKK.md`](PLAN_RISK_KVKK.md) dosyasındadır.

## 1. Araştırma sorusu

Kırsal ve kentsel bölgeler arasındaki internet hız uçurumu ülkelere göre nasıl değişiyor ve bu uçurum ölçüm yöntemine ve seçim yanlılığına dayanıklı mı?

- **AS-1:** Uçurum ülkelere göre nasıl değişiyor ve 2019'dan bu yana daralıyor mu?
- **AS-2:** Kullanıcının başlattığı Ookla testleri ile farklı yöntemli M-Lab NDT ölçümleri aynı uçurumu veriyor mu?
- **Çürütme:** “Kırsalda internet yavaş” sonucu, test davranışındaki seçim yanlılığı düzeltildiğinde ortadan kalkıyor mu?

## 2. Heilmeier soruları

**1. Ne yapmaya çalışıyorsunuz?** Türkiye'de kırda yaşayan insanların internet hızının kentte yaşayanlarınkinin kaçta kaçı olduğunu ölçmek istiyorum. Her yerin hızını orada yaşayan insan sayısıyla tartıyorum, sonucun ne kadar kesin olduğunu bir aralıkla gösteriyorum ve hız testini kimin yaptığından doğan yanılgıyı düzeltiyorum. Aynı ölçümü sekiz komşu ülkenin sınır bölgeleri için de yapıyor ve bütün hesabı tek komutla yeniden üretilebilir kılıyorum.

**2. Bugün nasıl yapılıyor ve sınırları ne?** Resmî izleme kapsama oranı ve abone sayısı gibi göstergelere dayanır (ITU, 2023); hız çoğunlukla hız testi hizmetlerinin test ağırlıklı ortalamalarıyla izlenir. Bu yaklaşımın dört sınırı vardır: Testler kentte yoğunlaştığı için kır az temsil edilir; hiç test yapılmayan yerlerin hızı bilinmez; test eden kullanıcılar rastgele seçilmiş değildir; farklı ölçüm yöntemleri (Ookla ve M-Lab NDT) farklı hızlar verir (Feamster ve Livingood, 2020; Bauer vd., 2010).

**3. Yaklaşımda yeni olan ne ve neden başarılı olacak?** Payda olarak test sayısı yerine nüfus (WorldPop) ve ızgara düzeyinde kır/kent sınıfı (DEGURBA) kullanılır. Az testli karolar Empirical Bayes ile büzülür, güven aralıkları uzamsal blok bootstrap ile hesaplanır. Seçim yanlılığı üç yöntemle (IPW, AIPW, Heckman) düzeltilir ve sonuç bir çürütme göreviyle sınanır. İki ölçüm yöntemi aynı ekolojik yöntemle karşılaştırılır; ölçülmeyen hücrelerin hızı MLlib ağaç modelleri ve bir CNN ile tahmin edilir. Veri hattı kalite kapısından, Delta Lake bronz ve gümüş tablolarından ve idempotent MERGE yüklemesinden geçer. Başarı beklentisinin dayanağı şudur: Veri açık ve anahtarsız erişilebilirdir (Ookla S3 kovası, M-Lab Statistics API, WorldPop), yöntemler literatürde sınanmıştır ve her sonuç güven aralığıyla verildiği için başarısızlık da ölçülebilir.

**4. Kimin umurunda? Başarılı olursa ne değişir?** Genişbant yatırımını planlayan BTK ile Ulaştırma ve Altyapı Bakanlığı, SKA 9.c ve 10.2 alt hedeflerini izleyenler ve uzaktan eğitim, e-sağlık ve e-devlet hizmetlerine bağlanan kırsal nüfus. Başarılı olursa yatırım ortalama hız yerine kır/kent oranını ve ölçülmeyen nüfusu izler, son kilometre illeri önceliklendirilir (raporun 8.3 bölümündeki SKA etki formu). Türetilmiş veri seti de araştırmacılara açık lisansla sunulur.

**5. Riskler neler?** Başlıcaları veri erişimi (test düzeyi M-Lab verisi için kimlik bilgisi gerekmesi), seçim yanlılığı, ölçüm yöntemi farkı, az testli karolarda yeniden tanımlama riski (KVKK), ticari olmayan kullanım koşulu ve hesaplama kaynağıdır. Olasılık, etki, B planı ve gerçekleşen durumla birlikte risk kaydı [`PLAN_RISK_KVKK.md`](PLAN_RISK_KVKK.md) dosyasındadır.

**6. Maliyeti ne?** Veri erişimi ücretsizdir: Ookla kovası anonim okunur; M-Lab Statistics API, WorldPop, GHSL, GADM ve BTK bülteni ücretsizdir. Ücretli bulut hizmeti kullanılmamıştır; hesaplama tek bir dizüstü bilgisayarda yapılmıştır (12th Gen Intel(R) Core(TM) i5-12500H, 16 mantıksal çekirdek, 31,7 GiB bellek). 62 Ookla nesnesinin toplam boyutu 15,7 GB'tır; seçici okumayla bronz katmana 3.858.348 satır alınmıştır. Örneklem kipinde hat bu bilgisayarda 3.647 sn sürer.

**7. Ne kadar sürer?** Dersin takvimine göre öneri 15.11.2026'da (K1), bronz ve gümüş katman 29.11.2026'da (K2), tek komutla çalışan hat 08.12.2026'da (K3), proje paketi 21.12.2026'da (K4) beklenir. Depo 30.11.2026'da kuruldu; gerçekleşen tarihler ve sapmalar [`PLAN_RISK_KVKK.md`](PLAN_RISK_KVKK.md) ve raporun Ek D bölümündedir.

**8. Ara ve final sınavları neler?** Ara sınavlar kilometre taşlarıdır: K2'de bronz ve gümüş katmanın, kalite kurallarının ve ilk ölçümlerin; K3'te tek komutla hattın, Spark işinin ve eğitilmiş DL modelinin çalışması. Final sınavı 3. bölümdeki sayısal ölçütlerdir.

## 3. Sayısal başarı ölçütleri ve sonuçları

| No | Ölçüt | Eşik | Sonuç | Kaynak dosya | Durum |
|---|---|---|---|---|---|
| 1 | Türkiye sabit genişbant kır/kent oranının %95 güven aralığı (2026Q3) | 1'i içermemeli | 0,31 [0,28; 0,36] | `results/metrics_summary.json` | Karşılandı |
| 2 | Üç seçim düzeltmesinde oran | Üçünde de 1'in altında | IPW 0,22, AIPW 0,20, Heckman 0,25 | `outputs/tables/selection_bias_TR_*.csv` | Karşılandı |
| 3 | Kör nokta modelleri ortalama taban çizgisini yenmeli (aynı uzamsal blok bölmesi, log hızda R²) | Üç modelin R² değeri tabanınkinden büyük; CNN − taban farkının %95 güven aralığı sıfırın üstünde | R²: CNN 0,268, GBT 0,262, rastgele orman 0,278, taban −0,089; CNN − taban 0,357 [0,326; 0,391] | `outputs/tables/dl_vs_mllib_same_split.csv` | Karşılandı |
| 4 | DL ile MLlib farkı aynı bölmede verilmeli | Fark %95 güven aralığıyla raporlanmalı | CNN − GBT 0,006 [−0,003; 0,015]; CNN − rastgele orman −0,010 [−0,019; −0,001] | `outputs/tables/dl_vs_mllib_same_split.csv` | Karşılandı |
| 5 | Kalite kuralları ve karantina | En az 12 kural, karantina oranı raporlanmalı | 20 kural; karantina oranı %0,0 | `outputs/tables/quality_rules.csv` | Karşılandı |
| 6 | Hata enjeksiyonu | En az 2 hata türü yakalanmalı | 11 hata türü; 1.800 hatalı satırın 1.800'ü yakalandı | `outputs/tables/fault_injection.csv` | Karşılandı |
| 7 | Yeniden yükleme (idempotentlik) | 0 ekleme, 0 güncelleme | Delta gümüş tablosu: 0 ekleme, 0 güncelleme; DuckDB: 0 ekleme, 0 güncelleme | `outputs/tables/delta_lakehouse.csv`, `idempotency.csv` | Karşılandı |
| 8 | Spark işinde ölçülmüş iyileştirme | Hızlanma 1'den büyük | 2,5 kat | `outputs/tables/spark_optimization.csv` | Karşılandı |
| 9 | Ölçek merdiveni | %1, %10 ve %100 veride pandas, DuckDB ve Spark | %100 veride DuckDB 2,65 sn, pandas 4,55 sn, Spark 17,85 sn | `outputs/tables/scale_ladder.csv` | Karşılandı |
| 10 | Tekrar üretilebilirlik | Tek komut, sabitlenmiş ortam, her sayı bir dosyadan | `make all`; `requirements.lock`; rapor ve bu belge şablonla doldurulur | `Makefile`, `scripts/build_deliverables.py` | Karşılandı |

Durum sütunundaki kararlar `scripts/report_claims.py` tarafından her derlemede sonuç dosyalarına karşı denetlenir; bir ölçüt sağlanmazsa derleme durur.

## Kaynaklar

- International Telecommunication Union, *Measuring Digital Development: Facts and Figures 2023*. Cenevre: ITU, 2023.
- N. Feamster ve J. Livingood, “Measuring internet speed: Current challenges and future recommendations,” *Commun. ACM*, c. 63, s. 12, ss. 72–80, 2020.
- S. Bauer, D. Clark ve W. Lehr, “Understanding broadband speed measurements,” *TPRC 2010*, 2010.
- DARPA, “The Heilmeier Catechism,” Defense Advanced Research Projects Agency.

<!-- grudd_license: CC BY-NC-SA 4.0 -->
---
*Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: CC BY-NC-SA 4.0 - ticari olmayan, aynı lisansla paylaşım*
