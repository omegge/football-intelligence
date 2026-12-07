"""U7 (şehir tahliyesi) — OpenStreetMap'ten şehir çıkış kapasitesi.

Kaynak: BBBike şehir kesitleri (download.bbbike.org, GeoPackage = ogr2ogr OSM sürücüsü), © OpenStreetMap katkıcıları (ODbL).
Yöntem (yalnızca standart kütüphane + numpy):
  1. Şehrin idari sınırı (multipolygons, boundary=administrative, osm_id verilir) WKB'den okunur.
  2. highway ∈ {motorway, trunk, primary} (+ _link'ler hariç) çizgilerinin her düğümü için "sınırın içinde mi" (ışın atma, enlem kovaları).
  3. Ardışık iki düğümün içerisi→dışarısı değiştiği her yer bir sınır geçişidir.
     - oneway=yes (ya da motorway varsayılanı): yalnızca çizgi yönünde İÇ→DIŞ geçişler sayılır; oneway=-1 ters çevrilir.
     - çift yönlü: her geçiş bir çıkıştır; dışarı giden şerit = lanes/2 (yuvarlama aşağı, en az 1).
     - lanes etiketi yoksa varsayılan: tek yönlü taşıt yolunda 2 (motorway/trunk) ya da 1 (primary); çift yönlüde yön başına 1.
       Varsayılan kullanılan şerit oranı ayrıca raporlanır.
  4. Sıyırma testi (ana filtre): çıkıştan sonra aynı yol (ref ya da ad) gidiş yönünde 10 km içinde bölgeye geri giriyorsa çıkış sayılmaz
     (sınırı sıyıran çevre yolları, ör. M25). Karşı yöndeki şerit geri giriş sayılmaz. İlk sürümdeki "radyal" açı testi (merkezden dışarı
     vektörle ≤ 60°) yalnızca karşılaştırma için raporlanır: Manhattan testinde George Washington ve Williamsburg köprülerini yanlışlıkla eliyordu.
     Ham sayılar da raporlanır. secondary/tertiary yollar ayrı sınıf olarak (duyarlılık) raporlanır.
  5. Raylı geçişler bilgi amaçlı sayılır (railway=rail, subway, light_rail).
Çıktı: hesap/referans/indirilen_u7/cikis_<sehir>.json
Çalıştır: python3 hesap/u7_veri.py <BBBikeAdı> <osm_relation_id[,id2,...]> <kisa_ad>
"""
import json, os, re, sqlite3, struct, sys, time
from collections import defaultdict
import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OSM = os.path.join(KOK, "hesap", "referans", "indirilen_u7", "osm")
SINIF = ("motorway", "trunk", "primary", "secondary", "tertiary")
ANA = ("motorway", "trunk", "primary")   # ana senaryo; secondary/tertiary duyarlılık için ayrı raporlanır
SIYIRMA_KM = 10.0
RAY = ("rail", "subway", "light_rail")


# ---------- GeoPackage WKB ----------
def wkb(blob):
    """GPKG geometri blob'u → ('Polygon'|'MultiPolygon'|'LineString'|'MultiLineString', koordinatlar)."""
    b = bytes(blob)
    assert b[:2] == b"GP"
    flags = b[3]; env = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(flags >> 1) & 7]
    return _wkb(memoryview(b)[8 + env:], 0)[0]


def _wkb(m, o):
    bo = "<" if m[o] == 1 else ">"; t = struct.unpack_from(bo + "I", m, o + 1)[0] % 1000; o += 5
    if t == 2:
        n = struct.unpack_from(bo + "I", m, o)[0]; o += 4
        a = np.frombuffer(m, dtype=bo + "f8", count=2 * n, offset=o).reshape(n, 2); return ("LineString", a.copy()), o + 16 * n
    if t == 3:
        nr = struct.unpack_from(bo + "I", m, o)[0]; o += 4; halkalar = []
        for _ in range(nr):
            n = struct.unpack_from(bo + "I", m, o)[0]; o += 4
            halkalar.append(np.frombuffer(m, dtype=bo + "f8", count=2 * n, offset=o).reshape(n, 2).copy()); o += 16 * n
        return ("Polygon", halkalar), o
    if t in (5, 6):
        k = struct.unpack_from(bo + "I", m, o)[0]; o += 4; parca = []
        for _ in range(k):
            g, o = _wkb(m, o); parca.append(g[1])
        return (("MultiLineString" if t == 5 else "MultiPolygon"), parca), o
    raise ValueError(f"WKB türü {t}")


