"""U7 video verisi: src/veri/u7_modeller.json.

Girdi (hepsi bu depoda, kaynaklı):
  hesap/referans/indirilen_u7/u7_sonuc.json   (hesap/u7_model.py çıktısı, 6/6 test)
  hesap/referans/indirilen_u7/u7_talep.json   (araç sayıları + kaynak cümleleri)
  hesap/referans/indirilen_u7/cikis_*.json    (OSM idari sınır geçişleri, hesap/u7_veri.py)
Bu betik YENİ SAYI ÜRETMEZ: yalnızca seçer, birim çevirir (saat→gün) ve harita için yerel km izdüşümü yapar.
"""
import json, math, os

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(KOK, "hesap", "referans", "indirilen_u7")
ANA = ("motorway", "trunk", "primary")
AD = {"istanbul": ("Istanbul", "İstanbul"), "mexico": ("Mexico City", "Mexico City"), "moskova": ("Moscow", "Moskova"),
      "berlin": ("Berlin", "Berlin"), "newyork": ("New York City", "New York"), "londra": ("London", "Londra"),
      "seul": ("Seoul", "Seul"), "tokyo": ("Tokyo (23 wards)", "Tokyo (23 ilçe)"), "paris": ("Paris", "Paris"),
      "la": ("Los Angeles", "Los Angeles")}


def izdusum(lon, lat, lon0, lat0):
    """Yerel eşdikdörtgen izdüşüm (km); harita çizimi içindir."""
    return [round((lon - lon0) * 111.32 * math.cos(math.radians(lat0)), 2), round((lat - lat0) * 110.57, 2)]


def iskelet_yolu(k, lon0, lat0, tol=0.15):
    """Sınır içindeki motorway/trunk çizgileri → km cinsinden tek SVG yol dizgesi (y kuzeye; bileşen ters çevirir). Yalnızca görsel."""
    import sys; sys.path.insert(0, os.path.join(KOK, "hesap")); from u7_veri import sadelestir
    import numpy as np
    parcalar = []
    for cz in json.load(open(os.path.join(D, "iskelet", f"{k}.json"))):
        q = sadelestir(np.array([izdusum(x, y, lon0, lat0) for x, y in cz]), tol)
        if len(q) >= 2 and np.hypot(*(q[-1] - q[0])) + len(q) > 2.3:
            parcalar.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in q))
    return "".join(parcalar)


def main():
    sonuc = json.load(open(os.path.join(D, "u7_sonuc.json")))
    out = {"_not": "Kaynak: hesap/u7_video_veri.py; sayılar u7_sonuc.json / u7_talep.json / cikis_*.json'dan kopyalanır.",
           "akis_arac_sa_serit": {"deger": 600, "kaynak": "Dixit, Wolshon, Montz 2011 (TRB; OpenAlex W277532857): MSEFR, ters yön yokken"},
           "akis_ters_yon": {"deger": 800, "kaynak": "aynı kaynak: ters yönde 800–1000 araç/sa/şerit; alt değer kullanıldı"},
           "planli_kalkis_sa": {"deger": 12, "kaynak": "senaryo varsayımı: araçların %90'ı 12 saat içinde yola çıkar (Rayleigh dağılımı)"},
           "rita": {"kisi_milyon": {"deger": [2.5, 3.7]}, "kuyruk_mil": {"deger": 100}, "olum": {"deger": 107},
                    "i45_arac": {"deger": 150000}, "i45_mil": {"deger": 30},
                    "kaynak": "en.wikipedia.org Hurricane_Rita_evacuation ve Hurricane_Rita (ham metin, wiki/), erişim 2026-12-06"},
           "mississauga": {"kisi": {"deger": 218000}, "nufus": {"deger": 284000}, "saat": {"deger": 20},
                           "kaynak": "en.wikipedia.org 1979_Mississauga_train_derailment (Havey vd. 1980, s. 6)"},
           "sehirler": {}}
    for k, (en, tr) in AD.items():
        s = sonuc[k]; c = json.load(open(os.path.join(D, f"cikis_{k}.json")))
        sc = s["senaryo"]; lon0, lat0 = c["merkez"]
        cikis = [dict(xy=izdusum(g["lon"], g["lat"], lon0, lat0), serit=g["serit"], sinif=g["sinif"], ad=g["ref"] or g["ad"])
                 for g in c["gecisler"] if g["sinif"] in ANA and not g["siyirma"]]
        assert sum(x["serit"] for x in cikis) == sc["planli_12sa"]["serit"], k  # harita ile hesap aynı şeritleri gösterir
        out["sehirler"][k] = {
            "ad": {"en": en, "tr": tr},
            "arac": {"deger": s["arac"], "kaynak": s["kaynak"]},
            "serit": {"deger": sc["planli_12sa"]["serit"]},
            "serit_ters": {"deger": sc["ters_yon"]["serit"]},
            "serit_tum": {"deger": sc["tum_yollar"]["serit"]},
            "kapasite_arac_sa": {"deger": sc["planli_12sa"]["kapasite_arac_sa"]},
            "t90_ani": {"deger": sc["en_iyi_ani"]["t90_sa"]},
            "t90_planli": {"deger": sc["planli_12sa"]["t90_sa"]},
            "t90_planli_gun": {"deger": [round(x / 24, 1) for x in sc["planli_12sa"]["t90_sa"]]},
            "t90_ters": {"deger": sc["ters_yon"]["t90_sa"]},
            "t90_tum": {"deger": sc["tum_yollar"]["t90_sa"]},
            "alan_km2": {"deger": c["sinir"]["alan_km2"]},
            "osm": {"relation": c["sinir"]["osm_relation"], "kesit": c["kesit"], "kesit_tarihi": c["kesit_tarihi"]},
            "iskelet": iskelet_yolu(k, lon0, lat0),
            "sinir": [[izdusum(x, y, lon0, lat0) for x, y in h] for h in c["sinir_cizgi"]],
            "cikislar": cikis,
        }
    sira = sorted(out["sehirler"], key=lambda k: out["sehirler"][k]["t90_planli"]["deger"][1])
    out["sira"] = sira
    json.dump(out, open(os.path.join(KOK, "src", "veri", "u7_modeller.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    for k in sira:
        v = out["sehirler"][k]
        print(f"{k:9s} araç {v['arac']['deger']} şerit {v['serit']['deger']:3d} t90 {v['t90_planli']['deger']} sa = {v['t90_planli_gun']['deger']} gün")


if __name__ == "__main__":
    main()
