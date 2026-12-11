"""U5 modellerinin bağımsız referanslarla ve JPL verisinin iç tutarlılığıyla testi. Çalıştır: python3 hesap/test_u5_modeller.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u5_modeller as m

EN = {
 "Apophis 2029 yüzey uzaklığı vs Wikipedia 31.600 km": "Apophis 2029 surface distance vs Wikipedia 31,600 km",
 "Apophis 2029 GEO yörüngesinin içinden geçer": "Apophis 2029 passes inside geostationary orbit",
 "2020 VT4 yüksekliği vs Wikipedia 370 km": "2020 VT4 altitude vs Wikipedia 370 km",
 "H→çap formülü + ölçülmüş albedo vs JPL Apophis çapı": "H→diameter formula + measured albedo vs JPL Apophis diameter",
 "H→çap formülü vs JPL 2001 WN5 çapı (albedo aralığı içinde)": "H→diameter vs JPL 2001 WN5 diameter (within albedo range)",
 "Enerji korunumu: JPL v_rel vs √(v∞²+2GM/r), tüm 1 LD kayıtları": "Energy conservation: JPL v_rel vs √(v∞²+2GM/r), all 1 LD records",
 "Ateş topu: ampirik formül vs JPL Chelyabinsk 441 kt": "Fireball: empirical formula vs JPL Chelyabinsk 441 kt",
 "Chelyabinsk çapı (enerji+hızdan) vs Wikipedia 17–20 m": "Chelyabinsk diameter (from energy+speed) vs Wikipedia 17–20 m",
 "Chelyabinsk kütlesi vs Wikipedia ~10.000 t": "Chelyabinsk mass vs Wikipedia ~10,000 t",
 "2020 VT4 yaklaşmadan SONRA keşfedildi (SBDB ilk gözlem)": "2020 VT4 discovered AFTER the approach (SBDB first observation)",
 "1 LD kayıt sayısı: CAD sorgusu vs veri satırları": "1 LD record count: CAD query vs data rows",
 "Kütleçekim odaklaması: v∞→∞ iken çarpan → 1": "Gravitational focusing: factor → 1 as v∞ → ∞",
 "Büyük (H≤22) 1 LD geçişlerin hepsinde SBDB ilk gözlem kaydı var": "Every large (H≤22) pass within 1 LD has an SBDB first-observation date",
 "10 büyük geçişten 9'u ancak geçtikten sonra görüldü (yalnız 2005 YU55 önceden)": "9 of 10 large passes were seen only afterwards (only 2005 YU55 in advance)",
 "H=22 → ≈140 m (yansıtıcılık 0,14; «potansiyel tehlikeli» tanımındaki 140 m)": "H=22 → ≈140 m (reflectivity 0.14; the 140 m «potentially hazardous» threshold)",
 "Ateş topları rastgele düşer: okyanus payı vs yüzey payı %70,8 (±2σ)": "Fireballs fall at random: ocean share vs 70.8% of surface (±2σ)",
 "Nokta-poligon: Ankara ve Sahra kara, Pasifik ve Atlas ortası okyanus": "Point-in-polygon: Ankara and Sahara land, mid-Pacific and mid-Atlantic ocean",
 "2000 öncesi 100 geçişin 97'si o anda görülmedi (geriye hesap)": "97 of 100 pre-2000 passes were not seen at the time (back-calculated)",
 "Apophis Sentry risk listesinde değil (100 yıl çarpma dışlandı)": "Apophis not on Sentry risk list (impact ruled out for 100 years)",
 "Sentry: ≥140 m cisimlerin hepsinde olasılık < 1/1000, en yüksek olasılık küçük bir kayada, Torino hepsi 0": "Sentry: every ≥140 m object below 1 in 1,000; highest chance on a small rock; Torino all 0",
}
SONUC = []
def test(ad, kosul, detay):
    SONUC.append(dict(test=ad, gecti=bool(kosul), detay=detay)); print(("GEÇTİ " if kosul else "KALDI ") + ad + " — " + detay)

o = m.hepsi()
a = o["apophis_yuzey_km"]["deger"]
test("Apophis 2029 yüzey uzaklığı vs Wikipedia 31.600 km", abs(a / m.REF_APOPHIS_YUZEY - 1) < 0.01, f"{a} km")
test("Apophis 2029 GEO yörüngesinin içinden geçer", o["apophis_merkez_km"]["deger"] < o["geo_merkez_km"]["deger"], f"{o['apophis_merkez_km']['deger']} < {o['geo_merkez_km']['deger']:.0f} km (merkezden)")
g = {x["des"]: x for x in m.gecmis()}
v = g["2020 VT4"]["yuk"]
test("2020 VT4 yüksekliği vs Wikipedia 370 km", abs(v - m.REF_VT4_YUZEY) < 15, f"{v:.0f} km")
d = m.cap_H(19.09, m.REF_APOPHIS_ALBEDO[0])
test("H→çap formülü + ölçülmüş albedo vs JPL Apophis çapı", abs(d / 0.34 - 1) < 0.05, f"{d*1000:.0f} m vs 340 m")
lo, hi = m.cap_aralik_m(18.28)
test("H→çap formülü vs JPL 2001 WN5 çapı (albedo aralığı içinde)", lo <= 932 <= hi, f"{lo:.0f}–{hi:.0f} m ∋ 932 m")
r = m.tablo("cad_1LD_gecmis.json"); hata = []; bos = sum(x["v_inf"] is None for x in r)
for x in [x for x in r if x["v_inf"] is not None]:
    rk = float(x["dist"]) * m.AU_KM; hata.append(abs(m.v_rel_enerjiden(float(x["v_inf"]), rk) / float(x["v_rel"]) - 1))
test("Enerji korunumu: JPL v_rel vs √(v∞²+2GM/r), tüm 1 LD kayıtları", max(hata) < 0.01, f"{len(hata)} kayıt ({bos} kayıtta v∞ yok), en büyük fark %{max(hata)*100:.2f}")
fb = max(m.tablo("fireball.json"), key=lambda x: float(x["impact-e"]))
e = m.ateştopu_carpma_kt(float(fb["energy"]) * 1e10)
test("Ateş topu: ampirik formül vs JPL Chelyabinsk 441 kt", abs(e / 441 - 1) < 0.02, f"{e:.0f} kt")
c = o["cel_cap_m"]["deger"]
test("Chelyabinsk çapı (enerji+hızdan) vs Wikipedia 17–20 m", m.REF_CEL_CAP[0] <= c <= m.REF_CEL_CAP[1], f"{c} m (yoğunluk 3300 kg/m³ varsayımı)")
km = m.kutle_enerjiden(441, 18.6) / 1000
test("Chelyabinsk kütlesi vs Wikipedia ~10.000 t", abs(km / m.REF_CEL_KUTLE_T - 1) < 0.15, f"{km:,.0f} t".replace(",", "."))
ilk = o["olaylar"]["deger"]["2020 VT4"]["ilk_gozlem"]
test("2020 VT4 yaklaşmadan SONRA keşfedildi (SBDB ilk gözlem)", ilk > "2020-11-13", f"yaklaşma 2020-11-13, ilk gözlem {ilk}")
j = m.yukle("cad_1LD_gecmis.json")
test("1 LD kayıt sayısı: CAD sorgusu vs veri satırları", int(j["count"]) == len(j["data"]), f"{j['count']} = {len(j['data'])}")
test("Kütleçekim odaklaması: v∞→∞ iken çarpan → 1", abs(m.odak_carpani(1e6) - 1) < 1e-6 and m.odak_carpani(5) > m.odak_carpani(20), f"5 km/s: {m.odak_carpani(5):.2f}, 20 km/s: {m.odak_carpani(20):.2f}")

test("Apophis Sentry risk listesinde değil (100 yıl çarpma dışlandı)", o["apophis_sentryde"]["deger"] is False, f"Sentry {o['sentry_sayisi']['deger']} cisim, 99942 yok")
ss = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hesap", "referans", "indirilen_u5", "sentry.json")))["data"]
sb_ = [float(x["ip"]) for x in ss if float(x["diameter"] or 0) >= 0.14]; smx = max(ss, key=lambda x: float(x["ip"]))
test("Sentry: ≥140 m cisimlerin hepsinde olasılık < 1/1000, en yüksek olasılık küçük bir kayada, Torino hepsi 0", max(sb_) < 1e-3 and float(smx["diameter"]) < 0.02 and all(x["ts_max"] in ("0", None) for x in ss) and sum(float(x["ip"]) < 1e-3 for x in ss) / len(ss) > 0.98,
     f"{len(sb_)} büyük cisim, en yüksek {max(sb_):.1e}; tepe {smx['des']} {float(smx['ip']):.3f}, {float(smx['diameter'])*1000:.0f} m; <1/1000 payı %{sum(float(x['ip']) < 1e-3 for x in ss) / len(ss)*100:.1f}")
b = o["buyuk_1LD"]["deger"]; gec = [x for x in b if x["yil"] < 2027]
test("Büyük (H≤22) 1 LD geçişlerin hepsinde SBDB ilk gözlem kaydı var", all("ilk_gozlem" in x for x in gec), f"{len(gec)} geçiş")
test("10 büyük geçişten 9'u ancak geçtikten sonra görüldü (yalnız 2005 YU55 önceden)", len(o["buyuk_sonradan"]["deger"]) == 9 and "308635" not in o["buyuk_sonradan"]["deger"], f"{len(o['buyuk_sonradan']['deger'])}/{len(gec)}")
test("H=22 → ≈140 m (yansıtıcılık 0,14; «potansiyel tehlikeli» tanımındaki 140 m)", abs(o["h22_cap_m"]["deger"] - 140) < 5, f"{o['h22_cap_m']['deger']} m")
import math as _m
op = o["atestopu_okyanus_payi"]["deger"]; n = o["atestopu_konumlu"]["deger"]; se = _m.sqrt(m.OKYANUS_PAYI * (1 - m.OKYANUS_PAYI) / n)
test("Ateş topları rastgele düşer: okyanus payı vs yüzey payı %70,8 (±2σ)", abs(op - m.OKYANUS_PAYI) < 2 * se, f"{n} konum: %{op*100:.1f} (beklenen %70,8 ± {2*se*100:.1f})")
test("Nokta-poligon: Ankara ve Sahra kara, Pasifik ve Atlas ortası okyanus", m.kara_mi(32.85, 39.93) and m.kara_mi(10.0, 23.0) and not m.kara_mi(-150.0, 0.0) and not m.kara_mi(-30.0, 30.0), "4/4 nokta doğru")
test("2000 öncesi 100 geçişin 97'si o anda görülmedi (geriye hesap)", o["once2000"]["deger"] == 100 and len(o["once2000_aninda"]["deger"]) == 3, f"o anda görülen: {', '.join(o['once2000_aninda']['deger'])}")
gc = sum(x["gecti"] for x in SONUC)
print(f"\n{gc}/{len(SONUC)} test geçti")
kok = m.KOK
json.dump(dict(gecen=gc, toplam=len(SONUC), testler=SONUC), open(os.path.join(kok, "hesap", "referans", "u5_model_testleri.json"), "w"), ensure_ascii=False, indent=1)
import re
en_d0 = lambda s: s.replace("yoğunluk 3300 kg/m³ varsayımı", "density 3,300 kg/m³ assumed").replace("kayıtta v∞ yok", "records without v∞").replace("kayıt", "records").replace("en büyük fark", "largest difference").replace("yaklaşma", "approach").replace("ilk gözlem", "first observation").replace("merkezden", "from centre").replace("cisim, 99942 yok", "objects, 99942 absent").replace(" geçiş", " passes").replace("konum:", "locations:").replace("beklenen", "expected").replace("nokta doğru", "points correct").replace("o anda görülen", "seen at the time").replace("büyük cisim", "large objects").replace("en yüksek", "highest").replace("tepe", "top").replace("payı", "share").replace("70,8", "70.8")
en_d = lambda s: re.sub(r"%(\d+(?:[.,]\d+)?)", r"\1%", en_d0(s))
json.dump([dict(ad=x["test"], ad_en=EN.get(x["test"], x["test"]), gecti=x["gecti"], detay=x["detay"], detay_en=en_d(x["detay"])) for x in SONUC],
          open(os.path.join(kok, "src", "veri", "u5_testler.json"), "w"), ensure_ascii=False, indent=1)
sys.exit(0 if gc == len(SONUC) else 1)
