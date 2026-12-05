import veri from "../../veri/u1_modeller.json";
import { TEMALAR } from "../../kit/stil";

export const M = veri;
export const R_KM = 6371;
export const MESAFE_SIMDI = M.mesafe_km.simdi / R_KM; // ≈60,3 Dünya yarıçapı
export const MESAFE_YENI = M.mesafe_km.yeni / R_KM; // ≈30,2

export type Zamanlama = {
  dil: "en" | "tr";
  fps: number;
  toplam_sn: number;
  bolumler: { id: string; bas_sn: number; sure_sn: number; sahne?: string; baslik?: string | null; no?: number | null }[];
  kelimeler: { k: string; bas: number; son: number }[];
};

export type SahneProps = { sure: number; dil: "en" | "tr"; tema: (typeof TEMALAR)["olcum"]; stil: "gercekci" | "stilize" };

export const sayi = (v: number, dil: string, ondalik = 0) =>
  v.toLocaleString(dil === "tr" ? "tr-TR" : "en-US", { minimumFractionDigits: ondalik, maximumFractionDigits: ondalik });

export const METIN = {
  en: {
    bugunkuAy: "Today's Moon · same lens",
    alan: "Apparent area",
    mesafe: "Earth–Moon distance",
    olcek: "Distances to true scale",
    gelgitCekim: "Tidal pull",
    teorikGelgit: "Idealized-ocean lunar tide",
    abarti: (k: string) => `Bulge exaggerated ~${k}× for visibility`,
    kiyi: "Coastal tides: not modelled",
    gun: "Day",
    yeniYorunge: "New orbit · simulated",
    eskiYorunge: "Today's orbit",
    ay: "One month ≈",
    gunBirim: " days",
    golge: "Total-eclipse shadow",
    bugunGolge: "Today's maximum ≈ 270 km",
    tamlik: "Totality ≈",
    dk: " min",
    surtunme: "Tidal friction",
    uzaklasma: "Moon drifts outward",
    yil: " m / yr",
    slogan: "We don't guess. We compute.",
    lejant: "Every number in this pilot is labelled by how it was obtained",
    kaynak: "Sources: NASA NSSDC fact sheets · CODATA 2018 · our Sun–Earth–Moon N-body simulation",
    telefoto: "Telephoto view · sizes to scale",
  },
  tr: {
    bugunkuAy: "Bugünkü Ay · aynı lens",
    alan: "Görünür alan",
    mesafe: "Dünya–Ay mesafesi",
    olcek: "Mesafeler gerçek ölçekte",
    gelgitCekim: "Gelgit çekimi",
    teorikGelgit: "İdeal okyanusta ay gelgiti",
    abarti: (k: string) => `Şişkinlik görünürlük için ~${k}× abartıldı`,
    kiyi: "Kıyı gelgitleri: modellenmedi",
    gun: "Gün",
    yeniYorunge: "Yeni yörünge · simülasyon",
    eskiYorunge: "Bugünkü yörünge",
    ay: "Bir ay ≈",
    gunBirim: " gün",
    golge: "Tam tutulma gölgesi",
    bugunGolge: "Bugünkü en fazla ≈ 270 km",
    tamlik: "Tam tutulma ≈",
    dk: " dk",
    surtunme: "Gelgit sürtünmesi",
    uzaklasma: "Ay dışarı kayar",
    yil: " m / yıl",
    slogan: "Tahmin etmiyoruz. Hesaplıyoruz.",
    lejant: "Bu pilottaki her sayı nasıl elde edildiğine göre etiketlendi",
    kaynak: "Kaynaklar: NASA NSSDC bilgi sayfaları · CODATA 2018 · kendi Güneş–Dünya–Ay N-cisim simülasyonumuz",
    telefoto: "Telefoto görünüm · boyutlar ölçekli",
  },
};
