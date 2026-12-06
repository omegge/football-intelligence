# U5 kaynakları (erişim: 2026-12-05T02:48Z, bkz. erisim_zamani.txt)

| Dosya | Kaynak | İçerik |
|---|---|---|
| cad_1LD_gecmis.json | NASA/JPL SBDB Close Approach Data API v1.5 — `cad.api?date-min=1900-01-01&date-max=2026-12-05&dist-max=0.00257&sort=dist&fullname=true&diameter=true` | 1.669 yaklaşma (≤1 Ay mesafesi). `dist` yer merkezinden, au |
| cad_1LD_gelecek.json | aynı API, 2026-12-05 – 2100-01-01 | 71 gelecek yaklaşma (bilinen cisimler) |
| cad_buyuk_005au.json | aynı API, H ≤ 22 (≈ 140 m ve üstü), ≤ 0,05 au, 1900–2100 | 4.282 kayıt |
| fireball.json | NASA/JPL Fireball Data API | 1.074 ateş topu (1988–); `energy` ışınım ×10¹⁰ J, `impact-e` kt |
| sentry.json | NASA/JPL Sentry API | risk listesindeki 2.265 cisim (erişim anı) |
| sbdb/*.json | NASA/JPL SBDB API (`phys-par=1&discovery=1`) | ilk/son gözlem, H, çap |
| wiki/*.txt | en.wikipedia.org ham sayfa metni | aşağıdaki referans değerler |

## Referans değerler (Wikipedia, erişim 2026-12-05)
- Chelyabinsk meteor (15 Şub 2013): NASA çap tahmini 17–20 m; son kütle tahmini ~10.000 ton; ~400–500 kt.
- 99942 Apophis: 13 Nis 2029 21:46 UT, yüzeyden ~31.600 km; albedo 0,35 ± 0,10.
- 2020 VT4: 13 Kas 2020 17:20 UTC, yüzeyden 370 km; en yakın geçişten 15 saat sonra ATLAS (Mauna Loa) keşfetti.
- 2025 UC11: 30 Eki 2025; yaklaşık 7 saat önce keşfedildi; Kármán çizgisinin ~80–90 mil üstünden geçti.
- 2020 QG: yüzeyden ~3.000 km (2020 VT4 sayfasından).
- 2008 TC3: 7 Eki 2008'de atmosfere girdi; çarpması önceden tahmin edilen ilk asteroit.
- 2024 YR4: çarpma olasılığı 18 Şub 2025'te %3,1 ile tepe yaptı; 23 Şub'da 2032 çarpması fiilen dışlandı.
- Absolute magnitude: D = 1329 km / √p · 10^(−H/5).
- Geostationary orbit: yüzeyden 35.786 km, merkezden 42.164 km.
- Ateş topu çarpma enerjisi ampirik ilişkisi (JPL Fireball sayfası, Brown vd. 2002): E = 8,2508 · E_ışınım^0,885 kt.

## Önemli yorum notu
1900–1999 kayıtları o yıllarda gözlenmedi; 2000 sonrası keşfedilen cisimlerin yörüngesinden geriye hesaplandı.
Yıllık sayıdaki artış asteroit sayısının değil, tarama teleskoplarının (ATLAS, Catalina, Pan-STARRS, ZTF…) gücünün artışıdır.

## Ek kaynaklar (erişim 2026-12-05, ikinci indirme)
- Wikipedia "Asteroid impact prediction": başarıyla önceden tahmin edilen 13 çarpma (2008-10-07 … 2026-09-06); ortalama tespit→çarpma ≈ 9 saat;
  Chelyabinsk, 367943 Duende'nin yakın geçişinden 16 saat önce, Güneş yönünden ve görülmeden geldi; yer teleskoplarının Güneş çevresinde kör noktası var;
  olasılık deseni: hata elipsi küçüldükçe olasılık önce yükselir, çoğu zaman sonra sıfıra iner; NASA %1'in üstünde uyarı verir.
- Wikipedia "2008 TC3": Mount Lemmon, 6 Eki 2008 06:39 UTC, çarpmadan 20 saat önce; ~600 meteorit, toplam 10,5 kg.
- Wikipedia "Near-Earth object": 140 m üstü ve Dünya yörüngesini kesen cisim "potansiyel tehlikeli"; H = 22 ≈ 140 m (albedo %14).
- JPL SBDB first_obs (sbdb/*.json): ≤1 LD geçen 10 büyük (H ≤ 22) cismin 9'u ancak geçişten sonra gözlendi; yalnız 308635 (2005 YU55, 2011 geçişi) önceden biliniyordu.

## Ek doğrulamalar (2026-12-05T03:25Z)
- 2005 YU55 radar takibi: Wikipedia "(308635) 2005 YU55" ham metni (`wiki/2005_YU55.txt`) — Goldstone radar görüntüleri, 9 Kasım 2011. Senaryodaki "telescopes and radar" iddiası DOĞRULANDI.
- Sentry istatistikleri (`sentry.json`): 2.265 cisim; %98,6'sı < 1/1000; en yüksek 2010 RF12 (≈0,103, ≈7 m, 2095–2122); ≥140 m 25 cisim, en yüksek 5,7e-4; Torino > 0 olan yok.
  Önceki taslaktaki "neredeyse hepsi milyonda birden küçük" iddiası YANLIŞTI (yalnızca %39'u < 1e-6) ve düzeltildi.
