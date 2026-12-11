"""U6 (K1) — "Every Rocket Ever Flown, Compared at True Scale" model kütüphanesi.

Veri (erişim zamanı: hesap/referans/indirilen_u6/erisim_zamani.txt; kaynak listesi KAYNAKLAR.md):
  A) Wikipedia "Comparison of orbital launch systems" (Current + Rockets in flight testing) ve
     "Comparison of retired orbital launch systems" tabloları -> roketler.json (hesap/u6_veri.py ayrıştırır)
  B) Her roketin kendi Wikipedia makalesindeki Infobox rocket (boy/çap/kütle) -> çapraz kontrol
  C) Template:Falcon rocket statistics (expandtemplates): Falcon 9 Block 5 ve Falcon Heavy fırlatma sayısı
  D) Yapı yükseklikleri: Statue of Liberty, Big Ben, Galata Tower, Great Pyramid of Giza (Wikipedia)

Sınıflar: OLCUM (yayımlanmış değer), SAYIM (veriden sayma/toplama), ANALITIK (kapalı formül/regresyon).
Bilinçli olarak YAPILMAYANLAR:
  - "Her roket" = bu iki Wikipedia tablosundaki YÖRÜNGEYE fırlatma denemesi yapmış yapılandırmalar (413).
    Sondaj roketleri, füzeler, yalnızca alt-yörünge uçmuş ve henüz uçmamış roketler dahil değildir. Videoda söylenir.
  - Tablo bir yapılandırmayı (ör. Atlas V 401 / 551) ayrı satır sayar; "roket ailesi" sayısı değildir.
  - İki Wikipedia kaynağı boyda %3'ten fazla ayrışırsa roket 'iki_kaynak_farkli' işaretlenir; anlatımda adı geçen
    roketlerde yalnızca iki kaynağın uyuştuğu değerler kullanılır.
  - Çap verisi olmayan roket çizimde 'çap bilinmiyor' (kesikli çizgi) gösterilir; çap uydurulmaz.
"""
from __future__ import annotations
import collections, json, math, os

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERI = os.path.join(KOK, "hesap", "referans", "indirilen_u6")

FT = 0.3048
# --- D) Yapılar (Wikipedia, erişim indirilen_u6/erisim_zamani.txt) ---
REF_YAPI = {
    "ozgurluk_heykeli": {"en": "Statue of Liberty (ground to torch)", "tr": "Özgürlük Heykeli (zeminden meşaleye)",
                         "m": (305 + 1 / 12) * FT, "kaynak": "Statue of Liberty: 305 ft 1 in"},
    "big_ben": {"en": "Big Ben (Elizabeth Tower)", "tr": "Big Ben (Elizabeth Kulesi)", "m": 316 * FT,
                "kaynak": "Big Ben: 316 ft"},
    "galata": {"en": "Galata Tower", "tr": "Galata Kulesi", "m": 62.59, "kaynak": "Galata Tower: 62.59 m (zeminden çatı ucuna)"},
    "piramit": {"en": "Great Pyramid of Giza (original)", "tr": "Büyük Giza Piramidi (özgün)", "m": 146.6,
                "kaynak": "Great Pyramid of Giza: özgün 146.6 m, bugün 138.5 m"},
}
# --- C) Template:Falcon rocket statistics, expandtemplates API (wiki/Falcon_istatistik_genisletilmis.txt) ---
EK_FIRLATMA = {"Falcon 9 Block 5": 651, "Falcon Heavy": 14}
# --- Makale bilgileri (Wikipedia) ---
REF_SOYUZ_U = 786            # "Soyuz-U" infobox: 786 fırlatma (+1 rampada kayıp sayılmaz)
REF_SS520 = {"boy_m": 9.5, "tarih": "2018-02-03", "yuk_kg": 4,
             "kaynak": "S-Series (rocket family): SS-520-5, 3 Şub 2018, TRICOM-1R 3U CubeSat yörüngede"}
REF_SPUTNIK1 = {"cap_m": 0.585, "kutle_kg": 83.6, "kaynak": "Sputnik 1"}


def yukle():
    return json.load(open(os.path.join(VERI, "roketler.json")))


def kayitlar():
    d = yukle()
    out = []
    for k in d["kayitlar"]:
        k = dict(k)
        if k["firlatma"] is None and k["ad"] in EK_FIRLATMA:
            k["firlatma"] = float(EK_FIRLATMA[k["ad"]])
            k["firlatma_kaynak"] = "Template:Falcon rocket statistics"
        k["boy_m"] = k["yukseklik_max_m"]
        o = k.get("makale_olcu") or {}
        mh = o.get("height") if o.get("durum") == "ok" else None
        lo, hi = k["yukseklik_min_m"], k["yukseklik_max_m"]
        if mh and lo:
            k["iki_kaynak"] = ("uyumlu" if any(lo * 0.97 <= x <= hi * 1.03 for x in mh)
                               or (len(mh) == 2 and mh[0] <= hi and mh[1] >= lo) else "farkli")
        else:
            k["iki_kaynak"] = "tek_kaynak"
        cap = o.get("diameter") if o.get("durum") == "ok" else None
        k["cap_m"] = max(cap) if cap else None
        kut = o.get("mass") if o.get("durum") == "ok" else None
        k["kutle_kg"] = max(kut) if kut else None
        out.append(k)
    return out


