"""U2 — "What If Earth Had Rings Like Saturn?" bilimsel model kütüphanesi.

Senaryo varsayımı: Satürn'ün ana halkaları (C, B, A ve Cassini bölümü) gezegen yarıçapına göre ölçeklenip
Dünya'nın ekvator düzlemine konur. Halka optik derinliği ve yüzey yoğunluğu Satürn'deki gibi alınır.

Sınıflar (U1 ile aynı):
  ANALITIK  : kapalı formül (geometri, Kepler, Roche)
  SAYISAL   : sayısal integral (günlük güneş ışığı kaybı)
  OLCEKLEME : Satürn ölçümünün Dünya'ya taşınması (büyük belirsizlik; aralıkla verilir)
  GORSEL    : yalnızca canlandırma

Bilinçli olarak YAPILMAYANLAR:
  - Halkanın nasıl oluşacağı, ne kadar yaşayacağı, iklim/hava tahmini, ekin ya da sağlık etkisi.
    (Halka gölgesinin güneş ışığını ne kadar kestiği hesaplanır; bunun iklime etkisi bir iklim modeli gerektirir.)
  - Belirli uyduların halkaya çarpıp çarpmayacağı (yalnızca halka yükseklik aralığı verilir).
  - Kırılma (atmosferik refraksiyon) ve Dünya'nın basıklığı gökyüzü geometrisine katılmaz (ufka yakın ±0,5°).
Kaynaklar: NASA NSSDC Saturnian Rings Fact Sheet (son güncelleme 19 Nisan 2022) ve Saturn Fact Sheet
(hesap/referans/indirilen_u2/), U1 sabitleri (NASA Earth Fact Sheet, CODATA 2018).
"""
from __future__ import annotations
import json, math, os
import numpy as np

G = 6.67430e-11
M_E = 5.9722e24; R_E = 6.371e6                 # NASA Earth Fact Sheet (hacimsel ortalama yarıçap)
R_E_EKV = 6.3781e6                            # ekvator yarıçapı
RHO_E = 5513.0                                # kg/m³
T_YILDIZ_GUNU = 86164.1                       # sn
EGIM = 23.44                                  # eksen eğikliği (°)
R_SAT = 60268e3                               # Satürn ekvator yarıçapı (NASA Rings Fact Sheet)
RHO_SAT = 687.0                               # NASA Saturn Fact Sheet
RHO_BUZ = 917.0                               # su buzu (Ih) yoğunluğu
REF_SAT_HALKA_KUTLE = 1.54e19                 # kg — Iess vd. 2019, Science 364 (Cassini Grand Finale); bağımsız test için

# NASA Saturnian Rings Fact Sheet: (ad, iç kenar/R♄, dış kenar/R♄, optik derinlik aralığı, yüzey yoğ. g/cm² aralığı)
HALKALAR = [
    ("C", 1.239, 1.526, (0.05, 0.35), (1.4, 7.0)),
    ("B", 1.526, 1.950, (0.4, 2.5), (20.0, 100.0)),
    ("Cassini", 1.950, 2.030, (0.0, 0.1), (18.0, 20.0)),
    ("A", 2.030, 2.270, (0.4, 1.0), (20.0, 40.0)),
]
IC, DIS = HALKALAR[0][1], HALKALAR[-1][2]

# Şehirler: enlem (°), yaklaşık şehir merkezi. Sonuçlar ±0,5° enlem farkına duyarsızdır (testte kontrol edilir).
SEHIRLER = {
    "Quito": -0.18, "Singapore": 1.35, "Mexico City": 19.43, "Cairo": 30.04, "Tokyo": 35.68,
    "New York": 40.71, "Istanbul": 41.01, "London": 51.51, "Moscow": 55.76, "Reykjavik": 64.15,
    "Sydney": -33.87, "Buenos Aires": -34.60,
}


def sonuc(deger, birim, sinif, yontem, varsayim="", belirsizlik=""):
    return dict(deger=deger, birim=birim, sinif=sinif, yontem=yontem, varsayim=varsayim, belirsizlik=belirsizlik)


