"""U1: "What If the Moon Orbited at Half the Distance?" için fizik hesapları.

Videodaki her sayı buradan gelir; çıktı: src/veri/ay_yari_mesafe.json
Basitleştirmeler (videoda 'simplified model' notu olarak gösterilir):
- Dairesel yörünge, iki cisim; Ay'ın kütlesi değişmez.
- Gelgit: denge (equilibrium) teorisi; gerçek kıyı gelgitleri havza rezonansına göre çok farklıdır.
Kaynak değerler: NASA Moon/Earth Fact Sheets (nssdc.gsfc.nasa.gov), IAU sabitleri.
"""
import json, math, os

G = 6.67430e-11            # m^3 kg^-1 s^-2 (CODATA 2018)
M_DUNYA = 5.9722e24        # kg (NASA Earth Fact Sheet)
M_AY = 0.07346e24          # kg (NASA Moon Fact Sheet)
R_DUNYA = 6.371e6          # m, ortalama yarıçap
R_AY = 1.7374e6            # m
A_SIMDI = 384_400e3        # m, ortalama yörünge yarı büyük ekseni (NASA: 0.3844e6 km)
T_YILDIZ_SIMDI_GUN = 27.3217  # gün, yıldız (sidereal) dönemi
T_KAVUSUM_SIMDI_GUN = 29.53   # gün, sinodik ay
YIL_GUN = 365.256

def denge_gelgiti_genligi(a):
    """Denge teorisinde M2 benzeri gelgit genliği (metre): h = (3/2)(M_ay/M_dunya)(R^4/a^3)."""
    return 1.5 * (M_AY / M_DUNYA) * R_DUNYA**4 / a**3

def yildiz_donemi_gun(a):
    """Kepler III: T = 2π sqrt(a^3 / G(M+m))."""
    return 2 * math.pi * math.sqrt(a**3 / (G * (M_DUNYA + M_AY))) / 86400

def sinodik_gun(t_yildiz):
    return 1 / (1 / t_yildiz - 1 / YIL_GUN)

def roche_siniri(akiskan=True):
    rho_d = M_DUNYA / (4 / 3 * math.pi * R_DUNYA**3)
    rho_a = M_AY / (4 / 3 * math.pi * R_AY**3)
    k = 2.44 if akiskan else 1.26
    return k * R_DUNYA * (rho_d / rho_a) ** (1 / 3)

def acisal_cap_derece(a):
    return math.degrees(2 * math.atan(R_AY / a))

def hesapla(oran=0.5):
    a1 = A_SIMDI * oran
    t0, t1 = yildiz_donemi_gun(A_SIMDI), yildiz_donemi_gun(a1)
    h0, h1 = denge_gelgiti_genligi(A_SIMDI), denge_gelgiti_genligi(a1)
    return {
        "model": "iki cisim, dairesel yörünge, denge gelgiti (basitleştirilmiş)",
        "kaynaklar": ["NASA Moon Fact Sheet", "NASA Earth Fact Sheet", "CODATA 2018 G"],
        "mesafe_km": {"simdi": A_SIMDI / 1e3, "yeni": a1 / 1e3},
        "gelgit_kuvveti_kat": (A_SIMDI / a1) ** 3,
        "denge_gelgiti_genligi_m": {"simdi": round(h0, 3), "yeni": round(h1, 3)},
        "yildiz_donemi_gun": {"simdi_hesap": round(t0, 2), "simdi_olculen": T_YILDIZ_SIMDI_GUN, "yeni": round(t1, 2)},
        "sinodik_ay_gun": {"simdi_olculen": T_KAVUSUM_SIMDI_GUN, "yeni": round(sinodik_gun(t1), 2)},
        "aci_cap_derece": {"simdi": round(acisal_cap_derece(A_SIMDI), 3), "yeni": round(acisal_cap_derece(a1), 3)},
        "gorunur_alan_kat": round((acisal_cap_derece(a1) / acisal_cap_derece(A_SIMDI)) ** 2, 2),
        "roche_siniri_km": {"akiskan": round(roche_siniri(True) / 1e3), "kati": round(roche_siniri(False) / 1e3)},
        "roche_guvenli": a1 > roche_siniri(True),
    }

if __name__ == "__main__":
    d = hesapla(0.5)
    # Doğrulama: ölçülen dönemle hesaplanan dönem %1 içinde olmalı
    assert abs(d["yildiz_donemi_gun"]["simdi_hesap"] - T_YILDIZ_SIMDI_GUN) / T_YILDIZ_SIMDI_GUN < 0.01
    assert abs(d["gelgit_kuvveti_kat"] - 8) < 1e-9
    yol = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "veri", "ay_yari_mesafe.json")
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    json.dump(d, open(yol, "w"), ensure_ascii=False, indent=2)
    print(json.dumps(d, ensure_ascii=False, indent=2))
