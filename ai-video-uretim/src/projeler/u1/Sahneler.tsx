import { ThreeCanvas } from "@remotion/three";
import { useMemo } from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { useSolma } from "../../kit/efekt";
import { UfukSahnesi } from "../../kit/gokyuzu/UfukSahnesi";
import { KURE_RENK, StilizeKure } from "../../kit/harita/StilizeKure";
import { OlcuCizgisi, OlcumEtiketi, Sayac, SinifRozeti } from "../../kit/hud";
import { Kamera, ekranKonumu, kameraYolu, V3 } from "../../kit/kamera";
import { BASLIK, MONO } from "../../kit/stil";
import { Ay } from "../../kit/uzay/Ay";
import { Dunya } from "../../kit/uzay/Dunya";
import { AY_DOKU, DUNYA_DOKU, useDokularHazir } from "../../kit/uzay/dokular";
import { Yildizlar } from "../../kit/uzay/Yildizlar";
import { M, MESAFE_SIMDI, MESAFE_YENI, METIN, R_KM, SahneProps, sayi } from "./ortak";

const kis = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const yum = Easing.bezier(0.45, 0, 0.2, 1);

const Uzay: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { width, height } = useVideoConfig();
  const hazir = useDokularHazir([DUNYA_DOKU, AY_DOKU]);
  if (!hazir) return null;
  return (
    <ThreeCanvas width={width} height={height}>
      {children}
    </ThreeCanvas>
  );
};

/* ---------- 1. KANCA: yer seviyesi, dev Ay yükseliyor ---------- */
export const KancaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const dk = height > width; // dikey (Shorts) tuval
  const dy = dk ? 420 : 0;
  const o = useSolma(sure, 18, 8);
  const ayY = interpolate(f, [0, sure], [1000 + dy, 470 + (dk ? 350 : 0)], { ...kis, easing: Easing.bezier(0.2, 0.1, 0.3, 1) });
  const ayX = dk ? interpolate(f, [0, sure], [width / 2 - 90, width / 2 - 60], kis) : interpolate(f, [0, sure], [1020, 1110], kis);
  const yakin = interpolate(f, [0, sure], [1, 1.07], kis);
  const kars = interpolate(f, [sure * 0.45, sure * 0.55], [0, 1], kis);
  const T = METIN[dil];
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <AbsoluteFill style={{ scale: String(yakin) }}>
        <UfukSahnesi ayX={ayX} ayY={ayY} ayCap={360} dy={dy} alacakaranlik={interpolate(f, [0, sure], [0.85, 0.35], kis)} karsilastirma={kars} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: Math.min(width - 330, ayX + 360 * 1.25 * yakin - 150), top: ayY - 36 + 120, width: 300, textAlign: "center", opacity: kars, fontFamily: BASLIK, fontSize: 28, color: "#e6ecf5" }}>
        {T.bugunkuAy}
      </div>
      <div style={{ position: "absolute", right: dk ? 70 : 120, top: dk ? 1080 : 100, opacity: interpolate(f, [sure * 0.6, sure * 0.7], [0, 1], kis), textAlign: "right" }}>
        <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{T.alan}</div>
        <div style={{ fontFamily: MONO, fontSize: 84, fontWeight: 600, color: tema.metin }}>×{M.gorunur_alan_kat.deger}</div>
        <SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} />
      </div>
      <div style={{ position: "absolute", left: dk ? 70 : 120, top: dk ? 560 : 100, fontFamily: MONO, fontSize: 22, letterSpacing: 2, color: tema.ikincil, opacity: kars }}>
        <SinifRozeti sinif="GORSEL" dil={dil} tema={tema} /> <span style={{ marginLeft: 10 }}>{T.telefoto}</span>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 2. ÖLÇEK: Dünya'nın omzu üzerinden gerçek ölçekte Ay ---------- */
