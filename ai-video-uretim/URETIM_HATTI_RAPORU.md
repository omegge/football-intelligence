# Üretim hattı raporu: ilk kurulum ve test klibi

*Tarih: 2026-11-30 · Kapsam: araştırma raporunda önerilen "hesaplanmış bilim" kanalı için kod tabanlı üretim hattının ilk kurulumu ve ilk videonun (U1, "What If the Moon Orbited at Half the Distance?") 15 saniyelik test klibi.*

> Hiçbir video yayınlanmadı, hiçbir kanal açılmadı, hiçbir ücretli hizmet kullanılmadı. Test klibinde seslendirme yok.

---

## 1. Özet

- **Kod tabanlı üretim hattı çalışıyor.** Python ile fizik hesabı yapılıyor, sonuçlar bir JSON dosyasına yazılıyor, Remotion + React + Three.js animasyonu bu dosyadan okuyor ve FFmpeg ile MP4 üretiliyor. Hattın tamamı ücretsiz ve ekran kartı gerektirmiyor.
- **Render hızı ölçüldü.** 15 saniyelik 1920×1080, 30 fps'lik klip, 4 çekirdekli bulut işlemcisiyle (Intel Xeon 2,1 GHz, ekran kartı yok) **21–23 saniyede** render edildi. Üç ayrı denemede aynı sonuç alındı. Kabaca **gerçek sürenin 1,5 katı** hızında demek.
  - Bu orana göre, aynı yoğunlukta 15 dakikalık bir video yaklaşık 21–25 dakikada render olur. Bu bir **tahmin**: doğrusal varsayıma dayanıyor ve daha ağır 3D sahneler yavaşlatabilir.
  - Araştırma raporunda yazdığım "30–90 dakika" tahmininden daha iyi bir sonuç.
