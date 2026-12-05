# Görsel anlatım araştırması ve özgün görsel kimlik

*2026-11-30. Kapsam: Kurzgesagt, 3Blue1Brown, ScienceClic English, RealLifeLore. Son bölüm, bu araştırmadan çıkan kendi görsel kimliğimizi tanımlar.*

## 0. Yöntem ve sınır (dürüstlük notu)

**Hiçbir videoyu izlemedim.** Bu ortamda YouTube izleme sayfaları bot doğrulamasına yönlendiriyor. Videoların kare kare görüntüsüne, kamera hareketlerine ya da kurgu ritmine doğrudan erişimim yok. Aşağıdaki bilgiler **yalnızca yazılı kaynaklara** dayanıyor: kanalların kendi sayfaları, röportaj özetleri, basın profilleri, podcast özetleri ve araç belgeleri. Her bulgunun kaynağı yanında yazılı.

"Bu kanal şu sahnede şu kamera hareketini yapıyor" gibi gözleme dayalı iddialar bu belgede **yok**. Bu tür bir analiz için videoları sizin izleyip not almanız ya da kendi bilgisayarınızda bir zaman damgası listesi çıkarmanız gerekir.

## 1. Kaynaklardan çıkan yöntemler

### Kurzgesagt
- **Önce görsel metafor:** Eskiz aşamasında ekip her sahne için bir görsel metafora karar veriyor, sonra çizim başlıyor (kaynak: kurzgesagt.org/youtube, "Our video process" sayfası, arama özeti).
- **Ses tempoyu belirler:** Seslendirme animasyonun zamanlamasını belirliyor; animatörler sahneleri sese göre kuruyor (aynı kaynak).
- **Büyük emek:** Bir fikir ekrana gelene kadar 1.000 saati aşan iş harcanıyor; bir videoda 200'den fazla görsel panel, 8–12 haftalık bir süreç (Zencastr podcast açıklaması ve ikincil kaynak; raporlanmış).
- **Stil:** Düz tasarım, cesur renk alanları ve tekrar eden karakterler (kuşlar) (ikincil profil). Amaç "eğlenceli olsun, öğrenmek bonus" (aktarılmış söz).
- **Araçlar:** Adobe Illustrator ve After Effects (eski bir blog yazısı; güncelliği doğrulanmadı).

### 3Blue1Brown (Grant Sanderson)
- **Görsel hikâyenin parçası olmalı:** Güzel bir görsel tek başına yetmiyor; anlatıya örülmeli ve izleyicinin çözmek istediği bulmaca işlevi görmeli (Dropbox profili).
- **Matematik hikâye gibi:** Karakterler ve ilişkiler var; π gibi karakterleştirilmiş figürler (Stanford Daily).
- **"Matematiği icat etmek":** Sorgulamaya dayalı öğrenme; izleyici sonucu kendisi keşfediyormuş gibi hisseder (Wikipedia).
- **Kendi kodu:** Kendi Python animasyon motoru Manim'i yazdı (2015 civarı) (Wikipedia, IAPS röportajı).
- **Önce görsel sezgi:** Formel dilden önce görsel sezgi; programatik animasyonu yalnızca kodun değer kattığı yerde kullan (Antoine Buteau'nun röportaj özetleri; ikincil, gösterge niteliğinde).

### RealLifeLore (Joseph Pisenti)
- **Tempo:** Ana kanal tek kişilik üretim, haftada bir "yüksek kaliteli" video (RLL2 duyurusu).
- **Ton:** Özellikle tartışmalı konularda mümkün olduğunca tarafsız kalmaya çalışıyor (Plugged In incelemesi).
- **Harita ve anlatım üretim süreci:** Yazılı kaynakta **bulunamadı**.

### ScienceClic English (Alessandro Roussel)
- Süreç ve araçlar hakkında yazılı kaynak **bulunamadı**. Arama ilgisiz sonuçlar döndürdü. Bu kanal hakkında yöntem iddiası yapmıyorum.

### İzleyiciyi tutma (genel; resmî YouTube belgesi bulunamadı)
- YouTube Analytics'teki "Intro" ölçütü, izleyicilerin 30. saniyede hâlâ izleyen yüzdesidir (vidIQ'nun aktardığı YouTube tanımı).
- "İlk 15 saniye kritik" ifadesi YouTube'a atfediliyor, ancak bu yalnızca ikincil kaynaklarda geçiyor.
- **Kanca → karşılık döngüsü:** Kanca yalnızca başta değil, video boyunca tekrar eder (vidIQ).
- **Başlıkla uyum:** Kanca, başlık ve küçük resimle ilk 5–10 saniyede örtüşmeli (çeşitli bloglar).
- **Logo kancadan sonra:** Animasyonlu logo kancadan **sonra** gelmeli (Search Engine Land).
- **Hedef değerler:** 30. saniyede %60–70 izleyiciyi tutmak hedef olarak veriliyor. Kaynağa göre değişiyor; resmî değil.

## 2. Bu yöntemlerden bizim çıkardığımız ilkeler

Bunlar kopyalama değil, yöntem. Stil, karakter ve renk alınmadı.