export const OlcekSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const o = useSolma(sure, 10, 10);
  const T = METIN[dil];
  const yaklas = interpolate(f, [sure * 0.45, sure * 0.85], [0, 1], { ...kis, easing: yum });
  const mesafe = MESAFE_SIMDI + (MESAFE_YENI - MESAFE_SIMDI) * yaklas;
  const ay: V3 = [0, 0, -mesafe];
  const gunes: V3 = [1, 0.25, -0.35];
  const kam = kameraYolu(f, [
    { kare: 0, konum: [2.2, 0.9, 1.6], hedef: [0, 0, 0], fov: 40 },
    { kare: sure * 0.3, konum: [1.3, 0.55, 1.45], hedef: [0, 0.05, -40], fov: 16 },
    { kare: sure, konum: [1.22, 0.5, 1.35], hedef: [0, 0.05, -30], fov: 16 },
  ], 0.004);
  const aE = ekranKonumu(ay, kam, width, height);
  const gorunur = interpolate(f, [sure * 0.28, sure * 0.36], [0, 1], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera {...kam} />
        <Yildizlar />
        <Dunya gunesYon={gunes} ayKonum={ay} donus={2.4 + f * 0.0015} />
        <Ay konum={ay} gunesYon={gunes} />
      </Uzay>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, opacity: gorunur }}>
        <circle cx={aE.x} cy={aE.y} r={46 + 22 * yaklas} fill="none" stroke={tema.sinif.OLCUM} strokeWidth={2} />
        <line x1={aE.x + 50 + 22 * yaklas} y1={aE.y} x2={aE.x + 150} y2={aE.y} stroke={tema.cizgi} strokeWidth={2} />
      </svg>
      <div style={{ position: "absolute", left: aE.x + 165, top: aE.y - 52, opacity: gorunur }}>
        <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{T.mesafe}</div>
        <div style={{ fontFamily: MONO, fontSize: 60, fontWeight: 600, color: tema.metin }}>
          <Sayac bas={M.mesafe_km.simdi} son={M.mesafe_km.yeni} kareBas={sure * 0.45} kareSon={sure * 0.85} dil={dil} birim=" km" />
        </div>
        <div style={{ marginTop: 8 }}><SinifRozeti sinif={yaklas > 0.02 ? "GORSEL" : "OLCUM"} dil={dil} tema={tema} /></div>
      </div>
      <div style={{ position: "absolute", right: 120, top: 100, fontFamily: MONO, fontSize: 22, color: tema.ikincil, opacity: gorunur }}>{T.olcek}</div>
    </AbsoluteFill>
  );
};

/* ---------- 3. GELGİT ---------- */
const kabarmaFrag = /* glsl */ `
varying vec3 vN; varying vec3 vP; uniform float guc;
void main(){ vec3 v = normalize(cameraPosition - vP); float f = pow(1.0 - abs(dot(normalize(vN), v)), 2.0);
  gl_FragColor = vec4(vec3(0.37,0.83,1.0) * (0.25 + 0.9*f) * guc, (0.12 + 0.55*f) * guc); }`;
const kabarmaVert = /* glsl */ `varying vec3 vN; varying vec3 vP;
void main(){ vec4 wp = modelMatrix*vec4(position,1.0); vP = wp.xyz; vN = normalize(mat3(modelMatrix)*normal); gl_Position = projectionMatrix*viewMatrix*wp; }`;

const Kabarma: React.FC<{ kat: number; yon: number; guc?: number }> = ({ kat, yon, guc = 1 }) => {
  const u = useMemo(() => ({ guc: { value: guc } }), [guc]);
  u.guc.value = guc;
  return (
    <mesh rotation={[0, -yon, 0]} scale={[1.02 + 0.018 * kat, 1.02 - 0.009 * kat, 1.02 - 0.009 * kat]}>
      <sphereGeometry args={[1, 96, 96]} />
      <shaderMaterial vertexShader={kabarmaVert} fragmentShader={kabarmaFrag} uniforms={u} transparent depthWrite={false} blending={THREE.AdditiveBlending} />
    </mesh>
  );
};

