// U3 tam video ek sahneleri. Bütün sayılar src/veri/u3_modeller.json'dan (hesap/u3_modeller.py) okunur;
// OLCUM değerleri hesap/referans/indirilen_u3/KAYNAKLAR.md'deki kaynaklardan. Eğri biçimleri GORSEL olarak etiketlenir.
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useSolma } from "../../kit/efekt";
import { SinifRozeti } from "../../kit/hud";
import { BASLIK, MONO } from "../../kit/stil";
import { sayi, SahneProps } from "../u1/ortak";
import { Etiket, kis } from "../u2/Sahneler";
import testler from "../../veri/u3_testler.json";
import { ADY, DUS, EnerjiSahnesi, GIR, IcSahnesi, IsinmaSahnesi, JupUzay, M, Rozet, t, TURUNCU, useSoz, Yazi } from "./Sahneler";

const MAVI = "#5fd4ff", YESIL = "#9be38f", KREM = "#fff6e0", MOR = "#c9a8ff";
const ac = (f: number, k: number, d = 12) => interpolate(f, [k, k + d], [0, 1], kis);
const yol = (n: number[][]) => n.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");

// ---------------------------------------------------------------- Büyüklük ve basıklık
export const BuyuklukSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kGun = useSoz(["spins", "donuyor"], sure, sure * 0.2);
  const kKutup = useSoz(["poles", "kutuplar"], sure, sure * 0.5);
  const kBar = useSoz(["notice", "dikkat"], sure, sure * 0.7);
  const Re = 260, Rp = Re * (M.kutup_yaricap_km.deger / 71492);
  const cx = 1420, cy = 520;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <JupUzay konum={[-1.77, 0, 5.7]} hedef={[-1.77, 0, 0]} fov={40} kayma={f * 0.0012} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(5,7,12,0.85) 0%, rgba(5,7,12,0.6) 45%, rgba(5,7,12,0.15) 70%)" }} />
      <Etiket ust={t(dil, "Equatorial radius (1 bar)", "Ekvator yarıçapı (1 bar)")} deger={`${sayi(71492, dil)} km`} alt={t(dil, "NASA fact sheet", "NASA bilgi sayfası")} sinif="OLCUM" dil={dil} tema={tema} giris={8} stil={{ left: 120, top: 120 }} boy={54} />
      <Etiket ust={t(dil, "One day", "Bir gün")} deger={`${M.gun_sa_dk.deger[0]} ${t(dil, "h", "sa")} ${M.gun_sa_dk.deger[1]} ${t(dil, "min", "dk")}`} alt={t(dil, `equator moves at ${sayi(M.ekvator_hizi_kms.deger, dil, 1)} km/s`, `ekvator ${sayi(M.ekvator_hizi_kms.deger, dil, 1)} km/s ile ilerler`)} sinif="ANALITIK" dil={dil} tema={tema} giris={kGun} stil={{ left: 120, top: 420 }} boy={54} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g opacity={ac(f, kKutup)}>
          <circle cx={cx} cy={cy} r={Re} fill="none" stroke="rgba(238,243,250,0.35)" strokeDasharray="6 8" strokeWidth={2} />
          <ellipse cx={cx} cy={cy} rx={Re} ry={Rp} fill="rgba(255,176,106,0.10)" stroke={TURUNCU} strokeWidth={3} />
          <line x1={cx} y1={cy} x2={cx + Re} y2={cy} stroke={KREM} strokeWidth={2} />
          <line x1={cx} y1={cy} x2={cx} y2={cy - Rp} stroke={KREM} strokeWidth={2} />
          <line x1={cx - 30} y1={cy - Re} x2={cx + 30} y2={cy - Re} stroke="rgba(238,243,250,0.6)" strokeWidth={2} />
          <line x1={cx - 30} y1={cy - Rp} x2={cx + 30} y2={cy - Rp} stroke={TURUNCU} strokeWidth={2} />
          <text x={cx + 44} y={cy - Re - 14} fill={TURUNCU} fontFamily={MONO} fontSize={26}>−{sayi(Math.round(M.basiklik_fark_km.deger / 10) * 10, dil)} km</text>
          <text x={cx + Re / 2} y={cy + 34} textAnchor="middle" fill={KREM} fontFamily={MONO} fontSize={22}>{sayi(71492, dil)} km</text>
          <text x={cx - 14} y={cy - Rp / 2} textAnchor="end" fill={KREM} fontFamily={MONO} fontSize={22}>{sayi(M.kutup_yaricap_km.deger, dil)} km</text>
          <text x={cx} y={cy + Re + 50} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "true shape (orange) vs a perfect circle (dashed)", "gerçek biçim (turuncu) ve kusursuz çember (kesikli)")}</text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: 120, top: 720, width: 640, opacity: ac(f, kBar), fontFamily: BASLIK, fontSize: 28, color: tema.metin, borderLeft: `3px solid ${TURUNCU}`, paddingLeft: 18 }}>
        {t(dil, "Altitude 0 = where the pressure is 1 bar. There is no ground to measure to.", "Yükseklik 0 = basıncın 1 bar olduğu yer. Ölçülecek bir zemin yok.")}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Manzara: gerçek açısal büyüklük
