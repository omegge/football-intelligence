"""Faz 1 — Otomatik kapsamlı değerlendirme tablosu (ilk sürüm).

Günün değiştirilemez karar kayıtlarından (SHA-256 doğrulanarak) ve en son aday kaydından tabloyu üretir:
güçlü adaylar, doğrulama gerekenler, araştırma bekleyenler, ilginç özel marketler, pas geçilen/elenenler.

- Yeni olasılık, puan ya da ağırlık ÜRETMEZ; yalnızca kayıtlardaki alanları gösterir.
- Bir maç birden çok turda karara bağlandıysa en yeni tur gösterilir, tur sayısı yazılır; eski turlar değişmez.
- Karar kaydı olmayan taranabilir maçlar "değerlendirilmedi" diye sayılır; zayıf aday sayılmaz.
- Geçmiş tarih testi kayıtları (`gecmis_test`) canlı tabloya karışmaz; `test=True` ile ayrıca gösterilir.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import aday as A

BASLIKLAR = (("guclu_aday", "En güçlü araştırma adayları"), ("dogrulama_gerekli", "Daha fazla doğrulama gerekenler"),
             ("arastirma_bekliyor", "Araştırma bekleyen güçlü adaylar (kapasite)"), ("pas", "Pas geçilenler"),
             ("elendi", "Ön taramada elenenler"))
OZEL_AILELER = ("ilk_yari", "ikinci_yari", "iy_ms", "birlesik", "handikap", "skor", "korner", "kart", "oyuncu")
DURUM_ETIKETI = {"tamamlandi": "tamamlandı", "kosullu_tamamlandi": "koşullu tamamlandı", "veri_bekliyor": "veri bekliyor",
                 "yeniden_acildi": "YENİDEN AÇILDI", "pas": "pas"}
ONERI_ETIKETI = {"finansal_oneri_yok": "finansal öneri yok", "durduruldu": "DURDURULDU", "yok": "—"}
ETIKET = {"dogrulanmamis_model_fiyat_farki": "doğrulanmamış model–fiyat farkı",
          "fiyat_modelin_ustunde_degil": "fiyat modelin üstünde değil", "model_guncel_degil": "model güncel değil",
          "hesaplanamaz": "hesaplanamaz"}


def kayitlar(gun: str, kok: Path | None = None, test: bool = False) -> dict:
    kok = Path(kok) if kok is not None else A.KARAR_KOK
    y = kok / "kayit.jsonl"
    satirlar = [json.loads(x) for x in y.read_text(encoding="utf-8").splitlines() if x.strip()] if y.exists() else []
    kararlar, adaylar, bozuk = [], [], []
    for s in satirlar:
        if s.get("gun") != gun:
            continue
        try:
            k = A.degismez_oku(kok / s["dosya"])
        except (ValueError, FileNotFoundError, KeyError) as e:
            bozuk.append({"dosya": s.get("dosya"), "hata": str(e)[:120]})
            continue
        if bool(k.get("gecmis_test")) != test:
            continue
        (adaylar if s["tur"].startswith("aday_kaydi") else kararlar).append((s, k))
    return {"kararlar": sorted(kararlar, key=lambda x: x[1]["olusturma_utc"]),
            "aday": sorted(adaylar, key=lambda x: x[1]["olusturma_utc"]), "bozuk": bozuk}


def ozet(gun: str, kok: Path | None = None, test: bool = False) -> dict:
    r = kayitlar(gun, kok, test)
    son: dict = {}
    turlar: dict = {}
    for s, k in r["kararlar"]:
        for x in k["kararlar"]:
            son[x["kod"]] = {**x, "_kayit": s["dosya"], "_utc": k["olusturma_utc"], "_ileri": k.get("ileriye_donuk")}
            turlar[x["kod"]] = turlar.get(x["kod"], 0) + 1
    aday = r["aday"][-1][1] if r["aday"] else None
    taranir = [m for m in (aday or {}).get("maclar", []) if m.get("kapsam") == "taranir"]
    return {"gun": gun, "son": son, "turlar": turlar, "aday": aday, "taranir": len(taranir),
            "degerlendirilmedi": len([m for m in taranir if m["kod"] not in son]), "bozuk": r["bozuk"],
            "karar_dosyasi": len(r["kararlar"])}


def _yuzde(p) -> str:
    return "—" if p is None else f"%{p * 100:.1f}".replace(".", ",")


def _satir(x: dict, s: dict) -> str:
    p = s["bagimsiz_olasilik"]
    pv = f"{_yuzde(p['deger'])} ({p['model']}; {p['model_marketi']})" if p["durum"] == "var" else "hesaplanamaz"
    ko = s.get("kanit_ozeti") or {}
    lehte = f"{ko.get('destekleyen_zincir', 0)} zincir" + (f" (+{len(ko['modelde_zaten_temsil'])} modelde)" if ko.get("modelde_zaten_temsil") else "")
    aleyhte = f"{ko.get('curuten_zincir', 0)} zincir" + (" · model dışı" if ko.get("model_disi_curuten") else "")
    olay = "; ".join(f"{o['olay']} {o['sayi']}/{o['n']}" for o in s.get("olay_sayilari") or []) or "—"
    temsil = sorted({k["model_temsili"] for k in x.get("kanitlar") or []
                     if any(r["secim"] == s.get("anahtar") for r in k["iliskiler"])}) or ["—"]
    du = s.get("durumlar") or {}
    kd = s.get("kosul_denetimi") or {}
    kos = ", ".join(f"{k['id']}:{k['destek_zincir']}/{k['curuten_zincir']}" for k in kd.get("kosullar") or []) \
        or ("ayrıştırılamadı" if kd.get("ayrisma") == "ayristirilamadi" else "—")
    ar = DURUM_ETIKETI.get(du.get("arastirma"), du.get("arastirma") or "— (v2 kayıt)")
    return (f"| {x['karsilasma']} | {x['baslama_tr'][11:16]} | {s['market_adi']} — {s['secenek_adi']} | {s['oran']} "
            f"({(s.get('cekim_utc') or '')[11:16]}Z) | {_yuzde(s['basabas']['basabas_esigi'])} | {pv} | "
            f"{ETIKET.get(s['basabas']['durum'], s['basabas']['durum'])} | {olay} | {lehte} | {aleyhte} | {', '.join(temsil)} | {kos} | {ar} | {ONERI_ETIKETI.get(du.get('oneri'), du.get('oneri') or '—')} |")


def tablo_md(gun: str, kok: Path | None = None, test: bool = False) -> str:
    o = ozet(gun, kok, test)
    L = [f"## Değerlendirme tablosu — {gun}" + (" · GEÇMİŞ TEST" if test else "")]
    a = o["aday"]
    if a:
        L.append(f"Kriter kaydı `{a.get('bulten')}` ({a['olusturma_utc']}"
                 + (f", kesim {a['kesim_utc']}" if a.get("kesim_utc") else "") + f"): {a['mac_sayisi']} maç, "
                 f"taranabilir {o['taranir']}; karara bağlanan {len(o['son'])}; **değerlendirilmeyen {o['degerlendirilmedi']}** "
                 "(zayıf aday sayılmaz). Karar dosyası: " + str(o["karar_dosyasi"]) + ".")
    else:
        L.append("Bu gün için kriter kaydı yok (`aday --gun`); değerlendirilmeyen maç sayısı bilinmiyor.")
    if o["bozuk"]:
        L.append(f"**SHA-256 doğrulanamayan kayıt:** {o['bozuk']}")
    ileri = next((x["_ileri"] for x in o["son"].values() if x.get("_ileri")), None)
    L.append("> Başabaş eşiği = 1/oran; olasılık değildir. Pozitif fark doğrulanmış avantaj değildir"
             + (f" (ileriye dönük puanlı tahmin {ileri['puanli_tahmin']}/{ileri['esik']})" if ileri else "")
             + ". Olay sayıları olasılık değildir. Zincir = bağımsız ilk kaynak (puan değil). Kupon değildir.\n")
    bas = ("| Maç | TR | Market — seçenek | Oran (çekim) | Başabaş | Bağımsız p | Fiyat durumu | Olay sayıları | "
           "Lehte | Aleyhte | Modelde temsil | Koşul (destek/çürüten zincir) | Araştırma | Öneri |\n"
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for karar, baslik in BASLIKLAR:
        satirlar = [(x, s) for x in o["son"].values() for s in x["secimler"] if (s.get("karar") or x["karar"]) == karar]
        grup = [x for x in o["son"].values() if x["karar"] == karar
                or any((s.get("karar") or x["karar"]) == karar for s in x["secimler"])]
        if not grup:
            continue
        L.append(f"### {baslik} ({len(grup)})")
        if satirlar:
            L.append(bas)
            for x, s in sorted(satirlar, key=lambda t: t[0]["baslama_tr"]):
                L.append(_satir(x, s))
        grup = [x for x in grup if x["karar"] == karar]
        for x in sorted(grup, key=lambda x: x["baslama_tr"]):
            tur = o["turlar"][x["kod"]]
            L.append(f"- **{x['karsilasma']}** ({x['lig']}, {x['asama']}{', ' + str(tur) + ' tur' if tur > 1 else ''}): "
                     f"{x['gerekce']}" + (f" · Karşıt: {x['karsit_kanit']}" if x.get("karsit_kanit") else "")
                     + (f" · Eksik kanıt: {', '.join(x['eksik_kanit'])}" if x.get("eksik_kanit") else "")
                     + (f" · İlişkisiz kanıt: {x['iliskisiz_kanitlar']}" if x.get("iliskisiz_kanitlar") else ""))
    ozel = [(x, s) for x in o["son"].values() for s in x["secimler"]
            if (s.get("karar") or x["karar"]) in ("guclu_aday", "dogrulama_gerekli", "arastirma_bekliyor") and any(A.AILELER[f].search(s["market_adi"]) for f in OZEL_AILELER)]
    if ozel:
        L.append(f"### İlginç özel marketler ({len(ozel)})")
        L.append(bas)
        L.extend(_satir(x, s) for x, s in sorted(ozel, key=lambda t: t[0]["baslama_tr"]))
    acilan = [(x, s) for x in o["son"].values() for s in x["secimler"]
              if (s.get("durumlar") or {}).get("arastirma") == "yeniden_acildi"]
    if acilan:
        L.append(f"### Maddi karşıt kanıtla yeniden açılan / önerisi durdurulan ({len(acilan)})")
        for x, s in acilan:
            L.append(f"- {x['karsilasma']} · {s['market_adi']} — {s['secenek_adi']}: {'; '.join(s['durumlar']['arastirma_nedeni'])}")
    if not o["son"]:
        L.append("Bu gün için karar kaydı yok (`karar-kaydet`).")
    else:
        L.append("\n> Öneri sütunu finansal öneridir: doğrulanmış fiyat avantajı olmadan üretilmez. Oynama durumu yalnızca "
                 "kullanıcı bildirirse ayrı kayıtla tutulur; sonuç maç sonrası ayrı kayıttır.")
    return "\n".join(L)
