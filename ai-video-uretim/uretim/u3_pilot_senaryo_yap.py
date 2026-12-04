"""U3 pilot senaryosu: senaryo/u3_pilot.json üretir. Sayılar src/veri/u3_modeller.json ile denetlenir."""
import json, os
kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def B(id, sahne, muzik, sfx, en_ses, en_alt, tr_ses, tr_alt, iddia=()):
    return dict(id=id, sahne=sahne, muzik_yogunluk=muzik, sfx=[dict(tur=t, zaman=z) for t, z in sfx],
                en=dict(ses=en_ses, altyazi=en_alt), tr=dict(ses=tr_ses, altyazi=tr_alt),
                iddialar=[dict(anahtar=a, deger=d, sinif=s) for a, d, s in iddia])

bolumler = [
 B("kanca", "kanca", 0.35, [("riser", 0.0)],
   "Jupiter has no ground. Fall into it, and the first thing you hit is its air, at fifty-four kilometres per second.",
   "Jupiter has no ground. Fall into it, and the first thing you hit is its air, at 54 km/s.",
   "Jüpiter'in yeri yok. İçine düşerseniz ilk çarptığınız şey havası olur. Saniyede elli dört kilometre hızla.",
   "Jüpiter'in yeri yok. İçine düşerseniz ilk çarptığınız şey havası olur. Saniyede 54 km hızla.",
   [("io_varis_hizi_kms", 54.3, "ANALITIK")]),
 B("kurallar", "kurallar", 0.3, [("whoosh", 0.0)],
   "The rules: you are dropped from rest, at the distance of the moon Eye-oh. Every number is calculated, and labelled.",
   "The rules: you are dropped from rest, at the distance of the moon Io. Every number is calculated, and labelled.",
   "Kurallar: Io uydusunun uzaklığında, durgun hâlde bırakılıyorsunuz. Her sayı hesaplandı ve etiketli.",
   "Kurallar: Io uydusunun uzaklığında, durgun hâlde bırakılıyorsunuz. Her sayı hesaplandı ve etiketli.",
   [("io_uzaklik_km", 421800, "OLCUM")]),
 B("dusus", "dusus", 0.3, [("whoosh", 0.0)],
   "The fall takes seven hours and seventeen minutes. In the final hour alone, your speed doubles, from twenty-six to fifty-four kilometres per second.",
   "The fall takes 7 h 17 min. In the final hour alone, your speed doubles, from 26 to 54 km/s.",
   "Düşüş yedi saat on yedi dakika sürüyor. Yalnızca son saatte hızınız ikiye katlanıyor. Saniyede yirmi altı kilometreden, elli dörde.",
   "Düşüş 7 sa 17 dk sürüyor. Yalnızca son saatte hızınız ikiye katlanıyor: saniyede 26 km'den 54'e.",
   [("io_dusus_suresi_sa", 7.3, "ANALITIK"), ("bir_saat_kala.hiz_kms", 25.9, "ANALITIK")]),
 B("giris", "giris", 0.32, [("impact", 0.2)],
   "About a hundred kilometres above the clouds, the air pushes back. Peak deceleration: roughly two thousand g. Strangely, it does not depend on your mass. At the same speed and angle, a person and a probe feel the same.",
   "About 100 km above the clouds, the air pushes back. Peak deceleration: roughly 2,000 g. Strangely, it does not depend on your mass. At the same speed and angle, a person and a probe feel the same.",
   "Bulutların yaklaşık yüz kilometre üstünde hava karşı koyuyor. En yüksek yavaşlama: kabaca iki bin gé. İşin tuhafı, bu değer kütlenize bağlı değil. Aynı hız ve açıda, bir insan da bir sonda da aynısını yaşar.",
   "Bulutların yaklaşık 100 km üstünde hava karşı koyuyor. En yüksek yavaşlama: kabaca 2.000 g. İşin tuhafı, bu değer kütlenize bağlı değil. Aynı hız ve açıda, bir insan da bir sonda da aynısını yaşar.",
   [("giris_sayisal.tepe_yukseklik_km", 102, "KABA"), ("tepe_g_dikey", 2040, "KABA")]),
 B("enerji", "enerji", 0.32, [("whoosh", 0.0)],
   "Your energy equals twenty-five tonnes of TNT, nearly six hundred times what it takes to boil you away. You do not land. You become a meteor.",
   "Your energy equals 25 tonnes of TNT, nearly 600 times what it takes to boil you away. You do not land. You become a meteor.",
   "Enerjiniz yirmi beş ton TNT'ye eşit. Bu, sizi buharlaştırmaya yetecek enerjinin yaklaşık altı yüz katı. Yere inmiyorsunuz. Bir göktaşına dönüşüyorsunuz.",
   "Enerjiniz 25 ton TNT'ye eşit. Bu, sizi buharlaştırmaya yetecek enerjinin yaklaşık 600 katı. Yere inmiyorsunuz. Bir göktaşına dönüşüyorsunuz.",
   [("insan_tnt_ton", 25, "ANALITIK"), ("buharlasma_kat", 584, "ANALITIK")]),
 B("galileo", "galileo", 0.3, [("whoosh", 0.0)],
   "In 1995, NASA's Galileo probe did this on purpose, at about forty-eight kilometres per second. Its heat shield burned from fourteen point six centimetres, to five point one.",
   "In 1995, NASA's Galileo probe did this on purpose, at about 48 km/s. Its heat shield burned from 14.6 cm to 5.1 cm.",
   "Bin dokuz yüz doksan beşte NASA'nın Galileo sondası bunu bilerek yaptı. Saniyede yaklaşık kırk sekiz kilometreyle. Isı kalkanı on dört virgül altı santimetreden, beş virgül bire kadar yandı.",
   "1995'te NASA'nın Galileo sondası bunu bilerek yaptı, saniyede yaklaşık 48 km ile. Isı kalkanı 14,6 cm'den 5,1 cm'ye kadar yandı.",
   [("galileo_giris_kms", 48, "OLCUM"), ("galileo_kalkan_cm", [14.6, 5.1], "OLCUM")]),
 B("derin", "derin", 0.3, [("whoosh", 0.0)],
   "Under its parachute, the probe found no surface. Only thicker, hotter air. It sank a hundred and thirty-two kilometres, past the boiling point of water, then fell silent.",
   "Under its parachute, the probe found no surface. Only thicker, hotter air. It sank 132 km, past the boiling point of water, then fell silent.",
   "Paraşütüyle inen sonda hiçbir yüzey bulmadı. Yalnızca daha yoğun, daha sıcak hava. Yüz otuz iki kilometre battı, suyun kaynama sıcaklığını geçti ve sustu.",
   "Paraşütüyle inen sonda hiçbir yüzey bulmadı. Yalnızca daha yoğun, daha sıcak hava. 132 km battı, suyun kaynama sıcaklığını geçti ve sustu.",
   [("sonda_derinlik_km", 132, "OLCUM"), ("derinlik_100C_km", 113, "KABA")]),
 B("kapanis", "kapanis", 0.4, [],
   "And it keeps going. More than ten thousand kilometres down, hydrogen turns into a metal. Jupiter does not have a floor.",
   "And it keeps going. More than 10,000 km down, hydrogen turns into a metal. Jupiter does not have a floor.",
   "Ve böyle sürüp gidiyor. On bin kilometreden daha derinde hidrojen metale dönüşüyor. Jüpiter'in tabanı yok.",
   "Ve böyle sürüp gidiyor. 10.000 km'den daha derinde hidrojen metale dönüşüyor. Jüpiter'in tabanı yok.",
   [("metalik_H_km", 10000, "LITERATUR")]),
]
sen = dict(id="u3_pilot", baslik="What If You Fell Into Jupiter?", model_dosyasi="src/veri/u3_modeller.json",
           kompozisyon=dict(en="U3PilotEN", tr="U3PilotTR"), zamanlama_dosyasi="src/projeler/u3/zamanlama_{dil}.json",
           not_="", bolumler=bolumler)
sen["not"] = ("U3 pilotu. Sayılar hesap/u3_modeller.py çıktısından (testler 17/17). OLCUM: NASA Jupiter Fact Sheet, "
              "Wikipedia Galileo/Jupiter/Atmosphere of Jupiter/Io (erişim 2026-12-03). Galileo ölçülen tepe g: veri yok, kullanılmadı.")
del sen["not_"]
json.dump(sen, open(os.path.join(kok, "senaryo", "u3_pilot.json"), "w"), ensure_ascii=False, indent=1)
for dil in ("en", "tr"):
    print(dil, sum(len(b[dil]["ses"].split()) for b in bolumler), "sözcük")