export const ManzaraSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kSaat = useSoz(["hour", "saat"], sure, sure * 0.3);
  const kOn = useSoz(["ten", "on"], sure, sure * 0.5);
  const kSon = useSoz(["last", "saniyelerde"], sure, sure * 0.72);
  // r (Jüpiter yarıçapı) zamanla: önce yavaş, sonra hızla; son bölümde 1,41 → 1,02
  const r = f < kSaat ? interpolate(f, [0, kSaat], [M.io_uzaklik_R.deger, 1 + 128000 / 71492], kis)
    : f < kOn ? interpolate(f, [kSaat, kOn], [1 + 128000 / 71492, 1 + M.gorunum.on_dk_kala_uzaklik_km.deger / 71492], kis)
    : interpolate(f, [kOn + 20, sure], [1 + M.gorunum.on_dk_kala_uzaklik_km.deger / 71492, 1.004], kis);
  const derece = (2 * Math.asin(Math.min(1, 1 / r)) * 180) / Math.PI;
  const fov = 100; const pxDerece = 1080 / fov;
  const ayPx = Math.max(2, M.gorunum.ay_derece.deger * pxDerece);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <JupUzay konum={[0, 0, r]} hedef={[0, 0, 0]} fov={fov} kayma={f * 0.00025} yildiz={0.8} />
      <div style={{ position: "absolute", left: 120, top: 110, fontFamily: MONO, color: tema.metin }}>
        <div style={{ fontFamily: BASLIK, fontSize: 26, color: tema.ikincil }}>{t(dil, "Jupiter's width in your sky", "Jüpiter'in gökyüzünüzdeki genişliği")}</div>
        <div style={{ fontSize: 64, fontWeight: 600 }}>{sayi(derece, dil, derece < 30 ? 1 : 0)}°</div>
        <div style={{ fontFamily: BASLIK, fontSize: 22, color: tema.ikincil }}>{t(dil, `${sayi((r - 1) * 71492, dil)} km above 1 bar`, `1 bar üstünde ${sayi((r - 1) * 71492, dil)} km`)}</div>
        <div style={{ marginTop: 10 }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /></div>
      </div>
      <div style={{ position: "absolute", right: 120, top: 120, display: "flex", alignItems: "center", gap: 18, opacity: 1 - ac(f, kOn) }}>
        <div style={{ width: ayPx, height: ayPx, borderRadius: "50%", background: "#e8e6df" }} />
        <div style={{ fontFamily: BASLIK, fontSize: 22, color: tema.ikincil }}>{t(dil, `full Moon from Earth, same scale (${sayi(M.gorunum.ay_derece.deger, dil, 2)}°)`, `Dünya'dan dolunay, aynı ölçek (${sayi(M.gorunum.ay_derece.deger, dil, 2)}°)`)}</div>
      </div>
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ right: 60, bottom: 200, opacity: ac(f, kSon) }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Kaçış hızı
export const KacisSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kNasa = useSoz(["nasa"], sure, sure * 0.55);
  const kIo = useSoz(["started", "baslad"], sure, sure * 0.75);
  const vInf = M.kacis_hizi_kms.deger;
  const G = { x: 260, y: 190, w: 1100, h: 600 }; const rMax = 40, vMax = 65;
  const gx = (r: number) => G.x + ((Math.log(r) - 0) / Math.log(rMax)) * G.w, gy = (v: number) => G.y + G.h - (v / vMax) * G.h;
  const nok: number[][] = [];
  for (let i = 0; i <= 200; i++) { const r = Math.exp((i / 200) * Math.log(rMax)); nok.push([gx(r), gy(vInf * Math.sqrt(Math.max(0, 1 - 1 / r)))]); }
  const ciz = interpolate(f, [8, sure * 0.4], [2, nok.length], kis);
  const rIo = M.io_uzaklik_R.deger;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={G.x} y1={G.y + G.h} x2={G.x + G.w} y2={G.y + G.h} stroke={tema.cizgi} strokeWidth={1.5} />
        <line x1={G.x} y1={G.y} x2={G.x} y2={G.y + G.h} stroke={tema.cizgi} strokeWidth={1.5} />
        {[0, 20, 40, 60].map((v) => <text key={v} x={G.x - 14} y={gy(v) + 7} textAnchor="end" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{v}</text>)}
        {[1, 2, 5, 10, 20, 40].map((r) => <text key={r} x={gx(r)} y={G.y + G.h + 32} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{r}</text>)}
        <text x={G.x + G.w / 2} y={G.y + G.h + 72} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Starting distance (Jupiter radii, log scale)", "Başlangıç uzaklığı (Jüpiter yarıçapı, log ölçek)")}</text>
        <text x={G.x - 60} y={G.y - 30} fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Speed at the cloud tops (km/s)", "Bulut tepesinde hız (km/s)")}</text>
        <line x1={G.x} y1={gy(vInf)} x2={G.x + G.w} y2={gy(vInf)} stroke={MAVI} strokeDasharray="10 8" strokeWidth={2} opacity={ac(f, kNasa - 30)} />
        <path d={yol(nok.slice(0, Math.floor(ciz)))} fill="none" stroke={KREM} strokeWidth={4} />
        <g opacity={ac(f, kIo)}>
          <line x1={gx(rIo)} y1={gy(0)} x2={gx(rIo)} y2={gy(M.io_varis_hizi_kms.deger)} stroke={TURUNCU} strokeDasharray="5 6" strokeWidth={2} />
          <circle cx={gx(rIo)} cy={gy(M.io_varis_hizi_kms.deger)} r={9} fill={TURUNCU} />
          <text x={gx(rIo) + 16} y={gy(M.io_varis_hizi_kms.deger) + 40} fill={TURUNCU} fontFamily={MONO} fontSize={26}>Io · {sayi(M.io_varis_hizi_kms.deger, dil, 1)}</text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: G.x + G.w + 60, top: gy(vInf) - 40, width: 420, opacity: ac(f, kNasa - 30) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 24, color: MAVI }}>{t(dil, "escape velocity", "kaçış hızı")}</div>
        <div style={{ fontFamily: MONO, fontSize: 44, fontWeight: 600, color: tema.metin }}>{sayi(vInf, dil, 2)} km/s</div>
        <SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} />
        <div style={{ opacity: ac(f, kNasa), marginTop: 18 }}>
          <div style={{ fontFamily: BASLIK, fontSize: 24, color: tema.ikincil }}>NASA: {sayi(59.5, dil, 1)} km/s</div>
          <SinifRozeti sinif="OLCUM" dil={dil} tema={tema} />
        </div>
      </div>
      <Yazi x={G.x + 30} y={G.y + G.h - 80} boy={24} renk={tema.ikincil}>v = v<sub>esc</sub> · √(1 − R/r₀)</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Dönen atmosfer
