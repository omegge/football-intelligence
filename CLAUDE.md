# Football Intelligence

Kişisel futbol araştırma ve bağımsız olasılık analizi sistemi. Yalnızca futbol.

## Çalışma biçimi

**Asıl soru (her analizde):** "Bu bahis sonucunun gerçekleşmesini destekleyen somut kanıtlar nelerdir, karşıt kanıtlar nelerdir ve bu ihtimal neden araştırmaya değerdir?" Amaç yüksek oranı haklı çıkarmak değil; iki yönü de araştırıp en güçlü gerekçeli seçenekleri bulmaktır. Nesine oranları şirket marjı içerir ve gerçek olasılık değildir. Oranlar yalnızca marketleri keşfetmek, piyasa görüşünü anlamak ve (geçerli model varsa) fiyat karşılaştırmak için kullanılır. EV ya da fiyat avantajı ZORUNLU değildir: yalnızca kalibre bir bağımsız olasılık varsa ve belirsizliğiyle birlikte gösterilir.

Football Intelligence ayrı bir uygulama değildir. Kullanıcı Claude Code'da Türkçe konuşur. Claude şunları birleştirerek sonucu doğrudan sohbette sunar:
- proje Skill'leri (`.claude/skills/`);
- Python komutları (`PYTHONPATH=lib python3 -m uygulama.sohbet …`);
- kendi web araştırması (WebSearch; izinli hostlarda sayfa okuma).

Nesine bülteni ana maç havuzudur. Web arayüzü (`uygulama/sunucu.py`) ve Render hazırlığı korunur ama kullanılmaz.

| Kullanıcı der ki | Yapılacak |
|---|---|
| "Bülteni çek", "Bugünün bültenini yenile", "Nesine maçlarını getir", "… tarihli bülteni çek" | `football-bulletin-fetch`: `sohbet bulten [--gun]` → sayılar + maç listesi sohbette |
| "Bütün maçları tara", "yüksek oranlı gerekçeli ihtimalleri bul", "favorilerin zorlanabileceği maçlar", "yüksek fiyatlı özel marketler" | `bulten-tara`: `sohbet tara` → önceliklendirme → kısa web eleme → aday raporu |
| "Şu maçı araştır / derinlemesine incele", "X–Y analiz" | `mac-analizi`: `mac` → `dondur` (model varsa) → haber → uzman notları → konsey → `karsilastir` → `marketler` |
| "Haberleri araştır", "diğer siteler/analistler ne diyor", "sakatlık durumu" | `haber-arastir` (+ `sohbet haber-kaydet`) |
| Günlük araştırma başı / sonu | `sohbet aday --gun G` (bütün bültenin kriter kaydı) · `sohbet karar-kaydet DOSYA.json` (karar + kanıt ilişkileri) · `sohbet degerlendirme --gun G` (otomatik tablo) |
| Maç bazında veri (xG, şut, korner, kart, İY, kadro/eksik) | `sohbet fotmob-lig --gun G` (kanıtlı lig hizalaması) · `sohbet fotmob KOD` (değiştirilemez kayıt; tek kaynak, resmî doğrulama ayrıca) |
| football-data.co.uk eşleme (fd dışı ligler) | `sohbet couk-oneri --gun G` (yalnızca onay bekleyen öneri) · `sohbet couk-onay --oneri DOSYA --lig L` YALNIZCA kullanıcı açıkça onaylarsa |
| Proje durumu (her oturum sonunda güncellenir) | `docs/PROJE_DURUMU.md` |
| Geçmiş tarihte araştırma testi | `aday --gun G --kesim ISO_UTC` + girdide `kesim_utc` → `degerlendirme --gun G --test` (kesimden sonraki bilgi reddedilir) |
| "En ilginç sürpriz sinyali", "favori zorlanır mı" | `surpriz-analizi` (`sohbet surpriz`) |
| "Beklenmedik sonuçları incele", "model neden yanıldı", "şaşırtıcı maçlar" (maç SONRASI) | `sohbet surpriz-tara [--gun-sayisi N]` → web araştırması (maç öncesi / maç içi / maç sonrası ayrı, yayın saatiyle) → `sohbet surpriz-kaydet DOSYA.json` → `sohbet surpriz-hafiza`. Sonradan öğrenilen bilgi eski tahmine eklenmez. |
| "Bu maçın marketlerini incele", "200'den fazla marketi incele", "eşdeğer marketlerde en yüksek fiyat" | `market-incele` (`sohbet karsilastir`, `sohbet marketler`) |
| "Tahmin performansı", "arşiv" | `tahmin-performansi` (`sohbet performans`) |
| "Araştırma hafızası", "önceki araştırmalar" | `sohbet hafiza [--guncelle]` (çıkarım, sonuç, manifest; silme yok) |
| "Eski bültenleri temizle" | `sohbet temizle` (yalnızca plan); `--uygula` YALNIZCA kullanıcı açıkça isterse |
| "Hafızayı kaydet / geri getir" | `sohbet hafiza-dali hazirla` (yerel özel dal; push kullanıcı onayıyla) / `hafiza-dali geri` |
| "Arayüzü aç" (yalnızca açıkça istenirse) | `PYTHONPATH=lib python3 -m uygulama` (yerel, `docs/V1_ARAYUZ.md`) |

