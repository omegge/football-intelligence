"""Teslim paketi: bitmiş videoları, küçük resimleri, altyazıları ve meta veriyi tek, taşınabilir bir klasörde toplar.

  python3 sistem/arsiv.py paketle u1_tam v3        → out/teslim/u1_tam_v3/ (+ manifest.json, kuyruk.json)
  python3 sistem/arsiv.py dogrula <paket_klasoru>  → her dosyanın SHA-256'sını manifestle karşılaştırır

Paket kendi içinde tutarlıdır: meta yolları paket klasörüne göredir, böylece paket Drive'a ya da başka bir
bilgisayara kopyalandıktan sonra yükleme oradan yapılabilir. Paket herkese açık bir yere (ör. bu herkese açık
GitHub deposu) KONMAZ: bu, videoyu onaysız yayınlamak olur.
"""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, sys, time

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sha256(yol, blok=1 << 20):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(blok), b""): h.update(b)
    return h.hexdigest()


def _kopyala(kaynak, hedef_klasor, alt=""):
    d = os.path.join(hedef_klasor, alt); os.makedirs(d, exist_ok=True)
    h = os.path.join(d, os.path.basename(kaynak))
    if not (os.path.exists(h) and os.path.getsize(h) == os.path.getsize(kaynak) and sha256(h) == sha256(kaynak)):
        shutil.copy2(kaynak, h)
    return os.path.relpath(h, hedef_klasor)


def _aciklama_shorts(meta, s):
    ilk = meta.get("aciklama", "").split("\n\n")[0]
    return f"{ilk}\n\nFull video: {meta['baslik']}\n\n#shorts"


def paketle(kimlik, surum):
    paket = os.path.join(KOK, "out", "teslim", f"{kimlik}_{surum}"); os.makedirs(paket, exist_ok=True)
    girdiler = []
    for dil in ("en", "tr"):
        mp = os.path.join(KOK, "out", f"{kimlik}_paket", f"meta_{dil}.json")
        if not os.path.exists(mp): continue
        meta = json.load(open(mp))
        ana = dict(meta)
        ana["video"] = _kopyala(os.path.join(KOK, meta["video"]), paket, dil)
        ana["kucuk_resim"] = _kopyala(os.path.join(KOK, meta["kucuk_resim"]), paket, dil) if meta.get("kucuk_resim") else None
        ana["altyazilar"] = [_kopyala(os.path.join(KOK, a), paket, dil) for a in meta.get("altyazilar", [])]
        ana.pop("shorts", None); ana["tur"] = "uzun"
        girdiler.append(ana)
        for s in meta.get("shorts", []):
            bolum = s.get("kaynak_bolum", os.path.basename(s["dosya"]))
            girdiler.append(dict(kanal=meta["kanal"], video_id=f"{meta['video_id']}_short_{bolum}", dil=dil, tur="short",
                                 baslik=s["baslik"], aciklama=_aciklama_shorts(meta, s), etiketler=meta.get("etiketler", [])[:8],
                                 kategori_id=meta.get("kategori_id", "28"), video=_kopyala(os.path.join(KOK, s["dosya"]), paket, dil),
                                 kucuk_resim=None, altyazilar=[], yz_beyani=meta.get("yz_beyani"),
                                 yz_beyani_gerekce=meta.get("yz_beyani_gerekce"), sure_sn=s.get("sure_sn")))
    for g in girdiler:
        json.dump(g, open(os.path.join(paket, f"meta_{g['video_id']}.json"), "w"), ensure_ascii=False, indent=1)
    # Ek belgeler (rapor, açıklama metinleri) — yükleme için gerekmez, arşiv için
    for ek in ("U1_TAM_VIDEO_RAPORU.md",):
        if os.path.exists(os.path.join(KOK, ek)): _kopyala(os.path.join(KOK, ek), paket, "belgeler")
    dosyalar = {}
    for kok, _, ds in os.walk(paket):
        for d in ds:
            if d in ("manifest.json", "kuyruk.json"): continue
            y = os.path.join(kok, d); dosyalar[os.path.relpath(y, paket)] = dict(bayt=os.path.getsize(y), sha256=sha256(y))
    manifest = dict(paket=f"{kimlik}_{surum}", olusturma=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), dosyalar=dosyalar,
                    toplam_bayt=sum(v["bayt"] for v in dosyalar.values()))
    json.dump(manifest, open(os.path.join(paket, "manifest.json"), "w"), ensure_ascii=False, indent=1)
    # Kuyruk: var olan durum korunur (yeniden paketleme onay/yükleme kaydını silmez)
    kp = os.path.join(paket, "kuyruk.json")
    kuyruk = json.load(open(kp)) if os.path.exists(kp) else {"girdiler": {}}
    for g in girdiler:
        k = kuyruk["girdiler"].setdefault(g["video_id"], {"durum": "onay_bekliyor"})
        k.update(meta=f"meta_{g['video_id']}.json", dil=g["dil"], tur=g["tur"], baslik=g["baslik"],
                 video_sha256=dosyalar[g["video"]]["sha256"])
        if k.get("onay") and k["onay"].get("video_sha256") != k["video_sha256"] and k["durum"] != "yuklendi":
            k["durum"] = "onay_bekliyor"; k["onay_gecersiz"] = "video dosyası onaydan sonra değişti"; k.pop("onay")
    json.dump(kuyruk, open(kp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"paket": paket, "dosya": len(dosyalar), "toplam_MB": round(manifest["toplam_bayt"] / 1e6, 1),
                      "kuyruk": {k: v["durum"] for k, v in kuyruk["girdiler"].items()}}, ensure_ascii=False, indent=1))
    return paket


def dogrula(paket):
    m = json.load(open(os.path.join(paket, "manifest.json"))); hatalar = []
    for yol, v in m["dosyalar"].items():
        y = os.path.join(paket, yol)
        if not os.path.exists(y): hatalar.append(f"eksik: {yol}")
        elif os.path.getsize(y) != v["bayt"] or sha256(y) != v["sha256"]: hatalar.append(f"bozuk: {yol}")
    print(json.dumps({"paket": m["paket"], "dosya": len(m["dosyalar"]), "hatalar": hatalar}, ensure_ascii=False, indent=1))
    return not hatalar


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("komut", choices=["paketle", "dogrula"]); ap.add_argument("args", nargs="+")
    a = ap.parse_args()
    if a.komut == "paketle": paketle(*a.args)
    else: sys.exit(0 if dogrula(a.args[0]) else 1)
