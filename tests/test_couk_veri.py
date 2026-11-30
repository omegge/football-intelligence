"""co.uk entegrasyonu: ad hizalaması (skor+tarih oyu), çelişki/belirsizlik, alan doğrulaması, olay sayıları, kesim."""
from uygulama import couk_veri as C


def _fd(t, ev, dep, a, b, iy=(0, 0)):
    return {"durum": "FINISHED", "utc_baslama": f"{t}T15:00:00+00:00", "ev": ev, "dep": dep,
            "normal_sure_ev": a, "normal_sure_dep": b, "iy_ev": iy[0], "iy_dep": iy[1], "yarisma": "PL"}


def _cu(t, ev, dep, a, b, iy=(0, 0), xg=(1.0, 1.0), k=(5, 5), y=(2, 2)):
    return {"tarih": t, "ev": ev, "deplasman": dep, "ev_gol": a, "dep_gol": b, "iy_ev_gol": iy[0], "iy_dep_gol": iy[1],
            "ev_xg": xg[0], "dep_xg": xg[1], "ev_korner": k[0], "dep_korner": k[1], "ev_sari": y[0], "dep_sari": y[1],
            "ev_kirmizi": 0, "dep_kirmizi": 0, "ev_sut": 10}


FD = [_fd("2026-08-10", "Alpha FC", "Beta FC", 2, 1), _fd("2026-08-17", "Beta FC", "Alpha FC", 0, 0),
      _fd("2026-08-24", "Alpha FC", "Beta FC", 3, 2, (1, 1)), _fd("2026-08-31", "Beta FC", "Alpha FC", 1, 4)]
CU = [_cu("2026-08-10", "Alpha", "Beta", 2, 1), _cu("2026-08-17", "Beta", "Alpha", 0, 0),
      _cu("2026-08-24", "Alpha", "Beta", 3, 2, (1, 0), xg=(2.5, 0.4), k=(7, 4), y=(3, 3)), _cu("2026-08-31", "Beta", "Alpha", 1, 4)]


def test_ad_haritasi_skor_tarih_oyu():
    h = C.ad_haritasi(CU, FD)
    assert h["harita"]["Alpha"]["fd_adi"] == "Alpha FC" and h["harita"]["Beta"]["oy"] == 4


def test_yetersiz_oy_belirsiz_kalir():
    h = C.ad_haritasi(CU[:2], FD)                     # 2 oy < ESIK_OY
    assert not h["harita"] and set(h["belirsiz"]) == {"Alpha", "Beta"}


def test_ayni_gun_ayni_skor_iki_aday_oy_vermez():
    fd = FD + [_fd("2026-08-10", "Gamma FC", "Delta FC", 2, 1)]
    h = C.ad_haritasi(CU, fd)
    assert h["harita"]["Alpha"]["oy"] == 3            # 10.08 belirsiz → oy yok


def test_alan_dogrulamasi_iy_farki_kaydedilir():
    h = C.ad_haritasi(CU, FD)["harita"]
    d = C.alan_dogrulamasi(CU, FD, h)
    assert d["sayilar"]["eslesen"] == 4 and d["sayilar"]["ms_uyum"] == 4
    assert d["sayilar"]["iy_uyum"] == 3 and d["iy_farklari"][0]["couk_iy"] == [1, 0]
    assert "korner" in d["tek_kaynak_alanlar"]


def test_takim_sayimlari_once_ve_saha():
    s = C.takim_sayimlari(CU, "Alpha", None, "2026-08-31")
    assert s["n"] == 3 and s["xg_lehine"] == 1 and s["korner_toplam_ust_10.5"] == 1 and s["kart_toplam_ust_5.5"] == 1
    assert C.takim_sayimlari(CU, "Alpha", "ev", "2026-12-01")["n"] == 2


def test_aday_kriteri_ve_kesim(tmp_path):
    from uygulama import aday as A
    paket = {"PL": {"veri": {"maclar": CU, "son_tarih": "2026-08-24", "sha256": "x", "indirme_utc": "z"},
                    "harita": C.ad_haritasi(CU, FD)}}
    k = A._couk_kriteri(paket, "PL", {"ev": "Alpha FC", "dep": "Beta FC"}, FD, "2026-09-05T00:00:00+00:00")
    assert k["durum"] == "var" and k["deger"]["couk_disi_son_maclar"] == {"ev": 1, "dep": 1}
    assert k["deger"]["eski_veri"] and k["deger"]["couk_gecikme_gun"] == 12            # fd'de co.uk dışı maç var
    t = A._couk_kriteri(paket, "PL", {"ev": "Alpha FC", "dep": "Beta FC"}, FD[:3], "2026-08-26T00:00:00+00:00")
    assert not t["deger"]["eski_veri"]
    assert "iy" not in str(k["deger"]["ev_tumu"])     # İY devre_profili'nde; çift sayım yok
    assert A._couk_kriteri(paket, "CL", {"ev": "a", "dep": "b"}, FD, "2026-09-05")["durum"] == "veri_yok"
    assert A._couk_kriteri({}, "PL", {"ev": "Alpha FC", "dep": "Beta FC"}, FD, "2026-09-05")["durum"] == "veri_yok"


def test_indir_onbellek_ve_oran_atilir(tmp_path):
    csv = "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,HTHG,HTAG,HC,AC,B365H\nE0,10/08/2026,Alpha,Beta,2,1,1,0,5,4,1.9\n"
    v = C.indir("E0", kok=tmp_path, acici=lambda u: csv.encode())
    assert v["maclar"][0]["ev"] == "Alpha" and "B365H" not in str(v["maclar"])
    v2 = C.indir("E0", kok=tmp_path, acici=lambda u: (_ for _ in ()).throw(AssertionError("ağ")))   # önbellekten
    assert v2["sha256"] == v["sha256"]


def test_karsit_bayraklar():
    from uygulama import aday as A
    sg = {"durum": "var", "deger": {"ev": {"sira": 2}, "dep": {"sira": 17}, "takim_sayisi": 18}}
    cu = {"durum": "var", "deger": {"ev_tumu": {"xg_n": 10, "xg_lehine": 3, "gol_xg_ustu": 8},
                                    "dep_tumu": {"xg_n": 10, "xg_lehine": 7, "gol_xg_ustu": 2}, "eski_veri": True}}
    k = A.karsit_bayraklar({"sezon_gucu": sg, "couk_istatistik": cu})
    b = {(x["taraf"], x["bayrak"]) for x in k["deger"]["bayraklar"]}
    assert b == {("ev", "sira_xg_ile_desteklenmiyor"), ("ev", "gol_xg_ustu_sapma"), ("dep", "kotu_sira_iyi_xg")}
    assert k["deger"]["eski_veri"] and "maddi değil" in k["not"]
    assert A.karsit_bayraklar({"sezon_gucu": sg})["durum"] == "veri_yok"
    cu["deger"]["ev_tumu"] = {"xg_n": 10, "xg_lehine": 6, "gol_xg_ustu": 5}
    cu["deger"]["dep_tumu"] = {"xg_n": 10, "xg_lehine": 4, "gol_xg_ustu": 5}
    assert A.karsit_bayraklar({"sezon_gucu": sg, "couk_istatistik": cu})["durum"] == "yok"
