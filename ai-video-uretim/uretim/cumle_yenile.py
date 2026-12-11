"""Tek tek cümleleri (metni değişen ya da sorunlu) birkaç tohumla yeniden seslendirir, Whisper ile puanlar, en iyisini
ham cümle dosyasına (<bolum>_<i>.wav) yazar. Ardından: pilot_uret.py ... --mevcut-tts --render (yeniden zamanlama + render).
  python3 uretim/cumle_yenile.py --senaryo senaryo/u1_tam.json --dil tr --ses klon_lewis --referans ... fren:10 [bolum:i ...]
Sonuç: kayit/cumle_yenile_<kimlik>.json
"""
from __future__ import annotations
import argparse, json, os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pilot_uret as P  # noqa: E402
from kilit import agir  # noqa: E402
from ses_yama import P_dinle, puan, sozluk_uygula  # noqa: E402


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--senaryo", required=True); ap.add_argument("--dil", required=True)
    ap.add_argument("--ses", required=True); ap.add_argument("--referans"); ap.add_argument("--tohumlar", default="0,1,2,3")
    ap.add_argument("hedefler", nargs="+")
    a = ap.parse_args(); os.chdir(P.KOK); t0 = time.time()
    sen = json.load(open(a.senaryo)); kimlik = f"{sen['id']}_{a.dil}"; d = os.path.join("out", kimlik)
    soz = json.load(open("senaryo/telaffuz.json")).get(a.dil, {})
    bol = {b["id"]: b for b in sen["bolumler"]}
    cum = lambda m: [c.strip() for c in re.split(r"(?<=[.!?])\s+", m) if c.strip()]
    hedef = []
    for h in a.hedefler:
        bid, i = h.split(":"); i = int(i); ref = cum(bol[bid][a.dil]["ses"])[i]
        hedef.append({"bolum": bid, "i": i, "ref": ref, "metin": sozluk_uygula(ref, soz), "dosya": os.path.join(d, f"{bid}_{i:02d}.wav")})
    tohum = [int(x) for x in a.tohumlar.split(",")]
    isler = [{"metin": h["metin"], "cikti": h["dosya"].replace(".wav", f"_c{t}.wav"), "tohum": t} for h in hedef for t in tohum]
    lj = os.path.join(d, f"yenile_{int(time.time())}.json"); json.dump(isler, open(lj, "w"), ensure_ascii=False)
    cmd = [P.PY_CB, "ses/tts.py", "chatterbox", a.ses, a.dil, lj, "-", "--toplu"] + (["--referans", a.referans] if a.referans else [])
    with agir("tts"):
        subprocess.run(cmd, check=True, env={**os.environ, "HF_HUB_DISABLE_XET": "1"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    duy = P_dinle(d, a.dil, [x["cikti"] for x in isler])
    for h in hedef:
        h["adaylar"] = [{"tohum": x["tohum"], "duyulan": du, "puan": puan(h, du, a.dil), "cer": round(P.cer(h["metin"], du, a.dil), 4)} for x, du in zip(isler, duy) if x["metin"] == h["metin"] and x["cikti"].startswith(h["dosya"][:-4])]
        en = min(h["adaylar"], key=lambda k: (k["puan"], k["cer"])); h["secilen"] = en["tohum"]  # eşitlikte ham CER ayırır
        if os.path.exists(h["dosya"]): shutil.copy(h["dosya"], h["dosya"].replace(".wav", "_eski.wav"))
        shutil.copy(h["dosya"].replace(".wav", f"_c{en['tohum']}.wav"), h["dosya"])
        print(f"{h['bolum']}[{h['i']}] tohum {en['tohum']} puan {en['puan']:.3f}: {en['duyulan']}")
    json.dump({"kimlik": kimlik, "duvar_sn": round(time.time() - t0, 1), "hedefler": hedef}, open(f"kayit/cumle_yenile_{kimlik}.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
