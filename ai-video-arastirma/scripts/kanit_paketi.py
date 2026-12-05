"""Rapor için sayısal kanıt paketi üretir: research_notes/.../veri_bulgulari.md"""
import os, sys, re
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analiz import arama_df
from puanla import ETIKET
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = pd.read_csv(f"{KOK}/veri/videolar.csv"); K = pd.read_csv(f"{KOK}/veri/kanallar.csv")
P = pd.read_csv(f"{KOK}/veri/kategori_puanlari.csv", index_col=0); S = pd.read_csv(f"{KOK}/veri/agirlik_duyarlilik.csv", index_col=0)
D = pd.read_csv(f"{KOK}/veri/dil_karsilastirma.csv")
o = []; w = o.append
def tab(df): w(df.to_markdown(index=False) if hasattr(df, "to_markdown") else df.to_string(index=False)); w("")
def kis(x, n=70): return (str(x)[:n] + "…") if isinstance(x, str) and len(x) > n else x
w("# Veri bulguları (YouTube herkese açık sayfa + RSS, toplama 2026-11-29 01:00–01:50 UTC)\n")
w("Kaynak: veri/videolar.csv, kanallar.csv, kategori_puanlari.csv, agirlik_duyarlilik.csv, dil_karsilastirma.csv, shorts_raf.csv. "
  "Durum etiketleri: RSS izlenme/beğeni/yayın tarihi = doğrulanmış; abone = YouTube'un yuvarladığı metin (tahmin_yuvarlanmis); arama sonucu yaşı = göreli metinden tahmin; yorum ve ilk saniyeler = veri yok (izleme sayfaları bot doğrulamasına yönlendirdi, aşılmadı).\n")
w(f"## Kapsam\n- Ayrıntılı kanal: {len(K)}; <10K aboneli: {(K.abone<1e4).sum()}; <1K: {(K.abone<1e3).sum()}; abone gizli: {K.abone.isna().sum()}\n- Video kaydı: {len(V)} (RSS doğrulanmış: {(V.kaynak=='rss').sum()}; son 7 gün: {(V.yas_gun<=7).sum()}, 8–30 gün: {((V.yas_gun>7)&(V.yas_gun<=30)).sum()}, 31–90 gün: {((V.yas_gun>30)&(V.yas_gun<=90)).sum()})\n- Arama sonuçlarında görülen benzersiz kanal: 816; Shorts raf kaydı: {len(pd.read_csv(f'{KOK}/veri/shorts_raf.csv'))}\n")
w("## Kategori puanları (temel ağırlıklar)\n"); tab(P.reset_index()[["kategori_adi","puan","p_izlenme","p_yeni_kanal","p_gelir","p_teknik","p_rekabet","p_maliyet","p_surdurulebilirlik","kanal","kucuk_kanal","video_90g"]].round(1))
w("## Veri metrikleri (son 90 gün RSS, yaş 3–90 gün)\n"); tab(P.reset_index()[["kategori_adi","gunluk_medyan","uzun_medyan","shorts_medyan","arama30_100k_payi","arama30_n","kucuk_medyan","kucuk_10k_payi","kucuk_kirilim","kucuk_basarisiz","begeni_orani"]].round(3))
w("Tanımlar: kucuk_* = <10K aboneli kanallar; kirilim = en az 1 videosu ≥10K izlenme VE ≥5× abone; basarisiz = medyan izlenme <100. Küçük örneklem uyarısı: kategori başına 3–14 küçük kanal.\n")
w("## Ağırlık duyarlılığı (sıra)\n"); tab(S.reset_index().drop(columns=["kategori"]))
w("## İngilizce vs Türkçe (kanal dili = son 90 gün başlıklarının çoğunluğu)\n"); tab(D.round(1))
R = V[(V.kaynak=="rss")&(V.yas_gun>=3)&(V.yas_gun<=90)]
cols = ["kanal_adi","kanal_abone","baslik","format","yas_gun","izlenme","begeni","kanal_normaline_gore_kat","izlenme_abone_orani","video_url"]
for kat in P.index:
    w(f"## {ETIKET[kat]} ({kat})\n")
    kk = K[K.kategori==kat].sort_values("abone", ascending=False)
    w("Kanallar (abone, toplam video, son 15 videonun medyan uzun/Shorts izlenmesi, haftalık yükleme, görsel tarz tahmini):\n")
    tab(kk[["kanal_adi","kanal_url","abone","toplam_video","uzun_medyan_izlenme","shorts_medyan_izlenme","haftalik_yukleme","gorsel_tarz_tahmini"]].assign(kanal_adi=lambda d: d.kanal_adi.map(lambda x: kis(x,40))))
    r = R[R.kategori==kat]
    w("En çok izlenen 6 video (son 90 gün):\n"); tab(r.nlargest(6,"izlenme")[cols].assign(baslik=lambda d: d.baslik.map(kis)))
    w("Kanal normalinin en çok üstüne çıkan 5 video (≥7 gün):\n"); tab(r[r.yas_gun>=7].nlargest(5,"kanal_normaline_gore_kat")[cols].assign(baslik=lambda d: d.baslik.map(kis)))
    kc = r[r.kanal_abone<1e4]
    w("Küçük kanal (<10K) en iyi 5 video:\n"); tab(kc.nlargest(5,"izlenme")[cols].assign(baslik=lambda d: d.baslik.map(kis)))
    w("Küçük kanal (<10K) en düşük 5 video (≥14 gün):\n"); tab(kc[kc.yas_gun>=14].nsmallest(5,"izlenme")[cols].assign(baslik=lambda d: d.baslik.map(kis)))
