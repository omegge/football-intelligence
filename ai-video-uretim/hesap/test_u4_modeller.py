"""U4 modellerinin bağımsız referanslarla ve iç tutarlılıkla testi. Çalıştır: python3 hesap/test_u4_modeller.py"""
import json, os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u4_modeller as m

EN = {
 "1 AU ışık süresi vs Wikipedia 499 sn": "Light time for 1 AU vs Wikipedia 499 s",
 "Yörünge hızı √(GM/a) vs NASA 29,78 km/s": "Orbital speed √(GM/a) vs NASA 29.78 km/s",
 "Dünya Hill yarıçapı vs Wikipedia 1,5 milyon km": "Earth's Hill radius vs Wikipedia 1.5 million km",
 "Güneş/Ay gelgit oranı vs Wikipedia %46": "Sun/Moon tide ratio vs Wikipedia 46%",
 "Ay'ın hızı Dünya'dan kaçış hızının altında (bağlı kalır)": "Moon's speed below escape speed (stays bound)",
 "Jeotermal akı 47 TW / yüzey vs 91,6 mW/m²": "Geothermal flux 47 TW / area vs 91.6 mW/m²",
 "Kara cisim sıcaklığı vs NASA 254 K": "Black-body temperature vs NASA 254 K",
 "Teğet yol: formül vs adım adım": "Straight-line path: formula vs step-by-step",
 "Yer ısı iletimi: sayısal vs erfc çözümü": "Ground heat conduction: numerical vs erfc solution",
 "Buz büyümesi: sayısal vs Stefan formülü": "Ice growth: numerical vs Stefan formula",
 "Işınımla soğuma: sayısal vs kapalı çözüm": "Radiative cooling: numerical vs closed form",
 "Kara kolonu enerji korunumu": "Land column energy conservation",
 "İnce karışık katman daha hızlı soğur (30 < 70 < 200 m)": "Thinner mixed layer cools faster (30 < 70 < 200 m)",
 "Kaya özellikleri ±%50: 1. yıl kara sıcaklığı farkı": "Rock properties ±50%: year-1 land temperature spread",
 "Jeotermal denge sıcaklığı azotun yoğuşma sıcaklığının altında": "Geothermal equilibrium below nitrogen's condensation point",
}
SONUC = []
def test(ad, kosul, detay):
    SONUC.append(dict(test=ad, gecti=bool(kosul), detay=detay)); print(("GEÇTİ " if kosul else "KALDI ") + ad + " — " + detay)

# --- Bağımsız referanslar ---
t = m.isik_suresi(m.AU)
test("1 AU ışık süresi vs Wikipedia 499 sn", abs(t / m.REF_ISIK_AU_SN - 1) < 0.002, f"{t:.1f} sn")
v = m.yorunge_hizi()
test("Yörünge hızı √(GM/a) vs NASA 29,78 km/s", abs(v / m.REF_YORUNGE_HIZI - 1) < 0.005, f"{v/1e3:.2f} km/s")
h = m.hill_yaricapi()
test("Dünya Hill yarıçapı vs Wikipedia 1,5 milyon km", abs(h / 1e3 / m.REF_HILL_KM - 1) < 0.05, f"{h/1e9:.2f} milyon km")
g = m.gelgit_orani()
test("Güneş/Ay gelgit oranı vs Wikipedia %46", abs(g / m.REF_GELGIT_ORAN - 1) < 0.03, f"%{g*100:.1f}")
b, vk = m.ay_bagli_mi()
test("Ay'ın hızı Dünya'dan kaçış hızının altında (bağlı kalır)", b, f"{m.REF_AY_HIZ/1e3:.2f} < {vk/1e3:.2f} km/s")
q = m.jeotermal_aki()
test("Jeotermal akı 47 TW / yüzey vs 91,6 mW/m²", abs(q * 1e3 / m.REF_JEOTERMAL_MW - 1) < 0.015, f"{q*1e3:.1f} mW/m²")
T = m.karacisim_sicakligi()
test("Kara cisim sıcaklığı vs NASA 254 K", abs(T / m.REF_KARACISIM_K - 1) < 0.005, f"{T:.1f} K")

# --- İç tutarlılık ---
x, y, dt, n = m.AU, 0.0, 3600.0, 0
while math.hypot(x, y) < 228.0e9:
    y += m.REF_YORUNGE_HIZI * dt; n += 1
test("Teğet yol: formül vs adım adım", abs(n * dt / m.yaricapa_varis(228.0e9) - 1) < 0.001, f"Mars yörüngesine {m.yaricapa_varis(228.0e9)/86400:.1f} gün")

