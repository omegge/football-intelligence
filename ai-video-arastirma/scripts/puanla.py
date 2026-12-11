"""Kategori puanlaması + ağırlık duyarlılık testi + grafikler.

Veri kaynaklı alt puanlar (0-1, kategoriler arası yüzdelik sıra):
- izlenme_potansiyeli: son 90 gün RSS videolarının medyan günlük izlenmesi, medyan uzun video izlenmesi,
  medyan Shorts izlenmesi, son 30 gün arama sonuçlarında >=100K izlenen video payı
- yeni_kanal_basarisi: <10K aboneli kanallar için son 90 gün medyan izlenme, >=10K izlenen video payı,
  kırılım oranı (>=1 video: >=10K izlenme VE >=5x abone), 1 - başarısızlık oranı (medyan izlenme <100).
  Küçük örneklem büzülmesi: puan = 0.5 + (ham-0.5) * n/(n+5)
Yargı kaynaklı alt puanlar (0-10, gerekçesi raporda; kaynak: research_notes/*):
- gelir, teknik, rekabet, maliyet, surdurulebilirlik
"""
import os, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = pd.read_csv(os.path.join(KOK, "veri", "videolar.csv"))
K = pd.read_csv(os.path.join(KOK, "veri", "kanallar.csv"))
A = pd.read_csv(os.path.join(KOK, "veri", "videolar.csv"))
GRAF = os.path.join(KOK, "grafikler"); os.makedirs(GRAF, exist_ok=True)

ETIKET = {"what_if": "What If (bilimsel varsayım)", "fizik_simulasyon": "3D fizik simülasyonu", "muhendislik_makine": "Mühendislik/makineler",
 "anatomi": "İnsan anatomisi", "uzay": "Uzay/astronomi", "psikoloji": "Psikoloji", "tarih_alternatif": "Tarih/alternatif tarih",
 "ekonomi_finans": "Ekonomi/finans", "gorsel_karsilastirma": "Görsel karşılaştırma", "gizem_korku": "Gizem/korku",
 "hayvanlar": "Hayvanlar", "animasyon_komedi": "Animasyon/komedi", "tatmin_edici": "Tatmin edici simülasyon",
 "teknoloji": "Teknoloji", "otomobil": "Otomobil", "harita_cografya": "Harita/coğrafya", "matematik_gorsel": "Matematik görselleştirme",
 "okyanus_derin_deniz": "Okyanus/derin deniz", "tarih_oncesi_dinozor": "Dinozor/tarih öncesi", "hayatta_kalma": "Hayatta kalma senaryoları"}

# Yargı puanları (0-10). Gerekçeler raporun 6. bölümünde.
YARGI = {  # gelir, teknik, rekabet, maliyet, surdurulebilirlik
 "what_if":              (8, 7, 6, 8, 8),
 "fizik_simulasyon":     (6, 6, 7, 7, 7),
 "muhendislik_makine":   (8, 5, 7, 6, 9),
 "anatomi":              (6, 5, 4, 6, 7),
 "uzay":                 (8, 8, 5, 9, 9),
 "psikoloji":            (7, 8, 4, 9, 6),
 "tarih_alternatif":     (7, 6, 4, 7, 8),
 "ekonomi_finans":       (9, 9, 6, 10, 8),
 "gorsel_karsilastirma": (5, 9, 7, 10, 6),
 "gizem_korku":          (4, 4, 3, 4, 4),
 "hayvanlar":            (4, 3, 3, 3, 5),
 "animasyon_komedi":     (3, 3, 3, 4, 5),
 "tatmin_edici":         (2, 8, 5, 8, 4),
 "teknoloji":            (7, 8, 5, 9, 6),
 "otomobil":             (7, 3, 4, 3, 7),
 "harita_cografya":      (7, 9, 7, 10, 8),
 "matematik_gorsel":     (8, 9, 7, 10, 9),
 "okyanus_derin_deniz":  (7, 7, 6, 8, 8),
 "tarih_oncesi_dinozor": (4, 4, 4, 5, 6),
 "hayatta_kalma":        (6, 6, 5, 7, 7),
}
AGIRLIK = dict(izlenme=20, yeni_kanal=20, gelir=20, teknik=15, rekabet=10, maliyet=10, surdurulebilirlik=5)

def pr(s):  # yüzdelik sıra 0-1
    return s.rank(pct=True, method="average").fillna(0.5)

