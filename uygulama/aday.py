"""Faz 1 — Bütün günlük bültenin kriter kaydı (aday kaydı).

Amaç: maç seçimini tek bir ölçüte (model–piyasa farkı ya da geçmiş sıklık) bırakmadan, bültendeki HER maç için
hangi bağımsız kanıtın var olduğunu, hangisinin olmadığını ve hangisinin henüz değerlendirilmediğini kayda geçirmek.

Kurallar:
- PUAN VE AĞIRLIK YOK. Her kriter `durum` ∈ {var, yok, veri_yok, degerlendirilmedi} ile, değeri ve kaynağıyla yazılır.
  Eksik kriter olumlu varsayılmaz; "veri_yok" ve "degerlendirilmedi" açıkça görünür.
- MK-1: kayıt oransızdır. Bültenden yalnızca maç kimliği ve market ADLARINDAN türetilen market ailesi sayıları alınır;
  oran, seçenek fiyatı ya da MBS yazılmaz (`girdi.oransiz_mi` ile denetlenir).
- Değişmezlik: her çalıştırma yeni zaman damgalı dosya yazar (`x` kipi, üzerine yazma yok) + SHA-256; dizin
  `output/kararlar/<gün>/` ve `output/kararlar/kayit.jsonl`. Eski kayıtlar değiştirilmez.
- Kriterlerin önemi maça göre Claude tarafından yorumlanır; ölçülebilir bir önceliklendirme yöntemi ancak bu kayıtlar ve
  karar kayıtları birikip geçmiş maçlarda test edildikten sonra eklenir.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from fi import devre_profili as DP
from fi.girdi import oransiz_mi

from . import veri as V

SURUM = "aday_kaydi_v1"
SONUC_PAYI = timedelta(hours=3)
KARAR_KOK = V.OUTPUT / "kararlar"

# Market adından aile (yalnızca ad; oran okunmaz). Sıra önemli değil; bir market birden çok aileye girebilir.
AILELER = {
    "mac_sonucu": re.compile(r"^(Maç Sonucu|Çifte Şans)$"),
    "gol": re.compile(r"Gol Alt/Üst|Karşılıklı Gol|Gol Aralığı|Tek/Çift|İlk Golü"),
    "ilk_yari": re.compile(r"1\. Yarı|İlk Yarı"),
    "ikinci_yari": re.compile(r"2\. Yarı|Hangi Yarıda|En Çok Gol Olacak Yarı|İki Yarıda|Yarıyı"),
    "iy_ms": re.compile(r"İlk Yarı/Maç Sonucu|İlk Yarı / Maç Skoru"),
    "birlesik": re.compile(r" ve "),
    "handikap": re.compile(r"Handikap|Kaç Farkla"),
    "skor": re.compile(r"Skor"),
    "korner": re.compile(r"Korner"),
    "kart": re.compile(r"Kart"),
    "oyuncu": re.compile(r"Gol Atar|Oyuncu|Asist|Şut"),
}

# Bu aşamada sistemde kaynağı olmayan ya da web araştırmasıyla doldurulan kriterler (açıkça raporlanır).
WEB_KRITERLERI = {
    "kadro_sakatlik_ceza": "web araştırması + haber-kaydet",
    "taktik": "web araştırması (kaynaklı)",
    "motivasyon": "web araştırması (kaynaklı)",
}
KAYNAKSIZ = {"gelismis_istatistik": "xG/şut verisi için izinli ücretsiz kaynak yok"}


def _k(durum: str, deger=None, kaynak: str | None = None, not_: str | None = None) -> dict:
    assert durum in ("var", "yok", "veri_yok", "degerlendirilmedi")
    k = {"durum": durum, "deger": deger, "kaynak": kaynak}
    if not_:
        k["not"] = not_
    return k


def _turkiye(m: dict) -> bool:
    return (m.get("lig_ulke") or "").upper() == "TR" or (m.get("lig") or "").startswith("Türkiye")


def aileler(market_adlari: list[str]) -> dict:
    return {a: sum(1 for ad in market_adlari if r.search(ad or "")) for a, r in AILELER.items()}


def _anlik_zamani(ad: str) -> datetime | None:
    try:
        return datetime.strptime(ad, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _fd_verisi(kaynak_lig: str | None, kesim: datetime | None = None) -> tuple[list[dict], str | None]:
    """Ligin football-data.org anlık görüntüsü + aynı anlık görüntüdeki ŞL maçları (fikstür için).
    `kesim` verilirse kesimden önce alınmış en yeni anlık görüntü tercih edilir; yoksa en yenisi kullanılır ve maçlar
    ayrıca `once` ile süzülür."""
    if not kaynak_lig or kaynak_lig not in V.FD_KODU:
        return [], None
    klasorler = V.guncel_klasorleri()
    if kesim:
        once = [k for k in klasorler if (_anlik_zamani(k.name) or kesim) <= kesim]
        klasorler = once + [k for k in klasorler if k not in once]
    for k in klasorler:
        y = k / f"{V.FD_KODU[kaynak_lig]}.json"
        if y.exists():
            tum = list(V._json(y))
            cl = k / "CL.json"
            if cl.exists() and V.FD_KODU[kaynak_lig] != "CL":
                tum += V._json(cl)
            return tum, k.name
    return [], None


_DONDURMA_ADLARI: dict = {}


def _dondurma_adlari(lig: str) -> list[str]:
    """Dondurma kapısının kullandığı birleşik ad kümesi: OpenFootball (okunabilen bütün sezonlar) + güncel
    football-data.org anlık görüntüsü. Aynı kulübün iki yazımı (ör. 'Real Madrid' / 'Real Madrid CF') burada
    görünür ve kapıyı 'belirsiz' yapar; kriter kaydı bu durumu gizlemez. Ağ isteği yapmaz."""
    if lig in _DONDURMA_ADLARI:
        return _DONDURMA_ADLARI[lig]
    from fi.kaynaklar import openfootball as O
    adlar: set = set()
    try:
        sezonlar = [p.name for p in O.KOK.iterdir() if p.is_dir() and O.SEZON_DESENI.fullmatch(p.name)
                    and (p / f"{lig}.json").exists()]
    except FileNotFoundError:
        sezonlar = []
    for s in sezonlar:
        try:
            adlar |= {x for m in O.lig_oku(lig, sezonlar=[s])[0] for x in (m["ev_ad"], m["dep_ad"])}
        except Exception:                          # tutarsız sezon dondurmada da atlanır
            continue
    adlar |= set(V._aday_adlari(lig))
    _DONDURMA_ADLARI[lig] = sorted(adlar)
    return _DONDURMA_ADLARI[lig]


def _dondurma_kapisi(m: dict, lig: str, kesim: datetime | None = None) -> dict:
    from fi.takim_adlari import TakimEslestirici
    adlar = _dondurma_adlari(lig)
    if not adlar:
        return {"durum": "veri_yok", "neden": "OpenFootball verisi kurulu değil (deploy/kur.sh)"}
    E = TakimEslestirici(kesim=kesim)
    sonuc = {t: E.eslestir(ad, f"openfootball:{lig}", adlar) for t, ad in (("ev", m["ev"]), ("dep", m["deplasman"]))}
    sorun = {t: {"durum": e.durum, "alternatifler": e.alternatifler} for t, e in sonuc.items() if not e.kullanilabilir}
    return {"durum": "yok" if sorun else "var", "sorun": sorun,
            "eslesme": {t: e.kaynak_adi for t, e in sonuc.items() if e.kullanilabilir}}


def hazirlik_kesimde(m: dict, kesim: datetime | None) -> dict:
    """`V.hazirlik_ozeti`nin kesimli karşılığı: lig eşlemesi yalnızca `onay_utc` ≤ kesim ise, model kapsamı yalnızca
    kapsam dosyasının `uretim_utc`'si ≤ kesim ise kullanılır; takım eşlemesi kesimden önceki onaylarla denetlenir.
    Kesim yoksa mevcut davranış (V.hazirlik_ozeti) aynen kullanılır."""
    if kesim is None:
        return {**V.hazirlik_ozeti(m), "kesim": None}
    from fi import is_akisi as I
    lig = None
    yol = I.LIG_ESLEME
    if Path(yol).exists():
        for k in json.loads(Path(yol).read_text(encoding="utf-8")).get("eslemeler", []):
            if k["nesine_lig"] == m.get("lig") and (k.get("nesine_yarisma_kimligi") is None or m.get("lig_kodu") is None
                                                    or str(k["nesine_yarisma_kimligi"]) == str(m.get("lig_kodu"))):
                if k.get("onay_utc") and datetime.fromisoformat(k["onay_utc"]) <= kesim:
                    lig = k["kaynak_lig"]
                break
    kap, _ = I.kapsam_yukle()
    kapsam_tarihi = kap.get("uretim_utc")
    kapsam_var = bool(kapsam_tarihi) and datetime.fromisoformat(kapsam_tarihi) <= kesim
    modeller = [ad for ad, x in kap["modeller"].items() if lig in x.get("degerlendirme_ligleri", [])] if kapsam_var else []
    if lig is None:
        durum, neden = "hesaplanamaz", "kesim anında onaylı lig eşlemesi yok (onay_utc > kesim ya da kayıt yok)"
    elif not kapsam_var:
        durum, neden = "hesaplanamaz", f"model kapsamı kesimden sonra üretilmiş ({kapsam_tarihi}); kesim anındaki sürüm yok"
    elif not modeller:
        durum, neden = "hesaplanamaz", f"{lig} için kesim anında değerlendirilmiş model yok"
    elif lig not in V.FD_KODU:
        durum, neden = "hesaplanamaz", f"{lig} için güncel veri kaynağı yok"
    else:
        durum, neden = "hazirlanabilir", "kesim anındaki lig eşlemesi ve model kapsamı uygun"
    return {"kaynak_lig": lig, "modeller": modeller, "durum": durum, "neden": neden, "kesim": kesim.isoformat()}


def _fd_takim_adlari(m: dict, lig: str, fd: list[dict], d: dict | None, hz: dict, kesim: datetime | None) -> dict:
    if kesim is None:
        from .sunucu import _takim_adlari
        return _takim_adlari(m, d, hz)
    if d and not d.get("hata"):                       # kesimden önce dondurulmuş tahmin: o anki eşleşme
        t = d.get("tahmin") or {}
        ad = {taraf: (t.get(f"{taraf}_esleme") or {}).get("kaynak_adi") for taraf in ("ev", "dep")}
        if all(ad.values()):
            return ad
    from fi.takim_adlari import TakimEslestirici
    E = TakimEslestirici(kesim=kesim)
    adaylar = sorted({x for r in fd for x in (r["ev"], r["dep"])})
    out = {}
    for taraf, ad in (("ev", m["ev"]), ("dep", m["deplasman"])):
        e = E.eslestir(ad, f"football-data.org:{lig}", adaylar)
        if e.kullanilabilir:
            out[taraf] = e.kaynak_adi
    return out


def mac_kriterleri(m: dict, market_adlari: list[str], simdi: datetime, fd_onbellek: dict,
                   kesim: datetime | None = None) -> dict:
    """Tek maç için kriter kaydı (oransız). `kesim` verilirse (geçmiş tarih testi) kesimden sonra oluşmuş hiçbir kayıt
    ya da maç sonucu kullanılmaz: donmuş tahmin, haber araştırması ve football-data.org maçları kesimle süzülür."""
    baslama = datetime.fromisoformat(m["baslama_tr"])
    kayit = {"kod": m["kod"], "lig": m.get("lig"), "lig_ulke": m.get("lig_ulke"), "karsilasma": m.get("karsilasma"),
             "baslama_tr": m["baslama_tr"], "kapsam": "taranir", "kriterler": {}}
    if _turkiye(m):
        kayit["kapsam"] = "haric:turkiye"
    elif baslama <= simdi:
        kayit["kapsam"] = "haric:basladi"
    kr = kayit["kriterler"]
    pa = aileler(market_adlari)
    kr["pazar_derinligi"] = _k("var" if market_adlari else "yok",
                               {"sayi": len(market_adlari), "aileler": pa}, "Nesine bülteni (yalnızca market adları)")
    if kayit["kapsam"] != "taranir":
        return kayit

    hz = hazirlik_kesimde(m, kesim)
    lig = hz.get("kaynak_lig")
    kr["lig_eslemesi"] = _k("var" if lig else "yok", lig, "veri/lig_eslemeleri.json"
                            + (" (kesim anındaki onaylar)" if kesim else ""))
    kr["bagimsiz_model"] = _k("var" if hz["durum"] == "hazirlanabilir" else "yok",
                              {"durum": hz["durum"], "modeller": hz["modeller"]}, "veri/model_kapsami.json", hz["neden"])
    if hz["durum"] == "hazirlanabilir":
        kp = _dondurma_kapisi(m, lig, kesim)
        kr["takim_eslemesi_dondurma"] = _k(kp["durum"], kp, "OpenFootball + football-data.org birleşik adları",
                                           "dondurma kapısı takım eşlemesini belirsiz bulur; kullanıcı onayı gerekir"
                                           if kp["durum"] == "yok" else None)
        if kp["durum"] == "yok":
            kr["bagimsiz_model"] = _k("yok", {"durum": "takim_onayi_gerekli", "modeller": hz["modeller"]},
                                      "veri/model_kapsami.json + dondurma kapısı",
                                      "lig ve model uygun, ancak birleşik veride takım eşlemesi belirsiz")
    d = V.donmus_bul(m["kod"])
    if d and kesim and datetime.fromisoformat(d["dondurma_utc"]) > kesim:
        d = None                                            # kesimden sonra dondurulmuş: o anda yoktu
    kr["donmus_tahmin"] = _k("var" if d and not d.get("hata") else "yok",
                             {"sha256": d.get("sha256"), "dondurma_utc": d.get("dondurma_utc"),
                              "model": (d.get("tahmin") or {}).get("model_adi")} if d and not d.get("hata") else None,
                             "output/tahminler")
    hr = V.haber_raporlari(m["kod"])
    if kesim:
        hr = [h for h in hr if h.get("kayit_utc") and datetime.fromisoformat(h["kayit_utc"]) <= kesim]
    kr["haber_arastirmasi"] = _k("var" if hr else "yok", {"surum": len(hr), "en_yeni": hr[0]["surum"]} if hr else None,
                                 "output/arastirma/genis_pilot")
    for ad, nasil in WEB_KRITERLERI.items():
        kr[ad] = _k("degerlendirilmedi", None, nasil)
    for ad, neden in KAYNAKSIZ.items():
        kr[ad] = _k("veri_yok", None, None, neden)

    if lig not in fd_onbellek:
        fd_onbellek[lig] = _fd_verisi(lig, kesim)
    fd, anlik = fd_onbellek[lig]
    if not fd:
        for ad in ("takim_eslemesi_fd", "sezon_gucu", "devre_profili", "fikstur", "couk_istatistik"):
            kr[ad] = _k("veri_yok", None, None, "lig football-data.org kapsamında değil ya da anlık görüntü yok")
        kr["couk_istatistik"] = _couk_onayli_kriter(m, fd_onbellek.get("__couk_sonuc__"), baslama, kesim)
        return kayit
    adlar = _fd_takim_adlari(m, lig, fd, d if d and not d.get("hata") else None, hz, kesim)
    eksik = [t for t in ("ev", "dep") if t not in adlar]
    kr["takim_eslemesi_fd"] = _k("yok" if eksik else "var", adlar, f"football-data.org {anlik}",
                                 f"kesin/onaylı değil: {eksik}" if eksik else None)
    if eksik:
        for ad in ("sezon_gucu", "devre_profili", "fikstur", "couk_istatistik"):
            kr[ad] = _k("veri_yok", None, None, "takım eşlemesi kesin değil")
        return kayit
    # kesim varsa: kesimden 3 saat önce başlamamış maçın sonucu kesim anında kesin değildi → sayılmaz (sızıntı önleme)
    once = (min(baslama, kesim - SONUC_PAYI) if kesim else baslama).astimezone(timezone.utc).isoformat()
    lig_kodu = V.FD_KODU[lig]
    tb = DP.tablo(fd, yarisma=lig_kodu, once=once)
    kr["sezon_gucu"] = _k("var" if all(adlar[t] in tb for t in ("ev", "dep")) else "veri_yok",
                          {**{t: tb.get(adlar[t]) for t in ("ev", "dep")}, "takim_sayisi": len(tb)},
                          f"football-data.org {lig_kodu} {anlik}")
    prof = {"ev_ic_saha": DP.profil(fd, adlar["ev"], "ev", 10, once),
            "ev_tumu": DP.profil(fd, adlar["ev"], None, 10, once),
            "dep_deplasman": DP.profil(fd, adlar["dep"], "dep", 10, once),
            "dep_tumu": DP.profil(fd, adlar["dep"], None, 10, once)}
    kr["devre_profili"] = _k("var" if all(p["n"] for p in prof.values()) else "veri_yok",
                             {k: {"n": p["n"], "iy_skoru_eksik": p["iy_skoru_eksik"], "sayilar": p["sayilar"],
                                  "iy_ms": p["iy_ms"]} for k, p in prof.items()},
                             f"football-data.org {anlik} (lig + ŞL, maç bazında İY skoru)",
                             "olay sayısı (sayi/n); olasılık değildir")
    fk = {}
    for t in ("ev", "dep"):
        s = DP.son_mac_utc(fd, adlar[t], once)
        fk[t] = {"son_mac_utc": s, "gun": None if not s else
                 round((baslama - datetime.fromisoformat(s)).total_seconds() / 86400, 1)}
    kr["fikstur"] = _k("var" if all(v["son_mac_utc"] for v in fk.values()) else "veri_yok", fk,
                       f"football-data.org {anlik} (yalnızca lig + ŞL; diğer kupalar görünmez)")
    kr["couk_istatistik"] = _couk_kriteri(fd_onbellek.get("__couk__") or {}, lig_kodu, adlar, fd, once)
    kr["karsit_sinyal_bayraklari"] = karsit_bayraklar(kr)
    from . import surpriz_inceleme as SI
    kr["surpriz_sinyalleri"] = SI.on_sinyaller(kr, fd_onbellek.setdefault("__surpriz_ozet__", SI.mekanizma_ozeti()))
    return kayit


def karsit_bayraklar(kr: dict) -> dict:
    """Kaynaklar arası çelişki / alternatif açıklama bayrakları (puan değil, maddi değil; 'bağlam' kanıtı).
    Puan tablosu (fd) ile xG üstünlüğü (co.uk) aynı yönü göstermiyorsa ya da gol/xG sapması büyükse işaretlenir.
    Eşikler geçicidir ve doğrulanmamıştır; kararı değiştirmez."""
    sg, cu = kr.get("sezon_gucu") or {}, kr.get("couk_istatistik") or {}
    if sg.get("durum") != "var" or cu.get("durum") != "var":
        return _k("veri_yok", None, None, "sezon_gucu ve couk_istatistik birlikte gerekli")
    takim_sayisi = sg["deger"].get("takim_sayisi") or 0
    if takim_sayisi < 2:
        return _k("veri_yok", None, None, "lig takım sayısı bilinmiyor")
    b = []
    for t, anahtar in (("ev", "ev_tumu"), ("dep", "dep_tumu")):
        s, c = sg["deger"][t], cu["deger"][anahtar]
        n = c.get("xg_n") or 0
        if not n:
            continue
        ust_yari = s["sira"] <= takim_sayisi // 2
        if ust_yari and c["xg_lehine"] * 2 < n:
            b.append({"taraf": t, "bayrak": "sira_xg_ile_desteklenmiyor", "sira": s["sira"], "xg_lehine": f"{c['xg_lehine']}/{n}"})
        if not ust_yari and c["xg_lehine"] * 2 > n:
            b.append({"taraf": t, "bayrak": "kotu_sira_iyi_xg", "sira": s["sira"], "xg_lehine": f"{c['xg_lehine']}/{n}"})
        if c["gol_xg_ustu"] * 10 >= 7 * n:
            b.append({"taraf": t, "bayrak": "gol_xg_ustu_sapma", "gol_xg_ustu": f"{c['gol_xg_ustu']}/{n}",
                      "alternatif": "bitirici kalite / küçük örneklem / şans"})
    deger = {"bayraklar": b, "eski_veri": bool(cu["deger"].get("eski_veri"))}
    return _k("var" if b else "yok", deger, "football-data.org sıra + football-data.co.uk xG (tek kaynak)",
              "bağlam; maddi değil; olay sayısı; geçici eşikler (sıra üst yarı, xG lehine < yarı, gol>xG ≥ 7/10)")


COUK_GECIKME_ESIGI_GUN = 14          # geçici, doğrulanmamış eşik (yalnızca işaret; kararı değiştirmez)


def _couk_onayli_kriter(m: dict, yukleyici, baslama: datetime, kesim: datetime | None) -> dict:
    """fd dışı ligler: yalnızca KULLANICI ONAYLI co.uk eşlemesiyle (veri/couk_eslemeleri.json) olay sayıları."""
    from . import couk_kimlik as CK
    on = CK.onayli(kesim=kesim).get(m.get("lig"))
    if not on:
        return _k("veri_yok", None, None, "fd kapsamı yok; co.uk eşlemesi onaylı değil (öneri: sohbet couk-oneri)")
    if kesim is not None or yukleyici is None:
        return _k("veri_yok", {"couk_lig": on["couk_lig"]}, None, "co.uk geçmiş testte kullanılmaz / yüklenmedi")
    cadi = {"ev": on["takimlar"].get(m["ev"]), "dep": on["takimlar"].get(m["deplasman"])}
    disi = {t: (on.get("kullanim_disi") or {}).get(ad) for t, ad in (("ev", m["ev"]), ("dep", m["deplasman"]))}
    if any(disi.values()):
        return _k("veri_yok", {"couk_lig": on["couk_lig"], "kullanim_disi": disi}, None,
                  "eşleme denetimde kullanım dışı bırakıldı (ikinci kaynak bekliyor)")
    if not all(cadi.values()):
        return _k("veri_yok", {"couk_lig": on["couk_lig"], "couk_adi": cadi}, None, "takım co.uk eşlemesi onaylı değil")
    try:
        sonuc = yukleyici(on["couk_lig"])
    except Exception as e:                                                  # noqa: BLE001
        return _k("veri_yok", None, None, f"co.uk okunamadı ({type(e).__name__})")
    tarih = baslama.astimezone(timezone.utc).date().isoformat()
    deger = {"couk_lig": on["couk_lig"], "couk_adi": cadi, "onay_utc": on["onay_utc"],
             "ev_ic_saha": CK.sayimlar(sonuc, cadi["ev"], "ev", tarih), "ev_tumu": CK.sayimlar(sonuc, cadi["ev"], None, tarih),
             "dep_deplasman": CK.sayimlar(sonuc, cadi["dep"], "dep", tarih),
             "dep_tumu": CK.sayimlar(sonuc, cadi["dep"], None, tarih)}
    yas = [(baslama.date() - datetime.fromisoformat(deger[t]["son_mac"]).date()).days if deger[t]["son_mac"] else None
           for t in ("ev_tumu", "dep_tumu")]
    deger["son_mac_yasi_gun"] = yas
    tamam = all(deger[t]["n"] for t in ("ev_tumu", "dep_tumu")) and all(y is not None and y <= CK.EN_FAZLA_YAS_GUN for y in yas)
    bicim = "İY/xG/korner/kart dahil" if "|" not in on["couk_lig"] else "yalnızca maç sonu"
    return _k("var" if tamam else "veri_yok", deger, f"football-data.co.uk {on['couk_lig']} ({bicim}; tek kaynak; "
              "kullanıcı onaylı eşleme)", "olay sayısı (sayi/n); olasılık değildir")


def _couk_kriteri(paketler: dict, lig_kodu: str, adlar: dict, fd: list[dict], once: str) -> dict:
    """co.uk maç bazında xG / korner / kart olay sayıları (olasılık değil). İY burada YOK: devre_profili ile aynı bilgi
    (çift sayım önlenir). Kimlik: co.uk↔fd ad haritası skor+tarih hizalamasından (couk_veri.ad_haritasi)."""
    from . import couk_veri as C
    p = paketler.get(lig_kodu)
    if lig_kodu not in C.FD_KOD:
        return _k("veri_yok", None, None, "lig co.uk ana lig dosyalarında yok (yalnızca 8 ana lig xG/korner/kart verir)")
    if not p:
        return _k("veri_yok", None, None, "co.uk paketi yüklenmedi (sohbet aday --couk)")
    ters = {v["fd_adi"]: ad for ad, v in p["harita"]["harita"].items()}
    cadi = {t: ters.get(adlar[t]) for t in ("ev", "dep")}
    if not all(cadi.values()):
        return _k("veri_yok", {"couk_adi": cadi}, None, "co.uk ad hizalaması kesin değil (skor+tarih oyu yetersiz/çelişkili)")
    tarih = once[:10]
    son = p["veri"]["son_tarih"]
    fd_sonra = {t: sum(1 for m in fd if m.get("durum") == "FINISHED" and son and son < m["utc_baslama"][:10] < tarih
                       and adlar[t] in (m["ev"], m["dep"]) and m.get("yarisma") in (None, lig_kodu)) for t in ("ev", "dep")}
    deger = {"couk_adi": cadi, "couk_son_tarih": son, "couk_sha256": p["veri"]["sha256"],
             "couk_indirme_utc": p["veri"]["indirme_utc"], "couk_disi_son_maclar": fd_sonra,
             "ev_ic_saha": C.takim_sayimlari(p["veri"]["maclar"], cadi["ev"], "ev", tarih),
             "ev_tumu": C.takim_sayimlari(p["veri"]["maclar"], cadi["ev"], None, tarih),
             "dep_deplasman": C.takim_sayimlari(p["veri"]["maclar"], cadi["dep"], "dep", tarih),
             "dep_tumu": C.takim_sayimlari(p["veri"]["maclar"], cadi["dep"], None, tarih)}
    tamam = all(deger[k].get("n") and deger[k].get("xg_n") for k in ("ev_tumu", "dep_tumu"))
    gec = (date.fromisoformat(tarih) - date.fromisoformat(son)).days if son else None
    deger["couk_gecikme_gun"] = gec
    deger["eski_veri"] = gec is None or gec > COUK_GECIKME_ESIGI_GUN or any(fd_sonra.values())
    if deger["eski_veri"]:
        neden = ("co.uk'de eksik lig maçı var (fd'de sonrasında oynanmış: " + str(fd_sonra) + ")" if any(fd_sonra.values())
                 else "fd de bu tarihten sonra lig maçı göstermiyor (lig arası olası; kupa/milli maçlar görünmez)")
        deger["eski_veri_notu"] = (f"co.uk son maçı {gec} gün önce; {neden}: güncel performans hakkında güçlü çıkarım "
                                   "yapılmaz (yalnızca o tarihe kadarki olay sayısı)")
    return _k("var" if tamam else "veri_yok", deger, f"football-data.co.uk {lig_kodu}→{C.FD_KOD[lig_kodu]} (tek kaynak: "
              "xG/korner/kart için bağımsız ikinci kaynak yok)", "olay sayısı (sayi/n); olasılık değildir; co.uk haftalık "
              "gecikmeli — couk_disi_son_maclar bu gecikmeyi gösterir")


class KesimHatasi(ValueError):
    pass


def _fotmob_form(m: dict, fk: list[dict], kesim: datetime | None) -> dict:
    """V2: FotMob lig fikstüründen (tek sayfa) form ve tablo — maç bazında İY/xG yok (onlar `fotmob KOD`)."""
    from fi.kaynaklar import fotmob as FM
    utc = datetime.fromisoformat(m["baslama_tr"]).astimezone(timezone.utc)
    h = FM.fikstur_hizala(fk, utc.strftime("%Y-%m-%dT%H:%M"), m["ev"], m["deplasman"])
    if h["durum"] != "hizali":
        return _k("veri_yok", {"hizalama": h["durum"]}, "FotMob lig sayfası", "maç fikstüre hizalanamadı")
    sinir = (min(utc, kesim - SONUC_PAYI) if kesim else utc).strftime("%Y-%m-%dT%H:%M")
    hm = h["mac"]
    satir = [r for r in (FM.fd_bicimi({**x, "bitti": x["bitti"] and not x["iptal"]}) for x in fk if x["bitti"]
                         and (x.get("utc") or "") < sinir) if r]
    tb = DP.tablo(satir, once=None, asama="REGULAR_SEASON")
    def form(ad, saha):
        z = sorted([r for r in satir if ad in (r["ev"], r["dep"]) and (saha is None or r[saha] == ad)],
                   key=lambda r: r["utc_baslama"])[-10:]
        g = sum((r["normal_sure_ev"] > r["normal_sure_dep"]) if r["ev"] == ad else (r["normal_sure_dep"] > r["normal_sure_ev"]) for r in z)
        b = sum(r["normal_sure_ev"] == r["normal_sure_dep"] for r in z)
        at = sum(r["normal_sure_ev"] if r["ev"] == ad else r["normal_sure_dep"] for r in z)
        ye = sum(r["normal_sure_dep"] if r["ev"] == ad else r["normal_sure_ev"] for r in z)
        kg = sum(r["normal_sure_ev"] > 0 and r["normal_sure_dep"] > 0 for r in z)
        u25 = sum(r["normal_sure_ev"] + r["normal_sure_dep"] >= 3 for r in z)
        return {"n": len(z), "G": g, "B": b, "M": len(z) - g - b, "atilan": at, "yenilen": ye, "kg": kg, "ust_2_5": u25}
    deger = {"hizalama": h["kanit"], "fotmob_mac_id": hm["id"],
             "ev": {"ad": hm["ev"], "sira": (tb.get(hm["ev"]) or {}).get("sira"), "son10": form(hm["ev"], None),
                    "ic_saha": form(hm["ev"], "ev")},
             "dep": {"ad": hm["dep"], "sira": (tb.get(hm["dep"]) or {}).get("sira"), "son10": form(hm["dep"], None),
                     "deplasman": form(hm["dep"], "dep")}}
    tamam = deger["ev"]["son10"]["n"] and deger["dep"]["son10"]["n"]
    return _k("var" if tamam else "veri_yok", deger, "FotMob lig sayfası (yalnızca maç sonu skoru; İY/xG için `fotmob KOD`)",
              "kimlik: fikstür hizalaması; lig içi maçlar (kupa/Avrupa yok); olay sayısı, olasılık değil")


def fotmob_kriterleri(maclar: list[dict], klasor: Path, ist, kesim: datetime | None = None) -> dict:
    """Kriter kaydına `fotmob_form` ekler (FotMob lig eşlemesi olan liglerde; lig başına tek sayfa, önbellekli)."""
    from fi.kaynaklar import fotmob as FM
    from . import fotmob_arastirma as FA
    if getattr(ist, "izin_denetimi", True) and FM.kaynak_izni().get("durum") != "acik":
        for k in maclar:
            if k["kapsam"] == "taranir":
                k["kriterler"]["fotmob_form"] = _k("veri_yok", None, None,
                                                   "FotMob kapalı: kullanım koşulları otomatik veri alımını yasaklıyor "
                                                   "(veri/kaynak_izinleri.json)")
        return {"durum": "kapali", "neden": "FotMob kullanım koşulları (30.11)"}
    ligler = FA._lig_dosyasi()["ligler"]
    nes = {x["kod"]: x for x in V.bulten_maclari(klasor)}
    fk_onbellek, r = {}, {"eklenen": 0, "hizalanamayan": 0, "lig_yok": 0, "hata": []}
    for k in maclar:
        if k["kapsam"] != "taranir":
            continue
        e = ligler.get(k["lig"])
        if not e or (kesim and datetime.fromisoformat(e["tarih"]) > kesim):
            k["kriterler"]["fotmob_form"] = _k("veri_yok", None, None, "FotMob lig eşlemesi yok"
                                               + (" (kesim anında)" if e else ""))
            r["lig_yok"] += 1
            continue
        if e["fotmob_id"] not in fk_onbellek:
            try:
                fk_onbellek[e["fotmob_id"]] = FM.lig_fiksturu(ist.sayfa(f"/leagues/{e['fotmob_id']}/fixtures/x"))["maclar"]
            except FM.FotmobHatasi as ex:
                fk_onbellek[e["fotmob_id"]] = None
                r["hata"].append(str(ex)[:100])
        fk = fk_onbellek[e["fotmob_id"]]
        if fk is None:
            k["kriterler"]["fotmob_form"] = _k("veri_yok", None, None, "FotMob lig sayfası okunamadı")
            continue
        k["kriterler"]["fotmob_form"] = _fotmob_form(nes[k["kod"]], fk, kesim)
        r["eklenen" if k["kriterler"]["fotmob_form"]["durum"] == "var" else "hizalanamayan"] += 1
    return r


def kriter_kaydi(gun: str, klasor: Path, simdi: datetime | None = None, kesim: datetime | None = None,
                 fotmob_ist=None, couk_paketleri: dict | None = None) -> dict:
    """`kesim`: geçmiş tarihte araştırma testi için açık veri kesim zamanı (UTC). Verilirse 'şimdi' = kesim kabul edilir,
    kesimden sonra çekilmiş bülten reddedilir ve kesimden sonraki hiçbir kayıt/sonuç kullanılmaz (sızıntı önleme)."""
    if kesim is not None:
        if kesim.tzinfo is None:
            raise KesimHatasi("kesim saat dilimli olmalı (ör. 2026-11-28T01:20:00+00:00)")
        simdi = kesim
    simdi = simdi or datetime.now(timezone.utc)
    ham = V._json(Path(klasor) / "mac_oncesi.json")
    cekim = (ham.get("kaynak") or {}).get("cekim_utc")
    if kesim is not None and (not cekim or datetime.fromisoformat(cekim) > kesim):
        raise KesimHatasi(f"bülten {Path(klasor).name} kesimden sonra çekilmiş ({cekim}); geçmiş test için kesimden önceki bülten gerekir")
    kodlar = {m["kod"] for m in V.gunun_maclari(klasor, gun)}
    adlar = {m["kod"]: [mk.get("market_adi") for mk in (m.get("marketler") or [])] for m in ham.get("futbol", [])}
    if kesim is not None:
        couk_paketleri = None      # co.uk satırlarının yayın zamanı bilinmiyor (haftalık güncelleme) → geçmiş testte kullanılmaz
    fd_onbellek: dict = {"__couk__": couk_paketleri or {}}
    if couk_paketleri is not None:                       # co.uk etkin (canlı kayıt): onaylı fd dışı ligler için yükleyici
        from . import couk_kimlik as CK
        fd_onbellek["__couk_sonuc__"] = CK.sonuc_dosyasi
    maclar = [mac_kriterleri(m, adlar.get(m["kod"], []), simdi, fd_onbellek, kesim)
              for m in sorted(V.bulten_maclari(klasor), key=lambda x: x["baslama_tr"]) if m["kod"] in kodlar]
    fotmob_ozeti = fotmob_kriterleri(maclar, klasor, fotmob_ist, kesim) if fotmob_ist is not None else None
    kayit = {"surum": SURUM, "gun": gun, "olusturma_utc": simdi.isoformat(timespec="seconds"),
             "bulten": Path(klasor).name, "bulten_cekim_utc": (ham.get("kaynak") or {}).get("cekim_utc"),
             "kesim_utc": kesim.isoformat(timespec="seconds") if kesim else None, "gecmis_test": kesim is not None,
             "kesim_notu": ("maç sonuçları kesimden 3 saat öncesine kadar; donmuş tahmin ve haber kaydı kesime kadar; "
                            "lig/takım eşleşmeleri yalnızca onay zamanı kesimden önce olanlar; model kapsamı yalnızca "
                            "üretim zamanı kesimden önceyse") if kesim else None,
             "mac_sayisi": len(maclar), "fotmob": fotmob_ozeti,
             "couk": {k: {"son_tarih": p["veri"]["son_tarih"], "sha256": p["veri"]["sha256"],
                          "esli_takim": len(p["harita"]["harita"]), "belirsiz_takim": sorted(p["harita"]["belirsiz"])}
                      for k, p in (couk_paketleri or {}).items()} or None,
             "kapsam_sayilari": {k: sum(1 for x in maclar if x["kapsam"] == k) for k in
                                 sorted({x["kapsam"] for x in maclar})},
             "ilke": "puan/ağırlık yok; eksik kriter olumlu sayılmaz; olay sayıları olasılık değildir; oransız (MK-1)",
             "maclar": maclar}
    oransiz_mi(kayit, "aday_kaydi")
    return kayit


def _kanonik(o) -> bytes:
    return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def degismez_yaz(kayit: dict, ad_on_eki: str, kok: Path | None = None) -> dict:
    """Yeni dosyayı `x` kipinde yazar (var olanın üzerine asla yazmaz) + SHA-256 + kayit.jsonl satırı."""
    kok = Path(kok) if kok is not None else KARAR_KOK
    gun = kayit["gun"]
    zaman = datetime.fromisoformat(kayit["olusturma_utc"]).strftime("%Y%m%dT%H%M%SZ")
    hedef = Path(kok) / gun / f"{ad_on_eki}_{zaman}.json"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    oz = hashlib.sha256(_kanonik(kayit)).hexdigest()
    with open(hedef, "x", encoding="utf-8") as f:
        json.dump({**kayit, "sha256": oz}, f, ensure_ascii=False, indent=1)
    with open(hedef.with_suffix(".sha256"), "x", encoding="utf-8") as f:
        f.write(f"{oz}  {hedef.name}\n")
    satir = {"dosya": str(hedef.relative_to(kok)), "sha256": oz, "tur": ad_on_eki, "gun": gun,
             "olusturma_utc": kayit["olusturma_utc"]}
    with open(Path(kok) / "kayit.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(satir, ensure_ascii=False) + "\n")
    return {"yol": hedef, "sha256": oz}


def degismez_oku(yol: Path) -> dict:
    k = json.loads(Path(yol).read_text(encoding="utf-8"))
    oz = k.pop("sha256")
    if hashlib.sha256(_kanonik(k)).hexdigest() != oz:
        raise ValueError(f"kayıt değiştirilmiş: SHA-256 uyuşmuyor ({yol})")
    k["sha256"] = oz
    return k
