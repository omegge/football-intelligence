"""U3 tam video senaryosu (14–16 dk): senaryo/u3_tam.json üretir.
Sayılar src/veri/u3_modeller.json ile denetlenir (hesap/test_u3_modeller.py 24/24).
OLCUM iddiaları: NASA NSSDC Jupiter Fact Sheet ve Wikipedia (Galileo, Jupiter, Atmosphere of Jupiter, Io), erişim 2026-12-03.
Veri yok (kullanılmaz): Galileo'nun ölçülen tepe g'si, giriş açısı, 22 bar'da ölçülen sıcaklık.
Ses metninde sayılar yazıyla; altyazıda rakamla. EN seste Io → "Eye-oh"."""
import json, os
kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, S, K, L, O = "ANALITIK", "SAYISAL", "KABA", "LITERATUR", "OLCUM"


def B(id, sahne, en, tr, iddia=(), baslik=None, muzik=0.3, sfx=(("whoosh", 0.0),)):
    """en / tr: (ses, altyazı) ya da tek metin (ikisi aynı)."""
    en_ses, en_alt = en if isinstance(en, tuple) else (en, en)
    tr_ses, tr_alt = tr if isinstance(tr, tuple) else (tr, tr)
    b = dict(id=id, sahne=sahne, muzik_yogunluk=muzik, sfx=[dict(tur=t, zaman=z) for t, z in sfx],
             en=dict(ses=en_ses, altyazi=en_alt.replace("Eye-oh", "Io")), tr=dict(ses=tr_ses, altyazi=tr_alt),
             iddialar=[dict(anahtar=a, deger=d, sinif=s) for a, d, s in iddia])
    if baslik: b["bolum_basligi"] = dict(en=baslik[0], tr=baslik[1])
    return b


