# U1 "Ay iki kat yakın olsaydı?": pilotlar, tam videolar ve ölçümler

Tarih: 2026-12-01 (UTC). Bu rapordaki her sayı `kayit/` altındaki bir ölçüm ya da denetim dosyasından okunmuştur.
Ölçülemeyen şeyler açıkça "ölçülmedi" diye yazılmıştır. **Hiçbir şey yüklenmedi ya da yayınlanmadı, kanal açılmadı,
ücretli hizmet kullanılmadı.**

## 1. Özet

| Çıktı | Süre | Otomatik denetim (geçti / uyarı / kaldı) | Üretim duvar saati | Elektrik (tahmini) |
|---|---|---|---|---|
| EN pilot v2 | 90,1 sn | 32 / 4 / 0 | 821,7 sn | $0,0022 |
| TR pilot v3 | 87,7 sn | 32 / 5 / 0 | 9.127 sn (v2 TTS, CPU çakışmalı) + 905 sn (v3) | ≈ $0,02 |
| EN tam video v2 | 850,6 sn (14:11) | 68 / 16 / 0 | 5.493 sn (ilk sürüm) + 7.479 sn yeniden render | $0,015 (ilk sürüm) |
| TR tam video | 1.058,0 sn (17:38) | 67 / 17 / 0 | 11.779 sn + 5.759 sn ses yaması | $0,032 (+ yama) |
| **EN tam video v3** | 850,9 sn (14:11) | 69 / 15 / 0 | 5.814 sn (TTS baştan + render) + 899 sn paket | $0,016 + paket |
| **TR tam video v3** | 1.058,4 sn (17:38) | 69 / 15 / 0 | 368 sn tek cümle + 6.204 sn render + 928 sn paket | $0,017 + paket |

- Para harcanmadı. Elektrik tahmini, 65 W ve $0,15/kWh varsayımıyla duvar saatinden hesaplandı (`sistem/defter.py`).
- Bütün denetimler otomatik çalıştı. Hiçbir sonuç elle değiştirilmedi. Bazı uyarıların yanlış alarm olduğu aşağıda
  gerekçesiyle yazılıdır.
- Seslerin doğallığını ölçemiyorum. WER yalnızca anlaşılırlığı ve doğru okumayı ölçer. Yayından önce bir insanın
  videoları dinlemesi gerekir (§7).

## 2. Seslendirme (TTS) seçimi

Yalnızca ücretsiz ve ticari kullanıma izin veren motorlar denendi. Ölçüt Whisper (faster-whisper small) ile ölçülen
WER/CER'dir. Ölçümler `out/tts_karsilastirma/degerlendirme.json` dosyasındadır.

| Dil | Seçim | Gerekçe | Elenenler |
|---|---|---|---|
| EN | Kokoro-82M `bm_lewis` (Apache-2.0) | WER %1,3, CER %0,2; denenenlerin en düşüğü | bm_fable %2,6, am_michael %5,1, Piper %5–9, Chatterbox %7,7; Piper ryan/dfki ticari olmayan lisanslı |
| TR | Chatterbox Multilingual (MIT, Perth filigranı açık), referans ses Kokoro bm_lewis çıktısı | WER %7,1; varsayılan ses %14,3, espeak %55 | espeak (anlaşılmaz), Chatterbox varsayılan |

- Türkçe motor yavaştır: tam video için seslendirme 4.282 sn, kalite kapısı 2.291 sn sürdü.
- Türkçe kalite kapısı cümle cümle çalışır: her cümle Whisper ile dinlenir, eşiği geçemeyen cümle 3 farklı tohumla
  yeniden üretilir.
- Tam videoda bu kapıdan sonra 164 cümlenin 15'i hâlâ eşiğin üstündeydi. Bunları §5'teki ses yaması düzeltti.

## 3. Bilimsel doğruluk

- **Model testleri:** 19/19 test geçti; NASA ve Wikipedia referanslarına karşı (`kayit/u1_model_testleri.json`).
  Varsayımlar ve modellenmeyenler `kayit/u1_model_kaydi.md` dosyasındadır.
- **Senaryo iddiaları:** Her iddia model çıktısıyla otomatik karşılaştırıldı. Tam videoda bütün bilim kontrolleri
  geçti (fark < %2).
- **Ekrandaki etiketler:** Her sayının yanında nasıl elde edildiği yazılır: ÖLÇÜLDÜ, HESAPLANDI, SİMÜLE EDİLDİ,
  KABA TAHMİN ya da İLLÜSTRASYON.
