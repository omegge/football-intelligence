"""Otomatik kalite denetimi (tts311 ortamında: jiwer gerekli).
/root/venvs/tts311/bin/python uretim/denetim.py <kimlik> [--senaryo senaryo/u1_pilot.json] [--video out/.../x.mp4]
Çıktı: kayit/denetim_<kimlik>.json + kayit/denetim_<kimlik>.md ve out/<kimlik>/pafta.jpg
Her kontrol: GEÇTİ / UYARI / KALDI. Hiçbir kontrol sonucu elle değiştirilmez.
"""
import argparse, glob, json, os, re, subprocess, unicodedata
import jiwer

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = []


def kayit(alan, ad, durum, detay):
    S.append({"alan": alan, "kontrol": ad, "durum": durum, "detay": detay})
    print(f"[{durum:6}] {alan} — {ad}: {detay}")


def yol(d, anahtar):
    for k in anahtar.split("."):
        if isinstance(d, dict) and k not in d and "deger" in d:
            d = d["deger"]
        d = d[int(k)] if isinstance(d, list) else d[k]
    return d["deger"] if isinstance(d, dict) and "deger" in d else d


def norm(s, dil):
    s = re.sub(r"\s+'", "'", s.replace("’", "'"))  # Whisper: "Güneş 'in" → "Güneş'in"
    s = s.replace("I", "ı").replace("İ", "i").lower() if dil == "tr" else s.lower()
    s = unicodedata.normalize("NFC", s)
    if dil == "tr":
        s = re.sub(r"\bgel[\s,\-]+git", "gelgit", s)  # sözlük "gel git" okutur; Whisper "gel, git" yazar
        s = re.sub(r"\bay da\b", "ayda", s)  # sesteş: "Ay da" / "ayda"
    s = re.sub(r"\s+", " ", re.sub(r"[^\w\s']", " ", s)).strip()
    return s.replace("'", "") if dil == "tr" else s


SAYI_SOZ = {
    "en": set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million point and".split()),
    "tr": set("sıfır bir iki üç dört beş altı yedi sekiz dokuz on yirmi otuz kırk elli altmış yetmiş seksen doksan yüz bin milyon virgül".split()),
}


def sayi_mi(w, dil):
    if re.search(r"\d", w) or w in SAYI_SOZ[dil]: return True
    if dil == "tr":  # ekli sayı sözcükleri: altıdan, onda, dokuzu, yüzde ...
        if w in ("yüzde", "buçuk") or w.startswith("yüzde"): return True
        return any(w.startswith(k) and 0 < len(w) - len(k) <= 4 for k in SAYI_SOZ[dil] if len(k) >= 3)
    return False


def sayisiz(s, dil):
    """Sayı sözcüklerini ve rakam içeren belirteçleri çıkarır (TTS sayıyı yazıyla, Whisper rakamla yazabilir)."""
    return " ".join(w for w in s.split() if not sayi_mi(w, dil))


def rakamlar(s):
    return [x.replace(",", "").replace(".", "") for x in re.findall(r"\d[\d.,]*", s)]


def sozluk_uygula(m, dil):
    p = "senaryo/telaffuz.json"
    for k, v in (json.load(open(p)).get(dil, {}) if os.path.exists(p) else {}).items(): m = m.replace(k, v)
    return m


