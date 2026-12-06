"""U2 modellerinin bağımsız referanslarla ve iç tutarlılıkla testi. Çalıştır: python3 hesap/test_u2_modeller.py"""
import json, os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u2_modeller as m

SONUC = []
def test(ad, kosul, detay):
    SONUC.append(dict(test=ad, gecti=bool(kosul), detay=detay)); print(("GEÇTİ " if kosul else "KALDI ") + ad + " — " + detay)

# --- Bağımsız referanslar ---
# 1) NASA yüzey yoğunluklarını Satürn'ün kendi halkasına uygulayınca Cassini kütlesi (Iess vd. 2019: 1,54e19 kg) çıkmalı
ms = [m.halka_kutlesi(R=m.R_SAT, kenar=k) for k in ("dusuk", "orta", "yuksek")]
test("Satürn halka kütlesi (NASA yoğunlukları) vs Cassini", ms[0] <= m.REF_SAT_HALKA_KUTLE <= ms[2] and 0.5 < ms[1] / m.REF_SAT_HALKA_KUTLE < 2,
     f"aralık {ms[0]:.2e}–{ms[2]:.2e}, orta {ms[1]:.2e} kg; Iess 2019 1,54e19 kg")
# 2) Yerdurur yörünge yarıçapı vs 42.164 km (Wikipedia "Geostationary orbit")
g = m.hesapla()["yerdurur_km"]["deger"]
test("Yerdurur yörünge yarıçapı", abs(g - 42164) < 10, f"hesap {g} km, referans 42.164 km")
# 3) Kepler: ISS (≈ 415 km) dönemi ≈ 92,7 dk (NASA ISS sayfası "about 90 minutes"; Wikipedia 92,7 dk)
t = m.kepler_donem_sa(m.R_E + 415e3) * 60
test("Kepler III — ISS dönemi", abs(t - 92.7) < 1.5, f"hesap {t:.1f} dk, referans ~92,7 dk")
# 4) Halka buz Roche sınırının içinde (halka olarak kalabilmesinin ön koşulu)
test("Halka dış kenarı buz Roche sınırının içinde", m.DIS * m.R_E < m.roche(m.RHO_BUZ), f"{m.DIS*m.R_E/1e3:.0f} km < {m.roche(m.RHO_BUZ)/1e3:.0f} km")
# 5) Halka, yerdurur kuşağın ve ISS'in yörüngesiyle kesişmez
test("Halka ISS ile yerdurur kuşak arasında", m.R_E + 415e3 < m.IC * m.R_E and m.DIS * m.R_E < g * 1e3,
     f"ISS {(m.R_E+415e3)/1e3:.0f} km < iç {m.IC*m.R_E/1e3:.0f} km; dış {m.DIS*m.R_E/1e3:.0f} km < {g} km")

# --- Geometri iç tutarlılık ---
test("Ekvatorda halka tepeden geçer", abs(m.meridyen_yukseklik(0.0, m.DIS) - 90) < 1e-6, f"{m.meridyen_yukseklik(0.0, m.DIS):.3f}°")
for ad, r in (("dış", m.DIS), ("iç", m.IC)):
    f = m.gorunurluk_siniri_enlem(r)
    test(f"Görünürlük sınırında {ad} kenar ufukta", abs(m.meridyen_yukseklik(f, r)) < 1e-6, f"φ = {f:.2f}°, yükseklik {m.meridyen_yukseklik(f, r):.1e}°")

# 3B ışın kesişimi ile analitik öğle gölgesi formülü
for phi, dek in ((-20, 23.44), (-35, 23.44), (30, -10)):
    p = math.radians(phi); d = math.radians(dek)
    nokta = np.array([math.cos(p), 0, math.sin(p)]); s = np.array([math.cos(d), 0, math.sin(d)])
    P = nokta - nokta[2] / s[2] * s
    test(f"Öğle gölge yarıçapı: ışın = formül (φ={phi}, δ={dek})", abs(np.hypot(P[0], P[1]) - m.ogle_golge_yaricapi(phi, dek)) < 1e-9,
         f"ışın {np.hypot(P[0], P[1]):.6f} R⊕, formül {m.ogle_golge_yaricapi(phi, dek):.6f} R⊕")

