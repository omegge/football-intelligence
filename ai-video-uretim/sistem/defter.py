"""Kanal bazında maliyet, gelir ve kârlılık defteri (SQLite). Çok kanallı.
python3 sistem/defter.py ozet            → kanal başına özet
python3 sistem/defter.py maliyet-ekle <kanal> <video> <kalem> <usd> [not]
python3 sistem/defter.py uretim-kaydi <kanal> <video> <olcum.json>   → CPU-saati'nden elektrik maliyeti hesaplar
"""
import json, os, sqlite3, sys, time

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(KOK, "kayit", "defter.sqlite")
SEMA = """
CREATE TABLE IF NOT EXISTS maliyet(id INTEGER PRIMARY KEY, zaman TEXT, kanal TEXT, video TEXT, kalem TEXT, usd REAL, notlar TEXT);
CREATE TABLE IF NOT EXISTS gelir(id INTEGER PRIMARY KEY, donem TEXT, kanal TEXT, video TEXT, kaynak TEXT, usd REAL, notlar TEXT);
CREATE TABLE IF NOT EXISTS emek(id INTEGER PRIMARY KEY, zaman TEXT, kanal TEXT, video TEXT, is_tanimi TEXT, dakika REAL);
CREATE TABLE IF NOT EXISTS uretim(id INTEGER PRIMARY KEY, zaman TEXT, kanal TEXT, video TEXT, duvar_sn REAL, cpu_sn REAL, video_sn REAL, kwh REAL, usd REAL);
"""


def baglan():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    c = sqlite3.connect(DB); c.executescript(SEMA); return c


def maliyet_ekle(kanal, video, kalem, usd, notlar=""):
    with baglan() as c:
        c.execute("INSERT INTO maliyet(zaman,kanal,video,kalem,usd,notlar) VALUES(?,?,?,?,?,?)", (time.strftime("%F %T"), kanal, video, kalem, float(usd), notlar))


def emek_ekle(kanal, video, is_tanimi, dakika):
    with baglan() as c:
        c.execute("INSERT INTO emek(zaman,kanal,video,is_tanimi,dakika) VALUES(?,?,?,?,?)", (time.strftime("%F %T"), kanal, video, is_tanimi, float(dakika)))


def uretim_kaydi(kanal, video, olcum_json, watt=65, usd_kwh=0.15):
    o = json.load(open(olcum_json))
    duvar = o.get("toplam_duvar_sn", 0); cpu = sum(a.get("cpu_sn", 0) for a in o.get("asamalar", []))
    kwh = watt * duvar / 3600 / 1000
    with baglan() as c:
        c.execute("INSERT INTO uretim(zaman,kanal,video,duvar_sn,cpu_sn,video_sn,kwh,usd) VALUES(?,?,?,?,?,?,?,?)",
                  (time.strftime("%F %T"), kanal, video, duvar, cpu, o.get("video_sn", 0), kwh, kwh * usd_kwh))
    return {"duvar_sn": duvar, "cpu_sn": cpu, "kwh": round(kwh, 4), "elektrik_usd": round(kwh * usd_kwh, 4)}


def ozet():
    with baglan() as c:
        r = {}
        for k, in c.execute("SELECT DISTINCT kanal FROM (SELECT kanal FROM maliyet UNION SELECT kanal FROM gelir UNION SELECT kanal FROM uretim UNION SELECT kanal FROM emek)"):
            m = c.execute("SELECT COALESCE(SUM(usd),0) FROM maliyet WHERE kanal=?", (k,)).fetchone()[0]
            e = c.execute("SELECT COALESCE(SUM(usd),0), COALESCE(SUM(duvar_sn),0), COUNT(*) FROM uretim WHERE kanal=?", (k,)).fetchone()
            g = c.execute("SELECT COALESCE(SUM(usd),0) FROM gelir WHERE kanal=?", (k,)).fetchone()[0]
            em = c.execute("SELECT COALESCE(SUM(dakika),0) FROM emek WHERE kanal=?", (k,)).fetchone()[0]
            r[k] = {"maliyet_usd": round(m + e[0], 4), "uretim_sayisi": e[2], "uretim_saat": round(e[1] / 3600, 2), "gelir_usd": round(g, 2),
                    "kar_usd": round(g - m - e[0], 2), "insan_emegi_saat": round(em / 60, 2)}
        return r


if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else "ozet"
    if k == "ozet": print(json.dumps(ozet(), ensure_ascii=False, indent=1))
    elif k == "maliyet-ekle": maliyet_ekle(*sys.argv[2:6], *(sys.argv[6:7] or [""]))
    elif k == "emek-ekle": emek_ekle(*sys.argv[2:6])
    elif k == "uretim-kaydi": print(json.dumps(uretim_kaydi(*sys.argv[2:5]), ensure_ascii=False))
