import { ThreeCanvas } from "@remotion/three";
import { useContext } from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { useSolma } from "../../kit/efekt";
import { SinifRozeti } from "../../kit/hud";
import { Kamera, V3 } from "../../kit/kamera";
import { BASLIK, MONO, Sinif, Tema } from "../../kit/stil";
import { JUPITER_DOKU, useDokularHazir } from "../../kit/uzay/dokular";
import { Jupiter } from "../../kit/uzay/Jupiter";
import { Yildizlar } from "../../kit/uzay/Yildizlar";
import { sayi, SahneProps } from "../u1/ortak";
import { Etiket, kelimeKaresi, kis, ZamanBaglam } from "../u2/Sahneler";
import veri from "../../veri/u3_modeller.json";

export const M = veri;
export const t = (dil: string, en: string, tr: string) => (dil === "tr" ? tr : en);
export const GUNES: V3 = [1, 0.15, 0.55];
export const TURUNCU = "#ffb06a";

/** Bölümdeki bir sözcüğün karesi; bulunamazsa yedek kare. */
export const useSoz = (kokler: string[], sure: number, yedek: number) => {
  const zb = useContext(ZamanBaglam);
  return kelimeKaresi(zb, kokler, sure) ?? Math.round(yedek);
};

export const JupUzay: React.FC<{ konum: V3; hedef: V3; fov?: number; kayma: number; isima?: number; pozlama?: number; yildiz?: number }> = ({ konum, hedef, fov = 40, kayma, isima = 0, pozlama, yildiz = 0.9 }) => {
  const { width, height } = useVideoConfig();
  const hazir = useDokularHazir([JUPITER_DOKU]);
  if (!hazir) return null;
  return (
    <ThreeCanvas width={width} height={height}>
      <Kamera konum={konum} hedef={hedef} fov={fov} uzak={6000} />
      <Yildizlar parlaklik={yildiz} />
      <Jupiter gunesYon={GUNES} kayma={kayma} isima={isima} pozlama={pozlama} />
    </ThreeCanvas>
  );
};

export const Rozet: React.FC<{ sinif: Sinif; dil: string; tema: Tema; stil?: React.CSSProperties; o?: number }> = ({ sinif, dil, tema, stil, o = 1 }) => (
  <div style={{ position: "absolute", opacity: o, ...stil }}><SinifRozeti sinif={sinif} dil={dil} tema={tema} /></div>
);

export const Yazi: React.FC<{ x: number; y: number; boy?: number; renk?: string; o?: number; mono?: boolean; hiza?: "left" | "center" | "right"; children: React.ReactNode; gen?: number }> = ({ x, y, boy = 28, renk = "#eef3fa", o = 1, mono, hiza = "left", children, gen }) => (
  <div style={{ position: "absolute", left: hiza === "center" ? x - (gen ?? 800) / 2 : hiza === "right" ? x - (gen ?? 800) : x, top: y, width: gen ?? (hiza === "left" ? undefined : 800), textAlign: hiza, fontFamily: mono ? MONO : BASLIK, fontSize: boy, color: renk, opacity: o, lineHeight: 1.2 }}>{children}</div>
);

