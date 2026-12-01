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
          temsil="bilinmiyor", kosul_id=None, maddi=False, maddilik=None, **kw):
    r = {"market": market, "secenek": secenek, "yon": yon, "kosul": "koşul"}
    if kosul_id:
        r["kosul_id"] = kosul_id
    if maddi and maddilik is None:                     # maddi beyan ancak ölçütlerle kabul edilir
        maddilik = {"kosul_etkisi": "dogrudan", "kaynak_dogrulama": "resmi", "oyuncu_rolu": "kilit"}
    k = {"id": i, "tur": tur, "ozet": i, "kaynak": f"kaynak-{i}", "ilk_kaynak": ilk or f"ilk-{i}", "erisim": erisim,
         "model_temsili": temsil, "iliskiler": [r], **kw}
    if maddilik is not None:
        k["maddilik"] = maddilik
    return k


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
        g = karar([kanit("a", "destekler"), kanit("b", "destekler", tur="kadro", erisim="tam_sayfa")])
        g["kararlar"][0]["kadro_kontrolu"] = {"kaynak": "resmî ilk 11", "yayin_utc": "2026-11-28T01:00:00+00:00",
                                              "hipotezler": [{"kanit": "b", "durum": "dogrulandi"}]}   # 02.12 kuralı
        d, s = durum(g)
        assert d["arastirma"] == "tamamlandi" and d["sportif_aday"] is True
        assert d["oneri"] == "finansal_oneri_yok" and d["oynama"] == "kullanici_bildirimi_yok" and d["sonuc"] == "bekliyor"

    def test_siradan_karsit_kanit_arastirmayi_durdurmaz(self, ortam):
        d, _ = durum(karar([kanit("a", "destekler"), kanit("c", "curutur", tur="haber", erisim="ozet")]))
        # 30.11: sıradan karşıt kanıt yeniden açmaz ve pas yapmaz; dengelediği koşulda gücü düşürür (koşullu)
        assert d["arastirma"] == "kosullu_tamamlandi" and not d["yeniden_acilma_nedeni"] and not d["pas_nedeni"]
        d, _ = durum(karar([kanit("a", "destekler"), kanit("a2", "destekler"),
                            kanit("c", "curutur", tur="haber", erisim="ozet")]))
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
        assert sonuc.count("tamamlandi") == 1 and sonuc.count("pas") == 1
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
        g = next(g for g in s["guvenlik"] if g["kontrol"] == "model_eskimesi")
        assert g["durum"] == "bilgi" and "geçici" in g["neden"] and "gecici_dogrulanmamis" in g["esik_durumu"]
        assert d["arastirma"] == "tamamlandi"          # doğrulanmamış eşik kararı değiştirmez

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


