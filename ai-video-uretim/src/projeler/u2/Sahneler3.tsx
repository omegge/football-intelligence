import { useContext } from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { useSolma } from "../../kit/efekt";
import { HalkaGokyuzu } from "../../kit/gokyuzu/HalkaGokyuzu";
import { SinifRozeti } from "../../kit/hud";
import { Kamera, kameraYolu, V3 } from "../../kit/kamera";
import { BASLIK, MONO, Sinif, Tema } from "../../kit/stil";
import { Dunya } from "../../kit/uzay/Dunya";
import { Yildizlar } from "../../kit/uzay/Yildizlar";
import testler from "../../../hesap/referans/u2_model_testleri.json";
import { BANTLAR, EGIM, M, R_KM, sayi, SahneProps, sehir, Sehir } from "./ortak";
import { DIS, E, Etiket, Gok, GolgeSahnesi, HalkaSahnesi, IC, kelimeKaresi, KancaSahnesi, kis, Uzay, ZamanBaglam } from "./Sahneler";

/**
 * U2 tam video sahneleri. Her sayı src/veri/u2_modeller.json'dan okunur (hesap/u2_modeller.py); elle yazılmış sayı yok,
 * yalnızca ISS yüksekliği (415 km, ölçüm) ve Satürn yarıçapı (NASA) sabit.
 */
const t = (dil: string, en: string, tr: string) => (dil === "tr" ? tr : en);
const yuzde = (x: number, dil: string) => (dil === "tr" ? `%${Math.round(x * 100)}` : `${Math.round(x * 100)}%`);
const BANT_RENK: Record<string, string> = { C: "#8fa3bd", B: "#f2e6cf", Cassini: "#3a4250", A: "#d9cdb4" };
const giris = (f: number, a: number, s = 10) => interpolate(f, [a, a + s], [0, 1], kis);

const Baslik: React.FC<{ metin: string; alt?: string; tema: Tema; f: number }> = ({ metin, alt, tema, f }) => (
  <div style={{ position: "absolute", left: 110, top: 90, opacity: giris(f, 4) }}>
    <div style={{ fontFamily: BASLIK, fontSize: 46, fontWeight: 600, color: tema.metin, maxWidth: 900 }}>{metin}</div>
    {alt && <div style={{ fontFamily: BASLIK, fontSize: 26, color: tema.ikincil, marginTop: 8, maxWidth: 900 }}>{alt}</div>}
  </div>
);

/* Halka (yukarıdan, ellips) SVG: bant renkleri optik derinliğe göre */
const HalkaSvg: React.FC<{ cx: number; cy: number; olcek: number; basiklik?: number; op?: number }> = ({ cx, cy, olcek, basiklik = 0.32, op = 1 }) => (
  <g opacity={op}>
    {BANTLAR.map((b, i) => {
      const r = ((b.ic + b.dis) / 2) * olcek, w = (b.dis - b.ic) * olcek;
      return <ellipse key={i} cx={cx} cy={cy} rx={r} ry={r * basiklik} fill="none" stroke={BANT_RENK[M.halka_profili[i].ad]} strokeWidth={Math.max(1, w * basiklik * 1.6)} opacity={Math.min(1, 0.25 + b.tau)} />;
    })}
  </g>
);

/* 2. KURALLAR — Satürn'ün halkaları Dünya'ya ölçeklenir + etiket sistemi */
export const OlcekSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10);
  const oran = 60268 / R_KM;
  const k = interpolate(f, [sure * 0.12, sure * 0.38], [0, 1], kis);
  const RS = 150; // Satürn piksel yarıçapı
  const etiketGor = interpolate(f, [sure * 0.62, sure * 0.68], [0, 1], kis);
  const siniflar: [Sinif, string, string][] = [
    ["ANALITIK", "straight from geometry or physics", "doğrudan geometri ya da fizikten"],
    ["SAYISAL", "stepped through numerically", "adım adım sayısal hesap"],
    ["OLCEKLEME", "depends on a named assumption", "adı konmuş bir varsayıma bağlı"],
    ["GORSEL", "for your eyes, not a measurement", "görsel amaçlı, ölçüm değil"],
  ];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, opacity: 1 - 0.75 * etiketGor }}>
        <defs>
          <radialGradient id="sat" cx="40%" cy="35%"><stop offset="0%" stopColor="#f1dcae" /><stop offset="100%" stopColor="#9c7d4c" /></radialGradient>
          <radialGradient id="dun" cx="40%" cy="35%"><stop offset="0%" stopColor="#7fb3ff" /><stop offset="100%" stopColor="#1a4a9a" /></radialGradient>
        </defs>
        {/* Satürn ve halkaları */}
        <clipPath id="onYari"><rect x={0} y={600} width={1920} height={480} /></clipPath>
        <HalkaSvg cx={560} cy={600} olcek={RS} />
        <circle cx={560} cy={600} r={RS} fill="url(#sat)" />
        <g clipPath="url(#onYari)"><HalkaSvg cx={560} cy={600} olcek={RS} /></g>
        <text x={560} y={880} textAnchor="middle" fill={tema.ikincil} fontFamily="Space Grotesk" fontSize={30}>{t(dil, "Saturn", "Satürn")} · R = {sayi(60268, dil)} km</text>
        {/* ok */}
        <g opacity={k}>
          <text x={960} y={590} textAnchor="middle" fill={tema.sinif.OLCEKLEME} fontFamily="JetBrains Mono" fontSize={44}>÷ {sayi(oran, dil, 2)}</text>
          <line x1={880} y1={620} x2={1040} y2={620} stroke={tema.sinif.OLCEKLEME} strokeWidth={3} />
          <path d="M1040,620 l-16,-9 v18 z" fill={tema.sinif.OLCEKLEME} />
        </g>
        {/* Dünya ve ölçeklenmiş halka: aynı oranlar, aynı piksel ölçeği (Dünya RS/oran) — okunabilsin diye büyütülmüş kopya yanında */}
        <g opacity={k}>
          <HalkaSvg cx={1400} cy={600} olcek={RS} />
          <circle cx={1400} cy={600} r={RS} fill="url(#dun)" />
          <g clipPath="url(#onYari)"><HalkaSvg cx={1400} cy={600} olcek={RS} /></g>
          <text x={1400} y={880} textAnchor="middle" fill={tema.ikincil} fontFamily="Space Grotesk" fontSize={30}>{t(dil, "Earth", "Dünya")} · R = {sayi(R_KM, dil)} km</text>
          <text x={1400} y={925} textAnchor="middle" fill={tema.ikincil} fontFamily="Space Grotesk" fontSize={22}>{t(dil, "enlarged ×", "büyütülmüş ×")}{sayi(oran, dil, 1)} {t(dil, "to compare shapes", "(şekil karşılaştırması)")}</text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: 110, top: 90, opacity: giris(f, 6) * (1 - etiketGor) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 44, fontWeight: 600, color: tema.metin }}>{t(dil, "Saturn's main rings, scaled to Earth", "Satürn'ün ana halkaları, Dünya'ya ölçeklendi")}</div>
        <div style={{ fontFamily: BASLIK, fontSize: 26, color: tema.ikincil, marginTop: 8 }}>{t(dil, "C · B · Cassini Division · A — same proportions, same ice density (NASA)", "C · B · Cassini boşluğu · A — aynı oranlar, aynı buz yoğunluğu (NASA)")}</div>
      </div>
      <div style={{ position: "absolute", left: 260, top: 250, display: "flex", flexDirection: "column", gap: 34, opacity: etiketGor }}>
        <div style={{ fontFamily: BASLIK, fontSize: 40, fontWeight: 600, color: tema.metin, marginBottom: 10 }}>{t(dil, "Every number carries a label", "Her sayının bir etiketi var")}</div>
        {siniflar.map(([s, en, tr], i) => (
          <div key={s} style={{ display: "flex", alignItems: "center", gap: 30, opacity: giris(f, sure * 0.68 + i * sure * 0.06) }}>
            <div style={{ width: 360 }}><SinifRozeti sinif={s} dil={dil} tema={tema} boy={30} /></div>
            <div style={{ fontFamily: BASLIK, fontSize: 34, color: tema.ikincil }}>{t(dil, en, tr)}</div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

/* 2b. DÜZLEM — eğik yörüngeler ekvator düzlemine yerleşir */
export const DuzlemSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10);
  const kam = kameraYolu(f, [
    { kare: 0, konum: [2.0, 3.6, 8.6], hedef: [0, 0, 0], fov: 38 },
    { kare: sure, konum: [3.8, 3.2, 6.8], hedef: [0, 0, 0], fov: 38 },
  ], 0.004);
  const yerles = interpolate(f, [sure * 0.12, sure * 0.55], [0, 1], { ...kis, easing: (x) => 1 - Math.pow(1 - x, 3) });
  const halkaGor = interpolate(f, [sure * 0.45, sure * 0.62], [0, 1], kis);
  const yorungeler = [0.55, -0.4, 0.3, -0.6, 0.45];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <Uzay>
        <Kamera {...kam} />
        <Yildizlar />
        <Dunya gunesYon={[0.8, 0.6, 0.5]} ayKonum={[999, 0, 0]} donus={-2 + f * 0.003} egiklik={E} halka={{ bantlar: BANTLAR, gorunur: halkaGor }} />
        <group rotation={[0, 0, E]}>
          {yorungeler.map((egim, i) => {
            const r = IC + ((i + 0.5) / yorungeler.length) * (DIS - IC);
            return (
              <group key={i} rotation={[egim * (1 - yerles), i * 1.1, 0]}>
                <mesh rotation={[-Math.PI / 2, 0, 0]}>
                  <ringGeometry args={[r - 0.012, r + 0.012, 256]} />
                  <meshBasicMaterial color={tema.sinif.OLCEKLEME} transparent opacity={0.85 * (1 - halkaGor * 0.9)} />
                </mesh>
              </group>
            );
          })}
          {/* dönme ekseni */}
          <mesh position={[0, 0, 0]}>
            <cylinderGeometry args={[0.006, 0.006, 3.2, 8]} />
            <meshBasicMaterial color={tema.metin} transparent opacity={0.6} />
          </mesh>
        </group>
      </Uzay>
      <Baslik f={f} tema={tema} metin={t(dil, "Earth's equatorial bulge twists tilted orbits", "Ekvator şişkinliği eğik yörüngeleri burar")} alt={t(dil, "Colliding ice settles into the equatorial plane (illustration)", "Çarpışan buz ekvator düzlemine yerleşir (canlandırma)")} />
      <Etiket ust={t(dil, "Axial tilt — the ring tilts with it", "Eksen eğikliği — halka da o kadar eğik")} deger={`${sayi(EGIM, dil, 2)}°`} sinif="OLCUM" dil={dil} tema={tema} giris={Math.round(sure * 0.6)} boy={56}
        stil={{ right: 110, bottom: 220, textAlign: "right" }} />
    </AbsoluteFill>
  );
};

