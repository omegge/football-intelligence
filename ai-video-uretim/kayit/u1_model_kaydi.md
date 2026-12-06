# U1 model kaydı: varsayımlar, belirsizlikler, sınırlılıklar

**Konu:** *What If the Moon Orbited at Half the Distance?*

**Kod:**
- `hesap/u1_modeller.py`: modeller
- `hesap/test_u1_modeller.py`: testler
- `src/veri/u1_modeller.json`: çıktılar

**Test sonucu:** 13/13 geçti (`kayit/u1_model_testleri.json`).

**Sabitler:** NASA NSSDC Fact Sheets (Ay, Dünya, Güneş) ve CODATA 2018 G. İndirilen sayfalar: `hesap/referans/`.

## 1. Sınıflar

Videoda her iddia bu dört sınıftan birine aittir ve ekranda öyle işaretlenir.

| Sınıf | Anlamı | Ekranda nasıl gösterilir |
|---|---|---|
| **ANALİTİK** | Kapalı formül + ölçülmüş sabitler | "calculated" |
| **SAYISAL** | Kendi N-cisim simülasyonumuz (Güneş–Dünya–Ay) | "simulated" |
| **ÖLÇEKLEME** | Bugünkü ölçümün kuvvet yasasıyla ölçeklenmesi; büyük belirsizlik | "rough estimate" / "order of magnitude" |
| **GÖRSEL** | Yalnızca canlandırma; sayı iddiası yok | "illustration" / "exaggerated" |

## 2. Sonuçlar ve bağımsız testler

| İddia | Değer (yarı mesafe) | Sınıf | Bağımsız test | Test sonucu |
|---|---|---|---|---|
| Gelgit kuvveti | 8× | ANALİTİK | Ters küp yasası (tanım) | — |
| Ay'ın yıldızlara göre dolanım süresi | 9,65 gün | ANALİTİK + SAYISAL | Kepler formülü bugünkü süreyi 27,285 gün buluyor (NASA: 27,3217, fark %0,14). N-cisim simülasyonu ortalama mesafe 384.400 km'ye ayarlanınca 27,303 gün buluyor (fark %0,07; Güneş etkisini yakalıyor). Yarı mesafede simülasyon 9,649 gün, Kepler 9,647 gün. | GEÇTİ |
| Evrelerin tekrar süresi (sinodik ay) | 9,91 gün | ANALİTİK | Formül bugün için 29,531 gün buluyor (NASA: 29,53) | GEÇTİ |
| Teorik ay gelgiti (düzgün küresel okyanus, kara yok) | 0,54 m → 4,28 m | ANALİTİK | Formül bugün için 53,5 cm buluyor (Wikipedia "Tide": "about 54 centimetres") | GEÇTİ |
| Tam tutulma gölgesinin genişliği | ~1.750 km (bugün en fazla ~270 km) | ANALİTİK | En elverişli bugünkü koşulda 272 km (Wikipedia: 267 km) | GEÇTİ |
| En uzun tam tutulma | ~31 dk (±%25) | ANALİTİK | Bugünkü en elverişli koşulda 7,8 dk (Wikipedia: "over 7 minutes", rekor ~7,5 dk) | GEÇTİ |
| Halkalı tutulma | Artık olmaz (Ay 1,04° > Güneş 0,53°) | ANALİTİK | Ortalama mesafede tam gölgenin bugün yüzeye ulaşmadığı (yani halkalı tutulma olduğu) doğru üretiliyor | GEÇTİ |
| Gökyüzündeki görünür alan | 4× | ANALİTİK | Geometri | — |
| Dolunay ışığı | 0,2–0,4 lüks | ÖLÇEKLEME | Bugünkü 0,05–0,1 lüks (Wikipedia "Moonlight") × 4 | — |
| Yörünge kararlılığı | Kararlı; yarıçap 60 gün boyunca 191.763–192.572 km arasında kalıyor | SAYISAL | Enerji korunumu hatası 3×10⁻¹⁵. Yörünge Hill küresinin üçte birinin (≈499.000 km) içinde. | GEÇTİ |
| Parçalanma (Roche) riski | Yok: 192.200 km, Roche sınırı (9.500–18.400 km) çok uzakta | ANALİTİK | Formül | GEÇTİ |
| Gelgit sürtünmesi (tork) | ~64× | ÖLÇEKLEME | Tork mesafenin 6. kuvvetiyle ters orantılı (a⁻⁶), aynı k₂/Q varsayımıyla | Yalnızca büyüklük mertebesi |
| Günün uzaması | ~150 ms/yüzyıl (bugün gelgit kaynaklı ~2,3) | ÖLÇEKLEME | Stephenson ve arkadaşları 2016'nın değeri × 64 | Yalnızca büyüklük mertebesi |
| Ay'ın uzaklaşması | ~1,7 m/yıl (bugün 3,8 cm/yıl) | ÖLÇEKLEME | Lunar Laser Ranging ölçümü × 2^5,5 | Yalnızca büyüklük mertebesi |