def metrikler():
    R = V[(V.kaynak == "rss") & (V.yas_gun <= 90) & (V.yas_gun >= 3)].copy()
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from analiz import arama_df
    ay = arama_df(); ay = ay[ay.filtre.isin(["ay", "hafta"])].drop_duplicates(["video_id", "kategori"])
    K["kirilim"] = (K["uzun_maks_izlenme"].fillna(0).combine(K["shorts_maks_izlenme"].fillna(0), max) >= 10000) & \
                   (K["maks_izlenme_abone_orani"] >= 5)
    K["basarisiz"] = K["uzun_medyan_izlenme"].fillna(K["shorts_medyan_izlenme"]) < 100
    rows = []
    for kat in ETIKET:
        k = K[K.kategori == kat]; r = R[R.kanal_id.isin(k.kanal_id)]
        kk = k[k.abone.fillna(0) < 10000]; kr = r[r.kanal_id.isin(kk.kanal_id)]
        a = ay[ay.kategori == kat]
        rows.append(dict(kategori=kat, kanal=len(k), kucuk_kanal=len(kk), video_90g=len(r), kucuk_video_90g=len(kr),
            gunluk_medyan=r.gunluk_ort_izlenme.median(), uzun_medyan=r[r.format == "uzun"].izlenme.median(),
            shorts_medyan=r[r.format == "shorts"].izlenme.median(), arama30_100k_payi=(a.izlenme >= 1e5).mean() if len(a) else np.nan,
            arama30_n=len(a), kucuk_medyan=kr.izlenme.median(), kucuk_10k_payi=(kr.izlenme >= 1e4).mean() if len(kr) else np.nan,
            kucuk_kirilim=kk.kirilim.mean() if len(kk) else np.nan, kucuk_basarisiz=kk.basarisiz.mean() if len(kk) else np.nan,
            begeni_orani=k.begeni_izlenme_orani.median()))
    M = pd.DataFrame(rows).set_index("kategori")
    M["s_izlenme"] = pd.concat([pr(np.log1p(M.gunluk_medyan)), pr(np.log1p(M.uzun_medyan)), pr(np.log1p(M.shorts_medyan)), pr(M.arama30_100k_payi)], axis=1).mean(axis=1)
    ham = pd.concat([pr(np.log1p(M.kucuk_medyan)), pr(M.kucuk_10k_payi), pr(M.kucuk_kirilim), pr(1 - M.kucuk_basarisiz)], axis=1).mean(axis=1)
    M["s_yeni_kanal"] = 0.5 + (ham - 0.5) * M.kucuk_kanal / (M.kucuk_kanal + 5)
    for i, ad in enumerate(["gelir", "teknik", "rekabet", "maliyet", "surdurulebilirlik"]):
        M["s_" + ad] = [YARGI[k][i] / 10 for k in M.index]
    M = M.rename(columns={"s_izlenme": "s_izlenme"})
    return M

def puan(M, w):
    toplam = sum(w.values())
    return sum(M["s_" + ("yeni_kanal" if k == "yeni_kanal" else k)] * v for k, v in w.items()) / toplam * 100