bol = [
B("kanca", "kanca",
 ("Jupiter has no ground. Fall into it, and the first thing you hit is its air, at fifty-four kilometres per second. "
  "In the next fifteen minutes, we'll follow that fall all the way down. Seven hours of falling, a few seconds of fire, "
  "and then a long, slow sinking into air that never seems to end. A real spacecraft made this same plunge in 1995, "
  "and we'll use its measurements to check ourselves. Every number you see is calculated and labelled, so you always know how far to trust it.",
  "Jupiter has no ground. Fall into it, and the first thing you hit is its air, at 54 km/s. "
  "In the next fifteen minutes, we'll follow that fall all the way down. Seven hours of falling, a few seconds of fire, "
  "and then a long, slow sinking into air that never seems to end. A real spacecraft made this same plunge in 1995, "
  "and we'll use its measurements to check ourselves. Every number you see is calculated and labelled, so you always know how far to trust it."),
 ("Jüpiter'in yeri yok. İçine düşerseniz ilk çarptığınız şey havası olur. Saniyede elli dört kilometre hızla. "
  "Bu videoda o düşüşü sonuna kadar izleyeceğiz. Yedi saatlik bir düşüş, birkaç saniyelik bir ateş, "
  "ve ardından hiç bitmeyecekmiş gibi görünen bir havaya yavaş yavaş batış. Gerçek bir uzay aracı bin dokuz yüz doksan beşte aynı dalışı yaptı; "
  "onun ölçümleriyle kendimizi sınayacağız. Göreceğiniz her sayı hesaplandı ve etiketlendi. Böylece hangisine ne kadar güvenebileceğinizi hep bileceksiniz.",
  "Jüpiter'in yeri yok. İçine düşerseniz ilk çarptığınız şey havası olur. Saniyede 54 km hızla. "
  "Bu videoda o düşüşü sonuna kadar izleyeceğiz. Yedi saatlik bir düşüş, birkaç saniyelik bir ateş, "
  "ve ardından hiç bitmeyecekmiş gibi görünen bir havaya yavaş yavaş batış. Gerçek bir uzay aracı 1995'te aynı dalışı yaptı; "
  "onun ölçümleriyle kendimizi sınayacağız. Göreceğiniz her sayı hesaplandı ve etiketlendi. Böylece hangisine ne kadar güvenebileceğinizi hep bileceksiniz."),
 [("io_varis_hizi_kms", 54.3, A)], muzik=0.35, sfx=(("riser", 0.0),)),

B("kurallar", "kurallar",
 ("Here are the rules. You start at the distance of the moon Eye-oh, about four hundred and twenty-two thousand kilometres from Jupiter's centre, "
  "or almost six Jupiter radii. You are not in orbit. You are simply held still, and then let go, so you fall straight down. "
  "We ignore the moons, we ignore the Sun, and for now, we ignore Jupiter's spin. "
  "Every number on screen carries a label. Calculated means a closed formula. Simulated means we integrated it step by step. "
  "Rough estimate means the size is right, but not the details. Measured comes from spacecraft and NASA data. "
  "And from literature means we are quoting published science, not our own model.",
  "Here are the rules. You start at the distance of the moon Eye-oh, 421,800 km from Jupiter's centre, "
  "or 5.9 Jupiter radii. You are not in orbit. You are simply held still, and then let go, so you fall straight down. "
  "We ignore the moons, we ignore the Sun, and for now, we ignore Jupiter's spin. "
  "Every number on screen carries a label. Calculated means a closed formula. Simulated means we integrated it step by step. "
  "Rough estimate means the size is right, but not the details. Measured comes from spacecraft and NASA data. "
  "And from literature means we are quoting published science, not our own model."),
 ("Kurallar şöyle. Io uydusunun uzaklığından başlıyorsunuz: Jüpiter'in merkezinden yaklaşık dört yüz yirmi iki bin kilometre, "
  "yani altı Jüpiter yarıçapına yakın. Yörüngede değilsiniz. Yalnızca durgun tutuluyor, sonra bırakılıyorsunuz. Böylece dümdüz aşağı düşüyorsunuz. "
  "Uyduları yok sayıyoruz, Güneş'i yok sayıyoruz ve şimdilik Jüpiter'in dönüşünü de yok sayıyoruz. "
  "Ekrandaki her sayının bir etiketi var. Hesaplandı: kapalı bir formül. Simüle edildi: adım adım sayısal çözüm. "
  "Kaba tahmin: büyüklük doğru, ayrıntılar değil. Ölçüldü: uzay araçları ve NASA verisi. "
  "Literatür ise kendi modelimizi değil, yayımlanmış bilimi aktardığımız anlamına geliyor.",
  "Kurallar şöyle. Io uydusunun uzaklığından başlıyorsunuz: Jüpiter'in merkezinden 421.800 km, "
  "yani 5,9 Jüpiter yarıçapı. Yörüngede değilsiniz. Yalnızca durgun tutuluyor, sonra bırakılıyorsunuz. Böylece dümdüz aşağı düşüyorsunuz. "
  "Uyduları yok sayıyoruz, Güneş'i yok sayıyoruz ve şimdilik Jüpiter'in dönüşünü de yok sayıyoruz. "
  "Ekrandaki her sayının bir etiketi var. Hesaplandı: kapalı bir formül. Simüle edildi: adım adım sayısal çözüm. "
  "Kaba tahmin: büyüklük doğru, ayrıntılar değil. Ölçüldü: uzay araçları ve NASA verisi. "
  "Literatür ise kendi modelimizi değil, yayımlanmış bilimi aktardığımız anlamına geliyor."),
 [("io_uzaklik_km", 421800, O), ("io_uzaklik_R", 5.9, A)], baslik=("The rules", "Kurallar")),

B("buyukluk", "buyukluk",
 ("First, the target. Jupiter's equator is seventy-one thousand five hundred kilometres from its centre, about eleven times Earth's. "
  "But Jupiter spins so fast that it bulges. A day there lasts just nine hours and fifty-five minutes, and the equator moves at twelve point six kilometres per second. "
  "The poles sit about four thousand six hundred kilometres closer to the centre than the equator does. "
  "And notice: that radius is not measured to a surface. It is measured to the height where the air pressure is one bar, "
  "about the pressure at sea level on Earth. That is what we'll call zero altitude in this video.",
  "First, the target. Jupiter's equator is 71,492 km from its centre, about 11 times Earth's. "
  "But Jupiter spins so fast that it bulges. A day there lasts just 9 h 55 min, and the equator moves at 12.6 km/s. "
  "The poles sit about 4,640 km closer to the centre than the equator does. "
  "And notice: that radius is not measured to a surface. It is measured to the height where the air pressure is 1 bar, "
  "about the pressure at sea level on Earth. That is what we'll call zero altitude in this video."),
 ("Önce hedef. Jüpiter'in ekvatoru merkezinden yetmiş bir bin beş yüz kilometre uzakta; Dünya'nınkinin yaklaşık on bir katı. "
  "Ama Jüpiter o kadar hızlı dönüyor ki şişkinleşmiş. Orada bir gün yalnızca dokuz saat elli beş dakika sürüyor ve ekvator saniyede on iki virgül altı kilometre hızla ilerliyor. "
  "Kutuplar, merkeze ekvatordan yaklaşık dört bin altı yüz kilometre daha yakın. "
  "Ve dikkat: bu yarıçap bir yüzeye kadar ölçülmüyor. Hava basıncının bir bar olduğu yüksekliğe kadar ölçülüyor. "
  "Bu da aşağı yukarı Dünya'da deniz seviyesindeki basınç. Bu videoda sıfır yükseklik dediğimiz yer orası.",
  "Önce hedef. Jüpiter'in ekvatoru merkezinden 71.492 km uzakta; Dünya'nınkinin yaklaşık 11 katı. "
  "Ama Jüpiter o kadar hızlı dönüyor ki şişkinleşmiş. Orada bir gün yalnızca 9 sa 55 dk sürüyor ve ekvator saniyede 12,6 km hızla ilerliyor. "
  "Kutuplar, merkeze ekvatordan yaklaşık 4.640 km daha yakın. "
  "Ve dikkat: bu yarıçap bir yüzeye kadar ölçülmüyor. Hava basıncının 1 bar olduğu yüksekliğe kadar ölçülüyor. "
  "Bu da aşağı yukarı Dünya'da deniz seviyesindeki basınç. Bu videoda sıfır yükseklik dediğimiz yer orası."),
 [("ekvator_yaricap_km", 71492, O), ("gun_sa_dk", [9, 55], L), ("ekvator_hizi_kms", 12.6, A), ("basiklik_fark_km", 4638, A)],
 baslik=("The target", "Hedef")),

B("dusus", "dusus",
 ("Now, let go. At first, almost nothing happens. Jupiter's pull is gentle out here, and you drift inward slowly, "
  "like a stone at the very top of its arc. The whole fall takes seven hours and seventeen minutes, and for most of it, you could sleep. "
  "Then the curve bends. With one hour left, you are still a hundred and twenty-eight thousand kilometres above the clouds, "
  "moving at twenty-six kilometres per second. In that final hour alone, your speed doubles. "
  "You arrive at fifty-four point three kilometres per second.",
  "Now, let go. At first, almost nothing happens. Jupiter's pull is gentle out here, and you drift inward slowly, "
  "like a stone at the very top of its arc. The whole fall takes 7 h 17 min, and for most of it, you could sleep. "
  "Then the curve bends. With one hour left, you are still 128,000 km above the clouds, "
  "moving at 26 km/s. In that final hour alone, your speed doubles. "
  "You arrive at 54.3 km/s."),
 ("Şimdi bırakın. İlk başta neredeyse hiçbir şey olmuyor. Jüpiter'in çekimi bu uzaklıkta zayıf; içeri doğru yavaşça süzülüyorsunuz. "
  "Tıpkı yayının en tepesindeki bir taş gibi. Düşüşün tamamı yedi saat on yedi dakika sürüyor ve çoğunda uyuyabilirdiniz. "
  "Sonra eğri bükülüyor. Son bir saat kaldığında hâlâ bulutların yüz yirmi sekiz bin kilometre üstündesiniz "
  "ve saniyede yirmi altı kilometreyle gidiyorsunuz. Yalnızca o son saatte hızınız ikiye katlanıyor. "
  "Saniyede elli dört virgül üç kilometreyle varıyorsunuz.",
  "Şimdi bırakın. İlk başta neredeyse hiçbir şey olmuyor. Jüpiter'in çekimi bu uzaklıkta zayıf; içeri doğru yavaşça süzülüyorsunuz. "
  "Tıpkı yayının en tepesindeki bir taş gibi. Düşüşün tamamı 7 sa 17 dk sürüyor ve çoğunda uyuyabilirdiniz. "
  "Sonra eğri bükülüyor. Son bir saat kaldığında hâlâ bulutların 128.000 km üstündesiniz "
  "ve saniyede 26 km ile gidiyorsunuz. Yalnızca o son saatte hızınız ikiye katlanıyor. "
  "Saniyede 54,3 km ile varıyorsunuz."),
 [("io_dusus_suresi_sa", 7.3, A), ("bir_saat_kala.uzaklik_km", 128000, A), ("bir_saat_kala.hiz_kms", 25.9, A), ("io_varis_hizi_kms", 54.3, A)],
 baslik=("The fall", "Düşüş")),

B("kacis", "kacis",
 ("Why fifty-four? Because of a neat piece of physics. Something that falls from infinitely far away, starting at rest, "
  "hits Jupiter at exactly its escape velocity. That's the speed you would need to leave Jupiter forever, played in reverse. "
  "Our formula gives fifty-nine point five three kilometres per second. NASA's fact sheet lists fifty-nine point five. They agree. "
  "You started much closer, at Eye-oh's distance, so you picked up less energy on the way in: fifty-four point three.",
  "Why 54? Because of a neat piece of physics. Something that falls from infinitely far away, starting at rest, "
  "hits Jupiter at exactly its escape velocity. That's the speed you would need to leave Jupiter forever, played in reverse. "
  "Our formula gives 59.53 km/s. NASA's fact sheet lists 59.5. They agree. "
  "You started much closer, at Eye-oh's distance, so you picked up less energy on the way in: 54.3."),
 ("Neden elli dört? Güzel bir fizik yüzünden. Sonsuz uzaktan, durgun başlayarak düşen bir cisim, "
  "Jüpiter'e tam olarak kaçış hızıyla çarpar. Kaçış hızı, Jüpiter'den sonsuza dek ayrılmak için gereken hızdır; burada tersine oynatılıyor. "
  "Formülümüz saniyede elli dokuz virgül elli üç kilometre veriyor. NASA'nın bilgi sayfasında elli dokuz virgül beş yazıyor. Uyuşuyorlar. "
  "Siz çok daha yakından, Io'nun uzaklığından başladınız. Bu yüzden yolda daha az enerji kazandınız: elli dört virgül üç.",
  "Neden 54? Güzel bir fizik yüzünden. Sonsuz uzaktan, durgun başlayarak düşen bir cisim, "
  "Jüpiter'e tam olarak kaçış hızıyla çarpar. Kaçış hızı, Jüpiter'den sonsuza dek ayrılmak için gereken hızdır; burada tersine oynatılıyor. "
  "Formülümüz saniyede 59,53 km veriyor. NASA'nın bilgi sayfasında 59,5 yazıyor. Uyuşuyorlar. "
  "Siz çok daha yakından, Io'nun uzaklığından başladınız. Bu yüzden yolda daha az enerji kazandınız: 54,3."),
 [("kacis_hizi_kms", 59.53, A), ("io_varis_hizi_kms", 54.3, A)]),
]

