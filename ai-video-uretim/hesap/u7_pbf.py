"""U7 — OSM PBF akış okuyucu (standart kütüphane + numpy + kurulu google.protobuf/upb; yeni paket yok).

Neden: BBBike şehir kesitleri Moskova, İstanbul, Mexico City, Los Angeles ve Tokyo'nun idari sınırlarını kapsamıyor.
BBBike'nin bölge dosyaları (download.bbbike.org/osm/planet/sub-planet-daily/, 5–20 GB) kapsıyor ama diske sığmaz:
dosya indirilirken AKIŞ hâlinde okunur; yalnızca hedef kutular içindeki düğümler, bu düğümlere dokunan yollar
(binalar hariç) ve idari sınır ilişkileri saklanır.

PBF biçimi (wiki.openstreetmap.org/wiki/PBF_Format): [4 bayt uzunluk][BlobHeader][Blob(zlib)] dizisi;
önce düğüm blokları, sonra yol blokları, sonra ilişki blokları (Sort.Type_then_ID). Bloklar işçi süreçlere dağıtılır.
Yol bloklarında "kutudaki bir düğüme dokunuyor mu" testi için kutu düğüm kümesi gerekir: ilk yol bloğu görülünce
o ana kadarki düğümler toplanır, işçi havuzu bu kümeyle yeniden kurulur ve yol blokları yeniden işlenir.

Kullanım:
  python3 -I hesap/u7_pbf.py kutu <url>
  python3 -I hesap/u7_pbf.py ayikla <url> <cikti.pkl> <ad:lon0,lat0,lon1,lat1> [...]
"""
import itertools, multiprocessing as mp, os, pickle, struct, sys, tempfile, time, urllib.request, zlib
import numpy as np
from google.protobuf import descriptor_pb2, descriptor_pool, message_factory

# ---------- osmformat.proto / fileformat.proto (yalnız gereken alanlar) ----------
_F = descriptor_pb2.FieldDescriptorProto
_TIP = dict(i64=_F.TYPE_INT64, s64=_F.TYPE_SINT64, i32=_F.TYPE_INT32, u32=_F.TYPE_UINT32, byt=_F.TYPE_BYTES, str=_F.TYPE_STRING)
_MSJ = {
    "BlobHeader": [("type", 1, "str", 0), ("indexdata", 2, "byt", 0), ("datasize", 3, "i32", 0)],
    "Blob": [("raw", 1, "byt", 0), ("raw_size", 2, "i32", 0), ("zlib_data", 3, "byt", 0)],
    "HeaderBBox": [("left", 1, "s64", 0), ("right", 2, "s64", 0), ("top", 3, "s64", 0), ("bottom", 4, "s64", 0)],
    "HeaderBlock": [("bbox", 1, "msg:HeaderBBox", 0), ("required_features", 4, "str", 1), ("osmosis_replication_timestamp", 32, "i64", 0)],
    "StringTable": [("s", 1, "byt", 1)],
    "DenseNodes": [("id", 1, "s64", 2), ("lat", 8, "s64", 2), ("lon", 9, "s64", 2)],
    "Way": [("id", 1, "i64", 0), ("keys", 2, "u32", 2), ("vals", 3, "u32", 2), ("refs", 8, "s64", 2)],
    "Relation": [("id", 1, "i64", 0), ("keys", 2, "u32", 2), ("vals", 3, "u32", 2), ("roles_sid", 8, "i32", 2),
                 ("memids", 9, "s64", 2), ("types", 10, "i32", 2)],
    "PrimitiveGroup": [("dense", 2, "msg:DenseNodes", 0), ("ways", 3, "msg:Way", 1), ("relations", 4, "msg:Relation", 1)],
    "PrimitiveBlock": [("stringtable", 1, "msg:StringTable", 0), ("primitivegroup", 2, "msg:PrimitiveGroup", 1),
                       ("granularity", 17, "i32", 0), ("lat_offset", 19, "i64", 0), ("lon_offset", 20, "i64", 0)],
}


def _siniflar():
    fd = descriptor_pb2.FileDescriptorProto(name="u7osm.proto", package="u7osm", syntax="proto2")
    for ad, alanlar in _MSJ.items():
        m = fd.message_type.add(name=ad)
        for fad, no, tip, tekrar in alanlar:
            f = m.field.add(name=fad, number=no)
            f.label = _F.LABEL_REPEATED if tekrar else _F.LABEL_OPTIONAL
            if tip.startswith("msg:"): f.type = _F.TYPE_MESSAGE; f.type_name = ".u7osm." + tip[4:]
            else: f.type = _TIP[tip]
            if tekrar == 2: f.options.packed = True
    havuz = descriptor_pool.DescriptorPool(); havuz.Add(fd)
    return {ad: message_factory.GetMessageClass(havuz.FindMessageTypeByName("u7osm." + ad)) for ad in _MSJ}


