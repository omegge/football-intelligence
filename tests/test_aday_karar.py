"""Faz 1: devre profili, oransız kriter kaydı, değiştirilemez kayıt ve karar kaydı doğrulamaları."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "lib"))
sys.path.insert(0, str(KOK))

from fi import devre_profili as DP  # noqa: E402
from fi.girdi import OranSizintisi, oransiz_mi  # noqa: E402
from uygulama import aday as A  # noqa: E402
from uygulama import karar as K  # noqa: E402
from uygulama import veri as V  # noqa: E402


def _m(i, ev, dep, iy, ms, utc, yarisma="DED", durum="FINISHED", asama="REGULAR_SEASON"):
    return {"kaynak_id": i, "ev": ev, "dep": dep, "iy_ev": iy[0] if iy else None, "iy_dep": iy[1] if iy else None,
            "normal_sure_ev": ms[0], "normal_sure_dep": ms[1], "utc_baslama": utc, "durum": durum,
            "yarisma": yarisma, "asama": asama}


MACLAR = [
    _m(1, "A", "B", (1, 0), (2, 1), "2026-10-01T18:00:00+00:00"),   # A ev: İY önde, 1/1
    _m(2, "C", "A", (1, 1), (1, 3), "2026-10-08T18:00:00+00:00"),   # A dep: İY ber., X/1, kendi 2Y>1Y
    _m(3, "A", "D", (0, 2), (0, 2), "2026-10-15T18:00:00+00:00"),   # A ev: İY geride, 2/2
    _m(4, "A", "E", None, (3, 0), "2026-10-22T18:00:00+00:00"),     # İY skoru yok → eksik
    _m(2, "C", "A", (1, 1), (1, 3), "2026-10-08T18:00:00+00:00", yarisma="CL"),  # aynı kaynak_id tekrar
    _m(5, "A", "F", (0, 0), (0, 0), "2026-12-01T18:00:00+00:00"),   # kesimden sonra
]


class TestDevreProfili:
    def test_sayimlar_ve_tekrar(self):
        p = DP.profil(MACLAR, "A", None, 10, once="2026-11-28T00:00:00+00:00")
        assert p["n"] == 3 and p["iy_skoru_eksik"] == 1
        s = p["sayilar"]
        assert (s["iy_onde"], s["iy_berabere"], s["iy_geride"]) == (1, 1, 1)
        assert s["kendi_2y_cok"] == 1 and s["bir_yariyi_kazandi"] == 2 and s["rakip_bir_yariyi_kazandi"] == 1
        assert p["iy_ms"]["1/1"] == 1 and p["iy_ms"]["X/1"] == 1 and p["iy_ms"]["2/2"] == 1
        assert "olasılık değildir" in p["not"]

    def test_saha_suzgeci_ve_kesim(self):
        ev = DP.profil(MACLAR, "A", "ev", 10, once="2026-11-28T00:00:00+00:00")
        assert ev["n"] == 2 and all(r["saha"] == "E" for r in ev["maclar"])
        assert DP.profil(MACLAR, "A", None, 10)["n"] == 4           # kesim yoksa gelecekteki maç da sayılır
        with pytest.raises(ValueError):
            DP.profil(MACLAR, "A", "x")

    def test_tablo_ve_son_mac(self):
        t = DP.tablo(MACLAR, yarisma="DED", once="2026-11-28T00:00:00+00:00")
        assert t["A"]["oynanan"] == 4 and t["A"]["sira"] == 1
        assert DP.tablo(MACLAR, yarisma="DED")["A"]["oynanan"] == 5
        assert DP.son_mac_utc(MACLAR, "A", "2026-10-20T00:00:00+00:00") == "2026-10-15T18:00:00+00:00"


class TestAdayKaydi:
    def test_aileler(self):
        a = A.aileler(["Maç Sonucu", "1. Yarı Sonucu", "İlk Yarı/Maç Sonucu", "Korner Alt/Üst", "Maç Sonucu ve 2,5 Alt/Üst",
                       "Toplam Kart", "Oyuncu Gol Atar"])
        assert a["mac_sonucu"] == 1 and a["ilk_yari"] == 2 and a["iy_ms"] == 1 and a["korner"] == 1
        assert a["birlesik"] == 1 and a["kart"] == 1 and a["oyuncu"] == 1

    def test_kriter_kaydi_oransiz_puansiz(self, tmp_path, monkeypatch):
        b = tmp_path / "bulten_20261128_010000"
        b.mkdir()
        mac = lambda kod, lig, ulke, saat: {"kod": kod, "lig": lig, "lig_ulke": ulke, "ev": "X", "deplasman": "Y",
                                            "karsilasma": "X - Y", "baslama_tr": f"2026-11-28T{saat}:00+03:00",
                                            "marketler": [{"market_adi": "Maç Sonucu", "secenekler": [{"oran": 1.5}]}]}
        (b / "mac_oncesi.json").write_text(json.dumps({"kaynak": {"cekim_utc": "2026-11-28T00:00:00+00:00"},
                                                       "futbol": [mac(1, "Türkiye Süper Ligi", "TR", "16:00"),
                                                                  mac(2, "Hollanda Eredivisie", "NL", "02:00"),
                                                                  mac(3, "Kolombiya Ligi", "CO", "20:00")]}),
                                           encoding="utf-8")
        monkeypatch.setattr(V, "hazirlik_ozeti", lambda m: {"kaynak_lig": None, "modeller": [], "durum": "hesaplanamaz",
                                                            "neden": "lig eşlemesi yok"})
        monkeypatch.setattr(V, "donmus_bul", lambda kod: None)
        monkeypatch.setattr(V, "haber_raporlari", lambda kod: [])
        r = A.kriter_kaydi("2026-11-28", b, simdi=datetime(2026, 11, 28, 1, 0, tzinfo=timezone.utc))
        kap = {m["kod"]: m["kapsam"] for m in r["maclar"]}
        assert kap == {1: "haric:turkiye", 2: "haric:basladi", 3: "taranir"}
        oransiz_mi(r)                                           # oran anahtarı yok
        assert "1.5" not in json.dumps(r)                       # oran değeri de yazılmadı
        m3 = next(m for m in r["maclar"] if m["kod"] == 3)["kriterler"]
        assert m3["devre_profili"]["durum"] == "veri_yok" and m3["taktik"]["durum"] == "degerlendirilmedi"
        assert m3["gelismis_istatistik"]["durum"] == "veri_yok"
        def anahtarlar(o):
            if isinstance(o, dict):
                for k_, v_ in o.items():
                    yield k_
                    yield from anahtarlar(v_)
            elif isinstance(o, list):
                for v_ in o:
                    yield from anahtarlar(v_)
        assert not {"puan", "agirlik", "basari_puani", "oncelik_puani"} & set(anahtarlar(r))   # puan/ağırlık alanı yok

    def test_degismez_yaz(self, tmp_path):
        k = {"gun": "2026-11-28", "olusturma_utc": "2026-11-28T01:00:00+00:00", "x": 1}
        z = A.degismez_yaz(k, "aday_kaydi", tmp_path)
        assert A.degismez_oku(z["yol"])["x"] == 1
        with pytest.raises(FileExistsError):                    # aynı zaman damgası: üzerine yazma yok
            A.degismez_yaz(k, "aday_kaydi", tmp_path)
        d = json.loads(z["yol"].read_text(encoding="utf-8"))
        d["x"] = 2
        z["yol"].write_text(json.dumps(d), encoding="utf-8")
        with pytest.raises(ValueError):
            A.degismez_oku(z["yol"])
        assert len((tmp_path / "kayit.jsonl").read_text(encoding="utf-8").splitlines()) == 1


@pytest.fixture
def ortam(tmp_path, monkeypatch):
    b = tmp_path / "bulten_20261128_011500"
    b.mkdir()
    (b / "mac_oncesi.json").write_text(json.dumps({
        "kaynak": {"cekim_utc": "2026-11-28T01:15:00+00:00"},
        "futbol": [{"kod": 7, "lig": "L", "ev": "X", "deplasman": "Y", "karsilasma": "X - Y",
                    "baslama_tr": "2026-11-28T20:00:00+03:00",
                    "marketler": [{"market_adi": "Maç Sonucu", "ozel_deger": None, "market_durumu": 1,
                                   "secenekler": [{"secenek_adi": "MS 1", "oran": 2.5, "oynanabilirlik": "oynanabilir"},
                                                  {"secenek_adi": "MS 2", "oran": 3.0, "oynanabilirlik": "oynanabilir"}]},
                                  {"market_adi": "1. Yarı Sonucu", "ozel_deger": None, "market_durumu": 1,
                                   "secenekler": [{"secenek_adi": "1.Y 1", "oran": 1.36,
                                                   "oynanabilirlik": "oynanabilir"}]}]}]}), encoding="utf-8")
    monkeypatch.setattr(V, "OUTPUT", tmp_path)
    monkeypatch.setattr(A, "KARAR_KOK", tmp_path / "kararlar")
    monkeypatch.setattr(V, "mac_bul", lambda kod: ({"kod": 7, "karsilasma": "X - Y", "lig": "L",
                                                    "baslama_tr": "2026-11-28T20:00:00+03:00"}, b))
    monkeypatch.setattr(V, "arsiv", lambda: [{"puan": {"brier": 0.2}}] * 7 + [{}])
    monkeypatch.setattr(V, "donmus_bul", lambda kod: None)
    return tmp_path, b


def _girdi(**kw):
    s = {"market": "1. Yarı Sonucu", "secenek": "1.Y 1", "bulten": "bulten_20261128_011500",
         "olay_sayilari": [{"olay": "İY önde", "sayi": 12, "n": 13, "kaynak": "football-data.org DED",
                            "kosul_eslesmesi": "dogrudan"}]}
    s.update(kw.pop("secim", {}))
    k = {"kod": 7, "karar": "guclu_aday", "asama": "derin", "gerekce": "g", "karsit_kanit": "rotasyon", "secimler": [s]}
    k.update(kw)
    return {"gun": "2026-11-28", "kararlar": [k]}


class TestKararKaydi:
    def test_basabas_ve_hesaplanamaz(self, ortam):
        r = K.karar_kaydi(_girdi())
        s = r["kararlar"][0]["secimler"][0]
        assert s["oran"] == 1.36 and s["basabas"]["basabas_esigi"] == round(1 / 1.36, 4)
        assert "olasılık değildir" in s["basabas"]["basabas_etiketi"]
        assert s["bagimsiz_olasilik"]["durum"] == "hesaplanamaz" and s["basabas"]["dogrulanmis_avantaj"] is False
        assert s["olay_sayilari"][0]["olasilik_degildir"] is True and s["sonuc"] is None
        assert r["ileriye_donuk"] == {"puanli_tahmin": 7, "esik": 100}

    @pytest.mark.parametrize("girdi,parca", [
        (_girdi(secim={"oran": 1.40}), "uyuşmuyor"),
        (_girdi(secim={"bagimsiz_olasilik": 0.8}), "girdiden alınmaz"),
        (_girdi(secim={"olay_sayilari": [{"olay": "x", "sayi": 1, "n": 2, "kaynak": "k", "kosul_eslesmesi": "dogrudan",
                                          "olasilik": 0.5}]}), "olasılık değildir"),
        (_girdi(secim={"olay_sayilari": [{"olay": "x", "sayi": 3, "n": 2, "kaynak": "k", "kosul_eslesmesi": "dogrudan"}]}),
         "sayi/n"),
        (_girdi(karsit_kanit=None), "karşıt kanıt"),
        (_girdi(karar="kesin"), "karar ∈"),
        (_girdi(secim={"market": "Yok Market"}), "yok"),
    ])
    def test_reddedilenler(self, ortam, girdi, parca):
        with pytest.raises(K.KararHatasi, match=parca):
            K.karar_kaydi(girdi)

    def test_model_olasiligi_yalnizca_donmus_karsilastirmadan(self, ortam, monkeypatch):
        tmp, b = ortam
        monkeypatch.setattr(V, "donmus_bul", lambda kod: {"sha256": "abc", "dondurma_utc": "2026-11-28T01:10:00+00:00",
                                                          "tahmin": {"model_adi": "E3", "veri_kesimi": "2026-11-27"}})
        monkeypatch.setattr(K.I, "kapsam_yukle", lambda: ({"modeller": {"E3": {"degerlendirme_ligleri": ["x"],
                                                                                 "marketler": {"MS_1": {"kapsamda": True,
                                                                                                        "nedenler": []}}}}}, "s"))
        fk = {"donmus_sha256": "abc", "karsilastirma_utc": "2026-11-28T01:16:00+00:00",
              "satirlar": [{"market_adi": "Maç Sonucu", "secenek_adi": "MS 1", "model_marketi": "MS_1",
                            "bagimsiz_olasilik": 0.45, "kesinlik": "kesin"}]}
        (b / "fiyat_karsilastirma_7.json").write_text(json.dumps(fk), encoding="utf-8")
        r = K.karar_kaydi(_girdi(secim={"market": "Maç Sonucu", "secenek": "MS 1"}))
        s = r["kararlar"][0]["secimler"][0]
        assert s["bagimsiz_olasilik"]["deger"] == 0.45 and s["bagimsiz_olasilik"]["kalibrasyon"]["kapsamda"] is True
        assert s["basabas"]["durum"] == "dogrulanmamis_model_fiyat_farki" and s["basabas"]["dogrulanmis_avantaj"] is False
        assert "7/100" in s["basabas"]["neden"]
        fk["karsilastirma_utc"] = "2026-11-28T01:05:00+00:00"       # dondurmadan önce → MK-1
        (b / "fiyat_karsilastirma_7.json").write_text(json.dumps(fk), encoding="utf-8")
        s = K.karar_kaydi(_girdi(secim={"market": "Maç Sonucu", "secenek": "MS 1"}))["kararlar"][0]["secimler"][0]
        assert s["bagimsiz_olasilik"]["durum"] == "hesaplanamaz" and "MK-1" in s["bagimsiz_olasilik"]["neden"]

    def test_kayit_degismez_ve_aday_referansi(self, ortam, tmp_path):
        z = A.degismez_yaz({"gun": "2026-11-28", "olusturma_utc": "2026-11-28T01:20:00+00:00", "maclar": []}, "aday_kaydi")
        g = _girdi()
        g["aday_kaydi"] = str(z["yol"].relative_to(A.KARAR_KOK))
        y = tmp_path / "g.json"
        y.write_text(json.dumps(g), encoding="utf-8")
        r = K.kaydet(y)
        assert r["kayit"]["aday_kaydi"]["sha256"] == z["sha256"]
        assert A.degismez_oku(r["yol"])["kararlar"][0]["karar"] == "guclu_aday"


def test_claude_md_fiyat_ve_dinamik_kurallar():
    c = (KOK / "CLAUDE.md").read_text(encoding="utf-8")
    assert "başabaş eşiği" in c and "10 maça kadar" not in c
    assert "karar-kaydet" in c and "aday" in c


# ------------------------------------------------------------------------------------- kesim (geçmiş tarih testi)
class TestKesim:
    def test_aday_kesimden_sonra_cekilen_bulten_reddedilir(self, tmp_path):
        b = tmp_path / "bulten_20261128_040000"
        b.mkdir()
        (b / "mac_oncesi.json").write_text(json.dumps({"kaynak": {"cekim_utc": "2026-11-28T01:00:00+00:00"},
                                                       "futbol": []}), encoding="utf-8")
        with pytest.raises(A.KesimHatasi):
            A.kriter_kaydi("2026-11-28", b, kesim=datetime(2026, 11, 28, 0, 30, tzinfo=timezone.utc))
        with pytest.raises(A.KesimHatasi):
            A.kriter_kaydi("2026-11-28", b, kesim=datetime(2026, 11, 28, 2, 0))           # saat dilimsiz

    def test_profil_kesim_payi_sonuc_sizdirmaz(self):
        # kesim 10-15T19:00: 10-15T18:00'de başlayan maç (sonucu henüz kesin değil) sayılmamalı
        once = (datetime(2026, 10, 15, 19, 0, tzinfo=timezone.utc) - A.SONUC_PAYI).isoformat()
        p = DP.profil(MACLAR, "A", None, 10, once=once)
        assert all(r["utc"] < once for r in p["maclar"]) and p["n"] == 2

    def test_karar_kesim_sizinti_kontrolleri(self, ortam):
        g = _girdi()
        g["kesim_utc"] = "2026-11-28T01:00:00+00:00"                      # bülten 01:15'te çekildi
        with pytest.raises(K.KararHatasi, match="kesimden sonra çekilmiş"):
            K.karar_kaydi(g)
        g = _girdi(kanitlar=[{"id": "h1", "tur": "haber", "ozet": "x", "kaynak": "k", "yayin_utc": "2026-11-28T02:00:00+00:00",
                              "iliskiler": []}])
        g["kesim_utc"] = "2026-11-28T01:30:00+00:00"
        with pytest.raises(K.KararHatasi, match="kesimden sonra yayımlanmış"):
            K.karar_kaydi(g)
        g = _girdi(kanitlar=[{"id": "h1", "tur": "haber", "ozet": "x", "kaynak": "k", "iliskiler": []}])
        g["kesim_utc"] = "2026-11-28T01:30:00+00:00"
        with pytest.raises(K.KararHatasi, match="yayin_utc'si zorunlu"):
            K.karar_kaydi(g)
        g = _girdi()
        g["kesim_utc"] = "2026-11-28T01:30:00+00:00"
        r = K.karar_kaydi(g)
        assert r["gecmis_test"] and r["kesim_utc"].startswith("2026-11-28T01:30")


# ------------------------------------------------------------------------------------- kanıt ilişkileri (Faz 3)
def _kanit(i, tur, kaynak, yon, ilk=None, temsil="bilinmiyor", **kw):
    return {"id": i, "tur": tur, "ozet": i, "kaynak": kaynak, "ilk_kaynak": ilk, "model_temsili": temsil,
            "iliskiler": [{"market": "Maç Sonucu", "secenek": "MS 1", "yon": yon, "kosul": "ev kazanır"}], **kw}


class TestKanitIliskileri:
    def _g(self, kanitlar):
        return _girdi(secim={"market": "Maç Sonucu", "secenek": "MS 1"}, kanitlar=kanitlar)

    def test_ayni_ilk_kaynak_tek_zincir(self, ortam):
        r = K.karar_kaydi(self._g([
            _kanit("a", "haber", "site1", "destekler", ilk="kulüp açıklaması"),
            _kanit("b", "haber", "site2", "destekler", ilk="Kulüp açıklaması "),        # aynı ilk kaynak
            _kanit("c", "istatistik", "football-data.org", "destekler", ilk="football-data.org"),
            _kanit("d", "kadro", "site3", "curutur", temsil="yok")]))
        ko = r["kararlar"][0]["secimler"][0]["kanit_ozeti"]
        assert ko["destekleyen_zincir"] == 2 and ko["curuten_zincir"] == 1
        assert ko["tekrar_eden"]["destekler"] == ["kulüp açıklaması"]
        assert ko["model_disi_curuten"] == ["d"] and not ko["kanit_baglantisi_yok"]

    def test_piyasa_yalnizca_baglam_ve_secim_dogrulama(self, ortam):
        with pytest.raises(K.KararHatasi, match="yalnızca 'baglam'"):
            K.karar_kaydi(self._g([_kanit("p", "piyasa", "başka site", "destekler")]))
        with pytest.raises(K.KararHatasi, match="seçimleri arasında yok"):
            K.karar_kaydi(self._g([{**_kanit("x", "haber", "s", "destekler"),
                                    "iliskiler": [{"market": "Korner", "secenek": "Üst", "yon": "destekler", "kosul": "k"}]}]))
        with pytest.raises(K.KararHatasi, match="tur ∈"):
            K.karar_kaydi(self._g([_kanit("x", "soylenti", "s", "destekler")]))
        with pytest.raises(K.KararHatasi, match="olasılık taşımaz"):
            K.karar_kaydi(self._g([{**_kanit("x", "haber", "s", "destekler"), "olasilik": 0.6}]))
        with pytest.raises(K.KararHatasi, match="donmuş tahmin"):
            K.karar_kaydi(self._g([_kanit("m", "model", "E3", "destekler")]))

    def test_model_temsili_cift_sayim_ve_model_guncel_degil(self, ortam, monkeypatch):
        tmp, b = ortam
        monkeypatch.setattr(V, "donmus_bul", lambda kod: {"sha256": "abc", "dondurma_utc": "2026-11-28T01:10:00+00:00",
                                                          "tahmin": {"model_adi": "E3"}})
        monkeypatch.setattr(K.I, "kapsam_yukle", lambda: ({"modeller": {"E3": {"marketler": {"MS_1": {"kapsamda": True}}}}}, "s"))
        (b / "fiyat_karsilastirma_7.json").write_text(json.dumps({
            "donmus_sha256": "abc", "karsilastirma_utc": "2026-11-28T01:16:00+00:00",
            "satirlar": [{"market_adi": "Maç Sonucu", "secenek_adi": "MS 1", "model_marketi": "MS_1",
                          "bagimsiz_olasilik": 0.45}]}), encoding="utf-8")
        r = K.karar_kaydi(self._g([
            _kanit("form", "istatistik", "fd", "destekler", ilk="fd", temsil="var"),     # model zaten içeriyor
            _kanit("mdl", "model", "E3", "destekler", donmus_sha256="abc"),
            _kanit("sak", "kadro", "s", "curutur", temsil="yok")]))
        s = r["kararlar"][0]["secimler"][0]
        assert s["kanit_ozeti"]["modelde_zaten_temsil"] == ["form"] and s["kanit_ozeti"]["destekleyen_zincir"] == 1
        assert s["basabas"]["durum"] == "model_guncel_degil" and s["basabas"]["dogrulanmis_avantaj"] is False

    def test_kalibrasyon_kapsami_disi_hesaplanamaz(self, ortam, monkeypatch):
        tmp, b = ortam
        monkeypatch.setattr(V, "donmus_bul", lambda kod: {"sha256": "abc", "dondurma_utc": "2026-11-28T01:10:00+00:00",
                                                          "tahmin": {"model_adi": "E3"}})
        monkeypatch.setattr(K.I, "kapsam_yukle", lambda: ({"modeller": {"E3": {"marketler": {"MS_1": {"kapsamda": False}}}}}, "s"))
        (b / "fiyat_karsilastirma_7.json").write_text(json.dumps({
            "donmus_sha256": "abc", "karsilastirma_utc": "2026-11-28T01:16:00+00:00",
            "satirlar": [{"market_adi": "Maç Sonucu", "secenek_adi": "MS 1", "model_marketi": "MS_1",
                          "bagimsiz_olasilik": 0.45}]}), encoding="utf-8")
        s = K.karar_kaydi(self._g([]))["kararlar"][0]["secimler"][0]
        assert s["bagimsiz_olasilik"]["durum"] == "hesaplanamaz" and "model_basabas_farki" not in s["basabas"]


# ------------------------------------------------------------------------------------- değerlendirme tablosu
class TestDegerlendirme:
    def test_tablo_bolumler_turlar_ve_test_ayrimi(self, ortam, tmp_path):
        from uygulama import degerlendirme as D
        A.degismez_yaz({"gun": "2026-11-28", "olusturma_utc": "2026-11-28T01:00:00+00:00", "bulten": "b",
                        "mac_sayisi": 3, "maclar": [{"kod": 7, "kapsam": "taranir"}, {"kod": 8, "kapsam": "taranir"},
                                                    {"kod": 9, "kapsam": "haric:turkiye"}]}, "aday_kaydi")
        for i, karar in enumerate(("dogrulama_gerekli", "guclu_aday")):
            y = tmp_path / f"g{i}.json"
            y.write_text(json.dumps(_girdi(karar=karar)), encoding="utf-8")
            r = K.kaydet(y)
            assert r["kayit"]["aday_kaydi"]["otomatik"] is True
            import time
            time.sleep(1.05)                                    # ayrı zaman damgası (üzerine yazma yok)
        md = D.tablo_md("2026-11-28")
        assert "En güçlü araştırma adayları (1)" in md and "2 tur" in md and "Daha fazla doğrulama" not in md
        assert "değerlendirilmeyen 1" in md and "1. Yarı Sonucu — 1.Y 1" in md and "İlginç özel marketler" in md
        assert "Başabaş eşiği = 1/oran" in md and "%73,5" in md
        assert "Değerlendirme tablosu — 2026-11-28 · GEÇMİŞ TEST" in D.tablo_md("2026-11-28", test=True)
        assert "karar kaydı yok" in D.tablo_md("2026-11-28", test=True)

    def test_bozuk_kayit_raporlanir(self, ortam):
        from uygulama import degerlendirme as D
        z = A.degismez_yaz({"gun": "2026-11-28", "olusturma_utc": "2026-11-28T01:00:00+00:00", "kararlar": []}, "karar")
        d = json.loads(z["yol"].read_text(encoding="utf-8"))
        d["kararlar"] = [{"sahte": 1}]
        z["yol"].write_text(json.dumps(d), encoding="utf-8")
        assert "SHA-256 doğrulanamayan" in D.tablo_md("2026-11-28")