bol += [
B("donen", "donen",
 ("There's a catch. Jupiter's air is not standing still. At the equator, it turns with the planet, at twelve point six kilometres per second, sideways. "
  "You fell straight down, with no sideways speed at all. So relative to the air, you come in at a slant, and a little faster: "
  "fifty-five point seven kilometres per second at the equator. Near the poles, where the air barely moves, it is still fifty-four point three. "
  "The strongest winds add at most a hundred and fifty metres per second, too little to matter here. "
  "Galileo did the opposite. It came in moving the same way as the spin, at a shallow angle, and met the air at only about forty-eight kilometres per second. "
  "We couldn't verify its exact entry angle, so we won't quote one.",
  "There's a catch. Jupiter's air is not standing still. At the equator, it turns with the planet, at 12.6 km/s, sideways. "
  "You fell straight down, with no sideways speed at all. So relative to the air, you come in at a slant, and a little faster: "
  "55.7 km/s at the equator. Near the poles, where the air barely moves, it is still 54.3. "
  "The strongest winds add at most 150 m/s, too little to matter here. "
  "Galileo did the opposite. It came in moving the same way as the spin, at a shallow angle, and met the air at only about 48 km/s. "
  "We couldn't verify its exact entry angle, so we won't quote one."),
 ("Bir püf noktası var. Jüpiter'in havası durmuyor. Ekvatorda gezegenle birlikte, yana doğru, saniyede on iki virgül altı kilometre hızla dönüyor. "
  "Siz ise hiç yan hızınız olmadan dümdüz düştünüz. Bu yüzden havaya göre eğik ve biraz daha hızlı giriyorsunuz: "
  "ekvatorda saniyede elli beş virgül yedi kilometre. Havanın neredeyse hiç hareket etmediği kutuplarda ise yine elli dört virgül üç. "
  "En güçlü rüzgârlar en fazla saniyede yüz elli metre ekliyor; burada önemsenmeyecek kadar az. "
  "Galileo tersini yaptı. Dönüşle aynı yönde, sığ bir açıyla girdi ve havayla yalnızca saniyede yaklaşık kırk sekiz kilometrede buluştu. "
  "Tam giriş açısını doğrulayamadık; bu yüzden bir açı vermiyoruz.",
  "Bir püf noktası var. Jüpiter'in havası durmuyor. Ekvatorda gezegenle birlikte, yana doğru, saniyede 12,6 km hızla dönüyor. "
  "Siz ise hiç yan hızınız olmadan dümdüz düştünüz. Bu yüzden havaya göre eğik ve biraz daha hızlı giriyorsunuz: "
  "ekvatorda saniyede 55,7 km. Havanın neredeyse hiç hareket etmediği kutuplarda ise yine 54,3. "
  "En güçlü rüzgârlar en fazla saniyede 150 m ekliyor; burada önemsenmeyecek kadar az. "
  "Galileo tersini yaptı. Dönüşle aynı yönde, sığ bir açıyla girdi ve havayla yalnızca saniyede yaklaşık 48 km'de buluştu. "
  "Tam giriş açısını doğrulayamadık; bu yüzden bir açı vermiyoruz."),
 [("ekvator_hizi_kms", 12.6, A), ("bagil_giris_kms.ekvator", 55.7, A), ("bagil_giris_kms.kutup", 54.3, A),
  ("ruzgar_ms", 150, O), ("galileo_giris_kms", 48, O)], baslik=("A spinning sky", "Dönen gökyüzü")),

B("giris", "giris",
 ("About a hundred kilometres above the one-bar level, the air begins to push back. It is still far thinner than the air you are breathing now, "
  "but at fifty-four kilometres per second, every cubic metre hits like a hammer. "
  "The peak deceleration is roughly two thousand g. That's a rough estimate from a classic re-entry formula, and our step-by-step simulation agrees with it. "
  "Here is the strange part. The peak does not depend on your mass. A heavier object simply reaches it deeper down, where the air is thicker. "
  "At the same speed and angle, a person and a probe feel the same peak.",
  "About 100 km above the 1-bar level, the air begins to push back. It is still far thinner than the air you are breathing now, "
  "but at 54 km/s, every cubic metre hits like a hammer. "
  "The peak deceleration is roughly 2,000 g. That's a rough estimate from a classic re-entry formula, and our step-by-step simulation agrees with it. "
  "Here is the strange part. The peak does not depend on your mass. A heavier object simply reaches it deeper down, where the air is thicker. "
  "At the same speed and angle, a person and a probe feel the same peak."),
 ("Bir bar düzeyinin yaklaşık yüz kilometre üstünde hava karşı koymaya başlıyor. Hâlâ şu an soluduğunuz havadan çok daha seyrek. "
  "Ama saniyede elli dört kilometrede her metreküp hava bir çekiç gibi vuruyor. "
  "En yüksek yavaşlama kabaca iki bin gé. Bu, klasik bir atmosfere giriş formülünden kaba bir tahmin; adım adım simülasyonumuz da aynı sonucu veriyor. "
  "İşin tuhafı şu: bu tepe değer kütlenize bağlı değil. Daha ağır bir cisim ona yalnızca daha derinde, havanın daha yoğun olduğu yerde ulaşıyor. "
  "Aynı hız ve açıda bir insan da bir sonda da aynı tepe değeri yaşar.",
  "1 bar düzeyinin yaklaşık 100 km üstünde hava karşı koymaya başlıyor. Hâlâ şu an soluduğunuz havadan çok daha seyrek. "
  "Ama saniyede 54 km'de her metreküp hava bir çekiç gibi vuruyor. "
  "En yüksek yavaşlama kabaca 2.000 g. Bu, klasik bir atmosfere giriş formülünden kaba bir tahmin; adım adım simülasyonumuz da aynı sonucu veriyor. "
  "İşin tuhafı şu: bu tepe değer kütlenize bağlı değil. Daha ağır bir cisim ona yalnızca daha derinde, havanın daha yoğun olduğu yerde ulaşıyor. "
  "Aynı hız ve açıda bir insan da bir sonda da aynı tepe değeri yaşar."),
 [("giris_sayisal.tepe_yukseklik_km", 102, K), ("tepe_g_dikey", 2040, K), ("giris_sayisal.tepe_g", 2060, S)],
 baslik=("The wall of air", "Hava duvarı"), sfx=(("impact", 0.2),)),

B("sure", "sure",
 ("How long does it last? Our simulation says you spend about fifteen and a half seconds above ten g. "
  "In those seconds, you lose almost all of your speed. By the end of them, you are moving at less than one kilometre per second. "
  "And straight down is the harshest way in. At a shallow angle, the way spacecraft enter, the peak drops to roughly three hundred g. "
  "The braking is gentler, but it lasts longer, and so does the heating.",
  "How long does it last? Our simulation says you spend about 15.7 s above 10 g. "
  "In those seconds, you lose almost all of your speed. By the end of them, you are moving at less than 1 km/s. "
  "And straight down is the harshest way in. At a shallow angle, the way spacecraft enter, the peak drops to roughly 300 g. "
  "The braking is gentler, but it lasts longer, and so does the heating."),
 ("Ne kadar sürüyor? Simülasyonumuza göre on gé'nin üstünde yaklaşık on beş buçuk saniye geçiriyorsunuz. "
  "O saniyelerde hızınızın neredeyse tamamını kaybediyorsunuz. Sonunda saniyede bir kilometreden daha yavaş gidiyorsunuz. "
  "Dümdüz aşağı girmek de en sert yol. Uzay araçlarının yaptığı gibi sığ bir açıyla girilirse tepe değer kabaca üç yüz gé'ye iner. "
  "Frenleme daha yumuşak olur ama daha uzun sürer; ısınma da öyle.",
  "Ne kadar sürüyor? Simülasyonumuza göre 10 g'nin üstünde yaklaşık 15,7 sn geçiriyorsunuz. "
  "O saniyelerde hızınızın neredeyse tamamını kaybediyorsunuz. Sonunda saniyede 1 km'den daha yavaş gidiyorsunuz. "
  "Dümdüz aşağı girmek de en sert yol. Uzay araçlarının yaptığı gibi sığ bir açıyla girilirse tepe değer kabaca 300 g'ye iner. "
  "Frenleme daha yumuşak olur ama daha uzun sürer; ısınma da öyle."),
 [("giris_sayisal.10g_ustu_sure_sn", 15.7, S), ("tepe_g_8_5_derece", 300, K)]),

B("enerji", "enerji",
 ("Now, the energy. At fifty-four kilometres per second, every kilogram of you carries one point four seven billion joules. "
  "That is about three hundred and fifty times the energy in a kilogram of TNT. For a seventy-kilogram person, it adds up to twenty-five tonnes of TNT. "
  "To boil a body away, you would heat it to a hundred degrees, then turn it all to steam. Your energy of motion is nearly six hundred times that. "
  "Not all of it goes into you. Most of it heats the air around you. But even a small share is far more than enough. "
  "You do not land. You become a meteor, a streak of light in Jupiter's sky.",
  "Now, the energy. At 54 km/s, every kilogram of you carries 1.47 billion joules. "
  "That is about 352 times the energy in a kilogram of TNT. For a 70 kg person, it adds up to 25 tonnes of TNT. "
  "To boil a body away, you would heat it to 100 °C, then turn it all to steam. Your energy of motion is nearly 600 times that (584×). "
  "Not all of it goes into you. Most of it heats the air around you. But even a small share is far more than enough. "
  "You do not land. You become a meteor, a streak of light in Jupiter's sky."),
 ("Şimdi enerji. Saniyede elli dört kilometrede vücudunuzun her kilogramı bir virgül dört yedi milyar jul taşıyor. "
  "Bu, bir kilogram TNT'deki enerjinin yaklaşık üç yüz elli katı. Yetmiş kiloluk bir insan için toplam yirmi beş ton TNT ediyor. "
  "Bir bedeni buharlaştırmak için önce yüz dereceye ısıtmak, sonra tamamını buhara çevirmek gerekir. Hareket enerjiniz bunun yaklaşık altı yüz katı. "
  "Bunun hepsi size gitmiyor; çoğu çevrenizdeki havayı ısıtıyor. Ama küçük bir payı bile fazlasıyla yetiyor. "
  "Yere inmiyorsunuz. Jüpiter'in göğünde bir ışık çizgisine, bir göktaşına dönüşüyorsunuz.",
  "Şimdi enerji. Saniyede 54 km'de vücudunuzun her kilogramı 1,47 milyar jul taşıyor. "
  "Bu, bir kilogram TNT'deki enerjinin yaklaşık 352 katı. 70 kg'lık bir insan için toplam 25 ton TNT ediyor. "
  "Bir bedeni buharlaştırmak için önce 100 °C'ye ısıtmak, sonra tamamını buhara çevirmek gerekir. Hareket enerjiniz bunun yaklaşık 600 katı (584×). "
  "Bunun hepsi size gitmiyor; çoğu çevrenizdeki havayı ısıtıyor. Ama küçük bir payı bile fazlasıyla yetiyor. "
  "Yere inmiyorsunuz. Jüpiter'in göğünde bir ışık çizgisine, bir göktaşına dönüşüyorsunuz."),
 [("kinetik_enerji_GJ_kg", 1.47, A), ("tnt_kat", 352, A), ("insan_tnt_ton", 25, A), ("buharlasma_kat", 584, A)],
 baslik=("Energy", "Enerji")),

B("galileo", "galileo",
 ("We know this isn't just theory, because it has been done. On the seventh of December, 1995, NASA's Galileo probe, "
  "a cone of three hundred and thirty-nine kilograms, plunged into Jupiter at about forty-eight kilometres per second. "
  "Its heat shield was built for exactly this moment. At the front, it started fourteen point six centimetres thick. "
  "When the fire was over, five point one centimetres were left. The rest had burned away, and carried the heat off with it. "
  "That's how this kind of shield works. It is destroyed slowly, on purpose, so that what's behind it survives.",
  "We know this isn't just theory, because it has been done. On 7 December 1995, NASA's Galileo probe, "
  "a cone of 339 kg, plunged into Jupiter at about 48 km/s. "
  "Its heat shield was built for exactly this moment. At the front, it started 14.6 cm thick. "
  "When the fire was over, 5.1 cm were left. The rest had burned away, and carried the heat off with it. "
  "That's how this kind of shield works. It is destroyed slowly, on purpose, so that what's behind it survives."),
 ("Bunun yalnızca kuram olmadığını biliyoruz, çünkü yapıldı. Yedi Aralık bin dokuz yüz doksan beşte NASA'nın Galileo sondası, "
  "üç yüz otuz dokuz kilogramlık bir koni, Jüpiter'e saniyede yaklaşık kırk sekiz kilometreyle daldı. "
  "Isı kalkanı tam bu an için yapılmıştı. Ön kısmı on dört virgül altı santimetre kalınlığında başladı. "
  "Ateş bittiğinde geriye beş virgül bir santimetre kalmıştı. Gerisi yanıp gitmiş, ısıyı da beraberinde götürmüştü. "
  "Bu tür kalkanlar böyle çalışır: arkasındakini korumak için bilerek, yavaş yavaş yok olur.",
  "Bunun yalnızca kuram olmadığını biliyoruz, çünkü yapıldı. 7 Aralık 1995'te NASA'nın Galileo sondası, "
  "339 kg'lık bir koni, Jüpiter'e saniyede yaklaşık 48 km ile daldı. "
  "Isı kalkanı tam bu an için yapılmıştı. Ön kısmı 14,6 cm kalınlığında başladı. "
  "Ateş bittiğinde geriye 5,1 cm kalmıştı. Gerisi yanıp gitmiş, ısıyı da beraberinde götürmüştü. "
  "Bu tür kalkanlar böyle çalışır: arkasındakini korumak için bilerek, yavaş yavaş yok olur."),
 [("galileo_kutle_kg", 339, O), ("galileo_giris_kms", 48, O), ("galileo_kalkan_cm", [14.6, 5.1], O)],
 baslik=("Galileo", "Galileo")),

B("bulut", "bulut",
 ("Then the probe opened its parachute and drifted down into the clouds. What would you find there? "
  "At the one-bar level, it is a hundred and sixty-five kelvin. That's minus a hundred and eight degrees Celsius. "
  "The air is almost ninety percent hydrogen, and most of the rest is helium. Its density is about zero point one six kilograms per cubic metre. "
  "Above you, the air gets colder still, up to the tropopause, about fifty kilometres higher, at around a hundred and ten kelvin. "
  "Below you, it only gets warmer. And near the equator, winds reach up to a hundred and fifty metres per second.",
  "Then the probe opened its parachute and drifted down into the clouds. What would you find there? "
  "At the 1-bar level, it is 165 K. That's −108 °C. "
  "The air is 89.8% hydrogen, and most of the rest is helium. Its density is about 0.16 kg/m³. "
  "Above you, the air gets colder still, up to the tropopause, about 50 km higher, at around 110 K. "
  "Below you, it only gets warmer. And near the equator, winds reach up to 150 m/s."),
 ("Sonra sonda paraşütünü açtı ve bulutların içine süzüldü. Orada ne bulurdunuz? "
  "Bir bar düzeyinde sıcaklık yüz altmış beş kelvin. Yani eksi yüz sekiz santigrat derece. "
  "Havanın yüzde doksana yakını hidrojen, geri kalanın çoğu helyum. Yoğunluğu metreküpte yaklaşık sıfır virgül on altı kilogram. "
  "Yukarınızda hava daha da soğuyor. Yaklaşık elli kilometre yukarıdaki tropopozda yüz on kelvin kadar. "
  "Aşağınızda ise yalnızca ısınıyor. Ekvator yakınında rüzgârlar saniyede yüz elli metreye kadar çıkıyor.",
  "Sonra sonda paraşütünü açtı ve bulutların içine süzüldü. Orada ne bulurdunuz? "
  "1 bar düzeyinde sıcaklık 165 K. Yani −108 °C. "
  "Havanın %89,8'i hidrojen, geri kalanın çoğu helyum. Yoğunluğu metreküpte yaklaşık 0,16 kg. "
  "Yukarınızda hava daha da soğuyor. Yaklaşık 50 km yukarıdaki tropopozda 110 K kadar. "
  "Aşağınızda ise yalnızca ısınıyor. Ekvator yakınında rüzgârlar saniyede 150 m'ye kadar çıkıyor."),
 [("T_1bar_K", 165, O), ("H2_yuzde", 89.8, O), ("rho_1bar", 0.162, A), ("tropopoz.km", 50, L), ("tropopoz.K", 110, L), ("ruzgar_ms", 150, O)],
 baslik=("Inside the clouds", "Bulutların içi"), muzik=0.28),

B("limit", "limit",
 ("Now imagine you had somehow survived the fire. That is a very big if. Near the one-bar level, you'd fall at about a hundred and seventy metres per second. "
  "But the air thickens quickly. At five bar, your top speed drops to about a hundred metres per second. At twenty-two bar, to fifty-seven. "
  "Sinking from one bar down to twenty-two takes about twenty-six minutes. "
  "We don't know your body's drag exactly, so we tested it. Change it by half in either direction, and the answer becomes eighteen to thirty-two minutes. "
  "Galileo, under its parachute, kept sending data for almost an hour.",
  "Now imagine you had somehow survived the fire. That is a very big if. Near the 1-bar level, you'd fall at about 169 m/s. "
  "But the air thickens quickly. At 5 bar, your top speed drops to about 96 m/s. At 22 bar, to 57. "
  "Sinking from 1 bar down to 22 takes about 26 minutes. "
  "We don't know your body's drag exactly, so we tested it. Change it by half in either direction, and the answer becomes 18 to 32 minutes. "
  "Galileo, under its parachute, kept sending data for almost an hour."),
 ("Şimdi bir şekilde o ateşten sağ çıktığınızı düşünün. Bu çok büyük bir varsayım. Bir bar düzeyi yakınında saniyede yaklaşık yüz yetmiş metreyle düşerdiniz. "
  "Ama hava hızla yoğunlaşıyor. Beş barda en yüksek hızınız saniyede yaklaşık yüz metreye iniyor. Yirmi iki barda elli yediye. "
  "Bir bardan yirmi iki bara batmak yaklaşık yirmi altı dakika sürüyor. "
  "Bedeninizin hava direncini tam bilmiyoruz; bu yüzden test ettik. Onu iki yönde de yarı yarıya değiştirirseniz sonuç on sekiz ile otuz iki dakika arası oluyor. "
  "Galileo paraşütünün altında neredeyse bir saat boyunca veri göndermeyi sürdürdü.",
  "Şimdi bir şekilde o ateşten sağ çıktığınızı düşünün. Bu çok büyük bir varsayım. 1 bar düzeyi yakınında saniyede yaklaşık 169 m ile düşerdiniz. "
  "Ama hava hızla yoğunlaşıyor. 5 barda en yüksek hızınız saniyede yaklaşık 96 m'ye iniyor. 22 barda 57'ye. "
  "1 bardan 22 bara batmak yaklaşık 26 dakika sürüyor. "
  "Bedeninizin hava direncini tam bilmiyoruz; bu yüzden test ettik. Onu iki yönde de yarı yarıya değiştirirseniz sonuç 18 ile 32 dakika arası oluyor. "
  "Galileo paraşütünün altında neredeyse bir saat boyunca veri göndermeyi sürdürdü."),
 [("limit_hiz_ms.1bar", 169, A), ("limit_hiz_ms.5bar", 96, A), ("limit_hiz_ms.22bar", 57, A), ("inis_1_22bar_dk", 26.1, S)],
 baslik=("Sinking", "Batış"), muzik=0.28),

B("isinma", "derin",
 ("As you sink, the air is squeezed, and squeezed air gets hot. Galileo found that, from about four tenths of a bar down to twenty-four bar, "
  "the deep air follows a simple rule called a dry adiabat. Using that rule, the temperature passes the boiling point of water "
  "at about fifteen bar, roughly a hundred and thirteen kilometres down. By twenty-two bar, it is around four hundred and ten kelvin, "
  "about a hundred and forty degrees Celsius. That is our rough estimate. "
  "We couldn't find the probe's measured temperature at that depth in an open source, so we are not quoting one.",
  "As you sink, the air is squeezed, and squeezed air gets hot. Galileo found that, from 0.41 bar down to 24 bar, "
  "the deep air follows a simple rule called a dry adiabat. Using that rule, the temperature passes the boiling point of water "
  "at about 15.4 bar, roughly 113 km down. By 22 bar, it is around 410 K, "
  "about 140 °C. That is our rough estimate. "
  "We couldn't find the probe's measured temperature at that depth in an open source, so we are not quoting one."),
 ("Battıkça hava sıkışıyor ve sıkışan hava ısınıyor. Galileo, barın yaklaşık onda dördünden yirmi dört bara kadar "
  "derin havanın kuru adyabat denen basit bir kurala uyduğunu buldu. Bu kuralla sıcaklık, suyun kaynama noktasını "
  "yaklaşık on beş barda, yani kabaca yüz on üç kilometre derinde geçiyor. Yirmi iki barda dört yüz on kelvin civarında; "
  "yaklaşık yüz kırk santigrat derece. Bu bizim kaba tahminimiz. "
  "Sondanın o derinlikte ölçtüğü sıcaklığı açık bir kaynakta bulamadık; bu yüzden bir ölçüm değeri vermiyoruz.",
  "Battıkça hava sıkışıyor ve sıkışan hava ısınıyor. Galileo, 0,41 bardan 24 bara kadar "
  "derin havanın kuru adyabat denen basit bir kurala uyduğunu buldu. Bu kuralla sıcaklık, suyun kaynama noktasını "
  "yaklaşık 15,4 barda, yani kabaca 113 km derinde geçiyor. 22 barda 410 K civarında; "
  "yaklaşık 140 °C. Bu bizim kaba tahminimiz. "
  "Sondanın o derinlikte ölçtüğü sıcaklığı açık bir kaynakta bulamadık; bu yüzden bir ölçüm değeri vermiyoruz."),
 [("P_100C_bar", 15.4, K), ("derinlik_100C_km", 113, K), ("T_22bar_K", 410, K), ("T_22bar_C", 140, K)],
 baslik=("Heat", "Isınma")),

B("sessiz", "sessiz",
 ("Galileo's last signal came from twenty-two bar, a hundred and thirty-two kilometres below the one-bar level. "
  "Our simple model puts twenty-two bar at a hundred and thirty-six kilometres. That's within three percent of the measurement, "
  "a good sign that the rule we're using is close to reality, at least that far down. "
  "Then the signal stopped. The probe never hit a floor. It just kept sinking, into air that kept getting thicker and hotter.",
  "Galileo's last signal came from 22 bar, 132 km below the 1-bar level. "
  "Our simple model puts 22 bar at 136 km. That's within 3% of the measurement, "
  "a good sign that the rule we're using is close to reality, at least that far down. "
  "Then the signal stopped. The probe never hit a floor. It just kept sinking, into air that kept getting thicker and hotter."),
 ("Galileo'nun son sinyali yirmi iki bardan, bir bar düzeyinin yüz otuz iki kilometre altından geldi. "
  "Basit modelimiz yirmi iki barı yüz otuz altı kilometreye koyuyor. Bu, ölçümün yüzde üçü içinde. "
  "Kullandığımız kuralın, en azından o derinliğe kadar, gerçeğe yakın olduğunun iyi bir işareti. "
  "Sonra sinyal kesildi. Sonda hiçbir zemine çarpmadı. Giderek yoğunlaşan ve ısınan havanın içinde batmaya devam etti.",
  "Galileo'nun son sinyali 22 bardan, 1 bar düzeyinin 132 km altından geldi. "
  "Basit modelimiz 22 barı 136 km'ye koyuyor. Bu, ölçümün %3'ü içinde. "
  "Kullandığımız kuralın, en azından o derinliğe kadar, gerçeğe yakın olduğunun iyi bir işareti. "
  "Sonra sinyal kesildi. Sonda hiçbir zemine çarpmadı. Giderek yoğunlaşan ve ısınan havanın içinde batmaya devam etti."),
 [("sonda_derinlik_km", 132, O), ("derinlik_22bar_km", 136, A)], baslik=("Silence", "Sessizlik"), muzik=0.25),

B("yuzey", "superkritik",
 ("So where is the surface? There isn't one. On Earth, the ocean has a sharp top: liquid below, gas above. "
  "But hydrogen that is warmer than thirty-three kelvin and under more than thirteen bar becomes a supercritical fluid. "
  "It is neither a gas nor a liquid. In our model, the thirteen-bar level lies about a hundred and three kilometres down, "
  "and the temperature there is around three hundred and fifty kelvin, ten times warmer than that threshold. "
  "So the air just gets thicker and thicker, smoothly, until it behaves more like an ocean, "
  "without ever crossing a boundary you could stand on, or splash into.",
  "So where is the surface? There isn't one. On Earth, the ocean has a sharp top: liquid below, gas above. "
  "But hydrogen that is warmer than 33 K and under more than 13 bar becomes a supercritical fluid. "
  "It is neither a gas nor a liquid. In our model, the 13-bar level lies about 103 km down, "
  "and the temperature there is around 350 K, ten times warmer than that threshold. "
  "So the air just gets thicker and thicker, smoothly, until it behaves more like an ocean, "
  "without ever crossing a boundary you could stand on, or splash into."),
 ("Peki yüzey nerede? Yok. Dünya'da okyanusun keskin bir üst sınırı var: altta sıvı, üstte gaz. "
  "Ama otuz üç kelvinden sıcak ve on üç bardan yüksek basınç altındaki hidrojen, süperkritik bir akışkana dönüşür. "
  "Ne gazdır ne sıvı. Modelimizde on üç bar düzeyi yaklaşık yüz üç kilometre derinde "
  "ve oradaki sıcaklık üç yüz elli kelvin civarında; o eşiğin on katı. "
  "Bu yüzden hava, üzerinde durabileceğiniz ya da içine dalabileceğiniz hiçbir sınırı geçmeden, "
  "kesintisizce koyulaşıp sonunda bir okyanus gibi davranmaya başlar.",
  "Peki yüzey nerede? Yok. Dünya'da okyanusun keskin bir üst sınırı var: altta sıvı, üstte gaz. "
  "Ama 33 K'den sıcak ve 13 bardan yüksek basınç altındaki hidrojen, süperkritik bir akışkana dönüşür. "
  "Ne gazdır ne sıvı. Modelimizde 13 bar düzeyi yaklaşık 103 km derinde "
  "ve oradaki sıcaklık 350 K civarında; o eşiğin on katı. "
  "Bu yüzden hava, üzerinde durabileceğiniz ya da içine dalabileceğiniz hiçbir sınırı geçmeden, "
  "kesintisizce koyulaşıp sonunda bir okyanus gibi davranmaya başlar."),
 [("superkritik.K", 33, L), ("superkritik.bar", 13, L), ("derinlik_13bar_km", 103, K), ("T_13bar_K", 350, K)],
 baslik=("No surface", "Yüzey yok")),

B("derin2", "ic",
 ("Deeper still, more than ten thousand kilometres down, the pressure is so great that hydrogen becomes a metal. "
  "That's about a seventh of the way to the centre. We stop our own calculations long before this. "
  "We don't have a verified model of Jupiter's deep interior, so we won't put numbers on the temperatures or pressures down there. "
  "What we can say, quoting the literature, is that the hydrogen keeps changing as you go down, and that nowhere along the way is there a clear floor.",
  "Deeper still, more than 10,000 km down, the pressure is so great that hydrogen becomes a metal. "
  "That's about a seventh of the way to the centre (0.14 R). We stop our own calculations long before this. "
  "We don't have a verified model of Jupiter's deep interior, so we won't put numbers on the temperatures or pressures down there. "
  "What we can say, quoting the literature, is that the hydrogen keeps changing as you go down, and that nowhere along the way is there a clear floor."),
 ("Daha da derinde, on bin kilometreden fazla aşağıda, basınç o kadar büyük ki hidrojen bir metale dönüşüyor. "
  "Bu, merkeze giden yolun yaklaşık yedide biri. Kendi hesaplarımızı bundan çok önce bırakıyoruz. "
  "Jüpiter'in derin iç yapısı için doğrulanmış bir modelimiz yok; bu yüzden oradaki sıcaklık ve basınçlara sayı vermiyoruz. "
  "Literatüre dayanarak söyleyebileceğimiz şu: hidrojen aşağı indikçe değişmeye devam ediyor ve yol boyunca hiçbir yerde belirgin bir zemin yok.",
  "Daha da derinde, 10.000 km'den fazla aşağıda, basınç o kadar büyük ki hidrojen bir metale dönüşüyor. "
  "Bu, merkeze giden yolun yaklaşık yedide biri (0,14 R). Kendi hesaplarımızı bundan çok önce bırakıyoruz. "
  "Jüpiter'in derin iç yapısı için doğrulanmış bir modelimiz yok; bu yüzden oradaki sıcaklık ve basınçlara sayı vermiyoruz. "
  "Literatüre dayanarak söyleyebileceğimiz şu: hidrojen aşağı indikçe değişmeye devam ediyor ve yol boyunca hiçbir yerde belirgin bir zemin yok."),
 [("metalik_H_km", 10000, L), ("metalik_H_yaricap_orani", 0.14, A)], baslik=("Deeper", "Daha derin")),

B("agirlik", "agirlik",
 ("One more strange fact. Suppose you could somehow stand still at the one-bar level. If you weigh seventy kilograms on Earth, "
  "a bathroom scale would read a hundred and sixty-five at the equator, and a hundred and ninety-three at the poles. "
  "Two things make the difference. The poles are closer to Jupiter's centre, so gravity pulls harder there. "
  "And at the equator, the fast spin flings you slightly outward. "
  "NASA lists both values: twenty-three point one metres per second squared at the equator, and twenty-seven point zero at the poles.",
  "One more strange fact. Suppose you could somehow stand still at the 1-bar level. If you weigh 70 kg on Earth, "
  "a bathroom scale would read 165 kg at the equator, and 193 kg at the poles. "
  "Two things make the difference. The poles are closer to Jupiter's centre, so gravity pulls harder there. "
  "And at the equator, the fast spin flings you slightly outward. "
  "NASA lists both values: 23.12 m/s² at the equator, and 27.01 m/s² at the poles."),
 ("Bir tuhaf bilgi daha. Bir şekilde bir bar düzeyinde kıpırdamadan durabildiğinizi varsayalım. Dünya'da yetmiş kilo geliyorsanız, "
  "bir banyo tartısı ekvatorda yüz altmış beş, kutuplarda yüz doksan üç gösterirdi. "
  "Farkı iki şey yaratıyor. Kutuplar Jüpiter'in merkezine daha yakın; bu yüzden çekim orada daha güçlü. "
  "Ekvatorda ise hızlı dönüş sizi biraz dışarı doğru savuruyor. "
  "NASA iki değeri de veriyor: ekvatorda saniye kare başına yirmi üç virgül bir metre, kutuplarda yirmi yedi virgül sıfır.",
  "Bir tuhaf bilgi daha. Bir şekilde 1 bar düzeyinde kıpırdamadan durabildiğinizi varsayalım. Dünya'da 70 kg geliyorsanız, "
  "bir banyo tartısı ekvatorda 165 kg, kutuplarda 193 kg gösterirdi. "
  "Farkı iki şey yaratıyor. Kutuplar Jüpiter'in merkezine daha yakın; bu yüzden çekim orada daha güçlü. "
  "Ekvatorda ise hızlı dönüş sizi biraz dışarı doğru savuruyor. "
  "NASA iki değeri de veriyor: ekvatorda 23,12 m/s², kutuplarda 27,01 m/s²."),
 [("agirlik_kg_70.ekvator", 165, A), ("agirlik_kg_70.kutup", 193, A), ("g_ekvator_ms2", 23.12, O), ("g_kutup_ms2", 27.01, O)],
 baslik=("Your weight", "Ağırlığınız")),

B("modellenmeyen", "liste",
 ("Here is what we did not model. We didn't calculate how a body, or a heat shield, wears away. "
  "We didn't model the glowing plasma around you, or the light and heat it gives off. We didn't model the biology in any detail. "
  "Jupiter's powerful radiation belts are left out too, even though they would be a serious danger long before you reached the clouds. "
  "And below twenty-two bar, where no probe has measured, we don't extend our temperature curve. Where we had no data, we said so.",
  "Here is what we did not model. We didn't calculate how a body, or a heat shield, wears away. "
  "We didn't model the glowing plasma around you, or the light and heat it gives off. We didn't model the biology in any detail. "
  "Jupiter's powerful radiation belts are left out too, even though they would be a serious danger long before you reached the clouds. "
  "And below 22 bar, where no probe has measured, we don't extend our temperature curve. Where we had no data, we said so."),
 ("Modellemediklerimiz şunlar. Bir bedenin ya da ısı kalkanının nasıl aşındığını hesaplamadık. "
  "Çevrenizde parlayan plazmayı ve onun yaydığı ışığı ve ısıyı modellemedik. Biyolojiyi ayrıntılı olarak modellemedik. "
  "Jüpiter'in güçlü ışınım kuşaklarını da dışarıda bıraktık; oysa bulutlara varmadan çok önce ciddi bir tehlike olurlardı. "
  "Ve hiçbir sondanın ölçmediği yirmi iki barın altına sıcaklık eğrimizi uzatmıyoruz. Verimiz olmayan yerde bunu açıkça söyledik.",
  "Modellemediklerimiz şunlar. Bir bedenin ya da ısı kalkanının nasıl aşındığını hesaplamadık. "
  "Çevrenizde parlayan plazmayı ve onun yaydığı ışığı ve ısıyı modellemedik. Biyolojiyi ayrıntılı olarak modellemedik. "
  "Jüpiter'in güçlü ışınım kuşaklarını da dışarıda bıraktık; oysa bulutlara varmadan çok önce ciddi bir tehlike olurlardı. "
  "Ve hiçbir sondanın ölçmediği 22 barın altına sıcaklık eğrimizi uzatmıyoruz. Verimiz olmayan yerde bunu açıkça söyledik."),
 [], baslik=("What we didn't model", "Modellemediklerimiz"), muzik=0.25),

B("nasil", "nasil",
 ("How did we check ourselves? We wrote twenty-two automatic tests. Our escape velocity matches NASA's within a tenth of a percent. "
  "The orbit of Eye-oh, worked out from Jupiter's mass alone, matches its real period of one point seven seven days. "
  "Our air density at one bar matches NASA's value. And our depth for twenty-two bar lands within three percent of Galileo's measurement. "
  "The full list of checks and sources is in the description.",
  "How did we check ourselves? We wrote 22 automatic tests. Our escape velocity matches NASA's within 0.1%. "
  "The orbit of Eye-oh, worked out from Jupiter's mass alone, matches its real period of 1.769 days. "
  "Our air density at 1 bar matches NASA's value. And our depth for 22 bar lands within 3% of Galileo's measurement. "
  "The full list of checks and sources is in the description."),
 ("Kendimizi nasıl sınadık? Yirmi iki otomatik test yazdık. Kaçış hızımız NASA'nınkiyle binde bir içinde uyuşuyor. "
  "Yalnızca Jüpiter'in kütlesinden hesaplanan Io yörüngesi, gerçek dönemi olan bir virgül yetmiş yedi günle örtüşüyor. "
  "Bir bardaki hava yoğunluğumuz NASA'nın değeriyle uyuşuyor. Yirmi iki bar derinliğimiz de Galileo ölçümünün yüzde üçü içinde. "
  "Testlerin ve kaynakların tam listesi açıklamada.",
  "Kendimizi nasıl sınadık? 22 otomatik test yazdık. Kaçış hızımız NASA'nınkiyle binde bir içinde uyuşuyor. "
  "Yalnızca Jüpiter'in kütlesinden hesaplanan Io yörüngesi, gerçek dönemi olan 1,769 günle örtüşüyor. "
  "1 bardaki hava yoğunluğumuz NASA'nın değeriyle uyuşuyor. 22 bar derinliğimiz de Galileo ölçümünün %3'ü içinde. "
  "Testlerin ve kaynakların tam listesi açıklamada."),
 [("io_donem_gun", 1.769, O), ("kacis_hizi_kms", 59.53, A), ("rho_1bar", 0.162, A), ("derinlik_22bar_km", 136, A)],
 baslik=("How we checked", "Nasıl sınadık")),

B("kapanis", "kapanis",
 ("So, what if you fell into Jupiter? You would fall for seven hours, burn for a few seconds, and then sink, and sink, "
  "through air that turns slowly into something like an ocean. You would never land. Jupiter does not have a floor.",
  "So, what if you fell into Jupiter? You would fall for seven hours, burn for a few seconds, and then sink, and sink, "
  "through air that turns slowly into something like an ocean. You would never land. Jupiter does not have a floor."),
 ("Peki Jüpiter'e düşseydiniz ne olurdu? Yedi saat düşer, birkaç saniye yanar, sonra yavaş yavaş bir okyanusa dönüşen "
  "bir havanın içinde batar da batardınız. Hiç yere inmezdiniz. Jüpiter'in tabanı yok.",
  "Peki Jüpiter'e düşseydiniz ne olurdu? Yedi saat düşer, birkaç saniye yanar, sonra yavaş yavaş bir okyanusa dönüşen "
  "bir havanın içinde batar da batardınız. Hiç yere inmezdiniz. Jüpiter'in tabanı yok."),
 [("io_dusus_suresi_sa", 7.3, A)], muzik=0.4, sfx=()),
]