# ------------------------------------------------------------------------------------------ maddilik ölçütleri
class TestMaddilik:
    @pytest.mark.parametrize("tur,temsil,md,sinif", [
        ("kadro", "yok", {"kosul_etkisi": "dogrudan", "kaynak_dogrulama": "resmi", "oyuncu_rolu": "kilit"}, "maddi"),
        ("kadro", "yok", {"kosul_etkisi": "dogrudan", "kaynak_dogrulama": "iki_bagimsiz", "oyuncu_rolu": "ilk11"}, "maddi"),
        ("kadro", "yok", {"kosul_etkisi": "dogrudan", "kaynak_dogrulama": "ozet", "oyuncu_rolu": "kilit"}, "dogrulanmamis_kritik"),
        ("kadro", "yok", {"kosul_etkisi": "dogrudan", "kaynak_dogrulama": "resmi", "oyuncu_rolu": "rotasyon"}, "maddi_degil"),
        ("kadro", "var", {"kosul_etkisi": "dogrudan", "kaynak_dogrulama": "resmi", "oyuncu_rolu": "kilit"}, "maddi_degil"),
        ("haber", "yok", {"kosul_etkisi": "dolayli", "kaynak_dogrulama": "resmi"}, "maddi_degil"),
        ("taktik", "kismen", {"kosul_etkisi": "dogrudan", "kaynak_dogrulama": "iki_bagimsiz"}, "maddi"),
        ("haber", "yok", None, "belirlenmedi"),
    ])
    def test_olcutler(self, tur, temsil, md, sinif):
        assert DU.maddilik({"tur": tur, "model_temsili": temsil, "maddilik": md})["sinif"] == sinif

    def test_kanit_sayisi_maddiligi_degistirmez(self, ortam):
        # beş özet kaynaklı (aynı zincir) rotasyon haberi maddi olamaz; tek resmî kilit oyuncu haberi olur
        coklu = [kanit(f"r{i}", "curutur", tur="kadro", ilk="aynı", temsil="yok",
                       maddilik={"kosul_etkisi": "dogrudan", "kaynak_dogrulama": "ozet", "oyuncu_rolu": "rotasyon"})
                 for i in range(5)]
        d, s = durum(karar([kanit("a", "destekler")] + coklu))
        assert set(v["sinif"] for v in s["maddilik"].values()) == {"maddi_degil"}
        assert d["arastirma"] == "kosullu_tamamlandi" and not d["yeniden_acilma_nedeni"]   # 5 kanıt = 1 zincir
        assert s["kanit_ozeti"]["curuten_zincir"] == 1

    def test_dogrulanmamis_kritik_veri_bekler_yeniden_acmaz_pas_degil(self, ortam):
        d, _ = durum(karar([kanit("a", "destekler"), kanit("k", "curutur", tur="kadro", temsil="yok",
                                                           maddilik={"kosul_etkisi": "dogrudan", "kaynak_dogrulama": "tek_kaynak",
                                                                     "oyuncu_rolu": "kilit"})]))
        assert d["arastirma"] == "veri_bekliyor" and d["veri_bekleme_nedeni"] and not d["yeniden_acilma_nedeni"]
        assert not d["pas_nedeni"] and d["oneri"] == "finansal_oneri_yok"

    def test_maddi_beyan_olcutsuz_reddedilir(self, ortam):
        k = kanit("k", "curutur", tur="kadro")
        k["maddi"] = True
        with pytest.raises(K.KararHatasi, match="maddilik ölçütleri"):
            K.karar_kaydi(karar([k]))

    def test_gerekceler_ayri_tutulur(self, ortam):
        d, _ = durum(karar([kanit("m", "curutur", tur="kadro", temsil="yok", maddi=True)], karar_="pas",
                           bekleyen=[{"veri": "kesin ilk 11", "kritik": True}]))
        assert d["arastirma"] == "pas" and d["pas_nedeni"] and d["yeniden_acilma_nedeni"] and d["veri_bekleme_nedeni"]


class TestEksikVeriPasUretmez:
    @pytest.mark.parametrize("girdi", [
        dict(kanitlar=[]), dict(kanitlar=[kanit("a", "destekler", erisim="ozet")], kadro="bilinmiyor"),
        dict(kanitlar=[kanit("a", "baglam")]), dict(kanitlar=[kanit("a", "destekler")], bekleyen=[{"veri": "x", "kritik": True}]),
        dict(kanitlar=[kanit("a", "curutur", tur="haber", maddilik={"kosul_etkisi": "dogrudan", "kaynak_dogrulama": "ozet"})]),
        dict(kanitlar=[kanit("a", "destekler", "Maç Sonucu ve 2,5 Alt/Üst", "MS1 & Üst")],
             market="Maç Sonucu ve 2,5 Alt/Üst", secenek="MS1 & Üst"),
    ])
    @pytest.mark.parametrize("karar_", ["guclu_aday", "dogrulama_gerekli", "arastirma_bekliyor"])
    def test_eksik_ya_da_belirsiz_kanit_asla_pas_degil(self, ortam, girdi, karar_):
        d, _ = durum(karar(karar_=karar_, **girdi))
        assert d["arastirma"] != "pas" and not d["pas_nedeni"]


