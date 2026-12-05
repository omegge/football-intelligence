"""U5 — "Every Asteroid That Nearly Hit Earth" bilimsel model kütüphanesi.

Veri: NASA/JPL SBDB Close Approach Data API (cad.api), SBDB (sbdb.api), Fireball API, Sentry API.
İndirme: hesap/referans/indirilen_u5/ (erişim zamanı erisim_zamani.txt). Hiçbir yaklaşma uydurulmaz; tümü JPL kaydıdır.

Sınıflar:
  OLCUM     : JPL kaydı ya da yayımlanmış ölçüm (mesafe, hız, H, ateş topu enerjisi)
  ANALITIK  : kapalı formül (yükseklik, enerji korunumu, kütleçekim odaklaması, kinetik enerji)
  KABA      : varsayıma duyarlı tahmin (H'den çap: yansıtıcılık bilinmiyorsa 0,05–0,25 aralığı verilir)
Bilinçli olarak YAPILMAYANLAR:
  - "Çarpsaydı şehri yok ederdi" türü hasar/kayıp tahmini yapılmaz (doğrulanmamış felaket senaryosu).
  - Gelecekteki çarpma olasılığı hesaplanmaz; yalnızca JPL Sentry'nin yayımladığı değerler aktarılır.
  - 1900–1999 yaklaşmaları sonradan keşfedilen cisimlerin yörüngesinden GERİYE hesaplanmıştır; o yıllarda kimse görmedi.
    Yıllık sayıdaki artış asteroit sayısının değil, gözlem kapasitesinin artışıdır.
Kaynaklar: hesap/referans/indirilen_u5/KAYNAKLAR.md
"""
from __future__ import annotations
import collections, json, math, os

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERI = os.path.join(KOK, "hesap", "referans", "indirilen_u5")

# --- Sabitler (NASA NSSDC Earth fact sheet; IAU) ---
AU_KM = 149597870.7
GM_DUNYA = 398600.4418           # km³/s²
R_DUNYA = 6371.0                 # km, ortalama
R_EKVATOR = 6378.137             # km
LD_KM = 384399.0                 # Ay'ın ortalama uzaklığı (JPL CAD "LD")
KT_J = 4.184e12                  # 1 kiloton TNT
# --- Wikipedia (erişim 2026-12-05) ---
REF_GEO_YUKSEKLIK = 35786.0      # "Geostationary orbit"
REF_ISS_YUKSEKLIK = (413.0, 423.0)  # "International Space Station": perige 413, apoje 423 km (erişim 2026-12-05)
REF_APOPHIS_YUZEY = 31600.0      # "99942 Apophis": 13 Nis 2029, yüzeyden ~31.600 km
REF_APOPHIS_ALBEDO = (0.35, 0.10)
REF_VT4_YUZEY = 370.0            # "2020 VT4": yüzeyden 370 km (Wikipedia, yuvarlanmış)
REF_CEL_CAP = (17.0, 20.0)       # "Chelyabinsk meteor": NASA tahmini 17–20 m
REF_CEL_KUTLE_T = 10000.0        # aynı sayfa: son tahmin ~10.000 ton
REF_YR4_MAX = 0.031              # "2024 YR4": 18 Şub 2025'te %3,1, 23 Şub'da dışlandı
ALBEDO_ARALIK = (0.05, 0.25)     # VARSAYIM: tipik NEO geometrik yansıtıcılık aralığı (C türü koyu → S türü parlak)
YOGUNLUK = 3300.0                # kg/m³ — VARSAYIM: taşlı (LL kondrit benzeri); Chelyabinsk için literatür ~3,3 g/cm³


def yukle(ad):
    return json.load(open(os.path.join(VERI, ad)))


def tablo(ad):
    j = yukle(ad); return [dict(zip(j["fields"], r)) for r in j["data"]]


# ---------------------------------------------------------------- formüller
def yukseklik_km(dist_au, r=R_DUNYA):
    """JPL CAD 'dist' yer merkezinden (nominal) uzaklıktır; yüzeyden yükseklik = d − R."""
    return float(dist_au) * AU_KM - r


def kacis_hizi(r_km):
    return math.sqrt(2 * GM_DUNYA / r_km)