1. **Bir sahne = bir soru + bir görsel metafor.** Her sahneye girmeden önce "izleyici burada neyi merak ediyor?" sorusu yazılır.
2. **Ses tempoyu belirler.** Önce seslendirme üretilir; sahne süreleri kelime zaman damgalarından hesaplanır. Bu bizim hattımızda otomatik (`ses/hizala.py`).
3. **Önce sezgi, sonra sayı.** Önce görsel etki (Ay büyür, gölge kaydırılır), sonra hesaplanmış sayı.
4. **Hesap görünür olmalı, ama ders anlatır gibi değil.** Sayılar sahnenin içinde, bir ölçüm aletinin göstergesi gibi belirir. Ayrı bir "denklem slaytı" yok.
5. **Kanca → karşılık döngüsü yaklaşık her 15–20 saniyede bir** (60–90 saniyelik pilotta 4–5 döngü).
6. **Logo yok, selamlama yok.** Kanal imzası yalnızca videonun sonunda.

## 3. Özgün görsel kimliğimiz: "Ölçüm Aleti" (çalışma adı)

**Fikir:** Gerçekçi ışıklandırılmış uzay sahnelerinin üstüne binen ince, hassas bir ölçüm katmanı. İzleyici bir bilim aletinin ekranından bakıyormuş gibi hisseder.

**Neden özgün:**
- Kurzgesagt'ın düz ve çok renkli illüstrasyonundan ayrışır: biz gerçek doku ve gerçek ışık kullanıyoruz.
- 3Blue1Brown'ın siyah zemin üstündeki saf matematik estetiğinden ayrışır: biz gerçek nesneleri ölçüyoruz.
- Harita kanallarının düz 2D haritalarından ayrışır: biz 3D küre ve gerçek veri katmanı kullanıyoruz.

| Öğe | Karar |
|---|---|
| **Zemin** | Derin lacivert-siyah (#05070c); gerçek yıldız alanı (deterministik) |
| **3D** | NASA dokuları (kamu malı), tek güçlü güneş ışığı, atmosfer halesi, yavaş "dolly" kamera (kameranın ileri-geri kayması) ve yörünge hareketleri; asla sabit kare yok |
| **Ölçüm katmanı** | İnce çizgiler (2 px); sabit genişlikli rakamlar; köşe parantezleriyle çerçevelenmiş hedef işaretleri |
| **Sınıf renkleri** (bilimsel dürüstlük görsel dilin parçası olur) | Hesaplanan **beyaz** · Simüle edilen **camgöbeği** #5fd4ff · Kaba tahmin **kehribar** #ffb547 (≈ işaretiyle) · Canlandırma **gri kesik çizgi** + "exaggerated" etiketi |
| **Yazı tipleri** | Başlık: *Space Grotesk* (SIL OFL); rakam: *JetBrains Mono* (SIL OFL); ikisi de Google Fonts'tan ve ticari kullanım serbest |
| **Hareket** | Kameraya Remotion'ın `interpolate` ve `Easing.bezier` fonksiyonlarıyla eğrisel hareket; yaylı (spring) giriş-çıkışlar; sahne geçişlerinde ışık sızması ya da eşleşen kesme (bir sahnedeki şeklin bir sonrakinde devam etmesi) |
| **Ses** | Sakin, güvenilir anlatıcı; sentezlenmiş ambiyans pad; ölçüm "tık"ları, geçişlerde "whoosh" sesleri; konuşma sırasında müzik otomatik kısılır |
| **Altyazı** | Kelime kelime vurgulamalı, alt orta; altyazı kutusu yok, okunurluk için yazının arkasında hafif gölge |

### Denenen ikinci yaklaşım: "Stilize harita"
- Düz renkli vektör küre (D3-geo + Natural Earth), kalın renk alanları, gölgesiz.
- Daha hızlı render ve kolay okunurluk; harita ve coğrafya videolarına daha uygun olabilir.
- Pilotta bu iki yaklaşım aynı sahne üzerinde karşılaştırılıyor (`out/karsilastirma_*.png`).

## 4. Kaynaklar

- kurzgesagt.org/youtube ("Our video process")
- phdnet.mpg.de, Episode 25 "Kurzgesagt and visual science ft. Philipp Dettmer"
- artsatmichigan.umich.edu, "Simple, Bright, Beautiful: The Work of Kurzgesagt" (2019)
- blog.dropbox.com, Grant Sanderson profili
- stanforddaily.com (2020-01-24)
- en.wikipedia.org/wiki/3Blue1Brown
- iaps.info (2025-01-22)
- antoinebuteau.com/lessons-from-grant-sanderson
- rosetta.to/u/reallifelore (RLL2 duyurusu)
- pluggedin.com, RealLifeLore incelemesi
- vidiq.com/blog/post/audience-retention-secrets-youtube
- searchengineland.com/guide/audience-retention

Hepsi web aramasıyla erişildi (2026-11-30). Sayfaların çoğu doğrudan açılmadı; bilgiler arama özetlerinden alındı ve öyle işaretlendi.