# --- Ekler (süre hedefi 14–16 dk; EN ≈ 149 sözcük/dk @ hız 0,85) ---
def bul(id): return next(b for b in bol if b["id"] == id)
def ek(id, sonra, en, tr, iddia=()):
    """`sonra` cümlesinin (dört metinde de aynı başlangıçla aranır) arkasına ekler; None ise sona ekler."""
    b = bul(id)
    for dil, m in (("en", en), ("tr", tr)):
        ses, alt = m if isinstance(m, tuple) else (m, m)
        for alan, yeni in (("ses", ses), ("altyazi", alt.replace("Eye-oh", "Io"))):
            t = b[dil][alan]
            if sonra is None: b[dil][alan] = t + " " + yeni
            else:
                k = sonra[dil]; k = (k if isinstance(k, str) else k[0 if alan == "ses" else 1])
                i = t.index(k) + len(k); b[dil][alan] = t[:i] + " " + yeni + t[i:]
    b["iddialar"] += [dict(anahtar=a, deger=d, sinif=c) for a, d, c in iddia]
    return b

ek("kurallar", dict(en="You are not in orbit.", tr="Yörüngede değilsiniz."),
   ("Anything orbiting out there moves sideways at about seventeen kilometres per second. You have none of that speed.",
    "Anything orbiting out there moves sideways at about 17.3 km/s. You have none of that speed."),
   ("Orada yörüngede dolanan her şey yana doğru saniyede yaklaşık on yedi kilometreyle gider. Sizde bu hızın hiçbiri yok.",
    "Orada yörüngede dolanan her şey yana doğru saniyede yaklaşık 17,3 km ile gider. Sizde bu hızın hiçbiri yok."),
   [("io_yorunge_hizi_kms", 17.3, A)])
