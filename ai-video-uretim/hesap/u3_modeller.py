"""U3 — "What If You Fell Into Jupiter?" bilimsel model kütüphanesi.

Senaryo varsayımı: bir insan (70 kg, karın üstü düşüş, Cd·A ≈ 0,7 m²) Io'nun yörünge uzaklığında Jüpiter'e göre
DURGUN bırakılır ve dikey (radyal) düşer. Jüpiter'in dönmesi, rüzgârlar ve yörünge hızı giriş hesabına katılmaz
(etkileri ayrıca sayısal olarak verilir).

Sınıflar:
  ANALITIK  : kapalı formül (kaçış hızı, radyal serbest düşüş süresi, Allen–Eggers)
  SAYISAL   : sayısal integral (giriş yavaşlaması, iniş profili)
  KABA      : izotermal/üstel atmosfer gibi kaba yaklaşım — yalnızca büyüklük mertebesi
  LITERATUR : yalnızca kaynakta yazan değer (model değil)

Bilinçli olarak YAPILMAYANLAR:
  - Isı kalkanı / vücut ablasyonu, plazma kimyası, ışınım ısınması: modellenmez. Yalnızca enerji karşılaştırması yapılır.
  - Hayatta kalma, biyolojik etki ayrıntısı: modellenmez (yalnızca ivmenin ve sıcaklığın büyüklüğü verilir).
  - 22 bar'ın altı (Galileo'nun ölçmediği bölge): sıcaklık/basınç sayısal olarak uzatılmaz; derin iç yapı için yalnızca
    literatür değeri kullanılır ("kaba", etiketli).
  - Galileo sondasının ÖLÇÜLEN tepe yavaşlaması bu kaynak setinde doğrulanamadı → "veri yok"; model onunla karşılaştırılmaz.
Kaynaklar: hesap/referans/indirilen_u3/KAYNAKLAR.md
"""
from __future__ import annotations
import json, math, os
import numpy as np

# --- NASA NSSDC Jupiter Fact Sheet (son güncelleme 2 Eki 2024) ---
GM = 126.687e15            # m³/s²
R_EKV = 71492e3            # m (1 bar düzeyi, ekvator)
R_ORT = 69911e3            # m (hacimsel ortalama)
REF_KACIS = 59.5e3         # m/s
REF_G_EKV = 23.12          # m/s² (dönme dahil)
REF_G_KUTUP = 27.01
T_1BAR = 165.0             # K
RHO_1BAR_REF = 0.16        # kg/m³
H_REF = 27e3               # m, ölçek yüksekliği
MU = 2.22e-3               # kg/mol
REF_RUZGAR = 150.0         # m/s (<30° enlem)
# --- Wikipedia (erişim 2026-12-03) ---
T_DONME = 9.9250 * 3600    # sn (yıldız günü)
REF_EKV_HIZ = 12.6e3       # m/s
IO_A = (420100e3 + 423500e3) / 2   # m (periapsis+apoapsis)/2
REF_IO_DONEM_GUN = 1.769
REF_SONDA_SON_BAR = 22.0
REF_SONDA_SON_DERINLIK = 132e3     # m, 1 bar altı (Seiff vd. 1998)
REF_GALILEO_GIRIS = 48e3           # m/s (yuvarlak)
REF_GALILEO_VERI_DK = 57.6
REF_METALIK_H_DERINLIK = 10000e3   # m, ">10.000 km" (literatür)
R_KUTUP = 66854e3                  # m (NASA)
REF_TROPOPOZ_BAR, REF_TROPOPOZ_K, REF_TROPOPOZ_KM = 0.1, 110.0, 50.0   # Wikipedia "Atmosphere of Jupiter"
REF_SUPERKRITIK_K, REF_SUPERKRITIK_BAR = 33.0, 13.0                    # aynı kaynak (H2 kritik noktası)
# --- Karşılaştırma için Ay (NASA NSSDC Moon Fact Sheet; U1 kaynakları) ---
AY_CAP, AY_UZAKLIK = 3474.8e3, 384400e3
# --- Fizik sabitleri ---
R_GAZ = 8.314462618
G0 = 9.80665
TNT_J_KG = 4.184e6
SU_BUHAR_J_KG = 4186 * 63 + 2.257e6   # 37 → 100 °C ısıtma + buharlaşma (buhar tabloları)
# --- İnsan varsayımı ---
M_INSAN = 70.0
CDA_INSAN = 0.7            # m² (Cd≈1, karın üstü A≈0,7 m²) — varsayım, ±%50 duyarlılık testte