Oran tarafsızlığı:
- Oran bir eleme ölçütü değildir.
- Yüksek oran otomatik riskli, düşük oran otomatik güvenli sayılmaz.
- Favori ve sürpriz seçenekleri aynı titizlikle incelenir.
- Olayın olasılığı (yalnızca bağımsız model) ile fiyatın cazibesi ayrı değerlendirilir.
- Gerekçesi güçlü ama olasılığı hesaplanamayan seçenekler "hesaplanamaz" etiketiyle araştırma adayı olarak kalır.

**Fiyat değerlendirme ayrımı (kullanıcı kuralı, 28.11; değişmez):**
- Nesine oranları adil olasılık değildir (marj, risk yönetimi). 1/oran YALNIZCA **"başabaş eşiği"** diye etiketlenir;
  gerçekleşme olasılığı ya da piyasanın tarafsız olasılık tahmini olarak sunulmaz.
- Bağımsız olasılık maç verisi, matematiksel model, taktik, kadro, haber ve bağlamdan üretilir (MK-1 sırası).
  Geçmiş gerçekleşme sıklığı ("13 maçın 12'si") **olay sayısıdır**, bağımsız olasılık olarak gösterilmez.
- Model olasılığı ile başabaş eşiği arasındaki pozitif fark otomatik fiyat avantajı ya da güçlü bahis kanıtı DEĞİLDİR.
  Her fiyat satırında ayrı ayrı gösterilir: modelin kalibrasyon kanıtı (geçmiş veri mi, ileriye dönük mü), ileriye
  dönük puanlanmış tahmin sayısı (eşik 100), veri kesimi, parametre eskimesi ve modelin içermediği güncel gelişmeler
  (sakatlık, ceza, hoca değişikliği, rotasyon).
- Model yeterince güvenilir değilse EV "doğrulanmış avantaj" olarak sunulmaz; etiket "doğrulanmamış model–fiyat farkı"
  ya da haber modeli bozuyorsa "model güncel değil". Kalibre olmayan markette olasılık ve EV yazılmaz: "hesaplanamaz".
- Daha önce dondurulmuş tahminler ve kayıtlı fiyat karşılaştırmaları değiştirilmez; yeni alanlar yalnızca yeni kayıtlarda.

## Araştırma görevi düzeni (kullanıcı kuralı, 27.11; varsayılan)
Kullanıcı bir araştırma görevi verdiğinde süreç baştan sona Claude tarafından yönetilir:
- **Sorulmayanlar:** bülten özeti, aday listesi, seçim sorusu ya da ara onay yok.
- **Onay istenen tek durum:** zorunlu erişim izni, ücretli işlem ya da önemli sistem değişikliği.