- **Kapsam dışı bırakılanlar:** Şehir bazında taşkın ve deprem tahmini yapılmadı. Videoda "modellenmedi" diye
  ayrı bir bölüm olarak gösteriliyor.
- **Bağımsız kontrol:** Render'dan ölçülen tam gölge genişliği 1.751 km, analitik değer 1.749 km.
- **Sonraki sürüme metin notu:** Fren bölümündeki "turn the Earth's spin into a tiny amount of heat" ifadesi fiziksel
  olarak yanlış değil, ama "tiny" yanıltıcı olabilir. Okyanuslardaki gelgit sürtünmesi küresel ölçekte terawatt
  düzeyindedir. Kaynaklı bir sayı eklenmeden düzeltilmesi önerilir. Yeni seslendirme ve render gerektirdiği için bu
  sürümde değiştirilmedi.

## 4. Pilotlar (60–90 sn)

- **EN pilot v2:** 90,1 sn. Denetim 32 / 4 / 0. Toplam 821,7 sn: render 693,6 sn, TTS 83,9 sn.
- **TR pilot v1:** 108,4 sn; 90 sn hedefinin dışında. İlk teslimde bunu belirtmemiştim; sonradan süre kontrolünü
  denetime ekledim.
- **TR pilot v2:** Metin 142 sözcüğe kısaltıldı ve düzeltilmiş telaffuz sözlüğüyle üretildi. Sonuç 94,1 sn, yine
  hedef dışı. Denetim 28 / 6 / 3. TTS, render ile aynı anda çalıştığı için 7.806 sn sürdü.
- **TR pilot v3:** Chatterbox'ın hız parametresi olmadığı için hatta iki seçenek eklendi.
  - `--tempo 1.08`: perdeyi koruyan atempo.
  - `--mevcut-tts`: v2'nin seslendirmesini yeniden kullanır.
  - Sonuç: 87,7 sn, denetim 32 / 5 / 0, yalnızca 905 sn sürdü.
  - Kulakla kontrol: kancadaki "doğuyor" Whisper'a "doluyor" diye geliyor.
  - v2 dosyası `out/u1_pilot_tr/u1_pilot_tr_v2_94sn.mp4` olarak saklandı.
- **Denetim ölçümü düzeltmeleri:** WER artık sözlük uygulanmış seslendirme metnine göre de hesaplanıyor. "Ay da" ile
  "ayda" sesteşliği normalleştirildi.
- **Görsel yaklaşım karşılaştırması:** A gerçekçi 3B (NASA dokuları ve özel shader), B stilize d3 küre. Karşılaştırma
  görseli `out/onizleme/karsilastirma_tutulma.png`. B yaklaşık %30 daha hızlı render ediliyor. Kanal kimliği için A
  seçildi; B, harita ağırlıklı sahnelerde kullanılıyor.

## 5. Tam videolar (14–18 dk)

### EN v2 (14:11)

- **v1'de bulunanlar:** Karanlık ya da zayıf beş sahne: gökyüzü 3. çekim, bahar/ölü gelgit girişi, yörünge etiketleri,
  Ay'dan bakış, lazer ve ay tutulması. Hepsi yeniden tasarlandı.
- **Yeniden render'ın ilk denemesi başarısız oldu:** 16075. karede 33 sn'lik kare zaman aşımı. Neden, aynı anda
  çalışan Türkçe TTS'in CPU'yu doldurmasıydı. Zincir betiği bu hatayı yutup "bitti" yazmıştı. Düzeltildi: betik artık
  çıkış kodunu yazıyor, kare zaman aşımı 180 sn. İkinci deneme başarılı oldu.
- **Denetim:** 68 / 16 / 0.
- **Uyarıların ayrıntısı:**
  - 14'ü bilgi amaçlı "sayılar" karşılaştırması: TTS sayıyı yazıyla okuyor, Whisper bazen rakamla yazıyor.
  - Biri siyah kare uyarısı. Kareler tek tek incelendi: siyah değil, ince çizgili koyu zeminli kadran ve grafik
    sahneleri. Yanlış alarm.

### TR (17:38)

- **İlk denetim:** 64 / 18 / 2.
- **Bulunan gerçek sorunlar:**
  - (a) Telaffuz sözlüğü hatası, benden kaynaklandı. "yarı mesafe → mesafenin yarısı" kuralı ekli kelimeleri
    bozuyordu: "yarı mesafedeki" seslendirmeye "mesafenin yarısıdeki" olarak gidiyordu. Sözlük, ekli biçimleri önce
    uygulayacak şekilde düzeltildi.
  - (b) Bazı cümlelerde TTS telaffuz hataları: "uzun" → "üvün", "doğru" → "dolu", "frenlerine" → "frenderine".