export const GelgitSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const o = useSolma(sure, 10, 10);
  const T = METIN[dil];
  const kat = interpolate(f, [sure * 0.12, sure * 0.4], [1, 8], { ...kis, easing: yum });
  const ay: V3 = [MESAFE_YENI, 0, 0];
  const gunes: V3 = [0.6, 0.25, 1];
  const kam = kameraYolu(f, [
    { kare: 0, konum: [0.6, 1.2, 3.6], hedef: [0.2, 0, 0], fov: 38 },
    { kare: sure, konum: [-0.9, 0.9, 3.4], hedef: [0.25, 0, 0], fov: 34 },
  ], 0.015);
  const uc = ekranKonumu([1.02 + 0.018 * kat, 0, 0], kam, width, height);
  // Abartma oranı: ekrandaki şişkinlik yüksekliği / gerçek denge gelgiti tepe yüksekliği (aralığın ~2/3'ü)
  const ekranKm = 0.018 * 8 * R_KM * 1000;
  const gercekM = (M.teorik_gelgit_m.yeni.deger * 2) / 3;
  const oran = ekranKm / gercekM;
  const yuvarla = Math.round(oran / Math.pow(10, Math.floor(Math.log10(oran)))) * Math.pow(10, Math.floor(Math.log10(oran)));
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera {...kam} />
        <Yildizlar />
        <Dunya gunesYon={gunes} ayKonum={ay} donus={2.0 + f * 0.004} />
        <Kabarma kat={kat} yon={0} />
      </Uzay>
      <div style={{ position: "absolute", right: 110, top: "47%", fontFamily: MONO, fontSize: 30, color: tema.ikincil }}>
        Moon → <span style={{ color: tema.metin }}>{sayi(192200, dil)} km</span>
      </div>
      <OlcumEtiketi x={uc.x} y={uc.y} dx={170} dy={-200} baslik={T.gelgitCekim} sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.15)}
        deger={<span>×<Sayac bas={1} son={M.gelgit_kuvveti_kat.deger} kareBas={sure * 0.12} kareSon={sure * 0.4} ondalik={1} dil={dil} /></span>} />
      <div style={{ position: "absolute", left: 120, top: 110, opacity: interpolate(f, [sure * 0.42, sure * 0.5], [0, 1], kis) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{T.teorikGelgit}</div>
        <div style={{ fontFamily: MONO, fontSize: 64, fontWeight: 600, color: tema.metin }}>
          {sayi(M.teorik_gelgit_m.simdi.deger, dil, 2)} → <Sayac bas={M.teorik_gelgit_m.simdi.deger} son={M.teorik_gelgit_m.yeni.deger} kareBas={sure * 0.45} kareSon={sure * 0.6} ondalik={2} dil={dil} /> m
        </div>
        <SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} />
      </div>
      <div style={{ position: "absolute", left: 120, top: 330, opacity: interpolate(f, [sure * 0.68, sure * 0.76], [0, 1], kis), display: "flex", gap: 16, alignItems: "center" }}>
        <span style={{ fontFamily: MONO, fontSize: 30, color: tema.sinif.OLCEKLEME, border: `1.5px dashed ${tema.sinif.OLCEKLEME}`, padding: "4px 12px", borderRadius: 4, background: "rgba(5,7,12,0.75)" }}>✕ {T.kiyi}</span>
      </div>
      <div style={{ position: "absolute", right: 120, bottom: 230, fontFamily: MONO, fontSize: 22, color: tema.ikincil, opacity: interpolate(f, [sure * 0.2, sure * 0.3], [0, 1], kis) }}>
        <SinifRozeti sinif="GORSEL" dil={dil} tema={tema} boy={18} /> <span style={{ marginLeft: 8 }}>{T.abarti(sayi(yuvarla, dil))}</span>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 4. YÖRÜNGE (N-cisim simülasyonu) ---------- */
const Tup: React.FC<{ noktalar: V3[]; renk: string; yaricap?: number; opaklik?: number }> = ({ noktalar, renk, yaricap = 0.35, opaklik = 1 }) => {
  const geo = useMemo(() => {
    if (noktalar.length < 2) return null;
    const egri = new THREE.CatmullRomCurve3(noktalar.map((p) => new THREE.Vector3(...p)));
    return new THREE.TubeGeometry(egri, Math.max(8, noktalar.length * 2), yaricap, 8, false);
  }, [noktalar, yaricap]);
  if (!geo) return null;
  return (
    <mesh geometry={geo}>
      <meshBasicMaterial color={renk} transparent opacity={opaklik} />
    </mesh>
  );
};

const EvreSimge: React.FC<{ evre: number; boy: number; renk: string }> = ({ evre, boy, renk }) => {
  // evre: 0 = yeni ay, 0.5 = dolunay (Güneş–Dünya–Ay açısından)
  const r = boy / 2;
  const k = Math.cos(evre * 2 * Math.PI); // +1 yeni ay, -1 dolunay
  const buyuyen = evre < 0.5;
  const rx = Math.abs(k) * r;
  const aydinlik = `M ${r} 0 A ${r} ${r} 0 0 ${buyuyen ? 1 : 0} ${r} ${boy} A ${rx} ${r} 0 0 ${(k > 0) === buyuyen ? 0 : 1} ${r} 0 Z`;
  return (
    <svg width={boy} height={boy}>
      <circle cx={r} cy={r} r={r} fill="#1a2233" />
      <path d={aydinlik} fill={renk} />
      <circle cx={r} cy={r} r={r - 1} fill="none" stroke="rgba(255,255,255,0.35)" />
    </svg>
  );
};

export const YorungeSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const o = useSolma(sure, 10, 10);
  const T = METIN[dil];
  const yeniYol = M.nbody_yeni.yol_gun_x_y_dunyaR as number[][];
  const eskiYol = M.nbody_simdi.yol_gun_x_y_dunyaR as number[][];
  const gunSon = 30;
  const gun = interpolate(f, [sure * 0.08, sure * 0.92], [0, gunSon], kis);
  const konumAt = (yol: number[][], g: number): V3 => {
    const i = Math.min(yol.length - 1, Math.max(0, yol.findIndex((p) => p[0] >= g)));
    return [yol[i][1], 0, -yol[i][2]];
  };
  const adim = Math.floor(gun * 8);
  const yeniCizilen = useMemo(() => yeniYol.filter((p) => p[0] <= adim / 8).map((p) => [p[1], 0, -p[2]] as V3), [adim, yeniYol]);
  const eskiCizilen = useMemo(() => eskiYol.filter((p) => p[0] <= adim / 8).map((p) => [p[1], 0, -p[2]] as V3), [adim, eskiYol]);
  const eskiTam = useMemo(() => eskiYol.filter((p) => p[0] <= 27.4).map((p) => [p[1], 0, -p[2]] as V3), [eskiYol]);
  const yeniAy = konumAt(yeniYol, gun);
  const eskiAy = konumAt(eskiYol, gun);
  const gunesYonu = new THREE.Vector3(0, 0, 1); // ekranda "aşağı" yön Güneş'e bakar
  const gunes: V3 = [0, 0.15, 1];
  const evreHesap = (p: V3) => {
    const v = new THREE.Vector3(...p).normalize();
    const aci = Math.atan2(v.clone().cross(gunesYonu).y, v.dot(gunesYonu));
    return ((aci / (2 * Math.PI)) + 1) % 1; // 0 = Ay Güneş yönünde (yeni ay)
  };
  const kam = kameraYolu(f, [
    { kare: 0, konum: [0, 92, 92], hedef: [0, 0, 4], fov: 50 },
    { kare: sure, konum: [-14, 86, 98], hedef: [0, 0, 4], fov: 50 },
  ]);
  const yE = ekranKonumu(yeniAy, kam, width, height);
  const eE = ekranKonumu(eskiAy, kam, width, height);
  const dE = ekranKonumu([0, 0, 0], kam, width, height);
  const turSayisi = Math.floor(gun / M.nbody_yeni.donem_ort_gun);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera {...kam} uzak={8000} />
        <Yildizlar />
        <group scale={3}>
          <Dunya gunesYon={gunes} ayKonum={[0, 0, -400]} donus={f * 0.05} />
        </group>
        <Tup noktalar={eskiTam} renk="#8e9bb0" yaricap={0.12} opaklik={0.35} />
        <Tup noktalar={eskiCizilen} renk="#c9d2e0" yaricap={0.3} opaklik={0.8} />
        <Tup noktalar={yeniCizilen.slice(-150)} renk="#5fd4ff" yaricap={0.38} opaklik={0.95} />
        <Ay konum={yeniAy} gunesYon={gunes} yaricap={0.2727 * 4} />
        <Ay konum={eskiAy} gunesYon={gunes} yaricap={0.2727 * 4} pozlama={1.4} renkCarp={[0.75, 0.75, 0.8]} />
      </Uzay>
      <div style={{ position: "absolute", left: yE.x + 40, top: yE.y - 18, fontFamily: MONO, fontSize: 26, color: tema.sinif.SAYISAL, textShadow: "0 2px 8px #000" }}>{T.yeniYorunge}</div>
      <div style={{ position: "absolute", left: eE.x + 40, top: eE.y + 22, fontFamily: MONO, fontSize: 26, color: tema.ikincil, textShadow: "0 2px 8px #000" }}>{T.eskiYorunge}</div>
      <div style={{ position: "absolute", left: dE.x - 120, top: dE.y + 70, width: 240, textAlign: "center", fontFamily: MONO, fontSize: 22, color: tema.ikincil }}>{dil === "tr" ? "Dünya" : "Earth"}</div>
      <div style={{ position: "absolute", left: 120, top: 100 }}>
        <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{T.gun}</div>
        <div style={{ fontFamily: MONO, fontSize: 96, fontWeight: 600, color: tema.metin, fontVariantNumeric: "tabular-nums" }}>{sayi(gun, dil, 1)}</div>
        <div style={{ display: "flex", gap: 24, marginTop: 14, alignItems: "center" }}>
          <div style={{ textAlign: "center" }}><EvreSimge evre={evreHesap(yeniAy)} boy={64} renk="#e8f6ff" /><div style={{ fontFamily: MONO, fontSize: 20, color: tema.sinif.SAYISAL }}>{turSayisi}× ⟳</div></div>
          <div style={{ textAlign: "center", opacity: 0.7 }}><EvreSimge evre={evreHesap(eskiAy)} boy={48} renk="#c9d2e0" /><div style={{ fontFamily: MONO, fontSize: 18, color: tema.ikincil }}>{dil === "tr" ? "bugün" : "today"}</div></div>
        </div>
      </div>
      <div style={{ position: "absolute", right: 120, top: 100, textAlign: "right", opacity: interpolate(f, [sure * 0.55, sure * 0.65], [0, 1], kis) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{T.ay}</div>
        <div style={{ fontFamily: MONO, fontSize: 72, fontWeight: 600, color: tema.metin }}>{sayi(M.sinodik_ay_gun.yeni.deger, dil, 1)}{T.gunBirim}</div>
        <SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} />
      </div>
      <div style={{ position: "absolute", right: 120, bottom: 230, fontFamily: MONO, fontSize: 22, color: tema.ikincil }}>
        <SinifRozeti sinif="SAYISAL" dil={dil} tema={tema} boy={18} /> <span style={{ marginLeft: 8, marginRight: 16 }}>{dil === "tr" ? "yörüngeler" : "orbits"}</span>
        <SinifRozeti sinif="GORSEL" dil={dil} tema={tema} boy={18} /> <span style={{ marginLeft: 8 }}>{dil === "tr" ? "Dünya 3×, Ay 4× büyütüldü" : "Earth 3×, Moon 4× enlarged"}</span>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 5. TUTULMA ---------- */
const TamTutulmaGok: React.FC<{ t: number }> = ({ t }) => {
  const { width, height } = useVideoConfig();
  const dy = height - 1080; // dikey tuvalde yer ve Güneş aşağı kayar
  const cx = width / 2, cy = 470 + (height > width ? 400 : 0), r = 190;
  const sx = width / 1920;
  const isinlar = useMemo(() => Array.from({ length: 90 }, (_, i) => ({ a: (i / 90) * Math.PI * 2 + Math.sin(i * 12.9898) * 0.05, L: 0.35 + 0.65 * Math.abs(Math.sin(i * 78.233)) })), []);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(to bottom, #050912 0%, #0b1428 60%, #3a2a2a 86%, #7a4a2a 92%, #0a0a0a 93%)" }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id="korona" cx="50%" cy="50%" r="50%">
            <stop offset="0.38" stopColor="rgba(255,255,255,0.95)" />
            <stop offset="0.5" stopColor="rgba(225,235,255,0.45)" />
            <stop offset="1" stopColor="rgba(200,215,255,0)" />
          </radialGradient>
        </defs>
        <circle cx={cx} cy={cy} r={r * 2.6} fill="url(#korona)" opacity={0.85 * t} />
        {isinlar.map((s, i) => (
          <line key={i} x1={cx + Math.cos(s.a) * r} y1={cy + Math.sin(s.a) * r} x2={cx + Math.cos(s.a) * r * (1.4 + 1.6 * s.L)} y2={cy + Math.sin(s.a) * r * (1.4 + 1.6 * s.L)}
            stroke="rgba(235,240,255,0.18)" strokeWidth={2 + 3 * s.L} opacity={t} />
        ))}
        <circle cx={cx} cy={cy} r={r} fill="#020203" />
        <circle cx={cx - 520 * sx} cy={260 + dy / 3} r={3} fill="#fff" opacity={t} />
        <circle cx={cx + 610 * sx} cy={330 + dy / 3} r={2.4} fill="#ffe8c0" opacity={t} />
        <path d={`M0,${1010 + dy} ` + [[180, 985], [360, 1000], [520, 975], [700, 995], [880, 970], [1100, 992], [1300, 978], [1500, 996], [1700, 980], [1920, 995]].map(([x, y]) => `L${x * sx},${y + dy}`).join(" ") + ` L${width},${height} L0,${height} Z`} fill="#000" />
      </svg>
    </AbsoluteFill>
  );
};

export const TutulmaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema, stil }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const o = useSolma(sure, 8, 10);
  const T = METIN[dil];
  const gecis = sure * 0.66;
  // Ay, Güneş–Dünya hattını yavaşça geçer → gölge Dünya üzerinde kayar
  const kayma = interpolate(f, [0, gecis], [-0.62, 0.18], kis);
  const gunes: V3 = [1, 0, 0];
  const ay: V3 = [MESAFE_YENI, 0.22, kayma];
  // gölge merkezi ≈ Dünya yüzeyinde, Ay'ın Güneş yönündeki izdüşümü
  const gm = new THREE.Vector3(0, ay[1], ay[2]);
  const gy = Math.sqrt(Math.max(0, 1 - gm.lengthSq()));
  const merkez: V3 = [gy, gm.y, gm.z];
  const yariAci = M.tam_tutulma.genislik_km_yeni.deger / 2 / R_KM;
  const tegetY = new THREE.Vector3(0, 1, 0);
  const kenar = (s: number): V3 => {
    const p = new THREE.Vector3(...merkez).applyAxisAngle(new THREE.Vector3(0, 0, 1), s * yariAci);
    return [p.x, p.y, p.z];
  };
  void tegetY;
  const dk = height > width;
  const kam0 = kameraYolu(f, [
    { kare: 0, konum: [5.2, 0.8, 1.6], hedef: [0.4, 0, 0], fov: 34 },
    { kare: gecis, konum: [4.2, 0.5, 0.9], hedef: [0.6, 0.0, 0.1], fov: 30 },
  ], 0.01);
  // dikey tuvalde dünya genişliğe sığsın: dikey görüş açısı büyütülür
  const kam = dk ? { ...kam0, fov: (2 * Math.atan(Math.tan((kam0.fov * Math.PI) / 360) * 1.65) * 180) / Math.PI } : kam0;
  const a = ekranKonumu(kenar(-1), kam, width, height);
  const b = ekranKonumu(kenar(1), kam, width, height);
  const bugunR = (270 / 2 / R_KM) / yariAci; // bugünkü en fazla gölgenin göreli boyu
  const c = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
  const ikinci = interpolate(f, [gecis - 6, gecis + 6], [0, 1], kis);
  // stilize versiyon: gölge merkezini enlem-boylama çevir
  const lon = (Math.atan2(merkez[2], merkez[0]) * 180) / Math.PI;
  const lat = (Math.asin(merkez[1]) * 180) / Math.PI;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <AbsoluteFill style={{ opacity: 1 - ikinci }}>
        {stil === "gercekci" ? (
          <Uzay>
            <Kamera {...kam} />
            <Yildizlar />
            <Dunya gunesYon={gunes} ayKonum={ay} donus={-1.2 + f * 0.002} egiklik={0} />
            <Ay konum={ay} gunesYon={gunes} />
          </Uzay>
        ) : (
          <StilizeKure cx={960} cy={560} r={400} donus={[lon - 25, lat + 10]} gunesAlt={[0, 0]} renk={KURE_RENK.stilize}
            golge={{ merkez: [lon, lat], yaricapDerece: (yariAci * 180) / Math.PI, yariGolgeDerece: 18 }} />
        )}
        {f > sure * 0.2 && stil === "gercekci" && (
          <>
            <OlcuCizgisi a={{ x: a.x, y: a.y + 0 }} b={{ x: b.x, y: b.y }} tema={tema} giris={Math.round(sure * 0.22)}
              etiket={<Sayac bas={0} son={M.tam_tutulma.genislik_km_yeni.deger} kareBas={sure * 0.22} kareSon={sure * 0.34} dil={dil} birim=" km" />} />
            <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, opacity: interpolate(f, [sure * 0.36, sure * 0.42], [0, 1], kis) }}>
              <circle cx={c.x} cy={c.y} r={Math.max(3, (Math.hypot(b.x - a.x, b.y - a.y) / 2) * bugunR)} fill="none" stroke={tema.sinif.OLCEKLEME} strokeWidth={2.5} strokeDasharray="5 5" />
            </svg>
          </>
        )}
        <div style={{ position: "absolute", left: dk ? 70 : 120, top: dk ? 1140 : 100 }}>
          <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{T.golge}</div>
          <div style={{ fontFamily: MONO, fontSize: 30, color: tema.sinif.OLCEKLEME, marginTop: 6, opacity: interpolate(f, [sure * 0.36, sure * 0.42], [0, 1], kis) }}>◌ {T.bugunGolge}</div>
          <div style={{ marginTop: 12 }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /></div>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: ikinci }}>
        <TamTutulmaGok t={interpolate(f, [gecis, gecis + 30], [0, 1], kis)} />
        <div style={{ position: "absolute", right: dk ? 70 : 120, top: dk ? 560 : 110, textAlign: "right" }}>
          <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{T.tamlik}</div>
          <div style={{ fontFamily: MONO, fontSize: 84, fontWeight: 600, color: tema.metin }}>{sayi(Math.round(M.tam_tutulma.sure_dk_yeni.deger), dil)}{T.dk}</div>
          <div style={{ fontFamily: MONO, fontSize: 24, color: tema.ikincil, margin: "4px 0 10px" }}>±25%</div>
          <SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------- 6. FREN (gelgit sürtünmesi) ---------- */
