import { AbsoluteFill } from "remotion";
import { BASLIK, MONO } from "../../kit/stil";
import noktalar from "../../veri/u5_noktalar.json";

const N = noktalar as number[][];
/** U5 küçük resim: 1.669 gerçek JPL kaydı (uzaklık ölçekli, açı = yılın günü) + sayı. ≤5 büyük kelime. */
export const U5KucukResim: React.FC<{ dil: "en" | "tr" }> = ({ dil }) => {
  const cx = 1380, cy = 540, R = 470;
  return (
    <AbsoluteFill style={{ backgroundColor: "#03050a" }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <circle cx={cx} cy={cy} r={R} fill="none" stroke="rgba(238,243,250,0.45)" strokeWidth={2} strokeDasharray="6 10" />
        {N.map((p, i) => {
          const a = (p[0] % 1) * Math.PI * 2 - Math.PI / 2; const r = p[1] * R;
          return <circle key={i} cx={cx + Math.cos(a) * r} cy={cy + Math.sin(a) * r} r={3.4} fill="#ffb06a" opacity={0.85} />;
        })}
        <circle cx={cx} cy={cy} r={12} fill="#5fd4ff" />
        <circle cx={cx + R} cy={cy} r={14} fill="#fff6e0" />
      </svg>
      <div style={{ position: "absolute", left: 80, top: 150, fontFamily: BASLIK, fontWeight: 700, lineHeight: 0.95, color: "#fff", textShadow: "0 8px 30px rgba(0,0,0,0.95)" }}>
        <div style={{ fontFamily: MONO, fontSize: 230, color: "#ffb06a" }}>{dil === "tr" ? "1.669" : "1,669"}</div>
        <div style={{ fontSize: 120, marginTop: 20 }}>{dil === "tr" ? "AY'DAN" : "CLOSER"}</div>
        <div style={{ fontSize: 120 }}>{dil === "tr" ? "DAHA YAKIN" : "THAN THE MOON"}</div>
      </div>
    </AbsoluteFill>
  );
};
