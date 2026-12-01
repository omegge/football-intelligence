"""Maç sonrası seçim sonucu: market koşulları, korner/kart veri bekler, karar kaydına dokunulmaz."""
import json

from uygulama import sonuc as S


def test_kosullar():
    assert S.kosul("Deplasman 0,5 Gol Alt/Üst", "Alt", 2, 0, None) is True
    assert S.kosul("Ev Sahibi 0,5 Gol Alt/Üst", "Alt", 1, 0, None) is False
    assert S.kosul("2,5 Gol Alt/Üst", "Üst", 1, 2, None) is True
    assert S.kosul("1. Yarı Sonucu", "1.Y X", 1, 1, (0, 0)) is True and S.kosul("1. Yarı Sonucu", "1.Y X", 1, 1, None) is None
    assert S.kosul("Maç Sonucu ve Karşılıklı Gol", "MS1 & Yok", 1, 0, None) is True
    assert S.kosul("Çifte Şans", "ÇŞ X-2", 1, 1, None) is True
    assert S.kosul("9,5 Korner Alt/Üst", "Alt", 1, 1, None) == "veri"
    assert S.kosul("9,5 Korner Alt/Üst", "Alt", 1, 1, None, {"korner": 8}) is True
    assert S.kosul("Oyuncu Gol Atar", "X", 1, 1, None) is None


def test_degerlendir_karar_dosyasina_dokunmaz(tmp_path):
    g = tmp_path / "2026-11-30"
    g.mkdir()
    k = {"kararlar": [{"kod": 1, "karsilasma": "A - B", "baslama_tr": "2026-11-30T23:00:00+03:00", "karar": "guclu_aday",
                       "secimler": [{"market_adi": "Deplasman 0,5 Gol Alt/Üst", "secenek_adi": "Alt", "oran": 1.96,
                                     "basabas": {"basabas_esigi": 0.51}, "bagimsiz_olasilik": {"durum": "hesaplanamaz"}}]}]}
    y = g / "karar_20261130T060000Z.json"
    y.write_text(json.dumps(k))
    once = y.read_bytes()
    fd = [{"utc_baslama": "2026-11-30T20:00:00Z", "ev": "A FC", "dep": "B FC", "durum": "FINISHED", "normal_sure_ev": 1,
           "normal_sure_dep": 0, "iy_ev": 0, "iy_dep": 0, "kaynak_id": 9}]
    r = S.degerlendir("2026-11-30", fd, {1: ("A FC", "B FC")}, kok=tmp_path)
    assert r["satirlar"][0]["sonuc"] == "tuttu" and y.read_bytes() == once
    assert len(list(g.glob("sonuc_*.json"))) == 1


def test_elle_sonuc_iki_kaynak_ister(tmp_path):
    import pytest
    g = tmp_path / "2026-11-30"
    g.mkdir()
    k = {"kararlar": [{"kod": 2, "karsilasma": "C - D", "baslama_tr": "2026-11-30T21:00:00+03:00", "karar": "guclu_aday",
                       "secimler": [{"market_adi": "1. Yarı Sonucu", "secenek_adi": "1.Y X", "oran": 2.2,
                                     "basabas": {"basabas_esigi": 0.45}, "bagimsiz_olasilik": {}}]}]}
    (g / "karar_20261130T060000Z.json").write_text(json.dumps(k))
    with pytest.raises(ValueError):
        S.degerlendir("2026-11-30", [], {}, kok=tmp_path, elle={"2": {"skor": [0, 0], "iy": [0, 0], "kaynaklar": ["a"]}})
    r = S.degerlendir("2026-11-30", [], {}, kok=tmp_path, elle={"2": {"skor": [0, 0], "iy": [0, 0], "kaynaklar": ["a", "b"]}})
    assert r["satirlar"][0]["sonuc"] == "tuttu" and r["satirlar"][0]["dogrulama"] == "ozet"


def test_yari_marketleri():
    assert S.kosul("1. Yarı Sonucu ve 1. Yarı Karşılıklı Gol", "1.Y 1 & Yok", 3, 1, (2, 0)) is True
    assert S.kosul("1. Yarı Sonucu ve 1. Yarı Karşılıklı Gol", "1.Y 1 & Yok", 3, 1, (2, 1)) is False
    assert S.kosul("İlk Yarı/Maç Sonucu", "X/2", 1, 2, (0, 0)) is True
    assert S.kosul("2. Yarı Sonucu", "2.Y 2", 1, 2, (1, 0)) is True
    assert S.kosul("En Çok Gol Olacak Yarı", "2. Y", 1, 2, (1, 0)) is True
    assert S.kosul("1. Yarı 0,5 Gol Alt/Üst", "Alt", 1, 2, (0, 0)) is True


def test_elle_yalniz_devre_skoru(tmp_path):
    g = tmp_path / "2026-12-01"
    g.mkdir()
    k = {"kararlar": [{"kod": 5, "karsilasma": "E - F", "baslama_tr": "2026-12-01T22:45:00+03:00", "karar": "dogrulama_gerekli",
                       "secimler": [{"market_adi": "1. Yarı 0,5 Gol Alt/Üst", "secenek_adi": "Alt", "oran": 2.58,
                                     "basabas": {"basabas_esigi": 0.39}, "bagimsiz_olasilik": {}},
                                    {"market_adi": "Karşılıklı Gol", "secenek_adi": "Var", "oran": 1.4,
                                     "basabas": {"basabas_esigi": 0.7}, "bagimsiz_olasilik": {}}]}]}
    (g / "karar_20261201T060000Z.json").write_text(json.dumps(k))
    r = S.degerlendir("2026-12-01", [], {}, kok=tmp_path, elle={"5": {"skor": None, "iy": [1, 1], "kaynaklar": ["a", "b"]}})
    assert [x["sonuc"] for x in r["satirlar"]] == ["tutmadi", "degerlendirilemez"]
