import { AbsoluteFill, CalculateMetadataFunction, interpolate, Sequence, useCurrentFrame } from "remotion";
import { Altyazi } from "../../kit/Altyazi";
import { Gecis, Sinematik } from "../../kit/efekt";
import { TEMALAR } from "../../kit/stil";
import { Kunye } from "../../kit/hud";
import { Zamanlama } from "../u1/ortak";
import { ZamanBaglam } from "../u2/Sahneler";
import { SAHNE_U5 } from "./Sahneler";
import { SAHNE_U5_TAM } from "./Sahneler2";

/** Bölüm künyesinin arkasında, künyeyle aynı zamanlamada sönen koyu zemin: sahnenin sol üst yazılarıyla çakışmayı önler. */
const KunyeZemin: React.FC<{ zemin: string; giris: number; cikis: number }> = ({ zemin, giris, cikis }) => {
  const f = useCurrentFrame(); const k = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
  const o = Math.min(interpolate(f, [giris, giris + 12], [0, 1], k), interpolate(f, [cikis - 12, cikis], [1, 0], k));
  return <AbsoluteFill style={{ opacity: o, background: `radial-gradient(ellipse 1500px 280px at 560px 150px, ${zemin} 55%, transparent 100%)` }} />;
};

export type U5Props = { zamanlama: Zamanlama; altyazi: boolean };

export const u5Metadata: CalculateMetadataFunction<U5Props> = ({ props }) => ({
  durationInFrames: Math.ceil(props.zamanlama.toplam_sn * props.zamanlama.fps),
  fps: props.zamanlama.fps,
});

export const U5Pilot: React.FC<U5Props & { tam?: boolean }> = ({ zamanlama, altyazi, tam = false }) => {
  const fps = zamanlama.fps;
  const tema = TEMALAR.olcum;
  return (
    <AbsoluteFill style={{ backgroundColor: tema.zemin }}>
      {zamanlama.bolumler.map((b) => {
        const S = (tam ? SAHNE_U5_TAM[b.sahne ?? b.id] : undefined) ?? SAHNE_U5[b.sahne ?? b.id] ?? (() => null);
        return (
          <Sequence key={b.id} from={Math.round(b.bas_sn * fps)} durationInFrames={Math.round(b.sure_sn * fps)} name={b.id}>
            <ZamanBaglam.Provider value={{ kelimeler: zamanlama.kelimeler, bas_sn: b.bas_sn, fps }}>
              <S sure={Math.round(b.sure_sn * fps)} dil={zamanlama.dil} tema={tema} stil="gercekci" />
            </ZamanBaglam.Provider>
            {b.baslik && tam && <KunyeZemin zemin={tema.zemin} giris={4} cikis={Math.round(2.6 * fps)} />}
            {b.baslik && <Kunye ust={`${String(b.no ?? "").padStart(2, "0")}`} alt={b.baslik} tema={tema} giris={4} cikis={Math.round(2.6 * fps)} />}
          </Sequence>
        );
      })}
      {zamanlama.bolumler.slice(1).map((b) => <Gecis key={"g" + b.id} tur="karanlik" kare={Math.round(b.bas_sn * fps)} sure={12} />)}
      <Sinematik gren={0.04} vinyet={0.5} />
      {altyazi && <Altyazi kelimeler={zamanlama.kelimeler} />}
    </AbsoluteFill>
  );
};


export const U5Tam: React.FC<U5Props> = (p) => <U5Pilot {...p} tam />;
