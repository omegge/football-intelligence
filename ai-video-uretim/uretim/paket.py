"""Yayın paketi: küçük resim, başlık, açıklama (bölüm zaman damgaları + kaynaklar + varsayımlar + YZ beyanı), etiketler,
SRT, dikey Shorts kesitleri ve sistem/youtube.py için meta_<dil>.json. YÜKLEME YAPMAZ.
python3 uretim/paket.py <kimlik> <dil>     ör. u1_tam en
"""
import json, os, re, shutil, subprocess, sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(KOK)
TARAYICI = subprocess.run("find /opt/pw-browsers/chromium_headless_shell-1243 -name chrome-headless-shell -type f | head -1", shell=True, capture_output=True, text=True).stdout.strip()

METIN_U1 = {
    "en": {
        "basliklar": ["What If the Moon Were Twice as Close? We Simulated It", "The Moon at Half the Distance: 8× Tides, 10-Day Months, 30-Minute Eclipses",
                      "We Moved the Moon Twice as Close and Ran the Numbers"],
        "giris": "What would actually happen if the Moon orbited at half its distance? Instead of guessing, we calculated every number in this video — and labelled how each one was obtained.",
        "bolumler": "Chapters",
        "siniflar": "How to read the labels: MEASURED = published measurement · CALCULATED = closed-form physics · SIMULATED = our Sun–Earth–Moon N-body simulation · ROUGH ESTIMATE = present-day value scaled by a power law (order of magnitude) · ILLUSTRATION = visual only, no numerical claim.",
        "varsayim": "Assumptions & limits: Moon placed on a circular orbit at 192,200 km, nothing else changed. Tide heights use the idealized equilibrium tide (uniform global ocean, no continents) — NOT a prediction for any coastline. Tidal-friction numbers assume today's dissipation (k2/Q) and are order-of-magnitude only. Not modelled: coastal flooding, earthquakes, climate or ecological effects.",
        "kaynak": "Sources: NASA NSSDC Moon/Earth/Sun fact sheets; CODATA 2018 (G); Wikipedia: Tide, Solar eclipse, Lunar eclipse, Lunar Laser Ranging, Moonlight, Moonrise and moonset (accessed 2026-11-30); Stephenson et al. 2016 (tidal day-length change). Imagery: NASA SVS Blue Marble and CGI Moon Kit (LRO/LROC); maps: Natural Earth. Code, models and 19 reference tests are published with the project.",
        "yz": "Production note: narration is synthetic (open-source Kokoro TTS); all visuals are computer-generated animation; music and sound effects were synthesised procedurally.",
        "etiket": ["moon", "what if", "tides", "solar eclipse", "physics", "astronomy", "simulation", "science", "space", "earth"],
        "shorts": {"kanca": "The Moon, twice as close #shorts", "tutulma": "A 1,750 km wide total eclipse #shorts", "bahar_olu": "Why spring tides would vanish #shorts"},
    },
    "tr": {
        "basliklar": ["Ay İki Kat Yakın Olsaydı? Simüle Ettik", "Ay Yarı Mesafede: 8 Kat Gelgit, 10 Günlük Aylar, 30 Dakikalık Tutulmalar", "Ay'ı İki Kat Yaklaştırıp Hesapladık"],
        "giris": "Ay yarı mesafede dönseydi gerçekte ne olurdu? Tahmin etmek yerine bu videodaki her sayıyı hesapladık ve her birinin nasıl elde edildiğini etiketledik.",
        "bolumler": "Bölümler",
        "siniflar": "Etiketler: ÖLÇÜLDÜ = yayımlanmış ölçüm · HESAPLANDI = kapalı formül · SİMÜLE EDİLDİ = Güneş–Dünya–Ay N-cisim simülasyonumuz · KABA TAHMİN = bugünkü değerin kuvvet yasasıyla ölçeklenmesi (büyüklük mertebesi) · CANLANDIRMA = yalnızca görsel, sayısal iddia yok.",
        "varsayim": "Varsayımlar ve sınırlar: Ay 192.200 km'de dairesel yörüngeye konuldu, başka hiçbir şey değişmedi. Gelgit yükseklikleri ideal denge gelgitidir (düzgün küresel okyanus, kıta yok) — hiçbir kıyı için tahmin DEĞİLDİR. Gelgit sürtünmesi değerleri bugünkü enerji kaybını varsayar, yalnızca büyüklük mertebesidir. Modellenmeyenler: kıyı taşkınları, depremler, iklim ve ekolojik etkiler.",
        "kaynak": "Kaynaklar: NASA NSSDC Ay/Dünya/Güneş bilgi sayfaları; CODATA 2018 (G); Wikipedia: Tide, Solar eclipse, Lunar eclipse, Lunar Laser Ranging, Moonlight, Moonrise and moonset (erişim 2026-11-30); Stephenson vd. 2016. Görseller: NASA SVS Blue Marble ve CGI Moon Kit (LRO/LROC); haritalar: Natural Earth.",
        "yz": "Üretim notu: Seslendirme yapaydır (açık kaynak Chatterbox, kendi ürettiğimiz sesten referansla); tüm görseller bilgisayar animasyonudur; müzik ve efektler prosedürel olarak sentezlendi.",
        "etiket": ["ay", "ya olursa", "gelgit", "güneş tutulması", "fizik", "astronomi", "simülasyon", "bilim", "uzay", "dünya"],
        "shorts": {"kanca": "Ay iki kat yakın olsaydı #shorts", "tutulma": "1.750 km genişliğinde tam tutulma #shorts", "bahar_olu": "Bahar gelgitleri neden kaybolurdu #shorts"},
    },
}