**Başlamadan önce ortam denetimi (zorunlu, 28.11):** doğru ortam (`get_environment`: football-intelligence ailesi),
izin listesinde Nesine ve football-data.org hostları, football-data.org anahtarının varlığı (değeri gösterilmeden: API
200 / 403) ve OpenFootball verisi. Yanlış ortamdaysan ya da veri eksikse bunu bildir; eksik veriyi varmış gibi kabul
ederek araştırmaya devam etme.

**Akış:**
1. Nesine bültenini çek (`sohbet bulten`) ve **bütün günlük bültenin kriter kaydını** yaz (`sohbet aday --gun G`):
   her maç için kriter durumu `var / yok / veri_yok / degerlendirilmedi` + kaynak; puan ve ağırlık yok; oransız;
   değiştirilemez zaman damgalı dosya (`output/kararlar/`).
2. **Türkiye ligleri varsayılan olarak hariç tutulur** (kullanıcı kuralı, 27.11 son). Kullanıcı bir görevde isterse ayrı bölümde incelenir. Çekilen maç sayısı ile taranan sayı farklıysa nedeni tek satırda yazılır (Türkiye hariç, başlamış maç, özel/haftalık kayıt vb.).
3. **Dinamik derin araştırma (kullanıcı kuralı, 28.11):** sabit maç sayısı yoktur (ne 10 ne 20–30). Derin
   araştırılacak maçlar kanıt kalitesi, araştırma gereksinimi ve kapasiteye göre belirlenir; belirli sayıya ulaşmak
   için araştırma durdurulmaz ya da zayıf adayla doldurulmaz. Kapasite yetmezse **araştırma bekleyen güçlü adaylar**
   açıkça listelenir. Seçimde tek ölçüt (model–piyasa farkı ya da geçmiş sıklık) kullanılmaz; takım performansı, rakip
   gücü, gelişmiş istatistik, taktik, kadro/sakatlık/ceza, motivasyon, fikstür, haber ve kaynak güvenilirliği, piyasa
   fiyatı, veri kalitesi ve özel market potansiyeli birlikte değerlendirilir. Eksik kriter olumlu varsayılmaz.
   Kriterlerin önemi maçın koşuluna göre yorumlanır; keyfî sabit ağırlıklı tek başarı puanı üretilmez. Ölçülebilir bir
   önceliklendirme yöntemi ancak karar kayıtları birikip geçmiş maçlarda test edildikten sonra eklenir.
   Derin araştırmada:
   - haber, sakatlık ve ceza;
   - güncel durum ve taktik;
   - ülke dilinde yerel basın;
   - analistler ve tahmin siteleri;
   - diğer bahis sitelerinin oranları (yalnızca piyasa görüşü);
   - istatistik;
   - model varsa: önce dondur, sonra karşılaştır.
4. **Bütünleşik değerlendirme:** maçın marketleri birlikte karşılaştırılır (MS, gol, ilk yarı, ikinci yarı, İY/MS,
   birleşik, handikap, korner, kart, oyuncu). Her önemli bulgu için: hangi market koşulunu destekliyor, hangisiyle
   çelişiyor, matematiksel modelde zaten temsil ediliyor mu (ör. sezon formu modelde var; sakatlık ve hoca değişikliği
   yok). Aynı haber ya da istatistiğin farklı sitelerde tekrarı bağımsız kanıt sayılmaz (ilk kaynak zinciri). Haber
   bilgisi modele otomatik ve keyfî düzeltme katsayısıyla eklenmez. Hem sürprizler hem beklenen ama yüksek fiyatlı özel
   marketler değerlendirilir; yalnızca yüksek ya da düşük oranlara yönelinmez. Her hipotez için karşıt kanıt özellikle
   aranır; geçmişte sık gerçekleşme ile gelecekte avantajlı fiyat arasındaki fark korunur.
