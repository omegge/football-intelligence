"""U3 modellerinin bağımsız referanslarla ve iç tutarlılıkla testi. Çalıştır: python3 hesap/test_u3_modeller.py"""
import json, os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u3_modeller as m

EN = {
 "Kaçış hızı vs NASA 59,5 km/s": "Escape velocity vs NASA 59.5 km/s",
 "Io dönemi (GM + Io uzaklığı) vs 1,769 gün": "Io period (GM + distance) vs 1.769 days",
 "Ekvator dönüş hızı vs 12,6 km/s": "Equator rotation speed vs 12.6 km/s",
 "1 bar yoğunluğu (ideal gaz) vs NASA 0,16": "Density at 1 bar (ideal gas) vs NASA 0.16",
 "Ölçek yüksekliği vs NASA 27 km": "Scale height vs NASA 27 km",
 "22 bar derinliği (adyabat+hidrostatik) vs Galileo 132 km": "Depth of 22 bar (adiabat + hydrostatic) vs Galileo 132 km",
 "GM/R² ekvator ile kutup ölçümü arasında": "GM/R² between measured equator and pole values",
 "Sonsuzdan düşüş hızı = kaçış hızı": "Fall from infinity = escape velocity",
 "Galileo giriş hızı (48 km/s) kaçış hızının altında": "Galileo entry (48 km/s) below escape velocity",
 "Radyal düşüş süresi: formül vs sayısal": "Radial fall time: formula vs numerical",
 "Varış hızı: formül vs sayısal": "Arrival speed: formula vs numerical",
 "Tepe yavaşlama: Allen–Eggers vs sayısal": "Peak deceleration: Allen–Eggers vs numerical",
 "Tepe yavaşlama kütleden bağımsız (β ×4)": "Peak deceleration independent of mass (β ×4)",
 "Tepe yoğunluğu ρ* = β/H": "Density at peak ρ* = β/H",
 "Giriş sonunda hız < 1 km/s": "Speed after entry < 1 km/s",
 "İniş süresi CdA ±%50 duyarlılığı ×0,7–1,3": "Descent time, drag ±50% sensitivity",
 "Bir saat kala yarıçap bırakılma ile yüzey arasında": "One-hour-left radius between start and 1 bar",
 "Basıklık: (R_ekv − R_kutup)/R_ekv vs NASA 0,06487": "Flattening vs NASA 0.06487",
 "Bağıl giriş hızı kutupta = düşüş hızı": "Relative entry speed at pole = fall speed",
 "Bağıl giriş hızı ekvatorda düşüş ile düşüş+dönme arasında": "Relative entry speed at equator within bounds",
 "13 bar derinliği 1 bar ile 22 bar arasında": "Depth of 13 bar between 1 and 22 bar",
 "13 bar'da adyabat sıcaklığı > 33 K (süperkritik)": "Adiabat temperature at 13 bar > 33 K",
 "Io yörünge hızı √(GM/a) vs 2πa/dönem": "Io orbital speed √(GM/a) vs 2πa/period",
 "Açısal çap düşüş boyunca artar": "Angular size grows during the fall",
}
SONUC = []
def test(ad, kosul, detay):
    SONUC.append(dict(test=ad, gecti=bool(kosul), detay=detay)); print(("GEÇTİ " if kosul else "KALDI ") + ad + " — " + detay)

# --- Bağımsız referanslar ---
v = m.kacis_hizi()
test("Kaçış hızı vs NASA 59,5 km/s", abs(v / m.REF_KACIS - 1) < 0.005, f"{v/1e3:.2f} km/s")
T = m.kepler_donem(m.IO_A) / 86400
test("Io dönemi (GM + Io uzaklığı) vs 1,769 gün", abs(T / m.REF_IO_DONEM_GUN - 1) < 0.005, f"{T:.3f} gün")
e = m.ekvator_hizi()
test("Ekvator dönüş hızı vs 12,6 km/s", abs(e / m.REF_EKV_HIZ - 1) < 0.01, f"{e/1e3:.2f} km/s")
r = m.yogunluk(1, m.T_1BAR)
test("1 bar yoğunluğu (ideal gaz) vs NASA 0,16", abs(r / m.RHO_1BAR_REF - 1) < 0.05, f"{r:.3f} kg/m³")
H = m.olcek_yuksekligi()
test("Ölçek yüksekliği vs NASA 27 km", abs(H / m.H_REF - 1) < 0.10, f"{H/1e3:.1f} km")
z = m.derinlik_adyabat(m.REF_SONDA_SON_BAR)
test("22 bar derinliği (adyabat+hidrostatik) vs Galileo 132 km", abs(z / m.REF_SONDA_SON_DERINLIK - 1) < 0.10, f"{z/1e3:.0f} km")
g = m.yuzey_cekimi()
test("GM/R² ekvator ile kutup ölçümü arasında", m.REF_G_EKV < g < m.REF_G_KUTUP, f"{g:.2f} m/s² (23,12–27,01)")
test("Sonsuzdan düşüş hızı = kaçış hızı", abs(m.varis_hizi(1e15) / v - 1) < 1e-6, "enerji korunumu")
test("Galileo giriş hızı (48 km/s) kaçış hızının altında", m.REF_GALILEO_GIRIS < v, "sonda Jüpiter'in dönüş yönünde, sığ girdi")

