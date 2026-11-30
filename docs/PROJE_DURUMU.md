# Football Intelligence — proje durumu (her oturum sonunda güncellenir)

Son güncelleme: 2026-11-30T02:15Z · çalışma dalı `claude/football-intelligence-daily-ol6r95` (push yok; onay bekler)
Hafıza dalları: yerel `arastirma-hafizasi` = `68a1c78` (yetim; push edilemez, güvenlik kapısı), uzak = `322f824`.
Yetim commit çözülmeden hafıza dallarına dokunulmaz (kullanıcı kuralı, 30.11).
Testler: `python3 -m pytest -q` → 391 geçti, 9 atlandı (30.11).

## Dal durumu ve geri yükleme (kaybı önleme)
Uzak dal `origin/claude/football-intelligence-daily-ol6r95` = `613ba07`. Üzerinde **yalnızca yerelde** duran commit'ler
(eskiden yeniye): `c3f9bc8` bütünleşik araştırma · `15e4613` karar motoru v3 · `5cc846a` güvenilirlik denetimi ·
`5a84f95` kimlik güvencesi · `7f688b9` maddilik · `7cd08b3` denetim 30.11 · `0cfa3b5` V1 FotMob okuyucu ·
`d9282b6` V1 gerçek kullanım · `26fa33f` V2 FotMob formu · `fb8841c` FotMob kapatıldı · ardından co.uk entegrasyonu
(`git log --oneline 613ba07..HEAD` güncel listeyi verir).
- Konteyner geçicidir: oturum kapanırsa push edilmemiş commit'ler **kaybolur**. Kalıcı tek yol push (kullanıcı onayı gerekir).
- Konteyner içi yedek: `output/yedek/dal_<zaman>.bundle` (`git bundle create … 613ba07..HEAD`) ve
  `output/yedek/yamalar_<zaman>/` (`git format-patch 613ba07..HEAD`). Bunlar da konteynerle birlikte gider; kullanıcı
  indirip saklayabilir.
- Geri yükleme: `git fetch output/yedek/dal_<zaman>.bundle HEAD:geri-yukle && git checkout geri-yukle` ya da
  `613ba07` üzerinde `git am output/yedek/yamalar_<zaman>/*.patch`. Doğrulama: `git bundle verify` + testler.

## Çalışan yetenekler
| Yetenek | Komut | Kanıt |
|---|---|---|
| Nesine bülteni, bütün bülten kriter kaydı (oransız, değiştirilemez) | `bulten`, `aday [--kesim]` | 28–30.11 gerçek kullanım |
| Bağımsız model dondurma + fiyat karşılaştırması (MK-1) | `dondur`, `karsilastir` | 16 donmuş tahmin, SHA-256 doğrulandı |
| Karar motoru v3: koşul denetimi, maddilik, ayrı durumlar, karşıt istatistik gücü düşürür | `karar-kaydet`, `degerlendirme` | 30.11 tur 1–3 |
| Geçmiş tarih testi (kesim; eşleşme/kapsam tarihsel) | `aday --kesim`, `kesim_utc` | 28.11 yeniden oynatma |
| ~~FotMob maç bazında veri~~ **KAPALI** (kullanım koşulları; aşağıda) | `fotmob-lig`, `fotmob KOD` → `KaynakKapali` | `veri/kaynak_izinleri.json` |
| **football-data.co.uk → kriter kaydı** (`couk_istatistik`: xG, korner, kart olay sayıları; 8 ana lig) | `aday` (otomatik; önbellek 12 sa) | 30.11: 8 ligin hepsinde co.uk↔fd hizalaması 956/956 maç, MS 956/956, İY 956/956 uyumlu (`output/arastirma/veri/couk_dogrulama_20261130T020630Z.json`) |
| Hafıza dalı güvenlik kapısı (yetim/ayrışmış dala yazmaz) | `hafiza-dali durum` | test + gerçek durum |