/* 3b. YAPI — bantların optik derinliği */
export const YapiSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10);
  const zb = useContext(ZamanBaglam);
  const x0 = 220, x1 = 1700, y0 = 740, yUst = 250, tauMax = 2.6;
  const X = (r: number) => x0 + ((r - IC) / (DIS - IC)) * (x1 - x0);
  const Y = (tau: number) => y0 - (tau / tauMax) * (y0 - yUst);
  const ad = (a: string) => (a === "Cassini" ? t(dil, "Cassini Division", "Cassini boşluğu") : t(dil, `${a} ring`, `${a} halkası`));
  const kokler: Record<string, string[]> = { C: ["c"], B: ["b"], Cassini: ["cassini"], A: ["a"] };
  const vurgu = (a: string, i: number) => {
    const k = kelimeKaresi(zb, a === "C" ? ["c"] : kokler[a], sure);
    return k ?? Math.round(sure * (0.1 + i * 0.18));
  };
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <line x1={x0} y1={y0} x2={x1} y2={y0} stroke={tema.cizgi} strokeWidth={2} />
        <line x1={x0} y1={y0} x2={x0} y2={yUst - 20} stroke={tema.cizgi} strokeWidth={2} />
        {[0, 0.5, 1, 1.5, 2, 2.5].map((v) => (
          <g key={v}><line x1={x0 - 8} y1={Y(v)} x2={x1} y2={Y(v)} stroke="rgba(238,243,250,0.08)" />
            <text x={x0 - 16} y={Y(v) + 8} textAnchor="end" fill={tema.ikincil} fontFamily="JetBrains Mono" fontSize={22}>{sayi(v, dil, 1)}</text></g>
        ))}
        <text x={x0 - 16} y={yUst - 40} textAnchor="start" fill={tema.ikincil} fontFamily="Space Grotesk" fontSize={24}>{t(dil, "Optical depth τ (higher = less light passes)", "Optik derinlik τ (yüksek = daha az ışık geçer)")}</text>
        {M.halka_profili.map((b, i) => {
          const g = interpolate(f, [vurgu(b.ad, i) - 6, vurgu(b.ad, i) + 8], [0, 1], kis);
          const xa = X(b.ic), xb = X(b.dis);
          return (
            <g key={b.ad} opacity={g}>
              <rect x={xa} y={Y(b.tau_yuksek)} width={xb - xa} height={Math.max(3, Y(b.tau_dusuk) - Y(b.tau_yuksek))} fill={BANT_RENK[b.ad]} opacity={0.35} />
              <line x1={xa} y1={Y(b.tau_orta)} x2={xb} y2={Y(b.tau_orta)} stroke={BANT_RENK[b.ad]} strokeWidth={4} />
              <text x={(xa + xb) / 2} y={b.ad === "Cassini" ? Y(0.5) : Y(b.tau_yuksek) - 16} textAnchor="middle" fill={tema.metin} fontFamily="Space Grotesk" fontSize={b.ad === "Cassini" ? 22 : 30} fontWeight={600}>{ad(b.ad)}</text>
              <text x={(xa + xb) / 2} y={y0 + 36} textAnchor="middle" fill={tema.ikincil} fontFamily="JetBrains Mono" fontSize={20}>{b.ad === "Cassini" ? "" : `${sayi(Math.round(Math.exp(-b.tau_orta) * 100), dil)}%`}</text>
            </g>
          );
        })}
        <text x={x0} y={y0 + 80} fill={tema.ikincil} fontFamily="Space Grotesk" fontSize={22}>
          {t(dil, `Altitude ${sayi(M.halka_km.yukseklik_ic, dil)} km → ${sayi(M.halka_km.yukseklik_dis, dil)} km · % = direct sunlight passing straight through (mid value, e^−τ)`,
            `Yükseklik ${sayi(M.halka_km.yukseklik_ic, dil)} km → ${sayi(M.halka_km.yukseklik_dis, dil)} km · % = dik gelen güneş ışığının geçen payı (orta değer, e^−τ)`)}
        </text>
      </svg>
      <div style={{ position: "absolute", right: 110, top: 90, textAlign: "right" }}>
        <div style={{ fontFamily: BASLIK, fontSize: 26, color: tema.ikincil, marginBottom: 10 }}>{t(dil, "Bars: NASA range · line: value we use", "Bant: NASA aralığı · çizgi: kullandığımız değer")}</div>
        <SinifRozeti sinif="OLCUM" dil={dil} tema={tema} />
      </div>
    </AbsoluteFill>
  );
};