5. Güçlü gerekçesi olmayan aday elenir; daha az aday varsa bu açıkça söylenir.
6. **Karar kaydı (zorunlu):** tur sonunda incelenen maçların kararları `sohbet karar-kaydet DOSYA.json` ile yazılır
   (güçlü aday / doğrulama gerekli / araştırma bekliyor / pas / elendi; ön tarama ve derin aşama). Oranı, çekim
   zamanını ve başabaş eşiğini komut bültenden doldurur; bağımsız olasılık yalnızca donmuş tahminden gelir; olay
   sayıları `sayi/n` olarak tutulur. Yeni bilgi = yeni zaman damgalı tur; eski kayıt değişmez. Maç sonrası
   değerlendirme bu kayıtlar üzerinden yapılır. Girdi biçimi ve kanıt ilişkileri: `docs/KARAR_KAYDI.md`
   (her kanıt: tür, kaynak, ilk kaynak zinciri, yayın zamanı, modelde temsil; her ilişki: seçim, yön
   destekler/çürütür/bağlam, market koşulu). Aynı ilk kaynak tek zincirdir; modelde zaten temsil edilen kanıt modelli
   seçimde ayrıca sayılmaz; piyasa kanıtı yalnızca bağlamdır. Karar motoru (v3) her seçimde birleşik marketin her
   koşulunu ayrı denetler (`kosul_id`), güvenlik kontrollerini (kaynak, kadro, model eskimesi, takım eşleştirme,
   oynanabilirlik) uygular ve ayrı durumlar üretir: araştırma (tamamlandı / koşullu / veri bekliyor / yeniden açıldı /
   pas), finansal öneri (doğrulanmış avantaj yoksa üretilmez; maddi karşıt kanıtta durdurulur), oynama (yalnızca
   kullanıcı bildirirse), sonuç. Maddilik komutça açık ölçütlerle belirlenir (koşul etkisi doğrudan, modelde yok,
   kadroda kilit/ilk 11 oyuncu, kaynak resmî ya da iki bağımsız; kanıt sayısı değil; yalnızca yeni bilgi türleri —
   kadro, haber, taktik, motivasyon, fikstür — maddi olabilir, istatistik çatışması olamaz); yalnızca maddi çürütücü kanıt
   araştırmayı yeniden açar, kaynağı doğrulanmamış kritik kanıt "veri bekliyor" yapar; eksik veri "pas" değildir.
   Geçici eşikler (`veri/gecici_esikler.json`) doğrulanmamıştır ve kararı değiştirmez. Maç sonrası gölge
   değerlendirme tasarımı: `docs/GOLGE_DEGERLENDIRME.md` (birim = maç).
7. **Çıktı: kapsamlı değerlendirme tablosu (otomatik, `sohbet degerlendirme --gun G`):** en güçlü adaylar, ilginç özel marketler, araştırma bekleyenler
   ve pas geçilenler gerekçeleriyle; her satırda market, seçenek, oran (çekim saatiyle), başabaş eşiği, bağımsız
   olasılık ya da "hesaplanamaz", lehte ve aleyhte kanıt, modelde temsil durumu, kaynaklar, belirsizlikler. Çalışmayan
   veri kaynakları tek satırda belirtilir. Kupon yalnızca kullanıcı açıkça isterse.
8. **Verimlilik:** büyük veri Python'da işlenir, sohbete yalnızca özet gelir. Yeni kod ya da test yalnızca kullanıcı isterse.

**Yeni oturum başında (bir kez, kısa):** hafızanın SessionStart ile geri yüklendiğini doğrula (`sohbet hafiza`); daha önce açılamayan 2–3 resmî kulüp/istatistik sayfasıyla `web-fetch` erişimini dene. Çalışıyorsa kaynakları tam sayfadan oku; çalışmıyorsa arama ve alternatif güvenilir kaynaklarla devam et. Yeni kaynak ekleme çalışması yapılmaz (47 host yeterli).