# Kuru adyabat üsteli R/cp: H2 (cp≈3,45 R, 200–400 K normal hidrojen) ve He (2,5 R) karışımı, NASA hacim oranları
CP_R = 0.898 * 3.45 + 0.102 * 2.5
KAPPA = 1 / CP_R


def sonuc(deger, birim, sinif, yontem, varsayim="", belirsizlik=""):
    return dict(deger=deger, birim=birim, sinif=sinif, yontem=yontem, varsayim=varsayim, belirsizlik=belirsizlik)


def kacis_hizi(r=R_EKV):
    return math.sqrt(2 * GM / r)


def varis_hizi(r0, r=R_EKV):
    """r0'da durgun bırakılan cismin r'deki hızı (enerji korunumu, sürtünmesiz)."""
    return math.sqrt(2 * GM * (1 / r - 1 / r0))


def radyal_dusus_suresi(r0, r=R_EKV):
    """Durgun başlayan radyal Kepler düşüşü: t = sqrt(r0³/2GM)·(sqrt(x(1−x)) + arccos sqrt(x)), x = r/r0."""
    x = r / r0
    return math.sqrt(r0 ** 3 / (2 * GM)) * (math.sqrt(x * (1 - x)) + math.acos(math.sqrt(x)))


def yaricap_kala(r0, t_kala, r=R_EKV):
    """Çarpmaya t_kala saniye kala yarıçap (ikiye bölme)."""
    T = radyal_dusus_suresi(r0, r); lo, hi = r, r0
    for _ in range(100):
        m = 0.5 * (lo + hi)
        if T - radyal_dusus_suresi(r0, m) < t_kala: lo = m
        else: hi = m
    return 0.5 * (lo + hi)


def kepler_donem(a):
    return 2 * math.pi * math.sqrt(a ** 3 / GM)


def yuzey_cekimi(r=R_EKV):
    return GM / r ** 2


def ekvator_hizi():
    return 2 * math.pi * R_EKV / T_DONME


def olcek_yuksekligi(T=T_1BAR, g=None):
    g = g or yuzey_cekimi()
    return R_GAZ * T / (MU * g)


def yogunluk(P_bar, T):
    return P_bar * 1e5 * MU / (R_GAZ * T)


def allen_eggers_tepe(v, gamma_deg=90.0, H=H_REF):
    """Üstel atmosferde balistik girişte tepe yavaşlama (m/s²): a = v² sinγ / (2 e H). Kütleden ve biçimden bağımsız."""
    return v ** 2 * math.sin(math.radians(gamma_deg)) / (2 * math.e * H)


def tepe_yogunlugu(beta, gamma_deg=90.0, H=H_REF):
    """Tepe yavaşlamanın olduğu yoğunluk ρ* = β sinγ / H (β = m / CdA)."""
    return beta * math.sin(math.radians(gamma_deg)) / H


