# MODEL CARD — Kör Nokta Hız Modelleri (Spark MLlib GBT/RF + PyTorch CNN)

> Mitchell ve ark. (2019) *Model Cards for Model Reporting* şablonu. Tüm sayılar ve tablolar
> `results/metrics_summary.json` ve `outputs/tables/model_card_*.csv` dosyalarından otomatik doldurulur. Commit `7c4b4df`.

## 1. Model ayrıntıları

| | MLlib (tablosal) | CNN (görüntü) |
|---|---|---|
| Görev | H3-res7 hücresinde log sabit indirme hızı regresyonu | Testi olmayan H3-res8 hücresinde log sabit hız tahmini |
| Mimari | `GBTRegressor`, `RandomForestRegressor` (PySpark Spark 4.2.0 local[*]) | 3 konvolüsyon bloğu + merkez piksel atlama bağlantısı, 5×9×9 girdi |
| Girdiler | nüfus yoğunluğu, ışık/yapılaşma, yol yoğunluğu, kır/kent, yükseklik, eğim + SLX gecikmeleri + eğitim-hücresi hedef gecikmesi | aynı 5 kanal, ~9 km pencere |
| Doğrulama | %20 uzamsal blok ayrık test + blok tabanlı `foldCol` CV | Spatial Block CV (GroupKFold, H3-res4) |
| Sürüm / çeyrek | 2026Q3 | 2026Q3 |
| Kayıtlı model | Kaydedilmez; her koşuda yeniden eğitilir | `outputs/models/cnn_blindspot.pt` (PyTorch `state_dict`) ve `cnn_scaler.npz`; teslim paketinde bulunur, depoda yoktur, `make all` yeniden üretir |

Işık kanalı: GHSL built-up surface 2020 (VIIRS substitute). Yol kanalı: Natural Earth 10m roads (OSM-class major network).

## 2. Amaçlanan kullanım

- **Birincil:** Hiç Ookla testi olmayan nüfuslu bölgeler için *göreli* hız öncülü (kör nokta haritası); politika önceliklendirmesine girdi.
- **Kapsam dışı:** Hane/abone düzeyinde karar; operatör kalitesinin belgelenmesi; ölçüm yerine geçmek.

## 3. Faktörler

Kır/kent (DEGURBA), hücre başına test sayısı (gürültü), bölge (iç bölgeler vs kıyı), ölçüm yöntemi (yalnız Ookla).

## 4. Metrikler ve sonuçlar (uzamsal ayrık)

| Model | R² (log) | RMSE (log) | MAE (Mbps) |
|---|---|---|---|
| Ortalama (taban) | -0,010 | 1,145 | 51,9 |
| MLlib GBT | 0,239 | 0,994 | 43,5 |
| MLlib RandomForest | 0,244 | 0,991 | 43,4 |
| CNN — uzamsal blok CV | 0,268 | 1,071 | 64,8 |
| CNN — rastgele CV (sızıntılı, yalnız karşılaştırma) | 0,307 | 1,043 | 62,1 |

## 5. Ayrıştırılmış analiz — kır/kent ve test sayısı dilimleri

**CNN (uzamsal blok CV, katman dışı tahminler)**

| Dilim | n | R² (log) | RMSE (log) | MAE (Mbps) | Yanlılık çarpanı |
|---|---|---|---|---|---|
| Tümü | 35.497 | 0,268 | 1,071 | 64,778 | 1,150 |
| Kırsal | 17.532 | 0,059 | 1,110 | 44,592 | 1,132 |
| Kentsel | 17.965 | 0,150 | 1,032 | 84,477 | 1,167 |
| 1 test | 9.306 | -0,123 | 1,283 | 51,205 | 1,486 |
| 2–9 test | 13.264 | 0,049 | 1,112 | 60,503 | 1,242 |
| 10+ test | 12.927 | 0,266 | 0,835 | 78,935 | 0,883 |

**MLlib GBT (uzamsal ayrık test)**

