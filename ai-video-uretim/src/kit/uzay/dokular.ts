import { useEffect, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";
import * as THREE from "three";

// Dokular önce yüklenir; 3D tuval ancak hepsi hazır olunca kurulur (aksi hâlde tuval dokusuz kareyi yakalar).
const onbellek = new Map<string, THREE.Texture>();
const SRGB_DEGIL = new Set<string>();

const yukle = (yol: string) =>
  new Promise<THREE.Texture>((coz, red) => {
    if (onbellek.has(yol)) return coz(onbellek.get(yol)!);
    new THREE.TextureLoader().load(
      staticFile(yol),
      (t) => {
        t.colorSpace = SRGB_DEGIL.has(yol) ? THREE.NoColorSpace : THREE.SRGBColorSpace;
        t.anisotropy = 8;
        onbellek.set(yol, t);
        coz(t);
      },
      undefined,
      (e) => red(new Error(`Doku yüklenemedi: ${yol} ${String(e)}`)),
    );
  });

/** Sahnenin kullanacağı bütün dokuları yükler; hazır olana kadar render'ı bekletir. */
export const useDokularHazir = (yollar: string[]): boolean => {
  const anahtar = yollar.join("|");
  const [hazir, setHazir] = useState(() => yollar.every((y) => onbellek.has(y)));
  const [tutamac] = useState(() => (hazir ? null : delayRender(`dokular: ${anahtar}`)));
  useEffect(() => {
    if (hazir) return;
    Promise.all(anahtar.split("|").map(yukle)).then(() => setHazir(true));
  }, [anahtar, hazir]);
  useEffect(() => {
    if (hazir && tutamac !== null) continueRender(tutamac);
  }, [hazir, tutamac]);
  return hazir;
};

export const dokuAl = (yol: string): THREE.Texture | null => onbellek.get(yol) ?? null;

export const DUNYA_DOKU = "doku/dunya_bluemarble_2048.jpg";
export const AY_DOKU = "doku/ay_lroc.jpg";
export const JUPITER_DOKU = "doku/jupiter_prosedurel_2048.jpg";
