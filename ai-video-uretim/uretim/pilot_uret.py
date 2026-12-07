"""U1 pilot üretim hattı (uçtan uca, tek komut):
  python3 uretim/pilot_uret.py --dil en --motor kokoro --ses bm_george
  python3 uretim/pilot_uret.py --dil tr --motor chatterbox --ses klon --referans out/tts_karsilastirma/kokoro_bm_george.wav
Aşamalar: TTS (bölüm bölüm) → zamanlama → Whisper hizalama → altyazı eşleme → müzik+SFX → miks (-14 LUFS) → render → mux → SRT → ölçüm kaydı.
Her aşamanın duvar saati ve CPU süresi kayit/uretim_olcum_<id>.json'a yazılır.
"""
from __future__ import annotations
import argparse, difflib, json, os, re, resource, subprocess, sys, time, unicodedata, wave
import numpy as np
from kilit import agir

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOK, "ses"))
from sentez import ambiyans, sfx_whoosh, sfx_impact, sfx_tick, sfx_riser, wav_yaz, PROGRESYONLAR  # noqa: E402
from miks import miksle, lufs_olc  # noqa: E402

PY_TTS = "/root/venvs/tts311/bin/python"
PY_CB = "/root/venvs/cb311/bin/python"
OLCUM: dict = {"asamalar": []}


class Asama:
    def __init__(self, ad): self.ad = ad
    def __enter__(self):
        self.t0 = time.time(); self.r0 = resource.getrusage(resource.RUSAGE_CHILDREN); self.s0 = resource.getrusage(resource.RUSAGE_SELF)
        print(f"▶ {self.ad}", flush=True); return self
    def __exit__(self, *a):
        r1 = resource.getrusage(resource.RUSAGE_CHILDREN); s1 = resource.getrusage(resource.RUSAGE_SELF)
        cpu = (r1.ru_utime - self.r0.ru_utime) + (r1.ru_stime - self.r0.ru_stime) + (s1.ru_utime - self.s0.ru_utime) + (s1.ru_stime - self.s0.ru_stime)
        d = {"asama": self.ad, "duvar_sn": round(time.time() - self.t0, 1), "cpu_sn": round(cpu, 1), "tepe_rss_mb_cocuk": round(r1.ru_maxrss / 1024)}
        OLCUM["asamalar"].append(d); print(f"  ✓ {self.ad}: {d['duvar_sn']} sn (CPU {d['cpu_sn']} sn)", flush=True)


def sure(wav):
    with wave.open(wav) as w: return w.getnframes() / w.getframerate()


def norm(s, dil):
    s = s.replace("’", "'")
    s = s.replace("I", "ı").replace("İ", "i").lower() if dil == "tr" else s.lower()
    s = unicodedata.normalize("NFC", s)
    return re.sub(r"[^\w']", "", s)


