"""Prosedürel müzik ve ses efektleri (yalnızca numpy). Lisans sorunu yok: her ses burada üretilir.

Kullanım (tekrar kullanılabilir, parametrik):
    from sentez import ambiyans, sfx_whoosh, sfx_impact, sfx_tick, sfx_riser, wav_yaz
    m = ambiyans(sure=80, akorlar=PROGRESYONLAR["merak"], yogunluk=[(0,0.3),(40,0.8),(70,0.4)], tohum=7)
Farklı videolar farklı progresyon, tempo, tını ve tohum seçerek birbirinden farklı müzik üretir.
"""
from __future__ import annotations
import wave
import numpy as np

SR = 48000

# Akor progresyonları (MIDI nota numaraları). Her biri farklı duygu.
PROGRESYONLAR = {
    "merak":   [[50, 57, 62, 65, 69], [46, 53, 58, 62, 69], [41, 48, 57, 60, 64], [48, 55, 60, 64, 67]],   # Dm9 Bbmaj7 Fmaj7 C
    "gerilim": [[45, 52, 57, 60, 64], [41, 48, 53, 57, 63], [43, 50, 55, 58, 62], [40, 47, 52, 56, 59]],   # Am  F(add#11) Gm E
    "hayret":  [[48, 55, 62, 64, 67], [45, 52, 59, 64, 67], [41, 48, 55, 60, 64], [43, 50, 57, 62, 66]],   # Cadd9 Am9 Fmaj9 G6
}


def _hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _zarf(n, atak, birak):
    e = np.ones(n)
    a = min(int(atak * SR), n); r = min(int(birak * SR), n - a)
    if a: e[:a] = np.linspace(0, 1, a) ** 2
    if r: e[n - r:] = np.linspace(1, 0, r) ** 2
    return e


def _alcak_geciren(x, kesim_hz):
    """Basit tek kutuplu alçak geçiren filtre (kesim zamanla değişebilir: dizi verilebilir)."""
    k = np.broadcast_to(np.asarray(kesim_hz, dtype=float), x.shape)
    a = np.exp(-2 * np.pi * k / SR)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y


def _yankı(x, sure=3.5, karisim=0.35, tohum=0):
    """FFT ile üstel sönümlü gürültü darbe tepkisi: hızlı, doğal görünümlü reverb."""
    rng = np.random.default_rng(tohum)
    n = int(sure * SR)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 7, n))
    ir /= np.sqrt((ir**2).sum())
    L = len(x) + n
    nfft = 1 << (L - 1).bit_length()
    w = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[: len(x)]
    return (1 - karisim) * x + karisim * w


def _ped_sesi(f, t, rng, detune=0.004, harm=7):
    """Detune edilmiş katmanlı testere benzeri ton (toplamsal sentez, aliasing yok)."""
    y = np.zeros_like(t)
    for d in (-detune, 0, detune):
        faz = rng.uniform(0, 2 * np.pi)
        for h in range(1, harm + 1):
            y += np.sin(2 * np.pi * f * (1 + d) * h * t + faz * h) / h ** 1.3
    return y / 3