def tau(rho, kenar="orta"):
    """Normal optik derinlik, rho = r/R⊕ (halka R♄ oranlarıyla aynı). kenar: 'dusuk'|'orta'|'yuksek'."""
    for ad, a, b, (t0, t1), _ in HALKALAR:
        if a <= rho < b:
            return {"dusuk": t0, "yuksek": t1, "orta": math.sqrt(max(t0, 1e-3) * t1)}[kenar]
    return 0.0


# ---------------- ANALİTİK ----------------
def roche(rho_uydu, akiskan=True, R=R_E, rho_gezegen=RHO_E):
    return (2.44 if akiskan else 1.26) * R * (rho_gezegen / rho_uydu) ** (1 / 3)


def kepler_donem_sa(r):
    return 2 * math.pi * math.sqrt(r ** 3 / (G * M_E)) / 3600


def gokte_kayma_donem_sa(r):
    """Halka malzemesinin yerden bakan gözlemciye göre gökyüzünde bir tur dönme süresi (batıdan doğuya)."""
    t = kepler_donem_sa(r)
    return 1 / (1 / t - 3600 / T_YILDIZ_GUNU)


def meridyen_yukseklik(phi_deg, rho):
    """Gözlemci enlemi phi'de, halkanın ekvator yönündeki (meridyen) noktasının ufuk üstü yüksekliği (°).
    v = (r − R cosφ, −R sinφ), zenit = (cosφ, sinφ) ⇒ sin(h) = (r cosφ − R)/|v|."""
    p = math.radians(abs(phi_deg)); r = rho
    vx, vz = r - math.cos(p), -math.sin(p)
    return math.degrees(math.asin((r * math.cos(p) - 1) / math.hypot(vx, vz)))


def gorunurluk_siniri_enlem(rho):
    """Halka kenarının meridyende ufuk üstünde kaldığı en yüksek enlem: r cosφ = R."""
    return math.degrees(math.acos(1 / rho))


def ogle_golge_yaricapi(phi_deg, dek_deg):
    """Öğlende yüzeydeki noktadan Güneş'e giden ışının ekvator düzlemini kestiği yarıçap (R⊕ biriminde).
    Yalnızca kış yarıküresinde (φ ile δ zıt işaretli) anlamlı: ρ = sin(δ+|φ|)/sin δ."""
    d, p = math.radians(abs(dek_deg)), math.radians(abs(phi_deg))
    return math.sin(d + p) / math.sin(d)


def ogle_golge_bandi(dek_deg):
    """Öğlende halka gölgesinin düştüğü enlem bandı (kış yarıküresinde, mutlak değer °)."""
    d = math.radians(abs(dek_deg))
    f = lambda rho: math.degrees(math.asin(min(1.0, rho * math.sin(d)))) - abs(dek_deg)
    return f(IC), f(DIS)


def dunya_golgesi_yay_yarim_aci(rho, dek_deg=0.0):
    """Halkanın gece tarafında Dünya'nın (silindirik) gölgesinde kalan yayın yarım açısı (°), Güneş öğle yönüne göre.
    Halka noktası q = r(cosθ, sinθ, 0), Güneş yönü s = (cosδ, 0, sinδ): gölgede ⇔ q·s < 0 ve |q|² − (q·s)² < R².
    ⇒ cos²θ > (1 − 1/r²)/cos²δ. δ = 0'da sinθ = R/r'ye indirgenir. Gölge yoksa 0."""
    c2 = (1 - 1 / rho ** 2) / math.cos(math.radians(dek_deg)) ** 2
    if c2 >= 1: return 0.0
    return math.degrees(math.acos(math.sqrt(c2)))


# ---------------- SAYISAL ----------------
def gunes_yonu(dek_deg, saat_acisi):
    d = math.radians(dek_deg)
    return np.array([math.cos(d) * np.cos(saat_acisi), math.cos(d) * np.sin(saat_acisi), math.sin(d) * np.ones_like(saat_acisi)])


