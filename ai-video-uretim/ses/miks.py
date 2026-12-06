"""Ses miksi: konuşma + müzik (konuşmada otomatik kısma / sidechain) + efektler → EBU R128 ile -14 LUFS, gerçek tepe ≤ -1,5 dBTP."""
import json, re, subprocess


def lufs_olc(wav):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", o); tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o); lra = re.findall(r"LRA:\s+([\d.]+) LU", o)
    return {"lufs": float(i[-1]) if i else None, "tepe_dbfs": float(tp[-1]) if tp else None, "lra": float(lra[-1]) if lra else None}


def miksle(ses_wav, muzik_wav, sfx: list, cikti, hedef_lufs=-14.0, muzik_db=-17.0):
    """sfx: [(wav, baslangic_sn, kazanc_db)]"""
    girdiler = ["-i", ses_wav, "-i", muzik_wav]
    for w, _, _ in sfx:
        girdiler += ["-i", w]
    f = []
    f.append("[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,asplit=2[ses][yan]")
    f.append(f"[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,volume={muzik_db}dB[muz]")
    f.append("[muz][yan]sidechaincompress=threshold=0.03:ratio=8:attack=40:release=600:makeup=1[muzk]")
    sfx_ad = []
    for i, (_, t, g) in enumerate(sfx):
        f.append(f"[{i+2}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
        sfx_ad.append(f"[s{i}]")
    f.append(f"[ses][muzk]{''.join(sfx_ad)}amix=inputs={2+len(sfx)}:normalize=0:duration=first[karisim]")
    gecici = cikti + ".ham.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *girdiler, "-filter_complex", ";".join(f), "-map", "[karisim]", "-ar", "48000", gecici], check=True)
    # iki geçişli loudnorm
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", gecici, "-af", f"loudnorm=I={hedef_lufs}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(o[o.rindex("{"): o.rindex("}") + 1])
    ln = (f"loudnorm=I={hedef_lufs}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", gecici, "-af", ln, "-ar", "48000", cikti], check=True)
    subprocess.run(["rm", "-f", gecici])
    return lufs_olc(cikti)
