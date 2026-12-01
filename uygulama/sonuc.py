"""Maç sonrası seçim sonucu (gölge değerlendirme, `docs/GOLGE_DEGERLENDIRME.md`; 30.11.2026).

Karar kayıtlarına DOKUNMAZ; her günün en son karar turundaki seçimleri okur, football-data.org normal süre skoru ve İY
skoruyla market koşulunu denetler ve sonucu AYRI, değiştirilemez `sonuc_<zaman>.json` dosyasına yazar.
Değerlendirilemeyen marketler (korner, kart: maç istatistiği gerekir) `veri_bekliyor`; tanımsızlar `degerlendirilemez`.
Sonuç, seçimin kararı (güçlü/koşullu/izleme) ile birlikte raporlanır; isabet tek başına yöntem kanıtı değildir (küçük n).
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from fi.girdi import oransiz_mi

from . import veri as V
from .aday import KARAR_KOK


def kosul(market: str, secenek: str, ev: int, dep: int, iy: tuple | None, ist: dict | None = None):
    """True/False ya da None (değerlendirilemez) / 'veri' (maç istatistiği gerekir)."""
    t = ev + dep
    m, s = market.strip(), secenek.strip()
    r = re.fullmatch(r"(Ev Sahibi |Deplasman )?(\d+),5 Gol Alt/Üst", m)
    if r:
        g = ev if r.group(1) == "Ev Sahibi " else dep if r.group(1) == "Deplasman " else t
        c = int(r.group(2)) + 0.5
        return g < c if s == "Alt" else g > c if s == "Üst" else None
    if m == "Maç Sonucu":
        return {"MS 1": ev > dep, "MS X": ev == dep, "MS 2": ev < dep}.get(s)
    if m == "Çifte Şans":
        return {"ÇŞ 1-X": ev >= dep, "ÇŞ X-2": ev <= dep, "ÇŞ 1-2": ev != dep}.get(s)
    if m == "Karşılıklı Gol":
        return {"Var": ev > 0 and dep > 0, "Yok": not (ev > 0 and dep > 0)}.get(s)
    if m == "1. Yarı Sonucu":
        if not iy:
            return None
        return {"1.Y 1": iy[0] > iy[1], "1.Y X": iy[0] == iy[1], "1.Y 2": iy[0] < iy[1]}.get(s)
    if iy and m == "1. Yarı Sonucu ve 1. Yarı Karşılıklı Gol":
        r = re.fullmatch(r"1\.Y ([12X]) & (Var|Yok)", s)
        if not r:
            return None
        ys = {"1": iy[0] > iy[1], "X": iy[0] == iy[1], "2": iy[0] < iy[1]}[r.group(1)]
        kg = iy[0] > 0 and iy[1] > 0
        return ys and (kg if r.group(2) == "Var" else not kg)
    r = re.fullmatch(r"1\. Yarı (\d+),5 Gol Alt/Üst", m)
    if r and iy:
        c = int(r.group(1)) + 0.5
        return sum(iy) < c if s == "Alt" else sum(iy) > c if s == "Üst" else None
    if iy and m == "İlk Yarı/Maç Sonucu":
        r = re.fullmatch(r"([12X])/([12X])", s)
        f = lambda a, b: "1" if a > b else "X" if a == b else "2"
        return bool(r) and f(*iy) == r.group(1) and f(ev, dep) == r.group(2)
    if iy and m == "2. Yarı Sonucu":
        a, b = ev - iy[0], dep - iy[1]
        return {"2.Y 1": a > b, "2.Y X": a == b, "2.Y 2": a < b}.get(s)
    if iy and m == "En Çok Gol Olacak Yarı":
        y1, y2 = sum(iy), t - sum(iy)
        return {"1. Y": y1 > y2, "Eşit": y1 == y2, "2. Y": y2 > y1}.get(s)
    if m == "Maç Sonucu ve Karşılıklı Gol":
        r = re.fullmatch(r"MS([12X]) & (Var|Yok)", s)
        if not r:
            return None
        ms = {"1": ev > dep, "X": ev == dep, "2": ev < dep}[r.group(1)]
        kg = ev > 0 and dep > 0
        return ms and (kg if r.group(2) == "Var" else not kg)
    if re.search(r"Korner|Kart", m):
        if not ist:
            return "veri"
        r = re.fullmatch(r"(\d+),5 (Korner|Kart Puanı) Alt/Üst", m)
        if r:
            c = int(r.group(1)) + 0.5
            v = ist.get("korner") if r.group(2) == "Korner" else ist.get("kart_puani")
            if v is None:
                return "veri"
            return v < c if s == "Alt" else v > c if s == "Üst" else None
        return None
    return None


def degerlendir(gun: str, fd_maclari: list[dict], eslesme: dict, kok: Path | None = None, ist_bul=None,
                simdi: datetime | None = None, yaz: bool = True, elle: dict | None = None) -> dict:
    """eslesme: {nesine_kod: (fd_ev, fd_dep)} — kriter kaydındaki kesin/onaylı football-data.org eşlemesi."""
    kok = Path(kok) if kok else KARAR_KOK
    simdi = simdi or datetime.now(timezone.utc)
    dosyalar = sorted((kok / gun).glob("karar_2*.json"))
    son: dict = {}
    for y in dosyalar:                                       # her maç için EN SON tur (değiştirilmez; yalnızca okunur)
        k = json.loads(y.read_text(encoding="utf-8"))
        for x in k["kararlar"]:
            son[x["kod"]] = (y.name, x)
    satirlar = []
    for kod, (dosya, x) in son.items():
        bas = datetime.fromisoformat(x["baslama_tr"]).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M")
        ad = eslesme.get(kod)
        fdm = [m for m in fd_maclari if ad and (m.get("utc_baslama") or "")[:16] == bas and (m["ev"], m["dep"]) == tuple(ad)]
        m = fdm[0] if len(fdm) == 1 else None
        for s in x["secimler"]:
            sat = {"kod": kod, "karsilasma": x.get("karsilasma"), "karar_dosyasi": dosya, "market": s["market_adi"],
                   "secenek": s["secenek_adi"], "karar": s.get("karar") or x["karar"], "oran": s["oran"],
                   "basabas": s["basabas"].get("basabas_esigi"), "bagimsiz_p": (s.get("bagimsiz_olasilik") or {}).get("deger")}
            e = (elle or {}).get(str(kod)) or (elle or {}).get(kod)
            if (not m or m.get("durum") != "FINISHED") and e:
                if len(e.get("kaynaklar") or []) < 2:
                    raise ValueError(f"{kod}: elle sonuç en az iki bağımsız kaynak ister")
                iy = tuple(e["iy"]) if e.get("iy") else None
                if e.get("skor"):
                    v = kosul(s["market_adi"], s["secenek_adi"], e["skor"][0], e["skor"][1], iy, e.get("ist"))
                elif iy and s["market_adi"].startswith("1. Yarı"):          # yalnız devre skoru doğrulanmış
                    v = kosul(s["market_adi"], s["secenek_adi"], iy[0], iy[1], iy)
                else:
                    v = None
                sat.update({"skor": e["skor"], "iy": e.get("iy"), "kaynak": "; ".join(e["kaynaklar"]),
                            "dogrulama": e.get("seviye", "ozet"),
                            "sonuc": "veri_bekliyor" if v == "veri" else "degerlendirilemez" if v is None
                            else ("tuttu" if v else "tutmadi")})
            elif not m or m.get("durum") != "FINISHED":
                sat["sonuc"] = "mac_bitmedi_ya_da_eslesmedi"
            else:
                iy = (m.get("iy_ev"), m.get("iy_dep")) if m.get("iy_ev") is not None else None
                v = kosul(s["market_adi"], s["secenek_adi"], m["normal_sure_ev"], m["normal_sure_dep"], iy,
                          ist_bul(m) if ist_bul else None)
                sat.update({"skor": [m["normal_sure_ev"], m["normal_sure_dep"]], "iy": list(iy) if iy else None,
                            "sonuc": "veri_bekliyor" if v == "veri" else "degerlendirilemez" if v is None
                            else ("tuttu" if v else "tutmadi"), "kaynak": f"football-data.org {m.get('kaynak_id')}"})
            satirlar.append(sat)
    govde = {"gun": gun, "olusturma_utc": simdi.isoformat(timespec="seconds"), "satirlar": satirlar,
             "ilke": "karar kayıtları değiştirilmedi; sonuç ayrı kayıttır; küçük örneklemde isabet yöntem kanıtı değildir"}
    oransiz_mi({k: v for k, v in govde.items() if k != "satirlar"}, "sonuc")
    if yaz:
        b = json.dumps(govde, ensure_ascii=False, sort_keys=True, indent=1).encode()
        yol = kok / gun / f"sonuc_{simdi:%Y%m%dT%H%M%SZ}.json"
        with open(yol, "xb") as f:
            f.write(b)
        govde["_yol"], govde["_sha256"] = str(yol), hashlib.sha256(b).hexdigest()
    return govde
