"""Faz 1 + Faz 3 (güvenli bölüm) — Zaman damgalı, değiştirilemez araştırma KARAR kaydı ve kanıt ilişkileri.

Her araştırma turunun sonunda Claude, incelediği maçlar için kararlarını (güçlü aday / doğrulama gerekli / araştırma
bekliyor / pas / elendi) ve bu kararlara dayanak olan KANITLARI bir JSON girdisiyle bildirir; bu modül girdiyi
DOĞRULAR, fiyat alanlarını kendisi doldurur ve kanıtların bağımsızlığını hesaplar.

Fiyat (CLAUDE.md "Fiyat değerlendirme ayrımı"):
- Oran girdiden alınmaz: belirtilen bülten klasöründen market ve seçenek adıyla okunur (yazılan oran bültenle
  uyuşmazsa kayıt reddedilir). Çekim zamanı ve `oynanabilirlik` de bültenden gelir.
- `basabas_esigi` = 1/oran; "başabaş eşiği (olasılık değildir)" etiketiyle. Nesine oranı adil olasılık sayılmaz.
- Bağımsız olasılık girdiden ALINMAZ: yalnızca donmuş tahminle yapılmış dondurma-sonrası fiyat karşılaştırma
  dosyasında aynı market/seçenek eşdeğerlik sistemiyle kalibre bir model marketine eşlenmişse oradan kopyalanır;
  yoksa "hesaplanamaz". Kalibre olmayan markette olasılık ve EV üretilmez.
- Pozitif model–başabaş farkı "avantaj" değildir: `dogrulanmis_avantaj` bu sürümde daima False. Modelin içermediği
  bir gelişme (model_temsili = "yok") seçimi çürütüyorsa fiyat durumu "model_guncel_degil" olur.

Kanıt ilişkileri (Faz 3, güvenli bölüm):
- Her kanıt türüyle (istatistik, model, haber, kadro, taktik, fikstür, motivasyon, özel market, piyasa), kaynağıyla,
  İLK KAYNAĞIYLA (zincir) ve modelde temsil durumuyla kaydedilir; her ilişki bir seçimi `destekler`, `curutur`
  ya da yalnızca `baglam` olarak işaretler ve hangi market koşuluna dokunduğunu yazar.
- Aynı ilk kaynağa dayanan kanıtlar TEK zincirdir (bağımsız kanıt sayısı zincir sayısıdır, kanıt sayısı değil).
  İstatistikler için zincir veri kümesidir (ör. aynı football-data.org kümesinden iki sayım tek zincir).
- Modelde zaten temsil edilen kanıt (model_temsili = "var"), modelin olasılığı olan seçimde ayrıca bağımsız destek
  sayılmaz (çift sayım engeli).
- "piyasa" kanıtı (başka sitelerin oranları/olasılıkları) yalnızca `baglam` olabilir; olasılık kanıtı değildir.
- Zincir sayıları AĞIRLIK ya da PUAN değildir; yalnızca tekrarın bağımsız kanıt sayılmasını engeller.

Geçmiş tarih testi: girdi `kesim_utc` içerirse kesimden sonra çekilmiş bülten reddedilir, kesimden sonraki donmuş
tahmin / fiyat karşılaştırması kullanılmaz ve kesimden sonra yayımlanmış kanıt reddedilir.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from fi import is_akisi as I

from . import aday as A
from . import durum as DU
from . import veri as V

SURUM = "karar_kaydi_v3"
KARARLAR = ("guclu_aday", "dogrulama_gerekli", "arastirma_bekliyor", "pas", "elendi")
ASAMALAR = ("on_tarama", "derin")
OLASILIK_ANAHTARLARI = ("p", "olasilik", "yuzde", "ihtimal", "probability", "prob")
ESLESME = ("dogrudan", "baglam")
ILERIYE_DONUK_ESIK = 100
KANIT_TURLERI = ("istatistik", "model", "haber", "kadro", "taktik", "fikstur", "motivasyon", "ozel_market", "piyasa")
YONLER = ("destekler", "curutur", "baglam")
MODEL_TEMSILI = ("var", "yok", "kismen", "bilinmiyor")
ERISIM = ("tam_sayfa", "ozet", "veri")


class KararHatasi(ValueError):
    pass


def _zaman(x: str | None, yol: str) -> datetime | None:
    if x in (None, ""):
        return None
    try:
        z = datetime.fromisoformat(x if "T" in x else f"{x}T00:00:00+00:00")
    except ValueError as e:
        raise KararHatasi(f"{yol}: geçersiz zaman {x!r}") from e
    return z if z.tzinfo else z.replace(tzinfo=timezone.utc)


def _bulten_secenegi(klasor: Path, kod: int, market: str, secenek: str, ozel_deger=None) -> dict:
    ham = V._json(klasor / "mac_oncesi.json")
    mac = next((m for m in ham.get("futbol", []) if m["kod"] == kod), None)
    if not mac:
        raise KararHatasi(f"{kod} {klasor.name} bülteninde yok")
    adaylar = [mk for mk in mac.get("marketler") or [] if mk.get("market_adi") == market
               and (ozel_deger is None or mk.get("ozel_deger") == ozel_deger)]
    if not adaylar:
        raise KararHatasi(f"{kod}: '{market}' marketi {klasor.name} bülteninde yok")
    if len(adaylar) > 1:
        raise KararHatasi(f"{kod}: '{market}' birden çok kez var; 'ozel_deger' belirtin "
                          f"({sorted({mk.get('ozel_deger') for mk in adaylar}, key=str)})")
    s = next((x for x in adaylar[0].get("secenekler") or [] if x.get("secenek_adi") == secenek), None)
    if not s:
        raise KararHatasi(f"{kod}: '{market}' içinde '{secenek}' seçeneği yok")
    return {"market_adi": market, "ozel_deger": adaylar[0].get("ozel_deger"), "secenek_adi": secenek,
            "oran": s.get("oran"), "oynanabilirlik": s.get("oynanabilirlik"),
            "market_durumu": adaylar[0].get("market_durumu"), "bulten": klasor.name,
            "cekim_utc": (ham.get("kaynak") or {}).get("cekim_utc")}


def _donmus(kod: int, kesim: datetime | None) -> dict | None:
    """Maçın (kesimden önceki) en son donmuş tahmini; SHA-256 doğrulanmış."""
    adaylar = [k for k in V.donmus_tahminler() if k["mac_id"] == f"nesine:{kod}"
               and (kesim is None or datetime.fromisoformat(k["dondurma_utc"]) <= kesim)]
    if not adaylar:
        d = V.donmus_bul(kod)                         # test/uyumluluk: kayıt listesi boşsa doğrudan arama
        if d and kesim and datetime.fromisoformat(d["dondurma_utc"]) > kesim:
            return None
        return d
    son = sorted(adaylar, key=lambda k: k["dondurma_utc"])[-1]
    try:
        d = I.donmus_oku(Path(son["yol"]))
    except (ValueError, FileNotFoundError) as e:
        return {"hata": str(e), **son}
    return d


def _model_olasiligi(kod: int, bulten: str, market: str, secenek: str, kesim: datetime | None) -> dict:
    d = _donmus(kod, kesim)
    if not d or d.get("hata"):
        return {"durum": "hesaplanamaz", "neden": "donmuş bağımsız tahmin yok" if not d else f"donmuş tahmin bozuk: {d['hata']}"}
    yol = V.OUTPUT / bulten / f"fiyat_karsilastirma_{kod}.json"
    if not yol.exists():
        return {"durum": "hesaplanamaz", "neden": f"{bulten} bülteniyle dondurma-sonrası fiyat karşılaştırması yok"}
    fk = V._json(yol)
    if fk.get("donmus_sha256") != d["sha256"]:
        return {"durum": "hesaplanamaz", "neden": "karşılaştırma bu donmuş tahmine ait değil"}
    kz = datetime.fromisoformat(fk["karsilastirma_utc"])
    if kz <= datetime.fromisoformat(d["dondurma_utc"]):
        return {"durum": "hesaplanamaz", "neden": "karşılaştırma dondurmadan önce (MK-1 ihlali)"}
    if kesim and kz > kesim:
        return {"durum": "hesaplanamaz", "neden": "karşılaştırma kesimden sonra (geçmiş test sızıntısı)"}
    satir = next((r for r in fk.get("satirlar", []) if r.get("market_adi") == market and r.get("secenek_adi") == secenek
                  and r.get("model_marketi") and r.get("bagimsiz_olasilik") is not None), None)
    if not satir:
        return {"durum": "hesaplanamaz", "neden": "bu market/seçenek kalibre model marketiyle eşlenmiyor"}
    t = d.get("tahmin") or {}
    kap, _ = I.kapsam_yukle()
    if kesim and not (kap.get("uretim_utc") and datetime.fromisoformat(kap["uretim_utc"]) <= kesim):
        return {"durum": "hesaplanamaz", "neden": "model kapsamı kesimden sonra üretilmiş; kesim anındaki kalibrasyon kapsamı yok"}
    mod = (kap.get("modeller") or {}).get(t.get("model_adi")) or {}
    kal = (mod.get("marketler") or {}).get(satir["model_marketi"]) or {}
    if kal and not kal.get("kapsamda"):
        return {"durum": "hesaplanamaz", "neden": f"{satir['model_marketi']} kalibrasyon kapsamı dışında"}
    return {"durum": "var", "deger": satir["bagimsiz_olasilik"], "model_marketi": satir["model_marketi"],
            "kesinlik": satir.get("kesinlik"), "donmus_sha256": d["sha256"], "dondurma_utc": d["dondurma_utc"],
            "model": t.get("model_adi"), "veri_kesimi": t.get("veri_kesimi"),
            "parametre_penceresi": t.get("e3_duzeltmesi"),
            "kalibrasyon": {"kapsamda": kal.get("kapsamda"), "nedenler": kal.get("nedenler"),
                            "degerlendirme_ligleri": mod.get("degerlendirme_ligleri"),
                            "tur": "geçmiş veri (backtest) kalibrasyonu; ileriye dönük doğrulama değil"}}


def _ileriye_donuk(kesim: datetime | None = None) -> dict:
    """İleriye dönük puanlanmış tahmin sayısı. Kesim varsa yalnızca kesimden en az 3 saat önce başlamış (sonucu kesin)
    maçlar sayılır; bugünkü sonuçlar geçmişte biliniyormuş gibi kullanılmaz."""
    a = V.arsiv()
    if kesim:
        a = [r for r in a if r.get("baslama_tr") and datetime.fromisoformat(r["baslama_tr"]) <= kesim - A.SONUC_PAYI]
    return {"puanli_tahmin": sum(1 for r in a if r.get("puan")), "esik": ILERIYE_DONUK_ESIK}


def _olay_dogrula(o: dict, yol: str) -> dict:
    for k in o:
        if k.casefold() in OLASILIK_ANAHTARLARI:
            raise KararHatasi(f"{yol}: '{k}' alanı yasak — geçmiş sıklık olasılık değildir; 'sayi' ve 'n' kullanın")
    for k in ("olay", "sayi", "n", "kaynak", "kosul_eslesmesi"):
        if o.get(k) in (None, ""):
            raise KararHatasi(f"{yol}: '{k}' zorunlu")
    if not (isinstance(o["sayi"], int) and isinstance(o["n"], int) and 0 <= o["sayi"] <= o["n"] and o["n"] > 0):
        raise KararHatasi(f"{yol}: sayi/n tamsayı ve 0 ≤ sayi ≤ n > 0 olmalı")
    if o["kosul_eslesmesi"] not in ESLESME:
        raise KararHatasi(f"{yol}: kosul_eslesmesi ∈ {ESLESME} (olay market koşulunu doğrudan mı ölçüyor, bağlam mı)")
    return {"olay": o["olay"], "sayi": o["sayi"], "n": o["n"], "kaynak": o["kaynak"],
            "kosul_eslesmesi": o["kosul_eslesmesi"], "not": o.get("not"), "olasilik_degildir": True}


def _secim_anahtari(market: str, secenek: str) -> str:
    return f"{market}|{secenek}"


def _kanit_dogrula(x: dict, yol: str, kod: int, secim_anahtarlari, kesim: datetime | None) -> dict:
    """secim_anahtarlari: {seçim anahtarı: geçerli koşul id kümesi (None = ayrıştırılamadı)}."""
    for alan in ("id", "tur", "ozet", "kaynak"):
        if x.get(alan) in (None, ""):
            raise KararHatasi(f"{yol}: '{alan}' zorunlu")
    for k in x:
        if k.casefold() in OLASILIK_ANAHTARLARI:
            raise KararHatasi(f"{yol}: '{k}' alanı yasak — kanıt olasılık taşımaz")
    if x["tur"] not in KANIT_TURLERI:
        raise KararHatasi(f"{yol}: tur ∈ {KANIT_TURLERI}")
    mt = x.get("model_temsili", "bilinmiyor")
    if mt not in MODEL_TEMSILI:
        raise KararHatasi(f"{yol}: model_temsili ∈ {MODEL_TEMSILI}")
    er = x.get("erisim")
    if er is not None and er not in ERISIM:
        raise KararHatasi(f"{yol}: erisim ∈ {ERISIM} (tam sayfa / arama özeti / veri)")
    yayin = _zaman(x.get("yayin_utc"), f"{yol}.yayin_utc")
    if kesim and yayin and yayin > kesim:
        raise KararHatasi(f"{yol}: kanıt kesimden sonra yayımlanmış ({x['yayin_utc']}) — geçmiş test sızıntısı")
    if kesim and x["tur"] in ("haber", "kadro", "taktik", "motivasyon") and not yayin:
        raise KararHatasi(f"{yol}: geçmiş testte haber türü kanıtın yayin_utc'si zorunlu")
    if x["tur"] == "model":
        d = _donmus(kod, kesim)
        if not d or d.get("hata") or x.get("donmus_sha256") != d.get("sha256"):
            raise KararHatasi(f"{yol}: model kanıtı maçın (kesimden önceki) donmuş tahmin SHA-256'sına bağlanmalı")
    if x.get("haber_kaydi") and not (V.OUTPUT / "arastirma" / "genis_pilot" / x["haber_kaydi"]).is_dir():
        raise KararHatasi(f"{yol}: haber kaydı {x['haber_kaydi']} yok (önce `haber-kaydet`)")
    iliskiler = []
    for j, r in enumerate(x.get("iliskiler") or []):
        ry = f"{yol}.iliskiler[{j}]"
        anahtar = _secim_anahtari(r.get("market", ""), r.get("secenek", ""))
        if anahtar not in secim_anahtarlari:
            raise KararHatasi(f"{ry}: '{anahtar}' bu kararın seçimleri arasında yok")
        if r.get("yon") not in YONLER:
            raise KararHatasi(f"{ry}: yon ∈ {YONLER}")
        if not r.get("kosul"):
            raise KararHatasi(f"{ry}: 'kosul' zorunlu (kanıt marketin hangi gerçekleşme koşuluna dokunuyor)")
        if x["tur"] == "piyasa" and r["yon"] != "baglam":
            raise KararHatasi(f"{ry}: piyasa kanıtı (oran/olasılık) yalnızca 'baglam' olabilir; olasılık kanıtı değildir")
        kid = r.get("kosul_id")
        gecerli = secim_anahtarlari[anahtar]
        if kid is not None and (gecerli is None or kid not in gecerli):
            raise KararHatasi(f"{ry}: kosul_id '{kid}' bu seçimin koşulları arasında yok ({sorted(gecerli or [])})")
        iliskiler.append({"secim": anahtar, "yon": r["yon"], "kosul": r["kosul"], "kosul_id": kid})
    if x.get("maddi") is not None and not isinstance(x["maddi"], bool):
        raise KararHatasi(f"{yol}: 'maddi' true/false olmalı")
    md = x.get("maddilik")
    if md is not None:
        if not isinstance(md, dict) or md.get("kosul_etkisi") not in DU.KOSUL_ETKISI \
                or md.get("kaynak_dogrulama") not in DU.KAYNAK_DOGRULAMA \
                or md.get("oyuncu_rolu", "bilinmiyor") not in DU.OYUNCU_ROLU:
            raise KararHatasi(f"{yol}: maddilik = {{kosul_etkisi ∈ {DU.KOSUL_ETKISI}, kaynak_dogrulama ∈ "
                              f"{DU.KAYNAK_DOGRULAMA}, oyuncu_rolu ∈ {DU.OYUNCU_ROLU} (kadro kanıtında)}}")
    if x.get("maddi") is True and md is None:
        raise KararHatasi(f"{yol}: 'maddi: true' tek başına kabul edilmez; maddilik ölçütleri (kosul_etkisi, "
                          "kaynak_dogrulama, oyuncu_rolu) verilmeli — maddilik komutça belirlenir")
    zincir = (x.get("ilk_kaynak") or x["kaynak"]).strip().casefold()
    return {"id": x["id"], "tur": x["tur"], "ozet": x["ozet"], "kaynak": x["kaynak"], "ilk_kaynak": x.get("ilk_kaynak"),
            "zincir": zincir, "zincir_kaynagi": "ilk_kaynak" if x.get("ilk_kaynak") else "kaynak (ilk kaynak bilinmiyor)",
            "erisim": er, "yayin_utc": x.get("yayin_utc"), "olay_utc": x.get("olay_utc"), "model_temsili": mt,
            "haber_kaydi": x.get("haber_kaydi"), "donmus_sha256": x.get("donmus_sha256"),
            "maddilik_girdisi": md, "maddi_beyan": x.get("maddi"), "iliskiler": iliskiler}


def kanit_ozeti(kanitlar: list[dict], secim: str, model_var: bool) -> dict:
    """Bir seçim için bağımsız zincirler: aynı zincirdeki kanıtlar tek sayılır; modelde temsil edilen kanıt, model
    olasılığı olan seçimde ayrı destek sayılmaz. Sayılar ağırlık ya da puan değildir."""
    yonlu: dict = {y: {} for y in YONLER}
    cift, model_disi_curuten = [], []
    for k in kanitlar:
        for r in k["iliskiler"]:
            if r["secim"] != secim:
                continue
            if model_var and k["model_temsili"] == "var" and k["tur"] != "model" and r["yon"] == "destekler":
                cift.append(k["id"])
                continue
            yonlu[r["yon"]].setdefault(k["zincir"], []).append(k["id"])
            if r["yon"] == "curutur" and k["model_temsili"] == "yok":
                model_disi_curuten.append(k["id"])
    return {"destekleyen_zincir": len(yonlu["destekler"]), "curuten_zincir": len(yonlu["curutur"]),
            "baglam_zincir": len(yonlu["baglam"]),
            "zincirler": {y: [{"zincir": z, "kanitlar": ids} for z, ids in v.items()] for y, v in yonlu.items()},
            "tekrar_eden": {y: [z for z, ids in v.items() if len(ids) > 1] for y, v in yonlu.items()},
            "modelde_zaten_temsil": cift, "model_disi_curuten": model_disi_curuten,
            "kanit_baglantisi_yok": not any(yonlu.values()),
            "not": "zincir sayısı ağırlık ya da puan değildir; tekrar eden haber tek zincirdir"}


def _aday_referansi(gun: str, ad: str | None, kesim: datetime | None) -> dict | None:
    """Belirtilen ya da (yoksa) günün en son aday kaydı; SHA-256 doğrulanır. Kesim varsa kesimden sonraki kayıt alınmaz."""
    if ad:
        k = A.degismez_oku(A.KARAR_KOK / ad)
        return {"dosya": ad, "sha256": k["sha256"], "otomatik": False, "_kayit": k}
    kayit = A.KARAR_KOK / "kayit.jsonl"
    if not kayit.exists():
        return None
    satirlar = [json.loads(x) for x in kayit.read_text(encoding="utf-8").splitlines() if x.strip()]
    uygun = [x for x in satirlar if x.get("gun") == gun and x.get("tur", "").startswith("aday_kaydi")
             and (kesim is None or datetime.fromisoformat(x["olusturma_utc"]) <= kesim)]
    if not uygun:
        return None
    son = sorted(uygun, key=lambda x: x["olusturma_utc"])[-1]
    k = A.degismez_oku(A.KARAR_KOK / son["dosya"])
    return {"dosya": son["dosya"], "sha256": k["sha256"], "otomatik": True, "_kayit": k}


def _simdi() -> datetime:
    return datetime.now(timezone.utc)


HIPOTEZ_DURUMLARI = ("dogrulandi", "zayifladi", "curudu")


def _kadro_kontrolu(k: dict, yol: str, baslama: datetime, simdi: datetime, kadro_ids: list[str]) -> dict | None:
    """Kesin kadro beyanı: resmî kaynak + yayın zamanı (başlamadan önce) + kadroya dayalı HER kanıt için hipotez durumu."""
    kk = k.get("kadro_kontrolu")
    if k.get("kadro_durumu") != "kesin_dogrulandi" or (not kadro_ids and not kk):
        return None                                       # kadroya dayalı hipotez yoksa yeniden değerlendirme gerekmez
    if not isinstance(kk, dict) or not kk.get("kaynak") or not kk.get("yayin_utc"):
        raise KararHatasi(f"{yol}: kesin_dogrulandi için kadro_kontrolu {{kaynak, yayin_utc, hipotezler}} zorunlu")
    y = datetime.fromisoformat(kk["yayin_utc"])
    if y >= baslama or y > simdi:
        raise KararHatasi(f"{yol}: kadro yayını ({kk['yayin_utc']}) başlamadan ve karar zamanından önce olmalı")
    hz = {h.get("kanit"): h for h in kk.get("hipotezler") or []}
    eksik = [i for i in kadro_ids if i not in hz]
    if eksik:
        raise KararHatasi(f"{yol}: kesin kadroya göre yeniden değerlendirilmemiş kadro kanıtı: {eksik}")
    if any(h.get("durum") not in HIPOTEZ_DURUMLARI for h in hz.values()):
        raise KararHatasi(f"{yol}: hipotez durumu ∈ {HIPOTEZ_DURUMLARI}")
    return kk


def karar_kaydi(girdi: dict, simdi: datetime | None = None) -> dict:
    simdi = simdi or _simdi()
    gun = girdi.get("gun")
    if not gun or not isinstance(girdi.get("kararlar"), list) or not girdi["kararlar"]:
        raise KararHatasi("girdi: 'gun' ve boş olmayan 'kararlar' listesi zorunlu")
    kesim = _zaman(girdi.get("kesim_utc"), "kesim_utc")
    ref = _aday_referansi(gun, girdi.get("aday_kaydi"), kesim)
    aday_kriterleri = {m["kod"]: m.get("kriterler") or {} for m in ((ref or {}).pop("_kayit", None) or {}).get("maclar", [])}
    ileri = _ileriye_donuk(kesim)
    cikti = []
    for i, k in enumerate(girdi["kararlar"]):
        yol = f"kararlar[{i}]"
        for alan in ("kod", "karar", "asama", "gerekce"):
            if k.get(alan) in (None, ""):
                raise KararHatasi(f"{yol}: '{alan}' zorunlu")
        if k["karar"] not in KARARLAR:
            raise KararHatasi(f"{yol}: karar ∈ {KARARLAR}")
        if k["asama"] not in ASAMALAR:
            raise KararHatasi(f"{yol}: asama ∈ {ASAMALAR}")
        if k["karar"] in ("guclu_aday", "dogrulama_gerekli") and not k.get("karsit_kanit"):
            raise KararHatasi(f"{yol}: '{k['karar']}' için karşıt kanıt zorunlu (ilke 8)")
        kod = int(k["kod"])
        m, _ = V.mac_bul(kod)
        if not m:
            raise KararHatasi(f"{yol}: {kod} bültenlerde yok")
        kadro = k.get("kadro_durumu", "bilinmiyor")
        if kadro not in DU.KADRO_DURUMLARI:
            raise KararHatasi(f"{yol}: kadro_durumu ∈ {DU.KADRO_DURUMLARI}")
        bekleyen = k.get("bekleyen_veri") or []
        if not all(isinstance(b, dict) and b.get("veri") and isinstance(b.get("kritik", False), bool) for b in bekleyen):
            raise KararHatasi(f"{yol}: bekleyen_veri = [{{'veri': '…', 'kritik': true/false}}]")
        secim_girdileri = k.get("secimler") or []
        baslama = datetime.fromisoformat(m["baslama_tr"])
        if secim_girdileri and not kesim and simdi >= baslama:
            raise KararHatasi(f"{yol}: maç başlamış ({m['baslama_tr']}); maç öncesi seçim kaydı üretilmez")
        kosul_haritasi = {}
        for s in secim_girdileri:
            kl = DU.kosullar(s.get("market", ""), s.get("secenek", ""))
            kosul_haritasi[_secim_anahtari(s.get("market", ""), s.get("secenek", ""))] = \
                None if kl is None else {c["id"] for c in kl}
        anahtarlar = kosul_haritasi
        kanitlar = [_kanit_dogrula(x, f"{yol}.kanitlar[{n}]", kod, anahtarlar, kesim)
                    for n, x in enumerate(k.get("kanitlar") or [])]
        idler = [x["id"] for x in kanitlar]
        if len(idler) != len(set(idler)):
            raise KararHatasi(f"{yol}: kanıt id'leri benzersiz olmalı")
        kadro_kanit_ids = sorted({x["id"] for x in kanitlar if x["tur"] == "kadro"
                                  and any(r["yon"] == "destekler" for r in x["iliskiler"])})
        kk_beyan = _kadro_kontrolu(k, yol, baslama, simdi, kadro_kanit_ids)
        secimler = []
        for j, s in enumerate(secim_girdileri):
            sy = f"{yol}.secimler[{j}]"
            for alan in ("market", "secenek", "bulten"):
                if not s.get(alan):
                    raise KararHatasi(f"{sy}: '{alan}' zorunlu")
            klasor = V.OUTPUT / s["bulten"]
            if not (klasor / "mac_oncesi.json").exists():
                raise KararHatasi(f"{sy}: bülten {s['bulten']} yok")
            b = _bulten_secenegi(klasor, kod, s["market"], s["secenek"], s.get("ozel_deger"))
            if kesim and (not b["cekim_utc"] or datetime.fromisoformat(b["cekim_utc"]) > kesim):
                raise KararHatasi(f"{sy}: bülten {s['bulten']} kesimden sonra çekilmiş — geçmiş test sızıntısı")
            if s.get("oran") is not None and abs(float(s["oran"]) - float(b["oran"] or 0)) > 1e-9:
                raise KararHatasi(f"{sy}: yazılan oran {s['oran']} bültendeki {b['oran']} ile uyuşmuyor")
            for kk in s:
                if kk.casefold() in OLASILIK_ANAHTARLARI or kk in ("bagimsiz_olasilik", "beklenen_deger"):
                    raise KararHatasi(f"{sy}: '{kk}' girdiden alınmaz; bağımsız olasılık yalnızca donmuş tahminden gelir")
            bas = round(1 / b["oran"], 4) if b["oran"] else None
            mo = _model_olasiligi(kod, s["bulten"], s["market"], s["secenek"], kesim)
            anahtar = _secim_anahtari(s["market"], s["secenek"])
            ko = kanit_ozeti(kanitlar, anahtar, mo["durum"] == "var")
            fiyat = {"basabas_esigi": bas, "basabas_etiketi": "1/oran — başabaş eşiği; olasılık değildir, Nesine adil oran sunmaz",
                     "oynanabilir": b["oynanabilirlik"] == "oynanabilir", "dogrulanmis_avantaj": False}
            if mo["durum"] == "var" and bas is not None:
                fark = round(mo["deger"] - bas, 4)
                durum = "dogrulanmamis_model_fiyat_farki" if fark > 0 else "fiyat_modelin_ustunde_degil"
                if ko["model_disi_curuten"]:
                    durum = "model_guncel_degil"
                fiyat.update({"model_basabas_farki": fark, "durum": durum,
                              "neden": (f"ileriye dönük puanlı tahmin {ileri['puanli_tahmin']}/{ileri['esik']}; kalibrasyon "
                                        "geçmiş veriye dayalı; model haber/kadro bilgisini içermez"
                                        + (f"; modelde olmayan çürütücü kanıt: {ko['model_disi_curuten']}"
                                           if ko["model_disi_curuten"] else ""))})
            else:
                fiyat.update({"durum": "hesaplanamaz", "neden": mo.get("neden") or "oran yok"})
            kl = DU.kosullar(s["market"], s["secenek"])
            kd = DU.kosul_denetimi(kl, kanitlar, anahtar)
            curutenler = [x for x in kanitlar if any(r["secim"] == anahtar and r["yon"] == "curutur" for r in x["iliskiler"])]
            maddilikler = {x["id"]: DU.maddilik({**x, "maddilik": x.get("maddilik_girdisi")}) for x in curutenler}
            maddi = [i for i, v in maddilikler.items() if v["sinif"] == "maddi"]
            dog_kritik = [i for i, v in maddilikler.items() if v["sinif"] == "dogrulanmamis_kritik"]
            secim_kaydi = {**b, "anahtar": anahtar, "basabas": fiyat, "bagimsiz_olasilik": mo}
            gv = DU.guvenlik(secim_kaydi, kanitlar, aday_kriterleri.get(kod) if ref else None, kadro, m["baslama_tr"])
            sk = s.get("karar") or k["karar"]                    # seçim bazında karar (yoksa maç kararı)
            if sk not in KARARLAR:
                raise KararHatasi(f"{sy}: karar {sk} geçersiz")
            if sk in ("guclu_aday", "dogrulama_gerekli") and k["karar"] not in ("guclu_aday", "dogrulama_gerekli"):
                raise KararHatasi(f"{sy}: seçim kararı maç kararından güçlü olamaz ({sk} > {k['karar']})")
            # Kadro kapısı (01.12 Bayern–Hertha dersi): seçimi destekleyen kadro kanıtı varsa ve kesin ilk 11
            # doğrulanmamışsa seçim 'güçlü aday' olamaz → en fazla 'dogrulama_gerekli' (nihai değil).
            kadro_destek = [x["id"] for x in kanitlar if x["tur"] == "kadro"
                            and any(r["secim"] == anahtar and r["yon"] == "destekler" for r in x["iliskiler"])]
            kadro_kapisi = None
            if kadro_destek:
                istenen = sk
                sira = {"guclu_aday": 3, "dogrulama_gerekli": 2, "arastirma_bekliyor": 1}
                def sinirla(ust):
                    return ust if sira.get(sk, 0) > sira[ust] else sk
                if kadro != "kesin_dogrulandi":
                    durum = "kesin_ilk11_bekleniyor"
                    sk = sinirla("dogrulama_gerekli")
                    hip = None
                else:
                    hip = {i: kk_beyan["hipotezler"] and next(h for h in kk_beyan["hipotezler"] if h["kanit"] == i)
                           for i in kadro_destek}
                    dur = {i: h["durum"] for i, h in hip.items()}
                    if "curudu" in dur.values():
                        durum = "hipotez_curudu"          # eksik sanılan oyuncu oynuyor: eski gerekçe korunmaz
                        sk = sinirla("arastirma_bekliyor")
                    elif "zayifladi" in dur.values():
                        durum = "hipotez_zayifladi"
                        sk = sinirla("dogrulama_gerekli")
                    else:
                        durum = "hipotezler_dogrulandi"   # otomatik terfi YOK: karar araştırmacının yeni tur beyanıdır
                kadro_kapisi = {"durum": durum, "kadro_durumu": kadro, "kadro_kanitlari": kadro_destek,
                                "istenen_karar": istenen, "kayitli_karar": sk, "hipotezler": hip,
                                "kadro_kaynagi": (kk_beyan or {}).get("kaynak"),
                                "kadro_yayin_utc": (kk_beyan or {}).get("yayin_utc"),
                                "kanit_yayin_utc": {x["id"]: x.get("yayin_utc") for x in kanitlar if x["id"] in kadro_destek},
                                "gerekce": k["gerekce"], "karar_utc": simdi.isoformat(timespec="seconds"),
                                "fiyat": {"oran": b["oran"], "cekim_utc": b["cekim_utc"], "bulten": s["bulten"]}}
            ds = DU.durumlar(sk, kd, maddi, bekleyen, gv, fiyat, dog_kritik)
            secimler.append({**b, "karar": sk, "kadro_kapisi": kadro_kapisi, "anahtar": anahtar, "basabas": fiyat, "bagimsiz_olasilik": mo,
                             "kosul_denetimi": kd, "guvenlik": gv, "durumlar": ds, "maddilik": maddilikler,
                             "olay_sayilari": [_olay_dogrula(o, f"{sy}.olay_sayilari[{n}]")
                                               for n, o in enumerate(s.get("olay_sayilari") or [])],
                             "kanit_ozeti": ko, "lehte": s.get("lehte") or [], "aleyhte": s.get("aleyhte") or [],
                             "sonuc": None})                     # Faz 5: maç sonrası YENİ kayıtla doldurulur
        bagsiz = [x["id"] for x in kanitlar if not x["iliskiler"]]
        cikti.append({"kod": kod, "karsilasma": m.get("karsilasma"), "lig": m.get("lig"),
                      "baslama_tr": m.get("baslama_tr"), "karar": k["karar"], "asama": k["asama"],
                      "gerekce": k["gerekce"], "karsit_kanit": k.get("karsit_kanit"),
                      "eksik_kanit": k.get("eksik_kanit") or [], "kaynaklar": k.get("kaynaklar") or [],
                      "kadro_durumu": kadro, "bekleyen_veri": bekleyen,
                      "kanitlar": kanitlar, "iliskisiz_kanitlar": bagsiz, "secimler": secimler})
    return {"surum": SURUM, "gun": gun, "olusturma_utc": simdi.isoformat(timespec="seconds"),
            "kesim_utc": kesim.isoformat(timespec="seconds") if kesim else None, "gecmis_test": kesim is not None,
            "aday_kaydi": ref, "tur": girdi.get("tur"), "ileriye_donuk": ileri, "kararlar": cikti,
            "ilke": "başabaş ≠ olasılık; pozitif fark ≠ avantaj; olay sayısı ≠ olasılık; tekrar eden kanıt tek zincir; "
                    "kupon değildir"}


def kaydet(girdi_yolu: str | Path) -> dict:
    g = json.loads(Path(girdi_yolu).read_text(encoding="utf-8"))
    k = karar_kaydi(g)
    return {**A.degismez_yaz(k, "karar_test" if k["gecmis_test"] else "karar"), "kayit": k}