export const DonenSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kYan = useSoz(["sideways", "yana"], sure, sure * 0.12);
  const kSonuc = useSoz(["slant", "egik"], sure, sure * 0.3);
  const kKutup = useSoz(["poles", "kutuplarda"], sure, sure * 0.45);
  const kGal = useSoz(["galileo"], sure, sure * 0.7);
  const vD = M.io_varis_hizi_kms.deger, vR = M.ekvator_hizi_kms.deger; const s = 9; // px per km/s
  const ox = 560, oy = 230;
  const a1 = ac(f, 10, 20), a2 = ac(f, kYan, 20), a3 = ac(f, kSonuc, 20);
  const ok = (x2: number, y2: number, renk: string, gen: number, op: number) => {
    const L = Math.hypot(x2 - ox, y2 - oy), ux = (x2 - ox) / L, uy = (y2 - oy) / L;
    return (<g opacity={op}><line x1={ox} y1={oy} x2={x2 - ux * 14} y2={y2 - uy * 14} stroke={renk} strokeWidth={gen} />
      <polygon points={`${x2},${y2} ${x2 - ux * 22 - uy * 10},${y2 - uy * 22 + ux * 10} ${x2 - ux * 22 + uy * 10},${y2 - uy * 22 - ux * 10}`} fill={renk} /></g>);
  };
  const enlem = [[t(dil, "equator", "ekvator"), M.bagil_giris_kms.ekvator.deger], ["45°", M.bagil_giris_kms.enlem45.deger], [t(dil, "pole", "kutup"), M.bagil_giris_kms.kutup.deger]];
  return (
    <AbsoluteFill style={{ opacity: o, background: `radial-gradient(ellipse at 30% 110%, #3a2414 0%, ${tema.zemin} 60%)` }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {ok(ox, oy + vD * s * a1, KREM, 5, 1)}
        <text x={ox - 20} y={oy + vD * s / 2} textAnchor="end" fill={KREM} fontFamily={MONO} fontSize={26} opacity={a1}>{sayi(vD, dil, 1)} {t(dil, "your fall", "düşüşünüz")}</text>
        {ok(ox - vR * s * a2, oy, MAVI, 5, a2)}
        <text x={ox - vR * s / 2} y={oy - 20} textAnchor="middle" fill={MAVI} fontFamily={MONO} fontSize={24} opacity={a2}>{sayi(vR, dil, 1)} {t(dil, "the air moves", "hava hareketi")}</text>
        {a3 > 0 && ok(ox + vR * s * a3, oy + vD * s * a3, TURUNCU, 6, a3)}
        <text x={ox + vR * s + 24} y={oy + vD * s - 10} fill={TURUNCU} fontFamily={MONO} fontSize={30} opacity={a3}>{sayi(M.bagil_giris_kms.ekvator.deger, dil, 1)} km/s</text>
        <text x={ox + vR * s + 24} y={oy + vD * s + 24} fill={tema.ikincil} fontFamily={BASLIK} fontSize={20} opacity={a3}>{t(dil, "relative to the air (equator)", "havaya göre (ekvator)")}</text>
      </svg>
      <div style={{ position: "absolute", left: 1080, top: 220, width: 700, opacity: ac(f, kKutup) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 26, color: tema.ikincil, marginBottom: 12 }}>{t(dil, "Entry speed relative to the air", "Havaya göre giriş hızı")}</div>
        {enlem.map(([ad, v]) => (
          <div key={String(ad)} style={{ display: "flex", justifyContent: "space-between", width: 420, fontFamily: MONO, fontSize: 32, color: tema.metin, borderBottom: `1px solid ${tema.cizgi}`, padding: "8px 0" }}>
            <span>{ad}</span><span>{sayi(Number(v), dil, 1)} km/s</span></div>
        ))}
        <div style={{ marginTop: 12 }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /> <span style={{ fontFamily: BASLIK, fontSize: 20, color: tema.ikincil, marginLeft: 8 }}>{t(dil, "winds (≤ 150 m/s, NASA) ignored", "rüzgâr (≤ 150 m/s, NASA) ihmal")}</span></div>
      </div>
      <div style={{ position: "absolute", left: 1080, top: 640, width: 720, opacity: ac(f, kGal) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 26, color: tema.ikincil }}>{t(dil, "Galileo probe: with the spin, shallow angle", "Galileo sondası: dönüş yönünde, sığ açı")}</div>
        <div style={{ fontFamily: MONO, fontSize: 44, fontWeight: 600, color: tema.metin }}>≈ 48 km/s</div>
        <SinifRozeti sinif="OLCUM" dil={dil} tema={tema} />
        <div style={{ fontFamily: BASLIK, fontSize: 22, color: TURUNCU, marginTop: 8 }}>{t(dil, "entry angle: no verified data", "giriş açısı: doğrulanmış veri yok")}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Ne kadar sürer: hız–yükseklik, 10 g bandı
export const SureSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kSon = useSoz(["end", "sonunda"], sure, sure * 0.4);
  const kSig = useSoz(["shallow", "sig"], sure, sure * 0.65);
  const d = GIR.insan; // [h km, g, v km/s]
  const G = { x: 300, y: 170, w: 1000, h: 640 }; const hUst = 250, hAlt = -10;
  const gx = (v: number) => G.x + (v / 56) * G.w, gy = (h: number) => G.y + ((hUst - h) / (hUst - hAlt)) * G.h;
  const ust = d.filter((p) => p[1] > 10); const hB = Math.max(...ust.map((p) => p[0])), hA = Math.min(...ust.map((p) => p[0]));
  const ilerle = interpolate(f, [8, sure * 0.35], [hUst, hAlt], kis);
  const egri = d.filter((p) => p[0] <= hUst && p[0] >= ilerle).map((p) => [gx(p[2]), gy(p[0])]);
  return (
    <AbsoluteFill style={{ opacity: o, background: `radial-gradient(ellipse at 50% 120%, #3a1d0c 0%, ${tema.zemin} 65%)` }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={G.x} y={gy(hB)} width={G.w} height={gy(hA) - gy(hB)} fill={TURUNCU} opacity={0.14 * ac(f, 20, 20)} />
        <text x={G.x + G.w - 10} y={gy(hB) + 30} textAnchor="end" fill={TURUNCU} fontFamily={BASLIK} fontSize={22} opacity={ac(f, 20, 20)}>{t(dil, "above 10 g", "10 g üstü")}</text>
        <line x1={G.x} y1={G.y + G.h} x2={G.x + G.w} y2={G.y + G.h} stroke={tema.cizgi} strokeWidth={1.5} />
        <line x1={G.x} y1={G.y} x2={G.x} y2={G.y + G.h} stroke={tema.cizgi} strokeWidth={1.5} />
        {[0, 100, 200].map((h) => <text key={h} x={G.x - 14} y={gy(h) + 7} textAnchor="end" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{h}</text>)}
        {[0, 10, 20, 30, 40, 50].map((v) => <text key={v} x={gx(v)} y={G.y + G.h + 32} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{v}</text>)}
        <text x={G.x + G.w / 2} y={G.y + G.h + 72} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Speed (km/s)", "Hız (km/s)")}</text>
        <text x={G.x - 70} y={G.y - 24} fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Altitude above 1 bar (km)", "1 bar üstü yükseklik (km)")}</text>
        <path d={yol(egri)} fill="none" stroke={KREM} strokeWidth={4} />
      </svg>
      <Etiket ust={t(dil, "Time above 10 g", "10 g üstünde geçen süre")} deger={`${sayi(M.giris_sayisal["10g_ustu_sure_sn"].deger, dil, 1)} ${t(dil, "s", "sn")}`} alt={t(dil, "straight down · step-by-step simulation", "dümdüz aşağı · adım adım simülasyon")} sinif="SAYISAL" dil={dil} tema={tema} giris={14} stil={{ left: 1400, top: 200 }} boy={56} />
      <Etiket ust={t(dil, "Speed at the end", "Sondaki hız")} deger={`< 1 km/s`} sinif="SAYISAL" dil={dil} tema={tema} giris={kSon} stil={{ left: 1400, top: 470 }} boy={48} />
      <Etiket ust={t(dil, "Shallow entry (8.5°)", "Sığ giriş (8,5°)")} deger={`≈ ${sayi(M.tepe_g_8_5_derece.deger, dil)} g`} alt={t(dil, "lower peak, longer braking", "daha düşük tepe, daha uzun frenleme")} sinif="OLCEKLEME" dil={dil} tema={tema} giris={kSig} stil={{ left: 1400, top: 680 }} boy={48} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Bulutların içi: sütun
export const BulutSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kHava = useSoz(["hydrogen", "hidrojen"], sure, sure * 0.35);
  const kTrop = useSoz(["tropopause", "tropopoz"], sure, sure * 0.6);
  const kRuz = useSoz(["winds", "ruzgarlar"], sure, sure * 0.85);
  const zUst = 70, zAlt = -30; const Y0 = 140, Y1 = 860; const zy = (z: number) => Y0 + ((zUst - z) / (zUst - zAlt)) * (Y1 - Y0);
  const T = { x: 980, w: 640 }; const tx = (k: number) => T.x + ((k - 100) / (260 - 100)) * T.w;
  // Sıcaklık profili: 1 bar altı kuru adyabat (model); 1 bar–tropopoz arası düz çizgi (GORSEL, iki uç LİTERATÜR/ÖLÇÜM)
  const alt = ADY.filter((p) => p[1] <= -zAlt).map((p) => [tx(p[2]), zy(-p[1])]);
  const trop = M.tropopoz;
  return (
    <AbsoluteFill style={{ opacity: o, background: "linear-gradient(180deg, #0c1220 0%, #2a2a33 45%, #4a3524 75%, #5a3418 100%)" }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {[-20, 0, 20, 40, 60].map((z) => (
          <g key={z}><line x1={330} y1={zy(z)} x2={350} y2={zy(z)} stroke={tema.cizgi} /><text x={318} y={zy(z) + 7} textAnchor="end" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{z}</text></g>
        ))}
        <line x1={340} y1={Y0} x2={340} y2={Y1} stroke={tema.cizgi} strokeWidth={1.5} />
        <text x={230} y={Y0 - 40} fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Altitude relative to 1 bar (km)", "1 bar'a göre yükseklik (km)")}</text>
        <line x1={340} y1={zy(0)} x2={T.x + T.w} y2={zy(0)} stroke={TURUNCU} strokeDasharray="8 8" strokeWidth={2} />
        <text x={360} y={zy(0) - 12} fill={TURUNCU} fontFamily={BASLIK} fontSize={22}>1 bar · 165 K (−108 °C) · {sayi(0.16, dil, 2)} kg/m³</text>
        <g opacity={ac(f, kTrop)}>
          <line x1={340} y1={zy(trop.km.deger)} x2={T.x + T.w} y2={zy(trop.km.deger)} stroke={MOR} strokeDasharray="8 8" strokeWidth={2} />
          <text x={360} y={zy(trop.km.deger) - 12} fill={MOR} fontFamily={BASLIK} fontSize={22}>{t(dil, "tropopause", "tropopoz")} · ≈ {sayi(trop.bar.deger, dil, 1)} bar · ≈ {trop.K.deger} K</text>
          <path d={`M${tx(165)},${zy(0)} L${tx(trop.K.deger)},${zy(trop.km.deger)}`} stroke={KREM} strokeWidth={3} strokeDasharray="4 8" fill="none" />
        </g>
        <path d={yol(alt)} fill="none" stroke={KREM} strokeWidth={3.5} />
        <line x1={T.x} y1={Y1} x2={T.x + T.w} y2={Y1} stroke={tema.cizgi} strokeWidth={1.5} />
        {[100, 150, 200, 250].map((k) => <text key={k} x={tx(k)} y={Y1 + 32} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{k} K</text>)}
        <g opacity={ac(f, kRuz)}>
          {[0, 1, 2].map((i) => { const y = zy(8 + i * 10), x = 420 + ((f * 3 + i * 140) % 420); return <g key={i}><line x1={x} y1={y} x2={x + 90} y2={y} stroke={MAVI} strokeWidth={3} /><polygon points={`${x + 104},${y} ${x + 88},${y - 8} ${x + 88},${y + 8}`} fill={MAVI} /></g>; })}
        </g>
      </svg>
      <div style={{ position: "absolute", left: T.x, top: Y0 - 50, fontFamily: BASLIK, fontSize: 22, color: tema.ikincil }}>{t(dil, "Temperature · below 1 bar: dry adiabat (model)", "Sıcaklık · 1 bar altı: kuru adyabat (model)")}</div>
      <div style={{ position: "absolute", left: 380, top: zy(-6), width: 520, opacity: ac(f, kHava) }}>
        <div style={{ fontFamily: MONO, fontSize: 30, color: tema.metin }}>H₂ {sayi(89.8, dil, 1)}% · He {sayi(10.2, dil, 1)}%</div>
        <SinifRozeti sinif="OLCUM" dil={dil} tema={tema} /> <span style={{ fontFamily: BASLIK, fontSize: 18, color: tema.ikincil }}>NASA</span>
      </div>
      <div style={{ position: "absolute", left: 380, top: zy(42), opacity: ac(f, kRuz), fontFamily: MONO, fontSize: 26, color: MAVI }}>{t(dil, "winds ≤ 150 m/s", "rüzgâr ≤ 150 m/s")}</div>
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ right: 60, top: 50 }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Limit hız ve iniş
export const LimitSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const k5 = useSoz(["five", "bes"], sure, sure * 0.2);
  const k22 = useSoz(["twenty-two", "yirmi"], sure, sure * 0.3);
  const kSure = useSoz(["sinking", "batmak"], sure, sure * 0.5);
  const kDrag = useSoz(["drag", "direncini"], sure, sure * 0.65);
  const L = M.limit_hiz_ms; const cubuk = [["1 bar", L["1bar"].deger, 10], ["5 bar", L["5bar"].deger, k5], ["22 bar", L["22bar"].deger, k22]] as [string, number, number][];
  const X = 260, Y = 220, s = 4.4;
  const ins = M.inis_1_22bar_dk.deger;
  const sx = (dk: number) => 1260 + (dk / 40) * 520;
  return (
    <AbsoluteFill style={{ opacity: o, background: `linear-gradient(180deg, #2a2a33 0%, #4a3524 100%)` }}>
      <Yazi x={X} y={Y - 70} boy={26} renk={tema.ikincil}>{t(dil, "Terminal speed, 70 kg person (m/s)", "Limit hız, 70 kg insan (m/s)")}</Yazi>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {cubuk.map(([ad, v, k], i) => {
          const a = ac(f, k, 18); const y = Y + i * 130;
          return (<g key={ad} opacity={a}>
            <text x={X} y={y + 46} fill={tema.metin} fontFamily={MONO} fontSize={28}>{ad}</text>
            <rect x={X + 140} y={y + 10} width={v * s * a} height={56} rx={6} fill={i === 0 ? KREM : i === 1 ? TURUNCU : "#e06a3a"} />
            <text x={X + 160 + v * s * a} y={y + 50} fill={tema.metin} fontFamily={MONO} fontSize={30}>{v}</text>
          </g>);
        })}
        <g opacity={ac(f, kSure)}>
          <line x1={sx(0)} y1={300} x2={sx(40)} y2={300} stroke={tema.cizgi} strokeWidth={1.5} />
          {[0, 10, 20, 30, 40].map((d) => <text key={d} x={sx(d)} y={336} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{d}</text>)}
          <text x={sx(20)} y={376} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={20}>{t(dil, "minutes, 1 → 22 bar", "dakika, 1 → 22 bar")}</text>
          <g opacity={ac(f, kDrag)}>
            <line x1={sx(18.5)} y1={270} x2={sx(32)} y2={270} stroke={TURUNCU} strokeWidth={4} />
            <line x1={sx(18.5)} y1={256} x2={sx(18.5)} y2={284} stroke={TURUNCU} strokeWidth={3} />
            <line x1={sx(32)} y1={256} x2={sx(32)} y2={284} stroke={TURUNCU} strokeWidth={3} />
          </g>
          <circle cx={sx(ins)} cy={270} r={10} fill={KREM} />
        </g>
      </svg>
      <Etiket ust={t(dil, "Sinking from 1 to 22 bar", "1'den 22 bara batış")} deger={`≈ ${sayi(Math.round(ins), dil)} ${t(dil, "min", "dk")}`} alt={t(dil, "drag ±50% → 18–32 min", "direnç ±%50 → 18–32 dk")} sinif="SAYISAL" dil={dil} tema={tema} giris={kSure} stil={{ left: 1260, top: 440 }} boy={56} />
      <div style={{ position: "absolute", left: X, top: 700, width: 900, fontFamily: BASLIK, fontSize: 24, color: tema.ikincil, opacity: ac(f, 20) }}>v = √(2mg / ρ·C<sub>d</sub>A) · C<sub>d</sub>A ≈ {sayi(0.7, dil, 1)} m² ({t(dil, "assumption", "varsayım")})</div>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ left: X, top: 760, opacity: ac(f, 20) }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Sessizlik: ölçüm ve model
export const SessizSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kModel = useSoz(["model", "modelimiz"], sure, sure * 0.25);
  const kSu = useSoz(["water", "suyun"], sure, sure * 0.6);
  const kSin = useSoz(["stopped", "kesildi"], sure, sure * 0.78);
  const s = 4.2; const X = 300, Y = 230;
  // telemetri dalgası: kesilme anında düz çizgiye döner
  const dalga = Array.from({ length: 160 }, (_, i) => { const x = 1100 + i * 4.5; const fi = f - (160 - i) * 0.6; const canli = fi < kSin; return [x, 860 + (canli ? Math.sin(fi * 0.5 + i * 0.7) * 22 * Math.sin(i * 0.13 + 1) : 0)]; });
  const suH = M.su_derinligi_22bar_m.deger;
  return (
    <AbsoluteFill style={{ opacity: o, background: `linear-gradient(180deg, #2b2620 0%, #3d1f10 100%)` }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={X} y={Y} width={140} height={132 * s} fill={YESIL} opacity={0.85} />
        <text x={X + 70} y={Y + 132 * s + 40} textAnchor="middle" fill={YESIL} fontFamily={MONO} fontSize={30}>132 km</text>
        <g opacity={ac(f, kModel)}>
          <rect x={X + 200} y={Y} width={140} height={M.derinlik_22bar_km.deger * s} fill={KREM} opacity={0.85} />
          <text x={X + 270} y={Y + M.derinlik_22bar_km.deger * s + 40} textAnchor="middle" fill={KREM} fontFamily={MONO} fontSize={30}>{M.derinlik_22bar_km.deger} km</text>
        </g>
        <line x1={X - 40} y1={Y} x2={X + 400} y2={Y} stroke={TURUNCU} strokeDasharray="8 8" strokeWidth={2} />
        <text x={X - 40} y={Y - 14} fill={TURUNCU} fontFamily={BASLIK} fontSize={22}>1 bar</text>
        <path d={yol(dalga)} fill="none" stroke={YESIL} strokeWidth={3} opacity={0.9} />
      </svg>
      <div style={{ position: "absolute", left: X - 20, top: Y + 132 * s + 70, width: 520, fontFamily: BASLIK, fontSize: 20, color: tema.ikincil, lineHeight: 1.6 }}>
        <div><SinifRozeti sinif="OLCUM" dil={dil} tema={tema} /> {t(dil, "Galileo · Seiff et al. 1998", "Galileo · Seiff vd. 1998")}</div>
        <div style={{ opacity: ac(f, kModel) }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /> {t(dil, "our model · within 3%", "modelimiz · %3 içinde")}</div>
      </div>
      <Etiket ust={t(dil, "22 bar on Earth", "Dünya'da 22 bar")} deger={`≈ ${sayi(suH, dil)} m`} alt={t(dil, "under fresh water", "tatlı suyun altında")} sinif="ANALITIK" dil={dil} tema={tema} giris={kSu} stil={{ left: 1100, top: 260 }} boy={60} />
      <div style={{ position: "absolute", left: 1100, top: 760, fontFamily: BASLIK, fontSize: 24, color: YESIL, opacity: ac(f, kSin) }}>{t(dil, "signal lost", "sinyal kesildi")}</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Yüzey yok: süperkritik eşik
export const SuperkritikSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kKrit = useSoz(["hydrogen", "hidrojen"], sure, sure * 0.2);
  const kModel = useSoz(["model", "modelimizde"], sure, sure * 0.45);
  const G = { x: 260, y: 170, w: 1000, h: 620 };
  const tx = (k: number) => G.x + (k / 450) * G.w; const py = (p: number) => G.y + G.h - ((Math.log10(p) + 1) / (Math.log10(30) + 1)) * G.h;
  const Tk = M.superkritik.K.deger, Pk = M.superkritik.bar.deger;
  const ady = ADY.map((p) => [tx(p[2]), py(p[0])]);
  const ciz = interpolate(f, [kModel, kModel + 40], [2, ady.length], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={tx(Tk)} y={G.y} width={G.x + G.w - tx(Tk)} height={py(Pk) - G.y} fill={MOR} opacity={0.14 * ac(f, kKrit)} />
        <text x={tx(Tk) + 16} y={G.y + 34} textAnchor="start" fill={MOR} fontFamily={BASLIK} fontSize={24} opacity={ac(f, kKrit)}>{t(dil, "supercritical hydrogen", "süperkritik hidrojen")}</text>
        <line x1={G.x} y1={G.y + G.h} x2={G.x + G.w} y2={G.y + G.h} stroke={tema.cizgi} strokeWidth={1.5} />
        <line x1={G.x} y1={G.y} x2={G.x} y2={G.y + G.h} stroke={tema.cizgi} strokeWidth={1.5} />
        {[0.1, 1, 10].map((p) => <text key={p} x={G.x - 14} y={py(p) + 7} textAnchor="end" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{sayi(p, dil, p < 1 ? 1 : 0)}</text>)}
        {[0, 100, 200, 300, 400].map((k) => <text key={k} x={tx(k)} y={G.y + G.h + 32} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{k}</text>)}
        <text x={G.x + G.w / 2} y={G.y + G.h + 72} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Temperature (K)", "Sıcaklık (K)")}</text>
        <text x={G.x - 60} y={G.y - 30} fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Pressure (bar, log)", "Basınç (bar, log)")}</text>
        <g opacity={ac(f, kKrit)}>
          <line x1={tx(Tk)} y1={G.y} x2={tx(Tk)} y2={G.y + G.h} stroke={MOR} strokeDasharray="6 8" strokeWidth={2} />
          <line x1={G.x} y1={py(Pk)} x2={G.x + G.w} y2={py(Pk)} stroke={MOR} strokeDasharray="6 8" strokeWidth={2} />
          <circle cx={tx(Tk)} cy={py(Pk)} r={9} fill={MOR} />
          <text x={tx(Tk) + 16} y={py(Pk) + 34} fill={MOR} fontFamily={MONO} fontSize={24}>{Tk} K · {Pk} bar</text>
        </g>
        <path d={yol(ady.slice(0, Math.floor(ciz)))} fill="none" stroke={KREM} strokeWidth={4} opacity={ac(f, kModel, 4)} />
        <g opacity={ac(f, kModel + 40)}>
          <circle cx={tx(M.T_13bar_K.deger)} cy={py(13)} r={9} fill={TURUNCU} />
          <text x={tx(M.T_13bar_K.deger) - 16} y={py(13) + 44} textAnchor="end" fill={TURUNCU} fontFamily={MONO} fontSize={24}>≈ {M.derinlik_13bar_km.deger} km · ≈ {M.T_13bar_K.deger} K</text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: 1330, top: 220, width: 520, fontFamily: BASLIK, fontSize: 24, color: tema.metin, lineHeight: 1.5 }}>
        <div style={{ opacity: ac(f, kKrit) }}><SinifRozeti sinif="LITERATUR" dil={dil} tema={tema} /><div>{t(dil, "Critical point of hydrogen: above it, no gas–liquid boundary", "Hidrojenin kritik noktası: üstünde gaz–sıvı sınırı yok")}</div></div>
        <div style={{ opacity: ac(f, kModel), marginTop: 30 }}><SinifRozeti sinif="OLCEKLEME" dil={dil} tema={tema} /><div>{t(dil, "Jupiter's path: dry adiabat from 1 bar, 165 K", "Jüpiter'in yolu: 1 bar, 165 K'den kuru adyabat")}</div></div>
      </div>
      <div style={{ position: "absolute", left: 1330, top: 640, width: 480, opacity: ac(f, 10) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 22, color: tema.ikincil, marginBottom: 10 }}>{t(dil, "Earth's ocean: a sharp boundary", "Dünya'da okyanus: keskin bir sınır")}</div>
        <svg width={480} height={200}>
          <rect x={0} y={0} width={480} height={90} fill="rgba(200,225,255,0.06)" stroke={tema.cizgi} />
          <rect x={0} y={90} width={480} height={110} fill="rgba(70,140,220,0.35)" stroke={tema.cizgi} />
          <line x1={0} y1={90} x2={480} y2={90} stroke={MAVI} strokeWidth={4} />
          <text x={16} y={52} fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "gas", "gaz")}</text>
          <text x={16} y={150} fill={KREM} fontFamily={BASLIK} fontSize={22}>{t(dil, "liquid", "sıvı")}</text>
        </svg>
        <div style={{ marginTop: 8 }}><SinifRozeti sinif="GORSEL" dil={dil} tema={tema} /></div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Ağırlığınız
export const AgirlikSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kEkv = useSoz(["bathroom", "banyo"], sure, sure * 0.2);
  const kKut = useSoz(["ninety", "doksan"], sure, sure * 0.3);
  const kNasa = useSoz(["nasa"], sure, sure * 0.75);
  const W = M.agirlik_kg_70;
  const tarti = (x: number, y: number, kg: number, ad: string, a: number) => (
    <div style={{ position: "absolute", left: x, top: y, width: 360, opacity: a }}>
      <div style={{ fontFamily: BASLIK, fontSize: 26, color: tema.ikincil, marginBottom: 10 }}>{ad}</div>
      <div style={{ background: "#d9dde4", borderRadius: 28, padding: 26, boxShadow: "0 10px 30px rgba(0,0,0,0.5)" }}>
        <div style={{ background: "#0d1410", borderRadius: 10, padding: "14px 0", textAlign: "center", fontFamily: MONO, fontSize: 64, fontWeight: 600, color: "#8cf08c" }}>{Math.round(kg * a)} kg</div>
      </div>
    </div>
  );
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <JupUzay konum={[2.2, 0, 4.4]} hedef={[2.2, 0, 0]} fov={40} kayma={f * 0.0008} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(5,7,12,0.9) 0%, rgba(5,7,12,0.75) 50%, rgba(5,7,12,0) 75%)" }} />
      {tarti(140, 260, W.ekvator.deger, t(dil, "Equator", "Ekvator"), ac(f, kEkv, 30))}
      {tarti(560, 260, W.kutup.deger, t(dil, "Pole", "Kutup"), ac(f, kKut, 30))}
      <div style={{ position: "absolute", left: 140, top: 560, opacity: ac(f, kEkv) }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /> <span style={{ fontFamily: BASLIK, fontSize: 20, color: tema.ikincil }}>{t(dil, "70 kg on Earth · standing at 1 bar", "Dünya'da 70 kg · 1 bar düzeyinde durarak")}</span></div>
      <div style={{ position: "absolute", left: 140, top: 660, opacity: ac(f, kNasa), fontFamily: MONO, fontSize: 30, color: tema.metin, lineHeight: 1.5 }}>
        <div>g {t(dil, "equator", "ekvator")} = {sayi(23.12, dil, 2)} m/s²</div>
        <div>g {t(dil, "pole", "kutup")} = {sayi(27.01, dil, 2)} m/s²</div>
        <SinifRozeti sinif="OLCUM" dil={dil} tema={tema} /> <span style={{ fontFamily: BASLIK, fontSize: 20, color: tema.ikincil }}>NASA</span>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Modellemediklerimiz
export const ListeSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const madde = [
    t(dil, "Ablation of a body or heat shield", "Beden ya da ısı kalkanı aşınması"),
    t(dil, "Plasma glow and radiative heating", "Plazma parıltısı ve ışınımla ısınma"),
    t(dil, "Biology in detail", "Ayrıntılı biyoloji"),
    t(dil, "Jupiter's radiation belts", "Jüpiter'in ışınım kuşakları"),
    t(dil, "Temperatures below 22 bar (no probe data)", "22 bar altı sıcaklıklar (sonda verisi yok)"),
  ];
  const adim = (sure * 0.8) / madde.length;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <div style={{ position: "absolute", left: 260, top: 200, width: 1400 }}>
        {madde.map((m, i) => { const a = ac(f, 10 + i * adim, 14); return (
          <div key={i} style={{ opacity: a, translate: `${(1 - a) * 20}px 0px`, display: "flex", alignItems: "center", gap: 28, marginBottom: 34, fontFamily: BASLIK, fontSize: 40, color: tema.metin }}>
            <span style={{ fontFamily: MONO, color: "#ff7a6a", fontSize: 44 }}>✕</span>{m}</div>); })}
      </div>
      <div style={{ position: "absolute", left: 260, top: 820, fontFamily: BASLIK, fontSize: 28, color: TURUNCU, opacity: ac(f, sure * 0.82) }}>{t(dil, "No data → no number.", "Veri yok → sayı yok.")}</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Nasıl sınadık: test listesi
export const NasilSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const liste = testler as { ad: string; ad_en: string; gecti: boolean; detay: string; detay_en: string }[];
  const gecen = liste.filter((x) => x.gecti).length;
  const kay = interpolate(f, [20, sure - 20], [0, Math.max(0, liste.length * 46 - 640)], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <div style={{ position: "absolute", left: 160, top: 150, fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{t(dil, "Automatic model tests (Python, run before rendering)", "Otomatik model testleri (Python, render'dan önce)")}</div>
      <div style={{ position: "absolute", left: 160, top: 210, width: 1600, height: 640, overflow: "hidden" }}>
        <div style={{ translate: `0px ${-kay}px` }}>
          {liste.map((x, i) => (
            <div key={i} style={{ opacity: ac(f, 10 + i * 3, 10), display: "flex", gap: 20, height: 46, alignItems: "center", fontFamily: MONO, fontSize: 22, color: tema.metin, whiteSpace: "nowrap" }}>
              <span style={{ color: x.gecti ? YESIL : "#ff7a6a", width: 70 }}>{x.gecti ? t(dil, "PASS", "GEÇTİ") : t(dil, "FAIL", "KALDI")}</span>
              <span style={{ fontFamily: BASLIK }}>{t(dil, x.ad_en, x.ad)}</span><span style={{ color: tema.ikincil }}>{t(dil, x.detay_en, x.detay)}</span>
            </div>
          ))}
        </div>
      </div>
      <div style={{ position: "absolute", left: 160, top: 890, fontFamily: MONO, fontSize: 40, fontWeight: 600, color: YESIL }}>{gecen}/{liste.length}</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Kapanış (tam video)
export const KapanisTamSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 1);
  const z = interpolate(f, [0, sure], [3.2, 2.4], kis);
  const a = ac(f, sure * 0.45, 20), b = ac(f, sure * 0.7, 20);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <JupUzay konum={[0, 0.2, z]} hedef={[0, 0, 0]} kayma={f * 0.0004} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,7,12,0.85) 0%, rgba(5,7,12,0) 35%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 80, textAlign: "center", textShadow: "0 2px 12px rgba(0,0,0,0.9)" }}>
        <div style={{ fontFamily: BASLIK, fontSize: 56, fontWeight: 600, color: tema.metin, opacity: a }}>{t(dil, "Jupiter does not have a floor.", "Jüpiter'in tabanı yok.")}</div>
        <div style={{ fontFamily: BASLIK, fontSize: 28, color: tema.ikincil, marginTop: 16, opacity: b }}>{t(dil, "We don't guess. We compute.", "Tahmin etmiyoruz. Hesaplıyoruz.")}</div>
      </div>
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ right: 60, top: 50 }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Enerji (tam): önce E ∝ v² eğrisi, sonra karelerle ×584
export const EnerjiTamSahnesi: React.FC<SahneProps> = (p) => {
  const { sure, dil, tema } = p;
  const f = useCurrentFrame();
  const kKare = useSoz(["square", "karesi"], p.sure, sure * 0.18);
  const kTnt = useSoz(["three", "uc"], sure, sure * 0.3);
  const kAlti = useSoz(["nearly", "alti"], sure, sure * 0.6);
  const G = { x: 1120, y: 300, w: 640, h: 420 }; const vMax = 60, eMax = 1.8;
  const gx = (v: number) => G.x + (v / vMax) * G.w, gy = (e: number) => G.y + G.h - (e / eMax) * G.h;
  const E = (v: number) => (v * 1e3) ** 2 / 2 / 1e9; // GJ/kg
  const nok: number[][] = []; for (let i = 0; i <= 120; i++) { const v = (i / 120) * vMax; nok.push([gx(v), gy(E(v))]); }
  const ciz = interpolate(f, [8, 8 + 60], [2, nok.length], kis);
  const v2 = M.io_varis_hizi_kms.deger, v1 = v2 / 2;
  const panel = 1 - ac(f, kAlti - 20, 18);
  return (
    <AbsoluteFill>
      <EnerjiSahnesi {...p} />
      <AbsoluteFill style={{ opacity: panel }}>
        <AbsoluteFill style={{ background: tema.zemin, left: 1000, top: 200, width: 920, height: 640 }} />
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <line x1={G.x} y1={G.y + G.h} x2={G.x + G.w} y2={G.y + G.h} stroke={tema.cizgi} strokeWidth={1.5} />
          <line x1={G.x} y1={G.y} x2={G.x} y2={G.y + G.h} stroke={tema.cizgi} strokeWidth={1.5} />
          {[0, 20, 40, 60].map((v) => <text key={v} x={gx(v)} y={G.y + G.h + 30} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{v}</text>)}
          {[0, 0.5, 1, 1.5].map((e) => <text key={e} x={G.x - 12} y={gy(e) + 7} textAnchor="end" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{sayi(e, dil, 1)}</text>)}
          <text x={G.x + G.w / 2} y={G.y + G.h + 66} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Speed (km/s)", "Hız (km/s)")}</text>
          <text x={G.x - 50} y={G.y - 28} fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Energy per kg (GJ) · E = v²/2", "Kg başına enerji (GJ) · E = v²/2")}</text>
          <path d={yol(nok.slice(0, Math.floor(ciz)))} fill="none" stroke={KREM} strokeWidth={4} />
          <g opacity={ac(f, kKare)}>
            {[[v1, MAVI, "×1"], [v2, TURUNCU, "×4"]].map(([v, r, y]) => (
              <g key={String(y)}>
                <line x1={gx(v as number)} y1={gy(0)} x2={gx(v as number)} y2={gy(E(v as number))} stroke={r as string} strokeDasharray="5 6" strokeWidth={2} />
                <line x1={G.x} y1={gy(E(v as number))} x2={gx(v as number)} y2={gy(E(v as number))} stroke={r as string} strokeDasharray="5 6" strokeWidth={2} />
                <circle cx={gx(v as number)} cy={gy(E(v as number))} r={9} fill={r as string} />
                <text x={gx(v as number) - 16} y={gy(E(v as number)) - 18} textAnchor="end" fill={r as string} fontFamily={MONO} fontSize={26}>{sayi(v as number, dil, 1)} km/s · {y}</text>
              </g>
            ))}
          </g>
        </svg>
        <div style={{ position: "absolute", left: 120, top: 480, opacity: ac(f, kTnt) }}>
          <div style={{ fontFamily: BASLIK, fontSize: 24, color: tema.ikincil }}>{t(dil, "vs. 1 kg of TNT", "1 kg TNT'ye göre")}</div>
          <div style={{ fontFamily: MONO, fontSize: 52, fontWeight: 600, color: tema.metin }}>× {sayi(M.tnt_kat.deger, dil)}</div>
          <SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} />
        </div>
      </AbsoluteFill>
      <div style={{ position: "absolute", left: G.x, top: G.y + G.h + 90, opacity: panel * ac(f, kKare) }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /></div>
    </AbsoluteFill>
  );
};

export const SAHNE_U3_TAM: Record<string, React.FC<SahneProps>> = {
  buyukluk: BuyuklukSahnesi, enerji: EnerjiTamSahnesi, manzara: ManzaraSahnesi, kacis: KacisSahnesi, donen: DonenSahnesi, sure: SureSahnesi,
  bulut: BulutSahnesi, limit: LimitSahnesi, derin: IsinmaSahnesi, sessiz: SessizSahnesi, superkritik: SuperkritikSahnesi,
  ic: IcSahnesi, agirlik: AgirlikSahnesi, liste: ListeSahnesi, nasil: NasilSahnesi, kapanis: KapanisTamSahnesi,
};
// Kullanılmayan dışa aktarmaları ağaç sallamada tutma (DUS ileride manzara için)
void DUS;