METIN_U2 = {
    "en": {
        "basliklar": ["What If Earth Had Rings Like Saturn? The View From 12 Cities", "Earth With Saturn's Rings: What You'd See From Your City",
                      "We Gave Earth Saturn's Rings and Calculated the Sky"],
        "giris": "What would Earth's sky look like with rings like Saturn's? We scaled Saturn's main rings to Earth, then calculated what you would see from 12 cities, how Earth's shadow cuts the ring at night, and how much winter sunlight the ring's shadow would block. Every number is labelled with how it was obtained.",
        "bolumler": "Chapters",
        "siniflar": "How to read the labels: MEASURED = published measurement · CALCULATED = closed-form geometry/physics · SIMULATED = our step-by-step numerical calculation (whole-day light loss, 2,881 steps) · ROUGH ESTIMATE = depends on a named assumption (Saturn's ring proportions and density scaled to Earth) · ILLUSTRATION = visual only, no numerical claim.",
        "varsayim": "Assumptions & limits: Saturn's C, B and A rings and the Cassini Division scaled by planetary radius (R♄/R⊕ ≈ 9.46) and placed in Earth's equatorial plane, with Saturn's measured optical depth and surface density. Light loss counts direct sunlight only (no atmosphere, no sky-scattered light, no light reflected by the ring); ranges reflect the low–high optical depth. Visibility ignores refraction (Reykjavik is borderline). Not modelled: climate, weather, crops, the ring's origin and lifetime, debris hazards, exact night-time brightness.",
        "kaynak": "Sources: NASA NSSDC Saturnian Rings Fact Sheet and Saturn Fact Sheet (last updated 2022); Iess et al. 2019, Science (Saturn ring mass). Geometry, shadow and light-loss models are ours; 20 reference tests pass (published with the project). Imagery: NASA SVS Blue Marble; maps: Natural Earth.",
        "yz": "Production note: narration is synthetic (open-source Kokoro TTS); all visuals are computer-generated animation; music and sound effects were synthesised procedurally.",
        "etiket": ["earth rings", "saturn rings", "what if", "astronomy", "physics", "science", "space", "sky", "simulation", "planetary rings"],
        "shorts": {"sehirler": "Earth's ring from 12 cities #shorts", "gece": "Earth's shadow on the ring #shorts", "tablo": "The ring's winter shadow, city by city #shorts"},
    },
    "tr": {
        "basliklar": ["Dünya'nın Satürn Gibi Halkaları Olsaydı? 12 Şehirden Görünüm", "Satürn'ün Halkaları Dünya'da: Şehrinizden Ne Görürdünüz?", "Dünya'ya Satürn'ün Halkalarını Verip Gökyüzünü Hesapladık"],
        "giris": "Dünya'nın Satürn gibi halkaları olsaydı gökyüzü nasıl görünürdü? Satürn'ün ana halkalarını Dünya'ya ölçekledik; 12 şehirden ne görüleceğini, gece Dünya'nın gölgesinin halkayı nasıl kestiğini ve halka gölgesinin kışın ne kadar güneş ışığını keseceğini hesapladık. Her sayının nasıl elde edildiği etiketli.",
        "bolumler": "Bölümler",
        "siniflar": "Etiketler: ÖLÇÜLDÜ = yayımlanmış ölçüm · HESAPLANDI = kapalı geometri/fizik formülü · SİMÜLE EDİLDİ = adım adım sayısal hesabımız (günlük ışık kaybı, 2.881 adım) · KABA TAHMİN = adı konmuş bir varsayıma bağlı (Satürn halkalarının oranı ve yoğunluğu Dünya'ya ölçeklendi) · CANLANDIRMA = yalnızca görsel, sayısal iddia yok.",
        "varsayim": "Varsayımlar ve sınırlar: Satürn'ün C, B, A halkaları ve Cassini boşluğu gezegen yarıçapı oranıyla (≈ 9,46) ölçeklenip Dünya'nın ekvator düzlemine konuldu; optik derinlik ve yüzey yoğunluğu Satürn'deki ölçümler. Işık kaybı yalnızca doğrudan güneş ışığıdır (atmosfer, gökyüzünün saçtığı ışık ve halkanın yansıttığı ışık yok); aralıklar düşük–yüksek optik derinlikten. Görünürlükte kırılma yok (Reykjavik sınırda). Modellenmeyenler: iklim, hava, hasat, halkanın kökeni ve ömrü, parça tehlikesi, gecenin tam parlaklığı.",
        "kaynak": "Kaynaklar: NASA NSSDC Satürn Halkaları ve Satürn bilgi sayfaları (son güncelleme 2022); Iess vd. 2019, Science (Satürn halka kütlesi). Geometri, gölge ve ışık kaybı modelleri bizim; 20 referans testi geçti (projeyle yayımlanır). Görseller: NASA SVS Blue Marble; haritalar: Natural Earth.",
        "yz": "Üretim notu: seslendirme yapaydır (açık kaynak TTS, Chatterbox); tüm görseller bilgisayar animasyonudur; müzik ve ses efektleri yordamsal olarak sentezlendi.",
        "etiket": ["dünyanın halkaları", "satürn halkaları", "ya olsaydı", "astronomi", "fizik", "bilim", "uzay", "gökyüzü", "simülasyon"],
        "shorts": {"sehirler": "12 şehirden Dünya'nın halkası #shorts", "gece": "Halkada Dünya'nın gölgesi #shorts", "tablo": "Halkanın kış gölgesi, şehir şehir #shorts"},
    },
}
METIN_U3 = {
    "en": {
        "basliklar": ["What If You Fell Into Jupiter? We Calculated Every Second", "Falling Into Jupiter: 7 Hours, 2,000 g, and No Floor",
                      "We Dropped a Person Into Jupiter and Ran the Numbers"],
        "giris": "What would happen if you fell into Jupiter? We dropped a person from the distance of Io and calculated the fall, the entry, the heat and the sinking, then checked our models against NASA data and the Galileo probe's 1995 plunge. Every number is labelled with how it was obtained.",
        "bolumler": "Chapters",
        "siniflar": "How to read the labels: MEASURED = published measurement (NASA, Galileo probe) · CALCULATED = closed-form physics · SIMULATED = our step-by-step numerical integration · ROUGH ESTIMATE = simplified atmosphere (isothermal for entry, dry adiabat below 1 bar), order of magnitude only · FROM LITERATURE = quoted from published science, not our model · ILLUSTRATION = visual only, no numerical claim.",
        "varsayim": "Assumptions & limits: a 70 kg person (drag area ≈ 0.7 m², an assumption tested ±50%) is released at rest at Io's orbital distance (421,800 km) and falls straight down. Entry uses an isothermal exponential atmosphere (scale height 27 km); temperatures below 1 bar use a dry adiabat, which Galileo found to hold from 0.41 to 24 bar. Not modelled: ablation, plasma and radiative heating, biology, radiation belts, anything below 22 bar. Galileo's measured peak deceleration, entry angle and measured 22-bar temperature were not verifiable in open sources, so they are not quoted.",
        "kaynak": "Sources: NASA NSSDC Jupiter Fact Sheet (updated 2 Oct 2024); Wikipedia: Galileo (spacecraft), Jupiter, Atmosphere of Jupiter, Io (moon) (accessed 2026-12-03), citing Seiff et al. 1996/1998 and Magalhães 1996; Seiff et al. 1996, Science 272:844 (abstract). Jupiter imagery is an original procedural texture (illustration). Models and 24 reference tests are published with the project.",
        "yz": "Production note: narration is synthetic (open-source Kokoro TTS); all visuals are computer-generated animation; music and sound effects were synthesised procedurally.",
        "etiket": ["jupiter", "what if", "galileo probe", "physics", "astronomy", "space", "science", "atmospheric entry", "gas giant", "simulation"],
        "shorts": {"kanca": "Jupiter has no ground #shorts", "enerji": "You become a meteor #shorts", "yuzey": "Why Jupiter has no surface #shorts"},
    },
    "tr": {
        "basliklar": ["Jüpiter'e Düşseydiniz Ne Olurdu? Her Saniyeyi Hesapladık", "Jüpiter'e Düşmek: 7 Saat, 2.000 g ve Tabanı Olmayan Bir Dünya", "Jüpiter'e Bir İnsan Bıraktık ve Hesapladık"],
        "giris": "Jüpiter'e düşseydiniz ne olurdu? Bir insanı Io'nun uzaklığından bıraktık; düşüşü, girişi, ısınmayı ve batışı hesapladık, sonra modellerimizi NASA verileri ve Galileo sondasının 1995 dalışıyla sınadık. Her sayının nasıl elde edildiği etiketli.",
        "bolumler": "Bölümler",
        "siniflar": "Etiketler: ÖLÇÜLDÜ = yayımlanmış ölçüm (NASA, Galileo sondası) · HESAPLANDI = kapalı fizik formülü · SİMÜLE EDİLDİ = adım adım sayısal çözümümüz · KABA TAHMİN = basitleştirilmiş atmosfer (giriş için izotermal, 1 bar altı kuru adyabat), yalnızca büyüklük mertebesi · LİTERATÜR = yayımlanmış bilimden aktarım, bizim modelimiz değil · CANLANDIRMA = yalnızca görsel, sayısal iddia yok.",
        "varsayim": "Varsayımlar ve sınırlar: 70 kg bir insan (direnç alanı ≈ 0,7 m², ±%50 sınandı) Io'nun yörünge uzaklığında (421.800 km) durgun bırakılıp dümdüz düşer. Giriş için izotermal üstel atmosfer (ölçek yüksekliği 27 km); 1 bar altı sıcaklıklar için kuru adyabat (Galileo bunun 0,41–24 bar arasında geçerli olduğunu buldu). Modellenmeyenler: ablasyon, plazma ve ışınımla ısınma, biyoloji, ışınım kuşakları, 22 bar altı. Galileo'nun ölçülen tepe yavaşlaması, giriş açısı ve 22 bar'da ölçülen sıcaklık açık kaynaklarda doğrulanamadı; bu yüzden verilmedi.",
        "kaynak": "Kaynaklar: NASA NSSDC Jüpiter bilgi sayfası (güncelleme 2 Eki 2024); Wikipedia: Galileo (spacecraft), Jupiter, Atmosphere of Jupiter, Io (moon) (erişim 2026-12-03; Seiff vd. 1996/1998 ve Magalhães 1996 kaynaklı); Seiff vd. 1996, Science 272:844 (özet). Jüpiter görüntüsü özgün prosedürel dokudur (canlandırma). Modeller ve 24 referans testi projeyle birlikte yayımlanır.",
        "yz": "Üretim notu: seslendirme yapaydır (açık kaynak TTS, Chatterbox); tüm görseller bilgisayar animasyonudur; müzik ve ses efektleri yordamsal olarak sentezlendi.",
        "etiket": ["jüpiter", "ya olsaydı", "galileo sondası", "fizik", "astronomi", "uzay", "bilim", "atmosfere giriş", "gaz devi", "simülasyon"],
        "shorts": {"kanca": "Jüpiter'in yeri yok #shorts", "enerji": "Göktaşına dönüşürsünüz #shorts", "yuzey": "Jüpiter'in neden yüzeyi yok #shorts"},
    },
}

