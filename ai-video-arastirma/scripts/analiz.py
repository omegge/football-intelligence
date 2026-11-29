"""Ham JSONL verisini temizler, türetilmiş metrikleri hesaplar ve CSV üretir.

Veri sınıfları (CSV'de 'veri_durumu' sütunları):
- dogrulanmis: doğrudan YouTube herkese açık sayfasından/RSS'ten okunan değer
- tahmin: göreli metinden (ör. "3 weeks ago") ya da yuvarlanmış metinden ("1.2M") türetilen değer
- veri_yok: erişilemedi (ör. yorum sayısı - izleme sayfaları bot doğrulamasına yönlendirildi)
"""
import json, os, re, sys, statistics
from datetime import datetime, timezone, timedelta
import pandas as pd

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAM = os.path.join(KOK, "veri", "ham")
CIKTI = os.path.join(KOK, "veri")
SIMDI = datetime(2026, 11, 29, tzinfo=timezone.utc)

def sayi(t):
    """'3,503,964 views' -> 3503964 (kesin); '1.2M views' -> 1200000 (yuvarlanmış)."""
    if not isinstance(t, str) or not t: return None, None
    t = t.replace("views", "").replace("view", "").replace("subscribers", "").replace("subscriber", "").replace("videos", "").replace("video", "").strip()
    if t.lower().startswith("no"): return 0, "dogrulanmis"
    m = re.match(r"^([\d.,]+)\s*([KMB])?$", t)
    if not m: return None, None
    n, k = m.groups()
    if k:
        return int(float(n.replace(",", "")) * {"K": 1e3, "M": 1e6, "B": 1e9}[k]), "tahmin_yuvarlanmis"
    return int(n.replace(",", "")), "dogrulanmis"

def goreli_gun(t):
    if not isinstance(t, str) or not t: return None
    m = re.search(r"(\d+)\s*(seconds?|minutes?|hours?|days?|weeks?|months?|years?|mo|min|s|h|d|w|y)\b", t)
    if not m: return None
    n, b = int(m.group(1)), m.group(2)
    b = {"mo": "month", "min": "minute", "s": "second", "h": "hour", "d": "day", "w": "week", "y": "year"}.get(b, b.rstrip("s"))
    return n * {"second": 1/86400, "minute": 1/1440, "hour": 1/24, "day": 1, "week": 7, "month": 30.4, "year": 365}[b]

def sure_sn(t):
    if not isinstance(t, str) or t == "shorts" or ":" not in t: return None
    p = [int(x) for x in t.split(":")]
    s = 0
    for x in p: s = s * 60 + x
    return s

def baslik_kancasi(b):
    if not b: return None
    bl = b.lower(); k = []
    if bl.startswith("what if") or "what would happen" in bl or bl.startswith("ya ") or "olsaydı" in bl or "olursa" in bl: k.append("varsayim_sorusu")
    if "?" in b: k.append("soru")
    if re.search(r"\b\d+\b", b): k.append("sayi")
    if re.search(r"\b(most|biggest|largest|smallest|fastest|deadliest|worst|best|en )\b", bl): k.append("superlatif")
    if " vs" in bl or "versus" in bl or "comparison" in bl or "karşılaştırma" in bl: k.append("karsilastirma")
    if re.search(r"\b(why|how|neden|nasıl)\b", bl): k.append("neden_nasil")
    if re.search(r"(secret|hidden|nobody|never|truth|scary|terrifying|gizli|korkunç|kimse)", bl): k.append("merak_gizem")
    if sum(1 for c in b if c.isupper()) > 0.5 * max(1, sum(1 for c in b if c.isalpha())): k.append("buyuk_harf")
    return "|".join(k) if k else "duz_bilgi"

def dil(b):
    if not b: return None
    if re.search(r"[çğıöşüÇĞİÖŞÜ]", b) or re.search(r"\b(ve|bir|neden|nasıl|olursa|olsaydı|dünya)\b", b.lower()): return "tr"
    return "en_veya_diger"

def arama_df():
    rows = [json.loads(s) for s in open(os.path.join(HAM, "arama.jsonl"))]
    df = pd.DataFrame(rows)
    df[["izlenme", "izlenme_durumu"]] = df["izlenme_metni"].apply(lambda t: pd.Series(sayi(t)))
    df["yas_gun_tahmini"] = df["yayin_goreli"].apply(goreli_gun)
    df["sure_sn"] = df["sure"].apply(sure_sn)
    return df

def kanal_hedef(n_kat=18):
    df = arama_df()
    df = df[df["kanal_id"].notna()]
    hedef, gorulen = [], set()
    oncelik = {"hafta": 0, "ay": 1, "yil": 2}
    df["onc"] = df["filtre"].map(oncelik).fillna(3)
    listeler = {}
    for kat, g in df.groupby("kategori"):
        g = g.sort_values(["onc"])
        listeler[kat] = list(dict.fromkeys(g["kanal_id"]))
    for i in range(n_kat):
        for kat, l in listeler.items():
            if i < len(l) and l[i] not in gorulen:
                gorulen.add(l[i]); hedef.append(l[i])
    json.dump(hedef, open(os.path.join(HAM, "kanal_hedef.json"), "w"))
    print("hedef kanal:", len(hedef), "toplam benzersiz kanal:", df["kanal_id"].nunique())

if __name__ == "__main__":
    if sys.argv[1] == "hedef": kanal_hedef(int(sys.argv[2]) if len(sys.argv) > 2 else 18)
