"""U6 (K1): Wikipedia roket karşılaştırma tablolarını ayrıştırır -> hesap/referans/indirilen_u6/roketler.json

Kaynak: en.wikipedia.org ham sayfa metni (erişim zamanı: indirilen_u6/erisim_zamani.txt)
  - Comparison_of_orbital_launch_systems  (güncel + uçuş testinde; "Upcoming" ALINMAZ: henüz uçmadı)
  - Comparison_of_retired_orbital_launch_systems (emekli: genel, Atlas, Delta, Thor)
Hiçbir değer uydurulmaz: hücre ayrıştırılamazsa alan None kalır ve 'sorunlar' listesine yazılır.
"""
import json, re
from pathlib import Path

KOK = Path(__file__).resolve().parent / "referans" / "indirilen_u6"
W = KOK / "wiki"


def temizle(s):
    s = re.sub(r"\{\{(?:nobr|nowrap|Nowrap)\|(.*?)\}\}", r"\1", s, flags=re.S)
    s = re.sub(r"<ref[^>]*/>", "", s)
    s = re.sub(r"<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"<ref[^>]*>.*", "", s, flags=re.S)  # kapanmamış ref
    s = re.sub(r"\{\{efn[^{}]*(\{\{[^{}]*\}\}[^{}]*)*\}\}", "", s, flags=re.S)
    s = re.sub(r"\{\{(?:nts|ntsh|sort)\|([^|}]*)(?:\|[^}]*)?\}\}", r"\1", s)
    s = re.sub(r"\{\{(?i:flagicon|flag)\|([^|}]*)[^}]*\}\}", r"\1", s)
    s = re.sub(r"\{\{([A-Z]{2,4})\}\}", r"\1", s)
    s = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"\[https?://\S+ ([^\]]*)\]", r"\1", s)
    s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"<br\s*/?>", " / ", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("&nbsp;", " ").replace("'''", "").replace("''", "")
    return re.sub(r"\s+", " ", s).strip()


def tablolar(metin):
    """{| ... |} bloklarını (iç içe olmayan) satırlara ve hücrelere böler."""
    out = []
    for m in re.finditer(r"^\{\|.*?^\|\}", metin, flags=re.S | re.M):
        blok = m.group(0)
        satirlar = re.split(r"^\|-.*$", blok, flags=re.M)[1:]
        rows = []
        for sat in satirlar:
            hucre, cur = [], None
            for ln in sat.split("\n"):
                if ln.startswith("!") or ln.startswith("|}"):
                    if cur is not None:
                        hucre.append(cur)
                    cur = None
                    continue
                if ln.startswith("|"):
                    for parca in re.split(r"\|\|", ln[1:]):
                        if cur is not None:
                            hucre.append(cur)
                        cur = parca
                elif cur is not None:
                    cur += "\n" + ln
            if cur is not None:
                hucre.append(cur)
            if hucre:
                rows.append(hucre)
        out.append((m.start(), rows))
    return out


def attr_ayir(h):
    """'rowspan="2" | değer' -> (attr, değer)"""
    m = re.match(r'^\s*((?:rowspan|colspan|style|data-sort-value|align|class)[^|\[]*)\|(.*)$', h, flags=re.S)
    if m and "[[" not in m.group(1):
        return m.group(1), m.group(2)
    return "", h


def sayi(s):
    if s is None:
        return None
    m = re.search(r"(\d[\d,]*(?:\.\d+)?)", s.replace(" ", ""))
    return float(m.group(1).replace(",", "")) if m else None


def yukseklik(s):
    """'56.1-68.1 m' -> (56.1, 68.1); tek değer -> (x, x). Metre dışı birim -> None."""
    t = s.replace("–", "-").replace("—", "-").replace(" ", "")
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", t)]
    if not nums or ("m" not in t and not re.fullmatch(r"[\d.\-]+", t)):
        return None, None
    if "ft" in t and "m" not in t.replace("ft", ""):
        return None, None
    return min(nums[:2]), max(nums[:2])


def yil(s):
    m = re.search(r"(1[89]\d\d|20\d\d)", s or "")
    return int(m.group(1)) if m else None


