"""U4 — "What If the Sun Vanished? The First 8 Minutes, Then 8 Years" bilimsel model kütüphanesi.

Senaryo varsayımı: Güneş bir anda (kütlesi ve ışığıyla) yok olur. Kütle–enerji korunumunu bozan bu olay fiziksel değil;
yalnızca SONUÇLARI incelenir. Yerçekimi değişikliği ve son ışık ışık hızında yayılır (genel görelilik; GW170817).

Sınıflar:
  ANALITIK  : kapalı formül (ışık gecikmesi, yörünge hızı, Hill yarıçapı, teğet yol, denge sıcaklığı)
  SAYISAL   : sayısal integral (yer ısı iletimi, buz büyümesi)
  KABA      : büyük sadeleştirmeli soğuma modeli (yatay ısı taşınımı yok, sera etkisi basit, okyanus karışık katmanı sabit)
  OLCUM     : NASA / Wikipedia'daki ölçüm değeri
Bilinçli olarak YAPILMAYANLAR:
  - Biyoloji (fotosentez, ekosistemler, insan hayatta kalması): modellenmez, yalnızca nitel söylenir.
  - Atmosfer dolaşımı, bulutlar, kar örtüsü, deniz buzu kayması: modellenmez.
  - Basınca bağlı yoğuşma sıcaklığı: sabit 1 bar değerleri kullanılır (kaba).
  - Diğer gezegenlerin birbirini çekmesi: teğet doğru yolda ihmal edilir.
Kaynaklar: hesap/referans/indirilen_u4/KAYNAKLAR.md
"""
from __future__ import annotations
import json, math, os
import numpy as np

# --- Fizik sabitleri ---
C_ISIK = 299792458.0
SIGMA = 5.670374419e-8
# --- NASA NSSDC (Earth fact sheet 15 Kas 2024; Sun 9 May 2024; Moon 11 Oca 2024; planetary 13 Kas 2026) ---
GM_GUNES = 132712e6 * 1e9      # m³/s² (132.712 × 10⁶ km³/s²)
GM_DUNYA = 0.39860e15
GM_AY = 0.00490e15
AU = 149.598e9                 # m (Dünya yarı büyük eksen)
REF_YORUNGE_HIZI = 29.78e3     # m/s
REF_KARACISIM_K = 254.0
GUNES_SABITI = 1361.0          # W/m²
BOND_ALBEDO = 0.294
R_DUNYA = 6371.0e3
AY_A = 0.3844e9                # m
REF_AY_HIZ = 1.022e3           # m/s
YILDIZ_GUNU_SA = 23.9345
GEZEGEN_UZAKLIK_E6KM = {"Merkür": 57.9, "Venüs": 108.2, "Mars": 228.0, "Jüpiter": 778.5, "Satürn": 1432.0,
                        "Uranüs": 2867.0, "Neptün": 4515.0, "Plüton": 5906.4}
# --- Wikipedia (erişim 2026-12-04) ---
REF_ISIK_AU_SN = 499.0          # "Astronomical unit": ≈499 ışık-saniyesi
REF_HILL_KM = 1.5e6             # "Hill sphere": Dünya için ≈1,5 milyon km
REF_GELGIT_ORAN = 0.46          # "Tide": Güneş gelgit kuvveti Ay'ınkinin %46'sı
JEOTERMAL_TW = 47.0             # "Earth's internal heat budget" (Davies & Davies 2010): 47±2 TW
REF_JEOTERMAL_MW = 91.6         # aynı kaynak: ort. 91,6 mW/m²
REF_REKOR_SOGUK_C = -89.2       # "Lowest temperature recorded on Earth": Vostok, 21 Tem 1983
OKYANUS_ORAN = 0.708            # "Earth": %70,8
KARISIK_KATMAN_ARALIK = (0, 200)  # "Ocean heat content": üst karışık katman 0–200 m
# --- Madde sabitleri (standart değerler; Wikipedia "Ice", "Nitrogen", "Oxygen") ---
BUZ_K, BUZ_RHO, BUZ_L = 2.2, 917.0, 334e3      # W/mK (0 °C), kg/m³, J/kg
DENIZ_RHO, DENIZ_C, DENIZ_DONMA = 1025.0, 3990.0, 271.35   # −1,8 °C
KAYA_K, KAYA_RHOC = 2.5, 2.2e6                  # W/mK, J/m³K — VARSAYIM (kuru kaya/toprak tipik), ±%50 duyarlılık
HAVA_CP, P0, G0 = 1004.0, 101325.0, 9.80665
N2_K, N2_L, N2_PAY = 77.4, 199e3, 0.755         # yoğuşma (1 bar), gizli ısı, kütle payı
O2_K, O2_L, O2_PAY = 90.2, 213e3, 0.231
T0 = 288.0                                       # başlangıç yüzey ortalaması (K) — VARSAYIM (≈15 °C)
KARISIK_H = 70.0                                 # m — VARSAYIM (0–200 m aralığında), 30/200 m duyarlılık
YIL = 365.25 * 86400


