"""Model (OpenFootball) takım eşlemesi için açık otomatik kabul kuralı — `otomatik_kural_v1` (30.11.2026).

Kullanıcı yetkisi (CLAUDE.md, 30.11): "Güvenilirliği yeterli kanıtlarla doğrulanan takım eşleştirmelerini, açıkça
tanımlanmış otomatik kabul kurallarına uygun olarak kesinleştirebilirsin; belirsiz, çelişkili ya da yalnızca arama
özetine dayananları beklet."

Kural (HEPSİ gerekli; biri bile eksikse eşleme yazılmaz, neden kaydedilir):
 K1 kimlik çapası: aynı Nesine adının aynı lig için football-data.org eşlemesi KULLANICI ONAYLI ya da 'kesin'.
 K2 aynı ad iki kaynakta: o fd adı, OpenFootball'un GÜNCEL sezon dosyasında birebir aynı yazımla var.
 K3 güncellik: bu yazımın birleşik verideki son maçı ≤ 60 gün önce (eski veri kimliği riski yok).
 K4 eşzamanlı ikinci kimlik yok: aynı Nesine adına benzeyen (≥0.6) diğer yazımların hepsi bu yazım başlamadan ÖNCE
    bitmiş (eski yazım) — iki yazım aynı dönemde maç oynamışsa iki ayrı takım olabilir → bekletilir.
 K5 fikstür: OpenFootball güncel sezon dosyasında bu takım Nesine maçındaki rakiple aynı yönde (ev/dep) eşleşiyor.
Sonuç `onayli` kayıt olarak `veri/takim_eslemeleri.json`'a eklenir; `onaylayan` alanı kuralı ve kanıtı taşır.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from fi.kaynaklar import openfootball as O
from fi.takim_adlari import TakimEslestirici, benzerlik

from . import veri as V

KURAL = "otomatik_kural_v1"
EN_FAZLA_YAS_GUN = 60


def _yazim_araliklari(lig: str, fd: list[dict]) -> dict:
    """Her takım yazımı için (ilk, son) maç tarihi: OpenFootball (bütün sezonlar) + football-data.org anlık görüntüsü."""
    ar: dict = {}

    def ekle(ad, t):
        a, b = ar.get(ad, (t, t))
        ar[ad] = (min(a, t), max(b, t))
    try:
        maclar, _ = O.lig_oku(lig)
    except Exception:                                                   # noqa: BLE001 — veri yoksa kural geçmez
        maclar = []
    for m in maclar:
        ekle(m["ev_ad"], m["tarih"])
        ekle(m["dep_ad"], m["tarih"])
    for m in fd:
        if m.get("durum") == "FINISHED":
            ekle(m["ev"], m["utc_baslama"][:10])
            ekle(m["dep"], m["utc_baslama"][:10])
    return ar


def _karsilasanlar(ad: str, fd: list[dict], of: list[dict]) -> set:
    """Bu yazımla aynı maçta rakip olarak görünen adlar — birbirleriyle oynamış iki yazım aynı takım olamaz."""
    r = {m["dep"] for m in fd if m.get("ev") == ad} | {m["ev"] for m in fd if m.get("dep") == ad}
    r |= {m.get("team2") for m in of if m.get("team1") == ad} | {m.get("team1") for m in of if m.get("team2") == ad}
    return {x for x in r if x}


def _guncel_dosya(lig: str, kok: Path | None = None) -> list[dict]:
    kok = Path(kok or O.KOK)
    sez = sorted(p.name for p in kok.iterdir() if p.is_dir() and O.SEZON_DESENI.fullmatch(p.name)
                 and (p / f"{lig}.json").exists())
    if not sez:
        return []
    return json.loads((kok / sez[-1] / f"{lig}.json").read_text(encoding="utf-8")).get("matches", [])


def degerlendir(nesine_adi: str, rakip_nesine: str, taraf: str, lig: str, fd: list[dict], simdi: datetime,
                eslestirici: TakimEslestirici | None = None, of_guncel: list[dict] | None = None,
                araliklar: dict | None = None) -> dict:
    E = eslestirici or TakimEslestirici()
    adaylar = sorted({x for r in fd for x in (r["ev"], r["dep"])})
    k: dict = {}
    fe = E.eslestir(nesine_adi, f"football-data.org:{lig}", adaylar)
    k["K1"] = {"gecti": fe.durum in ("onayli", "kesin"), "fd_esleme": fe.durum, "fd_adi": fe.kaynak_adi}
    fd_adi = fe.kaynak_adi
    of = of_guncel if of_guncel is not None else _guncel_dosya(lig)
    of_adlar = {x for m in of for x in (m.get("team1"), m.get("team2")) if x}
    k["K2"] = {"gecti": bool(fd_adi) and fd_adi in of_adlar}
    ar = araliklar if araliklar is not None else _yazim_araliklari(lig, fd)
    if fd_adi and fd_adi in ar:
        ilk, son = ar[fd_adi]
        yas = (simdi.date() - datetime.fromisoformat(son).date()).days
        k["K3"] = {"gecti": yas <= EN_FAZLA_YAS_GUN, "ilk": ilk, "son": son, "yas_gun": yas}
        diger = {a: v for a, v in ar.items() if a != fd_adi and max(benzerlik(nesine_adi, a), benzerlik(fd_adi, a)) >= 0.6}
        rakipler = _karsilasanlar(fd_adi, fd, of)
        es = {a: v for a, v in diger.items() if v[1] >= ilk and a not in rakipler}   # eşzamanlı ve hiç karşılaşmamış
        k["K4"] = {"gecti": not es, "eski_yazimlar": {a: list(v) for a, v in diger.items() if a not in es and a not in rakipler},
                   "eszamanli_ama_karsilasmis_ayri_takim": sorted(a for a in diger if a in rakipler),
                   "eszamanli": {a: list(v) for a, v in es.items()}}
    else:
        k["K3"] = {"gecti": False, "neden": "yazım birleşik veride yok"}
        k["K4"] = {"gecti": False}
    rk = E.eslestir(rakip_nesine, f"football-data.org:{lig}", adaylar)
    cift = [m for m in of if fd_adi and rk.kaynak_adi and (
        (m.get("team1"), m.get("team2")) == ((fd_adi, rk.kaynak_adi) if taraf == "ev" else (rk.kaynak_adi, fd_adi)))]
    k["K5"] = {"gecti": bool(cift), "rakip_fd": rk.kaynak_adi, "fikstur": [{"tarih": m.get("date"), "ev": m["team1"],
                                                                           "dep": m["team2"]} for m in cift][:2]}
    return {"nesine_adi": nesine_adi, "lig": lig, "kaynak_adi": fd_adi, "kabul": all(v["gecti"] for v in k.values()),
            "denetimler": k}


def uygula(maclar: list[dict], simdi: datetime | None = None, yaz: bool = True) -> list[dict]:
    """maclar: [{'nesine_ev','nesine_dep','lig'(openfootball kodu)}]. Kabul edilenleri onaylı eşleme olarak ekler."""
    simdi = simdi or datetime.now(timezone.utc)
    E = TakimEslestirici()
    sk = V.guncel_klasorleri()
    out, onb = [], {}
    for m in maclar:
        lig = m["lig"]
        if lig not in onb:
            y = next((k / f"{V.FD_KODU[lig]}.json" for k in sk if (k / f"{V.FD_KODU[lig]}.json").exists()), None)
            fd = V._json(y) if y else []
            onb[lig] = (fd, _guncel_dosya(lig), _yazim_araliklari(lig, fd))
        fd, of, ar = onb[lig]
        for taraf, ad, rakip in (("ev", m["nesine_ev"], m["nesine_dep"]), ("dep", m["nesine_dep"], m["nesine_ev"])):
            kaynak = f"openfootball:{lig}"
            mevcut = E.eslestir(ad, kaynak, sorted(ar))
            if mevcut.kullanilabilir:
                son = (ar.get(mevcut.kaynak_adi) or (None, None))[1]
                yas = (simdi.date() - datetime.fromisoformat(son).date()).days if son else None
                if yas is not None and yas <= EN_FAZLA_YAS_GUN:
                    out.append({"nesine_adi": ad, "lig": lig, "durum": "zaten_kullanilabilir",
                                "kaynak_adi": mevcut.kaynak_adi, "son_mac": son})
                    continue
                if mevcut.durum == "onayli":                         # kullanıcı onayına dokunulmaz; yalnızca raporla
                    out.append({"nesine_adi": ad, "lig": lig, "durum": "onayli_ama_eski_yazim", "kaynak_adi": mevcut.kaynak_adi,
                                "son_mac": son})
                    continue
                eski = {"mevcut_kesin": mevcut.kaynak_adi, "son_mac": son, "yas_gun": yas}   # eski yazıma 'kesin' → kural
            else:
                eski = None
            d = degerlendir(ad, rakip, taraf, lig, fd, simdi, E, of, ar)
            if eski:
                d["eski_kesin_eslesme"] = eski
            if d["kabul"] and yaz:
                kan = d["denetimler"]
                E.onay_ekle(ad, kaynak, d["kaynak_adi"], onaylayan=(
                    f"{KURAL} ({simdi:%Y-%m-%dT%H:%MZ}): fd {kan['K1']['fd_esleme']} '{d['kaynak_adi']}'; OpenFootball güncel "
                    f"sezonda aynı yazım; son maç {kan['K3']['son']} ({kan['K3']['yas_gun']} g); eski yazımlar "
                    f"{list(kan['K4']['eski_yazimlar'])} eşzamanlı değil; fikstür {kan['K5']['fikstur'][:1]}"))
                d["durum"] = "kabul_edildi"
            else:
                d["durum"] = "bekletildi" if not d["kabul"] else "kabul_edilebilir"
            out.append(d)
    return out


# ------------------------------------------------------------- otomatik_kural_fd_v1 (football-data.org fikstür hizalaması)
KURAL_FD = "otomatik_kural_fd_v1"


def fd_degerlendir(m: dict, lig: str, fd: list[dict], E: TakimEslestirici, simdi: datetime) -> dict:
    """F1 aynı UTC dakikada fd'de TEK maç ve F2 eşlenmemiş tarafın rakibi bu maçta aynı yönde kesin/onaylı eşli,
    F3 eşlenecek fd adı başka bir Nesine adına onaylı değil, F4 fd adının son maçı ≤60 gün. Hepsi gerekli."""
    u = datetime.fromisoformat(m["baslama_tr"]).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M")
    adaylar = sorted({x for r in fd for x in (r["ev"], r["dep"])})
    ev = E.eslestir(m["ev"], f"football-data.org:{lig}", adaylar)
    dep = E.eslestir(m["deplasman"], f"football-data.org:{lig}", adaylar)
    ayni = [r for r in fd if (r.get("utc_baslama") or "")[:16] == u]
    k = {"F1": {"gecti": False}, "F2": {"gecti": False}, "F3": {"gecti": False}, "F4": {"gecti": False}}
    eksik, bilinen = (("ev", m["ev"], dep), None) if not ev.kullanilabilir and dep.kullanilabilir else \
        ((("dep", m["deplasman"], ev), None) if ev.kullanilabilir and not dep.kullanilabilir else (None, None))
    if not eksik:
        return {"kabul": False, "neden": "iki taraf da eşli ya da ikisi de eşlenmemiş", "denetimler": k}
    taraf, nad, rak = eksik
    uygun = [r for r in ayni if r["dep" if taraf == "ev" else "ev"] == rak.kaynak_adi]
    k["F1"] = {"gecti": len(ayni) >= 1 and len(uygun) == 1, "ayni_dakika": len(ayni)}
    if len(uygun) != 1:
        return {"kabul": False, "nesine_adi": nad, "denetimler": k}
    hedef = uygun[0][taraf]
    k["F2"] = {"gecti": True, "rakip": rak.kaynak_adi, "fd_mac_id": uygun[0].get("kaynak_id")}
    baska = [x for x in E.kayitlar if x["kaynak"] == f"football-data.org:{lig}" and x["kaynak_adi"] == hedef
             and x["nesine_adi"] != nad]
    k["F3"] = {"gecti": not baska, "baska_nesine": [x["nesine_adi"] for x in baska]}
    son = max((r["utc_baslama"][:10] for r in fd if r.get("durum") == "FINISHED" and hedef in (r["ev"], r["dep"])), default=None)
    k["F4"] = {"gecti": bool(son) and (simdi.date() - datetime.fromisoformat(son).date()).days <= EN_FAZLA_YAS_GUN,
               "son_mac": son}
    return {"kabul": all(v["gecti"] for v in k.values()), "nesine_adi": nad, "kaynak_adi": hedef, "denetimler": k}
