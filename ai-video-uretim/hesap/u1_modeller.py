"""U1 — "What If the Moon Orbited at Half the Distance?" bilimsel model kütüphanesi.

Her sonuç bir SINIF taşır:
  ANALITIK  : kapalı formül (fizik yasası + ölçülmüş sabitler)
  SAYISAL   : sayısal simülasyon (N-cisim entegrasyonu)
  OLCEKLEME : bugünkü ölçümün kuvvet yasasıyla ölçeklenmesi (büyük belirsizlik)
  GORSEL    : yalnızca canlandırma; sayı iddiası taşımaz

Bilinçli olarak YAPILMAYANLAR (bkz. kayit/u1_model_kaydi.md):
  - Şehir bazlı su baskını, kıyı gelgiti ya da deprem tahmini (havza rezonansı, batimetri,
    kıyı şekli ve yer kabuğu modelleri gerekir; denge gelgiti bunları VERMEZ).
Sabitler: NASA NSSDC Fact Sheets (hesap/referans/nasa_*.html), CODATA 2018 G.
"""
from __future__ import annotations
import json, math, os
import numpy as np

# --- Sabitler (NASA NSSDC Fact Sheets) ---
G = 6.67430e-11
M_E = 5.9722e24; R_E = 6.371e6            # Earth mass, volumetric mean radius
M_M = 0.07346e24; R_M = 1.7374e6          # Moon mass, volumetric mean radius
M_S = 1.9884e30;  R_S = 6.957e8           # Sun mass, volumetric mean radius
A_M = 3.844e8                             # Moon semimajor axis (m)
AU = 1.495978707e11
T_SID_OLCULEN = 27.3217                   # gün, NASA "Revolution period"
T_SYN_OLCULEN = 29.53
YIL = 365.256
OMEGA_E = 7.2921159e-5                    # Dünya dönüş açısal hızı (rad/s)
# Bağımsız referanslar (testlerde kullanılır)
REF_GELGIT_TEORIK_M = 0.54                # Wikipedia "Tide": ~54 cm (düzgün okyanus, kara yok)
REF_TUTULMA_MAKS_GENISLIK_KM = 267        # Wikipedia "Solar eclipse": en elverişli koşulda
REF_TUTULMA_MAKS_SURE_DK = 7.0            # "over 7 minutes"
REF_AY_UZAKLASMA_CM_YIL = 3.8             # Wikipedia "Lunar Laser Ranging": 3.8 cm/yıl
REF_DOLUNAY_LUKS = (0.05, 0.1)            # Wikipedia "Moonlight"
REF_GUN_UZAMA_GELGIT_MS_YUZYIL = 2.3      # Stephenson et al. 2016 (tidal part) — literatür değeri


def sonuc(deger, birim, sinif, yontem, varsayim="", belirsizlik=""):
    return dict(deger=deger, birim=birim, sinif=sinif, yontem=yontem, varsayim=varsayim, belirsizlik=belirsizlik)


# ---------------- ANALİTİK ----------------
def yildiz_donemi_gun(a):
    return 2 * math.pi * math.sqrt(a**3 / (G * (M_E + M_M))) / 86400

def sinodik_gun(t):
    return 1 / (1 / t - 1 / YIL)

def denge_gelgiti_araligi(a):
    """Denge gelgiti: zirve (θ=0) ile en alçak (θ=90°) arası fark = (3/2)(m/M) R^4/a^3.
    Wikipedia bunu 'theoretical amplitude … about 54 cm' olarak verir (aynı büyüklük)."""
    return 1.5 * (M_M / M_E) * R_E**4 / a**3

def golge_genisligi_km(a_ay, d_gunes=AU):
    """Tam tutulma: Ay'ın tam gölge (umbra) konisinin Dünya yüzeyindeki çapı (alt-Ay noktasında, dik geliş)."""
    D = d_gunes - a_ay
    L = D * R_M / (R_S - R_M)                  # umbra konisinin uzunluğu
    x = a_ay - R_E
    return max(0.0, 2 * R_M * (1 - x / L)) / 1e3