| Dilim | n | R² (log) | RMSE (log) | MAE (Mbps) | Yanlılık çarpanı |
|---|---|---|---|---|---|
| Tümü | 4.377 | 0,239 | 0,994 | 43,498 | 1,006 |
| Kırsal | 3.044 | 0,044 | 1,047 | 35,701 | 1,004 |
| Kentsel | 1.333 | 0,231 | 0,860 | 61,303 | 1,011 |
| 1 test | 1.146 | -0,018 | 1,139 | 34,575 | 1,178 |
| 2–9 test | 1.677 | 0,028 | 1,022 | 37,895 | 1,087 |
| 10+ test | 1.554 | 0,245 | 0,835 | 56,125 | 0,823 |

*Yanlılık çarpanı* = exp(ortalama(tahmin − gözlem)); 1'in üstü modelin o dilimde hızı **abarttığı** anlamına gelir.

## 6. Açıklanabilirlik (XAI)

- **SHAP (MLlib GBT):** tam TreeSHAP, toplanabilirlik hatası 2,7 × 10⁻¹⁵. En etkili öznitelik:

| Öznitelik | Ort. mutlak SHAP | Kırsal (işaretli) | Kentsel (işaretli) |
|---|---|---|---|
| urban | 0,288 | -0,259 | 0,354 |
| lag_log_ntl | 0,087 | -0,024 | 0,046 |
| log_ntl | 0,081 | -0,062 | 0,046 |
| log_pop_density | 0,079 | -0,033 | 0,005 |
| lag_elev_km | 0,061 | 0,008 | 0,033 |
| lag_target | 0,052 | -0,014 | 0,028 |
| lag_slope | 0,045 | 0,001 | 0,000 |
| lag_log_pop_density | 0,044 | -0,030 | 0,019 |

- **CNN Saliency (gradyan × girdi) kanal payları:**

| Kanal | Tümü | Kırsal | Kentsel |
|---|---|---|---|
| pop | 0,235 | 0,224 | 0,246 |
| ntl | 0,287 | 0,272 | 0,301 |
| road | 0,121 | 0,120 | 0,123 |
| elev | 0,150 | 0,153 | 0,146 |
| slope | 0,207 | 0,230 | 0,184 |

- **Grad-CAM merkez odağı** (pencerenin 3×3 merkezindeki ağırlık): kırsal %31,7,
  kentsel %18,5 (yalnızca sıfır olmayan haritalar). Model bir hücrenin hızına karar verirken çevresine de bakar.
  Grad-CAM haritalarının kırsalda %59,2 kadarı, kentte %5,3 kadarı tamamen sıfırdır
  (son konvolüsyon katmanındaki gradyanların hepsi negatif): bu hücrelerde Grad-CAM bilgi vermez ve kanal düzeyindeki Saliency esas alınmalıdır.

## 7. Eğitim ve değerlendirme verisi

Ookla 2026Q3 sabit karoları (canlı, `results/data_manifest.json`), WorldPop 2020, kovaryat yığını.
Hedef yalnızca testli hücrelerdedir; testli hücreler **rastgele seçilmemiştir** (kırsal %9,7 vs kentsel %80,2),
bu yüzden kör nokta tahminleri seçim yanlılığı analizindeki varsayımlarla birlikte okunmalıdır.

## 8. Etik değerlendirmeler

- Tahminler *ölçüm değildir*; haritada ayrı katman ve aralıkla gösterilir.
- Kırsal dilimde örneklem küçüktür; bu kartta kırsal hata ayrı raporlanır, böylece kentsel başarı kırsal zayıflığı gizlemez.
- Modeller ticari amaçla (ör. operatör pazarlaması) kullanılamaz: CC BY-NC-SA 4.0.

## 9. Uyarılar ve öneriler

- Açık kovaryatlar operatör, teknoloji (fiber/xDSL) ve paket bilgisini içermez; açıklanan varyans sınırlıdır.
- Rastgele CV ile uzamsal CV arasındaki fark (0,307 vs 0,268) uzamsal sızıntının boyutunu gösterir;
  raporlanan başarım her zaman uzamsal bloklarla ölçülmüştür.
- VIIRS GeoTIFF eklenirse (`data/raw/viirs/`) ışık kanalı otomatik olarak VIIRS'e geçer; model yeniden eğitilmelidir.

<!-- grudd_license: CC BY-NC-SA 4.0 -->
---
*Kaynak: Ookla Open Data, M-Lab NDT, WorldPop, GADM | Lisans: CC BY-NC-SA 4.0 - ticari olmayan, aynı lisansla paylaşım*
