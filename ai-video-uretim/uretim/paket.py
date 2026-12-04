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
        "shorts": {"kanca": "Jupiter has no ground #shorts", "enerji": "25 tonnes of TNT: you become a meteor #shorts", "yuzey": "Why Jupiter has no surface #shorts"},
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
        "shorts": {"kanca": "Jüpiter'in yeri yok #shorts", "enerji": "25 ton TNT: göktaşına dönüşürsünüz #shorts", "yuzey": "Jüpiter'in neden yüzeyi yok #shorts"},
    },
}

PROJE = {"u1_tam": {"metin": METIN_U1, "kr": "U1KucukResim", "dikey": "U1Dikey"},
         "u2_tam": {"metin": METIN_U2, "kr": "U2KucukResim", "dikey": None},
         "u3_tam": {"metin": METIN_U3, "kr": "U3KucukResim", "dikey": None}}


def zd(sn):
    m, s = divmod(int(sn), 60); h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def main(kimlik, dil):
    d = os.path.join("out", f"{kimlik}_{dil}"); pk = os.path.join("out", f"{kimlik}_paket"); os.makedirs(pk, exist_ok=True)
    z = json.load(open(os.path.join(d, "zamanlama.json"))); P = PROJE[kimlik]; T = P["metin"][dil]
    sen = json.load(open(f"senaryo/{kimlik}.json")) if os.path.exists(f"senaryo/{kimlik}.json") else None
    # Bölüm zaman damgaları (YouTube: ilk 0:00, en az 3 bölüm, her biri ≥10 sn)
    bol = [(0.0, sen["baslik"][dil] if sen else "Intro")] if z["bolumler"] else []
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
        sonlar = [k["son"] - b["bas_sn"] for k in z["kelimeler"] if b["bas_sn"] <= k["bas"] < b["bas_sn"] + b["sure_sn"] and re.search(r"[.!?]$", k["k"])]
        uygun = [x for x in sonlar if x + 0.6 <= 58.0]
        sure = min(b["sure_sn"], (max(uygun) + 0.6) if uygun else 58.0)
        cikti = os.path.join(pk, f"short_{dil}_{bid}.mp4")
        metin = baslik.replace(" #shorts", "").replace(":", "\\:").replace("'", "’")
        vf = ("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.25[bg];"
              "[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
              f"drawtext=text='{metin}':fontcolor=white:fontsize=72:x=(w-text_w)/2:y=300:box=0,"
              "drawtext=text='▲':fontsize=1:fontcolor=black@0:x=0:y=0")
        if P["dikey"] and dikey_render(z, b, sure, baslik.replace(" #shorts", ""), dil, d, cikti):
            shorts.append({"dosya": cikti, "baslik": baslik, "sure_sn": round(sure, 1), "kaynak_bolum": bid, "yontem": "dikey_render"}); continue
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(b["bas_sn"]), "-t", str(sure), "-i", video, "-filter_complex", vf,
                            "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", cikti], capture_output=True, text=True)
        if r.returncode != 0:  # drawtext yazı tipi sorunu → başlıksız tekrar
            vf2 = vf.split(",drawtext")[0]
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(b["bas_sn"]), "-t", str(sure), "-i", video, "-filter_complex", vf2,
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
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sessiz, "-ss", str(b["bas_sn"]), "-t", str(sure), "-i", os.path.join(d, "final_ses.wav"),
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-af", f"afade=t=out:st={max(0, sure - 0.5):.2f}:d=0.5",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", cikti], capture_output=True, text=True)
    return r.returncode == 0


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
