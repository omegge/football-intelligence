"""U4 tam video senaryosu (14–16 dk): senaryo/u4_tam.json üretir.
Sayılar src/veri/u4_modeller.json ile denetlenir (hesap/test_u4_modeller.py 15/15).
OLCUM: NASA NSSDC Earth/Sun/Moon/Planetary fact sheet'leri; Wikipedia (Astronomical unit, Speed of gravity, Hill sphere, Tide,
Earth's internal heat budget, Earth, Ocean heat content, Nitrogen, Oxygen), erişim 2026-12-04.
Soğuma sayıları KABA modelimizdir (yatay taşınım, bulut, kar, rüzgâr yok); yıl 1 değeri okyanus karışık katmanına çok duyarlı → aralık.
Ses metninde sayılar yazıyla; altyazıda rakamla."""
import json, os
kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, K, L, O = "ANALITIK", "KABA", "LITERATUR", "OLCUM"


def B(id, sahne, en, tr, iddia=(), baslik=None, muzik=0.3, sfx=(("whoosh", 0.0),)):
    en_ses, en_alt = en if isinstance(en, tuple) else (en, en)
    tr_ses, tr_alt = tr if isinstance(tr, tuple) else (tr, tr)
    b = dict(id=id, sahne=sahne, muzik_yogunluk=muzik, sfx=[dict(tur=t, zaman=z) for t, z in sfx],
             en=dict(ses=en_ses, altyazi=en_alt), tr=dict(ses=tr_ses, altyazi=tr_alt),
             iddialar=[dict(anahtar=a, deger=d, sinif=s) for a, d, s in iddia])
    if baslik: b["bolum_basligi"] = dict(en=baslik[0], tr=baslik[1])
    return b


