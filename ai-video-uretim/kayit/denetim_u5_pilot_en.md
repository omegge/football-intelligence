# Denetim: u5_pilot_en

Özet: {'GEÇTİ': 30, 'UYARI': 5, 'KALDI': 0}

| Alan | Kontrol | Durum | Ayrıntı |
|---|---|---|---|
| bilim | kanca:vt4_yukseklik_km | GEÇTİ | ölçülen değer 375 (NASA) |
| bilim | kanca:vt4_kesif_saat_sonra | GEÇTİ | ölçülen değer 15 (NASA) |
| bilim | sayac:kayit_sayisi_1LD | GEÇTİ | ölçülen değer 1669 (NASA) |
| bilim | sayac:on_yil_sayisi.1990 | GEÇTİ | ölçülen değer 13 (NASA) |
| bilim | sayac:on_yil_sayisi.2020 | GEÇTİ | ölçülen değer 1026 (NASA) |
| bilim | enyakin:en_yakin_km | GEÇTİ | ölçülen değer 228 (NASA) |
| bilim | enyakin:uc11_cap_m | GEÇTİ | senaryo [0.4, 0.9] / model [0.4, 0.9] (fark %0.00, sınıf KABA) |
| bilim | celyabinsk:cel_cap_m | GEÇTİ | senaryo 18.3 / model 18.3 (fark %0.00, sınıf ANALITIK) |
| bilim | celyabinsk:cel_carpma_kt | GEÇTİ | ölçülen değer 441 (NASA) |
| bilim | apophis:apophis_yuzey_km | GEÇTİ | senaryo 31633 / model 31633 (fark %0.00, sınıf ANALITIK) |
| bilim | apophis:apophis_cap_km | GEÇTİ | ölçülen değer 0.34 (NASA) |
| ses | WER (sayılar hariç) kanca | GEÇTİ | 0.031; düşük güvenli: ['kilometres'] |
| ses | Sayılar kanca | GEÇTİ | altyazı ['13', '2020', '375', '15'] / duyulan ['13', '2020', '375', '15'] |
| ses | WER (sayılar hariç) sayac | GEÇTİ | 0.042; düşük güvenli: ['from'] |
| ses | Sayılar sayac | UYARI | altyazı ['1900', '1669', '1990', '13', '2020', '1000'] / duyulan ['1900', '1', '669', '1990', '13', '2020'] |
| ses | WER (sayılar hariç) enyakin | GEÇTİ | 0.000; düşük güvenli: ['kilometres'] |
| ses | Sayılar enyakin | UYARI | altyazı ['228', '1'] / duyulan ['228'] |
| ses | WER (sayılar hariç) celyabinsk | GEÇTİ | 0.042; düşük güvenli: ['a'] |
| ses | Sayılar celyabinsk | GEÇTİ | altyazı ['2013', '18', '440'] / duyulan ['2013', '18', '440'] |
| ses | WER (sayılar hariç) apophis | UYARI | 0.097; düşük güvenli: ['meters', 'km'] |
| ses | Sayılar apophis | GEÇTİ | altyazı ['340', '13', '2029', '31600'] / duyulan ['340', '13', '2029', '31', '600'] |
| ses | WER (sayılar hariç) kapanis | GEÇTİ | 0.000; düşük güvenli: [] |
| ses | WER toplam (sayılar hariç) | GEÇTİ | 0.040 |
| ses | Ses yüksekliği | GEÇTİ | -14.0 LUFS (hedef -14 ±1) |
| ses | Gerçek tepe | GEÇTİ | -1.5 dBFS (≤ -1,0) |
| sure | Hedef süre | GEÇTİ | 86.2 sn (hedef 60–90 sn) |
| altyazi | Zaman sırası | GEÇTİ | 184 sözcük |
| altyazi | Süre sınırları | GEÇTİ | toplam 86.175 sn |
| altyazi | Sözcük-ses uyumu (±250 ms) | GEÇTİ | %98.8 (173 eşleşen sözcük) |
| altyazi | SRT dosyası | GEÇTİ | out/u5_pilot_en/u5_pilot_en.srt |
| goruntu | Video-ses süre uyumu | GEÇTİ | video 86.17 sn / ses 86.17 sn |
| goruntu | Siyah kare (>0,5 sn) | UYARI | [('38.5', '43.9'), ('48.1', '48.6667'), ('62.1', '69.1333'), ('76.1667', '77.8'), ('78.9667', '80.3')] |
| goruntu | Donmuş görüntü (>2,5 sn) | UYARI | ['65.6333'] |
| goruntu | Kare paftası | GEÇTİ | out/u5_pilot_en/pafta.jpg (gözle incelenmeli) |
| lisans | Varlık lisans manifesti | GEÇTİ | eksik: [] |