def ffprobe_sure(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip() or 0)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("kimlik"); ap.add_argument("--senaryo", default="senaryo/u1_pilot.json"); ap.add_argument("--video")
    ap.add_argument("--model", default=None, help="varsayılan: senaryodaki model_dosyasi, yoksa U1 modeli")
    a = ap.parse_args(); os.chdir(KOK)
    sen = json.load(open(a.senaryo)); model = json.load(open(a.model or sen.get("model_dosyasi", "src/veri/u1_modeller.json")))
    d = os.path.join("out", a.kimlik); dil = a.kimlik.rsplit("_", 1)[-1]
    # 1) Bilimsel: iddia ↔ model
    for b in sen["bolumler"]:
        for i in b.get("iddialar", []):
            if i["sinif"] == "OLCUM":
                kayit("bilim", f"{b['id']}:{i['anahtar']}", "GEÇTİ", f"ölçülen değer {i['deger']} (NASA)"); continue
            v = yol(model, i["anahtar"])
            if i["deger"] is None:
                kayit("bilim", f"{b['id']}:{i['anahtar']}", "GEÇTİ" if v is not None else "KALDI", f"değer modelden okunuyor: {v} (sınıf {i['sinif']})"); continue
            if isinstance(v, list) and isinstance(i["deger"], list) and len(v) == len(i["deger"]):
                fark = max(abs(x - y) / max(abs(x), 1e-9) for x, y in zip(v, i["deger"]))
            elif isinstance(v, (int, float)) and isinstance(i["deger"], (int, float)):
                fark = abs(v - i["deger"]) / max(abs(v), 1e-9)
            else:
                kayit("bilim", f"{b['id']}:{i['anahtar']}", "KALDI", f"senaryo {i['deger']} ile model {v} karşılaştırılamıyor (tür farkı)"); continue
            kayit("bilim", f"{b['id']}:{i['anahtar']}", "GEÇTİ" if fark < 0.02 else "KALDI", f"senaryo {i['deger']} / model {v} (fark %{fark*100:.2f}, sınıf {i['sinif']})")
    # 2) Ses: WER, düşük güvenli sözcükler, loudness
    hz = json.load(open(os.path.join(d, "hizala.json")))
    toplam_r, toplam_h = [], []
    for b, h in zip(sen["bolumler"], hz):
        r = sayisiz(norm(b[dil]["ses"], dil), dil); y = sayisiz(norm(h["duyulan"], dil), dil)
        r2 = sayisiz(norm(sozluk_uygula(b[dil]["ses"], dil), dil), dil)  # TTS'e giden (telaffuz sözlüğü uygulanmış) metin
        w = min(jiwer.wer(r, y), jiwer.wer(r2, y)) if r else 0.0
        if r2 != r and jiwer.wer(r2, y) < jiwer.wer(r, y): r = r2
        toplam_r.append(r); toplam_h.append(y)
        supheli = [x["k"] for x in h["kelimeler"] if x["olasilik"] < 0.5]
        kayit("ses", f"WER (sayılar hariç) {b['id']}", "GEÇTİ" if w <= 0.08 else ("UYARI" if w <= 0.15 else "KALDI"), f"{w:.3f}; düşük güvenli: {supheli[:8]}")
        # sayılar: altyazıdaki rakamların Whisper çıktısında (rakam olarak) duyulup duyulmadığı — bilgi amaçlı
        beklenen = rakamlar(b[dil]["altyazi"]); duyulan = rakamlar(h["duyulan"])
        if beklenen:
            eslesen = sum(1 for x in beklenen if any(x[:2] == y[:2] for y in duyulan))
            kayit("ses", f"Sayılar {b['id']}", "GEÇTİ" if eslesen == len(beklenen) else "UYARI", f"altyazı {beklenen} / duyulan {duyulan}")
    wt = jiwer.wer(" ".join(toplam_r), " ".join(toplam_h))
    kayit("ses", "WER toplam (sayılar hariç)", "GEÇTİ" if wt <= 0.06 else ("UYARI" if wt <= 0.12 else "KALDI"), f"{wt:.3f}")
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", os.path.join(d, "final_ses.wav"), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]); TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])
    kayit("ses", "Ses yüksekliği", "GEÇTİ" if abs(I + 14) <= 1 else "KALDI", f"{I} LUFS (hedef -14 ±1)")
    kayit("ses", "Gerçek tepe", "GEÇTİ" if TP <= -1.0 else "KALDI", f"{TP} dBFS (≤ -1,0)")
    # 2b) Süre hedefi (kanal profili / görev tanımı)
    z0 = json.load(open(os.path.join(d, "zamanlama.json")))
    hedef = (60, 90) if "pilot" in a.kimlik else (840, 1080)
    kayit("sure", "Hedef süre", "GEÇTİ" if hedef[0] <= z0["toplam_sn"] <= hedef[1] else "KALDI", f"{z0['toplam_sn']:.1f} sn (hedef {hedef[0]}–{hedef[1]} sn)")
    # 3) Altyazı
    z = json.load(open(os.path.join(d, "zamanlama.json")))
    k = z["kelimeler"]
    mono = all(k[i]["bas"] <= k[i + 1]["bas"] + 1e-6 for i in range(len(k) - 1))
    kayit("altyazi", "Zaman sırası", "GEÇTİ" if mono else "KALDI", f"{len(k)} sözcük")
    sinir = all(0 <= x["bas"] < x["son"] <= z["toplam_sn"] for x in k)
    kayit("altyazi", "Süre sınırları", "GEÇTİ" if sinir else "KALDI", f"toplam {z['toplam_sn']} sn")
    import difflib
    hizada = 0; toplam_esit = 0
    for b_, h in zip(z["bolumler"], hz):
        ak = [x for x in k if b_["ses_bas_sn"] - 0.01 <= x["bas"] < b_["ses_bas_sn"] + b_["ses_sure_sn"] + 0.01]
        A = [norm(x["k"], dil) for x in ak]; W = [norm(x["k"], dil) for x in h["kelimeler"]]
        for blok in difflib.SequenceMatcher(a=A, b=W, autojunk=False).get_matching_blocks():
            for j in range(blok.size):
                toplam_esit += 1
                hizada += abs(ak[blok.a + j]["bas"] - (b_["ses_bas_sn"] + h["kelimeler"][blok.b + j]["bas"])) < 0.25
    oran = hizada / max(toplam_esit, 1)
    kayit("altyazi", "Sözcük-ses uyumu (±250 ms)", "GEÇTİ" if oran >= 0.9 else "UYARI", f"%{oran*100:.1f} ({toplam_esit} eşleşen sözcük)")
    srt = glob.glob(os.path.join(d, "*.srt"))
    kayit("altyazi", "SRT dosyası", "GEÇTİ" if srt else "KALDI", srt[0] if srt else "yok")
    # 4) Görüntü
    v = a.video or (sorted(glob.glob(os.path.join(d, "*_gercekci.mp4"))) or [None])[0]
    if v and os.path.exists(v):
        vs, as_ = ffprobe_sure(v), ffprobe_sure(os.path.join(d, "final_ses.wav"))
        kayit("goruntu", "Video-ses süre uyumu", "GEÇTİ" if abs(vs - as_) < 0.2 else "UYARI", f"video {vs:.2f} sn / ses {as_:.2f} sn")
        bd = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-vf", "blackdetect=d=0.5:pix_th=0.06", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
        siyah = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bd)
        kayit("goruntu", "Siyah kare (>0,5 sn)", "GEÇTİ" if not siyah else "UYARI", f"{siyah[:5]}")
        fz = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-vf", "freezedetect=n=0.0005:d=2.5", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
        don = re.findall(r"freeze_start: ([\d.]+)", fz)
        kayit("goruntu", "Donmuş görüntü (>2,5 sn)", "GEÇTİ" if not don else "UYARI", f"{don[:5]}")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", v, "-vf", f"fps=1/{max(1, vs/20):.2f},scale=384:-1,tile=5x4", "-frames:v", "1", os.path.join(d, "pafta.jpg")])
        kayit("goruntu", "Kare paftası", "GEÇTİ", os.path.join(d, "pafta.jpg") + " (gözle incelenmeli)")
    else:
        kayit("goruntu", "Video", "KALDI", "video bulunamadı")
    # 5) Lisans
    lis = json.load(open("public/varlik_lisanslari.json"))
    eksik = []
    for p in glob.glob("public/**/*", recursive=True):
        if os.path.isfile(p) and not p.endswith((".json", ".css", ".txt")):
            r = os.path.relpath(p, "public")
            if r not in lis and not any(k.endswith("/*") and r.startswith(k[:-1]) for k in lis): eksik.append(r)
    kayit("lisans", "Varlık lisans manifesti", "GEÇTİ" if not eksik else "KALDI", f"eksik: {eksik}")
    ozet = {x: sum(1 for s in S if s["durum"] == x) for x in ("GEÇTİ", "UYARI", "KALDI")}
    os.makedirs("kayit", exist_ok=True)
    json.dump({"kimlik": a.kimlik, "ozet": ozet, "kontroller": S}, open(f"kayit/denetim_{a.kimlik}.json", "w"), ensure_ascii=False, indent=1)
    with open(f"kayit/denetim_{a.kimlik}.md", "w") as f:
        f.write(f"# Denetim: {a.kimlik}\n\nÖzet: {ozet}\n\n| Alan | Kontrol | Durum | Ayrıntı |\n|---|---|---|---|\n")
        for s in S: f.write(f"| {s['alan']} | {s['kontrol']} | {s['durum']} | {str(s['detay']).replace('|', '/')} |\n")
    print("ÖZET", ozet)


if __name__ == "__main__":
    main()
