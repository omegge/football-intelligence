# Denetim: u5_pilot_tr

Özet: {'GEÇTİ': 30, 'UYARI': 4, 'KALDI': 1}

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
| ses | WER (sayılar hariç) kanca | GEÇTİ | 0.050; düşük güvenli: [] |
| ses | Sayılar kanca | GEÇTİ | altyazı ['13', '2020', '375', '15'] / duyulan ['13', '2021', '375', '15'] |
| ses | WER (sayılar hariç) sayac | UYARI | 0.094; düşük güvenli: [] |
| ses | Sayılar sayac | GEÇTİ | altyazı ['1900', '1669', '1990', '13', '2020', '1000'] / duyulan ['1900', '1669', '1990', '13', '2020', '1000'] |
| ses | WER (sayılar hariç) enyakin | GEÇTİ | 0.000; düşük güvenli: [] |
| ses | Sayılar enyakin | GEÇTİ | altyazı ['228', '1'] / duyulan ['228', '1'] |
| ses | WER (sayılar hariç) celyabinsk | UYARI | 0.118; düşük güvenli: [] |
| ses | Sayılar celyabinsk | GEÇTİ | altyazı ['2013', '18', '440'] / duyulan ['2013', '18', '440'] |
| ses | WER (sayılar hariç) apophis | GEÇTİ | 0.000; düşük güvenli: ['metre'] |
| ses | Sayılar apophis | GEÇTİ | altyazı ['340', '13', '2029', '31600'] / duyulan ['340', '13', '2029', '31', '600'] |
| ses | WER (sayılar hariç) kapanis | KALDI | 0.182; düşük güvenli: [] |
| ses | WER toplam (sayılar hariç) | UYARI | 0.072 |
| ses | Ses yüksekliği | GEÇTİ | -14.4 LUFS (hedef -14 ±1) |
| ses | Gerçek tepe | GEÇTİ | -1.3 dBFS (≤ -1,0) |
| sure | Hedef süre | GEÇTİ | 82.1 sn (hedef 60–90 sn) |
| altyazi | Zaman sırası | GEÇTİ | 133 sözcük |
| altyazi | Süre sınırları | GEÇTİ | toplam 82.099 sn |
| altyazi | Sözcük-ses uyumu (±250 ms) | GEÇTİ | %97.4 (114 eşleşen sözcük) |
| altyazi | SRT dosyası | GEÇTİ | out/u5_pilot_tr/u5_pilot_tr.srt |
| goruntu | Video-ses süre uyumu | GEÇTİ | video 82.10 sn / ses 82.10 sn |
| goruntu | Siyah kare (>0,5 sn) | UYARI | [('38.6667', '43.9'), ('47.9667', '52.4333'), ('60.5', '66.6333'), ('75.0667', '76.3333')] |
| goruntu | Donmuş görüntü (>2,5 sn) | GEÇTİ | [] |
| goruntu | Kare paftası | GEÇTİ | out/u5_pilot_tr/pafta.jpg (gözle incelenmeli) |
| lisans | Varlık lisans manifesti | GEÇTİ | eksik: [] |
