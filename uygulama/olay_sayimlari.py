"""Market koşulu → maç bazında olay sayısı (30.11.2026). Olasılık DEĞİLDİR; yalnızca "kaç maçta gerçekleşti".

Her koşul, takımın bakış açısından (kendi/rakip) tek maçta doğru/yanlış olan bir yüklemdir; ev sahibi iç saha
maçlarında, deplasman takımı dış saha maçlarında ve ikisi de tüm maçlarında sayılır. Kaynak: football-data.org
(skor, İY) + football-data.co.uk (xG, korner, kart; tek kaynak). Yalnızca başlamadan önceki maçlar (`once`).
Kart koşulları sarı + kırmızı SAYISIDIR; Nesine "kart puanı" kırmızıyı 2 sayar → koşulla tam eşleşmez (işaretlenir).
"""
from __future__ import annotations

from typing import Callable

KOSULLAR: dict[str, tuple[str, Callable]] = {
    # ad: (açıklama, f(k, r, ki, ri, c) → bool|None)  k/r: kendi/rakip MS gol; ki/ri: İY; c: co.uk satırı (kendi bakışı)
    "ms_kazandi": ("maçı kazandı", lambda k, r, ki, ri, c: k > r),
    "ms_berabere": ("berabere", lambda k, r, ki, ri, c: k == r),
    "ms_kaybetti": ("kaybetti", lambda k, r, ki, ri, c: k < r),
    "iy_onde": ("İY önde", lambda k, r, ki, ri, c: None if ki is None else ki > ri),
    "iy_berabere": ("İY berabere", lambda k, r, ki, ri, c: None if ki is None else ki == ri),
    "iy_geride": ("İY geride", lambda k, r, ki, ri, c: None if ki is None else ki < ri),
    "iyms_X_kazandi": ("İY/MS X/kendi", lambda k, r, ki, ri, c: None if ki is None else ki == ri and k > r),
    "iyms_X_X": ("İY/MS X/X", lambda k, r, ki, ri, c: None if ki is None else ki == ri and k == r),
    "iyms_X_kaybetti": ("İY/MS X/rakip", lambda k, r, ki, ri, c: None if ki is None else ki == ri and k < r),
    "iy_0_0": ("İY 0-0", lambda k, r, ki, ri, c: None if ki is None else ki == ri == 0),
    "y2_kazandi": ("2. yarıyı kazandı", lambda k, r, ki, ri, c: None if ki is None else (k - ki) > (r - ri)),
    "y2_daha_cok_gol": ("toplam 2Y gol > 1Y gol", lambda k, r, ki, ri, c: None if ki is None else (k + r - ki - ri) > (ki + ri)),
    "kendi_gol_0": ("gol atamadı", lambda k, r, ki, ri, c: k == 0),
    "rakip_gol_0": ("gol yemedi", lambda k, r, ki, ri, c: r == 0),
    "kendi_gol_2p": ("2+ gol attı", lambda k, r, ki, ri, c: k >= 2),
    "kg": ("KG var", lambda k, r, ki, ri, c: k > 0 and r > 0),
    "ust_2_5": ("toplam 2.5 üst", lambda k, r, ki, ri, c: k + r > 2.5),
    "ust_3_5": ("toplam 3.5 üst", lambda k, r, ki, ri, c: k + r > 3.5),
    "alt_1_5": ("toplam 1.5 alt", lambda k, r, ki, ri, c: k + r < 1.5),
    "korner_ust_9_5": ("toplam korner ≥ 10", lambda k, r, ki, ri, c: None if not c else c["kk"] + c["rk"] > 9.5),
    "korner_alt_8_5": ("toplam korner ≤ 8", lambda k, r, ki, ri, c: None if not c else c["kk"] + c["rk"] < 8.5),
    "korner_kendi_cok": ("korneri rakipten fazla", lambda k, r, ki, ri, c: None if not c else c["kk"] > c["rk"]),
    "kart_ust_4_5": ("sarı+kırmızı ≥ 5 (≠ kart puanı)", lambda k, r, ki, ri, c: None if not c else c["kart"] > 4.5),
    "kart_ust_5_5": ("sarı+kırmızı ≥ 6 (≠ kart puanı)", lambda k, r, ki, ri, c: None if not c else c["kart"] > 5.5),
    "xg_ustun": ("xG rakipten fazla", lambda k, r, ki, ri, c: None if not c else c["kx"] > c["rx"]),
}