// ---------------------------------------------------------------- 1. Kanca
export const KancaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const z = interpolate(f, [0, sure], [7.5, 3.6], kis);
  const k54 = useSoz(["fifty", "elli"], sure, sure * 0.6);
  // Düşen nokta: sol üstten gezegen merkezine doğru hızlanarak
  const p = interpolate(f, [sure * 0.15, sure * 0.95], [0, 1], kis) ** 2.2;
  const x = 260 + p * (960 - 260 - 140), y = 120 + p * (540 - 120 - 80);
  const iz = Math.min(220, 30 + p * 420);
  const ang = Math.atan2(540 - 120, 960 - 260);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <JupUzay konum={[0, 0.15, z]} hedef={[0, 0, 0]} kayma={f * 0.00025} isima={0} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs>
          <linearGradient id="iz" x1="0" x2="1"><stop offset="0" stopColor={TURUNCU} stopOpacity={0} /><stop offset="1" stopColor="#fff6e0" stopOpacity={0.95} /></linearGradient>
        </defs>
        {p > 0 && p < 1 && (
          <g transform={`translate(${x},${y}) rotate(${(ang * 180) / Math.PI})`}>
            <rect x={-iz} y={-2.5} width={iz} height={5} rx={2.5} fill="url(#iz)" />
            <circle r={6} fill="#fff6e0" />
          </g>
        )}
      </svg>
      <Etiket ust={t(dil, "Speed at the cloud tops", "Bulut tepesinde hız")} deger={`${sayi(M.io_varis_hizi_kms.deger, dil, 1)} km/s`}
        alt={t(dil, "dropped at rest from Io's distance", "Io uzaklığından durgun bırakılınca")} sinif="ANALITIK" dil={dil} tema={tema} giris={k54 - 4} stil={{ left: 120, top: 560 }} />
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ right: 60, top: 50 }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Ortak: Io uzaklığı düzeni (gerçek ölçek)
const DUZ = { konum: [4.5, 0, 14] as V3, hedef: [4.5, 0, 0] as V3, fov: 40 };
const birim = (1080 / 2) / (14 * Math.tan((20 * Math.PI) / 180)); // px / Jüpiter yarıçapı
const ekX = (r: number) => 960 + (r - 4.5) * birim;
const IO_R = M.io_uzaklik_R.deger;

const OlcekCizgisi: React.FC<{ tema: Tema; dil: string; o: number }> = ({ tema, dil, o }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: o }}>
    <line x1={ekX(1)} y1={540} x2={ekX(IO_R)} y2={540} stroke={tema.cizgi} strokeDasharray="6 8" strokeWidth={2} />
    <circle cx={ekX(0)} cy={540} r={IO_R * birim} fill="none" stroke="rgba(238,243,250,0.18)" strokeDasharray="4 10" strokeWidth={2} />
    <text x={ekX(IO_R) + 18} y={600} fill={tema.ikincil} fontFamily={BASLIK} fontSize={24}>{t(dil, "Io's orbit", "Io'nun yörüngesi")}</text>
  </svg>
);

// ---------------------------------------------------------------- 2. Kurallar
export const KurallarSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 8);
  const sat = (i: number) => interpolate(f, [8 + i * 14, 20 + i * 14], [0, 1], kis);
  const kural = [
    t(dil, "Dropped at rest, 421,800 km from Jupiter's centre", "Jüpiter'in merkezinden 421.800 km'de durgun bırakılma"),
    t(dil, "Straight down · no rotation, no wind", "Dümdüz aşağı · dönme ve rüzgâr yok"),
    t(dil, "70 kg person · every number labelled", "70 kg insan · her sayı etiketli"),
  ];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <JupUzay {...DUZ} kayma={f * 0.0002} />
      <OlcekCizgisi tema={tema} dil={dil} o={sat(0)} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <circle cx={ekX(IO_R)} cy={540} r={9} fill="#fff6e0" opacity={sat(0)} />
      </svg>
      <Yazi x={ekX(IO_R) - 30} y={470} boy={26} renk={tema.metin} o={sat(0)}>{t(dil, "you", "siz")}</Yazi>
      <Yazi x={ekX(1) + 20} y={500} boy={22} renk={tema.ikincil} o={sat(1)} mono>{t(dil, `${sayi(IO_R, dil, 1)} Jupiter radii · true scale`, `${sayi(IO_R, dil, 1)} Jüpiter yarıçapı · gerçek ölçek`)}</Yazi>
      <div style={{ position: "absolute", left: 1270, top: 260, width: 600 }}>
        {kural.map((k, i) => (
          <div key={i} style={{ opacity: sat(i), translate: `0px ${(1 - sat(i)) * 12}px`, fontFamily: BASLIK, fontSize: 32, color: tema.metin, marginBottom: 28, borderLeft: `3px solid ${TURUNCU}`, paddingLeft: 18 }}>{k}</div>
        ))}
        <div style={{ opacity: sat(3) }}><SinifRozeti sinif="OLCUM" dil={dil} tema={tema} /> <span style={{ fontFamily: BASLIK, fontSize: 20, color: tema.ikincil, marginLeft: 10 }}>{t(dil, "Io orbit · NASA / Wikipedia", "Io yörüngesi · NASA / Wikipedia")}</span></div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 3. Düşüş
