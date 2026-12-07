# U7: "How Long Would It Take to Evacuate a City?" (Bir şehri boşaltmak ne kadar sürer?)

Durum: pilot (yaklaşık 90 sn, EN + TR) üretimde. Tam video (14–16 dk) için aşağıdaki iskelet önerilir.
**Yükleme ve yayın yok.** Her yükleme için önce `--dry-run` çalışır ve açık onay gerekir.

## Kanıt zinciri

Her sayı şu zincirden gelir:

| Halka | Dosya | Doğrulama |
|---|---|---|
| Araç sayısı | `hesap/referans/indirilen_u7/u7_talep.json` | Her şehrin kaynak cümlesi kayıtlı. Tokyo, Londra ve Moskova birincil belgeden alıntılandı (`resmi/kanit_alintilar.md`). |
| Çıkış şeridi | `cikis_*.json` (`hesap/u7_veri.py`) | OSM idari sınırını dışarı doğru geçen motorway/trunk/primary yolları; sıyırma geçişleri hariç. Manhattan köprü ve tünel listesiyle sınandı. Berlin iki ayrı veri yolundan birebir aynı çıktı. |
| Akış | Dixit, Wolshon, Montz 2011 (TRB) | Kasırga tahliyelerinde ölçülen 600 araç/sa/şerit. Ters yönde 800 (yalnızca otoyol şeritlerine uygulandı). |
| Model | `hesap/u7_model.py` | Nokta-kuyruk (dar boğaz), Rayleigh dağılımlı kalkış, %90 boşalma süresi (NRC ETE uzlaşımı). 6/6 test geçti. |
| Video verisi | `src/veri/u7_modeller.json` (`hesap/u7_video_veri.py`) | Yeni sayı üretmez, yalnızca kopyalar ve birim çevirir. Haritadaki şerit toplamı, hesaptaki şerit sayısıyla `assert` ile eşlenir. |
| Denetim | `uretim/denetim.py` | Senaryodaki her iddia modeldeki değerle karşılaştırılır (%2 tolerans). |

## Sonuçlar

Senaryo: araçların %90'ı 12 saat içinde yola çıkar; yalnızca ana yollar kullanılır. Süre, araçların %90'ının sınırı geçtiği andır.

| Şehir | Araç | Ana çıkış şeridi | Süre | Ters yön | Tüm yollar |
|---|---|---|---|---|---|
| Los Angeles | 1,11 mn (alt sınır, türetilmiş) | 278 | 12 sa | 12 sa | 12 sa |
| Paris (şehir) | 0,55–0,60 mn | 80 | 12–12,6 sa | 12 sa | 12 sa |
| Tokyo (23 ilçe) | 1,59 mn (kei hariç, alt sınır) | 96 | 25,4 sa | 16,2 sa | 14,7 sa |
| Seul | 3,18 mn | 143 | 33,8 sa | 22,1 sa | 23,5 sa |
| Londra | 2,6 mn | 116 | 34,0 sa | 23,4 sa | 21,6 sa |
| New York | 1,9–2,24 mn | 69 | 41,6–49,0 sa | 21,4–25,1 sa | 27,2–31,9 sa |
| Berlin | 1,23 mn | 39 | 47,6 sa | 26,7 sa | 20,0 sa |
| Moskova | 3,94–4,19 mn | 113 | 52,6–55,9 sa | 45,3–48,2 sa | 20,8–22,0 sa |
| Mexico City | 6,47 mn (tüm motorlu) | 81 | 120 sa (5 gün) | 73,4 sa | 37,3 sa |
| İstanbul (il) | 3,79–4,13 mn | 27 | 210,8–229,2 sa (8,8–9,5 gün) | 130–142 sa | 93–102 sa |

Veri yok: Manhattan ve Paris + iç halka (araç sayısı bulunamadı). Bu bölgeler için süre **hesaplanmadı**.

## Zorunlu uyarılar

Bunlar videoda hem söyleniyor hem ekranda görünüyor:

