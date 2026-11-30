"""co.uk kapsamını football-data.org dışı liglere genişletme: Nesine maçı ↔ co.uk fikstür hizalaması, kimlik kanıtı ve
YALNIZCA ONAY BEKLEYEN eşleme önerileri (30.11.2026).

Kural (CLAUDE.md, takım eşleştirmesi): otomatik onay yok. Bu modül öneri ve kanıt üretir; onaylı eşlemeler
`veri/couk_eslemeleri.json` dosyasına yalnızca kullanıcı onayıyla (`sohbet couk-onay`) yazılır. Kriter kaydı yalnızca
onaylı eşlemeleri kullanır.

Kimlik kanıtı (hepsi birlikte):
1. co.uk fikstüründe aynı başlama dakikası (co.uk saati Europe/London → UTC; Nesine TR → UTC) ve aynı lig dosyası;
2. iki taraf adının uyumu (`ad_uyumu`) ve o dakikada o ligde TEK aday;
3. co.uk adları aynı ligin bu sezonki sonuç dosyasında var (takım o ligde oynuyor) ve son maçı ≤ 60 gün önce;
4. ev/deplasman yönü aynı (ters yön = kanıt değil).
Oran sütunları hiç okunmaz (fikstür okuyucusu yalnızca kimlik sütunlarını alır; MK-1).
"""
from __future__ import annotations

import csv
import io
import json
import time
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from fi.girdi import oransiz_mi
from fi.kaynaklar import footballdata as FDC

from . import veri as V

LONDRA = ZoneInfo("Europe/London")
SEZON = "2627"
ONBELLEK = V.OUTPUT / "onbellek" / "footballdata_couk"
UA = "football-intelligence-research/1.0 (kisisel, ticari olmayan arastirma)"
TAZE_SAAT = 12
ESLEME_DOSYASI = V.KOK / "veri" / "couk_eslemeleri.json"
ESIK_UYUM, ESIK_TEK_TARAF = 0.6, 0.9
EN_FAZLA_YAS_GUN = 60
# Ana biçimli (İY/xG/korner/kart) bölümler; fd kapsamındaki 8 lig `couk_veri` ile işlenir.
ANA_BOLUMLER = ["E0", "E1", "E2", "E3", "EC", "SC0", "SC1", "SC2", "SC3", "D1", "D2", "I1", "I2", "SP1", "SP2",
                "F1", "F2", "N1", "B1", "P1", "T1", "G1"]
# Ek biçimli (yalnızca maç sonu) ülke dosyaları: (ülke kodu, co.uk Country, League)
EK_LIGLER = {"POL": ("Poland", "Ekstraklasa"), "ROU": ("Romania", "Superliga"), "NOR": ("Norway", "Eliteserien"),
             "DNK": ("Denmark", "Superliga"), "MEX": ("Mexico", "Liga MX"), "RUS": ("Russia", "Premier League"),
             "ARG": ("Argentina", "Liga Profesional"), "AUT": ("Austria", "Bundesliga"), "BRA": ("Brazil", "Serie A"),
             "CHN": ("China", "Super League"), "FIN": ("Finland", "Veikkausliiga"), "IRL": ("Ireland", "Premier Division"),
             "JPN": ("Japan", "J1 League"), "SWE": ("Sweden", "Allsvenskan"), "SWZ": ("Switzerland", "Super League"),
             "USA": ("USA", "MLS")}


# Nesine'deki Türkçe yer adları (exonym) → kaynak dillerindeki yazım. YALNIZCA ad uyumu hesabında kullanılır; kimlik
# kanıtı tek başına değildir (aynı dakika + tek aday + diğer denetimler yine gerekir).
TR_YER_ADLARI = {"bükreş": "bucuresti", "bukres": "bucuresti", "moskova": "moscow", "münih": "munchen",
                 "lizbon": "lisboa", "belgrad": "beograd", "atina": "athens", "varşova": "warszawa", "prag": "praha",
                 "kopenhag": "kobenhavn", "viyana": "wien", "kiev": "kyiv", "sofya": "sofia", "bükreş.": "bucuresti"}


def _tr_yer(ad: str) -> str:
    import re as _re
    return _re.sub(r"[^\W\d_]+", lambda x: TR_YER_ADLARI.get(x.group(0).casefold(), x.group(0)), ad or "")


def ad_uyumu(a: str, b: str, benzerlik=None) -> float:
    """fotmob.ad_uyumu (saf dize işlevi; ağ yok) + Türkçe yer adı çevirisi; büyüğü alınır."""
    from fi.kaynaklar.fotmob import ad_uyumu as _au
    return max(_au(a, b, benzerlik), _au(_tr_yer(a), b, benzerlik))


def _getir(yol_url: str, ad: str, kok: Path | None, acici, taze_saat: float) -> str:
    kok = Path(kok) if kok else ONBELLEK
    yol = kok / ad
    if yol.exists() and (time.time() - yol.stat().st_mtime) / 3600 < taze_saat:
        return yol.read_text(encoding="utf-8-sig")
    url = f"{FDC.TABAN}/{yol_url}"
    if acici:
        ham = acici(url)
    else:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40) as y:
            ham = y.read()
    metin = ham.decode("utf-8-sig")
    kok.mkdir(parents=True, exist_ok=True)
    yol.write_text(metin, encoding="utf-8")
    return metin


