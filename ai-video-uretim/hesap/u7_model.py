"""U7 — şehir tahliye süresi modeli (nokta kuyruk / darboğaz modeli).

Fikir: Şehirden çıkan bütün araçlar sınırdaki çıkış şeritlerinden geçmek zorunda. Toplam çıkış kapasitesi
    C = Σ şerit × q   (araç/saat)
q = tahliye sırasında ÖLÇÜLMÜŞ sürdürülebilir şerit akışı:
    - 600 araç/saat/şerit, ters yön yokken (Dixit, Wolshon & Montz 2011; Ivan 2004, Katrina 2005, Gustav 2008 sayımları)
    - 800–1000 araç/saat/şerit, ters yön (contraflow) ile (aynı çalışma)
    - çapraz kontrol: Jasper 2024 yangın tahliyesi, tek şeritli yolda saatlerce ~800 araç/saat (Borody vd. 2026)
Araçlar evden aynı anda çıkmaz: kalkış eğrisi D(t) (Rayleigh, Jasper çalışmasında en iyi uyan dağılımlardan biri).
Kuyruk: Q'(t) = d(t) − çıkış(t); çıkış(t) = C (kuyruk varken) ya da d(t). Son aracın çıkış anı = tahliye süresi.
Sınırlar (bilerek basit): ağ içi tıkanıklık, kazalar, yakıt, yaya/raylı tahliye ayrı ele alınır; bu yüzden sonuç
yol kapasitesinin izin verdiği EN İYİ durumdur (alt sınır). Gerçek tahliyeler bundan yavaştır (Rita 2005).

Çalıştır: python3 hesap/u7_model.py            (testler + sonuç tablosu)
"""
import json, math, os, sys
import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(KOK, "hesap", "referans", "indirilen_u7")
ANA = ("motorway", "trunk", "primary")
EK = ("secondary", "tertiary")
Q = dict(normal=600.0, contraflow_alt=800.0, contraflow_ust=1000.0)


def kalkis_rayleigh(t, t90):
    """Kalkış birikimli payı: Rayleigh F(t)=1-exp(-t²/2σ²); σ, %90'ı t90 saatte ayrılacak şekilde seçilir."""
    s = t90 / math.sqrt(2 * math.log(10))
    return 1 - np.exp(-(t ** 2) / (2 * s * s))


def tahliye(N, C, t90, dt=1 / 60, tmax=2000.0):
    """N araç, C araç/saat kapasite, kalkışların %90'ı t90 saatte. Dönüş: (t90_cikis, t100_cikis) saat.
    t100 = son aracın çıkışı (N'in %99,9'u — Rayleigh kuyruğu sonsuza uzandığından)."""
    if N <= 0: return 0.0, 0.0
    if t90 <= 0:                                   # herkes aynı anda: kapanış formülü
        return 0.9 * N / C, N / C
    t = np.arange(0, tmax, dt)
    D = N * kalkis_rayleigh(t, t90)
    # nokta kuyruk: birikimli çıkış A(t) = min_s≤t [D(s) + C (t − s)]  (Newell); ayrık özyineleme:
    A = np.empty_like(D); A[0] = 0.0
    for i in range(1, len(t)):
        A[i] = min(D[i], A[i - 1] + C * dt)
        if A[i] >= 0.999 * N and D[i] >= 0.999 * N: A = A[: i + 1]; t = t[: i + 1]; break
    i90 = int(np.searchsorted(A, 0.9 * N)); i100 = int(np.searchsorted(A, 0.999 * N))
    return float(t[min(i90, len(t) - 1)]), float(t[min(i100, len(t) - 1)])


def serit(sehir, siniflar=ANA):
    d = json.load(open(os.path.join(REF, f"cikis_{sehir}.json")))
    return sum(d["ozet"][s]["serit"] for s in siniflar), sum(d["ozet"]["motorway"]["serit"] for _ in [0]), d


