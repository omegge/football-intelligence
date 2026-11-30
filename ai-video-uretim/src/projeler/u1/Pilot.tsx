import { AbsoluteFill, CalculateMetadataFunction, Sequence } from "remotion";
import { Altyazi } from "../../kit/Altyazi";
import { Gecis, Sinematik } from "../../kit/efekt";
import { TEMALAR } from "../../kit/stil";
import { SahneProps, Zamanlama } from "./ortak";
import { FrenSahnesi, GelgitSahnesi, KancaSahnesi, KapanisSahnesi, OlcekSahnesi, TutulmaSahnesi, YorungeSahnesi } from "./Sahneler";

export type PilotProps = { zamanlama: Zamanlama; stil: "gercekci" | "stilize"; altyazi: boolean };

const SAHNE: Record<string, React.FC<SahneProps>> = {
  kanca: KancaSahnesi, olcek: OlcekSahnesi, gelgit: GelgitSahnesi, ay_suresi: YorungeSahnesi, tutulma: TutulmaSahnesi, fren: FrenSahnesi, kapanis: KapanisSahnesi,
};

export const pilotMetadata: CalculateMetadataFunction<PilotProps> = ({ props }) => ({
  durationInFrames: Math.ceil(props.zamanlama.toplam_sn * props.zamanlama.fps),
  fps: props.zamanlama.fps,
});

export const Pilot: React.FC<PilotProps> = ({ zamanlama, stil, altyazi }) => {
  const fps = zamanlama.fps;
  const tema = stil === "stilize" ? TEMALAR.stilize : TEMALAR.olcum;
  return (
    <AbsoluteFill style={{ backgroundColor: tema.zemin }}>
      {zamanlama.bolumler.map((b) => {
        const S = SAHNE[b.id];
        const bas = Math.round(b.bas_sn * fps);
        const sure = Math.round(b.sure_sn * fps);
        return (
          <Sequence key={b.id} from={bas} durationInFrames={sure} name={b.id}>
            <S sure={sure} dil={zamanlama.dil} tema={tema} stil={stil} />
          </Sequence>
        );
      })}
      {zamanlama.bolumler.slice(1).map((b) => (
        <Gecis key={"g" + b.id} tur={b.id === "tutulma" ? "isik" : "karanlik"} kare={Math.round(b.bas_sn * fps)} sure={b.id === "tutulma" ? 16 : 12} />
      ))}
      <Sinematik gren={0.045} vinyet={0.5} />
      {altyazi && <Altyazi kelimeler={zamanlama.kelimeler} />}
    </AbsoluteFill>
  );
};
