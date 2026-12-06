# Computed Science — yayın planı (taslak, 6 Aralık 2026)

Kural: hepsi private yüklenir; yayına alma ve zamanlama kullanıcının kararı (Studio). Pilotlar yayımlanmaz.
Ritim: haftada 1 uzun video (Çarşamba) + 3 Short (Cuma, Pazar, Salı). Saat önerisi 17:00 UTC (TR 20:00, ABD Doğu 12:00);
kanal verisi yokken başlangıç varsayımıdır, ilk 4–6 haftadan sonra Analytics'teki "izleyicilerin YouTube'da olduğu saatler"e göre değişir.
Dil: EN video + TR ek ses izi + EN/TR altyazı. TR Shorts şimdilik yok.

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
