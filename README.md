<div align="center">

# İnternet Hızında Kırsal-Kentsel Uçurum: Dünya & Türkiye

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=19&duration=3500&pause=2200&color=0EA5E9&background=0D1117&center=true&vCenter=true&width=760&height=76&lines=Canl%C4%B1%20Ookla%20S3%20%C2%B7%20M-Lab%20NDT%20%C2%B7%202019Q1%E2%80%932026Q3%20%C2%B7%20T%C3%BCrkiye%20%2B%208%20kom%C5%9Fu;T%C3%BCrkiye%20sabit%20k%C4%B1r%2Fkent%20h%C4%B1z%20oran%C4%B1%200,31%20%28GA%200,28%E2%80%930,36%29;Se%C3%A7im%20d%C3%BCzeltmesi%3A%20naif%200,25%20%C2%B7%20AIPW%200,20%20%C2%B7%20Heckman%200,25" alt="Canlı Ookla S3 · M-Lab NDT · 2019Q1–2026Q3 · Türkiye + 8 komşu / Türkiye sabit kır/kent hız oranı 0,31 (GA 0,28–0,36) / Seçim düzeltmesi: naif 0,25 · AIPW 0,20 · Heckman 0,25" width="760" />

<br />

<img alt="Ookla Open Data" src="https://img.shields.io/badge/Ookla%20Open%20Data-0891b2?style=for-the-badge" />
<img alt="M-Lab NDT" src="https://img.shields.io/badge/M--Lab%20NDT-1baf7a?style=for-the-badge" />
<img alt="PySpark MLlib" src="https://img.shields.io/badge/PySpark%20MLlib-2563eb?style=for-the-badge" />
<img alt="PyTorch CNN" src="https://img.shields.io/badge/PyTorch%20CNN-7c3aed?style=for-the-badge" />
<img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-334155?style=for-the-badge" />
<img alt="CC BY-NC-SA 4.0" src="https://img.shields.io/badge/CC%20BY--NC--SA%204.0-f59e0b?style=for-the-badge" />

<br /><br />

**İnternet hızındaki kırsal-kentsel uçurumu canlı Ookla Open Data ve M-Lab NDT ölçümleriyle hesaplayan, "kırsalda internet yavaş" yargısını seçim yanlılığına karşı sınayan büyük veri projesi.**

Ookla karoları kimlik bilgisi olmadan doğrudan `s3://ookla-open-data` kovasından okunmuş, WorldPop nüfusuyla ağırlıklandırılmış ve DEGURBA ile kır/kent olarak ayrılmıştır. Türkiye'de sabit genişbantta kırsal hız kentin **0,31** katıdır (kırsal 61, kentsel 199 Mbps). Uçurum IPW, AIPW ve Heckman düzeltmelerinden sonra da sürmektedir; kapanması için testsiz kırsal hücrelerin benzerlerinden **×11,1** hızlı olması gerekir.

<br />

**Ülkelere göre uçurum (AS-1)** &nbsp; · &nbsp; **Ookla ile M-Lab NDT karşılaştırması (AS-2)** &nbsp; · &nbsp; **Seçim yanlılığı çürütme motoru**

<br /><br />

[![Projeyi keşfet](https://img.shields.io/badge/PROJEYİ_KEŞFET-0891b2?style=for-the-badge)](PROJECT_GUIDE.md)
[![Kurulum](https://img.shields.io/badge/KURULUM_%26_TEKNİK_NOTLAR-334155?style=for-the-badge)](PROJECT_GUIDE.md#kurulum-ve-çalıştırma)
[![Rapor](https://img.shields.io/badge/AKADEMİK_RAPOR-2563eb?style=for-the-badge)](deliverables/Akademik_Proje_Raporu.md)

[![Bulgular](https://img.shields.io/badge/TEMEL_BULGULAR-7c3aed?style=for-the-badge)](PROJECT_GUIDE.md#temel-bulgular)
[![Veri ve lisanslar](https://img.shields.io/badge/VERİ_%26_LİSANSLAR-1baf7a?style=for-the-badge)](PROJECT_GUIDE.md#veri-kaynakları-ve-lisanslar)
[![Model kartı](https://img.shields.io/badge/MODEL_KARTI-f59e0b?style=for-the-badge)](docs/MODEL_CARD.md)

<br />

<sub>Büyük Veri ve Açık Veri Analitiği ders projesi · Ookla × M-Lab × WorldPop × BTK · SKA 9.c & 10.2 · Tüm sayılar <code>results/metrics_summary.json</code> dosyasından</sub>

</div>

## YZ Kullanım Beyanı

Kod yazımı, hata ayıklama ve rapor düzenleme süreçlerinde Claude Code ve ChatGPT'den yararlandım. Sonuçları kodları çalıştırarak ve analiz çıktılarıyla karşılaştırarak kontrol ettim. Çalışmanın akademik sorumluluğu tarafıma aittir.

Depoda `.claude/` yapılandırması bulunur; sayılar elle yazılmaz, `results/metrics_summary.json` dosyasından şablonla doldurulur ve Spark toplamları pandas ile çapraz doğrulanmıştır.

---

<div align="center">
<sub>© 2026 Şilan Pehlivan · <a href="LICENSE">CC BY-NC-SA 4.0</a> · Ookla Open Data türetilmiş çalışma, ticari olmayan kullanım</sub>
</div>
