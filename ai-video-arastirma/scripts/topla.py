"""YouTube herkese açık arama, kanal sayfası ve RSS verisini yavaş ve nazik biçimde toplar.

Kurallar:
- Yalnızca giriş gerektirmeyen herkese açık sayfalar (arama sonuçları, kanal /videos sayfası, RSS akışı).
- İzleme (watch) sayfaları Google doğrulamasına yönlendirdiği için KULLANILMAZ.
- Bot doğrulaması ("google.com/sorry") görülürse 5 dk beklenir; tekrarında toplama durdurulur.
- Çerez, tarayıcı taklidi, Playwright yok.
"""
import json, os, random, re, sys, time
from urllib.parse import quote_plus
import requests

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAM = os.path.join(KOK, "veri", "ham")
os.makedirs(HAM, exist_ok=True)
S = requests.Session()
S.headers.update({"Accept-Language": "en-US,en;q=0.9", "User-Agent": "Mozilla/5.0 (research-script; public pages only)"})

WEEK, MONTH, YEAR = "EgIIAw%253D%253D", "EgIIBA%253D%253D", "EgIIBQ%253D%253D"
ENGEL = {"sayi": 0}

def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)

def get(url):
    for deneme in range(3):
        time.sleep(2.2 + random.random() * 1.8)
        try:
            r = S.get(url, timeout=30, allow_redirects=False)
        except Exception as e:
            log("hata", e); time.sleep(10); continue
        if r.status_code in (301, 302, 303) and "google.com/sorry" in r.headers.get("Location", ""):
            ENGEL["sayi"] += 1
            log("BOT DOGRULAMASI", url)
            if ENGEL["sayi"] >= 2:
                log("Ikinci engel: toplama durduruluyor (kural: engel asilmaz)."); raise SystemExit(3)
            time.sleep(300); continue
        if r.status_code == 200 and "google.com/sorry" not in r.text[:2000]:
            return r.text
        log("durum", r.status_code, url); time.sleep(5)
    return None

def walk(o, k, out):
    if isinstance(o, dict):
        for kk, v in o.items():
            if kk == k: out.append(v)
            walk(v, k, out)
    elif isinstance(o, list):
        for v in o: walk(v, k, out)

def ytdata(h):
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", h)
    return json.loads(m.group(1)) if m else {}

def txt(x):
    if not x: return None
    if "simpleText" in x: return x["simpleText"]
    return "".join(r.get("text", "") for r in x.get("runs", []))

# kategori -> (EN sorgular, TR sorgular)
SORGULAR = {
 "what_if": (["what if scenario science", "what would happen if earth", "what if hypothetical animation"], ["ya olursa bilim", "dünya dursaydı ne olurdu"]),
 "fizik_simulasyon": (["physics simulation", "3d physics simulation destruction", "blender physics simulation"], ["fizik simülasyonu"]),
 "muhendislik_makine": (["how engines work animation", "engineering explained animation", "how it works 3d animation machine"], ["nasıl çalışır animasyon motor", "mühendislik nasıl yapılır"]),
 "anatomi": (["human body animation what happens", "anatomy animation 3d", "what happens to your body when"], ["vücudunda neler olur", "insan vücudu animasyon"]),
 "uzay": (["space documentary animation", "universe scale comparison", "black hole explained"], ["uzay belgeseli", "evren boyut karşılaştırma"]),
 "psikoloji": (["psychology facts explained animation", "dark psychology", "psychology of why we"], ["psikoloji gerçekleri", "insan psikolojisi"]),
 "tarih_alternatif": (["history explained animation", "alternate history what if", "history documentary map animation"], ["tarih belgeseli animasyon", "alternatif tarih"]),
 "ekonomi_finans": (["economics explained animation", "how money works", "why is it so expensive"], ["ekonomi nasıl çalışır", "para nasıl çalışır"]),
 "gorsel_karsilastirma": (["size comparison 3d", "comparison video data", "population comparison animation"], ["boyut karşılaştırma", "karşılaştırma videosu"]),
 "gizem_korku": (["unsolved mystery animated", "scary stories animated", "creepy facts horror"], ["korku hikayesi", "çözülemeyen gizem"]),
 "hayvanlar": (["animal facts animation", "animal comparison who would win", "deep sea creatures"], ["hayvanlar hakkında bilgiler", "hayvan belgeseli"]),
 "animasyon_komedi": (["animated comedy short", "funny animation", "stick figure animation"], ["komik animasyon"]),
 "tatmin_edici": (["satisfying simulation", "marble race", "satisfying 3d animation"], ["rahatlatıcı video simülasyon"]),
 "teknoloji": (["technology explained animation", "how ai works explained", "future technology"], ["teknoloji nasıl çalışır", "yapay zeka nedir"]),
 "otomobil": (["how car engines work", "car comparison", "car history explained"], ["araba nasıl çalışır", "otomobil motor"]),
 "harita_cografya": (["map animation history", "geography explained", "why this country"], ["harita animasyonu", "coğrafya"]),
 "matematik_gorsel": (["math visualization", "math explained animation"], ["matematik animasyon"]),
 "okyanus_derin_deniz": (["deep ocean explained", "ocean depth comparison"], ["okyanusun derinlikleri"]),
 "tarih_oncesi_dinozor": (["dinosaurs explained animation", "prehistoric animals"], ["dinozorlar belgesel"]),
 "hayatta_kalma": (["how to survive", "survival scenario explained"], ["nasıl hayatta kalırsın"]),
 "yz_video_genel": (["ai generated documentary", "ai animated story", "faceless channel ai video"], ["yapay zeka ile yapılmış video"]),
}

