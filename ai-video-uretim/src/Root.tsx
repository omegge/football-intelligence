import { Composition, Sequence } from "remotion";
import { DunyaAySahnesi } from "./ay/DunyaAySahnesi";
import { DenklemSahnesi } from "./ay/DenklemSahnesi";
import { GelgitSahnesi } from "./ay/GelgitSahnesi";
import { FPS, GENISLIK, YUKSEKLIK } from "./tema";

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
    <Composition id="AyYariMesafeTest" component={AyTestKlibi} durationInFrames={450} fps={FPS} width={GENISLIK} height={YUKSEKLIK} />
  );
};
