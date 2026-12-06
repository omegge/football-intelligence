import { ThreeCanvas } from "@remotion/three";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { Kamera, V3 } from "./kamera";
import { Ay } from "./uzay/Ay";
import { Dunya } from "./uzay/Dunya";
import { Yildizlar } from "./uzay/Yildizlar";
import { AY_DOKU, DUNYA_DOKU, useDokularHazir } from "./uzay/dokular";

// Kare 0: Dünya güzellik çekimi (terminatör). Kare 1: yarı mesafede tutulma, gölge alt-güneş noktasında.
// Kare 2: aynı tutulma, kamera doğrudan alt-güneş noktasına bakar (gölge ölçümü için ortografiye yakın dar FOV). Kare 3: Ay yakın plan.
export const KitTest: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const hazir = useDokularHazir([DUNYA_DOKU, AY_DOKU]);
  const gunes: V3 = [1, 0.0, 0.0];
  const ayMesafe = 192200 / 6371;
  const ay: V3 = [ayMesafe, 0, 0];
  const kam =
    f === 0
      ? { konum: [2.4, 0.9, 2.2] as V3, hedef: [0, 0, 0] as V3, fov: 38 }
      : f === 1
        ? { konum: [2.2, 1.1, 2.6] as V3, hedef: [0.3, 0, 0] as V3, fov: 40 }
        : f === 2
          ? { konum: [12, 0, 0] as V3, hedef: [0, 0, 0] as V3, fov: 11.5 }
          : { konum: [ayMesafe - 0.9, 0.15, 0.6] as V3, hedef: ay, fov: 35 };
  return (
    <AbsoluteFill style={{ backgroundColor: "#05070c" }}>
      {hazir && <ThreeCanvas width={width} height={height}>
        <Kamera {...kam} />
        <Yildizlar />
        <Dunya gunesYon={gunes} ayKonum={f === 0 ? [-60, 0, 0] : ay} donus={f === 0 ? 2.2 : f === 2 ? -1.9 : 0.6} egiklik={f === 2 ? 0 : 0.41} golgeOlcum={f === 2} />
        {f !== 2 && <Ay konum={ay} gunesYon={gunes} />}
      </ThreeCanvas>}
    </AbsoluteFill>
  );
};