def tutulma_suresi_dk(a_ay, d_gunes=AU):
    """Yaklaşık en uzun tam tutulma: gölge genişliği / (Ay yörünge hızı − ekvatorda yüzey dönüş hızı).
    Basitleştirme: Ay ve gözlemci ekvatorda, Ay yörünge düzlemi ekvatorda."""
    v_ay = math.sqrt(G * (M_E + M_M) / a_ay)
    # gölgenin yüzeydeki hızı: Ay'ın açısal hızı × (a − R_E) ölçekli; basit yaklaşım
    v_golge = v_ay * (a_ay - R_E) / a_ay
    v_yuzey = OMEGA_E * R_E
    return golge_genisligi_km(a_ay, d_gunes) * 1e3 / (v_golge - v_yuzey) / 60

def acisal_cap(a, r):
    return math.degrees(2 * math.atan(r / a))

def hill_yaricapi(a_e=AU):
    return a_e * (M_E / (3 * M_S)) ** (1 / 3)

def roche(akiskan=True):
    rho_e = M_E / (4 / 3 * math.pi * R_E**3); rho_m = M_M / (4 / 3 * math.pi * R_M**3)
    return (2.44 if akiskan else 1.26) * R_E * (rho_e / rho_m) ** (1 / 3)


def ay_tutulmasi_tamlik_dk(a_ay, d_gunes=AU, t_syn=None):
    """En uzun tam AY tutulması: Ay, Dünya'nın tam gölge konisinin merkezinden geçer.
    Gölge yarıçapı (Ay mesafesinde) r_u = R_E − a(R_S − R_E)/D; bağıl hız = 2πa / sinodik ay."""
    t_syn = t_syn or sinodik_gun(yildiz_donemi_gun(a_ay))
    r_u = R_E - a_ay * (R_S - R_E) / d_gunes
    v = 2 * math.pi * a_ay / (t_syn * 86400)
    return max(0.0, 2 * (r_u - R_M) / v / 60)

def ay_dogus_gecikmesi_dk(t_syn):
    """Ay'ın her gün ne kadar geç doğduğu (ortalama): ay günü − 1 gün; ay günü = 1/(1 − 1/T_syn) gün."""
    return (1 / (1 - 1 / t_syn) - 1) * 1440

def gelgit_araligi_saat(t_syn):
    """Ana (M2) gelgit periyodu = ay gününün yarısı."""
    return 24 / (1 - 1 / t_syn) / 2

def gunes_ay_gelgit_orani(a_ay, d_gunes=AU):
    return (M_S / d_gunes**3) / (M_M / a_ay**3)

def lazer_gidis_donus_sn(a_ay):
    """Yüzeyden yüzeye lazer gidiş-dönüş süresi (LLR): 2(a − R_E − R_M)/c."""
    return 2 * (a_ay - R_E - R_M) / 299_792_458

def yorunge_hizi_kms(a_ay):
    return math.sqrt(G * (M_E + M_M) / a_ay) / 1e3


# ---------------- ÖLÇEKLEME (büyük belirsizlik) ----------------
def gelgit_torku_kat(oran):
    """Gelgit torku ∝ a^-6 (aynı Love sayısı k2 ve kayıp faktörü Q varsayımıyla)."""
    return oran ** -6

def uzaklasma_kat(oran):
    """da/dt ∝ tork / (dL/da), L ∝ a^(1/2) → da/dt ∝ a^(-11/2)."""
    return oran ** -5.5


