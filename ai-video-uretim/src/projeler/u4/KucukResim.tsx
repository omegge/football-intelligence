import { AbsoluteFill } from "remotion";
import { BASLIK, MONO } from "../../kit/stil";
import { DunyaUzay } from "./Sahneler";

/** U4 küçük resim: kararan Dünya (CANLANDIRMA) + 8:19 (HESAPLANDI, 499 sn). ≤5 büyük kelime. */
export const U4KucukResim: React.FC<{ dil: "en" | "tr" }> = ({ dil }) => (
  <AbsoluteFill style={{ backgroundColor: "#03050a" }}>
    <DunyaUzay pozlama={0.32} donus={0.6} uzak={2.6} x={-0.75} />
    <div style={{ position: "absolute", left: 84, top: 70, fontFamily: BASLIK, fontWeight: 700, lineHeight: 0.95, color: "#fff", textShadow: "0 8px 30px rgba(0,0,0,0.9)" }}>
      <div style={{ fontSize: 170 }}>{dil === "tr" ? "GÜNEŞ" : "THE SUN"}</div>
      <div style={{ fontSize: 170, color: "#ffb547" }}>{dil === "tr" ? "YOK OLDU" : "IS GONE"}</div>
    </div>
    <div style={{ position: "absolute", right: 90, bottom: 90, fontFamily: MONO, fontSize: 150, fontWeight: 700, color: "#fff", textAlign: "right", textShadow: "0 4px 18px #000" }}>
      8:19
      <div style={{ fontSize: 40, letterSpacing: 3 }}>{dil === "tr" ? "SONRA KARANLIK" : "THEN DARKNESS"}</div>
    </div>
  </AbsoluteFill>
);