METIN_U4 = {
    "en": {
        "basliklar": ["What If the Sun Vanished? The First 8 Minutes, Then 8 Years", "The Sun Disappears: What Happens to Earth, Minute by Minute, Year by Year",
                      "We Deleted the Sun and Ran the Numbers"],
        "giris": "What would happen if the Sun vanished? Light and gravity both need 8 minutes 19 seconds to tell us. Then Earth flies off in a straight line, the sky goes dark, and the planet starts to cool. We calculated the light delay, the orbit, the tides and the cooling, and tested every model against NASA data. Every number is labelled with how it was obtained.",
        "bolumler": "Chapters",
        "siniflar": "How to read the labels: MEASURED = published measurement (NASA, Wikipedia-cited studies) · CALCULATED = closed-form physics · SIMULATED = our step-by-step numerical solution (ice growth) · ROUGH ESTIMATE = simplified cooling model (global averages, no winds or clouds), given as a range · FROM LITERATURE = quoted from published science, not our model · ILLUSTRATION = visual only, no numerical claim.",
        "varsayim": "Assumptions & limits: the Sun's light and gravity vanish at once (physically impossible; a thought experiment). Cooling uses global averages: start 288 K, ocean mixed layer 70 m (30–200 m tested), rock k = 2.5 W/mK (±50% tested), a crude greenhouse that fades as water vapour freezes, Earth's inner heat 47 TW. Not modelled: winds, clouds, snow, currents, salt, poles vs equator, pressure-dependent condensation, life. We found no open-access peer-reviewed cooling curve for this scenario, so the popular figures that circulate online are not used; our cooling numbers are rough and shown as ranges.",
        "kaynak": "Sources: NASA NSSDC Earth, Sun, Moon and Planetary Fact Sheets (updated 2024–2026); Wikipedia (accessed 2026-12-04): Astronomical unit, Speed of gravity, GW170817, Hill sphere, Tide, Earth's internal heat budget (Davies & Davies 2010), Earth, Ocean heat content, Ocean (NOAA mean depth), Lowest temperature recorded on Earth, Nitrogen, Oxygen, Ice. Earth imagery: NASA Blue Marble. Models and 15 reference tests are published with the project.",
        "yz": "Production note: narration is synthetic (open-source Kokoro TTS); all visuals are computer-generated animation; music and sound effects were synthesised procedurally.",
        "etiket": ["what if the sun vanished", "sun disappears", "what if", "physics", "astronomy", "space", "science", "earth", "gravity", "simulation"],
        "shorts": {"kanca": "8 minutes without a Sun #shorts", "enerji": "Earth's heat vs sunlight #shorts", "yolculuk": "Past Pluto in 6 years #shorts"},
    },
    "tr": {
        "basliklar": ["Güneş Yok Olsaydı? İlk 8 Dakika, Sonra 8 Yıl", "Güneş Kaybolursa Dünya'ya Ne Olur? Dakika Dakika, Yıl Yıl", "Güneş'i Sildik ve Hesapladık"],
        "giris": "Güneş yok olsaydı ne olurdu? Işık da çekim de bunu bize 8 dakika 19 saniyede haber verir. Sonra Dünya düz bir çizgide uzaklaşır, gökyüzü kararır ve gezegen soğumaya başlar. Işık gecikmesini, yörüngeyi, gelgitleri ve soğumayı hesapladık, her modeli NASA verileriyle sınadık. Her sayının nasıl elde edildiği etiketli.",
        "bolumler": "Bölümler",
        "siniflar": "Etiketler: ÖLÇÜLDÜ = yayımlanmış ölçüm (NASA, Wikipedia'nın aktardığı çalışmalar) · HESAPLANDI = kapalı fizik formülü · SİMÜLE EDİLDİ = adım adım sayısal çözümümüz (buz büyümesi) · KABA TAHMİN = basitleştirilmiş soğuma modeli (küresel ortalamalar, rüzgâr ve bulut yok), aralıkla verilir · LİTERATÜR = yayımlanmış bilimden aktarım, bizim modelimiz değil · CANLANDIRMA = yalnızca görsel, sayısal iddia yok.",
        "varsayim": "Varsayımlar ve sınırlar: Güneş'in ışığı ve çekimi aynı anda yok olur (fiziksel olarak imkânsız; bir düşünce deneyi). Soğuma küresel ortalamalarla: başlangıç 288 K, okyanus karışık katmanı 70 m (30–200 m sınandı), kaya k = 2,5 W/mK (±%50 sınandı), su buharı donarken sönen kaba bir sera etkisi, Dünya'nın iç ısısı 47 TW. Modellenmeyenler: rüzgâr, bulut, kar, akıntılar, tuz, kutup–ekvator farkı, basınca bağlı yoğuşma, yaşam. Bu senaryo için açık erişimli hakemli bir soğuma eğrisi bulamadık; internette dolaşan popüler sayıları kullanmadık. Soğuma sayılarımız kabadır ve aralıkla verilir.",
        "kaynak": "Kaynaklar: NASA NSSDC Dünya, Güneş, Ay ve Gezegen bilgi sayfaları (güncelleme 2024–2026); Wikipedia (erişim 2026-12-04): Astronomical unit, Speed of gravity, GW170817, Hill sphere, Tide, Earth's internal heat budget (Davies & Davies 2010), Earth, Ocean heat content, Ocean (NOAA ortalama derinlik), Lowest temperature recorded on Earth, Nitrogen, Oxygen, Ice. Dünya görüntüsü: NASA Blue Marble. Modeller ve 15 referans testi projeyle birlikte yayımlanır.",
        "yz": "Üretim notu: seslendirme yapaydır (açık kaynak TTS, Chatterbox); tüm görseller bilgisayar animasyonudur; müzik ve ses efektleri yordamsal olarak sentezlendi.",
        "etiket": ["güneş yok olsaydı", "güneş kaybolursa", "ya olsaydı", "fizik", "astronomi", "uzay", "bilim", "dünya", "yerçekimi", "simülasyon"],
        "shorts": {"kanca": "Güneşsiz 8 dakika #shorts", "enerji": "Dünya'nın ısısı ve güneş ışığı #shorts", "yolculuk": "6 yılda Plüton'u geçmek #shorts"},
    },
}

