"""Karar motoru (karar kaydı v3): koşul denetimi, maddi karşıt kanıt, ayrı durumlar, güvenlik kontrolleri,
tarihsel kesim ve "her şeyi reddetme" sorununa karşı sentetik olumlu/olumsuz senaryolar.

28.11 geçmiş hata örnekleri (sınıf TestGecmisHataOrnekleri) yalnızca kuralların o durumlarda NE ÜRETTİĞİNİ belgeler;
gerçek sonuçlar (yorumda) tek maçlık gözlemdir ve yeni kuralların ileriye dönük başarı kanıtı DEĞİLDİR.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "lib"))
sys.path.insert(0, str(KOK))

from fi.takim_adlari import TakimEslestirici  # noqa: E402
from uygulama import aday as A  # noqa: E402
from uygulama import durum as DU  # noqa: E402
from uygulama import karar as K  # noqa: E402
from uygulama import veri as V  # noqa: E402

B = "bulten_20261128_011500"


def _mk(ad, secenekler, ozel=None):
    return {"market_adi": ad, "ozel_deger": ozel, "market_durumu": 1,
            "secenekler": [{"secenek_adi": s, "oran": o, "oynanabilirlik": oy} for s, o, oy in secenekler]}


@pytest.fixture
def ortam(tmp_path, monkeypatch):
    b = tmp_path / B
    b.mkdir()
    (b / "mac_oncesi.json").write_text(json.dumps({
        "kaynak": {"cekim_utc": "2026-11-28T01:15:00+00:00"},
        "futbol": [{"kod": 7, "lig": "L", "ev": "X", "deplasman": "Y", "karsilasma": "X - Y",
                    "baslama_tr": "2026-11-28T20:00:00+03:00", "marketler": [
                        _mk("Maç Sonucu", [("MS 1", 2.5, "oynanabilir"), ("MS 2", 3.0, "oynanabilir"),
                                           ("MS X", 3.3, "durumu_dogrulanmamis")]),
                        _mk("Maç Sonucu ve 2,5 Alt/Üst", [("MS1 & Üst", 4.1, "oynanabilir")], 2.5),
                        _mk("İlk Yarı/Maç Sonucu", [("X/2", 4.03, "oynanabilir")]),
                        _mk("1. Yarı Sonucu", [("1.Y 1", 1.36, "oynanabilir")])]}]}), encoding="utf-8")
    monkeypatch.setattr(V, "OUTPUT", tmp_path)
    monkeypatch.setattr(A, "KARAR_KOK", tmp_path / "kararlar")
    monkeypatch.setattr(V, "mac_bul", lambda kod: ({"kod": 7, "karsilasma": "X - Y", "lig": "L",
                                                    "baslama_tr": "2026-11-28T20:00:00+03:00"}, b))
    monkeypatch.setattr(V, "arsiv", lambda: [])
    monkeypatch.setattr(V, "donmus_bul", lambda kod: None)
    monkeypatch.setattr(V, "donmus_tahminler", lambda: [])
    A.degismez_yaz({"gun": "2026-11-28", "olusturma_utc": "2026-11-28T01:00:00+00:00",
                    "maclar": [{"kod": 7, "kapsam": "taranir",
                                "kriterler": {"takim_eslemesi_dondurma": {"durum": "var"}}}]}, "aday_kaydi")
    return tmp_path, b


def _model(monkeypatch, b, market, secenek, p, kapsamda=True, pencere_son="2026-11-01"):
    monkeypatch.setattr(V, "donmus_bul", lambda kod: {
        "sha256": "abc", "dondurma_utc": "2026-11-28T01:10:00+00:00",
        "tahmin": {"model_adi": "E3", "veri_kesimi": "2026-11-27",
                   "e3_duzeltmesi": {"pencere_son": pencere_son}}})
    monkeypatch.setattr(K.I, "kapsam_yukle", lambda: ({"uretim_utc": "2026-11-26T22:35:19+00:00", "modeller": {
        "E3": {"degerlendirme_ligleri": ["x"], "marketler": {"MS_1": {"kapsamda": kapsamda}}}}}, "s"))
    (b / "fiyat_karsilastirma_7.json").write_text(json.dumps({
        "donmus_sha256": "abc", "karsilastirma_utc": "2026-11-28T01:16:00+00:00",
        "satirlar": [{"market_adi": market, "secenek_adi": secenek, "model_marketi": "MS_1",
                      "bagimsiz_olasilik": p}]}), encoding="utf-8")


def kanit(i, yon, market="Maç Sonucu", secenek="MS 1", tur="istatistik", ilk=None, erisim="veri",
          temsil="bilinmiyor", kosul_id=None, maddi=False, **kw):
    r = {"market": market, "secenek": secenek, "yon": yon, "kosul": "koşul"}
    if kosul_id:
        r["kosul_id"] = kosul_id
    return {"id": i, "tur": tur, "ozet": i, "kaynak": f"kaynak-{i}", "ilk_kaynak": ilk or f"ilk-{i}", "erisim": erisim,
            "model_temsili": temsil, "maddi": maddi, "iliskiler": [r], **kw}


def karar(kanitlar, market="Maç Sonucu", secenek="MS 1", karar_="guclu_aday", kadro="kesin_dogrulandi",
          bekleyen=None, **kw):
    k = {"kod": 7, "karar": karar_, "asama": "derin", "gerekce": "g", "karsit_kanit": "k", "kadro_durumu": kadro,
         "bekleyen_veri": bekleyen or [], "secimler": [{"market": market, "secenek": secenek, "bulten": B}],
         "kanitlar": kanitlar, **kw}
    return {"gun": "2026-11-28", "kararlar": [k]}


def durum(g):
    s = K.karar_kaydi(g)["kararlar"][0]["secimler"][0]
    return s["durumlar"], s


# ------------------------------------------------------------------------------------------ koşul ayrıştırma
class TestKosullar:
    @pytest.mark.parametrize("market,secenek,n", [
        ("Maç Sonucu", "MS 1", 1), ("Maç Sonucu ve 2,5 Alt/Üst", "MS1 & Üst", 2),
        ("İlk Yarı/Maç Sonucu", "X/2", 2), ("1. Yarı / 2. Yarı Karşılıklı Gol", "Evet/Hayır", 2),
        ("İlk Yarı / Maç Skoru", "0:0 / 1:0", 2), ("2,5 Alt/Üst ve Karşılıklı Gol", "Alt & Var", 2),
        ("Korner Alt/Üst", "Üst", 1)])
    def test_ayristirma(self, market, secenek, n):
        assert len(DU.kosullar(market, secenek)) == n

    def test_ayristirilamayan_birlesik(self):
        assert DU.kosullar("Maç Sonucu ve 2,5 Alt/Üst", "Garip") is None


# ------------------------------------------------------------------------------------------ olumlu senaryolar
class TestOlumlu:
    def test_tam_kanitli_secim_tamamlanir_ama_finansal_oneri_yok(self, ortam):
        d, s = durum(karar([kanit("a", "destekler"), kanit("b", "destekler", tur="kadro", erisim="tam_sayfa")]))
        assert d["arastirma"] == "tamamlandi" and d["sportif_aday"] is True
        assert d["oneri"] == "finansal_oneri_yok" and d["oynama"] == "kullanici_bildirimi_yok" and d["sonuc"] == "bekliyor"

    def test_siradan_karsit_kanit_arastirmayi_durdurmaz(self, ortam):
        d, _ = durum(karar([kanit("a", "destekler"), kanit("c", "curutur", tur="haber", erisim="ozet")]))
        assert d["arastirma"] == "tamamlandi" and d["oneri"] == "finansal_oneri_yok"

    def test_pozitif_model_farki_bile_finansal_oneri_uretmez(self, ortam, monkeypatch):
        _, b = ortam
        _model(monkeypatch, b, "Maç Sonucu", "MS 1", 0.55)                  # başabaş %40 → fark +15 puan
        d, s = durum(karar([kanit("a", "destekler")]))
        assert s["basabas"]["durum"] == "dogrulanmamis_model_fiyat_farki" and s["basabas"]["dogrulanmis_avantaj"] is False
        assert d["arastirma"] == "tamamlandi" and d["oneri"] == "finansal_oneri_yok"

    def test_birlesik_markette_iki_kosul_kanitli_tamamlanir(self, ortam):
        m, sc = "Maç Sonucu ve 2,5 Alt/Üst", "MS1 & Üst"
        d, s = durum(karar([kanit("a", "destekler", m, sc, kosul_id="k1"),
                            kanit("b", "destekler", m, sc, kosul_id="k2")], m, sc))
        assert d["arastirma"] == "tamamlandi"
        assert [k["destek_zincir"] for k in s["kosul_denetimi"]["kosullar"]] == [1, 1]

    def test_karisik_gunluk_toplu_her_seyi_reddetmez(self, ortam):
        """Gerçekçi karışık bir gün: en az bir seçim tamamlanmalı; pas yalnızca açık pas kararından gelmeli."""
        girdiler = [karar([kanit("a", "destekler")]),
                    karar([kanit("a", "destekler"), kanit("c", "curutur")]),
                    karar([kanit("a", "destekler", erisim="ozet")]),
                    karar([], karar_="arastirma_bekliyor"),
                    karar([kanit("a", "destekler")], karar_="pas")]
        sonuc = [durum(g)[0]["arastirma"] for g in girdiler]
        assert sonuc.count("tamamlandi") == 2 and sonuc.count("pas") == 1
        assert sonuc[2] == "kosullu_tamamlandi" and sonuc[3] == "veri_bekliyor"


# ------------------------------------------------------------------------------------------ olumsuz senaryolar
class TestOlumsuz:
    def test_maddi_karsit_kanit_yeniden_acar_oneriyi_durdurur(self, ortam):
        d, _ = durum(karar([kanit("a", "destekler"), kanit("kane", "curutur", tur="kadro", maddi=True, temsil="yok")]))
        assert d["arastirma"] == "yeniden_acildi" and d["oneri"] == "durduruldu" and d["sportif_aday"] is False

    def test_maddi_ama_destekleyen_kanit_durdurmaz(self, ortam):
        d, _ = durum(karar([kanit("a", "destekler", maddi=True)]))
        assert d["arastirma"] == "tamamlandi"

    def test_birlesik_markette_tek_kosul_kanitli_kosullu(self, ortam):
        m, sc = "Maç Sonucu ve 2,5 Alt/Üst", "MS1 & Üst"
        d, s = durum(karar([kanit("a", "destekler", m, sc, kosul_id="k1")], m, sc))
        assert d["arastirma"] == "kosullu_tamamlandi" and "kanıtsız koşul" in d["arastirma_nedeni"][0]

    def test_birlesik_markette_kosul_id_yoksa_kosul_karsilanmaz(self, ortam):
        m, sc = "İlk Yarı/Maç Sonucu", "X/2"
        d, s = durum(karar([kanit("a", "destekler", m, sc)], m, sc))
        assert s["kosul_denetimi"]["belirsiz_iliski"] == ["a"] and d["arastirma"] == "veri_bekliyor"

    def test_gecersiz_kosul_id_reddedilir(self, ortam):
        with pytest.raises(K.KararHatasi, match="kosul_id"):
            K.karar_kaydi(karar([kanit("a", "destekler", kosul_id="k2")]))

    def test_kanitsiz_secim_veri_bekler_pas_degildir(self, ortam):
        d, _ = durum(karar([]))
        assert d["arastirma"] == "veri_bekliyor"

    def test_kritik_bekleyen_veri(self, ortam):
        d, _ = durum(karar([kanit("a", "destekler")], bekleyen=[{"veri": "kesin ilk 11", "kritik": True}]))
        assert d["arastirma"] == "veri_bekliyor"
        d, _ = durum(karar([kanit("a", "destekler")], bekleyen=[{"veri": "hakem", "kritik": False}]))
        assert d["arastirma"] == "kosullu_tamamlandi"

    def test_guvenlik_uyarilari_kosullu_yapar_reddetmez(self, ortam, monkeypatch):
        d, s = durum(karar([kanit("a", "destekler", erisim="ozet")], kadro="tahmini"))
        assert d["arastirma"] == "kosullu_tamamlandi"
        assert {g["kontrol"] for g in s["guvenlik"] if g["durum"] == "uyari"} == {"kaynak", "kadro"}
        _, b = ortam
        _model(monkeypatch, b, "Maç Sonucu", "MS 1", 0.5, pencere_son="2026-06-01")
        d, s = durum(karar([kanit("a", "destekler")]))
        assert any(g["kontrol"] == "model_eskimesi" and g["durum"] == "uyari" for g in s["guvenlik"])
        assert d["arastirma"] == "kosullu_tamamlandi"

    def test_oynanabilir_olmayan_oran_yalnizca_oneriyi_engeller(self, ortam):
        d, _ = durum(karar([kanit("a", "destekler", "Maç Sonucu", "MS X")], secenek="MS X"))
        assert d["arastirma"] == "tamamlandi" and "güvenlik engeli" in d["oneri_nedeni"]

    def test_kalibrasyon_disi_markette_olasilik_yok(self, ortam, monkeypatch):
        _, b = ortam
        _model(monkeypatch, b, "Maç Sonucu", "MS 1", 0.6, kapsamda=False)
        _, s = durum(karar([kanit("a", "destekler")]))
        assert s["bagimsiz_olasilik"]["durum"] == "hesaplanamaz" and "model_basabas_farki" not in s["basabas"]

    def test_gecersiz_kadro_ve_bekleyen_bicimi(self, ortam):
        with pytest.raises(K.KararHatasi, match="kadro_durumu"):
            K.karar_kaydi(karar([], kadro="belki"))
        with pytest.raises(K.KararHatasi, match="bekleyen_veri"):
            K.karar_kaydi(karar([], bekleyen=["ilk 11"]))


# ------------------------------------------------------------------------------------------ tarihsel kesim
class TestTarihselKesim:
    def test_eslestirici_kesimden_sonraki_onayi_kullanmaz(self, tmp_path):
        y = tmp_path / "e.json"
        y.write_text(json.dumps([{"nesine_adi": "Real Madrid", "kaynak": "openfootball:es.1", "kaynak_adi": "Real Madrid CF",
                                  "ulke": "ES", "tarih": "2026-11-29T00:20:00+00:00"}]), encoding="utf-8")
        adlar = ["Real Madrid", "Real Madrid CF"]
        assert TakimEslestirici(y).eslestir("Real Madrid", "openfootball:es.1", adlar).durum == "onayli"
        k = TakimEslestirici(y, kesim=datetime(2026, 11, 28, 1, 20, tzinfo=timezone.utc))
        assert k.eslestir("Real Madrid", "openfootball:es.1", adlar).durum == "belirsiz"
        with pytest.raises(ValueError):
            k.onay_ekle("A", "openfootball:es.1", "A")

    def test_hazirlik_kesimde_lig_onayi_ve_kapsam_tarihi(self, monkeypatch, tmp_path):
        from fi import is_akisi as I
        y = tmp_path / "lig.json"
        y.write_text(json.dumps({"eslemeler": [{"nesine_lig": "L", "kaynak_lig": "es.1",
                                                "onay_utc": "2026-11-27T00:00:00+00:00"}]}), encoding="utf-8")
        monkeypatch.setattr(I, "LIG_ESLEME", y)
        monkeypatch.setattr(I, "kapsam_yukle", lambda: ({"uretim_utc": "2026-11-26T22:00:00+00:00",
                                                          "modeller": {"E3": {"degerlendirme_ligleri": ["es.1"]}}}, "s"))
        m = {"lig": "L", "ev": "X", "deplasman": "Y"}
        once = A.hazirlik_kesimde(m, datetime(2026, 11, 26, 12, 0, tzinfo=timezone.utc))
        assert once["durum"] == "hesaplanamaz" and "lig eşlemesi" in once["neden"]
        sonra = A.hazirlik_kesimde(m, datetime(2026, 11, 28, 1, 0, tzinfo=timezone.utc))
        assert sonra["durum"] == "hazirlanabilir" and sonra["modeller"] == ["E3"]
        monkeypatch.setattr(I, "kapsam_yukle", lambda: ({"uretim_utc": "2026-11-29T00:00:00+00:00",
                                                          "modeller": {"E3": {"degerlendirme_ligleri": ["es.1"]}}}, "s"))
        assert "model kapsamı" in A.hazirlik_kesimde(m, datetime(2026, 11, 28, 1, 0, tzinfo=timezone.utc))["neden"]

    def test_ileriye_donuk_sayim_kesimde(self, monkeypatch):
        monkeypatch.setattr(V, "arsiv", lambda: [{"puan": {"b": 1}, "baslama_tr": "2026-11-27T23:00:00+03:00"},
                                                 {"puan": {"b": 1}, "baslama_tr": "2026-11-28T20:00:00+03:00"}])
        assert K._ileriye_donuk(datetime(2026, 11, 28, 1, 20, tzinfo=timezone.utc))["puanli_tahmin"] == 1
        assert K._ileriye_donuk()["puanli_tahmin"] == 2


# ------------------------------------------------------------------------------------------ 28.11 geçmiş hata örnekleri
class TestGecmisHataOrnekleri:
    """28.11 vakaları (kendi araştırmamız). Gerçek sonuçlar yalnızca bağlamdır; kuralların başarı kanıtı değildir."""

    def test_hamburg_bayern_model_sakatligi_bilmiyordu(self, ortam, monkeypatch):
        # 28.11: E3 Bayern MS2 %77,9 (donmuş); Kane/Olise/Musiala yokluğu modelde yoktu. Sonuç 0-0 (tek gözlem).
        _, b = ortam
        _model(monkeypatch, b, "Maç Sonucu", "MS 2", 0.779)
        d, s = durum(karar([kanit("form", "destekler", "Maç Sonucu", "MS 2", temsil="var"),
                            kanit("kane", "curutur", "Maç Sonucu", "MS 2", tur="kadro", erisim="tam_sayfa",
                                  temsil="yok", maddi=True)], secenek="MS 2"))
        assert s["basabas"]["durum"] == "model_guncel_degil"
        assert d["arastirma"] == "yeniden_acildi" and d["oneri"] == "durduruldu"

    def test_west_ham_stoke_ozet_ve_tahmini_kadroyla_tamamlanmis_sayilmaz(self, ortam):
        # 28.11: "güçlü aday MS 2" yalnızca form istatistiği + arama özetli hoca haberiyle; kadro tahminiydi, model yoktu.
        # Sonuç West Ham 1-0 (tek gözlem). Yeni kural: en fazla koşullu tamamlandı, finansal öneri yok.
        d, _ = durum(karar([kanit("form", "destekler", "Maç Sonucu", "MS 2", temsil="var"),
                            kanit("parker", "destekler", "Maç Sonucu", "MS 2", tur="haber", erisim="ozet")],
                           secenek="MS 2", kadro="tahmini"))
        assert d["arastirma"] == "kosullu_tamamlandi" and d["oneri"] == "finansal_oneri_yok"

    def test_elche_model_farki_veriyle_celisince_pas(self, ortam, monkeypatch):
        # 28.11: E3 Elche MS1 %24,2 > başabaş; iç saha verisi çelişiyordu → pas. Sonuç Elche 2-3 (tek gözlem).
        _, b = ortam
        _model(monkeypatch, b, "Maç Sonucu", "MS 1", 0.242)
        d, s = durum(karar([kanit("ic_saha", "curutur", temsil="kismen")], karar_="pas"))
        assert d["arastirma"] == "pas" and s["basabas"]["dogrulanmis_avantaj"] is False

    def test_takim_eslemesi_belirsizligi_uyari_olur(self, ortam, tmp_path):
        # 28.11: 7 maçta "X"/"X FC" yazım ayrışması dondurmayı engelledi.
        A.degismez_yaz({"gun": "2026-11-28", "olusturma_utc": "2026-11-28T01:05:00+00:00",
                        "maclar": [{"kod": 7, "kapsam": "taranir",
                                    "kriterler": {"takim_eslemesi_dondurma": {"durum": "yok"}}}]}, "aday_kaydi")
        d, s = durum(karar([kanit("a", "destekler")]))
        assert any(g["kontrol"] == "takim_eslemesi" and g["durum"] == "uyari" for g in s["guvenlik"])
        assert d["arastirma"] == "kosullu_tamamlandi"