def boy_rekoru(K):
    """İlk uçuş yılına göre 'o güne kadar uçmuş en uzun roket' rekor zinciri."""
    zincir, enb = [], 0.0
    for k in sorted([k for k in K if k["boy_m"] and k["ilk_ucus"]], key=lambda k: (k["ilk_ucus"], -k["boy_m"])):
        if k["boy_m"] > enb + 1e-9:
            enb = k["boy_m"]
            zincir.append({"yil": k["ilk_ucus"], "ad": k["ad"], "boy_m": k["boy_m"], "iki_kaynak": k["iki_kaynak"]})
    return zincir


def loglog_fit(xs, ys):
    lx = [math.log10(x) for x in xs]; ly = [math.log10(y) for y in ys]
    n = len(lx); mx = sum(lx) / n; my = sum(ly) / n
    sxx = sum((a - mx) ** 2 for a in lx); sxy = sum((a - mx) * (b - my) for a, b in zip(lx, ly))
    b = sxy / sxx; a = my - b * mx
    syy = sum((c - my) ** 2 for c in ly)
    r2 = sxy * sxy / (sxx * syy)
    return a, b, r2


def hepsi():
    K = kayitlar()
    o = {}
    def koy(ad, deger, sinif, kaynak):
        o[ad] = {"deger": deger, "sinif": sinif, "kaynak": kaynak}

    boyl = [k for k in K if k["boy_m"]]
    koy("roket_sayisi", len(K), "SAYIM", "Wikipedia iki karşılaştırma tablosu, yörünge denemesi yapmış yapılandırmalar")
    koy("durum_sayilari", dict(collections.Counter(k["durum"] for k in K)), "SAYIM", "aynı")
    koy("boyu_bilinen", len(boyl), "SAYIM", "aynı")
    ik = collections.Counter(k["iki_kaynak"] for k in K)
    koy("iki_kaynak_durumu", dict(ik), "SAYIM", "tablo boyu vs makale infobox boyu (±%3)")
    koy("cap_bilinen", sum(1 for k in K if k["cap_m"]), "SAYIM", "makale infobox")

    sirali = sorted(boyl, key=lambda k: -k["boy_m"])
    koy("en_uzun_5", [{"ad": k["ad"], "boy_m": k["boy_m"], "ilk": k["ilk_ucus"], "iki_kaynak": k["iki_kaynak"],
                        "makale_boy": (k.get("makale_olcu") or {}).get("height")} for k in sirali[:5]], "OLCUM", "tablo")
    koy("en_kisa_5", [{"ad": k["ad"], "boy_m": k["boy_m"], "ilk": k["ilk_ucus"], "firlatma": k["firlatma"]}
                      for k in sirali[-5:][::-1]], "OLCUM", "tablo")
    koy("ss520", REF_SS520, "OLCUM", REF_SS520["kaynak"])

    fir = [k for k in K if k["firlatma"]]
    toplam = sum(k["firlatma"] for k in fir)
    koy("toplam_firlatma", int(toplam), "SAYIM", "tablo 'launches' sütunu + EK_FIRLATMA (Falcon şablonu)")
    koy("firlatmasi_bilinmeyen", [k["ad"] for k in K if not k["firlatma"]], "SAYIM", "tabloda boş")
    en_cok = sorted(fir, key=lambda k: -k["firlatma"])[:8]
    koy("en_cok_ucan", [{"ad": k["ad"], "firlatma": int(k["firlatma"]), "boy_m": k["boy_m"], "yillar": [k["ilk_ucus"], k["son_ucus"]]}
                        for k in en_cok], "SAYIM", "tablo")
    tek = [k for k in K if k["firlatma"] == 1]
    koy("tek_ucus_sayisi", len(tek), "SAYIM", "tablo: yalnızca 1 fırlatma yapmış yapılandırma")
    # en çok uçanların payı
    ilk10 = sum(k["firlatma"] for k in sorted(fir, key=lambda k: -k["firlatma"])[:10])
    koy("ilk10_payi", ilk10 / toplam, "SAYIM", "en çok uçan 10 yapılandırmanın toplam fırlatmadaki payı")

    # ülke: tablo kodları birleştirilir
    ESLE = {"USSR": "SSCB/Rusya", "RUS": "SSCB/Rusya", "USSR RUS": "SSCB/Rusya", "UKR": "Ukrayna", "USA": "ABD",
            "CHN": "Çin", "JPN": "Japonya", "JAP": "Japonya", "IND": "Hindistan", "France": "Avrupa", "FRA": "Avrupa",
            "Europe": "Avrupa", "ITA": "Avrupa", "EUR": "Avrupa", "GER": "Avrupa", "UK": "Birleşik Krallık", "IRN": "İran",
            "KOR": "Güney Kore", "PRK": "Kuzey Kore", "ISR": "İsrail", "BRA": "Brezilya", "NZL": "Yeni Zelanda", "AUS": "Avustralya"}
    def ulke(ham):
        h = (ham or "").replace("/", " ").split()
        h = list(dict.fromkeys(h))  # 'Israel Israel' -> 'Israel'
        EK = {"IRI": "İran", "Israel": "İsrail", "Italy": "Avrupa", "North": "Kuzey Kore", "Korea": None}
        ad = [ESLE.get(x) or EK.get(x, x) for x in h]
        ad = [a for a in dict.fromkeys(ad) if a]
        if not ad:
            return "?"
        return ad[0] if len(ad) == 1 else " + ".join(ad)
    ulke_say, ulke_fir = collections.Counter(), collections.Counter()
    for k in K:
        u = ulke(k["ulke"])
        ulke_say[u] += 1
        ulke_fir[u] += k["firlatma"] or 0
    koy("ulke_yapilandirma", dict(ulke_say.most_common()), "SAYIM", "tablo 'Origin' (karma kökenler ham kodla kalır)")
    koy("ulke_firlatma", {a: int(b) for a, b in ulke_fir.most_common()}, "SAYIM", "aynı")

    koy("boy_rekor_zinciri", boy_rekoru(K), "SAYIM", "tablo boyu, ilk uçuş yılına göre")
    on = collections.defaultdict(list)
    for k in boyl:
        if k["ilk_ucus"]:
            on[k["ilk_ucus"] // 10 * 10].append(k["boy_m"])
    koy("on_yil_medyan_boy", {str(d): {"n": len(v), "medyan_m": sorted(v)[len(v) // 2]} for d, v in sorted(on.items())},
        "SAYIM", "ilk uçuş on yılı")

    uc = sum(k["boy_m"] for k in boyl)
    koy("uc_uca_km", uc / 1000, "ANALITIK", "boyu bilinen tüm yapılandırmaların boy toplamı")

    # boy-yük ilişkisi (yalnızca LEO yükü ve boy ikisi de olanlar)
    xy = [(k["boy_m"], k["leo_kg"]) for k in K if k["boy_m"] and k["leo_kg"] and k["leo_kg"] > 0]
    a, b, r2 = loglog_fit([x for x, _ in xy], [y for _, y in xy])
    koy("boy_yuk_fit", {"n": len(xy), "a": a, "us": b, "r2": r2}, "ANALITIK",
        "log10(LEO kg) = a + us·log10(boy m); en küçük kareler")

    sat = next(k for k in K if k["ad"] == "Saturn V")
    yap = {}
    for ad, y in REF_YAPI.items():
        yap[ad] = dict(y, saturn_orani=sat["boy_m"] / y["m"])
    koy("yapilar", yap, "OLCUM", "Wikipedia yapı makaleleri")
    koy("soyuz_u", {"tablo": next(k["firlatma"] for k in K if k["ad"] == "Soyuz-U"), "makale": REF_SOYUZ_U}, "OLCUM",
        "iki Wikipedia sayfası")
    koy("sputnik1", REF_SPUTNIK1, "OLCUM", REF_SPUTNIK1["kaynak"])

    os.makedirs(os.path.join(KOK, "src", "veri"), exist_ok=True)
    json.dump(o, open(os.path.join(KOK, "src", "veri", "u6_modeller.json"), "w"), ensure_ascii=False, indent=1)
    cizim = [{"ad": k["ad"], "boy": round(k["boy_m"], 2), "cap": round(k["cap_m"], 2) if k["cap_m"] else None,
              "ulke": ulke(k["ulke"]), "ilk": k["ilk_ucus"], "son": k["son_ucus"],
              "fir": int(k["firlatma"]) if k["firlatma"] else None, "durum": k["durum"], "k2": k["iki_kaynak"]}
             for k in sorted(boyl, key=lambda k: (k["ilk_ucus"] or 9999, k["ad"]))]
    json.dump(cizim, open(os.path.join(KOK, "src", "veri", "u6_roketler.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    return o


if __name__ == "__main__":
    for k, v in hepsi().items():
        print(k, "=", json.dumps(v["deger"], ensure_ascii=False)[:400], f"[{v['sinif']}]")
