# Computed Science — yayın planı (taslak, 6 Aralık 2026)

Kural: hepsi private yüklenir; yayına alma ve zamanlama kullanıcının kararı (Studio). Pilotlar yayımlanmaz.
Ritim: haftada 1 uzun video (Çarşamba) + her gün 1 Short (Çarşamba hariç, haftada 6). Saat önerisi 17:00 UTC (TR 20:00, ABD Doğu 12:00);
kanal verisi yokken başlangıç varsayımıdır, ilk 4–6 haftadan sonra Analytics'teki "izleyicilerin YouTube'da olduğu saatler"e göre değişir.
Dil: EN video + TR ek ses izi + EN/TR altyazı. TR Shorts şimdilik yok.

## Güncel takvim (6 Aralık 2026 kararı): uzun video Çarşamba sabit, Short her gün 1 (Çarşamba hariç)
Desen: Çarşamba videosundan önceki Pazar–Salı o videonun 3 "teaser" Short'u (açıklamada "Full video: Wednesday"),
Perşembe–Cumartesi aynı videonun 3 ek Short'u (açıklamada tam video bağlantısı). Konu başına 6 Short gerekir.

| Gün | Yayın | Durum |
|---|---|---|
| Paz 6 Ara | Short — It passed at Space Station height (U5) | private yüklendi: 9gDdDVnIq8A |
| Pzt 7 Ara | Short — Where fireballs explode (U5) | dry-run hazır |
| Sal 8 Ara | Short — Apophis, 13 April 2029 (U5) | dry-run hazır |
| **Çar 9 Ara** | **U5 Asteroitler (uzun)** | private yüklü: pHDA6talFmo |
| Per 10 Ara | Short — Chelyabinsk: nobody saw it coming (U5) | yeni, dry-run hazır |
| Cum 11 Ara | Short — The first impact ever predicted (U5) | yeni, dry-run hazır |
| Cmt 12 Ara | Short — Why 2024 YR4's odds rose, then fell (U5) | yeni, dry-run hazır |
| Paz 13 Ara | Short — 8 minutes without a Sun (U4 teaser) | var |
| Pzt 14 Ara | Short — Past Pluto in 6 years (U4 teaser) | var |
| Sal 15 Ara | Short — Earth's heat vs sunlight (U4 teaser) | var |
| **Çar 16 Ara** | **U4 Güneş yok olsaydı (uzun)** | hazırlık listesi aşağıda |
| Per 17–Cmt 19 Ara | U4 için 3 ek Short | üretilecek |

Sonraki haftalar aynı desenle: U3 (23 Ara), U1 (30 Ara), U2 (6 Oca), U6 (13 Oca, onay + üretim gerekir).
U1–U4 için konu başına 3 ek Short üretilecek. Aşağıdaki eski tablo (haftada 3 Short) yerini bu takvime bıraktı.

| Hafta | Uzun video (Çar) | Short Cuma | Short Pazar | Short Salı |
|---|---|---|---|---|
| 1 | 9 Ara — U5 Asteroitler (yüklü: pHDA6talFmo) | 11 Ara — It passed at Space Station height | 13 Ara — Where fireballs explode | 15 Ara — Apophis, 13 April 2029 |
| 2 | 16 Ara — U4 Güneş yok olsaydı | 18 Ara — 8 minutes without a Sun | 20 Ara — Past Pluto in 6 years | 22 Ara — Earth's heat vs sunlight |
| 3 | 23 Ara — U3 Jüpiter'e düşmek | 25 Ara — Jupiter has no ground | 27 Ara — You become a meteor | 29 Ara — Why Jupiter has no surface |
| 4 | 30 Ara — U1 Ay iki kat yakın | 1 Oca — The Moon, twice as close | 3 Oca — A 1,750 km wide total eclipse | 5 Oca — Why spring tides would vanish |
| 5 | 6 Oca — U2 Dünya'nın halkaları | 8 Oca — Earth's ring from 12 cities | 10 Oca — Earth's shadow on the ring | 12 Oca — The ring's winter shadow, city by city |
| 6 | 13 Oca — U6 Roketler (onay + üretim gerekir) | | | |

Sıralama gerekçesi: en hazır ve güncel konu önce (U5, Apophis 2029); en güçlü "ya olsaydı" kancaları erken (U4, U3);
iki Ay/Dünya konusu (U1, U2) arka arkaya ama asteroitlerden ayrı. Stok: U6 hazır olmazsa 6. hafta boş kalır → U6 ve U7 Aralık içinde hazırlanmalı.

## Her video için yayın öncesi yapılacaklar
- [ ] TR ek ses izi (`uretim/ses_izi.py <kimlik> tr`) — U5 hazır; U1–U4 yapılacak
- [ ] TR altyazının EN zaman çizelgesine taşınması (bölüm kaydırma) — yapılacak, şu anki TR SRT TR videoya göre zamanlı
- [ ] AI etiketi videoya göre kontrol: U1–U4 paket varsayılanı `false`; fotogerçekçi 3D sahne varsa `true` (kural 3) — kare kontrolüyle karar
- [ ] Shorts başlık satır kaydırması U1–U4 Shorts'larına da uygulanacak (paket yeniden çalıştırılacak)
- [ ] metadata JSON → dry-run → kullanıcı onayı → private yükleme
- [ ] Kullanıcı: Studio'da TR ses izi + altyazılar, Kontroller temiz mi, izle, zamanla/yayımla

## Gözden geçirme
8–10 video sonra (Şubat başı): tıklama oranı, ortalama izlenme süresi, Shorts → uzun video geçişi, yayın saati.