# ------------------------------------------------------------------------------------------ bilgi kesimi ve sonuç bağımsızlığı
class TestSonucBagimsizligi:
    def test_karar_motoru_sonuc_verisi_okumaz(self):
        for dosya in ("uygulama/durum.py", "uygulama/karar.py"):
            kaynak = (KOK / dosya).read_text(encoding="utf-8")
            for yasak in ("normal_sure", "ms_ev", "iy_ev", "guncel_klasorleri", "FINISHED"):
                assert yasak not in kaynak, f"{dosya} sonuç alanı okuyor: {yasak}"

    def test_sonuc_etiketleri_degisince_karar_degismez(self, ortam, monkeypatch):
        """Kesimli geçmiş kayıtta: kesimden sonraki maçların puan/sonuç etiketleri ne olursa olsun karar aynı kalır."""
        kanitlar = [kanit("a", "destekler", "Maç Sonucu", "MS 2", yayin_utc="2026-11-27T10:00:00+00:00"),
                    kanit("k", "curutur", "Maç Sonucu", "MS 2", tur="kadro", temsil="yok", maddi=True,
                          yayin_utc="2026-11-27T12:00:00+00:00")]
        g = karar(kanitlar, secenek="MS 2")
        g["kesim_utc"] = "2026-11-28T01:20:00+00:00"
        sonuclar = []
        for puan in ({"brier": 0.01}, {"brier": 0.99}, None):
            monkeypatch.setattr(V, "arsiv", lambda puan=puan: [
                {"puan": puan, "baslama_tr": "2026-11-28T20:00:00+03:00"},          # kesimden sonra: sayılmaz
                {"puan": {"brier": 0.2}, "baslama_tr": "2026-11-27T23:00:00+03:00"}])
            r = K.karar_kaydi(g)
            s = r["kararlar"][0]["secimler"][0]
            sonuclar.append((json.dumps(s["durumlar"], sort_keys=True), json.dumps(s["basabas"], sort_keys=True),
                             r["ileriye_donuk"]["puanli_tahmin"]))
        assert len(set(sonuclar)) == 1 and sonuclar[0][2] == 1

    def test_gecmis_ornek_kanitlari_kesimden_once(self, ortam):
        """28.11 örneklerindeki bilgiler kesimden önce yayımlanmıştı; kesimden sonraki bir yayın reddedilir."""
        g = karar([kanit("kane", "curutur", "Maç Sonucu", "MS 2", tur="kadro", temsil="yok", maddi=True,
                         yayin_utc="2026-11-23T08:21:50+00:00")], secenek="MS 2")
        g["kesim_utc"] = "2026-11-28T01:20:00+00:00"
        assert K.karar_kaydi(g)["kararlar"][0]["secimler"][0]["durumlar"]["arastirma"] == "yeniden_acildi"
        g["kararlar"][0]["kanitlar"][0]["yayin_utc"] = "2026-11-28T16:30:00+00:00"   # maç sonrası bilgi
        with pytest.raises(K.KararHatasi, match="kesimden sonra"):
            K.karar_kaydi(g)


# ------------------------------------------------------------------------------------------ kimlik güvencesi (30.11)
def test_eski_yazima_kesin_eslesme_dondurulmaz():
    """30.11: Nesine 'Atalanta' → 2013–2020 yazımı 'Atalanta' (güncel takım 'Atalanta BC'). Eski yazımın verisi
    güncel değilse dondurma kapısı hesaplanamaz döner (yanlış/eski veriyle tahmin üretilmez)."""
    sys.path.insert(0, str(KOK / "tests"))
    from test_is_akisi import KAPSAM, lig_verisi
    from fi import is_akisi as I
    ms = lig_verisi()
    eski = [{**m, "tarih": "2019-05-01", "ev": "beta eski", "ev_ad": "Beta"} for m in ms[:20] if m["ev_ad"] == "Alfa"]
    yeni = [{**m, "ev": "beta bc", "ev_ad": "Beta BC"} if m["ev_ad"] == "Beta" else
            {**m, "dep": "beta bc", "dep_ad": "Beta BC"} if m["dep_ad"] == "Beta" else m for m in ms]
    mac = {"mac_id": "nesine:9", "lig": "Test Lig", "ev": "Alfa", "deplasman": "Beta", "karsilasma": "Alfa - Beta",
           "baslama_tr": "2026-11-26T23:45:00+03:00"}
    t = I.bagimsiz_tahmin(mac, eski + yeni, "xx.1", kapsam=KAPSAM, eslestirici=TakimEslestirici(Path("/yok.json")))
    assert t["durum"] == "hesaplanamaz"
    assert any(n.startswith("takim_verisi_guncel_dep") for n in t["nedenler"])
    t2 = I.bagimsiz_tahmin(mac, ms, "xx.1", kapsam=KAPSAM, eslestirici=TakimEslestirici(Path("/yok.json")))
    assert t2["durum"] == "hesaplandi"                     # güncel veride aynı maç dondurulabilir (aşırı ret yok)


def test_istatistik_catismasi_maddi_degil_30_11_bulgusu():
    """30.11 gerçek görevi: rakibin karşıt istatistiği 'maddi' işaretlenince 7 seçimin 5'i yeniden açıldı.
    İstatistik/model/piyasa türü maddi olamaz; yeni bilgi türü (kadro) olabilir."""
    md = {"kosul_etkisi": "dogrudan", "kaynak_dogrulama": "resmi", "oyuncu_rolu": "kilit"}
    for tur in ("istatistik", "model", "piyasa", "ozel_market"):
        assert DU.maddilik({"tur": tur, "model_temsili": "yok", "maddilik": md})["sinif"] == "maddi_degil"
    assert DU.maddilik({"tur": "kadro", "model_temsili": "yok", "maddilik": md})["sinif"] == "maddi"


