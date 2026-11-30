"""Beklenmedik sonuç incelemesi (maç SONRASI araştırma bileşeni, 30.11.2026).

Amaç: modelin ya da maç öncesi verinin açıklamakta zorlandığı sonuçları sistematik bulmak, nedenlerini bütünleşik
araştırmak ve "maç öncesi bilinebilir miydi?" sorusunu zaman damgasıyla yanıtlamak. Bileşenler:

1. `tespit`  — bitmiş maçlarda beklenmedik olay adayları. Maç öncesi taban YALNIZCA başlama anından önceki veriden
   (football-data.org tablosu `once=başlama`); oran kullanılmaz (MK-1). Donmuş tahmin varsa modelin gerçekleşen olaya
   verdiği olasılık eklenir (donmuş dosyaya dokunulmaz; yalnızca okunur).
2. `kayit_dogrula` / `kaydet` — inceleme kaydı: kanıtların zaman sınıfı (mac_oncesi / mac_ici / mac_sonrasi) yayın
   zamanıyla DENETLENİR (başlamadan sonra yayımlanan "maç öncesi" kanıt otomatik `mac_sonrasi`'na düşer); en az iki
   açıklama, her biri için karşıt kanıt alanı; güven yalnızca 'zayif' / 'orta' (kesin nedensellik yok); model hata
   sınıfı ayrı (düşük olasılık ≠ model hatası). Değiştirilemez dosya + SHA-256 + hafıza dizini satırı.
3. `mekanizma_ozeti` — tekrarlanan mekanizmalar hafızada sayılır; n küçükken "gözlem", asla "kural".
4. `on_sinyaller` — mekanizmaların MAÇ ÖNCESİ kontrol edilebilir sinyalleri, yeni maçlar için araştırma soruları
   (puan değil); `hipotez_testi` bu sinyallerin yalnızca maçtan ÖNCE yazılmış kriter kayıtlarındaki görünümlerini
   sonuçlarla karşılaştırır (ileriye dönük test; geçmişe dönük uydurma yok).
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fi import devre_profili as DP
from fi.girdi import oransiz_mi

from . import veri as V

SURUM = "surpriz_inceleme_v1"
KOK = V.OUTPUT / "arastirma" / "surpriz"
DIZIN = V.OUTPUT / "hafiza" / "surpriz_mekanizmalari.jsonl"

# ------------------------------------------------------------------------------------------------ tespit ölçütleri
# Geçici, doğrulanmamış eşikler (yalnızca aday üretir; kararı değiştirmez).
ESIK = {"min_mac": 5, "ppg_farki": 0.8, "gol_patlamasi": 6, "golsuz_ort_toplam": 3.0, "model_p": 0.20, "model_p_skor": 0.04,
        "xg_ters_fark": 1.0, "korner_ust": 16, "korner_alt": 4, "kart_ust": 9}
TURLER = {
    "favori_yenilgisi": "maç öncesi puan/maç farkı ≥0.8 olan taraf kaybetti",
    "favori_agir_yenilgisi": "favori ≥2 farkla kaybetti",
    "gol_patlamasi": "toplam gol ≥6",
    "beklenmedik_golsuzluk": "0-0; iki takımın maç öncesi maç başı toplam gol ortalaması ≥3.0",
    "devre_donusu": "İY önde olan taraf kaybetti",
    "ikinci_yari_patlamasi": "İY 0-0 ve 2Y ≥4 gol",
    "xg_sonuc_ayrismasi": "kazanan tarafın xG'si kaybedeninkinden ≥1.0 düşük (co.uk)",
    "olagan_disi_korner": "toplam korner ≥16 ya da ≤4 (co.uk)",
    "olagan_disi_kart": "toplam sarı+kırmızı ≥9 (co.uk)",
    "model_dusuk_olasilik": "donmuş tahminde p<0.20 olan olay gerçekleşti (kesin skor marketlerinde p<0.04)",
}

# ------------------------------------------------------------------------------------------------ kayıt sözlüğü
KANIT_TURLERI = {"taktik", "ilk11", "sakatlik", "ceza", "kirmizi_kart", "penalti", "hoca_karari", "hoca_degisimi",
                 "oyuncu_performansi", "yorgunluk_fikstur", "motivasyon", "kirilma_ani", "hakem_var", "hava_zemin",
                 "istatistik", "model", "haber", "diger"}
ZAMANLAR = {"mac_oncesi", "mac_ici", "mac_sonrasi"}
GUVEN = {"zayif", "orta"}                                     # 'yüksek'/'kesin' bilinçli olarak yok
MODEL_HATA = {"model_yok", "eksik_veri", "kalibrasyon", "oyun_tarzi_degisimi", "kadro_bilgisi_modelde_yok",
              "dogal_belirsizlik", "belirlenemedi"}
MEKANIZMALAR = {
    "kadro_eksigi_kilit": ("kilit oyuncu(lar) eksik", "kadro/sakatlık/ceza haberi; resmî ilk 11"),
    "rotasyon_yorgunluk": ("rotasyon ya da yoğun fikstür", "son maçtan bu yana gün; Avrupa kupası; ilk 11"),
    "hoca_etkisi": ("yeni hoca etkisi / hoca kararı", "hoca değişimi tarihi; ilk maç(lar)"),
    "taktik_uyumsuzluk": ("taktik eşleşme sorunu (ör. pres–oyun kurma)", "dizilişler, son maçların oyun planı"),
    "erken_kirmizi_kart": ("erken kırmızı kart", "maç içi olay — önceden bilinemez"),
    "penalti_var": ("penaltı / VAR kırılması", "maç içi olay — önceden bilinemez"),
    "bitiricilik_varyansi": ("bitiricilik/şans: xG ile sonuç ayrışması", "son maçlarda gol–xG sapması (karşıt bayrak)"),
    "motivasyon_asimetrisi": ("motivasyon farkı", "lig konumu, kupa önceliği, derbi, düşme hattı"),
    "favori_xg_desteksiz": ("favorinin üstünlüğü xG ile desteklenmiyordu", "karşıt sinyal bayrağı sira_xg_ile_desteklenmiyor"),
    "oyun_durumu_degisimi": ("erken gol sonrası oyun durumu", "maç içi olay — önceden bilinemez"),
    "dogal_varyans": ("açıklayıcı neden bulunamadı / futbolun doğal belirsizliği", "—"),
}
ON_SINYAL = {"kadro_eksigi_kilit", "rotasyon_yorgunluk", "hoca_etkisi", "taktik_uyumsuzluk", "bitiricilik_varyansi",
             "motivasyon_asimetrisi", "favori_xg_desteksiz"}       # maç öncesi kontrol edilebilir olanlar
GOZLEM_ESIGI = 10                                                 # bu sayının altında yalnızca "gözlem"


def _esik(p: dict) -> float:
    """Kesin skor olaylarının olasılığı doğası gereği düşüktür → ayrı, daha sıkı eşik."""
    return ESIK["model_p_skor"] if str(p.get("olay", "")).startswith("skor_") else ESIK["model_p"]


def dusuk_olasilik_kalibrasyonu(donmus: dict, esik: float = 0.20) -> dict:
    """Düşük olasılıklı olayların toplu denetimi: beklenen gerçekleşme Σp ile gözlenen Σy. Gözlenen ≈ beklenen ise
    tek tek gerçekleşmeler doğal belirsizlikle uyumludur (model hatası kanıtı değildir); belirgin fazlalık kalibrasyon
    sorununa işaret EDEBİLİR (küçük örneklemde kesin değildir)."""
    p = [x for v in donmus.values() for x in v if x["p"] < esik]
    bek, goz = round(sum(x["p"] for x in p), 2), int(sum(x["y"] for x in p))
    sd = round(sum(x["p"] * (1 - x["p"]) for x in p) ** 0.5, 2)
    return {"olay": len(p), "beklenen": bek, "gozlenen": goz, "standart_sapma": sd,
            "z": round((goz - bek) / sd, 2) if sd else None,
            "yorum": ("örneklem küçük (<30)" if len(p) < 30 else
                      "gözlenen beklenenin ±2 sd içinde: doğal belirsizlikle uyumlu" if sd and abs(goz - bek) <= 2 * sd
                      else "gözlenen beklenenden belirgin farklı: kalibrasyon incelenmeli"),
            "not": "olaylar aynı maçlarda ilişkilidir (bağımsız değil); z yalnızca kaba göstergedir"}


def _ppg(r: dict | None) -> float | None:
    return round(r["puan"] / r["oynanan"], 2) if r and r["oynanan"] else None


def _gol_ort(r: dict | None) -> float | None:
    return round((r["atilan"] + r["yenilen"]) / r["oynanan"], 2) if r and r["oynanan"] else None


def tespit(fd: list[dict], yarisma: str, baslangic: str, bitis: str, couk: dict | None = None,
           donmus: dict | None = None) -> list[dict]:
    """[baslangic, bitis) aralığında bitmiş lig maçlarında beklenmedik olay adayları.
    couk: {(tarih, fd_ev, fd_dep): co.uk satırı}; donmus: {(tarih, fd_ev, fd_dep): [{"market","p","y"}]}."""
    out = []
    for m in fd:
        if (m.get("durum") != "FINISHED" or m.get("yarisma") != yarisma or not (baslangic <= m["utc_baslama"] < bitis)
                or m.get("normal_sure_ev") is None):
            continue
        tb = DP.tablo(fd, yarisma=yarisma, once=m["utc_baslama"])            # yalnızca başlamadan önceki maçlar
        e, d = tb.get(m["ev"]), tb.get(m["dep"])
        x, y = m["normal_sure_ev"], m["normal_sure_dep"]
        on = {"ev": {**(e or {}), "ppg": _ppg(e), "mac_basi_toplam_gol": _gol_ort(e)},
              "dep": {**(d or {}), "ppg": _ppg(d), "mac_basi_toplam_gol": _gol_ort(d)},
              "bilgi_zamani": f"football-data.org tablosu, yalnızca {m['utc_baslama']} öncesi maçlar"}
        turler = []
        if e and d and min(e["oynanan"], d["oynanan"]) >= ESIK["min_mac"]:
            fark = (on["ev"]["ppg"] or 0) - (on["dep"]["ppg"] or 0)
            if abs(fark) >= ESIK["ppg_farki"]:
                fav = "ev" if fark > 0 else "dep"
                fav_gol, rak_gol = (x, y) if fav == "ev" else (y, x)
                if fav_gol < rak_gol:
                    turler.append("favori_yenilgisi")
                    if rak_gol - fav_gol >= 2:
                        turler.append("favori_agir_yenilgisi")
                on["favori_ppg_ile"] = fav
            if x == 0 and y == 0 and ((on["ev"]["mac_basi_toplam_gol"] or 0) + (on["dep"]["mac_basi_toplam_gol"] or 0)) / 2 \
                    >= ESIK["golsuz_ort_toplam"]:
                turler.append("beklenmedik_golsuzluk")
        if x + y >= ESIK["gol_patlamasi"]:
            turler.append("gol_patlamasi")
        iy = (m.get("iy_ev"), m.get("iy_dep"))
        if None not in iy:
            if (iy[0] > iy[1] and x < y) or (iy[1] > iy[0] and y < x):
                turler.append("devre_donusu")
            if iy == (0, 0) and x + y >= 4:
                turler.append("ikinci_yari_patlamasi")
        anahtar = (m["utc_baslama"][:10], m["ev"], m["dep"])
        mac_ici = {"skor": [x, y], "iy": list(iy)}
        c = (couk or {}).get(anahtar)
        if c:
            mac_ici.update({k: c.get(k) for k in ("ev_xg", "dep_xg", "ev_korner", "dep_korner", "ev_sari", "dep_sari",
                                                  "ev_kirmizi", "dep_kirmizi", "ev_sut", "dep_sut")})
            if c.get("ev_xg") is not None and x != y:
                kx, lx = (c["ev_xg"], c["dep_xg"]) if x > y else (c["dep_xg"], c["ev_xg"])
                if lx - kx >= ESIK["xg_ters_fark"]:
                    turler.append("xg_sonuc_ayrismasi")
            if c.get("ev_korner") is not None:
                tk = c["ev_korner"] + c["dep_korner"]
                if tk >= ESIK["korner_ust"] or tk <= ESIK["korner_alt"]:
                    turler.append("olagan_disi_korner")
            if c.get("ev_sari") is not None:
                if c["ev_sari"] + c["dep_sari"] + (c.get("ev_kirmizi") or 0) + (c.get("dep_kirmizi") or 0) >= ESIK["kart_ust"]:
                    turler.append("olagan_disi_kart")
        mdl = [p for p in (donmus or {}).get(anahtar, []) if p["y"] == 1 and p["p"] < _esik(p)]
        if mdl:
            turler.append("model_dusuk_olasilik")
        if turler:
            out.append({"fd_mac_id": m.get("kaynak_id"), "yarisma": yarisma, "utc_baslama": m["utc_baslama"],
                        "karsilasma": f"{m['ev']} - {m['dep']}", "turler": turler, "mac_oncesi_taban": on,
                        "mac_ici_olgular": mac_ici, "model": mdl or None,
                        "not": "aday; olasılık değil; maç öncesi taban yalnızca başlamadan önceki veriden"})
    return out


# ------------------------------------------------------------------------------------------------ inceleme kaydı
class KayitHatasi(ValueError):
    pass


def kayit_dogrula(g: dict, simdi: datetime | None = None) -> dict:
    """Girdi doğrulaması + zaman sınıfı denetimi. Dönüş: düzeltilmiş kayıt (uyarılarla). Hata: KayitHatasi."""
    simdi = simdi or datetime.now(timezone.utc)
    zorunlu = ("karsilasma", "baslama_utc", "skor", "turler", "kanitlar", "aciklamalar", "model_hatasi")
    eksik = [k for k in zorunlu if k not in g]
    if eksik:
        raise KayitHatasi(f"eksik alan: {eksik}")
    bas = datetime.fromisoformat(g["baslama_utc"])
    if bas > simdi:
        raise KayitHatasi("maç henüz başlamamış: maç sonrası inceleme yazılamaz")
    uyarilar, kanit = [], {}
    for k in g["kanitlar"]:
        for a in ("id", "tur", "zaman", "ozet", "kaynak", "seviye"):
            if a not in k:
                raise KayitHatasi(f"kanıt {k.get('id')}: '{a}' eksik")
        if k["tur"] not in KANIT_TURLERI or k["zaman"] not in ZAMANLAR or k["seviye"] not in ("tam_sayfa", "ozet"):
            raise KayitHatasi(f"kanıt {k['id']}: geçersiz tür/zaman/seviye")
        k = dict(k)
        if k["zaman"] == "mac_oncesi":
            y = k.get("yayin_utc")
            if not y:
                k["zaman"], k["zaman_notu"] = "mac_sonrasi", "yayın zamanı yok → maç öncesi bilindiği kanıtlanamaz"
                uyarilar.append(f"{k['id']}: yayın zamanı yok, mac_sonrasi'na düşürüldü")
            elif datetime.fromisoformat(y) >= bas:
                k["zaman"], k["zaman_notu"] = "mac_sonrasi", f"yayın {y} ≥ başlama → maç öncesi bilgi değil"
                uyarilar.append(f"{k['id']}: başlamadan sonra yayımlanmış, mac_sonrasi'na düşürüldü")
        if k["tur"] in ("kirmizi_kart", "penalti", "kirilma_ani", "hakem_var") and k["zaman"] == "mac_oncesi":
            raise KayitHatasi(f"kanıt {k['id']}: {k['tur']} maç öncesi bilinemez")
        kanit[k["id"]] = k
    if len(g["aciklamalar"]) < 2:
        raise KayitHatasi("en az iki olası açıklama gerekli (alternatif açıklama zorunlu)")
    acik = []
    for a in g["aciklamalar"]:
        for f in ("hipotez", "mekanizma", "destekleyen", "karsit", "guven"):
            if f not in a:
                raise KayitHatasi(f"açıklama '{a.get('hipotez')}': '{f}' eksik")
        if a["mekanizma"] not in MEKANIZMALAR:
            raise KayitHatasi(f"bilinmeyen mekanizma: {a['mekanizma']}")
        if a["guven"] not in GUVEN:
            raise KayitHatasi("güven yalnızca 'zayif' ya da 'orta' (kesin nedensellik çıkarılmaz)")
        bil = [i for i in a["destekleyen"] + a["karsit"] if i not in kanit]
        if bil:
            raise KayitHatasi(f"açıklama kanıt kimliği yok: {bil}")
        a = dict(a)
        a["onceden_bilinebilir"] = any(kanit[i]["zaman"] == "mac_oncesi" for i in a["destekleyen"])
        a["karsit_kanit_arandi"] = bool(a["karsit"]) or bool(a.get("karsit_arama_notu"))
        if not a["karsit_kanit_arandi"]:
            raise KayitHatasi(f"açıklama '{a['hipotez']}': karşıt kanıt ya da karşıt arama notu gerekli")
        if kanit and all(kanit[i]["seviye"] == "ozet" for i in a["destekleyen"]) and a["guven"] == "orta":
            a["guven"], a["guven_notu"] = "zayif", "destekleyen kanıtların hepsi [özet] → güven 'zayif'"
            uyarilar.append(f"'{a['hipotez']}': yalnızca özet kanıt, güven zayıfa düşürüldü")
        acik.append(a)
    mh = g["model_hatasi"]
    if mh.get("sinif") not in MODEL_HATA:
        raise KayitHatasi(f"model_hatasi.sinif: {sorted(MODEL_HATA)}")
    if mh["sinif"] != "model_yok" and not g.get("donmus_tahmin_sha256"):
        raise KayitHatasi("model hata sınıfı yalnızca donmuş tahmini olan maçta; yoksa 'model_yok'")
    return {**g, "kanitlar": list(kanit.values()), "aciklamalar": acik, "uyarilar": uyarilar,
            "ozet": {"onceden_bilinebilir_aciklama": [a["hipotez"] for a in acik if a["onceden_bilinebilir"]],
                     "yalnizca_mac_ici_ya_da_sonrasi": [a["hipotez"] for a in acik if not a["onceden_bilinebilir"]],
                     "mekanizmalar": sorted({a["mekanizma"] for a in acik})}}


def kaydet(g: dict, kok: Path | None = None, dizin: Path | None = None, simdi: datetime | None = None) -> dict:
    simdi = simdi or datetime.now(timezone.utc)
    k = kayit_dogrula(g, simdi)
    k = {"surum": SURUM, "kayit_utc": simdi.isoformat(timespec="seconds"), **k}
    oransiz_mi(k, "surpriz_inceleme")
    b = json.dumps(k, ensure_ascii=False, sort_keys=True, indent=1).encode()
    kok = Path(kok) if kok else KOK
    kok.mkdir(parents=True, exist_ok=True)
    ad = "".join(ch if ch.isalnum() else "_" for ch in k["karsilasma"])[:40]
    yol = kok / f"inceleme_{k['baslama_utc'][:10]}_{ad}_{simdi:%Y%m%dT%H%M%SZ}.json"
    with open(yol, "xb") as f:
        f.write(b)
    oz = hashlib.sha256(b).hexdigest()
    dizin = Path(dizin) if dizin else DIZIN
    dizin.parent.mkdir(parents=True, exist_ok=True)
    with open(dizin, "a", encoding="utf-8") as f:
        f.write(json.dumps({"dosya": yol.name, "sha256": oz, "karsilasma": k["karsilasma"], "baslama_utc": k["baslama_utc"],
                            "turler": k["turler"], "mekanizmalar": k["ozet"]["mekanizmalar"],
                            "onceden_bilinebilir": k["ozet"]["onceden_bilinebilir_aciklama"],
                            "model_hatasi": k["model_hatasi"]["sinif"]}, ensure_ascii=False) + "\n")
    return {"yol": yol, "sha256": oz, "uyarilar": k["uyarilar"], "ozet": k["ozet"]}


# ------------------------------------------------------------------------------------------------ hafıza ve geri besleme
def mekanizma_ozeti(dizin: Path | None = None, kok: Path | None = None) -> dict:
    """Dizindeki her kaydın TAM dosyasını SHA-256 doğrulamasıyla okur; 'maç öncesi bilinebilir' mekanizma bazında sayılır
    (yalnızca o mekanizmanın açıklaması maç öncesi kanıtla destekleniyorsa)."""
    dizin = Path(dizin) if dizin else DIZIN
    kok = Path(kok) if kok else (dizin.parent.parent / "arastirma" / "surpriz" if dizin != DIZIN else KOK)
    satir = [json.loads(x) for x in dizin.read_text(encoding="utf-8").splitlines() if x.strip()] if dizin.exists() else []
    mek, onc, bozuk, mh = Counter(), Counter(), [], Counter()
    for s_ in satir:
        y = kok / s_["dosya"]
        if not y.exists() or hashlib.sha256(y.read_bytes()).hexdigest() != s_["sha256"]:
            bozuk.append(s_["dosya"])
            continue
        k = json.loads(y.read_text(encoding="utf-8"))
        mh[k["model_hatasi"]["sinif"]] += 1
        for m in {a["mekanizma"] for a in k["aciklamalar"]}:
            mek[m] += 1
            onc[m] += any(a["mekanizma"] == m and a["onceden_bilinebilir"] for a in k["aciklamalar"])
    return {"inceleme": len(satir) - len(bozuk), "butunluk_hatasi": bozuk, "model_hatasi": dict(mh),
            "mekanizmalar": {m: {"n": n, "onceden_bilinebilir_n": onc.get(m, 0), "aciklama": MEKANIZMALAR[m][0],
                                 "durum": "gozlem" if n < GOZLEM_ESIGI else "hipotez_testi_gerekli"}
                             for m, n in mek.most_common()},
            "ilke": f"n<{GOZLEM_ESIGI} yalnızca gözlem; hiçbir sayı genel kural değildir; hipotezler ileriye dönük test edilir"}


def on_sinyaller(kriterler: dict, ozet: dict | None = None) -> dict:
    """Yeni maç için mekanizma kontrol listesi (araştırma soruları; puan değil). Veriden otomatik görünen sinyaller
    işaretlenir; diğerleri 'araştırılmalı' sorusu olarak kalır. ozet: mekanizma_ozeti() (hafızadaki gözlem sayısı)."""
    ozet = ozet or {"mekanizmalar": {}}
    gorunen = {}
    fk = (kriterler.get("fikstur") or {}).get("deger") or {}
    for t, v in fk.items():
        if isinstance(v, dict) and v.get("gun") is not None and v["gun"] < 4:
            gorunen.setdefault("rotasyon_yorgunluk", []).append(f"{t}: son maçtan {v['gun']} gün")
    for b in (((kriterler.get("karsit_sinyal_bayraklari") or {}).get("deger") or {}).get("bayraklar") or []):
        if b["bayrak"] == "sira_xg_ile_desteklenmiyor":
            gorunen.setdefault("favori_xg_desteksiz", []).append(f"{b['taraf']}: sıra {b['sira']}, xG lehine {b['xg_lehine']}")
        if b["bayrak"] == "gol_xg_ustu_sapma":
            gorunen.setdefault("bitiricilik_varyansi", []).append(f"{b['taraf']}: gol>xG {b['gol_xg_ustu']}")
    sorular = [{"mekanizma": m, "soru": MEKANIZMALAR[m][0], "nasil": MEKANIZMALAR[m][1],
                "veride_gorunen": gorunen.get(m), "hafiza_gozlem_n": (ozet["mekanizmalar"].get(m) or {}).get("n", 0)}
               for m in sorted(ON_SINYAL)]
    return {"durum": "var" if gorunen else "yok", "deger": {"gorunen": gorunen, "sorular": sorular},
            "kaynak": "surpriz_inceleme (fikstür + karşıt bayraklar + hafıza)", "not": "araştırma sorusu; puan/olasılık değil"}


def hipotez_testi(aday_kayitlari: list[dict], sonuclar: dict) -> dict:
    """İleriye dönük test: yalnızca maçtan ÖNCE yazılmış kriter kayıtlarındaki görünen sinyaller.
    sonuclar: {nesine_kod: {"skor": [x, y], "favori_kaybetti": bool|None}} (maç sonrası, ayrı kaynaktan)."""
    tablo: dict = {}
    for k in aday_kayitlari:
        olus = datetime.fromisoformat(k["olusturma_utc"])
        for m in k["maclar"]:
            ss = ((m["kriterler"].get("surpriz_sinyalleri") or {}).get("deger") or {}).get("gorunen") or {}
            if datetime.fromisoformat(m["baslama_tr"]) <= olus or m["kod"] not in sonuclar:
                continue                                                 # maç başladıktan sonra yazılmış → sayılmaz
            for mek in ss:
                t = tablo.setdefault(mek, {"n": 0, "favori_kaybetti": 0, "maclar": []})
                if m["kod"] in t["maclar"]:
                    continue
                t["n"] += 1
                t["favori_kaybetti"] += bool(sonuclar[m["kod"]].get("favori_kaybetti"))
                t["maclar"].append(m["kod"])
    return {"sinyaller": tablo, "not": "olay sayısı; kontrol grubu olmadan etki iddiası yok"}


def donmus_olaylari() -> dict:
    """Donmuş + ileri puanlanmış tahminlerden {(utc_tarih, fd_ev, fd_dep): [{market, p, y, dosya, sha256}]} (salt okuma)."""
    out = {}
    for x in V.arsiv():
        pu = (x.get("puan") or {}).get("ayrinti")
        if not pu:
            continue
        d = json.loads((V.TAHMIN / x["dosya"]).read_text(encoding="utf-8"))
        t = d.get("tahmin") or {}
        ev, dep = (t.get("ev_esleme") or {}).get("kaynak_adi"), (t.get("dep_esleme") or {}).get("kaynak_adi")
        g = datetime.fromisoformat(d["baslama_tr"]).astimezone(timezone.utc).date().isoformat()
        out[(g, ev, dep)] = [{"olay": k, "p": round(v["p"], 3), "y": v["y"], "dosya": x["dosya"], "sha256": d.get("sha256")}
                             for k, v in pu.items()]
    return out


def tara(baslangic: str, bitis: str, simdi: datetime | None = None, kok: Path | None = None) -> dict:
    """8 fd ligi (en yeni anlık görüntü) + co.uk maç istatistikleri + donmuş tahminler → aday dosyası (değiştirilemez)."""
    from . import couk_veri as C
    simdi = simdi or datetime.now(timezone.utc)
    sk = V.guncel_klasorleri()
    don = donmus_olaylari()
    adaylar, kaynak = [], {}
    for fdk in C.FD_KOD:
        y = next((k / f"{fdk}.json" for k in sk if (k / f"{fdk}.json").exists()), None)
        if not y:
            continue
        fd = V._json(y)
        cu = {}
        try:
            p = C.lig_paketi(fdk, fd)
            h = p["harita"]["harita"]
            for c in p["veri"]["maclar"]:
                e, d = h.get(c["ev"]), h.get(c["deplasman"])
                if e and d and c.get("tarih"):
                    cu[(c["tarih"], e["fd_adi"], d["fd_adi"])] = c
            kaynak[fdk] = {"fd": y.parent.name, "couk_son_tarih": p["veri"]["son_tarih"]}
        except Exception as e:                                          # noqa: BLE001
            kaynak[fdk] = {"fd": y.parent.name, "couk_hata": type(e).__name__}
        adaylar += tespit(fd, fdk, baslangic, bitis, cu, don)
    govde = {"surum": SURUM, "olusturma_utc": simdi.isoformat(timespec="seconds"), "aralik": [baslangic, bitis],
             "esikler": ESIK, "turler": TURLER, "kaynaklar": kaynak, "aday_sayisi": len(adaylar),
             "tur_sayilari": dict(Counter(t for a in adaylar for t in a["turler"])), "adaylar": adaylar,
             "dusuk_olasilik_kalibrasyonu": dusuk_olasilik_kalibrasyonu(don),
             "ilke": "aday listesi; inceleme ayrı kayıttır; maç öncesi taban başlamadan önceki veriden"}
    oransiz_mi(govde, "surpriz_tara")
    b = json.dumps(govde, ensure_ascii=False, sort_keys=True, indent=1).encode()
    kok = Path(kok) if kok else KOK
    kok.mkdir(parents=True, exist_ok=True)
    yol = kok / f"adaylar_{simdi:%Y%m%dT%H%M%SZ}.json"
    with open(yol, "xb") as f:
        f.write(b)
    return {"yol": yol, "sha256": hashlib.sha256(b).hexdigest(), "govde": govde}