def _utc(tarih_gg_aa_yyyy: str, saat: str) -> str | None:
    try:
        d = datetime.strptime(f"{tarih_gg_aa_yyyy} {saat or '00:00'}", "%d/%m/%Y %H:%M")
    except ValueError:
        try:
            d = datetime.strptime(f"{tarih_gg_aa_yyyy} {saat or '00:00'}", "%d/%m/%y %H:%M")
        except ValueError:
            return None
    return d.replace(tzinfo=LONDRA).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M")


def fikstur_ayristir(metin: str) -> list[dict]:
    """Yalnızca kimlik sütunları: lig kimliği, UTC başlama, ev, deplasman. Oran sütunları okunmaz."""
    out = []
    for r in csv.DictReader(io.StringIO(metin)):
        if r.get("Div"):
            lig, ev, dep = r["Div"], r.get("HomeTeam"), r.get("AwayTeam")
        elif r.get("Country"):
            lig, ev, dep = f"{r['Country']}|{r.get('League')}", r.get("Home"), r.get("Away")
        else:
            continue
        u = _utc(r.get("Date") or "", r.get("Time") or "")
        if u and ev and dep:
            out.append({"couk_lig": lig, "utc": u, "ev": ev.strip(), "dep": dep.strip()})
    return out


def fiksturler(kok=None, acici=None, taze_saat=TAZE_SAAT) -> list[dict]:
    return (fikstur_ayristir(_getir("fixtures.csv", "fixtures.csv", kok, acici, taze_saat))
            + fikstur_ayristir(_getir("new_league_fixtures.csv", "new_league_fixtures.csv", kok, acici, taze_saat)))


def sonuc_dosyasi(couk_lig: str, kok=None, acici=None, taze_saat=TAZE_SAAT) -> list[dict]:
    """Bu sezonun sonuçları (ana: bölüm dosyası; ek: ülke dosyası, son sezon süzülür)."""
    if "|" not in couk_lig:
        return FDC.ayristir(_getir(f"mmz4281/{SEZON}/{couk_lig}.csv", f"{SEZON}_{couk_lig}.csv", kok, acici,
                                   taze_saat))["maclar"]
    kod = next((k for k, (u, l) in EK_LIGLER.items() if f"{u}|{l}" == couk_lig), None)
    if not kod:
        return []
    m = [x for x in FDC.ayristir(_getir(f"new/{kod}.csv", f"ek_{kod}.csv", kok, acici, taze_saat))["maclar"]
         if f"{x.get('ulke')}|{x.get('lig')}" == couk_lig]
    son = max((x.get("sezon") or "" for x in m), default="")
    return [x for x in m if x.get("sezon") == son]


def _nesine_utc(m: dict) -> str:
    return datetime.fromisoformat(m["baslama_tr"]).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M")


def hizala(m: dict, fikstur: list[dict], benzerlik=None) -> dict:
    """Tek Nesine maçı için co.uk fikstür adayı. Dönüş: {'durum': 'tek_aday'|'aday_yok'|'belirsiz', ...}."""
    u = _nesine_utc(m)
    ayni = [f for f in fikstur if f["utc"] == u]
    puanli = []
    for f in ayni:
        e, d = ad_uyumu(m["ev"], f["ev"], benzerlik), ad_uyumu(m["deplasman"], f["dep"], benzerlik)
        if (e >= ESIK_UYUM and d >= ESIK_UYUM) or max(e, d) >= ESIK_TEK_TARAF:
            puanli.append({**f, "ev_uyum": round(e, 2), "dep_uyum": round(d, 2)})
    if not puanli:
        return {"durum": "aday_yok", "utc": u, "ayni_dakika": len(ayni)}
    if len(puanli) > 1:
        return {"durum": "belirsiz", "utc": u, "adaylar": puanli}
    return {"durum": "tek_aday", "utc": u, "aday": puanli[0]}


def kimlik_kaniti(m: dict, aday: dict, sonuclar: list[dict], simdi: datetime) -> dict:
    """Kanıt 3: co.uk adları bu sezonun sonuç dosyasında ve son maçı ≤ 60 gün önce."""
    k = {}
    for taraf, ad in (("ev", aday["ev"]), ("dep", aday["dep"])):
        t = sorted(x["tarih"] for x in sonuclar if ad in (x.get("ev"), x.get("deplasman")) and x.get("tarih"))
        yas = (simdi.date() - datetime.fromisoformat(t[-1]).date()).days if t else None
        k[taraf] = {"couk_adi": ad, "sezon_mac": len(t), "son_mac": t[-1] if t else None, "yas_gun": yas,
                    "gecerli": bool(t) and yas is not None and yas <= EN_FAZLA_YAS_GUN}
    return k