def etiketler(s):
    return dict(re.findall(r'"([^"]+)"=>"((?:[^"\\]|\\.)*)"', s or ""))


# ---------- nokta-çokgen (ışın atma, enlem kovaları) ----------
class Cokgen:
    def __init__(self, halkalar, kova=0.002):
        e = [np.column_stack([h[:-1], h[1:]]) for h in halkalar]   # x1 y1 x2 y2
        self.E = np.vstack(e); self.k = kova
        self.y0 = self.E[:, [1, 3]].min(); self.kovalar = defaultdict(list)
        lo = np.floor((np.minimum(self.E[:, 1], self.E[:, 3]) - self.y0) / kova).astype(int)
        hi = np.floor((np.maximum(self.E[:, 1], self.E[:, 3]) - self.y0) / kova).astype(int)
        for i, (a, b) in enumerate(zip(lo, hi)):
            for j in range(a, b + 1): self.kovalar[j].append(i)
        self.kovalar = {j: np.array(v) for j, v in self.kovalar.items()}
        self.kutu = (self.E[:, [0, 2]].min(), self.E[:, [1, 3]].min(), self.E[:, [0, 2]].max(), self.E[:, [1, 3]].max())

    def icinde(self, P):
        P = np.asarray(P); sonuc = np.zeros(len(P), bool)
        x0, y0, x1, y1 = self.kutu
        aday = (P[:, 0] >= x0) & (P[:, 0] <= x1) & (P[:, 1] >= y0) & (P[:, 1] <= y1)
        idx = np.nonzero(aday)[0]
        kv = np.floor((P[idx, 1] - self.y0) / self.k).astype(int)
        for j in np.unique(kv):
            e = self.kovalar.get(j)
            if e is None: continue
            pi = idx[kv == j]; E = self.E[e]; px = P[pi, 0][:, None]; py = P[pi, 1][:, None]
            ya, yb = E[None, :, 1], E[None, :, 3]
            kesen = (ya > py) != (yb > py)
            with np.errstate(divide="ignore", invalid="ignore"):
                xk = E[None, :, 0] + (py - ya) * (E[None, :, 2] - E[None, :, 0]) / (yb - ya)
            sonuc[pi] = ((kesen & (xk > px)).sum(1) % 2) == 1
        return sonuc


def sinir(c, rel):
    """rel: tek kimlik ya da virgülle ayrılmış komşu birimler (birleşim; tek-çift kuralı komşu, örtüşmeyen birimlerde doğru çalışır)."""
    adlar, seviyeler, polys = [], [], []
    for rid in str(rel).split(","):
        r = c.execute("select geom,name,admin_level from multipolygons where osm_id=?", (rid,)).fetchone()
        if not r: raise SystemExit(f"sınır {rid} kesitte yok")
        tur, g = wkb(r[0]); polys += g if tur == "MultiPolygon" else [g]
        adlar.append(r[1]); seviyeler.append(r[2])
    halkalar = [h for p in polys for h in p]
    return " + ".join(adlar), ",".join(sorted(set(seviyeler))), halkalar, polys


def alan_km2(polys):
    """Küresel yaklaşım: eşit alanlı (sinüzoidal) yerel izdüşümle shoelace; dış halka + iç halkalar (iç halkalar çıkarılır)."""
    R = 6371.0088; top = 0.0
    for p in polys:
        for i, h in enumerate(p):
            lat0 = np.radians(h[:, 1].mean())
            x = np.radians(h[:, 0]) * np.cos(np.radians(h[:, 1])) * R; y = np.radians(h[:, 1]) * R
            a = abs(np.dot(x[:-1], y[1:]) - np.dot(x[1:], y[:-1])) / 2
            top += a if i == 0 else -a
    return top