ek("sessiz", dict(en="at least that far down.", tr="iyi bir işareti."),
   ("Twenty-two bar, by the way, is the pressure you would feel about two hundred and ten metres under water on Earth.",
    "22 bar, by the way, is the pressure you would feel about 210 m under water on Earth."),
   ("Bu arada yirmi iki bar, Dünya'da suyun yaklaşık iki yüz on metre altında hissedeceğiniz basınç.",
    "Bu arada 22 bar, Dünya'da suyun yaklaşık 210 m altında hissedeceğiniz basınç."),
   [("su_derinligi_22bar_m", 210, A)])
# Manzara bölümü: düşüşten hemen sonra
man = B("manzara", "manzara",
 ("What would you see? At the start, Jupiter already looks huge. It spans almost twenty degrees of your sky, "
  "nearly forty times wider than the full Moon looks from Earth. For hours, it swells only slowly. "
  "With one hour left, it is forty-two degrees across. With ten minutes left, you are twenty-nine thousand kilometres above the clouds, "
  "and Jupiter fills more than ninety degrees, half of everything in front of you. "
  "In the last seconds, the striped cloud tops stop looking like a planet at all. They become a flat, endless floor of weather, "
  "rushing up at you. A floor that isn't there.",
  "What would you see? At the start, Jupiter already looks huge. It spans 19.5° of your sky, "
  "nearly 38 times wider than the full Moon looks from Earth. For hours, it swells only slowly. "
  "With one hour left, it is 42° across. With ten minutes left, you are 29,000 km above the clouds, "
  "and Jupiter fills more than 90°, half of everything in front of you. "
  "In the last seconds, the striped cloud tops stop looking like a planet at all. They become a flat, endless floor of weather, "
  "rushing up at you. A floor that isn't there."),
 ("Ne görürdünüz? Başlangıçta bile Jüpiter devasa görünüyor. Gökyüzünüzün yaklaşık yirmi derecesini kaplıyor; "
  "Dünya'dan görülen dolunaydan neredeyse kırk kat geniş. Saatlerce yalnızca yavaşça büyüyor. "
  "Son bir saat kaldığında kırk iki derece genişliğinde. Son on dakikada bulutların yirmi dokuz bin kilometre üstündesiniz "
  "ve Jüpiter doksan dereceden fazlasını, önünüzdeki her şeyin yarısını dolduruyor. "
  "Son saniyelerde çizgili bulut tepeleri artık bir gezegene hiç benzemiyor. Size doğru koşan, dümdüz ve sonsuz bir hava zeminine dönüşüyor. "
  "Orada olmayan bir zemine.",
  "Ne görürdünüz? Başlangıçta bile Jüpiter devasa görünüyor. Gökyüzünüzün 19,5°'sini kaplıyor; "
  "Dünya'dan görülen dolunaydan neredeyse 38 kat geniş. Saatlerce yalnızca yavaşça büyüyor. "
  "Son bir saat kaldığında 42° genişliğinde. Son on dakikada bulutların 29.000 km üstündesiniz "
  "ve Jüpiter 90°'den fazlasını, önünüzdeki her şeyin yarısını dolduruyor. "
  "Son saniyelerde çizgili bulut tepeleri artık bir gezegene hiç benzemiyor. Size doğru koşan, dümdüz ve sonsuz bir hava zeminine dönüşüyor. "
  "Orada olmayan bir zemine."),
 [("gorunum.baslangic_derece", 19.5, A), ("gorunum.ay_kat", 38, A), ("gorunum.bir_saat_kala_derece", 42, A),
  ("gorunum.on_dk_kala_uzaklik_km", 29000, A), ("gorunum.on_dk_kala_derece", 91, A)], baslik=("The view", "Manzara"))