METIN_U5 = {
    "en": {
        "basliklar": ["1,669 Asteroids Passed Closer Than the Moon. Here Is Every One.", "Every Asteroid That Passed Closer Than the Moon, From NASA's Records",
                      "We Plotted Every Near Miss in NASA's Asteroid Database"],
        "giris": "NASA's Jet Propulsion Laboratory has recorded 1,669 asteroids passing closer than the Moon since 1900. We downloaded every record and plotted them: the closest passes, how big the rocks were, where fireballs explode, Chelyabinsk, 2024 YR4 and Apophis in 2029. The count keeps climbing, not because there are more asteroids, but because we are finally looking. Every number is labelled with how it was obtained.",
        "bolumler": "Chapters",
        "siniflar": "How to read the labels: MEASURED = NASA/JPL record or published measurement · CALCULATED = closed-form physics from those records (energy conservation, size from brightness, gravitational focusing) · SIMULATED = our step-by-step numerical orbits (gravitational focusing scene) · ROUGH ESTIMATE = size range from brightness with unknown reflectivity (0.05–0.25) · ILLUSTRATION = visual only, no numerical claim.",
        "varsayim": "Assumptions & limits: the record only contains rocks that were found; small rocks that passed unseen and were never found are missing, so the true number of close passes is higher. Passes before 2000 were mostly calculated backwards from orbits found later (97 of 100). Sizes come from brightness and are uncertain by about a factor of 2 unless reflectivity was measured. Chelyabinsk size assumes stony density 3,300 kg/m³. We did not calculate any impact probabilities ourselves (only NASA's published Sentry values are shown) and we did not estimate damage, casualties or craters.",
        "kaynak": "Sources: NASA/JPL Center for Near-Earth Object Studies APIs, accessed 2026-12-05 02:48 UTC: Close-Approach Data (1900–2100, ≤ 1 lunar distance), Small-Body Database (first observations), Fireball and Bolide Data, Sentry impact-risk list. Wikipedia (accessed 2026-12-05): 2020 VT4, 2025 UC11, Chelyabinsk meteor, 2008 TC3, 2024 YR4, 99942 Apophis, (308635) 2005 YU55, Near-Earth object, Asteroid impact prediction. Map: Natural Earth. Earth imagery: NASA Blue Marble.",
        "yz": "Production note: narration is synthetic (open-source Kokoro TTS); all visuals are computer-generated charts and animation; music and sound effects were synthesised procedurally.",
        "etiket": ["asteroid", "near earth asteroid", "nasa data", "asteroid close approach", "apophis", "chelyabinsk", "space", "astronomy", "science explained", "data visualization"],
        "shorts": {"kanca": "It passed at Space Station height #shorts", "harita": "Where fireballs explode #shorts", "apophis": "Apophis, 13 April 2029 #shorts", "celyabinsk": "Chelyabinsk: nobody saw it coming #shorts", "onceden": "The first impact ever predicted #shorts", "yr4": "Why 2024 YR4's odds rose, then fell #shorts"},
    },
    "tr": {
        "basliklar": ["Ay'dan Daha Yakından Geçen 1.669 Asteroit. Hepsi, Tek Tek.", "NASA Kayıtlarında Ay'dan Yakın Geçen Her Asteroit", "NASA'nın Asteroit Veritabanındaki Her Yakın Geçişi Çizdik"],
        "giris": "NASA'nın Jet İtki Laboratuvarı 1900'den bu yana Ay'dan daha yakından geçen 1.669 asteroit kaydetti. Her kaydı indirip çizdik: en yakın geçişler, kayaların boyutu, ateş toplarının nerede patladığı, Çelyabinsk, 2024 YR4 ve 2029'da Apophis. Sayı artmaya devam ediyor; asteroitler çoğaldığı için değil, sonunda baktığımız için. Her sayının nasıl elde edildiği etiketli.",
        "bolumler": "Bölümler",
        "siniflar": "Etiketler: ÖLÇÜLDÜ = NASA/JPL kaydı ya da yayımlanmış ölçüm · HESAPLANDI = bu kayıtlardan kapalı fizik formülü (enerji korunumu, parlaklıktan boyut, kütleçekim odaklaması) · SİMÜLE EDİLDİ = adım adım sayısal yörüngelerimiz (odaklama sahnesi) · KABA TAHMİN = yansıtıcılığı bilinmeyen (0,05–0,25) parlaklıktan boyut aralığı · CANLANDIRMA = yalnızca görsel, sayısal iddia yok.",
        "varsayim": "Varsayımlar ve sınırlar: kayıt yalnızca bulunmuş kayaları içerir; görülmeden geçip hiç bulunamayan küçük kayalar eksiktir, yani gerçek yakın geçiş sayısı daha yüksektir. 2000 öncesi geçişler çoğunlukla sonradan bulunan yörüngelerden geriye hesaplandı (100'de 97). Boyutlar parlaklıktan gelir; yansıtıcılık ölçülmediyse yaklaşık 2 kat belirsizdir. Çelyabinsk boyutu 3.300 kg/m³ taşlı yoğunluk varsayar. Kendimiz hiçbir çarpma olasılığı hesaplamadık (yalnızca NASA'nın yayımladığı Sentry değerleri gösterilir); hasar, kayıp ya da krater tahmini yapmadık.",
        "kaynak": "Kaynaklar: NASA/JPL Yer Yakını Cisim Çalışmaları Merkezi API'leri, erişim 2026-12-05 02:48 UTC: Close-Approach Data (1900–2100, ≤ 1 Ay mesafesi), Small-Body Database (ilk gözlemler), Fireball and Bolide Data, Sentry çarpma riski listesi. Wikipedia (erişim 2026-12-05): 2020 VT4, 2025 UC11, Chelyabinsk meteor, 2008 TC3, 2024 YR4, 99942 Apophis, (308635) 2005 YU55, Near-Earth object, Asteroid impact prediction. Harita: Natural Earth. Dünya görüntüsü: NASA Blue Marble.",
        "yz": "Üretim notu: seslendirme yapaydır (açık kaynak TTS, Chatterbox); tüm görseller bilgisayarla üretilmiş grafik ve animasyondur; müzik ve ses efektleri yordamsal olarak sentezlendi.",
        "etiket": ["asteroit", "dünyaya yakın asteroit", "nasa verisi", "asteroit yakın geçiş", "apophis", "çelyabinsk", "uzay", "astronomi", "bilim", "veri görselleştirme"],
        "shorts": {"kanca": "Uzay İstasyonu yüksekliğinden geçti #shorts", "harita": "Ateş topları nerede patlıyor #shorts", "apophis": "Apophis, 13 Nisan 2029 #shorts", "celyabinsk": "Çelyabinsk: kimse görmedi #shorts", "onceden": "Önceden bilinen ilk çarpma #shorts", "yr4": "2024 YR4'ün olasılığı neden önce arttı #shorts"},
    },
}

