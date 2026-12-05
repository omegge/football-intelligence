import { AbsoluteFill, Easing, Interactive, interpolate, useCurrentFrame } from "remotion";
import veri from "../veri/ay_yari_mesafe.json";
import { TEMA } from "../tema";

const Satir: React.FC<{ baslangic: number; sol: string; sag: string; not: string }> = ({ baslangic, sol, sag, not }) => {
  const frame = useCurrentFrame();
  return (
    <Interactive.Div
      name={sol}
      style={{
        display: "flex",
        alignItems: "baseline",
        gap: 40,
        marginBottom: 56,
        opacity: interpolate(frame, [baslangic, baslangic + 12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
        translate: interpolate(frame, [baslangic, baslangic + 12], ["0px 30px", "0px 0px"], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        }),
      }}
    >
      <div style={{ width: 640, fontSize: 52, color: TEMA.ikincil }}>{sol}</div>
      <div style={{ fontSize: 72, fontWeight: 700, color: TEMA.metin, fontVariantNumeric: "tabular-nums" }}>{sag}</div>
      <div style={{ fontSize: 36, color: TEMA.vurgu }}>{not}</div>
    </Interactive.Div>
  );
};

export const DenklemSahnesi: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: TEMA.zemin, fontFamily: TEMA.font, padding: "120px 140px" }}>
      <div style={{ fontSize: 44, color: TEMA.vurgu, fontWeight: 600, marginBottom: 70 }}>We ran the numbers</div>
      <Satir baslangic={6} sol="Tidal force ∝ 1 / r³" sag={`(½)⁻³ = ${veri.gelgit_kuvveti_kat}×`} not="stronger tides" />
      <Satir
        baslangic={36}
        sol="Orbit (Kepler III)"
        sag={`${veri.yildiz_donemi_gun.simdi_olculen.toFixed(1)} → ${veri.yildiz_donemi_gun.yeni.toFixed(1)} days`}
        not="a 10-day month"
      />
      <Satir
        baslangic={66}
        sol="Moon in the sky"
        sag={`${veri.gorunur_alan_kat}× larger`}
        not={`${veri.aci_cap_derece.simdi}° → ${veri.aci_cap_derece.yeni}°`}
      />
      <Satir
        baslangic={96}
        sol="Roche limit (breakup)"
        sag={`${veri.roche_siniri_km.akiskan.toLocaleString("en-US")} km`}
        not="still safe"
      />
    </AbsoluteFill>
  );
};