bol = [
B("kanca", "kanca",
 ("The Sun just vanished. Its light, its gravity, all of it, gone in an instant. And for eight minutes and nineteen seconds, nobody on Earth would notice. "
  "In the next fifteen minutes, we'll follow what happens next, from the first second to the eighth year. "
  "Where Earth goes, how fast it cools, what freezes first, and what never freezes at all. "
  "Every number is calculated from real data and labelled, so you always know how far to trust it.",
  "The Sun just vanished. Its light, its gravity, all of it, gone in an instant. And for 8 min 19 s, nobody on Earth would notice. "
  "In the next fifteen minutes, we'll follow what happens next, from the first second to the eighth year. "
  "Where Earth goes, how fast it cools, what freezes first, and what never freezes at all. "
  "Every number is calculated from real data and labelled, so you always know how far to trust it."),
 ("Güneş az önce yok oldu. Işığı, çekimi, hepsi bir anda gitti. Ve sekiz dakika on dokuz saniye boyunca Dünya'da kimse fark etmezdi. "
  "Önümüzdeki on beş dakikada, ilk saniyeden sekizinci yıla kadar olacakları izleyeceğiz. "
  "Dünya nereye gider, ne kadar hızlı soğur, önce ne donar ve ne hiç donmaz. "
  "Her sayı gerçek veriden hesaplandı ve etiketli; böylece ona ne kadar güveneceğinizi hep bileceksiniz.",
  "Güneş az önce yok oldu. Işığı, çekimi, hepsi bir anda gitti. Ve 8 dk 19 sn boyunca Dünya'da kimse fark etmezdi. "
  "Önümüzdeki on beş dakikada, ilk saniyeden sekizinci yıla kadar olacakları izleyeceğiz. "
  "Dünya nereye gider, ne kadar hızlı soğur, önce ne donar ve ne hiç donmaz. "
  "Her sayı gerçek veriden hesaplandı ve etiketli; böylece ona ne kadar güveneceğinizi hep bileceksiniz."),
 [("isik_dk_sn", [8, 19], A)], muzik=0.35, sfx=(("riser", 0.0),)),

B("kurallar", "kurallar",
 "First, the rules. A star cannot simply disappear. Its mass and energy would have to go somewhere, so this is impossible. "
 "But once we accept it, everything after is ordinary physics. We take Earth as it is today, with its oceans, air and rock, and switch off the Sun, both its light and its gravity, at the same moment. "
 "Then we calculate. Some numbers come straight from measurements, some from exact formulas, and some from a deliberately rough cooling model. Each one wears a label that says which.",
 "Önce kurallar. Bir yıldız öylece yok olamaz. Kütlesinin ve enerjisinin bir yere gitmesi gerekir; yani bu imkânsız. "
 "Ama bunu kabul edince, sonrası sıradan fizik. Dünya'yı bugünkü hâliyle, okyanusları, havası ve kayalarıyla alıyor ve Güneş'i, hem ışığını hem çekimini, aynı anda kapatıyoruz. "
 "Sonra hesaplıyoruz. Bazı sayılar doğrudan ölçümden, bazıları kesin formüllerden, bazıları da bilerek kaba tutulmuş bir soğuma modelinden geliyor. Hangisinin nereden geldiğini her birinin etiketi söylüyor.",
 [], baslik=("The rules", "Kurallar")),

B("sekizdk", "sekizdk",
 ("Why eight minutes? The Sun is about a hundred and fifty million kilometres away, and light needs four hundred and ninety-nine seconds to cross that gap. "
  "So the sunlight on your face right now left the Sun eight minutes ago. "
  "When the Sun vanishes, the light already in space keeps coming, like water still flowing from a pipe after the tap is closed. "
  "For eight minutes and nineteen seconds, the sky looks perfectly normal. Then the last of it arrives.",
  "Why eight minutes? The Sun is about 150 million km away, and light needs 499 s to cross that gap. "
  "So the sunlight on your face right now left the Sun eight minutes ago. "
  "When the Sun vanishes, the light already in space keeps coming, like water still flowing from a pipe after the tap is closed. "
  "For 8 min 19 s, the sky looks perfectly normal. Then the last of it arrives."),
 ("Neden sekiz dakika? Güneş yaklaşık yüz elli milyon kilometre uzakta ve ışık bu yolu dört yüz doksan dokuz saniyede geçiyor. "
  "Yani şu an yüzünüze vuran güneş ışığı Güneş'ten sekiz dakika önce çıktı. "
  "Güneş yok olunca, uzayda zaten yolda olan ışık gelmeye devam eder; musluk kapandıktan sonra borudan akmaya devam eden su gibi. "
  "Sekiz dakika on dokuz saniye boyunca gökyüzü tamamen normal görünür. Sonra son ışık da gelir.",
  "Neden sekiz dakika? Güneş yaklaşık 150 milyon km uzakta ve ışık bu yolu 499 sn'de geçiyor. "
  "Yani şu an yüzünüze vuran güneş ışığı Güneş'ten sekiz dakika önce çıktı. "
  "Güneş yok olunca, uzayda zaten yolda olan ışık gelmeye devam eder; musluk kapandıktan sonra borudan akmaya devam eden su gibi. "
  "8 dk 19 sn boyunca gökyüzü tamamen normal görünür. Sonra son ışık da gelir."),
 [("isik_suresi_sn", 499.0, A)], baslik=("Eight minutes", "Sekiz dakika")),

B("cekim", "cekim",
 "And gravity? For centuries, people assumed gravity acted instantly. General relativity says it does not: a change in gravity travels as a wave, at the speed of light. "
 "In 2017, astronomers caught gravitational waves and light from the same neutron star collision, arriving within seconds of each other after a hundred and thirty-four million years. "
 "So for those same eight minutes, Earth keeps curving around a Sun that is no longer there. The light and the pull stop together.",
 "Peki çekim? Yüzyıllarca çekimin anında etki ettiği sanıldı. Genel görelilik öyle olmadığını söylüyor: çekimdeki bir değişim, ışık hızında yayılan bir dalga olarak ilerler. "
 "Gökbilimciler iki bin on yedide aynı nötron yıldızı çarpışmasından gelen çekim dalgalarını ve ışığı yakaladı; ikisi yüz otuz dört milyon yıllık yolculuktan sonra birkaç saniye arayla geldi. "
 "Yani aynı sekiz dakika boyunca Dünya, artık orada olmayan bir Güneş'in etrafında kıvrılmaya devam eder. Işık ve çekim birlikte biter.",
 [], baslik=("Gravity's speed", "Çekimin hızı")),

B("karanlik", "karanlik",
 ("At eight minutes and nineteen seconds, the day side of Earth goes dark, everywhere at once, within a fraction of a second. "
  "There is no slow sunset. The sky does not fade to orange. It simply switches off. "
  "The Moon still shines for about one more second, because its light took a slightly longer path, bouncing off its surface on the way to us. Then it goes dark too. "
  "What's left is the night sky, with stars that were always there, now visible at noon.",
  "At 8 min 19 s, the day side of Earth goes dark, everywhere at once, within a fraction of a second. "
  "There is no slow sunset. The sky does not fade to orange. It simply switches off. "
  "The Moon still shines for about one more second, because its light took a slightly longer path, bouncing off its surface on the way to us. Then it goes dark too. "
  "What's left is the night sky, with stars that were always there, now visible at noon."),
 ("Sekiz dakika on dokuz saniyede Dünya'nın gündüz tarafı, saniyenin çok küçük bir kesrinde ve her yerde aynı anda kararır. "
  "Yavaş bir gün batımı olmaz. Gökyüzü turuncuya dönmez. Sadece kapanır. "
  "Ay yaklaşık bir saniye daha parlar; çünkü ışığı yüzeyinden yansıyarak bize gelirken biraz daha uzun bir yol izledi. Sonra o da kararır. "
  "Geriye, hep orada olan yıldızlarıyla gece göğü kalır; artık öğle vakti de görünür.",
  "8 dk 19 sn'de Dünya'nın gündüz tarafı, saniyenin çok küçük bir kesrinde ve her yerde aynı anda kararır. "
  "Yavaş bir gün batımı olmaz. Gökyüzü turuncuya dönmez. Sadece kapanır. "
  "Ay yaklaşık bir saniye daha parlar; çünkü ışığı yüzeyinden yansıyarak bize gelirken biraz daha uzun bir yol izledi. Sonra o da kararır. "
  "Geriye, hep orada olan yıldızlarıyla gece göğü kalır; artık öğle vakti de görünür."),
 [("ay_karartma_sn", 1.3, A)], baslik=("Lights out", "Işıklar sönüyor")),

B("gezegenler", "isik",
 ("But the planets don't go out together. Each one is lit by sunlight that is still travelling, and the farther away it is, the longer that light is on its way. "
  "Mars fades between nine and twenty-five minutes after Earth goes dark, depending on where it is in its orbit. "
  "Jupiter keeps shining for seventy to eighty-seven minutes. Saturn, for about two and a half hours. "
  "Neptune would still be glowing more than eight hours later, though you'd need a telescope to watch it go. "
  "For one evening, the solar system switches off from the inside out.",
  "But the planets don't go out together. Each one is lit by sunlight that is still travelling, and the farther away it is, the longer that light is on its way. "
  "Mars fades between 9 and 25 min after Earth goes dark, depending on where it is in its orbit. "
  "Jupiter keeps shining for 70 to 87 min. Saturn, for about two and a half hours. "
  "Neptune would still be glowing more than eight hours later, though you'd need a telescope to watch it go. "
  "For one evening, the solar system switches off from the inside out."),
 ("Ama gezegenler birlikte sönmez. Her birini hâlâ yolda olan güneş ışığı aydınlatıyor ve ne kadar uzaktaysa o ışık o kadar uzun süre yolda. "
  "Mars, yörüngesinde nerede olduğuna bağlı olarak Dünya karardıktan dokuz ile yirmi beş dakika sonra söner. "
  "Jüpiter yetmiş ile seksen yedi dakika parlamaya devam eder. Satürn, yaklaşık iki buçuk saat. "
  "Neptün sekiz saatten uzun süre sonra hâlâ parlıyor olurdu; ama sönüşünü izlemek için bir teleskop gerekirdi. "
  "Bir akşam boyunca Güneş Sistemi içeriden dışarıya doğru kapanır.",
  "Ama gezegenler birlikte sönmez. Her birini hâlâ yolda olan güneş ışığı aydınlatıyor ve ne kadar uzaktaysa o ışık o kadar uzun süre yolda. "
  "Mars, yörüngesinde nerede olduğuna bağlı olarak Dünya karardıktan 9 ile 25 dk sonra söner. "
  "Jüpiter 70 ile 87 dk parlamaya devam eder. Satürn, yaklaşık iki buçuk saat. "
  "Neptün sekiz saatten uzun süre sonra hâlâ parlıyor olurdu; ama sönüşünü izlemek için bir teleskop gerekirdi. "
  "Bir akşam boyunca Güneş Sistemi içeriden dışarıya doğru kapanır."),
 [("gezegen_karartma_dk.Mars", [8.7, 25.4], A), ("gezegen_karartma_dk.Jüpiter", [69.9, 86.6], A), ("gezegen_karartma_dk.Neptün", [485.4, 502.0], A)],
 baslik=("The planets go out", "Gezegenler sönüyor")),

B("yorunge", "yorunge",
 ("At the same moment the light stops, so does the pull. Earth has been falling around the Sun at twenty-nine point seven eight kilometres per second. "
  "With nothing left to curve its path, it simply keeps going, in a straight line, along the direction it was moving at that instant. "
  "That's two and a half million kilometres a day. Nothing slows us down, because there's nothing out there to push against. "
  "And the Moon? Its speed around Earth, about one kilometre per second, is well below the one point four five it would need to escape. So the Moon stays. We leave together.",
  "At the same moment the light stops, so does the pull. Earth has been falling around the Sun at 29.78 km/s. "
  "With nothing left to curve its path, it simply keeps going, in a straight line, along the direction it was moving at that instant. "
  "That's 2.5 million km a day. Nothing slows us down, because there's nothing out there to push against. "
  "And the Moon? Its speed around Earth, about 1 km/s, is well below the 1.45 it would need to escape. So the Moon stays. We leave together."),
 ("Işık durduğu anda çekim de durur. Dünya, Güneş'in etrafında saniyede yirmi dokuz virgül yedi sekiz kilometreyle düşüyordu. "
  "Yolunu kıvıracak hiçbir şey kalmayınca, o anda hangi yöne gidiyorsa o yönde, düz bir çizgide gitmeye devam eder. "
  "Bu günde iki buçuk milyon kilometre demek. Hiçbir şey bizi yavaşlatmaz; çünkü orada itebileceğimiz hiçbir şey yok. "
  "Peki Ay? Dünya etrafındaki hızı saniyede yaklaşık bir kilometre; kaçmak için gereken bir virgül kırk beşin çok altında. Yani Ay kalıyor. Birlikte gidiyoruz.",
  "Işık durduğu anda çekim de durur. Dünya, Güneş'in etrafında saniyede 29,78 km ile düşüyordu. "
  "Yolunu kıvıracak hiçbir şey kalmayınca, o anda hangi yöne gidiyorsa o yönde, düz bir çizgide gitmeye devam eder. "
  "Bu günde 2,5 milyon km demek. Hiçbir şey bizi yavaşlatmaz; çünkü orada itebileceğimiz hiçbir şey yok. "
  "Peki Ay? Dünya etrafındaki hızı saniyede yaklaşık 1 km; kaçmak için gereken 1,45'in çok altında. Yani Ay kalıyor. Birlikte gidiyoruz."),
 [("yorunge_hizi_kms", 29.78, A), ("gunluk_yol_milyon_km", 2.57, A), ("ay_kacis_kms", 1.45, A)], baslik=("A straight line", "Düz bir çizgi")),

B("gelgit", "gelgit",
 ("The oceans notice too. Tides are raised by both the Moon and the Sun, and the Sun's share is about forty-six percent of the Moon's. "
  "Today, when they line up, we get extra-high spring tides, and when they pull at right angles, weak neap tides. "
  "Without the Sun, that two-week rhythm disappears. Every tide becomes a Moon-only tide, smaller than today's spring tides, and larger than today's neap tides.",
  "The oceans notice too. Tides are raised by both the Moon and the Sun, and the Sun's share is about 46% of the Moon's. "
  "Today, when they line up, we get extra-high spring tides, and when they pull at right angles, weak neap tides. "
  "Without the Sun, that two-week rhythm disappears. Every tide becomes a Moon-only tide, smaller than today's spring tides, and larger than today's neap tides."),
 ("Okyanuslar da bunu fark eder. Gelgitleri hem Ay hem Güneş oluşturur ve Güneş'in payı Ay'ınkinin yaklaşık yüzde kırk altısı. "
  "Bugün ikisi aynı hizaya geldiğinde fazladan yüksek bahar gelgitleri, dik açıyla çektiklerinde zayıf ölü gelgitler olur. "
  "Güneş olmadan bu iki haftalık ritim kaybolur. Her gelgit yalnızca Ay'ın gelgiti olur: bugünkü bahar gelgitlerinden küçük, ölü gelgitlerden büyük.",
  "Okyanuslar da bunu fark eder. Gelgitleri hem Ay hem Güneş oluşturur ve Güneş'in payı Ay'ınkinin yaklaşık %46'sı. "
  "Bugün ikisi aynı hizaya geldiğinde fazladan yüksek bahar gelgitleri, dik açıyla çektiklerinde zayıf ölü gelgitler olur. "
  "Güneş olmadan bu iki haftalık ritim kaybolur. Her gelgit yalnızca Ay'ın gelgiti olur: bugünkü bahar gelgitlerinden küçük, ölü gelgitlerden büyük."),
 [("gelgit_orani", 0.46, A)], baslik=("Tides", "Gelgitler")),

B("gun", "gun",
 ("Earth keeps spinning, once every twenty-three hours and fifty-six minutes, measured against the stars. But a day was always defined by the Sun. "
  "Now there's no sunrise to mark it, no noon, no seasons. Earth's tilt still exists, but there's nothing for it to tilt toward. "
  "Clocks keep working. Calendars keep counting. But for the first time, the date outside tells you nothing.",
  "Earth keeps spinning, once every 23 h 56 min, measured against the stars. But a day was always defined by the Sun. "
  "Now there's no sunrise to mark it, no noon, no seasons. Earth's tilt still exists, but there's nothing for it to tilt toward. "
  "Clocks keep working. Calendars keep counting. But for the first time, the date outside tells you nothing."),
 ("Dünya dönmeye devam eder; yıldızlara göre her yirmi üç saat elli altı dakikada bir tur. Ama gün hep Güneş'le tanımlanmıştı. "
  "Artık onu işaretleyecek gün doğumu yok, öğle yok, mevsim yok. Dünya'nın eksen eğikliği hâlâ var ama eğilebileceği bir yön kalmadı. "
  "Saatler çalışmaya devam eder. Takvimler saymaya devam eder. Ama ilk kez dışarıdaki tarih size hiçbir şey söylemez.",
  "Dünya dönmeye devam eder; yıldızlara göre her 23 sa 56 dk'da bir tur. Ama gün hep Güneş'le tanımlanmıştı. "
  "Artık onu işaretleyecek gün doğumu yok, öğle yok, mevsim yok. Dünya'nın eksen eğikliği hâlâ var ama eğilebileceği bir yön kalmadı. "
  "Saatler çalışmaya devam eder. Takvimler saymaya devam eder. Ama ilk kez dışarıdaki tarih size hiçbir şey söylemez."),
 [("yildiz_gunu_sa", 23.9345, O)], baslik=("No more days", "Artık gün yok")),

B("enerji", "enerji",
 ("Now the real problem: energy. Sunlight delivers about one hundred and seventy-four thousand terawatts to Earth. "
  "Earth has only one other source of heat: its own interior, leaking out through the crust. That's about forty-seven terawatts, or ninety-two thousandths of a watt per square metre. "
  "Sunlight was three thousand seven hundred times stronger. "
  "If that inner heat were all a surface had to stay warm, it would settle at about thirty-six kelvin, minus two hundred and thirty-seven degrees Celsius. That is where Earth is heading.",
  "Now the real problem: energy. Sunlight delivers about 174,000 TW to Earth. "
  "Earth has only one other source of heat: its own interior, leaking out through the crust. That's about 47 TW, or 0.092 W per m². "
  "Sunlight was 3,700 times stronger. "
  "If that inner heat were all a surface had to stay warm, it would settle at about 36 K, −237 °C. That is where Earth is heading."),
 ("Şimdi asıl sorun: enerji. Güneş ışığı Dünya'ya yaklaşık yüz yetmiş dört bin terawatt getiriyor. "
  "Dünya'nın başka tek bir ısı kaynağı var: kabuktan dışarı sızan kendi iç ısısı. Bu yaklaşık kırk yedi terawatt, yani metrekare başına binde doksan iki watt. "
  "Güneş ışığı bundan üç bin yedi yüz kat güçlüydü. "
  "Bir yüzeyin sıcak kalmak için yalnızca bu iç ısısı olsaydı, yaklaşık otuz altı kelvinde, yani eksi iki yüz otuz yedi derecede dengeye gelirdi. Dünya'nın gittiği yer orası.",
  "Şimdi asıl sorun: enerji. Güneş ışığı Dünya'ya yaklaşık 174.000 TW getiriyor. "
  "Dünya'nın başka tek bir ısı kaynağı var: kabuktan dışarı sızan kendi iç ısısı. Bu yaklaşık 47 TW, yani m² başına 0,092 W. "
  "Güneş ışığı bundan 3.700 kat güçlüydü. "
  "Bir yüzeyin sıcak kalmak için yalnızca bu iç ısısı olsaydı, yaklaşık 36 K'de, yani −237 °C'de dengeye gelirdi. Dünya'nın gittiği yer orası."),
 [("gunes_gucu_PW", 174, A), ("jeotermal_mW", 92.1, A), ("gunes_jeotermal_kat", 3700, A), ("jeotermal_denge_K", 35.7, A)], baslik=("The energy gap", "Enerji açığı")),

B("hafta", "hafta",
 ("How fast does it get there? We built a deliberately simple model. Each patch of ground radiates heat into space, about two hundred and forty watts per square metre today, and nothing replaces it. "
  "The air holds very little heat. The ground below gives some back, slowly, by conduction. "
  "In this model, the average land surface drops below freezing after about nine days. After one month, it's near minus twenty-seven. "
  "Real weather would move heat around, so some places would freeze sooner, and some later. This is the average, and it's rough.",
  "How fast does it get there? We built a deliberately simple model. Each patch of ground radiates heat into space, about 240 W per m² today, and nothing replaces it. "
  "The air holds very little heat. The ground below gives some back, slowly, by conduction. "
  "In this model, the average land surface drops below freezing after about 9 days. After one month, it's near −27 °C. "
  "Real weather would move heat around, so some places would freeze sooner, and some later. This is the average, and it's rough."),
 ("Oraya ne kadar hızlı gider? Bilerek basit tutulmuş bir model kurduk. Her toprak parçası uzaya ısı yayar; bugün metrekare başına yaklaşık iki yüz kırk watt. Ve onun yerine hiçbir şey gelmez. "
  "Hava çok az ısı tutar. Alttaki toprak iletimle, yavaşça biraz ısı geri verir. "
  "Bu modelde ortalama kara yüzeyi yaklaşık dokuz gün sonra donma noktasının altına iner. Bir ay sonra eksi yirmi yedi civarındadır. "
  "Gerçek hava olayları ısıyı taşırdı; bazı yerler daha erken, bazıları daha geç donardı. Bu bir ortalama ve kaba.",
  "Oraya ne kadar hızlı gider? Bilerek basit tutulmuş bir model kurduk. Her toprak parçası uzaya ısı yayar; bugün m² başına yaklaşık 240 W. Ve onun yerine hiçbir şey gelmez. "
  "Hava çok az ısı tutar. Alttaki toprak iletimle, yavaşça biraz ısı geri verir. "
  "Bu modelde ortalama kara yüzeyi yaklaşık 9 gün sonra donma noktasının altına iner. Bir ay sonra −27 °C civarındadır. "
  "Gerçek hava olayları ısıyı taşırdı; bazı yerler daha erken, bazıları daha geç donardı. Bu bir ortalama ve kaba."),
 [("kara_donma_gun", 8.9, K), ("kara_C.1_ay", -27, K)], baslik=("The first month", "İlk ay")),

B("okyanus", "okyanus",
 ("The oceans are a different story. Seventy-one percent of Earth is water, and water stores enormous amounts of heat. "
  "The top layer of the ocean, stirred by waves and wind, is usually somewhere between a few tens and two hundred metres deep. "
  "That layer has to cool all the way to minus one point eight degrees before sea ice can form. "
  "If it mixes down to thirty metres, ice appears after about a hundred and eleven days. If it mixes down to two hundred metres, it takes nearly two years. "
  "We don't know which is right without a real ocean model, so we show you the whole range.",
  "The oceans are a different story. 71% of Earth is water, and water stores enormous amounts of heat. "
  "The top layer of the ocean, stirred by waves and wind, is usually somewhere between a few tens and 200 m deep. "
  "That layer has to cool all the way to −1.8 °C before sea ice can form. "
  "If it mixes down to 30 m, ice appears after about 111 days. If it mixes down to 200 m, it takes nearly two years. "
  "We don't know which is right without a real ocean model, so we show you the whole range."),
 ("Okyanuslarda durum farklı. Dünya'nın yüzde yetmiş biri su ve su muazzam miktarda ısı depolar. "
  "Okyanusun dalga ve rüzgârla karışan üst katmanı genellikle birkaç on metre ile iki yüz metre arasında derinliktedir. "
  "Deniz buzu oluşabilmesi için bu katmanın tamamının eksi bir virgül sekiz dereceye kadar soğuması gerekir. "
  "Otuz metreye kadar karışırsa buz yaklaşık yüz on bir gün sonra belirir. İki yüz metreye kadar karışırsa neredeyse iki yıl sürer. "
  "Gerçek bir okyanus modeli olmadan hangisinin doğru olduğunu bilemeyiz; bu yüzden size aralığın tamamını gösteriyoruz.",
  "Okyanuslarda durum farklı. Dünya'nın %71'i su ve su muazzam miktarda ısı depolar. "
  "Okyanusun dalga ve rüzgârla karışan üst katmanı genellikle birkaç on metre ile 200 m arasında derinliktedir. "
  "Deniz buzu oluşabilmesi için bu katmanın tamamının −1,8 °C'ye kadar soğuması gerekir. "
  "30 m'ye kadar karışırsa buz yaklaşık 111 gün sonra belirir. 200 m'ye kadar karışırsa neredeyse iki yıl sürer. "
  "Gerçek bir okyanus modeli olmadan hangisinin doğru olduğunu bilemeyiz; bu yüzden size aralığın tamamını gösteriyoruz."),
 [("okyanus_orani", 0.708, O), ("buz_baslangic_gun_aralik", [111, 690], K)], baslik=("The ocean's buffer", "Okyanusun tamponu")),

B("biryil", "biryil",
 ("Put land and ocean together, and the global average falls below freezing after about a month, somewhere between day twenty-nine and day thirty-eight. "
  "After one full year, the average is between minus twenty-seven and minus ninety-eight degrees, depending again on how deeply the ocean mixes. "
  "Land, without that buffer, is already near minus one hundred and six. "
  "The coldest temperature ever measured on Earth's surface is about minus eighty-nine. In this scenario, that's an ordinary day in year one.",
  "Put land and ocean together, and the global average falls below freezing after about a month, somewhere between day 29 and day 38. "
  "After one full year, the average is between −27 and −98 °C, depending again on how deeply the ocean mixes. "
  "Land, without that buffer, is already near −106 °C. "
  "The coldest temperature ever measured on Earth's surface is about −89 °C. In this scenario, that's an ordinary day in year one."),
 ("Kara ve okyanusu birlikte alınca küresel ortalama yaklaşık bir ay sonra, yirmi dokuzuncu ile otuz sekizinci gün arasında donma noktasının altına iner. "
  "Tam bir yıl sonra ortalama, yine okyanusun ne kadar derin karıştığına bağlı olarak eksi yirmi yedi ile eksi doksan sekiz derece arasındadır. "
  "O tampondan yoksun kara ise şimdiden eksi yüz altı civarındadır. "
  "Dünya yüzeyinde ölçülmüş en düşük sıcaklık yaklaşık eksi seksen dokuz derece. Bu senaryoda bu, birinci yılın sıradan bir günü.",
  "Kara ve okyanusu birlikte alınca küresel ortalama yaklaşık bir ay sonra, 29. ile 38. gün arasında donma noktasının altına iner. "
  "Tam bir yıl sonra ortalama, yine okyanusun ne kadar derin karıştığına bağlı olarak −27 ile −98 °C arasındadır. "
  "O tampondan yoksun kara ise şimdiden −106 °C civarındadır. "
  "Dünya yüzeyinde ölçülmüş en düşük sıcaklık yaklaşık −89 °C. Bu senaryoda bu, birinci yılın sıradan bir günü."),
 [("kuresel_donma_gun_aralik", [29, 38], K), ("kuresel_C_H200.1_yil", -27, K), ("kuresel_C_H30.1_yil", -98, K), ("kara_C.1_yil", -106, K), ("rekor_soguk_C", -89.2, O)],
 baslik=("Year one", "Birinci yıl")),

B("buz", "buz",
 ("Once sea ice forms, something surprising happens. The ice becomes a blanket. "
  "Heat from the water below has to crawl up through it, and the thicker it gets, the slower it grows. Thickness grows roughly with the square root of time. "
  "In our model, the ice is about three metres thick after the first year, and about twenty metres after eight. "
  "Under it, the ocean stays liquid, at about minus two degrees, held there by the ice above and Earth's heat below.",
  "Once sea ice forms, something surprising happens. The ice becomes a blanket. "
  "Heat from the water below has to crawl up through it, and the thicker it gets, the slower it grows. Thickness grows roughly with the square root of time. "
  "In our model, the ice is about 3 m thick after the first year, and about 20 m after eight. "
  "Under it, the ocean stays liquid, at about −2 °C, held there by the ice above and Earth's heat below."),
 ("Deniz buzu oluşunca şaşırtıcı bir şey olur. Buz bir battaniyeye dönüşür. "
  "Alttaki sudan gelen ısı onun içinden yukarı sızmak zorundadır; buz kalınlaştıkça büyümesi yavaşlar. Kalınlık kabaca zamanın karekökü ile artar. "
  "Modelimizde buz ilk yılın sonunda yaklaşık üç metre, sekiz yıl sonra yaklaşık yirmi metre kalınlıkta. "
  "Altında okyanus, üstteki buz ve alttaki Dünya ısısı sayesinde, yaklaşık eksi iki derecede sıvı kalır.",
  "Deniz buzu oluşunca şaşırtıcı bir şey olur. Buz bir battaniyeye dönüşür. "
  "Alttaki sudan gelen ısı onun içinden yukarı sızmak zorundadır; buz kalınlaştıkça büyümesi yavaşlar. Kalınlık kabaca zamanın karekökü ile artar. "
  "Modelimizde buz ilk yılın sonunda yaklaşık 3 m, sekiz yıl sonra yaklaşık 20 m kalınlıkta. "
  "Altında okyanus, üstteki buz ve alttaki Dünya ısısı sayesinde, yaklaşık −2 °C'de sıvı kalır."),
 [("buz_m.1_yil", 2.6, K), ("buz_m.8_yil", 20.1, K)], baslik=("The ice lid", "Buz kapak")),

B("hava", "hava",
 ("And the air itself? Oxygen turns liquid at ninety kelvin, nitrogen at seventy-seven. Below that, the atmosphere would start to fall as snow. "
  "Our model's average surface after eight years is about a hundred and thirty kelvin, still above both. So on average, the air hasn't started to snow yet. "
  "But the end point, about thirty-six kelvin, is far below them. Eventually, the sky itself freezes and settles on the ground. "
  "Turning that much air into ice releases a huge amount of heat, so in this simple model the snowfall would last for decades. Exactly when it starts, especially at the poles, our model can't tell you.",
  "And the air itself? Oxygen turns liquid at 90 K, nitrogen at 77 K. Below that, the atmosphere would start to fall as snow. "
  "Our model's average surface after eight years is about 130 K, still above both. So on average, the air hasn't started to snow yet. "
  "But the end point, about 36 K, is far below them. Eventually, the sky itself freezes and settles on the ground. "
  "Turning that much air into ice releases a huge amount of heat, so in this simple model the snowfall would last for decades. Exactly when it starts, especially at the poles, our model can't tell you."),
 ("Peki havanın kendisi? Oksijen doksan kelvinde, azot yetmiş yedi kelvinde sıvılaşır. Bunun altında atmosfer kar olarak yağmaya başlar. "
  "Modelimizde sekiz yıl sonra ortalama yüzey yaklaşık yüz otuz kelvin; ikisinin de üstünde. Yani ortalamada hava henüz kar olup yağmaya başlamadı. "
  "Ama varış noktası, yaklaşık otuz altı kelvin, bunların çok altında. Sonunda gökyüzünün kendisi donar ve yere çöker. "
  "Bu kadar havayı buza çevirmek çok büyük miktarda ısı açığa çıkarır; bu yüzden bu basit modelde o kar yağışı on yıllarca sürerdi. Tam olarak ne zaman başlayacağını, özellikle kutuplarda, modelimiz söyleyemez.",
  "Peki havanın kendisi? Oksijen 90 K'de, azot 77 K'de sıvılaşır. Bunun altında atmosfer kar olarak yağmaya başlar. "
  "Modelimizde sekiz yıl sonra ortalama yüzey yaklaşık 130 K; ikisinin de üstünde. Yani ortalamada hava henüz kar olup yağmaya başlamadı. "
  "Ama varış noktası, yaklaşık 36 K, bunların çok altında. Sonunda gökyüzünün kendisi donar ve yere çöker. "
  "Bu kadar havayı buza çevirmek çok büyük miktarda ısı açığa çıkarır; bu yüzden bu basit modelde o kar yağışı on yıllarca sürerdi. Tam olarak ne zaman başlayacağını, özellikle kutuplarda, modelimiz söyleyemez."),
 [("o2_K", 90.2, O), ("n2_K", 77.4, O), ("kuresel_K_8yil", 130, K), ("jeotermal_denge_K", 35.7, A), ("hava_donma_yil", 30, K)], baslik=("When the air snows", "Hava kar olunca")),

B("yolculuk", "yolculuk",
 ("Meanwhile, Earth keeps flying. Remember, the other planets are drifting away on their own straight lines, so we won't meet them. But we can count the distances. "
  "We pass the distance of Mars's orbit after sixty-seven days. Jupiter's, after about ten months. Saturn's, after a year and a half. "
  "Neptune's, after four point eight years. And Pluto's average distance, after six point three years. "
  "By year eight, we are seven and a half billion kilometres from where the Sun used to be. Fifty times farther than we started.",
  "Meanwhile, Earth keeps flying. Remember, the other planets are drifting away on their own straight lines, so we won't meet them. But we can count the distances. "
  "We pass the distance of Mars's orbit after 67 days. Jupiter's, after about ten months. Saturn's, after a year and a half. "
  "Neptune's, after 4.8 years. And Pluto's average distance, after 6.3 years. "
  "By year eight, we are 7.5 billion km from where the Sun used to be. 50 times farther than we started."),
 ("Bu arada Dünya uçmaya devam ediyor. Unutmayın, diğer gezegenler de kendi düz çizgilerinde uzaklaşıyor; yani onlarla karşılaşmayacağız. Ama uzaklıkları sayabiliriz. "
  "Mars'ın yörünge uzaklığını altmış yedi gün sonra geçiyoruz. Jüpiter'inkini yaklaşık on ay sonra. Satürn'ünkünü bir buçuk yıl sonra. "
  "Neptün'ünkünü dört virgül sekiz yıl sonra. Ve Plüton'un ortalama uzaklığını altı virgül üç yıl sonra. "
  "Sekizinci yılda Güneş'in eskiden olduğu yerden yedi buçuk milyar kilometre uzaktayız. Başladığımızdan elli kat uzakta.",
  "Bu arada Dünya uçmaya devam ediyor. Unutmayın, diğer gezegenler de kendi düz çizgilerinde uzaklaşıyor; yani onlarla karşılaşmayacağız. Ama uzaklıkları sayabiliriz. "
  "Mars'ın yörünge uzaklığını 67 gün sonra geçiyoruz. Jüpiter'inkini yaklaşık on ay sonra. Satürn'ünkünü bir buçuk yıl sonra. "
  "Neptün'ünkünü 4,8 yıl sonra. Ve Plüton'un ortalama uzaklığını 6,3 yıl sonra. "
  "Sekizinci yılda Güneş'in eskiden olduğu yerden 7,5 milyar km uzaktayız. Başladığımızdan 50 kat uzakta."),
 [("gecis_gun.Mars", 67, A), ("gecis_gun.Jüpiter", 297, A), ("gecis_gun.Satürn", 554, A), ("gecis_yil.Neptün", 4.8, A), ("gecis_yil.Plüton", 6.3, A),
  ("uzaklik_8yil_milyar_km", 7.5, A), ("uzaklik_8yil_au", 50.3, A)], baslik=("The journey", "Yolculuk")),

B("sekiz", "sekiz",
 ("So here is Earth in year eight. A dark ball, still spinning, still carrying its Moon, fifty times farther out than it began. "
  "The average surface is near minus one hundred and forty degrees. The continents are frozen solid. "
  "The oceans lie under about twenty metres of ice, and beneath that ice, they are still liquid water. "
  "The air is still there, thin and frozen-cold, but not yet snowing. And the only heat left is the faint glow from Earth's own interior.",
  "So here is Earth in year eight. A dark ball, still spinning, still carrying its Moon, 50 times farther out than it began. "
  "The average surface is near −140 °C. The continents are frozen solid. "
  "The oceans lie under about 20 m of ice, and beneath that ice, they are still liquid water. "
  "The air is still there, thin and frozen-cold, but not yet snowing. And the only heat left is the faint glow from Earth's own interior."),
 ("İşte sekizinci yılda Dünya. Karanlık bir top; hâlâ dönüyor, hâlâ Ay'ını taşıyor, başladığı yerden elli kat uzakta. "
  "Ortalama yüzey eksi yüz kırk derece civarında. Kıtalar kaskatı donmuş. "
  "Okyanuslar yaklaşık yirmi metre buzun altında ve o buzun altında hâlâ sıvı su. "
  "Hava hâlâ orada; ince ve dondurucu soğuk, ama henüz kar olmamış. Ve geriye kalan tek ısı, Dünya'nın kendi içinden gelen zayıf ışıltı.",
  "İşte sekizinci yılda Dünya. Karanlık bir top; hâlâ dönüyor, hâlâ Ay'ını taşıyor, başladığı yerden 50 kat uzakta. "
  "Ortalama yüzey −140 °C civarında. Kıtalar kaskatı donmuş. "
  "Okyanuslar yaklaşık 20 m buzun altında ve o buzun altında hâlâ sıvı su. "
  "Hava hâlâ orada; ince ve dondurucu soğuk, ama henüz kar olmamış. Ve geriye kalan tek ısı, Dünya'nın kendi içinden gelen zayıf ışıltı."),
 [("kuresel_C.8_yil", -143, K), ("buz_m.8_yil", 20.1, K), ("uzaklik_8yil_au", 50.3, A)], baslik=("Year eight", "Sekizinci yıl")),

B("modellenmeyen", "liste",
 "Here is what we did not model. Life: what happens to plants, animals and people is beyond this video, and we won't guess. "
 "Weather: winds, clouds, snow cover and ocean currents would all move heat around. The poles and the equator: we only calculated averages. "
 "The air's freezing point changes as pressure drops; we used fixed values. And the planets pulling on each other as they drift apart, which barely matters over eight years. "
 "And, of course, the physics of a Sun that vanishes. That part is pure imagination.",
 "Modellemediklerimiz şunlar. Yaşam: bitkilere, hayvanlara ve insanlara ne olacağı bu videonun konusu değil ve tahmin yürütmeyeceğiz. "
 "Hava olayları: rüzgârlar, bulutlar, kar örtüsü ve okyanus akıntıları ısıyı taşırdı. Kutuplar ve ekvator: yalnızca ortalamaları hesapladık. "
 "Havanın donma noktası basınç düştükçe değişir; biz sabit değerler kullandık. Ve uzaklaşırken gezegenlerin birbirini çekmesi; bu sekiz yılda neredeyse hiç fark yaratmaz. "
 "Ve elbette, yok olan bir Güneş'in fiziği. O kısım tamamen hayal.",
 [], baslik=("What we didn't model", "Modellemediklerimiz"), muzik=0.25),

B("nasil", "nasil",
 ("How did we check ourselves? We wrote fifteen automatic tests. Our light travel time matches the official value of four hundred and ninety-nine seconds. "
  "Earth's orbital speed from the Sun's mass matches NASA's twenty-nine point seven eight. Earth's zone of gravitational control comes out at one point five million kilometres, as published. "
  "The Sun's share of the tides comes out at forty-six percent. And our heat solver reproduces exact textbook solutions for cooling, conduction and ice growth. "
  "The full list and every source are in the description.",
  "How did we check ourselves? We wrote 15 automatic tests. Our light travel time matches the official value of 499 s. "
  "Earth's orbital speed from the Sun's mass matches NASA's 29.78. Earth's zone of gravitational control comes out at 1.5 million km, as published. "
  "The Sun's share of the tides comes out at 46%. And our heat solver reproduces exact textbook solutions for cooling, conduction and ice growth. "
  "The full list and every source are in the description."),
 ("Kendimizi nasıl sınadık? On beş otomatik test yazdık. Hesapladığımız ışık süresi, resmî değer olan dört yüz doksan dokuz saniyeyle uyuşuyor. "
  "Güneş'in kütlesinden bulduğumuz yörünge hızı, NASA'nın yirmi dokuz virgül yedi sekiziyle uyuşuyor. Dünya'nın çekim etki alanı, yayımlanmış değer gibi bir buçuk milyon kilometre çıkıyor. "
  "Güneş'in gelgitlerdeki payı yüzde kırk altı çıkıyor. Ve ısı çözücümüz soğuma, iletim ve buz büyümesi için ders kitabındaki kesin çözümleri tekrar üretiyor. "
  "Tam liste ve bütün kaynaklar açıklamada.",
  "Kendimizi nasıl sınadık? 15 otomatik test yazdık. Hesapladığımız ışık süresi, resmî değer olan 499 sn ile uyuşuyor. "
  "Güneş'in kütlesinden bulduğumuz yörünge hızı, NASA'nın 29,78'iyle uyuşuyor. Dünya'nın çekim etki alanı, yayımlanmış değer gibi 1,5 milyon km çıkıyor. "
  "Güneş'in gelgitlerdeki payı %46 çıkıyor. Ve ısı çözücümüz soğuma, iletim ve buz büyümesi için ders kitabındaki kesin çözümleri tekrar üretiyor. "
  "Tam liste ve bütün kaynaklar açıklamada."),
 [("isik_suresi_sn", 499.0, A), ("yorunge_hizi_kms", 29.78, A), ("hill_km", 1500000, A), ("gelgit_orani", 0.46, A)], baslik=("How we checked", "Nasıl sınadık")),

B("kapanis", "kapanis",
 ("Eight minutes of normal sky. Then a few seconds of darkness spreading across the solar system. Then years of slow, quiet cooling. "
  "The Sun gives Earth three thousand seven hundred times more energy than Earth makes on its own. Take it away, and the surface freezes, while the deep ocean, kept liquid by the planet's own warmth, holds on for a very long time. "
  "Earth would keep spinning, in the dark, with no sunrise, ever again.",
  "Eight minutes of normal sky. Then a few seconds of darkness spreading across the solar system. Then years of slow, quiet cooling. "
  "The Sun gives Earth 3,700 times more energy than Earth makes on its own. Take it away, and the surface freezes, while the deep ocean, kept liquid by the planet's own warmth, holds on for a very long time. "
  "Earth would keep spinning, in the dark, with no sunrise, ever again."),
 ("Sekiz dakika normal bir gökyüzü. Sonra Güneş Sistemi boyunca yayılan birkaç saniyelik karanlık. Sonra yıllarca süren yavaş, sessiz bir soğuma. "
  "Güneş, Dünya'ya Dünya'nın kendi ürettiğinden üç bin yedi yüz kat fazla enerji veriyor. Onu alın; yüzey donar, gezegenin kendi sıcaklığıyla sıvı kalan derin okyanus ise çok uzun süre direnir. "
  "Dünya karanlıkta dönmeye devam ederdi; bir daha hiç gün doğmadan.",
  "Sekiz dakika normal bir gökyüzü. Sonra Güneş Sistemi boyunca yayılan birkaç saniyelik karanlık. Sonra yıllarca süren yavaş, sessiz bir soğuma. "
  "Güneş, Dünya'ya Dünya'nın kendi ürettiğinden 3.700 kat fazla enerji veriyor. Onu alın; yüzey donar, gezegenin kendi sıcaklığıyla sıvı kalan derin okyanus ise çok uzun süre direnir. "
  "Dünya karanlıkta dönmeye devam ederdi; bir daha hiç gün doğmadan."),
 [("gunes_jeotermal_kat", 3700, A)], muzik=0.4, sfx=()),
]

