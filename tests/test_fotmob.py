"""V1 FotMob okuyucusu: yol koruması, kimlik denetimi, devre skoru, hizalama kuralları, önbellek/hız, uçtan uca kayıt."""
import json
import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "lib"))
sys.path.insert(0, str(KOK))

from fi.girdi import oransiz_mi  # noqa: E402
from fi.kaynaklar import fotmob as F  # noqa: E402


def _html(pp):
    return f'<html><script id="__NEXT_DATA__" type="application/json">{json.dumps({"props": {"pageProps": pp}})}</script></html>'.encode()


def lig_pp(maclar):
    return {"details": {"id": 46, "name": "Superligaen", "country": "DEN"}, "fixtures": {"allMatches": maclar}}


def fx(i, ev, dep, utc, skor=None, ev_id="1", dep_id="2"):
    return {"id": i, "pageUrl": f"/matches/{ev}-vs-{dep}/abc#{i}", "home": {"name": ev, "id": ev_id},
            "away": {"name": dep, "id": dep_id}, "round": 1,
            "status": {"utcTime": utc, "finished": skor is not None, "cancelled": False,
                       "scoreStr": f"{skor[0]} - {skor[1]}" if skor else None}}


def mac_pp(i, ev, dep, utc, skor, iy, ev_id="1", dep_id="2", korner=(5, 4), xg=("1.2", "0.8"), sari=(2, 1)):
    st = lambda k, v: {"key": k, "title": k, "stats": list(v)}
    return {"general": {"matchId": str(i), "leagueId": 46, "leagueName": "Superligaen", "matchTimeUTCDate": utc,
                        "homeTeam": {"name": ev, "id": ev_id}, "awayTeam": {"name": dep, "id": dep_id}},
            "header": {"teams": [{"name": ev, "score": skor[0]}, {"name": dep, "score": skor[1]}],
                       "status": {"finished": True, "started": True}},
            "content": {"matchFacts": {"events": {"events": [
                {"type": "Goal", "time": 30, "isHome": True}, {"type": "Half", "time": 45, "homeScore": iy[0], "awayScore": iy[1]}]}},
                "stats": {"Periods": {"All": {"stats": [{"title": "Top", "stats": [
                    st("expected_goals", xg), st("total_shots", (10, 7)), st("ShotsOnTarget", (4, 2)),
                    st("corners", korner), st("yellow_cards", sari), st("red_cards", (0, 0))]}]},
                    "FirstHalf": {"stats": [{"title": "Top", "stats": [st("corners", (2, 2))]}]}}},
                "lineup": {"lineupType": "predicted", "source": "x", "homeTeam": {"starters": [{"name": "A"}],
                           "unavailable": [{"name": "Sakat Oyuncu"}], "coach": {"name": "Hoca"}}, "awayTeam": {}}}}


class TestYolVeAyristirma:
    @pytest.mark.parametrize("yol", ["/api/matchDetails?matchId=1", "/matches/a-vs-b/x", "/auth/x", "/leagues/../api"])
    def test_yasak_yollar(self, yol):
        with pytest.raises(F.FotmobHatasi):
            F._guvenli_yol(yol)

    def test_mac_yolu_ve_kimlik_denetimi(self):
        assert F.mac_yolu("5739554") == "/match/5739554"
        with pytest.raises(F.FotmobHatasi):
            F.mac_yolu("5/../api")
        pp = mac_pp(7, "OB", "FCN", "2026-11-22T17:00:00.000Z", (1, 2), (0, 0))
        with pytest.raises(F.FotmobHatasi, match="kimlik uyuşmazlığı"):
            F.mac_detayi(pp, beklenen_id="8")
        d = F.mac_detayi(pp, beklenen_id="7")
        assert d["skor"] == (1, 2) and d["iy_skor"] == (0, 0) and d["istatistik"]["tum"]["expected_goals"] == [1.2, 0.8]
        assert d["istatistik"]["iy"]["corners"] == [2, 2] and d["kadro"]["ev"]["eksik"][0]["ad"] == "Sakat Oyuncu"
        oransiz_mi(d)
        r = F.fd_bicimi(d)
        assert r["iy_ev"] == 0 and r["normal_sure_dep"] == 2 and r["kaynak_id"] == "fotmob:7"

    def test_lig_fiksturu(self):
        fk = F.lig_fiksturu(lig_pp([fx("1", "OB", "FCN", "2026-11-22T17:00:00Z", (1, 2)),
                                    fx("2", "OB", "Viborg", "2026-11-30T18:00:00Z")]))
        assert fk["maclar"][0]["skor"] == (1, 2) and fk["maclar"][1]["skor"] is None and fk["maclar"][0]["yol"].startswith("/matches/")


def N(*maclar):
    return F.lig_fiksturu(lig_pp(list(maclar)))["maclar"]


