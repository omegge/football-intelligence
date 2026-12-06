"""YouTube yükleme kuyruğu: onay kaydı + güvenli, tekrar denenebilir, iki kez yüklemeyen yükleyici.

Çalışma yeri: yetkilendirmenin (token.json) bulunduğu bilgisayar. Paket klasörü `sistem/arsiv.py paketle` çıktısıdır.

  python3 sistem/yukleme.py durum   <paket>
  python3 sistem/yukleme.py onayla  <paket> <video_id> --gizlilik private|unlisted|public [--yayin-zamani 2026-12-05T17:00:00Z]
                                    --onay-notu "kullanıcının sohbetteki onay cümlesi ve tarihi"
  python3 sistem/yukleme.py yukle   <paket> [video_id ...]            (varsayılan KURU ÇALIŞMA: ağa çıkmaz)
  python3 sistem/yukleme.py yukle   <paket> [video_id ...] --gercek   (yalnızca onaylı girdiler)
  python3 sistem/yukleme.py dogrula <paket>                           (yüklenenlerin YouTube'daki durumunu okur)

Güvenlik kuralları (kod tarafından zorlanır):
  1. Onay yoksa yükleme yok. Onay, video dosyasının SHA-256'sına bağlıdır: dosya değişirse onay geçersizdir.
  2. Onaydaki gizlilik ve yayın zamanı aynen uygulanır; yükleyici bunları kendi başına genişletemez.
     Yayın zamanı (publishAt) verilirse video o zamana kadar özel kalır.
  3. Bir girdi bir kez yüklenir (youtube_id kayıtlıysa atlanır). Yarım kalan yükleme kuyrukta 'hata' olarak kalır,
     YouTube'da yarım video oluşmaz (devam ettirilebilir yükleme oturumu tamamlanmadan video yaratılmaz).
  4. Sırlar (client_secret.json, token.json) yalnızca ~/.config/ai-video/<kanal>/ altında; pakete ve depoya girmez.
"""
from __future__ import annotations
import argparse, json, os, random, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arsiv import sha256  # noqa: E402

GIZLILIK = ("private", "unlisted", "public")


def _kuyruk(paket):
    return json.load(open(os.path.join(paket, "kuyruk.json")))


def _kaydet(paket, k):
    y = os.path.join(paket, "kuyruk.json"); g = y + ".tmp"
    json.dump(k, open(g, "w"), ensure_ascii=False, indent=1); os.replace(g, y)


def _simdi():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def durum(paket):
    k = _kuyruk(paket)
    for vid, g in k["girdiler"].items():
        o = g.get("onay") or {}
        print(f"{vid:32s} {g['durum']:14s} {o.get('gizlilik', '-'):9s} {o.get('yayin_zamani') or '':22s} {g.get('youtube_id') or ''}  {g['baslik'][:60]}")
    return k


def onayla(paket, vid, gizlilik, yayin_zamani, onay_notu):
    if gizlilik not in GIZLILIK: raise SystemExit(f"gizlilik {GIZLILIK} olmalı")
    if not onay_notu or len(onay_notu) < 10: raise SystemExit("--onay-notu zorunlu: kullanıcının açık onay cümlesi ve tarihi")
    if yayin_zamani and gizlilik != "public": raise SystemExit("yayın zamanı yalnızca 'public' için anlamlı (o zamana kadar özel kalır)")
    k = _kuyruk(paket); g = k["girdiler"].get(vid)
    if not g: raise SystemExit(f"kuyrukta yok: {vid}")
    if g["durum"] == "yuklendi": raise SystemExit(f"zaten yüklendi: {g.get('youtube_id')}")
    meta = json.load(open(os.path.join(paket, g["meta"])))
    h = sha256(os.path.join(paket, meta["video"]))
    if h != g["video_sha256"]: raise SystemExit("video dosyası manifestteki ile aynı değil; önce paketi doğrulayın")
    g["onay"] = dict(zaman=_simdi(), gizlilik=gizlilik, yayin_zamani=yayin_zamani, video_sha256=h, not_=onay_notu)
    g["durum"] = "onaylandi"; g.pop("onay_gecersiz", None)
    _kaydet(paket, k); print(f"onaylandı: {vid} → {gizlilik}{' @ ' + yayin_zamani if yayin_zamani else ''}")


def _govde(meta, onay):
    st = {"privacyStatus": "private" if onay.get("yayin_zamani") else onay["gizlilik"],
          "selfDeclaredMadeForKids": False, "containsSyntheticMedia": bool(meta["yz_beyani"])}
    if onay.get("yayin_zamani"): st["publishAt"] = onay["yayin_zamani"]
    return {"snippet": {"title": meta["baslik"], "description": meta.get("aciklama", ""), "tags": meta.get("etiketler", []),
                        "categoryId": meta.get("kategori_id", "28"), "defaultLanguage": meta.get("dil", "en"),
                        "defaultAudioLanguage": meta.get("dil", "en")},
            "status": st}


def _yukle_tekrarli(istek, deneme=8):
    from googleapiclient.errors import HttpError
    cevap, hata_sayisi = None, 0
    while cevap is None:
        try:
            durum_, cevap = istek.next_chunk()
            if durum_: print(f"  yüklendi %{int(durum_.progress() * 100)}", flush=True)
        except HttpError as e:
            if e.resp.status not in (500, 502, 503, 504) or hata_sayisi >= deneme: raise
            hata_sayisi += 1
        except (ConnectionError, TimeoutError, OSError):
            if hata_sayisi >= deneme: raise
            hata_sayisi += 1
        else:
            continue
        bekle = min(64, 2 ** hata_sayisi) + random.random(); print(f"  geçici hata, {bekle:.0f} sn sonra devam", flush=True); time.sleep(bekle)
    return cevap