# ---------------------------------------------------------------- Işık ve yerçekimi
def isik_suresi(d_m):
    return d_m / C_ISIK

def gezegen_karartma(a_m):
    """Güneş'in son ışığının gezegenden yansıyıp Dünya'ya varması, Dünya'nın kendi karanlığından ne kadar sonra (sn)?
    En kısa: karşı konum (dış gezegen) / iç kavuşum; en uzun: dış (üst) kavuşum. Yol: Güneş→gezegen→Dünya."""
    yakın = a_m + abs(a_m - AU) - AU
    uzak = a_m + (a_m + AU) - AU
    return yakın / C_ISIK, uzak / C_ISIK

def yorunge_hizi(a=AU):
    return math.sqrt(GM_GUNES / a)

def hill_yaricapi():
    m_oran = GM_DUNYA / GM_GUNES
    return AU * (m_oran / 3) ** (1 / 3)

def gelgit_orani():
    """Güneş / Ay gelgit kuvveti ≈ (M_g/M_a)·(d_a/d_g)³."""
    return (GM_GUNES / GM_AY) * (AY_A / AU) ** 3

def ay_bagli_mi():
    v_kacis = math.sqrt(2 * (GM_DUNYA + GM_AY) / AY_A)
    return REF_AY_HIZ < v_kacis, v_kacis

def teget_uzaklik(t, v=REF_YORUNGE_HIZI, r0=AU):
    """Çekim kalkınca Dünya teğet doğru üzerinde gider: Güneş'in eski konumuna uzaklık."""
    return math.hypot(r0, v * t)

def yaricapa_varis(r, v=REF_YORUNGE_HIZI, r0=AU):
    return math.sqrt(max(r * r - r0 * r0, 0)) / v

# ---------------------------------------------------------------- Enerji dengesi
def karacisim_sicakligi():
    return (GUNES_SABITI * (1 - BOND_ALBEDO) / (4 * SIGMA)) ** 0.25

def jeotermal_aki():
    return JEOTERMAL_TW * 1e12 / (4 * math.pi * R_DUNYA ** 2)

def jeotermal_denge_T(q=None):
    return ((q if q is not None else jeotermal_aki()) / SIGMA) ** 0.25

def olr(T):
    """Uzaya giden ışınım (W/m²) — KABA: bugünkü sera katsayısı (240/σ·288⁴ ≈ 0,62) su buharı donarken 230 K'de 1'e çıkar."""
    f0 = 240.0 / (SIGMA * T0 ** 4)
    f = np.clip(f0 + (1 - f0) * (T0 - T) / (T0 - 230.0), f0, 1.0)
    return f * SIGMA * T ** 4

HAVA_C = HAVA_CP * P0 / G0                                  # J/m²K (≈1,04e7)
HAVA_KUTLE = P0 / G0                                         # kg/m²
GIZLI = [(O2_K, O2_PAY * HAVA_KUTLE * O2_L), (N2_K, N2_PAY * HAVA_KUTLE * N2_L)]   # J/m², önce O2

