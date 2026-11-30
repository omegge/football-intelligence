"""Beklenmedik sonuç incelemesi: sızıntısız taban, tespit türleri, zaman sınıfı denetimi, alternatif açıklama, güven
sınırı, model hata sınıfı, hafıza (gözlem ≠ kural), maç öncesi sinyaller ve ileriye dönük test."""
from datetime import datetime, timezone

import pytest

from uygulama import surpriz_inceleme as S


def _m(t, ev, dep, x, y, iy=(0, 0)):
    return {"durum": "FINISHED", "yarisma": "PL", "asama": "REGULAR_SEASON", "utc_baslama": f"{t}T15:00:00Z",
            "ev": ev, "dep": dep, "normal_sure_ev": x, "normal_sure_dep": y, "iy_ev": iy[0], "iy_dep": iy[1], "kaynak_id": t}


def _lig():
    fd = []
    for i in range(6):                                   # A güçlü (6 galibiyet), B zayıf (6 yenilgi)
        fd.append(_m(f"2026-09-{10 + i:02d}", "A", f"X{i}", 3, 1))
        fd.append(_m(f"2026-09-{10 + i:02d}", f"Y{i}", "B", 4, 0))
    return fd


def test_favori_agir_yenilgisi_ve_sizinti_yok():
    fd = _lig() + [_m("2026-10-01", "A", "B", 0, 3, (1, 0)), _m("2026-10-08", "A", "Z", 9, 0)]
    r = S.tespit(fd, "PL", "2026-10-01", "2026-10-02")
    assert len(r) == 1 and {"favori_yenilgisi", "favori_agir_yenilgisi", "devre_donusu"} <= set(r[0]["turler"])
    assert r[0]["mac_oncesi_taban"]["ev"]["oynanan"] == 6          # 01.10 maçı ve sonrası tabana girmez
    assert r[0]["mac_oncesi_taban"]["favori_ppg_ile"] == "ev"


def test_golsuzluk_patlama_ikinci_yari_model_xg():
    fd = _lig() + [_m("2026-10-01", "A", "B", 0, 0), _m("2026-10-02", "X1", "Y1", 4, 3, (0, 0))]
    r = {x["karsilasma"]: x for x in S.tespit(
        fd, "PL", "2026-10-01", "2026-10-03",
        couk={("2026-10-02", "X1", "Y1"): {"ev_xg": 0.5, "dep_xg": 2.0, "ev_korner": 2, "dep_korner": 1, "ev_sari": 5,
                                           "dep_sari": 4, "ev_kirmizi": 0, "dep_kirmizi": 0}},
        donmus={("2026-10-01", "A", "B"): [{"olay": "skor_0_0", "p": 0.03, "y": 1}, {"olay": "x", "p": 0.1, "y": 0}]})}
    assert "beklenmedik_golsuzluk" in r["A - B"]["turler"] and r["A - B"]["model"] == [{"olay": "skor_0_0", "p": 0.03, "y": 1}]
    assert {"gol_patlamasi", "ikinci_yari_patlamasi", "xg_sonuc_ayrismasi", "olagan_disi_korner", "olagan_disi_kart"} \
        <= set(r["X1 - Y1"]["turler"])


BAS = "2026-11-28T14:30:00+00:00"
SIMDI = datetime(2026, 11, 30, tzinfo=timezone.utc)


def _girdi(**kw):
    g = {"karsilasma": "A - B", "baslama_utc": BAS, "skor": [0, 0], "turler": ["beklenmedik_golsuzluk"],
         "kanitlar": [{"id": "k1", "tur": "sakatlik", "zaman": "mac_oncesi", "yayin_utc": "2026-11-27T10:00:00+00:00",
                       "ozet": "forvet yok", "kaynak": "kulüp", "seviye": "tam_sayfa"},
                      {"id": "k2", "tur": "haber", "zaman": "mac_oncesi", "yayin_utc": "2026-11-28T20:00:00+00:00",
                       "ozet": "maç sonrası yazı", "kaynak": "gazete", "seviye": "ozet"},
                      {"id": "k3", "tur": "kirmizi_kart", "zaman": "mac_ici", "ozet": "60' kırmızı", "kaynak": "lig",
                       "seviye": "ozet"}],
         "aciklamalar": [{"hipotez": "forvet eksikliği", "mekanizma": "kadro_eksigi_kilit", "destekleyen": ["k1"],
                          "karsit": ["k2"], "guven": "orta"},
                         {"hipotez": "kırmızı kart", "mekanizma": "erken_kirmizi_kart", "destekleyen": ["k3"],
                          "karsit": [], "karsit_arama_notu": "aranmadı değil: maç raporunda erken pozisyon yok", "guven": "orta"}],
         "model_hatasi": {"sinif": "model_yok", "gerekce": "donmuş tahmin yok"}}
    g.update(kw)
    return g


