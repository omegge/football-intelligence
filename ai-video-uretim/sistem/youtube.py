"""YouTube Data API v3 (yükleme, zamanlanmış yayın) ve YouTube Analytics API v2 (performans) — GÜVENLİ KURULUM.

Güvenlik ilkeleri:
  1. Hiçbir sır depoda tutulmaz. OAuth istemci dosyası ve erişim belirteci ~/.config/ai-video/<kanal>/ altında, izin 600.
  2. Varsayılan mod KURU ÇALIŞMA (dry-run): yalnızca yüklenecek meta veriyi doğrular ve yazdırır, ağa çıkmaz.
  3. Gerçek yükleme için ÜÇ koşul birden gerekir: --gercek bayrağı, AI_VIDEO_YUKLEME_ONAYI=<video_id> ortam değişkeni
     ve etkileşimli "EVET <video_id>" onayı. Yükleme her zaman privacyStatus=private ile yapılır; yayına alma ayrı ve
     açık bir komut (zamanla) gerektirir. (Kullanıcı kuralı: açık onay olmadan yükleme/yayın yok.)
  4. İzin kapsamları en dar tutulur: youtube.upload + yt-analytics.readonly.

Kurulum (kullanıcı tarafından, bir kez):
  a) Google Cloud Console → yeni proje → "YouTube Data API v3" ve "YouTube Analytics API" etkinleştir (ücretsiz kota).
  b) OAuth izin ekranı (External, test kullanıcısı: kendi hesabınız) → OAuth istemci kimliği "Desktop app" → JSON indir.
  c) python3 sistem/youtube.py kur kanal1_bilim ~/Downloads/client_secret_XXX.json   (dosyayı güvenli dizine kopyalar)
  d) python3 sistem/youtube.py yetkilendir kanal1_bilim   (tarayıcıda hesabınızla onay; belirteç kaydedilir)
"""
from __future__ import annotations
import argparse, json, os, shutil, stat, sys

KAPSAMLAR = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/yt-analytics.readonly"]
GIZLI_KOK = os.path.expanduser("~/.config/ai-video")


def gizli_dizin(kanal):
    d = os.path.join(GIZLI_KOK, kanal); os.makedirs(d, exist_ok=True); os.chmod(d, stat.S_IRWXU); return d


def kur(kanal, istemci_json):
    hedef = os.path.join(gizli_dizin(kanal), "client_secret.json")
    shutil.copy(istemci_json, hedef); os.chmod(hedef, stat.S_IRUSR | stat.S_IWUSR)
    print(f"İstemci kimliği güvenli dizine kopyalandı: {hedef} (izin 600). Depoya EKLEMEYİN.")


def kimlik(kanal):
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    d = gizli_dizin(kanal); tok = os.path.join(d, "token.json")
    if not os.path.exists(tok):
        raise SystemExit("Yetkilendirme yok. Önce: python3 sistem/youtube.py yetkilendir " + kanal)
    c = Credentials.from_authorized_user_file(tok, KAPSAMLAR)
    if c.expired and c.refresh_token:
        c.refresh(Request()); open(tok, "w").write(c.to_json()); os.chmod(tok, stat.S_IRUSR | stat.S_IWUSR)
    return c


def yetkilendir(kanal):
    from google_auth_oauthlib.flow import InstalledAppFlow
    d = gizli_dizin(kanal)
    flow = InstalledAppFlow.from_client_secrets_file(os.path.join(d, "client_secret.json"), KAPSAMLAR)
    c = flow.run_local_server(port=0, open_browser=True)
    tok = os.path.join(d, "token.json"); open(tok, "w").write(c.to_json()); os.chmod(tok, stat.S_IRUSR | stat.S_IWUSR)
    print("Belirteç kaydedildi:", tok)