/* 4. KÜTLE — halka → tek buz ay */
export const KutleSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10);
  const kg = M.halka_kutle_kg.deger, cap = M.es_buz_ay_cap_km.deger;
  const sik = interpolate(f, [sure * 0.2, sure * 0.42], [0, 1], { ...kis, easing: (x) => x * x * (3 - 2 * x) });
  const ust = (x: number) => { const e = Math.floor(Math.log10(x)); return `${sayi(x / 10 ** e, dil, 1)} × 10`; };
  const us = (x: number) => Math.floor(Math.log10(x));
  const pxKm = 3.2; // buz topu ölçeği (piksel/km)
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <g opacity={1 - sik}><HalkaSvg cx={960} cy={600} olcek={180 * (1 - 0.6 * sik)} basiklik={0.9} /></g>
        <g opacity={sik}>
          {[cap[2], cap[1], cap[0]].map((c, i) => (
            <g key={i}>
              <circle cx={960} cy={600} r={(c / 2) * pxKm} fill={i === 2 ? "#dfe9f3" : "none"} stroke="#dfe9f3" strokeWidth={2} strokeDasharray={i === 2 ? undefined : "8 6"} opacity={i === 2 ? 0.9 : 0.6} />
              <text x={960 + (c / 2) * pxKm * 0.72 + 10} y={600 - (c / 2) * pxKm * 0.72 - 6} fill={tema.ikincil} fontFamily="JetBrains Mono" fontSize={22}>{sayi(c, dil)} km</text>
            </g>
          ))}
        </g>
      </svg>
      <Etiket ust={t(dil, "Ring mass", "Halkanın kütlesi")} deger={<>{ust(kg[0])}<sup>{us(kg[0])}</sup> – {ust(kg[2])}<sup>{us(kg[2])}</sup> kg</>} alt={t(dil, "Saturn's measured surface density, scaled area", "Satürn'de ölçülen yüzey yoğunluğu, ölçeklenmiş alan")}
        sinif="OLCEKLEME" dil={dil} tema={tema} giris={8} boy={52} stil={{ left: 110, top: 90 }} />
      <Etiket ust={t(dil, "Same mass as one ball of ice", "Aynı kütlede tek buz topu")} deger={`${sayi(cap[0], dil)}–${sayi(cap[2], dil)} km`} alt={t(dil, "diameter, ice density 917 kg/m³", "çap, buz yoğunluğu 917 kg/m³")}
        sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.4)} boy={52} stil={{ right: 110, top: 90, textAlign: "right" }} />
      <Etiket ust={t(dil, "Check on Saturn: our method vs Cassini spacecraft", "Satürn'de sınama: yöntemimiz ve Cassini aracı")} deger={t(dil, "6.5–22.9 × 10¹⁸ kg ∋ 15.4 × 10¹⁸", "6,5–22,9 × 10¹⁸ kg ∋ 15,4 × 10¹⁸")} alt={t(dil, "Iess et al. 2019 (Science)", "Iess vd. 2019 (Science)")}
        sinif="OLCUM" dil={dil} tema={tema} giris={Math.round(sure * 0.62)} boy={36} stil={{ left: 110, bottom: 200 }} />
    </AbsoluteFill>
  );
};

/* Yukarıdan ölçekli yörünge şeması (km → piksel) */
const Cember: React.FC<{ cx: number; cy: number; r: number; renk: string; w?: number; kesik?: boolean; op?: number }> = ({ cx, cy, r, renk, w = 3, kesik, op = 1 }) => (
  <circle cx={cx} cy={cy} r={r} fill="none" stroke={renk} strokeWidth={w} strokeDasharray={kesik ? "10 8" : undefined} opacity={op} />
);
const HalkaUstten: React.FC<{ cx: number; cy: number; s: number }> = ({ cx, cy, s }) => (
  <g>{BANTLAR.map((b, i) => {
    const r1 = b.ic * R_KM * s, r2 = b.dis * R_KM * s;
    return <circle key={i} cx={cx} cy={cy} r={(r1 + r2) / 2} fill="none" stroke={BANT_RENK[M.halka_profili[i].ad]} strokeWidth={r2 - r1} opacity={Math.min(1, 0.2 + b.tau * 0.8)} />;
  })}</g>
);

/* 5. ROCHE */
export const RocheSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10);
  const s = 420 / M.roche_buz_km.deger; const cx = 1180, cy = 560;
  const rocheG = interpolate(f, [sure * 0.45, sure * 0.55], [0, 1], kis);
  const parca = interpolate(f, [sure * 0.1, sure * 0.4], [0, 1], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <HalkaUstten cx={cx} cy={cy} s={s} />
        <circle cx={cx} cy={cy} r={R_KM * s} fill="#2f6fd6" />
        <g opacity={rocheG}>
          <Cember cx={cx} cy={cy} r={M.roche_buz_km.deger * s} renk={tema.sinif.OLCEKLEME} kesik />
          <text x={cx} y={cy - M.roche_buz_km.deger * s - 18} textAnchor="middle" fill={tema.sinif.OLCEKLEME} fontFamily="JetBrains Mono" fontSize={24}>{t(dil, "Roche limit for ice", "Buz için Roche sınırı")} · {sayi(M.roche_buz_km.deger, dil)} km</text>
        </g>
        {/* gelgit: bir buz topağı uzar ve dağılır (canlandırma) */}
        <g transform={`translate(${cx + 11000 * s}, ${cy})`} opacity={1 - Math.max(0, parca - 0.7) / 0.3}>
          {Array.from({ length: 9 }, (_, i) => {
            const a = (i / 9) * Math.PI * 2;
            const ax = Math.cos(a) * 14 * (1 + parca * 3), ay = Math.sin(a) * 14 * (1 + parca * 0.6);
            return <circle key={i} cx={ax} cy={ay} r={6} fill="#e6eef7" />;
          })}
        </g>
      </svg>
      <Baslik f={f} tema={tema} metin={t(dil, "Too close to become a moon", "Bir ay olmak için fazla yakın")} alt={t(dil, "Earth pulls harder on the near side of any clump (illustration)", "Dünya, her topağın yakın yüzünü daha güçlü çeker (canlandırma)")} />
      <Etiket ust={t(dil, "Ring outer edge (from centre)", "Halka dış kenarı (merkezden)")} deger={`${sayi(M.halka_km.dis, dil)} km`} sinif="OLCEKLEME" dil={dil} tema={tema} giris={Math.round(sure * 0.3)} boy={46} stil={{ left: 110, top: 420 }} />
      <Etiket ust={t(dil, "Roche limit for ice", "Buz için Roche sınırı")} deger={`${sayi(M.roche_buz_km.deger, dil)} km`} alt={t(dil, "fluid body, ice density; smaller for rock", "akışkan cisim, buz yoğunluğu; kaya için daha küçük")} sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.5)} boy={46} stil={{ left: 110, top: 640 }} />
      <div style={{ position: "absolute", right: 110, bottom: 200, fontFamily: MONO, fontSize: 22, color: tema.ikincil }}>{t(dil, "Top view · to scale", "Üstten görünüm · ölçekli")}</div>
    </AbsoluteFill>
  );
};

