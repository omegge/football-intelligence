"""FotMob okuyucusu — YALNIZCA herkese açık HTML sayfalarındaki `__NEXT_DATA__` (V1, 30.11.2026).

Erişim kuralları (CLAUDE.md değişmez kural 1; robots.txt 30.11'de okundu: yalnızca `/api/*`, `/auth/*` yasak):
- Yalnızca `https://www.fotmob.com/leagues/...` ve `https://www.fotmob.com/matches/...` sayfaları; `/api/*` ASLA.
- Tarayıcı taklidi, çerez, özel başlık yok; sabit, dürüst User-Agent.
- Disk önbelleği (`output/onbellek/fotmob/`, hafıza dalına girmez) + istekler arası en az `ARALIK_SN` saniye.
- 403/429 → dur (yeniden denenmez); bot koruması aşılmaz.
Veri: maç bazında skor, İY skoru ("Half" olayı), xG, şut, isabetli şut, korner, sarı/kırmızı kart (tüm maç ve yarılar),
gol dakikaları, kadro (ilk 11 / yedek / eksik oyuncu / teknik direktör). Oran ya da bahis verisi okunmaz (MK-1).
xG/korner değerleri football-data.co.uk ile aynı sağlayıcıdan geliyor olabilir (30.11 çapraz kontrol): tek zincir.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

TABAN = "https://www.fotmob.com"
UA = "football-intelligence-research/1.0 (kisisel arastirma; nazik hiz)"
ARALIK_SN = 2.0
NEXT = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
_son_istek = [0.0]


class FotmobHatasi(RuntimeError):
    pass


class KaynakKapali(FotmobHatasi):
    """30.11: FotMob kullanım koşulları otomatik/sistematik veri alımını yasaklıyor (veri/kaynak_izinleri.json)."""


def kaynak_izni() -> dict:
    yol = Path(__file__).resolve().parents[3] / "veri" / "kaynak_izinleri.json"
    try:
        return json.loads(yol.read_text(encoding="utf-8"))["kaynaklar"].get("fotmob") or {"durum": "kapali"}
    except (OSError, ValueError, KeyError):
        return {"durum": "kapali", "kanit": "izin dosyası okunamadı"}


class ErisimEngeli(FotmobHatasi):
    """403/429 ya da beklenmeyen içerik: yeniden denenmez, aşılmaz."""


def _guvenli_yol(yol: str) -> str:
    if not (yol.startswith("/leagues/") or yol.startswith("/match/")) or "/api" in yol or ".." in yol:
        raise FotmobHatasi(f"izin verilmeyen FotMob yolu: {yol}")
    return yol.split("#")[0]


def _varsayilan_acici(url: str, zaman_asimi: int = 30) -> bytes:
    istek = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(istek, timeout=zaman_asimi) as y:
            return y.read()
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            raise ErisimEngeli(f"{url}: HTTP {e.code} (engel/hız sınırı; yeniden denenmez)") from e
        raise FotmobHatasi(f"{url}: HTTP {e.code}") from e


class FotmobIstemcisi:
    def __init__(self, onbellek: Path | None = None, acici=None, onbellek_saat: float = 6.0, uyku=time.sleep,
                 izin_denetimi: bool = True):
        self.onbellek = Path(onbellek) if onbellek else None
        self.acici = acici or _varsayilan_acici
        self.onbellek_saat = onbellek_saat
        self.uyku = uyku
        self.ag_istegi = 0
        # Sentetik testler kendi açıcısını verir (ağ yok); gerçek ağ erişimi izin dosyasına bağlıdır.
        self.izin_denetimi = izin_denetimi and acici is None

    def _yol(self, yol: str) -> Path | None:
        if not self.onbellek:
            return None
        return self.onbellek / (hashlib.sha256(yol.encode()).hexdigest()[:24] + ".json")

    def sayfa(self, yol: str, taze_saat: float | None = None) -> dict:
        """Sayfanın `pageProps` sözlüğü. Önbellek `taze_saat` saatten yeniyse ağa gidilmez (biten maç sayfaları için
        çağıran uzun süre verebilir)."""
        yol = _guvenli_yol(yol)
        if self.izin_denetimi:
            iz = kaynak_izni()
            if iz.get("durum") != "acik":
                raise KaynakKapali(f"FotMob erişimi kapalı ({iz.get('durum')}): kullanım koşulları otomatik veri "
                                   "alımını yasaklıyor (veri/kaynak_izinleri.json). Önbellek de kullanılmaz.")
        oy = self._yol(yol)
        sinir = self.onbellek_saat if taze_saat is None else taze_saat
        if oy and oy.exists() and (time.time() - oy.stat().st_mtime) / 3600 < sinir:
            return json.loads(oy.read_text(encoding="utf-8"))["pageProps"]
        bekle = ARALIK_SN - (time.monotonic() - _son_istek[0])
        if bekle > 0:
            self.uyku(bekle)
        ham = self.acici(TABAN + yol)
        _son_istek[0] = time.monotonic()
        self.ag_istegi += 1
        m = NEXT.search(ham.decode("utf-8", "replace"))
        if not m:
            raise ErisimEngeli(f"{yol}: __NEXT_DATA__ yok (sayfa yapısı değişmiş ya da engel)")
        pp = json.loads(m.group(1)).get("props", {}).get("pageProps") or {}
        if oy:
            oy.parent.mkdir(parents=True, exist_ok=True)
            oy.write_text(json.dumps({"yol": yol, "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                      "pageProps": pp}, ensure_ascii=False), encoding="utf-8")
        return pp


# ------------------------------------------------------------------------------------------------ ayrıştırma
def lig_fiksturu(pp: dict) -> dict:
    """Lig sayfası → {'lig': {...}, 'maclar': [...]}; maç: id, yol, utc, ev/dep adı+id, bitti, skor."""
    det = pp.get("details") or {}
    out = []
    for m in (pp.get("fixtures") or {}).get("allMatches") or []:
        st = m.get("status") or {}
        skor = None
        if st.get("finished") and st.get("scoreStr") and re.fullmatch(r"\s*\d+\s*-\s*\d+\s*", st["scoreStr"]):
            skor = tuple(int(x) for x in st["scoreStr"].split("-"))
        out.append({"id": str(m.get("id")), "yol": (m.get("pageUrl") or "").split("#")[0], "utc": st.get("utcTime"),
                    "ev": (m.get("home") or {}).get("name"), "ev_id": str((m.get("home") or {}).get("id")),
                    "dep": (m.get("away") or {}).get("name"), "dep_id": str((m.get("away") or {}).get("id")),
                    "bitti": bool(st.get("finished")), "iptal": bool(st.get("cancelled")), "skor": skor,
                    "tur": m.get("round")})
    return {"lig": {"id": det.get("id"), "ad": det.get("name"), "ulke": det.get("country")}, "maclar": out}


def _sayi(x):
    if x is None:
        return None
    try:
        s = str(x).split(" ")[0]
        return float(s) if "." in s else int(s)
    except ValueError:
        return None


def _istatistik(gruplar: list, anahtar: str):
    for g in gruplar or []:
        for x in g.get("stats") or []:
            if x.get("key") == anahtar and x.get("stats") and x["stats"][0] is not None:
                return [_sayi(v) for v in x["stats"]]
    return None


def mac_yolu(mac_id: str) -> str:
    """Belirli maçın sayfası. 30.11 bulgusu: fikstürdeki `/matches/a-vs-b/kod#id` adresi iki takımın EŞLEŞME sayfasıdır;
    `#id` sunucuya gitmez ve sayfa o iki takımın başka bir maçını gösterebilir. `/match/<id>` doğrudan o maçtır."""
    if not re.fullmatch(r"\d+", str(mac_id)):
        raise FotmobHatasi(f"geçersiz maç kimliği: {mac_id}")
    return f"/match/{mac_id}"


def mac_detayi(pp: dict, beklenen_id: str | None = None) -> dict:
    """Maç sayfası → normalize maç kaydı (oransız). `beklenen_id` verilirse sayfadaki maç kimliği aynı olmalıdır."""
    g = pp.get("general") or {}
    if beklenen_id is not None and str(g.get("matchId")) != str(beklenen_id):
        raise FotmobHatasi(f"kimlik uyuşmazlığı: istenen {beklenen_id}, sayfa {g.get('matchId')}")
    h = pp.get("header") or {}
    st = h.get("status") or {}
    c = pp.get("content") or {}
    takimlar = h.get("teams") or []
    olaylar = ((c.get("matchFacts") or {}).get("events") or {}).get("events") or []
    iy = next(((e.get("homeScore"), e.get("awayScore")) for e in olaylar
               if e.get("type") == "Half" and e.get("time") == 45), None)
    goller = [{"dk": e.get("time"), "ek": e.get("overloadTime"), "ev": bool(e.get("isHome")),
               "kendi_kalesine": bool(e.get("ownGoal"))} for e in olaylar if e.get("type") == "Goal"]
    donem = (c.get("stats") or {}).get("Periods") or {}
    def per(ad):
        gr = (donem.get(ad) or {}).get("stats") or []
        return {k: _istatistik(gr, k) for k in ("expected_goals", "total_shots", "ShotsOnTarget", "corners",
                                                 "yellow_cards", "red_cards")}
    lu = c.get("lineup") or {}
    def kadro(t):
        t = lu.get(t) or {}
        return {"ilk11": [p.get("name") for p in t.get("starters") or []],
                "eksik": [{"ad": p.get("name"), "neden": ((p.get("unavailability") or {}).get("type")
                                                          or (p.get("unavailability") or {}).get("injuryId"))}
                          for p in t.get("unavailable") or []],
                "teknik_direktor": (t.get("coach") or {}).get("name") if isinstance(t.get("coach"), dict) else None,
                "dizilis": t.get("formation")}
    skor = tuple(t.get("score") for t in takimlar) if st.get("finished") and len(takimlar) == 2 else None
    return {"id": str(g.get("matchId")), "lig_id": g.get("leagueId"), "lig": g.get("leagueName"),
            "utc": g.get("matchTimeUTCDate"), "bitti": bool(st.get("finished")), "basladi": bool(st.get("started")),
            "ev": (g.get("homeTeam") or {}).get("name"), "ev_id": str((g.get("homeTeam") or {}).get("id")),
            "dep": (g.get("awayTeam") or {}).get("name"), "dep_id": str((g.get("awayTeam") or {}).get("id")),
            "skor": skor, "iy_skor": iy, "goller": goller,
            "istatistik": {"tum": per("All"), "iy": per("FirstHalf"), "iy2": per("SecondHalf")},
            "kadro": {"tur": lu.get("lineupType"), "kaynak": lu.get("source"), "ev": kadro("homeTeam"),
                      "dep": kadro("awayTeam")}}


def fd_bicimi(m: dict, yarisma: str = "FOTMOB") -> dict | None:
    """`fi.devre_profili` ile uyumlu satır (yalnızca biten, İY skoru olan maç)."""
    if not m.get("bitti") or not m.get("skor"):
        return None
    iy = m.get("iy_skor") or (None, None)
    return {"kaynak_id": f"fotmob:{m['id']}", "ev": m["ev"], "dep": m["dep"], "iy_ev": iy[0], "iy_dep": iy[1],
            "normal_sure_ev": m["skor"][0], "normal_sure_dep": m["skor"][1], "durum": "FINISHED",
            "utc_baslama": (m.get("utc") or "").replace(".000Z", "+00:00").replace("Z", "+00:00"),
            "yarisma": yarisma, "asama": "REGULAR_SEASON"}


# ------------------------------------------------------------------------------------------------ kimlik
_HARF = str.maketrans({"ø": "o", "æ": "ae", "å": "a", "đ": "d", "ł": "l", "ı": "i", "ß": "ss", "œ": "oe"})


def ad_normal(s: str) -> str:
    import unicodedata
    s = (s or "").casefold().translate(_HARF)
    s = "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9. ]+", " ", s).strip()


def ad_uyumu(a: str, b: str, benzerlik=None) -> float:
    """0–1 uyum: dize benzerliği ile kısaltma/önek uyumunun büyüğü ('Un. Craiova' ~ 'Universitatea Craiova',
    'S. Moskova' ~ 'Spartak Moscow' kısmen). Kimlik kanıtı tek başına değildir; hizalama kuralıyla birlikte kullanılır."""
    if benzerlik is None:
        from fi.takim_adlari import benzerlik
    na, nb = ad_normal(a), ad_normal(b)
    skor = benzerlik(na, nb)
    ta, tb = [t for t in na.replace(".", ". ").split() if t], [t for t in nb.split() if t]
    if ta and tb:
        def eslesir(t, digerleri):
            kok = t.rstrip(".")
            if not kok:
                return False
            return any(d == kok or (len(kok) >= 3 and (d.startswith(kok) or kok.startswith(d[:len(kok)]) and d[:3] == kok[:3]))
                       or (t.endswith(".") and d.startswith(kok)) for d in digerleri)
        kisa, uzun = (ta, tb) if len(ta) <= len(tb) else (tb, ta)
        onek = sum(eslesir(t, uzun) for t in kisa) / len(kisa)
        skor = max(skor, 0.9 * onek)
    return round(skor, 3)


def fikstur_hizala(fikstur: list[dict], utc_baslama: str, ev_adi: str, dep_adi: str,
                   benzerlik=None, esik: float = 0.6, kesin: float = 0.9) -> dict:
    """Nesine maçını FotMob fikstürüne hizalar. Zorunlu: AYNI başlama dakikası. Sonra:
    - 'iki_taraf': iki takım uyumu ≥ esik (ev/dep sırası korunarak) ve tek aday;
    - 'tek_aday_bir_taraf_kesin': o dakikada lig sayfasında TEK maç var ve bir takım ≥ kesin (ör. 'OB' ~ 'Odense'
      kısaltması; diğer takım birebir aynı).
    Birden çok aday varsa yalnızca 'iki_taraf' kabul edilir. Kural kanıta yazılır; aksi hâlde 'belirsiz'/'yok'."""
    hedef = utc_baslama[:16]
    ayni_dk = [m for m in fikstur if (m.get("utc") or "")[:16] == hedef]
    puanli = [(m, ad_uyumu(ev_adi, m["ev"] or "", benzerlik), ad_uyumu(dep_adi, m["dep"] or "", benzerlik)) for m in ayni_dk]
    iki = [x for x in puanli if x[1] >= esik and x[2] >= esik]
    if len(iki) == 1:
        m, a, b = iki[0]
        return {"durum": "hizali", "mac": m, "kanit": {"utc": hedef, "kural": "iki_taraf", "ev_uyum": a, "dep_uyum": b}}
    if not iki and len(puanli) == 1 and max(puanli[0][1], puanli[0][2]) >= kesin:
        m, a, b = puanli[0]
        return {"durum": "hizali", "mac": m, "kanit": {"utc": hedef, "kural": "tek_aday_bir_taraf_kesin",
                                                        "ev_uyum": a, "dep_uyum": b}}
    return {"durum": "belirsiz" if (iki or puanli) else "yok", "aday_sayisi": len(puanli),
            "adaylar": [{"ev": x[0]["ev"], "dep": x[0]["dep"], "ev_uyum": x[1], "dep_uyum": x[2]} for x in puanli[:3]]}


def takim_son_maclari(fikstur: list[dict], takim_id: str, once_utc: str, n: int = 10) -> list[dict]:
    z = [m for m in fikstur if m["bitti"] and not m["iptal"] and takim_id in (m["ev_id"], m["dep_id"])
         and (m.get("utc") or "") < once_utc]
    return sorted(z, key=lambda m: m["utc"])[-n:]
