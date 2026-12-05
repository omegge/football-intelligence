"""Öğrenme modülü: videoların özellikleri ile kanal normaline göre performansı arasındaki ilişkiyi ölçer ve
sonraki içerik kararlarına (süre, başlık kancası, kategori, format) öneri üretir.

Veri kaynağı:
  --kaynak pazar  : ../ai-video-arastirma/veri/videolar.csv (rakip/pazar verisi, RSS ile doğrulanmış izlenmeler)
  --kaynak kanal  : kayit/performans/*.json (kendi kanalımızın YouTube Analytics verisi — kanal yayına girince)
Yöntem: performans = log(izlenme / kanalın aynı formattaki medyanı). Her özellik değeri için medyan etki,
bootstrap %90 güven aralığı ve örneklem sayısı; küçük örneklemler (n<30) 'yetersiz veri' olarak işaretlenir.
Bu bir korelasyon analizidir; nedensellik iddia etmez.
"""
import json, os, sys
import numpy as np, pandas as pd

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pazar_verisi():
    v = pd.read_csv(os.path.join(KOK, "..", "ai-video-arastirma", "veri", "videolar.csv"))
    v = v[(v.kaynak == "rss") & (v.yas_gun >= 7) & (v.yas_gun <= 120) & (v.kanal_normaline_gore_kat > 0)].copy()
    v["perf"] = np.log(v.kanal_normaline_gore_kat)
    v["sure_bandi"] = pd.cut(v.sure_sn, [0, 180, 480, 720, 1200, 2400, 1e6], labels=["<3dk", "3-8dk", "8-12dk", "12-20dk", "20-40dk", ">40dk"]).astype(str)
    v.loc[v.format == "shorts", "sure_bandi"] = "shorts"
    v["kanca"] = v.baslik_kancasi.fillna("duz_bilgi").str.split("|")
    return v


def etki(df, kolon, rng, B=400):
    rows = []
    for deger, g in df.groupby(kolon):
        p = g.perf.values
        if len(p) < 5: continue
        boots = [np.median(rng.choice(p, len(p))) for _ in range(B)]
        rows.append({"ozellik": kolon, "deger": str(deger), "n": int(len(p)), "medyan_kat": round(float(np.exp(np.median(p))), 3),
                     "gu90_alt": round(float(np.exp(np.percentile(boots, 5))), 3), "gu90_ust": round(float(np.exp(np.percentile(boots, 95))), 3),
                     "durum": "yeterli" if len(p) >= 30 else "yetersiz_veri"})
    return rows


def main(kaynak="pazar"):
    rng = np.random.default_rng(0)
    if kaynak != "pazar":
        raise SystemExit("Kanal verisi henüz yok (kanal yayında değil). Kanal açılınca: sistem/youtube.py analitik → kayit/performans/")
    v = pazar_verisi()
    sonuc = []
    sonuc += etki(v, "sure_bandi", rng)
    sonuc += etki(v.explode("kanca"), "kanca", rng)
    sonuc += etki(v, "kategori", rng)
    df = pd.DataFrame(sonuc)
    # Öneriler: güven aralığının alt sınırı 1'in üstünde olan (kanal normalinden güvenilir biçimde iyi) değerler
    oneriler = df[(df.durum == "yeterli") & (df.gu90_alt > 1.0)].sort_values("medyan_kat", ascending=False)
    kacin = df[(df.durum == "yeterli") & (df.gu90_ust < 1.0)].sort_values("medyan_kat")
    cikti = {"kaynak": kaynak, "video_sayisi": int(len(v)), "yontem": "log(izlenme / kanal-format medyanı); bootstrap %90 GA; korelasyon, nedensellik değil",
             "etkiler": sonuc, "guclu_olumlu": oneriler.to_dict("records"), "guclu_olumsuz": kacin.to_dict("records")}
    os.makedirs(os.path.join(KOK, "kayit"), exist_ok=True)
    json.dump(cikti, open(os.path.join(KOK, "kayit", f"ogrenme_{kaynak}.json"), "w"), ensure_ascii=False, indent=1)
    pd.set_option("display.width", 200)
    print(f"{len(v)} video")
    print(df.sort_values(["ozellik", "medyan_kat"], ascending=[True, False]).to_string(index=False))
    print("\nGüvenilir olumlu:", [(r["ozellik"], r["deger"], r["medyan_kat"]) for r in oneriler.to_dict("records")])
    print("Güvenilir olumsuz:", [(r["ozellik"], r["deger"], r["medyan_kat"]) for r in kacin.to_dict("records")])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "pazar")