def ara(kat, dil, q, filtre, etiket):
    gl = "TR" if dil == "tr" else "US"
    url = f"https://www.youtube.com/results?search_query={quote_plus(q)}&sp={filtre}&hl=en&gl={gl}"
    h = get(url)
    if not h: return []
    d = ytdata(h); vr = []; walk(d, "videoRenderer", vr)
    out = []
    for v in vr:
        try:
            out.append({"kategori": kat, "dil_sorgu": dil, "sorgu": q, "filtre": etiket,
                "video_id": v["videoId"], "baslik": txt(v.get("title")),
                "kanal_id": v["ownerText"]["runs"][0]["navigationEndpoint"]["browseEndpoint"]["browseId"],
                "kanal_adi": v["ownerText"]["runs"][0]["text"],
                "izlenme_metni": txt(v.get("viewCountText")), "yayin_goreli": txt(v.get("publishedTimeText")),
                "sure": txt(v.get("lengthText")), "toplama_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        except Exception:
            pass
    rl = []; walk(d, "reelItemRenderer", rl)
    sl = []; walk(d, "shortsLockupViewModel", sl)
    for s in sl:
        try:
            vid = s["onTap"]["innertubeCommand"]["reelWatchEndpoint"]["videoId"]
            out.append({"kategori": kat, "dil_sorgu": dil, "sorgu": q, "filtre": etiket + "_shortsraf", "video_id": vid,
                "baslik": s.get("overlayMetadata", {}).get("primaryText", {}).get("content"),
                "kanal_id": None, "kanal_adi": None,
                "izlenme_metni": s.get("overlayMetadata", {}).get("secondaryText", {}).get("content"),
                "yayin_goreli": None, "sure": "shorts", "toplama_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        except Exception:
            pass
    return out

def kanal(cid):
    rec = {"kanal_id": cid, "toplama_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    h = get(f"https://www.youtube.com/channel/{cid}/videos?hl=en&gl=US")
    if h:
        m = re.findall(r'"content":"([^"]{0,30}) subscribers?"', h)
        rec["abone_metni"] = m[0] if m else None
        m = re.findall(r'"content":"([^"]{0,20}) videos?"', h)
        rec["video_sayisi_metni"] = m[0] if m else None
        d = ytdata(h); md = []; walk(d, "channelMetadataRenderer", md)
        if md:
            rec["kanal_adi"] = md[0].get("title"); rec["aciklama"] = (md[0].get("description") or "")[:300]
            rec["ulke_aile_guvenli"] = md[0].get("isFamilySafe")
        lk = []; walk(d, "lockupViewModel", lk); sureler = {}; uzun = []
        for l in lk:
            vid = l.get("contentId"); s = json.dumps(l, ensure_ascii=False)
            t = re.findall(r'"text": "(\d{1,2}:\d{2}(?::\d{2})?)"', s)
            meta = re.findall(r'"text": "([^"]{1,40}? views)"', s); ago = re.findall(r'"text": "([^"]{1,30}? ago)"', s)
            ttl = l.get("metadata", {}).get("lockupMetadataViewModel", {}).get("title", {}).get("content")
            if vid:
                sureler[vid] = t[0] if t else None
                uzun.append({"video_id": vid, "baslik": ttl, "sure": t[0] if t else None,
                             "izlenme_metni": meta[0] if meta else None, "yayin_goreli": ago[0] if ago else None})
        rec["videolar_sekmesi"] = uzun
    x = get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}")
    rss = []
    if x:
        for e in re.findall(r"<entry>(.*?)</entry>", x, re.S):
            g = lambda p: (re.search(p, e, re.S).group(1) if re.search(p, e, re.S) else None)
            rss.append({"video_id": g(r"<yt:videoId>(.*?)</yt:videoId>"), "baslik": g(r"<title>(.*?)</title>"),
                        "link": g(r'<link rel="alternate" href="(.*?)"'), "yayin": g(r"<published>(.*?)</published>"),
                        "izlenme": g(r'<media:statistics views="(\d+)"'), "begeni_rss": g(r'<media:starRating count="(\d+)"'),
                        "aciklama": (g(r"<media:description>(.*?)</media:description>") or "")[:200]})
    rec["rss"] = rss
    return rec

def main(asama):
    if asama in ("ara", "hepsi"):
        yol = os.path.join(HAM, "arama.jsonl"); yapildi = set()
        if os.path.exists(yol):
            for s in open(yol): j = json.loads(s); yapildi.add((j["sorgu"], j["filtre"].replace("_shortsraf", "")))
        f = open(yol, "a")
        for kat, (en, tr) in SORGULAR.items():
            plan = [("en", en[0], MONTH, "ay"), ("en", en[0], WEEK, "hafta")]
            plan += [("en", q, MONTH, "ay") for q in en[1:]]
            plan += [("en", en[0] + " #shorts", MONTH, "ay")]
            plan += [("en", en[0], YEAR, "yil")]
            plan += [("tr", q, MONTH, "ay") for q in tr] + [("tr", tr[0], YEAR, "yil")]
            for dil, q, filt, et in plan:
                if (q, et) in yapildi: continue
                sonuc = ara(kat, dil, q, filt, et)
                for r in sonuc: f.write(json.dumps(r, ensure_ascii=False) + "\n")
                f.flush(); log(kat, dil, et, q, len(sonuc))
    if asama in ("kanal", "hepsi"):
        hedef = json.load(open(os.path.join(HAM, "kanal_hedef.json")))
        yol = os.path.join(HAM, "kanallar.jsonl"); yapildi = set()
        if os.path.exists(yol): yapildi = {json.loads(s)["kanal_id"] for s in open(yol)}
        f = open(yol, "a")
        for i, cid in enumerate(hedef):
            if cid in yapildi: continue
            r = kanal(cid); f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            log(i + 1, "/", len(hedef), cid, r.get("abone_metni"), len(r.get("rss", [])))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "ara")