def ayristir(dosya, bolumler):
    metin = (W / dosya).read_text()
    basliklar = [(m.start(), m.group(1).strip()) for m in re.finditer(r"^==\s*([^=].*?)\s*==\s*$", metin, flags=re.M)]
    kayitlar, sorunlar = [], []
    for bas, rows in tablolar(metin):
        bolum = [b for p, b in basliklar if p < bas]
        bolum = bolum[-1] if bolum else "?"
        if bolum not in bolumler:
            continue
        tip = bolumler[bolum]
        tasima = {}  # rowspan taşımaları: sütun -> (kalan, değer)
        for r in rows:
            cells, ci, src = [], 0, list(r)
            while src or any(k >= len(cells) for k in tasima):
                if ci in tasima:
                    kalan, val = tasima[ci]
                    cells.append(val)
                    tasima[ci] = (kalan - 1, val)
                    if kalan - 1 <= 0:
                        del tasima[ci]
                elif src:
                    attr, val = attr_ayir(src.pop(0))
                    rs = re.search(r'rowspan="?(\d+)', attr)
                    if rs and int(rs.group(1)) > 1:
                        tasima[ci] = (int(rs.group(1)) - 1, val)
                    cells.append(val)
                else:
                    break
                ci += 1
            c = [temizle(x) for x in cells]
            if len(c) < 11 or not c[0]:
                sorunlar.append({"dosya": dosya, "bolum": bolum, "neden": f"{len(c)} hücre", "ham": c[:3]})
                continue
            ilk = c[-2] if tip != "test" else c[-2]
            son = c[-1]
            hmin, hmax = yukseklik(c[3])
            lk = re.search(r"\[\[([^|\]]+)", cells[0])
            k = {
                "ad": c[0], "makale": lk.group(1).strip() if lk else None, "ulke": c[1], "uretici": c[2], "yukseklik_ham": c[3],
                "yukseklik_min_m": hmin, "yukseklik_max_m": hmax,
                "leo_kg_ham": c[4], "leo_kg": sayi(c[4]), "gto_kg_ham": c[5],
                "yeniden_kullanim": c[7],
                "firlatma_ham": c[8], "firlatma": sayi(c[8]),
                "ilk_ucus": yil(ilk), "son_ucus": yil(son), "durum": tip,
                "kaynak": f"en.wikipedia.org/wiki/{dosya[:-4]} §{bolum}",
            }
            if hmin is None:
                sorunlar.append({"dosya": dosya, "ad": c[0], "neden": "yükseklik ayrıştırılamadı", "ham": c[3]})
            kayitlar.append(k)
    return kayitlar, sorunlar


def main():
    k1, s1 = ayristir("Comparison_of_orbital_launch_systems.txt",
                      {"Current rockets": "aktif", "Rockets in flight testing": "test"})
    k2, s2 = ayristir("Comparison_of_retired_orbital_launch_systems.txt",
                      {"Retired rockets": "emekli", "Retired Atlas rockets": "emekli",
                       "Retired Delta rockets": "emekli", "Retired Thor rockets": "emekli"})
    kayit, gor = [], set()
    for k in k1 + k2:  # rowspan devam satırları (aynı roketin yük varyantı) tekrar sayılmaz
        if (k["ad"], k["durum"]) in gor:
            continue
        gor.add((k["ad"], k["durum"]))
        kayit.append(k)
    erisim = (KOK / "erisim_zamani.txt").read_text().strip()
    json.dump({"erisim": erisim, "kayitlar": kayit, "sorunlar": s1 + s2},
              open(KOK / "roketler.json", "w"), ensure_ascii=False, indent=1)
    print(len(kayit), "roket;", len(s1 + s2), "sorun")


if __name__ == "__main__":
    main()


# ---- İkinci kaynak: her roketin kendi Wikipedia makalesindeki "Infobox rocket" (çapraz kontrol + çap/kütle) ----
BIRIM = {"m": 1.0, "ft": 0.3048, "in": 0.0254, "mm": 0.001, "cm": 0.01,
         "kg": 1.0, "t": 1000.0, "lb": 0.45359237, "ST": 907.18474, "LT": 1016.0469}


