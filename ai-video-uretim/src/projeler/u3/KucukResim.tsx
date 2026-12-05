import { ThreeCanvas } from "@remotion/three";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { Kamera } from "../../kit/kamera";
import { BASLIK, MONO } from "../../kit/stil";
import { JUPITER_DOKU, useDokularHazir } from "../../kit/uzay/dokular";
import { Jupiter } from "../../kit/uzay/Jupiter";
import { Yildizlar } from "../../kit/uzay/Yildizlar";
import { GUNES } from "./Sahneler";

/** U3 küçük resim: prosedürel Jüpiter (CANLANDIRMA) + düşen iz + model sayısı (54 km/s). ≤5 büyük kelime. */
export const U3KucukResim: React.FC<{ dil: "en" | "tr" }> = ({ dil }) => {
  const { width, height } = useVideoConfig();
  const hazir = useDokularHazir([JUPITER_DOKU]);
  return (
    <AbsoluteFill style={{ backgroundColor: "#05070c" }}>
      {hazir && (
        <ThreeCanvas width={width} height={height}>
          <Kamera konum={[-0.9, 0.35, 2.3]} hedef={[-0.9, 0.1, 0]} fov={45} uzak={6000} />
          <Yildizlar parlaklik={0.9} />
          <Jupiter gunesYon={GUNES} kayma={0.12} isima={0.15} />
        </ThreeCanvas>
      )}
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs><linearGradient id="kiz" x1="0" x2="1"><stop offset="0" stopColor="#ffb06a" stopOpacity={0} /><stop offset="1" stopColor="#fff6e0" /></linearGradient></defs>
        <g transform="translate(1210,640) rotate(52)"><rect x={-420} y={-6} width={420} height={12} rx={6} fill="url(#kiz)" /><circle r={14} fill="#fff6e0" /></g>
      </svg>
      <div style={{ position: "absolute", left: 84, top: 70, fontFamily: BASLIK, fontWeight: 700, lineHeight: 0.95, color: "#fff", textShadow: "0 8px 30px rgba(0,0,0,0.9)" }}>
        <div style={{ fontSize: dil === "tr" ? 150 : 170 }}>{dil === "tr" ? "JÜPİTER'E" : "FALLING INTO"}</div>
        <div style={{ fontSize: dil === "tr" ? 150 : 170, color: "#ffb06a" }}>{dil === "tr" ? "DÜŞMEK" : "JUPITER"}</div>
      </div>
      <div style={{ position: "absolute", right: 90, bottom: 90, fontFamily: MONO, fontSize: 96, fontWeight: 700, color: "#fff", textAlign: "right", textShadow: "0 4px 18px #000" }}>
        {dil === "tr" ? "54,3 km/s" : "54.3 km/s"}
        <div style={{ fontSize: 40, letterSpacing: 3 }}>{dil === "tr" ? "HESAPLANDI" : "CALCULATED"}</div>
      </div>
    </AbsoluteFill>
  );
};
