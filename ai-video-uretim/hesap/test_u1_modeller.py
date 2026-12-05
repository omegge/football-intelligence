"""U1 modellerinin bağımsız referanslarla testi. Çalıştır: python3 hesap/test_u1_modeller.py"""
import json, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u1_modeller as m

SONUC = []
def test(ad, kosul, detay):
    SONUC.append(dict(test=ad, gecti=bool(kosul), detay=detay)); print(("GEÇTİ " if kosul else "KALDI ") + ad + " — " + detay)

# 1) Kepler: hesaplanan bugünkü yıldız ayı vs NASA 27,3217 gün
t = m.yildiz_donemi_gun(m.A_M)
test("Kepler III — bugünkü yıldız ayı", abs(t - m.T_SID_OLCULEN) / m.T_SID_OLCULEN < 0.01, f"hesap {t:.3f} g, NASA {m.T_SID_OLCULEN} g, fark %{abs(t-m.T_SID_OLCULEN)/m.T_SID_OLCULEN*100:.2f}")
# 2) Sinodik ay
s = m.sinodik_gun(m.T_SID_OLCULEN)
test("Sinodik ay formülü", abs(s - m.T_SYN_OLCULEN) < 0.05, f"hesap {s:.3f} g, NASA {m.T_SYN_OLCULEN} g")
# 3) Denge gelgiti vs Wikipedia ~54 cm
h = m.denge_gelgiti_araligi(m.A_M)
test("Teorik ay gelgiti", abs(h - m.REF_GELGIT_TEORIK_M) < 0.03, f"hesap {h*100:.1f} cm, Wikipedia ~54 cm")
# 4) Tam tutulma genişliği: en elverişli koşul (Ay perije ~356.500 km, Dünya afelde 152,1 milyon km) vs 267 km
w = m.golge_genisligi_km(356_500e3, 152.1e9)
test("Tam tutulma maks. genişlik", abs(w - m.REF_TUTULMA_MAKS_GENISLIK_KM) / m.REF_TUTULMA_MAKS_GENISLIK_KM < 0.10, f"hesap {w:.0f} km, Wikipedia 267 km")
# 5) Tam tutulma maks. süre vs 'over 7 minutes'
d = m.tutulma_suresi_dk(356_500e3, 152.1e9)
test("Tam tutulma maks. süre", 6.5 < d < 8.5, f"hesap {d:.1f} dk, referans >7 dk (rekor ~7,5 dk)")
# 6) Ortalama mesafede tam gölge yüzeye ulaşmamalı (halkalı tutulmaların varlığı)
w0 = m.golge_genisligi_km(m.A_M)
test("Ortalama mesafede umbra kısa (halkalı tutulma)", w0 == 0.0, f"hesap {w0:.0f} km (0 bekleniyor)")
# 7) Roche ve Hill sınırları: yeni yörünge güvenli bölgede
a1 = m.A_M / 2
test("Yeni yörünge Roche sınırının dışında", a1 > m.roche(True), f"{a1/1e3:.0f} km > {m.roche(True)/1e3:.0f} km")
test("Yeni yörünge Hill küresinin içinde (kararlılık ölçütü ~1/2–1/3 R_H)", a1 < m.hill_yaricapi() / 3, f"{a1/1e3:.0f} km < {m.hill_yaricapi()/3e3:.0f} km")
# 7b) Yeni analitik modeller — bağımsız referanslar (Wikipedia: Lunar eclipse, Moonrise and moonset, Tide)
tl = m.ay_tutulmasi_tamlik_dk(m.A_M, t_syn=m.T_SYN_OLCULEN)
test("Tam ay tutulması en uzun süre (bugün)", abs(tl - 107) / 107 < 0.10, f"hesap {tl:.0f} dk, Wikipedia 'nearly 107 minutes' (ortalama mesafeyle model biraz kısa)")
dg = m.ay_dogus_gecikmesi_dk(m.T_SYN_OLCULEN)
test("Ay doğuş gecikmesi (bugün)", abs(dg - 50) < 2, f"hesap {dg:.1f} dk, Wikipedia 'about 50 minutes later each day'")
ga = m.gelgit_araligi_saat(m.T_SYN_OLCULEN)
test("M2 gelgit periyodu (bugün)", abs(ga - (12 + 25.2/60)) < 0.02, f"hesap {ga:.3f} sa = 12 sa {(ga-12)*60:.1f} dk, Wikipedia 12 sa 25,2 dk")
go = m.gunes_ay_gelgit_orani(m.A_M)
test("Güneş/Ay gelgit oranı (bugün)", abs(go - 0.46) < 0.01, f"hesap {go:.3f}, Wikipedia %46")
vh = m.yorunge_hizi_kms(m.A_M)
test("Ay yörünge hızı (bugün)", abs(vh - 1.022) < 0.01, f"hesap {vh:.3f} km/s, NASA ortalama 1,022 km/s")

lz = m.lazer_gidis_donus_sn(m.A_M)
test("Lazer gidiş-dönüş süresi (bugün)", abs(lz - 2.5) < 0.1, f"hesap {lz:.3f} sn, Wikipedia 'about 2.5 seconds'")

# 8) N-cisim: bugünkü dönem NASA ile, yeni dönem Kepler ile tutarlı; enerji korunumu
nb0 = m.nbody_kalibre(m.A_M, gun=120); nb1 = m.nbody_kalibre(a1, gun=60)
kep0 = m.yildiz_donemi_gun(m.A_M)
test("N-cisim — bugünkü yıldız ayı (ort. mesafe 384.400 km'ye kalibre)", abs(nb0["donem_ort_gun"] - m.T_SID_OLCULEN) / m.T_SID_OLCULEN < 0.003,
     f"sim {nb0['donem_ort_gun']:.3f} g, NASA {m.T_SID_OLCULEN} g, saf Kepler {kep0:.3f} g (ort. r {nb0['r_ort_km']:.0f} km)")
test("N-cisim, Güneş etkisini saf Kepler'den daha iyi yakalıyor", abs(nb0["donem_ort_gun"] - m.T_SID_OLCULEN) < abs(kep0 - m.T_SID_OLCULEN),
     f"sim hatası {abs(nb0['donem_ort_gun']-m.T_SID_OLCULEN):.3f} g < Kepler hatası {abs(kep0-m.T_SID_OLCULEN):.3f} g")
test("N-cisim — yarı mesafe dönemi Kepler ile (±%1)", abs(nb1["donem_ort_gun"] - m.yildiz_donemi_gun(a1)) / m.yildiz_donemi_gun(a1) < 0.01, f"sim {nb1['donem_ort_gun']:.3f} g, Kepler {m.yildiz_donemi_gun(a1):.3f} g")
test("N-cisim — yörünge kararlı (yarıçap ±%5)", nb1["r_max_km"] / nb1["r_min_km"] < 1.10, f"r {nb1['r_min_km']:.0f}–{nb1['r_max_km']:.0f} km")
test("N-cisim — enerji korunumu", nb1["enerji_bagil_hata"] < 1e-8, f"bağıl hata {nb1['enerji_bagil_hata']:.1e}")

gecen = sum(r["gecti"] for r in SONUC)
print(f"\n{gecen}/{len(SONUC)} test geçti")
kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(kok, "kayit"), exist_ok=True)
json.dump(SONUC, open(os.path.join(kok, "kayit", "u1_model_testleri.json"), "w"), ensure_ascii=False, indent=1)
sys.exit(0 if gecen == len(SONUC) else 1)