def oneriler(maclar: list[dict], simdi: datetime | None = None, kok=None, acici=None, haric_ligler=()) -> dict:
    """Bültenin taranan maçları için öneri tablosu. Hiçbir eşleme onaylanmaz."""
    simdi = simdi or datetime.now(timezone.utc)
    fk = fiksturler(kok, acici)
    sonuc_onb: dict = {}
    satirlar, lig_oy = [], defaultdict(lambda: defaultdict(list))
    for m in maclar:
        if m.get("lig") in haric_ligler:
            continue
        h = hizala(m, fk)
        s = {"kod": m["kod"], "lig": m.get("lig"), "karsilasma": m.get("karsilasma"), "utc": h["utc"], "durum": h["durum"]}
        if h["durum"] == "tek_aday":
            a = h["aday"]
            if a["couk_lig"] not in sonuc_onb:
                try:
                    sonuc_onb[a["couk_lig"]] = sonuc_dosyasi(a["couk_lig"], kok, acici)
                except Exception as e:                                  # noqa: BLE001
                    sonuc_onb[a["couk_lig"]] = []
                    s["sonuc_hatasi"] = type(e).__name__
            kk = kimlik_kaniti(m, a, sonuc_onb[a["couk_lig"]], simdi)
            s.update({"couk_lig": a["couk_lig"], "couk_ev": a["ev"], "couk_dep": a["dep"],
                      "ad_uyumu": [a["ev_uyum"], a["dep_uyum"]], "kimlik": kk,
                      "durum": "oneri" if all(v["gecerli"] for v in kk.values()) else "kimlik_yetersiz"})
            if s["durum"] == "oneri":
                lig_oy[m["lig"]][a["couk_lig"]].append(m["kod"])
        elif h["durum"] == "belirsiz":
            s["adaylar"] = [{k: v for k, v in x.items()} for x in h["adaylar"]]
        satirlar.append(s)
    ligler = {}
    for nl, oy in lig_oy.items():
        ligler[nl] = ({"couk_lig": next(iter(oy)), "mac": next(iter(oy.values()))} if len(oy) == 1
                      else {"celiski": {k: v for k, v in oy.items()}})
    govde = {"olusturma_utc": simdi.isoformat(timespec="seconds"), "durum": "onay_bekliyor",
             "ilke": "otomatik onay yok; kanıt = aynı UTC dakika + aynı lig dosyası + iki taraf ad uyumu + tek aday + "
                     "takım bu sezonki co.uk sonuçlarında (≤60 gün)", "ligler": ligler, "maclar": satirlar}
    oransiz_mi(govde, "couk_oneri")
    return govde


# ------------------------------------------------------------------------------------------- onaylı eşlemeler
def onayli(dosya: Path | None = None, kesim: datetime | None = None) -> dict:
    y = Path(dosya) if dosya else ESLEME_DOSYASI
    if not y.exists():
        return {}
    d = json.loads(y.read_text(encoding="utf-8")).get("ligler", {})
    if kesim:
        d = {k: v for k, v in d.items() if datetime.fromisoformat(v["onay_utc"]) <= kesim}
    return d


def onayla(oneri: dict, nesine_lig: str, onaylayan: str, dosya: Path | None = None,
           simdi: datetime | None = None) -> dict:
    """Kullanıcı onayıyla bir Nesine ligini ve önerideki takım adlarını onaylı eşlemelere ekler (yalnızca ekleme)."""
    y = Path(dosya) if dosya else ESLEME_DOSYASI
    simdi = simdi or datetime.now(timezone.utc)
    lig = (oneri.get("ligler") or {}).get(nesine_lig)
    if not lig or "couk_lig" not in lig:
        raise ValueError(f"{nesine_lig}: çelişkisiz lig önerisi yok")
    takimlar = {}
    for s in oneri["maclar"]:
        if s.get("lig") == nesine_lig and s["durum"] == "oneri":
            ev, dep = s["karsilasma"].split(" - ", 1)
            takimlar[ev], takimlar[dep] = s["couk_ev"], s["couk_dep"]
    d = json.loads(y.read_text(encoding="utf-8")) if y.exists() else {"aciklama": "Nesine → football-data.co.uk "
        "eşlemeleri; yalnızca kullanıcı onayıyla eklenir (couk_kimlik.onayla). Silme/değiştirme yok.", "ligler": {}}
    if nesine_lig in d["ligler"]:
        mevcut = d["ligler"][nesine_lig]
        if mevcut["couk_lig"] != lig["couk_lig"]:
            raise ValueError(f"{nesine_lig}: mevcut onay {mevcut['couk_lig']} ile çelişiyor")
        yeni = {k: v for k, v in takimlar.items() if k not in mevcut["takimlar"]}
        cel = {k: v for k, v in takimlar.items() if k in mevcut["takimlar"] and mevcut["takimlar"][k] != v}
        if cel:
            raise ValueError(f"takım eşlemesi çelişiyor: {cel}")
        mevcut["takimlar"].update(yeni)
        mevcut.setdefault("ek_onaylar", []).append({"onay_utc": simdi.isoformat(timespec="seconds"), "takimlar": yeni,
                                                    "onaylayan": onaylayan})
    else:
        d["ligler"][nesine_lig] = {"couk_lig": lig["couk_lig"], "takimlar": takimlar,
                                   "onay_utc": simdi.isoformat(timespec="seconds"), "onaylayan": onaylayan,
                                   "kanit_maclari": lig["mac"], "oneri_utc": oneri["olusturma_utc"]}
    y.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return d["ligler"][nesine_lig]


