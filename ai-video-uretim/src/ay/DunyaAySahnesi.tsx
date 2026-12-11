import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { useLayoutEffect } from "react";
import {
  AbsoluteFill,
  Easing,
  Interactive,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import veri from "../veri/ay_yari_mesafe.json";
import { TEMA } from "../tema";

// Ölçek: 1 birim = Dünya yarıçapı (6.371 km). Mesafeler GERÇEK ölçekte.
const R_DUNYA_KM = 6371;
const R_AY_ORANI = 1737.4 / R_DUNYA_KM;
const MESAFE_SIMDI = veri.mesafe_km.simdi / R_DUNYA_KM; // ~60,3
const MESAFE_YENI = veri.mesafe_km.yeni / R_DUNYA_KM; // ~30,2

const yumusak = Easing.bezier(0.65, 0, 0.35, 1);

// Kamera konumunu her karede uygular (ThreeCanvas'ın camera prop'u yalnızca ilk karede okunur)
const Kamera: React.FC<{ x: number; y: number; z: number }> = ({ x, y, z }) => {
  const camera = useThree((d) => d.camera);
  const invalidate = useThree((d) => d.invalidate);
  useLayoutEffect(() => {
    camera.position.set(x, y, z);
    camera.lookAt(x, y, 0);
    camera.updateProjectionMatrix();
    invalidate();
  }, [camera, invalidate, x, y, z]);
  return null;
};

export const DunyaAySahnesi: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  // 30–150. kareler arasında Ay yarı mesafeye gelir
  const ilerleme = interpolate(frame, [30, 150], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: yumusak,
  });
  const mesafe = MESAFE_SIMDI + (MESAFE_YENI - MESAFE_SIMDI) * ilerleme;
  const mesafeKm = Math.round(mesafe * R_DUNYA_KM);
  // Gelgit kuvveti 1/r^3 ile ölçeklenir; görselleştirme için abartılı
  const gelgitKat = Math.pow(MESAFE_SIMDI / mesafe, 3);
  const siskinlik = 1 + 0.02 * gelgitKat;
  // Ay neredeyse yatay eksende; açı kare ile sürülür (yalnızca görsel)
  const aci = interpolate(frame, [0, 180], [0.06, 0.1]);
  const ayX = mesafe * Math.cos(aci);
  const ayY = mesafe * Math.sin(aci);
  // Kamera: 0–150 iki cismin ortasında, gerçek ölçekte; 150–180 Dünya'ya yaklaşır (şişkinlik)
  const yaklas = interpolate(frame, [150, 178], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: yumusak });
  const ortaX = ayX / 2;
  const kameraX = ortaX * (1 - yaklas);
  const kameraY = (ayY / 2) * (1 - yaklas);
  const kameraZ = interpolate(yaklas, [0, 1], [ortaX * 1.6 + 4, 4.2]);
  // Ekran koordinatı (etiketler için): basit perspektif izdüşümü
  const fov = 50;
  const ekran = (x: number, y: number) => {
    const olcek = (height / 2) / (Math.tan((fov / 2) * Math.PI / 180) * kameraZ);
    return { sol: width / 2 + (x - kameraX) * olcek, ust: height / 2 - (y - kameraY) * olcek };
  };
  const dE = ekran(0, 0);
  const aE = ekran(ayX, ayY);
  const etiketOpak = 1 - yaklas;

  return (
    <AbsoluteFill style={{ backgroundColor: TEMA.zemin }}>
      <ThreeCanvas width={width} height={height} camera={{ fov, position: [kameraX, kameraY, kameraZ] }}>
        <Kamera x={kameraX} y={kameraY} z={kameraZ} />
        <ambientLight intensity={0.18} />
        <directionalLight position={[-60, 10, 40]} intensity={2.2} />
        {/* Dünya */}
        <mesh rotation={[0.41, frame * 0.01, 0]}>
          <sphereGeometry args={[1, 64, 64]} />
          <meshStandardMaterial color={TEMA.dunya} roughness={0.7} />
        </mesh>
        {/* Gelgit şişkinliği (abartılı), Ay yönüne hizalı */}
        <mesh rotation={[0, 0, aci]} scale={[siskinlik, 1, 1]}>
          <sphereGeometry args={[1.04, 64, 64]} />
          <meshStandardMaterial color={TEMA.vurgu} transparent opacity={0.28} />
        </mesh>
        {/* Ay */}
        <mesh position={[ayX, ayY, 0]}>
          <sphereGeometry args={[R_AY_ORANI, 48, 48]} />
          <meshStandardMaterial color={TEMA.ay} roughness={0.95} />
        </mesh>
      </ThreeCanvas>

      {[{ ad: "Earth", p: dE }, { ad: "Moon", p: aE }].map((c) => (
        <div key={c.ad} style={{ position: "absolute", left: c.p.sol - 60, top: c.p.ust + 86, width: 120, textAlign: "center",
          color: TEMA.ikincil, fontFamily: TEMA.font, fontSize: 30, opacity: etiketOpak }}>
          <div style={{ position: "absolute", left: 38, top: -108, width: 44, height: 44, borderRadius: 22, border: `2px solid ${TEMA.ikincil}` }} />
          {c.ad}
        </div>
      ))}

      <Interactive.Div
        name="Kanca"
        style={{
          position: "absolute",
          left: 120,
          top: 100,
          color: TEMA.metin,
          fontFamily: TEMA.font,
          fontSize: 76,
          fontWeight: 700,
          lineHeight: 1.1,
          maxWidth: 1100,
          opacity: interpolate(frame, [0, 12], [0, 1], { extrapolateRight: "clamp" }),
        }}
      >
        What if the Moon were twice as close?
      </Interactive.Div>

      <Interactive.Div
        name="Mesafe sayacı"
        style={{
          position: "absolute",
          left: 120,
          bottom: 110,
          color: TEMA.metin,
          fontFamily: TEMA.font,
          fontSize: 56,
          fontWeight: 600,
          fontVariantNumeric: "tabular-nums",
        }}
      >
        {mesafeKm.toLocaleString("en-US")} km
        <div style={{ fontSize: 40, color: TEMA.vurgu, marginTop: 8 }}>
          Tidal force ×{gelgitKat.toFixed(1)}
        </div>
      </Interactive.Div>

      <Interactive.Div
        name="Ölçek etiketi"
        style={{
          position: "absolute",
          right: 120,
          bottom: 110,
          color: TEMA.ikincil,
          fontFamily: TEMA.font,
          fontSize: 32,
          textAlign: "right",
        }}
      >
        Distances to true scale
        <br />
        Tidal bulge exaggerated
      </Interactive.Div>
    </AbsoluteFill>
  );
};
