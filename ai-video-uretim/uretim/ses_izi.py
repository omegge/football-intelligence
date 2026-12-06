"""Ek dil ses izi: hedef dilin bölüm seslendirmelerini KAYNAK videonun (EN) zaman çizelgesine yerleştirir,
kaynak videonun müzik + SFX'iyle miksler (-14 LUFS) ve m4a verir. YouTube Studio'da EN videoya ek ses parçası olarak eklenir.

  python3 uretim/ses_izi.py u5_tam tr          → out/<kimlik>_paket/ses_izi_tr.m4a

Her bölümün sesi kaynak bölümün konuşma başlangıcına konur. Bölüm penceresine (bir sonraki bölümün konuşma başlangıcı − 0,3 sn)
sığmazsa yalnızca o bölüm atempo ile hızlandırılır; oranlar raporda. Toplam süre kaynak videoyla birebir aynıdır.
"""
import json, os, subprocess, sys, wave
import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOK, "ses"))
from miks import miksle  # noqa: E402
from sentez import wav_yaz  # noqa: E402

SR = 48000
KAZ = {"whoosh": -14, "impact": -10, "tick": -20, "riser": -16}


def oku(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32767


def main(kimlik, dil, kaynak="en"):
    os.chdir(KOK)
    sen = json.load(open(f"senaryo/{kimlik}.json"))
    kd, hd = f"out/{kimlik}_{kaynak}", f"out/{kimlik}_{dil}"
    kz = json.load(open(f"{kd}/zamanlama.json"))
    video = next(os.path.join(kd, f) for f in os.listdir(kd) if f.endswith("_gercekci.mp4"))
    toplam = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                                  capture_output=True, text=True).stdout)
    iz = np.zeros(int(toplam * SR) + SR)
    rapor = []
    bl = kz["bolumler"]
    for i, (b, z) in enumerate(zip(sen["bolumler"], bl)):
        assert b["id"] == z["id"]
        x = oku(f"{hd}/{b['id']}_48k.wav")
        bas = z["ses_bas_sn"]
        son = (bl[i + 1]["ses_bas_sn"] - 0.3) if i + 1 < len(bl) else toplam - 0.5
        pencere = son - bas; sure = len(x) / SR; oran = 1.0
        if sure > pencere:
            oran = sure / pencere
            g = f"/tmp/ses_izi_{b['id']}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{hd}/{b['id']}_48k.wav", "-af", f"atempo={oran:.4f}", "-ar", str(SR), "-ac", "1", g], check=True)
            x = oku(g); os.remove(g)
        i0 = int(bas * SR); iz[i0:i0 + len(x)] += x
        rapor.append({"bolum": b["id"], "bas_sn": round(bas, 2), "pencere_sn": round(pencere, 2), "ses_sn": round(sure, 2), "hizlandirma": round(oran, 3)})
    pk = f"out/{kimlik}_paket"; os.makedirs(pk, exist_ok=True)
    ses = f"{pk}/ses_izi_{dil}_konusma.wav"; wav_yaz(ses, iz[: int(toplam * SR)] * 0.95, SR)
    sfx = []
    for b, z in zip(sen["bolumler"], bl):
        for s in b.get("sfx", []):
            sfx.append((f"{kd}/sfx_{s['tur']}.wav", max(0, z["bas_sn"] + s["zaman"] - (0.4 if s["tur"] == "whoosh" else 0)), KAZ[s["tur"]]))
    final = f"{pk}/ses_izi_{dil}.wav"
    olcum = miksle(ses, f"{kd}/muzik.wav", sfx, final)
    m4a = f"{pk}/ses_izi_{dil}.m4a"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", final, "-t", f"{toplam:.3f}", "-c:a", "aac", "-b:a", "192k", m4a], check=True)
    m4a_sure = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", m4a], capture_output=True, text=True).stdout)
    os.remove(ses); os.remove(final)
    out = {"kimlik": kimlik, "dil": dil, "kaynak_video": video, "video_sn": round(toplam, 3), "m4a": m4a, "m4a_sn": round(m4a_sure, 3),
           "ses_olcum": olcum, "bolumler": rapor}
    json.dump(out, open(f"{pk}/ses_izi_{dil}.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "bolumler"}, ensure_ascii=False))
    for r in rapor:
        if r["hizlandirma"] > 1: print("hızlandırıldı:", r)


if __name__ == "__main__":
    main(*sys.argv[1:])