## 3. Varsayımlar

1. **Senaryonun kendisi:** Ay "bir anda" yarı mesafeye konuluyor ve dairesel yörüngeye oturuyor. Bunun fiziksel olarak nasıl olacağı modellenmiyor; bu bir düşünce deneyi.
2. **Yörünge geometrisi:** Ay'ın yörüngesi analitik modellerde dairesel. N-cisim simülasyonu ekliptik düzlemde ve Ay'ın yörünge eğikliği (5,1°) dahil değil.
3. **Gelgit modeli:** Denge gelgiti: kara yok, derinlik düzgün, okyanus anında dengeye geliyor.
4. **Gelgit sürtünmesi:** Ölçeklemeler, sürtünmeyi belirleyen k₂ ve Q değerlerinin değişmediğini varsayıyor. Gerçekte Q frekansa ve okyanus havzalarının rezonansına bağlı.
5. **Tutulma süresi:** Gözlemci ekvatorda, Ay'ın yörüngesi ekvator düzleminde. Dünya'nın eğriliği ve gölgenin eğik düşmesi ihmal edildi.

## 4. Bilinçli olarak YAPILMAYANLAR

- **Şehir bazlı su baskını ya da kıyı gelgiti tahmini.** Kıyı gelgitleri havza rezonansına, deniz tabanı şekline (batimetri) ve kıyı geometrisine bağlıdır. Bugün aynı ay kuvveti altında bazı kıyılarda gelgit neredeyse sıfırken Fundy Körfezi'nde ~16 m'dir. Denge gelgiti bu bilgiyi vermez. Videoda yalnızca "teorik açık okyanus gelgiti" gösterilir ve kıyı gelgitlerinin "farklı ve tahmin edilemez" olduğu söylenir.
- **Deprem ve volkanizma tahmini.** Yer kabuğu gelgitleri ile deprem tetiklenmesi arasındaki ilişki zayıf ve tartışmalı. Sayısal iddia yok.
- **İklim, gece canlıları, insan biyolojisi.** Model yok, iddia yok. Yalnızca nitel ve dikkatli bir dille ("could", "scientists would expect") anılabilir; pilotta kullanılmadı.
- **Tutulma sıklığı.** Düğüm presesyonu modeli olmadan hesaplanamaz; iddia yok.

## 5. Belirsizlik ifadeleri (videodaki dil)

| Sınıf | Kullanılacak dil |
|---|---|
| ANALİTİK | "calculated", "would be"; değer + birim |
| SAYISAL | "our simulation shows" |
| ÖLÇEKLEME | "roughly", "on the order of", "a rough estimate". Ekranda "≈" ve "order of magnitude" etiketi |
| GÖRSEL | "exaggerated for visibility" etiketi zorunlu |

## 6. Kaynaklar

- NASA NSSDC Moon, Earth ve Sun Fact Sheets (nssdc.gsfc.nasa.gov/planetary/factsheet/), erişim 2026-11-30.
- Wikipedia: "Tide" (teorik gelgit ~54 cm), "Solar eclipse" (267 km, >7 dk), "Lunar Laser Ranging experiments" (3,8 cm/yıl), "Moonlight" (0,05–0,1 lüks). Erişim 2026-11-30. Ham sayfalar `hesap/referans/` klasöründe.
- Stephenson, Morrison, Hohenkerk (2016), Proc. R. Soc. A 472: gelgit kaynaklı gün uzaması ~2,3 ms/yüzyıl. Bu oturumda **doğrudan indirilip okunmadı**; literatür değeri olarak kullanıldı.
- CODATA 2018 G = 6,67430×10⁻¹¹.