# ---------------- SAYISAL: Güneş–Dünya–Ay N-cisim ----------------
def nbody(a_ay, gun=120.0, dt=300.0, e_ay=0.0):
    """Yoshida 4. derece simplektik entegratör, barisentrik çerçeve.
    Başlangıç: Dünya dairesel güneş yörüngesinde; Ay Dünya etrafında (e_ay ile, perijede) — ekliptik düzlemde."""
    m = np.array([M_S, M_E, M_M])
    x = np.zeros((3, 3)); v = np.zeros((3, 3))
    v_e = math.sqrt(G * M_S / AU)
    x[1] = [AU, 0, 0]; v[1] = [0, v_e, 0]
    r_p = a_ay * (1 - e_ay)
    v_p = math.sqrt(G * (M_E + M_M) * (1 + e_ay) / r_p)
    # Dünya-Ay ağırlık merkezi etrafında ayır
    mu = M_M / (M_E + M_M)
    x[2] = x[1] + [r_p * (1 - mu), 0, 0]; x[1] = x[1] - [r_p * mu, 0, 0]
    v[2] = v[1] + [0, v_p * (1 - mu), 0]; v[1] = v[1] - [0, v_p * mu, 0]
    p = (m[:, None] * v).sum(0) / m.sum(); v -= p

    def ivme(x):
        a = np.zeros_like(x)
        for i in range(3):
            for j in range(3):
                if i != j:
                    d = x[j] - x[i]; a[i] += G * m[j] * d / np.linalg.norm(d) ** 3
        return a

    w1 = 1 / (2 - 2 ** (1 / 3)); w0 = -2 ** (1 / 3) * w1
    c = [w1 / 2, (w0 + w1) / 2, (w0 + w1) / 2, w1 / 2]; d = [w1, w0, w1]
    n = int(gun * 86400 / dt)
    t_list, r_list, aci_list, yol = [], [], [], []
    def enerji():
        k = 0.5 * (m * (v**2).sum(1)).sum(); u = 0
        for i in range(3):
            for j in range(i + 1, 3): u -= G * m[i] * m[j] / np.linalg.norm(x[i] - x[j])
        return k + u
    E0 = enerji()
    for s in range(n):
        for k in range(4):
            x += c[k] * dt * v
            if k < 3: v += d[k] * dt * ivme(x)
        rel = x[2] - x[1]
        t_list.append((s + 1) * dt / 86400); r_list.append(np.linalg.norm(rel)); aci_list.append(math.atan2(rel[1], rel[0]))
        if s % int(3 * 3600 / dt) == 0:
            yol.append([round(t_list[-1], 4), round(rel[0] / R_E, 3), round(rel[1] / R_E, 3)])
    E1 = enerji()
    aci = np.unwrap(np.array(aci_list)); t = np.array(t_list); r = np.array(r_list)
    # yıldız dönemi: açının 2π katlarını geçiş zamanları
    tur = (aci - aci[0]) / (2 * math.pi)
    gecis = [np.interp(k, tur, t) for k in range(1, int(tur[-1]) + 1)]
    donemler = np.diff([0.0] + gecis)
    return dict(donem_ort_gun=float(np.mean(donemler)), donem_std_gun=float(np.std(donemler)), tur=len(gecis),
                r_ort_km=float(r.mean() / 1e3), r0_km=float(a_ay / 1e3),
                r_min_km=float(r.min() / 1e3), r_max_km=float(r.max() / 1e3), enerji_bagil_hata=float(abs((E1 - E0) / E0)),
                ornek_t=t[::288].round(3).tolist(), ornek_r_km=(r[::288] / 1e3).round(1).tolist(),
                yol_gun_x_y_dunyaR=yol)


def nbody_kalibre(hedef_ort, gun=120.0, tekrar=4):
    """Başlangıç yarıçapını, simülasyondaki ORTALAMA Dünya–Ay mesafesi hedefe eşit olana kadar ayarlar.
    (Güneş pertürbasyonu altında iki cisim dairesel hızıyla başlatılan yörüngenin ortalama yarıçapı kayar.)"""
    r0 = hedef_ort
    for _ in range(tekrar):
        s = nbody(r0, gun=gun)
        r0 *= hedef_ort / (s["r_ort_km"] * 1e3)
    return nbody(r0, gun=gun)