def gunluk_isik_kaybi(phi_deg, dek_deg, kenar="orta", n=2881):
    """Yatay yüzeye düşen günlük doğrudan güneş enerjisinin halka gölgesiyle kaybolan oranı (0–1).
    Atmosfer ve saçılma yok; halka geçirgenliği exp(−τ/sin|δ|) (eğik yol)."""
    p = math.radians(phi_deg)
    H = np.linspace(-math.pi, math.pi, n)
    s = gunes_yonu(dek_deg, H)                       # gözlemci meridyeni x ekseninde (H=0 öğle)
    nokta = np.array([math.cos(p), 0.0, math.sin(p)])
    cos_z = nokta @ s                                 # yatay yüzeye geliş
    gunduz = cos_z > 0
    T = np.ones_like(H)
    if abs(dek_deg) > 1e-6 and p * dek_deg < 0:      # kış yarıküresi: ışın düzlemi Güneş tarafında keser
        t = -nokta[2] / s[2]
        P = nokta[:, None] + t * s
        rho = np.hypot(P[0], P[1])
        tau_v = np.array([tau(x, kenar) for x in rho])
        T = np.exp(-tau_v / abs(math.sin(math.radians(dek_deg))))
    E0 = np.sum(np.where(gunduz, cos_z, 0)); E1 = np.sum(np.where(gunduz, cos_z * T, 0))
    return 0.0 if E0 == 0 else float(1 - E1 / E0)


def halka_kutlesi(R=R_E, kenar="orta"):
    """Σ 2πr σ dr (σ: NASA yüzey yoğunluğu aralığı, geometrik ortalama 'orta')."""
    m = 0.0
    for ad, a, b, _, (s0, s1) in HALKALAR:
        s = {"dusuk": s0, "yuksek": s1, "orta": math.sqrt(s0 * s1)}[kenar] * 10  # g/cm² → kg/m²
        m += math.pi * ((b * R) ** 2 - (a * R) ** 2) * s
    return m


def es_kutle_buz_ay_cap_km(m):
    return 2 * (3 * m / (4 * math.pi * RHO_BUZ)) ** (1 / 3) / 1e3


def sehir_tablosu():
    satir = {}
    for ad, phi in SEHIRLER.items():
        h_dis = meridyen_yukseklik(phi, DIS); h_ic = meridyen_yukseklik(phi, IC)
        kis_dek = -EGIM if phi > 0 else EGIM            # o yarıkürenin kış gündönümü
        satir[ad] = dict(
            enlem=phi,
            dis_kenar_yukseklik=round(h_dis, 1), ic_kenar_yukseklik=round(h_ic, 1),
            gorunur=h_dis > 0,
            yon="güney" if phi > 0.5 else ("kuzey" if phi < -0.5 else "tepe"),
            kis_gundonumu_isik_kaybi={k: round(gunluk_isik_kaybi(phi, kis_dek, k), 3) for k in ("dusuk", "orta", "yuksek")},
            kis_ogle_golgede=IC <= ogle_golge_yaricapi(phi, kis_dek) <= DIS if abs(phi) > 0.5 else False)
    return satir