- **Videodaki bütün sayılar koddan geliyor.** Hesap betiği kendini ölçülen değerlerle sınıyor. Ay'ın dolanım süresini 27,28 gün buluyor; ölçülen değer 27,32 gün, fark %0,2.
- **Henüz eksik olanlar:**
  - Seslendirme
  - Altyazı
  - Müzik
  - Harita modülü
  - Dünya dokusu (Dünya'yı fotoğrafa benzer gösterecek yüzey görüntüsü)
  - Türkçe ses parçası

  Bunların çoğu, bu ortamda kapalı olan birkaç sitenin açılmasını bekliyor (bölüm 7).

---

## 2. Kurulan yapı

```
ai-video-uretim/
├── hesap/
│   └── ay_yari_mesafe.py      # Fizik hesapları (Python) → src/veri/*.json
├── src/
│   ├── tema.ts                # Kanal görsel kimliği: renkler, yazı tipi, 1920×1080, 30 fps
│   ├── Root.tsx               # Kompozisyon: AyYariMesafeTest (450 kare = 15 sn)
│   ├── veri/
│   │   └── ay_yari_mesafe.json  # Hesap çıktısı (videonun tek veri kaynağı)
│   └── ay/
│       ├── DunyaAySahnesi.tsx   # Gerçek ölçekte 3D Dünya–Ay (Three.js)
│       ├── DenklemSahnesi.tsx   # "We ran the numbers" denklem kartları
│       └── GelgitSahnesi.tsx    # Gelgit genliği karşılaştırması (çubuk grafik)
├── out/                       # Render çıktıları (git dışında)
├── package.json               # Remotion 4.0.547, three 0.187.0, @react-three/fiber 9.8.2
└── URETIM_HATTI_RAPORU.md     # Bu dosya
```

| Bileşen | Sürüm | Lisans ve not |
|---|---|---|
| Remotion (`remotion`, `@remotion/cli`, `@remotion/three`) | 4.0.547 | Bireyler ve 3 kişiye kadar ekipler için ücretsiz; 4 kişi ve üzeri şirket lisansı ister |
| React | 19.3.1 | MIT |
| three.js | 0.187.0 | MIT |
| @react-three/fiber | 9.8.2 | MIT |
| Python (hesap) | 3.13, yalnızca standart kütüphane | — |
| Headless Chromium (render) | Ortamda hazır kurulu (`/opt/pw-browsers`) | Remotion'a `--browser-executable` ile verildi |
| FFmpeg | Ortamda hazır kurulu | Kodlama ve önizleme kareleri |

Yararlanılan beceriler:
- `remotion-create`: proje iskeleti.
- `remotion-markup` ve `3d`: Kural olarak bütün animasyonlar `useCurrentFrame()` ile sürülüyor; `useFrame` yasak ve kullanılmadı.
- `video-layout`: güvenli alan ve asgari yazı boyutu kuralları.

---

## 3. Hesap katmanı ("hesaplıyoruz" iddiasının dayanağı)

`hesap/ay_yari_mesafe.py` dosyasının çıktısı:

| Büyüklük | Bugün | Ay yarı mesafede | Yöntem |
|---|---|---|---|
| Ortalama mesafe | 384.400 km | 192.200 km | Senaryo |
| Gelgit kuvveti | 1× | **8×** | Gelgit kuvveti mesafenin küpüyle ters orantılı (1/r³) |
| Açık okyanus denge gelgiti genliği | 0,535 m | **4,281 m** | h = (3/2)(M_ay/M_Dünya)(R⁴/a³) |
| Ay'ın yörünge dönemi | 27,28 gün (hesap), 27,32 gün (ölçülen) | **9,65 gün** | Kepler'in 3. yasası |
| Ay'ın evrelerinin tekrar süresi (sinodik ay) | 29,53 gün | **9,91 gün** | 1/(1/T − 1/yıl) |
| Gökyüzündeki açısal çap | 0,518° | 1,036° | 2·atan(R/a) |
| Gökyüzündeki görünür alan | 1× | **4×** | (açısal çap oranı)² |
| Roche sınırı (Ay'ın parçalanacağı mesafe) | 9.483 km (katı) – 18.365 km (akışkan) | Yeni mesafe bunun çok dışında → **güvenli** | Roche formülü |

- **Kaynak değerler:** NASA Moon ve Earth Fact Sheets, CODATA 2018 kütle çekim sabiti.
- **Otomatik kontroller (`assert`):** Hesaplanan bugünkü dönem ölçülen dönemle %1 içinde olmalı; gelgit kuvveti oranı tam 8 olmalı.
- **Videoda açıkça belirtilen basitleştirmeler:**
  - Dairesel yörünge, iki cisim.
  - Denge gelgiti modeli. Gerçek kıyı gelgitleri havza şekline göre çok farklıdır.
  - 3D sahnede gelgit şişkinliği görsel olarak abartılıdır.

---

## 4. Test klibi: `out/ay_yari_mesafe_test.mp4`

| Özellik | Değer |
|---|---|
| Süre | 15,0 sn (450 kare) |
| Çözünürlük | 1920×1080, 30 fps, H.264 |
| Dosya boyutu | ~770 kB |
| Ses | Yok (seslendirme henüz eklenmedi) |

Sahneler:
1. **0–6 sn, gerçek ölçekte Dünya–Ay.**
   - Kanca metni: "What if the Moon were twice as close?"
   - Ay 384.400 km'den 192.200 km'ye yaklaşıyor; mesafe sayacı ve "Tidal force ×1.0 → ×8.0" sayacı canlı değişiyor.
   - Cisimler halkayla işaretli ve etiketli.
   - Son saniyede kamera Dünya'ya yaklaşıyor ve abartılı gelgit şişkinliği görünüyor.
   - Köşede "Distances to true scale / Tidal bulge exaggerated" notu var.
2. **6–11 sn, "We ran the numbers".** Dört denklem kartı sırayla geliyor: gelgit kuvveti 8×, ay 27,3 günden 9,7 güne iniyor, Ay gökyüzünde 4 kat büyük görünüyor, Roche sınırına göre güvenli.
3. **11–15 sn, açık okyanus gelgiti.** Çubuk grafikte 0,54 m ile 4,28 m karşılaştırılıyor. Altta model uyarısı ve kaynaklar yazıyor.

Görsel kimlik: koyu zemin (#0b0f17), tek vurgu rengi (#4da3ff), sabit yazı tipi. Bütün metinler güvenli alanın içinde. Ana başlık 76 px, destek metinleri 40 px ve üzeri.

---

## 5. Karşılaşılan sorunlar ve çözümler

| Sorun | Neden | Çözüm |
|---|---|---|
| 3D sahnede kamera hareket etmiyordu, etiketler cisimlerle hizalanmıyordu | `ThreeCanvas` bileşenine verilen kamera ayarı yalnızca ilk karede uygulanıyor | Kamera konumunu her karede `useThree()` ve `useLayoutEffect` ile ayarlayan bir `Kamera` bileşeni yazıldı; kamera kare numarasına bağlandı |
| Gerçek ölçekte Dünya ve Ay neredeyse görünmüyordu | Gerçek mesafe Dünya yarıçapının 60 katı; Dünya ekranda yaklaşık 20 piksel kalıyor | Kamera iki cismin ortasına alındı, cisimler halka ve etiketle işaretlendi, sahne sonunda Dünya'ya yaklaşıldı. "Gerçek ölçek" vurgusu kanalın kimliğinin bir parçası olarak bilinçli tutuldu |
| Gelgit sahnesinde etiketler kaynak notunun üstüne biniyordu | Çubuk yüksekliği ve etiket genişliği fazlaydı | Çubuk yüksekliği 440 px'e düşürüldü, etiket genişliği 520 px'e çıkarıldı, not aşağı alındı |
| Render'ı yapacak tarayıcı | Remotion kendi tarayıcısını indirmek istiyor | Ortamda kurulu `chrome-headless-shell` kullanıldı; 3D çizim, ekran kartı olmadan yazılımla yapılıyor (`--gl=swangle`) |

---

## 6. Politika ve telif uyumu (test klibi için)

- **YZ beyanı gerekmez.** İçerik tamamen animasyon ve gerçekçi görünmüyor. YouTube'un resmî sayfası, tamamen animasyonlu videolardaki YZ animasyonunu açıklama gerektirmeyen örnekler arasında sayıyor.
- **Üçüncü taraf görsel, müzik ya da logo yok.** Bütün geometri kodla üretildi; NASA logosu kullanılmadı.
- **Kaynaklar ekranda gösteriliyor.** Model basitleştirmeleri de açıkça yazılı. Bu, "inauthentic content" riskine karşı editoryal emeği belgeliyor.

---

## 7. Henüz yapılmayanlar ve bunlar için gerekenler

| İş | Gereken | Durum |
|---|---|---|
| **Seslendirme (İngilizce)** | Kokoro-82M (Apache-2.0) ya da Chatterbox (MIT). Model dosyaları Hugging Face'ten indirilir. | `huggingface.co` bu ortamda **kapalı**. Sizin onayınızla ağ izin listesine eklenebilir ya da seslendirme kendi bilgisayarınızda üretilir. |
| **Türkçe ses parçası** | Chatterbox Multilingual (Türkçe destekli) | Aynı engel. Ayrıca Türkçe özel isimlerin telaffuz kontrolü gerekir. |
| **Altyazı** | whisper.cpp ya da faster-whisper ve `@remotion/captions` | Model indirmesi aynı engele takılıyor. |
| **Dünya dokusu** | NASA Blue Marble (kamu malı) | NASA görsel sitesi kapalı; onayla açılabilir. |
| **Kıyı ve gelgit haritaları** | Natural Earth kıyı çizgileri (kamu malı) + D3-geo | `naturalearthdata.com` kapalı; onayla açılabilir. |
| **Müzik** | YouTube Ses Kitaplığı ya da CC0 müzik | Ses Kitaplığı şartları doğrulanmadı. İlk videolarda yalnızca ambiyans sesi önerilir. |
| **Tam video (14–18 dk)** | Senaryo, 8–10 sahne, seslendirme | Yukarıdakiler hazır olunca. |

---

## 8. Sonraki adımlar (önerilen sıra)

1. **Onayınızla şu siteleri ağ izin listesine ekleyelim:** `huggingface.co` (seslendirme ve altyazı modelleri), `naturalearthdata.com` (harita verisi), NASA'nın görsel sitesi (Dünya dokusu).
2. **Ücretsiz seslendirme modelini kuralım ve 30 saniyelik İngilizce + Türkçe ses örneği üretelim.** Ses kalitesine birlikte karar veririz; ElevenLabs yalnızca gerekirse ve onayınızla devreye girer.
3. **U1 senaryosunu yazalım.** 14–18 dakika, kaynak listesiyle; senaryo onayı sizde.
4. **Tam U1'i üretelim, ardından K1 (roketler) ve H1 (Anadolu sınırları) için ortak modülleri** (ölçek sahnesi, harita sahnesi) ekleyelim.
5. **Kanal adı ve kanal açılışı:** Yalnızca sizin açık onayınızla.

---

## 9. Nasıl çalıştırılır

```bash
cd ai-video-uretim
npm i                                   # bağımlılıklar (ilk seferde)
python3 hesap/ay_yari_mesafe.py         # hesapları yenile → src/veri/ay_yari_mesafe.json
npx remotion studio                     # tarayıcıda önizleme ve düzenleme
npx remotion render AyYariMesafeTest out/ay_yari_mesafe_test.mp4 --gl=swangle
# Bu bulut ortamında ek olarak:
#   --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
```

Kendi bilgisayarınızda Remotion tarayıcısını kendisi indirir. Ekran kartınız varsa `--gl=angle` ile daha hızlı render alabilirsiniz.
