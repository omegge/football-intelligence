"""Ham veriden CSV'leri ve kategori özetlerini üretir.

Çıktılar (veri/):
- videolar.csv       : video düzeyi (RSS + arama sonuçları), her alan için veri durumu
- kanallar.csv       : kanal düzeyi metrikler
- kategori_ozet.csv  : kategori x dil özetleri (puanlamanın sayısal girdileri)
- shorts_raf.csv     : arama sayfasındaki Shorts raflarından izlenme dağılımı (tarih/kanal yok)
"""
import json, os, re, sys
from datetime import datetime, timezone
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analiz import sayi, goreli_gun, sure_sn, baslik_kancasi, dil, arama_df, HAM

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(KOK, "veri")

def gorsel_tarz_tahmini(metin):
    t = (metin or "").lower(); k = []
    for anahtar, et in [(r"\b3d\b|blender|cgi|render", "3d"), (r"simulat", "simulasyon"), (r"\bai\b|artificial intelligence|yapay zeka|midjourney|sora|veo", "yz_uretim"),
                        (r"stick|çöp adam", "cop_adam"), (r"\bmap|harita", "harita"), (r"animat|animasyon|cartoon|çizgi", "animasyon"),
                        (r"documentary|belgesel", "belgesel"), (r"comparison|karşılaştır", "karsilastirma_grafik"), (r"podcast|reaction|vlog", "konusmali")]:
        if re.search(anahtar, t): k.append(et)
    return "|".join(k) if k else "belirsiz"

