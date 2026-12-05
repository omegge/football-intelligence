# U2 senaryo taslağı — "What If Earth Had Rings Like Saturn? The View From 12 Cities"

Durum: **taslak, senaryo onayınızı bekliyor** (mimari aşama 5). Onay gelmeden seslendirme ve render başlamaz.
Tarih: 2026-12-02. Hedef süre 14–16 dk (EN ≈ 2.100 sözcük; TR ses parçası ve altyazı U1 gibi).

## Senaryo varsayımı (videoda açıkça söylenecek)

Satürn'ün ana halkaları (C, B, A ve Cassini bölümü), **gezegen yarıçapına göre ölçeklenip** Dünya'nın ekvator
düzlemine konur. Optik derinlik ve yüzey yoğunluğu Satürn'deki gibi alınır. Halkanın nasıl oluştuğu ve ne kadar
yaşayacağı modellenmez; iklim, hava, ekin ya da sağlık sonucu **iddia edilmez** (ışık kaybı hesaplanır, iklim etkisi
için iklim modeli gerekir — videoda bu cümleyle söylenir).

Model: `hesap/u2_modeller.py`, testler `hesap/test_u2_modeller.py` (**20/20 geçti**, sonuçlar
`hesap/referans/u2_model_testleri.json`). Satürn verisi: NASA NSSDC Saturnian Rings Fact Sheet (son güncelleme
19 Nisan 2022), dosyası `hesap/referans/indirilen_u2/`.

## Ana sayılar (hepsi modelden; etiket sınıfı parantezde)

| İddia | Değer | Sınıf | Model anahtarı |
|---|---|---|---|
| Halka yerden yüksekliği | 1.523–8.091 km (yarıçap 7.894–14.462 km, genişlik 6.569 km) | ÖLÇEKLEME | `halka_km` |
| Buz için Roche sınırı | 28.266 km → halka sınırın içinde, bir aya toplanamaz | ANALİTİK | `roche_buz_km` |
| ISS (~415 km) iç kenarın altında, yerdurur kuşak (42.164 km) dış kenarın çok üstünde | — | ANALİTİK | test 5 |
| Halka parçacıklarının yörünge dönemi | 1,94 sa (iç) – 4,81 sa (dış) | ANALİTİK | `donem_sa` |
| Halka hangi enleme kadar görünür | dış kenar 63,9°'ye, iç kenar 36,2°'ye kadar (kırılma hariç) | ANALİTİK | `gorunurluk_siniri_enlem` |
| Kış gündönümü öğlesinde halka gölgesinin düştüğü kuşak | kış yarıküresinde 6,1°–41,1° enlem | ANALİTİK | `kis_gundonumu_ogle_golge_bandi` |
| Gece yarısı Dünya'nın gölgesinin halkada açtığı karanlık yay | ekinoks: ±26° (dış) – ±54° (iç); gündönümü: ±12° – ±50° | ANALİTİK | `dunya_golgesi_yay_yarim_aci` |
| Halkanın kütlesi | 0,7–2,6 × 10¹⁷ kg ≈ 53–81 km çaplı bir buz ay | ÖLÇEKLEME | `halka_kutle_kg`, `es_buz_ay_cap_km` |
| Kış gündönümünde doğrudan güneş ışığı kaybı (şehir tablosu) | aşağıda | SAYISAL | `sehirler` |

### 12 şehir (kış gündönümü; ışık kaybı = günlük doğrudan güneş enerjisi, atmosfer ve saçılma hariç; aralık = optik derinlik alt–üst)

| Şehir | Enlem | Halka nerede | Dış kenar yüksekliği | Kış ışık kaybı |
|---|---|---|---|---|
| Quito | −0,2° | tepeden geçen ince çizgi | ~90° | ≈ 0 |
| Singapur | 1,4° | neredeyse tepede, çok ince | 87,6° | ≈ 0 |
| Meksiko | 19,4° | güney gökyüzünde geniş kemer | 56,5° | %56–94 |
| Kahire | 30,0° | güneyde kemer | 40,3° | %26–54 (öğlen gölgesi Cassini bölümüne denk gelir) |
| Tokyo | 35,7° | güneyde, iç kenar ufka değiyor | 32,5° | %55–83 |
| New York | 40,7° | güneyde, iç kenar ufkun altında | 26,0° | %61–89 |
| İstanbul | 41,0° | güneyde, iç kenar ufkun altında | 25,6° | %61–89 |
| Londra | 51,5° | güney ufkunda alçak bir bant | 13,1° | %2–3 |
| Moskova | 55,8° | ufka yakın ince şerit | 8,4° | ≈ 0 |
| Reykjavik | 64,2° | **sınırda**: hesap −0,3°, kırılmayla belki ufukta bir sızıntı | −0,3° | ≈ 0 |
| Sidney | −33,9° | kuzey gökyüzünde | 35,0° | %52–80 (Haziran) |
| Buenos Aires | −34,6° | kuzey gökyüzünde | 34,0° | %53–82 (Haziran) |