# --------------------------------------------------------------------------------- olay sayıları (fd dışı ligler)
def sayimlar(sonuclar: list[dict], ad: str, saha: str | None, once_tarih: str, n: int = 10) -> dict:
    """Son n maçta olay sayıları (olasılık değil). Ek dosyalarda yalnızca maç sonu; ana dosyalarda İY/xG/korner/kart."""
    from . import couk_veri as C
    z = sorted((x for x in sonuclar if x.get("tarih") and x["tarih"] < once_tarih and x.get("ev_gol") is not None
                and ad in (x["ev"], x["deplasman"]) and (saha is None or x["ev" if saha == "ev" else "deplasman"] == ad)),
               key=lambda x: x["tarih"])[-n:]
    s = {"n": len(z), "galibiyet": 0, "beraberlik": 0, "maglubiyet": 0, "ust_2.5": 0, "kg": 0, "gol_atamadi": 0}
    for x in z:
        ev = x["ev"] == ad
        a, y = (x["ev_gol"], x["dep_gol"]) if ev else (x["dep_gol"], x["ev_gol"])
        s["galibiyet" if a > y else "beraberlik" if a == y else "maglubiyet"] += 1
        s["ust_2.5"] += a + y > 2.5
        s["kg"] += a > 0 and y > 0
        s["gol_atamadi"] += a == 0
    if z and z[-1].get("iy_ev_gol") is not None:
        s["iy_n"] = sum(1 for x in z if x.get("iy_ev_gol") is not None)
        s["iy_onde"] = sum(1 for x in z if x.get("iy_ev_gol") is not None and
                           ((x["iy_ev_gol"] - x["iy_dep_gol"]) * (1 if x["ev"] == ad else -1)) > 0)
        s.update({k: v for k, v in C.takim_sayimlari(z, ad, None, "9999-12-31", n).items() if k != "n"})
    s["son_mac"] = z[-1]["tarih"] if z else None
    return s


# ------------------------------------------------------------------------- maç bazında onay öncesi doğrulama (30.11)
ULKE = {"IT": ("I",), "ES": ("SP",), "PT": ("P",), "PL": ("Poland",), "RO": ("Romania",), "NO": ("Norway",),
        "DK": ("Denmark",), "MX": ("Mexico",), "ENG": ("E",), "DE": ("D",), "FR": ("F",), "NL": ("N",),
        "BE": ("B",), "GR": ("G",), "SCO": ("SC",), "RU": ("Russia",), "AT": ("Austria",), "CH": ("Switzerland",)}
OF_LIG = {"I1": "it.1", "SP1": "es.1", "P1": "pt.1", "E0": "en.1", "E1": "en.2", "D1": "de.1", "F1": "fr.1", "N1": "nl.1"}


def _ulke_uyumu(lig_ulke: str | None, couk_lig: str) -> bool | None:
    on = ULKE.get((lig_ulke or "").upper())
    if not on:
        return None
    if "|" in couk_lig:
        return couk_lig.split("|")[0] in on
    return any(couk_lig.startswith(p) and couk_lig[len(p):].isdigit() for p in on)


def _sezon_guncel(couk_lig: str, sonuclar: list[dict], simdi: datetime) -> dict:
    t = sorted(x["tarih"] for x in sonuclar if x.get("tarih"))
    sezon = sorted({x.get("sezon") for x in sonuclar if x.get("sezon")}) or [f"20{SEZON[:2]}/20{SEZON[2:]}"]
    return {"sezon": sezon[-1], "ilk": t[0] if t else None, "son": t[-1] if t else None,
            "gecerli": bool(t) and (simdi.date() - datetime.fromisoformat(t[-1]).date()).days <= EN_FAZLA_YAS_GUN
            and str(simdi.year) in sezon[-1]}


def _kisaltma_uyumlu(nesine_ad: str, aday: str) -> bool:
    """Nesine adındaki baş harf kısaltmaları ('D.', 'Un.') adayda aynı harfle başlayan bir sözcükle karşılanmalı
    ('D. Bükreş' ≠ 'Rapid Bucuresti'). Kısaltma yoksa kısıt yok."""
    from fi.kaynaklar.fotmob import ad_normal
    kis = [t.rstrip(".") for t in (nesine_ad or "").split() if t.endswith(".") and len(t.rstrip(".")) <= 3]
    sozler = ad_normal(aday).replace(".", " ").split()
    return all(any(w.startswith(ad_normal(k)) for w in sozler) for k in kis if ad_normal(k))


def _benzer_takimlar(nesine_ad: str, sonuclar: list[dict], benzerlik=None) -> list[tuple[str, float]]:
    adlar = {x for r in sonuclar for x in (r.get("ev"), r.get("deplasman")) if x}
    return sorted(((a, round(ad_uyumu(nesine_ad, a, benzerlik), 2)) for a in adlar
                   if ad_uyumu(nesine_ad, a, benzerlik) >= ESIK_UYUM and _kisaltma_uyumlu(nesine_ad, a)),
                  key=lambda x: -x[1])


