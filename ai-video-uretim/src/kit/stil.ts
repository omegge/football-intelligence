import { continueRender, delayRender, staticFile } from "remotion";
import fontlar from "../../public/fontlar/fontlar.json";

// Yazı tipleri yerelden yüklenir (render tarayıcısı ağa çıkmaz). Lisans: SIL OFL 1.1 — public/fontlar/LISANS.txt
const yukleniyor = typeof document !== "undefined" ? delayRender("yerel yazı tipleri") : null;
if (typeof document !== "undefined") {
  Promise.all(
    fontlar.map((f) => {
      const ff = new FontFace(f.aile, `url(${staticFile(f.dosya)}) format("woff2")`, { weight: f.agirlik, unicodeRange: f.unicodeRange });
      return ff.load().then((y) => document.fonts.add(y));
    }),
  ).then(() => yukleniyor !== null && continueRender(yukleniyor));
}
export const BASLIK = "'Space Grotesk', sans-serif";
export const MONO = "'JetBrains Mono', monospace";

export type Sinif = "ANALITIK" | "SAYISAL" | "OLCEKLEME" | "GORSEL" | "OLCUM" | "LITERATUR";

/** Görsel kimlik temaları: aynı modüller, farklı tasarım dilleri. */
export const TEMALAR = {
  olcum: {
    ad: "Ölçüm Aleti",
    zemin: "#05070c",
    metin: "#eef3fa",
    ikincil: "#8e9bb0",
    cizgi: "rgba(238,243,250,0.55)",
    sinif: { ANALITIK: "#eef3fa", SAYISAL: "#5fd4ff", OLCEKLEME: "#ffb547", GORSEL: "#8e9bb0", OLCUM: "#9be38f", LITERATUR: "#c9a8ff" } as Record<Sinif, string>,
  },
  stilize: {
    ad: "Stilize Harita",
    zemin: "#0f1a2b",
    metin: "#fdf6e3",
    ikincil: "#a9b6c8",
    cizgi: "rgba(253,246,227,0.7)",
    sinif: { ANALITIK: "#fdf6e3", SAYISAL: "#7fe3ff", OLCEKLEME: "#ffc861", GORSEL: "#a9b6c8", OLCUM: "#a8f0a0", LITERATUR: "#d6bcff" } as Record<Sinif, string>,
  },
};
export type Tema = (typeof TEMALAR)["olcum"];

export const SINIF_ETIKET: Record<string, Record<Sinif, string>> = {
  en: { ANALITIK: "CALCULATED", SAYISAL: "SIMULATED", OLCEKLEME: "ROUGH ESTIMATE", GORSEL: "ILLUSTRATION", OLCUM: "MEASURED", LITERATUR: "FROM LITERATURE" },
  tr: { ANALITIK: "HESAPLANDI", SAYISAL: "SİMÜLE EDİLDİ", OLCEKLEME: "KABA TAHMİN", GORSEL: "CANLANDIRMA", OLCUM: "ÖLÇÜLDÜ", LITERATUR: "LİTERATÜR" },
};