def test_zaman_denetimi_ve_onceden_bilinebilir():
    k = S.kayit_dogrula(_girdi(), SIMDI)
    z = {x["id"]: x["zaman"] for x in k["kanitlar"]}
    assert z == {"k1": "mac_oncesi", "k2": "mac_sonrasi", "k3": "mac_ici"}       # sonradan yayımlanan düşürüldü
    assert k["ozet"]["onceden_bilinebilir_aciklama"] == ["forvet eksikliği"]
    assert k["ozet"]["yalnizca_mac_ici_ya_da_sonrasi"] == ["kırmızı kart"]
    assert next(a for a in k["aciklamalar"] if a["hipotez"] == "kırmızı kart")["guven"] == "zayif"   # yalnızca özet


@pytest.mark.parametrize("bozuk,mesaj", [
    (lambda g: g["aciklamalar"].pop(), "en az iki"),
    (lambda g: g["aciklamalar"][0].update(guven="yuksek"), "güven"),
    (lambda g: g["aciklamalar"][1].pop("karsit_arama_notu"), "karşıt"),
    (lambda g: g["kanitlar"][2].update(zaman="mac_oncesi", yayin_utc="2026-11-27T00:00:00+00:00"), "bilinemez"),
    (lambda g: g["model_hatasi"].update(sinif="kalibrasyon"), "donmuş"),
    (lambda g: g.update(baslama_utc="2026-12-05T00:00:00+00:00"), "başlamamış"),
])
def test_kayit_kurallari(bozuk, mesaj):
    g = _girdi()
    bozuk(g)
    with pytest.raises(S.KayitHatasi, match=mesaj):
        S.kayit_dogrula(g, SIMDI)


def test_kaydet_degismez_ve_hafiza(tmp_path):
    d = tmp_path / "dizin.jsonl"
    r = S.kaydet(_girdi(), kok=tmp_path, dizin=d, simdi=SIMDI)
    with pytest.raises(FileExistsError):
        S.kaydet(_girdi(), kok=tmp_path, dizin=d, simdi=SIMDI)
    o = S.mekanizma_ozeti(d, kok=tmp_path)
    assert o["inceleme"] == 1 and o["mekanizmalar"]["kadro_eksigi_kilit"] == {
        "n": 1, "onceden_bilinebilir_n": 1, "aciklama": "kilit oyuncu(lar) eksik", "durum": "gozlem"}
    assert o["mekanizmalar"]["erken_kirmizi_kart"]["onceden_bilinebilir_n"] == 0       # mekanizma bazında
    r["yol"].write_bytes(r["yol"].read_bytes() + b" ")                                  # bozulmuş kayıt sayılmaz
    assert S.mekanizma_ozeti(d, kok=tmp_path)["butunluk_hatasi"] == [r["yol"].name]
    assert r["sha256"]


def test_on_sinyaller_ve_ileriye_donuk_test():
    kr = {"fikstur": {"deger": {"ev": {"gun": 3.0}, "dep": {"gun": 7.0}}},
          "karsit_sinyal_bayraklari": {"deger": {"bayraklar": [{"taraf": "dep", "bayrak": "sira_xg_ile_desteklenmiyor",
                                                                "sira": 2, "xg_lehine": "3/10"}]}}}
    s = S.on_sinyaller(kr)
    assert set(s["deger"]["gorunen"]) == {"rotasyon_yorgunluk", "favori_xg_desteksiz"}
    assert len(s["deger"]["sorular"]) == len(S.ON_SINYAL)
    kayit = {"olusturma_utc": "2026-11-30T10:00:00+00:00", "maclar": [
        {"kod": 1, "baslama_tr": "2026-11-30T21:00:00+03:00", "kriterler": {"surpriz_sinyalleri": s}},
        {"kod": 2, "baslama_tr": "2026-11-30T12:00:00+03:00", "kriterler": {"surpriz_sinyalleri": s}}]}   # başlamış
    t = S.hipotez_testi([kayit], {1: {"favori_kaybetti": True}, 2: {"favori_kaybetti": True}})
    assert t["sinyaller"]["rotasyon_yorgunluk"] == {"n": 1, "favori_kaybetti": 1, "maclar": [1]}


def test_skor_esigi_ve_kalibrasyon():
    assert S._esik({"olay": "skor_1_1"}) == 0.04 and S._esik({"olay": "AU0.5_alt"}) == 0.20
    d = {("t", "a", "b"): [{"olay": "x", "p": 0.1, "y": 1}] + [{"olay": f"y{i}", "p": 0.1, "y": 0} for i in range(39)]}
    k = S.dusuk_olasilik_kalibrasyonu(d)
    assert k["olay"] == 40 and k["beklenen"] == 4.0 and k["gozlenen"] == 1 and "uyumlu" in k["yorum"]
