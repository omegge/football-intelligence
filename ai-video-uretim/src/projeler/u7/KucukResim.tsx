import { AbsoluteFill } from "remotion";
import { BASLIK, MONO } from "../../kit/stil";
import { TEMALAR } from "../../kit/stil";
import { Harita } from "./Sahneler";

/** U7 küçük resim: gerçek İstanbul il sınırı + OSM yol iskeleti + 27 çıkış şeridi. ≤5 büyük kelime. */
export const U7KucukResim: React.FC<{ dil: "en" | "tr" }> = ({ dil }) => (
  <AbsoluteFill style={{ backgroundColor: "#03050a" }}>
    <div style={{ position: "absolute", inset: 0, opacity: 0.95 }}>
      <Harita k="istanbul" cx={1270} cy={600} kutu={[1250, 820]} akis={1} dil={dil} tema={TEMALAR.olcum} />
    </div>
    <div style={{ position: "absolute", left: 80, top: 120, fontFamily: BASLIK, fontWeight: 700, lineHeight: 0.95, color: "#fff", textShadow: "0 8px 30px rgba(0,0,0,0.95)" }}>
      <div style={{ fontSize: 120 }}>{dil === "tr" ? "İSTANBUL'U" : "EVACUATE"}</div>
      <div style={{ fontSize: 120 }}>{dil === "tr" ? "BOŞALTMAK" : "ISTANBUL"}</div>
      <div style={{ fontFamily: MONO, fontSize: 230, color: "#ff6a5a", marginTop: 30 }}>{dil === "tr" ? "9 GÜN" : "9 DAYS"}</div>
    </div>
  </AbsoluteFill>
);