/* 6. KOMŞULAR — ISS, halka, yerdurur; ekvatoru kesen eğik yörünge */
export const KomsularSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10);
  const geri = interpolate(f, [sure * 0.3, sure * 0.55], [0, 1], { ...kis, easing: (x) => x * x * (3 - 2 * x) });
  const s = interpolate(geri, [0, 1], [380 / M.halka_km.dis, 440 / M.yerdurur_km.deger]);
  const cx = 1060, cy = 560;
  const issR = R_KM + 415;
  // ekvator düzlemini halka içinde kesen eğik yörünge (yandan görünüş yerine üstten elips: kesişimler halka üstünde)
  const egikA = 11500 * s, egikB = 11500 * s * 0.35;
  const egikG = interpolate(f, [sure * 0.62, sure * 0.7], [0, 1], kis);
  const nok = (f / 30) * 0.9;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <HalkaUstten cx={cx} cy={cy} s={s} />
        <circle cx={cx} cy={cy} r={R_KM * s} fill="#2f6fd6" />
        <Cember cx={cx} cy={cy} r={issR * s} renk={tema.sinif.OLCUM} w={2.5} op={interpolate(f, [sure * 0.08, sure * 0.15], [0, 1], kis)} />
        <circle cx={cx + issR * s * Math.cos(nok * 4)} cy={cy + issR * s * Math.sin(nok * 4)} r={5} fill={tema.sinif.OLCUM} />
        <g opacity={geri}>
          <Cember cx={cx} cy={cy} r={M.yerdurur_km.deger * s} renk={tema.sinif.ANALITIK} w={2.5} kesik />
          <text x={cx + M.yerdurur_km.deger * s * 0.71 + 10} y={cy - M.yerdurur_km.deger * s * 0.71} fill={tema.metin} fontFamily="JetBrains Mono" fontSize={22}>{t(dil, "Geostationary", "Yerdurur")} · {sayi(M.yerdurur_km.deger, dil)} km</text>
        </g>
        <g opacity={egikG} transform={`rotate(-25 ${cx} ${cy})`}>
          <ellipse cx={cx} cy={cy} rx={egikA} ry={egikB} fill="none" stroke="#ff6b6b" strokeWidth={2.5} strokeDasharray="6 6" />
          <circle cx={cx - egikA} cy={cy} r={10} fill="none" stroke="#ff6b6b" strokeWidth={3} />
          <circle cx={cx + egikA} cy={cy} r={10} fill="none" stroke="#ff6b6b" strokeWidth={3} />
        </g>
      </svg>
      <Etiket ust={t(dil, "Space Station (ISS) altitude", "Uzay İstasyonu (ISS) yüksekliği")} deger="≈ 415 km" sinif="OLCUM" dil={dil} tema={tema} giris={Math.round(sure * 0.08)} boy={44} stil={{ left: 110, top: 90 }} />
      <Etiket ust={t(dil, "Ring inner edge altitude", "Halka iç kenarı yüksekliği")} deger={`${sayi(M.halka_km.yukseklik_ic, dil)} km`} sinif="OLCEKLEME" dil={dil} tema={tema} giris={Math.round(sure * 0.15)} boy={44} stil={{ left: 110, top: 300 }} />
      <Etiket ust={t(dil, "Geostationary (from centre)", "Yerdurur (merkezden)")} deger={`${sayi(M.yerdurur_km.deger, dil)} km`} sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.4)} boy={44} stil={{ left: 110, top: 510 }} />
      <div style={{ position: "absolute", left: 110, bottom: 200, opacity: egikG, fontFamily: BASLIK, fontSize: 28, color: "#ff8f8f", maxWidth: 560 }}>
        {t(dil, "An inclined orbit crossing the equator inside the ring hits the ice twice per lap", "Ekvatoru halka içinde kesen eğik bir yörünge her turda iki kez buza çarpar")}
      </div>
      <div style={{ position: "absolute", right: 110, bottom: 200, fontFamily: MONO, fontSize: 22, color: tema.ikincil }}>{t(dil, "Top view · to scale", "Üstten görünüm · ölçekli")}</div>
    </AbsoluteFill>
  );
};

/* 7. HIZ — Kepler parçacıkları, hızlandırılmış zaman */
export const HizSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10); const { fps } = useVideoConfig();
  const saatBasinaSn = 2; // 1 sn video = 0,5 saat
  const saat = f / fps / saatBasinaSn;
  const cx = 1180, cy = 560, s = 400 / M.halka_km.dis;
  const T_ic = M.donem_sa.ic.deger, T_dis = M.donem_sa.dis.deger;
  const T = (r: number) => T_ic * Math.pow(r / IC, 1.5); // Kepler III
  const parcalar = Array.from({ length: 150 }, (_, i) => {
    const u = ((i * 0.61803) % 1); const r = IC + u * (DIS - IC);
    const a0 = i * 2.39996;
    return { r, a: a0 + (2 * Math.PI * saat) / T(r) };
  });
  const dunyaA = (2 * Math.PI * saat) / 23.934;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <HalkaUstten cx={cx} cy={cy} s={s} />
        {parcalar.map((p, i) => (
          <circle key={i} cx={cx + p.r * R_KM * s * Math.cos(-p.a)} cy={cy + p.r * R_KM * s * Math.sin(-p.a)} r={3.2} fill={i % 25 === 0 ? "#ffb547" : "#ffffff"} opacity={i % 25 === 0 ? 1 : 0.55} />
        ))}
        <circle cx={cx} cy={cy} r={R_KM * s} fill="#2f6fd6" />
        <line x1={cx} y1={cy} x2={cx + R_KM * s * Math.cos(-dunyaA)} y2={cy + R_KM * s * Math.sin(-dunyaA)} stroke="#fff" strokeWidth={3} />
        <circle cx={cx + R_KM * s * Math.cos(-dunyaA)} cy={cy + R_KM * s * Math.sin(-dunyaA)} r={7} fill="#fff" />
      </svg>
      <div style={{ position: "absolute", left: 110, top: 90 }}>
        <div style={{ fontFamily: MONO, fontSize: 30, color: tema.ikincil }}>{t(dil, "Time ×1800", "Zaman ×1800")} · {sayi(Math.floor(saat), dil)} {t(dil, "h", "sa")} {String(Math.floor((saat % 1) * 60)).padStart(2, "0")} {t(dil, "min", "dk")}</div>
        <div style={{ marginTop: 10 }}><SinifRozeti sinif="GORSEL" dil={dil} tema={tema} /></div>
      </div>
      <Etiket ust={t(dil, "One orbit", "Bir tur")} deger={`${sayi(T_ic, dil, 2)}–${sayi(T_dis, dil, 2)} ${t(dil, "h", "sa")}`} alt={t(dil, "inner → outer edge (Kepler III)", "iç → dış kenar (Kepler III)")} sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.12)} boy={48} stil={{ left: 110, top: 300 }} />
      <Etiket ust={t(dil, "Crossing your sky once", "Gökyüzünüzü bir kez geçiş")} deger={`${sayi(M.gokte_tur_sa.ic.deger, dil, 2)}–${sayi(M.gokte_tur_sa.dis.deger, dil, 2)} ${t(dil, "h", "sa")}`} alt={t(dil, "relative to Earth's rotation · rises in the west", "Dünya'nın dönüşüne göre · batıdan doğar")} sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.4)} boy={48} stil={{ left: 110, top: 540 }} />
      <div style={{ position: "absolute", right: 110, bottom: 200, fontFamily: MONO, fontSize: 22, color: tema.ikincil }}>{t(dil, "Top view, from the north · white dot: one place on Earth", "Kuzeyden üstten görünüm · beyaz nokta: Dünya'da bir yer")}</div>
    </AbsoluteFill>
  );
};