def hesapla():
    s = {}
    s["halka_km"] = {"ic": round(IC * R_E / 1e3), "dis": round(DIS * R_E / 1e3),
                     "yukseklik_ic": round((IC - 1) * R_E / 1e3), "yukseklik_dis": round((DIS - 1) * R_E / 1e3),
                     "genislik": round((DIS - IC) * R_E / 1e3), "sinif": "OLCEKLEME",
                     "yontem": "Satürn halka yarıçapları (R♄ oranı) × R⊕"}
    s["roche_buz_km"] = sonuc(round(roche(RHO_BUZ) / 1e3), "km", "ANALITIK", "2,44 R⊕ (ρ⊕/ρ_buz)^⅓", "Akışkan cisim; kaya için daha küçük")
    s["yerdurur_km"] = sonuc(round(((G * M_E * (T_YILDIZ_GUNU / (2 * math.pi)) ** 2) ** (1 / 3)) / 1e3), "km", "ANALITIK", "Kepler III, T = yıldız günü")
    s["donem_sa"] = {"ic": sonuc(round(kepler_donem_sa(IC * R_E), 2), "saat", "ANALITIK", "Kepler III"),
                     "dis": sonuc(round(kepler_donem_sa(DIS * R_E), 2), "saat", "ANALITIK", "Kepler III")}
    s["gokte_tur_sa"] = {"ic": sonuc(round(gokte_kayma_donem_sa(IC * R_E), 2), "saat", "ANALITIK", "1/(1/T − 1/yıldız günü)"),
                         "dis": sonuc(round(gokte_kayma_donem_sa(DIS * R_E), 2), "saat", "ANALITIK", "Aynı")}
    s["gorunurluk_siniri_enlem"] = {"dis": sonuc(round(gorunurluk_siniri_enlem(DIS), 1), "°", "ANALITIK", "r cosφ = R⊕", "Kırılma yok"),
                                    "ic": sonuc(round(gorunurluk_siniri_enlem(IC), 1), "°", "ANALITIK", "Aynı", "Kırılma yok")}
    b0, b1 = ogle_golge_bandi(EGIM)
    s["kis_gundonumu_ogle_golge_bandi"] = sonuc([round(b0, 1), round(b1, 1)], "° enlem (kış yarıküresi)", "ANALITIK",
                                                "ρ = sin(δ+|φ|)/sin δ, δ = 23,44°", "Öğle; gün içinde band kayar")
    s["dunya_golgesi_yay_yarim_aci"] = {"ic": sonuc(round(dunya_golgesi_yay_yarim_aci(IC), 1), "°", "ANALITIK", "sinθ = R⊕/r", "Ekinoks, silindirik gölge"),
                                        "dis": sonuc(round(dunya_golgesi_yay_yarim_aci(DIS), 1), "°", "ANALITIK", "Aynı", "Aynı"),
                                        "gundonumu_ic": sonuc(round(dunya_golgesi_yay_yarim_aci(IC, EGIM), 1), "°", "ANALITIK", "cos²θ > (1 − 1/r²)/cos²δ", "δ = 23,44°"),
                                        "gundonumu_dis": sonuc(round(dunya_golgesi_yay_yarim_aci(DIS, EGIM), 1), "°", "ANALITIK", "Aynı", "δ = 23,44°")}
    s["gorulen_yuz"] = sonuc("yaz yarıyılında Güneş'in aydınlattığı yüz, kış yarıyılında Güneş görmeyen yüz", "", "ANALITIK",
                             "Gözlemci ve Güneş ekvator düzleminin aynı tarafında mı (φ·δ > 0)", "Ekinoksta Güneş halkayı yandan görür")
    s["halka_kutle_kg"] = sonuc([halka_kutlesi(kenar="dusuk"), halka_kutlesi(kenar="orta"), halka_kutlesi(kenar="yuksek")], "kg", "OLCEKLEME",
                                "Σ 2πr σ dr, σ = NASA aralığı", "Satürn'deki yüzey yoğunluğu", "Alt–üst ×4")
    s["es_buz_ay_cap_km"] = sonuc([round(es_kutle_buz_ay_cap_km(m)) for m in s["halka_kutle_kg"]["deger"]], "km", "ANALITIK",
                                  "Aynı kütlede buz küre", "ρ = 917 kg/m³")
    s["halka_profili"] = [dict(ad=ad, ic=a, dis=b, tau_dusuk=t0, tau_orta=round(tau((a + b) / 2, "orta"), 4), tau_yuksek=t1)
                          for ad, a, b, (t0, t1), _ in HALKALAR]
    s["egim_derece"] = EGIM
    s["sehirler"] = sehir_tablosu()
    s["sehirler_sinif"] = "ANALITIK (yükseklik) + SAYISAL (ışık kaybı, 2.881 adımlı günlük integral)"
    return s


if __name__ == "__main__":
    import time
    t0 = time.time(); s = hesapla(); s["hesap_suresi_sn"] = round(time.time() - t0, 2)
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json.dump(s, open(os.path.join(kok, "src", "veri", "u2_modeller.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(s, ensure_ascii=False, indent=1))
