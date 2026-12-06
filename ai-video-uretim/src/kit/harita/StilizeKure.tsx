import { geoCircle, geoGraticule10, geoOrthographic, geoPath } from "d3-geo";
import type { FeatureCollection } from "geojson";
import { useEffect, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";

let karaOnbellek: FeatureCollection | null = null;

export const useKara = (dosya = "harita/ne_110m_land.geojson") => {
  const [kara, setKara] = useState<FeatureCollection | null>(karaOnbellek);
  const [h] = useState(() => (karaOnbellek ? null : delayRender("kara geojson")));
  useEffect(() => {
    if (karaOnbellek) return;
    fetch(staticFile(dosya))
      .then((r) => r.json())
      .then((j) => {
        karaOnbellek = j;
        setKara(j);
      });
  }, [dosya]);
  useEffect(() => {
    if (kara && h !== null) continueRender(h);
  }, [kara, h]);
  return kara;
};

export type KureRenk = { okyanus: string; kara: string; cizgi: string; gece: string; golge: string; yariGolge: string; kenar: string };
export const KURE_RENK: Record<string, KureRenk> = {
  stilize: { okyanus: "#1d3b5c", kara: "#e9d9b0", cizgi: "rgba(255,255,255,0.12)", gece: "rgba(6,10,24,0.62)", golge: "rgba(0,0,0,0.92)", yariGolge: "rgba(0,0,0,0.35)", kenar: "#8fd3ff" },
  olcum: { okyanus: "#0b1a2c", kara: "#3c5a64", cizgi: "rgba(95,212,255,0.18)", gece: "rgba(2,4,10,0.7)", golge: "rgba(0,0,0,0.95)", yariGolge: "rgba(0,0,0,0.4)", kenar: "#5fd4ff" },
};

/**
 * Ortografik vektör küre (d3-geo + Natural Earth, kamu malı).
 * gunesAlt: Güneş'in tepede olduğu nokta [boylam, enlem]; gece yarıküresi buradan hesaplanır (90° daire).
 * golge: tam gölge merkezi ve açısal yarıçapı (derece) — genişlik/2/6371 rad → derece.
 */
export const StilizeKure: React.FC<{
  cx: number; cy: number; r: number; donus: [number, number]; gunesAlt: [number, number];
  golge?: { merkez: [number, number]; yaricapDerece: number; yariGolgeDerece: number } | null; renk?: KureRenk;
}> = ({ cx, cy, r, donus, gunesAlt, golge = null, renk = KURE_RENK.stilize }) => {
  const kara = useKara();
  const proj = geoOrthographic().scale(r).translate([cx, cy]).rotate([-donus[0], -donus[1]]).clipAngle(90);
  const yol = geoPath(proj);
  const gece = geoCircle().center([gunesAlt[0] + 180, -gunesAlt[1]]).radius(90)();
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <radialGradient id="kureParlak" cx="35%" cy="30%" r="75%">
          <stop offset="0" stopColor="rgba(255,255,255,0.18)" />
          <stop offset="1" stopColor="rgba(255,255,255,0)" />
        </radialGradient>
      </defs>
      <circle cx={cx} cy={cy} r={r + 14} fill="none" stroke={renk.kenar} strokeOpacity={0.25} strokeWidth={10} />
      <path d={yol({ type: "Sphere" }) ?? ""} fill={renk.okyanus} />
      <path d={yol(geoGraticule10()) ?? ""} fill="none" stroke={renk.cizgi} strokeWidth={1} />
      {kara && <path d={yol(kara) ?? ""} fill={renk.kara} />}
      <path d={yol(gece) ?? ""} fill={renk.gece} />
      {golge && (
        <>
          <path d={yol(geoCircle().center(golge.merkez).radius(golge.yariGolgeDerece)()) ?? ""} fill={renk.yariGolge} />
          <path d={yol(geoCircle().center(golge.merkez).radius(golge.yaricapDerece)()) ?? ""} fill={renk.golge} />
        </>
      )}
      <circle cx={cx} cy={cy} r={r} fill="url(#kureParlak)" />
    </svg>
  );
};