/* 8. ON İKİ ŞEHİR */
type Panel = { ad: Sehir; ek?: Sehir; az: number; k: number; yon: "guney" | "dogu" | "kuzey"; kok: string[] };
const PANELLER: Panel[] = [
  { ad: "Quito", az: 90, k: 9.6, yon: "dogu", kok: ["quito", "kito"] },
  { ad: "Singapore", az: 90, k: 9.6, yon: "dogu", kok: ["singap"] },
  { ad: "Mexico City", az: 180, k: 11.5, yon: "guney", kok: ["mexico", "meksiko"] },
  { ad: "Cairo", az: 180, k: 13.6, yon: "guney", kok: ["cairo", "kahire"] },
  { ad: "Tokyo", az: 180, k: 13.6, yon: "guney", kok: ["tokyo"] },
  { ad: "New York", ek: "Istanbul", az: 180, k: 13.6, yon: "guney", kok: ["new"] },
  { ad: "London", az: 180, k: 15, yon: "guney", kok: ["london", "londra"] },
  { ad: "Moscow", az: 180, k: 16, yon: "guney", kok: ["moscow", "moskova"] },
  { ad: "Reykjavik", az: 180, k: 16, yon: "guney", kok: ["reykjavik", "reykyavik"] },
  { ad: "Sydney", ek: "Buenos Aires", az: 0, k: 13.6, yon: "kuzey", kok: ["sydney", "sidney"] },
];
const SEHIR_AD: Record<string, Record<string, string>> = {
  en: { Quito: "Quito", Singapore: "Singapore", "Mexico City": "Mexico City", Cairo: "Cairo", Tokyo: "Tokyo", "New York": "New York", Istanbul: "Istanbul", London: "London", Moscow: "Moscow", Reykjavik: "Reykjavik", Sydney: "Sydney", "Buenos Aires": "Buenos Aires" },
  tr: { Quito: "Quito", Singapore: "Singapur", "Mexico City": "Meksiko", Cairo: "Kahire", Tokyo: "Tokyo", "New York": "New York", Istanbul: "İstanbul", London: "Londra", Moscow: "Moskova", Reykjavik: "Reykjavik", Sydney: "Sidney", "Buenos Aires": "Buenos Aires" },
};
const YON: Record<string, Record<string, string>> = { en: { guney: "Looking south", dogu: "Looking east", kuzey: "Looking north" }, tr: { guney: "Güneye bakış", dogu: "Doğuya bakış", kuzey: "Kuzeye bakış" } };
const enlemYaz = (e: number, dil: string) => `${sayi(Math.abs(e), dil, 1)}° ${e >= 0 ? t(dil, "N", "K") : t(dil, "S", "G")}`;
/** Yerden gökyüzü; dek yarıküreye göre yaz (gözlemcinin yaz gecesi). */
const GokYaz: React.FC<{ ad: Sehir; saat: number; az: number; k: number; ak?: number; golgeEtiketi?: string; dek?: number }> = ({ ad, saat, az, k, ak = 0.06, golgeEtiketi, dek }) => (
  <Gok ad={ad} dek={dek ?? (sehir(ad).enlem >= 0 ? EGIM : -EGIM)} saat={saat} azMerkez={az} k={k} ak={ak} golgeEtiketi={golgeEtiketi} />
);
const SehirKart: React.FC<{ p: Panel; dil: "en" | "tr"; tema: Tema; yerel: number }> = ({ p, dil, tema, yerel }) => {
  const s = sehir(p.ad); const e = p.ek ? sehir(p.ek) : null;
  const satir = (ad: Sehir, x: typeof s) => (
    <div style={{ fontFamily: MONO, fontSize: 40, fontWeight: 600, color: tema.metin }}>
      {p.ek && <span style={{ fontFamily: BASLIK, fontSize: 28, fontWeight: 400, color: tema.ikincil, marginRight: 14 }}>{SEHIR_AD[dil][ad]}</span>}
      {sayi(x.dis_kenar_yukseklik, dil, 1)}°
    </div>
  );
  return (
    <AbsoluteFill style={{ opacity: interpolate(yerel, [0, 10], [0, 1], kis) }}>
      <div style={{ position: "absolute", left: 110, top: 90 }}>
        <div style={{ fontFamily: BASLIK, fontSize: 56, fontWeight: 600, color: tema.metin }}>{SEHIR_AD[dil][p.ad]}{p.ek ? ` · ${SEHIR_AD[dil][p.ek]}` : ""}</div>
        <div style={{ fontFamily: MONO, fontSize: 26, color: tema.ikincil, marginTop: 4 }}>{enlemYaz(s.enlem, dil)}{e ? ` · ${enlemYaz(e.enlem, dil)}` : ""} · {YON[dil][p.yon]} · {t(dil, "wide angle", "geniş açı")}</div>
        <div style={{ marginTop: 10 }}><SinifRozeti sinif="GORSEL" dil={dil} tema={tema} /></div>
      </div>
      <div style={{ position: "absolute", right: 110, top: 90, textAlign: "right", opacity: interpolate(yerel, [8, 20], [0, 1], kis) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 28, color: tema.ikincil }}>{t(dil, "Ring's outer edge, height above horizon", "Halkanın dış kenarı, ufuktan yükseklik")}</div>
        {satir(p.ad, s)}
        {e && p.ek && satir(p.ek, e)}
        {s.dis_kenar_yukseklik < 0 && <div style={{ fontFamily: BASLIK, fontSize: 22, color: tema.ikincil, maxWidth: 520, marginLeft: "auto" }}>{t(dil, "just below the horizon · borderline with refraction", "ufkun hemen altında · kırılmayla sınırda")}</div>}
        <div style={{ marginTop: 8 }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /></div>
      </div>
    </AbsoluteFill>
  );
};
export const Sehirler12Sahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 1, 10);
  const zb = useContext(ZamanBaglam);
  const esit = sure / PANELLER.length;
  const bas: number[] = [];
  PANELLER.forEach((p, i) => {
    const k = i === 0 ? 0 : Math.max(0, (kelimeKaresi(zb, p.kok, sure) ?? Math.round(i * esit)) - 12);
    bas.push(Math.max(k, i ? bas[i - 1] + 20 : 0));
  });
  const bitis = (i: number) => (i + 1 < bas.length ? bas[i + 1] : sure);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      {PANELLER.map((p, i) => {
        const parca = Math.max(20, bitis(i) - bas[i]);
        const yerel = f - bas[i];
        if (yerel < -10 || yerel > parca + 10) return null;
        const op = interpolate(yerel, [-10, 4, parca - 4, parca + 10], [0, 1, 1, 0], kis);
        const u = yerel / parca;
        return (
          <AbsoluteFill key={p.ad} style={{ opacity: op }}>
            <GokYaz ad={p.ek && p.ad === "New York" ? "Istanbul" : p.ad} saat={21.3 + u * 0.3} az={p.az + (u - 0.5) * 6} k={p.k * (1.04 - 0.04 * u)} />
            <SehirKart p={p} dil={dil} tema={tema} yerel={yerel} />
          </AbsoluteFill>
        );
      })}
    </AbsoluteFill>
  );
};

/* 9. GÜNDÜZ → GÜN BATIMI: Dünya'nın gölgesi doğudan halkaya tırmanır */
export const GunduzSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10); const u = f / sure;
  const gun = interpolate(u, [0.18, 0.32], [1, 0], kis);
  const saat = interpolate(u, [0, 0.3, 1], [17.5, 19.6, 21.6], kis);
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <Gok ad="Istanbul" dek={EGIM} saat={saat} azMerkez={interpolate(u, [0, 0.45, 1], [180, 180, 135], kis)} k={11.5} ak={interpolate(u, [0.3, 0.9], [1, 0.1], kis)}
        golgeEtiketi={u > 0.55 ? t(dil, "Earth's shadow on the ring", "Halkada Dünya'nın gölgesi") : undefined} />
      <AbsoluteFill style={{ opacity: gun, background: "linear-gradient(to bottom, #3f78c4 0%, #8cb6e6 70%, #c9def2 76%, transparent 77%)" }} />
      <AbsoluteFill style={{ opacity: gun * 0.55 }}>
        <HalkaGokyuzu enlem={sehir("Istanbul").enlem} dek={EGIM} saat={13} bantlar={BANTLAR} azMerkez={180} k={11.5} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 110, top: 90 }}>
        <div style={{ fontFamily: BASLIK, fontSize: 56, fontWeight: 600, color: tema.metin }}>{t(dil, "Istanbul", "İstanbul")}</div>
        <div style={{ fontFamily: MONO, fontSize: 28, color: tema.ikincil, marginTop: 4 }}>{t(dil, "Summer · local solar time", "Yaz · yerel güneş saati")} {String(Math.floor(gun > 0.5 ? 13 : saat)).padStart(2, "0")}:{String(Math.floor(((gun > 0.5 ? 13 : saat) % 1) * 60)).padStart(2, "0")}</div>
        <div style={{ marginTop: 10, display: "flex", gap: 12 }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /><SinifRozeti sinif="GORSEL" dil={dil} tema={tema} /></div>
      </div>
      <div style={{ position: "absolute", right: 110, bottom: 200, maxWidth: 640, textAlign: "right", fontFamily: BASLIK, fontSize: 22, color: tema.ikincil }}>
        {t(dil, "Ring position and Earth's shadow: calculated · sky colours and brightness: illustration", "Halkanın konumu ve Dünya'nın gölgesi: hesaplandı · gök renkleri ve parlaklık: canlandırma")}
      </div>
    </AbsoluteFill>
  );
};