M = _siniflar()


# ---------- blob akışı ----------
class Akis:
    def __init__(self, url, bayt_siniri=None):
        h = {"User-Agent": "ComputedScienceResearch/1.0 (one-off research read)"}
        if bayt_siniri: h["Range"] = f"bytes=0-{bayt_siniri}"
        self.r = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=300)
        self.okunan = 0

    def oku(self, n):
        parcalar = []
        while n:
            p = self.r.read(n)
            if not p: raise EOFError
            parcalar.append(p); n -= len(p); self.okunan += len(p)
        return b"".join(parcalar)

    def __iter__(self):
        """(tür, ham blob baytları) — açma işçide yapılır."""
        while True:
            try: L = struct.unpack(">I", self.oku(4))[0]
            except EOFError: return
            bh = M["BlobHeader"].FromString(self.oku(L))
            yield bh.type, self.oku(bh.datasize)


def ac(blob_bayt):
    b = M["Blob"].FromString(blob_bayt)
    if b.HasField("raw"): return b.raw
    if b.HasField("zlib_data"): return zlib.decompress(b.zlib_data)
    raise ValueError("desteklenmeyen sıkıştırma (yalnız raw/zlib)")


def baslik(ham):
    h = M["HeaderBlock"].FromString(ham); bb = h.bbox
    return dict(kutu=(bb.left / 1e9, bb.bottom / 1e9, bb.right / 1e9, bb.top / 1e9), ozellik=list(h.required_features),
                replikasyon_zamani=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(h.osmosis_replication_timestamp)) if h.osmosis_replication_timestamp else None)


def baslik_kutusu(url):
    for tur, b in Akis(url, bayt_siniri=1 << 20):
        return baslik(ac(b))


# ---------- işçi ----------
YOL_SINIF = {"motorway", "trunk", "primary", "secondary", "tertiary"}
RAY = {"rail", "subway", "light_rail"}
_K = None; _IDS = None


def _baslat(kutular, ids_yolu):
    global _K, _IDS
    _K = np.array(kutular, float)
    _IDS = np.load(ids_yolu, mmap_mode="r") if ids_yolu else None


def _blok(ham_blob):
    """Dönüş: (düğümler, yollar, ilişkiler, yol_var_mı)."""
    pb = M["PrimitiveBlock"].FromString(ac(ham_blob))
    st = [s.decode("utf-8", "replace") for s in pb.stringtable.s]
    gran, lo, la = pb.granularity or 100, pb.lon_offset, pb.lat_offset
    nd = []; yl = []; il = []; yol_var = False
    for g in pb.primitivegroup:
        if len(g.dense.id):
            ids = np.cumsum(np.array(g.dense.id, np.int64))
            lat = (la + gran * np.cumsum(np.array(g.dense.lat, np.int64))) * 1e-9
            lon = (lo + gran * np.cumsum(np.array(g.dense.lon, np.int64))) * 1e-9
            ic = np.zeros(len(ids), bool)
            for x0, y0, x1, y1 in _K: ic |= (lon >= x0) & (lon <= x1) & (lat >= y0) & (lat <= y1)
            if ic.any(): nd.append((ids[ic], lon[ic], lat[ic]))
        if len(g.ways):
            yol_var = True
            if _IDS is None: continue                               # düğüm evresi: yollar sonra yeniden işlenecek
            ws = g.ways
            uz = np.fromiter((len(w.refs) for w in ws), np.int64, len(ws))
            d = np.fromiter(itertools.chain.from_iterable(w.refs for w in ws), np.int64, int(uz.sum()))
            cs = np.cumsum(d); bas = np.concatenate(([0], np.cumsum(uz)[:-1]))
            once = np.where(bas > 0, cs[np.maximum(bas - 1, 0)], 0)
            refs = cs - np.repeat(once, uz)                         # yol içi delta çözümü
            if len(_IDS) and len(refs):
                i = np.searchsorted(_IDS, refs); i[i >= len(_IDS)] = 0
                var = (_IDS[i] == refs).astype(np.int64)
                hit = np.add.reduceat(var, bas); hit[uz == 0] = 0
            else: hit = np.zeros(len(ws), np.int64)
            for j in np.nonzero(hit)[0]:
                w = ws[int(j)]; tg = {st[k]: st[v] for k, v in zip(w.keys, w.vals)}
                if "building" in tg or "building:part" in tg: continue     # yalnız binalar atılır (bellek)
                ilgi = tg.get("highway") in YOL_SINIF or tg.get("railway") in RAY
                yl.append((w.id, refs[bas[j]:bas[j] + uz[j]].copy(), tg if ilgi else None))
        for r in g.relations:
            tg = {st[k]: st[v] for k, v in zip(r.keys, r.vals)}
            if tg.get("boundary") != "administrative": continue
            mids = np.cumsum(np.array(r.memids, np.int64))
            il.append((r.id, tg, [(int(m), st[ro]) for m, ro, ty in zip(mids, r.roles_sid, r.types) if ty == 1]))
    return nd, yl, il, yol_var