# erfc: yüzey T0'dan Ts'ye adımla indirilir; derinlik z'de T = Ts + (T0−Ts)·erf(z/2√(κt))
tt = m.zaman_izgarasi(30 * 86400, 600, 10.0)
r = m.kara_kolonu(tt, sabit_Ts=200.0, q_alt=0.0)
kappa = m.KAYA_K / m.KAYA_RHOC; zi = np.argmin(abs(r["z"] - 1.0)); z = r["z"][zi]
analitik = 200.0 + (m.T0 - 200.0) * math.erf(z / (2 * math.sqrt(kappa * tt[-1])))
test("Yer ısı iletimi: sayısal vs erfc çözümü", abs((r["T"][zi] - analitik) / (m.T0 - 200.0)) < 0.02, f"z={z:.2f} m: {r['T'][zi]:.1f} vs {analitik:.1f} K")

tt = m.zaman_izgarasi(m.YIL, 1500, 60.0)
o = m.okyanus_kolonu(tt, H=0.01, sabit_Ts=200.0)
hs = m.stefan_h(tt[-1], m.DENIZ_DONMA - 200.0)
test("Buz büyümesi: sayısal vs Stefan formülü", abs(o["h"][-1] / hs - 1) < 0.03, f"1 yıl: {o['h'][-1]:.2f} vs {hs:.2f} m")

kara = lambda T: m.SIGMA * T ** 4
tt = m.zaman_izgarasi(20 * 86400, 800, 60.0)
o = m.okyanus_kolonu(tt, H=70.0, olr_f=kara)
C = m.DENIZ_RHO * m.DENIZ_C * 70.0 + m.HAVA_C
Ta = (m.T0 ** -3 + 3 * m.SIGMA * tt[-1] / C) ** (-1 / 3)
test("Işınımla soğuma: sayısal vs kapalı çözüm", abs(o["Ts"][-1] - Ta) < 0.2, f"20 gün: {o['Ts'][-1]:.2f} vs {Ta:.2f} K")

tt = m.zaman_izgarasi(m.YIL, 1200, 60.0)
r = m.kara_kolonu(tt, q_alt=0.0)
kenar = np.concatenate([[0.0], np.geomspace(0.01, 400.0, 180)]); dz = np.diff(kenar)
isi = float(np.sum(m.KAYA_RHOC * dz * (m.T0 - r["T"]))) + m.HAVA_C * (m.T0 - r["T"][0])
test("Kara kolonu enerji korunumu", abs(isi / r["enerji_cikan"] - 1) < 0.01, f"ısı kaybı {isi:.3e} / ışınım {r['enerji_cikan']:.3e} J/m²")

tt = m.zaman_izgarasi(m.YIL, 1200, 60.0)
s = [m.okyanus_kolonu(tt, H=H)["Ts"][-1] for H in (30.0, 70.0, 200.0)]
test("İnce karışık katman daha hızlı soğur (30 < 70 < 200 m)", s[0] < s[1] < s[2], " / ".join(f"{x-273.15:.0f} °C" for x in s))
k = [m.kara_kolonu(tt, k=m.KAYA_K * f, rhoc=m.KAYA_RHOC * f)["Ts"][-1] for f in (0.5, 1.0, 1.5)]
test("Kaya özellikleri ±%50: 1. yıl kara sıcaklığı farkı", max(k) - min(k) < 30, " / ".join(f"{x-273.15:.0f} °C" for x in k))
test("Jeotermal denge sıcaklığı azotun yoğuşma sıcaklığının altında", m.jeotermal_denge_T() < m.N2_K, f"{m.jeotermal_denge_T():.1f} K < {m.N2_K} K")

gc = sum(x["gecti"] for x in SONUC)
print(f"\n{gc}/{len(SONUC)} test geçti")
kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
json.dump(dict(gecen=gc, toplam=len(SONUC), testler=SONUC), open(os.path.join(kok, "hesap", "referans", "u4_model_testleri.json"), "w"), ensure_ascii=False, indent=1)
def en_detay(d):
    for a, b in ((" gün", " days"), (" milyon km", " million km"), ("1 yıl", "1 year"), ("20 gün", "20 days"), ("ısı kaybı", "heat lost"), ("ışınım", "radiated"),
                 ("Mars yörüngesine", "to Mars's orbit"), (",", ".")): d = d.replace(a, b)
    return d
json.dump([dict(ad=x["test"], ad_en=EN.get(x["test"], x["test"]), gecti=x["gecti"], detay=x["detay"], detay_en=en_detay(x["detay"])) for x in SONUC],
          open(os.path.join(kok, "src", "veri", "u4_testler.json"), "w"), ensure_ascii=False, indent=1)
sys.exit(0 if gc == len(SONUC) else 1)
