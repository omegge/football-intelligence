# U3 — "What If You Fell Into Jupiter?" senaryo taslağı

Durum: modeller + 17 test hazır (`hesap/u3_modeller.py`, `hesap/test_u3_modeller.py`, 22/22 GEÇTİ; tam video ekleri: bağıl giriş hızı 55,7 km/s, basıklık, tropopoz, süperkritik eşik → 13 bar ≈ 103 km). Pilot (60–90 sn) üretimde.
Kaynak dökümü: `hesap/referans/indirilen_u3/KAYNAKLAR.md`. Yükleme/yayın yok; her video ayrı açık onay ister.

## Varsayım
70 kg insan, Io'nun yörünge uzaklığında (421.800 km, 5,9 Jüpiter yarıçapı) Jüpiter'e göre **durgun** bırakılır ve dikey düşer.
Dönme, rüzgâr ve yörünge hızı giriş hesabına katılmaz (tam videoda ayrı bölümde etkileri sayısal olarak gösterilecek).

## Elimizdeki sayılar (model / kaynak)

| İddia | Değer | Sınıf | Dayanak |
|---|---|---|---|
| Kaçış hızı | 59,53 km/s (NASA 59,5) | HESAPLANDI | √(2GM/R), test GEÇTİ |
| Io uzaklığından düşüş süresi | 7 sa 17 dk | HESAPLANDI | radyal Kepler, sayısal integralle doğrulandı |
| Bir saat kala hız → çarpma hızı | 25,9 → 54,3 km/s | HESAPLANDI | enerji korunumu |
| Yüzey çekimi (dönme yok) | 24,79 m/s²; tartı ekvator 165 kg, kutup 193 kg | HESAPLANDI / ÖLÇÜLDÜ | NASA g_ekv, g_kutup |
| Kinetik enerji | 1,47 GJ/kg; 70 kg → 25 ton TNT | HESAPLANDI | v²/2 |
| Buharlaşma enerjisinin katı | ×584 | HESAPLANDI | 37→100 °C + buharlaşma (su) |
| Tepe yavaşlama (dikey) | ≈ 2.000 g (Allen–Eggers 2.040; sayısal 2.060) | KABA TAHMİN | izotermal atmosfer, H = 27 km; kütleden bağımsız (test) |
| Tepe yüksekliği | ≈ 100 km (1 bar üstü) | KABA TAHMİN | ρ* = β/H, β = 100 kg/m² |
| 10 g'nin üstünde geçen süre | 15,7 sn | SİMÜLE EDİLDİ | |
| 22 bar derinliği | 136 km (Galileo ölçümü 132 km) | HESAPLANDI | kuru adyabat + hidrostatik, test GEÇTİ (%3) |
| 22 bar sıcaklığı | ≈ 410 K (≈ 140 °C) | KABA TAHMİN | Seiff 1996: 0,41–24 bar kuru adyabat |
| 100 °C düzeyi | ≈ 113 km, 15,4 bar | KABA TAHMİN | |
| Limit hız | 1 bar 169 m/s, 5 bar 96, 22 bar 57 m/s | HESAPLANDI | 70 kg, CdA 0,7 m² |
| 1 → 22 bar iniş | 26 dk (CdA ±%50 → 18–32 dk) | SİMÜLE EDİLDİ | |
| Galileo | 7 Ara 1995; ≈48 km/s; 339 kg; kalkan 14,6 → 5,1 cm; 57,6 dk veri; 22 bar / 132 km | ÖLÇÜLDÜ | Wikipedia (birincil kaynaklara atıfla) |
| Metalik hidrojen | > 10.000 km derinlik | LİTERATÜR | Wikipedia "Atmosphere of Jupiter" |

**Veri yok (kullanılmayacak):** Galileo'nun ölçülen tepe g değeri, uçuş yolu açısı, 22 bar'daki ölçülen sıcaklık (açık birincil kaynakta doğrulanamadı).

## Tam video akışı (hedef EN ≈ 2.100 sözcük, 14–16 dk)

1. **Kanca** (0:00) — yer yok; ilk çarptığınız şey hava, 54 km/s.
2. **Kurallar ve etiketler** — durgun bırakılma, dikey düşüş; HESAPLANDI / SİMÜLE / KABA / ÖLÇÜLDÜ / LİTERATÜR.
3. **Jüpiter ne kadar büyük** — ekvator 71.492 km, basıklık (kutup 66.854 km), dönüş 9 sa 55 dk, ekvatorda 12,6 km/s.
4. **Düşüş** — 7 sa 17 dk; hız eğrisi; son saat.
5. **Kaçış hızı neden 59,5** — sonsuzdan düşen cisim; Io'dan düşüş farkı.
6. **Dönen atmosfer** (yeni model gerekecek) — dikey düşüşte atmosfere göre bağıl hız √(54,3² + 12,6²); Galileo neden 48 km/s ile girdi
   (dönüş yönünde, sığ açı) — açı "veri yok" olduğu için yalnızca nitel; sayı verilmez.
7. **Hava karşı koyuyor** — Allen–Eggers sezgisi: tepe yavaşlama kütleden bağımsız; insan vs sonda eğrisi.
8. **Ne kadar sürer** — 10 g üstü 15,7 sn; tepe ~100 km.
9. **Enerji** — 25 ton TNT; ×584 buharlaşma; göktaşı.
10. **Galileo sondası** — 1995; ısı kalkanı; paraşüt; 57,6 dk.
11. **Bulutların içi** — 1 bar'da 165 K (−108 °C), 0,16 kg/m³; rüzgâr ≤150 m/s (NASA).
12. **Limit hız ve iniş** — 169 → 57 m/s; 1→22 bar 26 dk (varsayımlı bir insan "kalsaydı").
13. **Isınma** — kuru adyabat; 100 °C ≈ 113 km; 22 bar ≈ 140 °C (kaba).
14. **Galileo'nun sustuğu yer** — 132 km / 22 bar.
15. **Yüzey neden yok** — 33 K ve 13 bar üstünde süperkritik hidrojen (literatür); gaz-sıvı sınırı yok.
16. **Daha derin** — metalik hidrojen > 10.000 km (literatür); iç yapı modeli YOK — sayı uydurulmaz.
17. **Ağırlığınız** — tartı ekvator 165 kg, kutup 193 kg (yer olmasa bile).
18. **Modellemediklerimiz** — ablasyon, plazma, ışınım ısınması, biyoloji, 22 bar altı sıcaklık profili.
19. **Nasıl hesapladık** — 17 test listesi.
20. **Kapanış** — tabanı olmayan bir dünya.

## Tam video için eklenecek modeller
- Dönen atmosfere göre bağıl giriş hızı (enlem fonksiyonu) + test.
- 1 bar üstü sıcaklık profili (tropopoz 0,1 bar / 110 K, Wikipedia) için basit iki katman; yalnızca canlandırma eğrisi için.
- Süperkritik eşik (33 K, 13 bar) — LİTERATÜR etiketi.
