# Kanal 1, ikinci video (U2): konu önerisi — onayınızı bekliyor

Tarih: 2026-12-01. Mimaride konu seçimi bir **onay noktası** (SISTEM_MIMARISI.md §1, aşama 3). Bu belge yalnızca
öneridir; onay gelmeden model, senaryo ya da render başlamaz.

Kaynak: `../ai-video-arastirma/reports/YZ video kanalı pazar araştırması.md` §11 ve §13 (talep sayıları oradan
alınmıştır; yeniden doğrulanmadı). Ek ölçüt olarak U1'de kurulan modüllerin yeniden kullanımı ve "doğrulanmamış
felaket tahmini" riski değerlendirildi.

| Aday | Talep kanıtı (rapordan) | U1 modüllerinin yeniden kullanımı | Bilimsel risk | Veri erişimi | Öneri |
|---|---|---|---|---|---|
| **W3** What If Earth Had Rings Like Saturn? The View From 12 Cities | Veri yok (bilinen viral konu) | Çok yüksek: Dünya gölgelendiricisi, ufuk/gökyüzü sahnesi, HUD, altyazı | Düşük: halka görünümü saf geometri (enlem, halka yarıçapı, Dünya gölgesi), analitik ve test edilebilir | Gerekmiyor | **1. öneri** — en hızlı ve en güvenli ikinci video |
| **U5** Every Asteroid That Nearly Hit Earth, Simulated | "asteroid" videosu 1,87 milyon; başlıkta "asteroid" geçen 14 videonun medyanı 3.884 | Yüksek: Dünya/Ay 3D, yörünge yolları | Orta: gerçek kayıtlar kullanılır, korku dili ve "şehre çarpabilirdi" türü doğrulanmamış iddialar yasak | NASA/JPL yaklaşma verisi (ssd-api.jpl.nasa.gov) **bu ortamın ağ kuralıyla engelli**; seçilirse ağ izni için ayrıca onay istenir | 2. öneri — talep kanıtı en güçlü |
| **W9** What If You Fell Into Jupiter? | "jupiter" başlıklı 33 videonun medyanı 15.512 | Orta: küre gölgelendirici; bulut içi sahneler yeni | Düşük-orta: Galileo sondası ölçümlerine dayanır, derin katmanlar model (etiketlenir) | Yayımlanmış makaleler | 3. öneri |
| **K1** Every Rocket Ever Flown, Compared at True Scale | Puan 22 (raporun 2. sırası) | Düşük: roket modelleri ve ölçek kiti sıfırdan | Düşük | Çok kaynaklı boyut verisi, tek tek doğrulama gerekir | Sonra; yeni kit gerektirir |
| W4 Yellowstone kül haritası | 843.626 | Orta | **Yüksek**: gün gün kül haritası bir felaket tahmini gibi okunabilir; kurallarımız doğrulanmamış tahmine izin vermiyor | USGS yayımlanmış modeli | Önerilmiyor (şimdilik) |

## Seçim için gereken karar

1. Konu: W3 / U5 / W9 / K1 ya da başka bir fikir.
2. U5 seçilirse: `ssd-api.jpl.nasa.gov` için ağ izni (ücretsiz, herkese açık NASA verisi).

Onaydan sonraki adımlar (U1 ile aynı hat): hesap modelleri + bağımsız referans testleri → senaryo taslağı
(**senaryo onayı**) → 60–90 sn pilot → tam video. Hiçbir aşamada yükleme ya da yayın yapılmaz.
