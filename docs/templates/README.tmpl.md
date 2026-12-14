<div align="center">

# İnternet Hızında Kırsal-Kentsel Uçurum: Dünya & Türkiye

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=19&duration=3500&pause=2200&color=0EA5E9&background=0D1117&center=true&vCenter=true&width=760&height=76&lines=Canl%C4%B1%20Ookla%20S3%20%C2%B7%20M-Lab%20NDT%20%C2%B7%202019Q1%E2%80%93{{run.quarters_cross_section.1|raw}}%20%C2%B7%20T%C3%BCrkiye%20%2B%208%20kom%C5%9Fu;T%C3%BCrkiye%20sabit%20k%C4%B1r%2Fkent%20h%C4%B1z%20oran%C4%B1%20{{kf.rq1_tr_fixed_ratio_latest|2}}%20%28GA%20{{kf.rq1_tr_fixed_ratio_ci_low|2}}%E2%80%93{{kf.rq1_tr_fixed_ratio_ci_high|2}}%29;Se%C3%A7im%20d%C3%BCzeltmesi%3A%20naif%20{{kf.sel_naive_ratio|2}}%20%C2%B7%20AIPW%20{{kf.sel_aipw_ratio|2}}%20%C2%B7%20Heckman%20{{kf.sel_heckman_ratio|2}}" alt="Canlı Ookla S3 · M-Lab NDT · 2019Q1–{{run.quarters_cross_section.1|raw}} · Türkiye + 8 komşu / Türkiye sabit kır/kent hız oranı {{kf.rq1_tr_fixed_ratio_latest|2}} (GA {{kf.rq1_tr_fixed_ratio_ci_low|2}}–{{kf.rq1_tr_fixed_ratio_ci_high|2}}) / Seçim düzeltmesi: naif {{kf.sel_naive_ratio|2}} · AIPW {{kf.sel_aipw_ratio|2}} · Heckman {{kf.sel_heckman_ratio|2}}" width="760" />

<br />

<img alt="Ookla Open Data" src="https://img.shields.io/badge/Ookla%20Open%20Data-0891b2?style=for-the-badge" />
<img alt="M-Lab NDT" src="https://img.shields.io/badge/M--Lab%20NDT-1baf7a?style=for-the-badge" />
<img alt="PySpark MLlib" src="https://img.shields.io/badge/PySpark%20MLlib-2563eb?style=for-the-badge" />
<img alt="PyTorch CNN" src="https://img.shields.io/badge/PyTorch%20CNN-7c3aed?style=for-the-badge" />
<img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-334155?style=for-the-badge" />
<img alt="CC BY-NC-SA 4.0" src="https://img.shields.io/badge/CC%20BY--NC--SA%204.0-f59e0b?style=for-the-badge" />

<br /><br />

**İnternet hızındaki kırsal-kentsel uçurumu canlı Ookla Open Data ve M-Lab NDT ölçümleriyle hesaplayan, "kırsalda internet yavaş" yargısını seçim yanlılığına karşı sınayan büyük veri projesi.**

Ookla karoları kimlik bilgisi olmadan doğrudan `s3://ookla-open-data` kovasından okunmuş, WorldPop nüfusuyla ağırlıklandırılmış ve DEGURBA ile kır/kent olarak ayrılmıştır. Türkiye'de sabit genişbantta kırsal hız kentin **{{kf.rq1_tr_fixed_ratio_latest|2}}** katıdır (kırsal {{kf.rq1_tr_fixed_rural_mbps_latest|0}}, kentsel {{kf.rq1_tr_fixed_urban_mbps_latest|0}} Mbps). Uçurum IPW, AIPW ve Heckman düzeltmelerinden sonra da sürmektedir; kapanması için testsiz kırsal hücrelerin benzerlerinden **{{kf.sens_tipping_multiplier|x1}}** hızlı olması gerekir.

<br />

**Ülkelere göre uçurum (AS-1)** &nbsp; · &nbsp; **Ookla ile M-Lab NDT karşılaştırması (AS-2)** &nbsp; · &nbsp; **Seçim yanlılığı çürütme motoru**

<br /><br />

[![Projeyi keşfet](https://img.shields.io/badge/PROJEYİ_KEŞFET-0891b2?style=for-the-badge)](PROJECT_GUIDE.md)
[![Kurulum](https://img.shields.io/badge/KURULUM_%26_TEKNİK_NOTLAR-334155?style=for-the-badge)](PROJECT_GUIDE.md#kurulum-ve-çalıştırma)
[![Rapor](https://img.shields.io/badge/AKADEMİK_RAPOR-2563eb?style=for-the-badge)](deliverables/Akademik_Proje_Raporu.md)

[![Bulgular](https://img.shields.io/badge/TEMEL_BULGULAR-7c3aed?style=for-the-badge)](PROJECT_GUIDE.md#temel-bulgular)
[![Veri ve lisanslar](https://img.shields.io/badge/VERİ_%26_LİSANSLAR-1baf7a?style=for-the-badge)](PROJECT_GUIDE.md#veri-kaynakları-ve-lisanslar)
[![Model kartı](https://img.shields.io/badge/MODEL_KARTI-f59e0b?style=for-the-badge)](docs/MODEL_CARD.md)
[![YZ kullanım beyanı](https://img.shields.io/badge/YZ_BEYANI-db2777?style=for-the-badge)](PROJECT_GUIDE.md#yz-kullanım-beyanı)

<br />

<sub>Büyük Veri ve Açık Veri Analitiği ders projesi · Ookla × M-Lab × WorldPop × BTK · SKA 9.c & 10.2 · Tüm sayılar <code>results/metrics_summary.json</code> dosyasından</sub>

</div>

---

<div align="center">
<sub>© 2026 Şilan Pehlivan · <a href="LICENSE">CC BY-NC-SA 4.0</a> · Ookla Open Data türetilmiş çalışma, ticari olmayan kullanım</sub>
</div>
