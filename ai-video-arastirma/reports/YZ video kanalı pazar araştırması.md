# YZ video kanalı pazar araştırması

*Hazırlanma: 2026-11-29 · Kapsam: YouTube (birincil), Instagram Reels, TikTok, Facebook (ikincil) · İngilizce ve Türkçe*
*Ham veri: `ai-video-arastirma/veri/` (CSV) · Betikler: `ai-video-arastirma/scripts/` · Araştırma notları: `ai-video-arastirma/research_notes/YZ video kanalı pazar araştırması/`*

> **Önemli:** Bu çalışmada hiçbir video üretilmedi, hiçbir kanal açılmadı, hiçbir ücretli hizmet kullanılmadı.

---

## 1. Yönetici özeti

1. **Önerilen kanal:** İngilizce, yüz göstermeyen, **"hesaplanmış görsel bilim"** kanalı. Varsayımsal senaryolar (What If), ölçek/karşılaştırma, harita animasyonu ve uzay konularını tek bir kimlikte birleştirir. Her senaryo gerçek veri ve gerçek fizikle **hesaplanır ve simüle edilir**. Ayırt edici iddiamız tahmin değil, kanıt ("We ran the numbers"). Çalışma adı önerileri: **Scale Lab**, **Computed**, **Real Scale**. Kesin isim sizin onayınıza bağlı.
2. **En güçlü 5 kategori** (100 üzerinden, temel ağırlıklarla):
   - Harita/coğrafya: 78,9
   - Matematik görselleştirme: 76,1
   - Görsel karşılaştırma: 70,8
   - Uzay: 67,1
   - What If: 67,0

   Bu beşli, rastgele ağırlıklarla yapılan 5.000 denemenin %91–100'ünde ilk 5'te kaldı; sıralama ağırlık seçimine karşı sağlam.
3. **Shorts gelir kaynağı değildir.** YouTube'un resmî blogunda yazdığına göre 1 Şubat 2027'den itibaren:
   - Yeni kanalların reklam gelirine girebilmesi için **son 365 günde 8.000 izlenme saati** ya da son 90 günde 20 milyon Shorts görüntülemesi gerekecek.
   - Shorts reklam payı yalnızca son 90 günde **10 milyon Shorts görüntülemesini geçen** kanallara verilecek.

   Kendi verimizde arama rafındaki Shorts'ların %59'u 1.000, %89,5'i 10.000 izlenmenin altında. **Gelir uzun videodan gelecek; Shorts yalnızca keşif aracı olacak.**
4. **Uzun ve derin videolar daha iyi performans gösteriyor.** Son 90 günde medyan izlenme:
   - 20–40 dakikalık videolar: 63.529
   - 8–12 dakikalık videolar: 8.306

   Bu farkı kısmen büyük kanalların uzun video yayınlaması açıklıyor olabilir; yine de 12–25 dakikalık ana videolar öneriyoruz.
5. **İngilizce kanal ana gelir kaynağı olmalı; Türkçe ek ses parçası olarak eklenmeli.** Örneklemimizdeki Türkçe kanalların son 90 gündeki medyan izlenmesi 1.755, İngilizce kanalların 12.563. Türkiye'nin reklam geliri tahminleri ABD'nin 4–30 katı altında. YouTube'un çok dilli ses parçası özelliğiyle aynı videoya Türkçe seslendirme eklemek neredeyse bedava bir ek kitle sağlar.
6. **En büyük politika riski şablon görünümü.** YouTube'un resmî politikası "şablonla yapılmış görünen" ve "birbirinin yerine geçebilecek" videoları gelirden çıkarıyor. Programatik üretim bu yüzden her videoda farklı bir görsel buluş ve gerçek bir hesaplama içermeli. Aynı kalıbı değişken değiştirerek tekrar tekrar basmak bu riskin tam karşılığıdır.
7. **Maliyet 0 $ ile yaklaşık 25 $/ay arasında.** Remotion (bireyler ve 3 kişiye kadar ekipler için ücretsiz), Three.js, Manim (MIT), Python, FFmpeg, ticari kullanıma izin veren ücretsiz bir seslendirme modeli (Chatterbox Multilingual, MIT) ve kamu verileri (Natural Earth, NASA, OpenStreetMap) yeterli. Ücretli YZ video yalnızca isteğe bağlı.
8. **Önceki fikrimiz "What If Earth Stopped Spinning for 5 Seconds?" doymuş durumda.** Bu başlığın birebir aynısı Shorts olarak zaten var ve **1.100 izlenmede kalmış**. Son 30 günde 20'den fazla benzer Shorts daha var ve çoğu 2.500 izlenmenin altında. Konu yalnızca farklı bir açıyla uzun video olarak değerlendirilebilir (bkz. bölüm 12).
9. **İlk 3 video:**
   - (1) *What If the Moon Orbited at Half the Distance? We Simulated 30 Days*
   - (2) *Every Rocket Ever Flown, Compared at True Scale*
   - (3) *How Anatolia's Borders Changed: 5,000 Years in 12 Minutes (Sourced Map Animation)*. Bu video Türkçe ses parçasıyla birlikte yayınlanır.
10. **Gerçekçi takvim:** İlk gelir büyük olasılıkla 6–12 ay sonra. Kapwing'in yüzsüz kanalı 1.000 aboneye yaklaşık 60 videoda ve 6 ayda ulaşmış (raporlanmış). Bütçeyi ve beklentiyi buna göre kurun.

---

## 2. Yöntem ve veri kapsamı

### 2.1 Toplanan veri

| Kaynak | Ne alındı | Hacim | Durum |
|---|---|---|---|
| YouTube arama sayfaları (herkese açık) | 21 kategori, 185 sorgu (İngilizce ve Türkçe), filtreler: bu hafta, bu ay, bu yıl | 3.402 video sonucu, **816 benzersiz kanal** | İzlenme kesin ya da yuvarlanmış; yayın tarihi göreli metinden **tahmin** |
| Kanal sayfaları (`/videos`) | Abone sayısı, toplam video sayısı, video süreleri | **315 kanal** (kategorilere dengeli dağıtılmış) | Abone sayısı YouTube'un yuvarladığı değer (ör. "83.6K"), yani **tahmin_yuvarlanmis** |
| Kanal RSS akışları | Son 15 video: kesin yayın tarihi, izlenme, beğeni (`starRating count`) | **4.284 video** | **Doğrulanmış** |
| Arama Shorts rafları | Shorts başlığı ve izlenmesi (tarih ve kanal bilgisi yok) | 2.171 benzersiz Shorts | İzlenme doğrulanmış ya da yuvarlanmış |
| Resmî politika sayfaları | support.google.com/youtube (72851, 1311392, 14328491, 12504220, 13429240, 7101720) ve blog.youtube'un 2027 YPP yazısı | 7 sayfa | **Doğrulanmış**, doğrudan alıntı (`research_notes/.../resmi_dogrulama.md`) |
| Web araştırması | Gelir/RPM, ikincil platformlar, vaka çalışmaları, Türkiye pazarı, teknik araçlar | 5 not dosyası | Çoğu **arama özetinden raporlanmış** (birçok site ağ politikasıyla kapalıydı) |

- **Toplama zamanı:** 2026-11-29, 01:00–01:50 UTC.
- **Son 7/30/90 gün dağılımı (RSS ile doğrulanmış 4.284 video):** 1.477 video son 7 günden, 1.592 video 8–30 gün önceden, 673 video 31–90 gün önceden, 542 video daha eski. Tüm kayıtlarda yaşlar `veri/videolar.csv` dosyasının `yas_penceresi` sütununda.
- **Kanal büyüklüğü:** 315 kanalın **148'i 10.000'den az**, 91'i 1.000'den az aboneli. Örneklem bilerek küçük kanallara ağırlık veriyor.

### 2.2 Veri sınıfları (CSV sütunları `*_durumu`)

- **dogrulanmis:** RSS'ten ya da sayfadan doğrudan okunan kesin değer.
- **tahmin / tahmin_yuvarlanmis:** Göreli tarihten ("4w ago") ya da yuvarlanmış sayıdan ("1.2M") türetilmiş değer.
- **veri_yok:** Erişilemeyen alan.

### 2.3 Sınırlılıklar (kararları etkiler)

1. **Yorum sayısı ve ilk saniyelerdeki dikkat çekme yöntemi ölçülemedi.** Video izleme sayfaları Google'ın bot doğrulamasına ("sorry" sayfası) yönlendirdi. Proje kuralı gereği bu engel aşılmadı, video da izlenmedi. Bu yüzden "ilk 3 saniye" önerileri ölçüme değil tasarım ilkelerine dayanıyor. Başlıktaki kanca türü ise başlık metninden sınıflandırıldı.
2. **Kategori ataması gürültülü.** Kanallar, en sık göründükleri arama sorgusunun kategorisine atandı. Bu yüzden bazı listelerde konu dışı kanallar var: uzay kategorisinde Roblox kanalı "truck", harita kategorisinde müzik kanalı "Highway 808", matematik kategorisinde okul koreografisi kanalı "Dijital Eğitim Atölyesi" gibi. Veriye dayalı alt puanlar bu gürültüyü taşıyor. İlk 5 kategori, veriyi tamamen dışarıda bırakan "sadece yargı" senaryosunda da ilk 6'da kalıyor (bölüm 3.3).
3. **TikTok ve Instagram verisi kazınmadı.** Bu iki platform giriş ve bot koruması gerektiriyor. İkincil platform bulguları politika sayfaları ve basın raporlarına dayanıyor.
4. **Bilgisayarınızın donanımı incelenemedi.** Bilgisayarınız oturuma bağlı değildi. Teknik bölüm donanım kademeleriyle yazıldı: yalnızca işlemci, orta seviye ekran kartı, güçlü ekran kartı.
5. **Puanların %60'ı yargıya dayanıyor.** İzlenme ve yeni kanal başarısı alt puanları veriden yüzdelik sıra olarak hesaplandı. Gelir, teknik, rekabet, maliyet ve sürdürülebilirlik alt puanları ise notlardaki kanıtlara dayanan koordinatör yargısıdır (`scripts/puanla.py` dosyasındaki `YARGI` tablosu). Gerekçeleri bölüm 3.2'de.
6. **Kategori bazlı üretim süreleri ve maliyetleri ölçülmüş değil, tahmin.** Gerçek bir deneme üretimi yapılmadı.

### 2.4 Kullanılan beceriler ve araçlar

- **Kullanıldı:**
  - `deep-research`: Araştırma planı ve 5 paralel web araştırması.
  - `dataviz`: Grafiklerin biçim ve renk kuralları.
  - Python (pandas, matplotlib) ile toplama, puanlama ve grafik betikleri.
- **Bu raporun yazımında ilkeleri uygulandı:** `video` (açılış kancası ve hikâye taslağı), `social-content` (30 günlük takvim), `remotion-best-practices` (üretim hattı).
- **Bilerek kullanılmadı:** Buzzy, fal.ai, OpenArt ve Canva bağlantıları. Bunlar kredi tüketen YZ görsel ve video üretim hizmetleri; onayınız olmadan kullanılmadı.

---

## 3. Kategorilerin karşılaştırmalı sıralaması

![Kategori puanları](../grafikler/kategori_puanlari.png)

### 3.1 Puan tablosu (temel ağırlıklar)

Ağırlıklar ve sütunlar:
- **İzl** = izlenme potansiyeli (20)
- **Yeni** = yeni kanalların başarı potansiyeli (20)
- **Gelir** = gelir potansiyeli (20)
- **Tekn** = teknik üretilebilirlik (15)
- **Rek** = rekabet avantajı (10)
- **Mal** = düşük üretim maliyeti (10)
- **Sürd** = uzun vadeli sürdürülebilirlik (5)

| Sıra | Kategori | **Toplam** | İzl | Yeni | Gelir | Tekn | Rek | Mal | Sürd | Kanal (küçük) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Harita/coğrafya | **78,9** | 16,0 | 14,4 | 14 | 13,5 | 7 | 10 | 4,0 | 16 (6) |
| 2 | Matematik görselleştirme | **76,1** | 12,0 | 13,1 | 16 | 13,5 | 7 | 10 | 4,5 | 14 (9) |
| 3 | Görsel karşılaştırma | **70,8** | 12,5 | 14,8 | 10 | 13,5 | 7 | 10 | 3,0 | 17 (8) |
| 4 | Uzay/astronomi | **67,1** | 12,4 | 8,2 | 16 | 12,0 | 5 | 9 | 4,5 | 16 (11) |
| 5 | What If (bilimsel varsayım) | **67,0** | 12,8 | 9,7 | 16 | 10,5 | 6 | 8 | 4,0 | 11 (7) |
| 6 | Psikoloji | 64,0 | 11,2 | 10,7 | 14 | 12,0 | 4 | 9 | 3,0 | 16 (4) |
| 7 | Ekonomi/finans | 62,3 | 5,8 | 5,0 | 18 | 13,5 | 6 | 10 | 4,0 | 16 (10) |
| 8 | Tatmin edici simülasyon | 60,9 | 16,2 | 13,7 | 4 | 12,0 | 5 | 8 | 2,0 | 18 (4) |
| 9 | Hayatta kalma senaryoları | 59,4 | 10,2 | 12,7 | 12 | 9,0 | 5 | 7 | 3,5 | 16 (10) |
| 10 | Tarih/alternatif tarih | 56,6 | 7,0 | 11,6 | 14 | 9,0 | 4 | 7 | 4,0 | 15 (9) |
| 11 | İnsan anatomisi | 56,2 | 11,2 | 11,9 | 12 | 7,5 | 4 | 6 | 3,5 | 12 (4) |
| 12 | Otomobil | 55,5 | 17,5 | 9,0 | 14 | 4,5 | 4 | 3 | 3,5 | 14 (3) |
| 13 | 3D fizik simülasyonu | 54,8 | 6,2 | 10,0 | 12 | 9,0 | 7 | 7 | 3,5 | 13 (6) |
| 14 | Mühendislik/makineler | 53,1 | 5,0 | 7,1 | 16 | 7,5 | 7 | 6 | 4,5 | 15 (11) |
| 15 | Teknoloji | 51,5 | 2,8 | 5,8 | 14 | 12,0 | 5 | 9 | 3,0 | 14 (12) |
| 16 | Okyanus/derin deniz | 50,3 | 2,0 | 5,8 | 14 | 10,5 | 6 | 8 | 4,0 | 17 (14) |
| 17 | Animasyon/komedi | 49,7 | 15,0 | 14,7 | 6 | 4,5 | 3 | 4 | 2,5 | 16 (7) |
| 18 | Dinozor/tarih öncesi | 45,3 | 7,9 | 11,5 | 8 | 6,0 | 4 | 5 | 3,0 | 16 (11) |
| 19 | Hayvanlar | 44,3 | 15,0 | 8,3 | 8 | 4,5 | 3 | 3 | 2,5 | 14 (4) |
| 20 | Gizem/korku | 40,0 | 11,2 | 5,8 | 8 | 6,0 | 3 | 4 | 2,0 | 16 (5) |

