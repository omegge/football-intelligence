"""Karar motoru (karar kaydı v3): market koşulu denetimi, güvenlik kontrolleri ve AYRI durumlar.

Bir seçim için dört durum birbirinden bağımsız tutulur:
- `arastirma`: tamamlandi | kosullu_tamamlandi | veri_bekliyor | yeniden_acildi | pas  (sportif araştırma)
- `oneri`:     finansal_oneri_yok | durduruldu | yok                                  (finansal öneri)
- `oynama`:    kullanici_bildirimi_yok  (asla çıkarım yapılmaz; yalnızca kullanıcı bildirirse ayrı kayıtla)
- `sonuc`:     bekliyor                 (maç sonrası ayrı kayıtla; eski kayıt değişmez)

İlkeler:
- Sportif araştırma tamamlanmış olsa bile doğrulanmış fiyat avantajı yoksa finansal öneri ÜRETİLMEZ.
- Karşıt kanıtın varlığı tek başına araştırmayı durdurmaz (her güçlü adayda karşıt kanıt zaten zorunludur). Yalnızca
  `maddilik()` ölçütlerini sağlayan çürütücü kanıt araştırmayı yeniden açar ve öneriyi durdurur; kaynağı doğrulanmamış
  kritik kanıt yalnızca "veri bekliyor" üretir.
- Eksik veri zayıflık değildir: kanıtsız koşul ya da kritik bekleyen veri `veri_bekliyor` / `kosullu_tamamlandi`
  üretir; `pas` yalnızca araştırmacının açık kararıdır.
- Birleşik marketlerde (ör. "MS1 & Üst", "X/2") her koşul ayrı denetlenir; bir koşulun kanıtı diğerinin yerine geçmez.
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

ESIK_DOSYASI = Path(__file__).resolve().parents[1] / "veri" / "gecici_esikler.json"
CIFT_PAZAR = re.compile(r"^(İlk Yarı ?/ ?Maç Sonucu|İlk Yarı / Maç Skoru|1\. Yarı / 2\. Yarı .+)$")
KADRO_DURUMLARI = ("kesin_dogrulandi", "tahmini", "bilinmiyor")
KOSUL_ETKISI = ("dogrudan", "dolayli")
KAYNAK_DOGRULAMA = ("resmi", "iki_bagimsiz", "tek_kaynak", "ozet")
OYUNCU_ROLU = ("kilit", "ilk11", "rotasyon", "bilinmiyor")
ROL_GEREKEN_TURLER = ("kadro",)
MADDILIK_DISI_TURLER = ("istatistik", "model", "piyasa", "ozel_market")   # yalnızca yeni bilgi türleri maddi olabilir


def esikler(yol: Path = ESIK_DOSYASI) -> dict:
    """Geçici eşikler (veri/gecici_esikler.json). Doğrulanmış değildir; yalnızca bilgi olarak raporlanır."""
    return json.loads(Path(yol).read_text(encoding="utf-8"))["esikler"]


def maddilik(kanit: dict) -> dict:
    """Bir ÇÜRÜTÜCÜ kanıtın maddiliği — açık ölçütlerle, puan ya da kanıt sayısı kullanılmadan. Yalnızca YENİ BİLGİ
    türleri (kadro, haber, taktik, motivasyon, fikstür) maddi olabilir; istatistik/model/piyasa/özel market çatışması
    maddi değildir (aleyhte zincir olarak görünür):
    1. kosul_etkisi = 'dogrudan' (kanıt marketin gerçekleşme koşulunu doğrudan etkiliyor; dolaylı bağlam değil);
    2. model_temsili ≠ 'var' (model bu bilgiyi zaten içeriyorsa yeni bilgi değildir);
    3. kadro kanıtında oyuncu_rolu ∈ {kilit, ilk11} (rotasyon oyuncusunun yokluğu maddi değildir);
    4. kaynak_dogrulama ∈ {resmi, iki_bagimsiz}.
    1–3 sağlanıp yalnızca 4 sağlanmıyorsa: 'dogrulanmamis_kritik' (araştırma veri bekler; yeniden açılmaz, pas değildir).
    Ölçüt bilgisi verilmemişse: 'belirlenmedi' (maddi sayılmaz; neden yazılır)."""
    if kanit.get("tur") in MADDILIK_DISI_TURLER:
        # 30.11 gerçek görev bulgusu: rakibin karşıt istatistiği (ör. "Atalanta deplasmanda 1Y gol 1/5") yeni bir
        # gelişme değil, hipotezin zaten tarttığı veri çatışmasıdır; maddi sayılırsa sıradan çatışmalar araştırmayı
        # sistematik olarak yeniden açar. Bu türler zincir sayımında (aleyhte) görünür, maddilik konusu olmaz.
        return {"sinif": "maddi_degil",
                "eksik": [f"'{kanit.get('tur')}' türü maddilik konusu değil (yeni gelişme değil; çatışma zincir sayısında)"]}
    m = kanit.get("maddilik")
    if not m:
        return {"sinif": "belirlenmedi", "eksik": ["maddilik ölçütleri verilmedi"]}
    eksik = []
    if m.get("kosul_etkisi") != "dogrudan":
        eksik.append(f"koşul etkisi {m.get('kosul_etkisi')} (doğrudan değil)")
    if kanit.get("model_temsili") == "var":
        eksik.append("bilgi modelde zaten temsil ediliyor")
    if kanit.get("tur") in ROL_GEREKEN_TURLER and m.get("oyuncu_rolu") not in ("kilit", "ilk11"):
        eksik.append(f"oyuncu rolü {m.get('oyuncu_rolu')} (kilit/ilk 11 değil)")
    kaynak_ok = m.get("kaynak_dogrulama") in ("resmi", "iki_bagimsiz")
    if not eksik:
        return {"sinif": "maddi" if kaynak_ok else "dogrulanmamis_kritik",
                "eksik": [] if kaynak_ok else [f"kaynak doğrulaması {m.get('kaynak_dogrulama')}"]}
    return {"sinif": "maddi_degil", "eksik": eksik + ([] if kaynak_ok else [f"kaynak doğrulaması {m.get('kaynak_dogrulama')}"])}


def kosullar(market: str, secenek: str) -> list[dict] | None:
    """Seçimin gerçekleşme koşulları. Tekil market → 1 koşul; birleşik market → her parça ayrı koşul.
    Ayrıştırılamayan birleşik market → None (araştırma en fazla 'kosullu_tamamlandi' olabilir)."""
    market, secenek = (market or "").strip(), (secenek or "").strip()
    if " & " in secenek:
        sp = [x.strip() for x in secenek.split(" & ")]
        mp = [x.strip() for x in market.split(" ve ")]
        if len(mp) != len(sp):
            return None
        return [{"id": f"k{i + 1}", "aciklama": f"{m}: {s}"} for i, (m, s) in enumerate(zip(mp, sp))]
    if CIFT_PAZAR.match(market) and "/" in secenek:
        sp = [x.strip() for x in secenek.split("/")]
        mp = [x.strip() for x in re.split(r"\s?/\s?", market)]
        if len(sp) != 2 or len(mp) != 2:
            return None
        return [{"id": f"k{i + 1}", "aciklama": f"{m}: {s}"} for i, (m, s) in enumerate(zip(mp, sp))]
    if " ve " in market:
        return None                                    # birleşik ad ama seçim ayrıştırılamadı
    return [{"id": "k1", "aciklama": f"{market}: {secenek}"}]


def kosul_denetimi(kosul_listesi: list[dict] | None, kanitlar: list[dict], secim: str) -> dict:
    """Her koşul için destekleyen / çürüten BAĞIMSIZ zincirler (aynı ilk kaynak tek zincir).
    Tekil koşullu seçimde kosul_id verilmemiş ilişki o koşula sayılır; birleşik seçimde kosul_id zorunludur
    (verilmemişse 'koşulu belirsiz' olarak ayrı tutulur ve hiçbir koşulu karşılamaz)."""
    if kosul_listesi is None:
        return {"ayrisma": "ayristirilamadi", "kosullar": [], "belirsiz_iliski": []}
    tek = len(kosul_listesi) == 1
    sonuc = {k["id"]: {**k, "destek_zincir": set(), "curuten_zincir": set()} for k in kosul_listesi}
    belirsiz = []
    for x in kanitlar:
        for r in x["iliskiler"]:
            if r["secim"] != secim or r["yon"] == "baglam":
                continue
            kid = r.get("kosul_id") or ("k1" if tek else None)
            if kid is None:
                belirsiz.append(x["id"])
                continue
            hedef = sonuc[kid]["destek_zincir" if r["yon"] == "destekler" else "curuten_zincir"]
            hedef.add(x["zincir"])
    return {"ayrisma": "tekil" if tek else "birlesik",
            "kosullar": [{**v, "destek_zincir": len(v["destek_zincir"]), "curuten_zincir": len(v["curuten_zincir"]),
                          "kanitsiz": not v["destek_zincir"]} for v in sonuc.values()],
            "belirsiz_iliski": sorted(set(belirsiz))}


def guvenlik(secim_kaydi: dict, kanitlar: list[dict], aday_kriteri: dict | None, kadro_durumu: str,
             baslama_tr: str) -> list[dict]:
    """Kaynak, kadro, model eskimesi ve takım eşleştirme kontrolleri. 'uyari' araştırmayı en fazla koşullu yapar;
    'engel' yalnızca finansal öneriyi engeller (araştırmayı reddetmez)."""
    out = []
    destek = [x for x in kanitlar for r in x["iliskiler"]
              if r["secim"] == secim_kaydi["anahtar"] and r["yon"] == "destekler"]
    if destek and not any(x.get("erisim") in ("tam_sayfa", "veri") for x in destek):
        out.append({"kontrol": "kaynak", "durum": "uyari", "neden": "destekleyen kanıtların hepsi arama özeti (tam sayfa/veri yok)"})
    else:
        out.append({"kontrol": "kaynak", "durum": "gecti" if destek else "uyari",
                    "neden": None if destek else "destekleyen kanıt yok"})
    out.append({"kontrol": "kadro", "durum": "gecti" if kadro_durumu == "kesin_dogrulandi" else "uyari",
                "neden": None if kadro_durumu == "kesin_dogrulandi" else f"kesin ilk 11 doğrulanmadı ({kadro_durumu})"})
    p = secim_kaydi["bagimsiz_olasilik"]
    if p.get("durum") == "var":
        es = esikler()
        neden = []
        mac_gun = datetime.fromisoformat(baslama_tr).date()
        if p.get("veri_kesimi"):
            bosluk = (mac_gun - datetime.fromisoformat(p["veri_kesimi"]).date()).days
            if bosluk > es["veri_kesimi_gun"]["deger"]:
                neden.append(f"veri kesimi {bosluk} gün (geçici sınır {es['veri_kesimi_gun']['deger']})")
        pp = p.get("parametre_penceresi") or {}
        if pp.get("pencere_son"):
            eski = (mac_gun - datetime.fromisoformat(pp["pencere_son"]).date()).days
            if eski > es["e3_parametre_penceresi_gun"]["deger"]:
                neden.append(f"E3 parametre penceresi {pp['pencere_son']} ({eski} gün; geçici sınır "
                             f"{es['e3_parametre_penceresi_gun']['deger']})")
        # Geçici (doğrulanmamış) eşik: yalnızca BİLGİ; araştırma durumunu değiştirmez.
        out.append({"kontrol": "model_eskimesi", "durum": "bilgi" if neden else "gecti", "neden": "; ".join(neden) or None,
                    "esik_durumu": "gecici_dogrulanmamis (veri/gecici_esikler.json)"})
    te = (aday_kriteri or {}).get("takim_eslemesi_dondurma") or {}
    if te.get("durum") == "yok":
        out.append({"kontrol": "takim_eslemesi", "durum": "uyari", "neden": "dondurma kapısında takım eşlemesi belirsiz (model yok)"})
    elif aday_kriteri is None:
        out.append({"kontrol": "takim_eslemesi", "durum": "uyari", "neden": "aday kaydı yok; eşleme durumu bilinmiyor"})
    else:
        out.append({"kontrol": "takim_eslemesi", "durum": "gecti", "neden": None})
    if not secim_kaydi["basabas"]["oynanabilir"]:
        out.append({"kontrol": "oynanabilirlik", "durum": "engel", "neden": f"oran durumu: {secim_kaydi.get('oynanabilirlik')}"})
    return out


def durumlar(karar: str, kd: dict, maddi_curuten: list[str], bekleyen: list[dict], guv: list[dict],
             fiyat: dict, dogrulanmamis_kritik: list[str] | None = None) -> dict:
    """Ayrı araştırma / öneri / oynama / sonuç durumları. Pas, yeniden açılma ve veri bekleme gerekçeleri AYRI
    alanlarda tutulur (bir maçta birden fazlası aynı anda geçerli olabilir; araştırma durumu öncelik sırasıyla seçilir:
    pas (yalnızca açık karar) > yeniden_acildi > veri_bekliyor > kosullu_tamamlandi > tamamlandi)."""
    dogrulanmamis_kritik = dogrulanmamis_kritik or []
    pas_n = [f"araştırmacı kararı: {karar}"] if karar in ("pas", "elendi") else []
    yeniden_n = [f"maddi karşıt kanıt (resmî/iki bağımsız kaynak, doğrudan koşul etkisi, modelde yok): {maddi_curuten}"] \
        if maddi_curuten else []
    bekle_n = []
    if karar == "arastirma_bekliyor":
        bekle_n.append("araştırmacı: kapasite/veri bekliyor")
    if any(b.get("kritik") for b in bekleyen):
        bekle_n.append("kritik veri bekleniyor: " + ", ".join(b["veri"] for b in bekleyen if b.get("kritik")))
    if dogrulanmamis_kritik:
        bekle_n.append(f"doğrulanmamış kritik karşıt kanıt (resmî/ikinci kaynak aranıyor): {dogrulanmamis_kritik}")
    if kd["ayrisma"] != "ayristirilamadi" and kd["kosullar"] and all(k["kanitsiz"] for k in kd["kosullar"]):
        bekle_n.append("hiçbir koşul için destekleyen kanıt yok")
    neden = []
    if pas_n:
        ar = "pas"
        neden += pas_n
    elif yeniden_n:
        ar = "yeniden_acildi"
        neden += yeniden_n
    elif bekle_n:
        ar = "veri_bekliyor"
        neden += bekle_n
    elif kd["ayrisma"] == "ayristirilamadi":
        ar = "kosullu_tamamlandi"
        neden.append("birleşik market koşulları ayrıştırılamadı")
    else:
        kanitsiz = [k["aciklama"] for k in kd["kosullar"] if k["kanitsiz"]]
        uyari = [g for g in guv if g["durum"] == "uyari"]
        acik = [b["veri"] for b in bekleyen]
        if kanitsiz:
            neden.append(f"kanıtsız koşul: {kanitsiz}")
        # 30.11 kullanıcı kuralı: maddi olmayan karşıt istatistik de seçimin gücünü düşürür. Bir koşulda çürüten
        # bağımsız zincir sayısı destekleyene eşit ya da fazlaysa araştırma en fazla "koşullu" olur (yeniden açılmaz).
        zayif = [f"{k['aciklama']} (destek {k['destek_zincir']} / çürüten {k['curuten_zincir']})"
                 for k in kd["kosullar"] if not k["kanitsiz"] and k["curuten_zincir"] >= k["destek_zincir"]]
        if zayif:
            neden.append(f"karşıt kanıtla dengelenmiş koşul: {zayif}")
        if uyari:
            neden.append("güvenlik uyarısı: " + "; ".join(f"{g['kontrol']} ({g['neden']})" for g in uyari))
        if acik:
            neden.append(f"kritik olmayan bekleyen veri: {acik}")
        if karar == "dogrulama_gerekli":
            neden.append("araştırmacı daha fazla doğrulama istedi")
        ar = "kosullu_tamamlandi" if neden else "tamamlandi"
    if ar == "yeniden_acildi":
        oneri, on = "durduruldu", "maddi karşıt kanıt: öneri durduruldu, araştırma yeniden açıldı"
    elif ar == "pas":
        oneri, on = "yok", "pas"
    elif any(g["durum"] == "engel" for g in guv):
        oneri, on = "finansal_oneri_yok", "güvenlik engeli: " + "; ".join(g["neden"] for g in guv if g["durum"] == "engel")
    elif fiyat.get("dogrulanmis_avantaj"):
        oneri, on = "finansal_oneri_yok", "bu sürümde doğrulanmış avantaj kapısı kapalı"   # savunma
    else:
        oneri, on = "finansal_oneri_yok", ("doğrulanmış fiyat avantajı yok"
                                           + (f" ({fiyat.get('neden')})" if fiyat.get("neden") else ""))
    return {"arastirma": ar, "arastirma_nedeni": neden, "pas_nedeni": pas_n, "yeniden_acilma_nedeni": yeniden_n,
            "veri_bekleme_nedeni": bekle_n,
            "sportif_aday": karar == "guclu_aday" and ar in ("tamamlandi", "kosullu_tamamlandi"),
            "oneri": oneri, "oneri_nedeni": on,
            "oynama": "kullanici_bildirimi_yok", "sonuc": "bekliyor"}
