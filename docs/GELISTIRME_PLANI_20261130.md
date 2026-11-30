# Football Intelligence — denetim ve geliştirme planı (30.11.2026)

Gerçek erişim testleri 29–30.11 gecesi (`football-intelligence-gunluk` ortamı) yapıldı. "Doğrulandı" = bu ortamda gerçek
istekle sınandı; Work ortamındaki testler burada doğrulanmış sayılmaz.

## 1. Veri kaynağı matrisi (bu ortamda sınandı)

| Kaynak | Erişim | Kapsam | İçerik | Güncellik | Not |
|---|---|---|---|---|---|
| football-data.org (API, ücretsiz) | ✓ 200 | 9 yarışma (PL, ELC, BL1, SA, PD, FL1, DED, PPL, CL) | sonuç + İY | anlık | UEL/UECL yok (Benfica–Plzeň görünmedi) |
| football-data.co.uk ana dosyalar `mmz4281/2627/*.csv` | ✓ 200 (29.11 izin eklendi; apex host yönlendirmesi dahil) | ~22 lig (E0–E3, SC, D1–2, I1–2, SP1–2, F1–2, N1, B1, P1, T1, G1) | sonuç, İY, **xG**, şut, isabetli şut, korner, faul, kart | haftalık (son satır 23.11) | okuyucu (`footballdata.ayristir`) gerçek dosyada çalıştı; oran sütunları atılıyor (MK-1); xG sütunu 30.11'de eklendi |
| football-data.co.uk ek dosyalar `new/*.csv` | ✓ 200 | DNK, NOR, ROU, POL, … | yalnızca maç sonu skoru | haftalık; **RUS 02.08'de kalmış** | İY/xG/korner yok |
| FotMob herkese açık HTML (`__NEXT_DATA__`) | ✓ 200; robots.txt yalnızca `/api/*` yasak | bültendeki liglerin büyük çoğunluğu (DK, NO, PT, RO, PL, RU, ES, IT, … sınandı) | maç bazında **xG, şut, korner, kart, gol dakikası (İY türetilebilir), kadro (ilk 11 açıklanınca)**; lig tablosu ve takım istatistikleri | anlık (son biten 29.11) | maç başına ~1 MB; önbellek ve nazik hız şart; `/api/*` kullanılmaz |
| Understat | sayfa 200 ama "We will come back soon" | — | — | — | şu an kullanılamaz |
| fbref, sofascore, flashscore, worldfootball | proxy reddi (izin yok) | — | — | — | fbref/sofascore bilinen bot korumalı; izin istenmedi |
| Haber (WebSearch özetleri) | ✓ | geniş | özet | anlık | **tam sayfa değil**; kulüp/lig siteleri izin listesinde değilse tam okuma yok |
| Haber tam sayfa (curl, proxy üzerinden) | ✓ yalnızca izinli hostlarda | izin listesindeki ~20 spor hostu | tam metin | anlık | `web-fetch` aracı bu oturumda yeni hostları görmüyor; Bash ile okuma çalışıyor |

**Bağımsızlık:** football-data.co.uk ve FotMob xG/korner değerleri 4/4 maçta aynı ya da ±0,04 (aynı sağlayıcı) →
**tek zincir** sayılmalı.

## 2. Eksikler (önem sırası)

1. **Veri kapsamı (en kritik).** 30.11'de 77 maçın 1'inde kalibre model, 5'inde maç bazında veri vardı. FotMob ve
   football-data.co.uk sistemde kullanılmıyor (okuyucu var ama akışa bağlı değil; FotMob okuyucusu yok).
2. **Kadro ve haber tam kaynak.** Bütün haberler arama özeti; kesin ilk 11 için resmî + bağımsız ikinci kaynak akışı
   çalışmıyor. FotMob kadrosu (açıklandığında) bir kaynak olabilir, ama resmî kulüp kaynağının yerine geçmez.
3. **Takım kimliği.** 60 günlük güvence yalnızca son savunma hattı. Dondurma kapısı fikstür hizalamasını (aynı dakika
   + aynı ev/deplasman + kaynak takım kimliği) KAYIT ediyor ama KAPI olarak kullanmıyor.
4. **Maç seçimi.** `aday` kaydı yalnızca kaynak var/yok gösteriyor; sportif sinyaller (uç olay sayıları, hoca
   değişikliği, fikstür yoğunluğu, xG–gol sapması, taktik uyumsuzluk) bayrak olarak üretilmiyor; seçim hâlâ elle.
5. **Özel marketler.** Korner/kart/oyuncu için ne olay sayısı ne model var; artık veri erişilebilir (co.uk + FotMob)
   ama model/kalibrasyon yok → bugün yalnızca olay sayısı üretilebilir, olasılık "hesaplanamaz".