def yukle(paket, secilen=None, gercek=False):
    k = _kuyruk(paket); sonuc = []
    for vid, g in k["girdiler"].items():
        if secilen and vid not in secilen: continue
        meta = json.load(open(os.path.join(paket, g["meta"])))
        satir = dict(video_id=vid, durum=g["durum"])
        if g["durum"] == "yuklendi": satir["atlandi"] = "zaten yüklendi"; sonuc.append(satir); continue
        o = g.get("onay")
        if not o: satir["atlandi"] = "onay yok"; sonuc.append(satir); continue
        yol = os.path.join(paket, meta["video"])
        if sha256(yol) != o["video_sha256"]: satir["atlandi"] = "dosya onaydan sonra değişti"; sonuc.append(satir); continue
        govde = _govde(meta, o); satir["govde"] = govde
        if not gercek: satir["mod"] = "KURU_CALISMA"; sonuc.append(satir); continue
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
        from youtube import kimlik
        yt = build("youtube", "v3", credentials=kimlik(meta["kanal"]))
        g["durum"] = "yukleniyor"; g["deneme_zamani"] = _simdi(); _kaydet(paket, k)
        try:
            ist = yt.videos().insert(part="snippet,status", body=govde,
                                     media_body=MediaFileUpload(yol, mimetype="video/mp4", chunksize=16 * 1024 * 1024, resumable=True))
            cevap = _yukle_tekrarli(ist)
            g.update(youtube_id=cevap["id"], durum="yuklendi", yukleme_zamani=_simdi()); _kaydet(paket, k)
            ekler = {}
            if meta.get("kucuk_resim"):
                try:
                    yt.thumbnails().set(videoId=cevap["id"], media_body=MediaFileUpload(os.path.join(paket, meta["kucuk_resim"]))).execute()
                    ekler["kucuk_resim"] = "tamam"
                except Exception as e: ekler["kucuk_resim"] = f"hata: {e}"[:300]
            for a in meta.get("altyazilar", []):
                try:
                    yt.captions().insert(part="snippet", body={"snippet": {"videoId": cevap["id"], "language": meta.get("dil", "en"),
                                                                           "name": "", "isDraft": False}},
                                         media_body=MediaFileUpload(os.path.join(paket, a), mimetype="application/octet-stream")).execute()
                    ekler[a] = "tamam"
                except Exception as e: ekler[a] = f"hata (youtube.force-ssl izni gerekir): {e}"[:300]
            g["ekler"] = ekler; satir.update(youtube_id=cevap["id"], ekler=ekler)
        except Exception as e:
            g["durum"] = "hata"; g["hata"] = str(e)[:500]; satir["hata"] = g["hata"]
        _kaydet(paket, k); sonuc.append(satir)
    print(json.dumps(sonuc, ensure_ascii=False, indent=1)); return sonuc


def dogrula(paket):
    """Yüklenen videoların YouTube'daki gizlilik, işleme ve ret durumunu okur (onaydakiyle karşılaştırır)."""
    from googleapiclient.discovery import build
    from youtube import kimlik
    k = _kuyruk(paket); ids = {g["youtube_id"]: vid for vid, g in k["girdiler"].items() if g.get("youtube_id")}
    if not ids: print("yüklenmiş video yok"); return
    kanal = json.load(open(os.path.join(paket, k["girdiler"][next(iter(ids.values()))]["meta"])))["kanal"]
    yt = build("youtube", "v3", credentials=kimlik(kanal))
    r = yt.videos().list(part="status,processingDetails", id=",".join(ids)).execute()
    for it in r.get("items", []):
        vid = ids[it["id"]]; g = k["girdiler"][vid]; st = it["status"]
        g["youtube_durum"] = dict(okuma=_simdi(), privacyStatus=st.get("privacyStatus"), uploadStatus=st.get("uploadStatus"),
                                  rejectionReason=st.get("rejectionReason"), failureReason=st.get("failureReason"),
                                  publishAt=st.get("publishAt"), isleme=it.get("processingDetails", {}).get("processingStatus"))
        beklenen = "private" if g["onay"].get("yayin_zamani") else g["onay"]["gizlilik"]
        g["youtube_durum"]["onayla_uyumlu"] = st.get("privacyStatus") == beklenen
        print(vid, json.dumps(g["youtube_durum"], ensure_ascii=False))
    _kaydet(paket, k)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("komut", choices=["durum", "onayla", "yukle", "dogrula"])
    ap.add_argument("paket"); ap.add_argument("idler", nargs="*")
    ap.add_argument("--gizlilik"); ap.add_argument("--yayin-zamani"); ap.add_argument("--onay-notu"); ap.add_argument("--gercek", action="store_true")
    a = ap.parse_args()
    if a.komut == "durum": durum(a.paket)
    elif a.komut == "onayla":
        if len(a.idler) != 1: raise SystemExit("onayla tek bir video_id alır")
        onayla(a.paket, a.idler[0], a.gizlilik, a.yayin_zamani, a.onay_notu)
    elif a.komut == "yukle": yukle(a.paket, a.idler or None, a.gercek)
    else: dogrula(a.paket)
