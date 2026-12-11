# U6 (K1) — "Every Rocket Ever Flown, Compared at True Scale" senaryo taslağı — ONAYINIZI BEKLİYOR

Durum: veri + model + 11 test hazır (`hesap/u6_veri.py`, `hesap/u6_modeller.py`, `hesap/test_u6_modeller.py`, **11/11 GEÇTİ**).
Veri: Wikipedia karşılaştırma tabloları + 229 roket makalesi (erişim 2026-12-06T00:06Z). Kaynak dökümü: `hesap/referans/indirilen_u6/KAYNAKLAR.md`.
Yükleme/yayın yok; her video ayrı açık onay ister.

## Çalışma başlığı
- EN: **Every Rocket That Ever Tried to Reach Orbit, at True Scale (All 413)**
- TR: **Yörüngeye Çıkmayı Deneyen Her Roket, Gerçek Ölçekte (413'ü de)**

("Ever Flown" yerine "Tried to Reach Orbit": liste başarısız denemeleri de içeriyor, sondaj roketlerini ve füzeleri içermiyor. Başlık bunu dürüstçe söylemeli.)

## Ana fikir
413 roketi aynı ölçekte yan yana dizip, 1957'den bugüne zaman çizgisiyle yürümek. Görsel olarak yeni bir kit: her roket boy × genişlik
oranında bir siluet (gerçek çizim değil, ölçekli şematik), arkada ölçek çubuğu ve tanıdık yapılar.
Bulgu: **roketler sanıldığı kadar uzamadı** — medyan boy 1950'lerde 27 m, 2020'lerde 47 m; 1967'deki Saturn V rekoru 59 yıl sürdü.

## Elimizdeki sayılar

| İddia | Değer | Sınıf | Dayanak |
|---|---|---|---|
| Yörüngeye fırlatma denemesi yapmış yapılandırma | 413 (93 aktif, 13 testte, 307 emekli) | SAYIM | iki Wikipedia tablosu; test 1 (bağımsız satır sayımı) GEÇTİ |
| Bu yapılandırmaların toplam fırlatması | 7.590 (3 rokette veri yok) | SAYIM | tablo + Falcon şablonu |
| En çok uçan | Soyuz-U 786 (1973–2017); 2. Falcon 9 Block 5 651 (2018–2026) | OLCUM | iki sayfa aynı (test 3); Falcon şablonu (test 4) |
| En çok uçan 10 yapılandırmanın payı | %43,5 | SAYIM | |
| Yalnızca 1 kez uçmuş | 84 yapılandırma | SAYIM | |
| En uzun | Starship Block 3 ≈ 121–124 m (tablo 124,4, makale 121,3); Saturn V 110,6; N1 105,3; SLS Block 1 98,3 | OLCUM | iki kaynak ±%3 (test 6) |
| Boy rekor zinciri | 1957 R-7/Sputnik 30 m → 1960 Molniya 43,4 → 1961 Saturn I 57,4 → 1966 Saturn IB 68,1 → 1967 Saturn V 110,6 → 2026 Starship 124,4 | SAYIM | test 7. Saturn IB'de iki kaynak farklı → anlatımda atlanır |
| En küçük yörünge roketi | SS-520-5, 9,5 m, 3 Şub 2018, 4 kg CubeSat yörüngede. Saturn V'den 11,6 kat kısa | OLCUM | S-Series makalesi (test 5) |
| En kısa deneme | NOTS Pilot II, 4,4 m, 1958, havadan; 10 denemeden hiçbiri yörüngeye ulaştığı kaydedilmedi | OLCUM | makale (test 5) |
| On yıllara göre medyan boy | 1950'ler 26,9 → 60'lar 31,0 → 70'ler 34,0 → 80'ler 39,4 → 90'lar 38,8 → 2000'ler 49,5 → 2010'lar 44,1 → 2020'ler 47,2 m | SAYIM | ilk uçuş yılına göre |
| En çok yeni yapılandırma | 1960'lar 76, 2020'ler 72 | SAYIM | |
| Boy ↔ yük | LEO yükü ≈ boy^3,65 (log-log, n = 348, R² = 0,69): boy 2 katına çıkınca yük ≈ 12,6 kat | ANALITIK | numpy ile aynı (test 8). Kaba eğilim, yasa değil |
| Uç uca dizilince | 412 roket ≈ 15,9 km | ANALITIK | |
| Yapılarla | Saturn V = Özgürlük Heykeli × 1,19; Big Ben × 1,15; Galata Kulesi × 1,77; Starship ≈ Büyük Piramit'in %85'i | OLCUM | Wikipedia yapı makaleleri (test 9) |
| Ülkelere göre fırlatma | SSCB/Rusya 3.100, ABD 2.606, Çin 799, Avrupa 315 (+ ortak yapılandırmalar ayrı) | SAYIM | tablo "Origin" |
| Sputnik 1 | 58,5 cm, 83,6 kg | OLCUM | Wikipedia |

**Yapılmayacak / veri yok:** roket başına maliyet (güvenilir tek kaynak yok); başarı oranı sıralaması (tablolar başarıyı tutarlı vermiyor);
GCAT ile üçüncü kaynak kontrolü (indirme izni yok, bkz. KAYNAKLAR.md); "en güçlü" iddiası (itki verisi bu videoda doğrulanmadı).

## Tam video akışı (hedef EN ≈ 2.000 sözcük, 14–16 dk)
1. **Kanca** — 9,5 m'lik SS-520 ile 110,6 m'lik Saturn V yan yana; ikisi de yörüngeye çıktı.
2. **Kurallar** — "her roket" ne demek: 413 yapılandırma, kaynak, iki kaynak kontrolü, çizimler ölçekli şematik.
3. **Ölçek çubuğu** — insan, Galata Kulesi, Özgürlük Heykeli, Big Ben, Büyük Piramit.
4. **1957–59** — R-7 / Sputnik, Vanguard, Juno; Pilot'un başarısız 10 denemesi.
5. **1960'lar** — 76 yeni yapılandırma; Saturn I → Saturn V; N1'in dört başarısız uçuşu.
6. **Rekor 59 yıl** — boy rekor zinciri grafiği.
7. **Seri üretim** — Soyuz-U 786, Kosmos-3M 445, Proton-K 311: az sayıda roket uçuşların çoğunu yaptı (%43,5).
8. **Bir kez uçanlar** — 84 yapılandırma; Energia gibi devler.
9. **Mekik** — 135 uçuş, 56,1 m.
10. **Daha uzun değil, daha çok** — on yıl medyan boyları.
11. **Boy ve yük** — log-log ilişki; neden 2 kat boy ≈ 12,6 kat yük (kaba eğilim, istisnalarıyla).
12. **Küçülme** — Electron, SS-520: küçük uydu çağı.
13. **Yeniden kullanım** — Falcon 9 Block 5 651 uçuş; Soyuz-U'yu yakalamak üzere.
14. **Yeni devler** — SLS, New Glenn, Starship (2026: 121–124 m).
15. **Ülkeler** — fırlatma payları.
16. **Kapanış** — 413 roket uç uca 15,9 km; hepsinin tek bir ortak noktası: 7,8 km/s.

(Son madde "7,8 km/s yörünge hızı" henüz modelde değil; onaylanırsa U1'deki yörünge hızı hesabından alınıp test edilir.)

## Pilot (60–90 sn)
Kanca → 413 siluetin yan yana dizilmesi (ölçek çubuğuyla kamera kaydırma) → rekor zinciri → "en çok uçan iki roket" → kapanış.

## Onay gereken kararlar
1. Başlık ("Tried to Reach Orbit") ve kapsam (413 yapılandırma, sondaj roketleri/füzeler hariç) uygun mu?
2. Siluetler **ölçekli şematik** (gövde + burun + yan roketler, roket görselleri değil) olacak; fotogerçekçi 3D yok → AI etiketi `synthetic: false` önerilir.
3. GCAT (planet4589.org) üçüncü kaynak olarak istenirse indirme iznini vermeniz gerekir; şu an olmadan devam edilebilir.