def ekle(sonra, b):
    i = [x["id"] for x in bol].index(sonra); bol.insert(i + 1, b)

ekle("gun", B("denge", "denge",
 ("To see why Earth cools, look at its energy budget today. Averaged over the whole planet, Earth absorbs about two hundred and forty watts of sunlight per square metre, "
  "and it radiates the same amount back to space as heat. In, out, balanced. "
  "That balance alone would give a temperature of about two hundred and fifty-four kelvin, minus nineteen degrees. The air's greenhouse effect lifts it to a comfortable fifteen. "
  "When the Sun vanishes, the incoming side drops to zero. The outgoing side doesn't. Earth keeps radiating its stored heat away, every second, with nothing coming back.",
  "To see why Earth cools, look at its energy budget today. Averaged over the whole planet, Earth absorbs about 240 W of sunlight per m², "
  "and it radiates the same amount back to space as heat. In, out, balanced. "
  "That balance alone would give a temperature of about 254 K, −19 °C. The air's greenhouse effect lifts it to a comfortable 15 °C. "
  "When the Sun vanishes, the incoming side drops to zero. The outgoing side doesn't. Earth keeps radiating its stored heat away, every second, with nothing coming back."),
 ("Dünya'nın neden soğuduğunu görmek için bugünkü enerji bütçesine bakalım. Bütün gezegenin ortalamasında Dünya metrekare başına yaklaşık iki yüz kırk watt güneş ışığı emer "
  "ve aynı miktarı ısı olarak uzaya geri yayar. Giren, çıkan, denge. "
  "Yalnızca bu denge yaklaşık iki yüz elli dört kelvin, yani eksi on dokuz derece verirdi. Havanın sera etkisi bunu rahat bir on beş dereceye çıkarır. "
  "Güneş yok olunca giren taraf sıfıra iner. Çıkan taraf inmez. Dünya depoladığı ısıyı her saniye uzaya yaymaya devam eder ve geri hiçbir şey gelmez.",
  "Dünya'nın neden soğuduğunu görmek için bugünkü enerji bütçesine bakalım. Bütün gezegenin ortalamasında Dünya m² başına yaklaşık 240 W güneş ışığı emer "
  "ve aynı miktarı ısı olarak uzaya geri yayar. Giren, çıkan, denge. "
  "Yalnızca bu denge yaklaşık 254 K, yani −19 °C verirdi. Havanın sera etkisi bunu rahat bir 15 °C'ye çıkarır. "
  "Güneş yok olunca giren taraf sıfıra iner. Çıkan taraf inmez. Dünya depoladığı ısıyı her saniye uzaya yaymaya devam eder ve geri hiçbir şey gelmez."),
 [("emilen_Wm2", 240.2, A), ("karacisim_K", 255.1, A), ("nasa_karacisim_K", 254.0, O)], baslik=("The balance", "Denge")))

