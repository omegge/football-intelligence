"""co.uk fikstür hizalaması: zaman dilimi, tek aday, belirsizlik, kimlik yaşı, onay (yalnızca ekleme), sayımlar."""
from datetime import datetime, timezone

import pytest

from uygulama import couk_kimlik as K

FIX = ("Div,Date,Time,HomeTeam,AwayTeam,Referee,B365H\nI2,30/11/2026,19:30,Catanzaro,Avellino,,1.9\n"
       "I2,30/11/2026,19:30,Pisa,Modena,,2.0\n")
EKF = "Country,League,Date,Time,Home,Away,PSH\nPoland,Ekstraklasa,30/11/2026,18:00,Korona Kielce,Cracovia,2.1\n"
SON = ("Div,Date,Time,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HTHG,HTAG,HTR,HC,AC,HY,AY,HR,AR,B365H\n"
       "I2,20/11/2026,19:00,Catanzaro,Pisa,2,1,H,1,0,H,6,3,2,1,0,0,1.8\n"
       "I2,23/11/2026,19:00,Avellino,Catanzaro,0,0,D,0,0,D,4,4,3,3,0,0,2.5\n")
SIMDI = datetime(2026, 11, 30, 3, tzinfo=timezone.utc)


def _ac(url):
    for son, metin in (("fixtures.csv", FIX), ("new_league_fixtures.csv", EKF), ("I2.csv", SON)):
        if url.endswith(son) and not (son == "fixtures.csv" and "new_league" in url):
            return metin.encode()
    raise AssertionError(url)


def _m(kod, ev, dep, saat_tr, lig="İtalya Serie B"):
    return {"kod": kod, "ev": ev, "deplasman": dep, "karsilasma": f"{ev} - {dep}", "lig": lig,
            "baslama_tr": f"2026-11-30T{saat_tr}:00+03:00"}


def test_fikstur_oran_okumaz_ve_londra_saati():
    f = K.fikstur_ayristir(FIX)
    assert f[0] == {"couk_lig": "I2", "utc": "2026-11-30T19:30", "ev": "Catanzaro", "dep": "Avellino"}
    yaz = K.fikstur_ayristir("Div,Date,Time,HomeTeam,AwayTeam\nE0,15/08/2026,15:00,A,B\n")
    assert yaz[0]["utc"] == "2026-08-15T14:00"                     # BST → UTC


def test_tek_aday_ve_oneri(tmp_path):
    o = K.oneriler([_m(1, "Catanzaro", "AS Avellino 1912", "22:30"), _m(2, "Korona Kielce", "Cracovia", "21:00",
                    "Polonya Ekstraklasa")], SIMDI, kok=tmp_path, acici=_ac)
    s = {x["kod"]: x for x in o["maclar"]}
    assert s[1]["durum"] == "oneri" and s[1]["couk_dep"] == "Avellino" and o["durum"] == "onay_bekliyor"
    assert o["ligler"]["İtalya Serie B"]["couk_lig"] == "I2"
    assert s[2]["durum"] == "kimlik_yetersiz"                       # ek dosyası yok → takım sezonda görünmüyor


def test_yanlis_dakika_ve_ters_yon_aday_degil(tmp_path):
    o = K.oneriler([_m(1, "Catanzaro", "Avellino", "22:45"), _m(2, "Avellino", "Catanzaro", "22:30")], SIMDI,
                   kok=tmp_path, acici=_ac)
    assert [x["durum"] for x in o["maclar"]] == ["aday_yok", "aday_yok"]


def test_iki_aday_belirsiz():
    f = K.fikstur_ayristir(FIX + "I2,30/11/2026,19:30,Catanzaro B,Avellino,,1\n")
    assert K.hizala(_m(1, "Catanzaro", "Avellino", "22:30"), f)["durum"] == "belirsiz"