def _tekrar_hizalama(nesine_ad: str, couk_adi: str, couk_lig: str, haric_kod: int, nesine_tum: list[dict],
                     fikstur: list[dict]) -> dict:
    """Aynı Nesine adının başka bültenlerdeki/başka rakiplerle maçları co.uk fikstürüne aynı adla mı hizalanıyor?"""
    tutarli, celisen = [], []
    for m in nesine_tum:
        if m["kod"] == haric_kod or nesine_ad not in (m["ev"], m["deplasman"]):
            continue
        h = hizala(m, [f for f in fikstur if f["couk_lig"] == couk_lig])
        if h["durum"] != "tek_aday":
            continue
        a = h["aday"]
        beklenen = a["ev"] if m["ev"] == nesine_ad else a["dep"]
        (tutarli if beklenen == couk_adi else celisen).append(
            {"kod": m["kod"], "utc": h["utc"], "nesine": m["karsilasma"], "couk": f"{a['ev']} - {a['dep']}"})
    return {"tutarli": tutarli, "celisen": celisen}


def _openfootball_fiksturu(couk_lig: str, of_ev: str | None, of_dep: str | None, utc: str, kok: Path | None) -> dict:
    """OpenFootball (CC0) yerel kopyasında aynı ev/deplasman çifti ve tarihi (yalnızca fd adı biliniyorsa)."""
    lig = OF_LIG.get(couk_lig)
    if not (lig and of_ev and of_dep):
        return {"durum": "uygulanamaz"}
    from fi.kaynaklar import openfootball as OF
    y = Path(kok or OF.KOK) / f"20{SEZON[:2]}-{SEZON[2:]}" / f"{lig}.json"
    if not y.exists():
        return {"durum": "dosya_yok"}
    ms = json.loads(y.read_text(encoding="utf-8")).get("matches", [])
    cift = [x for x in ms if ad_uyumu(of_ev, x.get("team1", "")) >= ESIK_TEK_TARAF
            and ad_uyumu(of_dep, x.get("team2", "")) >= ESIK_TEK_TARAF]
    ters = [x for x in ms if ad_uyumu(of_ev, x.get("team2", "")) >= ESIK_TEK_TARAF
            and ad_uyumu(of_dep, x.get("team1", "")) >= ESIK_TEK_TARAF]
    ayni_gun = [x for x in cift if x.get("date") == utc[:10]]
    return {"durum": "ayni_gun" if ayni_gun else "cift_var_tarih_farkli" if cift else "cift_yok",
            "cift": [{"tarih": x.get("date"), "saat": x.get("time"), "ev": x["team1"], "dep": x["team2"]} for x in cift],
            "ters_cift_sayisi": len(ters), "dosya": str(y.name)}


def _fd_fiksturu(fd: list[dict] | None, utc: str, fd_ev: str | None, fd_dep: str | None) -> dict:
    """football-data.org'da aynı UTC dakikada aynı fd adlarıyla (aynı yön) maç var mı — Nesine→fd lig eşlemesi kanıtı."""
    if fd is None or not (fd_ev and fd_dep):
        return {"durum": "uygulanamaz"}
    ayni = [m for m in fd if (m.get("utc_baslama") or "")[:16] == utc]
    tam = [m for m in ayni if m.get("ev") == fd_ev and m.get("dep") == fd_dep]
    ters = [m for m in ayni if m.get("ev") == fd_dep and m.get("dep") == fd_ev]
    return {"durum": "tek_mac" if len(tam) == 1 and not ters else "yok" if not tam else "belirsiz",
            "fd_mac_id": tam[0].get("kaynak_id") if len(tam) == 1 else None, "ayni_dakika_mac": len(ayni)}


