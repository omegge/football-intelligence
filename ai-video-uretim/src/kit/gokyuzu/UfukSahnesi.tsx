import { ThreeCanvas } from "@remotion/three";
import { useMemo } from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Ay } from "../uzay/Ay";
import { AY_DOKU, useDokularHazir } from "../uzay/dokular";

const rng = (t: number) => () => ((t = (t * 1664525 + 1013904223) % 4294967296), t / 4294967296);

const sirt = (tohum: number, taban: number, genlik: number, w: number, adim = 8, alt = 1080) => {
  const r = rng(tohum);
  const fazlar = [r() * 6, r() * 6, r() * 6, r() * 6];
  const p: string[] = [`M0,${alt}`];
  for (let x = 0; x <= w; x += adim) {
    const y = taban - genlik * (0.55 * Math.sin(x / 310 + fazlar[0]) + 0.3 * Math.sin(x / 123 + fazlar[1]) + 0.15 * Math.sin(x / 47 + fazlar[2]) + 0.06 * Math.sin(x / 13 + fazlar[3]));
    p.push(`L${x},${y.toFixed(1)}`);
  }
  p.push(`L${w},${alt} Z`);
  return p.join(" ");
};

/**
 * Yer seviyesi telefoto sahne. ayY: Ay merkezinin ekran y'si; ayCap: piksel çapı (aynı lens için bugünkü Ay'ın 2 katı).
 * alacakaranlik 0..1: 1 = gün batımı sonrası, 0 = gece. karsilastirma: "bugünkü Ay" kesik çizgili çember (aynı lens).
 */
export const UfukSahnesi: React.FC<{ ayX: number; ayY: number; ayCap: number; alacakaranlik: number; karsilastirma?: number; tohum?: number; dy?: number;
  ayYok?: boolean; gokKatmani?: React.ReactNode }> = ({
  ayX, ayY, ayCap, alacakaranlik, karsilastirma = 0, tohum = 3, dy = 0, ayYok = false, gokKatmani,
}) => {
  // dy: ufuk ve yer katmanlarını aşağı kaydırır (dikey tuvalde gökyüzü yukarı uzar); 16:9'da 0
  const { width, height } = useVideoConfig();
  const f = useCurrentFrame();
  const hazir = useDokularHazir([AY_DOKU]) && !ayYok;
  const ufuk = 820 + dy;
  const yukseklik = Math.max(0, Math.min(1, (ufuk - ayY) / 600)); // 0 = ufukta
  const yildizlar = useMemo(() => {
    const r = rng(tohum + 11);
    return Array.from({ length: 260 }, () => ({ x: r() * width, y: r() * ufuk * 0.95, b: 0.3 + r() * 0.7, s: r() < 0.06 ? 2.6 : 1.4 }));
  }, [width, tohum]);
  const isiklar = useMemo(() => {
    const r = rng(tohum + 29);
    return Array.from({ length: 70 }, () => ({ x: width * (0.1 + r() * 0.8), y: 905 + dy + r() * 40, p: r() }));
  }, [tohum, dy]);
  const ak = alacakaranlik;
  const gok = `linear-gradient(to bottom, rgb(${4 + 10 * ak},${7 + 16 * ak},${18 + 40 * ak}) 0%, rgb(${10 + 40 * ak},${20 + 45 * ak},${45 + 60 * ak}) 55%, rgb(${30 + 160 * ak},${35 + 80 * ak},${60 + 30 * ak}) 78%, rgb(${40 + 200 * ak},${40 + 110 * ak},${50 + 20 * ak}) 84%)`;
  // ufka yakın Ay: atmosferik sönümleme ve kızıllaşma
  const kizil = 1 - yukseklik;
  // atmosferik sönümleme: ufka yakın Ay kızıl-turuncu, yükseldikçe beyazlaşır (gölgelendiricide renk çarpanı)
  const renk: [number, number, number] = [1.0 * (0.8 + 0.2 * yukseklik) + 0.15 * kizil, (0.62 + 0.38 * yukseklik), (0.38 + 0.62 * yukseklik)];
  return (
    <AbsoluteFill style={{ background: gok }}>
      <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
        {yildizlar.map((s, i) => (
          <circle key={i} cx={s.x} cy={s.y} r={s.s / 2} fill="#fff" opacity={s.b * (1 - ak) * (0.6 + 0.4 * Math.sin(f * 0.07 + i)) * Math.min(1, (ufuk - s.y) / 200)} />
        ))}
      </svg>
      {gokKatmani}
      {!ayYok && <>
      {/* Ay halesi */}
      <div style={{ position: "absolute", left: ayX - ayCap * 1.6, top: ayY - ayCap * 1.6, width: ayCap * 3.2, height: ayCap * 3.2, borderRadius: "50%",
        background: `radial-gradient(circle, rgba(255,${220 - 60 * kizil},${190 - 110 * kizil},${0.35}) 0%, rgba(255,200,150,0.08) 45%, rgba(0,0,0,0) 70%)` }} />
      {hazir && (
        <AbsoluteFill>
          <ThreeCanvas width={width} height={height} orthographic camera={{ position: [0, 0, 1000], zoom: 1, near: 1, far: 3000 }}>
            <Ay konum={[ayX - width / 2, height / 2 - ayY, 0]} yaricap={ayCap / 2} gunesYon={[0.25, 0.1, 1]} donus={-1.4} pozlama={2.6} renkCarp={renk} />
          </ThreeCanvas>
        </AbsoluteFill>
      )}
      </>}
      {karsilastirma > 0 && (
        <svg width={width} height={height} style={{ position: "absolute", inset: 0, opacity: karsilastirma }}>
          <circle cx={ayX + ayCap * 1.25} cy={ayY - ayCap * 0.1} r={ayCap / 4} fill="none" stroke="rgba(255,255,255,0.85)" strokeWidth={2.5} strokeDasharray="8 7" />
        </svg>
      )}
      <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="sis" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={`rgba(${60 + 120 * ak},${60 + 60 * ak},${80},0)`} />
            <stop offset="1" stopColor={`rgba(${60 + 120 * ak},${60 + 60 * ak},${80},0.35)`} />
          </linearGradient>
        </defs>
        <path d={sirt(tohum, ufuk + 10, 60, width, 8, height)} fill={`rgb(${14 + 30 * ak},${18 + 28 * ak},${32 + 30 * ak})`} />
        <rect x={0} y={ufuk - 80} width={width} height={200} fill="url(#sis)" />
        <path d={sirt(tohum + 5, 900 + dy, 45, width, 8, height)} fill={`rgb(${8 + 14 * ak},${10 + 12 * ak},${18 + 14 * ak})`} />
        {isiklar.map((l, i) => (
          <circle key={i} cx={l.x} cy={l.y} r={1.6} fill="#ffd08a" opacity={(0.4 + 0.6 * l.p) * (1 - 0.5 * ak) * (0.85 + 0.15 * Math.sin(f * 0.2 + i))} />
        ))}
        <path d={sirt(tohum + 9, 990 + dy, 30, width, 5, height)} fill="#03050a" />
      </svg>
    </AbsoluteFill>
  );
};

/** Kanca sahnesi için hareket: Ay ufuktan yükselir. */
export const ayYukselis = (f: number, sure: number) => interpolate(f, [0, sure], [960, 470], { extrapolateRight: "clamp" });
