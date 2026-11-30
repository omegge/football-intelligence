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
