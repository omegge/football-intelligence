# U7 (şehir tahliyesi) kaynakları — fizibilite aşaması (erişim: bkz. erisim_zamani.txt, 2026-12-06)

## İndirilen (en.wikipedia.org ham metin, wiki/)
Hurricane_Rita, Hurricane_Rita_evacuation, Hurricane_Katrina, Effects_of_Hurricane_Katrina_in_New_Orleans, 1979_Mississauga_train_derailment,
Pripyat, Chernobyl_disaster, Hurricane_Irma, Hurricane_Floyd, Fukushima_nuclear_accident, 2016_Fort_McMurray_wildfire, Emergency_evacuation, Highway_Capacity_Manual.

## Gerçek tahliyelerden doğrulanmış ilk sayılar (Wikipedia, kaynak cümleleri ham metinde)
- Mississauga 1979: 284.000 nüfustan yaklaşık 218.000 kişi 20 saatten kısa sürede tahliye edildi.
- Rita 2005: 2,5–3,7 milyon kişi (çoğu Houston bölgesi); otoyollar kilitlendi, planlanmamış ters yön (contraflow) I-10 ve I-45'te uygulandı.
- Katrina 2005: New Orleans sakinlerinin tahmini %80'i fırtınadan önce ayrıldı; I-10 ters yön planı.
- Floyd 1999: 5 eyalette 2,6 milyon kişiye tahliye emri.
- Fort McMurray 2016: yaklaşık 88.000 kişi.
- Pripyat 1986: 49.360 nüfus, 27 Nisan'da tahliye (süre bu sayfalarda yok).

## Erişilemeyen
- OpenStreetMap Overpass API (overpass-api.de): ağ izni eklendi, ama bağlantı tünel içinde kesiliyor (connection reset). Zorlanmadı.
- NRC NUREG/CR-7002 PDF (www.nrc.gov/docs/...): sunucu "Access Denied" (CDN bot koruması). Kural gereği aşılmadı.
  Yöntem yalnızca NRC sayfalarının arama özetinden biliniyor: ETE = acil planlama bölgesinin (yaklaşık 16 km yarıçap) boşaltılma süresi;
  karar için tipik olarak %90 tahliye süresi kullanılır. Rev. 0: Kasım 2011 (Sandia), Rev. 1: Şubat 2021.

## Tahliye sırasında ölçülen yol akışı (OpenAlex kayıtları, özetler; erişim 2026-12-06)
- Dixit, Wolshon, Montz (2011), "Evacuation Traffic Dynamics and Development of Maximum Sustainable Evacuation Traffic Flow Rates",
  TRB 90. Yıllık Toplantı (OpenAlex W277532857). Ivan 2004, Katrina 2005, Gustav 2008 sayım verisi.
  Özetten: sürdürülebilir azami tahliye akışı (MSEFR) ters yön (contraflow) yokken 600 araç/saat/şerit, contraflow ile 800–1000 araç/saat/şerit.
  Kısa süreli azami akış normal zirveye göre kırsalda ~%10, kentte ~%15, contraflow'da ~%30 düşük.
- Dixit & Wolshon (2014), "Evacuation traffic dynamics", Transportation Research Part C 49:114–125, doi 10.1016/j.trc.2014.10.014 (kapalı erişim; yalnızca künye).
- Borody, Kinateder, Bénichou, Wong (2026), "A Multi-Source Reconstruction of the 2024 Jasper Wildfire Complex Evacuation and Reentry Periods",
  Transportation Research Interdisciplinary Perspectives 36:101861, doi 10.1016/j.trip.2026.101861 (açık erişim, CC BY-NC-ND).
  Özetten: tek şeritli kırsal karayolunda saatler süren zirve tahliye akışı ~800 araç/saat; tahliye ~8 saat, tek çıkış yolu sınırlıyor.

## OSM çıkış kapasitesi — durum (2026-12-07)
BBBike kesitleri (oluşturma: 6 Ara 2026 05:45 UTC) indirildi. İdari sınırı kesitin içinde TAM olan bölgeler:
- Greater London (rel 175342), Paris şehri (7444), Paris + iç halka 92/93/94 (7444,7449,7389,7458), Berlin (62422),
  New York City (175905; OSM sınırı denize taşıyor, ama bütün kara geçişleri kesit içinde), Manhattan (8398124), Seul (2297418).
