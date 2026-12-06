import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { BASLIK } from "./stil";

export type AltyaziKelime = { k: string; bas: number; son: number }; // saniye

/** Kelimeleri sayfalara böler: en çok ~42 karakter; cümle sonlarında sayfa kırılır. */
export const sayfala = (kelimeler: AltyaziKelime[], maks = 42) => {
  const sayfalar: AltyaziKelime[][] = [];
  let cur: AltyaziKelime[] = [];
  let uz = 0;
  for (const w of kelimeler) {
    if (cur.length && (uz + w.k.length + 1 > maks || /[.!?]$/.test(cur[cur.length - 1].k))) {
      sayfalar.push(cur); cur = []; uz = 0;
    }
    cur.push(w); uz += w.k.length + 1;
  }
  if (cur.length) sayfalar.push(cur);
  return sayfalar;
};

/** Kelime kelime vurgulamalı altyazı (alt orta, kutusuz, gölgeli). */
export const Altyazi: React.FC<{ kelimeler: AltyaziKelime[]; vurgu?: string; alt?: number; yan?: number; boyut?: number; maks?: number }> = ({ kelimeler, vurgu = "#ffd38a", alt = 92, yan = 160, boyut = 50, maks = 42 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const sayfalar = sayfala(kelimeler, maks);
  const s = sayfalar.find((p, i) => t >= p[0].bas - 0.05 && (i === sayfalar.length - 1 ? t <= p[p.length - 1].son + 0.6 : t < sayfalar[i + 1][0].bas - 0.05));
  if (!s) return null;
  const o = interpolate(t, [s[0].bas - 0.05, s[0].bas + 0.08], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: yan, right: yan, bottom: alt, textAlign: "center", opacity: o }}>
      <span style={{ fontFamily: BASLIK, fontSize: boyut, fontWeight: 500, lineHeight: 1.25, textShadow: "0 2px 4px rgba(0,0,0,0.95), 0 0 22px rgba(0,0,0,0.8)" }}>
        {s.map((w, i) => (
          <span key={i} style={{ color: t >= w.bas && t < w.son + 0.08 ? vurgu : "#f3f6fb" }}>
            {w.k}
            {i < s.length - 1 ? " " : ""}
          </span>
        ))}
      </span>
    </div>
  );
};