class TestHizalama:
    def test_iki_taraf(self):
        h = F.fikstur_hizala(N(fx("1", "Universitatea Craiova", "Dinamo Bucuresti", "2026-11-30T18:00:00Z")),
                             "2026-11-30T18:00", "Universitatea Craiova", "Dinamo Bucuresti")
        assert h["durum"] == "hizali" and h["kanit"]["kural"] == "iki_taraf"

    def test_tek_aday_bir_taraf_kesin(self):
        h = F.fikstur_hizala(N(fx("1", "OB", "Nordsjælland", "2026-11-30T18:00:00Z")), "2026-11-30T18:00",
                             "Odense", "Nordsjælland")
        assert h["durum"] == "hizali" and h["kanit"]["kural"] == "tek_aday_bir_taraf_kesin"

    def test_ayni_dakikada_iki_aday_tek_taraf_yetmez(self):
        fk = N(fx("1", "OB", "Nordsjælland", "2026-11-30T18:00:00Z"), fx("2", "Viborg", "Randers", "2026-11-30T18:00:00Z"))
        assert F.fikstur_hizala(fk, "2026-11-30T18:00", "Odense", "Nordsjælland")["durum"] == "belirsiz"

    def test_farkli_dakika_ve_yanlis_takim(self):
        assert F.fikstur_hizala(N(fx("1", "OB", "FCN", "2026-11-30T18:30:00Z")), "2026-11-30T18:00", "OB", "FCN")["durum"] == "yok"
        assert F.fikstur_hizala(N(fx("1", "Real Sociedad", "Getafe", "2026-11-30T18:00:00Z")), "2026-11-30T18:00",
                                "Real Madrid", "Alaves")["durum"] != "hizali"

    def test_ad_normal_ve_uyum(self):
        assert F.ad_normal("Lillestrøm") == "lillestrom" and F.ad_uyumu("Un. Craiova", "Universitatea Craiova") >= 0.9
        assert F.ad_uyumu("Real Madrid", "Real Sociedad") < 0.6


class TestIstemci:
    def test_onbellek_hiz_ve_engel(self, tmp_path):
        cagri, uyku = [], []
        def acici(url, zaman_asimi=30):
            cagri.append(url)
            return _html(lig_pp([]))
        ist = F.FotmobIstemcisi(onbellek=tmp_path, acici=acici, uyku=uyku.append)
        ist.sayfa("/leagues/46/fixtures/x")
        ist.sayfa("/leagues/46/fixtures/x")                      # önbellekten
        ist.sayfa("/leagues/59/fixtures/x")
        assert len(cagri) == 2 and ist.ag_istegi == 2 and uyku and max(uyku) <= F.ARALIK_SN
        bos = F.FotmobIstemcisi(onbellek=tmp_path, acici=lambda u, zaman_asimi=30: b"<html>engel</html>", uyku=lambda s: None)
        with pytest.raises(F.ErisimEngeli):
            bos.sayfa("/leagues/1/fixtures/x")


def test_uctan_uca_mac_verisi(tmp_path, monkeypatch):
    from uygulama import fotmob_arastirma as FA
    from uygulama import veri as V
    maclar = [fx("10", "OB", "Viborg", "2026-11-07T15:00:00Z", (1, 2), "1", "3"),
              fx("11", "Randers", "OB", "2026-11-14T15:00:00Z", (1, 2), "4", "1"),
              fx("12", "FCN", "Brondby", "2026-11-14T15:00:00Z", (2, 0), "2", "5"),
              fx("99", "OB", "Nordsjælland", "2026-11-30T18:00:00Z", None, "1", "2")]
    sayfalar = {"/leagues/46/fixtures/x": lig_pp(maclar),
                "/match/10": mac_pp(10, "OB", "Viborg", "2026-11-07T15:00:00Z", (1, 2), (0, 1), "1", "3", korner=(7, 5)),
                "/match/11": mac_pp(11, "Randers", "OB", "2026-11-14T15:00:00Z", (3, 3), (1, 1), "4", "1"),   # skor uyuşmazlığı
                "/match/12": mac_pp(12, "FCN", "Brondby", "2026-11-14T15:00:00Z", (2, 0), (1, 0), "2", "5"),
                "/match/99": mac_pp(99, "OB", "Nordsjælland", "2026-11-30T18:00:00Z", (0, 0), (0, 0), "1", "2")}
    sayfalar["/match/99"]["header"]["status"]["finished"] = False
    ist = F.FotmobIstemcisi(onbellek=tmp_path / "c", acici=lambda url, zaman_asimi=30: _html(sayfalar[url[len(F.TABAN):]]),
                            uyku=lambda s: None)
    monkeypatch.setattr(FA, "VERI_KOK", tmp_path / "veri")
    monkeypatch.setattr(FA, "LIG_DOSYASI", tmp_path / "ligler.json")
    (tmp_path / "ligler.json").write_text(json.dumps({"ligler": {"Danimarka": {"fotmob_id": 46, "fotmob_ad": "Superligaen"}}}))
    monkeypatch.setattr(V, "mac_bul", lambda kod: ({"kod": 1, "lig": "Danimarka", "ev": "Odense", "deplasman": "Nordsjælland",
                                                    "karsilasma": "Odense - Nordsjælland",
                                                    "baslama_tr": "2026-11-30T21:00:00+03:00"}, None))
    r = FA.mac_verisi(1, 10, ist=ist)
    ra = r["rapor"]
    assert r["durum"] == "var" and ra["hizalama"]["kural"] == "tek_aday_bir_taraf_kesin"
    assert [o["id"] for o in ra["okunamayan"]] == ["11"] and "skor uyuşmazlığı" in ra["okunamayan"][0]["hata"]
    ob = ra["takimlar"]["ev"]
    assert ob["mac"] == 1 and ob["veri_tumu"]["korner_toplam_ust_9.5"] == 1 and ob["devre_tumu"]["iy_geride"] == 1
    assert ra["bu_mac_kadro"]["ev"]["eksik"][0]["ad"] == "Sakat Oyuncu"
    with pytest.raises(FileExistsError):                       # aynı saniyede ikinci kayıt üzerine yazmaz
        FA.mac_verisi(1, 10, ist=ist, simdi=__import__("datetime").datetime.fromisoformat(ra["olusturma_utc"]))