bol.insert([b["id"] for b in bol].index("dusus") + 1, man)

ek("galileo", dict(en="carried the heat off with it.", tr="beraberinde götürmüştü."),
   ("Temperatures during entry reached around sixteen thousand degrees Celsius. The shield was made of carbon phenolic, "
    "and NASA built a special laboratory, the Giant Planet Facility, just to recreate that heating on the ground.",
    "Temperatures during entry reached around 16,000 °C. The shield was made of carbon phenolic, "
    "and NASA built a special laboratory, the Giant Planet Facility, just to recreate that heating on the ground."),
   ("Giriş sırasında sıcaklık yaklaşık on altı bin santigrat dereceye ulaştı. Kalkan karbon fenolikten yapılmıştı "
    "ve NASA bu ısınmayı yerde yeniden yaratmak için özel bir laboratuvar kurmuştu: Dev Gezegen Tesisi.",
    "Giriş sırasında sıcaklık yaklaşık 16.000 °C'ye ulaştı. Kalkan karbon fenolikten yapılmıştı "
    "ve NASA bu ısınmayı yerde yeniden yaratmak için özel bir laboratuvar kurmuştu: Giant Planet Facility (Dev Gezegen Tesisi)."),
   [("galileo_plazma_C", 16000, O)])
ek("kapanis", dict(en="You would never land.", tr="Hiç yere inmezdiniz."),
   ("Everything we know about that air, down to twenty-two bar, comes from one small probe that spent about an hour inside it. "
    "Everything below that is still waiting to be measured.",
    "Everything we know about that air, down to 22 bar, comes from one small probe that spent about an hour inside it. "
    "Everything below that is still waiting to be measured."),
   ("O hava hakkında yirmi iki bara kadar bildiğimiz her şey, içinde yaklaşık bir saat kalmış tek bir küçük sondadan geliyor. "
    "Onun altındaki her şey hâlâ ölçülmeyi bekliyor.",
    "O hava hakkında 22 bara kadar bildiğimiz her şey, içinde yaklaşık bir saat kalmış tek bir küçük sondadan geliyor. "
    "Onun altındaki her şey hâlâ ölçülmeyi bekliyor."))

