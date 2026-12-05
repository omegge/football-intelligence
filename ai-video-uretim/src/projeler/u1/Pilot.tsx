import { AbsoluteFill, CalculateMetadataFunction, Sequence } from "remotion";
import { Altyazi } from "../../kit/Altyazi";
import { Gecis, Sinematik } from "../../kit/efekt";
import { TEMALAR } from "../../kit/stil";
import { SahneProps, Zamanlama } from "./ortak";
import { FrenSahnesi, GelgitSahnesi, KancaSahnesi, KapanisSahnesi, OlcekSahnesi, TutulmaSahnesi, YorungeSahnesi } from "./Sahneler";
import { AydanBakisSahnesi, AyTutulmasiSahnesi, BaharOluSahnesi, GelgitFizikSahnesi, GokyuzuSahnesi, GunRitmiSahnesi, GuvenlikSahnesi, KiyilarSahnesi, LazerSahnesi, ModellenmeyenSahnesi, NasilSahnesi } from "./Sahneler2";
import { Kunye } from "../../kit/hud";

export type PilotProps = { zamanlama: Zamanlama; stil: "gercekci" | "stilize"; altyazi: boolean };

export const SAHNE: Record<string, React.FC<SahneProps>> = {
  kanca: KancaSahnesi, olcek: OlcekSahnesi, gelgit: GelgitSahnesi, ay_suresi: YorungeSahnesi, tutulma: TutulmaSahnesi, fren: FrenSahnesi, kapanis: KapanisSahnesi,
  gokyuzu: GokyuzuSahnesi, aydan_bakis: AydanBakisSahnesi, gelgit_fizik: GelgitFizikSahnesi, kiyilar: KiyilarSahnesi, bahar_olu: BaharOluSahnesi,
  gun_ritmi: GunRitmiSahnesi, ay_tutulmasi: AyTutulmasiSahnesi, lazer: LazerSahnesi, guvenlik: GuvenlikSahnesi, nasil: NasilSahnesi, modellenmeyen: ModellenmeyenSahnesi,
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
        const S = (b.sahne && SAHNE[b.sahne]) || SAHNE[b.id];
        const bas = Math.round(b.bas_sn * fps);
        const sure = Math.round(b.sure_sn * fps);
        return (
          <Sequence key={b.id} from={bas} durationInFrames={sure} name={b.id}>
            <S sure={sure} dil={zamanlama.dil} tema={tema} stil={stil} />
            {b.baslik && <Kunye ust={`${String(b.no ?? "").padStart(2, "0")}`} alt={b.baslik} tema={tema} giris={4} cikis={Math.round(2.6 * fps)} />}
          </Sequence>
        );
      })}
      {zamanlama.bolumler.slice(1).map((b) => (
        <Gecis key={"g" + b.id} tur={b.id === "tutulma" ? "isik" : "karanlik"} kare={Math.round(b.bas_sn * fps)} sure={b.id === "tutulma" ? 16 : 12} />
      ))}
      <Sinematik gren={0.04} vinyet={0.5} />
      {altyazi && <Altyazi kelimeler={zamanlama.kelimeler} />}
    </AbsoluteFill>
  );
};
