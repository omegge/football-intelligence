"""Seslendirme yaması: tam render'ı tekrarlamadan seçili cümleleri yeniden seslendirir.

  python3 uretim/ses_yama.py --senaryo senaryo/u1_tam.json --dil tr --ses klon_lewis --referans out/tts_karsilastirma/kokoro_bm_lewis.wav

Hedef cümleler:
  (a) telaffuz sözlüğü değiştiği için seslendirme metni değişen cümleler,
  (b) kalite kapısında en iyi denemesi bile eşiğin üstünde kalan cümleler.
Her cümle için birkaç tohumla aday üretilir; aday eski cümlenin süresine atempo ile oturtulur
(oran 0,80–1,25 dışındaysa aday reddedilir), oturtulmuş hâli Whisper ile dinlenip puanlanır.
Eski cümleden daha iyi değilse eski cümle kalır. Bölüm uzunlukları örnek düzeyinde korunduğu için
video, zamanlama ve altyazı değişmez; yalnızca ses yeniden miks edilip mux edilir.
Sonuç: kayit/ses_yama_<kimlik>.json (her cümle için eski/yeni puan, seçilen tohum, oran).
"""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, time, wave
import numpy as np
from kilit import agir

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOK, "uretim")); sys.path.insert(0, os.path.join(KOK, "ses"))
import pilot_uret as P  # noqa: E402
from sentez import wav_yaz  # noqa: E402
from miks import miksle  # noqa: E402

SR = 48000
ESIK = 0.08


def oku(p):
    with wave.open(p) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32767
        return x if w.getnchannels() == 1 else x.reshape(-1, w.getnchannels()).mean(1)