Kategoriye özgü bir arama kümesi olmadığı için "YZ ile üretilmiş video (genel)" sorgu grubu puanlamaya alınmadı.

**Veriye dayalı metrikler** (son 90 gün, RSS ile doğrulanmış, 3–90 günlük videolar; tamamı `veri/kategori_puanlari.csv`):

| Kategori | Medyan günlük izlenme / video | Uzun video medyanı | Shorts medyanı | Küçük kanal medyanı | Küçük kanal: ≥10K izlenen video payı | Küçük kanal kırılım oranı* | Küçük kanal başarısızlık oranı** |
|---|---|---|---|---|---|---|---|
| Harita/coğrafya | 1.423 | 16.054 | 36.257 | 14.250 | %61 | %83 | %17 |
| Matematik görsel. | 556 | 9.223 | 13.790 | 5.190 | %45 | %56 | %22 |
| Görsel karşılaştırma | 760 | 11.239 | 46.736 | 5.094 | %46 | %88 | %0 |
| Uzay | 1.534 | 102.315 | 807 | 175 | %16 | %45 | %64 |
| What If | 3.565 | 50.515 | 11.756 | 1.115 | %20 | %43 | %43 |
| Tatmin edici sim. | 1.546 | 17.075 | 50.835 | 8.191 | %46 | %100 | %0 |
| Animasyon/komedi | 2.004 | 5.784 | 35.731 | 8.837 | %46 | %100 | %14 |
| Ekonomi/finans | 86 | 4.676 | 57 | 60 | %0 | %0 | %70 |
| Teknoloji | 16 | 104 | 97 | 80 | %2 | %8 | %75 |
| Gizem/korku | 1.141 | 55.308 | 3.567 | 43 | %0 | %0 | %80 |

\*Kırılım: Kanalın en az bir videosu hem 10.000'den fazla izlenmiş hem de abone sayısının en az 5 katına ulaşmış.
\*\*Başarısızlık: Kanalın son videolarının medyan izlenmesi 100'ün altında.
Kategori başına küçük kanal sayısı 3–14 arasında; oranlar küçük örnekleme dayanıyor ve dikkatle okunmalı.

### 3.2 Kategori gerekçeleri

**1. Harita/coğrafya (78,9)**
- **Veri:** En güçlü küçük kanal kanıtı bu kategoride.
  - Map Empire: 5.910 abone, 18 video. "Evolution of Vietnam… (Map Animation)" 21 günde **533.900** izlendi; "Evolution of South Korea…" 14 günde 223.611.
  - Geography Unmapped: 782 abone. "The Philippines Is Not What You Think" 25 günde **492.514** izlendi.
- **Teknik:** D3-geo, Natural Earth (kamu malı) ve OpenStreetMap (atıf şartıyla) ile tamamen kodla ve CPU'da üretilebilir.
- **Gelir:** Eğitim ve bilim kitlesine yakın, ancak doğrudan RPM verisi yok. Bu yüzden 14/20.
- **Risk:** Hatalı sınırlar ve tarih iddiaları yorumda hızla yakalanır; kaynak gösterimi zorunlu.

**2. Matematik görselleştirme (76,1)**
- **Veri:** Az videoyla çok izlenme alan kanallar var.
  - HyperCubist Math: 8 video, 77.000 abone, tek videoda 2,5 milyon.
  - Margin: 20 video. "Give me One Hour and You'll *finally* Understand Calculus" 15 günde **235.580** izlendi; kanal normalinin 14 katı.
- **Gelir:** "Eğitim ve Bilim" nişi, ölçülmüş tek veri setinde (AIR, 300 kanal) **medyan 10,22 $ RPM** ile en yüksek niş. Brilliant gibi sponsorların ana hedefi.
- **Teknik:** Manim ve Motion Canvas ile en yüksek kalite tamamen kodla ulaşılabilir.
- **Zayıf yanı:** Kitle görece dar, üretim pedagojik emek istiyor.
- **Veri gürültüsü:** Türkçe örneklemde (Dijital Eğitim Atölyesi koreografisi 1,85 milyon) konu dışı videolar var; bu yüzden Türkçe matematik metrikleri kullanılmadı.

**3. Görsel karşılaştırma (70,8)**
- **Veri:** Küçük kanallarda kırılım oranı %88, başarısızlık oranı %0.
  - CompareX: 1.590 abone. "GIANT Monster Size Comparison" **1.122.454** izlendi.
  - ROX 1111: 6.780 abone. "Marvel Villains Ranked" 1.248.495 izlendi.
- **Teknik:** En kolay ve en ucuz kategori.
- **Neden 3.:**
  - Gelir puanı düşük (10/20). Kitlesi genç ve popüler kültür ağırlıklı (oyun, film karakterleri); kurgu karakter ve marka karşılaştırmaları telif ve reklam uygunluğu riski taşıyor.
  - Format kolayca şablona dönüşüyor; "inauthentic content" riski en yüksek kategorilerden biri, bu yüzden sürdürülebilirlik 3/5.
- **Bizim yaklaşımımız:** Bilim ve veri tabanlı karşılaştırmalar (roketler, yıldızlar, depremler).

**4. Uzay (67,1)**
- **Veri:**
  - Uzun videolarda medyan çok yüksek (102.315), ama bunu büyük kanallar (SolarBalls 2,3 milyon abone) çekiyor.
  - Küçük kanal başarısızlık oranı %64 (ör. Lumen Omnia: 9 abone, 37 video, uzun video medyanı 2). İçerik bolluğu fazla.
  - Son 7 günün en sıcak trendi bu kategoride: kurgusal **"2011 Jupiter Incident"**. R4TTLEBONES (1.350 abone) 6 günde 908.483, TheJakeFiles (323 abone) 5 günde 244.443 izlenme aldı. Ancak bu kurgu ve "bulunmuş görüntü" (found footage) korku türü. Gerçekçi sahte görüntü YZ beyanı gerektirir ve trend kısa ömürlü.
- **Gelir:** Eğitim ve bilim; Brilliant sponsorlukları yaygın.
- **Teknik:** NASA görselleri ve Three.js ile iyi kalite ve ucuz üretim.

**5. What If (67,0)**
- **Veri:**
  - Talep kanıtlı. xkcd's What If? (1,38 milyon abone, 93 video) uzun video medyanı 1,32 milyon.
  - **The Last Day** (37.700 abone, 27 video): "Nepal's 2026 Disaster Explained" 85 günde **5.302.059** izlendi; "What would happen If the Moon Crashed Into Earth?" 64 günde 2.053.809.
  - Küçük kanallarda başarısızlık %43; örnek: Kafafikir'in "24 Saatliğine Dünya Dursaydı Ne Olurdu?" videosu 16 günde 48 izlenme.
- **Sonuç:** Konu seçmek yetmiyor; işlenişin özgünlüğü belirleyici. Gelir potansiyeli yüksek (eğitim ve bilim), Shorts tarafı ise YZ içerik kirliliğiyle dolu.

**6–20 için kısa notlar**
- **Psikoloji:** Puanı orta. "Dark psychology" türü YZ içerik kirliliği yüksek.
- **Ekonomi/finans:** En yüksek sponsor değerine sahip (yönlendirilmiş sponsor anlaşmaları 1.000 izlenme başına 20–55 $), ama küçük kanallar örneklemimizde başarısız (%70 başarısızlık, medyan 60 izlenme). Ancak "sadece yargı" senaryosunda 1. sırada. **İkinci faz için güçlü aday.**
- **Tatmin edici simülasyon ve animasyon/komedi:** Ham izlenme verisinde 1. ve 2. sırada, ama gelirleri çok zayıf. Kitle genç ve çocuk ağırlıklı (Made for Kids riski), format tekrarı politika riski yaratıyor, komedi de yoğun insan emeği istiyor.
- **Hayvanlar, gizem/korku, otomobil:** Fotogerçekçilik ya da karakter gerektiriyor; bu da ücretli YZ video ya da güçlü ekran kartı demek. Korku içerikleri reklam uygunluğu sorunu taşıyor.
- **Teknoloji ve okyanus:** Örneklemimizde küçük kanallar çok zayıf: medyan 16 günlük izlenme, %75 başarısızlık.

### 3.3 Ağırlık duyarlılık testi

![Ağırlık duyarlılığı](../grafikler/agirlik_duyarlilik.png)

| Kategori | Temel | Eşit ağırlık | Gelir ağırlıklı | İzlenme ağırlıklı | Üretilebilirlik ağırlıklı | Sadece veri | Sadece yargı | Rastgele ağırlıkla ilk 5 olasılığı |
|---|---|---|---|---|---|---|---|---|
| Harita/coğrafya | 1 | 1 | 2 | 1 | 1 | 3 | 3 | **%100** |
| Matematik görsel. | 2 | 2 | 1 | 2 | 2 | 5 | 2 | **%100** |
| Görsel karşılaştırma | 3 | 3 | 6 | 3 | 3 | 4 | 6 | **%97** |
| Uzay | 4 | 4 | 4 | 6 | 4 | 13 | 4 | **%93** |
| What If | 5 | 5 | 3 | 5 | 5 | 8 | 5 | **%92** |
| Ekonomi/finans | 7 | 6 | 5 | 15 | 6 | 18 | 1 | %7 |
| Tatmin edici sim. | 8 | 9 | 16 | 4 | 8 | 2 | 15 | %9 |
| Animasyon/komedi | 17 | 17 | 17 | 7 | 17 | 1 | 20 | %0 |

Senaryoların ağırlıkları (izlenme / yeni kanal / gelir / teknik / rekabet / maliyet / sürdürülebilirlik):
- Gelir ağırlıklı: 15/15/35/10/10/10/5
- İzlenme ağırlıklı: 35/25/10/10/10/5/5
- Üretilebilirlik ağırlıklı: 15/15/15/25/10/15/5
- Rastgele ağırlık testi: temel ağırlıkların etrafında 5.000 Dirichlet çekilişi.

**Sonuçlar:**
- **Harita, matematik ve karşılaştırma her senaryoda ilk 6'da.** Hem ham izlenme verisi hem yargı puanları bu üçünü destekliyor; en sağlam bulgu bu.
- **Uzay ve What If gelir ve yargı tarafında güçlü, ham veri tarafında zayıf.** Bu iki kategori ancak farklılaşmış bir işlenişle başarılı olur.
- **Ham veri tek başına bir tuzak.** "Sadece veri" senaryosunda animasyon/komedi ve tatmin edici simülasyon birinci sırada, ancak bu kategoriler düşük RPM, Shorts ağırlığı, çocuk kitlesi ve yüksek emek nedeniyle gelir sistemi kurmaya uygun değil. Yalnızca viral izlenmeye bakmak yanıltıcı olurdu.
- **Ekonomi/finans yalnızca gelir odaklı senaryolarda öne çıkıyor.** Küçük kanal kanıtı zayıf olduğu için **ikinci faz** olarak öneriyoruz.

### 3.4 Küçük kanallar: abone sayısı ve tipik izlenme

![Küçük kanallar](../grafikler/kucuk_kanallar.png)

Grafik, 100.000'den az aboneli kanallarda abone sayısı ile tipik izlenmenin ilişkisini gösteriyor. Abone sayısı düşük olduğu hâlde abonesinin çok üstünde izlenen kanallar az değil. Ama bu kanalların yanında 100 izlenmenin altında kalan büyük bir kanal kalabalığı var.

---

## 4. İngilizce ve Türkçe karşılaştırması

Son 90 gün; kanal dili, son videolarının başlıklarının çoğunluğuna göre belirlendi:

| Dil | Kanal | Video | Medyan izlenme | Medyan günlük izlenme | Uzun video medyanı | Shorts medyanı | Medyan abone | Küçük kanal medyanı |
|---|---|---|---|---|---|---|---|---|
| İngilizce | 270 | 2.632 | 12.563 | 854 | 15.174 | 7.026 | 21.100 | 1.137 |
| Türkçe | 34 | 382 | 1.755 | 116 | 1.818 | 1.730 | 1.465 | 616 |

**Reklam geliri (RPM, 1.000 izlenme başına kanalın eline geçen):**
- Tüm kaynaklar ABD'yi Türkiye'nin **4–30 katı** üstünde gösteriyor (raporlanmış).
- Türkiye için uzun video RPM tahminleri 0,13 $ ile yaklaşık 1,5 $ arasında. En veri temelli görünen değer 0,164 $, ancak kaynağı da temsil edici olmadığını söylüyor.
- Türkiye için Shorts RPM tek kaynakta yaklaşık 0,024 $.
- Türkçe bilim kanallarına ait doğrulanmış bir gelir açıklaması bulunamadı (**veri yok**).

**Türkiye'nin kitle büyüklüğü:**
- Yaklaşık 58 milyon YouTube kullanıcısıyla ilk 10 pazardan biri (raporlanmış).
- YouTube, Türkiye'deki internet trafiğinin yaklaşık %40–44'ünü taşıyor (BTK verisi).

**Türkçe rekabet daha seyrek:**
- Türkçe "Ya … olsaydı" türünde güçlü bir bilim kanalı bulunamadı. Örneklemdeki "Ya Olursa?" 425 abone, 11 video; en iyi videosu 71.912 izlenme.
- Bir istisna var: Türkçe harita/coğrafya kitlesi güçlü. Coğrafyanın Kodları 2,36 milyon abone; ancak eğitim ve sınav odaklı.

