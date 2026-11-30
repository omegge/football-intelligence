"""Seslendirme (TTS) motorları — tek arayüz, farklı Python ortamları.

Motorlar ve lisanslar (yalnızca ticari kullanıma uygun olanlar etkin):
  kokoro      : Kokoro-82M, Apache-2.0 (EN; TR yok)              → /root/venvs/tts311
  piper       : piper-tts; ses modeli lisansı model kartına göre  → /root/venvs/tts311
                 etkin: en_US-john-medium (public domain), en_GB-cori-high (public domain), en_US-joe-medium (CC0)
                 KAPALI (ticari değil): en_US-ryan-*, tr_TR-dfki-medium, en_US-hfc_* (CC BY-NC-SA)
  chatterbox  : Chatterbox Multilingual, MIT (EN+TR, ses klonlama; çıktıya Perth filigranı ekler) → /root/venvs/cb311
  espeak      : espeak-ng (GPL-3; çıktı serbest) — yalnızca taban çizgisi

CLI: python tts.py <motor> <ses> <dil> <metin_dosyasi> <cikti.wav> [--referans ses.wav] [--hiz 1.0]
"""
from __future__ import annotations
import argparse, json, os, subprocess, sys, time, wave

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIZINI = os.path.join(KOK, ".modeller")
PIPER_IZINLI = {"en_US-john-medium", "en_GB-cori-high", "en_US-joe-medium", "en_US-norman-medium", "en_US-libritts_r-medium"}


def _sure(yol):
    with wave.open(yol) as w:
        return w.getnframes() / w.getframerate()


def kokoro(metin, ses, dil, cikti, hiz=1.0):
    from kokoro import KPipeline
    import numpy as np, soundfile as sf
    kod = {"en-us": "a", "en-gb": "b"}[dil]
    pipe = KPipeline(lang_code=kod, repo_id="hexgrad/Kokoro-82M")
    parcalar = [a for _, _, a in pipe(metin, voice=ses, speed=hiz)]
    sf.write(cikti, np.concatenate(parcalar), 24000)


def piper(metin, ses, dil, cikti, hiz=1.0):
    if ses not in PIPER_IZINLI:
        raise SystemExit(f"{ses}: ticari kullanım lisansı doğrulanmadı/uygun değil — kapalı")
    import urllib.request
    from piper import PiperVoice, SynthesisConfig
    lang = ses.split("-")[0]; ad = ses.split("-")[1]; q = ses.split("-")[2]
    os.makedirs(MODEL_DIZINI, exist_ok=True)
    onnx = os.path.join(MODEL_DIZINI, ses + ".onnx")
    for uz in (".onnx", ".onnx.json"):
        p = os.path.join(MODEL_DIZINI, ses + uz)
        if not os.path.exists(p):
            urllib.request.urlretrieve(f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{lang[:2]}/{lang}/{ad}/{q}/{ses}{uz}", p)
    v = PiperVoice.load(onnx)
    with wave.open(cikti, "wb") as wf:
        v.synthesize_wav(metin, wf, syn_config=SynthesisConfig(length_scale=1.0 / hiz))


def chatterbox(metin, ses, dil, cikti, hiz=1.0, referans=None, exaggeration=0.5, cfg=0.5, tohum=0):
    import torch, torchaudio
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.manual_seed(tohum)
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    # Uzun metni cümlelere böl (model kısa girdilerde daha kararlı)
    import re
    cumleler = [c.strip() for c in re.split(r"(?<=[.!?])\s+", metin) if c.strip()]
    parcalar = []
    for c in cumleler:
        w = m.generate(c, language_id=dil[:2], audio_prompt_path=referans, exaggeration=exaggeration, cfg_weight=cfg)
        parcalar += [w, torch.zeros(1, int(m.sr * 0.18))]
    torchaudio.save(cikti, torch.cat(parcalar, dim=1), m.sr)


def espeak(metin, ses, dil, cikti, hiz=1.0):
    subprocess.run(["espeak-ng", "-v", ses, "-s", str(int(165 * hiz)), "-w", cikti, metin], check=True)


MOTORLAR = {"kokoro": kokoro, "piper": piper, "chatterbox": chatterbox, "espeak": espeak}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("motor"); ap.add_argument("ses"); ap.add_argument("dil"); ap.add_argument("metin"); ap.add_argument("cikti")
    ap.add_argument("--referans"); ap.add_argument("--hiz", type=float, default=1.0); ap.add_argument("--tohum", type=int, default=0)
    a = ap.parse_args()
    metin = open(a.metin, encoding="utf-8").read().strip()
    t0 = time.time()
    kw = {"referans": a.referans, "tohum": a.tohum} if a.motor == "chatterbox" else {}
    MOTORLAR[a.motor](metin, a.ses, a.dil, a.cikti, hiz=a.hiz, **kw)
    sure = time.time() - t0
    d = _sure(a.cikti)
    print(json.dumps({"motor": a.motor, "ses": a.ses, "dil": a.dil, "cikti": a.cikti, "uretim_sn": round(sure, 2),
                      "ses_sn": round(d, 2), "rtf": round(sure / d, 3)}, ensure_ascii=False))
