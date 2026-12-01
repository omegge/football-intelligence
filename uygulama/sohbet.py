"""Football Intelligence — Claude Code sohbet komutları.

Claude, kullanıcının Türkçe isteğine göre bu komutları çalıştırır ve çıktıyı (Markdown) sohbette sunar.
Yeni model ya da çekici yoktur: mevcut Nesine çekicisi, E2/E3 modelleri, dondurma, fiyat eşdeğerliği, haber katmanı
ve arşiv olduğu gibi çağrılır.

Proje kökünden:  PYTHONPATH=lib python3 -m uygulama.sohbet <komut> [seçenekler]

  bulten      [--gun YYYY-AA-GG] [--zorla]          Nesine bültenini çek (o TR günü 00:00–23:59) ve özetle
  maclar      [--gun] [--lig METIN] [--ara METIN] [--hepsi]   son başarılı bültenden oransız maç listesi
  tara        [--gun] [--min-oran X] [--maks-oran Y] [--market METIN] [--lig METIN] [--sinir 60]
                                                     keşif taraması; fiyat aralığı YALNIZCA kullanıcı isterse (oran
                                                     tarafsızlığı: oran eleme ölçütü değildir)
  mac         KOD|METIN                             maç dosyası: hazırlık, son 10 maç, bağımsız güç, araştırma durumu
  dondur      KOD                                   bağımsız olasılığı hesapla ve SHA-256 ile dondur
  karsilastir KOD [--zorla-cekim]                   dondurmadan SONRA güncel Nesine fiyatlarıyla karşılaştır
  marketler   KOD                                   maçın bütün Nesine marketleri (dondurmadan önce oransız)
  surpriz     KOD                                   sürpriz bağlamı: bağımsız favori, tarihsel taban oranları, pilot bulguları
  haber-kaydet DOSYA.json                           sohbette yapılan araştırmayı haber katmanına kaydet (doğrulama seviyeleriyle)
  surpriz-tara [--gun-sayisi 7]                  bitmiş maçlarda beklenmedik sonuç adayları (maç sonrası)
  surpriz-kaydet DOSYA.json                      inceleme kaydı (zaman sınıfı denetimli; değiştirilemez)
  surpriz-hafiza                                 tekrarlanan mekanizmalar (gözlem; kural değil)
  couk-oneri  [--gun]                             co.uk fikstür hizalaması → onay bekleyen eşleme önerileri
  couk-dogrula --oneri DOSYA                      öneri başına onay öncesi 6 denetim (onaylamaz)
  couk-onay   --oneri DOSYA --lig "LİG"           (yalnızca kullanıcı onayıyla) co.uk lig+takım eşlemesini onaylar
  aday        [--gun] [--kod KOD] [--kesim ISO]     bütün günlük bültenin oransız kriter kaydı (puan yok; değiştirilemez dosya)
  karar-kaydet DOSYA.json                           araştırma kararlarını + kanıt ilişkilerini doğrula, değiştirilemez kayda yaz
  fotmob-lig  [--gun]                               bültendeki ligleri FotMob ligleriyle hizala (kanıtlı; model kapısını açmaz)
  fotmob      KOD [--n 10]                          maç bazında devre/xG/korner/kart sayımları + kadro (FotMob, değiştirilemez kayıt)
  degerlendirme [--gun] [--test]                    günün kayıtlarından otomatik değerlendirme tablosu (yeni olasılık üretmez)
  performans                                        donmuş tahmin arşivi ve puanlama
  hafiza      [--guncelle]                           araştırma hafızası: çıkarım, sonuçlar, manifest (silme yok)
  temizle     [--uygula]                             bülten saklama planı; --uygula yalnızca kullanıcı açıkça isterse
  hafiza-dali hazirla|geri                          oturumlar arası hafıza: yerel özel veri dalına commit (push yok) /
                                                     origin'deki daldan üzerine yazmadan geri yükleme

MK-1: Oranlar yalnızca `tara`, `marketler` (dondurmadan sonra) ve `karsilastir` çıktısında görünür; hiçbiri modele girmez.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fi import is_akisi as I

from . import islemler as IS
from . import veri as V

EN_AZ_CEKIM_ARALIGI_DK = 10
GUNCEL_FIYAT_DK = 60          # karşılaştırma bundan eski fiyatla yapılmaz; yeni bülten çekilir
YENIDEN_DENEME_BEKLEME = (15, 45)      # yalnızca BAGLANTI hatasında; engelde hiç denenmez
DENENEBILIR = {"BAGLANTI"}


def _yaz(s: str = ""):
    print(s)


def _tr(iso: str | None) -> str:
    return datetime.fromisoformat(iso).astimezone(I.TR).strftime("%d.%m %H:%M") if iso else "—"


def _yuzde(p) -> str:
    return f"%{100 * p:.1f}".replace(".", ",") if isinstance(p, (int, float)) else str(p)


def _gun(g: str | None) -> str:
    return g or V.simdi_tr().date().isoformat()


def _bulten_ham(klasor: Path) -> dict:
    return json.loads((klasor / "mac_oncesi.json").read_text(encoding="utf-8"))


def _bulten_sec(gun: str) -> Path | None:
    """O günü tam kapsayan en yeni başarılı bülten."""
    return next((b for b in V.bultenler() if gun in V.bulten_gunleri(b)), None)


def _yas_dk(klasor: Path) -> float:
    k = (_bulten_ham(klasor).get("kaynak") or {}).get("cekim_utc")
    return (datetime.now(timezone.utc) - datetime.fromisoformat(k)).total_seconds() / 60 if k else 1e9


# ------------------------------------------------------------------------------------------------ bülten
def bulten(gun: str | None, zorla: bool = False) -> int:
    gun = _gun(gun)
    son = _bulten_sec(gun)
    if son and not zorla and _yas_dk(son) < EN_AZ_CEKIM_ARALIGI_DK:
        _yaz(f"> Son başarılı {gun} bülteni {_yas_dk(son):.0f} dakika önce çekildi ({son.name}); Nesine'ye yeni istek "
             f"gönderilmedi (en az {EN_AZ_CEKIM_ARALIGI_DK} dk aralık). Yine de yenilemek için `--zorla`.\n")
        return _bulten_ozeti(son, gun)
    denemeler = []
    for i in range(len(YENIDEN_DENEME_BEKLEME) + 1):
        try:
            r = IS.bulten_cek(gun)
            denemeler.append(f"deneme {i + 1}: başarılı")
            break
        except IS.BultenHatasi as e:
            denemeler.append(f"deneme {i + 1}: {', '.join(e.kodlar) or 'hata'}")
            if set(e.kodlar) - DENENEBILIR or not e.kodlar or i == len(YENIDEN_DENEME_BEKLEME):
                _yaz(f"**Bülten çekilemedi.** {'; '.join(denemeler)}.")
                if "ERISIM_ENGELI" in e.kodlar:
                    _yaz("Nesine erişimi engelledi. Engel aşılmaya çalışılmadı, yeniden denenmedi (proje kuralı 1).")
                _yaz(f"Ayrıntı: {e}")
                return 2
            time.sleep(YENIDEN_DENEME_BEKLEME[i])
    _yaz(f"Çekim: {'; '.join(denemeler)}.")
    return _bulten_ozeti(V.OUTPUT / r["klasor"], gun)


def _bulten_ozeti(klasor: Path, gun: str) -> int:
    b = _bulten_ham(klasor)
    k = b.get("kaynak") or {}
    dog = json.loads((klasor / "dogrulama.json").read_text(encoding="utf-8")) if (klasor / "dogrulama.json").exists() else {}
    maclar = [m for m in b.get("futbol", []) if m.get("baslama_tr")]
    gunun = V.gunun_maclari(klasor, gun)
    kod_gun = {m["kod"] for m in gunun}
    ms = [m for m in maclar if m["kod"] in kod_gun]
    market = sum(len(m.get("marketler") or []) for m in ms)
    secenek = sum(len(mk.get("secenekler") or []) for m in ms for mk in m.get("marketler") or [])
    oyn = sum(1 for m in ms for mk in m.get("marketler") or [] for s in mk.get("secenekler") or []
              if s.get("oynanabilirlik") == "oynanabilir")
    ozel = sum(1 for m in ms for mk in m.get("marketler") or [] if mk.get("maca_ozel"))
    _yaz(f"## Nesine bülteni — {gun} (Türkiye saati, yalnızca 00:00–23:59)")
    _yaz(f"- Klasör `{klasor.name}` · çekim {k.get('cekim_tr', '—')} ({_yas_dk(klasor):.0f} dk önce) · durum **{dog.get('durum', '—')}** "
         f"· ham SHA-256 `{(k.get('sha256') or '')[:12]}…`")
    _yaz(f"- **{len(ms)} maç · {market} market · {secenek} seçenek** (oynanabilir {oyn}; maça özel market {ozel})")
    disari = V.gun_disi_maclar(klasor, gun)
    if disari:
        _yaz(f"- Ertesi gün 00:00–03:00 arasındaki {disari} maç bu güne dahil edilmedi.")
    uyar = [x for x in dog.get("kayitlar", []) if x.get("seviye") in ("KRITIK", "UYARI")]
    for x in uyar[:6]:
        _yaz(f"- [{x['seviye']}] {x.get('kod')}: {x.get('mesaj', '')[:160]}")
    _yaz()
    _mac_tablosu(gunun, sinir=None, ozet_lig=True)
    return 0


def _mac_tablosu(maclar: list[dict], sinir: int | None = 60, ozet_lig: bool = False):
    donmus = {k["mac_id"] for k in V.donmus_tahminler()}
    simdi = datetime.now(timezone.utc)
    hz_onbellek: dict = {}
    if ozet_lig:
        ligler: dict = {}
        for m in maclar:
            ligler.setdefault(m["lig"] or "?", 0)
            ligler[m["lig"] or "?"] += 1
        _yaz("**Ligler:** " + " · ".join(f"{lig} ({n})" for lig, n in sorted(ligler.items(), key=lambda x: -x[1])[:25])
             + (" …" if len(ligler) > 25 else ""))
        _yaz()
    _yaz("| Saat (TR) | Kod | Lig | Maç | Bağımsız model |")
    _yaz("|---|---|---|---|---|")
    for m in maclar[:sinir] if sinir else maclar:
        if m["mac_id"] in donmus:
            d = "donmuş tahmin var"
        else:
            h = hz_onbellek.setdefault(m["mac_id"], V.hazirlik_ozeti(m))
            d = {"hazirlanabilir": f"hazırlanabilir ({'/'.join(h['modeller'])})",
                 "takim_onayi_gerekli": "takım adı onayı gerekli"}.get(h["durum"], "hesaplanamaz")
        if datetime.fromisoformat(m["baslama_tr"]) <= simdi:
            d += " · BAŞLADI"
        _yaz(f"| {_tr(m['baslama_tr'])} | {m['kod']} | {m['lig']} | {m['karsilasma']} | {d} |")
    if sinir and len(maclar) > sinir:
        _yaz(f"\n… {len(maclar) - sinir} maç daha (`--hepsi` ya da `--lig`/`--ara` ile süzün).")


def maclar(gun, lig, ara, hepsi) -> int:
    gun = _gun(gun)
    k = _bulten_sec(gun)
    if not k:
        _yaz(f"{gun} gününü tam kapsayan başarılı bülten yok. Önce `bulten --gun {gun}`.")
        return 1
    ms = V.gunun_maclari(k, gun)
    if lig:
        ms = [m for m in ms if lig.casefold() in (m["lig"] or "").casefold()]
    if ara:
        ms = [m for m in ms if ara.casefold() in (m["karsilasma"] or "").casefold()]
    _yaz(f"**{gun}** · bülten `{k.name}` ({_yas_dk(k):.0f} dk önce) · {len(ms)} maç\n")
    _mac_tablosu(ms, None if hepsi else 60)
    return 0


# ------------------------------------------------------------------------------------------------ keşif taraması
def tara(gun, min_oran, maks_oran, market, lig, sinir) -> int:
    gun = _gun(gun)
    k = _bulten_sec(gun)
    if not k:
        _yaz(f"{gun} için bülten yok. Önce `bulten --gun {gun}`.")
        return 1
    b = _bulten_ham(k)
    kodlar = {m["kod"] for m in V.gunun_maclari(k, gun)}
    simdi = datetime.now(timezone.utc)
    satir = []
    for m in b.get("futbol", []):
        if m["kod"] not in kodlar or datetime.fromisoformat(m["baslama_tr"]) <= simdi:
            continue
        if lig and lig.casefold() not in (m.get("lig") or "").casefold():
            continue
        for mk in m.get("marketler") or []:
            if market and market.casefold() not in (mk.get("market_adi") or "").casefold():
                continue
            for s in mk.get("secenekler") or []:
                o = s.get("oran")
                if s.get("oynanabilirlik") == "oynanabilir" and o and (min_oran or 0) <= o <= (maks_oran or 1e9):
                    satir.append((m, mk, s))
    maclar_: dict = {}
    for m, mk, s in satir:
        maclar_.setdefault(m["kod"], (m, []))[1].append((mk, s))
    aralik = (f"oran {min_oran or 1:g}–{maks_oran:g}" if maks_oran else f"oran ≥ {min_oran:g}") if (min_oran or maks_oran) \
        else "fiyat süzgeci yok"
    _yaz(f"## Bülten taraması — {gun} · {aralik}"
         + (f" · market “{market}”" if market else "") + (f" · lig “{lig}”" if lig else ""))
    _yaz(f"Bülten `{k.name}`, çekim {(b.get('kaynak') or {}).get('cekim_tr')} (**{_yas_dk(k):.0f} dk önce**; oranlar bu andaki "
         "fiyattır). Başlamış maçlar dışarıda.")
    _yaz("> Oran tarafsızlığı: oran bir eleme ölçütü değil, bilgi. Yüksek oran otomatik riskli, düşük oran otomatik güvenli "
         "değildir; olayın olasılığı ile fiyatın cazibesi ayrı değerlendirilir. Favori/sürpriz oranla belirlenmez (MK-1); her "
         "seçenek sportif kanıtla araştırılır. Sıralama saate göredir, orana göre değil.\n")
    _yaz(f"{len(satir)} seçenek, {len(maclar_)} maç.\n")
    _yaz("| Saat | Kod | Maç | Bağımsız model | Seçenek | Marketler / seçenekler |")
    _yaz("|---|---|---|---|---|---|")
    for kod, (m, lst) in sorted(maclar_.items(), key=lambda x: x[1][0]["baslama_tr"])[:sinir]:
        h = V.hazirlik_ozeti(V.oransiz_mac(m))
        d = {"hazirlanabilir": "hazırlanabilir", "takim_onayi_gerekli": "takım onayı gerekli"}.get(h["durum"], "hesaplanamaz")
        mks = {mk["market_adi"] for mk, _ in lst}
        ozel = sum(1 for mk in {id(mk): mk for mk, _ in lst}.values() if mk.get("maca_ozel"))
        ornek = (f"{len(mks)} market ({ozel} maça özel)" if not market else
                 "; ".join(f"{mk['market_adi']}: {s['secenek_adi']} {s['oran']:.2f}" for mk, s in lst[:6]))
        _yaz(f"| {_tr(m['baslama_tr'])} | {kod} | {m['karsilasma']} ({m['lig']}) | {d} | {len(lst)} | {ornek} |")
    if len(maclar_) > sinir:
        _yaz(f"\n… {len(maclar_) - sinir} maç daha.")
    return 0


# ------------------------------------------------------------------------------------------------ maç dosyası
def _mac_coz(ifade: str) -> tuple[dict, Path | None]:
    if ifade.isdigit():
        m, k = V.mac_bul(int(ifade))
        if m:
            return m, k
        raise SystemExit(f"Nesine {ifade} bültenlerde yok.")
    for k in V.bultenler():
        bul = [m for m in V.bulten_maclari(k) if ifade.casefold() in (m["karsilasma"] or "").casefold()]
        if len(bul) == 1:
            return bul[0], k
        if len(bul) > 1:
            raise SystemExit("Birden çok maç eşleşti: " + "; ".join(f"{m['kod']} {m['karsilasma']} {_tr(m['baslama_tr'])}"
                                                                     for m in bul[:10]))
    raise SystemExit(f"“{ifade}” bültenlerde bulunamadı.")


def _bagimsiz_guc(kaynak_lig: str, ad: str) -> str | None:
    """football-data.org anlık görüntüsünden sezon puan/maç ve gol farkı/maç (oransız, bağımsız)."""
    kod = V.FD_KODU.get(kaynak_lig)
    for k in V.guncel_klasorleri():
        y = k / f"{kod}.json"
        if y.exists():
            ms = [m for m in V._json(y) if m.get("durum") == "FINISHED" and ad in (m["ev"], m["dep"])]
            if not ms:
                return None
            p = gf = 0
            for m in ms:
                a, b = (m["ms_ev"], m["ms_dep"]) if m["ev"] == ad else (m["ms_dep"], m["ms_ev"])
                p += 3 if a > b else (1 if a == b else 0)
                gf += a - b
            return f"{len(ms)} maç, {p / len(ms):.2f} puan/maç, gol farkı {gf / len(ms):+.2f}/maç (anlık görüntü {k.name})"
    return None


def mac(ifade: str) -> int:
    from .sunucu import _takim_adlari
    m, k = _mac_coz(ifade)
    kod = m["kod"]
    d = V.donmus_bul(kod)
    hz = V.hazirlik_ozeti(m)
    _yaz(f"## {m['karsilasma']} — {m['lig']} · {_tr(m['baslama_tr'])} TR · Nesine {kod}")
    _yaz(f"Bülten `{k.name if k else '—'}` · {m.get('market_sayisi', 0)} market")
    if datetime.fromisoformat(m["baslama_tr"]) <= datetime.now(timezone.utc):
        _yaz("**Maç başladı:** maç öncesi analiz ve dondurma yapılamaz; canlı skor/dakika/kırmızı kart web araştırmasıyla "
             "doğrulanmalı (bülten canlı alanları doğrulanmamış adaydır).")
    _yaz("\n### Bağımsız model durumu")
    if d and not d.get("hata"):
        t = d["tahmin"]
        _yaz(f"- **Donmuş tahmin var:** {d['dondurma_utc']} UTC · SHA `{d['sha256'][:12]}…` · model {t.get('model_adi')} · "
             f"veri kesimi {t.get('veri_kesimi')}")
    elif d:
        _yaz(f"- Donmuş tahmin BOZUK: {d['hata']}")
    else:
        _yaz(f"- {hz['durum']}: {hz['neden']} (lig: {hz['kaynak_lig']}; modeller: {', '.join(hz['modeller']) or '—'})")
    if hz.get("kaynak_lig") and hz["modeller"]:
        kap, _ = I.kapsam_yukle()
        mod = kap["modeller"][hz["modeller"][0]]
        ic = [a for a, r in mod["marketler"].items() if r["kapsamda"]]
        _yaz(f"- Kalibre marketler ({hz['modeller'][0]}, {len(ic)}): {', '.join(ic)}")
        _yaz("- Diğer bütün marketler: **hesaplanamaz** (yüzde verilmez).")
    adlar = _takim_adlari(m, d if d and not d.get("hata") else None, hz)
    if adlar and hz.get("kaynak_lig"):
        _yaz("\n### Bağımsız güç ve son 10 maç (football-data.org; oransız)")
        for t_, et in (("ev", m["ev"]), ("dep", m["deplasman"])):
            if t_ not in adlar:
                _yaz(f"- {et}: takım eşlemesi kesin değil (veri yok)")
                continue
            g = _bagimsiz_guc(hz["kaynak_lig"], adlar[t_])
            s = V.son_maclar(hz["kaynak_lig"], adlar[t_], 10)
            o = s.get("ozet") or {}
            _yaz(f"- **{et}** ({adlar[t_]}): sezon {g or 'veri yok'}")
            if s.get("satirlar"):
                _yaz(f"  - Son {s['mac']}: {o['G']}G {o['B']}B {o['M']}M, gol {o['atilan']}–{o['yenilen']}, KG {o['kg']}/{s['mac']}, "
                     f"2,5 Üst {o['ust25']}/{s['mac']}: " + ", ".join(f"{r['saha']} {r['rakip']} {r['skor']}" for r in s["satirlar"][:10]))
    else:
        _yaz("\n### Bağımsız güç\n- Onaylı lig/takım eşlemesi yok: kaynak verisi yok. Form ve güç web araştırmasıyla, kaynaklı olarak toplanmalı.")
    hr = V.haber_raporlari(kod)
    _yaz("\n### Kayıtlı haber araştırması")
    if hr:
        tz = V.haber_tazeligi(hr[0]["rapor"], m["baslama_tr"])
        _yaz(f"- {len(hr)} sürüm; en yenisi `{hr[0]['surum']}`, {tz['yas_saat']} saat önce ({', '.join(tz['turlar'])}); şu anki tur "
             f"{tz['simdiki_tur']} → {'güncel' if tz['guncel'] else '**GÜNCEL DEĞİL**: yeni araştırma gerekir'}")
    else:
        _yaz("- Yok. Haber araştırması gerekir (haber-arastir becerisi).")
    return 0


# ------------------------------------------------------------------------------------------------ dondurma
def dondur(ifade: str) -> int:
    m, _ = _mac_coz(ifade)
    try:
        r = IS.dondur_mac(m["kod"])
    except IS.IslemHatasi as e:
        _yaz(f"**Dondurulmadı:** {e}")
        return 1
    if not r.get("donduruldu"):
        _yaz("**Bağımsız tahmin hesaplanamaz — dondurulmadı.**")
        for n in r.get("nedenler") or []:
            _yaz(f"- {n}")
        return 1
    return _donmus_yaz(m["kod"])


def _donmus_yaz(kod: int) -> int:
    d = V.donmus_bul(kod)
    t = d["tahmin"]
    _yaz(f"## Donmuş bağımsız tahmin — {d['karsilasma']}")
    _yaz(f"- Dondurma {d['dondurma_utc']} UTC · SHA-256 `{d['sha256']}` · model **{t['model_adi']}** · veri kesimi "
         f"{t['veri_kesimi']} · eğitim {t.get('egitim_mac_sayisi')} maç")
    e3 = t.get("e3_duzeltmesi")
    _yaz(f"- λ ev {t['lambda_ev']:.3f} · λ dep {t['lambda_dep']:.3f}"
         + (f" · E3 γ {e3['gamma']} δ {e3['delta']} ({e3['pencere_mac']} maçlık pencere, son kayıt {e3.get('pencere_son')})" if e3 else ""))
    _yaz("- Oranlar bu hesaba girmedi (girdi denetimi: oransiz_mi). Haber ve yorumlar da girmedi.\n")
    _yaz("| Market | Bağımsız olasılık |")
    _yaz("|---|---|")
    for a, p in t["olasiliklar"].items():
        _yaz(f"| {a} | {_yuzde(p)} |")
    _yaz(f"\nHesaplanamaz: {len(t.get('hesaplanamaz_pazarlar') or {})} model marketi + bütün özel marketler (korner, kart, oyuncu, "
         "devre, handikap çizgileri vb.). Bunlara yüzde verilmez.")
    return 0


# ------------------------------------------------------------------------------------------------ fiyat karşılaştırması
def karsilastir(ifade: str, zorla_cekim: bool = False) -> int:
    m, _ = _mac_coz(ifade)
    kod = m["kod"]
    d = V.donmus_bul(kod)
    if not d or d.get("hata"):
        _yaz("**Karşılaştırma kilitli:** önce bağımsız tahmin dondurulmalı (MK-1)." if not d else f"Donmuş tahmin bozuk: {d['hata']}")
        return 1
    gun = datetime.fromisoformat(m["baslama_tr"]).astimezone(I.TR).date().isoformat()
    dond = datetime.fromisoformat(d["dondurma_utc"])

    def en_yeni():           # maçı içeren, dondurmadan sonra çekilmiş en yeni başarılı bülten
        for b in V.bultenler():
            c = (_bulten_ham(b).get("kaynak") or {}).get("cekim_utc")
            if c and datetime.fromisoformat(c) > dond and any(x["kod"] == kod for x in V.bulten_maclari(b)):
                return b
        return None
    son = en_yeni()
    if zorla_cekim or son is None or _yas_dk(son) > GUNCEL_FIYAT_DK:
        _yaz(f"Dondurmadan sonra çekilmiş ve {GUNCEL_FIYAT_DK} dakikadan yeni bülten yok; Nesine bülteni çekiliyor…")
        if bulten(gun, zorla=True) != 0:
            return 2
        _yaz()
        son = en_yeni()
    if son and not (son / f"fiyat_karsilastirma_{kod}.json").exists():
        try:
            IS.fiyat_karsilastir_mac(kod)          # en yeni dondurma sonrası bültenle
        except IS.IslemHatasi as e:
            if "zaten var" not in str(e):
                _yaz(f"**Karşılaştırma yapılmadı:** {e}")
                return 1
    fk = V.fiyat_karsilastirmasi(kod, d)
    if fk["durum"] != "var":
        _yaz(f"Karşılaştırma yok: {fk.get('neden')}")
        return 1
    klasor = V.OUTPUT / fk["klasor"]
    _yaz(f"## Fiyat karşılaştırması — {d['karsilasma']}")
    _yaz(f"- Donmuş tahmin {d['dondurma_utc']} UTC (SHA `{d['sha256'][:12]}…`) → bülten `{fk['klasor']}`, çekim "
         f"{_bulten_ham(klasor)['kaynak'].get('cekim_tr')} (**{_yas_dk(klasor):.0f} dk önce**)")
    _yaz("- Başabaş = 1/oran (olasılık değildir). EV = p × oran − 1 (bilgi; öneri değil). Pozitif EV satırları avantaj "
         "sayılmaz: “model–piyasa ayrışması · doğrulama gerekli”.\n")
    _yaz("| Market | Seçenek | Oran | Bağımsız p | Başabaş | EV | Değerlendirme |")
    _yaz("|---|---|---|---|---|---|---|")
    for s in fk["satirlar"]:
        if not s.get("model_marketi"):
            continue
        ev = s.get("beklenen_deger")
        deg = ("model–piyasa ayrışması · doğrulama gerekli" if ev is not None and ev > 0 else
               "fiyat modelin üstünde değil" if ev is not None else s.get("not") or "")
        _yaz(f"| {s['market_adi']} | {s['secenek_adi']} | {s.get('oran') or '—'} | {_yuzde(s['bagimsiz_olasilik'])} | "
             f"{_yuzde(s['basabas_esigi']) if s.get('basabas_esigi') else '—'} | {f'{ev:+.3f}' if ev is not None else '—'} | {deg} |")
    ey = V.en_yuksek_fiyatlar(fk)
    if ey:
        _yaz("\n**Eşdeğer seçeneklerde en yüksek fiyat** (aynı olay, farklı Nesine marketleri; fiyat oranı olasılık değildir):\n")
        _yaz("| Olay | En yüksek fiyatlı seçenek | Oran | Kesin/üye | Fark |")
        _yaz("|---|---|---|---|---|")
        for g in ey[:15]:
            _yaz(f"| {g['olay']} | {g['en_yuksek']['market_adi']} — {g['en_yuksek']['secenek_adi']} | {g['en_yuksek']['oran']} | "
                 f"{g['kesin_oynanabilir']}/{g['uye_sayisi']} | {g['fark']} |")
    sy = fk["esdegerlik"].get("sayilar", {})
    _yaz(f"\nSeçenek {sy.get('toplam_secenek')} · skor uzayına eşlenen {sy.get('skor_uzayina_eslenen')} · eşlenmeyen "
         f"{sy.get('eslenmeyen')} (korner, kart, oyuncu vb.: model yok, **hesaplanamaz**) · alt küme fiyat tutarsızlığı "
         f"{len(fk['esdegerlik'].get('alt_kume_fiyat_tutarsizliklari') or [])}. Bütün marketler: `marketler {kod}`.")
    return 0


def marketler(ifade: str) -> int:
    m, _ = _mac_coz(ifade)
    kod = m["kod"]
    d = V.donmus_bul(kod)
    donmus = bool(d and not d.get("hata"))
    hz = V.hazirlik_ozeti(m)
    model_yok = hz["durum"] != "hazirlanabilir" and not d
    acik = donmus or model_yok
    k = next((b for b in V.bultenler() if any(x["kod"] == kod for x in V.bulten_maclari(b))), None)
    ham = next(x for x in _bulten_ham(k)["futbol"] if x["kod"] == kod)
    n_sec = sum(len(mk.get("secenekler") or []) for mk in ham["marketler"])
    _yaz(f"## {ham['karsilasma']} — {len(ham['marketler'])} Nesine marketi, {n_sec} seçenek (bülten `{k.name}`, çekim "
         f"{_bulten_ham(k)['kaynak'].get('cekim_tr')}, **{_yas_dk(k):.0f} dk önce**)")
    if donmus:
        _yaz("> Bağımsız tahmin donmuş; oranlar açık. Kapsamdaki marketlerin olasılıkları: `karsilastir`.\n")
    elif model_yok:
        _yaz(f"> Bu maç için bağımsız model yok ({hz['neden']}). Oranlar yalnızca KEŞİF içindir: şirket marjı içerir, olasılık "
             "değildir; hiçbir hesaba girmez. Her seçenek sportif kanıtla (destekleyen/karşıt) değerlendirilir; yüzde ve EV verilmez.\n")
    else:
        _yaz("> Bağımsız model hazırlanabilir ama tahmin henüz donmadı: oranlar GÖSTERİLMİYOR (MK-1 sırası). Önce `dondur`, "
             "sonra yeniden `marketler`.\n")
    for mk in ham["marketler"]:
        cizgi = f" [{mk['ozel_deger']:g}]" if mk.get("ozel_deger") not in (None, 0, 0.0) else ""
        sec = ", ".join(f"{s['secenek_adi']}" + (f" {s['oran']:.2f}" if acik and s.get("oran") else "")
                        + ("" if s.get("oynanabilirlik") == "oynanabilir" else f" ({s.get('oynanabilirlik')})")
                        for s in mk.get("secenekler") or [])
        _yaz(f"- **{mk['market_adi']}**{cizgi}{' (maça özel)' if mk.get('maca_ozel') else ''}: {sec}")
    return 0


# ------------------------------------------------------------------------------------------------ sürpriz bağlamı
def surpriz(ifade: str) -> int:
    m, _ = _mac_coz(ifade)
    d = V.donmus_bul(m["kod"])
    _yaz(f"## Sürpriz bağlamı — {m['karsilasma']}")
    s = V.surpriz_arastirmasi()
    havuz_yol = V.OUTPUT / "arastirma" / "surpriz_pilot_v1" / "havuz.json"
    if d and not d.get("hata"):
        p = d["tahmin"]["olasiliklar"]
        if "MS_1" in p and "MS_2" in p:
            taraf, pf = ("ev", p["MS_1"]) if p["MS_1"] >= p["MS_2"] else ("dep", p["MS_2"])
            kat = None if pf < 0.5 else "50-60" if pf < 0.6 else "60-70" if pf < 0.7 else "70-80" if pf < 0.8 else "80+"
            ad = m["ev"] if taraf == "ev" else m["deplasman"]
            _yaz(f"- **Bağımsız favori:** {ad} ({taraf}), P(kazanır) {_yuzde(pf)} — model {d['tahmin']['model_adi']} (oransız).")
            if kat and havuz_yol.exists():
                h = [x for x in json.loads(havuz_yol.read_text()) if x["kategori"] == kat]
                b_ = sum(x["etiket"] == "berabere" for x in h) / len(h)
                l_ = sum(x["etiket"] == "favori_kaybetti" for x in h) / len(h)
                _yaz(f"- Tarihsel taban (büyük 5 lig 2022–26, {len(h)} maç, aynı kategori {kat}): favori berabere {_yuzde(b_)}, "
                     f"kaybetti {_yuzde(l_)}. Kalibre bir modelde sürprizlerin çoğu bu oranlarda, rastgele gerçekleşir.")
            elif not kat:
                _yaz("- İki tarafın kazanma olasılığı da %50'nin altında: belirgin bağımsız favori yok.")
        else:
            _yaz("- Donmuş tahminde MS 1/2 kalibre değil (hesaplanamaz): bağımsız favori yüzdesi verilemez.")
    else:
        _yaz("- Donmuş bağımsız tahmin yok: favori oranla belirlenmez (MK-1). Önce `dondur` ya da bağımsız sezon verisi (`mac`).")
    k = s.get("kodlama") or {}
    if k.get("sinyal_sikligi"):
        _yaz("\n**10+10 sürpriz pilotu (keşif, kör değil; kanıtlanmış sinyal YOK):**")
        for t in k["sinyal_sikligi"]:
            _yaz(f"- {t['sinyal']}: sürprizlerde {t['surpriz']}/10, kontrollerde {t['kontrol_yanlis_alarm']}/10")
        _yaz("- Okuma: hiçbir sinyal iki grubu ayırmadı; “favoride kilit eksik” kontrollerde daha sıktı. Bu sinyaller olasılığa eklenmez; "
             "yalnızca araştırma kontrol listesidir. Maç içi olaylar (kırmızı kart, VAR, penaltı) sürprizlerin 3/10'unu belirledi ve önceden bilinemez.")
    return 0


# ------------------------------------------------------------------------------------------------ haber kaydı
def haber_kaydet(dosya: str) -> int:
    from fi.haber import genis as G
    g = json.loads(Path(dosya).read_text(encoding="utf-8"))
    m, _ = _mac_coz(str(g["kod"]))
    mac_ = {"mac_id": m["mac_id"], "karsilasma": m["karsilasma"], "lig": m["lig"],
            "baslama_utc": datetime.fromisoformat(m["baslama_tr"]).astimezone(timezone.utc).isoformat(timespec="seconds"),
            "baslama_tr": m["baslama_tr"]}
    simdi = datetime.now(timezone.utc).isoformat(timespec="seconds")
    tur = G.arastirma_turu(mac_["baslama_utc"], datetime.now(timezone.utc))
    for x in g.get("aramalar") or []:          # zaman damgası komut tarafından verilir; elle yazılan gelecek zaman reddedilir
        if not x.get("utc") or datetime.fromisoformat(x["utc"]) > datetime.now(timezone.utc):
            x["utc"] = simdi
        x.setdefault("tur", tur)
    iddialar = [G.Iddia(**{"mac_id": m["mac_id"], "arastirma_utc": simdi, "tur": tur, **i}) for i in g.get("iddialar", [])]
    gorusler = [G.DisGorus(**{"mac_id": m["mac_id"], "arastirma_utc": simdi, **x}) for x in g.get("gorusler", [])]
    d = V.donmus_bul(m["kod"])
    model = d if d and not d.get("hata") else {"durum": "hesaplanamaz", "nedenler": ["donmuş bağımsız tahmin yok"]}
    ad = re.sub(r"[^a-z0-9]+", "_", m["karsilasma"].casefold()).strip("_")[:40]
    hedef = V.OUTPUT / "arastirma" / "genis_pilot" / f"{ad}_{m['kod']}_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    z = G.kaydet(mac_, iddialar, gorusler, hedef, g.get("aramalar"))
    r = G.mac_raporu(mac_, iddialar, gorusler, model, aramalar=g.get("aramalar"), yorumlar=g.get("yorumlar"))
    (hedef / "rapor.json").write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    (hedef / "RAPOR.md").write_text(G.rapor_md(r), encoding="utf-8")
    deg = G.iddia_degerlendir(iddialar, mac_["baslama_utc"])
    from collections import Counter
    _yaz(f"Kaydedildi: `{hedef.relative_to(V.KOK) if hedef.is_relative_to(V.KOK) else hedef}` · tur {tur} · SHA `{z['sha256'][:12]}…`")
    _yaz(f"- {len(iddialar)} iddia → {len(deg)} grup: " + ", ".join(f"{k} {v}" for k, v in Counter(x['dogrulama'] for x in deg).items()))
    _yaz(f"- {len(gorusler)} dış görüş (karantina: model girdisi değil)")
    return 0


# ------------------------------------------------------------------------------------------------ performans
def performans() -> int:
    a = V.arsiv()
    puanli = [r for r in a if r.get("puan")]
    _yaz(f"## Tahmin arşivi — {len(a)} donmuş tahmin, {len(puanli)} puanlandı")
    _yaz("| Maç | Başlama | Dondurma (UTC) | Bütünlük | Sonuç | Market | Ort. log-kayıp | Ort. Brier |")
    _yaz("|---|---|---|---|---|---|---|---|")
    for r in a:
        p = r.get("puan") or {}
        _yaz(f"| {r.get('karsilasma') or r['mac_id']} | {_tr(r['baslama_tr'])} | {r['dondurma_utc']} | {r['butunluk']} | "
             f"{r.get('sonuc')} | {p.get('market', '—')} | {p.get('ort_log_loss', '—')} | {p.get('ort_brier', '—')} |")
    if len(puanli) < 100:
        _yaz(f"\nİleriye dönük değerlendirme için en az 100 puanlanmış maç gerekir; şu an {len(puanli)}. Sonuçlar football-data.org "
             "anlık görüntüsünden gelir (güncel veri için `PYTHONPATH=lib python3 -m fi.kaynaklar.guncel guncelle`).")
    return 0


# ------------------------------------------------------------------------------------------------ hafıza ve saklama
def hafiza(guncelle_: bool) -> int:
    from . import hafiza as H
    if guncelle_:
        r = H.guncelle()
        _yaz(f"Hafıza güncellendi: {r['bulten']} bülten tarandı, {r['yeni_dosya']} yeni dosya, {r['hafiza_maci']} hafıza maçı, "
             f"{r['sonuc']} sonuç; manifest {r['manifest']['dosya']} dosya ({r['manifest']['bayt'] // 1024} KB). Hiçbir şey silinmedi.")
    kod = H.hafiza_kodlari()
    _yaz(f"\n## Araştırma hafızası — {len(kod)} maç")
    _yaz("| Kod | Nedenler | Anlık görüntü | Sonuç |")
    _yaz("|---|---|---|---|")
    for k, n in sorted(kod.items()):
        d = V.OUTPUT / "hafiza" / "maclar" / str(k)
        snap = len([x for x in d.glob("bulten_*.json") if "__" not in x.name]) if d.exists() else 0
        son = json.loads((d / "sonuc.json").read_text())["skor_normal_sure"] if (d / "sonuc.json").exists() else "—"
        _yaz(f"| {k} | {', '.join(n)} | {snap} | {son} |")
    return 0


def temizle(uygula_: bool) -> int:
    from . import hafiza as H
    p = H.plan()
    sil = [x for x in p if x["karar"] == "sil"]
    _yaz(f"## Bülten saklama planı (son {H.SAKLAMA_GUN} gün tutulur; aynı gün eski kopya {H.AYNI_GUN_SAAT} saat sonra)")
    _yaz("| Klasör | Çekim (TR) | MB | Karar | Neden |")
    _yaz("|---|---|---|---|---|")
    for x in p:
        _yaz(f"| {x['klasor']} | {x['cekim_tr'][:16]} | {x['mb']} | **{x['karar']}** | {x['neden']} |")
    _yaz(f"\nSilinebilir: {len(sil)} klasör, {sum(x['mb'] for x in sil):.0f} MB. Korunan (dokunulmaz): {', '.join(H.KORUNAN)}.")
    if not uygula_:
        _yaz("Bu yalnızca PLANDIR; hiçbir dosya silinmedi. Uygulamak için kullanıcı açıkça istemeli: `temizle --uygula` "
             "(her silmeden önce hafızaya çıkarım yapılır).")
        return 0
    r = H.uygula()
    _yaz(f"Silinen {len(r['silinen'])} klasör; atlanan {len(r['atlanan'])}: {r['atlanan']}. Manifest {r['manifest']}.")
    return 0


def hafiza_dali(islem: str, sessiz: bool = False) -> int:
    from . import hafiza as H
    if islem == "geri" and sessiz:          # SessionStart: bağlama yalnızca TEK satır özet; içerik yüklenmez
        try:
            r = H.dal_geri()
            ek = "" if (V.KOK / "output" / "kaynak_veri" / "openfootball-football.json").exists() else \
                " Model verisi yok: gerekirse `KUR_PIP=0 bash deploy/kur.sh`."
            print(f"[Football Intelligence] Araştırma hafızası geri yüklendi: {r['yazilan']} yeni, {r['ayni']} mevcut dosya, "
                  f"{len(r['cakisma'])} çakışma (üzerine yazılmadı).{ek}")
        except Exception as e:                     # oturum başlangıcını asla bozma
            print(f"[Football Intelligence] Hafıza geri yüklenemedi ({type(e).__name__}); çalışma etkilenmez.")
        return 0
    if islem == "durum":
        d = H.dal_durumu()
        aciklama = {"ayni": "yerel = uzak", "yerel_ileride": "yerel uzak geçmişi içeriyor (fast-forward push mümkün; onayla)",
                    "uzak_ileride": "uzak ileride; önce `hafiza-dali geri`", "ilgisiz_gecmis":
                    "yerel commit uzak geçmişin üzerine kurulmamış (yetim) — PUSH EDİLMEZ", "ayrismis":
                    "geçmişler ayrışmış — PUSH EDİLMEZ", "yalniz_yerel": "uzak dal yok", "yalniz_uzak": "yerel dal yok",
                    "yok": "dal yok"}[d["iliski"]]
        _yaz(f"Hafıza dalı: yerel `{(d['yerel'] or '—')[:7]}` · uzak `{(d['uzak'] or '—')[:7]}` · **{aciklama}**")
        return 0
    if islem == "hazirla":
        H.guncelle()
        try:
            r = H.dal_hazirla()
        except H.HafizaDaliHatasi as e:
            _yaz(f"**Hafıza dalı hazırlanmadı (güvenlik kapısı):** {e}")
            return 1
        _yaz(f"Yerel `{r['dal']}` dalı {'güncellendi' if r['degisiklik'] else 'zaten güncel'} (yalnızca ekleme): "
             f"{r['eklenen']} yeni, {r['ayni']} aynı, {r['birlesen']} kayıt birleşti, {len(r['cakisma'])} çakışma "
             f"(üzerine yazılmadı), commit `{r['commit'][:7]}`. PUSH YAPILMADI; göndermek kullanıcı onayı ister "
             f"(önce `hafiza-dali durum`).")
    else:
        try:
            r = H.dal_geri()
        except RuntimeError as e:
            _yaz(f"Hafıza dalı alınamadı: {e}")
            return 1
        _yaz(f"Hafıza geri yüklendi ({r['kaynak']}): {r['yazilan']} yeni dosya, {r['ayni']} aynı; çakışma {len(r['cakisma'])} "
             "(yerel dosyaların üzerine yazılmadı).")
    return 0


# ------------------------------------------------------------------------------------------------ aday / karar kaydı (Faz 1)
def couk_oneri(gun: str | None) -> int:
    """fd dışı (ve onay bekleyen) ligler için co.uk fikstür hizalaması → ONAY BEKLEYEN öneri dosyası (değiştirilemez)."""
    import hashlib
    from . import couk_kimlik as CK
    gun = _gun(gun)
    k = _bulten_sec(gun)
    if not k:
        _yaz(f"{gun} için bülten yok.")
        return 1
    simdi = datetime.now(timezone.utc)
    kodlar = {m["kod"] for m in V.gunun_maclari(k, gun)}
    maclar = [m for m in V.bulten_maclari(k) if m["kod"] in kodlar and (m.get("lig_ulke") or "").upper() != "TR"
              and not (m.get("lig") or "").startswith("Türkiye") and datetime.fromisoformat(m["baslama_tr"]) > simdi]
    o = CK.oneriler(maclar, simdi)
    o["bulten"] = k.name
    b = json.dumps(o, ensure_ascii=False, sort_keys=True, indent=1).encode()
    yol = V.OUTPUT / "arastirma" / "veri" / f"couk_oneri_{simdi:%Y%m%dT%H%M%SZ}.json"
    yol.parent.mkdir(parents=True, exist_ok=True)
    with open(yol, "xb") as f:
        f.write(b)
    on = CK.onayli()
    _yaz(f"## co.uk eşleme önerileri — {gun} · {len(maclar)} maç · `{yol.relative_to(V.KOK)}` · SHA `{hashlib.sha256(b).hexdigest()[:12]}…`")
    _yaz("> Otomatik onay YOK. Kanıt: aynı UTC dakika + aynı co.uk lig dosyası + iki taraf ad uyumu + tek aday + takım bu "
         "sezonki co.uk sonuçlarında (≤60 gün). Onay: `couk-onay --oneri DOSYA --lig \"Nesine lig adı\"`.\n")
    _yaz("| Nesine lig | co.uk | maç (Nesine → co.uk) | ad uyumu | sezon maçı / son maç yaşı | durum |")
    _yaz("|---|---|---|---|---|---|")
    for s in o["maclar"]:
        if s["durum"] == "aday_yok":
            continue
        kk = s.get("kimlik") or {}
        _yaz(f"| {s['lig']} | {s.get('couk_lig', '—')} | {s['karsilasma']} → {s.get('couk_ev', '?')} - {s.get('couk_dep', '?')} | "
             f"{s.get('ad_uyumu', '—')} | " + " / ".join(f"{v['sezon_mac']} maç, {v['yas_gun']} g" for v in kk.values())
             + f" | {'onaylı' if s['lig'] in on else s['durum']} |")
    from collections import Counter
    _yaz("\nDurumlar: " + ", ".join(f"{a} {b}" for a, b in Counter(s["durum"] for s in o["maclar"]).items())
         + ". `aday_yok` = co.uk fikstüründe o dakikada uyumlu maç yok (lig co.uk'de yok ya da fikstür güncel değil).")
    return 0


def couk_dogrula(oneri: str, kanit: str | None = None) -> int:
    """Öneri dosyasındaki her maç için onay öncesi 6 denetim → değiştirilemez doğrulama dosyası; hiçbir şey onaylanmaz."""
    import hashlib
    from . import couk_kimlik as CK, couk_veri as C
    o = json.loads(Path(oneri).read_text(encoding="utf-8"))
    tum: dict = {}
    for b in V.bultenler():
        for m in V.bulten_maclari(b):
            tum.setdefault(m["kod"], m)
    sk = V.guncel_klasorleri()
    fh, fm = {}, {}
    for fdk, cl in C.FD_KOD.items():
        y = next((k / f"{fdk}.json" for k in sk if (k / f"{fdk}.json").exists()), None)
        if y:
            fd = V._json(y)
            fh[cl], fm[cl] = C.lig_paketi(fdk, fd)["harita"], fd
    bk = json.loads(Path(kanit).read_text(encoding="utf-8"))["maclar"] if kanit else None
    r = CK.onay_oncesi_dogrulama(o, list(tum.values()), fd_haritalari=fh, fd_maclari=fm, bagimsiz=bk)
    r["oneri_dosyasi"] = Path(oneri).name
    r["bagimsiz_kanit_dosyasi"] = Path(kanit).name if kanit else None
    b = json.dumps(r, ensure_ascii=False, sort_keys=True, indent=1).encode()
    yol = V.OUTPUT / "arastirma" / "veri" / f"couk_onay_oncesi_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}.json"
    with open(yol, "xb") as f:
        f.write(b)
    _yaz(f"## Onay öncesi doğrulama · `{yol.relative_to(V.KOK)}` · SHA `{hashlib.sha256(b).hexdigest()[:12]}…`")
    _yaz("> Denetimler: lig/sezon/ülke · zaman+yön · çoklu aday · benzersiz kimlik · tarihsel skor/rakip · çelişki/eksik. "
         "Onaya hazır ≠ onaylı.\n")
    ETK = {"onaya_hazir": "Onaya hazır", "ozet_kanitli_bekliyor": "Bekliyor — bağımsız kanıt tutarlı ama yalnızca [özet]",
           "bekliyor": "Bekliyor"}
    for durum in ETK:
        z = [x for x in r["satirlar"] if x["sonuc"] == durum]
        _yaz(f"**{ETK[durum]} ({len(z)})**")
        for x in z:
            t = x["denetimler"]["tarihsel_tutarlilik"]
            _yaz(f"- {x['lig']} · {x['karsilasma']} → co.uk {x['couk_lig']} `{x['couk']}`"
                 + (f" → fd `{x['fd']['ev']}` / `{x['fd']['dep']}`" if x.get("fd") else "")
                 + (f" · eksik: {', '.join(x['nedenler'])}" if x["nedenler"] else "")
                 + f" · fd fikstürü {t['fd_fiksturu']['durum']} · OpenFootball {t['openfootball']['durum']}"
                 + f" · co.uk verisi {x['couk_veri_yasi_gun']} gün"
                 + (f" · bağımsız: fikstür {t['bagimsiz'].get('fikstur_uyumlu')}, sonuç {t['bagimsiz'].get('sonuc')}"
                    if t.get("bagimsiz", {}).get("durum") == "var" else ""))
    return 0


def surpriz_tara(gun_sayisi: int) -> int:
    """Son N günün bitmiş maçlarında beklenmedik sonuç adayları (8 fd ligi + co.uk + donmuş tahminler)."""
    from . import surpriz_inceleme as S
    simdi = datetime.now(timezone.utc)
    r = S.tara((simdi - timedelta(days=gun_sayisi)).date().isoformat(), simdi.isoformat(), simdi)
    g = r["govde"]
    _yaz(f"## Beklenmedik sonuç adayları — son {gun_sayisi} gün · {g['aday_sayisi']} aday · `{r['yol'].relative_to(V.KOK)}` "
         f"· SHA `{r['sha256'][:12]}…`")
    _yaz("> Maç öncesi taban yalnızca başlamadan önceki veriden (fd tablosu); oran yok. Aday ≠ açıklama; inceleme ayrı kayıt.\n")
    _yaz("Türler: " + ", ".join(f"{t} {n}" for t, n in sorted(g["tur_sayilari"].items(), key=lambda x: -x[1])))
    k = g["dusuk_olasilik_kalibrasyonu"]
    _yaz(f"\nDonmuş tahminlerde p<0.20 olaylar: {k['olay']} olay, beklenen gerçekleşme {k['beklenen']} ± {k['standart_sapma']}, "
         f"gözlenen {k['gozlenen']} → {k['yorum']} ({k['not']}).")
    oncelik = [a for a in g["adaylar"] if {"model_dusuk_olasilik", "favori_agir_yenilgisi", "beklenmedik_golsuzluk",
                                           "xg_sonuc_ayrismasi"} & set(a["turler"])]
    _yaz(f"\n**İnceleme önceliği** (model hatası, ağır favori yenilgisi, beklenmedik golsüzlük, xG–sonuç ayrışması; {len(oncelik)}):")
    for a in oncelik[:25]:
        o, mi = a["mac_oncesi_taban"], a["mac_ici_olgular"]
        _yaz(f"- {a['utc_baslama'][:10]} {a['yarisma']} {a['karsilasma']} {mi['skor'][0]}-{mi['skor'][1]} (İY {mi['iy'][0]}-{mi['iy'][1]})"
             f" · {', '.join(a['turler'])} · maç öncesi puan/maç {o['ev'].get('ppg')}–{o['dep'].get('ppg')}"
             + (f" · xG {mi.get('ev_xg')}–{mi.get('dep_xg')}" if mi.get("ev_xg") is not None else "")
             + (f" · model: " + ", ".join(f"{m['olay']} p={m['p']}" for m in a["model"]) if a.get("model") else ""))
    return 0


def surpriz_kaydet(dosya: str) -> int:
    from . import surpriz_inceleme as S
    try:
        r = S.kaydet(json.loads(Path(dosya).read_text(encoding="utf-8")))
    except (S.KayitHatasi, FileNotFoundError, json.JSONDecodeError) as e:
        _yaz(f"**İnceleme kaydedilmedi:** {e}")
        return 1
    _yaz(f"İnceleme kaydedildi: `{r['yol'].relative_to(V.KOK)}` · SHA `{r['sha256'][:12]}…`")
    for u in r["uyarilar"]:
        _yaz(f"- uyarı: {u}")
    o = r["ozet"]
    _yaz(f"- Maç öncesi bilinebilir açıklamalar: {o['onceden_bilinebilir_aciklama'] or 'yok'}")
    _yaz(f"- Yalnızca maç içi/sonrası: {o['yalnizca_mac_ici_ya_da_sonrasi'] or 'yok'} · mekanizmalar: {o['mekanizmalar']}")
    return 0


def surpriz_hafiza() -> int:
    from . import surpriz_inceleme as S
    o = S.mekanizma_ozeti()
    _yaz(f"## Beklenmedik sonuç hafızası — {o['inceleme']} inceleme · model hata sınıfları {o['model_hatasi']}")
    _yaz(f"> {o['ilke']}\n")
    _yaz("| Mekanizma | n | maç öncesi bilinebilir | durum |")
    _yaz("|---|---|---|---|")
    for m, v in o["mekanizmalar"].items():
        _yaz(f"| {v['aciklama']} (`{m}`) | {v['n']} | {v['onceden_bilinebilir_n']} | {v['durum']} |")
    return 0


def otomatik_esleme(gun: str | None, uygula_: bool) -> int:
    """Günün model kapsamındaki maçlarında OpenFootball takım eşlemesi için otomatik_kural_v1 (K1–K5)."""
    from . import otomatik_esleme as OE
    gun = _gun(gun)
    k = _bulten_sec(gun)
    if not k:
        _yaz(f"{gun} için bülten yok.")
        return 1
    kodlar = {m["kod"] for m in V.gunun_maclari(k, gun)}
    hedef = []
    for m in V.bulten_maclari(k):
        if m["kod"] not in kodlar:
            continue
        hz = V.hazirlik_ozeti(m)
        if hz.get("kaynak_lig") in V.FD_KODU and hz.get("kaynak_lig") != "uefa.cl":
            hedef.append({"nesine_ev": m["ev"], "nesine_dep": m["deplasman"], "lig": hz["kaynak_lig"]})
    from fi.takim_adlari import TakimEslestirici
    E = TakimEslestirici()
    sk = V.guncel_klasorleri()
    fdr = []
    for m in V.bulten_maclari(k):
        if m["kod"] not in kodlar:
            continue
        lig = V.hazirlik_ozeti(m).get("kaynak_lig")
        if lig not in V.FD_KODU or lig == "uefa.cl":
            continue
        y = next((d / f"{V.FD_KODU[lig]}.json" for d in sk if (d / f"{V.FD_KODU[lig]}.json").exists()), None)
        d_ = OE.fd_degerlendir(m, lig, V._json(y) if y else [], E, datetime.now(timezone.utc))
        if d_.get("nesine_adi"):
            if d_["kabul"] and uygula_:
                E.onay_ekle(d_["nesine_adi"], f"football-data.org:{lig}", d_["kaynak_adi"], onaylayan=(
                    f"{OE.KURAL_FD}: aynı UTC dakika tek fd maçı {d_['denetimler']['F2']['fd_mac_id']}, rakip "
                    f"'{d_['denetimler']['F2']['rakip']}' kesin/onaylı, son maç {d_['denetimler']['F4']['son_mac']}"))
            fdr.append(d_)
    for d_ in fdr:
        _yaz(f"- fd: {d_['nesine_adi']} → `{d_.get('kaynak_adi')}` · {'kabul' if d_['kabul'] else 'bekletildi'}"
             + ("" if d_["kabul"] else f" · geçmeyen: {[a for a, v in d_['denetimler'].items() if not v['gecti']]}"))
    r = OE.uygula(hedef, yaz=uygula_)
    _yaz(f"## Otomatik eşleme ({OE.KURAL}) — {gun} · {len(hedef)} maç · {'UYGULANDI' if uygula_ else 'yalnızca deneme'}")
    for x in r:
        if x["durum"] == "zaten_kullanilabilir":
            continue
        kd = x.get("denetimler") or {}
        _yaz(f"- {x['nesine_adi']} ({x['lig']}) → `{x.get('kaynak_adi')}` · **{x['durum']}**"
             + (f" · geçmeyen: {[a for a, v in kd.items() if not v['gecti']]}" if kd and not x.get("kabul") else "")
             + (f" · eski 'kesin' yazım: {x['eski_kesin_eslesme']['mevcut_kesin']} (son {x['eski_kesin_eslesme']['son_mac']})"
                if x.get("eski_kesin_eslesme") else ""))
    return 0


def sonuc_komutu(gun: str | None, elle_dosya: str | None = None) -> int:
    """Maç sonrası: günün en son karar turundaki seçimler gerçekleşen skorla (ayrı kayıt; karar kaydı değişmez)."""
    import glob
    from . import sonuc as SO
    gun = _gun(gun)
    ak = sorted(glob.glob(str(V.OUTPUT / "kararlar" / gun / "aday_kaydi_2*.json")))
    eslesme = {}
    for y in ak:
        for m in json.loads(Path(y).read_text(encoding="utf-8"))["maclar"]:
            d = (m["kriterler"].get("takim_eslemesi_fd") or {})
            if d.get("durum") == "var":
                eslesme[m["kod"]] = (d["deger"]["ev"], d["deger"]["dep"])
    sk = V.guncel_klasorleri()[0]
    fd = [m for y in sk.glob("*.json") if y.name != "rapor.json" for m in V._json(y)]
    elle = json.loads(Path(elle_dosya).read_text(encoding="utf-8")) if elle_dosya else None
    r = SO.degerlendir(gun, fd, eslesme, elle=elle)
    _yaz(f"## Maç sonrası seçim sonuçları — {gun} · fd `{sk.name}` · `{Path(r['_yol']).relative_to(V.KOK)}` · SHA `{r['_sha256'][:12]}…`")
    _yaz("> Karar kayıtları değiştirilmedi. Korner/kart: maç istatistiği gelince (co.uk) değerlendirilir. Küçük örneklem.\n")
    _yaz("| Maç | Seçim | Karar | Oran | Skor (İY) | Sonuç |")
    _yaz("|---|---|---|---|---|---|")
    for x in r["satirlar"]:
        _yaz(f"| {x['karsilasma']} | {x['market']} — {x['secenek']} | {x['karar']} | {x['oran']} | "
             f"{'-'.join(map(str, x['skor'])) if x.get('skor') else '—'}"
             f"{' (' + '-'.join(map(str, x['iy'])) + ')' if x.get('iy') else ''} | {x['sonuc']}"
             + (f" [{x['dogrulama']}]" if x.get("dogrulama") else "") + " |")
    return 0


def couk_onay(oneri: str, lig: str) -> int:
    """YALNIZCA kullanıcı açıkça onayladığında çalıştırılır."""
    from . import couk_kimlik as CK
    try:
        r = CK.onayla(json.loads(Path(oneri).read_text(encoding="utf-8")), lig, "kullanici")
    except (ValueError, FileNotFoundError) as e:
        _yaz(f"**Onaylanmadı:** {e}")
        return 1
    _yaz(f"Onaylandı: {lig} → {r['couk_lig']} · takımlar {r['takimlar']} · {r['onay_utc']}")
    return 0


def _couk_paketleri() -> dict:
    """8 ana lig için co.uk paketleri (önbellek 12 saat; ağ hatasında o lig atlanır ve bildirilir)."""
    from . import couk_veri as C
    s = V.guncel_klasorleri()
    out = {}
    for fdk in C.FD_KOD:
        y = next((k / f"{fdk}.json" for k in s if (k / f"{fdk}.json").exists()), None)
        if not y:
            continue
        try:
            out[fdk] = C.lig_paketi(fdk, V._json(y))
        except Exception as e:                                    # noqa: BLE001 — kaynak hatası kaydı durdurmaz
            _yaz(f"co.uk {fdk}: okunamadı ({type(e).__name__}); bu ligde couk_istatistik veri_yok.")
    return out


def aday(gun: str | None, kod: int | None = None, kesim: str | None = None) -> int:
    """Bütün günlük bültenin oransız kriter kaydı (puan/ağırlık yok); değiştirilemez dosyaya yazılır.
    --kesim: geçmiş tarih testi için açık veri kesim zamanı (UTC ISO); kesimden önce çekilmiş bülten seçilir."""
    from . import aday as A
    gun = _gun(gun)
    kz = None
    if kesim:
        kz = datetime.fromisoformat(kesim)
        if kz.tzinfo is None:
            _yaz("--kesim saat dilimli olmalı (ör. 2026-11-28T01:20:00+00:00).")
            return 1
        adaylar = [b for b in V.bultenler() if gun in V.bulten_gunleri(b)
                   and (_bulten_ham(b).get("kaynak") or {}).get("cekim_utc")
                   and datetime.fromisoformat(_bulten_ham(b)["kaynak"]["cekim_utc"]) <= kz]
        k = adaylar[0] if adaylar else None
    else:
        k = _bulten_sec(gun)
    if not k:
        _yaz(f"{gun} için {'kesimden önce çekilmiş ' if kesim else ''}bülten yok. Önce `bulten --gun {gun}`.")
        return 1
    try:
        from .fotmob_arastirma import istemci as _fm_istemci
        kayit = A.kriter_kaydi(gun, k, kesim=kz, fotmob_ist=_fm_istemci(),
                               couk_paketleri=None if kz else _couk_paketleri())
    except A.KesimHatasi as e:
        _yaz(f"**Kriter kaydı yazılmadı:** {e}")
        return 1
    if kod:
        m = next((x for x in kayit["maclar"] if x["kod"] == kod), None)
        if not m:
            _yaz(f"{kod} bu günün kaydında yok.")
            return 1
        _yaz(f"## Kriter kaydı — {m['karsilasma']} ({m['lig']}) · kapsam {m['kapsam']}")
        for ad, kr in m["kriterler"].items():
            _yaz(f"- **{ad}**: {kr['durum']} · kaynak {kr.get('kaynak') or '—'}" + (f" · {kr['not']}" if kr.get("not") else ""))
            if ad == "devre_profili" and kr["durum"] == "var":
                for t, p in kr["deger"].items():
                    s = p["sayilar"]
                    _yaz(f"  - {t} (n={p['n']}): İY önde {s['iy_onde']}, İY ber. {s['iy_berabere']}, İY geride {s['iy_geride']}, "
                         f"İY 0-0 {s['iy_0_0']}, bir yarıyı kazandı {s['bir_yariyi_kazandi']}, kendi 2Y>1Y {s['kendi_2y_cok']}, "
                         f"toplam 2Y>1Y {s['toplam_2y_cok']}, KG {s['kg']} — olay sayısı, olasılık değil")
            elif kr.get("deger") is not None and ad not in ("devre_profili",):
                _yaz(f"  - {json.dumps(kr['deger'], ensure_ascii=False)[:300]}")
        return 0
    z = A.degismez_yaz(kayit, "aday_kaydi_test" if kz else "aday_kaydi")
    tar = [m for m in kayit["maclar"] if m["kapsam"] == "taranir"]
    _yaz(f"## Kriter kaydı — {gun} · bülten `{k.name}` · {kayit['mac_sayisi']} maç"
         + (f" · **GEÇMİŞ TEST, kesim {kayit['kesim_utc']}** ({kayit['kesim_notu']})" if kz else ""))
    _yaz(f"Kaydedildi: `{z['yol'].relative_to(V.KOK) if z['yol'].is_relative_to(V.KOK) else z['yol']}` · SHA `{z['sha256'][:12]}…` "
         f"(değiştirilemez; yeni tur = yeni dosya). Kapsam: " + ", ".join(f"{a} {b}" for a, b in kayit["kapsam_sayilari"].items()))
    _yaz("> Puan ve ağırlık yoktur. `veri_yok` / `degerlendirilmedi` olumlu sayılmaz. Olay sayıları olasılık değildir. Oransız (MK-1).\n")
    adlar = ["bagimsiz_model", "donmus_tahmin", "takim_eslemesi_fd", "sezon_gucu", "devre_profili", "fikstur", "couk_istatistik",
             "fotmob_form", "haber_arastirmasi", "kadro_sakatlik_ceza", "gelismis_istatistik"]
    _yaz("| Kriter | var | yok | veri_yok | değerlendirilmedi |")
    _yaz("|---|---|---|---|---|")
    for ad in ["pazar_derinligi"] + adlar:
        c = {d_: sum(1 for m in tar if (m["kriterler"].get(ad) or {}).get("durum") == d_)
             for d_ in ("var", "yok", "veri_yok", "degerlendirilmedi")}
        _yaz(f"| {ad} | {c['var']} | {c['yok']} | {c['veri_yok']} | {c['degerlendirilmedi']} |")
    hazir = [m for m in tar if (m["kriterler"].get("couk_istatistik") or {}).get("durum") == "var"]
    if hazir:
        _yaz(f"\n**Derin araştırma veri hazırlığı** ({len(hazir)} maç; maç bazında istatistik var — puan değil, sıra yok):")
        for m in hazir:
            c = m["kriterler"]["couk_istatistik"]["deger"]
            kb = (m["kriterler"].get("karsit_sinyal_bayraklari") or {}).get("deger") or {}
            _yaz(f"- {m['kod']} {m['karsilasma']} ({m['lig']})"
                 + (f" · ⚠ {c.get('eski_veri_notu')}" if c.get("eski_veri") else f" · co.uk {c.get('couk_gecikme_gun')} gün")
                 + ("".join(f" · karşıt sinyal: {x['taraf']} {x['bayrak']}" for x in kb.get("bayraklar", []))))
    tutarsiz = [m for m in tar if (m["kriterler"].get("bagimsiz_model") or {}).get("durum") == "var"
                and (m["kriterler"].get("takim_eslemesi_fd") or {}).get("durum") == "yok"]
    if tutarsiz:
        _yaz(f"\nVeri kalitesi: model hazırlanabilir görünüp football-data.org takım eşlemesi kesin olmayan {len(tutarsiz)} maç: "
             + ", ".join(f"{m['kod']} {m['karsilasma']}" for m in tutarsiz[:10]))
    _yaz(f"\nTek maç ayrıntısı: `aday --gun {gun} --kod KOD` (kayıt yazmaz). Kararlar: `karar-kaydet DOSYA.json`.")
    return 0


def karar_kaydet(dosya: str) -> int:
    from . import karar as K
    from .degerlendirme import ETIKET
    try:
        r = K.kaydet(dosya)
    except K.KararHatasi as e:
        _yaz(f"**Karar kaydı reddedildi:** {e}")
        return 1
    k = r["kayit"]
    _yaz(f"Kaydedildi: `{r['yol'].relative_to(V.KOK) if r['yol'].is_relative_to(V.KOK) else r['yol']}` · SHA `{r['sha256'][:12]}…` · "
         f"{len(k['kararlar'])} karar · ileriye dönük puanlı tahmin {k['ileriye_donuk']['puanli_tahmin']}/{k['ileriye_donuk']['esik']}")
    _yaz("| Maç | Karar | Market — seçenek | Oran (çekim) | Başabaş eşiği | Bağımsız p | Fiyat durumu |")
    _yaz("|---|---|---|---|---|---|---|")
    for x in k["kararlar"]:
        if not x["secimler"]:
            _yaz(f"| {x['karsilasma']} | {x['karar']} | — | — | — | — | — |")
        for s in x["secimler"]:
            p = s["bagimsiz_olasilik"]
            _yaz(f"| {x['karsilasma']} | {s.get("karar") or x["karar"]} | {s["market_adi"]} — {s['secenek_adi']} | {s['oran']} ({(s['cekim_utc'] or '')[:16]}Z) | "
                 f"{_yuzde(s['basabas']['basabas_esigi']) if s['basabas']['basabas_esigi'] else '—'} | "
                 f"{_yuzde(p['deger']) + ' (' + p['model'] + ')' if p['durum'] == 'var' else 'hesaplanamaz'} | {ETIKET.get(s['basabas']['durum'], s['basabas']['durum'])} |")
    for x in k["kararlar"]:
        for s in x["secimler"]:
            if s.get("kadro_kapisi"):
                kk = s["kadro_kapisi"]
                _yaz(f"- **Kadro kapısı** · {x['karsilasma']} · {s['secenek_adi']}: kadroya dayalı destek {kk['kadro_kanitlari']}, "
                     f"kadro durumu `{kk['kadro_durumu']}` → istenen `{kk['istenen_karar']}`, kayıtlı `{s['karar']}` "
                     "(kesin ilk 11 doğrulanınca yeni turla güçlenebilir)")
    for x in k["kararlar"]:
        for s in x["secimler"]:
            ko = s["kanit_ozeti"]
            _yaz(f"- {x['karsilasma']} · {s['secenek_adi']}: lehte {ko['destekleyen_zincir']} bağımsız zincir, aleyhte "
                 f"{ko['curuten_zincir']}, bağlam {ko['baglam_zincir']}"
                 + (f"; modelde zaten temsil (ayrı sayılmadı): {ko['modelde_zaten_temsil']}" if ko["modelde_zaten_temsil"] else "")
                 + (f"; tekrar eden zincir: {ko['tekrar_eden']}" if any(ko["tekrar_eden"].values()) else "")
                 + ("; **kanıt bağlantısı yok**" if ko["kanit_baglantisi_yok"] else ""))
    if k.get("aday_kaydi"):
        _yaz(f"\nAday kaydına bağlandı: `{k['aday_kaydi']['dosya']}` ({'otomatik' if k['aday_kaydi']['otomatik'] else 'belirtilen'}).")
    _yaz("\nBaşabaş eşiği = 1/oran, olasılık değildir. Pozitif fark doğrulanmış avantaj değildir. Kupon değildir. "
         f"Tablo: `degerlendirme --gun {k['gun']}{' --test' if k['gecmis_test'] else ''}`.")
    return 0


def fotmob_lig(gun: str | None) -> int:
    from . import fotmob_arastirma as FA
    gun = _gun(gun)
    k = _bulten_sec(gun)
    if not k:
        _yaz(f"{gun} için bülten yok.")
        return 1
    try:
        r = FA.lig_eslemeleri(gun, k)
    except FA.F.KaynakKapali as e:
        _yaz(f"**FotMob kullanılamaz:** {e}")
        return 1
    _yaz(f"FotMob lig eşlemesi ({gun}): {len(r['yeni'])} yeni ({', '.join(r['yeni']) or '—'}); toplam eşli {r['toplam_esli']}; "
         f"denenen lig sayfası {r['denenen_lig']}. Eşleşmeyen: {', '.join(r['eslesmeyen']) or '—'}."
         + (f" Hata: {r['hata']}" if r["hata"] else "")
         + " (Kanıt: aynı dakika + iki takım adı; yalnızca istatistik kaynağı, model kapısını açmaz.)")
    return 0


def fotmob(ifade: str, n: int = 10) -> int:
    from . import fotmob_arastirma as FA
    m, _ = _mac_coz(ifade)
    try:
        r = FA.mac_verisi(m["kod"], n)
    except (FA.F.ErisimEngeli, FA.F.KaynakKapali) as e:
        _yaz(f"**FotMob kullanılamaz:** {e}")
        return 1
    if r["durum"] != "var":
        _yaz(f"FotMob verisi yok: {r['neden']}")
        return 1
    ra = r["rapor"]
    _yaz(f"## FotMob maç verisi — {ra['karsilasma']} ({ra['lig']}) · hizalama {ra['hizalama']}")
    _yaz(f"Kaydedildi: `{r['yol'].relative_to(V.KOK) if r['yol'].is_relative_to(V.KOK) else r['yol']}` · SHA `{r['sha256'][:12]}…` · "
         f"ağ isteği {r['ag_istegi']} · okunamayan {len(ra['okunamayan'])}")
    _yaz("> Olay sayıları (sayi/n) olasılık değildir. xG/korner co.uk ile aynı sağlayıcıdan olabilir (tek zincir).\n")
    for t, x in ra["takimlar"].items():
        d, ds, v, vs = x["devre_tumu"], x["devre_saha"], x["veri_tumu"], x["veri_saha"]
        _yaz(f"**{x['ad']}** ({'iç saha' if t == 'ev' else 'deplasman'} {x['n_saha']}, tümü {x['mac']}): "
             f"G{d['ms_galibiyet']} B{d['ms_beraberlik']} M{d['ms_maglubiyet']} · İY önde/ber/geride {d['iy_onde']}/{d['iy_berabere']}/{d['iy_geride']} "
             f"(saha {ds['iy_onde']}/{ds['iy_berabere']}/{ds['iy_geride']}) · İY 0-0 {d['iy_0_0']} · 1Y gol attı/yedi {d['iy_gol_atti']}/{d['iy_gol_yedi']} "
             f"· KG {d['kg']} · Ü2.5 {d['ust_2_5']} · toplam 2Y>1Y {d['toplam_2y_cok']} · xG lehine {v['xg_lehine']}/{v['xg_n']} "
             f"· korner toplam >9.5 {v['korner_toplam_ust_9.5']}/{v['korner_n']} (saha {vs['korner_toplam_ust_9.5']}/{vs['korner_n']}) "
             f"· İY korner >4.5 {v['korner_iy_ust_4.5']}/{v['korner_iy_n']} · kart >4.5 {v['kart_toplam_ust_4.5']}/{v['kart_n']} (n=0 → veri yok)")
    k = ra.get("bu_mac_kadro") or {}
    if k.get("ev") or k.get("dep"):
        for t in ("ev", "dep"):
            kt = k.get(t) or {}
            _yaz(f"- Kadro ({t}, {k.get('tur')}/{k.get('kaynak')}): ilk 11 {len(kt.get('ilk11') or [])} oyuncu; "
                 f"eksik: {', '.join(e['ad'] for e in kt.get('eksik') or []) or '—'}; TD {kt.get('teknik_direktor') or '—'} "
                 "(FotMob = tek kaynak; resmî kulüp doğrulaması ayrıca gerekir)")
    return 0


def degerlendirme(gun: str | None, test: bool = False) -> int:
    from . import degerlendirme as D
    _yaz(D.tablo_md(_gun(gun), test=test))
    return 0


def main(argv=None) -> int:
    a = argparse.ArgumentParser(prog="uygulama.sohbet", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = a.add_subparsers(dest="komut", required=True)
    p = alt.add_parser("bulten"); p.add_argument("--gun"); p.add_argument("--zorla", action="store_true")
    p = alt.add_parser("maclar"); p.add_argument("--gun"); p.add_argument("--lig"); p.add_argument("--ara"); p.add_argument("--hepsi", action="store_true")
    p = alt.add_parser("tara"); p.add_argument("--gun"); p.add_argument("--min-oran", type=float)
    p.add_argument("--maks-oran", type=float); p.add_argument("--market"); p.add_argument("--lig")
    p.add_argument("--sinir", type=int, default=40)
    for ad in ("mac", "dondur", "marketler", "surpriz"):
        alt.add_parser(ad).add_argument("ifade")
    p = alt.add_parser("karsilastir"); p.add_argument("ifade"); p.add_argument("--zorla-cekim", action="store_true")
    alt.add_parser("haber-kaydet").add_argument("dosya")
    p = alt.add_parser("sonuc"); p.add_argument("--gun"); p.add_argument("--elle")
    p = alt.add_parser("otomatik-esleme"); p.add_argument("--gun"); p.add_argument("--uygula", action="store_true")
    p = alt.add_parser("surpriz-tara"); p.add_argument("--gun-sayisi", type=int, default=7)
    p = alt.add_parser("surpriz-kaydet"); p.add_argument("dosya")
    p = alt.add_parser("surpriz-hafiza")
    p = alt.add_parser("couk-oneri"); p.add_argument("--gun")
    p = alt.add_parser("couk-dogrula"); p.add_argument("--oneri", required=True); p.add_argument("--kanit")
    p = alt.add_parser("couk-onay"); p.add_argument("--oneri", required=True); p.add_argument("--lig", required=True)
    p = alt.add_parser("aday"); p.add_argument("--gun"); p.add_argument("--kod", type=int); p.add_argument("--kesim")
    p = alt.add_parser("degerlendirme"); p.add_argument("--gun"); p.add_argument("--test", action="store_true")
    alt.add_parser("fotmob-lig").add_argument("--gun")
    p = alt.add_parser("fotmob"); p.add_argument("ifade"); p.add_argument("--n", type=int, default=10)
    alt.add_parser("karar-kaydet").add_argument("dosya")
    alt.add_parser("performans")
    alt.add_parser("hafiza").add_argument("--guncelle", action="store_true")
    alt.add_parser("temizle").add_argument("--uygula", action="store_true")
    p = alt.add_parser("hafiza-dali"); p.add_argument("islem", choices=["hazirla", "geri", "durum"]); p.add_argument("--sessiz", action="store_true")
    x = a.parse_args(argv)
    return {"bulten": lambda: bulten(x.gun, x.zorla), "maclar": lambda: maclar(x.gun, x.lig, x.ara, x.hepsi),
            "tara": lambda: tara(x.gun, x.min_oran, x.maks_oran, x.market, x.lig, x.sinir),
            "mac": lambda: mac(x.ifade), "dondur": lambda: dondur(x.ifade), "marketler": lambda: marketler(x.ifade),
            "surpriz": lambda: surpriz(x.ifade), "karsilastir": lambda: karsilastir(x.ifade, x.zorla_cekim),
            "haber-kaydet": lambda: haber_kaydet(x.dosya), "performans": performans,
            "aday": lambda: aday(x.gun, x.kod, x.kesim), "couk-oneri": lambda: couk_oneri(x.gun),
            "surpriz-tara": lambda: surpriz_tara(x.gun_sayisi),
            "otomatik-esleme": lambda: otomatik_esleme(x.gun, x.uygula), "sonuc": lambda: sonuc_komutu(x.gun, x.elle), "surpriz-kaydet": lambda: surpriz_kaydet(x.dosya),
            "surpriz-hafiza": surpriz_hafiza,
            "couk-dogrula": lambda: couk_dogrula(x.oneri, x.kanit),
            "couk-onay": lambda: couk_onay(x.oneri, x.lig), "karar-kaydet": lambda: karar_kaydet(x.dosya),
            "degerlendirme": lambda: degerlendirme(x.gun, x.test),
            "fotmob-lig": lambda: fotmob_lig(x.gun), "fotmob": lambda: fotmob(x.ifade, x.n),
            "hafiza": lambda: hafiza(x.guncelle), "temizle": lambda: temizle(x.uygula),
            "hafiza-dali": lambda: hafiza_dali(x.islem, x.sessiz)}[x.komut]()


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)      # çıktı kesildiğinde (| head) sessiz çık
    sys.exit(main())
