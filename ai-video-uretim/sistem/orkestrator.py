"""Çok kanallı üretim orkestratörü — aşamaları kanal profiline göre sırayla çalıştırır, durum ve ölçümleri kaydeder.

Aşamalar (her biri bağımsız, yeniden denenebilir, çıktısı dosya):
  arastirma   → ../ai-video-arastirma/scripts (YouTube herkese açık veri) — konu boşlukları, rakip metrikleri
  konu        → puanlanmış fikir havuzundan seçim (kanal stratejisi + geçmiş performans)
  hesap       → hesap/<konu>_modeller.py + test_<konu>_modeller.py (testler geçmeden ilerlemez)
  senaryo     → senaryo/<konu>.json (her sayısal iddia model anahtarına bağlı)
  uretim      → uretim/pilot_uret.py (TTS, hizalama, müzik/SFX, miks, render, mux, SRT)
  denetim     → uretim/denetim.py (bilimsel eşleşme, WER, loudness, altyazı uyumu, kare kontrolü, lisans)
  paket       → küçük resim, başlık, açıklama, Shorts
  yukleme     → sistem/youtube.py (KURU ÇALIŞMA; gerçek yükleme yalnızca açık onayla)
  analitik    → sistem/youtube.py analitik → kayit/performans/
  ogrenme     → başarılı/başarısız videoların özelliklerinden sonraki konu puanlarına geri besleme
Kullanım: python3 sistem/orkestrator.py <kanal_id> <konu_id> [asama ...]
"""
import json, os, subprocess, sys, time

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DURUM_DIZIN = os.path.join(KOK, "kayit", "durum")


def profil(kanal):
    return json.load(open(os.path.join(KOK, "sistem", "kanallar", f"{kanal}.json")))


def calistir(ad, cmd):
    t0 = time.time()
    r = subprocess.run(cmd, cwd=KOK, capture_output=True, text=True)
    return {"asama": ad, "komut": " ".join(cmd), "kod": r.returncode, "sure_sn": round(time.time() - t0, 1), "son_cikti": (r.stdout + r.stderr)[-1500:]}


ASAMALAR = {
    "hesap": lambda k, t: [sys.executable, f"hesap/test_{t}_modeller.py"],
    "uretim_en": lambda k, t: [sys.executable, "uretim/pilot_uret.py", "--dil", "en", "--motor", profil(k)["ses"]["en"]["motor"], "--ses", profil(k)["ses"]["en"]["ses"], "--render"],
    "denetim": lambda k, t: [sys.executable, "uretim/denetim.py", t],
    "yukleme_kuru": lambda k, t: [sys.executable, "sistem/youtube.py", "yukle", f"out/{t}_paket/meta_en.json"],
    "defter": lambda k, t: [sys.executable, "sistem/defter.py", "ozet"],
}


def main():
    kanal, konu, *istenen = sys.argv[1:]
    p = profil(kanal)
    os.makedirs(DURUM_DIZIN, exist_ok=True)
    durum_yol = os.path.join(DURUM_DIZIN, f"{kanal}_{konu}.json")
    durum = json.load(open(durum_yol)) if os.path.exists(durum_yol) else {"kanal": kanal, "konu": konu, "gecmis": []}
    for a in istenen or ["hesap", "denetim", "defter"]:
        if a.startswith("yukleme") and p["yayin"]["otomatik_yukleme"] is not True and a != "yukleme_kuru":
            durum["gecmis"].append({"asama": a, "kod": "ATLANDI", "neden": "otomatik yükleme kapalı (açık onay gerekli)"}); continue
        s = calistir(a, ASAMALAR[a](kanal, konu)); durum["gecmis"].append(s)
        print(f"{a}: kod={s['kod']} {s['sure_sn']} sn")
        if s["kod"] != 0:
            print("Durdu: aşama başarısız — çıktı:\n" + s["son_cikti"]); break
    json.dump(durum, open(durum_yol, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
