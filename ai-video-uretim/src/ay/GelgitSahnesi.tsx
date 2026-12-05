import { AbsoluteFill, Easing, Interactive, interpolate, useCurrentFrame } from "remotion";
import veri from "../veri/ay_yari_mesafe.json";
import { TEMA } from "../tema";

const MAKS_M = 5; // çubuk ölçeği
const CUBUK_YUKSEKLIK = 440;

const Cubuk: React.FC<{ etiket: string; metre: number; renk: string; baslangic: number }> = ({ etiket, metre, renk, baslangic }) => {
  const frame = useCurrentFrame();
  const oran = interpolate(frame, [baslangic, baslangic + 30], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });
  return (
    <Interactive.Div name={etiket} style={{ display: "flex", flexDirection: "column", alignItems: "center", width: 520 }}>
      <div style={{ fontSize: 64, fontWeight: 700, color: TEMA.metin, marginBottom: 16, fontVariantNumeric: "tabular-nums" }}>
        {(metre * oran).toFixed(2)} m
      </div>
      <div style={{ height: CUBUK_YUKSEKLIK, display: "flex", alignItems: "flex-end" }}>
        <div style={{ width: 160, height: (metre / MAKS_M) * CUBUK_YUKSEKLIK * oran, backgroundColor: renk, borderRadius: "4px 4px 0 0" }} />
      </div>
      <div style={{ fontSize: 44, color: TEMA.ikincil, marginTop: 20 }}>{etiket}</div>
    </Interactive.Div>
  );
};

export const GelgitSahnesi: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: TEMA.zemin, fontFamily: TEMA.font, padding: "100px 140px" }}>
      <div style={{ fontSize: 60, fontWeight: 700, color: TEMA.metin }}>Open-ocean lunar tide</div>
      <div style={{ display: "flex", gap: 120, marginTop: 30, marginLeft: 160 }}>
        <Cubuk etiket="Today" metre={veri.denge_gelgiti_genligi_m.simdi} renk={TEMA.ikincil} baslangic={5} />
        <Cubuk etiket="Moon at half distance" metre={veri.denge_gelgiti_genligi_m.yeni} renk={TEMA.vurgu} baslangic={25} />
      </div>
      <div style={{ position: "absolute", left: 140, bottom: 70, fontSize: 30, color: TEMA.ikincil, maxWidth: 1600 }}>
        Simplified equilibrium-tide model. Real coastal tides depend on basin shape and can be much larger. Sources: NASA Moon &amp; Earth Fact Sheets, CODATA 2018.
      </div>
    </AbsoluteFill>
  );
};