/* 10. SINIR — görünürlük enlemleri */
export const SinirSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10);
  const dis = M.gorunurluk_siniri_enlem.dis.deger, ic = M.gorunurluk_siniri_enlem.ic.deger;
  const y0 = 520, ky = 4.6; // piksel/derece
  const Y = (e: number) => y0 - e * ky;
  const kus = [
    { a: ic, b: dis, renk: tema.sinif.OLCEKLEME, ad: t(dil, "outer part only", "yalnızca dış kısım"), g: 0.02 },
    { a: -ic, b: ic, renk: tema.sinif.SAYISAL, ad: t(dil, "whole width can be seen", "bütün genişlik görülebilir"), g: 0.08 },
    { a: dis, b: 90, renk: "#ff6b6b", ad: t(dil, "no ring in the sky", "gökte halka yok"), g: 0.14 },
  ];
  const sehirler = Object.entries(M.sehirler) as [string, { enlem: number }][];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        {[...kus, { ...kus[0], a: -dis, b: -ic }, { ...kus[2], a: -90, b: -dis }].map((k, i) => {
          const g = interpolate(f, [sure * k.g, sure * k.g + 10], [0, 1], kis);
          return <rect key={i} x={560} y={Y(Math.max(k.a, k.b))} width={900} height={Math.abs(k.b - k.a) * ky} fill={k.renk} opacity={0.18 * g} />;
        })}
        {[dis, ic, 0, -ic, -dis].map((e) => (
          <g key={e}><line x1={560} y1={Y(e)} x2={1460} y2={Y(e)} stroke={e === 0 ? tema.metin : tema.cizgi} strokeWidth={e === 0 ? 2 : 1.5} strokeDasharray={e === 0 ? undefined : "8 6"} />
            <text x={540} y={Y(e) + 8} textAnchor="end" fill={tema.metin} fontFamily="JetBrains Mono" fontSize={24}>{e === 0 ? t(dil, "Equator", "Ekvator") : `${sayi(Math.abs(e), dil, 1)}° ${e > 0 ? t(dil, "N", "K") : t(dil, "S", "G")}`}</text></g>
        ))}
        {kus.map((k, i) => (
          <text key={i} x={1480} y={Y((Math.min(k.b, 80) + k.a) / 2) + 8} fill={k.renk} fontFamily="Space Grotesk" fontSize={26} opacity={giris(f, sure * k.g)}>{k.ad}</text>
        ))}
        {sehirler.map(([ad, s], i) => (
          <g key={ad} opacity={giris(f, sure * 0.65 + i * 2)}>
            <circle cx={620 + (i * 67) % 800} cy={Y(s.enlem)} r={6} fill={tema.metin} />
            <text x={632 + (i * 67) % 800} y={Y(s.enlem) - 10} fill={tema.ikincil} fontFamily="Space Grotesk" fontSize={18}>{SEHIR_AD[dil][ad] ?? ad}</text>
          </g>
        ))}
      </svg>
      <Baslik f={f} tema={tema} metin={t(dil, "Where the ring can be seen", "Halka nereden görülebilir")} alt={t(dil, "Geometry only, without refraction", "Yalnızca geometri, kırılma hariç")} />
      <div style={{ position: "absolute", left: 110, bottom: 200 }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /></div>
    </AbsoluteFill>
  );
};

/* 11. GECE — Dünya'nın gölgesi halkada boşluk açar (ekinoks) */
export const GeceSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10); const u = f / sure;
  const g = M.dunya_golgesi_yay_yarim_aci;
  const yaz = u > 0.78;
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <Gok ad="Istanbul" dek={yaz ? EGIM : 0.0001} saat={interpolate(u, [0, 0.78, 0.8, 1], [20.5, 26.5, 24, 24.2], kis)} azMerkez={interpolate(u, [0, 0.4, 0.78], [120, 180, 230], kis)} k={11.5} ak={0.03}
        golgeEtiketi={t(dil, "Earth's shadow", "Dünya'nın gölgesi")} />
      <div style={{ position: "absolute", left: 110, top: 90 }}>
        <div style={{ fontFamily: BASLIK, fontSize: 56, fontWeight: 600, color: tema.metin }}>{t(dil, "Istanbul", "İstanbul")} · {yaz ? t(dil, "midsummer", "yaz ortası") : t(dil, "equinox", "ekinoks")}</div>
        <div style={{ fontFamily: MONO, fontSize: 26, color: tema.ikincil, marginTop: 4 }}>{t(dil, "Night sky · wide angle · simulated", "Gece gökyüzü · geniş açı · simülasyon")}</div>
      </div>
      <div style={{ position: "absolute", right: 110, top: 90, textAlign: "right" }}>
        <div style={{ fontFamily: BASLIK, fontSize: 28, color: tema.ikincil }}>{t(dil, "Share of the ring's circle in Earth's shadow", "Halka çemberinin gölgede kalan payı")}</div>
        {!yaz ? (
          <>
            <div style={{ fontFamily: MONO, fontSize: 40, fontWeight: 600, color: tema.metin, opacity: giris(f, sure * 0.3) }}>{t(dil, "inner", "iç")} 2 × {sayi(g.ic.deger, dil, 1)}° ≈ 1/3</div>
            <div style={{ fontFamily: MONO, fontSize: 40, fontWeight: 600, color: tema.metin, opacity: giris(f, sure * 0.38) }}>{t(dil, "outer", "dış")} 2 × {sayi(g.dis.deger, dil, 1)}° ≈ 1/7</div>
          </>
        ) : (
          <div style={{ fontFamily: MONO, fontSize: 40, fontWeight: 600, color: tema.metin }}>{t(dil, "outer", "dış")} 2 × {sayi(g.gundonumu_dis.deger, dil, 1)}° ≈ 1/15</div>
        )}
        <div style={{ marginTop: 8 }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /></div>
      </div>
    </AbsoluteFill>
  );
};

/* 12. KIŞ YÜZÜ — yazın aydınlık yüz, kışın karanlık yüz */
export const KisYuzuSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10); const u = f / sure;
  const kisG = interpolate(u, [0.4, 0.52], [0, 1], kis);
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <AbsoluteFill><Gok ad="New York" dek={EGIM} saat={22.5} azMerkez={180} k={13} ak={0.03} /></AbsoluteFill>
      <AbsoluteFill style={{ opacity: kisG }}><Gok ad="New York" dek={-EGIM} saat={22.5} azMerkez={180} k={13} ak={0.03} /></AbsoluteFill>
      <div style={{ position: "absolute", left: 110, top: 90 }}>
        <div style={{ fontFamily: BASLIK, fontSize: 56, fontWeight: 600, color: tema.metin }}>{kisG < 0.5 ? t(dil, "Summer night: the lit face", "Yaz gecesi: aydınlık yüz") : t(dil, "Winter night: the dark face", "Kış gecesi: karanlık yüz")}</div>
        <div style={{ fontFamily: MONO, fontSize: 26, color: tema.ikincil, marginTop: 4 }}>New York · {t(dil, "looking south", "güneye bakış")}</div>
        <div style={{ marginTop: 10, display: "flex", gap: 12 }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /><SinifRozeti sinif="GORSEL" dil={dil} tema={tema} /></div>
      </div>
      <div style={{ position: "absolute", right: 110, bottom: 200, maxWidth: 640, textAlign: "right", fontFamily: BASLIK, fontSize: 22, color: tema.ikincil }}>
        {t(dil, "Which face you see: calculated · how bright: illustration (ice grain sizes not modelled)", "Hangi yüzü gördüğünüz: hesaplandı · ne kadar parlak: canlandırma (buz tanesi boyutu modellenmedi)")}
      </div>
    </AbsoluteFill>
  );
};

/* 13. KIŞ GÖLGESİ — 3B (pilot sahnesinden; ışık kaybı etiketi tablo sahnesinde) */
export const GolgeTamSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10);
  const kam = kameraYolu(f, [
    { kare: 0, konum: [5.6, 3.0, 2.0], hedef: [0, 0.35, 0], fov: 34 },
    { kare: sure, konum: [4.6, 2.6, 0.2], hedef: [0, 0.4, 0], fov: 32 },
  ], 0.004);
  const bant = M.kis_gundonumu_ogle_golge_bandi.deger;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <Uzay>
        <Kamera {...kam} />
        <Yildizlar />
        <Dunya gunesYon={[1, 0, 0]} ayKonum={[999, 0, 0]} donus={-0.6 + f * 0.004} egiklik={E} halka={{ bantlar: BANTLAR }} />
      </Uzay>
      <Etiket ust={t(dil, "Winter solstice, noon: ring shadow", "Kış gündönümü, öğle: halka gölgesi")} deger={`${sayi(bant[0], dil, 1)}° – ${sayi(bant[1], dil, 1)}°`} alt={t(dil, "latitudes in the winter hemisphere", "kış yarıküresinde enlem")} sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.3)}
        stil={{ left: 110, top: 100 }} />
      <div style={{ position: "absolute", right: 110, bottom: 200, fontFamily: MONO, fontSize: 22, color: tema.ikincil, opacity: giris(f, sure * 0.65) }}>
        {t(dil, "Summed over the whole day: 2,881 time steps", "Bütün gün boyunca toplandı: 2.881 zaman adımı")}
      </div>
    </AbsoluteFill>
  );
};