ekle("enerji", B("kaynak", "kaynak",
 ("Where does that inner heat come from? Roughly half comes from radioactive elements, mostly uranium, thorium and potassium, slowly decaying in the rock. "
  "The rest is leftover heat from Earth's formation, four and a half billion years ago, still leaking out. "
  "Geologists are honestly unsure of the exact split. Estimates run from fifteen to forty-one terawatts for the radioactive part. "
  "But the total, about forty-seven, is based on more than thirty-eight thousand measurements. And it doesn't care about the Sun. It will keep flowing for billions of years.",
  "Where does that inner heat come from? Roughly half comes from radioactive elements, mostly uranium, thorium and potassium, slowly decaying in the rock. "
  "The rest is leftover heat from Earth's formation, 4.5 billion years ago, still leaking out. "
  "Geologists are honestly unsure of the exact split. Estimates run from 15 to 41 TW for the radioactive part. "
  "But the total, about 47 TW, is based on more than 38,000 measurements. And it doesn't care about the Sun. It will keep flowing for billions of years."),
 ("Bu iç ısı nereden geliyor? Yaklaşık yarısı kayalarda yavaşça bozunan radyoaktif elementlerden, çoğunlukla uranyum, toryum ve potasyumdan geliyor. "
  "Gerisi, Dünya'nın dört buçuk milyar yıl önceki oluşumundan kalan ve hâlâ dışarı sızan ısı. "
  "Jeologlar tam paylaşım konusunda gerçekten emin değil. Radyoaktif kısım için tahminler on beş ile kırk bir terawatt arasında. "
  "Ama toplam, yaklaşık kırk yedi terawatt, otuz sekiz binden fazla ölçüme dayanıyor. Ve Güneş'i umursamaz. Milyarlarca yıl akmaya devam edecek.",
  "Bu iç ısı nereden geliyor? Yaklaşık yarısı kayalarda yavaşça bozunan radyoaktif elementlerden, çoğunlukla uranyum, toryum ve potasyumdan geliyor. "
  "Gerisi, Dünya'nın 4,5 milyar yıl önceki oluşumundan kalan ve hâlâ dışarı sızan ısı. "
  "Jeologlar tam paylaşım konusunda gerçekten emin değil. Radyoaktif kısım için tahminler 15 ile 41 TW arasında. "
  "Ama toplam, yaklaşık 47 TW, 38.000'den fazla ölçüme dayanıyor. Ve Güneş'i umursamaz. Milyarlarca yıl akmaya devam edecek."),
 [("jeotermal_TW", 47, O), ("radyojenik_TW", [15, 41], L)], baslik=("Earth's own heat", "Dünya'nın kendi ısısı")))