def sozluk_uygula(m, s):
    for k, v in s.items(): m = m.replace(k, v)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--senaryo", required=True); ap.add_argument("--dil", required=True); ap.add_argument("--ses", required=True)
    ap.add_argument("--referans"); ap.add_argument("--eski-sozluk", help="önceki telaffuz.json (git'ten); verilirse metni değişen cümleler hedeflenir")
    ap.add_argument("--tohumlar", default="4,5,6,7"); ap.add_argument("--kuru", action="store_true", help="yalnızca hedefleri listele")
    a = ap.parse_args(); os.chdir(KOK)
    sen = json.load(open(a.senaryo)); kimlik = f"{sen['id']}_{a.dil}"; d = os.path.join("out", kimlik)
    yeni_s = json.load(open("senaryo/telaffuz.json")).get(a.dil, {})
    eski_s = json.load(open(a.eski_sozluk)).get(a.dil, {}) if a.eski_sozluk else yeni_s
    olcum = json.load(open(f"kayit/uretim_olcum_{kimlik}_gercekci.json"))
    zam = json.load(open(os.path.join(d, "zamanlama.json")))
    t0 = time.time()

    hedef = []
    import re
    cumleler = lambda m: [c.strip() for c in re.split(r"(?<=[.!?])\s+", m) if c.strip()]
    for b in sen["bolumler"]:
        kal = olcum["tts_kalite"].get(b["id"], [])
        for i, c in enumerate(cumleler(b[a.dil]["ses"])):
            yeni_m, eski_m = sozluk_uygula(c, yeni_s), sozluk_uygula(c, eski_s)
            en_iyi = min(x["wer"] for x in kal[i]["denemeler"]) if i < len(kal) else 0
            neden = []
            if yeni_m != eski_m: neden.append("sözlük")
            if en_iyi > ESIK: neden.append(f"kapı {en_iyi:.3f}")
            if neden:
                hedef.append({"bolum": b["id"], "i": i, "ref": c, "metin": yeni_m, "neden": neden, "eski_kapi": en_iyi,
                              "dosya": os.path.join(d, f"{b['id']}_{i:02d}.wav")})
    for h in hedef: print(f"{h['bolum']}[{h['i']}] {h['neden']}: {h['metin'][:70]}")
    print(len(hedef), "hedef cümle")
    if a.kuru: return

    # Eski cümlelerin 48 kHz sürümleri (bölüm wav'ı bunlardan kurulmuştu)
    for h in hedef:
        h["eski_m"] = h["dosya"].replace(".wav", "_m.wav"); h["eski_sure"] = len(oku(h["eski_m"])) / SR
    # Eski hâlin puanı (sözlük değiştiyse metin değişti; eski kayıt eski metne göreydi → yeniden dinle)
    eski_duy = P_dinle(d, a.dil, [h["eski_m"] for h in hedef])
    for h, duy in zip(hedef, eski_duy): h["eski_puan"] = puan(h, duy, a.dil); h["eski_duyulan"] = duy

    tohumlar = [int(x) for x in a.tohumlar.split(",")]
    isler = []
    for h in hedef:
        for t in tohumlar:
            isler.append({"metin": h["metin"], "cikti": h["dosya"].replace(".wav", f"_y{t}.wav"), "tohum": t})
    lj = os.path.join(d, f"yama_{int(time.time())}.json"); json.dump(isler, open(lj, "w"), ensure_ascii=False)
    cmd = [P.PY_CB, "ses/tts.py", "chatterbox", a.ses, a.dil, lj, "-", "--toplu"]
    if a.referans: cmd += ["--referans", a.referans]
    t_tts = time.time()
    with agir("tts"):
        subprocess.run(cmd, check=True, env={**os.environ, "HF_HUB_DISABLE_XET": "1"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t_tts = time.time() - t_tts

    # Adayları eski süreye oturt
    adaylar = []
    for h in hedef:
        h["adaylar"] = []
        for t in tohumlar:
            ham = h["dosya"].replace(".wav", f"_y{t}.wav"); m48 = ham.replace(".wav", "_m.wav"); fit = ham.replace(".wav", "_fit.wav")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ham, "-ac", "1", "-ar", str(SR), m48], check=True)
            oran = (len(oku(m48)) / SR) / h["eski_sure"]
            k = {"tohum": t, "oran": round(oran, 3), "dosya": fit}
            if not 0.80 <= oran <= 1.25:
                k["red"] = "süre oranı"; h["adaylar"].append(k); continue
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", m48, "-af", f"atempo={oran:.5f}", "-ac", "1", "-ar", str(SR), fit], check=True)
            x = oku(fit); n = int(round(h["eski_sure"] * SR))
            x = np.pad(x, (0, max(0, n - len(x))))[:n]; wav_yaz(fit, x, SR)
            h["adaylar"].append(k); adaylar.append((h, k))
    duy = P_dinle(d, a.dil, [k["dosya"] for _, k in adaylar])
    for (h, k), du in zip(adaylar, duy): k["puan"] = puan(h, du, a.dil); k["duyulan"] = du

    # Seçim: en düşük puan; eşitlikte orana (1'e yakınlık) göre. Eskiden iyi değilse eskisi kalır.
    degisen = set()
    for h in hedef:
        iyi = sorted([k for k in h["adaylar"] if "puan" in k], key=lambda k: (k["puan"], abs(1 - k["oran"])))
        sec = iyi[0] if iyi and iyi[0]["puan"] < h["eski_puan"] else None
        h["secilen"] = sec["tohum"] if sec else None
        if sec:
            shutil.copy(h["eski_m"], h["eski_m"].replace("_m.wav", "_m_yedek.wav"))
            shutil.copy(sec["dosya"], h["eski_m"]); degisen.add(h["bolum"])
            # ham cümle dosyası da güncellenir: hat yeniden zamanlanırsa (--mevcut-tts) seçilen kayıt kullanılsın
            shutil.copy(h["dosya"], h["dosya"].replace(".wav", "_eski.wav")); shutil.copy(h["dosya"].replace(".wav", f"_y{sec['tohum']}.wav"), h["dosya"])
        print(f"{h['bolum']}[{h['i']}] eski {h['eski_puan']:.3f} → {'tohum %d %.3f (oran %.2f)' % (sec['tohum'], sec['puan'], sec['oran']) if sec else 'eski kaldı'}")

    # Değişen bölümleri yeniden kur (cümleler arası 0,22 sn; uzunluk eski bölümle aynı olmalı)
    sen_b = {b["id"]: b for b in sen["bolumler"]}
    ses = oku(os.path.join(d, "seslendirme.wav")) / 0.95
    for bid in degisen:
        n = len(cumleler(sen_b[bid][a.dil]["ses"]))
        parca = []
        for i in range(n):
            parca += [oku(os.path.join(d, f"{bid}_{i:02d}_m.wav")), np.zeros(int(0.22 * SR))]
        x = np.concatenate(parca[:-1])
        eski48 = os.path.join(d, f"{bid}_48k.wav"); eski_n = len(oku(eski48))
        assert abs(len(x) - eski_n) <= 2, (bid, len(x), eski_n)
        x = np.pad(x, (0, max(0, eski_n - len(x))))[:eski_n]
        wav_yaz(os.path.join(d, f"{bid}.wav"), x, SR); wav_yaz(eski48, x, SR)
        z = next(b for b in zam["bolumler"] if b["id"] == bid); s0 = int(round(z["ses_bas_sn"] * SR))
        ses[s0:s0 + eski_n] = x
    if degisen:
        wav_yaz(os.path.join(d, "seslendirme.wav"), ses * 0.95, SR)
        # Miks (müzik ve SFX konumları pilot_uret ile aynı kurala göre)
        kaz = {"whoosh": -14, "impact": -10, "tick": -20, "riser": -16}
        sfx = [(os.path.join(d, f"sfx_{s['tur']}.wav"), max(0, z["bas_sn"] + s["zaman"] - (0.4 if s["tur"] == "whoosh" else 0)), kaz[s["tur"]])
               for b, z in zip(sen["bolumler"], zam["bolumler"]) for s in b.get("sfx", [])]
        shutil.copy(os.path.join(d, "final_ses.wav"), os.path.join(d, "final_ses_yedek.wav"))
        olc = miksle(os.path.join(d, "seslendirme.wav"), os.path.join(d, "muzik.wav"), sfx, os.path.join(d, "final_ses.wav"))
        # Hizalama (denetim için), mux
        subprocess.run([P.PY_TTS, "ses/hizala.py", os.path.join(d, "hizala_girdi.json"), os.path.join(d, "hizala.json")], check=True,
                       env={**os.environ, "HF_HUB_DISABLE_XET": "1"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        son = os.path.join(d, f"{kimlik}_gercekci.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(d, "video_sessiz.mp4"), "-i", os.path.join(d, "final_ses.wav"),
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", son], check=True)
    else:
        olc = None
    kayit = {"kimlik": kimlik, "tarih": time.strftime("%Y-%m-%dT%H:%M:%S"), "duvar_sn": round(time.time() - t0, 1), "tts_sn": round(t_tts, 1),
             "hedef": len(hedef), "degisen_cumle": sum(1 for h in hedef if h["secilen"] is not None), "degisen_bolum": sorted(degisen), "ses_olcum": olc,
             "cumleler": [{k: v for k, v in h.items() if k not in ("dosya", "eski_m")} for h in hedef]}
    json.dump(kayit, open(f"kayit/ses_yama_{kimlik}.json", "w"), ensure_ascii=False, indent=1)
    print("YAMA BİTTİ", kayit["degisen_cumle"], "/", len(hedef), "cümle;", kayit["duvar_sn"], "sn")


def P_dinle(d, dil, wavlar):
    g = os.path.join(d, "yama_girdi.json"); c = os.path.join(d, "yama_cikti.json")
    json.dump([{"wav": w, "dil": dil} for w in wavlar], open(g, "w"))
    subprocess.run([P.PY_TTS, "ses/hizala.py", g, c], check=True, env={**os.environ, "HF_HUB_DISABLE_XET": "1"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return [x["duyulan"] for x in json.load(open(c))]


def puan(h, duy, dil):
    w = min(P.wer(h["ref"], duy, dil), P.wer(h["metin"], duy, dil))
    return 0.0 if P.cer(h["metin"], duy, dil) <= 0.03 else w


if __name__ == "__main__":
    main()