def test_istatistik_catismasi_kosullu_kalir(ortam):
    d, s = durum(karar([kanit("a", "destekler"),
                        kanit("b", "curutur", maddilik={"kosul_etkisi": "dogrudan", "kaynak_dogrulama": "resmi"})],
                       kadro="tahmini"))
    assert d["arastirma"] == "kosullu_tamamlandi" and not d["yeniden_acilma_nedeni"]
    assert s["kanit_ozeti"]["curuten_zincir"] == 1


def test_karsit_istatistik_secimin_gucunu_dusurur(ortam):
    """30.11 kullanıcı kuralı: maddi olmayan karşıt istatistik de gücü düşürür (yeniden açmadan)."""
    d, _ = durum(karar([kanit("a", "destekler"), kanit("b", "curutur")]))
    assert d["arastirma"] == "kosullu_tamamlandi" and "dengelenmiş" in " ".join(d["arastirma_nedeni"])
    d, _ = durum(karar([kanit("a", "destekler"), kanit("c", "destekler"), kanit("b", "curutur")]))
    assert d["arastirma"] == "tamamlandi"                   # destek ağır basıyorsa düşürülmez


def test_footballdata_couk_xg_sutunu_okunur():
    from fi.kaynaklar import footballdata as F
    metin = ("Div,Date,Time,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HTHG,HTAG,HTR,HxG,AxG,HC,AC,B365H\n"
             "I1,23/11/2026,19:45,Monza,Fiorentina,3,0,H,1,0,H,1.66,1.78,3,7,2.10\n")
    m = F.ayristir(metin)["maclar"][0]
    assert m["ev_xg"] == 1.66 and m["dep_korner"] == 7 and "B365H" not in m and not any("oran" in k for k in m)


class TestSecimKarari:
    def test_secim_karari_mac_kararini_ezer_ve_guclendiremez(self, ortam):
        g = karar([kanit("a", "destekler")])
        g["kararlar"][0]["secimler"][0]["karar"] = "arastirma_bekliyor"
        s = K.karar_kaydi(g)["kararlar"][0]["secimler"][0]
        assert s["karar"] == "arastirma_bekliyor"
        g2 = karar([kanit("a", "destekler")], karar_="arastirma_bekliyor")
        g2["kararlar"][0]["secimler"][0]["karar"] = "guclu_aday"
        with pytest.raises(K.KararHatasi, match="güçlü olamaz"):
            K.karar_kaydi(g2)
        assert K.karar_kaydi(karar([kanit("a", "destekler")]))["kararlar"][0]["secimler"][0]["karar"] == "guclu_aday"


class TestKadroKapisi:
    """01.12 Bayern–Hertha: kadroya dayalı seçim kesin ilk 11 olmadan güçlü aday olamaz."""

    def test_kadro_destekli_tahmini_kadro_guclu_olamaz(self, ortam):
        g = karar([kanit("a", "destekler"), kanit("k", "destekler", tur="kadro", erisim="ozet")], kadro="tahmini")
        s = K.karar_kaydi(g)["kararlar"][0]["secimler"][0]
        assert s["karar"] == "dogrulama_gerekli"
        assert s["kadro_kapisi"]["durum"] == "kesin_ilk11_bekleniyor" and s["kadro_kapisi"]["istenen_karar"] == "guclu_aday"

    def test_kesin_kadroda_kapi_acik(self, ortam):
        g = karar([kanit("a", "destekler"), kanit("k", "destekler", tur="kadro", erisim="tam_sayfa")],
                  kadro="kesin_dogrulandi")
        g["kararlar"][0]["kadro_kontrolu"] = {"kaynak": "resmî", "yayin_utc": "2026-11-28T01:00:00+00:00",
                                              "hipotezler": [{"kanit": "k", "durum": "dogrulandi"}]}
        s = K.karar_kaydi(g)["kararlar"][0]["secimler"][0]
        assert s["karar"] == "guclu_aday" and s["kadro_kapisi"]["durum"] == "hipotezler_dogrulandi"

    def test_kadro_kaniti_yalnizca_curutuyorsa_kapi_yok(self, ortam):
        g = karar([kanit("a", "destekler"), kanit("k", "curutur", tur="kadro", erisim="ozet")], kadro="tahmini")
        s = K.karar_kaydi(g)["kararlar"][0]["secimler"][0]
        assert s["kadro_kapisi"] is None and s["karar"] == "guclu_aday"

    def test_kadro_kapisi_dusuk_kararlara_dokunmaz(self, ortam):
        g = karar([kanit("k", "destekler", tur="kadro", erisim="ozet")], karar_="arastirma_bekliyor", kadro="bilinmiyor")
        s = K.karar_kaydi(g)["kararlar"][0]["secimler"][0]
        assert s["karar"] == "arastirma_bekliyor" and s["kadro_kapisi"]["kadro_durumu"] == "bilinmiyor"


