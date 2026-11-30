"""Olay sayımları: başlama öncesi süzme, kendi/rakip bakışı, İY/MS, 2Y, korner/kart (co.uk), iki yönlü uyum listesi."""
from uygulama import olay_sayimlari as OS


def _m(t, ev, dep, x, y, iy, yarisma="PL"):
    return {"durum": "FINISHED", "yarisma": yarisma, "utc_baslama": f"{t}T15:00:00Z", "ev": ev, "dep": dep,
            "normal_sure_ev": x, "normal_sure_dep": y, "iy_ev": iy[0], "iy_dep": iy[1]}


FD = [_m("2026-10-01", "A", "X", 2, 1, (0, 0)), _m("2026-10-08", "Y", "A", 0, 0, (0, 0)), _m("2026-10-15", "A", "Z", 0, 1, (0, 1)),
      _m("2026-10-22", "W", "A", 1, 3, (1, 1)), _m("2026-12-01", "A", "Q", 9, 0, (5, 0))]


def test_bakis_ve_once():
    s = OS.sayimlar(FD, "A", None, "2026-11-30T00:00:00Z")
    k = s["kosullar"]
    assert s["n"] == 4                                                   # 01.12 maçı sayılmaz
    assert k["ms_kazandi"] == {"sayi": 2, "n": 4} and k["iyms_X_kazandi"] == {"sayi": 2, "n": 4}
    assert k["kendi_gol_0"] == {"sayi": 2, "n": 4} and k["y2_daha_cok_gol"]["sayi"] == 1
    assert OS.sayimlar(FD, "A", "dep", "2026-11-30T00:00:00Z")["n"] == 2


def test_couk_kosullari_ve_eksik_veri():
    cu = {"ev_korner": 7, "dep_korner": 4, "ev_xg": 1.2, "dep_xg": 0.8, "ev_sari": 3, "dep_sari": 2, "ev_kirmizi": 1, "dep_kirmizi": 0}
    s = OS.sayimlar(FD, "A", "ev", "2026-11-30T00:00:00Z", couk_bul=lambda m: cu if m["dep"] == "X" else None)
    k = s["kosullar"]
    assert k["korner_ust_9_5"] == {"sayi": 1, "n": 1} and k["kart_ust_5_5"] == {"sayi": 1, "n": 1} and k["xg_ustun"]["sayi"] == 1


def test_iki_yonlu_uyum():
    e = {"kosullar": {a: {"sayi": 4, "n": 5} for a in OS.KOSULLAR}}
    d = {"kosullar": {a: {"sayi": 1, "n": 5} for a in OS.KOSULLAR}}
    d["kosullar"]["kg"] = {"sayi": 4, "n": 5}
    r = OS.ayrisan_kosullar(e, d)
    assert [x["kosul_ev_bakisi"] for x in r] == ["kg"]
    d["kosullar"]["kg"] = {"sayi": 3, "n": 3}                            # n<4 → sayılmaz
    assert OS.ayrisan_kosullar(e, d) == []