**Araştırma disiplini (zorunlu, 28.11):**
- Haberleri yalnızca `sohbet haber-kaydet DOSYA.json` ile kaydet ve değerlendir; zaman damgasını, turu ve doğrulama düzeyini komut verir. Doğrulama aşamasını atlayıp elle Python kaydı ya da elle rapor yapma; rapor komutun değerlendirmesine dayanır.
- Her haberin yayın tarihini ve hangi karşılaşmaya ait olduğunu doğrula (`yayin_utc`, `ilgili_mac_dogrulandi`). Eski maçın önizlemesindeki durum (ör. sakatlık) güncel durum gibi sunulmaz.
- Kesin ilk 11: önce resmî kulüp ya da lig kaynağı (tam sayfa), sonra bağımsız ikinci kaynak (ulusal yayıncı ya da yerel basın). Yalnızca arama özeti varsa "doğrulanmadı" yaz; tahminî kadroyu resmî kadro gibi sunma.
- Her turda gerçek UTC zamanını ve maça kalan süreyi birlikte göster (ör. "19:20Z · T−40dk"; `T-90dk` etiketi yalnızca son 90 dk penceresidir).
- Önceki turlarda doğrulanmış bilgiyi ve değişmeyen istatistiği yeniden araştırma; yalnızca değişen ya da belirsiz kalan konulara odaklan.
- Her önemli istatistiği ilgili marketin gerçekleşme koşuluyla eşleştir; bağlantı yoksa "bağlam" olarak ayrı yaz. Yeterli veri yoksa olasılık üretme: "hesaplanamaz".
- **Devre verisi:** football-data.org kapsamındaki liglerde maç bazında İY skoru oradan alınır. Kapsam dışı liglerde açık, okunabilir alternatifler aranır (ör. sport.tv2.dk maç sayfaları gol dakikalarını verir; İY skoru dakikalardan, 45+ dahil, türetilir ve kaynağıyla belirtilir). Ortalama, olay sayısının yerine kullanılmaz; maç bazında sayım yoksa "olay sayısı doğrulanamadı" yazılır.
- Kaynakları çeşitlendir: resmî kulüp, lig, ulusal yayıncı, yerel basın (ülke dilinde), istatistik ve bağımsız analiz. Önemli iddiayı farklı türden ikinci kaynakla doğrula; izinli olmak okunabilir olmak demek değildir (içeriği sonradan yükleyen sayfalar, bot engeli).

**Araştırma yöntemi (varsayılan, 27.11):**
- Keşif yapan araştırmacı gibi çalış: hipotez kur, kanıt ara, karşıt kanıtı özellikle ara; daha güçlü market ya da maç çıkarsa yön değiştir. Yalnızca model kapsamındaki maçlarla sınırlanma.
- Güncel içerik için WebSearch `mode: "extended"` + resmî/yerel `allowed_domains` + ülke dili. Engelli bir alan bütün sorguyu 400 ile düşürür; onu çıkarıp yeniden dene.
- **Bulma ve okuma ayrıdır:** WebSearch sayfayı bulur ve özetler; tam sayfa `web-fetch` ajanıyla okunur. Her bilgi **[tam sayfa]** ya da **[özet]** etiketiyle verilir; yalnızca özetten gelen bilgi kesin doğrulanmış sayılmaz ve belirsizlik kesinleştirilmez.
- Tam sayfa açılamazsa aynı bilgi başka resmî ya da güvenilir kaynakta aranır (lig sitesi, ulusal yayıncı, ikinci kaynak).
- **Hata türleri ayrılır:** `ENOTFOUND` / proxy reddi = ortamın ağ izni (host izin listesinde yok; izin kullanıcı onayıyla eklenir). WebSearch 400 "not accessible to our user agent" ya da 403 = sitenin bot engeli (aşılmaz, izin listesine de eklenmez).
- **Ağ izinleri:** temel lig, haber, istatistik ve analiz hostları ortamın izin listesinde kalıcıdır. Araştırma başında, incelenecek maçların listede olmayan resmî kulüp hostları tek toplu istekle eklenir (çağrı başına ≤20 host; joker karakter yok). Her maç için ayrı izin istenmez. Yeni eklenen hostları `web-fetch` aracı ancak yeni oturumda görür. 429 = sitenin hız sınırı ya da bot koruması; yeniden denenmez.
- Diğer bahis şirketlerinin oranları ve analist görüşleri: yalnızca erişilebilir kaynaktan, site adı ve tarihiyle; doğrulanamayan oran ya da görüş yazılmaz.
- İstatistik–market uyumu: bir istatistik, marketin gerçekleşme koşulunu doğrudan ölçüyor mu? (ör. yüksek toplam gol ≠ iki yarıda KG; normal KG ≠ iki yarıda KG; ortalama ≠ yarıya özgü dağılım.)
- Kadro haberi bulunamazsa kulübün dilinde yeniden ara ve resmî kulüp sitesini (duyurular, basın toplantısı) mutlaka kontrol et; teknik direktör değişikliğini de doğrula.
- **Olay tarihi ≠ yayın tarihi:** bir maçın ana bulgusu olarak sunulan haberde olayın tarihi (ör. hoca atanması) ile haberin yayın tarihi ayrı yazılır; olay tarihi birincil kaynaktan (resmî duyuru) doğrulanır. Model etkisi hakkında, model girdisini (veri kesimi, pencere) kontrol etmeden varsayım yapılmaz.
- İstatistiği markete olay sayısıyla bağla: ortalama yerine "kaç maçta gerçekleşti" (ör. 2. yarıda daha çok gol attığı maç sayısı / toplam maç).
- İlginç bir bulguda alternatif açıklamaları da ara (rakip kalitesi, şans/xG sapması, hoca değişikliği, kadro değişimi, küçük örneklem).
- Başka sitelerin olasılıkları yalnızca karşılaştırmalı kaynak görüşüdür; bağımsız modelimiz gibi sunulmaz.
- **Geçmiş tarih testi (kullanıcı kuralı, 29.11):** açık veri kesim zamanı kullanılır (`--kesim`, `kesim_utc`);
  kesimden sonra çekilmiş bülten, dondurulmuş tahmin, fiyat karşılaştırması ya da yayımlanmış kanıt kullanılmaz; maç
  sonuçları kesimden 3 saat öncesine kadar sayılır. Bugünkü takım/lig eşleşmeleri ve model kapsamı geçmişe taşınmaz
  (yalnızca onay/üretim zamanı kesimden önce olanlar). Test kayıtları canlı tabloya karışmaz (`--test`).