# ---------------- testler (bilinen analitik cevaplar) ----------------
def testler():
    sonuc = []
    def ok(ad, kosul, ayr): sonuc.append((ad, bool(kosul), ayr)); return kosul
    # 1) herkes aynı anda: süre = N/C
    a, b = tahliye(60000, 6000, 0); ok("anlık kalkış N/C", abs(b - 10) < 1e-9 and abs(a - 9) < 1e-9, f"{a},{b}")
    # 2) kapasite çok büyük → çıkış kalkış eğrisini izler: t90 ≈ kalkış t90
    a, b = tahliye(1000, 1e9, 6); ok("kapasite sınırsız → t90 = kalkış t90", abs(a - 6) < 0.05, f"{a:.3f}")
    # 3) kapasite çok küçük → süre ≈ N/C (kalkış süresi önemsiz)
    a, b = tahliye(100000, 1000, 1); ok("dar boğaz baskın → ≈ N/C", abs(b - 100) / 100 < 0.02, f"{b:.2f}")
    # 4) monotonluk: kapasite artınca süre kısalır
    x = [tahliye(200000, c, 6)[1] for c in (5000, 10000, 20000)]; ok("kapasite ↑ → süre ↓", x[0] > x[1] > x[2], str([round(v, 2) for v in x]))
    # 5) alt sınır: süre hiçbir zaman max(N/C, kalkış t99.9) altında değil
    N, C, t9 = 300000, 20000, 8
    a, b = tahliye(N, C, t9); s = t9 / math.sqrt(2 * math.log(10)); t999 = s * math.sqrt(2 * math.log(1000))
    ok("alt sınır max(N/C, kalkış)", b >= max(N / C, t999) - 0.02, f"{b:.2f} ≥ {max(N / C, t999):.2f}")
    # (Jasper "tutarlılık" testi kaldırıldı: 800 araç/sa × 8 sa verisinden kurulup aynı veriyi sınıyordu — döngüsel; gerçek doğrulama değil.)
    # 6) %90 süresi her zaman son araç süresinden kısa ya da eşit
    a, b = tahliye(500000, 30000, 10); ok("t90 ≤ t_son", a <= b, f"{a:.2f} ≤ {b:.2f}")
    return sonuc


if __name__ == "__main__":
    t = testler()
    for ad, g, ayr in t: print(("GEÇTİ " if g else "KALDI ") + ad + "  [" + ayr + "]")
    if not all(g for _, g, _ in t): sys.exit(1)
    talep_yolu = os.path.join(REF, "u7_talep.json")
    if not os.path.exists(talep_yolu): print("talep verisi (u7_talep.json) henüz yok — yalnız testler çalıştı"); sys.exit(0)
    talep = json.load(open(talep_yolu))
    out = {}
    for sehir, v in talep["sehirler"].items():
        if v.get("arac") is None: out[sehir] = dict(durum="veri yok"); continue
        d = json.load(open(os.path.join(REF, f"cikis_{sehir}.json")))
        L = sum(d["ozet"][s]["serit"] for s in ANA); Lek = L + sum(d["ozet"][s]["serit"] for s in EK)
        Lmw = d["ozet"]["motorway"]["serit"]
        senaryo = {}
        for ad, (lanes, C, tk) in dict(
                en_iyi_ani=(L, L * Q["normal"], 0),          # herkes aynı anda yola çıkar; yalnız yol kapasitesi
                planli_12sa=(L, L * Q["normal"], 12),        # kalkışların %90'ı 12 saatte (Floyd'da 6 saatlik pencerede ~%50)
                # ters yön: otoyolun giriş yönü şeritleri de dışarı çevrilir (≈ çıkış şeridi kadar varsayılır); ölçülen 800/şerit
                # YALNIZ otoyol şeritlerine uygulanır, diğer yollar 600'de kalır.
                ters_yon=(L + Lmw, 2 * Lmw * Q["contraflow_alt"] + (L - Lmw) * Q["normal"], 12),
                tum_yollar=(Lek, Lek * Q["normal"], 12)).items():  # secondary/tertiary de çıkış olarak kullanılır
            r = [tahliye(n, C, tk) for n in v["arac"]]
            senaryo[ad] = dict(serit=lanes, kapasite_arac_sa=C, t90_sa=[round(x[0], 1) for x in r], t_son_sa=[round(x[1], 1) for x in r])
        out[sehir] = dict(arac=v["arac"], kaynak=v.get("kaynak"), senaryo=senaryo)
    json.dump(out, open(os.path.join(REF, "u7_sonuc.json"), "w"), ensure_ascii=False, indent=1)
    for s, r in out.items(): print(s, json.dumps(r.get("senaryo", r), ensure_ascii=False))