def giris_sayisal(v0, beta, gamma_deg=90.0, H=H_REF, dt=2e-5, h0=600e3, kayit=None):
    """Üstel (izotermal) atmosferde düz çizgi giriş; yerçekimi dahil. 1 bar düzeyi h=0. Döndürür: tepe a, h(tepe), süreler."""
    s = math.sin(math.radians(gamma_deg)); g = yuzey_cekimi()
    rho0 = yogunluk(1.0, T_1BAR)
    v, h, t = v0, h0, 0.0
    amax, h_amax, t_amax, t_10g = 0.0, h0, 0.0, 0.0
    while h > -50e3 and v > 0.0:
        rho = rho0 * math.exp(-h / H)
        a = rho * v * v / (2 * beta)
        if a > amax:
            amax, h_amax, t_amax = a, h, t
        if a > 10 * G0:
            t_10g += dt
        if kayit is not None and (not kayit or abs(h - kayit[-1][0]) >= 1000):
            kayit.append((h, a / G0, v))
        v += (-a + g * s) * dt; h -= v * s * dt; t += dt
        if a < g * 0.5 and t > t_amax > 0 and v < 2000:
            break
    return dict(a_max=amax, h_amax=h, h_tepe=h_amax, t_10g=t_10g, v_son=v, h_son=h)


def T_adyabat(P_bar):
    """1 bar'da 165 K'den kuru adyabat (Seiff vd. 1996: 0,41–24 bar arası kuru adyabata uyar)."""
    return T_1BAR * P_bar ** KAPPA


def derinlik_adyabat(P_bar, g=REF_G_EKV):
    """1 bar altındaki derinlik (m): dz = (R T / μ g) d lnP, T = T0 P^κ ⇒ z = R T0 (P^κ − 1) / (μ g κ)."""
    return R_GAZ * T_1BAR * (P_bar ** KAPPA - 1) / (MU * g * KAPPA)


def P_sicaklikta(T):
    return (T / T_1BAR) ** (1 / KAPPA)


def limit_hiz(P_bar, T=None, m=M_INSAN, cda=CDA_INSAN, g=REF_G_EKV):
    T = T or T_adyabat(P_bar)
    return math.sqrt(2 * m * g / (yogunluk(P_bar, T) * cda))


def inis_suresi(P1, P2, n=4000, **kw):
    """Limit hızda P1 → P2 (bar) inişi süresi (sn)."""
    lp = np.linspace(math.log(P1), math.log(P2), n)
    P = np.exp(lp); z = np.array([derinlik_adyabat(p) for p in P])
    v = np.array([limit_hiz(p, **kw) for p in P])
    return float(np.sum(np.diff(z) / (0.5 * (v[1:] + v[:-1]))))


def bagil_giris_hizi(v_dusus, enlem_deg=0.0):
    """Dikey düşen (açısal momentumu sıfır) cismin, katı dönen atmosfere göre hızı. Rüzgâr (≤150 m/s) ihmal."""
    v_don = ekvator_hizi() * math.cos(math.radians(enlem_deg))
    return math.hypot(v_dusus, v_don)


def acisal_cap(r_merkez, R=R_EKV):
    """Merkezden r uzaklıktan görülen ekvator çapı (derece)."""
    return math.degrees(2 * math.asin(min(1.0, R / r_merkez)))