export const DUS = M.egriler.dusus as number[][]; // [t sn, r/R, v km/s]
export const DususSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const T = DUS[DUS.length - 1][0];
  const kSon = useSoz(["final", "son"], sure, sure * 0.45);
  const u = interpolate(f, [6, sure * 0.8], [0, 1], kis);
  const tNow = u * T;
  let i = 0; while (i < DUS.length - 2 && DUS[i + 1][0] < tNow) i++;
  const a = DUS[i], b = DUS[i + 1]; const w = (tNow - a[0]) / Math.max(b[0] - a[0], 1e-6);
  const r = a[1] + (b[1] - a[1]) * w, v = a[2] + (b[2] - a[2]) * w;
  const sa = Math.floor(tNow / 3600), dk = Math.floor((tNow % 3600) / 60);
  // Grafik
  const G = { x: 1240, y: 250, w: 580, h: 380 }; const vMax = 60;
  const gx = (s: number) => G.x + (s / T) * G.w, gy = (vv: number) => G.y + G.h - (vv / vMax) * G.h;
  const yol = DUS.filter((d) => d[0] <= tNow).map((d, j) => `${j ? "L" : "M"}${gx(d[0]).toFixed(1)},${gy(d[2]).toFixed(1)}`).join(" ") + ` L${gx(tNow)},${gy(v)}`;
  const sonO = interpolate(f, [kSon, kSon + 12], [0, 1], kis);
  const t1 = T - 3600;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <JupUzay {...DUZ} kayma={f * 0.0002} />
      <OlcekCizgisi tema={tema} dil={dil} o={1} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <circle cx={ekX(r)} cy={540} r={8} fill="#fff6e0" />
        <rect x={gx(t1)} y={G.y} width={gx(T) - gx(t1)} height={G.h} fill={TURUNCU} opacity={0.14 * sonO} />
        <line x1={G.x} y1={G.y + G.h} x2={G.x + G.w} y2={G.y + G.h} stroke={tema.cizgi} strokeWidth={1.5} />
        <line x1={G.x} y1={G.y} x2={G.x} y2={G.y + G.h} stroke={tema.cizgi} strokeWidth={1.5} />
        {[0, 20, 40, 60].map((q) => <text key={q} x={G.x - 12} y={gy(q) + 7} textAnchor="end" fill={tema.ikincil} fontFamily={MONO} fontSize={18}>{q}</text>)}
        {[0, 2, 4, 6].map((h) => <text key={h} x={gx(h * 3600)} y={G.y + G.h + 30} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={18}>{h}{t(dil, " h", " sa")}</text>)}
        <path d={yol} fill="none" stroke="#fff6e0" strokeWidth={3.5} />
        <g opacity={sonO}>
          <circle cx={gx(t1)} cy={gy(M.bir_saat_kala.hiz_kms.deger)} r={7} fill={TURUNCU} />
          <text x={gx(t1) - 14} y={gy(M.bir_saat_kala.hiz_kms.deger) - 14} textAnchor="end" fill={TURUNCU} fontFamily={MONO} fontSize={24}>{sayi(M.bir_saat_kala.hiz_kms.deger, dil, 1)}</text>
          <text x={gx(t1) + (gx(T) - gx(t1)) / 2} y={G.y + 28} textAnchor="middle" fill={TURUNCU} fontFamily={BASLIK} fontSize={20}>{t(dil, "last hour", "son saat")}</text>
        </g>
      </svg>
      <Yazi x={G.x} y={G.y - 70} boy={26} renk={tema.ikincil}>{t(dil, "Speed (km/s) vs time", "Hız (km/s) – zaman")}</Yazi>
      <div style={{ position: "absolute", left: G.x, top: 720, fontFamily: MONO, color: tema.metin }}>
        <div style={{ fontSize: 56, fontWeight: 600 }}>{`${sa}${t(dil, " h ", " sa ")}${String(dk).padStart(2, "0")}${t(dil, " min", " dk")}`}</div>
        <div style={{ fontSize: 40, color: TURUNCU, marginTop: 6 }}>{`${sayi(v, dil, 1)} km/s`}</div>
      </div>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ left: G.x + 380, top: 735 }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 4. Giriş