METIN_U7 = {
    "en": {
        "basliklar": ["How Long Would It Take to Evacuate a City? We Did the Math for 10 Cities", "Evacuating Istanbul by Car Would Take 9 Days. Here's the Math",
                      "We Counted Every Road Out of 10 Megacities"],
        "giris": "If everyone in a city had to leave by car, how long would it take? We took official car counts, counted every main road crossing the city boundary in OpenStreetMap, and used the traffic flow measured during real hurricane evacuations. Los Angeles and Paris: about half a day. London and Seoul: a day and a half. Mexico City: 5 days. Istanbul: about 9 days. Every number is labelled with how it was obtained.",
        "bolumler": "Chapters",
        "siniflar": "How to read the labels: MEASURED = official count or field study · CALCULATED = our point-queue (bottleneck) model, code public · FROM LITERATURE = published traffic measurements · ILLUSTRATION = visual only, no numerical claim.",
        "varsayim": "Assumptions & limits: best case only (no crashes, breakdowns or fuel stops; every exit lane full at 600 cars/h, contraflow 800 on motorways only). Time = when 90% of cars have crossed the administrative boundary; 90% of households leave within 12 h (our assumption). Crossing the city line is NOT the same as reaching safety; Paris and Los Angeles boundaries are tightly drawn. Only private cars are counted: trains, ferries, buses and walking were NOT calculated. Car counts use different definitions (cars, all vehicles, derived lower bounds) and are shown as ranges. Manhattan and Paris with its inner suburbs were not calculated (no car count found). No casualty estimates.",
        "kaynak": "Sources: road network © OpenStreetMap contributors (ODbL), BBBike extracts of 6–7 Dec 2026. Flow: Dixit, Wolshon & Montz 2011, TRB Annual Meeting (OpenAlex W277532857); Borody et al. 2026, Transportation Research Interdisciplinary Perspectives 36:101861 (Jasper 2024). Cars: Transport for London (Travel in London 2024); DRIEAT Île-de-France; Amt für Statistik Berlin-Brandenburg; NYC DOT and NYS DMV (2023); Seoul Metropolitan Government (2024); TÜİK (Nov 2024, Apr 2026, as reported); Russian Interior Ministry via statbase.ru; INEGI (2023); Kanto District Transport Bureau / MLIT (31 Mar 2025); US Census ACS 2019–2023 (Los Angeles, derived lower bound). Wikipedia (accessed 2026-12-06): Hurricane Rita evacuation, Hurricane Rita, 1979 Mississauga train derailment, Transportation in New York City.",
        "yz": "Production note: narration is synthetic (open-source Kokoro TTS); all visuals are computer-generated maps, charts and animation; music and sound effects were synthesised procedurally.",
        "etiket": ["evacuation", "city evacuation", "traffic", "istanbul", "urban planning", "what if", "openstreetmap", "data visualization", "science explained", "megacities"],
        "shorts": {"kanca": "Evacuating Istanbul: 9 days #shorts", "kuyruk": "A 3.8 million car queue #shorts", "darbogaz": "London vs Istanbul: count the exits #shorts", "sinir": "The bridge our code forgot #shorts"},
    },
    "tr": {
        "basliklar": ["Bir Şehri Boşaltmak Ne Kadar Sürer? 10 Şehir İçin Hesapladık", "İstanbul'u Arabayla Boşaltmak 9 Gün Sürer. İşte Hesabı", "10 Mega Şehrin Bütün Çıkış Yollarını Saydık"],
        "giris": "Bir şehirde herkes arabayla ayrılmak zorunda kalsa ne kadar sürer? Resmi araç sayılarını aldık, OpenStreetMap'te şehir sınırını geçen her ana yolu saydık ve gerçek kasırga tahliyelerinde ölçülen trafik akışını kullandık. Los Angeles ve Paris: yaklaşık yarım gün. Londra ve Seul: bir buçuk gün. Mexico City: 5 gün. İstanbul: yaklaşık 9 gün. Her sayının nasıl elde edildiği etiketli.",
        "bolumler": "Bölümler",
        "siniflar": "Etiketler: ÖLÇÜLDÜ = resmi sayım ya da saha çalışması · HESAPLANDI = nokta kuyruk (darboğaz) modelimiz, kod açık · LİTERATÜR = yayımlanmış trafik ölçümleri · CANLANDIRMA = yalnızca görsel, sayısal iddia yok.",
        "varsayim": "Varsayımlar ve sınırlar: yalnızca en iyi durum (kaza, arıza, yakıt molası yok; her çıkış şeridi saatte 600 araçla dolu, ters yönde yalnız otoyollarda 800). Süre = araçların %90'ının idari sınırı geçtiği an; hanelerin %90'ı 12 saat içinde çıkar (varsayımımız). Şehir sınırını geçmek güvende olmak DEĞİLDİR; Paris ve Los Angeles sınırları sıkı çizilidir. Yalnızca özel otomobiller sayıldı: tren, vapur, otobüs ve yürüyüş HESAPLANMADI. Araç sayıları farklı tanımlara dayanır (otomobil, bütün taşıtlar, türetilmiş alt sınır) ve aralık olarak gösterilir. Manhattan ile Paris + iç banliyöler hesaplanmadı (araç sayısı bulunamadı). Can kaybı tahmini yapılmadı.",
        "kaynak": "Kaynaklar: yol ağı © OpenStreetMap katkıcıları (ODbL), BBBike kesitleri 6–7 Ara 2026. Akış: Dixit, Wolshon ve Montz 2011, TRB Yıllık Toplantısı (OpenAlex W277532857); Borody vd. 2026, Transportation Research Interdisciplinary Perspectives 36:101861 (Jasper 2024). Araçlar: Londra Ulaşım İdaresi (Travel in London 2024); DRIEAT Île-de-France; Amt für Statistik Berlin-Brandenburg; NYC DOT ve NYS DMV (2023); Seul Büyükşehir Belediyesi (2024); TÜİK (Kas 2024, Nis 2026, basında aktarılan); Rusya İçişleri Bakanlığı (statbase.ru); INEGI (2023); Kanto Bölge Ulaştırma Müdürlüğü / MLIT (31 Mart 2025); ABD Nüfus Bürosu ACS 2019–2023 (Los Angeles, türetilmiş alt sınır). Wikipedia (erişim 2026-12-06): Hurricane Rita evacuation, Hurricane Rita, 1979 Mississauga train derailment, Transportation in New York City.",
        "yz": "Üretim notu: seslendirme yapaydır (açık kaynak TTS, Chatterbox); tüm görseller bilgisayarla üretilmiş harita, grafik ve animasyondur; müzik ve ses efektleri yordamsal olarak sentezlendi.",
        "etiket": ["tahliye", "şehir tahliyesi", "trafik", "istanbul", "acil durum", "şehircilik", "openstreetmap", "veri görselleştirme", "bilim", "mega şehirler"],
        "shorts": {"kanca": "İstanbul'u boşaltmak: 9 gün #shorts", "kuyruk": "3,8 milyon araçlık kuyruk #shorts", "darbogaz": "Londra ve İstanbul: çıkışları sayın #shorts", "sinir": "Kodumuzun unuttuğu köprü #shorts"},
    },
}