/* 14. TABLO — şehir şehir doğrudan güneş ışığı kaybı */
export const TabloSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10);
  const zb = useContext(ZamanBaglam);
  const liste = (Object.entries(M.sehirler) as [string, { enlem: number; kis_gundonumu_isik_kaybi: { dusuk: number; orta: number; yuksek: number } }][])
    .sort((a, b) => b[1].enlem - a[1].enlem);
  const x0 = 640, x1 = 1640, y0 = 215, dy = 50;
  const X = (v: number) => x0 + v * (x1 - x0);
  const kokler: Record<string, string[]> = { Istanbul: ["istanbul"], "New York": ["new"], Tokyo: ["tokyo"], "Mexico City": ["mexico", "meksiko"], Cairo: ["cairo", "kahire"], London: ["london", "londra"], Moscow: ["moscow", "moskova"], Sydney: ["sydney", "sidney"], "Buenos Aires": ["buenos"], Quito: ["quito", "kito"], Singapore: ["singap"] };
  const anKare = (ad: string, i: number) => kelimeKaresi(zb, kokler[ad] ?? [ad.toLowerCase()], sure) ?? Math.round(sure * (0.05 + i * 0.06));
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <div style={{ position: "absolute", left: 110, top: 70 }}>
        <div style={{ fontFamily: BASLIK, fontSize: 40, fontWeight: 600, color: tema.metin, maxWidth: 1150 }}>{t(dil, "Direct sunlight lost on the winter solstice", "Kış gündönümünde kaybolan doğrudan güneş ışığı")}</div>
        <div style={{ fontFamily: BASLIK, fontSize: 24, color: tema.ikincil, marginTop: 6 }}>{t(dil, "Whole-day total · bar = low–high ring density · southern cities: June solstice", "Bütün günün toplamı · çubuk = düşük–yüksek halka yoğunluğu · güney şehirleri: Haziran gündönümü")}</div>
      </div>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        {[0, 0.25, 0.5, 0.75, 1].map((v) => (
          <g key={v}><line x1={X(v)} y1={y0 - 20} x2={X(v)} y2={y0 + dy * liste.length - 20} stroke="rgba(238,243,250,0.1)" />
            <text x={X(v)} y={y0 + dy * liste.length + 10} textAnchor="middle" fill={tema.ikincil} fontFamily="JetBrains Mono" fontSize={20}>{yuzde(v, dil)}</text></g>
        ))}
        {liste.map(([ad, s], i) => {
          const y = y0 + i * dy; const k = s.kis_gundonumu_isik_kaybi;
          const g = Math.max(giris(f, anKare(ad, i) - 8, 10), giris(f, sure * 0.85));
          const not = ad === "Cairo" ? t(dil, "noon shadow falls in the Cassini Division", "öğle gölgesi Cassini boşluğuna düşer") : "";
          return (
            <g key={ad} opacity={0.25 + 0.75 * g}>
              <text x={x0 - 24} y={y + 8} textAnchor="end" fill={tema.metin} fontFamily="Space Grotesk" fontSize={26}>{SEHIR_AD[dil][ad] ?? ad} <tspan fill={tema.ikincil} fontFamily="JetBrains Mono" fontSize={20}>{sayi(s.enlem, dil, 1)}°</tspan></text>
              {k.yuksek > 0 ? (
                <>
                  <rect x={X(k.dusuk)} y={y - 12} width={Math.max(4, (X(k.yuksek) - X(k.dusuk)) * g)} height={24} fill={tema.sinif.SAYISAL} opacity={0.55} rx={4} />
                  <line x1={X(k.orta)} y1={y - 16} x2={X(k.orta)} y2={y + 16} stroke={tema.metin} strokeWidth={3} opacity={g} />
                  <text x={X(k.yuksek) + 14} y={y + 8} fill={tema.metin} fontFamily="JetBrains Mono" fontSize={22} opacity={g}>{yuzde(k.dusuk, dil)}–{yuzde(k.yuksek, dil)} <tspan fill={tema.sinif.OLCEKLEME} fontFamily="Space Grotesk" fontSize={20}>{not}</tspan></text>
                </>
              ) : (
                <text x={X(0) + 10} y={y + 8} fill={tema.ikincil} fontFamily="JetBrains Mono" fontSize={22} opacity={g}>≈ 0</text>
              )}
            </g>
          );
        })}
      </svg>
      <div style={{ position: "absolute", right: 110, top: 70, textAlign: "right" }}>
        <div style={{ fontFamily: BASLIK, fontSize: 22, color: tema.ikincil, marginBottom: 8, maxWidth: 520 }}>{t(dil, "Direct sunlight only · sky-scattered light and light reflected by the ring not included", "Yalnızca doğrudan güneş ışığı · gökyüzünün saçtığı ve halkanın yansıttığı ışık dahil değil")}</div>
        <SinifRozeti sinif="SAYISAL" dil={dil} tema={tema} />
      </div>
    </AbsoluteFill>
  );
};

/* 15. EKİNOKS — Güneş halka düzleminden geçer, gölge çizgiye iner */
export const EkinoksSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10);
  const dek = interpolate(f, [sure * 0.08, sure * 0.85], [-EGIM, EGIM], kis);
  const d = (dek * Math.PI) / 180;
  // halka düzlemi içinde u = (cos E, sin E, 0), normal n = (−sin E, cos E, 0); Güneş = cos δ·u + sin δ·n
  const u: V3 = [Math.cos(E), Math.sin(E), 0], n: V3 = [-Math.sin(E), Math.cos(E), 0];
  const g: V3 = [Math.cos(d) * u[0] + Math.sin(d) * n[0], Math.cos(d) * u[1] + Math.sin(d) * n[1], 0];
  const kam = kameraYolu(f, [
    { kare: 0, konum: [5.4, 2.2, 2.6], hedef: [0, 0.1, 0], fov: 34 },
    { kare: sure, konum: [5.2, 2.6, 1.6], hedef: [0, 0.1, 0], fov: 33 },
  ], 0.003);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <Uzay>
        <Kamera {...kam} />
        <Yildizlar />
        <Dunya gunesYon={g} ayKonum={[999, 0, 0]} donus={-0.4 + f * 0.003} egiklik={E} halka={{ bantlar: BANTLAR }} />
      </Uzay>
      <Etiket ust={t(dil, "Sun's height above the ring plane", "Güneş'in halka düzlemine göre yüksekliği")} deger={`${dek >= 0 ? "+" : "−"}${sayi(Math.abs(dek), dil, 1)}°`} alt={Math.abs(dek) < 1.5 ? t(dil, "equinox: the shadow shrinks to a line", "ekinoks: gölge bir çizgiye iner") : dek < 0 ? t(dil, "northern winter", "kuzey kışı") : t(dil, "southern winter", "güney kışı")}
        sinif="ANALITIK" dil={dil} tema={tema} giris={6} stil={{ left: 110, top: 100 }} />
    </AbsoluteFill>
  );
};

