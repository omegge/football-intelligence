"""Devre profili: maç bazında olay SAYILARI (football-data.org İY + normal süre skorları).

Kurallar (CLAUDE.md "Devre verisi", "İstatistiği markete olay sayısıyla bağla"):
- Yalnızca maç bazında İY ve normal süre skoru olan bitmiş maçlar sayılır; İY skoru olmayan maç atlanır ve
  `iy_skoru_eksik` içinde sayılır (0 sayılmaz).
- Çıktı olasılık DEĞİLDİR: her olay "sayi / n" olarak verilir. Geçmiş gerçekleşme sıklığı bağımsız olasılık
  olarak sunulmaz ve hiçbir modele girdi olmaz.
- Oran/bülten verisi okunmaz (MK-1); girdi football-data.org biçimindeki maç listesidir.
"""
from __future__ import annotations

# olay anahtarı -> (açıklama, ilgili Nesine market ailesi: yalnızca eşleme ipucu, olasılık değil)
OLAYLAR = {
    "iy_onde": ("İlk yarıyı önde bitirdi", "1. Yarı Sonucu"),
    "iy_berabere": ("İlk yarı berabere", "1. Yarı Sonucu"),
    "iy_geride": ("İlk yarıyı geride bitirdi", "1. Yarı Sonucu"),
    "iy_0_0": ("İlk yarı 0-0", "1. Yarı 0,5 Gol Alt/Üst"),
    "iy_gol_atti": ("İlk yarıda gol attı", "Ev/Deplasman 1. yarı gol"),
    "iy_gol_yedi": ("İlk yarıda gol yedi", "Ev/Deplasman 1. yarı gol"),
    "iy_kg": ("İlk yarıda karşılıklı gol", "1. Yarı Karşılıklı Gol"),
    "ms_galibiyet": ("Maçı kazandı (normal süre)", "Maç Sonucu"),
    "ms_beraberlik": ("Berabere (normal süre)", "Maç Sonucu"),
    "ms_maglubiyet": ("Maçı kaybetti (normal süre)", "Maç Sonucu"),
    "kg": ("Karşılıklı gol (maç)", "Karşılıklı Gol"),
    "ust_2_5": ("Toplam gol ≥ 3", "2,5 Gol Alt/Üst"),
    "ikinci_yari_gol_atti": ("2. yarıda gol attı", "İki yarıda gol"),
    "iki_yarida_gol_atti": ("İki yarıda da gol attı", "Ev/Deplasman İki Yarıda da Gol"),
    "kendi_1y_cok": ("Kendi golü: 1. yarı > 2. yarı", "Hangi Yarıda Daha Çok Gol Atar: 1."),
    "kendi_2y_cok": ("Kendi golü: 2. yarı > 1. yarı", "Hangi Yarıda Daha Çok Gol Atar: 2."),
    "kendi_esit": ("Kendi golü: iki yarıda eşit", "Hangi Yarıda Daha Çok Gol Atar: Eşit"),
    "toplam_2y_cok": ("Toplam gol: 2. yarı > 1. yarı", "En Çok Gol Olacak Yarı: 2. Y"),
    "toplam_1y_cok": ("Toplam gol: 1. yarı > 2. yarı", "En Çok Gol Olacak Yarı: 1. Y"),
    "bir_yariyi_kazandi": ("En az bir yarıyı kazandı", "Herhangi Bir Yarıyı Kazanır"),
    "iki_yariyi_kazandi": ("İki yarıyı da kazandı", "Her İki Yarıyı da Kazanır"),
    "rakip_bir_yariyi_kazandi": ("Rakip en az bir yarıyı kazandı", "Rakip Herhangi Bir Yarıyı Kazanır"),
}
IY_MS = [f"{a}/{b}" for a in "1X2" for b in "1X2"]


def _skorlar(m: dict, takim: str) -> tuple[int, int, int, int] | None:
    """(iy_atilan, iy_yenilen, ms_atilan, ms_yenilen) takımın bakış açısından; İY ya da normal süre yoksa None."""
    ev = m["ev"] == takim
    msa, msy = (m.get("normal_sure_ev"), m.get("normal_sure_dep"))
    if msa is None:
        msa, msy = m.get("ms_ev"), m.get("ms_dep")
    iya, iyy = m.get("iy_ev"), m.get("iy_dep")
    if None in (msa, msy, iya, iyy):
        return None
    return (iya, iyy, msa, msy) if ev else (iyy, iya, msy, msa)