def bagimsiz_denetim(k: dict | None, utc: str, couk_ev: str, couk_dep: str, sonuclar: list[dict]) -> dict:
    """Bağımsız (co.uk/Nesine dışı) fikstür + geçmiş sonuç iddialarını co.uk satırlarıyla karşılaştırır.
    Her taraf: 'uyumlu' (tarih+yön+skor), 'kismi' (tarih ya da yön kaynakta yok), 'celisik', 'yok'."""
    if not k:
        return {"durum": "kanit_yok"}
    es = {a: v["couk"] for a, v in (k.get("ad_esdegerleri") or {}).items()}   # ör. 'OB' → 'Odense' (kaynaklı iddia)

    def uy(a, b):
        return ad_uyumu(es.get(a, a), b) if a else 0.0
    fk = [f for f in k.get("fikstur", []) if f.get("utc") == utc and uy(f["ev"], couk_ev) >= ESIK_UYUM
          and uy(f["dep"], couk_dep) >= ESIK_UYUM]
    sonuc = {}
    for taraf, ad in (("ev", couk_ev), ("dep", couk_dep)):
        durum = "yok"
        for c in k.get("sonuc", {}).get(taraf, []):
            satir = [x for x in sonuclar if x.get("tarih") == c["tarih"] and ad in (x["ev"], x["deplasman"])]
            if not satir:
                durum = "celisik" if not c.get("tarih_dogrulanmadi") else durum
                continue
            x = satir[0]
            if c.get("ev") and c.get("dep"):
                yon = uy(c["ev"], x["ev"]) >= ESIK_UYUM and uy(c["dep"], x["deplasman"]) >= ESIK_UYUM
                skor = [x["ev_gol"], x["dep_gol"]] == c["skor"]
            else:
                yon, skor = None, sorted([x["ev_gol"], x["dep_gol"]]) == sorted(c["skor"])
            if yon is False or not skor:
                durum = "celisik"
                break
            yeni = "kismi" if (yon is None or c.get("tarih_dogrulanmadi")) else "uyumlu"
            durum = "uyumlu" if "uyumlu" in (durum, yeni) else yeni
        sonuc[taraf] = durum
    seviyeler = {x.get("seviye") for x in k.get("fikstur", []) + [c for v in k.get("sonuc", {}).values() for c in v]}
    return {"durum": "var", "fikstur_uyumlu": bool(fk), "sonuc": sonuc, "ad_esdegerleri": k.get("ad_esdegerleri"),
            "seviye": "tam_sayfa" if seviyeler == {"tam_sayfa"} else "ozet",
            "tutarli": bool(fk) and all(v == "uyumlu" for v in sonuc.values()),
            "celiski": any(v == "celisik" for v in sonuc.values()) or (k.get("fikstur") and not fk)}


