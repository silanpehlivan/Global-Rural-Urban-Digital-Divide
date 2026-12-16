# MODEL CARD — Kör Nokta Hız Modelleri (Spark MLlib GBT/RF + PyTorch CNN)

> Mitchell ve ark. (2019) *Model Cards for Model Reporting* şablonu. Tüm sayılar ve tablolar
> `results/metrics_summary.json` ve `outputs/tables/model_card_*.csv` dosyalarından otomatik doldurulur. Commit `{{run.git_commit|raw}}`.

## 1. Model ayrıntıları

| | MLlib (tablosal) | CNN (görüntü) |
|---|---|---|
| Görev | H3-res7 hücresinde log sabit indirme hızı regresyonu | Testi olmayan H3-res8 hücresinde log sabit hız tahmini |
| Mimari | `GBTRegressor`, `RandomForestRegressor` (PySpark {{aggregation.engine|raw}}) | 3 konvolüsyon bloğu + merkez piksel atlama bağlantısı, 5×9×9 girdi |
| Girdiler | nüfus yoğunluğu, ışık/yapılaşma, yol yoğunluğu, kır/kent, yükseklik, eğim + SLX gecikmeleri + eğitim-hücresi hedef gecikmesi | aynı 5 kanal, ~9 km pencere |
| Doğrulama | %20 uzamsal blok ayrık test + blok tabanlı `foldCol` CV | Spatial Block CV (GroupKFold, H3-res4) |
| Sürüm / çeyrek | {{run.quarters_cross_section.1|raw}} | {{run.quarters_cross_section.1|raw}} |
| Kayıtlı model | Kaydedilmez; her koşuda yeniden eğitilir | `outputs/models/cnn_blindspot.pt` (PyTorch `state_dict`) ve `cnn_scaler.npz`; teslim paketinde bulunur, depoda yoktur, `make all` yeniden üretir |

Işık kanalı: {{covariate_sources.ntl|raw}}. Yol kanalı: {{covariate_sources.road|raw}}.

## 2. Amaçlanan kullanım

- **Birincil:** Hiç Ookla testi olmayan nüfuslu bölgeler için *göreli* hız öncülü (kör nokta haritası); politika önceliklendirmesine girdi.
- **Kapsam dışı:** Hane/abone düzeyinde karar; operatör kalitesinin belgelenmesi; ölçüm yerine geçmek.

## 3. Faktörler

Kır/kent (DEGURBA), hücre başına test sayısı (gürültü), bölge (iç bölgeler vs kıyı), ölçüm yöntemi (yalnız Ookla).

## 4. Metrikler ve sonuçlar (uzamsal ayrık)

| Model | R² (log) | RMSE (log) | MAE (Mbps) |
|---|---|---|---|
| Ortalama (taban) | {{mllib.baseline_mean.r2_log|3}} | {{mllib.baseline_mean.rmse_log|3}} | {{mllib.baseline_mean.mae_mbps|1}} |
| MLlib GBT | {{mllib.GBTRegressor.metrics.r2_log|3}} | {{mllib.GBTRegressor.metrics.rmse_log|3}} | {{mllib.GBTRegressor.metrics.mae_mbps|1}} |
| MLlib RandomForest | {{mllib.RandomForestRegressor.metrics.r2_log|3}} | {{mllib.RandomForestRegressor.metrics.rmse_log|3}} | {{mllib.RandomForestRegressor.metrics.mae_mbps|1}} |
| CNN — uzamsal blok CV | {{cnn.spatial_cv.overall.r2_log|3}} | {{cnn.spatial_cv.overall.rmse_log|3}} | {{cnn.spatial_cv.overall.mae_mbps|1}} |
| CNN — rastgele CV (sızıntılı, yalnız karşılaştırma) | {{cnn.random_cv.overall.r2_log|3}} | {{cnn.random_cv.overall.rmse_log|3}} | {{cnn.random_cv.overall.mae_mbps|1}} |

## 5. Ayrıştırılmış analiz — kır/kent ve test sayısı dilimleri

**CNN (uzamsal blok CV, katman dışı tahminler)**