def profil(maclar: list[dict], takim: str, saha: str | None = None, n: int = 10,
           once: str | None = None) -> dict:
    """Takımın son `n` bitmiş maçındaki devre olay sayıları.

    saha: None (bütün maçlar) | "ev" | "dep" (yalnızca o konumdaki maçlar).
    once: ISO UTC; yalnızca bu zamandan önce başlamış maçlar (geleceği sızdırmamak için).
    """
    if saha not in (None, "ev", "dep"):
        raise ValueError("saha: None | 'ev' | 'dep'")
    gorulen, aday = set(), []
    for m in maclar:
        if m.get("durum") != "FINISHED" or takim not in (m.get("ev"), m.get("dep")):
            continue
        if saha and m.get(saha) != takim:
            continue
        if once and m["utc_baslama"] >= once:
            continue
        kimlik = m.get("kaynak_id") or (m["utc_baslama"], m["ev"], m["dep"])
        if kimlik in gorulen:                      # aynı maç iki dosyada (ör. lig + kupa) tekrar sayılmaz
            continue
        gorulen.add(kimlik)
        aday.append(m)
    aday.sort(key=lambda m: m["utc_baslama"])
    sayilar = {k: 0 for k in OLAYLAR}
    iy_ms = {k: 0 for k in IY_MS}
    satirlar, eksik = [], 0
    for m in aday[::-1]:
        if len(satirlar) >= n:
            break
        s = _skorlar(m, takim)
        if s is None:
            eksik += 1
            continue
        a, b, c, d = s
        a2, b2 = c - a, d - b                       # 2. yarı golleri
        sayilar["iy_onde"] += a > b
        sayilar["iy_berabere"] += a == b
        sayilar["iy_geride"] += a < b
        sayilar["iy_0_0"] += a == 0 and b == 0
        sayilar["iy_gol_atti"] += a > 0
        sayilar["iy_gol_yedi"] += b > 0
        sayilar["iy_kg"] += a > 0 and b > 0
        sayilar["ms_galibiyet"] += c > d
        sayilar["ms_beraberlik"] += c == d
        sayilar["ms_maglubiyet"] += c < d
        sayilar["kg"] += c > 0 and d > 0
        sayilar["ust_2_5"] += c + d >= 3
        sayilar["ikinci_yari_gol_atti"] += a2 > 0
        sayilar["iki_yarida_gol_atti"] += a > 0 and a2 > 0
        sayilar["kendi_1y_cok"] += a > a2
        sayilar["kendi_2y_cok"] += a2 > a
        sayilar["kendi_esit"] += a == a2
        sayilar["toplam_2y_cok"] += (a2 + b2) > (a + b)
        sayilar["toplam_1y_cok"] += (a + b) > (a2 + b2)
        sayilar["bir_yariyi_kazandi"] += a > b or a2 > b2
        sayilar["iki_yariyi_kazandi"] += a > b and a2 > b2
        sayilar["rakip_bir_yariyi_kazandi"] += b > a or b2 > a2
        iy = "1" if a > b else ("X" if a == b else "2")
        ms = "1" if c > d else ("X" if c == d else "2")
        iy_ms[f"{iy}/{ms}"] += 1
        ev = m["ev"] == takim
        satirlar.append({"utc": m["utc_baslama"], "yarisma": m.get("yarisma"), "saha": "E" if ev else "D",
                         "rakip": m["dep"] if ev else m["ev"], "iy": f"{a}-{b}", "ms": f"{c}-{d}",
                         "kaynak_id": m.get("kaynak_id")})
    return {"takim": takim, "saha": saha or "tumu", "n": len(satirlar), "istenen_n": n,
            "iy_skoru_eksik": eksik, "sayilar": sayilar, "iy_ms": iy_ms, "maclar": satirlar,
            "not": "olay sayısıdır (sayi/n); olasılık değildir, modele girmez"}


def tablo(maclar: list[dict], yarisma: str | None = None, asama: str = "REGULAR_SEASON", once: str | None = None) -> dict:
    """Bitmiş lig maçlarından puan tablosu: takım -> {sira, oynanan, puan, atilan, yenilen}. Oran kullanılmaz.
    once: yalnızca bu zamandan önce başlamış maçlar (geleceği sızdırmamak için)."""
    t: dict = {}
    for m in maclar:
        if m.get("durum") != "FINISHED" or (asama and m.get("asama") != asama):
            continue
        if once and m["utc_baslama"] >= once:
            continue
        if yarisma and m.get("yarisma") != yarisma:
            continue
        x, y = m.get("normal_sure_ev", m.get("ms_ev")), m.get("normal_sure_dep", m.get("ms_dep"))
        if x is None or y is None:
            continue
        for a, b, ga, gb in ((m["ev"], m["dep"], x, y), (m["dep"], m["ev"], y, x)):
            r = t.setdefault(a, {"oynanan": 0, "puan": 0, "atilan": 0, "yenilen": 0})
            r["oynanan"] += 1
            r["puan"] += 3 if ga > gb else (1 if ga == gb else 0)
            r["atilan"] += ga
            r["yenilen"] += gb
    sirali = sorted(t.items(), key=lambda kv: (-kv[1]["puan"], -(kv[1]["atilan"] - kv[1]["yenilen"]), -kv[1]["atilan"]))
    return {ad: {"sira": i + 1, **r} for i, (ad, r) in enumerate(sirali)}


def son_mac_utc(maclar: list[dict], takim: str, once: str) -> str | None:
    """Takımın `once` zamanından önceki son bitmiş maçının başlama zamanı (fikstür/dinlenme için)."""
    z = [m["utc_baslama"] for m in maclar if m.get("durum") == "FINISHED" and takim in (m.get("ev"), m.get("dep"))
         and m["utc_baslama"] < once]
    return max(z) if z else None