def test_v2_kriter_kaydi_fotmob_form(tmp_path, monkeypatch):
    from datetime import datetime, timezone
    from uygulama import aday as A
    from uygulama import fotmob_arastirma as FA
    from uygulama import veri as V
    b = tmp_path / "bulten_20261130_010000"
    b.mkdir()
    (b / "mac_oncesi.json").write_text(json.dumps({"kaynak": {"cekim_utc": "2026-11-30T00:00:00+00:00"}, "futbol": [
        {"kod": 5, "lig": "Danimarka", "lig_ulke": "DK", "ev": "Odense", "deplasman": "Nordsjælland",
         "karsilasma": "Odense - Nordsjælland", "baslama_tr": "2026-11-30T21:00:00+03:00", "marketler": []}]}), encoding="utf-8")
    maclar = [fx("10", "OB", "Viborg", "2026-11-07T15:00:00Z", (1, 2), "1", "3"),
              fx("11", "Randers", "OB", "2026-11-14T15:00:00Z", (1, 2), "4", "1"),
              fx("12", "Nordsjælland", "Brondby", "2026-11-14T15:00:00Z", (2, 0), "2", "5"),
              fx("13", "OB", "Silkeborg", "2026-12-05T15:00:00Z", None, "1", "6"),
              fx("99", "OB", "Nordsjælland", "2026-11-30T18:00:00Z", None, "1", "2")]
    ist = F.FotmobIstemcisi(onbellek=tmp_path / "c", uyku=lambda s: None,
                            acici=lambda url, zaman_asimi=30: _html(lig_pp(maclar)))
    monkeypatch.setattr(FA, "LIG_DOSYASI", tmp_path / "ligler.json")
    (tmp_path / "ligler.json").write_text(json.dumps({"ligler": {"Danimarka": {
        "fotmob_id": 46, "fotmob_ad": "Superligaen", "tarih": "2026-11-30T01:00:00+00:00"}}}))
    monkeypatch.setattr(V, "hazirlik_ozeti", lambda m: {"kaynak_lig": None, "modeller": [], "durum": "hesaplanamaz", "neden": "-"})
    monkeypatch.setattr(V, "donmus_bul", lambda kod: None)
    monkeypatch.setattr(V, "haber_raporlari", lambda kod: [])
    r = A.kriter_kaydi("2026-11-30", b, simdi=datetime(2026, 11, 30, 2, 0, tzinfo=timezone.utc), fotmob_ist=ist)
    ff = r["maclar"][0]["kriterler"]["fotmob_form"]
    assert ff["durum"] == "var" and ff["deger"]["ev"]["son10"] == {"n": 2, "G": 1, "B": 0, "M": 1, "atilan": 3, "yenilen": 3,
                                                                   "kg": 2, "ust_2_5": 2}
    assert ff["deger"]["dep"]["deplasman"]["n"] == 0 and r["fotmob"]["eklenen"] == 1
    oransiz_mi(r)
    # kesimli testte kesimden sonra eklenen lig eşlemesi kullanılmaz
    r2 = A.kriter_kaydi("2026-11-30", b, kesim=datetime(2026, 11, 30, 0, 30, tzinfo=timezone.utc), fotmob_ist=ist)
    assert r2["maclar"][0]["kriterler"]["fotmob_form"]["durum"] == "veri_yok"


def test_fotmob_kullanim_kosullari_nedeniyle_kapali(tmp_path):
    """30.11: tos.txt otomatik/sistematik veri alımını yasaklıyor → gerçek istemci (açıcı verilmemiş) ağa çıkmaz,
    önbelleği de kullanmaz."""
    assert F.kaynak_izni()["durum"] == "kapali"
    ist = F.FotmobIstemcisi(onbellek=tmp_path)
    with pytest.raises(F.KaynakKapali):
        ist.sayfa("/leagues/46/fixtures/x")
    assert ist.ag_istegi == 0
