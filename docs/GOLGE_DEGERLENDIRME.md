# Gölge performans değerlendirmesi — güvenli ilk sürüm TASARIMI (29.11; henüz kod yok)

Amaç: araştırma kararlarının (ve varsa bağımsız olasılıkların) maç sonrası performansını, **hiçbir para yatırılmadan**
ve sonradan kural uyarlamaya yol açmadan ölçmek. "Gölge" = yalnızca kayıttaki kararların varsayımsal izlenmesi.
Kupon, oynama önerisi ya da gerçek bahis kaydı değildir.

## Girdiler (yalnızca değiştirilemez kayıtlar)
- Karar kayıtları `output/kararlar/<gün>/karar_*.json` (SHA-256 doğrulanır; bozuk kayıt dışarıda kalır ve raporlanır).
  Canlı ve geçmiş test (`karar_test_*`) kayıtları ayrı değerlendirilir, asla karıştırılmaz.
- Her seçimde kayıtlı: bülten adı + çekim zamanı + oran (kayıt anındaki gerçek fiyat), başabaş eşiği, bağımsız olasılık
  (varsa donmuş tahmin SHA'sı ile), araştırma / öneri durumları, kesim zamanı.
- Sonuç: football-data.org maç bazında İY + normal süre skoru (kapsam dışı liglerde "sonuç doğrulanamadı").
  Sonuç, karar kaydını DEĞİŞTİRMEZ; ayrı `golge_<gün>_<utc>.json` kaydı yazılır (değiştirilemez, SHA-256).

## Bilgi kesimi
- Değerlendirilen her karar için kullanılan son bilgi zamanı = karar kaydının `olusturma_utc` (ya da `kesim_utc`).
  Aynı maç için birden çok tur varsa: **maç başlangıcından önceki en son tur** değerlendirilir; maç başladıktan sonra
  yazılmış tur "geç kayıt" olarak dışarıda kalır (sızıntı).
- Kapanış fiyatı (varsa maç öncesi son bülten) yalnızca fiyat hareketini göstermek için ayrı sütundur; kararı
  değerlendirmeye ya da modele girmez (MK-1).

## Bağımlılık ve örneklem
- **Birim = maç.** Aynı maçtaki birden çok market/seçim bağımsız gözlem sayılmaz. Maç düzeyinde özet: o maçta
  izlenen seçimlerin sonucu ayrı gösterilir, ama sayım ve güven aralığı maç sayısıyla yapılır.
- Aynı olayın eşdeğer marketleri (ör. "İY 1" ile "1.Y 1 & Yok" alt kümesi) eşdeğerlik sistemiyle gruplanır; bir grup
  tek seçim sayılır.
- Aynı gün/aynı ligdeki maçlar arasındaki ortak etkenler (hakem çizgisi, hava) için ayrıca gün kümeli bootstrap.

## Ölçüler (ayrı ayrı; tek puan yok)
1. **Araştırma durumu kalibrasyonu (betimsel):** durum (tamamlandı / koşullu / veri bekliyor / yeniden açıldı / pas)
   başına seçim sayısı ve gerçekleşme oranı, maç kümeli güven aralığıyla. Küçük örneklemde "kanıt yok" yazılır.
2. **Bağımsız olasılık:** yalnızca donmuş tahmini olan seçimlerde log-kayıp ve Brier (mevcut `performans` ile aynı
   ölçü; maç bazında ortalama).
3. **Gölge fiyat sonucu:** her seçim için 1 birimlik varsayımsal getiri = (oran − 1) ya da −1; yalnızca BETİMSEL.
   Durum gruplarına göre maç kümeli ortalama ve güven aralığı. "Kârlı strateji" iddiası, ileriye dönük ≥100 maç ve
   önceden kaydedilmiş hipotez olmadan yapılmaz.
4. **Gölge karşılaştırma kolları (önceden tanımlı):** (a) bütün kayıtlı seçimler, (b) yalnızca `tamamlandi`,
   (c) `tamamlandi + kosullu`, (d) `yeniden_acildi` (durdurulan) — (d) "kaçırılan/önlenen" karşılaştırması içindir.
   Kollar önceden sabitlenir; sonuç görüldükten sonra yeni kol eklenmez (eklenirse "keşif" etiketi alır).

## Aşırı uyarlamaya karşı
- Kurallar ve geçici eşikler (`veri/gecici_esikler.json`) gölge sonuçlarına bakılarak değiştirilmez; değişiklik ancak
  önceden yazılmış test planı ve yeterli ileriye dönük örneklemle, yeni sürüm olarak yapılır; eski sürümün sonuçları
  korunur.
- 28.11 gibi tek günlük sonuçlar yalnızca "geçmiş hata örneği" olarak kalır; başarı/başarısızlık kanıtı sayılmaz.

## İlk sürümün kapsamı (uygulanacak, onayla)
- `uygulama/golge.py`: kayıtları oku → maç sonucu eşle → seçim sonucu (gerçekleşti/gerçekleşmedi/iade/doğrulanamadı;
  koşul ayrıştırması `durum.kosullar` ile) → maç kümeli özet → değiştirilemez `golge_*` kaydı.
- `sohbet golge --gun G [--test]`; testler: sızıntı (geç tur dışarıda), maç kümesi (aynı maçın 3 seçimi = 1 maç),
  eşdeğer market gruplaması, sonuç doğrulanamayan maç, kayıt değişmezliği.
