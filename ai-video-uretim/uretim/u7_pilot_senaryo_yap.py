"""U7 pilot senaryosu: senaryo/u7_pilot.json. Sayılar src/veri/u7_modeller.json ile denetlenir (hesap/u7_video_veri.py ← u7_sonuc.json, u7_model.py 6/6 test)."""
import json, os
kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def B(id, sahne, muzik, sfx, en_ses, en_alt, tr_ses, tr_alt, iddia=()):
    return dict(id=id, sahne=sahne, muzik_yogunluk=muzik, sfx=[dict(tur=t, zaman=z) for t, z in sfx],
                en=dict(ses=en_ses, altyazi=en_alt), tr=dict(ses=tr_ses, altyazi=tr_alt),
                iddialar=[dict(anahtar=a, deger=d, sinif=s) for a, d, s in iddia])

S = "sehirler."
bolumler = [
 B("kanca", "kanca", 0.35, [("riser", 0.0)],
   "Imagine everyone in Istanbul had to leave, by car. That is about four million cars, and every one of them has to cross the city line. On the main roads, there are only twenty-seven lanes heading out. Even if everything goes right, getting nine in ten cars out would take about nine days.",
   "Imagine everyone in Istanbul had to leave, by car. That is about 4 million cars, and every one of them has to cross the city line. On the main roads, there are only 27 lanes heading out. Even if everything goes right, getting 9 in 10 cars out would take about 9 days.",
   "Herkesin İstanbul'u arabayla terk etmesi gerektiğini düşünün. Bu yaklaşık dört milyon araç demek ve her biri il sınırını geçmek zorunda. Ana yollarda dışarı giden yalnızca yirmi yedi şerit var. Her şey yolunda gitse bile, araçların onda dokuzunu çıkarmak yaklaşık dokuz gün sürer.",
   "Herkesin İstanbul'u arabayla terk etmesi gerektiğini düşünün. Bu yaklaşık 4 milyon araç demek ve her biri il sınırını geçmek zorunda. Ana yollarda dışarı giden yalnızca 27 şerit var. Her şey yolunda gitse bile, araçların onda dokuzunu çıkarmak yaklaşık 9 gün sürer.",
   [(S + "istanbul.arac", [3793152, 4125000], "OLCUM"), (S + "istanbul.serit", 27, "ANALITIK"), (S + "istanbul.t90_planli_gun", [8.8, 9.5], "ANALITIK")]),
 B("yontem", "yontem", 0.3, [("whoosh", 0.0)],
   "How do we know? During real hurricane evacuations, engineers counted the cars. A jammed motorway lane carries about six hundred cars an hour, and no more. So we took each city's official car count, found every main road crossing its border on OpenStreetMap, and let the cars out.",
   "How do we know? During real hurricane evacuations, engineers counted the cars. A jammed motorway lane carries about 600 cars an hour, and no more. So we took each city's official car count, found every main road crossing its border on OpenStreetMap, and let the cars out.",
   "Bunu nereden biliyoruz? Gerçek kasırga tahliyelerinde mühendisler araçları saydı. Sıkışmış bir otoyol şeridi saatte yaklaşık altı yüz araç taşıyor, daha fazla değil. Biz de her şehrin resmi araç sayısını aldık, OpenStreetMap'te sınırı geçen her ana yolu bulduk ve araçları yola çıkardık.",
   "Bunu nereden biliyoruz? Gerçek kasırga tahliyelerinde mühendisler araçları saydı. Sıkışmış bir otoyol şeridi saatte yaklaşık 600 araç taşıyor, daha fazla değil. Biz de her şehrin resmi araç sayısını aldık, OpenStreetMap'te sınırı geçen her ana yolu bulduk ve araçları yola çıkardık.",
   [("akis_arac_sa_serit", 600, "LITERATUR")]),
 B("siralama", "siralama", 0.32, [("whoosh", 0.0)],
   "Here are ten cities, if most people leave within twelve hours. Los Angeles and Paris: about half a day. Tokyo: about one day. Seoul and London: about a day and a half. New York, Berlin and Moscow: around two days. Mexico City: five. And Istanbul: about nine.",
   "Here are 10 cities, if most people leave within 12 hours. Los Angeles and Paris: about half a day. Tokyo: about 1 day. Seoul and London: about a day and a half. New York, Berlin and Moscow: around 2 days. Mexico City: 5. And Istanbul: about 9.",
   "İşte on şehir, insanların çoğu on iki saat içinde yola çıkarsa. Los Angeles ve Paris: yaklaşık yarım gün. Tokyo: bir gün kadar. Seul ve Londra: bir buçuk gün kadar. New York, Berlin ve Moskova: iki gün kadar. Mexico City: beş. Ve İstanbul: yaklaşık dokuz.",
   "İşte 10 şehir, insanların çoğu 12 saat içinde yola çıkarsa. Los Angeles ve Paris: yaklaşık yarım gün. Tokyo: 1 gün kadar. Seul ve Londra: bir buçuk gün kadar. New York, Berlin ve Moskova: 2 gün kadar. Mexico City: 5. Ve İstanbul: yaklaşık 9.",
   [(S + "la.t90_planli_gun", [0.5, 0.5], "ANALITIK"), (S + "paris.t90_planli_gun", [0.5, 0.5], "ANALITIK"), (S + "tokyo.t90_planli_gun", [1.1, 1.1], "ANALITIK"),
    (S + "seul.t90_planli_gun", [1.4, 1.4], "ANALITIK"), (S + "londra.t90_planli_gun", [1.4, 1.4], "ANALITIK"), (S + "newyork.t90_planli_gun", [1.7, 2.0], "ANALITIK"),
    (S + "berlin.t90_planli_gun", [2.0, 2.0], "ANALITIK"), (S + "moskova.t90_planli_gun", [2.2, 2.3], "ANALITIK"), (S + "mexico.t90_planli_gun", [5.0, 5.0], "ANALITIK")]),
 B("darbogaz", "darbogaz", 0.3, [("whoosh", 0.0)],
   "Why Istanbul? It has more cars than London, but less than a quarter of London's exit lanes: twenty-seven against one hundred and sixteen. The cars are not the problem. The door is.",
   "Why Istanbul? It has more cars than London, but less than a quarter of London's exit lanes: 27 against 116. The cars are not the problem. The door is.",
   "Neden İstanbul? Londra'dan daha fazla aracı var ama Londra'nın çıkış şeritlerinin dörtte birinden azına sahip: yüz on altıya karşı yirmi yedi. Sorun araçlar değil. Sorun kapı.",
   "Neden İstanbul? Londra'dan daha fazla aracı var ama Londra'nın çıkış şeritlerinin dörtte birinden azına sahip: 116'ya karşı 27. Sorun araçlar değil. Sorun kapı.",
   [(S + "londra.serit", 116, "ANALITIK"), (S + "londra.arac", [2600000, 2600000], "OLCUM")]),
 B("uyari", "uyari", 0.3, [],
   "These are best-case numbers: no crashes, no fuel stops, every lane full, all the time. And crossing the city line is not the same as being safe. Paris and Los Angeles look fast partly because their borders are drawn tight around the centre.",
   "These are best-case numbers: no crashes, no fuel stops, every lane full, all the time. And crossing the city line is not the same as being safe. Paris and Los Angeles look fast partly because their borders are drawn tight around the centre.",
   "Bunlar en iyi durum sayıları: kaza yok, yakıt molası yok, her şerit her an dolu. Ayrıca şehir sınırını geçmek güvende olmakla aynı şey değil. Paris ve Los Angeles kısmen sınırları merkeze sıkı çizildiği için hızlı görünüyor.",
   "Bunlar en iyi durum sayıları: kaza yok, yakıt molası yok, her şerit her an dolu. Ayrıca şehir sınırını geçmek güvende olmakla aynı şey değil. Paris ve Los Angeles kısmen sınırları merkeze sıkı çizildiği için hızlı görünüyor."),
 B("kapanis", "kapanis", 0.4, [],
   "A city is only as big as its way out.",
   "A city is only as big as its way out.",
   "Bir şehir, çıkış yolu kadar büyüktür.",
   "Bir şehir, çıkış yolu kadar büyüktür."),
]
sen = dict(id="u7_pilot", baslik="How Long Would It Take to Evacuate a City?", model_dosyasi="src/veri/u7_modeller.json",
           kompozisyon=dict(en="U7PilotEN", tr="U7PilotTR"), zamanlama_dosyasi="src/projeler/u7/zamanlama_{dil}.json",
           bolumler=bolumler)
sen["not"] = ("U7 pilotu. Çıkış şeritleri OSM (BBBike kesitleri, 2026-12-06/07), araç sayıları resmi istatistik (u7_talep.json), "
              "akış 600 araç/sa/şerit (Dixit, Wolshon, Montz 2011). Süre = araçların %90'ının idari sınırı geçtiği an; kalkışların %90'ı 12 saatte. "
              "En iyi durum alt sınırıdır; idari sınır ≠ güvenli bölge.")
json.dump(sen, open(os.path.join(kok, "senaryo", "u7_pilot.json"), "w"), ensure_ascii=False, indent=1)
for dil in ("en", "tr"):
    print(dil, sum(len(b[dil]["ses"].split()) for b in bolumler), "sözcük")
