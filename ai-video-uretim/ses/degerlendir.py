"""Ses dosyalarını Whisper ile yazıya döker; metinle karşılaştırıp kelime/karakter hata oranı (WER/CER),
konuşma hızı ve LUFS ölçer. Telaffuz hatalarını yakalamanın nesnel yolu: modelin söylediği, Whisper'ın duyduğu.
Not: WER düşük olması sesin 'güzel' olduğunu değil, anlaşılır/doğru telaffuz edildiğini gösterir.

python degerlendir.py <liste.json> <cikti.json>   (liste: [{"wav":..., "metin":..., "dil": "en"|"tr", ...}])
"""
import json, re, subprocess, sys, time, unicodedata
from faster_whisper import WhisperModel
import jiwer

_MODEL = {}

def model(boyut="small"):
    if boyut not in _MODEL:
        _MODEL[boyut] = WhisperModel(boyut, device="cpu", compute_type="int8")
    return _MODEL[boyut]


def normalize(s, dil):
    s = s.replace("’", "'")
    s = s.lower() if dil != "tr" else s.replace("I", "ı").replace("İ", "i").lower()
    s = unicodedata.normalize("NFC", s)
    s = re.sub(r"[^\w\s']", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def lufs(wav):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", o); p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)


def degerlendir(wav, metin, dil, boyut="small"):
    t0 = time.time()
    seg, info = model(boyut).transcribe(wav, language=dil, word_timestamps=True, beam_size=5)
    kelimeler = [w for s in seg for w in s.words]
    duyulan = " ".join(w.word.strip() for w in kelimeler)
    r, h = normalize(metin, dil), normalize(duyulan, dil)
    sure = info.duration
    i, p = lufs(wav)
    return {"duyulan": duyulan, "wer": round(jiwer.wer(r, h), 4), "cer": round(jiwer.cer(r, h), 4),
            "kelime_dk": round(len(r.split()) / sure * 60, 1), "ses_sn": round(sure, 2), "lufs": i, "tepe_dbfs": p,
            "whisper_sn": round(time.time() - t0, 1),
            "kelimeler": [{"k": w.word.strip(), "bas": round(w.start, 3), "son": round(w.end, 3), "olasilik": round(w.probability, 3)} for w in kelimeler]}


if __name__ == "__main__":
    liste = json.load(open(sys.argv[1]))
    sonuc = []
    for x in liste:
        d = degerlendir(x["wav"], x["metin"], x["dil"])
        sonuc.append({**x, **{k: v for k, v in d.items()}})
        print(x["wav"], "WER", d["wer"], "CER", d["cer"], "wpm", d["kelime_dk"], flush=True)
    json.dump(sonuc, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
