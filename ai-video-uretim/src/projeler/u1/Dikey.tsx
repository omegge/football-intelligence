import { AbsoluteFill, CalculateMetadataFunction, interpolate, Sequence, useCurrentFrame } from "remotion";
import { Altyazi } from "../../kit/Altyazi";
import { Sinematik } from "../../kit/efekt";
import { BASLIK, MONO, TEMALAR } from "../../kit/stil";
import { Zamanlama } from "./ortak";
import { SAHNE } from "./Pilot";

/** Doğal dikey (1080×1920) Shorts: tam videonun bir bölümü, sahne bileşeni dikey tuvalde yeniden render edilir.
 *  Güvenli alan: üstte ~250 px ve altta ~420 px YouTube arayüzüne bırakılır (başlık ve altyazı bu aralıkta). */
export type DikeyProps = { zamanlama: Zamanlama; bolum: string; baslik: string; ust?: string; sureSn?: number };

const bolumBul = (z: Zamanlama, id: string) => z.bolumler.find((b) => b.id === id)!;

export const dikeyMetadata: CalculateMetadataFunction<DikeyProps> = ({ props }) => {
  const b = bolumBul(props.zamanlama, props.bolum);
  return { durationInFrames: Math.ceil(Math.min(b.sure_sn, props.sureSn ?? b.sure_sn) * props.zamanlama.fps), fps: props.zamanlama.fps };
};

export const Dikey: React.FC<DikeyProps> = ({ zamanlama, bolum, baslik, ust }) => {
  const f = useCurrentFrame();
  const fps = zamanlama.fps;
  const tema = TEMALAR.olcum;
  const b = bolumBul(zamanlama, bolum);
  const S = (b.sahne && SAHNE[b.sahne]) || SAHNE[b.id];
  const sure = Math.round(b.sure_sn * fps);
  const kelimeler = zamanlama.kelimeler
    .filter((k) => k.bas >= b.bas_sn - 0.01 && k.bas < b.bas_sn + b.sure_sn)
    .map((k) => ({ ...k, bas: k.bas - b.bas_sn, son: k.son - b.bas_sn }));
  const bo = interpolate(f, [0, 10], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: tema.zemin }}>
      <Sequence durationInFrames={sure}>
        <S sure={sure} dil={zamanlama.dil} tema={tema} stil="gercekci" />
      </Sequence>
      {/* başlık: üst güvenli alanın hemen altında, okunurluk için yumuşak karartma */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 560, background: "linear-gradient(rgba(5,8,14,0.85), rgba(5,8,14,0))" }} />
      <div style={{ position: "absolute", left: 70, right: 70, top: 260, opacity: bo }}>
        {ust && <div style={{ fontFamily: MONO, fontSize: 30, letterSpacing: 3, color: "#ffd38a", marginBottom: 14 }}>{ust}</div>}
        <div style={{ fontFamily: BASLIK, fontSize: 74, fontWeight: 700, lineHeight: 1.05, color: "#f3f6fb", textShadow: "0 3px 12px rgba(0,0,0,0.8)" }}>{baslik}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 760, background: "linear-gradient(rgba(5,8,14,0), rgba(5,8,14,0.8))" }} />
      <Sinematik gren={0.04} vinyet={0.4} />
      <Altyazi kelimeler={kelimeler} alt={430} yan={70} boyut={60} maks={30} />
    </AbsoluteFill>
  );
};
