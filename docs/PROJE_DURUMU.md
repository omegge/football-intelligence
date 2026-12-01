# Football Intelligence — proje durumu (her oturum sonunda güncellenir)

Son güncelleme: 2026-11-30T02:35Z · çalışma dalı `claude/football-intelligence-daily-ol6r95` (push yok; onay bekler)
Hafıza dalları: yerel `arastirma-hafizasi` = `68a1c78` (yetim; push edilemez, güvenlik kapısı), uzak = `322f824`.
Yetim commit çözülmeden hafıza dallarına dokunulmaz (kullanıcı kuralı, 30.11).
Testler: `python3 -m pytest -q` → 451 geçti, 9 atlandı (01.12 22:15Z). Sayım geçmişi: 438 → 442 (kadro kapısı v1, +4) → 443 (sonuç: yalnız devre skoru, +1) → 451 (kadro kapısı v2, +8).

## Dal durumu ve geri yükleme (kaybı önleme)
30.11 02:30Z: `claude/football-intelligence-daily-ol6r95` GitHub'a gönderildi (kullanıcı koşullu onayı; `613ba07` → `fe00887`,
force-push yok). Push öncesi `veri/fotmob_ligleri.json` (FotMob'dan toplanmış maç kimlikleri; haklar belirsiz) bütün
gönderilen geçmişten çıkarıldı → commit kimlikleri değişti (eski `c3f9bc8…e874350` = yeni `877dcf4…8366046`, içerik
dosya dışında aynı). Özgün geçmiş yalnızca yerelde: dal `yedek/fotmob-ayiklama-oncesi` ve
`output/yedek/dal_20261130T021027Z.bundle`; dosyanın kendisi `output/arastirma/veri/fotmob_arsiv/` (git dışı, araştırma
girdisi olarak kullanılmaz). `fe00887` sonrasındaki commit'ler yeniden push onayı bekler.
Geri yükleme: `git fetch origin claude/football-intelligence-daily-ol6r95 && git checkout -B claude/football-intelligence-daily-ol6r95 FETCH_HEAD`.
Ana dal birleştirmesi yok; hafıza dalları ve yetim `68a1c78` dokunulmadı.

## Çalışan yetenekler
| Yetenek | Komut | Kanıt |
|---|---|---|
| Nesine bülteni, bütün bülten kriter kaydı (oransız, değiştirilemez) | `bulten`, `aday [--kesim]` | 28–30.11 gerçek kullanım |
| Bağımsız model dondurma + fiyat karşılaştırması (MK-1) | `dondur`, `karsilastir` | 16 donmuş tahmin, SHA-256 doğrulandı |
| Karar motoru v3: koşul denetimi, maddilik, ayrı durumlar, karşıt istatistik gücü düşürür | `karar-kaydet`, `degerlendirme` | 30.11 tur 1–3 |
| Geçmiş tarih testi (kesim; eşleşme/kapsam tarihsel) | `aday --kesim`, `kesim_utc` | 28.11 yeniden oynatma |
| ~~FotMob maç bazında veri~~ **KAPALI** (kullanım koşulları; aşağıda) | `fotmob-lig`, `fotmob KOD` → `KaynakKapali` | `veri/kaynak_izinleri.json` |
| **football-data.co.uk → kriter kaydı** (`couk_istatistik`: xG, korner, kart olay sayıları; 8 ana lig) | `aday` (otomatik; önbellek 12 sa) | 30.11: 8 ligin hepsinde co.uk↔fd hizalaması 956/956 maç, MS 956/956, İY 956/956 uyumlu (`output/arastirma/veri/couk_dogrulama_20261130T020630Z.json`) |
| **co.uk fd dışı lig kimliği** (fikstür hizalaması → yalnızca onay bekleyen öneri; onaylı eşleme → `couk_istatistik`) | `couk-oneri`, `couk-onay` (yalnızca kullanıcı onayıyla) | 30.11: 68 maçta 11 öneri, 10 lig (I1, I2, SP1, SP2, P1, POL, ROU, NOR, DNK; Meksika başladığı için düştü); onay olmadan kriter kaydı değişmez |
| **Onay öncesi eşleme doğrulaması** (lig/sezon/ülke, zaman+yön, çoklu aday, benzersiz kimlik, co.uk↔fd skor/rakip oyu + fd fikstürü, çelişki) | `couk-dogrula --oneri DOSYA` | 30.11: 11 önerinin 5'i onaya hazır, 6'sı bekliyor (`couk_onay_oncesi_20261130T055326Z.json`) |
| **Kullanıcı onaylı eşlemeler 30.11** (Atalanta, Espanyol, Benfica, Braga → fd; Portekiz Premier Lig 566 → pt.1; co.uk I1/SP1/P1 takım adları `veri/couk_eslemeleri.json`) | onay öncesi SHA + 6 denetim yeniden doğrulandı | 30.11 bülteni: fd verili maç 1 → 5, `couk_istatistik` 1 → 5 (`aday_kaydi_20261130T060102Z`) |
| **Karşıt sinyal bayrakları** (fd sıra ↔ co.uk xG çelişkisi, gol/xG sapması; bağlam, maddi değil) + `aday` çıktısında derin araştırma veri hazırlığı listesi | `aday` (`karsit_sinyal_bayraklari`) | 30.11: Milan (sıra 5, xG lehine 4/10, gol>xG 8/10), Benfica ve Famalicão gol>xG ≥7/10 |
| co.uk gecikme işareti (`couk_gecikme_gun`, `eski_veri`, neden: eksik maç mı lig arası mı) | `aday` | Portekiz: son lig maçı 08.11 (22 gün; fd de sonrasında bu takımların lig maçını göstermiyor) → güçlü güncel çıkarım yok |
| **Bağımsız kanıt denetimi** (resmî/ulusal kaynak fikstür + geçmiş sonuç ↔ co.uk; uyumlu/kısmi/çelişik; ad eşdeğerleri kaynaklı; özet kanıt ayrı durum) | `couk-dogrula --oneri D --kanit K` | 30.11: 3 maç özet kanıtla tutarlı, 3 kısmi; hiçbiri kesinleşmedi |
| **Beklenmedik sonuç incelemesi** (maç sonrası): tespit (10 tür; maç öncesi taban yalnızca başlamadan önceki veriden; donmuş model olasılığı salt okunur) · inceleme kaydı (kanıt zamanı yayın saatiyle denetlenir, sonradan yayımlanan "maç öncesi" kanıt düşürülür; ≥2 açıklama + karşıt kanıt; güven yalnızca zayıf/orta; model hata sınıfı ayrı) · mekanizma hafızası (SHA doğrulamalı; n<10 gözlem) · `aday`'da `surpriz_sinyalleri` (araştırma soruları) · ileriye dönük hipotez testi | `surpriz-tara`, `surpriz-kaydet`, `surpriz-hafiza` | 30.11: Kasım 87 / son 7 gün 24 aday; 2 gerçek inceleme (HSV 0-0 Bayern, Málaga 3-4 Athletic); donmuş tahminlerde p<0.20 olaylar beklenen 22.1±4.4, gözlenen 27 (doğal belirsizlikle uyumlu) |
| **Seçim bazında karar** (bir maçta güçlü ve zayıf seçimler ayrı; seçim kararı maç kararından güçlü olamaz) | `karar-kaydet` (`secimler[].karar`) | 30.11 gerçek tur 2: Espanyol–Getafe'de yalnızca "Getafe 0 gol" güçlü, MS1&KG yok ve kart üst izlemede |
| **Otomatik model eşleme kuralı `otomatik_kural_v1`** (K1 fd çapası onaylı/kesin · K2 aynı yazım OpenFootball güncel sezonda · K3 son maç ≤60 g · K4 eşzamanlı benzer yazım yok (karşılaşmış ise ayrı takım) · K5 fikstür aynı yön); eski yazıma düşen 'kesin' eşleme yeniden değerlendirilir | `otomatik-esleme --gun G [--uygula]` | 30.11: Atalanta (eski 'kesin' yazım 'Atalanta' 2020'de bitmiş → 'Atalanta BC'), Espanyol, Benfica, Braga kabul; 4 maç dondu (E3 ×2, poisson_E ×2) |
| **`otomatik_kural_couk_v2`** (geçmiş Nesine maçı ↔ co.uk SONUÇ satırı aynı UTC dakika, tek aday; R2 çelişki yok, R3 benzer başka takım yok, R4 ülke–bölüm, R5 ≤60 g) | `couk_kimlik.sonuc_hizalama` + `otomatik_kabul_v2` + `v2_yaz` | 30.11: League One (E2, 20 takım, 10 hizalama) ve League Two (E3, 24 takım, 12 hizalama) kabul; 1.12'de 23 EFL maçının 19'u eşli |
| **Maç sonrası sonuç** (`sohbet sonuc --gun G [--elle DOSYA]`): karar kaydına dokunmadan ayrı kayıt; fd dışı maçlar ≥2 kaynaklı elle sonuçla ([özet] etiketi); yarı marketleri | `sonuc` | 30.11: Craiova–Dinamo 1.Y 1 & Yok tuttu (güçlü aday), Lecce 0 gol tutmadı, Lecce 2.5 üst tuttu, Shakhtar İY X tuttu, Odense KG tuttu |
| **`otomatik_kural_fd_v1`** (football-data.org eşlemesi: aynı UTC dakika tek fd maçı, rakip kesin/onaylı ve aynı yön, fd adı başka Nesine adına onaylı değil, son maç ≤60 g) | `otomatik-esleme --gun G --uygula` | 02.12: Man. City, Brighton, R. Sociedad fd eşlemesi; ardından v1 ile 5 OpenFootball eşlemesi; Man. City K4 (eşzamanlı benzer yazım) nedeniyle model eşlemesi bekletildi |
| **Kadro kapısı** (seçimi destekleyen `kadro` kanıtı varken kesin ilk 11 doğrulanmamışsa seçim `guclu_aday` olamaz → `dogrulama_gerekli` + `kadro_kapisi` alanı) | `karar-kaydet` | 01.12 Bayern–Hertha hatası: Olise/Díaz T−60'ta döndü |
| **Güvenli push betiği** (pytest çıkış kodu, uzak dal atalığı, gizli bilgi taraması; biri başarısızsa push yok) | `scripts/guvenli_push.sh` | 01.12'de filtrelenmiş çıktıyla 2 test hatası gözden kaçmıştı (4cab719) |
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
4. Kullanıcı onayı bekleyen eşleşmeler (30.11 05:50Z yeni kanıt zinciri, iki bağımsız hizalama:
   Nesine→co.uk aynı UTC dakika fikstürü + co.uk→fd skor/tarih oyu, çelişkisiz): Atalanta → co.uk 'Atalanta' → fd
   'Atalanta BC' (9 oy); Lecce → 'US Lecce' (7); Espanyol → co.uk 'Espanol' → fd 'RCD Espanyol de Barcelona' (7);
   Getafe → 'Getafe CF' (10); Portekiz: Benfica → 'Sport Lisboa e Benfica' (7), Famalicao → 'FC Famalicão' (9),
   Casa Pia → 'Casa Pia AC' (7), Braga → co.uk 'Sp Braga' → 'Sporting Clube de Braga' (10). co.uk P1 dosyası 08.11'de
   kalmış (son maç 22–24 gün).
   **30.11 06:00Z: aşağıdaki 5 maçın eşlemeleri kullanıcı onayıyla kesinleşti.** Önceki not —
   **30.11 05:55Z onay öncesi doğrulama:** onaya hazır = Lecce–Atalanta, Espanyol–Getafe,
   Benfica–Famalicao, Casa Pia–Braga (+ Cagliari–Milan, zaten eşli). Zincir ayrıntısı (her co.uk sezon maçının fd
   karşılığı, yön ve rakip): Atalanta 12/12, Lecce 12/12, Espanol 13/13, Getafe 13/13, Benfica 11/11, Famalicao 11/11,
   Casa Pia 11/11, Braga 11/11 tutarlı; tek adaylı oy 7–10, çelişki 0
   (`output/arastirma/veri/couk_fd_zincir_kaniti_20261130T0550Z.json`). Portekiz lig eşlemesi kanıtı: fd PPL'de iki maç
   aynı UTC dakikada tek maç + OpenFootball pt.1 aynı gün/aynı yön. Bekleyen 6 (I2, SP2, POL, ROU, NOR, DNK): fd/OpenFootball
   kapsamı yok → bağımsız tarihsel kaynak yok; ölçüt sonraki turun bülteniyle (başka rakiple ikinci fikstür hizalaması)
   birikir. Romanya 'D. Bükreş'–'Dinamo Bucuresti' ad uyumu 0.45 (Türkçe ad) → ayrıca benzersiz kimlik eksik.
   Eski not: Portekiz lig eşlemesi (kanıt GELISTIRME_PLANI_20261130), Lecce–Atalanta
   ('Atalanta BC'), Espanyol ('RCD Espanyol de Barcelona'). Toplanmış FotMob verisinin akıbeti kullanıcı kararı.
5. Hafıza dalı yetim commit çözümü onay bekliyor; bu yüzden 29–30.11 kayıtları yalnızca yerelde.
6. FotMob'da bazı liglerde xG/kart yok (Romanya xG, Ukrayna kart/İY korner): n=0 → "veri yok" gösterilir.

## Sıradaki işler (öncelik sırası)
1. Bekleyen 6 fd dışı eşleme (30.11 06:10Z, `couk-dogrula --kanit`, `couk_onay_oncesi_20261130T060510Z`):
   - Dinamo ad uyuşmazlığı çözüldü: Türkçe yer adı sözlüğü ('Bükreş'→'Bucuresti') + kısaltma kuralı ('D.' ≠ 'Rapid').
   - Bağımsız kanıt (`couk_bagimsiz_kanit_20261130T060508Z`, hepsi **[özet]**; tam sayfa okunamadı — ekstraklasa.org,
     cracovia.pl, fotball.no, espn.co.uk, virgilio.it, bold.dk, mediafax.ro, laliga.com izin listesinde değil, ENOTFOUND):
     fikstür + iki tarafın geçmiş sonucu co.uk ile tutarlı → POL, NOR, I2 (`ozet_kanitli_bekliyor`); ROU (Dinamo 5-1
     tarihi kaynakta yok), SP2 (Córdoba 3-0 tarihi yok), DNK (9 Ekim 0-0 ev sahibi yok) kısmi → `bekliyor`.
   - Özet kanıt kesinleştirmez. Çözüm yolları: (a) sonraki turun bülteninde başka rakiple ikinci fikstür hizalaması
     (otomatik ölçüt), (b) bu hostların izin listesine eklenmesi (kullanıcı kararı) ve tam sayfa okuma.
2. `couk_istatistik` → karar kaydında istatistik kanıtı (zincir `couk:takım:ölçüm`), karşıt bayrakların karar motorunda
   bağlam olarak görünmesi.
2. Kalan 57 maç (`aday_yok`): PL2/U21/U23, Afrika/Asya/Orta Doğu ve alt ligler co.uk'de yok → koşulları uygun başka
   açık kaynak aranır (koşullar önce okunur).
2. `couk_istatistik` → karar kaydında istatistik kanıtı (zincir `couk:takım:ölçüm`; devre_profili ile çift sayım yok).
3. V4: kesin ilk 11 turu (T−90dk): resmî kulüp/lig + ikinci kaynak; farklar kayda (zamanlama/otomasyon onay ister).
4. V3: dondurmada fikstür hizalaması zorunlu kapı.
5. V6: korner/kart modeli ön kaydı (co.uk çok sezonluk veri), geçmiş kalibrasyon.

## Öğrenilen hata mekanizmaları (gözlem; kural değil)
- HSV 0-0 Bayern (E3 0-0 için p=0.025): maç öncesi bilinebilir = Kane/Olise/Gnabry/Davies yokluğu (Cuma basın
  toplantısı, [özet]) + ŞL deplasmanından ~66 saat sonra rotasyon; maç içi = Kimmich 44' kırmızı. Model hata sınıfı
  `kadro_bilgisi_modelde_yok` (E3 kadro içermez). Katkı: kilit hücumcu eksikse model olasılığı "model güncel değil";
  <72 saat aralıkta rotasyon sorusu (`surpriz_sinyalleri.rotasyon_yorgunluk`).
- Málaga 3-4 Athletic (6+ gol p=0.043): belirleyiciler maç içi (17 dk'da 4 gol, ikinci yarı oyun durumu); maç öncesi
  hiçbir sinyal 7 golü göstermiyordu → `dogal_belirsizlik`. Athletic kadro duyurusunun yayın saati doğrulanamadı →
  sistem kanıtı `mac_sonrasi`'na düşürdü.

## 2.12 araştırma turu 3 (01.12 22:10Z; ilk 11 henüz yok)
- Kayıt: `output/kararlar/2026-12-02/karar_20261201T221019Z.json` (SHA c13918f1…; 8 karar).
- Port–Kashima · Ev 0,5 Alt 2.19 (başabaş %45,7) · `dogrulama_gerekli` · Kashima ACLE 5 maçta 1 gol yedi; karşıt: Kashima ACLE rotasyonu.
- Jeonbuk–Gamba · MS1 2.03 · `arastirma_bekliyor` · Gamba'da 6 sakat (kaleci dahil, özet); kadro kapısı uyguladı (kadro tahmini).
- Liverpool–Sunderland · ÇŞ X-2 3.04 · E3 %35,5 vs başabaş %32,9 = doğrulanmamış model–fiyat farkı; hoca değişikliği modelde yok → `arastirma_bekliyor`.
- Barcelona–Atlético: kayıt yok (yeterli ayrışan kanıt bulunmadı; araştırma bekliyor).
- Son kadro denetimi T−60'ta, ayrı oturumda yapılmalı; otomasyon kurulmadı.

## E3 parametre penceresi tanısı (01.12)
- Eskiliğin kaynağı: E3 γ/δ kayıtları yerel OpenFootball kopyasından (22.09); temel gol modeli ise güncel (fd birleşik).
- Tanı (`scripts/e3_pencere_tanisi.py`, `output/arastirma/veri/e3_pencere_tanisi_*.json`): aynı temel λ ile yalnız γ/δ
  güncellendiğinde 21.09–29.11 arası 280 lig maçında MS log-kayıp farkı −0.003…+0.002 (it.1, de.1, en.1, es.1).
  Pencere eskiliği tahmini ölçülebilir biçimde bozmuyor → üretim değişmedi; v2 kayıtları ayrı klasörde; eski donmuş
  tahminler değişmedi. Bu fark kalibrasyon kanıtı değildir.

## Eşleme denetimi 01.12 (couk_v2)
- 44 takım: League One 11/11 maç skoru + saat footballwebpages/EFL ile aynı (20 takım); League Two 10/12 maç iki
  kaynakla (EFL+FWP; 3'ünde TNT/ESPN farklı, co.uk resmî EFL ile aynı); Fleetwood–Accrington ve Salford–Gillingham tek
  kaynak → 4 takım `kullanim_disi` (kriter kaydında veri_yok). Düşük ad uyumlu MK Dons / S. Wednesday kısaltma + skor
  doğrulamasıyla geçerli. Rochdale, York 2025-26'da National League (yükselme ile tutarlı). Kayıt:
  `output/arastirma/veri/couk_v2_denetim_20261201T012419Z.json`.
- 30.11 nihai: Getafe 0 gol (güçlü) tuttu; Craiova 1.Y 1&Yok (güçlü) tuttu; Casa Pia 0 gol (koşullu) ve İY X tutmadı
  (1-1, İY 1-0, 90+4 eşitlik); Cagliari 1-X tutmadı (0-1); Espanyol MS1&Yok tutmadı (0-0); korner/kart co.uk bekliyor.
  Maç sonrası notlar: `output/arastirma/mac_sonrasi/mac_sonrasi_20261130_20261201T012313Z.json`.

## 1.12 sonuçları ve dersler (gözlem, kural değil)
- Kupon A (Bayern 2.5 alt + Bradford İY alt) ve B (A + Betis İY X) kaybetti; B, A'nın iki seçimini içerdiği için
  bağımsız değildi. Betis İY X tuttu (1-1), Bayern 6-1 (İY 3-1), Kiel 5-2 Köln (İY 2-1), Bradford İY 1-1 (tek kaynak).
- Bayern: T−60 resmî kadroda Olise ve Díaz döndü; kesin ilk 11 kontrolü yapılmadan kadro-tabanlı seçim 'koşullu'da
  kalmalı. HSV 0-0 mekanizması (kilit eksiklik → düşük üretim) iç saha/kupa/alt lig bağlamına aktarılamadı.
- Kayıt: `output/arastirma/mac_sonrasi/mac_sonrasi_20261201_20261201T215207Z.json`, `sonuc_20261201T215207Z`.
- 01.12 22:00Z tamamlama (`sonuc_20261201T220022Z`): Betis 3-1 (İY 1-1, iki kaynak) — İY X tuttu; Bradford İY 1-1 üç
  kaynakla doğrulandı (İY 0,5 alt tutmadı); Barnsley–Wycombe'de iki takım da gol attı (KG Var gerçekleşti; nihai skor
  doğrulanmadı); Blackpool 0-2 Luton (KG Var tutmadı; nihai skor tek kaynak); Coventry–Ipswich nihai skor fd'de gecikmeli.

## Araştırma kayıtları (30.11)
- **Gerçek günlük araştırma (bülten `bulten_20261130_091449`, 09:14 TR):** kriter `aday_kaydi_20261130T061509Z`;
  kararlar tur 1 `karar_20261130T061930Z`, tur 2 (seçim bazında) `karar_20261130T062032Z`. Derin: Espanyol–Getafe,
  Casa Pia–Braga, Cagliari–Milan, Lecce–Atalanta, Benfica–Famalicão. Kesin ilk 11 turu (T−60) yapılmadı. Tur 3 `karar_20261130T062515Z`: 4 maç dondu; Lecce 0 gol model %43.7 vs başabaş %36.5 ama market kalibrasyon kapsamı dışında → karar kaydında 'hesaplanamaz'; Atalanta savunma eksikleri modelde yok. Tur 4 `karar_20261130T062558Z` (fiyat karşılaştırmasıyla aynı bülten 09:24): Lecce 0 gol p=%43.7 (E3) → 'model güncel değil'; Getafe 0 gol ve Casa Pia 0 gol marketleri kalibre model marketiyle eşlenmiyor → hesaplanamaz. Ders: karar seçimi, karşılaştırmanın yapıldığı bültene bağlanmalı (karsilastir yeni bülten çekebilir).
- Kriter: `output/kararlar/2026-11-30/aday_kaydi_20261129T230441Z.json`; kararlar: tur 1 `karar_20261129T231103Z`,
  tur 2 `karar_20261129T231153Z`, tur 3 `karar_20261130T014708Z` (FotMob verili 6 maç).
- FotMob maç verileri (kapalı kaynak, yalnızca arşiv): `output/arastirma/veri/fotmob_*_20261130T*.json`.
- co.uk ile kriter kaydı: `output/kararlar/2026-11-30/aday_kaydi_20261130T020928Z.json` (couk_istatistik yalnızca
  fd eşlemesi kesin maçlarda; bu dosya eksik-durum satırı düzeltmesinden önce yazıldı, değiştirilmedi).
