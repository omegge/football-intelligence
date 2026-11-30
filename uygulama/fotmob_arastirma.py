"""V1 — FotMob ile maç bazında veri kapsamı (30.11.2026).

- `lig_eslemeleri(gun)`: bültendeki her Nesine ligini aday FotMob lig sayfalarına AYNI DAKİKA + İKİ TAKIM ADI
  hizalamasıyla eşler. Kanıt `veri/fotmob_ligleri.json`'a yazılır (yalnızca istatistik/kanıt kaynağı içindir;
  model dondurması için lig/takım eşlemesi ayrı ve kullanıcı onaylıdır — bu dosya model kapısını AÇMAZ).
- `mac_verisi(kod, n)`: Nesine maçını FotMob fikstürüne hizalar, iki takımın son `n` biten lig maçının maç sayfasını
  okur ve maç bazında olay sayıları üretir (devre, KG, Ü2.5, xG, korner, kart). Değiştirilemez kayıt (SHA-256):
  `output/arastirma/veri/fotmob_<kod>_<utc>.json`. Olay sayıları olasılık DEĞİLDİR; ortalamalar yalnızca bağlamdır.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from fi import devre_profili as DP
from fi.girdi import oransiz_mi
from fi.kaynaklar import fotmob as F

from . import veri as V

LIG_DOSYASI = V.KOK / "veri" / "fotmob_ligleri.json"
VERI_KOK = V.OUTPUT / "arastirma" / "veri"
# Aday FotMob lig kimlikleri: yanlış kimlik yalnızca hizalama yapamaz (zarar vermez); doğrusu kanıtla seçilir.
ADAY_LIGLER = [46, 59, 61, 189, 196, 63, 87, 55, 47, 48, 54, 146, 53, 57, 86, 140, 441, 67, 64, 40, 38, 69, 135,
               182, 122, 252, 230, 112, 268, 223, 130, 536, 108, 109, 110, 117, 118, 127, 113, 116, 167, 171, 173,
               9080, 8814, 9227, 9137,
               # 30.11 genişletme (tahmini kimlikler; yalnızca hizalama tutarsa eşlenir)
               270, 197, 185, 338, 530, 273, 246, 274, 516, 9478, 9469, 9095, 9100, 9219, 9128, 9146, 9051, 9150,
               9136, 9900, 10178, 9113, 9116, 519, 533, 535, 9081, 9112]
KORNER_CIZGI = (8.5, 9.5, 10.5)
KART_CIZGI = (3.5, 4.5, 5.5)


def istemci() -> F.FotmobIstemcisi:
    return F.FotmobIstemcisi(onbellek=V.OUTPUT / "onbellek" / "fotmob")


def _utc(m: dict) -> str:
    return datetime.fromisoformat(m["baslama_tr"]).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M")


def _lig_dosyasi() -> dict:
    return json.loads(LIG_DOSYASI.read_text(encoding="utf-8")) if LIG_DOSYASI.exists() else {"aciklama":
        "Nesine lig adı → FotMob lig kimliği. Kanıt: aynı dakika + iki takım adı hizalaması (fotmob_arastirma). "
        "Yalnızca istatistik kaynağıdır; model dondurma kapısını açmaz.", "ligler": {}}


def lig_eslemeleri(gun: str, klasor: Path, ist: F.FotmobIstemcisi | None = None, adaylar=None) -> dict:
    """Bültendeki Türkiye dışı liglerin FotMob karşılıkları (zaten eşlenmiş olanlar yeniden aranmaz)."""
    ist = ist or istemci()
    kayit = _lig_dosyasi()
    maclar = [m for m in V.gunun_maclari(klasor, gun) if (m.get("lig_ulke") or "").upper() != "TR"]
    nes_ligler: dict = {}
    for m in maclar:
        nes_ligler.setdefault(m["lig"], []).append(m)
    eksik = {l: ms for l, ms in nes_ligler.items() if l not in kayit["ligler"]}
    sonuc = {"denenen_lig": 0, "yeni": [], "eslesmeyen": [], "hata": []}
    if not eksik:
        return {**sonuc, "eslesmeyen": [], "toplam_esli": len(kayit["ligler"])}
    for lid in adaylar or ADAY_LIGLER:
        if not eksik:
            break
        try:
            pp = ist.sayfa(f"/leagues/{lid}/fixtures/x")
        except F.KaynakKapali:
            raise
        except F.ErisimEngeli as e:
            sonuc["hata"].append(str(e)[:120])
            break
        except F.FotmobHatasi as e:
            sonuc["hata"].append(f"{lid}: {str(e)[:80]}")
            continue
        sonuc["denenen_lig"] += 1
        fk = F.lig_fiksturu(pp)
        for lig, ms in list(eksik.items()):
            hiz = [(m, F.fikstur_hizala(fk["maclar"], _utc(m), m["ev"], m["deplasman"])) for m in ms]
            iyi = [(m, h) for m, h in hiz if h["durum"] == "hizali"]
            if iyi and len(iyi) >= min(2, len(ms)):
                kayit["ligler"][lig] = {"fotmob_id": lid, "fotmob_ad": fk["lig"]["ad"], "ulke": fk["lig"]["ulke"],
                                        "kanit": [{"nesine": m["karsilasma"], "fotmob": f"{h['mac']['ev']} - {h['mac']['dep']}",
                                                   "fotmob_mac_id": h["mac"]["id"], **h["kanit"]} for m, h in iyi[:3]],
                                        "hizali": len(iyi), "nesine_mac": len(ms),
                                        "tarih": datetime.now(timezone.utc).isoformat(timespec="seconds")}
                sonuc["yeni"].append(lig)
                del eksik[lig]
    sonuc["eslesmeyen"] = sorted(eksik)
    LIG_DOSYASI.write_text(json.dumps(kayit, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    sonuc["toplam_esli"] = len(kayit["ligler"])
    return sonuc


def _sayimlar(satirlar: list[dict], takim_id: str) -> dict:
    """Takımın bakış açısından maç bazında olay sayıları (olasılık değil)."""
    c = {"n": 0, "xg_n": 0, "xg_lehine": 0, "xg_gol_ustu": 0, "korner_n": 0, "kart_n": 0}
    for k in KORNER_CIZGI:
        c[f"korner_toplam_ust_{k}"] = 0
    for k in KART_CIZGI:
        c[f"kart_toplam_ust_{k}"] = 0
    c["korner_iy_ust_4.5"] = 0
    c["korner_iy_n"] = 0
    for d in satirlar:
        ev = d["ev_id"] == takim_id
        c["n"] += 1
        t = d["istatistik"]["tum"]
        xg = t.get("expected_goals")
        if xg and None not in xg:
            c["xg_n"] += 1
            kendi, rakip = (xg[0], xg[1]) if ev else (xg[1], xg[0])
            c["xg_lehine"] += kendi > rakip
            gol = d["skor"][0] if ev else d["skor"][1]
            c["xg_gol_ustu"] += gol > kendi
        ko = t.get("corners")
        if ko and None not in ko:
            c["korner_n"] += 1
            for k in KORNER_CIZGI:
                c[f"korner_toplam_ust_{k}"] += sum(ko) > k
            kiy = d["istatistik"]["iy"].get("corners")
            if kiy and None not in kiy:
                c["korner_iy_n"] += 1
                c["korner_iy_ust_4.5"] += sum(kiy) > 4.5
        ka = t.get("yellow_cards")
        kr = t.get("red_cards") or [0, 0]
        if ka and None not in ka:
            c["kart_n"] += 1
            top = sum(ka) + sum(x or 0 for x in kr)
            for k in KART_CIZGI:
                c[f"kart_toplam_ust_{k}"] += top > k
    return c


def mac_verisi(kod: int, n: int = 10, ist: F.FotmobIstemcisi | None = None, simdi: datetime | None = None) -> dict:
    ist = ist or istemci()
    simdi = simdi or datetime.now(timezone.utc)
    m, _ = V.mac_bul(kod)
    if not m:
        raise F.FotmobHatasi(f"{kod} bültenlerde yok")
    lig = _lig_dosyasi()["ligler"].get(m["lig"])
    if not lig:
        return {"durum": "veri_yok", "neden": f"'{m['lig']}' için FotMob lig eşlemesi yok (`fotmob-lig`)"}
    fk = F.lig_fiksturu(ist.sayfa(f"/leagues/{lig['fotmob_id']}/fixtures/x"))
    h = F.fikstur_hizala(fk["maclar"], _utc(m), m["ev"], m["deplasman"])
    if h["durum"] != "hizali":
        return {"durum": "veri_yok", "neden": f"maç FotMob fikstürüne hizalanamadı ({h['durum']})", "hizalama": h}
    hm = h["mac"]
    once = datetime.fromisoformat(m["baslama_tr"]).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M")
    takimlar = {"ev": (hm["ev"], hm["ev_id"]), "dep": (hm["dep"], hm["dep_id"])}
    detay, okunamayan = {}, []
    for taraf, (ad, tid) in takimlar.items():
        for x in F.takim_son_maclari(fk["maclar"], tid, once, n):
            if x["id"] in detay:
                continue
            try:
                d = F.mac_detayi(ist.sayfa(F.mac_yolu(x["id"]), taze_saat=24 * 365), beklenen_id=x["id"])
                if d.get("skor") and x.get("skor") and tuple(d["skor"]) != tuple(x["skor"]):
                    raise F.FotmobHatasi(f"skor uyuşmazlığı: fikstür {x['skor']} / sayfa {d['skor']}")
                detay[x["id"]] = d
            except F.ErisimEngeli:
                raise
            except F.FotmobHatasi as e:
                okunamayan.append({"id": x["id"], "hata": str(e)[:80]})
    try:
        bu_mac = F.mac_detayi(ist.sayfa(F.mac_yolu(hm["id"]), taze_saat=1), beklenen_id=hm["id"])
    except F.FotmobHatasi as e:
        bu_mac = {"hata": str(e)[:80]}
    rapor = {"kod": kod, "karsilasma": m["karsilasma"], "lig": m["lig"], "baslama_tr": m["baslama_tr"],
             "kaynak": "FotMob herkese açık maç sayfaları (__NEXT_DATA__)", "olusturma_utc":
                 simdi.isoformat(timespec="seconds"), "hizalama": {"fotmob_mac_id": hm["id"], **h["kanit"]},
             "lig_eslemesi": {"fotmob_id": lig["fotmob_id"], "fotmob_ad": lig["fotmob_ad"]}, "n_istenen": n,
             "okunamayan": okunamayan, "takimlar": {}, "bu_mac_kadro": (bu_mac.get("kadro") if "hata" not in bu_mac else bu_mac),
             "not": "olay sayıları (sayi/n) olasılık değildir; xG/korner co.uk ile aynı sağlayıcıdan olabilir (tek zincir)"}
    for taraf, (ad, tid) in takimlar.items():
        ms = [d for d in detay.values() if tid in (d["ev_id"], d["dep_id"]) and d.get("skor")]
        ms.sort(key=lambda d: d["utc"])
        fd = [r for r in (F.fd_bicimi(d) for d in ms) if r]
        saha = "ev" if taraf == "ev" else "dep"
        yer = [d for d in ms if (d["ev_id"] == tid) == (taraf == "ev")]
        rapor["takimlar"][taraf] = {
            "ad": ad, "fotmob_id": tid, "mac": len(ms),
            "devre_tumu": DP.profil(fd, ad, None, n)["sayilar"], "devre_saha": DP.profil(fd, ad, saha, n)["sayilar"],
            "n_saha": len(yer), "veri_tumu": _sayimlar(ms, tid), "veri_saha": _sayimlar(yer, tid),
            "maclar": [{"utc": d["utc"], "saha": "E" if d["ev_id"] == tid else "D",
                        "rakip": d["dep"] if d["ev_id"] == tid else d["ev"], "skor": d["skor"], "iy": d["iy_skor"],
                        "xg": d["istatistik"]["tum"].get("expected_goals"), "korner": d["istatistik"]["tum"].get("corners"),
                        "sari": d["istatistik"]["tum"].get("yellow_cards")} for d in ms]}
    oransiz_mi(rapor, "fotmob_rapor")
    VERI_KOK.mkdir(parents=True, exist_ok=True)
    govde = json.dumps(rapor, ensure_ascii=False, sort_keys=True, indent=1).encode("utf-8")
    oz = hashlib.sha256(govde).hexdigest()
    yol = VERI_KOK / f"fotmob_{kod}_{simdi:%Y%m%dT%H%M%SZ}.json"
    with open(yol, "xb") as f:
        f.write(govde)
    with open(yol.with_suffix(".sha256"), "x", encoding="utf-8") as f:
        f.write(f"{oz}  {yol.name}\n")
    return {"durum": "var", "yol": yol, "sha256": oz, "rapor": rapor, "ag_istegi": ist.ag_istegi}
