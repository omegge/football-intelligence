# Football Intelligence — proje durumu (her oturum sonunda güncellenir)

Son güncelleme: 2026-11-30T01:50Z · çalışma dalı `claude/football-intelligence-daily-ol6r95` (push yok; onay bekler)
Hafıza dalları: yerel `arastirma-hafizasi` = `68a1c78` (yetim; push edilemez, güvenlik kapısı), uzak = `322f824`.
Testler: `python3 -m pytest -q` → 383 geçti, 9 atlandı (30.11).

## Çalışan yetenekler
| Yetenek | Komut | Kanıt |
|---|---|---|
| Nesine bülteni, bütün bülten kriter kaydı (oransız, değiştirilemez) | `bulten`, `aday [--kesim]` | 28–30.11 gerçek kullanım |
| Bağımsız model dondurma + fiyat karşılaştırması (MK-1) | `dondur`, `karsilastir` | 16 donmuş tahmin, SHA-256 doğrulandı |
| Karar motoru v3: koşul denetimi, maddilik, ayrı durumlar, karşıt istatistik gücü düşürür | `karar-kaydet`, `degerlendirme` | 30.11 tur 1–3 |
| Geçmiş tarih testi (kesim; eşleşme/kapsam tarihsel) | `aday --kesim`, `kesim_utc` | 28.11 yeniden oynatma |
| **V1 FotMob maç bazında veri** (xG, şut, korner, kart, İY, kadro/eksik) | `fotmob-lig`, `fotmob KOD` | 30.11: 14 lig eşlendi; 6 maç işlendi; skorlar co.uk ile 15/15 |
| football-data.co.uk okuyucusu (xG dahil; oranlar atılır) | `fi.kaynaklar.footballdata.ayristir` | 30.11 gerçek dosya (akışa henüz bağlı değil) |
| **V2 kriter kaydında FotMob formu** (lig başına 1 sayfa; kesimde tarihsel eşleme) | `aday` (`fotmob_form`) | 30.11: maç bazında form verisi olan maç 5/77 → 29/69 (24 lig eşli; kalan 40 maç: gençlik/rezerv ve eşleşmeyen küçük ligler) |
| Hafıza dalı güvenlik kapısı (yetim/ayrışmış dala yazmaz) | `hafiza-dali durum` | test + gerçek durum |

## Başarısız / düzeltilen denemeler (silinmez)
- 28.11: oturum boş izinli ortamda açıldı → yeni ortam. 28.11: test gerçek `output/kararlar`'a yazdı → varsayılan yol düzeltildi.
- 29.11: 60 günlük E3 parametre eşiği bütün E3'ü uyarıya düşürüyordu → geçici, yalnızca bilgi.
- 30.11: istatistik çatışması "maddi" işaretlenince 7 seçimin 5'i yeniden açıldı → istatistik maddi olamaz.
- 30.11: Nesine "Atalanta" → 2013–20 yazımı "Atalanta" (eski veri riski) → kimlik güvencesi (60 gün, geçici).
- 30.11: FotMob `/matches/a-vs-b` adresi eşleşme sayfası; 10 maçın 6'sı yanlış maçtı → `/match/<id>` + kimlik/skor
  denetimi. Hatalı kayıt `output/arastirma/veri/fotmob_3339135_20261130T013714Z.json` GECERSIZ notuyla korunuyor.
- 30.11: Understat yalnızca bakım sayfası döndürüyor (kullanılamaz).

## Açık sorunlar
1. Kesin ilk 11 akışı yok (FotMob kadrosu tahmini/son ilk 11; resmî kaynak + ikinci kaynak gerekli).
2. FotMob verisi `aday` kriter kaydına bağlı değil (V2); co.uk akışa bağlı değil.
3. Korner/kart/devre modeli yok → olasılık "hesaplanamaz" (V6).
4. Kullanıcı onayı bekleyen eşleşmeler: Portekiz lig eşlemesi (kanıt GELISTIRME_PLANI_20261130), Lecce–Atalanta
   ('Atalanta BC'), Espanyol ('RCD Espanyol de Barcelona'). FotMob kullanım koşulları kullanıcı değerlendirmesinde.
5. Hafıza dalı yetim commit çözümü onay bekliyor; bu yüzden 29–30.11 kayıtları yalnızca yerelde.
6. FotMob'da bazı liglerde xG/kart yok (Romanya xG, Ukrayna kart/İY korner): n=0 → "veri yok" gösterilir.

## Sıradaki işler (öncelik sırası)
1. V2 devamı: derin araştırma adayları için `fotmob KOD` otomatik çağrı; eşleşmeyen ligler için kimlik keşfi (U21/rezerv ligleri kapsam dışı kalabilir).
2. V3: dondurmada fikstür hizalaması zorunlu kapı.
3. V4: kesin ilk 11 turu (T−90dk): FotMob + resmî kulüp kaynağı.
4. co.uk'yi `guncel` akışına bağlama; co.uk–FotMob tek zincir kuralı.
5. V6: korner modeli ön kaydı (co.uk çok sezonluk veriyle), geçmiş kalibrasyon.

## Araştırma kayıtları (30.11)
- Kriter: `output/kararlar/2026-11-30/aday_kaydi_20261129T230441Z.json`; kararlar: tur 1 `karar_20261129T231103Z`,
  tur 2 `karar_20261129T231153Z`, tur 3 `karar_20261130T014708Z` (FotMob verili 6 maç).
- FotMob maç verileri: `output/arastirma/veri/fotmob_*_20261130T*.json`.