ekle("sekiz", B("gelecek", "gelecek",
 ("And after that? Here our model gets very rough, so treat this as a direction, not a forecast. "
  "The ice keeps thickening, ever more slowly. In our simple model, its final balance thickness, where Earth's inner heat exactly leaks through, is about five point six kilometres. "
  "The average ocean is only three point seven kilometres deep. Taken at face value, the ice could one day reach much of the sea floor, but even a simple lower bound puts that a hundred and twenty-eight thousand years away. "
  "Real oceans have salt, currents, and hot spots on the sea floor, none of which we modelled. Whether pockets of liquid water would survive, we can't say.",
  "And after that? Here our model gets very rough, so treat this as a direction, not a forecast. "
  "The ice keeps thickening, ever more slowly. In our simple model, its final balance thickness, where Earth's inner heat exactly leaks through, is about 5.6 km. "
  "The average ocean is only 3.7 km deep. Taken at face value, the ice could one day reach much of the sea floor, but even a simple lower bound puts that 128,000 years away. "
  "Real oceans have salt, currents, and hot spots on the sea floor, none of which we modelled. Whether pockets of liquid water would survive, we can't say."),
 ("Peki sonrası? Burada modelimiz çok kabalaşıyor; bunu bir tahmin değil, bir yön olarak düşünün. "
  "Buz giderek yavaşlayarak kalınlaşmaya devam eder. Basit modelimizde, Dünya'nın iç ısısının tam olarak içinden sızabildiği son denge kalınlığı yaklaşık beş virgül altı kilometre. "
  "Ortalama okyanus yalnızca üç virgül yedi kilometre derinlikte. Kelimesi kelimesine alınırsa buz bir gün deniz tabanının büyük kısmına ulaşabilir; ama basit bir alt sınır bile bunu yüz yirmi sekiz bin yıl sonraya koyuyor. "
  "Gerçek okyanuslarda tuz, akıntılar ve deniz tabanında sıcak noktalar var; hiçbirini modellemedik. Sıvı su ceplerinin kalıp kalmayacağını söyleyemeyiz.",
  "Peki sonrası? Burada modelimiz çok kabalaşıyor; bunu bir tahmin değil, bir yön olarak düşünün. "
  "Buz giderek yavaşlayarak kalınlaşmaya devam eder. Basit modelimizde, Dünya'nın iç ısısının tam olarak içinden sızabildiği son denge kalınlığı yaklaşık 5,6 km. "
  "Ortalama okyanus yalnızca 3,7 km derinlikte. Kelimesi kelimesine alınırsa buz bir gün deniz tabanının büyük kısmına ulaşabilir; ama basit bir alt sınır bile bunu 128.000 yıl sonraya koyuyor. "
  "Gerçek okyanuslarda tuz, akıntılar ve deniz tabanında sıcak noktalar var; hiçbirini modellemedik. Sıvı su ceplerinin kalıp kalmayacağını söyleyemeyiz."),
 [("buz_denge_km", 5.6, K), ("okyanus_ort_derinlik_km", 3.7, O), ("buz_tabana_bin_yil", 128, K)], baslik=("Beyond", "Ötesi")))

