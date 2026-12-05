"""Whisper (faster-whisper) ile kelime zaman damgaları. tts311 ortamında çalışır.
python hizala.py <girdi.json> <cikti.json>   girdi: [{"wav":..., "dil":"en"}]  çıktı: [{"wav":..., "kelimeler":[{k,bas,son,olasilik}], "duyulan": ...}]
"""
import json, sys
from faster_whisper import WhisperModel

m = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else "small", device="cpu", compute_type="int8")
out = []
for x in json.load(open(sys.argv[1])):
    seg, _ = m.transcribe(x["wav"], language=x["dil"], word_timestamps=True, beam_size=5, vad_filter=False)
    ws = [w for s in seg for w in s.words]
    out.append({**x, "duyulan": " ".join(w.word.strip() for w in ws),
                "kelimeler": [{"k": w.word.strip(), "bas": round(w.start, 3), "son": round(w.end, 3), "olasilik": round(w.probability, 3)} for w in ws]})
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
