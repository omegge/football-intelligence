# Kriter, karar ve kanıt kayıtları (Faz 1 + Faz 3 güvenli bölüm)

Günlük akış: `bulten --gun G` → `aday --gun G` → (derin araştırma, `dondur`, `haber-kaydet`, `karsilastir`) →
`karar-kaydet DOSYA.json` (her tur) → `degerlendirme --gun G`.

Bütün kayıtlar `output/kararlar/<gün>/` altına **yeni dosya** olarak yazılır (üzerine yazma yok) + SHA-256 +
`output/kararlar/kayit.jsonl` satırı. Yeni bilgi = yeni tur dosyası; eski kayıt değişmez.

## Kriter kaydı (`aday`)
Bütün günlük bülten; her maç için kriter `durum` ∈ `var / yok / veri_yok / degerlendirilmedi`, değer ve kaynak.
Puan ve ağırlık YOK; oransız (MK-1). `takim_eslemesi_dondurma` dondurma kapısının gerçek durumunu gösterir.
`devre_profili` olay sayılarıdır (sayi/n), olasılık değildir. Geçmiş test: `--kesim 2026-11-28T01:20:00+00:00`.

## Karar girdisi (`karar-kaydet`)
```json
{"gun": "2026-11-28", "tur": "serbest açıklama", "kesim_utc": null, "aday_kaydi": null,
 "kararlar": [{
   "kod": 3331469, "karar": "guclu_aday|dogrulama_gerekli|arastirma_bekliyor|pas|elendi",
   "asama": "on_tarama|derin", "gerekce": "…", "karsit_kanit": "… (güçlü aday / doğrulama gerekli için zorunlu)",
   "eksik_kanit": ["kesin ilk 11"], "kaynaklar": ["…"],
   "kadro_durumu": "kesin_dogrulandi|tahmini|bilinmiyor",
   "bekleyen_veri": [{"veri": "kesin ilk 11", "kritik": true}],
   "secimler": [{"market": "1. Yarı Sonucu", "secenek": "1.Y 1", "bulten": "bulten_20261128_041233",
                 "ozel_deger": null, "oran": 1.36,
                 "olay_sayilari": [{"olay": "İY önde", "sayi": 12, "n": 13, "kaynak": "football-data.org",
                                    "kosul_eslesmesi": "dogrudan|baglam"}]}],
   "kanitlar": [{"id": "rotasyon", "tur": "istatistik|model|haber|kadro|taktik|fikstur|motivasyon|ozel_market|piyasa",
                 "ozet": "…", "kaynak": "voetbalzone.nl", "ilk_kaynak": "kulüp açıklaması",
                 "yayin_utc": "2026-11-27", "olay_utc": null, "erisim": "tam_sayfa|ozet|veri",
                 "model_temsili": "var|yok|kismen|bilinmiyor", "haber_kaydi": "genis_pilot klasör adı (isteğe bağlı)",
                 "donmus_sha256": "yalnızca tur=model için zorunlu",
                 "maddilik": {"kosul_etkisi": "dogrudan|dolayli", "kaynak_dogrulama": "resmi|iki_bagimsiz|tek_kaynak|ozet",
                              "oyuncu_rolu": "kilit|ilk11|rotasyon|bilinmiyor (kadro kanıtında)"},
                 "iliskiler": [{"market": "1. Yarı Sonucu", "secenek": "1.Y 1",
                                "yon": "destekler|curutur|baglam", "kosul": "İY sonunda ev önde",
                                "kosul_id": "k1 (birleşik markette zorunlu: k1, k2 …)"}]}]}]}
```

**Kadro kapısı (01–02.12):** seçimi destekleyen `kadro` kanıtı varsa:
- `kadro_durumu` ≠ `kesin_dogrulandi` → seçim en fazla `dogrulama_gerekli` (`kadro_kapisi.durum = kesin_ilk11_bekleniyor`).
- `kesin_dogrulandi` → `kadro_kontrolu` zorunlu: `{"kaynak": "...", "yayin_utc": "...(başlamadan ve karar zamanından önce)",
  "hipotezler": [{"kanit": "<kadro kanıt id>", "durum": "dogrulandi|zayifladi|curudu", "not": "..."}]}` — kadroya dayalı
  HER kanıt yeniden değerlendirilir. `curudu` → en fazla `arastirma_bekliyor` (eski gerekçe korunmaz); `zayifladi` → en
  fazla `dogrulama_gerekli`; `dogrulandi` → otomatik terfi YOK (karar araştırmacının yeni tur beyanıdır).
- Kayıt: `kadro_kapisi` alanında durum, istenen/kayıtlı karar, hipotezler, kadro kaynağı/yayın zamanı, kanıt yayın
  zamanları, gerekçe, fiyat görüntüsü (oran, çekim, bülten) ve karar zamanı.
- Maç başlamışsa (karar zamanı ≥ başlama) maç öncesi seçim kaydı üretilmez (geçmiş test kesimi hariç).