def test_eski_takim_kimligi_yetersiz():
    k = K.kimlik_kaniti({}, {"ev": "Catanzaro", "dep": "Yok"}, [{"tarih": "2026-08-01", "ev": "Catanzaro",
                                                                 "deplasman": "X"}], SIMDI)
    assert not k["ev"]["gecerli"] and not k["dep"]["gecerli"]


def test_onay_yalnizca_ekler_celiski_reddedilir(tmp_path):
    d = tmp_path / "e.json"
    o = K.oneriler([_m(1, "Catanzaro", "AS Avellino 1912", "22:30")], SIMDI, kok=tmp_path, acici=_ac)
    r = K.onayla(o, "İtalya Serie B", "test", dosya=d, simdi=SIMDI)
    assert r["takimlar"] == {"Catanzaro": "Catanzaro", "AS Avellino 1912": "Avellino"}
    assert K.onayli(d)["İtalya Serie B"]["couk_lig"] == "I2"
    assert K.onayli(d, kesim=datetime(2026, 11, 1, tzinfo=timezone.utc)) == {}
    o["ligler"]["İtalya Serie B"]["couk_lig"] = "I1"
    with pytest.raises(ValueError):
        K.onayla(o, "İtalya Serie B", "test", dosya=d)
    with pytest.raises(ValueError):
        K.onayla(o, "Yok Ligi", "test", dosya=d)


def test_sayimlar_olay_sayisi(tmp_path):
    s = K.sonuc_dosyasi("I2", kok=tmp_path, acici=_ac)
    c = K.sayimlar(s, "Catanzaro", None, "2026-11-30")
    assert (c["n"], c["galibiyet"], c["beraberlik"], c["ust_2.5"], c["kg"], c["iy_onde"]) == (2, 1, 1, 1, 1, 1)
    assert c["korner_n"] == 2 and "B365H" not in str(s)


def test_kriter_onaysiz_veri_yok(monkeypatch):
    from uygulama import aday as A
    monkeypatch.setattr(K, "onayli", lambda **kw: {})
    k = A._couk_onayli_kriter(_m(1, "Catanzaro", "Avellino", "22:30"), None, SIMDI, None)
    assert k["durum"] == "veri_yok" and "onaylı değil" in k["not"]


def _oneri(tmp_path, maclar):
    return K.oneriler(maclar, SIMDI, kok=tmp_path, acici=_ac)


def test_dogrulama_fd_disi_tekrar_hizalama_yoksa_bekler(tmp_path):
    m = {**_m(1, "Catanzaro", "AS Avellino 1912", "22:30"), "lig_ulke": "IT"}
    r = K.onay_oncesi_dogrulama(_oneri(tmp_path, [m]), [m], SIMDI, kok=tmp_path, acici=_ac)
    x = r["satirlar"][0]
    assert x["sonuc"] == "bekliyor" and x["nedenler"] == ["tarihsel_tutarlilik"]
    m2 = _m(1, "Catanzaro", "AS Avellino 1912", "22:30")                 # ülke kodu yok → lig/sezon geçmez
    assert "lig_sezon" in K.onay_oncesi_dogrulama(_oneri(tmp_path, [m2]), [m2], SIMDI, kok=tmp_path,
                                                  acici=_ac)["satirlar"][0]["nedenler"]