1. Sayılar en iyi durumu gösterir: kaza yok, yakıt molası yok, her şerit her an dolu. Gerçek tahliye daha yavaştır. Rita 2005'te kuyruklar 100 milin üzerine çıktı.
2. İdari sınırı geçmek güvende olmak demek değildir. Paris ve LA'nın sınırları komşu şehirlerle iç içe; bu yüzden hızlı görünüyorlar.
3. Hesapta yalnızca otomobiller var. Toplu taşıma, yaya, raylı sistem, feribot ve uçak hesaba katılmadı. İstanbul için deniz yolu ve raylı sistem büyük fark yaratabilir, ama bunun için veri ve model yok, o yüzden **hesaplanmadı**.
4. Araç sayıları şehirden şehre farklı tanımlara dayanır: binek otomobil, tüm motorlu taşıt ya da türetilmiş alt sınır. Bu yüzden ekranda aralık olarak gösterilir.

## Pilot metni (TR)

Kaynak: `uretim/u7_pilot_senaryo_yap.py`. EN metni aynı dosyada.

1. **Kanca:** Herkesin İstanbul'u arabayla terk etmesi gerektiğini düşünün. Bu yaklaşık 4 milyon araç demek ve her biri il sınırını geçmek zorunda. Ana yollarda dışarı giden yalnızca 27 şerit var. Her şey yolunda gitse bile, araçların onda dokuzunu çıkarmak yaklaşık 9 gün sürer.
2. **Yöntem:** Bunu nereden biliyoruz? Gerçek kasırga tahliyelerinde mühendisler araçları saydı. Sıkışmış bir otoyol şeridi saatte yaklaşık 600 araç taşıyor, daha fazla değil. Biz de her şehrin resmi araç sayısını aldık, OpenStreetMap'te sınırı geçen her ana yolu bulduk ve araçları yola çıkardık.
3. **Sıralama:** İşte 10 şehir, insanların çoğu 12 saat içinde yola çıkarsa. Los Angeles ve Paris: yaklaşık yarım gün. Tokyo: 1 gün kadar. Seul ve Londra: bir buçuk gün kadar. New York, Berlin ve Moskova: 2 gün kadar. Mexico City: 5. Ve İstanbul: yaklaşık 9.
4. **Darboğaz:** Neden İstanbul? Londra'dan daha fazla aracı var ama Londra'nın çıkış şeritlerinin dörtte birinden azına sahip: 116'ya karşı 27. Sorun araçlar değil. Sorun kapı.
5. **Uyarı:** Bunlar en iyi durum sayıları: kaza yok, yakıt molası yok, her şerit her an dolu. Ayrıca şehir sınırını geçmek güvende olmakla aynı şey değil. Paris ve Los Angeles kısmen sınırları merkeze sıkı çizildiği için hızlı görünüyor.
6. **Kapanış:** Bir şehir, çıkış yolu kadar büyüktür.

## Tam video iskeleti (öneri, 14–16 dk)

1. **Kanca (1 dk):** İstanbul haritası, 27 şerit, 9 gün.
2. **Kurallar (1 dk):** Ölçüldü / hesaplandı / canlandırma rozetleri; hasar ya da can kaybı tahmini yapılmaz.
3. **Gerçek tahliyeler (2 dk):** Mississauga 1979 (218.000 kişi, 20 saatten kısa). Rita 2005 (2,5–3,7 milyon kişi, 100 mili aşan kuyruk, tahliyeyle ilişkili yaklaşık 107 ölüm). I-45'te 30 millik kesimde 150.000 araç.
4. **Bir şerit ne taşır? (1,5 dk):** 600 araç/sa ölçümü. Normal trafikteki zirve akışla farkı (tahliyede %10–15 daha düşük; kaynak özeti).
5. **Yöntem (2 dk):** İdari sınır, OSM'den çıkış yolları, sıyırma testi (Manhattan köprüleri örneği), kalkış eğrisi, %90 kuralı.
6. **On şehir tek tek (5 dk):** Her şehre yaklaşık 30 sn: harita, çıkışlar, araç sayısı ve kaynağı, süre.
7. **Neler hızlandırır? (1,5 dk):** Ters yön (İstanbul 9 günden yaklaşık 5,5 güne) ve tüm yollar (yaklaşık 4 güne).
8. **Sınırlar ve uyarılar (1 dk):** Yukarıdaki dört uyarı.
9. **Kapanış (0,5 dk).**
