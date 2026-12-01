import { Composition, Sequence } from "remotion";
import { DunyaAySahnesi } from "./ay/DunyaAySahnesi";
import { DenklemSahnesi } from "./ay/DenklemSahnesi";
import { GelgitSahnesi } from "./ay/GelgitSahnesi";
import { FPS, GENISLIK, YUKSEKLIK } from "./tema";
import { KitTest } from "./kit/KitTest";
import { Pilot, pilotMetadata, PilotProps } from "./projeler/u1/Pilot";
import zEn from "./projeler/u1/zamanlama_en.json";
import zTr from "./projeler/u1/zamanlama_tr.json";
import { Zamanlama } from "./projeler/u1/ortak";
import { KucukResim } from "./projeler/u1/KucukResim";
import { Dikey, dikeyMetadata, DikeyProps } from "./projeler/u1/Dikey";

// U1 test klibi: 15 sn (450 kare). Seslendirme henüz yok.
const AyTestKlibi: React.FC = () => (
  <>
    <Sequence durationInFrames={180} name="Dünya–Ay (gerçek ölçek)">
      <DunyaAySahnesi />
    </Sequence>
    <Sequence from={180} durationInFrames={150} name="Denklemler">
      <DenklemSahnesi />
    </Sequence>
    <Sequence from={330} durationInFrames={120} name="Gelgit karşılaştırması">
      <GelgitSahnesi />
    </Sequence>
  </>
);

export const RemotionRoot: React.FC = () => {
  return (
    <>
    <Composition id="U1PilotEN" component={Pilot} calculateMetadata={pilotMetadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: zEn as Zamanlama, stil: "gercekci", altyazi: true } satisfies PilotProps} />
    <Composition id="U1PilotTR" component={Pilot} calculateMetadata={pilotMetadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: zTr as Zamanlama, stil: "gercekci", altyazi: true } satisfies PilotProps} />
    <Composition id="U1KucukResim" component={KucukResim} durationInFrames={1} fps={FPS} width={GENISLIK} height={YUKSEKLIK} defaultProps={{ dil: "en" as const }} />
    <Composition id="U1Dikey" component={Dikey} calculateMetadata={dikeyMetadata} durationInFrames={300} fps={FPS} width={1080} height={1920}
      defaultProps={{ zamanlama: zEn as Zamanlama, bolum: "kanca", baslik: "The Moon, twice as close" } satisfies DikeyProps} />
    <Composition id="KitTest" component={KitTest} durationInFrames={4} fps={FPS} width={GENISLIK} height={YUKSEKLIK} />
    <Composition id="AyYariMesafeTest" component={AyTestKlibi} durationInFrames={450} fps={FPS} width={GENISLIK} height={YUKSEKLIK} />
    </>
  );
};
