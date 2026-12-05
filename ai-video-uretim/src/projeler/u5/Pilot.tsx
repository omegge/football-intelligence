import { AbsoluteFill, CalculateMetadataFunction, Sequence } from "remotion";
import { Altyazi } from "../../kit/Altyazi";
import { Gecis, Sinematik } from "../../kit/efekt";
import { TEMALAR } from "../../kit/stil";
import { Kunye } from "../../kit/hud";
import { Zamanlama } from "../u1/ortak";
import { ZamanBaglam } from "../u2/Sahneler";
import { SAHNE_U5 } from "./Sahneler";
import { SAHNE_U5_TAM } from "./Sahneler2";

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
