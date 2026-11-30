"""football-data.co.uk (co.uk) maç istatistikleri: indirme, football-data.org ile kimlik hizalaması, alan bazında
doğrulama ve kriter kaydı için olay sayıları (30.11.2026).

Kullanım koşulu (veri/kaynak_izinleri.json): yalnızca bireysel, ticari olmayan kullanım; yalnızca yayımlanan CSV
dosyaları; düşük sıklık (önbellek ≥ 12 saat). Oran sütunları `footballdata.ayristir` ile atılır (MK-1).

Kimlik: co.uk takım adı → football-data.org takım adı eşlemesi isim benzerliğiyle DEĞİL, aynı tarih (±1 gün) + aynı
maç sonu skoru + tutarlı rakip ile tekrarlanan hizalamadan kurulur (en az `ESIK_OY` maç; çelişkili oy varsa eşleme yok).
Alan doğrulaması: maç sonu skoru (hizalama ölçütü), İY skoru (iki bağımsız kaynak: co.uk ve football-data.org) alan
bazında karşılaştırılır. xG, şut, korner, kart için bağımsız ikinci kaynak yok (FotMob aynı sağlayıcıdan ve kapalı) →
"tek kaynak" olarak işaretlenir. Tanımlar: notes.txt (HY/AY sarı kart sayısı, HR/AR kırmızı; HC/AC korner; HxG/AxG xG).
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.request
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from fi.girdi import oransiz_mi
from fi.kaynaklar import footballdata as FDC

from . import veri as V

FD_KOD = {"PL": "E0", "ELC": "E1", "BL1": "D1", "SA": "I1", "PD": "SP1", "FL1": "F1", "DED": "N1", "PPL": "P1"}
SEZON = "2627"
ONBELLEK = V.OUTPUT / "onbellek" / "footballdata_couk"
UA = "football-intelligence-research/1.0 (kisisel, ticari olmayan arastirma)"
TAZE_SAAT = 12
ESIK_OY = 3
TANIMLAR = {"ev_xg/dep_xg": "HxG/AxG (co.uk, 2026-27 ana lig dosyaları)", "ev_korner/dep_korner": "HC/AC korner",
            "ev_sari/dep_sari": "HY/AY sarı kart sayısı", "ev_kirmizi/dep_kirmizi": "HR/AR kırmızı kart",
            "ev_sut/dep_sut": "HS/AS şut", "ev_isabetli/dep_isabetli": "HST/AST isabetli şut",
            "iy_ev_gol/iy_dep_gol": "HTHG/HTAG devre skoru"}


def indir(kod: str, sezon: str = SEZON, kok: Path | None = None, acici=None, taze_saat: float = TAZE_SAAT) -> dict:
    kok = Path(kok) if kok else ONBELLEK
    yol = kok / f"{sezon}_{kod}.csv"
    if yol.exists() and (time.time() - yol.stat().st_mtime) / 3600 < taze_saat:
        metin = yol.read_text(encoding="utf-8-sig")
    else:
        url = FDC.ana_url(sezon, kod)
        if acici:
            ham = acici(url)
        else:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40) as y:
                ham = y.read()
        metin = ham.decode("utf-8-sig")
        kok.mkdir(parents=True, exist_ok=True)
        yol.write_text(metin, encoding="utf-8")
    r = FDC.ayristir(metin)
    return {"kod": kod, "sezon": sezon, "sha256": hashlib.sha256(metin.encode()).hexdigest(),
            "indirme_utc": datetime.fromtimestamp(yol.stat().st_mtime, timezone.utc).isoformat(timespec="seconds"),
            "maclar": r["maclar"], "son_tarih": max((m["tarih"] for m in r["maclar"] if m.get("tarih")), default=None)}


def _fd_bitenler(fd: list[dict]) -> list[dict]:
    return [m for m in fd if m.get("durum") == "FINISHED" and m.get("normal_sure_ev") is not None]


def ad_haritasi(couk: list[dict], fd: list[dict]) -> dict:
    """co.uk adı → fd adı; oylama: aynı tarih (±1 gün) + aynı skor + iki taraf. Çelişkili ya da yetersiz oy = eşleme yok."""
    fdg = defaultdict(list)
    for m in _fd_bitenler(fd):
        g = m["utc_baslama"][:10]
        fdg[g].append(m)
    oy: dict = defaultdict(Counter)
    for c in couk:
        if not c.get("tarih") or c.get("ev_gol") is None:
            continue
        d = date.fromisoformat(c["tarih"])
        aday = [m for g in (d, d - timedelta(days=1), d + timedelta(days=1)) for m in fdg.get(g.isoformat(), [])
                if (m["normal_sure_ev"], m["normal_sure_dep"]) == (c["ev_gol"], c["dep_gol"])]
        if len(aday) == 1:
            oy[c["ev"]][aday[0]["ev"]] += 1
            oy[c["deplasman"]][aday[0]["dep"]] += 1
    harita, belirsiz = {}, {}
    for ad, c in oy.items():
        (en, n), *kalan = c.most_common()
        if n >= ESIK_OY and (not kalan or kalan[0][1] * 3 <= n):
            harita[ad] = {"fd_adi": en, "oy": n, "celisen_oy": sum(v for _, v in kalan)}
        else:
            belirsiz[ad] = dict(c)
    ters = Counter(v["fd_adi"] for v in harita.values())
    for ad in [a for a, v in harita.items() if ters[v["fd_adi"]] > 1]:      # iki co.uk adı aynı fd adına → güvenme
        belirsiz[ad] = {"cakisma": harita.pop(ad)["fd_adi"]}
    return {"harita": harita, "belirsiz": belirsiz}


def alan_dogrulamasi(couk: list[dict], fd: list[dict], harita: dict) -> dict:
    """Eşlenen maçlarda alan bazında uyum: maç sonu (kimlik ölçütü) ve İY skoru (bağımsız iki kaynak)."""
    fdk = {(m["utc_baslama"][:10], m["ev"], m["dep"]): m for m in _fd_bitenler(fd)}
    say = Counter()
    farklar = []
    for c in couk:
        e, d = harita.get(c["ev"]), harita.get(c["deplasman"])
        if not (e and d and c.get("tarih")):
            continue
        g = date.fromisoformat(c["tarih"])
        m = next((fdk.get((x.isoformat(), e["fd_adi"], d["fd_adi"])) for x in (g, g - timedelta(days=1), g + timedelta(days=1))
                  if fdk.get((x.isoformat(), e["fd_adi"], d["fd_adi"]))), None)
        if not m:
            say["fd_eslesmesi_yok"] += 1
            continue
        say["eslesen"] += 1
        say["ms_uyum"] += (c["ev_gol"], c["dep_gol"]) == (m["normal_sure_ev"], m["normal_sure_dep"])
        if c.get("iy_ev_gol") is not None and m.get("iy_ev") is not None:
            say["iy_karsilastirilan"] += 1
            if (c["iy_ev_gol"], c["iy_dep_gol"]) == (m["iy_ev"], m["iy_dep"]):
                say["iy_uyum"] += 1
            elif len(farklar) < 10:
                farklar.append({"tarih": c["tarih"], "mac": f"{c['ev']}-{c['deplasman']}",
                                "couk_iy": [c["iy_ev_gol"], c["iy_dep_gol"]], "fd_iy": [m["iy_ev"], m["iy_dep"]]})
        for alan in ("ev_xg", "ev_korner", "ev_sari", "ev_sut"):
            say[f"{alan}_dolu"] += c.get(alan) is not None
    return {"sayilar": dict(say), "iy_farklari": farklar,
            "tek_kaynak_alanlar": ["xG", "şut", "isabetli şut", "korner", "kart"],
            "not": "xG/şut/korner/kart için bağımsız ikinci kaynak yok (FotMob aynı sağlayıcı ve kullanım koşulları gereği kapalı)",
            "tanimlar": TANIMLAR}


def takim_sayimlari(couk: list[dict], couk_adi: str, saha: str | None, once_tarih: str, n: int = 10) -> dict:
    """Takımın son n maçında olay sayıları (olasılık değil). saha: None | 'ev' | 'dep'."""
    z = [c for c in couk if c.get("tarih") and c["tarih"] < once_tarih and couk_adi in (c["ev"], c["deplasman"])
         and (saha is None or (c["ev"] if saha == "ev" else c["deplasman"]) == couk_adi) and c.get("ev_gol") is not None]
    z = sorted(z, key=lambda c: c["tarih"])[-n:]
    s = Counter(n=len(z))
    for c in z:
        ev = c["ev"] == couk_adi
        if c.get("ev_xg") is not None and c.get("dep_xg") is not None:
            s["xg_n"] += 1
            kx, rx = (c["ev_xg"], c["dep_xg"]) if ev else (c["dep_xg"], c["ev_xg"])
            s["xg_lehine"] += kx > rx
            s["gol_xg_ustu"] += (c["ev_gol"] if ev else c["dep_gol"]) > kx
        if c.get("ev_korner") is not None and c.get("dep_korner") is not None:
            s["korner_n"] += 1
            top = c["ev_korner"] + c["dep_korner"]
            for k in (8.5, 9.5, 10.5):
                s[f"korner_toplam_ust_{k}"] += top > k
            kendi = c["ev_korner"] if ev else c["dep_korner"]
            s["korner_kendi_ust_4.5"] += kendi > 4.5
        if c.get("ev_sari") is not None and c.get("dep_sari") is not None:
            s["kart_n"] += 1
            top = c["ev_sari"] + c["dep_sari"] + (c.get("ev_kirmizi") or 0) + (c.get("dep_kirmizi") or 0)
            for k in (3.5, 4.5, 5.5):
                s[f"kart_toplam_ust_{k}"] += top > k
    return dict(s)


def lig_paketi(fd_kod: str, fd: list[dict], acici=None, kok: Path | None = None) -> dict:
    v = indir(FD_KOD[fd_kod], acici=acici, kok=kok)
    h = ad_haritasi(v["maclar"], fd)
    return {"veri": v, "harita": h, "dogrulama": alan_dogrulamasi(v["maclar"], fd, h["harita"])}


def dogrulama_kaydet(raporlar: dict, kok: Path | None = None, simdi: datetime | None = None) -> dict:
    kok = Path(kok) if kok else V.OUTPUT / "arastirma" / "veri"
    simdi = simdi or datetime.now(timezone.utc)
    govde = {"olusturma_utc": simdi.isoformat(timespec="seconds"), "kaynak": "football-data.co.uk + football-data.org",
             "ligler": raporlar}
    oransiz_mi(govde, "couk_dogrulama")
    b = json.dumps(govde, ensure_ascii=False, sort_keys=True, indent=1).encode()
    kok.mkdir(parents=True, exist_ok=True)
    yol = kok / f"couk_dogrulama_{simdi:%Y%m%dT%H%M%SZ}.json"
    with open(yol, "xb") as f:
        f.write(b)
    oz = hashlib.sha256(b).hexdigest()
    with open(yol.with_suffix(".sha256"), "x", encoding="utf-8") as f:
        f.write(f"{oz}  {yol.name}\n")
    return {"yol": yol, "sha256": oz}
