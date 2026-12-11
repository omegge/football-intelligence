import { useThree } from "@react-three/fiber";
import { useLayoutEffect } from "react";
import { Easing, interpolate } from "remotion";
import * as THREE from "three";

export type V3 = [number, number, number];
export type KameraAnahtar = { kare: number; konum: V3; hedef: V3; fov?: number; yuvarlanma?: number };

const yumusak = Easing.bezier(0.45, 0, 0.2, 1);

/** Anahtar kareler arasında yumuşak (bezier) kamera yolu + isteğe bağlı el kamerası titreşimi (belirlenimci). */
export const kameraYolu = (kare: number, anahtarlar: KameraAnahtar[], titresim = 0) => {
  const a = [...anahtarlar].sort((x, y) => x.kare - y.kare);
  let i = 0;
  while (i < a.length - 2 && kare > a[i + 1].kare) i++;
  const A = a[i], B = a[Math.min(i + 1, a.length - 1)];
  const t = B.kare === A.kare ? 1 : interpolate(kare, [A.kare, B.kare], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: yumusak });
  const k = (p: number, q: number) => p + (q - p) * t;
  const s = (x: number) => Math.sin(x) * titresim;
  const konum: V3 = [k(A.konum[0], B.konum[0]) + s(kare * 0.031) * 0.6, k(A.konum[1], B.konum[1]) + s(kare * 0.023 + 1.7) * 0.4, k(A.konum[2], B.konum[2])];
  const hedef: V3 = [k(A.hedef[0], B.hedef[0]) + s(kare * 0.019 + 0.4) * 0.3, k(A.hedef[1], B.hedef[1]) + s(kare * 0.027 + 2.1) * 0.3, k(A.hedef[2], B.hedef[2])];
  return { konum, hedef, fov: k(A.fov ?? 40, B.fov ?? 40), yuvarlanma: k(A.yuvarlanma ?? 0, B.yuvarlanma ?? 0) };
};

/** Kamera durumunu her karede uygular (ThreeCanvas'ın camera prop'u yalnızca ilk karede okunur). */
export const Kamera: React.FC<{ konum: V3; hedef: V3; fov?: number; yuvarlanma?: number; yakin?: number; uzak?: number }> = ({
  konum,
  hedef,
  fov = 40,
  yuvarlanma = 0,
  yakin = 0.01,
  uzak = 5000,
}) => {
  const camera = useThree((d) => d.camera) as THREE.PerspectiveCamera;
  const invalidate = useThree((d) => d.invalidate);
  useLayoutEffect(() => {
    camera.position.set(...konum);
    camera.up.set(Math.sin(yuvarlanma), Math.cos(yuvarlanma), 0);
    camera.lookAt(...hedef);
    camera.fov = fov;
    camera.near = yakin;
    camera.far = uzak;
    camera.updateProjectionMatrix();
    invalidate();
  }, [camera, invalidate, konum, hedef, fov, yuvarlanma, yakin, uzak]);
  return null;
};

/** 3D noktanın ekran koordinatı (HUD etiketleri için). */
export const ekranKonumu = (p: V3, kam: { konum: V3; hedef: V3; fov: number; yuvarlanma?: number }, w: number, h: number) => {
  const c = new THREE.PerspectiveCamera(kam.fov, w / h, 0.01, 5000);
  c.position.set(...kam.konum);
  const r = kam.yuvarlanma ?? 0;
  c.up.set(Math.sin(r), Math.cos(r), 0);
  c.lookAt(...kam.hedef);
  c.updateMatrixWorld();
  c.updateProjectionMatrix();
  const v = new THREE.Vector3(...p).project(c);
  return { x: ((v.x + 1) / 2) * w, y: ((1 - v.y) / 2) * h, onde: v.z < 1 };
};