def _bakis(m: dict, takim: str, couk: dict | None) -> tuple:
    ev = m["ev"] == takim
    k, r = (m["normal_sure_ev"], m["normal_sure_dep"]) if ev else (m["normal_sure_dep"], m["normal_sure_ev"])
    ki, ri = (m.get("iy_ev"), m.get("iy_dep")) if ev else (m.get("iy_dep"), m.get("iy_ev"))
    c = None
    if couk and couk.get("ev_korner") is not None:
        c = {"kk": couk["ev_korner"] if ev else couk["dep_korner"], "rk": couk["dep_korner"] if ev else couk["ev_korner"],
             "kx": couk.get("ev_xg") if ev else couk.get("dep_xg"), "rx": couk.get("dep_xg") if ev else couk.get("ev_xg"),
             "kart": (couk.get("ev_sari") or 0) + (couk.get("dep_sari") or 0) + (couk.get("ev_kirmizi") or 0)
             + (couk.get("dep_kirmizi") or 0)}
        if c["kx"] is None:
            c = {**c, "kx": 0, "rx": 0}
    return k, r, ki, ri, c


def sayimlar(fd: list[dict], takim: str, saha: str | None, once: str, couk_bul: Callable | None = None,
             n: int = 10, yarisma: str | None = None) -> dict:
    """takımın son n bitmiş maçında her koşulun sayısı: {kosul: {"sayi","n"}} + maç listesi (denetim için)."""
    z = [m for m in fd if m.get("durum") == "FINISHED" and m.get("normal_sure_ev") is not None and m["utc_baslama"] < once
         and takim in (m["ev"], m["dep"]) and (saha is None or m["ev" if saha == "ev" else "dep"] == takim)
         and (yarisma is None or m.get("yarisma") == yarisma)]
    z = sorted(z, key=lambda m: m["utc_baslama"])[-n:]
    out = {}
    for ad, (_, f) in KOSULLAR.items():
        v = [f(*_bakis(m, takim, couk_bul(m) if couk_bul else None)) for m in z]
        v = [x for x in v if x is not None]
        out[ad] = {"sayi": sum(bool(x) for x in v), "n": len(v)}
    return {"n": len(z), "kosullar": out,
            "maclar": [f"{m['utc_baslama'][:10]} {m['ev']} {m['normal_sure_ev']}-{m['normal_sure_dep']} {m['dep']}"
                       f" (İY {m.get('iy_ev')}-{m.get('iy_dep')})" for m in z]}


def ayrisan_kosullar(ev: dict, dep: dict, esik: float = 0.7) -> list[dict]:
    """İki tarafın (ev iç saha, dep dış saha) AYNI yönü gösterdiği koşullar — araştırma adayı listesi, puan değil.
    Ev için 'kendi' koşulu dep için 'rakip' koşuludur; eşleme açıkça tanımlı (simetrik olmayanlar atlanır)."""
    karsi = {"ms_kazandi": "ms_kaybetti", "ms_kaybetti": "ms_kazandi", "ms_berabere": "ms_berabere",
             "iy_onde": "iy_geride", "iy_geride": "iy_onde", "iy_berabere": "iy_berabere", "iy_0_0": "iy_0_0",
             "iyms_X_kazandi": "iyms_X_kaybetti", "iyms_X_kaybetti": "iyms_X_kazandi", "iyms_X_X": "iyms_X_X",
             "y2_daha_cok_gol": "y2_daha_cok_gol", "kendi_gol_0": "rakip_gol_0", "rakip_gol_0": "kendi_gol_0",
             "kg": "kg", "ust_2_5": "ust_2_5", "ust_3_5": "ust_3_5", "alt_1_5": "alt_1_5",
             "korner_ust_9_5": "korner_ust_9_5", "korner_alt_8_5": "korner_alt_8_5", "kart_ust_4_5": "kart_ust_4_5",
             "kart_ust_5_5": "kart_ust_5_5"}
    out = []
    for a, b in karsi.items():
        x, y = ev["kosullar"][a], dep["kosullar"][b]
        if x["n"] >= 4 and y["n"] >= 4:
            ox, oy = x["sayi"] / x["n"], y["sayi"] / y["n"]
            if ox >= esik and oy >= esik:
                out.append({"kosul_ev_bakisi": a, "aciklama": KOSULLAR[a][0], "ev": f"{x['sayi']}/{x['n']}",
                            "dep": f"{y['sayi']}/{y['n']}"})
    return out