/* 16. MODELLENMEYENLER */
export const ModellenmeyenU2Sahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 10, 12);
  const kartlar = [
    t(dil, "Climate: temperatures, weather, harvests", "İklim: sıcaklık, hava, hasat"),
    t(dil, "Where the ring came from, how long it lasts", "Halkanın kökeni ve ömrü"),
    t(dil, "Debris danger to satellites and the ground", "Parçaların uydulara ve yere tehlikesi"),
    t(dil, "Exact night-time brightness (illustration only)", "Gecenin tam parlaklığı (yalnızca canlandırma)"),
  ];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <Uzay>
        <Kamera konum={[-3.4, 1.6, 4.2]} hedef={[0, 0, 0]} fov={38} />
        <Yildizlar parlaklik={0.6} />
        <Dunya gunesYon={[1, 0.2, 0.3]} ayKonum={[-500, 0, 0]} donus={1.2 + f * 0.002} egiklik={E} halka={{ bantlar: BANTLAR }} />
      </Uzay>
      <div style={{ position: "absolute", left: 120, top: 220, display: "flex", flexDirection: "column", gap: 26 }}>
        {kartlar.map((k, i) => {
          const g = giris(f, sure * (0.1 + i * 0.16));
          return (
            <div key={i} style={{ opacity: g, translate: `${(1 - g) * -30}px 0px`, fontFamily: BASLIK, fontSize: 40, color: tema.metin, padding: "14px 26px", border: `2px dashed ${tema.sinif.OLCEKLEME}`, background: "rgba(5,7,12,0.78)", width: 960 }}>
              <span style={{ color: tema.sinif.OLCEKLEME, fontFamily: MONO, marginRight: 18 }}>✕</span>{k}
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 120, top: 120, fontFamily: MONO, fontSize: 28, letterSpacing: 3, color: tema.sinif.OLCEKLEME }}>{t(dil, "NOT MODELLED · NO CLAIMS", "MODELLENMEDİ · İDDİA YOK")}</div>
    </AbsoluteFill>
  );
};

/* 17. NASIL — 20 test */
const TEST_EN: Record<string, string> = {
  "Satürn halka kütlesi (NASA yoğunlukları) vs Cassini": "Saturn ring mass (NASA densities) vs Cassini",
  "Yerdurur yörünge yarıçapı": "Geostationary orbit radius",
  "Kepler III — ISS dönemi": "Kepler III — ISS period",
  "Halka dış kenarı buz Roche sınırının içinde": "Ring outer edge inside ice Roche limit",
  "Halka ISS ile yerdurur kuşak arasında": "Ring between ISS and geostationary belt",
  "Ekvatorda halka tepeden geçer": "At the equator the ring passes overhead",
  "Görünürlük sınırında dış kenar ufukta": "Outer edge on horizon at visibility limit",
  "Görünürlük sınırında iç kenar ufukta": "Inner edge on horizon at visibility limit",
  "Öğle gölge yarıçapı: ışın = formül": "Noon shadow radius: ray trace = formula",
  "Dünya gölgesi yay yarım açısı": "Earth-shadow arc half-angle",
  "Gündönümünde Dünya gölgesi yayı": "Earth-shadow arc at solstice",
  "Ekinoksta gölge yok": "No ring shadow at equinox",
  "Yaz yarıküresinde gölge yok": "No ring shadow in summer hemisphere",
  "Işık kaybı 0–1 arası ve optik derinlikle artar": "Light loss within 0–1, grows with optical depth",
  "Günlük integral adım sayısına duyarsız": "Daily integral insensitive to step count",
  "Şehir görünürlük sonuçları ±0,5°'de kararlı (sınırdakiler listelenir)": "City visibility stable within ±0.5° (borderline listed)",
};
const testEn = (x: string) => {
  const k = Object.keys(TEST_EN).find((a) => x.startsWith(a));
  return k ? TEST_EN[k] + x.slice(k.length).replace(/^ \((.*)\)$/, " ($1)").replace(/^ r=/, " r=") : x;
};
export const NasilU2Sahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 10, 10);
  const liste = (testler as { test: string; gecti: boolean; detay: string }[]);
  const gecen = liste.filter((x) => x.gecti).length;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <div style={{ position: "absolute", left: 120, top: 80, fontFamily: BASLIK, fontSize: 40, fontWeight: 700, color: tema.metin }}>
        {t(dil, "Model tests against independent references", "Modellerin bağımsız referans testleri")} · <span style={{ color: "#9be38f" }}>{gecen}/{liste.length}</span>
      </div>
      <div style={{ position: "absolute", left: 120, top: 160, width: 1700 }}>
        {liste.map((x, i) => {
          const a = 4 + i * ((sure * 0.45) / liste.length);
          return (
            <div key={i} style={{ display: "flex", gap: 18, fontFamily: MONO, fontSize: 20, lineHeight: "37px", opacity: giris(f, a, 8), color: tema.metin }}>
              <span style={{ color: x.gecti ? "#9be38f" : "#ff6b6b", width: 28 }}>{x.gecti ? "✓" : "✗"}</span>
              <span style={{ width: 860, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{dil === "tr" ? x.test : testEn(x.test)}</span>
              <span style={{ color: tema.ikincil, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", width: 800 }}>{x.detay}</span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* 18. KAPANIŞ — üç gökyüzü yan yana */
export const Kapanis3Sahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 1); const { width } = useVideoConfig();
  const sutun = width / 3;
  const ucler: { ad: Sehir; az: number; k: number; etiket: string }[] = [
    { ad: "Quito", az: 90, k: 9.6, etiket: t(dil, "a line", "bir çizgi") },
    { ad: "Istanbul", az: 180, k: 13.6, etiket: t(dil, "an arch", "bir kemer") },
    { ad: "Reykjavik", az: 180, k: 16, etiket: t(dil, "almost nothing", "neredeyse hiçbir şey") },
  ];
  const sonG = interpolate(f, [sure * 0.62, sure * 0.75], [0, 1], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin, scale: `${1 + (0.035 * f) / sure}` }}>
      <AbsoluteFill style={{ opacity: 1 - 0.75 * sonG }}>
        {ucler.map((c, i) => (
          <div key={c.ad} style={{ position: "absolute", left: i * sutun, top: 0, width: sutun, height: "100%", overflow: "hidden", opacity: giris(f, sure * (0.04 + i * 0.12)), borderRight: i < 2 ? "2px solid rgba(5,7,12,1)" : undefined }}>
            <div style={{ position: "absolute", left: -sutun, top: 0, width, height: "100%" }}>
              <GokYaz ad={c.ad} saat={21.8} az={c.az} k={c.k} />
            </div>
            <div style={{ position: "absolute", left: 40, top: 80 }}>
              <div style={{ fontFamily: BASLIK, fontSize: 44, fontWeight: 600, color: tema.metin }}>{SEHIR_AD[dil][c.ad]}</div>
              <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{c.etiket}</div>
            </div>
          </div>
        ))}
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 0, right: 0, top: 360, textAlign: "center", opacity: sonG }}>
        <div style={{ fontFamily: BASLIK, fontSize: 76, fontWeight: 600, color: tema.metin }}>{t(dil, "We don't guess. We compute.", "Tahmin etmiyoruz. Hesaplıyoruz.")}</div>
        <div style={{ fontFamily: BASLIK, fontSize: 24, color: tema.ikincil, marginTop: 24 }}>{t(dil, "Ring data: NASA NSSDC Saturnian Rings Fact Sheet (2022) · Saturn ring mass: Iess et al. 2019 · geometry and shadow model: ours", "Halka verisi: NASA NSSDC Satürn Halkaları bilgi sayfası (2022) · Satürn halka kütlesi: Iess vd. 2019 · geometri ve gölge modeli: bizim")}</div>
      </div>
    </AbsoluteFill>
  );
};

export const SAHNE_U2_TAM: Record<string, React.FC<SahneProps>> = {
  kanca: KancaSahnesi, olcek: OlcekSahnesi, duzlem: DuzlemSahnesi, halka: HalkaSahnesi, yapi: YapiSahnesi, kutle: KutleSahnesi,
  roche: RocheSahnesi, komsular: KomsularSahnesi, hiz: HizSahnesi, sehirler12: Sehirler12Sahnesi, gunduz: GunduzSahnesi,
  sinir: SinirSahnesi, gece: GeceSahnesi, kis_yuzu: KisYuzuSahnesi, golge: GolgeTamSahnesi, tablo: TabloSahnesi,
  ekinoks: EkinoksSahnesi, modellenmeyen: ModellenmeyenU2Sahnesi, nasil: NasilU2Sahnesi, kapanis3: Kapanis3Sahnesi,
};
export { GolgeSahnesi };