PROJE = {"u1_tam": {"metin": METIN_U1, "kr": "U1KucukResim", "dikey": "U1Dikey"},
         "u2_tam": {"metin": METIN_U2, "kr": "U2KucukResim", "dikey": None},
         "u3_tam": {"metin": METIN_U3, "kr": "U3KucukResim", "dikey": None},
         "u4_tam": {"metin": METIN_U4, "kr": "U4KucukResim", "dikey": None},
         "u5_tam": {"metin": METIN_U5, "kr": "U5KucukResim", "dikey": None},
         "u7_tam": {"metin": METIN_U7, "kr": "U7KucukResim", "dikey": None}}


def zd(sn):
    m, s = divmod(int(sn), 60); h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def main(kimlik, dil):
    d = os.path.join("out", f"{kimlik}_{dil}"); pk = os.path.join("out", f"{kimlik}_paket"); os.makedirs(pk, exist_ok=True)
    z = json.load(open(os.path.join(d, "zamanlama.json"))); P = PROJE[kimlik]; T = P["metin"][dil]
    sen = json.load(open(f"senaryo/{kimlik}.json")) if os.path.exists(f"senaryo/{kimlik}.json") else None
    # Bölüm zaman damgaları (YouTube: ilk 0:00, en az 3 bölüm, her biri ≥10 sn)
    ilk = sen["baslik"][dil] if sen and isinstance(sen.get("baslik"), dict) else (z["bolumler"][0].get("baslik") if z["bolumler"] else None) or ("Giriş" if dil == "tr" else "Intro")
    bol = [(0.0, ilk)] if z["bolumler"] else []
    for b in z["bolumler"][1:]:
        if b.get("baslik"): bol.append((b["bas_sn"], b["baslik"]))
    bolum_metni = "\n".join(f"{zd(t)} {a}" for t, a in bol)
    aciklama = f"{T['giris']}\n\n{T['bolumler']}\n{bolum_metni}\n\n{T['siniflar']}\n\n{T['varsayim']}\n\n{T['kaynak']}\n\n{T['yz']}"
    # Küçük resim
    kr = os.path.join(pk, f"kucuk_resim_{dil}.png")
    props = os.path.join(pk, f"kr_{dil}.json"); json.dump({"dil": dil}, open(props, "w"))
    ham = kr.replace(".png", "_1080.png")
    subprocess.run(["npx", "remotion", "still", P["kr"], ham, f"--props={props}", f"--browser-executable={TARAYICI}", "--gl=swangle", "--timeout=120000", "--log=error"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ham, "-vf", "scale=1280:720:flags=lanczos", kr], check=True)
    # Video, SRT
    video = next((os.path.join(d, f) for f in os.listdir(d) if f.endswith("_gercekci.mp4")), None)
    srt = next((os.path.join(d, f) for f in os.listdir(d) if f.endswith(".srt")), None)
    if srt: shutil.copy(srt, os.path.join(pk, f"altyazi_{dil}.srt"))
    # Shorts: 9:16, bulanık arka plan + ortada 16:9 görüntü + üst başlık metni (ffmpeg drawtext)
    shorts = []
    font = os.path.join(KOK, "public/fontlar/SpaceGrotesk-700-latin-ext.woff2")
    for bid, baslik in T["shorts"].items():
        b = next((x for x in z["bolumler"] if x["id"] == bid), None)
        if not (b and video): continue
        # kesim: 58 sn'den önceki son cümle sonu (kelimenin ortasında kesme yok)
        # başlangıç: konuşmanın başı (bölüm kartı sessizliği ve önceki bölümün altyazısı Short'a girmesin)
        st = max(b["bas_sn"], b.get("ses_bas_sn", b["bas_sn"]) - 0.15); bitis = b["bas_sn"] + b["sure_sn"]
        sonlar = [k["son"] - st for k in z["kelimeler"] if st <= k["bas"] < bitis and re.search(r"[.!?]$", k["k"])]
        uygun = [x for x in sonlar if x + 0.6 <= 58.0]
        sure = min(bitis - st, (max(uygun) + 0.6) if uygun else 58.0)
        cikti = os.path.join(pk, f"short_{dil}_{bid}.mp4")
        metin = baslik.replace(" #shorts", "").replace(":", "\\:").replace("'", "’")
        def satirlar(m, en_cok=22):  # 1080 px'e 72 pt ile güvenle sığan satırlar (sözcük ortasından bölmeden)
            out = [""]
            for w in m.split():
                if out[-1] and len(out[-1]) + 1 + len(w) > en_cok: out.append(w)
                else: out[-1] = (out[-1] + " " + w).strip()
            return out
        vf = ("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.25[bg];"
              "[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
              + "".join(f"drawtext=text='{satir}':fontcolor=white:fontsize=72:x=(w-text_w)/2:y={300 + j * 92}:box=0,"
                        for j, satir in enumerate(satirlar(metin))) +
              "drawtext=text='▲':fontsize=1:fontcolor=black@0:x=0:y=0")
        if P["dikey"] and dikey_render(z, b, sure, baslik.replace(" #shorts", ""), dil, d, cikti):
            shorts.append({"dosya": cikti, "baslik": baslik, "sure_sn": round(sure, 1), "kaynak_bolum": bid, "yontem": "dikey_render"}); continue
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(st), "-t", str(sure), "-i", video, "-filter_complex", vf,
                            "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", cikti], capture_output=True, text=True)
        if r.returncode != 0:  # drawtext yazı tipi sorunu → başlıksız tekrar
            vf2 = vf.split(",drawtext")[0]
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(st), "-t", str(sure), "-i", video, "-filter_complex", vf2,
                            "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", cikti], check=True)
        shorts.append({"dosya": cikti, "baslik": baslik, "sure_sn": round(sure, 1), "kaynak_bolum": bid, "yontem": "ffmpeg_cerceve"})
    meta = {"kanal": "kanal1_bilim", "video_id": f"{kimlik}_{dil}", "dil": dil, "baslik": T["basliklar"][0], "baslik_alternatifleri": T["basliklar"],
            "aciklama": aciklama, "etiketler": T["etiket"], "kategori_id": "28", "video": video, "kucuk_resim": kr,
            "altyazilar": [os.path.join(pk, f"altyazi_{dil}.srt")], "ses_izleri": [],
            "yz_beyani": False,
            "yz_beyani_gerekce": "Tamamen animasyon/canlandırma; gerçek kişi, yer veya olayın gerçekçi taklidi yok. YouTube answer/14328491: gerçekçi olmayan animasyon için beyan gerekmez. Sentetik anlatım açıklamada belirtildi.",
            "shorts": shorts}
    json.dump(meta, open(os.path.join(pk, f"meta_{dil}.json"), "w"), ensure_ascii=False, indent=1)
    open(os.path.join(pk, f"aciklama_{dil}.txt"), "w").write(aciklama)
    print(json.dumps({"baslik": meta["baslik"], "aciklama_karakter": len(aciklama), "bolum_sayisi": len(bol), "shorts": len(shorts), "kucuk_resim": kr}, ensure_ascii=False))