def zaman_aktar(hedef: list[str], kaynak: list[str], kaynak_zaman: list[tuple[float, float]], dil: str, bas: float, son: float):
    """hedef sözcüklerine kaynak sözcüklerin zamanlarını aktarır (difflib hizalaması; eşleşmeyen bloklar orantılı dağıtılır)."""
    H = [norm(w, dil) for w in hedef]; K = [norm(w, dil) for w in kaynak]
    out: list = [None] * len(hedef)
    sm = difflib.SequenceMatcher(a=H, b=K, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for d in range(i2 - i1): out[i1 + d] = kaynak_zaman[j1 + d]
        elif i2 > i1:
            if j2 > j1:
                t0, t1 = kaynak_zaman[j1][0], kaynak_zaman[j2 - 1][1]
            else:
                t0 = kaynak_zaman[j1 - 1][1] if j1 > 0 else bas
                t1 = kaynak_zaman[j1][0] if j1 < len(kaynak_zaman) else son
            n = i2 - i1
            for d in range(n): out[i1 + d] = (t0 + (t1 - t0) * d / n, t0 + (t1 - t0) * (d + 1) / n)
    return out


SAYI_SOZ = {
    "en": set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million point and".split()),
    "tr": set("sıfır bir iki üç dört beş altı yedi sekiz dokuz on yirmi otuz kırk elli altmış yetmiş seksen doksan yüz bin milyon virgül".split()),
}


def wer(ref, hyp, dil):
    """Sayılardan bağımsız kelime hata oranı (Levenshtein, saf Python)."""
    tem = lambda x: [w for w in re.sub(r"[^\w\s']", " ", norm_cumle(x, dil)).split() if not re.search(r"\d", w) and w not in SAYI_SOZ[dil]]
    r, h = tem(ref), tem(hyp)
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        onceki, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            gecici = d[j]
            d[j] = min(d[j] + 1, d[j - 1] + 1, onceki + (r[i - 1] != h[j - 1]))
            onceki = gecici
    return d[len(h)] / max(1, len(r))


def cer(ref, hyp, dil):
    """Karakter hata oranı (boşluk ve noktalama yok sayılır): kelime bölünmelerine duyarsız."""
    r = re.sub(r"[^\w]", "", norm_cumle(ref, dil)); h = re.sub(r"[^\w]", "", norm_cumle(hyp, dil))
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        onceki, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            g = d[j]; d[j] = min(d[j] + 1, d[j - 1] + 1, onceki + (r[i - 1] != h[j - 1])); onceki = g
    return d[len(h)] / max(1, len(r))


def norm_cumle(s, dil):
    s = s.replace("’", "'")
    s = s.replace("I", "ı").replace("İ", "i").lower() if dil == "tr" else s.lower()
    return s.replace("'", "") if dil == "tr" else s


def srt_zaman(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def sifir_sureleri_yay(za, en_az=0.04):
    """Eşlenemeyen sözcükler sıfır süre alabiliyor (ör. TR metnindeki İngilizce özel ad). Böyle bir dizi ile
    ardındaki (yoksa önündeki) sözcüğün aralığını eşit paylaştırır; altyazı süre sınırı denetimi için."""
    za = [list(x) for x in za]; i = 0
    while i < len(za):
        if za[i][1] - za[i][0] >= en_az: i += 1; continue
        j = i
        while j < len(za) and za[j][1] - za[j][0] < en_az: j += 1
        a, b = (i, j) if j < len(za) else (max(i - 1, 0), j - 1)
        t0, t1 = za[a][0], za[b][1]; n = b - a + 1
        if t1 - t0 >= en_az * n:
            for k in range(n): za[a + k] = [t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n]
        i = j + 1
    return [tuple(x) for x in za]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dil", required=True); ap.add_argument("--motor", required=True); ap.add_argument("--ses", required=True)
    ap.add_argument("--referans"); ap.add_argument("--senaryo", default="senaryo/u1_pilot.json"); ap.add_argument("--stil", default="gercekci")
    ap.add_argument("--render", action="store_true"); ap.add_argument("--hiz", type=float, default=1.0)
    ap.add_argument("--mevcut-tts", action="store_true", help="TTS ve kalite kapısını atla; önceki koşunun cümle wav'larını ve kapı kaydını kullan")
    ap.add_argument("--tempo", type=float, default=1.0, help="hız parametresi olmayan motorlar (chatterbox) için perdeyi koruyan atempo")
    a = ap.parse_args()
    os.chdir(KOK)
    sen = json.load(open(a.senaryo))
    kimlik = f"{sen['id']}_{a.dil}"
    d = os.path.join("out", kimlik); os.makedirs(d, exist_ok=True)
    t_basla = time.time()
    OLCUM.update({"kimlik": kimlik, "dil": a.dil, "motor": a.motor, "ses": a.ses, "basla": time.strftime("%Y-%m-%dT%H:%M:%S")})
    dil_tts = {"kokoro": "en-gb" if a.ses.startswith("b") else "en-us", "piper": a.dil, "chatterbox": a.dil, "espeak": a.dil}[a.motor]

    # 1) TTS (telaffuz sözlüğü yalnızca seslendirme metnine uygulanır; altyazı değişmez)
    sozluk = json.load(open("senaryo/telaffuz.json")).get(a.dil, {}) if os.path.exists("senaryo/telaffuz.json") else {}
    def tts_metni(m):
        for k, v in sozluk.items(): m = m.replace(k, v)
        return m
    py = PY_CB if a.motor == "chatterbox" else PY_TTS
    def uret(b, tohum, cikti):
        txt = os.path.join(d, f"{b['id']}.txt"); open(txt, "w").write(tts_metni(b[a.dil]["ses"]))
        cmd = [py, "ses/tts.py", a.motor, a.ses, dil_tts, txt, cikti, "--hiz", str(a.hiz)]
        if a.referans: cmd += ["--referans", a.referans]
        if a.motor == "chatterbox": cmd += ["--tohum", str(tohum)]
        with agir("tts"):
            subprocess.run(cmd, check=True, env={**os.environ, "HF_HUB_DISABLE_XET": "1"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    def dinle(wavlar):
        g = os.path.join(d, "kapi_girdi.json"); c = os.path.join(d, "kapi_cikti.json")
        json.dump([{"wav": w, "dil": a.dil} for w in wavlar], open(g, "w"))
        subprocess.run([PY_TTS, "ses/hizala.py", g, c], check=True, env={**os.environ, "HF_HUB_DISABLE_XET": "1"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return [x["duyulan"] for x in json.load(open(c))]
    def cumleler(m):
        return [c.strip() for c in re.split(r"(?<=[.!?])\s+", m) if c.strip()]
    def toplu_uret(isler):
        lj = os.path.join(d, f"toplu_{int(time.time()*1000)}.json"); json.dump(isler, open(lj, "w"), ensure_ascii=False)
        cmd = [py, "ses/tts.py", a.motor, a.ses, dil_tts, lj, "-", "--toplu", "--hiz", str(a.hiz)]
        if a.referans: cmd += ["--referans", a.referans]
        with agir("tts"):
            subprocess.run(cmd, check=True, env={**os.environ, "HF_HUB_DISABLE_XET": "1"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # Kokoro bölüm bazında doğal prozodi verir; Chatterbox cümle bazında daha kararlıdır.
    birim = "cumle" if a.motor == "chatterbox" else "bolum"
    parcalar = {}
    for b in sen["bolumler"]:
        metin = b[a.dil]["ses"]
        parcalar[b["id"]] = [{"ref": c, "metin": tts_metni(c), "cikti": os.path.join(d, f"{b['id']}_{i:02d}.wav"), "tohum": 0}
                             for i, c in enumerate(cumleler(metin) if birim == "cumle" else [metin])]
    hepsi = [x for v in parcalar.values() for x in v]
    onceki = f"kayit/uretim_olcum_{kimlik}_{a.stil}.json"
    if a.mevcut_tts:
        # Eksik cümle wav'ları (ör. telaffuz düzeltmesi için bilerek silinenler) yeniden üretilir ve kalite kapısından geçer.
        eksik = [x for x in hepsi if not os.path.exists(x["cikti"])]
        OLCUM["tts_yeniden_uretilen"] = [os.path.basename(x["cikti"]) for x in eksik]
        print("   yeniden üretilecek cümle:", len(eksik), flush=True)
        OLCUM["tts_kalite"] = json.load(open(onceki)).get("tts_kalite") if os.path.exists(onceki) else None
        OLCUM["tts_yeniden_kullanildi"] = True
    uretilecek = eksik if a.mevcut_tts else hepsi
    with Asama("tts"):
        if uretilecek: toplu_uret([{"metin": x["metin"], "cikti": x["cikti"], "tohum": 0} for x in uretilecek])
    with Asama("tts_kalite_kapisi"):
        esik = 0.08; kalite = {}
        _duy = dict(zip([x["cikti"] for x in uretilecek], dinle([x["cikti"] for x in uretilecek]) if uretilecek else []))
        duy = [_duy.get(x["cikti"], "") for x in hepsi]
        def puan(x, h):
            w = min(wer(x["ref"], h, a.dil), wer(x["metin"], h, a.dil))
            return 0.0 if cer(x["metin"], h, a.dil) <= 0.03 else w
        for x, h in zip(hepsi, duy):
            yeni = x["cikti"] in _duy
            x["wer"] = puan(x, h) if yeni else 0.0; x["denemeler"] = [{"tohum": 0, "wer": round(x["wer"], 3), "duyulan": h}] if yeni else []
        for tur in (1, 2, 3):
            kotu = [x for x in hepsi if x["wer"] > esik and x["cikti"] in _duy] if a.motor == "chatterbox" else []
            if not kotu: break
            adaylar = [{"metin": x["metin"], "cikti": x["cikti"].replace(".wav", f"_t{tur}.wav"), "tohum": tur} for x in kotu]
            toplu_uret(adaylar)
            for x, ad, h in zip(kotu, adaylar, dinle([y["cikti"] for y in adaylar])):
                w2 = puan(x, h); x["denemeler"].append({"tohum": tur, "wer": round(w2, 3), "duyulan": h})
                if w2 < x["wer"]: os.replace(ad["cikti"], x["cikti"]); x["wer"] = w2
        for bid, v in parcalar.items():
            kalite[bid] = [{"cumle": x["ref"][:40], "denemeler": x["denemeler"]} for x in v]
            # bölüm wav'ı: cümleler arası 0,22 sn sessizlik
            import numpy as _np
            parca = []
            for x in v:
                r48 = x["cikti"].replace(".wav", "_m.wav")
                # Chatterbox cümle içinde/sonunda 1–4 sn durak bırakabiliyor: kırp, sonra tempo
                kirp = ("silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.05:stop_periods=-1:stop_duration=0.3:stop_threshold=-40dB:stop_silence=0.3"
                        if a.motor == "chatterbox" else "anull")  # Chatterbox: 0,3 sn'den uzun durakları 0,3 sn'ye indir
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", x["cikti"], "-af", kirp + (f",atempo={a.tempo}" if a.tempo != 1.0 else ""), "-ac", "1", "-ar", "48000", r48], check=True)
                with wave.open(r48) as w: parca.append(_np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(_np.float32) / 32767)
                parca.append(_np.zeros(int(0.22 * 48000)))
            wav_yaz(os.path.join(d, f"{bid}.wav"), _np.concatenate(parca[:-1]), 48000)
        if not a.mevcut_tts:
            OLCUM["tts_kalite"] = kalite
        elif uretilecek:
            OLCUM["tts_kalite_yeniden"] = {k: [c for c in v if c["denemeler"]] for k, v in kalite.items() if any(c["denemeler"] for c in v)}
            print("   yeniden üretilen içinde kötü kalan:", sum(1 for x in uretilecek if x["wer"] > esik), "/", len(uretilecek), flush=True)
            print("   kötü kalan cümle:", sum(1 for x in hepsi if x["wer"] > esik), "/", len(hepsi), flush=True)
        OLCUM["tempo"] = a.tempo

    # 2) Zamanlama + birleştirilmiş ses
    with Asama("zamanlama_ve_birlestirme"):
        SR = 48000; parcalar = []; bolumler = []; t = 0.0
        on, ara, son_pay = 0.6, 0.5, 0.9
        for i, b in enumerate(sen["bolumler"]):
            wav = os.path.join(d, f"{b['id']}.wav")
            r48 = wav.replace(".wav", "_48k.wav")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-ar", str(SR), r48], check=True)
            with wave.open(r48) as w: x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32767
            pay_on = on if i == 0 else ara / 2
            if b.get("bolum_basligi"): pay_on += 2.6  # bölüm kartı için nefes
            pay_son = son_pay if i == len(sen["bolumler"]) - 1 else ara / 2
            seg = np.concatenate([np.zeros(int(pay_on * SR)), x, np.zeros(int(pay_son * SR))])
            bolumler.append({"id": b["id"], "sahne": b.get("sahne", b["id"]), "baslik": (b.get("bolum_basligi") or {}).get(a.dil),
                             "no": sum(1 for x in sen["bolumler"][: i + 1] if x.get("bolum_basligi")) if b.get("bolum_basligi") else None, "bas_sn": round(t, 3), "sure_sn": round(len(seg) / SR, 3), "ses_bas_sn": round(t + pay_on, 3), "ses_sure_sn": round(len(x) / SR, 3)})
            parcalar.append(seg); t += len(seg) / SR
        ses = np.concatenate(parcalar)
        ses_wav = os.path.join(d, "seslendirme.wav"); wav_yaz(ses_wav, ses * 0.95, SR)
        toplam = len(ses) / SR

    # 3) Whisper hizalama
    with Asama("whisper_hizalama"):
        girdi = [{"wav": os.path.join(d, f"{b['id']}_48k.wav"), "dil": a.dil, "id": b["id"]} for b in sen["bolumler"]]
        json.dump(girdi, open(os.path.join(d, "hizala_girdi.json"), "w"))
        subprocess.run([PY_TTS, "ses/hizala.py", os.path.join(d, "hizala_girdi.json"), os.path.join(d, "hizala.json")], check=True,
                       env={**os.environ, "HF_HUB_DISABLE_XET": "1"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        hz = {x["id"]: x for x in json.load(open(os.path.join(d, "hizala.json")))}

    # 4) Altyazı sözcüklerine zaman aktarımı (ses metni → whisper; altyazı metni → ses metni)
    with Asama("altyazi_esleme"):
        kelimeler = []; srt = []; sayac = 1
        for b, z in zip(sen["bolumler"], bolumler):
            w = hz[b["id"]]["kelimeler"]
            wz = [(x["bas"], x["son"]) for x in w]
            ses_tok = b[a.dil]["ses"].split(); alt_tok = b[a.dil]["altyazi"].split()
            zs = zaman_aktar(ses_tok, [x["k"] for x in w], wz, a.dil, 0, z["ses_sure_sn"]) if w else [(0, z["ses_sure_sn"])] * len(ses_tok)
            za = sifir_sureleri_yay(zaman_aktar(alt_tok, ses_tok, zs, a.dil, 0, z["ses_sure_sn"]))
            for tok, (t0, t1) in zip(alt_tok, za):
                kelimeler.append({"k": tok, "bas": round(z["ses_bas_sn"] + t0, 3), "son": round(z["ses_bas_sn"] + t1, 3)})
        # SRT: ~42 karakterlik sayfalar
        sayfalar = []; sayfa = []; uz = 0
        for k in kelimeler:
            if sayfa and (uz + len(k["k"]) > 42 or re.search(r"[.!?]$", sayfa[-1]["k"])):
                sayfalar.append(sayfa); sayfa = []; uz = 0
            sayfa.append(k); uz += len(k["k"]) + 1
        if sayfa: sayfalar.append(sayfa)
        for i, p in enumerate(sayfalar):
            bitis = p[-1]["son"] + 0.3
            if i + 1 < len(sayfalar): bitis = min(bitis, sayfalar[i + 1][0]["bas"] - 0.02)
            srt.append(f"{sayac}\n{srt_zaman(p[0]['bas'])} --> {srt_zaman(bitis)}\n{' '.join(x['k'] for x in p)}\n"); sayac += 1
        open(os.path.join(d, f"{kimlik}.srt"), "w").write("\n".join(srt))
        zam = {"dil": a.dil, "fps": 30, "toplam_sn": round(toplam, 3), "bolumler": bolumler, "kelimeler": kelimeler}
        if sen["id"] == "u1_pilot":
            json.dump(zam, open(f"src/projeler/u1/zamanlama_{a.dil}.json", "w"), ensure_ascii=False, indent=1)
        elif sen.get("zamanlama_dosyasi"):  # projenin Studio önizlemesi için varsayılan zamanlama
            json.dump(zam, open(sen["zamanlama_dosyasi"].format(dil=a.dil), "w"), ensure_ascii=False, indent=1)
        json.dump(zam, open(os.path.join(d, "zamanlama.json"), "w"), ensure_ascii=False, indent=1)

    # 5) Müzik + SFX
    with Asama("muzik_sfx"):
        yog = [(0, 0.25)]
        for b, z in zip(sen["bolumler"], bolumler):
            yog += [(z["bas_sn"] + 0.5, b["muzik_yogunluk"]), (z["bas_sn"] + z["sure_sn"] - 0.3, b["muzik_yogunluk"])]
        yog.append((toplam, 0.2))
        muz = ambiyans(toplam + 1, PROGRESYONLAR["merak"], akor_suresi=7.0, yogunluk=yog, tohum=11)
        muz_wav = os.path.join(d, "muzik.wav"); wav_yaz(muz_wav, muz)
        uretec = {"whoosh": sfx_whoosh, "impact": sfx_impact, "tick": sfx_tick, "riser": sfx_riser}
        kaz = {"whoosh": -14, "impact": -10, "tick": -20, "riser": -16}
        sfx = []
        for b, z in zip(sen["bolumler"], bolumler):
            for s in b.get("sfx", []):
                p = os.path.join(d, f"sfx_{s['tur']}.wav")
                if not os.path.exists(p): wav_yaz(p, uretec[s["tur"]]())
                sfx.append((p, max(0, z["bas_sn"] + s["zaman"] - (0.4 if s["tur"] == "whoosh" else 0)), kaz[s["tur"]]))

    # 6) Miks
    with Asama("miks_loudness"):
        final_ses = os.path.join(d, "final_ses.wav")
        OLCUM["ses_olcum"] = miksle(ses_wav, muz_wav, sfx, final_ses)

    # 7) Render + mux
    if a.render:
        comp = sen.get("kompozisyon", {}).get(a.dil) or ("U1PilotEN" if a.dil == "en" else "U1PilotTR")
        tarayici = subprocess.run("find /opt/pw-browsers/chromium_headless_shell-1243 -name chrome-headless-shell -type f | head -1", shell=True, capture_output=True, text=True).stdout.strip()
        sessiz = os.path.join(d, "video_sessiz.mp4")
        with Asama("render"):
            props = os.path.join(d, "props.json")
            json.dump({"zamanlama": zam, "stil": a.stil, "altyazi": True}, open(props, "w"), ensure_ascii=False)
            with agir("render"):
                subprocess.run(["npx", "remotion", "render", comp, sessiz, f"--props={props}", f"--browser-executable={tarayici}", "--gl=swangle", "--concurrency=4", "--timeout=180000", "--log=error"], check=True)
        with Asama("mux"):
            son = os.path.join(d, f"{kimlik}_{a.stil}.mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sessiz, "-i", final_ses, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", son], check=True)
            OLCUM["cikti"] = son
    OLCUM["toplam_duvar_sn"] = round(time.time() - t_basla, 1)
    OLCUM["video_sn"] = round(toplam, 2)
    os.makedirs("kayit", exist_ok=True)
    json.dump(OLCUM, open(f"kayit/uretim_olcum_{kimlik}_{a.stil}.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in OLCUM.items() if k != "asamalar"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