def _kesin(g, hipotezler, yayin="2026-11-28T16:00:00+00:00"):
    g["kararlar"][0]["kadro_durumu"] = "kesin_dogrulandi"
    g["kararlar"][0]["kadro_kontrolu"] = {"kaynak": "kulüp resmî ilk 11", "yayin_utc": yayin, "hipotezler": hipotezler}
    return g


SONRA = datetime(2026, 11, 28, 16, 30, tzinfo=timezone.utc)


class TestKadroKapisiV2:
    """Kesin kadro sonrası hipotez yeniden değerlendirmesi; otomatik terfi yok; maç başlamışsa kayıt yok."""

    def _g(self, karar_="guclu_aday"):
        return karar([kanit("a", "destekler"), kanit("k", "destekler", tur="kadro", erisim="ozet")], karar_=karar_,
                     kadro="kesin_dogrulandi")

    def test_kesin_kadro_kontrolsuz_reddedilir(self, ortam):
        with pytest.raises(K.KararHatasi, match="kadro_kontrolu"):
            K.karar_kaydi(self._g(), simdi=SONRA)

    def test_yeniden_degerlendirilmemis_kanit_reddedilir(self, ortam):
        with pytest.raises(K.KararHatasi, match="yeniden değerlendirilmemiş"):
            K.karar_kaydi(_kesin(self._g(), []), simdi=SONRA)

    def test_curuyen_hipotez_korunmaz(self, ortam):
        s = K.karar_kaydi(_kesin(self._g(), [{"kanit": "k", "durum": "curudu", "not": "eksik sanılan oynuyor"}]),
                          simdi=SONRA)["kararlar"][0]["secimler"][0]
        assert s["karar"] == "arastirma_bekliyor" and s["kadro_kapisi"]["durum"] == "hipotez_curudu"
        assert s["kadro_kapisi"]["fiyat"]["oran"] == 2.5 and s["kadro_kapisi"]["karar_utc"].startswith("2026-11-28T16:30")

    def test_zayiflayan_hipotez_en_fazla_dogrulama(self, ortam):
        s = K.karar_kaydi(_kesin(self._g(), [{"kanit": "k", "durum": "zayifladi"}]), simdi=SONRA)["kararlar"][0]["secimler"][0]
        assert s["karar"] == "dogrulama_gerekli"

    def test_dogrulanan_hipotez_otomatik_terfi_vermez(self, ortam):
        s = K.karar_kaydi(_kesin(self._g("dogrulama_gerekli"), [{"kanit": "k", "durum": "dogrulandi"}]),
                          simdi=SONRA)["kararlar"][0]["secimler"][0]
        assert s["karar"] == "dogrulama_gerekli" and s["kadro_kapisi"]["durum"] == "hipotezler_dogrulandi"
        s = K.karar_kaydi(_kesin(self._g(), [{"kanit": "k", "durum": "dogrulandi"}]), simdi=SONRA)["kararlar"][0]["secimler"][0]
        assert s["karar"] == "guclu_aday"                         # yalnızca araştırmacı açıkça isterse

    def test_kadro_yayini_baslamadan_sonra_reddedilir(self, ortam):
        with pytest.raises(K.KararHatasi, match="başlamadan"):
            K.karar_kaydi(_kesin(self._g(), [{"kanit": "k", "durum": "dogrulandi"}], yayin="2026-11-28T17:30:00+00:00"),
                          simdi=datetime(2026, 11, 28, 16, 50, tzinfo=timezone.utc))

    def test_mac_baslamissa_on_karar_uretilmez(self, ortam):
        with pytest.raises(K.KararHatasi, match="maç başlamış"):
            K.karar_kaydi(karar([kanit("a", "destekler")]), simdi=datetime(2026, 11, 28, 17, 1, tzinfo=timezone.utc))

    def test_tahmini_kadroda_aleyhte_kadro_kaniti_kapi_acmaz_ama_lehte_kapatir(self, ortam):
        g = karar([kanit("a", "destekler"), kanit("k1", "curutur", tur="kadro", erisim="ozet"),
                   kanit("k2", "destekler", tur="kadro", erisim="ozet")], kadro="tahmini")
        s = K.karar_kaydi(g)["kararlar"][0]["secimler"][0]
        assert s["kadro_kapisi"]["kadro_kanitlari"] == ["k2"] and s["karar"] == "dogrulama_gerekli"