def main(bbbike, rel, kisa):
    t0 = time.time()
    gpkg = os.path.join(OSM, f"{bbbike}-geopackage", f"{bbbike}.gpkg")
    c = sqlite3.connect(gpkg)
    ad, seviye, halkalar, polys = sinir(c, rel)
    P = Cokgen(halkalar)
    # kesitin sınırı tamamen kapsadığını doğrula (.poly dosyası)
    kesit = np.array([[float(a) for a in l.split()] for l in open(os.path.join(OSM, f"{bbbike}.poly")).read().split("\n")[2:] if l.strip() and l.strip() not in ("END",)])
    kx0, ky0, kx1, ky1 = kesit[:, 0].min(), kesit[:, 1].min(), kesit[:, 0].max(), kesit[:, 1].max()
    bx0, by0, bx1, by1 = P.kutu
    kapsiyor = bx0 >= kx0 and by0 >= ky0 and bx1 <= kx1 and by1 <= ky1
    satir = c.execute("select osm_id,name,highway,railway,other_tags,geom from lines where highway in (?,?,?,?,?) or railway in (?,?,?)", SINIF + RAY).fetchall()
    satirlar = []
    for osm_id, isim, hw, rw, ot, geom in satir:
        tur, g = wkb(geom); satirlar.append((osm_id, isim, hw, rw, etiketler(ot), [g] if tur == "LineString" else g))
    tarih = open(os.path.join(OSM, f"{bbbike}-geopackage", "README.txt")).read().split("created on: ")[1].split("\n")[0].strip()
    analiz(kisa, rel, ad, seviye, halkalar, polys, satirlar, kapsiyor, bbbike, tarih, "© OpenStreetMap katkıcıları (ODbL), BBBike GeoPackage kesiti", t0)


def sadelestir(h, tol=0.004):
    """Douglas-Peucker (derece cinsinden tolerans): yalnızca harita çizimi için; hesapta kullanılmaz."""
    h = np.asarray(h); tut = np.zeros(len(h), bool); tut[0] = tut[-1] = True; yigin = [(0, len(h) - 1)]
    while yigin:
        a, b = yigin.pop()
        if b <= a + 1: continue
        p, q = h[a], h[b]; d = q - p; L = np.hypot(*d)
        seg = h[a + 1:b] - p
        u = np.abs(seg[:, 0] * d[1] - seg[:, 1] * d[0]) / L if L > 0 else np.hypot(seg[:, 0], seg[:, 1])
        i = int(np.argmax(u))
        if u[i] > tol: tut[a + 1 + i] = True; yigin += [(a, a + 1 + i), (a + 1 + i, b)]
    return h[tut]