## Başarısız / düzeltilen denemeler (silinmez)
- 28.11: oturum boş izinli ortamda açıldı → yeni ortam. 28.11: test gerçek `output/kararlar`'a yazdı → varsayılan yol düzeltildi.
- 29.11: 60 günlük E3 parametre eşiği bütün E3'ü uyarıya düşürüyordu → geçici, yalnızca bilgi.
- 30.11: istatistik çatışması "maddi" işaretlenince 7 seçimin 5'i yeniden açıldı → istatistik maddi olamaz.
- 30.11: Nesine "Atalanta" → 2013–20 yazımı "Atalanta" (eski veri riski) → kimlik güvencesi (60 gün, geçici).
- 30.11: FotMob `/matches/a-vs-b` adresi eşleşme sayfası; 10 maçın 6'sı yanlış maçtı → `/match/<id>` + kimlik/skor
  denetimi. Hatalı kayıt `output/arastirma/veri/fotmob_3339135_20261130T013714Z.json` GECERSIZ notuyla korunuyor.
- 30.11: Understat yalnızca bakım sayfası döndürüyor (kullanılamaz).
- 30.11: **FotMob kapatıldı.** Kullanım koşulları otomatik/sistematik veri alımını yasaklıyor; okuyucu ağa çıkmadan
  `KaynakKapali` verir. V2'de ölçülen kapsam artışı (5/77 → 29/69) bu nedenle **geçersiz**; toplanmış FotMob dosyaları
  silinmedi, yeni kararda kullanılmaz (ne yapılacağı kullanıcı kararı).
- 30.11: co.uk gerçek kapsam kazancı küçük: bugünkü 69 taranan maçın yalnızca 3'ü fd kapsamlı ligde; 1'inde
  (Cagliari–Milan) `couk_istatistik` var, 2'si takım eşlemesi onayı bekliyor. Kalan 66 maç fd/co.uk kapsamı dışında.

## Açık sorunlar
1. Kesin ilk 11 akışı yok (resmî kulüp/lig + bağımsız ikinci kaynak; FotMob kullanılamaz).
2. co.uk: xG/şut/korner/kart için bağımsız ikinci kaynak yok (tek kaynak işaretli); haftalık gecikme
   (`couk_disi_son_maclar`); geçmiş testte kullanılmaz (satır yayın zamanı bilinmiyor); koşul "yalnızca bireysel,
   ticari olmayan kullanım" → `kosullu`. PL'de 'Everton' oyu yetersiz (2) → belirsiz, eşlenmez.
3. Korner/kart/devre modeli yok → olasılık "hesaplanamaz" (V6).
4. Kullanıcı onayı bekleyen eşleşmeler: Portekiz lig eşlemesi (kanıt GELISTIRME_PLANI_20261130), Lecce–Atalanta
   ('Atalanta BC'), Espanyol ('RCD Espanyol de Barcelona'). Toplanmış FotMob verisinin akıbeti kullanıcı kararı.
5. Hafıza dalı yetim commit çözümü onay bekliyor; bu yüzden 29–30.11 kayıtları yalnızca yerelde.
6. FotMob'da bazı liglerde xG/kart yok (Romanya xG, Ukrayna kart/İY korner): n=0 → "veri yok" gösterilir.

## Sıradaki işler (öncelik sırası)
1. Kapsam dışı 66 maç için izinli ve koşulları uygun açık kaynak arayışı (lig başına; koşullar önce okunur).
2. `couk_istatistik` → karar kaydında istatistik kanıtı (zincir `couk:takım:ölçüm`; devre_profili ile çift sayım yok).
3. V4: kesin ilk 11 turu (T−90dk): resmî kulüp/lig + ikinci kaynak; farklar kayda (zamanlama/otomasyon onay ister).
4. V3: dondurmada fikstür hizalaması zorunlu kapı.
5. V6: korner/kart modeli ön kaydı (co.uk çok sezonluk veri), geçmiş kalibrasyon.

## Araştırma kayıtları (30.11)
- Kriter: `output/kararlar/2026-11-30/aday_kaydi_20261129T230441Z.json`; kararlar: tur 1 `karar_20261129T231103Z`,
  tur 2 `karar_20261129T231153Z`, tur 3 `karar_20261130T014708Z` (FotMob verili 6 maç).
- FotMob maç verileri (kapalı kaynak, yalnızca arşiv): `output/arastirma/veri/fotmob_*_20261130T*.json`.
- co.uk ile kriter kaydı: `output/kararlar/2026-11-30/aday_kaydi_20261130T020928Z.json` (couk_istatistik yalnızca
  fd eşlemesi kesin maçlarda; bu dosya eksik-durum satırı düzeltmesinden önce yazıldı, değiştirilmedi).
