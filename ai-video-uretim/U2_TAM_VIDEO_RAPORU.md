# U2 tam video raporu — "What If Earth Had Rings Like Saturn? The View From 12 Cities"

Tarih: 2026-12-03. Durum: **EN ve TR üretildi, denetlendi, paketlendi. Yükleme ya da yayın YOK** (her video için ayrı açık onay gerekir).

## Sonuç

| | Süre | Denetim (geçti / uyarı / kaldı) | Ses | Elektrik (tahmini) |
|---|---|---|---|---|
| EN v2 | 865,3 sn (14:25) | 83 / 3 / 0 | Kokoro bm_lewis, hız 0,85; −14 LUFS | ≈ $0,030 (v1 + v2) |
| TR v2 | 1.059,0 sn (17:39) | 72 / 20 / 0 | Chatterbox klon_lewis, tempo 1,05 | ≈ $0,055 (v1 + v2) |

Paket: `out/teslim/u2_tam_v1/` (21 dosya, 534 MB, SHA-256 manifest; kopyası `kayit/teslim/`). Her dil için video, küçük resim,
SRT, açıklama (8 bölüm zaman damgası, etiket açıklaması, varsayımlar, kaynaklar, YZ beyanı) ve 3 dikey Short (12 şehir, gece gölgesi,
kış tablosu; 9:16, bulanık arka plan + ortada 16:9 görüntü). Kuyruktaki 8 girişin hepsi `onay_bekliyor`.

## Senaryo ve sahneler

- `senaryo/u2_tam.json` — 20 bölüm, EN 2.147 / TR 1.585 sözcük; üretici `uretim/u2_tam_senaryo_yap.py`.
- 41 bilimsel iddia model anahtarına bağlı (`src/veri/u2_modeller.json`), denetimde hepsi GEÇTİ. Halka kalınlığı (5–30 m) NASA
  halka bilgi sayfasından.
- Yeni sahneler `src/projeler/u2/Sahneler3.tsx` (17 yeni): ölçek + etiket sistemi, ekvator düzlemi (canlandırma), optik derinlik grafiği,
  kütle → buz ay, Roche (ölçekli), komşu yörüngeler (ölçekli), Kepler parçacıkları (×1800), 12 şehir gökyüzü, görünürlük enlemleri,
  gün batımında Dünya gölgesi, gece boşluğu, kışın karanlık yüz, kış gölgesi (3B), ışık kaybı tablosu, ekinoks (3B), modellenmeyenler,
  20 test, üç gökyüzü kapanış. Küçük resim `src/projeler/u2/KucukResim.tsx`.

## Bulunan sorunlar ve yapılanlar

| Sorun | Ne yapıldı |
|---|---|
| EN ilk TTS 801 sn (< 840 sn alt sınır) | Modelden ~115 sözcük ek içerik + hız 0,87 → 0,85 |
| Denetim, `halka_kutle_kg.0` gibi liste değerli anahtarlarda çöktü | `uretim/denetim.py` `yol()` liste indeksi ve `deger` içine inme |
| EN v1: optik derinlik grafiği ve tablo notu altyazıyla/son satırla çakıştı; 3–5 sn seyrek koyu ekranlar | Yerleşim düzeltildi, öğeler erken beliriyor; EN v2 mevcut sesle yeniden render |
| TR v1 (72/18/2): gece bölümünde "yedide biri" cümlesi yerine başka bir cümle tekrarlandı; düzlem bölümünde "kış sorununa" → "yakış sorumuna" | 5 TR cümlesi yeniden yazıldı, 7 cümle 4 tohumla yeniden seslendirildi (`cumle_yenile.py`); TR v2 |
| TR v1: durağan diyagram sahnelerinde 23 sn'ye kadar donmuş görüntü | 15 sahneye yavaş %3,5 yakınlaşma (EN v2 bundan önce render edildi) |

## Açık uyarılar (TR v2) ve neden kabul edildikleri

- **Sayı uyarıları (9):** Whisper sayıları sözcükle yazıyor ya da bölüyor ("kırk iki bin" → "40 2000", "yedide bir" sözcükle). Hiçbiri
  sayının yanlış okunması değil.
- **Bölüm WER uyarıları (0,086–0,131):** özel adlar ve "ğ" ("eğik" → "eik", "Satürn" → "Saatür", "Quito" → "Kitap"). Toplam WER 0,070.
- **Gece bölümü:** uzun biçimli Whisper bir cümleyi atlıyor; o kesit ayrıca yazıya döküldü — cümle sesin içinde var ("Dış kenarda ise,
  çemberin yaklaşık yedi de birini kaplar.").
- **Görüntü:** sahne geçişlerinde ≤ 1,9 sn koyu kare; kış yüzü sahnesinde 2,5 sn'yi aşan durağan gece gökyüzü (yaz → kış geçişinden önce).

## Dinleyerek kontrol edilmesi gerekenler

TR: düzlem ve gece bölümleri (yeniden seslendirilen cümleler), tablo bölümünde "Quito" ("Kito") ve "Longra" duyumu. EN: kapanış.

## Sonraki adımlar (kullanıcıya bağlı)

1. Dinleme geri bildirimi.
2. Yükleme kurulumu (`YUKLEME_KURULUMU.md`): kanal, Google Cloud OAuth, Drive yazma izni, bilgisayar klasörü.
3. Her video için açık onay → `sistem/yukleme.py onayla … --onay-notu "<sizin cümleniz>"`.