def hava_donma_suresi():
    """Havanın tamamının yoğuşması için ALT SINIR (sn): gizli ısı yalnızca yoğuşma sıcaklığında ışınımla atılır,
    alttan gelen yer ısısı yok sayılır (jeotermal hariç) → gerçek süre daha uzun olur."""
    q = jeotermal_aki()
    return sum(g / (SIGMA * Tk ** 4 - q) for Tk, g in GIZLI)


def zaman_izgarasi(t_son=8 * YIL, n=2400, dt0=60.0):
    return np.concatenate([[0.0], np.geomspace(dt0, t_son, n)])

def kara_kolonu(t, k=KAYA_K, rhoc=KAYA_RHOC, olr_f=olr, sabit_Ts=None, derinlik=400.0, nz=180, q_alt=None):
    """1B ısı iletimi (geri Euler, Newton ile ışınım sınırı). Yüzey düğümüne atmosfer ısı sığası eklenir; hava yoğuşurken
    yüzey yoğuşma sıcaklığında tutulur ve gizli ısı harcanır. sabit_Ts verilirse yüzey sabit tutulur (test için)."""
    q_alt = jeotermal_aki() if q_alt is None else q_alt
    kenar = np.concatenate([[0.0], np.geomspace(0.01, derinlik, nz)])
    z = 0.5 * (kenar[1:] + kenar[:-1]); dz = np.diff(kenar)
    T = np.full(nz, T0); Ts = []; enerji_cikan = 0.0; gizli = [g for _, g in GIZLI]; yogusan = []
    C = rhoc * dz; C[0] += HAVA_C if sabit_Ts is None else 0.0
    kd = k / np.diff(z)                                            # düğümler arası iletkenlik (W/m²K)
    for i in range(1, len(t)):
        dt = t[i] - t[i - 1]
        if sabit_Ts is not None:
            T[0] = sabit_Ts
        # tridiagonal: C/dt·(Tn−T) = akılar
        Tn = T.copy()
        for _ in range(3):
            a = np.zeros(nz); b = C / dt; c = np.zeros(nz); d = C / dt * T
            b[:-1] += kd; b[1:] += kd; a[1:] = -kd; c[:-1] = -kd
            d[-1] += q_alt
            if sabit_Ts is not None:
                b[0] = 1.0; a[0] = c[0] = 0.0; d[0] = sabit_Ts
            else:
                Ta = Tn[0]; F = float(olr_f(Ta)); dF = (float(olr_f(Ta + 0.01)) - F) / 0.01
                b[0] += dF; d[0] += -F + dF * Ta
            for j in range(1, nz):                              # Thomas
                m = a[j] / b[j - 1]; b[j] -= m * c[j - 1]; d[j] -= m * d[j - 1]
            x = np.empty(nz); x[-1] = d[-1] / b[-1]
            for j in range(nz - 2, -1, -1): x[j] = (d[j] - c[j] * x[j + 1]) / b[j]
            Tn = x
        if sabit_Ts is None:
            for gi, (Tk, _) in enumerate(GIZLI):               # yoğuşma: yüzeyi Tk'de tut, açığı gizli ısıdan öde
                if gizli[gi] > 0 and Tn[0] < Tk:
                    acik = (Tk - Tn[0]) * C[0]; al = min(acik, gizli[gi]); gizli[gi] -= al; Tn[0] += al / C[0]
            enerji_cikan += float(olr_f(Tn[0])) * dt
        T = Tn; Ts.append(T[0]); yogusan.append(1 - sum(gizli) / sum(g for _, g in GIZLI))
    return dict(t=t[1:], Ts=np.array(Ts), z=z, T=T, enerji_cikan=enerji_cikan, yogusan=np.array(yogusan))