- **Takım eşleştirmesi (kullanıcı kuralı, 28.11):** otomatik onay yok. Önce lig, ülke, sezon, takım kimliği
  (kaynak kimliği), tarih/saat, saha konumu ve rakip üzerinden doğrula; çelişki yoksa kanıtı kullanıcıya göster ve
  onay bekle. Belirsizlik varsa ilgili model çıktısı bekletilir (dondurulmaz). `aday` kaydındaki
  `takim_eslemesi_dondurma` kriteri dondurma kapısının gerçek durumunu gösterir.
- Rapor kalite ölçütleri: kaynak türü sayısı; ilk bakışta görünmeyen bulgular; karşıt kanıtla değişen hipotezler; keşfedilen yeni maç/market; nihai gerekçeler; doğrulanamayanlar.

## Değişiklik raporlama (ChatGPT ile ortak değerlendirme, 27.11)
Temel sürüm: ChatGPT'ye verilen aktarım ZIP'i (27.11; kod `f40ec55` ile aynı). Her kod/Skill/CLAUDE.md güncellemesinde kısaca bildir: değişen dosyalar ve yolları, önceki → yeni commit kimliği, gerekçe, yeni araştırma hafızası kayıtları. Kullanıcı isterse yalnızca değişen dosyalardan küçük ZIP hazırla. Kod değişmediyse paket hazırlama; günlük rapor ve kaynaklar yeterli.

## Sürekli yetki (kullanıcı, 30.11)
- `claude/football-intelligence-daily-ol6r95` dalında güvenli commit ve **normal** push için ayrı onay gerekmez. Her push
  öncesi: uzak dal yerelin atası mı, değişen dosyalar, gizli bilgi/üçüncü taraf ham veri taraması, testler.
  Push YALNIZCA `scripts/guvenli_push.sh` ile (testler çıkış koduyla; filtrelenmiş çıktıya bakarak push yapılmaz).
- Yetki dışı (açık onay gerekir): ana/başka dala merge-push, force-push ve geçmiş yeniden yazma, araştırma hafızası ve
  dondurulmuş tahminleri silme/değiştirme, gizli bilgi ya da izinsiz üçüncü taraf verisini GitHub'a gönderme, güvenlik /
  erişim engeli / platform izni aşma, yeni host ekleme, ücretli servis, gerçek bahis ve finansal işlem.