def analiz(kisa, rel, ad, seviye, halkalar, polys, satirlar, kapsiyor, kesit, kesit_tarihi, kaynak, t0):
    """Ortak çıkış analizi. satirlar: (osm_id, ad, highway, railway, etiket_sözlüğü, [koordinat dizileri])."""
    P = Cokgen(halkalar)
    # merkez: tüm dış halkaların alan ağırlıklı ağırlık merkezi (yerel düzlem yaklaşımı)
    A = C = 0.0; C = np.zeros(2)
    for p in polys:
        h = p[0]; kx = np.cos(np.radians(h[:, 1].mean())); x, y = h[:, 0] * kx, h[:, 1]
        cr = x[:-1] * y[1:] - x[1:] * y[:-1]; a = cr.sum() / 2
        if abs(a) < 1e-15: continue
        cx = ((x[:-1] + x[1:]) * cr).sum() / (6 * a) / kx; cy = ((y[:-1] + y[1:]) * cr).sum() / (6 * a)
        A += abs(a); C += abs(a) * np.array([cx, cy])
    merkez = C / A
    gecis = []; giris = []; ray = defaultdict(int)
    for osm_id, isim, hw, rw, tg, cizgiler in satirlar:
        for L in cizgiler:
            if len(L) < 2: continue
            ic = P.icinde(L)
            d = np.nonzero(ic[:-1] != ic[1:])[0]
            if not len(d): continue
            if rw in RAY and not hw:
                ray[rw] += len(d); continue
            if hw not in SINIF: continue
            ow = tg.get("oneway", "yes" if hw == "motorway" else "no")
            tek = ow in ("yes", "1", "true", "-1")
            ters = ow == "-1"
            lanes = tg.get("lanes"); varsayilan = False
            try: lanes = int(float(lanes.split(";")[0]))
            except Exception: lanes = None
            for i in d:
                cikis = ic[i] and not ic[i + 1]       # çizgi yönünde içeriden dışarı
                if tek and cikis == ters:            # içeri akan tek yönlü taşıt yolu: yalnızca sıyırma testi için kaydedilir
                    a, b = (L[i], L[i + 1]) if not ters else (L[i + 1], L[i]); kx = np.cos(np.radians(b[1]))
                    giris.append(dict(grup=tg.get("ref") or isim or osm_id, lon=float(b[0]), lat=float(b[1]), v=((b[0] - a[0]) * kx, b[1] - a[1])))
                    continue
                if tek:
                    if lanes is None: n = 2 if hw in ("motorway", "trunk") else 1; varsayilan = True
                    else: n = lanes
                else:
                    if lanes is None: n = 1; varsayilan = True
                    else: n = max(1, lanes // 2)
                # yön: taşıtın gidiş yönü ile merkezden dışarı vektörü arasındaki açı (çevre yollarını ayırmak için)
                a, b = (L[i], L[i + 1]) if not (tek and ters) else (L[i + 1], L[i])
                if not tek and not cikis: a, b = L[i + 1], L[i]
                kx = np.cos(np.radians(b[1]))
                v = np.array([(b[0] - a[0]) * kx, b[1] - a[1]]); r = np.array([(b[0] - merkez[0]) * kx, b[1] - merkez[1]])
                cos = float(v @ r / (np.linalg.norm(v) * np.linalg.norm(r) + 1e-12))
                if not tek:   # çift yönlü yol: her geçiş aynı zamanda bir giriş noktasıdır (ters yönde)
                    giris.append(dict(grup=tg.get("ref") or isim or osm_id, lon=float(L[i + 1, 0]), lat=float(L[i + 1, 1]), v=(-v[0], -v[1]), cift=True))
                gecis.append(dict(grup=tg.get("ref") or isim or osm_id, v=(float(v[0]), float(v[1])), radyal=cos >= 0.5, cos=round(cos, 2), osm_id=osm_id, ad=isim, ref=tg.get("ref"), sinif=hw, tek_yon=tek, serit=n, varsayilan=varsayilan,
                                  kopru=tg.get("bridge") not in (None, "no"), tunel=tg.get("tunnel") not in (None, "no"),
                                  lon=round(float(L[i + 1, 0]), 5), lat=round(float(L[i + 1, 1]), 5)))
    # Sıyırma testi: çıkıştan sonra AYNI yol (ref/ad) gidiş yönünde SIYIRMA_KM içinde bölgeye geri giriyorsa bu çıkış kapasite katmaz.
    # Karşı yöndeki şerit (köprünün dönüş yolu) yönü ters olduğu için (cos<0) geri giriş sayılmaz.
    def km(a, b):
        kx = np.cos(np.radians((a["lat"] + b["lat"]) / 2)); return 111.2 * np.hypot((a["lon"] - b["lon"]) * kx, a["lat"] - b["lat"])
    for x in gecis:
        vx = np.array(x["v"]); x["siyirma"] = False
        for n in giris:
            if n["grup"] != x["grup"]: continue
            d = km(x, n)
            if d < 0.05 or d > SIYIRMA_KM: continue
            kx = np.cos(np.radians(x["lat"])); w = np.array([(n["lon"] - x["lon"]) * kx, n["lat"] - x["lat"]])
            ayni_yon = float(vx @ np.array(n["v"])) / (np.linalg.norm(vx) * np.linalg.norm(n["v"]) + 1e-12)
            asagi = float(vx @ w) > 0
            if ayni_yon > -0.5 and asagi: x["siyirma"] = True; break
    for x in gecis: x.pop("v"); x.pop("grup")
    ozet = {}
    for s in SINIF:
        g = [x for x in gecis if x["sinif"] == s]
        r = [x for x in g if not x["siyirma"]]
        ozet[s] = dict(gecis=len(r), serit=sum(x["serit"] for x in r), varsayilan_serit=sum(x["serit"] for x in r if x["varsayilan"]),
                       ham_gecis=len(g), ham_serit=sum(x["serit"] for x in g),
                       radyal_gecis=sum(x["radyal"] for x in g), radyal_serit=sum(x["serit"] for x in g if x["radyal"]))
    # Harita için iskelet: sınırın içindeki motorway/trunk çizgileri (sadeleştirilmiş; hesapta kullanılmaz)
    iskelet = []
    for _, _, hw, _, _, parcalar in satirlar:
        if hw not in ("motorway", "trunk"): continue
        for g in parcalar:
            g = np.asarray(g)[:, :2]; ic = P.icinde(g)
            for a, b in _diziler(ic):
                q = sadelestir(g[a:b], 0.003)
                if len(q) >= 2: iskelet.append([[round(float(x), 3), round(float(y), 3)] for x, y in q])
    out = dict(sehir=kisa, kesit=kesit, sinir=dict(osm_relation=rel, ad=ad, admin_level=seviye, alan_km2=round(alan_km2(polys), 1),
               kesit_sinirlari_kapsiyor=bool(kapsiyor)),
               kaynak=kaynak, kesit_tarihi=kesit_tarihi,
               merkez=[round(float(merkez[0]), 4), round(float(merkez[1]), 4)], ozet=ozet, ray_gecis=dict(ray), gecisler=gecis,
               sinir_cizgi=[[[round(float(x), 4), round(float(y), 4)] for x, y in sadelestir(p[0])] for p in polys
                            if np.ptp(p[0][:, 0]) + np.ptp(p[0][:, 1]) > 0.03], sure_sn=round(time.time() - t0, 1))
    json.dump(out, open(os.path.join(KOK, "hesap", "referans", "indirilen_u7", f"cikis_{kisa}.json"), "w"), ensure_ascii=False, indent=1)
    # harita iskeleti ayrı ve git dışı (büyük); video verisine km cinsinden sadeleştirilmiş yol dizgesi olarak girer
    os.makedirs(os.path.join(KOK, "hesap", "referans", "indirilen_u7", "iskelet"), exist_ok=True)
    json.dump(iskelet, open(os.path.join(KOK, "hesap", "referans", "indirilen_u7", "iskelet", f"{kisa}.json"), "w"), separators=(",", ":"))
    print(json.dumps({k: v for k, v in out.items() if k != "gecisler"}, ensure_ascii=False))


# ---------- PBF akışından (hesap/u7_pbf.py) çıkarılan veriyle ----------
def halka_kur(parcalar):
    """Düğüm kimliği dizilerini uç noktalarından birleştirip kapalı halkalar yapar. Dönüş: (halkalar, açık_kalan_sayısı)."""
    kalan = [list(p) for p in parcalar if len(p) >= 2]; halkalar = []; acik = 0
    while kalan:
        h = kalan.pop()
        while h[0] != h[-1]:
            for i, q in enumerate(kalan):
                if q[0] == h[-1]: h += q[1:]
                elif q[-1] == h[-1]: h += q[::-1][1:]
                elif q[-1] == h[0]: h = q + h[1:]
                elif q[0] == h[0]: h = q[::-1] + h[1:]
                else: continue
                kalan.pop(i); break
            else:
                acik += 1; break
        if h[0] == h[-1] and len(h) >= 4: halkalar.append(h)
    return halkalar, acik


def pbf_main(pkl, rel, kisa):
    import pickle
    t0 = time.time(); D = pickle.load(open(pkl, "rb"))
    ids, lon, lat = D["dugum"]

    def koord(refs):
        i = np.searchsorted(ids, refs); i[i >= len(ids)] = 0; var = ids[i] == refs
        return np.column_stack([lon[i], lat[i]]), var

    iliski = {r[0]: r for r in D["iliskiler"]}
    adlar, seviyeler, polys, eksik_uye, acik_top = [], [], [], 0, 0
    for rid in str(rel).split(","):
        if int(rid) not in iliski: raise SystemExit(f"ilişki {rid} akışta yok")
        _, tg, uyeler = iliski[int(rid)]; adlar.append(tg.get("name")); seviyeler.append(tg.get("admin_level"))
        for rol in ("outer", "inner"):
            parca = []
            for m, r in uyeler:
                if (r or "outer") != rol and not (rol == "outer" and r == ""): continue
                if m not in D["yollar"]: eksik_uye += 1; continue
                parca.append([int(x) for x in D["yollar"][m][0]])
            hk, acik = halka_kur(parca); acik_top += acik
            for h in hk:
                xy, var = koord(np.array(h, np.int64))
                if not var.all(): eksik_uye += 1; continue
                if rol == "outer": polys.append([xy])
                else:   # iç halkayı içeren dış halkaya ekle
                    for p in polys:
                        if Cokgen([p[0]]).icinde(xy[:1])[0]: p.append(xy); break
    if not polys: raise SystemExit("sınır halkası kurulamadı")
    halkalar = [h for p in polys for h in p]
    satirlar = []
    for wid, (refs, tg) in D["yollar"].items():
        if tg is None: continue
        xy, var = koord(refs)
        # kutu içinde kesintisiz düğüm dizileri (kutu dışındaki düğümler bilinmiyor)
        cizgiler = [xy[a:b] for a, b in _diziler(var)]
        satirlar.append((wid, tg.get("name"), tg.get("highway"), tg.get("railway"), tg, cizgiler))
    # kapsama: sınır bütün üyeleriyle kuruldu mu, kutu sınırın en az 0,05° dışına taşıyor mu
    bx = np.vstack([p[0] for p in polys]); kutu = D["kutular"][kisa.split("_")[0]] if kisa.split("_")[0] in D["kutular"] else list(D["kutular"].values())[0]
    kapsiyor = eksik_uye == 0 and acik_top == 0 and bx[:, 0].min() - 0.05 >= kutu[0] and bx[:, 1].min() - 0.05 >= kutu[1] and bx[:, 0].max() + 0.05 <= kutu[2] and bx[:, 1].max() + 0.05 <= kutu[3]
    print(f"sınır: {len(polys)} dış halka, eksik üye {eksik_uye}, açık parça {acik_top}, kapsıyor {kapsiyor}", file=sys.stderr)
    analiz(kisa, rel, " + ".join(str(a) for a in adlar), ",".join(sorted({str(x) for x in seviyeler})), halkalar, polys, satirlar, kapsiyor,
           D["url"].rsplit("/", 1)[-1], D.get("tarih", "bkz. akış başlığı"), "© OpenStreetMap katkıcıları (ODbL), BBBike bölge PBF dosyası (akışla okundu)", t0)


def _diziler(var):
    i = 0; n = len(var)
    while i < n:
        if not var[i]: i += 1; continue
        j = i
        while j < n and var[j]: j += 1
        if j - i >= 2: yield i, j
        i = j


if __name__ == "__main__":
    if sys.argv[1] == "pbf": pbf_main(sys.argv[2], sys.argv[3], sys.argv[4])
    else: main(sys.argv[1], sys.argv[2], sys.argv[3])