def onay_oncesi_dogrulama(oneri: dict, nesine_tum: list[dict], simdi: datetime | None = None, kok=None, acici=None,
                          fd_haritalari: dict | None = None, of_kok: Path | None = None,
                          fd_maclari: dict | None = None, bagimsiz: dict | None = None) -> dict:
    """Her öneri satırı için 6 denetim; HEPSİ geçerse 'onaya_hazir', aksi halde 'bekliyor' + nedenler.
    fd_haritalari: {couk_lig: couk_veri.ad_haritasi(...) sonucu} (fd kapsamlı ligler için tarihsel skor/rakip oyu)."""
    simdi = simdi or datetime.fromisoformat(oneri["olusturma_utc"])
    fk = fiksturler(kok, acici)
    nes = {m["kod"]: m for m in nesine_tum}
    sonuc_onb: dict = {}
    out = []
    for s in oneri["maclar"]:
        if s["durum"] not in ("oneri", "kimlik_yetersiz"):
            continue
        m = nes.get(s["kod"])
        cl = s["couk_lig"]
        if cl not in sonuc_onb:
            sonuc_onb[cl] = sonuc_dosyasi(cl, kok, acici)
        sn = sonuc_onb[cl]
        d: dict = {}
        sz = _sezon_guncel(cl, sn, simdi)
        uu = _ulke_uyumu(m.get("lig_ulke") if m else None, cl)
        d["lig_sezon"] = {"gecti": sz["gecerli"] and uu is True, "ulke_uyumu": uu, **sz}
        h = hizala(m, fk) if m else {"durum": "nesine_maci_yok"}
        tekrar_cift = [f for f in fk if f["couk_lig"] == cl and f["ev"] == s["couk_ev"] and f["dep"] == s["couk_dep"]]
        d["zaman_yon"] = {"gecti": h.get("durum") == "tek_aday" and len(tekrar_cift) == 1, "utc": s["utc"],
                          "ayni_cift_fikstur_satiri": len(tekrar_cift)}
        d["coklu_aday"] = {"gecti": h.get("durum") == "tek_aday", "durum": h.get("durum")}
        bz = {}
        for taraf, nad, cad in (("ev", m["ev"], s["couk_ev"]), ("dep", m["deplasman"], s["couk_dep"])):
            b = _benzer_takimlar(nad, sn)
            th = _tekrar_hizalama(nad, cad, cl, s["kod"], nesine_tum, fk)
            fh = ((fd_haritalari or {}).get(cl) or {}).get("harita", {}).get(cad)
            fb = cad in ((fd_haritalari or {}).get(cl) or {}).get("belirsiz", {})
            baska = [a for a, _ in b if a != cad]                     # Nesine adına benzeyen BAŞKA co.uk takımı
            kendi = ad_uyumu(nad, cad)
            fd_uyum = round(ad_uyumu(nad, fh["fd_adi"]), 2) if fh else None
            bz[taraf] = {"nesine": nad, "couk": cad, "benzer_couk_adlari": b, "tekrar_hizalama": th,
                         "fd": fh, "fd_belirsiz": fb, "ad_uyumu_couk": round(kendi, 2), "ad_uyumu_fd": fd_uyum,
                         "benzersiz": not baska and (kendi >= ESIK_UYUM or (fd_uyum or 0) >= ESIK_UYUM)}
        d["benzersiz_kimlik"] = {"gecti": all(v["benzersiz"] for v in bz.values()),
                                 "kural": "Nesine adına benzeyen başka co.uk takımı yok VE (co.uk ya da fd adıyla uyum ≥0.6)",
                                 "taraflar": {t: {k: v[k] for k in ("nesine", "couk", "benzer_couk_adlari", "ad_uyumu_couk",
                                                                    "ad_uyumu_fd")} for t, v in bz.items()}}
        fd_lig = cl in (fd_haritalari or {})
        of = _openfootball_fiksturu(cl, (bz["ev"]["fd"] or {}).get("fd_adi"), (bz["dep"]["fd"] or {}).get("fd_adi"),
                                    s["utc"], of_kok)
        ff = _fd_fiksturu((fd_maclari or {}).get(cl), s["utc"], (bz["ev"]["fd"] or {}).get("fd_adi"),
                          (bz["dep"]["fd"] or {}).get("fd_adi"))
        tar = {"fd_skor_oyu": {t: v["fd"] for t, v in bz.items()} if fd_lig else "fd kapsamı yok", "fd_fiksturu": ff,
               "tekrar_hizalama": {t: {"tutarli": len(v["tekrar_hizalama"]["tutarli"]),
                                       "celisen": v["tekrar_hizalama"]["celisen"]} for t, v in bz.items()},
               "openfootball": of}
        cel = any(v["tekrar_hizalama"]["celisen"] for v in bz.values()) or any(v["fd_belirsiz"] for v in bz.values())
        if fd_lig:
            gecti = (all(v["fd"] and v["fd"]["oy"] >= 5 and v["fd"]["celisen_oy"] == 0 for v in bz.values()) and not cel
                     and ff["durum"] in ("tek_mac", "uygulanamaz"))
            if of["durum"] == "cift_yok" and of.get("ters_cift_sayisi"):
                gecti = False
        else:
            bd = bagimsiz_denetim((bagimsiz or {}).get(str(s["kod"])), s["utc"], s["couk_ev"], s["couk_dep"], sn)
            tar["bagimsiz"] = bd
            cel = cel or bool(bd.get("celiski"))
            gecti = (all(len(v["tekrar_hizalama"]["tutarli"]) >= 1 for v in bz.values())
                     or (bd.get("tutarli") and bd.get("seviye") == "tam_sayfa")) and not cel
            tar["ozet_kanitla_tutarli"] = bool(bd.get("tutarli")) and not cel and not gecti
        tar["gecti"] = gecti
        tar["not"] = ("fd kapsamı: co.uk↔fd skor+tarih oyu ≥5, çelişki 0; fd'de aynı dakikada tek maç" if fd_lig else
                      "fd kapsamı yok: bağımsız skor kaynağı yok; ölçüt = aynı adın başka rakiple ≥1 ek fikstür "
                      "hizalaması (takım haftada bir oynadığından sonraki turun bülteniyle birikir)")
        d["tarihsel_tutarlilik"] = tar
        d["celiski_eksik"] = {"gecti": not cel and all(x["gecti"] for k, x in d.items() if k != "celiski_eksik"),
                              "eksik": [k for k, x in d.items() if k != "celiski_eksik" and not x["gecti"]]}
        veri_yasi = (simdi.date() - datetime.fromisoformat(sz["son"]).date()).days if sz["son"] else None
        out.append({"kod": s["kod"], "lig": s["lig"], "couk_veri_yasi_gun": veri_yasi, "karsilasma": s["karsilasma"], "couk_lig": cl,
                    "couk": f"{s['couk_ev']} - {s['couk_dep']}",
                    "fd": {t: (v["fd"] or {}).get("fd_adi") for t, v in bz.items()} if fd_lig else None,
                    "sonuc": "onaya_hazir" if d["celiski_eksik"]["gecti"] else
                    ("ozet_kanitli_bekliyor" if tar.get("ozet_kanitla_tutarli") and d["celiski_eksik"]["eksik"] ==
                     ["tarihsel_tutarlilik"] else "bekliyor"),
                    "nedenler": d["celiski_eksik"]["eksik"], "denetimler": d,
                    "tekrar_ornekleri": {t: v["tekrar_hizalama"]["tutarli"][:3] for t, v in bz.items()}})
    govde = {"olusturma_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "oneri_utc": oneri["olusturma_utc"], "ilke": "onaya hazır ≠ onaylı; kesinleştirme yalnızca kullanıcı onayıyla",
             "satirlar": out}
    oransiz_mi(govde, "couk_dogrulama_oncesi")
    return govde


# ------------------------------------------------------------------ otomatik_kural_couk_v2 (sonuç satırı hizalaması)
KURAL_V2 = "otomatik_kural_couk_v2"
ULKE_BOLUM = {"ENG": ("E0", "E1", "E2", "E3", "EC"), "SCO": ("SC0", "SC1", "SC2", "SC3")}


def _satir_utc(x: dict) -> str | None:
    if not x.get("tarih"):
        return None
    d = datetime.fromisoformat(f"{x['tarih']}T{x.get('saat') or '00:00'}").replace(tzinfo=LONDRA)
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M")