**Çok dilli ses parçası (doğrulanmış, YouTube'un kendi verisi):**
- Özellik Eylül 2025'ten beri tüm içerik üreticilerine açık.
- Kullananlar izlenme sürelerinin ortalama **%25'inden fazlasını** başka dilde izleyenlerden alıyor.

**Öneri:**
- Ana kanal **İngilizce** olmalı, ana gelir oradan gelir.
- Her uzun videoya **Türkçe ses parçası** eklenmeli. Maliyeti, Türkçe metin ile ücretsiz Türkçe seslendirme (Chatterbox Multilingual) ve yaklaşık 1 saat kontrol.
- Ayrı bir Türkçe kanal ilk 6 ay için önerilmez: emek iki katına çıkar, gelir ise çok düşük kalır. Türkçe ses parçası çok izlenirse ayrı Türkçe Shorts hesabı 2. fazda düşünülebilir.

---

## 5. Güncel trendler (son 7, 30 ve 90 gün)

1. **Uzun ve derin videolar kazanıyor.** Son 90 gün, 1.882 uzun video, süre bandına göre:

   | Süre | Video | Medyan izlenme | Medyan günlük izlenme |
   |---|---|---|---|
   | 3 dakikadan kısa | 147 | 930 | 52 |
   | 3–8 dakika | 355 | 3.221 | 103 |
   | 8–12 dakika | 401 | 8.306 | 445 |
   | 12–20 dakika | 412 | 20.865 | 1.042 |
   | 20–40 dakika | 371 | **63.529** | **3.060** |
   | 40 dakikadan uzun | 196 | 37.819 | 2.660 |

   Kanal büyüklüğü bu farkın bir kısmını açıklıyor; video süresi tek başına nedeni değil. Yine de saat sınırlı bir eşik (8.000 saat) için uzun video her durumda gerekli.
2. **Shorts dağılımı piyango gibi.** Arama rafındaki 2.171 Shorts'un medyan izlenmesi **495**; %59'u 1.000'in, %89,5'i 10.000'in altında, yalnızca %0,3'ü 1 milyonun üstünde.
3. **Başlık kancası türü tek başına fark yaratmıyor.** Kanal normaline göre medyan performans tüm kanca türlerinde 1,0–1,08 arasında. En yükseği karşılaştırma ("vs", "comparison") başlıkları (1,08), sonra en üstünlük sıfatlı ("most", "biggest") ve varsayım sorulu ("What if") başlıklar (1,02). Konu ve işleniş başlık kalıbından önemli.
4. **Kırılım yapan küçük kanallar uzun videoda.** Map Empire, Geography Unmapped, CompareX, Margin, The Last Day ve Rover Explains'in en iyi videoları **uzun** videolar.
5. **YZ içerik kirliliği zirvede, platform tepkisi artıyor.**
   - Kapwing'e göre yeni bir TikTok hesabına gösterilen videoların %59'u "YZ çöpü" (AI slop); bilim ve eğitim (%35) ile tarih (%33,5) en doygun alanlar (raporlanmış).
   - YouTube 2026 başında yaklaşık 16 YZ içerik kanalını kapattı ya da videolarını sildi (raporlanmış).
   - Temmuz 2026'da "inauthentic content" rehberini üç alt türe ayırdı. Bunlardan "Generic or repetitive" ve "Unsatisfying or off-putting" türlerinin tanımları resmî politika sayfasında **doğrulandı**.
   - Mart 2026'dan beri izleyicilere "bu video YZ çöpü gibi mi?" diye soran bir anket test ediliyor (raporlanmış).
   - İzleyicinin YZ içeriğe hevesi düşüyor: eMarketer'a göre 2023'te %60, 2025'te %26.
6. **Son 7 günün mikro trendi: kurgusal "2011 Jupiter Incident".**
   - AI Shenanigans: 4 günde 2.829.559 izlenme (kanal normalinin 200 katı).
   - R4TTLEBONES: 1.350 abone, 908.483 izlenme.
   - TheJakeFiles: 323 abone, 244.443 izlenme.

   Trendler küçük kanallara gerçekten fırsat açıyor, ama bu örnek kurgu ve gerçekçi sahte görüntü içeriyor; YZ beyanı gerektirir ve kalıcı değil. **Önerimiz trend takibi değil, kalıcı (evergreen) içerik.**
7. **Doğal afet ve gerçek olay anlatımları çok izleniyor.** The Last Day'in "Nepal's 2026 Disaster Explained" videosu 5,3 milyon izlendi. Bu, "What If" ile "gerçek olay simülasyonu" karışımına talep olduğunu gösteriyor. Ancak gerçek felaketlerde hassasiyet ve doğruluk sorumluluğu yüksek.

---

## 6. Küçük ve yeni kanallar: başarılar, başarısızlıklar, hipotez testleri

### 6.1 Az videoyla yüksek izlenme alan kanallar

Kanallar toplam 40 videodan azına sahip; son 15 videoları 200 günden yeni:

| Kanal | Kategori | Abone | Toplam video | En iyi video izlenmesi | Not |
|---|---|---|---|---|---|
| [Rover Explains](https://www.youtube.com/channel/UCGkq4FXex_Rmvdj4dJK1oaA) | Tarih | 18.300 | **2** | 1.891.310 | 2 videoda uzun video medyanı 990.356 |
| [The Last Day](https://www.youtube.com/channel/UCN6XxorahzAiDNyRnI1of2g) | What If | 37.700 | 27 | 5.302.059 | Uzun video medyanı 185.960 |
| [Margin](https://www.youtube.com/channel/UCtjLZANkZ4YMDMfmjABnp-w) | Matematik | 70.900 | 20 | 2.175.974 | 1 saatlik kalkülüs videosu 15 günde 235.580 |
| [HyperCubist Math](https://www.youtube.com/channel/UCmRfRGubtOIeYZljwy_2m0g) | Matematik | 77.000 | 8 | 2.507.790 | Çok seyrek yükleme |
| [Map Empire](https://www.youtube.com/channel/UCj-Js38v1vmAMC5Ez54DH9Q) | Harita | 5.910 | 18 | 533.900 | Harita evrimi animasyonları |
| [Geography Unmapped](https://www.youtube.com/channel/UCje1xb92wxiFFi9cCbtuqcg) | Harita | 782 | 7 | 492.514 | Medyan 122: tek video patlaması |
| [CompareX](https://www.youtube.com/channel/UCn_XA3tPf-Ix5tztHNAuUng) | Karşılaştırma | 1.590 | 20 | 1.122.454 | 3D boyut karşılaştırması |
| [Exploded Works](https://www.youtube.com/channel/UCbtcMFuRIpCfgLI9rHwRCXw) | Mühendislik | 14.200 | 19 | 503.913 | 3D patlatılmış (parçalara ayrılmış) görünüm |
| [Your Other Life](https://www.youtube.com/channel/UCZw9yuzRJV5itMb60or5bcg) | Hayatta kalma | 12.400 | 10 | 1.337.440 | Animasyonlu senaryo |
| [Dr. Wild](https://www.youtube.com/channel/UCB-OGhxTGuFaaRbPzBUd4Gw) | Hayvanlar | 36.200 | 22 | 3.870.460 | 3D simülasyon |
| [Animated History](https://www.youtube.com/channel/UCLuIudjbquBATgqkIJxQi6A) | Tarih | 108.000 | 25 | 1.447.980 | Animasyonlu tarih |

### 6.2 Başarısız ya da tutunamayan benzer kanallar

| Kanal | Abone | Video | Tipik izlenme | Ders |
|---|---|---|---|---|
| [Lumen Omnia](https://www.youtube.com/channel/UC1V8he7lpMDxKGm6ckn8axQ) (uzay) | 9 | 37 | Uzun video medyanı **2**; "What Happens If You Fall Into a Black Hole?" 36 izlenme | En çok işlenmiş uzay konuları, ayırt edici bir kimlik yok |
| [Kafafikir](https://www.youtube.com/channel/UCwufgBUsrDl_-Zb7ECo9buQ) (What If, Türkçe) | 10 | 17 | "24 Saatliğine Dünya Dursaydı Ne Olurdu?" 16 günde 48 izlenme | Doymuş konu + Türkçe + farklılaşma yok |
| [Quick Guides](https://www.youtube.com/channel/UCk3mTgTQ6EUiBXXjS5ZSj5w) | 154 | ~1.900 | Uzun video medyanı 2 | Seri üretim: çok video, sıfır izlenme |
| [YAPAY SINIF](https://www.youtube.com/channel/UCOOsIXoNkCBRPuqKECVTKsA) (Türkçe) | 924 | 570 | Uzun video medyanı 0 | Seri üretim YZ eğitim içeriği |
| [AnimasyonlaBilim](https://www.youtube.com/channel/UCvqBxWWivF-BvClahR66dWw) (Türkçe) | 2.280 | 284 | Uzun video medyanı 35,5 | Haftada ~9 yükleme; nicelik niteliğin yerini tutmuyor |
| [Twelve](https://www.youtube.com/channel/UCyxEycQFp6cKZrICzykplNw) / [Comparex 3D](https://www.youtube.com/channel/UC8aUryXzhVYwlIhRiPkMiNw) (karşılaştırma) | 806 / 238 | 38 / 14 | Tek video patlaması (308K / 217K) dışında 68–106 izlenmelik videolar | Karşılaştırma formatı bile her konuda tutmuyor; konu seçimi belirleyici |
| [Earth Animation 3d](https://www.youtube.com/channel/UCFcEb3f2K3c9jWne7Uxx_sA) | 2.950 | 422 | Uzun video medyanı 607 | Şablon tekrarı |

**Belgelenmiş politika başarısızlıkları:**
- **Doğrulanmış:** Screen Culture ve KH Studio (sahte fragman kanalları) Aralık 2025'te spam ve yanıltıcı başlık/açıklama gerekçesiyle kapatıldı. YZ suç hikâyesi kanalı "True Crime Case Files" Şubat 2025'te kapatıldı.
- **Raporlanmış:** 2026 başında yaklaşık 35 milyon toplam aboneli 16 YZ içerik kanalına işlem yapıldı. Temmuz 2026 raporuna göre YouTube'un makine öğrenmesi sistemi 6 ayda yaklaşık 130.000 kanalı kapattı.

### 6.3 Başarılı ve başarısız kanalları ne ayırıyor?

| Başarılı küçük kanallar | Başarısız küçük kanallar |
|---|---|
| Tek, net bir görsel buluş: harita evrimi, gerçek ölçekte 3D boyut, patlatılmış mekanik görünüm | Genel "bilim/uzay" anlatımı, stok ya da YZ görsel ve düz seslendirme |
| Uzun ve derin işleniş: 12–60 dakika | Kısa, yüzeysel videolar ve Shorts yağmuru |
| Seyrek ama özenli yükleme: haftada 0,2–5 | Yüksek frekans: haftada 9–15 yükleme |
| Doymamış bir açı: "The Philippines Is Not What You Think" | En çok işlenmiş başlıklar: "Fall into a black hole", "Earth stopped spinning" |

### 6.4 Test edilen hipotezler

| Hipotez | Sonuç | Kanıt |
|---|---|---|
| H1: Shorts gelire en hızlı yoldur | **Reddedildi** | 2027 kuralları: 20M/90 gün giriş ve Shorts payı için süregelen 10M/90 gün eşiği (resmî blog). Shorts raf medyanı 495 izlenme. Shorts RPM 0,01–0,20 $. |
| H2: Yeni kanal büyük kanallar gibi geniş konular seçmeli | **Reddedildi** | Uzay ve What If'te küçük kanal başarısızlık oranı %43–64; başarılı küçük kanallar dar ve özgün açılar seçmiş. |
| H3: Uzun videolar daha iyi performans gösterir | **Desteklendi** (nedensellik kanıtlanmadı) | Süre bandı tablosu (bölüm 5); kırılım yapan küçük kanalların en iyi videoları uzun. |
| H4: Ham viral izlenme en iyi kategoriyi gösterir | **Reddedildi** | "Sadece veri" senaryosunun birincisi animasyon/komedi, gelir tarafında 17. sırada. |
| H5: Türkçe içerik daha az rekabet nedeniyle daha kârlıdır | **Kısmen reddedildi** | Rekabet gerçekten seyrek, ama izlenme medyanı 7 kat, RPM 4–30 kat düşük. Türkçe en iyi ek ses parçası olarak değerlendirilir. |
| H6: "What If Earth Stopped Spinning" iyi bir ilk konudur | **Reddedildi** | Bölüm 12. |
| H7: Ne kadar çok yükleme, o kadar çok büyüme | **Reddedildi** | Haftada 9–15 yükleme yapan küçük kanalların medyan izlenmesi 0–35. |

---

## 7. En önemli rakipler (ilk 5 kategori)

| Rakip | Kategori | Abone | Tipik izlenme | Ne yapıyor | Zayıf yanı / bizim açığımız |
|---|---|---|---|---|---|
| [What If](https://www.youtube.com/channel/UCphTF9wHwhCt-BzIq-s4V-g) | What If | 9 milyon | Uzun video medyanı 69.705 | Haftada ~8,5 yükleme, geniş senaryolar | Yüksek frekans, doğruluk derinliği sınırlı, hesap ve kanıt göstermiyor |
| [xkcd's What If?](https://www.youtube.com/channel/UC6IxnFzHofFJ5X2PycSMsww) | What If | 1,38 milyon | Uzun video medyanı 1,32 milyon | Mizahi ve bilimsel, kitaptan uyarlama | Ayda ~3 video; konu havuzu yazarla sınırlı |
| [The Last Day](https://www.youtube.com/channel/UCN6XxorahzAiDNyRnI1of2g) | What If / felaket | 37.700 | Uzun video medyanı 185.960 | 20 dakikalık felaket ve senaryo anlatımı | Simülasyon yerine anlatı; harita ve veri katmanı sınırlı |
| [DJLovesEverything](https://www.youtube.com/channel/UCc3mdO_Y1VCZ4b28L7ZP2BA) | What If | 455.000 | Uzun video medyanı 63.295 | Haftada ~7 yükleme | Seri üretim görünümü |
| [Casual Geographic](https://www.youtube.com/channel/UC5Yo88QF-chdugJbAnB2tUw) | Coğrafya ve doğa | 4,33 milyon | Uzun video medyanı 2,14 milyon | Hikâye anlatıcılığı ve mizah | Harita ve veri görselleştirme değil, anlatı |
| [Map Empire](https://www.youtube.com/channel/UCj-Js38v1vmAMC5Ez54DH9Q) | Harita | 5.910 | Uzun video medyanı 134.321 | Ülke sınırlarının evrimi | Kaynak gösterimi ve bağlam anlatımı zayıf; format kopyalanabilir |
| [MaxiMaps](https://www.youtube.com/channel/UC482aZhO_ojqsrXHy9rRHtw) | Harita | 7.600 | Uzun video medyanı 14.048 | Harita anlatımı | — |
| [ENXGMA](https://www.youtube.com/channel/UCFTjC8OaMv_kP5frj9UU1Rw) | Karşılaştırma | 1,12 milyon | Uzun video medyanı 168.974 | Oyun ve popüler kültür karşılaştırmaları ("GTA 6 vs GTA 5" 3,7 milyon) | Oyun temalı; bilim ve gerçek veri değil |
| [Global Data](https://www.youtube.com/channel/UCX_Pr8Pd1UBX5oG_HX--0nw) / [Data Ball](https://www.youtube.com/channel/UCMxWtY5Wd_h8MohaM0gDWHQ) / [Data World Studio](https://www.youtube.com/channel/UCk2SmYzV22BD7xiRyb0IXOA) | Veri karşılaştırma | 803.000 / 356.000 / 145.000 | Uzun video medyanı 86.741 / 183.635 / 42.743 | Ülke ve sporcu istatistikleri, sıralama grafikleri | Grafik şablonu; anlatı ve hesaplama yok |
| [CompareX](https://www.youtube.com/channel/UCn_XA3tPf-Ix5tztHNAuUng) | 3D karşılaştırma | 1.590 | Uzun video medyanı 20.825 | Canavar ve karakter boyutları | Kurgu karakterler, telif riski; bilimsel doğruluk yok |
| [SolarBalls](https://www.youtube.com/channel/UCQF0f62JXnfFSxKDmN8SDUg) | Uzay | 2,3 milyon | Uzun video medyanı 545.049 | Karakterleştirilmiş gezegenler | Çocuk ve genç kitle; karakter animasyonu yüksek emek |
| [Big Data Factor](https://www.youtube.com/channel/UCHoVQZyKp_S-5gOr_TJHiWA) | Uzay / ölçek | 103.000 | Uzun video medyanı 241.075 | Ölçek ve veri | 63 video; seyrek yükleme |
| [Margin](https://www.youtube.com/channel/UCtjLZANkZ4YMDMfmjABnp-w) / [HyperCubist Math](https://www.youtube.com/channel/UCmRfRGubtOIeYZljwy_2m0g) | Matematik | 70.900 / 77.000 | 16.764 / 74.565 | Derin matematik anlatımı | Saf matematik; uygulamalı senaryo yok |

Kurzgesagt (25,8 milyon abone) ve RealLifeLore gibi dev kanallar referans noktası olarak önemli. Ancak bunlar bizim doğrudan rekabet alanımız değil; yeni bir kanal onların açık kaldığı dar açılarda yarışır.

---

## 8. Pazardaki içerik boşlukları

1. **Hesap gösteren What If.** Büyük What If kanalları anlatıyor ama hesaplamıyor. "İşte denklem, işte simülasyon, işte haritadaki etkisi" yaklaşımında belirgin bir oyuncu görmedik.
2. **Kaynaklı harita animasyonu.** Harita evrimi formatı küçük kanallarda çalışıyor (Map Empire). Ancak kaynak gösteren, yanlışları düzelten ve "neden böyle oldu" sorusunu anlatan bir sürüm yok.
3. **Bilimsel gerçek ölçek karşılaştırmaları.** Karşılaştırma kanalları oyun, film ve kurgu karakterlerine kaymış. Gerçek fizik ve gerçek veriyle (roketler, depremler, yıldızlar, hayvan hızları) yapılmış 3D ölçek videoları seyrek.
4. **Uygulamalı matematik.** Margin ve HyperCubist saf matematik yapıyor. "Bu matematik bir şehri, bir roketi, bir salgını nasıl öngörür" türünde uygulamalı anlatım boş.
5. **Türkçe kaliteli bilim görselleştirmesi.** Türkçede bu alan neredeyse boş. Çok dilli ses parçasıyla İngilizce kanala bağlanabilir.
6. **Felaket ve olayların veriyle yeniden canlandırılması.** The Last Day'in 5,3 milyonu talebi gösteriyor. Simülasyon ve harita tabanlı, saygılı ve doğrulanmış bir sürüm farklılaşır. Etik nedenlerle güncel acılı olaylardan değil, tarihsel olaylardan başlanmalı.

---

## 9. Gelir potansiyeli ve platform politikaları

### 9.1 YouTube para kazanma şartları (resmî sayfalarda doğrulandı, 2026-11-29)

| Katman | Bugün | 1 Şubat 2027'den itibaren (yeni başvurular) |
|---|---|---|
| Hayran desteği katmanı (Super Thanks, kanal üyeliği vb.) | 500 abone, son 90 günde 3 herkese açık video, ve 12 ayda 3.000 izlenme saati **ya da** 90 günde 3 milyon Shorts görüntülemesi | Değişmiyor |
| Reklam geliri | 1.000 abone, ve 12 ayda 4.000 izlenme saati **ya da** 90 günde 10 milyon Shorts görüntülemesi | **365 günde 8.000 izlenme saati ya da 90 günde 20 milyon Shorts görüntülemesi** |
| Shorts reklam payı | Kanal YPP'deyse Creator Pool'dan pay alınır | **Her ay, son 90 günde ≥10 milyon Shorts görüntülemesi** gerekir; altındaki kanallar Shorts'tan reklam geliri alamaz |
| Gelir payı | Uzun video %55, Shorts %45 | Aynı |
| Türkiye | YPP ülke listesinde | — |

Pratik sonuç: Kanalı Aralık 2026'da açarsak 4.000 saate 1 Şubat 2027'den önce ulaşamayız. Bu yüzden **8.000 saat hedefine göre plan yapılmalı.**

### 9.2 RPM aralıkları ve belirsizlik

RPM, 1.000 izlenme başına kanalın eline geçen tutardır. Hesap: yaklaşık 0,55 × CPM (reklamverenin 1.000 reklam gösterimine ödediği) × izlenmelerin reklam gösterilen payı.

| Kategori grubu | Uzun video RPM (İngilizce kitle, tahmin) | Shorts RPM | Dayanak |
|---|---|---|---|
| Eğitim ve bilim (what-if, uzay, matematik, harita, fizik, mühendislik, okyanus) | **2–15 $**; AIR medyanı 10,22 $, orta yarı 2,31–19,50 $ | 0,01–0,10 $ | AIR Media-Tech: 300 kanal, Mayıs 2025–Mayıs 2026; rastgele örnek değil |
| Ulaşım (otomobil) | ~5,7 $ (10'dan az kanal) | 0,01–0,10 $ | AIR |
| Eğlence (komedi, karşılaştırma, korku) | ~2,4 $ | 0,01–0,10 $ | AIR |
| Teknoloji | ~2,3 $ | — | AIR |
| Finans | ~2,0 $ (AIR, 10'dan az kanal); sponsor değeri çok yüksek | — | AIR + sponsorluk verisi |
| Çocuk / Made for Kids | ~0,33 $ | — | AIR |
| Genel medyan | 1,14–2,30 $ | — | Dynamoi / AIR; mutlak seviye yaklaşık 2 kat belirsiz |

**Belirsizlikler:**
- Medyan kanalda izlenmelerin yalnızca **%53'ünde** reklam gösteriliyor.
- **Mevsimsellik:** Kasımdan ocağa yaklaşık %34 düşüş (AIR); bazı kaynaklar %30–60 diyor.
- Abone sayısı RPM'i neredeyse etkilemiyor.
- Kitlenin hangi ülkelerden geldiği RPM'i değiştiren en büyük etken (**veri yok**).

### 9.3 Sponsorluk ve affiliate

**Sponsorluk:**
- Video içi sponsor anlaşmaları 1.000 izlenme başına **10–50 $**; finans 20–55 $, teknoloji 18–40 $ (satıcı tahminleri, raporlanmış).
- Brilliant.org 2022'den beri 332 kanalla yaklaşık 1.658 anlaşma yapmış; çoğu eğitim kanalı. Bu, takip araçlarının çıkarımı, doğrulanmış değil.
- **Bizim ilk 5 kategorimiz sponsorlara en uygun niş.**
- Gerçekçi başlangıç: Video başına düzenli 10–20 bin izlenmeden sonra. Asgari şartlar **doğrulanmadı**.

**Affiliate:**
- Amazon Türkiye ortaklık programı raporlara göre yalnızca davetle üye alıyor ve tıklamadan sonraki 24 saat içinde sepete eklenen ürünler için ödüyor.
- İngilizce kanal için bilim kitleri, teleskop, kitap ve kurs ortaklıkları uygun.
- Harita ve matematik kategorilerinde poster ve baskı satışı ek gelir olabilir.

**Diğer gelirler:** Kanal üyeliği, Super Thanks ve Super Chat'te üretici %70 alır (doğrulanmış).

### 9.4 YZ içerik politikaları ve telif

**Açıklama zorunluluğu (doğrulandı):**
- Yalnızca gerçek sanılabilecek, gerçekçi içerik için açıklama gerekir.
- "Tamamen animasyonlu" bir videoda YZ ile yapılmış bir animasyon ve senaryo, küçük resim ya da altyazı üretimi açıklama gerektirmez.
- Raporlanan: Mayıs 2026'dan beri fotogerçekçi YZ içerik otomatik etiketleniyor; etiketin erişimi düşürmediği söyleniyor.

**Seslendirme ve TTS:**
- Resmî bir yasak bulunamadı.
- Ancak politika örneklerinden biri "sizin yaratmadığınız metinlerin (web siteleri, haber akışları) okunması"nı yeniden kullanılmış içerik sayıyor. Metinlerimiz özgün olmalı.

**Şablon riski (doğrulandı):**
- Politika şablonla yapılmış görünen ve art arda izlenince tekrarlayan videoları yasaklıyor.
- İnceleyiciler kanalın ana temasına, en çok izlenen ve en yeni videolarına, izlenme süresinin çoğunu taşıyan videolara ve video bilgilerine bakıyor.
- **Önlem:** Her video için farklı bir görsel buluş, değişen yapı, özgün hesaplama ve kaynaklar ile görünür editoryal emek.

**Telif:**
- **Natural Earth:** Kamu malı.
- **OpenStreetMap:** "© OpenStreetMap" atfı gerekir.
- **NASA görselleri:** Genellikle serbest, ancak logo ve mühür kullanılamaz, NASA'nın onayı ima edilemez.
- **Wikimedia Commons:** Dosya bazında lisans (CC BY-SA ise atıf gerekir).
- **Seslendirme modelleri:** XTTS-v2 ve F5-TTS ticari kullanıma **kapalı**.
- **YZ görsel modelleri:** FLUX.1 [schnell] Apache-2.0 (ticari serbest); [dev] ticari değil.
- **Müzik:** YouTube Ses Kitaplığı'nın şartları bu oturumda doğrulanmadı.
- **Kurgu karakterler ve markalar** (GTA, Marvel, Godzilla) karşılaştırma videolarında telif ve marka riski taşır; kaçınıyoruz.

### 9.5 İkincil platformlar

| Platform | Para kazanma | Türkiye | YZ ve özgünlük kuralı | Önerimiz |
|---|---|---|---|---|
| TikTok Creator Rewards | 10.000 takipçi, 30 günde 100.000 izlenme, 1 dakikadan uzun videolar; 1.000 nitelikli izlenme başına ~0,40–1,00 $ (raporlanmış) | **Büyük olasılıkla desteklenmiyor.** Türk bir kaynak, Türkiye'den gelen izlenmelerin sayılmadığını söylüyor; resmî ülke listesi yok | Otomatik C2PA etiketleri; tamamen YZ ile üretilmiş içeriğin uygunluğu belirsiz | Keşif ve trafik için; gelir beklemeyin |
| Instagram Reels | Bonuslar fiilen bitti; hediyeler Türkiye'de aktif (raporlanmış) | Abonelik özelliği doğrulanmadı | Başkasının içeriğini yeniden paylaşan hesaplar önerilerden çıkarılıyor; fotogerçekçi YZ için "AI info" etiketi | Shorts kesitlerini **filigransız** yayınlayın |
| Facebook İçerik Para Kazanma | Yalnızca davetle | **Doğrulanmadı** | Temmuz 2025'ten beri özgün olmayan içerikte gelir ve erişim cezası | Düşük öncelik |

Kendi temiz videonuzu birden çok platformda yayınlamak resmî olarak cezalandırılmıyor. TikTok filigranlı videolar ise Instagram'da önerilerden çıkarılıyor.

---

## 10. Teknik üretilebilirlik

### 10.1 Kategori bazında üretim matrisi

Tüm değerler **tahmin**dir ve ölçülmemiştir. "Süre", üretim hattı kurulduktan sonra video başına harcanan süredir. Maliyet, yerel ve ücretsiz araçlarla elektrik hariç hesaplanmıştır.

| Kategori | Ana araçlar | Kalite | Otomasyon | Short / uzun video süresi | Maliyet | Ücretli API | Donanım | İnsan müdahalesi | Özgünlük kapasitesi |
|---|---|---|---|---|---|---|---|---|---|
| Harita/coğrafya | Remotion + D3-geo, Natural Earth, OSM | Yüksek | Yüksek | 1–2 sa / 6–10 sa | 0 $ | Yok | Yalnızca işlemci | Sınır ve tarih doğrulama, atıf | Yüksek (veri ve açı sınırsız) |
| Matematik | Manim, Motion Canvas | Çok yüksek | Yüksek | 1–2 sa / 6–12 sa | 0 $ | Yok | Yalnızca işlemci | Doğruluk, pedagojik akış | Yüksek |
| Görsel karşılaştırma | Remotion / Three.js; Blender (3D için) | Yüksek | Çok yüksek | 0,5–1 sa / 3–5 sa | 0 $ | Yok | 2D için işlemci, 3D için orta seviye ekran kartı | Veri doğrulama | **Orta: şablon riski** |
| Uzay | Three.js, NASA görselleri, Blender | Yüksek | Yüksek | 1–2 sa / 4–10 sa | 0 $ | Yok | İşlemci; 3D için ekran kartı | Ölçek doğruluğu, NASA kuralları | Orta-yüksek |
| What If | Remotion + Three.js, Python fizik, Blender EEVEE | Orta-iyi | Yüksek | 1–2 sa / 6–12 sa | 0–5 $ | İsteğe bağlı (YZ ara görüntü) | Orta seviye ekran kartı önerilir | Bilimsel doğrulama | Yüksek (hesaplama farkı) |
| 3D fizik / tatmin edici | Blender bpy | Yüksek (ekran kartıyla) | Orta-çok yüksek | 2–8 sa render / 1–3 gün | 0 $ | Yok | **Ekran kartı şart** | Estetik | Düşük-orta (tekrar riski) |
| Hayvanlar, korku, otomobil, komedi | YZ video (Veo / Kling / Runway) ya da stok görüntü | Değişken | Düşük-orta | 2–8 sa / 1–5 gün | Shorts 2–25 $; uzun video **50–400 $** | **Genellikle gerekli** | Güçlü ekran kartı | Yüksek | Düşük (YZ içerik kirliliğiyle aynı alet çantası) |

### 10.2 Önerilen araç zinciri (tamamı ücretsiz)

| Aşama | Araç | Not |
|---|---|---|
| Araştırma ve senaryo | Claude Code | Kaynak listesi zorunlu; insan doğrulaması |
| Hesaplama ve simülasyon | Python (numpy, pandas); gerekirse scipy ya da kendi sayısal çözücümüz | Bizi rakiplerden ayıran kısım bu |
| Animasyon ve kompozisyon | **Remotion** (React) + `@remotion/three` (Three.js) | Bireyler ve 3 kişiye kadar ekipler için ücretsiz (doğrulanmış); 4 kişi ve üzeri şirket lisansı ister |
| Matematik animasyonu | Manim (MIT) | Matematik ve fizik anlatımı |
| Harita | D3-geo + Natural Earth (kamu malı) + OpenStreetMap (atıf) | |
| 3D render (isteğe bağlı) | Blender (bpy, EEVEE) | Ekran kartı yoksa yalnızca kısa sahneler |
| Seslendirme | Chatterbox Multilingual (MIT, Türkçe dahil 23 dil) ya da Kokoro-82M (Apache-2.0, İngilizce) | Chatterbox çıktısına görünmez filigran (Perth) ekler. XTTS-v2 ve F5-TTS ticari kullanıma kapalı |
| Altyazı | whisper.cpp ya da faster-whisper + `@remotion/captions` | Lisanslar bu oturumda doğrulanmadı |
| Montaj ve kodlama | FFmpeg | |
| İsteğe bağlı ücretli araçlar (onayınızla) | ElevenLabs (Creator planı 22 $/ay); YZ ara görüntü | İlk 30 gün için gerekmiyor |

### 10.3 Donanım kademeleri (bilgisayarınız incelenmedi)

| Kademe | Yapılabilecekler |
|---|---|
| Yalnızca işlemci (dizüstü, 16 GB RAM) | Harita, matematik, 2D karşılaştırma, veri görselleştirme, Three.js (basit 3D) ve Remotion render. **İlk 5 kategorinin tamamı yapılabilir.** 15 dakikalık bir video tahminen 30–90 dakikada render olur (ölçülmedi). |
| Orta seviye ekran kartı (8–12 GB bellek, ör. RTX 3060 / 4070) | + Blender EEVEE 3D, kısa fizik simülasyonları, yerel SDXL görsel üretimi |
| Güçlü ekran kartı (16–24 GB bellek ve üstü) | + Uzun Blender Cycles renderları, yerel FLUX görsel üretimi, yerel video modelleri |

---

## 11. En güçlü 5 kategori için 50 özgün video fikri

**Ortak ilkeler:**
- Her video bir **hesaplama, simülasyon ya da gerçek veri** içerir. Ekranda kaynak gösterilir.
- Her videonun kendine ait bir **görsel buluşu** olur; şablon tekrarına karşı önlem budur.
- Ana video 12–25 dakikalık uzun videodur. Her uzun videodan 3 Shorts kesiti çıkarılır.

**"İlk 3 saniye" alanı ölçüme değil, tasarım ilkesine dayanır** (ilkeler `video` becerisinden). Formül şöyle:
1. 0. saniyede en çarpıcı **görüntü**.
2. Ekranda kısa bir **soru ya da sayı**.
3. Ses ilk cümlede **riski ya da şaşırtıcı sonucu** söyler.
4. Logo ya da selamlama yok.

**"Benzer içeriklerin gerçek performansı" alanı:** Topladığımız verideki gerçek videolardır (izlenme, kanal, yaş, video kimliği). Video kimliği `https://www.youtube.com/watch?v=` adresinin sonuna eklenir. Eşleşen içerik yoksa "veri yok" yazıyor.

**Maliyet:** Yerel ve ücretsiz araçlarla **0 $** (elektrik hariç). Parantez içindeki tutarlar isteğe bağlı ücretli seslendirme ya da YZ ara görüntüsüdür.
**Zorluk ölçeği:** D = düşük, O = orta, Y = yüksek.

### 11.1 Harita/coğrafya

| # | Başlık | İlk 3 saniye | Görsel anlatım | İzlenme potansiyeli | Benzer içeriklerin gerçek performansı | Farklılaşma | Zorluk | Maliyet |
|---|---|---|---|---|---|---|---|---|
| H1 | How Anatolia's Borders Changed: 5,000 Years in 12 Minutes (Sourced Map Animation) | Anadolu haritası hızla 20 kez renk değiştirir. Ekranda "5,000 years. 41 states. One peninsula." | D3-geo harita evrimi, zaman çizelgesi çubuğu, ekranda kaynak dipnotu | **Yüksek**: harita evrimi formatı küçük kanallarda kanıtlı | Map Empire: "Evolution of Indonesia" 699.632 (21 gün, `6QJf7dAxLkQ`), "Evolution of Vietnam" 533.900 (`gDDACyCp2Tk`); "evolution/map animation" başlıklı 55 videonun medyanı 28.043 | Kaynak gösterimi + "neden değişti" anlatımı + Türkçe ses parçası | O | 0 $ |
| H2 | If Every Country Had to Live Off Its Own Rivers | Kuruyan bir dünya haritası, bir ülke kırmızı yanıp söner. "Which country runs dry first?" | Kişi başı su verisi (FAO AQUASTAT) haritada; akarsu ağları canlanır | Orta | Veri yok (doğrudan eşleşme yok) | Hesaplanmış bir sıralama; boş bir alan | O | 0 $ |
| H3 | The Real Shape of Every Country — Without the Mercator Lie | Grönland Afrika'nın üstüne kayar ve büzülür | Eşit alan projeksiyonunda tüm ülkeler hareket eder | Yüksek | "On the map size Vs True Size" Shorts 325.000 (`kXtagDNYcmE`); Olgun "The TRUE Size of Countries" 48.598 (61 gün) | Bilinen konu; farkı **tüm ülkelerin hesaplanması** ve Türkiye bölümü | D | 0 $ |
| H4 | Dig Straight Down From Your City: Where Would You Come Out? (Every Major City) | Dünyanın içinden geçen bir çizgi; "Istanbul → Pacific Ocean?" | Küre üzerinde antipot (zıt nokta) eşleşmeleri; 3D kesit | Orta | Shorts "What If You Fell STRAIGHT Through the Earth?" yalnızca 222 izlenme; Shorts olarak zayıf | Uzun video, 100 şehir, fizik süresi hesabı | O | 0 $ |
| H5 | Every Megacity's Growth, 1800–2026, on One Map | Gece ışıkları 1800'den 2026'ya patlar | Nüfus balonları büyür (BM şehirleşme verisi) | Yüksek | "The Rise of Megacities" Shorts 170.000 (`jIfEbs3ORfk`) | Tek haritada 226 yıl, kaynaklı | O | 0 $ |
| H6 | What If Sea Level Rose 1 Meter Every Year? A 70-Year Coastline Simulation | İstanbul Boğazı yükselen suyla genişler | Yükseklik modeli (DEM) eşikleri, yıl sayacı | Yüksek | "What If All the Ice on Earth Melted?" Shorts 325.000 (`sOaUraVPbK0`); Earth Mechanics "Sea Level Rose 10 Meters" 1.480 (2,5 gün) | Gerçek yükseklik verisi, yıl yıl | **Y** (yükseklik verisi işleme) | 0 $ |
| H7 | 10 Borders That Make No Sense — Explained With Maps | Bir ülkenin içinde başka bir ülkenin parçası belirir. "This is real." | Yakınlaştırma, ülke içi ve dışı topraklar | Orta | Veri yok | Tarihsel neden anlatımı | D | 0 $ |
| H8 | If All 8 Billion People Lived in One City, How Big Would It Be? | Tek bir şehir haritada Türkiye'yi kaplar | Yoğunluk senaryoları (Dhaka, Paris, Houston) karşılaştırması | **Yüksek** | "population" başlıklı 29 videonun medyanı 4.300; How Money Works "Population collapsing" 914.629 | Üç yoğunluk modeli hesaplanır | D | 0 $ |
| H9 | Why Does Everyone Live Here? Earth's Population Explained by Rivers, Rain and Altitude | Dünyanın yarısının yaşadığı daire çizilir | Katmanlı haritalar (yağış, yükseklik, nehir) | Orta-yüksek | Geography Unmapped "The Philippines Is Not What You Think" 492.514 (782 abone, `avARxNQF9Uw`) | Çok katmanlı veri | O | 0 $ |
| H10 | The Silk Road Reconstructed: Every Caravan Stop, Mapped and Timed | Bir kervan simgesi Çin'den İstanbul'a, gün sayacıyla | Rota, gün, mesafe hesabı | Orta | Animated History "Mongol Empire" 742.598 (`X6ur0uH_CYc`) | Hesaplanmış yolculuk süreleri; güçlü Türkçe sürüm | O | 0 $ |

### 11.2 Matematik görselleştirme

| # | Başlık | İlk 3 saniye | Görsel anlatım | İzlenme potansiyeli | Benzer içeriklerin gerçek performansı | Farklılaşma | Zorluk | Maliyet |
|---|---|---|---|---|---|---|---|---|
| M1 | The Math That Predicts When a Crowd Becomes Deadly | Noktalar sıkışır, sayaç kırmızıya döner: "6 people per m²" | Parçacık kalabalık simülasyonu (Python) + Manim denklemleri | Orta | Veri yok | Gerçek kalabalık fiziği; saygılı ton | Y | 0 $ |
| M2 | Your Exact Odds of Existing — We Multiplied Every Step | Ekranda bir sayı sonsuz sıfırla uzar | Olasılık zinciri, her adımda kaynak | Yüksek | Why In Motion "You Are Alive Against Impossible Odds" **591.332 (2,7 gün)** (`h6d3Z0jbnzw`) | Her çarpanın kaynağı ve hesabı gösterilir; kopya değil, denetlenmiş bir versiyon | D | 0 $ |
| M3 | How Big Is a Googol? A Walk From 1 to Infinity at Real Scale | Bir figür yürümeye başlar, sayaç hızlanır | Logaritmik uzay yolculuğu | Orta-yüksek | Margin "Every Famous Number, Explained" 397.395 (`0B25LclwMD0`) | Mekânsal yürüyüş metaforu | O | 0 $ |
| M4 | Exponential Growth Explained by 12 Real Disasters | Bir nilüfer gölü 29. günde yarı dolu | Manim + gerçek salgın ve finans eğrileri | Orta | Margin "One Hour… Calculus" 235.580 (15 gün); "exponential" başlıklı videolar düşük | Uygulamalı örnekler | O | 0 $ |
| M5 | The Monty Hall Problem, Simulated 10 Million Times | Üç kapı, bir keçi, sayaç 10 milyona akar | Canlı simülasyon histogramı | Orta | Veri yok | Görünür simülasyon kanıtı | D | 0 $ |
| M6 | How GPS Uses Einstein: The Math in Your Pocket | Telefon haritasında konum 11 km kayar | Uydu yörüngeleri, zaman genişlemesi hesabı | Orta | Veri yok | Somut sayılarla görelilik | O | 0 $ |
| M7 | Fold a Paper 42 Times and You Reach the Moon — Here's Every Fold | Kâğıt katlanır, kalınlık Everest'i geçer | Ölçek kamerası, her katlanmada karşılaştırma nesnesi | **Yüksek** | Veri yok (klasik konu) | Her katlamada gerçek ölçek nesnesi | D | 0 $ |
| M8 | The Birthday Paradox, Proven With 1 Million Simulated Parties | 23 kişilik bir partide iki pasta aynı tarihte | Simülasyon, eğri | Orta | Veri yok | Simülasyon kanıtı | D | 0 $ |
| M9 | 52! — Why No Two Shuffled Decks Have Ever Been the Same | Kart destesi patlar, ekranda 8×10⁶⁷ | Zaman ölçeği metaforu (her saniye bir karıştırma) | Orta-yüksek | Veri yok | Ölçekli ve hesaplanmış metafor | D | 0 $ |
| M10 | The Math of Traffic Jams: Why One Brake Stops 1,000 Cars | Tek bir kırmızı fren lambası, arkasında dalga | Hücresel otomat trafik simülasyonu | Orta | Veri yok | Etkileşimli simülasyon | O | 0 $ |

### 11.3 Görsel karşılaştırma

Tüm konular gerçek veri ve bilimle sınırlı; kurgu karakter ve marka karşılaştırması yok.

| # | Başlık | İlk 3 saniye | Görsel anlatım | İzlenme potansiyeli | Benzer içeriklerin gerçek performansı | Farklılaşma | Zorluk | Maliyet |
|---|---|---|---|---|---|---|---|---|
| K1 | Every Rocket Ever Flown, Compared at True Scale | En küçük roketten Starship'e kamera geri çekilir | Three.js gerçek ölçekte sıralama, itki ve yük verisi | **Yüksek** | Global Data "Real Scale of the Universe" 3.803.886; Gravity "Bomb Size Comparison" 1.998.123; "size comparison" başlıklı 168 videonun medyanı 5.485 | Teknik veri katmanı + fırlatma tarihleri | O | 0 $ |
| K2 | Every Major Earthquake Since 1900, Compared by Energy | Sismograf çizgisi ekrandan taşar | Enerji küreleri (USGS, kamu malı) | Orta-yüksek | "earthquake" eşleşmesi az ve düşük (medyan 86); "Bomb Size Comparison" 2,0 milyon | Enerjinin bomba ve şehir eşdeğerine çevrilmesi | O | 0 $ |
| K3 | Animal Speeds at True Scale: Who Wins a 100 m Race? | Bir çita ve bir salyangoz aynı çizgide | 3D pist, gerçek hız verisi | **Yüksek** | "speed comparison" başlıklı 15 videonun medyanı **78.168**; Data Ball Pokémon hız karşılaştırması 627.514 | Gerçek hayvanlar ve kaynaklı hızlar | O | 0 $ |
| K4 | Every Ship Ever Built, Size Compared — From Longship to Icon of the Seas | Titanik, günümüz yolcu gemisinin yanında küçülür | 3D sıralama | Orta-yüksek | Titanic: Honor & Glory "Ship Size Comparison 3D" 130.627 | Tarih ve teknik veri | O | 0 $ |
| K5 | The Deepest Holes Humans Ever Dug, Compared to Everest | Kamera bir kuyuda 12 km aşağı iner | Dikey kesit | Orta | Okyanus derinliği Shorts'ları zayıf (126; 2.500) | Uzun video + kazı tarihi | D | 0 $ |
| K6 | How Loud Is Loud? Every Sound From a Whisper to Krakatoa | Desibel çubuğu patlar | Logaritmik ölçek ve dalga | Orta | Veri yok | Fiziksel açıklama | D | 0 $ |
| K7 | Every Star You Can See Tonight, Size-Compared to the Sun | Güneş bir toz zerresine dönüşür | Three.js ölçek, gerçek yıldız kataloğu | Yüksek | "Real Scale of the Universe" 3,8 milyon (doymuş konu) | "Bu gece görebileceğin yıldızlar" açısı | O | 0 $ |
| K8 | Every Nuclear Test in History, on One Timeline | Dünya haritasında 2.000'den fazla nokta yanar | Zaman çizelgesi, verim büyüklüğü | Yüksek | "Bomb Size Comparison" 1.998.123; xkcd "nuke in the Mariana Trench" 3.013.724 | Kaynaklı ve tarafsız; hassasiyet gerekir (reklam uygunluğuna dikkat) | O | 0 $ |
| K9 | Lifespans of Everything: Mayflies, Trees, Stars, Empires | Bir sinek bir saniyede ölür, bir yıldız sonsuz yanar | Logaritmik zaman çizelgesi | Orta | Veri yok | Disiplinler arası | D | 0 $ |
| K10 | How Fast Is Fast? From Walking to the Parker Solar Probe | Bir yaya ile bir uzay aracı aynı çizgide | Hız ölçeği | Orta | Fact Verse "How Fast Is Light Speed?" 2.216 (zayıf işleniş) | Gerçek mesafe ve süre hesabı | D | 0 $ |

### 11.4 Uzay

| # | Başlık | İlk 3 saniye | Görsel anlatım | İzlenme potansiyeli | Benzer içeriklerin gerçek performansı | Farklılaşma | Zorluk | Maliyet |
|---|---|---|---|---|---|---|---|---|
| U1 | What If the Moon Orbited at Half the Distance? We Simulated 30 Days | Ay ekranı doldurur; bir sahil kasabası suya gömülür | N-cisim + gelgit hesabı, şehir haritalarında gelgit | **Yüksek** | The Last Day "Moon Crashed Into Earth" **2.053.809** (64 gün, `eGfbwdXL3wg`); xkcd "Moon made of Protons" 1.217.895; "moon" başlıklı 23 videonun medyanı 1.564 | Hesaplanmış gelgit, gün uzunluğu ve tutulma takvimi | O | 0 $ |
| U2 | Every Spacecraft Flying Right Now, Mapped | Güneş sistemi haritasında 30 nokta yanar | NASA Horizons verisiyle gerçek konumlar | Orta | Veri yok | Güncel veri | O | 0 $ |
| U3 | A Trip to Mars at Real Speed: 7 Months in 20 Minutes | Kalkıştan sonra Dünya hızla küçülür | Gerçek yörünge (Hohmann) ve zaman sıkıştırma | Orta-yüksek | Tage Animations "4 astronauts landed on Mars…" 196.687 (3,7 gün); "Mars" başlıklı 15 videonun medyanı 1.197 | Gerçek yörünge ve olay takvimi | O | 0 $ |
| U4 | Where Is Voyager 1 Now? Its Entire Journey at True Scale | Ekranda 1 piksellik bir nokta; "This is 25 billion km away." | Ölçekli yolculuk | Orta | Veri yok | Gerçek ölçek | D | 0 $ |
| U5 | Every Asteroid That Nearly Hit Earth, Simulated | Bir asteroit Dünya'yı kılpayı ıskalar, ekranda "4 hours" | Yörünge yeniden oynatma (NASA/JPL verisi), ıska mesafeleri | **Yüksek** | The Last Day "Asteroid Hit the Ocean" **1.869.086** (78 gün, `hxlGCMo6ihI`); "asteroid" başlıklı 14 videonun medyanı 3.884 | Gerçek kayıtlar; korku değil kanıt | O | 0 $ |
| U6 | The Night Sky Over Anatolia 12,000 Years Ago (Göbekli Tepe Era) | Yıldızlar geriye döner, kutup yıldızı yer değiştirir | Presesyon (eksen salınımı) hesabı, gökyüzü haritası | Orta | Veri yok | Türkçe sürüm için güçlü, özgün açı | O | 0 $ |
| U7 | How Big Is the Solar System Really? A Flight at Light Speed | Işık hızıyla 8 dakika sonra Güneş'ten çıkış | Gerçek zamanlı ölçek | Orta | Doymuş ölçek konusu | Işık hızında gerçek zaman | D | 0 $ |
| U8 | If the Sun Became a Red Giant Tomorrow: Hour by Hour | Gökyüzü kırmızıya döner | Yıldız evrimi modeli, Dünya sıcaklık eğrisi | Yüksek | The Last Day "Sun Disappeared For One Week" 812.358 (`yqIVm6jajfQ`) | Bilimsel model ve zaman çizelgesi | O | 0 $ |
| U9 | Every Planet's Day Length, Felt in Real Time | Dört pencerede gün batımları farklı hızda | Bölünmüş ekran zaman simülasyonu | Orta | Veri yok | Deneyimsel anlatım | D | 0 $ |
| U10 | Webb's 10 Biggest Discoveries, Shown at Real Scale | Bir galaksi ışık yılı cetveliyle ölçülür | ESA/NASA Webb görselleri + ölçek | Orta | Veri yok | Ölçekleme; lisans kontrolü gerekir | O | 0 $ |

### 11.5 What If (hesaplanmış)

| # | Başlık | İlk 3 saniye | Görsel anlatım | İzlenme potansiyeli | Benzer içeriklerin gerçek performansı | Farklılaşma | Zorluk | Maliyet |
|---|---|---|---|---|---|---|---|---|
| W1 | What If Earth's Gravity Doubled for One Hour? We Ran the Physics | Bir köprü sarkar, insanlar diz çöker | Yapı yükü ve kan basıncı hesapları, Three.js | Yüksek | "gravity" eşleşmeleri ilgisiz (bilye yarışları); konu boş | Fizik hesabı ekranda | O | 0 $ |
| W2 | What If a 1 km Asteroid Hit Your City? 20 Cities Compared | Bir şehir haritasında halkalar genişler | Etki modeli (açık formüller), çoklu harita | **Yüksek** | The Last Day asteroit videoları 1.869.086 / 229.259 | Gerçek etki formülleri, karşılaştırmalı şehirler | O | 0 $ |
| W3 | What If Earth Had Rings Like Saturn? The View From 12 Cities | İstanbul'un gökyüzünde dev bir halka | Gökyüzü render'ı, enleme göre görünüm | Yüksek | Veri yok (bilinen viral konu) | Şehir şehir hesaplanmış görünüm | O | 0 $ |
| W4 | What If Yellowstone Erupted Today? The Ash Map, Day by Day | Haritada kül bulutu ABD'yi kaplar | Kül dağılım modeli + rüzgâr verisi | **Yüksek** | Astrum Earth "Kīlauea… 6 New Vents" 843.626; "volcano" başlıklı 8 videonun medyanı 6.648 | Gün gün harita | O-Y | 0 $ |
| W5 | What If the Atlantic Ocean Drained? The Map Underneath | Su çekilir, okyanus tabanı ortaya çıkar | Batimetri (deniz tabanı haritası) eşikleri | Orta | WHAT IF LAB "Ocean Disappeared" 1.259 (8 gün); zayıf işleniş | Gerçek deniz tabanı verisi | O | 0 $ |
| W6 | What If You Were Inside a 30 m Tsunami? The Physics of One Wave | Bir dalga kesiti, bir insan silueti | Akışkan kesit animasyonu, hız ve basınç | Orta-yüksek | Astrum Earth "Japan's 2011 Tsunami" 1.483.655; Tage "Inside a Massive Tsunami" 5.981 | Fiziksel büyüklükler; saygılı ton | O | 0 $ |
| W7 | What If the Sun Vanished? The First 8 Minutes, Then 8 Years | Güneş kaybolur ama ışık 8 dakika daha sürer | Işık gecikmesi, sıcaklık eğrisi | Yüksek | The Last Day "Sun Disappeared For One Week" 812.358 | Gerçek fizik ve zaman çizelgesi; doymuşluğa dikkat | D | 0 $ |
| W8 | What If Humans Vanished? The First 1,000 Years, Using Real Decay Rates | Bir şehir ışıkları tek tek söner | Malzeme bozunma verileri, zaman atlamaları | Yüksek | Veri yok (bilinen konu) | Kaynaklı bozunma oranları | O | 0 $ (+ isteğe bağlı YZ ara görüntü 10–30 $) |
| W9 | What If You Fell Into Jupiter? Layer by Layer at Real Speed | Bulutların içine dalış, ekranda derinlik ve basınç sayacı | Gerçek atmosfer modeli | Yüksek | "jupiter" başlıklı 33 videonun medyanı 15.512 (kurgusal Jupiter Incident trendi sayesinde) | Kurgu değil, gerçek bilim; trendin kitlesine çapraz geçiş | O | 0 $ |
| W10 | What If a Day Lasted 48 Hours? Climate, Sleep and Cities Re-Simulated | Gün ışığı sayacı 48 saate uzar | İklim ve biyoloji modelleri | Orta | Veri yok | "Dönme" konusunun doymamış bir varyasyonu | O | 0 $ |

---

## 12. "What If Earth Stopped Spinning for 5 Seconds?" değerlendirmesi

**Veride görülen tablo:**
- **Birebir aynı başlık** ("What If Earth Stopped Spinning for 5 Seconds?") Shorts olarak zaten yayında: **1.100 izlenme**.
- "for 1 Second" varyasyonu 2.400 ve 27 izlenme.
- Son 30 günde 20'den fazla benzer Shorts var; çoğu **2.500 izlenmenin altında**, birçoğu 0–100 izlenme.
- **Uzun videolar:**
  - The Last Day: 185.960 izlenme (yaklaşık 4 hafta).
  - DJLovesEverything: 63.280 izlenme (10 gün).
  - Klasikler: 21,5 milyon (12 yıllık) ve xkcd'nin 3,5 milyonu (2 yıllık).
  - Bir saatlik yeni bir yükleme (Stress Test Earth): 1 izlenme.
  - Türkçe Kafafikir "24 Saatliğine Dünya Dursaydı Ne Olurdu?": 48 izlenme.
- "spinning/rotating/dönme" başlıklı 56 videonun medyanı **460**.

**Fikir karşılaştırma puanı** (her ölçüt 1–5, toplam 25):

| Ölçüt | Talep kanıtı | Doymamışlık | Farklılaşma | Üretilebilirlik | Gelir uyumu | **Toplam** |
|---|---|---|---|---|---|---|
| Earth Stopped Spinning, **Shorts** | 2 | 1 | 2 | 5 | 1 | **11** |
| Earth Stopped Spinning, **şehir şehir simülasyonlu uzun video** | 4 | 1 | 4 | 4 | 5 | **18** |
| U1 Moon at Half Distance | 5 | 3 | 5 | 4 | 5 | **22** |
| K1 Every Rocket at True Scale | 5 | 4 | 4 | 5 | 4 | **22** |

**Karar:**
- Bu fikre bağlı kalmayın.
- Shorts olarak en zayıf seçeneklerden biri.
- Uzun video olarak sıralamada yaklaşık 12. sırada; doğrudan rakipler çok yakın zamanda aynı konuyu yayınladı.
- İleride, kanal kendi kitlesini oluşturduktan sonra **"We Simulated Earth Stopping — City by City (Real Physics)"** başlığıyla tekrar değerlendirilebilir.
- Aynı merakı karşılayan ama doymamış varyasyon şu an için W10'dur (48 saatlik gün).

---

## 13. En güçlü 10 video fikri

Puanlama ölçütleri: talep kanıtı, doymamışlık, farklılaşma, üretilebilirlik ve gelir uyumu; her biri 1–5.

| Sıra | Fikir | Puan | Neden |
|---|---|---|---|
| 1 | **U1** What If the Moon Orbited at Half the Distance? We Simulated 30 Days | 22 | Ay senaryolarında kanıtlı talep (2,05 milyon); hesaplanmış gelgit gerçek bir fark yaratır |
| 2 | **K1** Every Rocket Ever Flown, Compared at True Scale | 22 | Ölçek karşılaştırması formatı küçük kanallarda kanıtlı; bilimsel versiyon seyrek |
| 3 | **U5** Every Asteroid That Nearly Hit Earth, Simulated | 21 | Asteroit konusunda 1,87 milyon talep; gerçek kayıtlar |
| 4 | **W4** What If Yellowstone Erupted Today? The Ash Map, Day by Day | 21 | Volkan konusunda 844 bin; harita ve simülasyon farkı |
| 5 | **H1** How Anatolia's Borders Changed: 5,000 Years in 12 Minutes | 21 | Harita evrimi küçük kanallarda 534–700 bin; Türkçe ses parçasıyla ek kitle |
| 6 | **H8** If All 8 Billion People Lived in One City… | 21 | Kolay üretim, evrensel merak |
| 7 | **M2** Your Exact Odds of Existing | 21 | 2,7 günde 591 bin; ancak çok yakın tarihli bir rakip var, zamanlama ve açı önemli |
| 8 | **W9** What If You Fell Into Jupiter? | 20 | Güncel Jüpiter merakına gerçek bilimle çapraz geçiş |
| 9 | **K3** Animal Speeds at True Scale: Who Wins a 100 m Race? | 19 | Hız karşılaştırmalarının medyanı 78 bin |
| 10 | **H3** The Real Shape of Every Country — Without the Mercator Lie | 19 | Kanıtlı ama doymuş; hızlı üretim |
| ~12 | Earth Stopped Spinning for 5 Seconds (uzun video versiyonu) | 18 | Doymuş, bkz. bölüm 12 |

---

## 14. Önerilen kanal konsepti

**Konumlandırma:** *"We don't guess. We compute."* Bilimsel varsayım, ölçek ve harita sorularını **gerçek veri ve gerçek fizikle simüle eden** İngilizce bir kanal.

**Kategori karışımı:**
- %40 What If ve uzay (simülasyon)
- %30 harita
- %20 ölçek karşılaştırması
- %10 uygulamalı matematik

Bu karışım ilk 5 kategoriyi tek bir kimlikte toplar. Ortak noktaları programatik araç zincirimiz (Three.js, D3-geo, Manim ve Python fizik).

**İsim seçenekleri** (müsaitliği kontrol edilmedi; onayınız gerekiyor):
- **Scale Lab**
- **Computed**
- **Real Scale**
- **The Simulation Desk**

**Format:**
- Haftada 1 uzun video (12–25 dakika).
- Her uzun videodan 3 Shorts kesiti, yani haftada 3 Shorts.
- Uzun videolara Türkçe ses parçası ve Türkçe altyazı.

**Görsel kimlik:**
- Koyu arka plan, tek bir vurgu rengi, sabit bir yazı tipi.
- Her videonun sonunda "kaynaklar ve hesap" ekranı. Bu hem güven verir hem de şablon görünümüne karşı editoryal emeği belgeler.

**Şablon riskini önleme kuralları:**
- Her videonun kendine ait bir görsel buluşu olacak (gelgit haritası, roket dizisi, kül bulutu vb.).
- Anlatı yapısı her videoda değişecek.
- Metin her zaman özgün olacak; başka sitelerden okuma yapılmayacak.
- Seslendirme tek ve tutarlı bir "karakter ses" olacak.
- Yayın sıklığı düşük, kalite yüksek tutulacak.

**Seslendirme:** Önce ticari kullanıma açık ücretsiz model (Chatterbox ya da Kokoro). İzleyici geri bildirimi seslendirmenin yapay olduğunu gösterirse, onayınızla ElevenLabs (22 $/ay) ya da kendi sesinizin klonu değerlendirilir. Kendi sesinizi klonlamak YouTube'da YZ beyanı gerektirmez (resmî sayfada doğrulandı).

**İkinci faz (3. aydan sonra):** Ekonomi/finans simülasyonları. Sponsor değeri en yüksek kategori, ama küçük kanal kanıtı zayıf olduğu için ilk aşamada önerilmiyor.

---

## 15. İlk 30 günlük içerik stratejisi

Kanal açılışı ve yayın sizin onayınıza bağlı. Planın 1. günü, onay verdiğiniz gündür.

| Hafta | Yapılacaklar | Yayın |
|---|---|---|
| **1. hafta (1–7. gün): Altyapı** | Remotion projesi; Three.js, harita (D3-geo) ve Manim modülleri; seslendirme testi (İngilizce ve Türkçe); altyazı hattı; stil rehberi (renk, yazı tipi, ses tonu); kanal görselleri; **U1**'in senaryosu, hesapları ve ilk render'ı | Yok (kanal hazırlığı) |
| **2. hafta (8–14. gün)** | 8. gün **U1** yayında (uzun video, Türkçe ses parçasıyla). 9, 11 ve 13. günlerde U1'den 3 Shorts kesiti; aynı kesitler filigransız olarak Reels, TikTok ve Facebook'ta. K1 üretimi başlar | 1 uzun + 3 Shorts |
| **3. hafta (15–21. gün)** | 15. gün **K1** yayında. 16, 18 ve 20. günlerde 3 Shorts. **H1** üretimi (Türkçe ses parçası özellikle önemli) | 1 uzun + 3 Shorts |
| **4. hafta (22–28. gün)** | 22. gün **H1** yayında. 23, 25 ve 27. günlerde 3 Shorts. U5 üretimi başlar | 1 uzun + 3 Shorts |
| **29–30. gün: Değerlendirme** | Analytics incelemesi; kararlar (aşağıda) | — |

**İzlenecek ölçütler:** Eşikler genel kabul gören başlangıç değerleridir, kaynakla doğrulanmadı.

| Ölçüt | Hedef (tahmin) | Hedef tutmazsa |
|---|---|---|
| Küçük resim tıklama oranı | %4 ve üzeri | Küçük resim ve başlık için A/B testi (YouTube'un "Test & Compare" özelliği) |
| Uzun videoda ortalama izlenme oranı | 15 dakikalık videoda %35 ve üzeri | İlk 30 saniyeyi yeniden kurgula, giriş bölümünü kısalt |
| Shorts izlenme / kaydırma oranı | %60–70 ve üzeri izlenmiş | Açılış görüntüsünü güçlendir |
| Türkçe ses parçasının izlenme payı | Ölç | %10'u geçerse ayrı Türkçe Shorts hesabını değerlendir |
| Abone dönüşümü | 1.000 izlenme başına 5–10 abone | Videonun sonuna seri bağlantısı ve oynatma listesi ekle |

**30. gün kararı:**
- 3 uzun videonun **hiçbiri** 14 günde 300 izlenmeye ulaşmadıysa: açı ve paketleme (başlık, küçük resim) değiştirilir. Kategori değiştirmeden önce 3 video daha denenir.
- **Biri** kanal normalinin 5 katını geçerse: o konunun "serisi" (devam videoları) öne alınır.

**90. gün kararı:**
- 12 uzun videoda toplam izlenme süresi 1.000 saatin altındaysa, kanal konsepti yeniden değerlendirilir.

---

## 16. Gelir ve maliyet senaryoları

**Varsayımlar** (tamamı **tahmin**):
- Haftada 1 uzun video (yılda yaklaşık 50).
- Uzun videoda ortalama izlenme süresi 5 dakika.
- İzlenme saatleri son 365 gün üzerinden birikiyor.
- İzlenmelerin yaklaşık yarısı ilk 12 ayda geliyor.
- İngilizce kitle RPM'i: düşük senaryoda 2 $, temel 4 $, iyimser 8 $.
- Türkçe ses parçasının katkısı ihmal edilebilir: RPM'i çok düşük, ancak izlenme süresine katkı sağlar.
- Shorts reklam geliri 0: 10 milyon/90 gün eşiği nedeniyle.
- Sponsorluk: düzenli 20.000+ izlenmeden sonra, 1.000 izlenme başına 10–30 $.

| Senaryo | Video başına ortalama izlenme | 3. ay (kümülatif izlenme → saat) | 6. ay | 12. ay | Para kazanma (8.000 saat + 1.000 abone) | 12. aydaki aylık gelir |
|---|---|---|---|---|---|---|
| **Muhafazakâr** (örneklemdeki İngilizce küçük kanal medyanı 1.137) | 800 | ~10.000 → ~830 sa | ~21.000 → ~1.750 sa | ~42.000 → ~3.500 sa | **1. yılda yok** | 0 $ |
| **Temel** (ilk 5 kategorideki küçük kanal medyanları 5.000–14.000) | 5.000 | ~65.000 → ~5.400 sa | ~130.000 → ~10.800 sa | ~260.000 | **5–6. ay** civarında | Ayda ~30–40 bin izlenme × 2–8 $ → **60–320 $/ay** |
| **İyimser** (1 videonun kırılım yapması, ör. 500 bin; Map Empire ve CompareX örnekleri) | 20.000 + 1 kırılım | ~760.000 → ~63.000 sa | ~1,0 milyon | ~1,5 milyon+ | **3–4. ay** | Ayda ~250 bin izlenme × 4–8 $ → **1.000–2.000 $/ay** reklam + **ayda 1–2 sponsor** (her biri ~500–1.500 $) |

**Maliyetler:**

| Kalem | Aylık |
|---|---|
| Yazılım (Remotion bireysel, Three.js, Manim, Blender, FFmpeg, Python, ücretsiz seslendirme) | **0 $** |
| Elektrik (render) | ~5–15 $ (tahmin) |
| İsteğe bağlı: ElevenLabs Creator | 22 $ |
| İsteğe bağlı: YZ ara görüntü (video başına) | 10–50 $ (ilk 30 günde önerilmiyor) |
| Zaman (asıl maliyet) | Haftada 10–20 saat (senaryo ve doğrulama, render takibi, son kontrol) |
| Donanım | Mevcut bilgisayar ilk 5 kategori için yeterli olabilir; ekran kartı yalnızca 3D ağırlıklı videolar için gerekli |

**Gerçekçilik kontrolü:**
- Kapwing'in yüzsüz kanalı 1.000 aboneye yaklaşık 60 videoda ve 6 ayda ulaştı (raporlanmış).
- 3,1 milyon Shorts izlenmesi yalnızca 99,87 $ kazandırmış (raporlanmış).
- Hızlı ve büyük gelir vaat eden "faceless" vakaların neredeyse tamamı kurs ve araç satıcılarından geliyor. **Bağımsız olarak doğrulanmış bir hızlı büyüme ve gelir vakası bulunamadı.**

---

## 17. İlk üretilmesi gereken 3 video

### Video 1: *What If the Moon Orbited at Half the Distance? We Simulated 30 Days* (U1)

- **Neden ilk:**
  - Ay senaryolarında güçlü talep var (The Last Day 2,05 milyon; xkcd 1,22 milyon).
  - Kanal kimliğini ("hesaplıyoruz") en net gösteren konu.
  - Yalnızca işlemciyle üretilebilir.
- **Uzunluk:** 14–18 dakika.
- **Bölümler:**
  1. **0:00–0:30:** Ay gökyüzünü doldurur, bir sahil kasabası su altında kalır. "Halving the Moon's distance makes tides 8 times stronger. Here's day one."
  2. **Fizik:** Gelgit kuvveti mesafenin küpüyle ters orantılı (1/r³), bu yüzden mesafe yarıya inince kuvvet 8 katına çıkar. Manim ile.
  3. **1. gün:** Gelgit haritaları; İstanbul, Lizbon, New York ve Şanghay.
  4. **7. gün:** Depremler ve yer kabuğu gelgitleri.
  5. **15. gün:** Tutulma sıklığı.
  6. **30. gün:** Ay'ın yörünge dönemi yaklaşık 10 güne iner; ay takvimi çöker.
  7. **Kapanış:** "Kaynaklar ve hesap" ekranı.
- **Araçlar:** Python (yörünge ve gelgit hesabı), Remotion ve Three.js (Dünya ve Ay), D3-geo ve Natural Earth (kıyı haritaları), Manim (denklemler), Chatterbox ya da Kokoro (seslendirme), whisper (altyazı), FFmpeg.
- **Veri ve kaynaklar:** NASA Moon fact sheet, gelgit fiziği ders kaynakları, Natural Earth.
- **Shorts kesitleri:**
  - "Tides × 8 in 30 seconds"
  - "A 10-day month"
  - "Istanbul's new coastline"
- **Başarı ölçütü:** 14 günde 1.000+ izlenme, %35+ ortalama izlenme oranı.

### Video 2: *Every Rocket Ever Flown, Compared at True Scale* (K1)

- **Neden:**
  - Ölçek karşılaştırması küçük kanallarda en tutarlı format: başarısızlık oranı %0, kırılım oranı %88.
  - Bilimsel versiyonu seyrek.
  - Teknik açıdan en kolay video; üretim hattımızı test eder.
- **Uzunluk:** 12–15 dakika.
- **Bölümler:**
  1. **0:00–0:20:** En küçük roketten Starship'e kamera geri çekilir. "From under 10 meters to over 120. Every rocket that ever flew."
  2. **Bölümler dönemlere göre:** V-2 → Sovyet roketleri → Saturn V → Space Shuttle → yeniden kullanılabilir roketler.
  3. **Her roketin ekranında:** Yükseklik, itki, yörüngeye taşıdığı yük ve uçuş sayısı.
  4. **Final:** Bütün filo tek karede, insan silueti ölçek olarak.
- **Araçlar:** Three.js (basit parametrik roket geometrileri; ticari 3D model lisans riskinden kaçınmak için kendi modellerimiz), Remotion, Python ile veri tablosu.
- **Kaynaklar:** Kamu verileri; ajans logoları kullanılmaz.
- **Shorts kesitleri:**
  - "Saturn V vs Starship"
  - "Smallest orbital rocket"
  - "Failed giants"
- **Başarı ölçütü:** Kanal normalinin üstünde arama trafiği.

### Video 3: *How Anatolia's Borders Changed: 5,000 Years in 12 Minutes (Sourced Map Animation)* (H1)

- **Neden:**
  - Harita evrimi küçük kanallarda kanıtlı (Map Empire 534–700 bin).
  - Türkçe ses parçasıyla ek kitle.
  - Kaynak gösterimi rakiplerin zayıf noktası.
- **Uzunluk:** 12 dakika.
- **Bölümler:** Hititler → Frigya ve Lidya → Persler → Makedonlar → Roma → Bizans → Selçuklular → Beylikler → Osmanlı → Cumhuriyet. Her dönem için "neden değişti" anlatımı, 1–2 cümle.
- **Kritik noktalar:**
  - Tarih iddiaları akademik atlaslara dayanmalı. Tartışmalı sınırlar "yaklaşık" olarak işaretlenmeli.
  - Siyasi hassasiyet nedeniyle tarafsız dil kullanılmalı.
- **Araçlar:** D3-geo, Natural Earth taban haritası, elle çizilmiş dönem sınırları (GeoJSON), Remotion.
- **Türkçe:** Türkçe ses parçası ve Türkçe başlık çevirisi.
- **Shorts kesitleri:**
  - "Anatolia in 60 seconds"
  - "The shortest-lived state"
  - "Where Troy was"
- **Başarı ölçütü:** Türkçe ses parçasının izlenme payı ve yorum kalitesi (düzeltmeler bir sonraki videoya geri bildirim olur).

---

## 18. Açık sorular ve sizden gerekenler

1. **Bilgisayarınızın donanımı:** İşlemci, ekran kartı (bellek miktarıyla) ve RAM. Bilgisayarınız bu oturuma bağlanmadığı için incelenemedi. Bu bilgi Blender ve yerel YZ araçlarını kullanıp kullanamayacağımızı belirler.
2. **Kanal adı** ve marka yönü onayı (bölüm 14).
3. **Ücretli araçlar:** ElevenLabs ya da YZ ara görüntü kullanılsın mı? İlk 30 gün için **önerilmiyor**.
4. **Haftalık zaman bütçeniz:** 10–20 saatlik insan emeği gerekiyor (senaryo onayı, doğrulama, son kontrol).
5. **Üretime başlama onayı:** Hiçbir video üretilmedi ve hiçbir kanal açılmadı. Onay verirseniz ilk adım, **U1** için üretim hattının kurulması ve bir test sahnesi olur.

**Doğrulanamayan konular:**
- TikTok'un Türkiye'deki para kazanma durumu.
- YouTube Ses Kitaplığı'nın şartları.
- Bazı lisansların ayrıntıları: whisper, Wikimedia.
- Kategori bazlı gerçek üretim süreleri.

---

## Ek A. İlk 5 kategoride incelenen kanallar

Bu tablo, ilk 5 kategoride incelenen ve konuyla ilgili olan kanalların listesidir; konu dışı kanallar (ör. Roblox, müzik, tepki videosu kanalları) çıkarıldı. Tüm kanallar (315) `veri/kanallar.csv` dosyasında, tüm videolar (5.042) `veri/videolar.csv` dosyasında.

| Kanal | Kategori | Abone | Toplam video | Son 15 videonun medyan izlenmesi (uzun video, yoksa Shorts) |
|---|---|---|---|---|
| [ENXGMA](https://www.youtube.com/channel/UCFTjC8OaMv_kP5frj9UU1Rw) | Karşılaştırma | 1.120.000 | 346 | 168.974 |
| [Global Data](https://www.youtube.com/channel/UCX_Pr8Pd1UBX5oG_HX--0nw) | Karşılaştırma | 803.000 | 234 | 86.741 |
| [Data Ball](https://www.youtube.com/channel/UCMxWtY5Wd_h8MohaM0gDWHQ) | Karşılaştırma | 356.000 | 185 | 183.635 |
| [Data World Studio](https://www.youtube.com/channel/UCk2SmYzV22BD7xiRyb0IXOA) | Karşılaştırma | 145.000 | 171 | 42.743 |
| [DeepField](https://www.youtube.com/channel/UCMXL1GfeRqrbR-FJSyuzqVg) | Karşılaştırma | 21.100 | 397 | 5.573 |
| [Fact Verse Offical](https://www.youtube.com/channel/UCK3oz71XTYqCDlZNLGfKx6g) | Karşılaştırma | 20.400 | 264 | 1.943 |
| [ASTERMAN66](https://www.youtube.com/channel/UCEHxp_GsJsZXs1pgM5TkmEQ) | Karşılaştırma | 19.700 | 663 | 1.436 |
| [ROX 1111](https://www.youtube.com/channel/UCDNQq2BmFdsM4LYaOSabtGA) | Karşılaştırma | 6.780 | 41 | 63.673 |
| [Earth Animation  3d](https://www.youtube.com/channel/UCFcEb3f2K3c9jWne7Uxx_sA) | Karşılaştırma | 2.950 | 422 | 607 |
| [CompareX](https://www.youtube.com/channel/UCn_XA3tPf-Ix5tztHNAuUng) | Karşılaştırma | 1.590 | 20 | 20.825 |
| [ColorFish3D](https://www.youtube.com/channel/UCcjFaJee4Esoupxv3ZkwLoA) | Karşılaştırma | 1.160 | 21 | 24.472 |
| [Twelve](https://www.youtube.com/channel/UCyxEycQFp6cKZrICzykplNw) | Karşılaştırma | 806 | 38 | 4.552 |
| [Comparex 3D](https://www.youtube.com/channel/UC8aUryXzhVYwlIhRiPkMiNw) | Karşılaştırma | 238 | 14 | 920 |
| [3D by Pranav](https://www.youtube.com/channel/UCFAV-9dRehrkR8xa-irb66A) | Karşılaştırma | 195 | 23 | 1.653 |
| [Prime Data](https://www.youtube.com/channel/UCmvsIAX6je7dVOGp4BW-CVQ) | Karşılaştırma | 43 | 8 | 1.666 |
| [Casual Geographic](https://www.youtube.com/channel/UC5Yo88QF-chdugJbAnB2tUw) | Harita | 4.330.000 | 190 | 2.136.480 |
| [Coğrafyanın Kodları](https://www.youtube.com/channel/UCIvX31CHx2RsFQM46qbjuJA) | Harita | 2.360.000 | 1.800 | 170.181 |
| [Simon Clark](https://www.youtube.com/channel/UCRRr_xrOm66qaigIbwFLvbQ) | Harita | 751.000 | — | 194.929 |
| [Yusuf Mert 11. Sınıf - Maarif](https://www.youtube.com/channel/UCu_805HoED0v411XVkv4kiQ) | Harita | 125.000 | 125 | 149.754 |
| [DK AI Tricks](https://www.youtube.com/channel/UC_bxziDLQocNe6DPoSJOfxQ) | Harita | 120.000 | 35 | 10.702 |
| [BigWiz Media](https://www.youtube.com/channel/UCim8nS9qSKA1r7NMWrSL-JQ) | Harita | 16.400 | 168 | 4.011 |
| [MaxiMaps ](https://www.youtube.com/channel/UC482aZhO_ojqsrXHy9rRHtw) | Harita | 7.600 | 60 | 14.048 |
| [Map Empire](https://www.youtube.com/channel/UCj-Js38v1vmAMC5Ez54DH9Q) | Harita | 5.910 | 18 | 134.321 |
| [Ai Geek](https://www.youtube.com/channel/UCS_hTKGKur8TcESrwV3zqrw) | Harita | 5.880 | 24 | 16.959 |
| [Geography Unmapped](https://www.youtube.com/channel/UCje1xb92wxiFFi9cCbtuqcg) | Harita | 782 | 7 | 122 |
| [Map Dynasty](https://www.youtube.com/channel/UCS0P9V2gi8_ZDEbJ6J18kVA) | Harita | 366 | 11 | 372 |
| [ÜMİT CAN HOCAN](https://www.youtube.com/channel/UC7kx9V-_-xx9PgnuFJbt5eA) | Matematik | 317.000 | 1.000 | 37.441 |
| [HyperCubist Math](https://www.youtube.com/channel/UCmRfRGubtOIeYZljwy_2m0g) | Matematik | 77.000 | 8 | 74.565 |
| [Margin](https://www.youtube.com/channel/UCtjLZANkZ4YMDMfmjABnp-w) | Matematik | 70.900 | 20 | 16.764 |
| [MathMotion](https://www.youtube.com/channel/UCJdmfxAU8MSZ5OY10hgqLMg) | Matematik | 41.200 | 291 | 11.412 |
| [Sayıların Ötesinde](https://www.youtube.com/channel/UC1VT4VKCOWx8QvhqM1D8CHQ) | Matematik | 9.690 | 78 | 1.564 |
| [Melcakes](https://www.youtube.com/channel/UC1dkxt75882uqjsZu_-PO1Q) | Matematik | 6.760 | 152 | 666 |
| [Lucas Ely Hernandez](https://www.youtube.com/channel/UC6YJfk6lH5lneVMpIk3yS7A) | Matematik | 5.690 | 207 | 15.343 |
| [ karanlık_animation](https://www.youtube.com/channel/UCV1_8b5rK14oVd5EFNTDGyQ) | Matematik | 2.720 | 95 | 855 |
| [AnimasyonlaBilim](https://www.youtube.com/channel/UCvqBxWWivF-BvClahR66dWw) | Matematik | 2.280 | 284 | 36 |
| [One Likes Alan Becker](https://www.youtube.com/channel/UC797g_iuMVN3UZMhtHOiAvQ) | Matematik | 2.230 | 18 | 17.638 |
| [YAPAY SINIF](https://www.youtube.com/channel/UCOOsIXoNkCBRPuqKECVTKsA) | Matematik | 924 | 570 | 0 |
| [SolarBalls](https://www.youtube.com/channel/UCQF0f62JXnfFSxKDmN8SDUg) | Uzay | 2.300.000 | 295 | 545.048 |
| [Big Data Factor](https://www.youtube.com/channel/UCHoVQZyKp_S-5gOr_TJHiWA) | Uzay | 103.000 | 63 | 241.075 |
| [AI Shenanigans](https://www.youtube.com/channel/UCsYo3ej_8Sk6N9CXchxjKAg) | Uzay | 40.300 | 191 | 14.102 |
| [Tage Animations](https://www.youtube.com/channel/UCnLK8FkdM6g0ojyQAHOGlTA) | Uzay | 5.130 | 45 | 46.256 |
| [R4TTLEBONES](https://www.youtube.com/channel/UCsNGDkfDw7S049Joe5_U50w) | Uzay | 1.350 | 23 | 908.483 |
| [MrNikita® #RoadTo2K #UniverseSizeComparison](https://www.youtube.com/channel/UC19ywoWCDXnSW-BVwnHK18g) | Uzay | 1.230 | 652 | 140 |
| [OctoPlots](https://www.youtube.com/channel/UCAbV719p_2YRqWWy102-92w) | Uzay | 658 | 3 | 385 |
| [IndigoAglow](https://www.youtube.com/channel/UCB-BIgTZOY-yk1gEjktY8eA) | Uzay | 507 | 57 | 20 |
| [TheJakeFiles](https://www.youtube.com/channel/UC1OZNksUSFf1s0BCkzvWhAQ) | Uzay | 323 | 10 | 32 |
| [LogicKhel](https://www.youtube.com/channel/UCrAUUxVwhLII-uH8Xpa14Og) | Uzay | 24 | 15 | 57 |
| [Lumen Omnia](https://www.youtube.com/channel/UC1V8he7lpMDxKGm6ckn8axQ) | Uzay | 9 | 37 | 2 |
| [Why in Frames](https://www.youtube.com/channel/UCrENmqxP4dKRPt2vr8OorYA) | Uzay | 5 | 9 | 62 |
| [Minor History ](https://www.youtube.com/channel/UCxvPRe8aEI1dTLHfvEMINsw) | Uzay | gizli | 3 | 15 |
| [What If](https://www.youtube.com/channel/UCphTF9wHwhCt-BzIq-s4V-g) | What If | 9.000.000 | 1.700 | 69.705 |
| [xkcd's What If?](https://www.youtube.com/channel/UC6IxnFzHofFJ5X2PycSMsww) | What If | 1.380.000 | 93 | 1.318.021 |
| [DJLovesEverything](https://www.youtube.com/channel/UCc3mdO_Y1VCZ4b28L7ZP2BA) | What If | 455.000 | 586 | 63.295 |
| [The Last Day](https://www.youtube.com/channel/UCN6XxorahzAiDNyRnI1of2g) | What If | 37.700 | 27 | 185.960 |
| [Toz TV](https://www.youtube.com/channel/UCuiPUADzFbt_SF-xlvCAC9Q) | What If | 1.660 | 25 | 4.734 |
| [Subject Zero](https://www.youtube.com/channel/UCMYV8ahKQIRopF9g4YmYJ_Q) | What If | 439 | 26 | 137 |
| [Ya Olursa?](https://www.youtube.com/channel/UCzs6wBwYNvi3I4vMEaWQoow) | What If | 425 | 11 | 2.987 |
| [Kafafikir](https://www.youtube.com/channel/UCwufgBUsrDl_-Zb7ECo9buQ) | What If | 10 | 17 | 15 |
| [Hakan Yıldırım ](https://www.youtube.com/channel/UCvS1yEN51y70WDaWKaUio6A) | What If | 6 | 2 | 724 |

## Ek B. Dosyalar

| Dosya | İçerik |
|---|---|
| `veri/videolar.csv` | 5.042 video: bağlantı, başlık, kategori, dil, format, yayın tarihi (ve durumu), izlenme, günlük ortalama izlenme, beğeni (RSS), yorum (veri yok), süre, kanal aboneliği, kanal normaline göre başarı katsayısı, görsel tarz tahmini, başlık kancası türü |
| `veri/kanallar.csv` | 315 kanal: abone, toplam video, son 15 videonun medyan ve en yüksek izlenmesi, haftalık yükleme, izlenme/abone oranı, beğeni oranı |
| `veri/shorts_raf.csv` | Arama sayfalarındaki Shorts raflarından 2.171 Shorts'un izlenme dağılımı |
| `veri/kategori_ozet.csv`, `veri/kategori_puanlari.csv` | Kategori metrikleri ve puanlar |
| `veri/agirlik_duyarlilik.csv` | 7 ağırlık senaryosu ve rastgele ağırlık testi sonuçları |
| `veri/dil_karsilastirma.csv` | İngilizce ve Türkçe karşılaştırması |
| `veri/ham/` | Ham JSONL kayıtları ve toplama günlükleri |
| `veri/resmi/` | İndirilen resmî YouTube politika sayfalarının metinleri |
| `scripts/` | `topla.py` (toplama), `analiz.py` ve `insa.py` (temizleme, CSV), `puanla.py` (puanlama, duyarlılık testi, grafikler), `kanit_paketi.py` |
| `research_notes/YZ video kanalı pazar araştırması/` | 7 araştırma notu (politika, gelir, ikincil platformlar, vaka çalışmaları, teknik altyapı, resmî doğrulama, veri bulguları) |