def meta_dogrula(meta):
    hatalar = []
    if not meta.get("baslik") or len(meta["baslik"]) > 100: hatalar.append("başlık 1–100 karakter olmalı")
    if len(meta.get("aciklama", "")) > 5000: hatalar.append("açıklama ≤ 5000 karakter")
    if sum(len(t) for t in meta.get("etiketler", [])) > 500: hatalar.append("etiketler toplam ≤ 500 karakter")
    for k in ("video", "kucuk_resim"):
        if meta.get(k) and not os.path.exists(meta[k]): hatalar.append(f"{k} dosyası yok: {meta[k]}")
    if meta.get("yz_beyani") is None: hatalar.append("yz_beyani (True/False) açıkça belirtilmeli")
    return hatalar


def yukle(meta_json, gercek=False):
    meta = json.load(open(meta_json))
    hatalar = meta_dogrula(meta)
    rapor = {"mod": "GERCEK" if gercek else "KURU_CALISMA", "hatalar": hatalar, "baslik": meta.get("baslik"), "gizlilik": "private",
             "yz_beyani": meta.get("yz_beyani"), "altyazilar": meta.get("altyazilar", []), "ses_izleri": meta.get("ses_izleri", [])}
    if hatalar or not gercek:
        print(json.dumps(rapor, ensure_ascii=False, indent=1)); return rapor
    vid = meta["video_id"]
    if os.environ.get("AI_VIDEO_YUKLEME_ONAYI") != vid:
        raise SystemExit("Reddedildi: AI_VIDEO_YUKLEME_ONAYI ortam değişkeni bu video kimliğine eşit değil.")
    if input(f"'{meta['baslik']}' ÖZEL olarak yüklenecek. Onay için 'EVET {vid}' yazın: ").strip() != f"EVET {vid}":
        raise SystemExit("Reddedildi: etkileşimli onay verilmedi.")
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    yt = build("youtube", "v3", credentials=kimlik(meta["kanal"]))
    govde = {"snippet": {"title": meta["baslik"], "description": meta.get("aciklama", ""), "tags": meta.get("etiketler", []),
                         "categoryId": meta.get("kategori_id", "28"), "defaultLanguage": meta.get("dil", "en")},
             "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": bool(meta["yz_beyani"])}}
    istek = yt.videos().insert(part="snippet,status", body=govde, media_body=MediaFileUpload(meta["video"], chunksize=-1, resumable=True))
    cevap = None
    while cevap is None:
        _, cevap = istek.next_chunk()
    rapor["youtube_id"] = cevap["id"]
    if meta.get("kucuk_resim"):
        yt.thumbnails().set(videoId=cevap["id"], media_body=MediaFileUpload(meta["kucuk_resim"])).execute()
    print(json.dumps(rapor, ensure_ascii=False, indent=1)); return rapor


def analitik(kanal, baslangic, bitis, kuru=True):
    """Kanal günlük metrikleri. kuru=True: sorguyu yazdırır, ağa çıkmaz."""
    sorgu = dict(ids="channel==MINE", startDate=baslangic, endDate=bitis, dimensions="day",
                 metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,estimatedRevenue")
    if kuru:
        print(json.dumps({"mod": "KURU_CALISMA", "sorgu": sorgu}, ensure_ascii=False, indent=1)); return sorgu
    from googleapiclient.discovery import build
    ya = build("youtubeAnalytics", "v2", credentials=kimlik(kanal))
    return ya.reports().query(**sorgu).execute()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("komut", choices=["kur", "yetkilendir", "yukle", "analitik"]); ap.add_argument("args", nargs="*")
    ap.add_argument("--gercek", action="store_true")
    a = ap.parse_args()
    if a.komut == "kur": kur(*a.args)
    elif a.komut == "yetkilendir": yetkilendir(*a.args)
    elif a.komut == "yukle": yukle(a.args[0], gercek=a.gercek)
    elif a.komut == "analitik": analitik(a.args[0], a.args[1], a.args[2], kuru=not a.gercek)