def main():
    ara = arama_df()
    ara = ara[ara["filtre"].isin(["ay", "hafta", "yil"])].copy()
    # kanalın birincil kategorisi = arama sonuçlarında en sık göründüğü kategori
    kat_kanal = ara.dropna(subset=["kanal_id"]).groupby("kanal_id")["kategori"].agg(lambda x: x.value_counts().index[0])
    dil_kanal = ara.dropna(subset=["kanal_id"]).groupby("kanal_id")["dil_sorgu"].agg(lambda x: x.value_counts().index[0])

    kanallar = [json.loads(s) for s in open(os.path.join(HAM, "kanallar.jsonl"))]
    vrows, krows = [], []
    for k in kanallar:
        cid = k["kanal_id"]
        abone, abone_d = sayi((k.get("abone_metni") or "") + " subscribers") if k.get("abone_metni") else (None, None)
        vsay, _ = sayi(k.get("video_sayisi_metni")) if k.get("video_sayisi_metni") else (None, None)
        sureler = {v["video_id"]: v.get("sure") for v in k.get("videolar_sekmesi", [])}
        tarz = gorsel_tarz_tahmini((k.get("kanal_adi") or "") + " " + (k.get("aciklama") or ""))
        rss = []
        for e in k.get("rss", []):
            if not e.get("video_id"): continue
            yayin = datetime.fromisoformat(e["yayin"]) if e.get("yayin") else None
            yas = (datetime(2026, 11, 29, 1, 0, tzinfo=timezone.utc) - yayin).total_seconds() / 86400 if yayin else None
            fmt = "shorts" if "/shorts/" in (e.get("link") or "") else "uzun"
            s = sure_sn(sureler.get(e["video_id"])) if fmt == "uzun" else None
            izl = int(e["izlenme"]) if e.get("izlenme") else None
            rss.append(dict(video_id=e["video_id"], video_url=e.get("link"), baslik=e.get("baslik"), kaynak="rss",
                            yayin_tarihi=e.get("yayin"), yayin_tarihi_durumu="dogrulanmis", yas_gun=round(yas, 2) if yas is not None else None,
                            izlenme=izl, izlenme_durumu="dogrulanmis" if izl is not None else "veri_yok",
                            begeni=int(e["begeni_rss"]) if e.get("begeni_rss") else None,
                            begeni_durumu="dogrulanmis_rss_starRating" if e.get("begeni_rss") else "veri_yok",
                            format=fmt, sure_sn=s, sure_durumu=("dogrulanmis" if s else ("shorts_<=180sn" if fmt == "shorts" else "veri_yok"))))
        df = pd.DataFrame(rss)
        if len(df):
            for fmt, g in df.groupby("format"):
                med = g["izlenme"].median()
                df.loc[g.index, "kanal_format_medyan_izlenme"] = med
                df.loc[g.index, "kanal_normaline_gore_kat"] = (g["izlenme"] / med).round(2) if med and med > 0 else np.nan
            for c, v in dict(kanal_id=cid, kanal_adi=k.get("kanal_adi"), kanal_abone=abone,
                             kanal_abone_durumu=("dogrulanmis" if abone_d == "dogrulanmis" else "tahmin_yuvarlanmis") if abone is not None else "veri_yok_gizli",
                             kategori=kat_kanal.get(cid), sorgu_dili=dil_kanal.get(cid), gorsel_tarz_tahmini=tarz).items():
                df[c] = v
            vrows.append(df)
        # kanal özeti
        uz = df[df["format"] == "uzun"] if len(df) else df
        sh = df[df["format"] == "shorts"] if len(df) else df
        en_eski = df["yas_gun"].max() if len(df) else None
        krows.append(dict(kanal_id=cid, kanal_url=f"https://www.youtube.com/channel/{cid}", kanal_adi=k.get("kanal_adi"),
            kategori=kat_kanal.get(cid), sorgu_dili=dil_kanal.get(cid), baslik_dili=(dil(" ".join(df["baslik"].fillna(""))) if len(df) else None),
            abone=abone, abone_durumu=("tahmin_yuvarlanmis" if abone_d == "tahmin_yuvarlanmis" else abone_d) if abone is not None else "veri_yok_gizli",
            toplam_video=vsay, rss_video=len(df), rss_uzun=len(uz), rss_shorts=len(sh),
            rss_kapsam_gun=round(en_eski, 1) if en_eski is not None else None,
            haftalik_yukleme=round(len(df) / max(en_eski, 7) * 7, 2) if en_eski else None,
            uzun_medyan_izlenme=uz["izlenme"].median() if len(uz) else None, uzun_maks_izlenme=uz["izlenme"].max() if len(uz) else None,
            shorts_medyan_izlenme=sh["izlenme"].median() if len(sh) else None, shorts_maks_izlenme=sh["izlenme"].max() if len(sh) else None,
            medyan_izlenme_abone_orani=(df["izlenme"].median() / abone) if (len(df) and abone) else None,
            maks_izlenme_abone_orani=(df["izlenme"].max() / abone) if (len(df) and abone) else None,
            begeni_izlenme_orani=(df["begeni"].sum() / df["izlenme"].sum()) if (len(df) and df["izlenme"].sum()) else None,
            gorsel_tarz_tahmini=tarz, aciklama=(k.get("aciklama") or "")[:200].replace("\n", " "), toplama_utc=k.get("toplama_utc")))
    V = pd.concat(vrows, ignore_index=True) if vrows else pd.DataFrame()
    K = pd.DataFrame(krows)

    # arama sonuçlarından gelen (RSS'te olmayan) videolar
    a = ara.dropna(subset=["kanal_id"]).drop_duplicates("video_id").copy()
    a = a[~a["video_id"].isin(set(V["video_id"]))] if len(V) else a
    ab = K.set_index("kanal_id")["abone"].to_dict()
    A = pd.DataFrame(dict(video_id=a["video_id"], video_url="https://www.youtube.com/watch?v=" + a["video_id"], baslik=a["baslik"],
        kaynak="arama_" + a["filtre"], yayin_tarihi=None, yayin_tarihi_durumu="tahmin_goreli:" + a["yayin_goreli"].fillna("yok"),
        yas_gun=a["yas_gun_tahmini"], izlenme=a["izlenme"], izlenme_durumu=a["izlenme_durumu"].fillna("veri_yok"),
        begeni=None, begeni_durumu="veri_yok", format=np.where(a["sure_sn"].fillna(9999) <= 180, "shorts_olasi", "uzun"),
        sure_sn=a["sure_sn"], sure_durumu=np.where(a["sure_sn"].notna(), "dogrulanmis", "veri_yok"),
        kanal_id=a["kanal_id"], kanal_adi=a["kanal_adi"], kanal_abone=a["kanal_id"].map(ab),
        kanal_abone_durumu=np.where(a["kanal_id"].map(ab).notna(), "tahmin_yuvarlanmis", "veri_yok_kanal_ornekleme_disi"),
        kategori=a["kategori"], sorgu_dili=a["dil_sorgu"]))
    V = pd.concat([V, A], ignore_index=True)
    V["gunluk_ort_izlenme"] = (V["izlenme"] / V["yas_gun"].clip(lower=1)).round(1)
    V["gunluk_ort_durumu"] = np.where(V["kaynak"] == "rss", "hesaplanan_dogrulanmis_girdiler", "hesaplanan_tahmini_yas")
    V["izlenme_abone_orani"] = (V["izlenme"] / V["kanal_abone"]).round(3)
    V["baslik_dili"] = V["baslik"].apply(dil)
    V["baslik_kancasi"] = V["baslik"].apply(baslik_kancasi)
    V["ilk_saniyeler_kancasi"] = "veri_yok_izleme_sayfasi_bot_dogrulamasi"
    V["yorum_sayisi"] = None; V["yorum_durumu"] = "veri_yok_izleme_sayfasi_bot_dogrulamasi"
    V["yas_penceresi"] = pd.cut(V["yas_gun"], [-1, 7, 30, 90, 365, 1e5], labels=["0-7g", "8-30g", "31-90g", "91-365g", ">365g"])
    sira = ["video_url", "video_id", "baslik", "kategori", "sorgu_dili", "baslik_dili", "format", "yayin_tarihi", "yayin_tarihi_durumu", "yas_gun", "yas_penceresi",
            "izlenme", "izlenme_durumu", "gunluk_ort_izlenme", "gunluk_ort_durumu", "begeni", "begeni_durumu", "yorum_sayisi", "yorum_durumu",
            "sure_sn", "sure_durumu", "kanal_id", "kanal_adi", "kanal_abone", "kanal_abone_durumu", "izlenme_abone_orani",
            "kanal_format_medyan_izlenme", "kanal_normaline_gore_kat", "gorsel_tarz_tahmini", "baslik_kancasi", "ilk_saniyeler_kancasi", "kaynak"]
    V[sira].to_csv(os.path.join(OUT, "videolar.csv"), index=False)
    K.to_csv(os.path.join(OUT, "kanallar.csv"), index=False)

    # Shorts raf dağılımı
    r = arama_df(); r = r[r["filtre"].str.contains("shortsraf")].drop_duplicates("video_id")
    r[["kategori", "dil_sorgu", "sorgu", "filtre", "video_id", "baslik", "izlenme", "izlenme_durumu"]].assign(
        video_url="https://www.youtube.com/shorts/" + r["video_id"]).to_csv(os.path.join(OUT, "shorts_raf.csv"), index=False)

    # Kategori özeti: son 90 gün RSS videoları + kanal düzeyi küçük kanal metrikleri
    R = V[(V["kaynak"] == "rss") & (V["yas_gun"] <= 90)].copy()
    rows = []
    for (kat, dl), g in K.groupby(["kategori", "sorgu_dili"]):
        rv = R[R["kanal_id"].isin(g["kanal_id"])]
        kucuk = g[g["abone"].fillna(0) < 10000]
        kv = rv[rv["kanal_id"].isin(kucuk["kanal_id"])]
        rows.append(dict(kategori=kat, dil=dl, kanal=len(g), kucuk_kanal=len(kucuk), video_90g=len(rv),
            uzun_90g=int((rv["format"] == "uzun").sum()), shorts_90g=int((rv["format"] == "shorts").sum()),
            medyan_izlenme_uzun_90g=rv.loc[rv["format"] == "uzun", "izlenme"].median(),
            medyan_izlenme_shorts_90g=rv.loc[rv["format"] == "shorts", "izlenme"].median(),
            medyan_gunluk_izlenme_90g=rv["gunluk_ort_izlenme"].median(),
            kucuk_kanal_medyan_izlenme_90g=kv["izlenme"].median(),
            kucuk_kanal_10k_ustu_video_payi=(kv["izlenme"] >= 10000).mean() if len(kv) else None,
            kucuk_kanal_100_alti_video_payi=(kv["izlenme"] < 100).mean() if len(kv) else None,
            kucuk_kanal_kirilim_orani=(kucuk["maks_izlenme_abone_orani"] >= 1).mean() if len(kucuk) else None,
            kucuk_kanal_basarisiz_orani=((kucuk["uzun_medyan_izlenme"].fillna(kucuk["shorts_medyan_izlenme"]) < 100)).mean() if len(kucuk) else None,
            medyan_begeni_orani=g["begeni_izlenme_orani"].median(), medyan_haftalik_yukleme=g["haftalik_yukleme"].median()))
    pd.DataFrame(rows).round(4).to_csv(os.path.join(OUT, "kategori_ozet.csv"), index=False)
    print("videolar:", len(V), "rss:", int((V.kaynak == "rss").sum()), "kanallar:", len(K))

if __name__ == "__main__":
    main()