def hesapla(oran=0.5, simulasyon=True):
    a1 = A_M * oran
    s = {}
    s["mesafe_km"] = {"simdi": A_M / 1e3, "yeni": a1 / 1e3}
    s["gelgit_kuvveti_kat"] = sonuc((A_M / a1) ** 3, "×", "ANALITIK", "Gelgit ivmesi ∝ M/r³")
    s["teorik_gelgit_m"] = {
        "simdi": sonuc(round(denge_gelgiti_araligi(A_M), 3), "m", "ANALITIK", "Denge gelgiti (3/2)(m/M)R⁴/a³",
                       "Düzgün derinlikte küresel okyanus, kara yok, okyanus anında dengeye gelir",
                       "Gerçek kıyı gelgitleri havza rezonansına göre 0–16 m arası değişir; bu değer kıyı tahmini DEĞİLDİR"),
        "yeni": sonuc(round(denge_gelgiti_araligi(a1), 3), "m", "ANALITIK", "Aynı formül", "Aynı", "Aynı; ayrıca rezonans koşulları değişir")}
    t1 = yildiz_donemi_gun(a1)
    s["yildiz_ayi_gun"] = {"simdi_hesap": sonuc(round(yildiz_donemi_gun(A_M), 3), "gün", "ANALITIK", "Kepler III"),
                           "simdi_olculen": T_SID_OLCULEN, "yeni": sonuc(round(t1, 2), "gün", "ANALITIK", "Kepler III", "Dairesel yörünge")}
    s["sinodik_ay_gun"] = {"simdi_olculen": T_SYN_OLCULEN, "yeni": sonuc(round(sinodik_gun(t1), 2), "gün", "ANALITIK", "1/(1/T − 1/yıl)")}
    s["acisal_cap_derece"] = {"ay_simdi": round(acisal_cap(A_M, R_M), 3), "ay_yeni": round(acisal_cap(a1, R_M), 3),
                              "gunes": round(acisal_cap(AU, R_S), 3)}
    s["gorunur_alan_kat"] = sonuc(round((acisal_cap(a1, R_M) / acisal_cap(A_M, R_M)) ** 2, 2), "×", "ANALITIK", "Açısal çap oranının karesi")
    s["dolunay_aydinlatma_luks"] = sonuc([round(REF_DOLUNAY_LUKS[0] * (A_M / a1) ** 2, 2), round(REF_DOLUNAY_LUKS[1] * (A_M / a1) ** 2, 2)],
                                         "lux", "OLCEKLEME", "Bugünkü 0,05–0,1 lux × (a₀/a)²", "Aynı yansıtıcılık ve evre")
    s["tam_tutulma"] = {
        "genislik_km_simdi_ort": sonuc(round(golge_genisligi_km(A_M)), "km", "ANALITIK", "Umbra koni geometrisi", "Ortalama mesafeler; ortalama mesafede tam gölge yüzeye çoğu zaman ulaşamaz (0 → halkalı tutulma)"),
        "genislik_km_yeni": sonuc(round(golge_genisligi_km(a1)), "km", "ANALITIK", "Umbra koni geometrisi", "Alt-Ay noktası, dik geliş; eğik gelişte iz daha geniş"),
        "sure_dk_yeni": sonuc(round(tutulma_suresi_dk(a1), 1), "dk", "ANALITIK", "Gölge genişliği / bağıl hız", "Ekvator, yörünge ekvator düzleminde", "±%25 (geometri basitleştirmesi)")}
    ts1 = sinodik_gun(t1)
    s["ay_tutulmasi_tamlik_dk"] = {"simdi": sonuc(round(ay_tutulmasi_tamlik_dk(A_M, t_syn=T_SYN_OLCULEN), 1), "dk", "ANALITIK", "Dünya umbra konisi / bağıl hız", "Merkezi geçiş, ortalama mesafeler"),
                                   "yeni": sonuc(round(ay_tutulmasi_tamlik_dk(a1, t_syn=ts1), 1), "dk", "ANALITIK", "Aynı", "Aynı", "±10% (bugünkü rekorla kıyas: model 101, gözlem ~107 dk)")}
    s["ay_dogus_gecikmesi_dk"] = {"simdi": sonuc(round(ay_dogus_gecikmesi_dk(T_SYN_OLCULEN), 1), "dk", "ANALITIK", "1/(1−1/T_syn) − 1 gün"),
                                  "yeni": sonuc(round(ay_dogus_gecikmesi_dk(ts1), 1), "dk", "ANALITIK", "Aynı", "Ortalama; enleme ve mevsime göre değişir")}
    s["gelgit_araligi_saat"] = {"simdi": sonuc(round(gelgit_araligi_saat(T_SYN_OLCULEN), 3), "saat", "ANALITIK", "Ay günü / 2 (M2)"),
                                "yeni": sonuc(round(gelgit_araligi_saat(ts1), 3), "saat", "ANALITIK", "Aynı")}
    s["gunes_ay_gelgit_orani"] = {"simdi": sonuc(round(gunes_ay_gelgit_orani(A_M), 3), "", "ANALITIK", "(M☉/D³)/(M☾/a³)"),
                                  "yeni": sonuc(round(gunes_ay_gelgit_orani(a1), 4), "", "ANALITIK", "Aynı", "Bahar/ölü gelgit farkı neredeyse kaybolur")}
    s["lazer_gidis_donus_sn"] = {"simdi": sonuc(round(lazer_gidis_donus_sn(A_M), 3), "sn", "ANALITIK", "2(a−R⊕−R☾)/c"), "yeni": sonuc(round(lazer_gidis_donus_sn(a1), 3), "sn", "ANALITIK", "Aynı")}
    s["dunya_acisal_cap_aydan_derece"] = {"simdi": sonuc(round(acisal_cap(A_M, R_E), 2), "°", "ANALITIK", "2·atan(R⊕/a)"), "yeni": sonuc(round(acisal_cap(a1, R_E), 2), "°", "ANALITIK", "Aynı")}
    s["yorunge_hizi_kms"] = {"simdi": sonuc(round(yorunge_hizi_kms(A_M), 3), "km/s", "ANALITIK", "√(GM/a)"), "yeni": sonuc(round(yorunge_hizi_kms(a1), 3), "km/s", "ANALITIK", "√(GM/a)")}
    s["roche_km"] = {"akiskan": round(roche(True) / 1e3), "kati": round(roche(False) / 1e3)}
    s["hill_km"] = round(hill_yaricapi() / 1e3)
    s["gelgit_torku_kat"] = sonuc(round(gelgit_torku_kat(oran)), "×", "OLCEKLEME", "Tork ∝ a⁻⁶", "Aynı k₂/Q (okyanus kayıp faktörü)",
                                  "Q frekansa ve okyanus rezonansına bağlı; en az ±%50, büyüklük mertebesi doğru")
    s["gun_uzama_ms_yuzyil"] = sonuc(round(REF_GUN_UZAMA_GELGIT_MS_YUZYIL * gelgit_torku_kat(oran)), "ms/yüzyıl", "OLCEKLEME",
                                     "Bugünkü gelgitsel 2,3 ms/yüzyıl × 64", "Aynı k₂/Q", "Büyüklük mertebesi")
    s["ay_uzaklasma_m_yil"] = sonuc(round(REF_AY_UZAKLASMA_CM_YIL / 100 * uzaklasma_kat(oran), 2), "m/yıl", "OLCEKLEME",
                                    "Bugünkü 3,8 cm/yıl × 2^5,5", "Aynı k₂/Q; Dünya'nın dönüşü Ay'dan hızlı kalır", "Büyüklük mertebesi")
    if simulasyon:
        s["nbody_yeni"] = dict(sinif="SAYISAL", **nbody_kalibre(a1, gun=60))
        s["nbody_simdi"] = dict(sinif="SAYISAL", **nbody_kalibre(A_M, gun=120))
    return s


if __name__ == "__main__":
    import time
    t0 = time.time(); s = hesapla(0.5); s["hesap_suresi_sn"] = round(time.time() - t0, 2)
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json.dump(s, open(os.path.join(kok, "src", "veri", "u1_modeller.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in s.items() if not k.startswith("nbody")}, ensure_ascii=False, indent=1))
    for k in ("nbody_simdi", "nbody_yeni"):
        print(k, {kk: vv for kk, vv in s[k].items() if not kk.startswith("ornek")})