<!-- TABLE: model_card_error_slices_CNN.csv | dilim,n,r2_log,rmse_log,mae_mbps,bias_carpan | nd=3;headers=Dilim,n,R² (log),RMSE (log),MAE (Mbps),Yanlılık çarpanı -->

**MLlib GBT (uzamsal ayrık test)**

<!-- TABLE: model_card_error_slices_GBTRegressor.csv | dilim,n,r2_log,rmse_log,mae_mbps,bias_carpan | nd=3;headers=Dilim,n,R² (log),RMSE (log),MAE (Mbps),Yanlılık çarpanı -->

*Yanlılık çarpanı* = exp(ortalama(tahmin − gözlem)); 1'in üstü modelin o dilimde hızı **abarttığı** anlamına gelir.

## 6. Açıklanabilirlik (XAI)

- **SHAP (MLlib GBT):** tam TreeSHAP, toplanabilirlik hatası {{xai.shap_GBT.additivity_max_abs_err|sci1}}. En etkili öznitelik:

<!-- TABLE: xai_shap_slices_GBT.csv | feature,mean_abs,Kırsal,Kentsel | nd=3;head=8;headers=Öznitelik,Ort. mutlak SHAP,Kırsal (işaretli),Kentsel (işaretli) -->

- **CNN Saliency (gradyan × girdi) kanal payları:**

<!-- TABLE: xai_cnn_channel_attribution.csv | kanal,Tümü,Kırsal,Kentsel | nd=3;headers=Kanal,Tümü,Kırsal,Kentsel -->

- **Grad-CAM merkez odağı** (pencerenin 3×3 merkezindeki ağırlık): kırsal {{xai.cnn.gradcam_centre_focus_rural|pct1}},
  kentsel {{xai.cnn.gradcam_centre_focus_urban|pct1}} (yalnızca sıfır olmayan haritalar). Model bir hücrenin hızına karar verirken çevresine de bakar.
  Grad-CAM haritalarının kırsalda {{xai.cnn.gradcam_zero_map_share_rural|pct1}} kadarı, kentte {{xai.cnn.gradcam_zero_map_share_urban|pct1}} kadarı tamamen sıfırdır
  (son konvolüsyon katmanındaki gradyanların hepsi negatif): bu hücrelerde Grad-CAM bilgi vermez ve kanal düzeyindeki Saliency esas alınmalıdır.

## 7. Eğitim ve değerlendirme verisi

Ookla {{run.quarters_cross_section.1|raw}} sabit karoları (canlı, `results/data_manifest.json`), WorldPop 2020, kovaryat yığını.
Hedef yalnızca testli hücrelerdedir; testli hücreler **rastgele seçilmemiştir** (kırsal {{kf.sel_observed_share_rural|pct1}} vs kentsel {{kf.sel_observed_share_urban|pct1}}),
bu yüzden kör nokta tahminleri seçim yanlılığı analizindeki varsayımlarla birlikte okunmalıdır.

## 8. Etik değerlendirmeler

- Tahminler *ölçüm değildir*; haritada ayrı katman ve aralıkla gösterilir.
- Kırsal dilimde örneklem küçüktür; bu kartta kırsal hata ayrı raporlanır, böylece kentsel başarı kırsal zayıflığı gizlemez.
- Modeller ticari amaçla (ör. operatör pazarlaması) kullanılamaz: CC BY-NC-SA 4.0.

## 9. Uyarılar ve öneriler

- Açık kovaryatlar operatör, teknoloji (fiber/xDSL) ve paket bilgisini içermez; açıklanan varyans sınırlıdır.
- Rastgele CV ile uzamsal CV arasındaki fark ({{kf.cnn_random_r2|3}} vs {{kf.cnn_spatial_r2|3}}) uzamsal sızıntının boyutunu gösterir;
  raporlanan başarım her zaman uzamsal bloklarla ölçülmüştür.
- VIIRS GeoTIFF eklenirse (`data/raw/viirs/`) ışık kanalı otomatik olarak VIIRS'e geçer; model yeniden eğitilmelidir.