export const FrenSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const o = useSolma(sure, 10, 10);
  const T = METIN[dil];
  const gunes: V3 = [0.5, 0.3, 1];
  const kam = kameraYolu(f, [
    { kare: 0, konum: [0.2, 3.6, 2.6], hedef: [0, 0, 0], fov: 40 },
    { kare: sure, konum: [-1.0, 3.2, 3.0], hedef: [0, 0, 0], fov: 38 },
  ], 0.01);
  const onde = 0.5; // görsel: şişkinlik Ay'ın önünde (gerçekte ~3°; burada abartılı)
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera {...kam} />
        <Yildizlar />
        <Dunya gunesYon={gunes} ayKonum={[-300, 0, 0]} donus={f * 0.12} egiklik={0} />
        <Kabarma kat={8} yon={onde} guc={0.9} />
      </Uzay>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <marker id="ok" markerWidth="12" markerHeight="12" refX="6" refY="6" orient="auto">
            <path d="M0,0 L12,6 L0,12 Z" fill={tema.sinif.OLCEKLEME} />
          </marker>
        </defs>
        <path d="M 1290 300 A 420 420 0 0 1 1360 760" fill="none" stroke={tema.sinif.OLCEKLEME} strokeWidth={4} markerEnd="url(#ok)"
          strokeDasharray="1200" strokeDashoffset={interpolate(f, [sure * 0.1, sure * 0.35], [1200, 0], kis)} />
      </svg>
      <div style={{ position: "absolute", left: 120, top: 100 }}>
        <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{T.surtunme}</div>
        <div style={{ fontFamily: MONO, fontSize: 84, fontWeight: 600, color: tema.metin }}>≈ ×{M.gelgit_torku_kat.deger}</div>
        <SinifRozeti sinif="OLCEKLEME" dil={dil} tema={tema} />
      </div>
      <div style={{ position: "absolute", right: 120, top: 100, textAlign: "right", opacity: interpolate(f, [sure * 0.5, sure * 0.6], [0, 1], kis) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{T.uzaklasma}</div>
        <div style={{ fontFamily: MONO, fontSize: 72, fontWeight: 600, color: tema.metin }}>≈ {sayi(M.ay_uzaklasma_m_yil.deger, dil, 1)}{T.yil}</div>
        <div style={{ fontFamily: MONO, fontSize: 24, color: tema.ikincil, margin: "4px 0 10px" }}>{dil === "tr" ? "bugün 3,8 cm / yıl" : "today 3.8 cm / yr"}</div>
        <SinifRozeti sinif="OLCEKLEME" dil={dil} tema={tema} />
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 7. KAPANIŞ ---------- */
export const KapanisSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const o = useSolma(sure, 10, 14);
  const T = METIN[dil];
  const gunes: V3 = [0.4, 0.2, 1];
  const ay: V3 = [MESAFE_YENI * Math.cos(-0.5), 0, MESAFE_YENI * Math.sin(-0.5)];
  const kam = kameraYolu(f, [
    { kare: 0, konum: [-3.5, 1.2, 6.5], hedef: [-2.6, 0, 0], fov: 40 },
    { kare: sure, konum: [-5.5, 2.2, 11], hedef: [-4.2, 0, 0], fov: 40 },
  ]);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera {...kam} />
        <Yildizlar />
        <Dunya gunesYon={gunes} ayKonum={ay} donus={1.4 + f * 0.003} />
        <Ay konum={ay} gunesYon={gunes} />
      </Uzay>
      <AbsoluteFill style={{ background: "linear-gradient(to right, rgba(5,7,12,0.85) 0%, rgba(5,7,12,0.4) 45%, rgba(0,0,0,0) 70%)" }} />
      <div style={{ position: "absolute", left: 120, top: 300, opacity: interpolate(f, [8, 24], [0, 1], kis) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 84, fontWeight: 700, color: tema.metin, lineHeight: 1.05, maxWidth: 900 }}>{T.slogan}</div>
        <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil, marginTop: 30, maxWidth: 820 }}>{T.lejant}</div>
        <div style={{ display: "flex", gap: 14, marginTop: 22, flexWrap: "wrap", maxWidth: 900 }}>
          {(["OLCUM", "ANALITIK", "SAYISAL", "OLCEKLEME", "GORSEL"] as const).map((s) => (
            <SinifRozeti key={s} sinif={s} dil={dil} tema={tema} />
          ))}
        </div>
        <div style={{ fontFamily: MONO, fontSize: 20, color: tema.ikincil, marginTop: 36, maxWidth: 900, lineHeight: 1.5 }}>{T.kaynak}</div>
      </div>
    </AbsoluteFill>
  );
};