# --- İç tutarlılık ---
# radyal düşüş: formül vs sayısal integral
r0 = m.IO_A; rr, vv, t, dt = r0, 0.0, 0.0, 1.0
while rr > m.R_EKV:
    a = -m.GM / rr ** 2; vv += a * dt; rr += vv * dt; t += dt
tf = m.radyal_dusus_suresi(r0)
test("Radyal düşüş süresi: formül vs sayısal", abs(t / tf - 1) < 0.002, f"{tf/3600:.3f} vs {t/3600:.3f} sa")
test("Varış hızı: formül vs sayısal", abs(-vv / m.varis_hizi(r0) - 1) < 0.01, f"{-vv/1e3:.2f} km/s")
vi = m.varis_hizi(m.IO_A); beta = m.M_INSAN / m.CDA_INSAN
sim = m.giris_sayisal(vi, beta)
ae = m.allen_eggers_tepe(vi)
test("Tepe yavaşlama: Allen–Eggers vs sayısal", abs(sim["a_max"] / ae - 1) < 0.03, f"{ae/m.G0:.0f} g vs {sim['a_max']/m.G0:.0f} g")
s2 = m.giris_sayisal(vi, beta * 4)
test("Tepe yavaşlama kütleden bağımsız (β ×4)", abs(s2["a_max"] / sim["a_max"] - 1) < 0.03, f"{s2['a_max']/m.G0:.0f} g")
rho_t = m.yogunluk(1, m.T_1BAR) * math.exp(-sim["h_tepe"] / m.H_REF)
test("Tepe yoğunluğu ρ* = β/H", abs(rho_t / m.tepe_yogunlugu(beta) - 1) < 0.1, f"{rho_t:.2e} vs {m.tepe_yogunlugu(beta):.2e}")
test("Giriş sonunda hız < 1 km/s", sim["v_son"] < 1000, f"{sim['v_son']:.0f} m/s")
t0 = m.inis_suresi(1, 22); tl = m.inis_suresi(1, 22, cda=m.CDA_INSAN * 1.5); th = m.inis_suresi(1, 22, cda=m.CDA_INSAN * 0.5)
test("İniş süresi CdA ±%50 duyarlılığı ×0,7–1,3", 0.7 < th / t0 < 1.0 < tl / t0 < 1.3, f"{th/60:.1f} / {t0/60:.1f} / {tl/60:.1f} dk")
test("Bir saat kala yarıçap bırakılma ile yüzey arasında", m.R_EKV < m.yaricap_kala(m.IO_A, 3600) < m.IO_A, "")

# --- Tam video ekleri ---
test("Basıklık: (R_ekv − R_kutup)/R_ekv vs NASA 0,06487", abs((m.R_EKV - m.R_KUTUP) / m.R_EKV / 0.06487 - 1) < 0.002, f"{(m.R_EKV - m.R_KUTUP)/m.R_EKV:.5f}")
test("Bağıl giriş hızı kutupta = düşüş hızı", abs(m.bagil_giris_hizi(vi, 90) / vi - 1) < 1e-9, "dönme bileşeni cos 90° = 0")
be = m.bagil_giris_hizi(vi)
test("Bağıl giriş hızı ekvatorda düşüş ile düşüş+dönme arasında", vi < be < vi + m.ekvator_hizi(), f"{be/1e3:.1f} km/s")
z13 = m.derinlik_adyabat(m.REF_SUPERKRITIK_BAR)
test("13 bar derinliği 1 bar ile 22 bar arasında", 0 < z13 < m.derinlik_adyabat(22), f"{z13/1e3:.0f} km")
test("13 bar'da adyabat sıcaklığı > 33 K (süperkritik)", m.T_adyabat(13) > m.REF_SUPERKRITIK_K, f"{m.T_adyabat(13):.0f} K")
vy = math.sqrt(m.GM / m.IO_A); vg = 2 * math.pi * m.IO_A / (m.REF_IO_DONEM_GUN * 86400)
test("Io yörünge hızı √(GM/a) vs 2πa/dönem", abs(vy / vg - 1) < 0.005, f"{vy/1e3:.2f} vs {vg/1e3:.2f} km/s")
test("Açısal çap düşüş boyunca artar", m.acisal_cap(m.IO_A) < m.acisal_cap(m.yaricap_kala(m.IO_A, 3600)) < m.acisal_cap(m.yaricap_kala(m.IO_A, 600)) < 180, "")

g = sum(x["gecti"] for x in SONUC)
print(f"\n{g}/{len(SONUC)} test geçti")
kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
json.dump(dict(gecen=g, toplam=len(SONUC), testler=SONUC), open(os.path.join(kok, "hesap", "referans", "u3_model_testleri.json"), "w"), ensure_ascii=False, indent=1)
def en_detay(d):
    for a, b in ((" sa", " h"), (" dk", " min"), ("gün", "days"), ("dönme bileşeni", "rotation term"), ("23,12–27,01", "23.12–27.01"), ("enerji korunumu", "energy conservation"),
                 ("sonda Jüpiter'in dönüş yönünde, sığ girdi", "probe entered with the spin, at a shallow angle")): d = d.replace(a, b)
    return d
json.dump([dict(ad=x["test"], ad_en=EN.get(x["test"], x["test"]), gecti=x["gecti"], detay=x["detay"], detay_en=en_detay(x["detay"])) for x in SONUC], open(os.path.join(kok, "src", "veri", "u3_testler.json"), "w"), ensure_ascii=False, indent=1)
sys.exit(0 if g == len(SONUC) else 1)
