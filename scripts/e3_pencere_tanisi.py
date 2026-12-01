"""E3 γ/δ penceresi tanısı (yalnızca tanı; üretim modeli ve donmuş tahminler DEĞİŞMEZ).

Eski kayıt: output/model/e2_kayit (OpenFootball yerel kopya, son maç ~2026-09-20).
Yeni kayıt (v2): aynı yürüyen test, veri = OpenFootball + football-data.org 2026-27 (guncel.lig_guncel), ayrı klasör
output/model/e2_kayit_v2. Karşılaştırma: 2026-09-21 sonrası bitmiş maçlarda, AYNI temel λ'larla (v2 kayıtları, yürüyen
test → yalnızca maç öncesi veri) yalnızca γ/δ düzeltmesi değişir: eski = pencere sonu 20.09'da donmuş γ/δ; yeni = her maç
için yalnızca o maçtan önceki kayıtlardan γ/δ (sızıntı yok). Ölçüt: MS log-kayıp ve Brier (kalibrasyon kanıtı değildir;
küçük örneklem)."""
from __future__ import annotations

import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np

KOK = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(KOK / "lib"), str(KOK)]
from fi.model import e3 as E3, yeni_gol as Y  # noqa: E402
from fi.model.goller import GolModeli, skor_matrisi  # noqa: E402
from fi.model.pazar_modelleri import MatrisKaydedici  # noqa: E402

V2 = Y.CIKTI / "e2_kayit_v2"


def kayitlar_v2(lig: str, ceza: float) -> list[dict]:
    yol = V2 / f"{lig}_c{ceza:g}.json"
    if yol.exists():
        return json.loads(yol.read_text())
    from fi.kaynaklar import guncel as G, openfootball as O
    maclar, _ = G.lig_guncel(lig)
    gm = GolModeli(xi=0.003, pencere_gun=1095, ceza=ceza, yeni_hucum=0.8, yeni_savunma=1.2)
    kay = Y.yuruyen_test(maclar, [MatrisKaydedici(gm, True), MatrisKaydedici(gm, False)], Y.BASLANGIC, None,
                         O.sezon_takimlari(maclar))
    sirali = sorted(maclar, key=lambda m: m["tarih"])
    tarihler = [m["tarih"] for m in sirali]
    toplam = np.cumsum([m["ev_gol"] + m["dep_gol"] for m in sirali])
    import bisect
    out = []
    for k in sorted(kay, key=lambda k: k["tarih"]):
        bas = (date.fromisoformat(k["tarih"]) - timedelta(days=365)).isoformat()
        i0, i1 = bisect.bisect_left(tarihler, bas), bisect.bisect_left(tarihler, k["tarih"])
        n = i1 - i0
        mu = float((toplam[i1 - 1] - (toplam[i0 - 1] if i0 else 0)) / n) if n >= 50 else None
        t = k["tahmin"]["dixon_coles"]
        out.append({"lig": lig, "tarih": k["tarih"], "ev_gol": k["ev_gol"], "dep_gol": k["dep_gol"], "lh": t["lh"],
                    "la": t["la"], "rho": t["rho"], "mu365": mu})
    V2.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(out))
    return out


def gd_kestir(kay: list[dict], once: str) -> tuple[float, float, str | None]:
    bas = (date.fromisoformat(once) - timedelta(days=E3.PENCERE_A_GUN)).isoformat()
    k = [x for x in kay if x["mu365"] is not None and bas <= x["tarih"] < once]
    if len(k) < E3.EN_AZ_A:
        return 1.0, 0.0, None
    base = np.array([E3.e2_lambdalar(x) for x in k])
    s = np.array([0 if x["ev_gol"] > x["dep_gol"] else 1 if x["ev_gol"] == x["dep_gol"] else 2 for x in k])
    g, d, _ = E3.gamma_delta_kestir(base[:, 0], base[:, 1], s)
    return g, d, k[-1]["tarih"]


def ms_olasilik(lh, la):
    m = skor_matrisi(lh, la, 0.0)
    return np.array([np.tril(m, -1).sum(), np.trace(m), np.triu(m, 1).sum()])


def tani(lig: str, bas="2026-09-21", son="2026-11-30") -> dict:
    eski = [x for x in Y.kayitlar(lig, E3.E2_SPEC["ceza"])]
    yeni = kayitlar_v2(lig, E3.E2_SPEC["ceza"])
    g0, d0, s0 = gd_kestir(eski, "2026-12-01")          # eski kayıtlarla bugün kestirim = 20.09'da donmuş pencere
    test = [x for x in yeni if bas <= x["tarih"] < son and x["mu365"] is not None]
    sonuc = {"eski": [], "yeni": []}
    onb = {}
    for x in test:
        ay = x["tarih"][:7]
        if ay not in onb:
            onb[ay] = gd_kestir(yeni, x["tarih"][:8] + "01")   # aylık yeniden kestirim, yalnızca ay başından önce
        g1, d1, _ = onb[ay]
        b = E3.e2_lambdalar(x)
        y = 0 if x["ev_gol"] > x["dep_gol"] else 1 if x["ev_gol"] == x["dep_gol"] else 2
        for ad, (g, d) in (("eski", (g0, d0)), ("yeni", (g1, d1))):
            lh, la = E3.donustur(b[0], b[1], g, d)
            p = ms_olasilik(lh, la)
            p = p / p.sum()
            sonuc[ad].append((-math.log(max(p[y], 1e-12)), float(((p - np.eye(3)[y]) ** 2).sum())))
    ozet = {ad: {"n": len(v), "log_kayip": round(float(np.mean([a for a, _ in v])), 4) if v else None,
                 "brier": round(float(np.mean([b for _, b in v])), 4) if v else None} for ad, v in sonuc.items()}
    return {"lig": lig, "eski_pencere_son": s0, "eski_gamma_delta": [round(g0, 3), round(d0, 3)],
            "yeni_son_kayit": yeni[-1]["tarih"] if yeni else None, "test_araligi": [bas, son], **ozet}


if __name__ == "__main__":
    for lig in sys.argv[1:] or ["it.1"]:
        print(json.dumps(tani(lig), ensure_ascii=False))