def dikey_render(z, b, sure, baslik, dil, d, cikti):
    """Doğal dikey Shorts: U1Dikey kompozisyonu (sahne 1080×1920 tuvalde yeniden render) + bölüm sesi (sonda 0,5 sn sönüm).
    Başarısız olursa False döner; çağıran ffmpeg çerçeve yöntemine düşer."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from kilit import agir
    props = os.path.join(d, f"dikey_{b['id']}.json"); sessiz = os.path.join(d, f"dikey_{b['id']}_sessiz.mp4")
    json.dump({"zamanlama": z, "bolum": b["id"], "baslik": baslik, "sureSn": sure,
               "ust": "WHAT IF · SIMULATED" if dil == "en" else "DÜŞÜNCE DENEYİ · SİMÜLASYON"}, open(props, "w"), ensure_ascii=False)
    with agir("render"):
        r = subprocess.run(["npx", "remotion", "render", "U1Dikey", sessiz, f"--props={props}", f"--browser-executable={TARAYICI}", "--gl=swangle",
                            "--concurrency=4", "--timeout=180000", "--log=error"], capture_output=True, text=True)
    if r.returncode != 0:
        print("dikey render başarısız:", r.stderr[-400:]); return False
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sessiz, "-ss", str(st), "-t", str(sure), "-i", os.path.join(d, "final_ses.wav"),
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-af", f"afade=t=out:st={max(0, sure - 0.5):.2f}:d=0.5",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", cikti], capture_output=True, text=True)
    return r.returncode == 0


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