export const GIR = M.egriler.giris as { insan: number[][]; sonda: number[][] }; // [h km, g, v km/s]
export const GirisSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kKutle = useSoz(["mass", "kutle"], sure, sure * 0.55);
  const kTepe = useSoz(["peak", "yavaslama"], sure, sure * 0.3);
  const G = { x: 300, y: 150, w: 1300, h: 640 }; const hUst = 300, hAlt = -20, gMax = 2300;
  const gx = (g: number) => G.x + (g / gMax) * G.w, gy = (h: number) => G.y + ((hUst - h) / (hUst - hAlt)) * G.h;
  const ilerle = interpolate(f, [10, kTepe + 30], [hUst, 20], kis);
  const egri = (d: number[][], hSin: number) => d.filter((p) => p[0] <= hUst && p[0] >= hSin).map((p, j) => `${j ? "L" : "M"}${gx(p[1]).toFixed(1)},${gy(p[0]).toFixed(1)}`).join(" ");
  const tepe = (d: number[][]) => d.reduce((m, p) => (p[1] > m[1] ? p : m), d[0]);
  const ti = tepe(GIR.insan), ts = tepe(GIR.sonda);
  const sO = interpolate(f, [kKutle, kKutle + 20], [0, 1], kis);
  const ilerleS = interpolate(f, [kKutle, kKutle + 45], [hUst, -10], kis);
  const tepeO = interpolate(f, [kTepe, kTepe + 12], [0, 1], kis);
  return (
    <AbsoluteFill style={{ opacity: o, background: `radial-gradient(ellipse at 50% 120%, #3a1d0c 0%, ${tema.zemin} 65%)` }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={G.x} y1={gy(0)} x2={G.x + G.w} y2={gy(0)} stroke={TURUNCU} strokeDasharray="8 8" strokeWidth={2} opacity={0.7} />
        <text x={G.x + G.w} y={gy(0) - 12} textAnchor="end" fill={TURUNCU} fontFamily={BASLIK} fontSize={22}>{t(dil, "1 bar level (≈ cloud tops)", "1 bar düzeyi (≈ bulut tepeleri)")}</text>
        <line x1={G.x} y1={G.y} x2={G.x} y2={G.y + G.h} stroke={tema.cizgi} strokeWidth={1.5} />
        <line x1={G.x} y1={G.y + G.h} x2={G.x + G.w} y2={G.y + G.h} stroke={tema.cizgi} strokeWidth={1.5} />
        {[0, 100, 200, 300].map((h) => <text key={h} x={G.x - 14} y={gy(h) + 7} textAnchor="end" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{h}</text>)}
        {[0, 500, 1000, 1500, 2000].map((g) => <text key={g} x={gx(g)} y={G.y + G.h + 32} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{sayi(g, dil)}</text>)}
        <text x={G.x + G.w / 2} y={G.y + G.h + 70} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Deceleration (g)", "Yavaşlama (g)")}</text>
        <text x={G.x - 70} y={G.y - 24} fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Altitude above 1 bar (km)", "1 bar üstü yükseklik (km)")}</text>
        <path d={egri(GIR.insan, ilerle)} fill="none" stroke="#fff6e0" strokeWidth={4} />
        <path d={egri(GIR.sonda, ilerleS)} fill="none" stroke="#5fd4ff" strokeWidth={3.5} strokeDasharray="10 7" opacity={sO} />
        <g opacity={tepeO}>
          <circle cx={gx(ti[1])} cy={gy(ti[0])} r={9} fill={TURUNCU} />
          <line x1={gx(ti[1])} y1={gy(ti[0])} x2={gx(ti[1]) - 120} y2={gy(ti[0]) - 90} stroke={TURUNCU} strokeWidth={2} />
        </g>
        <g opacity={sO}><circle cx={gx(ts[1])} cy={gy(ts[0])} r={8} fill="#5fd4ff" /></g>
      </svg>
      <div style={{ position: "absolute", left: gx(ti[1]) - 560, top: gy(ti[0]) - 200, width: 440, textAlign: "right", opacity: tepeO }}>
        <div style={{ fontFamily: BASLIK, fontSize: 26, color: tema.ikincil }}>{t(dil, "Peak deceleration", "En yüksek yavaşlama")}</div>
        <div style={{ fontFamily: MONO, fontSize: 64, fontWeight: 600, color: tema.metin }}>≈ {sayi(Math.round(M.tepe_g_dikey.deger / 100) * 100, dil)} g</div>
        <SinifRozeti sinif="OLCEKLEME" dil={dil} tema={tema} />
      </div>
      <div style={{ position: "absolute", left: G.x + 40, top: G.y + 20, opacity: sO, fontFamily: BASLIK, fontSize: 24, lineHeight: 1.5 }}>
        <div style={{ color: "#fff6e0" }}>━ {t(dil, "person, 70 kg", "insan, 70 kg")}</div>
        <div style={{ color: "#5fd4ff" }}>╍ {t(dil, "4× heavier for its size: peaks lower, same peak g", "boyuna göre 4× ağır: daha alçakta, aynı tepe g")}</div>
        <div style={{ color: tema.ikincil, fontSize: 20 }}>{t(dil, "Allen–Eggers + simulation · isothermal atmosphere (H = 27 km)", "Allen–Eggers + simülasyon · izotermal atmosfer (H = 27 km)")}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 5. Enerji
export const EnerjiSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kAlti = useSoz(["nearly", "alti"], sure, sure * 0.3);
  const kMeteor = useSoz(["meteor", "goktas"], sure, sure * 0.8);
  const N = M.buharlasma_kat.deger; const sut = 30; const kare = 20, ara = 5;
  const x0 = 1040, y0 = 230;
  const goster = interpolate(f, [kAlti, kAlti + 50], [1, N], kis);
  const parla = interpolate(f, [kMeteor, kMeteor + 20], [0, 1], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 70% 45%, rgba(255,140,60,${0.35 * parla}) 0%, transparent 55%)` }} />
      <Etiket ust={t(dil, "Your kinetic energy at 54 km/s", "54 km/s'de kinetik enerjiniz")} deger={`${sayi(M.insan_tnt_ton.deger, dil)} ${t(dil, "t TNT", "ton TNT")}`}
        alt={t(dil, `= ${sayi(M.kinetik_enerji_GJ_kg.deger, dil, 2)} GJ per kg of you`, `= vücudunuzun her kg'ı için ${sayi(M.kinetik_enerji_GJ_kg.deger, dil, 2)} GJ`)} sinif="ANALITIK" dil={dil} tema={tema} giris={6} stil={{ left: 120, top: 220 }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {Array.from({ length: N }, (_, i) => {
          const c = i % sut, s = Math.floor(i / sut);
          if (i >= goster) return null;
          return <rect key={i} x={x0 + c * (kare + ara)} y={y0 + s * (kare + ara)} width={kare} height={kare} rx={2} fill={i === 0 ? "#5fd4ff" : TURUNCU} opacity={i === 0 ? 1 : 0.55 + 0.45 * parla} />;
        })}
      </svg>
      <div style={{ position: "absolute", left: 120, top: 560, width: 760, opacity: interpolate(f, [kAlti, kAlti + 15], [0, 1], kis) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 28, color: "#5fd4ff" }}>■ {t(dil, "energy to heat and boil away a body (as water)", "bir bedeni ısıtıp buharlaştırmaya yeten enerji (su olarak)")}</div>
        <div style={{ fontFamily: MONO, fontSize: 60, fontWeight: 600, color: tema.metin, marginTop: 12 }}>× {sayi(N, dil)}</div>
        <div style={{ fontFamily: BASLIK, fontSize: 22, color: tema.ikincil, marginTop: 6 }}>{t(dil, "each square = one body's worth", "her kare = bir bedenlik enerji")}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 6. Galileo
