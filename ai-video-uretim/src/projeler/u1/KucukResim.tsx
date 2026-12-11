import { AbsoluteFill } from "remotion";
import { UfukSahnesi } from "../../kit/gokyuzu/UfukSahnesi";
import { BASLIK, MONO } from "../../kit/stil";

/** YouTube küçük resmi: 1920×1080 çizilir, paket aşamasında 1280×720'ye küçültülür. ≤4 büyük kelime, tek odak (dev Ay), karşılaştırma ipucu. */
export const KucukResim: React.FC<{ dil: "en" | "tr" }> = ({ dil }) => {
  const ust = dil === "tr" ? "AY 2 KAT" : "MOON 2×";
  const alt = dil === "tr" ? "YAKIN OLSAYDI?" : "CLOSER?";
  return (
    <AbsoluteFill>
      <UfukSahnesi ayX={1250} ayY={650} ayCap={700} alacakaranlik={0.55} karsilastirma={0} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {/* bugünkü Ay: aynı lenste çap yarı (700/2 → r = 175) */}
        <circle cx={1715} cy={235} r={175} fill="none" stroke="rgba(255,255,255,0.95)" strokeWidth={7} strokeDasharray="18 13" />
      </svg>
      <div style={{ position: "absolute", left: 1555, top: 425, width: 320, textAlign: "center", fontFamily: MONO, fontSize: 36, fontWeight: 600, color: "#fff", textShadow: "0 2px 10px #000" }}>
        {dil === "tr" ? "bugünkü Ay" : "today's Moon"}
      </div>
      <div style={{ position: "absolute", left: 84, top: 96, fontFamily: BASLIK, fontWeight: 700, lineHeight: 0.95, color: "#fff", textShadow: "0 8px 30px rgba(0,0,0,0.85)" }}>
        <div style={{ fontSize: 196 }}>{ust}</div>
        <div style={{ fontSize: dil === "tr" ? 128 : 156, color: "#ffd38a" }}>{alt}</div>
      </div>
      <div style={{ position: "absolute", left: 90, bottom: 70, fontFamily: MONO, fontSize: 44, fontWeight: 600, color: "#5fd4ff", letterSpacing: 3, textShadow: "0 2px 10px #000" }}>
        {dil === "tr" ? "SİMÜLE EDİLDİ" : "SIMULATED"}
      </div>
    </AbsoluteFill>
  );
};
