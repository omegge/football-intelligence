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
import { U2KucukResim } from "./projeler/u2/KucukResim";
import { U3KucukResim } from "./projeler/u3/KucukResim";
import { U4KucukResim } from "./projeler/u4/KucukResim";
import { U5KucukResim } from "./projeler/u5/KucukResim";
import { U7KucukResim } from "./projeler/u7/KucukResim";
import { U2Pilot, u2Metadata, U2Props } from "./projeler/u2/Pilot";
import z2En from "./projeler/u2/zamanlama_en.json";
import z2Tr from "./projeler/u2/zamanlama_tr.json";
import z2TamEn from "./projeler/u2/zamanlama_tam_en.json";
import z2TamTr from "./projeler/u2/zamanlama_tam_tr.json";
import { U3Pilot, U3Tam, u3Metadata, U3Props } from "./projeler/u3/Pilot";
import z3TamEn from "./projeler/u3/zamanlama_tam_en.json";
import z3TamTr from "./projeler/u3/zamanlama_tam_tr.json";
import z3En from "./projeler/u3/zamanlama_en.json";
import z3Tr from "./projeler/u3/zamanlama_tr.json";
import { U4Pilot, U4Tam, u4Metadata, U4Props } from "./projeler/u4/Pilot";
import z4En from "./projeler/u4/zamanlama_en.json";
import z4Tr from "./projeler/u4/zamanlama_tr.json";
import z5En from "./projeler/u5/zamanlama_en.json";
import z5Tr from "./projeler/u5/zamanlama_tr.json";
import z5TamEn from "./projeler/u5/zamanlama_tam_en.json";
import z5TamTr from "./projeler/u5/zamanlama_tam_tr.json";
import { U7Pilot, U7Tam, u7Metadata, U7Props } from "./projeler/u7/Pilot";
import z7TamEn from "./projeler/u7/zamanlama_tam_en.json";
import z7TamTr from "./projeler/u7/zamanlama_tam_tr.json";
import z7En from "./projeler/u7/zamanlama_en.json";
import z7Tr from "./projeler/u7/zamanlama_tr.json";
import { U5Pilot, U5Tam, u5Metadata, U5Props } from "./projeler/u5/Pilot";
import z4TamEn from "./projeler/u4/zamanlama_tam_en.json";
import z4TamTr from "./projeler/u4/zamanlama_tam_tr.json";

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
    <Composition id="U2PilotEN" component={U2Pilot} calculateMetadata={u2Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z2En as Zamanlama, altyazi: true } satisfies U2Props} />
    <Composition id="U2PilotTR" component={U2Pilot} calculateMetadata={u2Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z2Tr as Zamanlama, altyazi: true } satisfies U2Props} />
    <Composition id="U2TamEN" component={U2Pilot} calculateMetadata={u2Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z2TamEn as Zamanlama, altyazi: true } satisfies U2Props} />
    <Composition id="U2TamTR" component={U2Pilot} calculateMetadata={u2Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z2TamTr as Zamanlama, altyazi: true } satisfies U2Props} />
    <Composition id="U2KucukResim" component={U2KucukResim} durationInFrames={1} fps={FPS} width={GENISLIK} height={YUKSEKLIK} defaultProps={{ dil: "en" as const }} />
    <Composition id="U3KucukResim" component={U3KucukResim} durationInFrames={1} fps={FPS} width={GENISLIK} height={YUKSEKLIK} defaultProps={{ dil: "en" as const }} />
    <Composition id="U4KucukResim" component={U4KucukResim} durationInFrames={1} fps={FPS} width={GENISLIK} height={YUKSEKLIK} defaultProps={{ dil: "en" as const }} />
    <Composition id="U5KucukResim" component={U5KucukResim} durationInFrames={1} fps={FPS} width={GENISLIK} height={YUKSEKLIK} defaultProps={{ dil: "en" as const }} />
    <Composition id="U7KucukResim" component={U7KucukResim} durationInFrames={1} fps={FPS} width={GENISLIK} height={YUKSEKLIK} defaultProps={{ dil: "en" as const }} />
    <Composition id="U3PilotEN" component={U3Pilot} calculateMetadata={u3Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z3En as Zamanlama, altyazi: true } satisfies U3Props} />
    <Composition id="U3PilotTR" component={U3Pilot} calculateMetadata={u3Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z3Tr as Zamanlama, altyazi: true } satisfies U3Props} />
    <Composition id="U3TamEN" component={U3Tam} calculateMetadata={u3Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z3TamEn as Zamanlama, altyazi: true } satisfies U3Props} />
    <Composition id="U3TamTR" component={U3Tam} calculateMetadata={u3Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z3TamTr as Zamanlama, altyazi: true } satisfies U3Props} />
    <Composition id="U4PilotEN" component={U4Pilot} calculateMetadata={u4Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z4En as Zamanlama, altyazi: true } satisfies U4Props} />
    <Composition id="U4PilotTR" component={U4Pilot} calculateMetadata={u4Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z4Tr as Zamanlama, altyazi: true } satisfies U4Props} />
    <Composition id="U5PilotEN" component={U5Pilot} calculateMetadata={u5Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z5En as Zamanlama, altyazi: true } satisfies U5Props} />
    <Composition id="U5PilotTR" component={U5Pilot} calculateMetadata={u5Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z5Tr as Zamanlama, altyazi: true } satisfies U5Props} />
    <Composition id="U5TamEN" component={U5Tam} calculateMetadata={u5Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z5TamEn as Zamanlama, altyazi: true } satisfies U5Props} />
    <Composition id="U5TamTR" component={U5Tam} calculateMetadata={u5Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z5TamTr as Zamanlama, altyazi: true } satisfies U5Props} />
    <Composition id="U7PilotEN" component={U7Pilot} calculateMetadata={u7Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z7En as Zamanlama, altyazi: true } satisfies U7Props} />
    <Composition id="U7PilotTR" component={U7Pilot} calculateMetadata={u7Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z7Tr as Zamanlama, altyazi: true } satisfies U7Props} />
    <Composition id="U7TamEN" component={U7Tam} calculateMetadata={u7Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z7TamEn as Zamanlama, altyazi: true } satisfies U7Props} />
    <Composition id="U7TamTR" component={U7Tam} calculateMetadata={u7Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z7TamTr as Zamanlama, altyazi: true } satisfies U7Props} />
    <Composition id="U4TamEN" component={U4Tam} calculateMetadata={u4Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z4TamEn as Zamanlama, altyazi: true } satisfies U4Props} />
    <Composition id="U4TamTR" component={U4Tam} calculateMetadata={u4Metadata} durationInFrames={300} fps={FPS} width={GENISLIK} height={YUKSEKLIK}
      defaultProps={{ zamanlama: z4TamTr as Zamanlama, altyazi: true } satisfies U4Props} />
    <Composition id="KitTest" component={KitTest} durationInFrames={4} fps={FPS} width={GENISLIK} height={YUKSEKLIK} />
    <Composition id="AyYariMesafeTest" component={AyTestKlibi} durationInFrames={450} fps={FPS} width={GENISLIK} height={YUKSEKLIK} />
    </>
  );
};