def hesapla():
    s = {}
    s["kacis_hizi_kms"] = sonuc(round(kacis_hizi() / 1e3, 2), "km/s", "ANALITIK", "√(2GM/R), R = ekvator 1 bar")
    v_io = varis_hizi(IO_A)
    s["io_varis_hizi_kms"] = sonuc(round(v_io / 1e3, 1), "km/s", "ANALITIK", "enerji korunumu",
                                   "Io uzaklığında Jüpiter'e göre durgun bırakılma; sürtünmesiz")
    t_io = radyal_dusus_suresi(IO_A)
    s["io_dusus_suresi_sa"] = sonuc(round(t_io / 3600, 1), "saat", "ANALITIK", "radyal Kepler düşüşü")
    s["io_uzaklik_km"] = sonuc(round(IO_A / 1e3), "km", "LITERATUR", "Wikipedia Io: (periapsis+apoapsis)/2")
    s["io_uzaklik_R"] = sonuc(round(IO_A / R_EKV, 1), "Jüpiter yarıçapı", "ANALITIK", "oran")
    r_1sa = yaricap_kala(IO_A, 3600)
    s["bir_saat_kala"] = {"uzaklik_km": sonuc(round((r_1sa - R_EKV) / 1e3, -3), "km (1 bar üstü)", "ANALITIK", "radyal düşüş tersine çözüm"),
                          "hiz_kms": sonuc(round(varis_hizi(IO_A, r_1sa) / 1e3, 1), "km/s", "ANALITIK", "")}
    g = yuzey_cekimi()
    s["cekim_ms2"] = sonuc(round(g, 2), "m/s²", "ANALITIK", "GM/R², dönme yok",
                           "ekvatorda dönme ile 23,12; kutupta 27,01 (NASA)")
    s["agirlik_kat"] = {"ekvator": sonuc(round(REF_G_EKV / G0, 2), "×Dünya", "LITERATUR", "NASA g_ekv / 9,81"),
                        "kutup": sonuc(round(REF_G_KUTUP / G0, 2), "×Dünya", "LITERATUR", "NASA g_kutup / 9,81")}
    s["agirlik_kg_70"] = {"ekvator": sonuc(round(70 * REF_G_EKV / G0), "kg (tartı)", "ANALITIK", "70 kg × oran"),
                          "kutup": sonuc(round(70 * REF_G_KUTUP / G0), "kg (tartı)", "ANALITIK", "70 kg × oran")}
    s["ekvator_hizi_kms"] = sonuc(round(ekvator_hizi() / 1e3, 1), "km/s", "ANALITIK", "2πR / yıldız günü")
    ke = 0.5 * v_io ** 2
    s["kinetik_enerji_GJ_kg"] = sonuc(round(ke / 1e9, 2), "GJ/kg", "ANALITIK", "v²/2")
    s["tnt_kat"] = sonuc(round(ke / TNT_J_KG), "kg TNT / kg", "ANALITIK", "v²/2 ÷ 4,184 MJ/kg")
    s["insan_tnt_ton"] = sonuc(round(ke * M_INSAN / TNT_J_KG / 1e3), "ton TNT", "ANALITIK", "70 kg")
    s["buharlasma_kat"] = sonuc(round(ke / SU_BUHAR_J_KG), "×", "ANALITIK",
                                "v²/2 ÷ (37→100 °C ısıtma + buharlaşma)", "vücut su gibi alınır")
    H = olcek_yuksekligi()
    s["olcek_yuksekligi_km"] = sonuc(round(H / 1e3, 1), "km", "ANALITIK", "RT/(μg), 165 K", "NASA: 27 km")
    a_dik = allen_eggers_tepe(v_io)
    s["tepe_g_dikey"] = sonuc(round(a_dik / G0, -1), "g", "KABA", "Allen–Eggers, H = 27 km, dikey",
                              "izotermal üstel atmosfer; kütle ve biçimden bağımsız", "H 20–35 km → ×0,77–1,35")
    a_sig = allen_eggers_tepe(v_io, 8.5)
    s["tepe_g_8_5_derece"] = sonuc(round(a_sig / G0, -1), "g", "KABA", "Allen–Eggers, γ = 8,5°",
                                   "karşılaştırma için sığ giriş açısı")
    beta = M_INSAN / CDA_INSAN
    sim = giris_sayisal(v_io, beta)
    s["giris_sayisal"] = {
        "tepe_g": sonuc(round(sim["a_max"] / G0, -1), "g", "SAYISAL", "düz çizgi giriş, üstel atmosfer, yerçekimi dahil"),
        "tepe_yukseklik_km": sonuc(round(sim["h_tepe"] / 1e3), "km (1 bar üstü)", "KABA", "ρ* = β/H"),
        "10g_ustu_sure_sn": sonuc(round(sim["t_10g"], 1), "sn", "SAYISAL", "a > 10 g süresi"),
    }
    s["tepe_yogunluk_kgm3"] = sonuc(float(f"{tepe_yogunlugu(beta):.2g}"), "kg/m³", "KABA", "ρ* = β/H", f"β = {beta:.0f} kg/m²")
    s["rho_1bar"] = sonuc(round(yogunluk(1, T_1BAR), 3), "kg/m³", "ANALITIK", "ideal gaz, μ = 2,22", "NASA: 0,16")
    s["adyabat_us"] = sonuc(round(KAPPA, 3), "", "ANALITIK", "R/cp, H2 %89,8 + He %10,2")
    s["T_22bar_K"] = sonuc(round(T_adyabat(22), -1), "K", "KABA", "kuru adyabat 165 K·P^κ",
                           "Seiff 1996: 0,41–24 bar kuru adyabata uyar")
    s["T_22bar_C"] = sonuc(round(T_adyabat(22) - 273.15, -1), "°C", "KABA", "")
    s["derinlik_22bar_km"] = sonuc(round(derinlik_adyabat(22) / 1e3), "km", "ANALITIK", "hidrostatik + adyabat",
                                   "g = 23,12 sabit", "ölçüm (Seiff 1998): 132 km")
    s["P_100C_bar"] = sonuc(round(P_sicaklikta(373.15), 1), "bar", "KABA", "adyabat tersinir")
    s["derinlik_100C_km"] = sonuc(round(derinlik_adyabat(P_sicaklikta(373.15)) / 1e3), "km", "KABA", "")
    s["limit_hiz_ms"] = {f"{p}bar": sonuc(round(limit_hiz(p)), "m/s", "ANALITIK", "√(2mg/ρCdA)",
                                         "70 kg, CdA 0,7 m²") for p in (1, 5, 22)}
    s["inis_1_22bar_dk"] = sonuc(round(inis_suresi(1, 22) / 60, 1), "dk", "SAYISAL", "limit hızda iniş",
                                 "70 kg, CdA 0,7 m²", "CdA ±%50 → ×0,8–1,2")
    s["metalik_H_km"] = sonuc(10000, "km (>)", "LITERATUR", "Wikipedia 'Atmosphere of Jupiter' (Guillot 1999 vd.)")
    s["metalik_H_yaricap_orani"] = sonuc(round(REF_METALIK_H_DERINLIK / R_EKV, 2), "R", "ANALITIK", "oran")
    # --- Tam video ekleri ---
    s["kutup_yaricap_km"] = sonuc(66854, "km", "LITERATUR", "NASA NSSDC")
    s["basiklik_fark_km"] = sonuc(round((R_EKV - R_KUTUP) / 1e3), "km", "ANALITIK", "ekvator − kutup yarıçapı")
    s["gun_sa_dk"] = sonuc([int(T_DONME // 3600), int(T_DONME % 3600 // 60)], "sa, dk", "LITERATUR", "9,9250 sa (9 sa 55 dk 30 sn)")
    s["bagil_giris_kms"] = {"ekvator": sonuc(round(bagil_giris_hizi(v_io) / 1e3, 1), "km/s", "ANALITIK",
                                             "√(v² + v_dönme²)", "katı dönen atmosfer; rüzgâr ihmal"),
                            "enlem45": sonuc(round(bagil_giris_hizi(v_io, 45) / 1e3, 1), "km/s", "ANALITIK", ""),
                            "kutup": sonuc(round(bagil_giris_hizi(v_io, 90) / 1e3, 1), "km/s", "ANALITIK", "")}
    s["tropopoz"] = {"bar": sonuc(REF_TROPOPOZ_BAR, "bar", "LITERATUR", "Wikipedia"),
                     "K": sonuc(REF_TROPOPOZ_K, "K", "LITERATUR", "Wikipedia"),
                     "km": sonuc(REF_TROPOPOZ_KM, "km (1 bar üstü)", "LITERATUR", "Wikipedia")}
    s["superkritik"] = {"K": sonuc(REF_SUPERKRITIK_K, "K", "LITERATUR", "H2 kritik sıcaklığı"),
                        "bar": sonuc(REF_SUPERKRITIK_BAR, "bar", "LITERATUR", "H2 kritik basıncı")}
    s["derinlik_13bar_km"] = sonuc(round(derinlik_adyabat(REF_SUPERKRITIK_BAR) / 1e3), "km", "KABA",
                                   "adyabat + hidrostatik", "13 bar düzeyi; sıcaklık 33 K'nin çok üstünde")
    s["T_13bar_K"] = sonuc(round(T_adyabat(REF_SUPERKRITIK_BAR), -1), "K", "KABA", "kuru adyabat")
    s["io_yorunge_hizi_kms"] = sonuc(round(math.sqrt(GM / IO_A) / 1e3, 1), "km/s", "ANALITIK", "√(GM/a), dairesel yörünge")
    r10 = yaricap_kala(IO_A, 600)
    s["gorunum"] = {"baslangic_derece": sonuc(round(acisal_cap(IO_A), 1), "°", "ANALITIK", "2·asin(R/r)"),
                    "bir_saat_kala_derece": sonuc(round(acisal_cap(r_1sa)), "°", "ANALITIK", ""),
                    "on_dk_kala_derece": sonuc(round(acisal_cap(r10)), "°", "ANALITIK", ""),
                    "on_dk_kala_uzaklik_km": sonuc(round((r10 - R_EKV) / 1e3, -3), "km (1 bar üstü)", "ANALITIK", ""),
                    "ay_derece": sonuc(round(math.degrees(2 * math.atan(AY_CAP / 2 / AY_UZAKLIK)), 2), "°", "ANALITIK", "Dünya'dan dolunay"),
                    "ay_kat": sonuc(round(acisal_cap(IO_A) / math.degrees(2 * math.atan(AY_CAP / 2 / AY_UZAKLIK))), "×", "ANALITIK", "")}
    s["su_derinligi_22bar_m"] = sonuc(round((22 - 1) * 1e5 / (1000 * G0), -1), "m", "ANALITIK",
                                      "ΔP/(ρ_su·g)", "Dünya'da tatlı suda, 1 bar atmosfer üstüne 21 bar")
    s["egriler"] = egriler()
    return s


def egriler():
    """Sahneler için çizim verisi (görselleştirme; iddia değil)."""
    T = radyal_dusus_suresi(IO_A)
    dus = []
    for i in range(121):
        tk = T * (1 - i / 120)
        r = yaricap_kala(IO_A, tk) if tk > 0 else R_EKV
        dus.append([round(T - tk, 1), round(r / R_EKV, 4), round(varis_hizi(IO_A, r) / 1e3, 3)])
    vi = varis_hizi(IO_A); prof = {}
    for ad, beta in (("insan", M_INSAN / CDA_INSAN), ("sonda", 4 * M_INSAN / CDA_INSAN)):
        k = []; giris_sayisal(vi, beta, kayit=k, dt=1e-4)
        prof[ad] = [[round(h / 1e3, 1), round(a, 1), round(v / 1e3, 3)] for h, a, v in k if -20e3 < h < 400e3]
    ady = [[round(p, 3), round(derinlik_adyabat(p) / 1e3, 2), round(T_adyabat(p), 1)] for p in np.geomspace(1, 22, 40)]
    return dict(dusus=dus, giris=prof, adyabat=ady)


if __name__ == "__main__":
    s = hesapla()
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(os.path.join(kok, "src", "veri"), exist_ok=True)
    json.dump(s, open(os.path.join(kok, "src", "veri", "u3_modeller.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(s, ensure_ascii=False, indent=1))
