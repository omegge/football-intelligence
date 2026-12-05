"""U5 pilot senaryosu: senaryo/u5_pilot.json üretir. Sayılar src/veri/u5_modeller.json ile denetlenir."""
import json, os
kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def B(id, sahne, muzik, sfx, en_ses, en_alt, tr_ses, tr_alt, iddia=()):
    return dict(id=id, sahne=sahne, muzik_yogunluk=muzik, sfx=[dict(tur=t, zaman=z) for t, z in sfx],
                en=dict(ses=en_ses, altyazi=en_alt), tr=dict(ses=tr_ses, altyazi=tr_alt),
                iddialar=[dict(anahtar=a, deger=d, sinif=s) for a, d, s in iddia])

bolumler = [
 B("kanca", "kanca", 0.35, [("riser", 0.0)],
   "On the thirteenth of November, twenty twenty, a rock passed three hundred and seventy-five kilometres above the Earth. That is about as high as the Space Station flies. Nobody saw it coming. A telescope found it fifteen hours later.",
   "On 13 November 2020, a rock passed 375 km above the Earth. That is about as high as the Space Station flies. Nobody saw it coming. A telescope found it 15 hours later.",
   "On üç Kasım iki bin yirmide bir kaya, Dünya'nın üç yüz yetmiş beş kilometre üstünden geçti. Bu, Uzay İstasyonu'nun uçtuğu yükseklik kadar. Kimse gelişini görmedi. Bir teleskop onu on beş saat sonra buldu.",
   "13 Kasım 2020'de bir kaya, Dünya'nın 375 km üstünden geçti. Bu, Uzay İstasyonu'nun uçtuğu yükseklik kadar. Kimse gelişini görmedi. Bir teleskop onu 15 saat sonra buldu.",
   [("vt4_yukseklik_km", 375, "OLCUM"), ("vt4_kesif_saat_sonra", 15, "OLCUM")]),
 B("sayac", "sayac", 0.3, [("whoosh", 0.0)],
   "Every dot here is a real NASA record: an asteroid that passed closer than the Moon. Since nineteen hundred, there are one thousand six hundred and sixty-nine. In the nineteen nineties, thirteen. In the twenty twenties so far, more than a thousand. But the early ones were never seen at the time. They were calculated backwards, from rocks discovered later.",
   "Every dot here is a real NASA record: an asteroid that passed closer than the Moon. Since 1900, there are 1,669. In the 1990s, 13. In the 2020s so far, more than 1,000. But the early ones were never seen at the time. They were calculated backwards, from rocks discovered later.",
   "Buradaki her nokta gerçek bir NASA kaydı: Ay'dan daha yakından geçmiş bir asteroit. Bin dokuz yüzden bu yana bin altı yüz altmış dokuz tane. Bin dokuz yüz doksanlarda on üç. İki bin yirmilerde şimdiden binden fazla. Ama ilk kayıtları o zaman kimse görmedi. Sonradan keşfedilen kayaların yörüngesinden geriye doğru hesaplandılar.",
   "Buradaki her nokta gerçek bir NASA kaydı: Ay'dan daha yakından geçmiş bir asteroit. 1900'den bu yana 1.669 tane. 1990'larda 13. 2020'lerde şimdiden 1.000'den fazla. Ama ilk kayıtları o zaman kimse görmedi. Sonradan keşfedilen kayaların yörüngesinden geriye doğru hesaplandılar.",
   [("kayit_sayisi_1LD", 1669, "OLCUM"), ("on_yil_sayisi.1990", 13, "OLCUM"), ("on_yil_sayisi.2020", 1026, "OLCUM")]),
 B("enyakin", "enyakin", 0.3, [("whoosh", 0.0)],
   "The closest of all came last year: two hundred and twenty-eight kilometres up. It was less than a metre across. The air would have burned it up.",
   "The closest of all came last year: 228 km up. It was less than 1 m across. The air would have burned it up.",
   "Hepsinin en yakını geçen yıl geldi: iki yüz yirmi sekiz kilometre yukarıda. Bir metreden küçüktü. Hava onu yakıp bitirirdi.",
   "Hepsinin en yakını geçen yıl geldi: 228 km yukarıda. 1 m'den küçüktü. Hava onu yakıp bitirirdi.",
   [("en_yakin_km", 228, "OLCUM"), ("uc11_cap_m", [0.4, 0.9], "KABA")]),
 B("celyabinsk", "celyabinsk", 0.32, [("whoosh", 0.0)],
   "Bigger ones do get through. In twenty thirteen, a rock about eighteen metres wide exploded over Chelyabinsk, with the energy of four hundred and forty kilotons. Nobody saw that one coming either.",
   "Bigger ones do get through. In 2013, a rock about 18 m wide exploded over Chelyabinsk, with the energy of 440 kilotons. Nobody saw that one coming either.",
   "Daha büyükleri geçebiliyor. İki bin on üçte, yaklaşık on sekiz metrelik bir kaya Çelyabinsk üzerinde dört yüz kırk kilotonluk bir enerjiyle patladı. Onun gelişini de kimse görmedi.",
   "Daha büyükleri geçebiliyor. 2013'te yaklaşık 18 m'lik bir kaya Çelyabinsk üzerinde 440 kilotonluk bir enerjiyle patladı. Onun gelişini de kimse görmedi.",
   [("cel_cap_m", 18.3, "ANALITIK"), ("cel_carpma_kt", 441, "OLCUM")]),
 B("apophis", "apophis", 0.32, [("whoosh", 0.0)],
   "The next big one, we can see coming. Apophis is three hundred and forty metres wide. On the thirteenth of April, twenty twenty-nine, it will pass thirty-one thousand six hundred kilometres up, inside the ring of geostationary satellites. It will not hit.",
   "The next big one, we can see coming. Apophis is 340 m wide. On 13 April 2029, it will pass 31,600 km up, inside the ring of geostationary satellites. It will not hit.",
   "Sıradaki büyüğün gelişini görebiliyoruz. Apophis üç yüz kırk metre genişliğinde. On üç Nisan iki bin yirmi dokuzda, otuz bir bin altı yüz kilometre yukarıdan, sabit yörüngedeki uyduların halkasının içinden geçecek. Çarpmayacak.",
   "Sıradaki büyüğün gelişini görebiliyoruz. Apophis 340 m genişliğinde. 13 Nisan 2029'da 31.600 km yukarıdan, sabit yörüngedeki uyduların halkasının içinden geçecek. Çarpmayacak.",
   [("apophis_yuzey_km", 31633, "ANALITIK"), ("apophis_cap_km", 0.34, "OLCUM")]),
 B("kapanis", "kapanis", 0.4, [],
   "The number keeps climbing. Not because there are more asteroids. Because we are finally looking.",
   "The number keeps climbing. Not because there are more asteroids. Because we are finally looking.",
   "Sayı artmaya devam ediyor. Asteroitler çoğaldığı için değil. Sonunda baktığımız için.",
   "Sayı artmaya devam ediyor. Asteroitler çoğaldığı için değil. Sonunda baktığımız için.",
   []),
]
sen = dict(id="u5_pilot", baslik="1,669 Asteroids Passed Closer Than the Moon", model_dosyasi="src/veri/u5_modeller.json",
           kompozisyon=dict(en="U5PilotEN", tr="U5PilotTR"), zamanlama_dosyasi="src/projeler/u5/zamanlama_{dil}.json",
           bolumler=bolumler)
sen["not"] = ("U5 pilotu. Kayıtlar NASA/JPL CAD/SBDB/Fireball/Sentry (erişim 2026-12-05T02:48Z); testler 13/13. "
              "1900–1999 yaklaşmaları geriye hesap. Boyutlar H'den, yansıtıcılık 0,05–0,25 (KABA). Hasar tahmini yapılmaz.")
json.dump(sen, open(os.path.join(kok, "senaryo", "u5_pilot.json"), "w"), ensure_ascii=False, indent=1)
for dil in ("en", "tr"):
    print(dil, sum(len(b[dil]["ses"].split()) for b in bolumler), "sözcük")