Komutun doldurduğu / denetlediği:
- Oran, çekim zamanı, `oynanabilirlik`: bültenden (yazılan oran uyuşmazsa red). `basabas_esigi` = 1/oran —
  **olasılık değildir**.
- Bağımsız olasılık: yalnızca donmuş tahmin + dondurma-sonrası fiyat karşılaştırması + kalibrasyon kapsamı; yoksa
  `hesaplanamaz`. Girdide `p/olasilik/bagimsiz_olasilik/beklenen_deger` reddedilir.
- Fiyat durumu: `dogrulanmamis_model_fiyat_farki`, `fiyat_modelin_ustunde_degil`, `model_guncel_degil` (modelde
  olmayan çürütücü kanıt), `hesaplanamaz`. `dogrulanmis_avantaj` daima `false` (ileriye dönük n/100 gösterilir).
- **İstatistik zinciri (30.11):** `ilk_kaynak` = `sağlayıcı:takım:ölçüm` (ör. `opta:Craiova:1y_gol_yedi`). Aynı ölçüm
  farklı sitede (FotMob ve co.uk aynı sağlayıcı) tek zincirdir; aynı veri kümesindeki farklı ölçümler farklı bilgidir.
- Kanıt özeti (seçim başına): bağımsız **zincir** sayıları (aynı ilk kaynak = tek zincir), tekrar eden zincirler,
  modelde zaten temsil edilen (modelli seçimde ayrıca sayılmaz), model dışı çürütücü kanıtlar, kanıt bağlantısı yok
  uyarısı. Zincir sayısı ağırlık ya da puan değildir.
- `piyasa` kanıtı yalnızca `baglam` olabilir.
- **Karar motoru (v3):** her seçim için
  - koşul denetimi: tekil market 1 koşul; birleşik market (ör. "MS1 & Üst", "X/2") her parça ayrı koşul; koşul başına
    bağımsız destek/çürüten zincir sayısı; birleşik markette `kosul_id` verilmeyen ilişki hiçbir koşulu karşılamaz;
  - güvenlik kontrolleri: kaynak (yalnızca arama özeti → uyarı), kadro (kesin ilk 11 değil → uyarı), model eskimesi
    (veri kesimi > 14 gün, E3 parametre penceresi > 60 gün → uyarı), takım eşleştirme (aday kaydında belirsiz → uyarı),
    oynanabilirlik (engel: yalnızca finansal öneriyi engeller);
  - ayrı durumlar: `arastirma` (tamamlandi / kosullu_tamamlandi / veri_bekliyor / yeniden_acildi / pas), `oneri`
    (finansal_oneri_yok / durduruldu / yok), `oynama` (kullanici_bildirimi_yok — asla çıkarılmaz), `sonuc` (bekliyor).
  - **Maddilik (29.11; 30.11 düzeltmesi):** yalnızca yeni bilgi türleri (kadro, haber, taktik, motivasyon, fikstür)
    maddi olabilir; istatistik/model/piyasa/özel market çatışması maddi değildir, aleyhte zincir olarak görünür.
    Komut belirler, beyan edilmez. Çürütücü kanıt `maddi` sayılır ⇔ koşul etkisi doğrudan ∧
    model_temsili ≠ var ∧ (kadro kanıtında oyuncu rolü kilit/ilk 11) ∧ kaynak resmî ya da iki bağımsız. İlk üçü sağlanıp
    kaynak doğrulanmamışsa `dogrulanmamis_kritik` → "veri bekliyor". Kanıt sayısı maddiliği değiştirmez.
    `maddi: true` ölçütsüz verilirse kayıt reddedilir.
  - Gerekçeler ayrı alanlarda: `pas_nedeni`, `yeniden_acilma_nedeni`, `veri_bekleme_nedeni`.
  - Geçici eşikler (`veri/gecici_esikler.json`: veri kesimi 14 gün, E3 penceresi 60 gün) doğrulanmamıştır; yalnızca
    `bilgi` olarak raporlanır ve araştırma durumunu değiştirmez.
  - Kurallar: yalnızca maddi çürütücü kanıt araştırmayı yeniden açar ve öneriyi durdurur (sıradan karşıt kanıt
    durdurmaz); kanıtsız koşul ya da kritik bekleyen veri "veri bekliyor"/"koşullu" yapar, asla "pas" değil; pas
    yalnızca araştırmacının açık kararıdır; doğrulanmış fiyat avantajı olmadan finansal öneri üretilmez.
- Geçmiş test (`kesim_utc`): takım eşleşmeleri yalnızca `tarih` ≤ kesim, lig eşlemeleri yalnızca `onay_utc` ≤ kesim,
  model kapsamı yalnızca `uretim_utc` ≤ kesim ise kullanılır; ileriye dönük sayım yalnızca kesimden 3 saat önce
  başlamış maçları sayar.
- Geçmiş test (`kesim_utc`): kesimden sonra çekilmiş bülten, dondurma, karşılaştırma ya da yayımlanmış kanıt reddedilir;
  haber türü kanıtta `yayin_utc` zorunlu; kayıt `karar_test_*` adıyla yazılır ve canlı tabloya karışmaz.