Sınırı kesite SIĞMAYAN (BBBike kesiti yalnızca merkez dikdörtgen): Moskova, İstanbul (il), Mexico City (CDMX), Los Angeles (şehir), Tokyo (23 özel bölgenin 15'i tam).
- download.geofabrik.de ağ iznine eklendi (kullanıcı onayı), ama bağlantı TLS el sıkışmasında kesiliyor (vekil: ws_closed_mid_exchange). Zorlanmadı.
- download.openstreetmap.fr: vekil 403 (izinli değil). İstenmedi.
- en.wikipedia.org: çok sayıda ardışık istek sonrası "Wikimedia Error" (hız sınırı). Hata sayfaları silindi, yeniden denenmedi.

### Yöntem düzeltmesi (test sonucu)
İlk "radyal açı" filtresi Manhattan testinde George Washington, Williamsburg, Alexander Hamilton köprülerini yanlışlıkla eledi (uzun ince ada).
Yerine "sıyırma" testi kondu: çıkıştan sonra aynı yol 10 km içinde gidiş yönünde geri giriyorsa sayılmaz. Manhattan çıkış listesi,
Wikipedia "List of bridges and tunnels in New York City" ile karşılaştırıldı: ana köprü/tünellerin hepsi var; Third Avenue Bridge yalnızca
Manhattan'a giriş yönlü olduğu için doğru olarak dışarıda. Radyal sonuç alt sınır olarak raporda duruyor.

### Araç sahipliği (Wikipedia ham metin, kaynak cümleleri wiki/ içinde)
- New York City: hanelerin %54'ü araçsız (2021 American Community Survey, Transportation_in_New_York_City). Manhattan: ~%75 araçsız (aynı sayfa).
- Berlin: 2013'te 1000 kişiye 377 otomobil; 1,344 milyon motorlu taşıt kayıtlı (Amt für Statistik Berlin-Brandenburg, 2013 — eski veri).
- Londra, Paris, Seul: Wikipedia sayfalarında araç sahipliği sayısı bulunamadı → şimdilik "veri yok".

## Beş şehir daha: BBBike bölge PBF dosyaları (2026-12-07)
download.bbbike.org/osm/planet/sub-planet-daily/ dosyaları akışla okundu (hesap/u7_pbf.py; diske yazılmadı). Dosya başlığı zamanı: 2026-12-07T00:00:00Z.
- europe-southeast (5,0 GB) → İstanbul ili (rel 223474), europe-east (11,6 GB) → Moskova şehri (102269),
  north-america (20,3 GB) → Los Angeles şehri (207359) + Ciudad de México (1376330), asia (19,7 GB) → Tokyo'nun 23 özel bölgesi (23 ilişkinin birleşimi).
- Doğrulama: aynı okuyucu Berlin-Brandenburg dosyasıyla çalıştırıldı; Berlin sonucu GeoPackage yoluyla birebir aynı (alan 887,6 km², bütün sınıflarda geçiş/şerit sayıları, ray geçişleri).
- Kapsama: İstanbul ve Tokyo'da sınırın deniz kısmı kutu kenarına 0,05°'den yakın olduğu için otomatik bayrak "False"; ama bütün sınır üyelerinin bütün düğümleri kutu içinde
  ve bütün kara geçişleri kutu kenarından ≥ 0,07° içeride (elle kontrol edildi).
- İstanbul'un OSM il sınırı denizi içerir (11.269 km²; kara alanı ~5.343 km²). Karadan çıkış: batıda O-3, D100, D110, D567, D020; doğuda O-4, O-7, D100, Şile/Gebze yolları.

## Yorum uyarısı (videoya girmeli)
"Sınırdan çıkmak" idari bölgeden çıkmak demektir, güvenli bölgeye varmak değil. Paris şehri ve LA şehri gibi komşu belediyelerle iç içe sınırlarda
çok sayıda cadde sınırı keser (LA: 278 ana şerit) — bu, gerçek bir bölgesel tahliyenin kapasitesini abartır.