def test_dogrulama_fd_oyu_ve_fikstur_ile_hazir(tmp_path):
    m = {**_m(1, "Catanzaro", "AS Avellino 1912", "22:30"), "lig_ulke": "IT"}
    fh = {"I2": {"harita": {"Catanzaro": {"fd_adi": "US Catanzaro", "oy": 6, "celisen_oy": 0},
                            "Avellino": {"fd_adi": "US Avellino", "oy": 5, "celisen_oy": 0}}, "belirsiz": {}}}
    fd = [{"utc_baslama": "2026-11-30T19:30:00Z", "ev": "US Catanzaro", "dep": "US Avellino", "kaynak_id": 9}]
    r = K.onay_oncesi_dogrulama(_oneri(tmp_path, [m]), [m], SIMDI, kok=tmp_path, acici=_ac, fd_haritalari=fh,
                                fd_maclari={"I2": fd})
    assert r["satirlar"][0]["sonuc"] == "onaya_hazir"
    fd_ters = [{**fd[0], "ev": "US Avellino", "dep": "US Catanzaro"}]
    r2 = K.onay_oncesi_dogrulama(_oneri(tmp_path, [m]), [m], SIMDI, kok=tmp_path, acici=_ac, fd_haritalari=fh,
                                 fd_maclari={"I2": fd_ters})
    assert r2["satirlar"][0]["sonuc"] == "bekliyor"                 # fd'de ters yön → kanıt değil
    fh["I2"]["harita"]["Avellino"]["celisen_oy"] = 1
    r3 = K.onay_oncesi_dogrulama(_oneri(tmp_path, [m]), [m], SIMDI, kok=tmp_path, acici=_ac, fd_haritalari=fh,
                                 fd_maclari={"I2": fd})
    assert r3["satirlar"][0]["sonuc"] == "bekliyor"                 # çelişkili oy


def test_benzer_baska_takim_varsa_benzersiz_degil():
    s = [{"ev": "Catanzaro", "deplasman": "Catanzaro B", "tarih": "2026-11-20"}]
    b = K._benzer_takimlar("Catanzaro", s)
    assert {a for a, _ in b} == {"Catanzaro", "Catanzaro B"}


def test_ulke_uyumu():
    assert K._ulke_uyumu("IT", "I2") and not K._ulke_uyumu("ES", "I2") and K._ulke_uyumu("PL", "Poland|Ekstraklasa")
    assert K._ulke_uyumu("XX", "I2") is None


def test_turkce_yer_adi_ve_kisaltma():
    assert K.ad_uyumu("D. Bükreş", "Dinamo Bucuresti") >= 0.9
    assert K._kisaltma_uyumlu("D. Bükreş", "Dinamo Bucuresti") and not K._kisaltma_uyumlu("D. Bükreş", "Rapid Bucuresti")
    s = [{"ev": "Dinamo Bucuresti", "deplasman": "Rapid Bucuresti"}, {"ev": "FCSB", "deplasman": "Petrolul"}]
    assert [a for a, _ in K._benzer_takimlar("D. Bükreş", s)] == ["Dinamo Bucuresti"]


SN = [{"tarih": "2026-11-20", "ev": "Piast Gliwice", "deplasman": "Korona Kielce", "ev_gol": 2, "dep_gol": 0},
      {"tarih": "2026-11-21", "ev": "Cracovia", "deplasman": "Jagiellonia", "ev_gol": 3, "dep_gol": 1}]
FK = [{"utc": "2026-11-30T18:00", "ev": "Korona Kielce", "dep": "Cracovia", "seviye": "ozet"}]


def test_bagimsiz_uyumlu_celisik_kismi():
    k = {"fikstur": FK, "sonuc": {"ev": [{"tarih": "2026-11-20", "ev": "Piast", "dep": "Korona Kielce", "skor": [2, 0]}],
                                  "dep": [{"tarih": "2026-11-21", "ev": "Cracovia", "dep": "Jagiellonia", "skor": [3, 1]}]}}
    r = K.bagimsiz_denetim(k, "2026-11-30T18:00", "Korona Kielce", "Cracovia", SN)
    assert r["tutarli"] and r["seviye"] == "ozet" and not r["celiski"]
    k["sonuc"]["dep"][0]["skor"] = [1, 3]
    assert K.bagimsiz_denetim(k, "2026-11-30T18:00", "Korona Kielce", "Cracovia", SN)["celiski"]
    k["sonuc"]["dep"] = [{"tarih": "2026-11-21", "ev": None, "dep": None, "skor": [1, 3]}]       # yön yok
    assert K.bagimsiz_denetim(k, "2026-11-30T18:00", "Korona Kielce", "Cracovia", SN)["sonuc"]["dep"] == "kismi"
    assert not K.bagimsiz_denetim(k, "2026-11-30T19:00", "Korona Kielce", "Cracovia", SN)["fikstur_uyumlu"]