export const GalileoSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kKalkan = useSoz(["heat", "isi"], sure, sure * 0.55);
  const ab = interpolate(f, [kKalkan + 10, kKalkan + 70], [0, 1], kis);
  const kal = 14.6 - (14.6 - 5.1) * ab; const s = 9; // px / cm
  const cx = 1250, cy = 430;
  // Önden görünüş değil: yan kesit — 45° koni, burun kalınlığı vurgulu
  const kalinlik = kal * s;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <JupUzay konum={[0, -0.25, 1.75]} hedef={[0, 0.55, 0]} fov={50} kayma={f * 0.0003} yildiz={0.6} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(5,7,12,0.85) 0%, rgba(5,7,12,0.55) 45%, rgba(5,7,12,0.2) 100%)" }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(${cx},${cy})`}>
          {/* arka gövde (şematik) */}
          <path d="M -10 -160 Q 60 -150 110 -80 L 110 80 Q 60 150 -10 160 Z" fill="#1a2233" stroke={tema.cizgi} strokeWidth={2} />
          {/* 45° küre-koni ısı kalkanı; kalınlık burunda ölçekli */}
          <path d={`M -150 -14 L -10 -160 L ${-10 + kalinlik * 0.35} -160 L ${-150 + kalinlik} -10 L ${-150 + kalinlik} 10 L ${-10 + kalinlik * 0.35} 160 L -10 160 L -150 14 Q -158 0 -150 -14 Z`} fill="#8a5a3a" stroke="#ffcf9a" strokeWidth={2} />
          <circle cx={-150} cy={0} r={6 + 10 * ab} fill={TURUNCU} opacity={0.6 * (1 - ab * 0.5)} />
          <line x1={-150} y1={190} x2={-150 + kalinlik} y2={190} stroke="#fff6e0" strokeWidth={3} />
          <text x={-150 + kalinlik / 2} y={228} textAnchor="middle" fill="#fff6e0" fontFamily={MONO} fontSize={30}>{sayi(kal, dil, 1)} cm</text>
        </g>
        <text x={cx} y={cy + 290} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "schematic · not to scale except shield thickness", "şematik · yalnızca kalkan kalınlığı ölçekli")}</text>
      </svg>
      <Etiket ust={t(dil, "NASA Galileo probe · 7 Dec 1995", "NASA Galileo sondası · 7 Ara 1995")} deger={`≈ ${sayi(48, dil)} km/s`} alt={t(dil, "entry speed · 339 kg", "giriş hızı · 339 kg")} sinif="OLCUM" dil={dil} tema={tema} giris={6} stil={{ left: 120, top: 200 }} />
      <Etiket ust={t(dil, "Heat shield, leading edge", "Isı kalkanı, ön kenar")} deger={`14,6 → 5,1 cm`.replace(/,/g, dil === "tr" ? "," : ".")} alt={t(dil, "after entry · source: Wikipedia (Milos 1997)", "girişten sonra · kaynak: Wikipedia (Milos 1997)")} sinif="OLCUM" dil={dil} tema={tema} giris={kKalkan} stil={{ left: 120, top: 520 }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 7. Derine
export const ADY = M.egriler.adyabat as number[][]; // [P bar, derinlik km, T K]
export const DerinTemel: React.FC<SahneProps & { sonda132?: boolean }> = ({ sure, dil, tema, sonda132 = true }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kSus = useSoz(["silent", "sustu"], sure, sure * 0.85);
  const kKayn = useSoz(["boiling", "kaynama"], sure, sure * 0.6);
  const zMax = 140; const Y0 = 150, Y1 = 830; const zy = (z: number) => Y0 + (z / zMax) * (Y1 - Y0);
  const son = M.egriler.adyabat.length ? 132 : 132;
  const zNow = interpolate(f, [10, sonda132 ? kSus : sure * 0.9], [0, son], kis);
  const T = { x: 1000, w: 700 }; const tx = (k: number) => T.x + ((k - 150) / (430 - 150)) * T.w;
  const yol = ADY.filter((p) => p[1] <= zNow + 0.5).map((p, j) => `${j ? "L" : "M"}${tx(p[2]).toFixed(1)},${zy(p[1]).toFixed(1)}`).join(" ");
  const z100 = M.derinlik_100C_km.deger;
  const kO = interpolate(f, [kKayn, kKayn + 12], [0, 1], kis);
  const sO = sonda132 ? interpolate(f, [kSus, kSus + 10], [0, 1], kis) : 0;
  const px = 560, py = zy(zNow);
  return (
    <AbsoluteFill style={{ opacity: o, background: `linear-gradient(180deg, #1b2230 0%, #3a2a1d 55%, #5a2c12 100%)` }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {[0, 20, 40, 60, 80, 100, 120, 140].map((z) => (
          <g key={z}><line x1={330} y1={zy(z)} x2={350} y2={zy(z)} stroke={tema.cizgi} /><text x={318} y={zy(z) + 7} textAnchor="end" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{z}</text></g>
        ))}
        <text x={230} y={Y0 - 40} fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Depth below 1 bar (km)", "1 bar altı derinlik (km)")}</text>
        <line x1={340} y1={Y0} x2={340} y2={Y1} stroke={tema.cizgi} strokeWidth={1.5} />
        {/* sonda + paraşüt */}
        <g transform={`translate(${px},${py})`} opacity={1 - 0.6 * sO}>
          <path d="M -50 -110 Q 0 -170 50 -110 Z" fill="#eef3fa" opacity={0.85} />
          <line x1={-50} y1={-110} x2={-8} y2={-12} stroke="#eef3fa" strokeWidth={1.5} /><line x1={50} y1={-110} x2={8} y2={-12} stroke="#eef3fa" strokeWidth={1.5} />
          <rect x={-14} y={-12} width={28} height={24} rx={4} fill="#c9d3e4" />
        </g>
        {/* 100 °C çizgisi (kaba) */}
        <g opacity={kO}>
          <line x1={340} y1={zy(z100)} x2={T.x + T.w} y2={zy(z100)} stroke={TURUNCU} strokeDasharray="8 8" strokeWidth={2} />
          <text x={T.x + 10} y={zy(z100) + 34} textAnchor="start" fill={TURUNCU} fontFamily={BASLIK} fontSize={22}>100 °C ≈ {sayi(z100, dil)} km · {sayi(M.P_100C_bar.deger, dil, 1)} bar</text>
        </g>
        {/* sıcaklık eğrisi */}
        <line x1={T.x} y1={Y1} x2={T.x + T.w} y2={Y1} stroke={tema.cizgi} strokeWidth={1.5} />
        {[150, 250, 350].map((k) => <text key={k} x={tx(k)} y={Y1 + 32} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{k} K</text>)}
        <path d={yol} fill="none" stroke="#fff6e0" strokeWidth={3.5} />
        <g opacity={sO}>
          <line x1={340} y1={zy(132)} x2={760} y2={zy(132)} stroke="#9be38f" strokeWidth={2.5} />
        </g>
      </svg>
      <div style={{ position: "absolute", left: T.x, top: Y0 - 50, fontFamily: BASLIK, fontSize: 22, color: tema.ikincil }}>{t(dil, "Temperature · dry adiabat from 165 K at 1 bar", "Sıcaklık · 1 bar'da 165 K'den kuru adyabat")}</div>
      <Rozet sinif="OLCEKLEME" dil={dil} tema={tema} stil={{ left: T.x + T.w - 190, top: Y0 - 56 }} />
      <div style={{ position: "absolute", left: 620, top: zy(z100) - 150, opacity: sO }}>
        <div style={{ fontFamily: MONO, fontSize: 40, fontWeight: 600, color: "#9be38f" }}>132 km · 22 bar</div>
        <div style={{ fontFamily: BASLIK, fontSize: 24, color: tema.metin }}>{t(dil, `signal lost after ${sayi(57.6, dil, 1)} min of data`, `${sayi(57.6, dil, 1)} dk veriden sonra sinyal kesildi`)}</div>
        <div style={{ marginTop: 8 }}><SinifRozeti sinif="OLCUM" dil={dil} tema={tema} /></div>
      </div>
    </AbsoluteFill>
  );
};

export const DerinSahnesi: React.FC<SahneProps> = (p) => <DerinTemel {...p} />;
export const IsinmaSahnesi: React.FC<SahneProps> = (p) => <DerinTemel {...p} sonda132={false} />;

// ---------------------------------------------------------------- 8. Kapanış
export const KesitTemel: React.FC<SahneProps & { slogan?: boolean }> = ({ sure, dil, tema, slogan = true }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 1);
  const R = 380, cx = 560, cy = 500;
  const oran = 1 - M.metalik_H_yaricap_orani.deger;
  const a = interpolate(f, [6, 30], [0, 1], kis);
  const b = interpolate(f, [sure * 0.25, sure * 0.4], [0, 1], kis);
  const sonG = interpolate(f, [sure * 0.6, sure * 0.72], [0, 1], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs>
          <radialGradient id="ic"><stop offset="0" stopColor="#3b2a55" /><stop offset="1" stopColor="#21163a" /></radialGradient>
          <radialGradient id="dis"><stop offset="0.8" stopColor="#7a5236" /><stop offset="1" stopColor="#c99a6a" /></radialGradient>
        </defs>
        <g opacity={a}>
          <circle cx={cx} cy={cy} r={R} fill="url(#dis)" />
          <circle cx={cx} cy={cy} r={R * oran} fill="url(#ic)" opacity={b} stroke="#c9a8ff" strokeWidth={2} strokeDasharray="6 6" />
          <circle cx={cx} cy={cy} r={R - 0.0018 * R * 0 - 1.5} fill="none" stroke="#9be38f" strokeWidth={1.5} />
        </g>
      </svg>
      <div style={{ position: "absolute", left: cx + R + 60, top: 230, width: 780, opacity: a }}>
        <div style={{ fontFamily: BASLIK, fontSize: 26, color: "#9be38f" }}>━ {t(dil, "Galileo's whole descent: 132 km — thinner than this line (0.2% of the radius)", "Galileo'nun bütün inişi: 132 km — bu çizgiden ince (yarıçapın %0,2'si)")}</div>
        <div style={{ opacity: b, marginTop: 30 }}>
          <div style={{ fontFamily: BASLIK, fontSize: 26, color: "#c9a8ff" }}>{t(dil, "Metallic hydrogen: deeper than", "Metalik hidrojen: şundan derinde")}</div>
          <div style={{ fontFamily: MONO, fontSize: 60, fontWeight: 600, color: tema.metin }}>&gt; {sayi(10000, dil)} km</div>
          <SinifRozeti sinif="LITERATUR" dil={dil} tema={tema} />
          <div style={{ fontFamily: BASLIK, fontSize: 20, color: tema.ikincil, marginTop: 10 }}>{t(dil, "inner structure not drawn: no model here", "iç yapı çizilmedi: burada model yok")}</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 70, textAlign: "center", opacity: slogan ? sonG : 0 }}>
        <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{t(dil, "We don't guess. We compute.", "Tahmin etmiyoruz. Hesaplıyoruz.")}</div>
      </div>
    </AbsoluteFill>
  );
};

export const KapanisSahnesi: React.FC<SahneProps> = (p) => <KesitTemel {...p} />;
export const IcSahnesi: React.FC<SahneProps> = (p) => <KesitTemel {...p} slogan={false} />;

export const SAHNE_U3: Record<string, React.FC<SahneProps>> = {
  kanca: KancaSahnesi, kurallar: KurallarSahnesi, dusus: DususSahnesi, giris: GirisSahnesi,
  enerji: EnerjiSahnesi, galileo: GalileoSahnesi, derin: DerinSahnesi, kapanis: KapanisSahnesi,
};