def olcu(deger, tur):
    """'{{cvt|363|ft|order=flip}}' / '{{convert|3.9|m}}' / '70 m (230 ft)' -> SI değer listesi (aralıksa 2 değer)."""
    s = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", deger, flags=re.S)
    m = re.search(r"\{\{\s*(?:cvt|convert)\s*\|([^}]*)\}\}", s, flags=re.I)
    if m:
        p = [x.strip() for x in m.group(1).split("|") if "=" not in x]
        vals, birim = [], None
        i = 0
        while i < len(p):
            x = p[i].replace(",", "")
            if re.fullmatch(r"-?\d+(\.\d+)?", x):
                vals.append(float(x))
            elif x in ("to", "-", "–", "and", "x"):
                pass
            elif x in BIRIM and birim is None:
                birim = x
                # 'ft|8|in' gibi bileşik: ikinci sayı inç
                if x == "ft" and i + 2 < len(p) and re.fullmatch(r"\d+(\.\d+)?", p[i + 1]) and p[i + 2] == "in":
                    vals[-1] += float(p[i + 1]) / 12
                    i += 2
                if len(vals) >= 1 and not (i + 1 < len(p) and p[i + 1] in ("to", "-", "–")):
                    break
            i += 1
        if vals and birim:
            return [v * BIRIM[birim] for v in vals[:2]], "cvt"
        return None, "cvt-ayrismadi"
    t = temizle(s)
    m = re.search(r"(\d[\d,]*(?:\.\d+)?)\s*(?:[-–]\s*(\d[\d,]*(?:\.\d+)?)\s*)?(m|kg|t|tonnes|ft|lb)\b", t)
    if m:
        b = {"tonnes": "t"}.get(m.group(3), m.group(3))
        vals = [float(m.group(1).replace(",", ""))] + ([float(m.group(2).replace(",", ""))] if m.group(2) else [])
        if (tur == "mass") != (b in ("kg", "t", "lb")):
            return None, "birim-uyusmaz"
        return [v * BIRIM[b] for v in vals], "duz"
    return None, "yok"


def infobox(metin):
    """İlk {{Infobox rocket ...}} şablonunun üst düzey height/diameter/mass alanları (aşama blokları hariç)."""
    i = re.search(r"\{\{\s*Infobox rocket", metin, flags=re.I)
    if not i:
        return None
    d, j = 0, i.start()
    while j < len(metin):
        if metin.startswith("{{", j):
            d += 1; j += 2; continue
        if metin.startswith("}}", j):
            d -= 1; j += 2
            if d == 0:
                break
            continue
        j += 1
    govde = metin[i.start():j]
    # yalnızca derinlik-1 satırları: iç şablonları (aşama, yük) maskele
    ust, d2, buf = [], 0, ""
    for ch_i in range(len(govde)):
        pass
    alanlar = {}
    derinlik = 0
    satir = ""
    k = 0
    while k < len(govde):
        if govde.startswith("{{", k):
            derinlik += 1; satir += "{{"; k += 2; continue
        if govde.startswith("}}", k):
            derinlik -= 1; satir += "}}"; k += 2; continue
        ch = govde[k]
        if ch == "|" and derinlik == 1 and not satir.count("[[") > satir.count("]]"):
            m = re.match(r"\s*(height|diameter|mass)\s*=(.*)$", satir, flags=re.S)
            if m and m.group(1) not in alanlar:
                alanlar[m.group(1)] = m.group(2).strip()
            satir = ""
        else:
            satir += ch
        k += 1
    m = re.match(r"\s*(height|diameter|mass)\s*=(.*)$", satir, flags=re.S)
    if m and m.group(1) not in alanlar:
        alanlar[m.group(1)] = m.group(2).strip()
    return alanlar


def infobox_ekle():
    yol = KOK / "roketler.json"
    d = json.load(open(yol))
    for k in d["kayitlar"]:
        k["makale_olcu"] = None
        if not k.get("makale"):
            continue
        f = KOK / "wiki_roket" / (k["makale"].replace(" ", "_").replace("/", "_") + ".txt")
        if not f.exists():
            continue
        ib = infobox(f.read_text())
        if ib is None:
            k["makale_olcu"] = {"durum": "infobox-yok"}
            continue
        r = {"durum": "ok"}
        for alan in ("height", "diameter", "mass"):
            v, how = olcu(ib.get(alan, ""), alan) if ib.get(alan) else (None, "yok")
            r[alan] = v
            r[alan + "_ham"] = temizle(ib.get(alan, ""))[:120]
        k["makale_olcu"] = r
    json.dump(d, open(yol, "w"), ensure_ascii=False, indent=1)
    return d


if __name__ == "__main__":
    infobox_ekle()