# Başlık kancası
w("## Başlık kancası türüne göre performans (son 90 gün RSS, kanal normaline göre kat medyanı)\n")
b = R.assign(k=R.baslik_kancasi.str.split("|")).explode("k").groupby("k").agg(n=("izlenme","size"), medyan_izlenme=("izlenme","median"), medyan_kanal_normali_kat=("kanal_normaline_gore_kat","median")).reset_index().sort_values("medyan_kanal_normali_kat", ascending=False)
tab(b.round(2))
# Süre
u = R[R.format=="uzun"].copy(); u["sure_bandi"] = pd.cut(u.sure_sn,[0,180,480,720,1200,2400,1e6],labels=["<3dk","3-8dk","8-12dk","12-20dk","20-40dk",">40dk"])
w("## Uzun video süre bandına göre (son 90 gün)\n"); tab(u.groupby("sure_bandi",observed=True).agg(n=("izlenme","size"),medyan_izlenme=("izlenme","median"),medyan_gunluk=("gunluk_ort_izlenme","median"),medyan_kanal_normali=("kanal_normaline_gore_kat","median")).reset_index().round(2))
# Format
w("## Format karşılaştırması (son 90 gün)\n"); tab(R.groupby("format").agg(n=("izlenme","size"),medyan=("izlenme","median"),p90=("izlenme",lambda x:x.quantile(.9)),begeni_orani=("begeni",lambda x: x.sum()/R.loc[x.index,"izlenme"].sum())).reset_index().round(4))
# Shorts raf dağılımı
sr = pd.read_csv(f"{KOK}/veri/shorts_raf.csv")
w("## Shorts raf dağılımı (arama Shorts rafı, tarih yok)\n"); tab(pd.DataFrame({"n":[sr.izlenme.notna().sum()],"<1K payi":[(sr.izlenme<1e3).mean()],"<10K":[(sr.izlenme<1e4).mean()],">=1M":[(sr.izlenme>=1e6).mean()],"medyan":[sr.izlenme.median()]}).round(3))
# Earth stopped spinning
a = arama_df(); e = a[a.baslik.fillna("").str.contains(r"(stop|stopped|stops)\s+(spinning|rotating)|dünya dur", case=False, regex=True)].drop_duplicates("video_id")
w("## 'Earth stopped spinning' konusu (arama verisinde bulunanlar)\n"); tab(e[["baslik","kanal_adi","izlenme","yayin_goreli","sure","filtre"]].sort_values("izlenme",ascending=False).head(25))
# Yeni kanal göstergesi
n = K[(K.toplam_video<=40)&(K.rss_kapsam_gun<=200)].sort_values("abone",ascending=False)
w("## Yeni/az videolu kanallar (toplam ≤40 video ve son 15 video ≤200 gün)\n"); tab(n[["kanal_adi","kategori","kanal_url","abone","toplam_video","uzun_medyan_izlenme","shorts_medyan_izlenme","uzun_maks_izlenme","shorts_maks_izlenme","gorsel_tarz_tahmini"]].head(40))
open(f"{KOK}/research_notes/YZ video kanalı pazar araştırması/veri_bulgulari.md","w").write("\n".join(map(str,o)))
print("ok", len("\n".join(map(str,o))))