def okyanus_kolonu(t, H=KARISIK_H, olr_f=olr, sabit_Ts=None, k_buz=BUZ_K):
    """Karışık katman (H m) donma noktasına soğur; sonra buz büyür: ρL·dh/dt = k(Tf−Ts)/h (karışık katman donma
    noktasında kalır; alttan gelen ısı ihmal — buzu biraz hızlı büyütür). Yüzey (buz üstü + atmosfer) Newton ile."""
    Tm = T0; Ts = T0; h = 0.0; out_T = []; out_h = []; gizli = [g for _, g in GIZLI]
    Cm = DENIZ_RHO * DENIZ_C * H + HAVA_C
    for i in range(1, len(t)):
        dt = t[i] - t[i - 1]
        if h == 0.0:
            if sabit_Ts is None:                                 # geri Euler: Cm(Tn−Tm)/dt = −OLR(Tn)
                Tn = Tm
                for _ in range(20):
                    F = float(olr_f(Tn)); dF = (float(olr_f(Tn + 0.01)) - F) / 0.01
                    Tn -= (Cm * (Tn - Tm) / dt + F) / (Cm / dt + dF)
            else:
                Tn = sabit_Ts
            if Tn <= DENIZ_DONMA:
                fazla = (DENIZ_DONMA - Tn) * DENIZ_RHO * DENIZ_C * H     # donma noktasının altına inen enerji → buz
                h = max(fazla / (BUZ_RHO * BUZ_L), 1e-3); Tm = DENIZ_DONMA; Ts = DENIZ_DONMA if sabit_Ts is None else sabit_Ts
            else:
                Tm = Ts = Tn
        else:
            if sabit_Ts is not None:
                Ts = sabit_Ts
            else:                                                # yüzey: HAVA_C dTs/dt = k(Tf−Ts)/h − OLR(Ts)
                Tn = Ts
                for _ in range(20):
                    F = float(olr_f(Tn)); dF = (float(olr_f(Tn + 0.01)) - F) / 0.01
                    g = HAVA_C * (Tn - Ts) / dt - k_buz * (DENIZ_DONMA - Tn) / h + F
                    Tn -= g / (HAVA_C / dt + k_buz / h + dF)
                for gi, (Tk, _) in enumerate(GIZLI):
                    if gizli[gi] > 0 and Tn < Tk:
                        acik = (Tk - Tn) * HAVA_C; al = min(acik, gizli[gi]); gizli[gi] -= al; Tn += al / HAVA_C
                Ts = Tn
            h += k_buz * (DENIZ_DONMA - Ts) / h / (BUZ_RHO * BUZ_L) * dt
        out_T.append(Ts); out_h.append(h)
    return dict(t=t[1:], Ts=np.array(out_T), h=np.array(out_h))

def stefan_h(t, dT, k=BUZ_K):
    return np.sqrt(2 * k * dT * t / (BUZ_RHO * BUZ_L))

def buz_denge_kalinligi(Ts=None, q=None, k=BUZ_K):
    Ts = jeotermal_denge_T() if Ts is None else Ts; q = jeotermal_aki() if q is None else q
    return k * (DENIZ_DONMA - Ts) / q

def ilk_zaman(t, y, esik):
    i = np.argmax(y <= esik)
    return float(t[i]) if y[i] <= esik else None

def kuresel(H=KARISIK_H, kaya=1.0, t=None):
    t = zaman_izgarasi() if t is None else t
    kr = kara_kolonu(t, k=KAYA_K * kaya, rhoc=KAYA_RHOC * kaya); ok = okyanus_kolonu(t, H=H)
    Tg = OKYANUS_ORAN * ok["Ts"] + (1 - OKYANUS_ORAN) * kr["Ts"]
    return dict(t=kr["t"], kara=kr["Ts"], okyanus=ok["Ts"], kuresel=Tg, buz=ok["h"], yogusan=kr["yogusan"])