def main():
    M = metrikler()
    M["puan"] = puan(M, AGIRLIK)
    for k, v in AGIRLIK.items():
        M["p_" + k] = (M["s_" + k] * v).round(1)
    M["sira"] = M.puan.rank(ascending=False).astype(int)
    M = M.sort_values("puan", ascending=False)
    M.insert(0, "kategori_adi", [ETIKET[k] for k in M.index])
    M.round(4).to_csv(os.path.join(KOK, "veri", "kategori_puanlari.csv"))

    # Duyarlılık: senaryolar
    senaryo = {"temel": AGIRLIK,
        "esit": {k: 1 for k in AGIRLIK},
        "gelir_agir": dict(izlenme=15, yeni_kanal=15, gelir=35, teknik=10, rekabet=10, maliyet=10, surdurulebilirlik=5),
        "izlenme_agir": dict(izlenme=35, yeni_kanal=25, gelir=10, teknik=10, rekabet=10, maliyet=5, surdurulebilirlik=5),
        "uretilebilirlik_agir": dict(izlenme=15, yeni_kanal=15, gelir=15, teknik=25, rekabet=10, maliyet=15, surdurulebilirlik=5),
        "sadece_veri": dict(izlenme=50, yeni_kanal=50, gelir=0, teknik=0, rekabet=0, maliyet=0, surdurulebilirlik=0),
        "sadece_yargi": dict(izlenme=0, yeni_kanal=0, gelir=20, teknik=15, rekabet=10, maliyet=10, surdurulebilirlik=5)}
    S = pd.DataFrame({ad: puan(M, w).rank(ascending=False).astype(int) for ad, w in senaryo.items()})
    # Monte Carlo: Dirichlet(temel ağırlıklar ölçekli) etrafında 5000 çekiliş
    rng = np.random.default_rng(42); alfa = np.array(list(AGIRLIK.values())) / 2.0
    ilk5 = pd.Series(0, index=M.index); sira_top = pd.Series(0.0, index=M.index)
    N = 5000
    for _ in range(N):
        w = dict(zip(AGIRLIK, rng.dirichlet(alfa)))
        r = puan(M, w).rank(ascending=False)
        ilk5 += (r <= 5); sira_top += r
    S["mc_ilk5_olasiligi"] = (ilk5 / N).round(3); S["mc_ort_sira"] = (sira_top / N).round(2)
    S.insert(0, "kategori_adi", [ETIKET[k] for k in S.index])
    S.sort_values("temel").to_csv(os.path.join(KOK, "veri", "agirlik_duyarlilik.csv"))

    # Dil karşılaştırması (başlık diline göre, son 90 gün RSS)
    R = V[(V.kaynak == "rss") & (V.yas_gun <= 90) & (V.yas_gun >= 3)].copy()
    kd = R.groupby("kanal_id").baslik_dili.agg(lambda x: "tr" if (x == "tr").mean() >= 0.5 else "en")
    R["kanal_dili"] = R.kanal_id.map(kd)
    Kd = K.assign(kanal_dili=K.kanal_id.map(kd))
    D = []
    for d, g in R.groupby("kanal_dili"):
        kk = Kd[(Kd.kanal_dili == d)]
        D.append(dict(dil=d, kanal=g.kanal_id.nunique(), video=len(g), medyan_izlenme=g.izlenme.median(),
                      medyan_gunluk=g.gunluk_ort_izlenme.median(), uzun_medyan=g[g.format == "uzun"].izlenme.median(),
                      shorts_medyan=g[g.format == "shorts"].izlenme.median(), medyan_abone=kk.abone.median(),
                      kucuk_kanal=int((kk.abone < 1e4).sum()), kucuk_medyan=g[g.kanal_id.isin(kk[kk.abone < 1e4].kanal_id)].izlenme.median()))
    pd.DataFrame(D).to_csv(os.path.join(KOK, "veri", "dil_karsilastirma.csv"), index=False)

    # Grafikler (dataviz paleti: series-1 #257de0, metin #191919/#666666, yüzey #ffffff)
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc", "axes.labelcolor": "#191919", "xtick.color": "#666666", "ytick.color": "#191919"})
    m = M.sort_values("puan")
    fig, ax = plt.subplots(figsize=(8, 7), dpi=150)
    renk = ["#257de0" if s <= 5 else "#9db9dc" for s in m.sira]
    ax.barh(m.kategori_adi, m.puan, color=renk, height=0.6)
    for y, v in enumerate(m.puan): ax.text(v + 0.8, y, f"{v:.1f}", va="center", color="#191919", fontsize=9)
    ax.set_xlim(0, 100); ax.set_xlabel("Toplam puan (100 üzerinden)")
    ax.set_title("Kategori puanları — temel ağırlıklar (koyu: ilk 5)", loc="left", color="#191919")
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    ax.grid(axis="x", color="#eeeeee"); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(os.path.join(GRAF, "kategori_puanlari.png")); plt.close(fig)

    s = S.sort_values("mc_ilk5_olasiligi")
    fig, ax = plt.subplots(figsize=(8, 7), dpi=150)
    ax.barh(s.kategori_adi, s.mc_ilk5_olasiligi * 100, color="#257de0", height=0.6)
    for y, v in enumerate(s.mc_ilk5_olasiligi * 100): ax.text(v + 1, y, f"%{v:.0f}", va="center", color="#191919", fontsize=9)
    ax.set_xlim(0, 105); ax.set_xlabel("Rastgele ağırlıklarla ilk 5'e girme olasılığı (%) — 5.000 deneme")
    ax.set_title("Ağırlık duyarlılığı: sıralama ne kadar sağlam?", loc="left", color="#191919")
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color="#eeeeee"); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(os.path.join(GRAF, "agirlik_duyarlilik.png")); plt.close(fig)

    kk = K[(K.abone > 0) & (K.abone < 1e5)].copy()
    kk["medyan"] = kk.uzun_medyan_izlenme.fillna(kk.shorts_medyan_izlenme)
    kk = kk[kk.medyan > 0]
    fig, ax = plt.subplots(figsize=(8, 5.5), dpi=150)
    ax.scatter(kk.abone, kk.medyan, s=22, color="#257de0", alpha=0.7, edgecolors="white", linewidths=0.8)
    x = np.logspace(0, 5, 10); ax.plot(x, x, color="#999999", lw=1, ls="--"); ax.text(2e4, 2.6e4, "izlenme = abone", color="#666666", fontsize=8)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("Abone sayısı (log)"); ax.set_ylabel("Son 15 videonun medyan izlenmesi (log)")
    ax.set_title(f"100K altı {len(kk)} kanal: abone sayısı ile tipik izlenme", loc="left", color="#191919")
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    ax.grid(color="#eeeeee"); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(os.path.join(GRAF, "kucuk_kanallar.png")); plt.close(fig)

    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(M[["kategori_adi", "puan", "p_izlenme", "p_yeni_kanal", "p_gelir", "p_teknik", "p_rekabet", "p_maliyet", "p_surdurulebilirlik", "kanal", "kucuk_kanal", "video_90g"]].round(1).to_string())
    print(S.to_string())
    print(pd.read_csv(os.path.join(KOK, "veri", "dil_karsilastirma.csv")).to_string())
    print(M[["gunluk_medyan", "uzun_medyan", "shorts_medyan", "arama30_100k_payi", "kucuk_medyan", "kucuk_10k_payi", "kucuk_kirilim", "kucuk_basarisiz"]].round(3).to_string())

if __name__ == "__main__":
    main()