## Bölümler

| # | Bölüm | Süre | İçerik | Görsel (U1 modülleri yeniden kullanılır) |
|---|---|---|---|---|
| 1 | Kanca | 0:40 | "On a summer night in Istanbul, look south. A bright arch rises more than a quarter of the way up the sky — and it never sets." (Kışın aynı kemerin güneş görmeyen yüzü görülür; bölüm 7.) Varsayım cümlesi. | Ufuk sahnesi + halka yayı (yeni gökyüzü katmanı) |
| 2 | Kurallar | 1:00 | Satürn halkalarını ölçekleme; ne hesaplanıyor, ne hesaplanmıyor; etiket sistemi (HESAPLANDI / ÖLÇEKLENDİ / CANLANDIRMA) | Satürn → Dünya ölçek geçişi |
| 3 | Halkanın kendisi | 1:40 | Yükseklik, genişlik, C/B/A ve Cassini bölümü; kütle ≈ 53–81 km'lik buz ay; Roche sınırı neden ay olamaz | 3B Dünya + halka (yeni halka gölgelendiricisi) |
| 4 | Komşular | 1:00 | ISS altında, yerdurur uydular çok üstünde; ekvator düzlemini 1.523–8.091 km yükseklikte kesen her yörünge halkanın içinden geçer | Yörünge şeması |
| 5 | Hız | 1:00 | Parçacıklar 1,9–4,8 saatte bir tur atar; halka yine de neredeyse durgun görünür çünkü düzgündür | Yakın plan parçacık akışı (CANLANDIRMA etiketi) |
| 6 | 12 şehir | 3:30 | Ekvatorda tepeden geçen çizgi → orta enlemde güneyde kemer → Londra'da alçak bant → Reykjavik'te sınırda | Ufuk sahnesi, şehir başına gökyüzü yayı (hesaplanan yüksekliklerle) |
| 7 | Gece | 1:30 | Halka gece parlar ama tam tepesinde Dünya'nın gölgesi karanlık bir boşluk açar; kışın halkanın güneş görmeyen yüzüne bakarsınız | Gece gökyüzü + gölge boşluğu |
| 8 | Kış gölgesi | 2:30 | Halka gölgesi kış yarıküresinde 6°–41° kuşağına düşer; şehir tablosu; Kahire'deki Cassini "ışık penceresi"; ekinoksta gölge çizgiye iner | 3B Dünya üzerinde hareketli gölge kuşağı + şehir çubuk grafiği |
| 9 | Ne hesaplanmadı | 0:50 | İklim, hava, oluşum ve ömür: model yok, iddia yok | Metin kartları |
| 10 | Kapanış | 0:40 | "From Quito, a line. From Istanbul, an arch. From Reykjavik, almost nothing." Kaynaklar ve hesap ekranı | Üç gökyüzü yan yana |

Shorts adayları: (6) İstanbul/New York gökyüzü, (7) gece boşluğu, (8) kış gölgesi.

## Yeni görsel işler

1. Halka gölgelendiricisi (3B): yarıçapa bağlı optik derinlik/renk, Dünya'nın halka üzerindeki gölgesi ve halkanın
   Dünya üzerindeki gölgesi (ışın–düzlem kesişimi, modeldeki formülle aynı).
2. Yerden gökyüzü yayı: halka kenarlarının gökyüzündeki konumu `meridyen_yukseklik` ve tam yay geometrisinden; U1 ufuk
   sahnesinin üstüne katman.
3. Satürn → Dünya ölçek geçişi.

## Riskler ve kurallar

- Şehir haritası ya da şehir bazlı iklim/ekin tahmini **yok**; şehirler yalnızca enlem örneği.
- Reykjavik sonucu ±0,5° duyarlılık testinde sınırda çıktı; videoda "sınırda" denecek.
- Işık kaybı yalnızca doğrudan güneş ışığı; atmosferik saçılma ve halkanın yansıttığı ışık dahil değil. Gerçek
  aydınlık bu sayılardan daha yüksek olur; bu açıkça söylenecek.

## Onaydan sonra

TR çeviri ve telaffuz sözlüğü → halka gölgelendiricisi ve gökyüzü katmanı → 60–90 sn pilot (kanca + İstanbul) →
tam video → denetim ve paket. Yükleme ya da yayın yok.