- **Yeni araç `uretim/ses_yama.py`:**
  - Hedef 18 cümleyi 4 yeni tohumla yeniden seslendirir.
  - Her adayı eski cümlenin süresine atempo ile birebir oturtur. 0,80–1,25 oranı dışındaki adaylar reddedilir.
  - Oturtulmuş hâli yeniden dinleyip puanlar; eskisinden iyi değilse eskisini bırakır.
  - Video ve altyazı zamanlaması değişmez, böylece 80 dakikalık render tekrarlanmaz.
- **Yamanın sonucu:** 9/18 cümle iyileşti, 6'sı sıfır hataya indi. Süre 5.759 sn; bunun 5.263 sn'si TTS, çünkü
  render ile aynı anda çalıştı.
- **Denetim ölçümü düzeltmeleri:** Türkçe için iki düzeltme yapıldı.
  - Whisper'ın "Güneş 'in" ve "%46'dan" yazımları artık hata sayılmıyor.
  - "gel, git" yazımı "gelgit" olarak normalleştiriliyor; sözlük bunu bilerek "gel git" diye okutuyor.
  - Yan etkisi: sayı köküyle başlayan birkaç sıradan kelime ("altına" gibi) WER'den düşüyor.
- **Son denetim:** 67 / 17 / 0.
  - Toplam WER (sayılar hariç): 0,058.
  - Altyazı-ses uyumu: ±250 ms içinde %98,1.
  - Ses yüksekliği -14,5 LUFS, gerçek tepe -1,4 dBFS.
- **Kalan bilinen kusurlar:**
  - "Fundy" özel adı Whisper'a "FAMDI" diye geliyor.
  - "Ay da" ile "Ayda" sesteş.
  - Fren bölümünde bir kelime ("frenlerine") hâlâ şüpheli.
  - Bunların kulakla kontrol edilmesi gerekir.

### v3 (her iki dil, en güncel sürüm)

Değişenler: fren cümlesi metni ("dönüş enerjisini yavaş yavaş ısıya dönüştürür"), ay tutulması sahnesinde
"Dünya'nın gölgesi" etiketinin Ay diskinin dışına alınması, gerçek dikey Shorts, ağır iş kilidi (`uretim/kilit.py`).

- EN: TTS baştan (Kokoro, hız 0,87). WER 0,016, -14,0 LUFS, altyazı uyumu %99,6 (`kayit/log_denetim_tam_en.txt`).
- TR: yalnızca değişen fren cümlesi yeniden seslendirildi (`uretim/cumle_yenile.py`, 4 tohum), geri kalan 163 cümle
  önceki sürümden. WER 0,050 (önce 0,058), -14,5 LUFS, altyazı uyumu %99,9 (`kayit/log_denetim_tam_tr.txt`).
  Uyarı veren bölümler: fren 0,082 ve lazer 0,119 (eşik 0,08).
- Bulunan ve düzeltilen hata: aday seçiminde %3 altı CER puanı sıfırlandığı için eşitlikte ilk aday seçiliyordu; bu
  aday Whisper'a göre "tabanlarına" yerine "tabanlarımı" diyordu. Eşitlikte artık ham CER karar veriyor; hatasız aday
  (tohum 1) kullanıldı ve TR render bu kayıtla baştan yapıldı (`kayit/cumle_yenile_u1_tam_tr.json`).
- Bilinen görsel kusur (v3 render'ında var, kod düzeltildi, sonraki render'da gelecek): TR "Gelgitte Güneş'in payı"
  değeri "46% → 5,7%" yazıyor; Türkçe biçim "%46 → %5,7" olmalı.

### Paket (her iki dil)