def sonuc_hizalama(nesine_eski: list[dict], sonuclar: dict) -> dict:
    """Geçmiş Nesine maçlarını co.uk SONUÇ satırlarıyla (aynı UTC dakika + iki taraf ad uyumu + tek aday) hizalar.
    sonuclar: {couk_lig: [satır]}. Dönüş: {nesine_lig: {couk_lig: [hizalama]}} ve takım oyları."""
    dakika: dict = {}
    for cl, ss in sonuclar.items():
        for x in ss:
            u = _satir_utc(x)
            if u:
                dakika.setdefault(u, []).append((cl, x))
    lig_oy: dict = {}
    takim: dict = {}
    for m in nesine_eski:
        u = _nesine_utc(m)
        ad = [(cl, x, ad_uyumu(m["ev"], x["ev"]), ad_uyumu(m["deplasman"], x["deplasman"])) for cl, x in dakika.get(u, [])]
        ad = [a for a in ad if (a[2] >= ESIK_UYUM and a[3] >= ESIK_UYUM) or max(a[2], a[3]) >= ESIK_TEK_TARAF]
        if len(ad) != 1:
            continue
        cl, x, e, d = ad[0]
        h = {"nesine_kod": m["kod"], "utc": u, "nesine": m["karsilasma"], "couk": f"{x['ev']} - {x['deplasman']}",
             "skor": [x.get("ev_gol"), x.get("dep_gol")], "uyum": [round(e, 2), round(d, 2)]}
        lig_oy.setdefault(m["lig"], {}).setdefault(cl, []).append(h)
        for nad, cad in ((m["ev"], x["ev"]), (m["deplasman"], x["deplasman"])):
            takim.setdefault((m["lig"], nad), {}).setdefault(cad, []).append(h)
    return {"ligler": lig_oy, "takimlar": takim}


def otomatik_kabul_v2(h: dict, sonuclar: dict, lig_ulke: dict, simdi: datetime) -> dict:
    """R1 ≥1 tek adaylı dakika hizalaması · R2 aynı Nesine adı tek co.uk adına (çelişki yok) · R3 co.uk ligde Nesine adına
    benzeyen başka takım yok (kısaltma kuralı dahil) · R4 ülke–bölüm uyumu · R5 co.uk adının son maçı ≤60 gün.
    Lig: bütün hizalamalar aynı co.uk bölümüne işaret etmeli. Dönüş: {nesine_lig: {couk_lig, takimlar, red}}."""
    out = {}
    for nl, oy in h["ligler"].items():
        if len(oy) != 1:
            out[nl] = {"red": f"lig çelişkisi: {list(oy)}"}
            continue
        cl = next(iter(oy))
        ulke = lig_ulke.get(nl)
        if cl not in ULKE_BOLUM.get(ulke or "", ()) and _ulke_uyumu(ulke, cl) is not True:
            out[nl] = {"red": f"ülke–bölüm uyumsuz ({ulke}, {cl})"}
            continue
        sn = sonuclar[cl]
        tk, red = {}, {}
        for (l, nad), adaylar in h["takimlar"].items():
            if l != nl:
                continue
            if len(adaylar) != 1:
                red[nad] = f"R2 çelişki: {list(adaylar)}"
                continue
            cad = next(iter(adaylar))
            baska = [a for a, _ in _benzer_takimlar(nad, sn) if a != cad]
            son = max((x["tarih"] for x in sn if cad in (x["ev"], x["deplasman"])), default=None)
            if baska:
                red[nad] = f"R3 benzer başka takım: {baska}"
            elif not son or (simdi.date() - datetime.fromisoformat(son).date()).days > EN_FAZLA_YAS_GUN:
                red[nad] = "R5 güncel değil"
            else:
                tk[nad] = {"couk": cad, "hizalama": adaylar[cad][:2]}
        out[nl] = {"couk_lig": cl, "takimlar": tk, "red": red, "lig_hizalama": len(oy[cl])}
    return out


def v2_yaz(sonuc: dict, simdi: datetime | None = None, dosya: Path | None = None) -> dict:
    """Kabul edilenleri onaylı eşlemelere EKLER (mevcut onayla çelişirse atlar)."""
    y = Path(dosya) if dosya else ESLEME_DOSYASI
    simdi = simdi or datetime.now(timezone.utc)
    d = json.loads(y.read_text(encoding="utf-8")) if y.exists() else {"aciklama": "Nesine → football-data.co.uk eşlemeleri",
                                                                     "ligler": {}}
    yazilan = {}
    for nl, v in sonuc.items():
        if "couk_lig" not in v or not v["takimlar"]:
            continue
        lig = d["ligler"].setdefault(nl, {"couk_lig": v["couk_lig"], "takimlar": {}, "onay_utc": simdi.isoformat(timespec="seconds"),
                                          "onaylayan": f"{KURAL_V2} (lig: {v['lig_hizalama']} tek adaylı sonuç hizalaması)"})
        if lig["couk_lig"] != v["couk_lig"]:
            continue
        yeni = {n: t["couk"] for n, t in v["takimlar"].items() if n not in lig["takimlar"]}
        if yeni:
            lig["takimlar"].update(yeni)
            lig.setdefault("ek_onaylar", []).append({"onay_utc": simdi.isoformat(timespec="seconds"), "onaylayan": KURAL_V2,
                                                     "takimlar": yeni})
            yazilan[nl] = yeni
    y.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return yazilan
