"""otomatik_kural_v1: K1–K5 hepsi gerekli; eski yazıma 'kesin' düşen eşleme yeniden değerlendirilir; eşzamanlı ama
karşılaşmış iki yazım ayrı takımdır; eşzamanlı ve hiç karşılaşmamış benzer yazım → bekletilir."""
from datetime import datetime, timezone

from uygulama import otomatik_esleme as OE

SIMDI = datetime(2026, 11, 30, tzinfo=timezone.utc)


class E:
    def __init__(self, fd_durum="onayli", fd_adi="Atalanta BC"):
        self.fd_durum, self.fd_adi = fd_durum, fd_adi

    def eslestir(self, ad, kaynak, adaylar):
        class R:
            pass
        r = R()
        if ad == "Lecce":
            r.durum, r.kaynak_adi = "kesin", "US Lecce"
        else:
            r.durum, r.kaynak_adi = self.fd_durum, (self.fd_adi if self.fd_durum in ("onayli", "kesin") else None)
        return r


FD = [{"durum": "FINISHED", "ev": "Atalanta BC", "dep": "US Lecce", "utc_baslama": "2026-11-10T19:00:00Z"}]
OF = [{"team1": "US Lecce", "team2": "Atalanta BC", "date": "2026-11-30"}]
AR = {"Atalanta BC": ("2020-09-01", "2026-11-10"), "Atalanta": ("2013-08-20", "2020-08-01"), "US Lecce": ("2026-08-01", "2026-11-10")}


def _d(**kw):
    a = dict(nesine_adi="Atalanta", rakip_nesine="Lecce", taraf="dep", lig="it.1", fd=FD, simdi=SIMDI,
             eslestirici=E(), of_guncel=OF, araliklar=AR)
    a.update(kw)
    return OE.degerlendir(**a)


def test_tum_kosullar_gecer():
    d = _d()
    assert d["kabul"] and d["kaynak_adi"] == "Atalanta BC" and "Atalanta" in d["denetimler"]["K4"]["eski_yazimlar"]


def test_fd_capasi_yoksa_red():
    assert not _d(eslestirici=E(fd_durum="belirsiz"))["kabul"]


def test_guncel_sezonda_yazim_yoksa_red():
    assert not _d(of_guncel=[{"team1": "US Lecce", "team2": "Atalanta", "date": "2026-11-30"}])["kabul"]


def test_eski_son_mac_red():
    ar = {**AR, "Atalanta BC": ("2020-09-01", "2026-08-01")}
    assert not _d(araliklar=ar)["denetimler"]["K3"]["gecti"]


def test_eszamanli_karsilasmamis_benzer_yazim_bekletir_karsilasmis_ayri_takim():
    ar = {**AR, "Atalanta U23": ("2024-01-01", "2026-11-01")}
    assert not _d(araliklar=ar)["kabul"]
    fd = FD + [{"durum": "FINISHED", "ev": "Atalanta BC", "dep": "Atalanta U23", "utc_baslama": "2026-10-01T19:00:00Z"}]
    assert _d(araliklar=ar, fd=fd)["kabul"]


def test_ters_yon_fikstur_red():
    assert not _d(taraf="ev")["denetimler"]["K5"]["gecti"]


class E2:
    def __init__(self, harita):
        self.h, self.kayitlar = harita, []

    def eslestir(self, ad, kaynak, adaylar):
        class R:
            pass
        r = R()
        r.kaynak_adi = self.h.get(ad)
        r.kullanilabilir = r.kaynak_adi is not None
        return r


FD2 = [{"utc_baslama": "2026-12-02T19:30:00Z", "ev": "Manchester City FC", "dep": "Leeds United FC", "kaynak_id": 1},
       {"utc_baslama": "2026-12-02T19:30:00Z", "ev": "Chelsea FC", "dep": "Crystal Palace FC", "kaynak_id": 2},
       {"utc_baslama": "2026-11-20T15:00:00Z", "ev": "Manchester City FC", "dep": "X", "durum": "FINISHED"}]
M2 = {"ev": "Man. City", "deplasman": "Leeds Utd", "baslama_tr": "2026-12-02T22:30:00+03:00"}


def test_fd_kurali_kabul_ve_ret():
    r = OE.fd_degerlendir(M2, "en.1", FD2, E2({"Leeds Utd": "Leeds United FC"}), SIMDI)
    assert r["kabul"] and r["kaynak_adi"] == "Manchester City FC"
    assert not OE.fd_degerlendir(M2, "en.1", FD2, E2({"Leeds Utd": "Crystal Palace FC"}), SIMDI)["kabul"]  # ters yön
    e = E2({"Leeds Utd": "Leeds United FC"})
    e.kayitlar = [{"kaynak": "football-data.org:en.1", "kaynak_adi": "Manchester City FC", "nesine_adi": "Man City"}]
    assert not OE.fd_degerlendir(M2, "en.1", FD2, e, SIMDI)["kabul"]                                       # F3