def v_rel_enerjiden(v_inf, r_km):
    """Enerji korunumu: v² = v∞² + 2GM/r (iki cisim, Dünya'ya göre)."""
    return math.sqrt(v_inf ** 2 + 2 * GM_DUNYA / r_km)


def odak_carpani(v_inf):
    """Kütleçekim odaklaması: etkin hedef yarıçapı R·√(1 + v_esc²/v∞²)."""
    return math.sqrt(1 + kacis_hizi(R_DUNYA) ** 2 / v_inf ** 2)


def cap_H(H, p):
    """Wikipedia 'Absolute magnitude': D(km) = 1329/√p · 10^(−H/5)."""
    return 1329.0 / math.sqrt(p) * 10 ** (-H / 5)


def cap_aralik_m(H):
    return tuple(cap_H(H, p) * 1000 for p in (ALBEDO_ARALIK[1], ALBEDO_ARALIK[0]))  # parlak → küçük, koyu → büyük


def ateştopu_carpma_kt(e_isinim_J):
    """JPL Fireball sayfasındaki ampirik ilişki (Brown vd. 2002): E_çarpma(kt) = 8,2508 · E_ışınım(kt)^0,885."""
    return 8.2508 * (e_isinim_J / KT_J) ** 0.885


def kutle_enerjiden(e_kt, v_kms):
    return 2 * e_kt * KT_J / (v_kms * 1e3) ** 2


def cap_kutleden(m, rho=YOGUNLUK):
    return (6 * m / (math.pi * rho)) ** (1 / 3)


def kinetik_kt(cap_m, v_kms, rho=YOGUNLUK):
    m = rho * math.pi / 6 * cap_m ** 3
    return 0.5 * m * (v_kms * 1e3) ** 2 / KT_J


# ---------------------------------------------------------------- ateş topu konumları
OKYANUS_PAYI = 0.708             # Wikipedia "Earth": yüzeyin %70,8'i okyanus


def _kara_poligonlari():
    g = json.load(open(os.path.join(KOK, "public", "harita", "ne_50m_land.geojson")))  # Natural Earth 1:50m kara (kamu malı)
    P = []
    for f in g["features"]:
        geo = f["geometry"]; cs = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
        for p in cs:
            xs = [q[0] for q in p[0]]; ys = [q[1] for q in p[0]]
            P.append((min(xs), max(xs), min(ys), max(ys), p[0], p[1:]))
    return P


