"""U4 pilot senaryosu: senaryo/u4_pilot.json üretir. Sayılar src/veri/u4_modeller.json ile denetlenir."""
import json, os
kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def B(id, sahne, muzik, sfx, en_ses, en_alt, tr_ses, tr_alt, iddia=()):
    return dict(id=id, sahne=sahne, muzik_yogunluk=muzik, sfx=[dict(tur=t, zaman=z) for t, z in sfx],
                en=dict(ses=en_ses, altyazi=en_alt), tr=dict(ses=tr_ses, altyazi=tr_alt),
                iddialar=[dict(anahtar=a, deger=d, sinif=s) for a, d, s in iddia])

bolumler = [
 B("kanca", "kanca", 0.35, [("riser", 0.0)],
   "The Sun just vanished. For eight minutes and nineteen seconds, nobody on Earth would notice.",
   "The Sun just vanished. For 8 min 19 s, nobody on Earth would notice.",
   "Güneş az önce yok oldu. Sekiz dakika on dokuz saniye boyunca, Dünya'da kimse fark etmezdi.",
   "Güneş az önce yok oldu. 8 dk 19 sn boyunca Dünya'da kimse fark etmezdi.",
   [("isik_dk_sn", [8, 19], "ANALITIK")]),
 B("kurallar", "kurallar", 0.3, [("whoosh", 0.0)],
   "The rules: the Sun disappears, its light and its gravity, in an instant. That is impossible. But what follows can be calculated, and every number is labelled.",
   "The rules: the Sun disappears, its light and its gravity, in an instant. That is impossible. But what follows can be calculated, and every number is labelled.",
   "Kurallar: Güneş, ışığı ve çekimiyle birlikte bir anda yok oluyor. Bu imkânsız. Ama sonrası hesaplanabilir ve her sayı etiketli.",
   "Kurallar: Güneş, ışığı ve çekimiyle birlikte bir anda yok oluyor. Bu imkânsız. Ama sonrası hesaplanabilir ve her sayı etiketli.",
   [("isik_suresi_sn", 499.0, "ANALITIK")]),
 B("isik", "isik", 0.3, [("whoosh", 0.0)],
   "The last sunlight reaches us, and the sky goes dark. The Moon follows about a second later. Jupiter keeps shining for more than an hour, on light already on its way.",
   "The last sunlight reaches us, and the sky goes dark. The Moon follows about a second later. Jupiter keeps shining for more than an hour, on light already on its way.",
   "Son güneş ışığı bize ulaşıyor ve gökyüzü kararıyor. Ay yaklaşık bir saniye sonra sönüyor. Jüpiter ise yolda olan ışıkla bir saatten uzun süre parlamaya devam ediyor.",
   "Son güneş ışığı bize ulaşıyor ve gökyüzü kararıyor. Ay yaklaşık bir saniye sonra sönüyor. Jüpiter ise yolda olan ışıkla bir saatten uzun süre parlamaya devam ediyor.",
   [("ay_karartma_sn", 1.3, "ANALITIK"), ("gezegen_karartma_dk.Jüpiter", [69.9, 86.6], "ANALITIK")]),
 B("yorunge", "yorunge", 0.32, [("whoosh", 0.0)],
   "Gravity's change also travels at the speed of light. Then Earth stops curving, and flies off in a straight line, at almost thirty kilometres per second. The Moon comes with us.",
   "Gravity's change also travels at the speed of light. Then Earth stops curving, and flies off in a straight line, at almost 30 km/s. The Moon comes with us.",
   "Çekimdeki değişim de ışık hızında yayılıyor. Sonra Dünya kıvrılmayı bırakıp düz bir çizgide, saniyede yaklaşık otuz kilometreyle uzaklaşıyor. Ay da bizimle geliyor.",
   "Çekimdeki değişim de ışık hızında yayılıyor. Sonra Dünya kıvrılmayı bırakıp düz bir çizgide, saniyede yaklaşık 30 km ile uzaklaşıyor. Ay da bizimle geliyor.",
   [("yorunge_hizi_kms", 29.78, "ANALITIK"), ("hill_km", 1500000, "ANALITIK")]),
 B("soguma", "soguma", 0.32, [("whoosh", 0.0)],
   "Then the cold. In our rough model, land drops below freezing in about nine days, and the global average in about a month. After one year, it is between minus twenty-seven and minus ninety-eight degrees, depending on how deep the oceans mix.",
   "Then the cold. In our rough model, land drops below freezing in about 9 days, and the global average in about a month. After one year, it is between −27 and −98 °C, depending on how deep the oceans mix.",
   "Sonra soğuk geliyor. Kaba modelimizde kara yaklaşık dokuz günde, küresel ortalama yaklaşık bir ayda donma noktasının altına iniyor. Bir yıl sonra okyanusların ne kadar derin karıştığına bağlı olarak eksi yirmi yedi ile eksi doksan sekiz derece arasında.",
   "Sonra soğuk geliyor. Kaba modelimizde kara yaklaşık 9 günde, küresel ortalama yaklaşık bir ayda donma noktasının altına iniyor. Bir yıl sonra, okyanusların ne kadar derin karıştığına bağlı olarak −27 ile −98 °C arasında.",
   [("kara_donma_gun", 8.9, "KABA"), ("kuresel_donma_gun", 34, "KABA"), ("kuresel_C_H200.1_yil", -27, "KABA"), ("kuresel_C_H30.1_yil", -98, "KABA")]),
 B("sekiz", "sekiz", 0.32, [("whoosh", 0.0)],
   "After eight years, we are seven and a half billion kilometres out, past the orbit of Pluto. The surface is near minus one hundred and forty degrees, and the oceans are under about twenty metres of ice.",
   "After eight years, we are 7.5 billion km out, past the orbit of Pluto. The surface is near −140 °C, and the oceans are under about 20 m of ice.",
   "Sekiz yıl sonra yedi buçuk milyar kilometre uzaktayız, Plüton'un yörüngesini geçmişiz. Yüzey eksi yüz kırk derece civarında, okyanuslar yaklaşık yirmi metre buzun altında.",
   "Sekiz yıl sonra 7,5 milyar km uzaktayız, Plüton'un yörüngesini geçmişiz. Yüzey −140 °C civarında, okyanuslar yaklaşık 20 m buzun altında.",
   [("uzaklik_8yil_milyar_km", 7.5, "ANALITIK"), ("gecis_gun.Plüton", 2295, "ANALITIK"), ("kuresel_C.8_yil", -143, "KABA"), ("buz_m.8_yil", 20.1, "KABA")]),
 B("kapanis", "kapanis", 0.4, [],
   "Below the ice, Earth's own heat, three thousand seven hundred times weaker than sunlight, still keeps the deep ocean liquid. And Earth keeps spinning, with no sunrise, ever again.",
   "Below the ice, Earth's own heat, 3,700 times weaker than sunlight, still keeps the deep ocean liquid. And Earth keeps spinning, with no sunrise, ever again.",
   "Buzun altında, güneş ışığından üç bin yedi yüz kat zayıf olan Dünya'nın kendi ısısı, derin okyanusu hâlâ sıvı tutuyor. Ve Dünya dönmeye devam ediyor; bir daha hiç gün doğmadan.",
   "Buzun altında, güneş ışığından 3.700 kat zayıf olan Dünya'nın kendi ısısı derin okyanusu hâlâ sıvı tutuyor. Ve Dünya dönmeye devam ediyor; bir daha hiç gün doğmadan.",
   [("gunes_jeotermal_kat", 3700, "ANALITIK")]),
]
sen = dict(id="u4_pilot", baslik="What If the Sun Vanished?", model_dosyasi="src/veri/u4_modeller.json",
           kompozisyon=dict(en="U4PilotEN", tr="U4PilotTR"), zamanlama_dosyasi="src/projeler/u4/zamanlama_{dil}.json",
           bolumler=bolumler)
sen["not"] = ("U4 pilotu. Sayılar hesap/u4_modeller.py çıktısından (testler 15/15). OLCUM: NASA fact sheet'ler; Wikipedia (erişim 2026-12-04). "
              "Soğuma sayıları KABA model; yıl 1 değeri okyanus karışık katmanına çok duyarlı, aralık verilir. Biyoloji modellenmez.")
json.dump(sen, open(os.path.join(kok, "senaryo", "u4_pilot.json"), "w"), ensure_ascii=False, indent=1)
for dil in ("en", "tr"):
    print(dil, sum(len(b[dil]["ses"].split()) for b in bolumler), "sözcük")