ek("enerji", dict(en=("one point four seven billion joules.", "1.47 billion joules."), tr=("bir virgül dört yedi milyar jul taşıyor.", "1,47 milyar jul taşıyor.")),
   ("Energy of motion grows with the square of speed, so going twice as fast means carrying four times the energy.",
    "Energy of motion grows with the square of speed, so going twice as fast means carrying four times the energy."),
   ("Hareket enerjisi hızın karesiyle büyür; iki kat hızlı gitmek, dört kat enerji taşımak demektir.",
    "Hareket enerjisi hızın karesiyle büyür; iki kat hızlı gitmek, dört kat enerji taşımak demektir."))
ek("limit", dict(en=("At twenty-two bar, to fifty-seven.", "At 22 bar, to 57."), tr=("Yirmi iki barda elli yediye.", "22 barda 57'ye.")),
   ("That's because thicker air pushes back harder, so it takes less speed for the drag to match your weight.",
    "That's because thicker air pushes back harder, so it takes less speed for the drag to match your weight."),
   ("Çünkü yoğun hava daha sert iter; bu yüzden direncin ağırlığınızı dengelemesi için daha az hız yeter.",
    "Çünkü yoğun hava daha sert iter; bu yüzden direncin ağırlığınızı dengelemesi için daha az hız yeter."))