6. **Kanıt girdisi elle.** Karar JSON'u (kanıt türü, ilk kaynak, modelde temsil) Claude'un yazdığı metin; veri kaynaklı
   kanıtlar (istatistik) otomatik üretilip zincirine bağlanmıyor.
7. **Kupon hazırlığı.** Aynı maç/lig/gün içindeki seçimler arası bağımlılık ve ortak risk ölçülmüyor; birleşik olasılık
   için ortak dağılım (skor matrisi) yalnızca model kapsamındaki maçta var. Bağımsızlık varsayımıyla çarpma yapan kod
   YOK (denetlendi: `karar.py`, `durum.py`, `pazar/esdegerlik.py` olasılık çarpmıyor; birleşik marketler skor
   matrisinden ortak olay olarak hesaplanıyor).

## 3. Bu turda yapılan düzeltmeler
- `durum.py`: maddi olmayan karşıt istatistik, bir koşulda çürüten zincir ≥ destekleyen zincir ise seçimi
  "koşullu"ya düşürür (yeniden açmaz, pas yapmaz).
- `footballdata.py`: HxG/AxG sütunları okunuyor (`ev_xg`, `dep_xg`); oran sütunları atılmaya devam ediyor.

## 4. Aşamalı plan (her aşama ayrı onay; testli; dondurulmuş tahminlere dokunmaz)

| Aşama | İş | Doğrulama |
|---|---|---|
| **V1 — Veri katmanı** | `fi/kaynaklar/fotmob.py`: yalnızca herkese açık maç/lig HTML'i, disk önbelleği, istek aralığı ≥ 2 sn, `/api/*` yasak; maç bazında xG, şut, korner, kart, gol dakikaları (İY türetme), kadro. co.uk okuyucusunu `guncel` akışına bağla. Takım kimliği haritası (FotMob takım id ↔ Nesine adı). | gerçek 30.11 maçlarında İY sayısının fd ile eşleşmesi; co.uk–FotMob xG çapraz kontrolü; oran sızıntı testi |
| **V2 — Kriter kaydı genişletme** | `aday`: FotMob/co.uk ile her maçta form, xG–gol farkı, iç/dış saha, devre, korner/kart olay sayıları; "sportif sinyal" bayrakları (puan değil). Kapasite dışı maçlar "araştırılmadı" olarak ayrı. | 30.11 bülteninde veri kapsamının 5/77'den ölçülen değere çıkması |
| **V3 — Kimlik kapısı** | Dondurmada fikstür hizalaması zorunlu kapı (aynı dakika, aynı ev/dep, kaynak takım id). Bekleyen eşleşmeler (Portekiz ligi, Lecce–Atalanta 'Atalanta BC', Espanyol) kanıtla kullanıcıya sunulur. | Atalanta vakası testi; 16 mevcut tahmin regresyon |
| **V4 — Haber tam kaynak** | Günlük resmî kulüp/lig hostları tek toplu izinle; Bash + proxy tam sayfa okuma (`haber-kaydet` `sayfa_okundu`); kesin ilk 11 = resmî + ikinci kaynak. | 1 gerçek günde tam sayfa oranı |
| **V5 — Kanıt üretimi** | Veri kaynaklı istatistik kanıtlarının (olay sayısı + zincir = veri sağlayıcı) otomatik üretimi; Claude yalnızca haber/taktik kanıtı ve yorum ekler. | sentetik + 30.11 tekrar oynatma |
| **V6 — Özel market modelleri** | Korner/kart için co.uk çok sezonluk veriyle ön kayıtlı model + geçmiş kalibrasyon; geçemezse "hesaplanamaz" kalır. Devre modeli (F2 ikinci doğrulama). | ön kayıt + ileriye dönük ≥100 maç |
| **V7 — Gölge değerlendirme** | `docs/GOLGE_DEGERLENDIRME.md` uygulaması (birim maç). | sızıntı/küme testleri |
| **V8 — Kupon hazırlığı (yalnızca istenirse)** | Her seçim bağımsız araştırma kaydına bağlı; aynı maç/lig/gün bağımlılık uyarısı; hedef orana ulaşılamıyorsa "ulaşılamadı" raporu; olasılık çarpımı yalnızca ortak dağılım (aynı maç: skor matrisi) ya da açık bağımsızlık gerekçesiyle, aksi hâlde "hesaplanamaz". | sentetik bağımlılık testleri |

Kullanıcı onayı bekleyenler: Portekiz lig eşlemesi (kanıt: Nesine lig kodu 566/PT; 30.11 iki maç fd PPL 567359,
567360 ile aynı dakika ve aynı ev/deplasman), Lecce–Atalanta ('Atalanta BC'), Espanyol ('RCD Espanyol de Barcelona'),
FotMob'un kaynak olarak kullanımı (kullanım koşulları kullanıcı tarafından değerlendirilmeli).