def ayikla(url, cikti, kutular, isci=4, parti=48):
    t0 = time.time(); ak = Akis(url); tarih = None; son = 0
    nd = []; yollar = {}; iliskiler = []; sayac = dict(blok=0)
    K = list(kutular.values()); tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(cikti))); ids_yolu = None
    havuz = mp.Pool(isci, _baslat, (K, None)); evre = "dugum"; bekleyen = []      # (ham blob, AsyncResult)

    def isle(liste):
        nonlocal havuz, evre, ids_yolu
        yeniden = []
        for b, x in liste:
            n, y, i, yv = x.get()
            if evre == "dugum" and yv:
                yeniden.append(b); continue
            if yeniden: yeniden.append(b); continue
            nd.extend(n); iliskiler.extend(i)
            for wid, refs, tg in y: yollar[wid] = (refs, tg)
        if yeniden:   # evre geçişi: kutu düğüm kümesini yaz, havuzu kur, yol bloklarını yeniden işle
            ids = np.unique(np.concatenate([q[0] for q in nd])) if nd else np.zeros(0, np.int64)
            ids_yolu = os.path.join(tmp, "ids.npy"); np.save(ids_yolu, ids)
            havuz.close(); havuz.join(); havuz = mp.Pool(isci, _baslat, (K, ids_yolu)); evre = "yol"
            isle([(b, havuz.apply_async(_blok, (b,))) for b in yeniden])

    for tur, b in ak:
        if tur == "OSMHeader": tarih = baslik(ac(b))["replikasyon_zamani"]; continue
        if tur != "OSMData": continue
        sayac["blok"] += 1
        bekleyen.append((b, havuz.apply_async(_blok, (b,))))
        if len(bekleyen) >= parti: isle(bekleyen); bekleyen = []
        if time.time() - son > 60:
            son = time.time()
            print(f"[{time.strftime('%H:%M:%S')}] evre {evre} blok {sayac['blok']} indirilen {ak.okunan/1e9:.2f} GB "
                  f"kutu düğümü {sum(len(q[0]) for q in nd)/1e6:.1f}M yol {len(yollar)} ilişki {len(iliskiler)} — {time.time()-t0:.0f} sn", flush=True)
    isle(bekleyen); havuz.close(); havuz.join()
    ids = np.concatenate([q[0] for q in nd]); lon = np.concatenate([q[1] for q in nd]); lat = np.concatenate([q[2] for q in nd])
    s = np.argsort(ids); ids, lon, lat = ids[s], lon[s], lat[s]
    pickle.dump(dict(url=url, tarih=tarih, kutular=kutular, dugum=(ids, lon, lat), yollar=yollar, iliskiler=iliskiler,
                     sayac=dict(sayac, indirilen_gb=round(ak.okunan / 1e9, 2)), sure_sn=round(time.time() - t0)), open(cikti, "wb"), protocol=4)
    if ids_yolu: os.remove(ids_yolu)
    os.rmdir(tmp)
    print("bitti", sayac, f"{ak.okunan/1e9:.2f} GB", round(time.time() - t0), "sn", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "kutu":
        print(baslik_kutusu(sys.argv[2]))
    elif sys.argv[1] == "ayikla":
        k = {}
        for a in sys.argv[4:]:
            ad, c = a.split(":"); k[ad] = tuple(float(x) for x in c.split(","))
        ayikla(sys.argv[2], sys.argv[3], k)