- Küçük resim: 1080p'de render edilip 1280×720'ye indirildi.
- Başlık ve açıklama: bölüm zaman damgaları, etiket açıklaması, varsayımlar ve kaynaklarla.
- SRT altyazı dosyası.
- 3 Shorts, 1080×1920.
- `meta_<dil>.json`: YZ beyanı gerekçesiyle birlikte.
- Shorts (v3): sahne 1080×1920'de yeniden render ediliyor (`U1Dikey` kompozisyonu; kanca, tutulma ve bahar/ölü gelgit
  sahneleri dikey ekrana uyarlandı). Kesim, 58 sn'den önceki son cümle sonunda. Süreler: EN 26,0 / 57,6 / 49,3 sn;
  TR 36,5 / 52,0 / 53,9 sn. Kareleri tek tek incelendi: içerik çerçevede, başlık ve altyazı YouTube arayüzünün
  kapladığı alanların dışında. Dikey render başarısız olursa paket eski bulanık arka plan yöntemine döner;
  `meta_<dil>.json` içindeki `yontem` alanı hangisinin kullanıldığını yazar (v3'te altısı da `dikey_render`).

## 6. Süre, donanım ve maliyet

Donanım: bulut kapsayıcısında yalnızca CPU; GPU yok. Render, headless Chromium + SwiftShader (`--gl=swangle`) ile
4 eşzamanlı sekmede yapılıyor.

| Aşama | EN tam (850 sn video) | TR tam (1.058 sn video) |
|---|---|---|
| TTS | 306,9 sn | 4.282,3 sn |
| TTS kalite kapısı | 187,9 sn | 2.290,7 sn |
| Whisper hizalama | 182,2 sn | 165,7 sn |
| Müzik + SFX | 77,3 sn | 83,2 sn |
| Miks + loudness | 78,7 sn | 73,5 sn |
| Render | 4.616,9 sn (video saniyesi başına 5,4 sn) | 4.831,9 sn (video saniyesi başına 4,6 sn) |
| Toplam | 5.493 sn (1,5 sa) | 11.779 sn (3,3 sa) |

- **Ölçüm sınırlaması:** Render'ın CPU süresi eksik ölçülüyor. Chromium alt süreçleri `RUSAGE_CHILDREN`'a tam
  yansımıyor. Bu yüzden elektrik tahmini CPU süresinden değil, duvar saatinden hesaplanıyor.
- **Maliyet:** Hizmet maliyeti $0. Elektrik tahmini toplam yaklaşık $0,05; defterde 4 üretim kaydı, 5,25 saat.
- **Darboğazlar:**
  - CPU render, tek dil için yaklaşık 1,3 saat.
  - Türkçe TTS: Chatterbox CPU'da yavaş, render ile aynı anda çalışınca cümle başına yaklaşık 10 dakikaya çıkıyor.
  - Ders: ağır işler sıraya konmalı, aynı anda çalıştırılmamalı.

## 7. İnsan müdahalesi

- **Bu üretimde (ölçülen):** Hattın kendisi insan girdisi olmadan çalıştı. Kullanıcıdan alınan tek karar başlangıçtaki
  yön seçimiydi.
- **Kalite için gereken (tahmin, ölçülmedi):** Video başına yaklaşık 45–60 dakika:
  - iki dilde tam dinleme, yaklaşık 32 dk;
  - pafta, küçük resim ve Shorts kontrolü, yaklaşık 10 dk;
  - açıklama okuma ve yükleme onayı, yaklaşık 5–10 dk.
- **Yükleme onayı:** Bilinçli olarak otomatikleştirilmedi. `sistem/youtube.py` gerçek yükleme için üç katmanlı onay
  istiyor ve her zaman "özel" olarak yüklüyor.

## 8. Politika ve telif

- **Varlıklar:**
  - NASA Blue Marble ve LROC dokuları, Natural Earth: kamu malı.
  - Space Grotesk ve JetBrains Mono: OFL.
  - Müzik ve SFX: kodla üretildi (numpy), dış kaynak yok.
  - Kokoro: Apache-2.0. Chatterbox: MIT. Türkçe ses klonunun referansı da Kokoro çıktısı.
  - Manifest `public/varlik_lisanslari.json`; denetim eksik varlık olmadığını doğruladı.
- **YPP kuralları:** blog.youtube'da doğrulandı. Gelir paylaşımı uzun videolarda %55, Shorts'ta %45. "Özgün olmayan
  içerik" riskine karşı her bölüm hesaplanan veriyle, konuya özel sahne olarak tasarlandı. Kalıp tekrarı denetim
  dışında, insan gözüyle izlenmeli.
- **YZ beyanı:** Gerçekçi olmayan animasyon için beyan gerekmiyor (YouTube yardım sayfası 14328491). Sentetik
  anlatıcı sesi gerçek bir kişiyi taklit etmiyor. Gerekçe `meta_<dil>.json` içinde; son karar yayın öncesinde
  kullanıcınındır.

## 9. Sonraki adımlar

1. Kullanıcı dinlemesi; özellikle TR fren, lazer ve kıyılar ("Fundy") bölümleri, EN kapanıştaki sayılar.
2. ~~Fren metni, tutulma etiketi, dikey Shorts, ağır iş kilidi~~: v3'te yapıldı.
3. TR yüzde biçimi düzeltmesinin bir sonraki TR render'ına girmesi (kullanıcı geri bildirimiyle birleştirilecek).
4. TR TTS hızı: daha hızlı bir yerel motorun ya da GPU'nun değerlendirilmesi. Ücretliyse önce onay alınacak.