# Dünya gölgesindeki yay: sayısal (silindir) vs analitik
for r in (m.IC, m.DIS):
    th = np.linspace(-math.pi, math.pi, 200001)
    golgede = (np.abs(r * np.sin(th)) < 1) & (r * np.cos(th) < 0)   # Güneş +x yönünde
    sayisal = (golgede.sum() / th.size) * 180
    test(f"Dünya gölgesi yay yarım açısı r={r}", abs(sayisal - m.dunya_golgesi_yay_yarim_aci(r)) < 0.01, f"sayısal {sayisal:.3f}°, analitik {m.dunya_golgesi_yay_yarim_aci(r):.3f}°")

# Mevsime genelleştirilmiş gölge: sayısal 3B silindir testi (δ = 23,44°)
d = math.radians(23.44); sv = np.array([math.cos(d), 0, math.sin(d)])
for r in (m.IC, m.DIS):
    th = np.linspace(-math.pi, math.pi, 200001); q = np.stack([r * np.cos(th), r * np.sin(th), 0 * th])
    qs = sv @ q; golgede = (qs < 0) & ((q ** 2).sum(0) - qs ** 2 < 1)
    sayisal = (golgede.sum() / th.size) * 180
    test(f"Gündönümünde Dünya gölgesi yayı r={r}", abs(sayisal - m.dunya_golgesi_yay_yarim_aci(r, 23.44)) < 0.01,
         f"sayısal {sayisal:.3f}°, analitik {m.dunya_golgesi_yay_yarim_aci(r, 23.44):.3f}°")

# Işık kaybı fiziksel sınırları
test("Ekinoksta gölge yok", all(m.gunluk_isik_kaybi(phi, 0.0) == 0 for phi in (-30, 10, 40)), "δ = 0")
test("Yaz yarıküresinde gölge yok", m.gunluk_isik_kaybi(30, 23.44) == 0 and m.gunluk_isik_kaybi(-30, -23.44) == 0, "φ·δ > 0")
ok = all(0 <= m.gunluk_isik_kaybi(phi, -23.44, "dusuk") <= m.gunluk_isik_kaybi(phi, -23.44, "orta") <= m.gunluk_isik_kaybi(phi, -23.44, "yuksek") <= 1
         for phi in (10, 20, 30, 40, 50))
test("Işık kaybı 0–1 arası ve optik derinlikle artar", ok, "φ = 10…50°, kış gündönümü")
a, b = m.gunluk_isik_kaybi(30, -23.44, n=2881), m.gunluk_isik_kaybi(30, -23.44, n=11521)
test("Günlük integral adım sayısına duyarsız", abs(a - b) < 0.005, f"2.881 adım {a:.4f}, 11.521 adım {b:.4f}")

# Şehir sonuçlarının ±0,5° enlem değişimine duyarlılığı (ufka çok yakın olanlar senaryoda 'sınırda' denmeli)
hassas = []
for ad, phi in m.SEHIRLER.items():
    for dphi in (-0.5, 0.5):
        if (m.meridyen_yukseklik(phi + dphi, m.DIS) > 0) != (m.meridyen_yukseklik(phi, m.DIS) > 0): hassas.append(ad); break
test("Şehir görünürlük sonuçları ±0,5°'de kararlı (sınırdakiler listelenir)", set(hassas) <= {"Reykjavik"}, f"sınırda: {sorted(set(hassas)) or 'yok'}")

if __name__ == "__main__":
    kok = os.path.dirname(os.path.abspath(__file__))
    json.dump(SONUC, open(os.path.join(kok, "referans", "u2_model_testleri.json"), "w"), ensure_ascii=False, indent=1)
    print(f"\n{sum(t['gecti'] for t in SONUC)}/{len(SONUC)} test geçti")
    sys.exit(0 if all(t["gecti"] for t in SONUC) else 1)