# Test sayısı güncel (24)
for dil, a, y in (("en", "twenty-two automatic tests", "twenty-four automatic tests"), ("en", "22 automatic tests", "24 automatic tests"),
                  ("tr", "Yirmi iki otomatik test", "Yirmi dört otomatik test"), ("tr", "22 otomatik test", "24 otomatik test")):
    for alan in ("ses", "altyazi"): bul("nasil")[dil][alan] = bul("nasil")[dil][alan].replace(a, y)

sen = dict(id="u3_tam", baslik=dict(en="What If You Fell Into Jupiter? We Calculated Every Second", tr="Jüpiter'e Düşseydiniz Ne Olurdu? Her Saniyeyi Hesapladık"), model_dosyasi="src/veri/u3_modeller.json",
           kompozisyon=dict(en="U3TamEN", tr="U3TamTR"), zamanlama_dosyasi="src/projeler/u3/zamanlama_tam_{dil}.json",
           not_=None, bolumler=bol)
del sen["not_"]
sen["not"] = ("U3 tam video. Sayılar hesap/u3_modeller.py (24/24 test). OLCUM: NASA NSSDC Jupiter Fact Sheet (2 Eki 2024), "
              "Wikipedia Galileo/Jupiter/Atmosphere of Jupiter/Io (erişim 2026-12-03), Seiff vd. 1996 özeti (OpenAlex). "
              "Galileo'nun ölçülen tepe g'si, giriş açısı ve 22 bar ölçülen sıcaklığı: veri yok, kullanılmadı.")
json.dump(sen, open(os.path.join(kok, "senaryo", "u3_tam.json"), "w"), ensure_ascii=False, indent=1)
for dil in ("en", "tr"):
    print(dil, sum(len(b[dil]["ses"].split()) for b in bol), "sözcük,", len(bol), "bölüm")