- Takım eşleştirmesi: açıkça tanımlı otomatik kabul kuralını (kod + test) geçenler kesinleştirilebilir; belirsiz,
  çelişkili ya da yalnızca arama özetine dayananlar bekletilir.

## Değişmez kurallar
1. Bot korumasını ya da erişim engelini aşma; tarayıcı taklidi, Playwright/Selenium, çerez kullanma. Engel varsa dur ve raporla.
2. Otomatik alt ajan runner'ı başlatma (`opencode`, `codex`, `claude -p`). Footy-Skills protokolü (uzmanlar, konsey, karar verici) aynı oturumda Claude tarafından adım adım uygulanır (`.claude/skills/mac-analizi/`).
3. Ücretli API kullanma; paket yükleme (mevcut kütüphaneler: requests, pandas, numpy, openpyxl, xlsxwriter).
4. **MK-1 Oran bağımsızlığı (değişmez modelleme kuralı; ayrıntı `docs/MODEL_KURALLARI.md`).**
   - Nesine oranları; favori belirleme, takım gücü değerlendirme, maç sonucu tahmini ve olasılık hesaplamada
     KESİNLİKLE kullanılmaz. Favori ve sürpriz adayları yalnızca bağımsız futbol verileriyle belirlenir.
   - Oranlardan ima edilen olasılıklarla bağımsız tahmin düzeltilmez, ağırlıklandırılmaz, kalibre edilmez.
   - Sıra: (1) geçmiş performans, rakip kalitesi, güncel haberler, kadro, taktik ve doğrulanmış istatistiklerden tahmin;
     (2) tahmini zaman damgası + SHA-256 ile dondur; (3) ANCAK SONRA Nesine oranlarını aç ve fiyat karşılaştırması yap.
   - Aynı olayın farklı Nesine pazarlarındaki fiyatları matematiksel olarak karşılaştırılabilir; ama bu fiyat oranları
     gerçek ya da bağımsız (koşullu) olasılık olarak SUNULMAZ.
   - Yeterli veri ya da doğrulanmış model olmayan (özel) pazarlarda olasılık uydurulmaz: "hesaplanamaz" denir.
5. Her veri için kaynak, veri tarihi ve doğrulama zamanı göster; veri yoksa sayı uydurma, "veri yok" de.
6. Kullanıcı açıkça istemeden kupon hazırlama ve bütün maçları ayrıntılı analiz etmeye başlama. Kupon istense bile
   `dogrulanmamis_eslesme` / `isim_celiskisi` işaretli maçları ve `oynanabilirlik` değeri `oynanabilir` olmayan
   oranları (ör. `durumu_dogrulanmamis`, market durumu MS≠1 ya da eksik) kupona alma; nedenini kullanıcıya söyle.
7. Hiçbir pazara doğrulanmamış "yüksek güven" verme.

## Çıktılar ve araştırma hafızası
`output/` git dışıdır.
- **Kalıcı araştırma hafızası:** `output/hafiza/`, `output/tahminler/`, `output/arastirma/`, `output/raporlar/`.
- **Bültenler geçicidir.** Son 3 gün tutulur; daha eski tam bültenler ancak hafızaya çıkarım ve SHA-256 doğrulamasından sonra, kullanıcı isterse silinir.
- **Oturumlar arası:** aynı özel depoda kod içermeyen `arastirma-hafizasi` dalı. Push kullanıcı onayıyla yapılır.
  Push öncesi uzak dalın HEAD'i kontrol edilir; yerel commit uzak geçmişin üzerine kurulmamışsa (ör. yetim commit)
  push edilmez. Force push, reset ve kontrolsüz merge yasak; farklar raporlanır ve onay alınır.
- **Karar kayıtları:** `output/kararlar/` (aday + karar kayıtları; değiştirilemez, SHA-256) kalıcı hafızadır.
- **Hafıza dalına girmeyenler:** ham bülten, Excel, önbellek ve kaydedilmiş ham web sayfaları (gömülü üçüncü taraf anahtarları içerebilir).
