import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

/** Sinematik bitiriş: vinyet + film greni (kareye bağlı, belirlenimci) + isteğe bağlı sinemaskop bantları. */
export const Sinematik: React.FC<{ gren?: number; vinyet?: number; bant?: number }> = ({ gren = 0.05, vinyet = 0.55, bant = 0 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,${vinyet}) 100%)` }} />
      {gren > 0 && (
        <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, opacity: gren, mixBlendMode: "overlay" }}>
          <filter id={`gren${f}`}>
            <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={f % 97} />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <rect width="100%" height="100%" filter={`url(#gren${f})`} />
        </svg>
      )}
      {bant > 0 && (
        <>
          <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: bant, background: "#000" }} />
          <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: bant, background: "#000" }} />
        </>
      )}
    </AbsoluteFill>
  );
};

/** Geçiş örtüsü: 'isik' (beyazımsı ışık patlaması), 'karanlik' (siyaha geçiş). Sahnenin başında/sonunda kullanılır. */
export const Gecis: React.FC<{ tur: "isik" | "karanlik"; kare: number; sure?: number }> = ({ tur, kare, sure = 14 }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [kare - sure / 2, kare, kare + sure / 2], [0, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const renk = tur === "isik" ? "radial-gradient(circle at 60% 45%, rgba(255,240,220,1), rgba(255,200,150,0.6) 40%, rgba(0,0,0,0) 80%)" : "#000";
  return <AbsoluteFill style={{ background: renk, opacity: o, pointerEvents: "none" }} />;
};

/** Sahneye giriş/çıkış solması (her sahne kendi içinde kullanır). */
export const useSolma = (sure: number, giris = 10, cikis = 10) => {
  const f = useCurrentFrame();
  return Math.min(interpolate(f, [0, giris], [0, 1], { extrapolateRight: "clamp" }), interpolate(f, [sure - cikis, sure], [1, 0], { extrapolateLeft: "clamp" }));
};
