"""U6 modellerinin bağımsız kaynaklarla ve ham metnin bağımsız okunmasıyla testi. Çalıştır: python3 hesap/test_u6_modeller.py"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u6_modeller as m
import u6_veri as v

SONUC = []
def test(ad, kosul, detay):
    SONUC.append(dict(test=ad, gecti=bool(kosul), detay=detay)); print(("GEÇTİ " if kosul else "KALDI ") + ad + " — " + detay)

O = m.hepsi()
K = m.kayitlar()
A = {k["ad"]: k for k in K}
W = v.W

# 1) Satır sayısı: ayrıştırıcıdan bağımsız sayım. Ham metinde "|-" sonrası ilk satırı [[bağlantı]] içeren satırlar sayılır;
#    rowspan devam satırları (ilk hücresi yük sayısı ya da Reusable/Expendable bağlantısı) hariç. Aynı ad tekrarları
#    (ayrıştırıcı yük varyantlarını tekilleştirir) ayrıca düşülür.
def ham_satir(dosya, bolumler):
    t = (W / dosya).read_text()
    parcalar = re.split(r"^==\s*([^=].*?)\s*==\s*$", t, flags=re.M)
    n = 0
    for i in range(1, len(parcalar), 2):
        if parcalar[i] not in bolumler:
            continue
        for mm in re.finditer(r"^\|-[^\n]*\n([^\n]*)", parcalar[i + 1], flags=re.M):
            ilk = mm.group(1)
            if not ilk.startswith("|") or ilk.startswith("|}") or "[[" not in ilk:
                continue
            if re.search(r"\[\[(Reusable launch|Expendable launch)", ilk):
                continue
            n += 1
    return n
h1 = ham_satir("Comparison_of_orbital_launch_systems.txt", {"Current rockets": "aktif", "Rockets in flight testing": "test"})
h2 = ham_satir("Comparison_of_retired_orbital_launch_systems.txt",
               {"Retired rockets": "e", "Retired Atlas rockets": "e", "Retired Delta rockets": "e", "Retired Thor rockets": "e"})
tekrar = len(K) - len({(k["ad"], k["durum"]) for k in K})
# Adı bağlantısız yazılmış satırlar bu sayımda görünmez; ham metinde aranıp ayrıca eklenir (adıyla raporlanır).
ham1 = (W / "Comparison_of_orbital_launch_systems.txt").read_text()
baglantisiz = [a for a in ("New-type satellite carrier rocket",) if re.search(r"^\|-\n\|" + re.escape(a), ham1, flags=re.M)]
test("Ayrıştırma bütünlüğü: bağımsız satır sayımı vs ayrıştırıcı",
     h1 + h2 + len(baglantisiz) == O["roket_sayisi"]["deger"],
     f"ham sayım {h1}+{h2} + bağlantısız {len(baglantisiz)} ({', '.join(baglantisiz)}) = {h1+h2+len(baglantisiz)}, ayrıştırıcı {O['roket_sayisi']['deger']}")

# 2) Birim dönüşümü: Saturn V makalesi 363 ft -> tablo 110.6 m
sv = A["Saturn V"]
test("Birim: Saturn V makale 363 ft → m vs tablo 110.6 m",
     abs(sv["makale_olcu"]["height"][0] - 110.6) < 0.2, f"{sv['makale_olcu']['height'][0]:.2f} m")

# 3) İki bağımsız sayfa: Soyuz-U fırlatma sayısı
su = O["soyuz_u"]["deger"]
test("Soyuz-U fırlatma: karşılaştırma tablosu vs Soyuz-U makalesi", su["tablo"] == su["makale"], f"{su['tablo']:.0f} / {su['makale']}")

# 4) Falcon 9 toplamı: tablo (v1.0+v1.1+FT) + şablon Block 5 = şablon F9launch formülü (20 + FT + B5)
f9 = sum(A[n]["firlatma"] for n in ("Falcon 9 v1.0", "Falcon 9 v1.1", "Falcon 9 Full Thrust", "Falcon 9 Block 5"))
sab = (W / "Template_Falcon_rocket_statistics.txt").read_text()
sabit20 = int(re.search(r"\|F9launch\s*=\s*\{\{#expr:(\d+)\+", sab).group(1))
sabit36 = int(re.search(r"\|F9FTBlock5launch\s*=.*-(\d+)\}\}", sab).group(1))
test("Falcon 9: tablo v1.0+v1.1 = şablondaki sabit 20, FT = şablondaki sabit 36",
     A["Falcon 9 v1.0"]["firlatma"] + A["Falcon 9 v1.1"]["firlatma"] == sabit20 and A["Falcon 9 Full Thrust"]["firlatma"] == sabit36,
     f"tablo {A['Falcon 9 v1.0']['firlatma']:.0f}+{A['Falcon 9 v1.1']['firlatma']:.0f}, FT {A['Falcon 9 Full Thrust']['firlatma']:.0f}; şablon {sabit20}, {sabit36}; F9 toplam {f9:.0f}")

# 5) En kısa yörüngeye ulaşan: Pilot II (4.4 m) yörüngeye ulaşmadı (makale), SS-520-5 ulaştı (S-Series makalesi)
pil = (W.parent / "wiki_roket" / "NOTS-EV-1_Pilot.txt").read_text()
ss = (W / "ref_S-Series.txt").read_text()
test("En küçük: Pilot II yörüngeye ulaşmadı, SS-520 (9.5 m) 3 Şub 2018'de ulaştı",
     "not catalogued as having reached orbit" in pil and "3 February 2018" in ss and "successfully deploying" in ss
     and A["SS-520"]["boy_m"] == 9.5 and sorted(k["boy_m"] for k in K if k["boy_m"])[:2] == [4.4, 9.5],
     "Pilot II 4.4 m (10 deneme, hiçbiri kataloglanmadı); ikinci en kısa SS-520 9.5 m")

# 6) Anlatımda adı geçen en uzunlar iki kaynakta uyumlu (±%3)
uz = O["en_uzun_5"]["deger"][:4]
test("En uzun 4 roket: tablo ve makale boyu ±%3 içinde", all(x["iki_kaynak"] == "uyumlu" for x in uz),
     "; ".join(f"{x['ad']} {x['boy_m']} / {[round(y,1) for y in x['makale_boy']]}" for x in uz))

# 7) Rekor zinciri: monoton artan ve son halkası tüm verinin en uzunu
z = O["boy_rekor_zinciri"]["deger"]
test("Boy rekor zinciri monoton ve en uzunla biter",
     all(a["boy_m"] < b["boy_m"] and a["yil"] <= b["yil"] for a, b in zip(z, z[1:])) and z[-1]["boy_m"] == max(k["boy_m"] for k in K if k["boy_m"]),
     " → ".join(f"{x['yil']} {x['ad']} {x['boy_m']}" for x in z))

# 8) Regresyon: kapalı formül vs bağımsız normal denklem çözümü (numpy)
import numpy as np
xy = [(k["boy_m"], k["leo_kg"]) for k in K if k["boy_m"] and k["leo_kg"] and k["leo_kg"] > 0]
X = np.log10([a for a, _ in xy]); Y = np.log10([b for _, b in xy])
us, a0 = np.polyfit(X, Y, 1); r = np.corrcoef(X, Y)[0, 1]
f = O["boy_yuk_fit"]["deger"]
test("Boy–yük log-log regresyonu vs numpy.polyfit", abs(us - f["us"]) < 1e-9 and abs(a0 - f["a"]) < 1e-9 and abs(r * r - f["r2"]) < 1e-9,
     f"eğim {f['us']:.3f}, R² {f['r2']:.3f}, n={f['n']}")

# 9) Yapı dönüşümleri: makalelerin kendi metrik değerleriyle (convert şablonu çıktısı yerine yayımlanmış yuvarlak değer)
y = O["yapilar"]["deger"]
test("Yapılar: Özgürlük Heykeli 305 ft 1 in ≈ 93 m, Big Ben 316 ft ≈ 96 m",
     round(y["ozgurluk_heykeli"]["m"]) == 93 and round(y["big_ben"]["m"]) == 96,
     f"{y['ozgurluk_heykeli']['m']:.2f} m, {y['big_ben']['m']:.2f} m")

# 10) Toplam: fırlatma sayısı = satır toplamı (iç tutarlılık) ve fırlatması bilinmeyenler listelenir
top = sum(k["firlatma"] or 0 for k in K)
test("Toplam fırlatma = satırların toplamı; eksikler ayrıca listelenir", top == O["toplam_firlatma"]["deger"],
     f"{top:.0f}; bilinmeyen: {', '.join(O['firlatmasi_bilinmeyen']['deger'])}")

# 11) Başlık iddiası: 'her roket' yalnızca yörünge denemesi yapmış olanlar; 'Upcoming' tablosu dahil değil
up = set(re.findall(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]",
                    (W / "Comparison_of_orbital_launch_systems.txt").read_text().split("== Upcoming rockets ==")[1].split("\n==")[0]))
test("Henüz uçmamış (Upcoming) roketler listeye girmedi", not any(k["ad"] in up and k["durum"] != "test" and not k["firlatma"] for k in K),
     f"Upcoming tablosunda {len(up)} bağlantı; hiçbiri fırlatmasız olarak listede değil")

json.dump({"testler": SONUC, "gecen": sum(t["gecti"] for t in SONUC), "toplam": len(SONUC)},
          open(os.path.join(m.KOK, "hesap", "referans", "u6_model_testleri.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n{sum(t['gecti'] for t in SONUC)}/{len(SONUC)} geçti")