def hepsi():
    t = zaman_izgarasi(); K = kuresel(t=t)
    def deger(ts, dizi): return float(np.interp(ts, K["t"], dizi))
    anlar = {"1_gun": 86400, "1_hafta": 7 * 86400, "1_ay": 30 * 86400, "1_yil": YIL, "8_yil": 8 * YIL}
    yon = lambda ok: {k: round(deger(v, ok) - 273.15) for k, v in anlar.items()}
    dusuk, yuksek = kuresel(H=30.0, t=t), kuresel(H=200.0, t=t)
    gz = {ad: [round(x / 60, 1) for x in gezegen_karartma(d * 1e9)] for ad, d in GEZEGEN_UZAKLIK_E6KM.items()}
    ay_gecikme = (AY_A + math.hypot(AU, AY_A) - AU) / C_ISIK      # en çok (dördün), sn
    bagli, vk = ay_bagli_mi()
    gecis = {ad: round(yaricapa_varis(d * 1e9) / 86400) for ad, d in GEZEGEN_UZAKLIK_E6KM.items() if d * 1e9 > AU}
    o = {
        "isik_suresi_sn": dict(deger=round(isik_suresi(AU), 1), sinif="ANALITIK"),
        "isik_dk_sn": dict(deger=[int(isik_suresi(AU) // 60), round(isik_suresi(AU) % 60)], sinif="ANALITIK"),
        "yorunge_hizi_kms": dict(deger=round(yorunge_hizi() / 1e3, 2), sinif="ANALITIK"),
        "hill_km": dict(deger=round(hill_yaricapi() / 1e3, -4), sinif="ANALITIK"),
        "ay_kacis_kms": dict(deger=round(vk / 1e3, 2), sinif="ANALITIK"),
        "ay_bagli": dict(deger=bagli, sinif="ANALITIK"),
        "ay_karartma_sn": dict(deger=round(ay_gecikme, 1), sinif="ANALITIK"),
        "gelgit_orani": dict(deger=round(gelgit_orani(), 2), sinif="ANALITIK"),
        "gezegen_karartma_dk": dict(deger=gz, sinif="ANALITIK"),
        "gecis_gun": dict(deger=gecis, sinif="ANALITIK"),
        "uzaklik_8yil_au": dict(deger=round(teget_uzaklik(8 * YIL) / AU, 1), sinif="ANALITIK"),
        "uzaklik_8yil_milyar_km": dict(deger=round(teget_uzaklik(8 * YIL) / 1e12, 1), sinif="ANALITIK"),
        "gunluk_yol_milyon_km": dict(deger=round(REF_YORUNGE_HIZI * 86400 / 1e9, 2), sinif="ANALITIK"),
        "karacisim_K": dict(deger=round(karacisim_sicakligi(), 1), sinif="ANALITIK"),
        "gunes_gucu_PW": dict(deger=round(GUNES_SABITI * math.pi * R_DUNYA ** 2 / 1e15), sinif="ANALITIK"),
        "jeotermal_mW": dict(deger=round(jeotermal_aki() * 1e3, 1), sinif="ANALITIK"),
        "gunes_jeotermal_kat": dict(deger=round(GUNES_SABITI * math.pi * R_DUNYA ** 2 / (JEOTERMAL_TW * 1e12), -2), sinif="ANALITIK"),
        "jeotermal_denge_K": dict(deger=round(jeotermal_denge_T(), 1), sinif="ANALITIK"),
        "kuresel_C": dict(deger=yon(K["kuresel"]), sinif="KABA"),
        "kara_C": dict(deger=yon(K["kara"]), sinif="KABA"),
        "okyanus_yuzey_C": dict(deger=yon(K["okyanus"]), sinif="KABA"),
        "kuresel_C_H30": dict(deger=yon(dusuk["kuresel"]), sinif="KABA"),
        "kuresel_C_H200": dict(deger=yon(yuksek["kuresel"]), sinif="KABA"),
        "kara_donma_gun": dict(deger=round(ilk_zaman(K["t"], K["kara"], 273.15) / 86400, 1), sinif="KABA"),
        "kuresel_donma_gun": dict(deger=round(ilk_zaman(K["t"], K["kuresel"], 273.15) / 86400), sinif="KABA"),
        "okyanus_buz_baslangic_gun": dict(deger=round(float(K["t"][np.argmax(K["buz"] > 0)]) / 86400), sinif="KABA"),
        "buz_m": dict(deger={k: round(deger(v, K["buz"]), 1) for k, v in anlar.items() if v >= YIL}, sinif="KABA"),
        "hava_yogusma_baslangic_yil": dict(deger=(round(ilk_zaman(K["t"], -K["yogusan"], -1e-6) / YIL, 1) if (K["yogusan"] > 1e-6).any() else None), sinif="KABA"),
        "hava_yogusan_8yil_yuzde": dict(deger=round(100 * float(K["yogusan"][-1])), sinif="KABA"),
        "kuresel_donma_gun_aralik": dict(deger=[round(ilk_zaman(x["t"], x["kuresel"], 273.15) / 86400) for x in (dusuk, yuksek)], sinif="KABA"),
        "buz_baslangic_gun_aralik": dict(deger=[round(float(x["t"][np.argmax(x["buz"] > 0)]) / 86400) for x in (dusuk, yuksek)], sinif="KABA"),
        "buz_8yil_aralik_m": dict(deger=[round(float(x["buz"][-1]), 1) for x in (dusuk, yuksek)], sinif="KABA"),
        "gecis_yil": dict(deger={k: round(v / 365.25, 1) for k, v in gecis.items()}, sinif="ANALITIK"),
        "kuresel_K_8yil": dict(deger=round(deger(8 * YIL, K["kuresel"])), sinif="KABA"),
        "hava_donma_yil": dict(deger=round(hava_donma_suresi() / YIL), sinif="KABA"),
        "yildiz_gunu_sa": dict(deger=YILDIZ_GUNU_SA, sinif="OLCUM"),
        "okyanus_orani": dict(deger=OKYANUS_ORAN, sinif="OLCUM"),
        "rekor_soguk_C": dict(deger=REF_REKOR_SOGUK_C, sinif="OLCUM"),
        "o2_K": dict(deger=O2_K, sinif="OLCUM"), "n2_K": dict(deger=N2_K, sinif="OLCUM"),
        "emilen_Wm2": dict(deger=round(GUNES_SABITI * (1 - BOND_ALBEDO) / 4, 1), sinif="ANALITIK"),
        "buz_tabana_bin_yil": dict(deger=round(BUZ_RHO * BUZ_L * 3700.0 ** 2 / (2 * BUZ_K * (DENIZ_DONMA - jeotermal_denge_T())) / YIL / 1e3), sinif="KABA"),
        "jeotermal_TW": dict(deger=JEOTERMAL_TW, sinif="OLCUM"), "radyojenik_TW": dict(deger=[15, 41], sinif="LITERATUR"),
        "nasa_karacisim_K": dict(deger=REF_KARACISIM_K, sinif="OLCUM"),
        "buz_denge_km": dict(deger=round(buz_denge_kalinligi() / 1e3, 1), sinif="KABA"),
        "okyanus_ort_derinlik_km": dict(deger=3.7, sinif="OLCUM"),
        "seri": dict(deger=dict(gun=[round(x / 86400, 3) for x in K["t"][::12]], kuresel=[round(x - 273.15, 1) for x in K["kuresel"][::12]],
                                kara=[round(x - 273.15, 1) for x in K["kara"][::12]], okyanus=[round(x - 273.15, 1) for x in K["okyanus"][::12]],
                                buz=[round(x, 2) for x in K["buz"][::12]],
                                kuresel_H30=[round(x - 273.15, 1) for x in dusuk["kuresel"][::12]], kuresel_H200=[round(x - 273.15, 1) for x in yuksek["kuresel"][::12]]), sinif="KABA"),
    }
    return o


if __name__ == "__main__":
    o = hepsi(); kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json.dump(o, open(os.path.join(kok, "src", "veri", "u4_modeller.json"), "w"), ensure_ascii=False, indent=1)
    for k, v in o.items():
        if k != "seri": print(k, v["deger"], v["sinif"])