def test_bagimsiz_ad_esdegeri():
    k = {"fikstur": [{"utc": "2026-11-30T18:00", "ev": "OB", "dep": "Cracovia", "seviye": "ozet"}], "sonuc": {},
         "ad_esdegerleri": {"OB": {"couk": "Korona Kielce", "kaynak": "test"}}}
    assert K.bagimsiz_denetim(k, "2026-11-30T18:00", "Korona Kielce", "Cracovia", SN)["fikstur_uyumlu"]


SN2 = {"E2": [{"tarih": "2026-11-28", "saat": "15:00", "ev": "AFC Wimbledon", "deplasman": "Barnsley", "ev_gol": 1, "dep_gol": 2},
              {"tarih": "2026-11-28", "saat": "15:00", "ev": "Peterboro", "deplasman": "Cambridge", "ev_gol": 0, "dep_gol": 0}]}


def _nm(kod, ev, dep, lig="İngiltere 1. Lig"):
    return {"kod": kod, "ev": ev, "deplasman": dep, "karsilasma": f"{ev} - {dep}", "lig": lig,
            "baslama_tr": "2026-11-28T18:00:00+03:00"}


def test_v2_sonuc_hizalama_ve_kabul(tmp_path):
    h = K.sonuc_hizalama([_nm(1, "Wimbledon", "Barnsley"), _nm(2, "Peterborough", "Cambridge")], SN2)
    assert len(h["ligler"]["İngiltere 1. Lig"]["E2"]) == 2
    r = K.otomatik_kabul_v2(h, SN2, {"İngiltere 1. Lig": "ENG"}, SIMDI)["İngiltere 1. Lig"]
    assert r["couk_lig"] == "E2" and r["takimlar"]["Wimbledon"]["couk"] == "AFC Wimbledon"
    d = tmp_path / "e.json"
    assert K.v2_yaz({"İngiltere 1. Lig": r}, SIMDI, d)["İngiltere 1. Lig"]["Barnsley"] == "Barnsley"


def test_v2_ulke_uyumsuz_ve_celiski():
    h = K.sonuc_hizalama([_nm(1, "Wimbledon", "Barnsley")], SN2)
    assert "red" in K.otomatik_kabul_v2(h, SN2, {"İngiltere 1. Lig": "ES"}, SIMDI)["İngiltere 1. Lig"]
    h["takimlar"][("İngiltere 1. Lig", "Barnsley")]["Barnsley B"] = [{}]
    r = K.otomatik_kabul_v2(h, SN2, {"İngiltere 1. Lig": "ENG"}, SIMDI)["İngiltere 1. Lig"]
    assert "Barnsley" in r["red"] and "Wimbledon" in r["takimlar"]


def test_v2_saat_farkli_hizalanmaz():
    m = {**_nm(1, "Wimbledon", "Barnsley"), "baslama_tr": "2026-11-28T18:30:00+03:00"}
    assert K.sonuc_hizalama([m], SN2)["ligler"] == {}


def test_kullanim_disi_kriter_veri_yok(monkeypatch):
    from uygulama import aday as A
    monkeypatch.setattr(K, "onayli", lambda **kw: {"L": {"couk_lig": "E3", "onay_utc": "2026-11-30T00:00:00+00:00",
                                                       "takimlar": {"A": "A", "B": "B"},
                                                       "kullanim_disi": {"B": {"neden": "tek kaynak"}}}})
    k = A._couk_onayli_kriter({**_m(1, "A", "B", "22:30"), "lig": "L"}, lambda cl: [], SIMDI, None)
    assert k["durum"] == "veri_yok" and k["deger"]["kullanim_disi"]["dep"]