sen = dict(id="u4_tam", baslik=dict(en="What If the Sun Vanished? The First 8 Minutes, Then 8 Years", tr="Güneş Yok Olsaydı Ne Olurdu? İlk 8 Dakika, Sonra 8 Yıl"),
           model_dosyasi="src/veri/u4_modeller.json", kompozisyon=dict(en="U4TamEN", tr="U4TamTR"),
           zamanlama_dosyasi="src/projeler/u4/zamanlama_tam_{dil}.json", bolumler=bol)
sen["not"] = ("U4 tam video. Sayılar hesap/u4_modeller.py (15/15 test). OLCUM: NASA NSSDC fact sheet'leri; Wikipedia (erişim 2026-12-04): "
              "Astronomical unit, Speed of gravity, Hill sphere, Tide, Earth's internal heat budget (Davies & Davies 2010), Earth, Ocean heat content, "
              "Lowest temperature recorded on Earth (Vostok −89,2 °C), Nitrogen, Oxygen. Soğuma: KABA model; aralık verilir. Biyoloji modellenmez. "
              "GW170817 mesafesi '130 milyon yıl' Wikipedia 'Speed of gravity'/GW170817 sayfasından (LITERATUR).")
json.dump(sen, open(os.path.join(kok, "senaryo", "u4_tam.json"), "w"), ensure_ascii=False, indent=1)
for dil in ("en", "tr"):
    print(dil, sum(len(b[dil]["ses"].split()) for b in bol), "sözcük,", len(bol), "bölüm")