def ambiyans(sure: float, akorlar=None, akor_suresi=8.0, yogunluk=((0, 0.5),), tohum=0, parlaklik=1.0, arpej=True):
    """Ambiyans müzik: ped akorları + alt bas + isteğe bağlı arpej pırıltısı; yoğunluk eğrisi filtreyi açar."""
    rng = np.random.default_rng(tohum)
    akorlar = akorlar or PROGRESYONLAR["merak"]
    n = int(sure * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    # yoğunluk eğrisi (zaman, 0..1) → doğrusal ara değer
    zx, zy = zip(*sorted(yogunluk))
    yog = np.interp(t, zx, zy)
    i = 0; bas = 0.0
    while bas < sure:
        akor = akorlar[i % len(akorlar)]
        bs = int(bas * SR); bn = min(int((bas + akor_suresi + 2.0) * SR), n) - bs
        tt = np.arange(bn) / SR
        seg = np.zeros(bn)
        for nota in akor[1:]:
            seg += _ped_sesi(_hz(nota), tt, rng) * 0.18
        seg += np.sin(2 * np.pi * _hz(akor[0] - 12) * tt) * 0.35          # alt bas
        seg *= _zarf(bn, 2.5, 2.5)
        out[bs:bs + bn] += seg
        if arpej:
            adim = akor_suresi / 8
            for k in range(8):
                if rng.random() < 0.65:
                    nota = akor[rng.integers(1, len(akor))] + 12 * rng.integers(1, 3)
                    ps = int((bas + k * adim) * SR); pn = min(int(1.6 * SR), n - ps)
                    if pn > 0:
                        pt = np.arange(pn) / SR
                        out[ps:ps + pn] += np.sin(2 * np.pi * _hz(nota) * pt) * np.exp(-pt * 3.2) * 0.06 * parlaklik
        bas += akor_suresi; i += 1
    kesim = 250 + 2600 * yog * parlaklik
    out = _alcak_geciren(out, kesim) * (0.55 + 0.45 * yog)
    out = _yankı(out, 4.0, 0.4, tohum)
    out *= _zarf(n, 1.5, 3.0)
    return out / (np.abs(out).max() + 1e-9) * 0.5


def sfx_whoosh(sure=1.2, yukari=True, tohum=1):
    rng = np.random.default_rng(tohum); n = int(sure * SR); t = np.linspace(0, 1, n)
    g = rng.standard_normal(n)
    kesim = (300 + 5000 * t ** 2) if yukari else (5300 - 5000 * t ** 0.5)
    y = _alcak_geciren(g, kesim) - _alcak_geciren(g, kesim * 0.25)
    env = np.sin(np.pi * t) ** 1.5
    return _yankı(y * env, 1.2, 0.3, tohum) / (np.abs(y).max() + 1e-9) * 0.7


def sfx_impact(sure=2.5, tohum=2):
    rng = np.random.default_rng(tohum); n = int(sure * SR); t = np.arange(n) / SR
    f = 70 * np.exp(-t * 1.5) + 28
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.8)
    kir = _alcak_geciren(rng.standard_normal(n), 1800) * np.exp(-t * 12) * 0.6
    y = _yankı(boom + kir, 2.5, 0.35, tohum)
    return y / (np.abs(y).max() + 1e-9) * 0.9


def sfx_tick(sure=0.12, frekans=2400):
    n = int(sure * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * frekans * t) * np.exp(-t * 60) + 0.3 * np.sin(2 * np.pi * frekans * 2 * t) * np.exp(-t * 90)
    return y * 0.35


def sfx_riser(sure=3.0, tohum=3):
    rng = np.random.default_rng(tohum); n = int(sure * SR); t = np.arange(n) / SR; u = t / sure
    ton = np.sin(2 * np.pi * np.cumsum(200 + 900 * u ** 2) / SR) * 0.3
    g = _alcak_geciren(rng.standard_normal(n), 400 + 7000 * u ** 2) * 0.5
    y = (ton + g) * u ** 2
    return _yankı(y, 1.5, 0.3, tohum) / (np.abs(y).max() + 1e-9) * 0.6


def wav_yaz(yol, x, sr=SR):
    x = np.clip(x, -1, 1)
    st = np.stack([x, x], 1) if x.ndim == 1 else x
    with wave.open(yol, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((st * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    import os, sys, time
    hedef = sys.argv[1] if len(sys.argv) > 1 else "out/ses_ornekleri"
    os.makedirs(hedef, exist_ok=True)
    t0 = time.time()
    for ad, prog in [("merak", "merak"), ("gerilim", "gerilim"), ("hayret", "hayret")]:
        wav_yaz(f"{hedef}/muzik_{ad}.wav", ambiyans(30, PROGRESYONLAR[prog], yogunluk=[(0, 0.2), (15, 0.9), (30, 0.4)], tohum=len(ad)))
    for ad, f in [("whoosh", sfx_whoosh), ("impact", sfx_impact), ("tick", sfx_tick), ("riser", sfx_riser)]:
        wav_yaz(f"{hedef}/sfx_{ad}.wav", f())
    print(f"sentez süresi {time.time()-t0:.1f} sn")
