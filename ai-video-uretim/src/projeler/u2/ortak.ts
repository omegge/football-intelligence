import veri from "../../veri/u2_modeller.json";
import type { Bant } from "../../kit/gokyuzu/HalkaGokyuzu";

export const M = veri;
export const R_KM = 6371;
/** Halka bantları: modeldeki "orta" optik derinlik (hesap/u2_modeller.py halka_profili). */
export const BANTLAR: Bant[] = M.halka_profili.map((b) => ({ ic: b.ic, dis: b.dis, tau: b.tau_orta }));
export const EGIM = M.egim_derece;
export type Sehir = keyof typeof M.sehirler;
export const sehir = (ad: Sehir) => M.sehirler[ad];

export { sayi } from "../u1/ortak";
export type { Zamanlama, SahneProps } from "../u1/ortak";

export const METIN = {
  en: {
    sehirAd: { Quito: "Quito", Istanbul: "Istanbul", London: "London", Reykjavik: "Reykjavik", "Mexico City": "Mexico City" } as Record<string, string>,
    bakis: (yon: string) => `Looking ${yon} · wide angle · simulated`,
    yon: { guney: "south", dogu: "east" } as Record<string, string>,
    disKenar: "Ring's outer edge",
    ufukUstu: "above the horizon",
    golgeBosluk: "Earth's shadow on the ring",
    oran: "Saturn's main rings, scaled to Earth",
    oranAlt: "Same proportions · same ice density",
    icKenar: "Inner edge", disKenarK: "Outer edge", genislik: "Width",
    iss: "Space Station altitude (ISS)", roche: "Ice Roche limit", rocheAlt: "inside it, the ice can't gather into a moon",
    kisGolge: "Winter solstice, noon: ring shadow",
    kisGolgeAlt: "latitudes in the winter hemisphere",
    kayip: "Istanbul, winter solstice: direct sunlight lost",
    kayipNot: "Direct sunlight only · scattered light not included",
    enlem: (e: number) => `${Math.abs(e).toFixed(1)}° ${e >= 0 ? "N" : "S"}`,
    yaz: "Summer night", kis: "Winter",
    slogan: "We don't guess. We compute.",
    kaynak: "Ring data: NASA NSSDC Saturnian Rings Fact Sheet (2022) · geometry and shadow model: ours",
    cizgi: "a line", kemer: "an arch", bant: "a low band", yok: "almost nothing",
  },
  tr: {
    sehirAd: { Quito: "Quito", Istanbul: "İstanbul", London: "Londra", Reykjavik: "Reykjavik", "Mexico City": "Meksiko" } as Record<string, string>,
    bakis: (yon: string) => `${yon} bakış · geniş açı · simülasyon`,
    yon: { guney: "Güneye", dogu: "Doğuya" } as Record<string, string>,
    disKenar: "Halkanın dış kenarı",
    ufukUstu: "ufkun üstünde",
    golgeBosluk: "Halkada Dünya'nın gölgesi",
    oran: "Satürn'ün ana halkaları, Dünya'ya ölçeklendi",
    oranAlt: "Aynı oranlar · aynı buz yoğunluğu",
    icKenar: "İç kenar", disKenarK: "Dış kenar", genislik: "Genişlik",
    iss: "Uzay İstasyonu yüksekliği (ISS)", roche: "Buz için Roche sınırı", rocheAlt: "içinde buz bir aya toplanamaz",
    kisGolge: "Kış gündönümü, öğle: halka gölgesi",
    kisGolgeAlt: "kış yarıküresinde enlem",
    kayip: "İstanbul, kış gündönümü: kaybolan doğrudan güneş ışığı",
    kayipNot: "Yalnızca doğrudan güneş ışığı · saçılan ışık dahil değil",
    enlem: (e: number) => `${Math.abs(e).toFixed(1).replace(".", ",")}° ${e >= 0 ? "K" : "G"}`,
    yaz: "Yaz gecesi", kis: "Kış",
    slogan: "Tahmin etmiyoruz. Hesaplıyoruz.",
    kaynak: "Halka verisi: NASA NSSDC Satürn Halkaları bilgi sayfası (2022) · geometri ve gölge modeli: bizim",
    cizgi: "bir çizgi", kemer: "bir kemer", bant: "alçak bir bant", yok: "neredeyse hiçbir şey",
  },
};
