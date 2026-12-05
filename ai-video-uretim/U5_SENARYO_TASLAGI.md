# U5 — "Every Asteroid That Passed Closer Than the Moon" senaryo taslağı

Durum: veri + modeller + 20 test hazır (`hesap/u5_modeller.py`, `hesap/test_u5_modeller.py`, 20/20 GEÇTİ).
Veri: NASA/JPL CAD, SBDB, Fireball, Sentry API'leri (erişim 2026-12-05T02:48Z). Kaynak dökümü: `hesap/referans/indirilen_u5/KAYNAKLAR.md`.
Yükleme/yayın yok; her video ayrı açık onay ister.

## Çalışma başlığı
- EN: **1,669 Asteroids Passed Closer Than the Moon. Here Is Every One.**
- TR: **Ay'dan Daha Yakından Geçen 1.669 Asteroit. Hepsi, Tek Tek.**

(Raporun önerdiği "Nearly Hit Earth" ifadesi bilerek yumuşatıldı: çoğu kayıt metre boyutunda, atmosferde yanacak cisimler. Korku dili yok.)

## Ana fikir
Kayıt sayısı yıldan yıla patlıyor: 1990'larda on yılda 13, 2020'lerde 1.026. Ama bu asteroitlerin değil **bakışımızın** artışı.
1900–1999 kayıtları o yıllarda görülmedi; sonradan keşfedilen cisimlerin yörüngesinden geriye hesaplandı. Video bu ayrımı merkeze koyar.

## Elimizdeki sayılar

| İddia | Değer | Sınıf | Dayanak |
|---|---|---|---|
| ≤ 1 Ay mesafesi yaklaşma, 1900–5 Ara 2026 | 1.669 | ÖLÇÜLDÜ | JPL CAD |
| On yıllara göre | 1990'lar 13 → 2000'ler 101 → 2010'lar 442 → 2020'ler 1.026 | ÖLÇÜLDÜ | JPL CAD (1900–1999 geriye hesap) |
| 2025 yılı | 189 | ÖLÇÜLDÜ | JPL CAD |
| En yakın (çarpmayan) | 2025 UC11, 30 Eki 2025, yüzeyden 228 km, 11,4 km/s | ÖLÇÜLDÜ | JPL CAD; Güney Pasifik üstü (Wikipedia) |
| 2025 UC11 boyutu | ≈ 0,4–0,9 m | KABA | H = 34,06, yansıtıcılık 0,05–0,25 |
| 2020 VT4 | 375 km (Wikipedia 370), 15 saat SONRA keşif | ÖLÇÜLDÜ | JPL CAD + SBDB ilk gözlem 14 Kas, test GEÇTİ |
| 2020 VT4 boyutu | ≈ 5–11 m | KABA | H = 28,61 |
| Enerji korunumu | 1.655 kaydın tümünde JPL v_rel = √(v∞² + 2GM/r), fark < %0,01 | HESAPLANDI | test GEÇTİ |
| Kütleçekim odaklaması | v∞ 12 km/s → Dünya'nın etkin hedef yarıçapı ×1,37 | HESAPLANDI | |
| Chelyabinsk (15 Şub 2013) | 441 kt, 18,6 km/s, önceden görülmedi | ÖLÇÜLDÜ | JPL Fireball; Wikipedia |
| Chelyabinsk boyutu | 18,3 m (Wikipedia 17–20), ≈ 10.700 t (Wikipedia ~10.000) | HESAPLANDI | 2E/v², yoğunluk 3.300 kg/m³ VARSAYIM; test GEÇTİ |
| Ateş topu kayıtları | 1.074 (1988–) | ÖLÇÜLDÜ | JPL Fireball |
| Apophis, 13 Nis 2029 | merkezden 38.011 km, yüzeyden 31.633 km (Wikipedia 31.600), GEO halkasının içinde, 340 m | ÖLÇÜLDÜ/HESAPLANDI | JPL CAD/SBDB; çıplak gözle görülebilir (Wikipedia) |
| H → çap | Apophis: formül + ölçülmüş albedo 0,35 → 342 m (JPL 340) | HESAPLANDI | test GEÇTİ |
| 2024 YR4 | çarpma olasılığı tepe %3,1 (18 Şub 2025), 23 Şub'da 2032 dışlandı | ÖLÇÜLDÜ | Wikipedia |
| 2008 TC3 | önceden tahmin edilen ilk çarpma (7 Eki 2008) | ÖLÇÜLDÜ | Wikipedia |
| Bilinen cisimlerin gelecek ≤ 1 LD geçişleri (2100'e kadar) | 71 | ÖLÇÜLDÜ | JPL CAD |
| Sentry risk listesi | 2.265 cisim; %98,6 < 1/1000; en yüksek 2010 RF12 ≈ 0,10 (≈7 m); ≥140 m hepsi < 1/1000; Torino > 0 yok | ÖLÇÜLDÜ | JPL Sentry, test GEÇTİ |

**Yapılmayacak / veri yok:** hasar ve kayıp tahmini; kendi çarpma olasılığı hesabı; tüm kayıtlar için "kaç tanesi geçtikten sonra keşfedildi" oranı
(her cisim için ayrı SBDB sorgusu gerekir; yalnızca örnek olaylar gösterilir).

## Tam video akışı (hedef EN ≈ 2.000 sözcük, 14–16 dk)
1. **Kanca** — 2020 VT4: 375 km, uzay istasyonu yüksekliği; 15 saat sonra fark edildi.
2. **Kurallar** — her nokta bir JPL kaydı; geriye hesap / gözlem ayrımı; etiketler.
3. **Ay mesafesi ölçeği** — Dünya, GEO halkası, Ay; 1 LD = 384.399 km.
4. **Sayaç: 1900'den bugüne** — noktalar yıl yıl yanar; 2000 öncesi soluk (geriye hesap).
5. **Patlama neden?** — tarama teleskopları; aynı gökyüzü, daha iyi gözler.
6. **En yakın on** — tablo: tarih, yükseklik, hız, boyut aralığı.
7. **Ne kadar büyükler?** — H'den çap; yansıtıcılık belirsizliği neden 2 kat aralık verir.
8. **Atmosfer kalkanı** — metre boyutlular ateş topu olur; JPL'nin 1.074 ateş topu.
9. **Chelyabinsk** — 18 m, 441 kt; görülmeden geldi.
10. **Hız nereden geliyor?** — enerji korunumu, kaçış hızı, 1.655 kayıtla doğrulama.
11. **Dünya çeker** — kütleçekim odaklaması.
12. **Önceden görülenler** — 2008 TC3, 2024 XA, 2025 UC11 (7 saat önce).
13. **2024 YR4** — %3,1'den sıfıra: olasılıklar neden önce yükselir sonra düşer.
14. **Apophis 2029** — GEO'nun içinden; çıplak gözle.
15. **Gelecek** — bilinen 71 geçiş; Sentry listesi.
16. **Kapanış** — sayı artıyor çünkü bakıyoruz.

## Pilot (60–90 sn)
kanca (2020 VT4) → sayaç (on yıllar, geriye hesap notu) → en yakın (2025 UC11, boyut) → Chelyabinsk → Apophis 2029 → kapanış.