def _halka_icinde(x, y, r):
    c = False; j = len(r) - 1
    for i in range(len(r)):
        xi, yi = r[i]; xj, yj = r[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: c = not c
        j = i
    return c


def kara_mi(lon, lat, P=None):
    P = P or _kara_poligonlari()
    return any(a <= lon <= b and c <= lat <= d and _halka_icinde(lon, lat, r) and not any(_halka_icinde(lon, lat, h) for h in hs) for a, b, c, d, r, hs in P)


def atestopu_konumlari():
    out = []
    for x in tablo("fireball.json"):
        if not (x["lat"] and x["lon"]): continue
        la = float(x["lat"]) * (1 if x["lat-dir"] == "N" else -1); lo = float(x["lon"]) * (1 if x["lon-dir"] == "E" else -1)
        out.append([round(lo, 1), round(la, 1), float(x["impact-e"]), int(x["date"][:4])])
    return out


# ---------------------------------------------------------------- veri özetleri
def gecmis():
    r = tablo("cad_1LD_gecmis.json")
    for x in r:
        x["km"] = float(x["dist"]) * AU_KM; x["yuk"] = x["km"] - R_DUNYA; x["yil"] = int(x["cd"][:4])
    return r


def sbdb(des):
    f = os.path.join(VERI, "sbdb", des.replace(" ", "_") + ".json"); j = json.load(open(f))
    return {"ad": j["object"]["fullname"].strip(), "ilk_gozlem": j["orbit"]["first_obs"], "son_gozlem": j["orbit"]["last_obs"]}


def hepsi():
    g = gecmis(); en = sorted(g, key=lambda x: x["km"])
    yil = collections.Counter(x["yil"] for x in g)
    on_yil = collections.Counter(x["yil"] // 10 * 10 for x in g)
    gel = tablo("cad_1LD_gelecek.json")
    apo = next(x for x in gel if x["des"] == "99942")
    apo_km = float(apo["dist"]) * AU_KM
    fb = tablo("fireball.json"); cel = max(fb, key=lambda x: float(x["impact-e"]))
    cel_m = kutle_enerjiden(float(cel["impact-e"]), float(cel["vel"]))
    yakin10 = []
    for x in en[:10]:
        H = float(x["h"]); a, b = cap_aralik_m(H)
        yakin10.append(dict(ad=x["des"], tarih=x["cd"], yukseklik_km=round(x["yuk"]), v_kms=round(float(x["v_rel"]), 1), H=H, cap_m=[round(a, 1), round(b, 1)]))
    olay = {}
    for des in ("2020 VT4", "2025 UC11", "2025 TF", "2020 QG", "2024 XA", "2008 TC3", "2019 MO", "99942", "2024 YR4"):
        try: olay[des] = sbdb(des)
        except Exception: pass
    fk = atestopu_konumlari(); P = _kara_poligonlari()
    kara_n = sum(kara_mi(x[0], x[1], P) for x in fk)
    json.dump(fk, open(os.path.join(KOK, "src", "veri", "u5_atestopu.json"), "w"), separators=(",", ":"))
    s = yukle("sentry.json")
    sm = max(s["data"], key=lambda x: float(x["ip"])); sb = [x for x in s["data"] if float(x["diameter"] or 0) >= 0.14]
    buyuk = []
    for x in tablo("cad_buyuk_005au.json"):
        km = float(x["dist"]) * AU_KM
        if km < LD_KM: buyuk.append(dict(ad=x["des"], tarih=x["cd"], yil=int(x["cd"][:4]), ld=round(km / LD_KM, 3), H=float(x["h"])))
    buyuk.sort(key=lambda x: x["tarih"][:4] + x["tarih"][4:])
    AY = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}
    once2000 = [x for x in g if x["yil"] < 2000]; aninda = []; gk_liste = []
    for x in once2000:
        fo = json.load(open(os.path.join(VERI, "sbdb", x["des"].replace(" ", "_") + ".json")))["orbit"]["first_obs"]
        if fo <= f'{x["cd"][:4]}-{AY[x["cd"][5:8]]:02d}-{x["cd"][9:11]}': aninda.append(x["des"])
        gk_liste.append([x["yil"], round(int(fo[:4]) + (int(fo[5:7]) - 1) / 12, 2), round(float(x["dist"]) * AU_KM / LD_KM, 3)])
    sonradan = []
    for x in buyuk:
        if x["yil"] >= 2027: continue
        f = os.path.join(VERI, "sbdb", x["ad"].replace(" ", "_") + ".json")
        if os.path.exists(f):
            ilk = json.load(open(f))["orbit"]["first_obs"]; x["ilk_gozlem"] = ilk
            if int(ilk[:4]) > x["yil"] or (int(ilk[:4]) == x["yil"] and ilk[5:7] > {"Jan":"01","Feb":"02","Mar":"03","Apr":"04","May":"05","Jun":"06","Jul":"07","Aug":"08","Sep":"09","Oct":"10","Nov":"11","Dec":"12"}[x["tarih"][5:8]]):
                sonradan.append(x["ad"])
    D = lambda d, s_, a="", k="": dict(deger=d, sinif=s_, aciklama=a, kaynak=k)
    o = dict(
        kayit_sayisi_1LD=D(len(g), "OLCUM", "1900-01-01 – 2026-12-05 arası Ay mesafesinin içinden geçişler", "JPL CAD"),
        on_yil_sayisi=D(dict(sorted(on_yil.items())), "OLCUM", "1900–1999 kayıtları geriye hesap", "JPL CAD"),
        yil_sayisi_2000=D({y: yil[y] for y in range(2000, 2027)}, "OLCUM", "2026 kısmi yıl (5 Ara'ya kadar)", "JPL CAD"),
        en_yakin10=D(yakin10, "OLCUM", "yükseklik = yer merkezi uzaklığı − 6371 km; çap H'den, yansıtıcılık 0,05–0,25 (KABA)", "JPL CAD"),
        en_yakin_km=D(round(en[0]["yuk"]), "OLCUM", en[0]["des"] + " " + en[0]["cd"], "JPL CAD"),
        apophis_merkez_km=D(round(apo_km), "OLCUM", apo["cd"], "JPL CAD"),
        apophis_yuzey_km=D(round(apo_km - R_EKVATOR), "ANALITIK", "merkez − ekvator yarıçapı", "JPL CAD"),
        apophis_cap_km=D(0.34, "OLCUM", "JPL SBDB", "JPL SBDB"),
        geo_merkez_km=D(R_EKVATOR + REF_GEO_YUKSEKLIK, "ANALITIK", "", "Wikipedia"),
        gelecek_liste=D(sorted([[round(int(x["cd"][:4]) + (AY[x["cd"][5:8]] - 1) / 12, 2), round(float(x["dist"]) * AU_KM / LD_KM, 3), float(x["h"])] for x in gel]), "OLCUM", "[yıl, uzaklık Ay mesafesi, H]", "JPL CAD"),
        sentry_dagilim=D({str(k): sum(1 for x in s["data"] if math.floor(math.log10(float(x["ip"]))) == k) for k in range(-11, 0)}, "OLCUM", "log10(kümülatif olasılık) tabanına göre cisim sayısı", "JPL Sentry"),
        sentry_buyuk_olasiliklar=D(sorted(float(x["ip"]) for x in sb), "OLCUM", "tahmini çapı ≥ 140 m olanların kümülatif olasılıkları", "JPL Sentry"),
        gelecek_1LD_sayisi=D(len(gel), "OLCUM", "2026-12-05 – 2100 arası, bilinen cisimler", "JPL CAD"),
        cel_carpma_kt=D(float(cel["impact-e"]), "OLCUM", cel["date"], "JPL Fireball"),
        cel_hiz_kms=D(float(cel["vel"]), "OLCUM", "", "JPL Fireball"),
        cel_cap_m=D(round(cap_kutleden(cel_m), 1), "ANALITIK", "kütle = 2E/v², yoğunluk 3300 kg/m³ (VARSAYIM)", "hesap"),
        ateştopu_sayisi=D(len(fb), "OLCUM", "1988'den beri hükümet sensörlerinin kaydettiği ateş topları", "JPL Fireball"),
        odak_carpani_12kms=D(round(odak_carpani(12.0), 2), "ANALITIK", "v∞ = 12 km/s için etkin hedef yarıçapı / R", "hesap"),
        sentry_sayisi=D(int(s["count"]), "OLCUM", "Sentry risk listesindeki cisim sayısı (erişim anı)", "JPL Sentry"),
        yr4_max=D(REF_YR4_MAX, "OLCUM", "18 Şub 2025, 23 Şub'da dışlandı", "Wikipedia"),
        olaylar=D(olay, "OLCUM", "ilk gözlem tarihleri", "JPL SBDB"),
        vt4_yukseklik_km=D(round(next(x for x in g if x["des"] == "2020 VT4")["yuk"]), "OLCUM", "2020-11-13", "JPL CAD"),
        vt4_kesif_saat_sonra=D(15, "OLCUM", "ATLAS-MLO, en yakın geçişten 15 saat sonra", "Wikipedia 2020 VT4"),
        uc11_cap_m=D(yakin10[0]["cap_m"], "KABA", "H=34,06; yansıtıcılık 0,05–0,25", "hesap"),
        buyuk_1LD=D(buyuk, "OLCUM", "H ≤ 22 (yansıtıcılık 0,14 ile ≈ 140 m ve üstü) ve ≤ 1 Ay mesafesi, 1900–2100", "JPL CAD"),
        once2000=D(len(once2000), "OLCUM", "1900–1999 ≤1 LD geçişleri", "JPL CAD"),
        once2000_liste=D(sorted(gk_liste), "OLCUM", "[geçiş yılı, SBDB ilk gözlem yılı (ay kesri), uzaklık Ay mesafesi]", "JPL CAD + SBDB"),
        once2000_aninda=D(aninda, "OLCUM", "SBDB ilk gözlemi geçiş gününde ya da önce olanlar", "JPL SBDB first_obs"),
        buyuk_sonradan=D(sonradan, "OLCUM", "1900–2026 büyük geçişlerden ilk gözlemi geçişten SONRA olanlar", "JPL SBDB first_obs"),
        buyuk_1LD_gecmis_sayi=D(sum(1 for x in buyuk if x["yil"] < 2027), "OLCUM", "1900–2026", "JPL CAD"),
        buyuk_1LD_gelecek_sayi=D(sum(1 for x in buyuk if x["yil"] >= 2027), "OLCUM", "2027–2100", "JPL CAD"),
        h22_cap_m=D(round(cap_H(22, 0.14) * 1000), "ANALITIK", "H = 22, yansıtıcılık 0,14", "hesap"),
        tahmin_edilen_carpma=D(13, "OLCUM", "2008 TC3 (7 Eki 2008) – 2026-09-06; ortalama tespit→çarpma ≈ 9 saat", "Wikipedia Asteroid impact prediction (erişim 2026-12-05)"),
        tahmin_ort_saat=D(9, "OLCUM", "", "Wikipedia Asteroid impact prediction"),
        tc3_kesif_saat_once=D(20, "OLCUM", "Mount Lemmon, 6 Eki 2008 06:39 UTC", "Wikipedia 2008 TC3"),
        tc3_meteorit=D([600, 10.5], "OLCUM", "yaklaşık 600 meteorit, toplam 10,5 kg (Almahata Sitta)", "Wikipedia 2008 TC3"),
        uc11_kesif_saat_once=D(7, "OLCUM", "", "Wikipedia 2025 UC11"),
        duende_saat_sonra=D(16, "OLCUM", "Chelyabinsk, 367943 Duende geçişinden 16 saat önce", "Wikipedia Asteroid impact prediction"),
        wn5_2028=D(dict(km=round(float(next(x for x in gel if x["des"] == "153814")["dist"]) * AU_KM), cap_km=0.932, tarih="2028-Jun-26"), "OLCUM", "", "JPL CAD/SBDB"),
        atestopu_konumlu=D(len(fk), "OLCUM", "konumu verilmiş ateş topu kayıtları", "JPL Fireball"),
        atestopu_okyanus_payi=D(round(1 - kara_n / len(fk), 3), "ANALITIK", "Natural Earth 1:50m kara poligonlarıyla nokta-poligon testi", "hesap"),
        sentry_binde_bir_alti=D(round(sum(float(x["ip"]) < 1e-3 for x in s["data"]) / len(s["data"]), 3), "ANALITIK", "kümülatif olasılığı 1/1000'in altında olanların payı", "JPL Sentry"),
        sentry_en_yuksek=D(dict(ad=sm["des"], olasilik=round(float(sm["ip"]), 3), cap_m=round(float(sm["diameter"]) * 1000), aralik=sm["range"]), "OLCUM", "", "JPL Sentry"),
        sentry_buyuk_sayi=D(len(sb), "OLCUM", "tahmini çapı ≥ 140 m olanlar", "JPL Sentry"),
        sentry_buyuk_en_yuksek=D(round(max(float(x["ip"]) for x in sb), 5), "OLCUM", "", "JPL Sentry"),
        sentry_torino_sifir_ustu=D(sum(1 for x in s["data"] if x["ts_max"] not in ("0", None)), "OLCUM", "Torino ölçeği > 0 olan cisim sayısı", "JPL Sentry"),
        apophis_sentryde=D(any(x["des"] == "99942" for x in s["data"]), "OLCUM", "2021'de risk listesinden çıkarıldı (Wikipedia)", "JPL Sentry"),
    )
    json.dump(o, open(os.path.join(KOK, "src", "veri", "u5_modeller.json"), "w"), ensure_ascii=False, indent=1)
    # Sahne noktaları: [yıl+yıl kesri, LD cinsinden yer merkezi uzaklığı, H] — tüm 1 LD kayıtları
    import datetime as _dt
    ay = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
    def kesir(cd):
        t = _dt.datetime(int(cd[:4]), ay[cd[5:8]], int(cd[9:11])); y0 = _dt.datetime(t.year, 1, 1)
        return round(t.year + (t - y0).days / 365.25, 4)
    nok = sorted([[kesir(x["cd"]), round(x["km"] / LD_KM, 4), float(x["h"])] for x in g])
    json.dump(nok, open(os.path.join(KOK, "src", "veri", "u5_noktalar.json"), "w"), separators=(",", ":"))
    return o


if __name__ == "__main__":
    o = hepsi()
    for k, v in o.items():
        d = v["deger"]; print(k, "=", json.dumps(d, ensure_ascii=False)[:300], f"[{v['sinif']}]")
