// U4 "What If the Sun Vanished?" sahneleri. Bütün sayılar src/veri/u4_modeller.json'dan (hesap/u4_modeller.py).
// Ölçekler: güneş sistemi şemaları ya doğrusal (iç gezegenler) ya logaritmik eksenli; Ay–Dünya uzaklığı görünürlük için büyütülür (CANLANDIRMA).
import { ThreeCanvas } from "@remotion/three";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { useSolma } from "../../kit/efekt";
import { SinifRozeti } from "../../kit/hud";
import { Kamera } from "../../kit/kamera";
import { BASLIK, MONO } from "../../kit/stil";
import { DUNYA_DOKU, useDokularHazir } from "../../kit/uzay/dokular";
import { Dunya } from "../../kit/uzay/Dunya";
import { Yildizlar } from "../../kit/uzay/Yildizlar";
import { sayi, SahneProps } from "../u1/ortak";
import { Etiket, kis } from "../u2/Sahneler";
import { Rozet, t, useSoz, Yazi } from "../u3/Sahneler";
import veri from "../../veri/u4_modeller.json";

export const M = veri;
export const SICAK = "#ffcf7a", MAVI = "#5fd4ff", KREM = "#fff6e0", BUZ = "#bfe6ff", KIRMIZI = "#ff7a6a";
export const ac = (f: number, k: number, d = 12) => interpolate(f, [k, k + d], [0, 1], kis);
export const yol = (n: number[][]) => n.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");
const sure2 = (sn: number) => `${Math.floor(sn / 60)}:${String(Math.floor(sn % 60)).padStart(2, "0")}`;

/** 3D Dünya: pozlama 0'a inerken Güneş ışığı kesilir; 'yildiz' çok zayıf yıldız ışığı (CANLANDIRMA). */
export const DunyaUzay: React.FC<{ pozlama: number; donus: number; uzak?: number; x?: number; atmosfer?: number }> = ({ pozlama, donus, uzak = 3.2, x = 0, atmosfer = 0.9 }) => {
  const { width, height } = useVideoConfig();
  const hazir = useDokularHazir([DUNYA_DOKU]);
  if (!hazir) return null;
  return (
    <ThreeCanvas width={width} height={height}>
      <Kamera konum={[x, 0.25, uzak]} hedef={[x, 0, 0]} fov={40} />
      <Yildizlar parlaklik={0.9} />
      <Dunya gunesYon={[1, 0.2, 0.6]} ayKonum={[60, 0, 0]} donus={donus} pozlama={pozlama} atmosfer={atmosfer * Math.min(1, pozlama * 1.5)} />
    </ThreeCanvas>
  );
};

/** Güneş parıltısı (SVG). g: 0..1 görünürlük */
const GunesDisk: React.FC<{ x: number; y: number; r: number; g: number }> = ({ x, y, r, g }) => (
  <g opacity={g}>
    <defs>
      <radialGradient id="gp"><stop offset="0%" stopColor="#fff8e0" /><stop offset="35%" stopColor="#ffd27a" stopOpacity={0.9} /><stop offset="100%" stopColor="#ff9a3a" stopOpacity={0} /></radialGradient>
    </defs>
    <circle cx={x} cy={y} r={r * 4} fill="url(#gp)" />
    <circle cx={x} cy={y} r={r} fill="#fff4d0" />
  </g>
);

// ---------------------------------------------------------------- 1. Kanca: son ışığın cephesi
export const KancaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const sx = 330, sy = 540, ex = 1500;                 // Güneş ve Dünya (1 AU = 1170 px, doğrusal)
  const kYok = Math.round(sure * 0.12);
  const kVar = Math.round(sure * 0.82);                  // cephe Dünya'ya varır
  const tsn = interpolate(f, [kYok, kVar], [0, M.isik_suresi_sn.deger], kis);
  const r = (tsn / M.isik_suresi_sn.deger) * (ex - sx);
  const gunes = 1 - ac(f, kYok, 6);
  const karanlik = ac(f, kVar, 4);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs>
          <radialGradient id="isikAlan" cx={sx} cy={sy} r={1700} gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#ffcf7a" stopOpacity={0.22} /><stop offset="100%" stopColor="#ffcf7a" stopOpacity={0.04} />
          </radialGradient>
          <mask id="cephe"><rect width={1920} height={1080} fill="white" /><circle cx={sx} cy={sy} r={f >= kYok ? r : 0} fill="black" /></mask>
        </defs>
        <rect width={1920} height={1080} fill="url(#isikAlan)" mask="url(#cephe)" />
        {f >= kYok && <circle cx={sx} cy={sy} r={r} fill="none" stroke={SICAK} strokeOpacity={0.55} strokeWidth={2} strokeDasharray="4 10" />}
        <circle cx={sx} cy={sy} r={ex - sx} fill="none" stroke="rgba(238,243,250,0.18)" strokeWidth={1.5} />
        <GunesDisk x={sx} y={sy} r={34} g={gunes} />
        {gunes < 1 && <circle cx={sx} cy={sy} r={34} fill="none" stroke="rgba(238,243,250,0.35)" strokeDasharray="3 6" />}
        <circle cx={ex} cy={sy} r={16} fill={karanlik > 0 ? `rgb(${40 - 30 * karanlik},${90 - 75 * karanlik},${160 - 140 * karanlik})` : "#4f8fe0"} />
        <path d={`M ${ex} ${sy - 16} A 16 16 0 0 0 ${ex} ${sy + 16} Z`} fill="#05070c" opacity={0.75 * (1 - karanlik)} />
        <text x={ex} y={sy + 54} textAnchor="middle" fill={tema.metin} fontFamily={BASLIK} fontSize={26}>{t(dil, "Earth", "Dünya")}</text>
        <text x={sx} y={sy + 90} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={24}>{t(dil, "the Sun", "Güneş")}</text>
      </svg>
      <div style={{ position: "absolute", left: 120, top: 110, opacity: ac(f, kYok) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 26, color: tema.ikincil }}>{t(dil, "Time since the Sun vanished", "Güneş yok olalı")}</div>
        <div style={{ fontFamily: MONO, fontSize: 92, fontWeight: 600, color: karanlik > 0.5 ? KIRMIZI : tema.metin }}>{sure2(tsn)}</div>
        <SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} />
      </div>
      <Yazi x={120} y={960} boy={22} renk={tema.ikincil} o={ac(f, kYok + 20)}>{t(dil, "Distances to scale · time sped up · dashed ring = the last light", "Uzaklıklar ölçekli · zaman hızlandırıldı · kesik halka = son ışık")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 2. Kurallar
export const KurallarSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kIsik = useSoz(["light", "isig"], sure, sure * 0.2);
  const kCekim = useSoz(["gravity", "cekim"], sure, sure * 0.3);
  const kEtiket = useSoz(["labelled", "etiketli"], sure, sure * 0.85);
  const kart = (giris: number, ust: string, alt: string, y: number) => (
    <div style={{ position: "absolute", left: 120, top: y, opacity: ac(f, giris), translate: `0px ${(1 - ac(f, giris)) * 14}px` }}>
      <div style={{ fontFamily: BASLIK, fontSize: 44, fontWeight: 600, color: tema.metin }}>{ust}</div>
      <div style={{ fontFamily: BASLIK, fontSize: 24, color: tema.ikincil, maxWidth: 620 }}>{alt}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <DunyaUzay pozlama={1} donus={f * 0.002} uzak={3.4} x={-0.9} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(5,7,12,0.9) 0%, rgba(5,7,12,0.5) 45%, rgba(5,7,12,0) 70%)" }} />
      {kart(kIsik, t(dil, "Light: gone", "Işık: yok"), t(dil, "the last photons are still on their way", "son fotonlar hâlâ yolda"), 260)}
      {kart(kCekim, t(dil, "Gravity: gone", "Çekim: yok"), t(dil, "the change spreads at the speed of light (general relativity, GW170817)", "değişim ışık hızında yayılır (genel görelilik, GW170817)"), 420)}
      <div style={{ position: "absolute", left: 120, top: 620, opacity: ac(f, kEtiket), display: "flex", gap: 12, flexWrap: "wrap", width: 700 }}>
        {(["OLCUM", "ANALITIK", "SAYISAL", "OLCEKLEME", "GORSEL"] as const).map((s) => <SinifRozeti key={s} sinif={s} dil={dil} tema={tema} />)}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 3. Işık: kim ne zaman kararır (log zaman)
export const IsikSahnesi: React.FC<SahneProps & { tam?: boolean }> = ({ sure, dil, tema, tam = false }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kAy0 = useSoz(["moon", "ay"], sure, sure * 0.3);
  const kAy = tam ? 8 : kAy0;
  // Tam sürüm: her gezegen anlatıda adı geçince belirir (sıra sabit, hook sırası değişmez)
  const kAd = [useSoz(["mars"], sure, sure * 0.3), useSoz(["jupiter"], sure, sure * 0.45), useSoz(["saturn", "saturn"], sure, sure * 0.55),
    useSoz(["neptune", "neptun"], sure, sure * 0.65), useSoz(["neptune", "neptun"], sure, sure * 0.65)];
  const kJup = useSoz(["jupiter", "jupiter"], sure, sure * 0.6);
  const G = { x: 330, y: 250, w: 1300 };
  const lmin = Math.log10(0.5), lmax = Math.log10(12 * 3600);
  const gx = (sn: number) => G.x + ((Math.log10(sn) - lmin) / (lmax - lmin)) * G.w;
  const gz = M.gezegen_karartma_dk.deger as Record<string, number[]>;
  const ad = (k: string) => (dil === "tr" ? k : ({ Merkür: "Mercury", Venüs: "Venus", Mars: "Mars", Jüpiter: "Jupiter", Satürn: "Saturn", Uranüs: "Uranus", Neptün: "Neptune", Plüton: "Pluto" } as Record<string, string>)[k]);
  const satir = ["Mars", "Jüpiter", "Satürn", "Uranüs", "Neptün"];
  const sup = interpolate(f, [kAy - 10, sure * 0.95], [lmin, lmax], kis);
  const tick = [[1, "1 s"], [60, "1 min"], [600, "10 min"], [3600, "1 h"], [6 * 3600, "6 h"]] as [number, string][];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={G.x} y={120} boy={30} renk={tema.metin} o={tam ? ac(f, 84) : 1}>{t(dil, "Goes dark, counted from the moment Earth goes dark", "Kararma anı, Dünya'nın karardığı andan itibaren")}</Yazi>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ left: G.x, top: 168 }} o={tam ? ac(f, 84) : 1} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={G.x} y1={G.y + 640} x2={G.x + G.w} y2={G.y + 640} stroke={tema.cizgi} strokeWidth={1.5} />
        {tick.map(([s, l]) => (
          <g key={l}><line x1={gx(s)} y1={G.y} x2={gx(s)} y2={G.y + 640} stroke="rgba(238,243,250,0.08)" />
            <text x={gx(s)} y={G.y + 676} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={22}>{dil === "tr" ? l.replace("min", "dk").replace(" h", " sa").replace(" s", " sn") : l}</text></g>
        ))}
        <line x1={gx(10 ** sup)} y1={G.y - 10} x2={gx(10 ** sup)} y2={G.y + 640} stroke={SICAK} strokeWidth={2} strokeDasharray="4 8" opacity={ac(f, kAy - 10)} />
        {/* Ay */}
        <g opacity={ac(f, kAy)}>
          <text x={G.x - 20} y={G.y + 50} textAnchor="end" fill={tema.metin} fontFamily={BASLIK} fontSize={28}>{t(dil, "Moon", "Ay")}</text>
          <circle cx={gx(M.ay_karartma_sn.deger)} cy={G.y + 40} r={10} fill={KREM} />
          <text x={gx(M.ay_karartma_sn.deger) + 22} y={G.y + 50} fill={KREM} fontFamily={MONO} fontSize={24}>≤ {sayi(M.ay_karartma_sn.deger, dil, 1)} {t(dil, "s", "sn")}</text>
        </g>
        {satir.map((k, i) => {
          const [a, b] = gz[k]; const y = G.y + 140 + i * 110; const g0 = tam ? kAd[i] : Math.max(kAy + 15 + i * 6, k === "Jüpiter" ? kJup : 0);
          return (
            <g key={k} opacity={ac(f, g0)}>
              <text x={G.x - 20} y={y + 10} textAnchor="end" fill={k === "Jüpiter" ? SICAK : tema.metin} fontFamily={BASLIK} fontSize={28}>{ad(k)}</text>
              <rect x={gx(a * 60)} y={y - 12} width={gx(b * 60) - gx(a * 60)} height={24} rx={6} fill={k === "Jüpiter" ? SICAK : MAVI} opacity={0.8} />
              <text x={gx(b * 60) + 16} y={y + 9} fill={tema.ikincil} fontFamily={MONO} fontSize={22}>{sayi(a, dil, 0)}–{sayi(b, dil, 0)} {t(dil, "min", "dk")}</text>
            </g>
          );
        })}
      </svg>
      <Yazi x={tam ? G.x + 210 : G.x} y={tam ? 172 : G.y + 710} boy={21} renk={tema.ikincil} o={tam ? ac(f, 84) : 1}>{t(dil, "Range: planet nearest to us (opposition) → behind the Sun (conjunction). Log time scale.", "Aralık: gezegen bize en yakın (karşı konum) → Güneş'in arkasında (kavuşum). Logaritmik zaman ekseni.")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 4. Yörünge: düz çizgide kaçış
export const YorungeSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kDuz = useSoz(["straight", "duz"], sure, sure * 0.4);
  const kAy = useSoz(["moon", "ay"], sure, sure * 0.8);
  const sx = 760, sy = 560, R = 330;
  const w0 = -Math.PI / 2 - 0.9;                               // başlangıç açısı
  const yorunge = interpolate(f, [0, kDuz], [0, 0.9], kis);     // yay boyunca
  const duz = interpolate(f, [kDuz, sure], [0, 1.25], kis);      // teğet boyunca (R birimi)
  const a = w0 + yorunge;
  const ex0 = sx + R * Math.cos(a), ey0 = sy + R * Math.sin(a);
  const tx = -Math.sin(a), ty = Math.cos(a);
  const ex = ex0 + tx * duz * R, ey = ey0 + ty * duz * R;
  const ayA = f * 0.12; const ayR = 46;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <circle cx={sx} cy={sy} r={R} fill="none" stroke="rgba(238,243,250,0.25)" strokeDasharray="6 10" strokeWidth={2} />
        <circle cx={sx} cy={sy} r={22} fill="none" stroke="rgba(238,243,250,0.4)" strokeDasharray="3 6" />
        <text x={sx} y={sy + 60} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "where the Sun was", "Güneş'in olduğu yer")}</text>
        <line x1={ex0} y1={ey0} x2={ex0 + tx * 1.3 * R} y2={ey0 + ty * 1.3 * R} stroke={SICAK} strokeWidth={2} strokeDasharray="8 8" opacity={ac(f, kDuz)} />
        <circle cx={ex} cy={ey} r={14} fill="#3a6fb8" />
        <circle cx={ex + ayR * Math.cos(ayA)} cy={ey + ayR * Math.sin(ayA)} r={5} fill={KREM} opacity={ac(f, kAy)} />
        <circle cx={ex} cy={ey} r={ayR} fill="none" stroke="rgba(255,246,224,0.25)" opacity={ac(f, kAy)} />
      </svg>
      <Etiket ust={t(dil, "Earth's speed, unchanged", "Dünya'nın hızı, değişmeden")} deger={`${sayi(M.yorunge_hizi_kms.deger, dil, 2)} km/s`} alt={t(dil, `= ${sayi(M.gunluk_yol_milyon_km.deger, dil, 2)} million km per day`, `= günde ${sayi(M.gunluk_yol_milyon_km.deger, dil, 2)} milyon km`)} sinif="ANALITIK" dil={dil} tema={tema} giris={kDuz} stil={{ left: 1280, top: 220 }} boy={56} />
      <Etiket ust={t(dil, "The Moon stays with us", "Ay bizimle kalır")} deger={`${sayi(1.02, dil, 2)} < ${sayi(M.ay_kacis_kms.deger, dil, 2)} km/s`} alt={t(dil, "its speed is below Earth's escape speed at its distance", "hızı, o uzaklıkta Dünya'dan kaçış hızının altında")} sinif="ANALITIK" dil={dil} tema={tema} giris={kAy} stil={{ left: 1280, top: 560 }} boy={44} />
      <Yazi x={120} y={980} boy={21} renk={tema.ikincil}>{t(dil, "Moon distance exaggerated for visibility", "Ay uzaklığı görünürlük için büyütüldü")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 5. Soğuma eğrisi
export const SogumaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kKara = useSoz(["land", "kara"], sure, sure * 0.2);
  const kAy = useSoz(["month", "ay"], sure, sure * 0.4);
  const kYil = useSoz(["year", "yil"], sure, sure * 0.6);
  const S = M.seri.deger;
  const G = { x: 260, y: 170, w: 1080, h: 640 };
  const dmin = Math.log10(1), dmax = Math.log10(S.gun[S.gun.length - 1]);
  const gx = (d: number) => G.x + ((Math.log10(Math.max(d, 1)) - dmin) / (dmax - dmin)) * G.w;
  const gy = (c: number) => G.y + ((20 - c) / 180) * G.h;
  const idx = S.gun.map((d, i) => [d, i] as const).filter(([d]) => d >= 1);
  const ciz = interpolate(f, [kKara - 10, sure * 0.75], [0, 1], kis);
  const kes = (k: keyof typeof S) => idx.filter((_, j) => j <= ciz * (idx.length - 1)).map(([d, i]) => [gx(d), gy((S[k] as number[])[i])]);
  const bant = idx.map(([d, i]) => [gx(d), gy(S.kuresel_H200[i])]).concat(idx.slice().reverse().map(([d, i]) => [gx(d), gy(S.kuresel_H30[i])]));
  const yil = 365.25;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {[20, 0, -50, -100, -150].map((c) => <g key={c}><line x1={G.x} y1={gy(c)} x2={G.x + G.w} y2={gy(c)} stroke={c === 0 ? MAVI : "rgba(238,243,250,0.08)"} strokeDasharray={c === 0 ? "6 8" : undefined} />
          <text x={G.x - 14} y={gy(c) + 7} textAnchor="end" fill={c === 0 ? MAVI : tema.ikincil} fontFamily={MONO} fontSize={20}>{c > 0 ? "+" : ""}{c} °C</text></g>)}
        {[[1, t(dil, "1 day", "1 gün")], [7, t(dil, "1 week", "1 hafta")], [30, t(dil, "1 month", "1 ay")], [yil, t(dil, "1 year", "1 yıl")], [8 * yil * 0.93, t(dil, "8 years", "8 yıl")]].map(([d, l]) => (
          <text key={String(l)} x={gx(d as number)} y={G.y + G.h + 34} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{l}</text>))}
        <path d={yol(bant) + " Z"} fill="rgba(255,181,71,0.12)" opacity={ac(f, kYil)} />
        <path d={yol(kes("kara"))} fill="none" stroke={KIRMIZI} strokeWidth={3} />
        <path d={yol(kes("okyanus"))} fill="none" stroke={MAVI} strokeWidth={3} />
        <path d={yol(kes("kuresel"))} fill="none" stroke={KREM} strokeWidth={5} />
        <g opacity={ac(f, kKara)}>
          <circle cx={gx(M.kara_donma_gun.deger)} cy={gy(0)} r={9} fill={KIRMIZI} />
          <text x={gx(M.kara_donma_gun.deger)} y={gy(0) - 20} textAnchor="middle" fill={KIRMIZI} fontFamily={MONO} fontSize={22}>~{sayi(M.kara_donma_gun.deger, dil, 0)} {t(dil, "days", "gün")}</text>
        </g>
        <g opacity={ac(f, kAy)}>
          <circle cx={gx(M.kuresel_donma_gun.deger)} cy={gy(0)} r={9} fill={KREM} />
          <text x={gx(M.kuresel_donma_gun.deger) + 14} y={gy(0) + 34} fill={KREM} fontFamily={MONO} fontSize={22}>{M.kuresel_donma_gun_aralik.deger[0]}–{M.kuresel_donma_gun_aralik.deger[1]} {t(dil, "days", "gün")}</text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: 1400, top: 200, width: 460, fontFamily: BASLIK, fontSize: 24, color: tema.metin, lineHeight: 1.7 }}>
        <div><span style={{ color: KIRMIZI }}>━</span> {t(dil, "land surface", "kara yüzeyi")}</div>
        <div><span style={{ color: MAVI }}>━</span> {t(dil, "ocean surface (70 m mixed layer)", "okyanus yüzeyi (70 m karışık katman)")}</div>
        <div><span style={{ color: KREM }}>━</span> {t(dil, "global average", "küresel ortalama")}</div>
        <div style={{ opacity: ac(f, kYil) }}><span style={{ color: "#ffb547" }}>▮</span> {t(dil, "if the ocean mixes 30–200 m", "okyanus 30–200 m karışırsa")}</div>
        <div style={{ marginTop: 16 }}><SinifRozeti sinif="OLCEKLEME" dil={dil} tema={tema} /></div>
        <div style={{ fontSize: 20, color: tema.ikincil, marginTop: 10 }}>{t(dil, "No winds, clouds or snow in the model. Order of magnitude only.", "Modelde rüzgâr, bulut, kar yok. Yalnızca büyüklük mertebesi.")}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 6. Sekiz yıl sonra
export const SekizSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kPluto = useSoz(["pluto", "pluton"], sure, sure * 0.3);
  const kYuzey = useSoz(["surface", "yuzey"], sure, sure * 0.55);
  const kBuz = useSoz(["ice", "buz"], sure, sure * 0.8);
  const X = { x: 160, w: 1600, y: 300 }; const amax = 55;
  const gx = (au: number) => X.x + (au / amax) * X.w;
  const uz = M.uzaklik_8yil_au.deger;
  const p = interpolate(f, [0, kPluto + 30], [1, uz], kis);
  const yorunge: [string, string, number][] = [["Jupiter", "Jüpiter", 5.2], ["Saturn", "Satürn", 9.57], ["Uranus", "Uranüs", 19.2], ["Neptune", "Neptün", 30.2], ["Pluto", "Plüton", 39.5]];
  const h = M.buz_m.deger["8_yil"];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={gx(0)} y1={X.y} x2={gx(amax)} y2={X.y} stroke={tema.cizgi} strokeWidth={1.5} />
        {yorunge.map(([en, tr, au]) => (
          <g key={en}><line x1={gx(au)} y1={X.y - 30} x2={gx(au)} y2={X.y + 30} stroke="rgba(238,243,250,0.45)" />
            <text x={gx(au)} y={X.y - 44} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, en, tr)}</text></g>
        ))}
        <circle cx={gx(0)} cy={X.y} r={8} fill="none" stroke="rgba(238,243,250,0.5)" strokeDasharray="2 4" />
        <line x1={gx(1)} y1={X.y} x2={gx(p)} y2={X.y} stroke={SICAK} strokeWidth={4} />
        <circle cx={gx(p)} cy={X.y} r={12} fill="#2a4d7e" stroke={KREM} strokeWidth={2} />
        <text x={gx(p)} y={X.y + 60} textAnchor="middle" fill={KREM} fontFamily={MONO} fontSize={26}>{sayi(p, dil, 1)} AU</text>
        <text x={gx(0)} y={X.y + 60} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>0</text>
      </svg>
      <Etiket ust={t(dil, "After 8 years", "8 yıl sonra")} deger={`${sayi(M.uzaklik_8yil_milyar_km.deger, dil, 1)} ${t(dil, "billion km", "milyar km")}`} alt={t(dil, `Pluto's average orbit crossed on day ${sayi(M.gecis_gun.deger["Plüton"], dil)}`, `Plüton'un ortalama yörüngesi ${sayi(M.gecis_gun.deger["Plüton"], dil)}. günde geçildi`)} sinif="ANALITIK" dil={dil} tema={tema} giris={kPluto} stil={{ left: 160, top: 470 }} boy={52} />
      <Etiket ust={t(dil, "Average surface", "Ortalama yüzey")} deger={`≈ ${sayi(M.kuresel_C.deger["8_yil"], dil)} °C`} alt={t(dil, "rough model", "kaba model")} sinif="OLCEKLEME" dil={dil} tema={tema} giris={kYuzey} stil={{ left: 760, top: 470 }} boy={52} />
      <div style={{ position: "absolute", left: 1320, top: 470, opacity: ac(f, kBuz) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 28, color: tema.ikincil }}>{t(dil, "Ocean ice", "Okyanus buzu")}</div>
        <svg width={460} height={330}>
          <rect x={0} y={20} width={460} height={70} fill={BUZ} opacity={0.85} />
          <rect x={0} y={90} width={460} height={240} fill="rgba(40,90,160,0.6)" />
          <text x={16} y={64} fill="#05070c" fontFamily={MONO} fontSize={28} fontWeight={600}>≈ {sayi(h, dil, 0)} m</text>
          <text x={16} y={140} fill={KREM} fontFamily={BASLIK} fontSize={22}>{t(dil, "liquid ocean · avg. depth 3.7 km", "sıvı okyanus · ort. derinlik 3,7 km")}</text>
          <text x={16} y={318} fill={tema.ikincil} fontFamily={BASLIK} fontSize={18}>{t(dil, "not to scale", "ölçeksiz")}</text>
        </svg>
        <SinifRozeti sinif="OLCEKLEME" dil={dil} tema={tema} />
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 7. Kapanış: karanlıkta dönen Dünya
export const KapanisSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 20);
  const kKat = useSoz(["three", "uc"], sure, sure * 0.25);
  const kSon = useSoz(["spinning", "donmeye"], sure, sure * 0.7);
  const poz = interpolate(f, [0, kSon], [0.22, 0.06], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <DunyaUzay pozlama={poz} donus={f * 0.004} uzak={3.0} atmosfer={0.6} />
      <Etiket ust={t(dil, "Earth's own heat vs. sunlight", "Dünya'nın kendi ısısı / güneş ışığı")} deger={`1 / ${sayi(M.gunes_jeotermal_kat.deger, dil)}`} alt={t(dil, `${sayi(M.jeotermal_mW.deger, dil, 0)} mW/m² from inside · 47 TW (Davies 2010)`, `içeriden ${sayi(M.jeotermal_mW.deger, dil, 0)} mW/m² · 47 TW (Davies 2010)`)} sinif="ANALITIK" dil={dil} tema={tema} giris={kKat} stil={{ left: 120, top: 180 }} boy={56} />
      <Yazi x={960} y={880} hiza="center" gen={1400} boy={46} renk={tema.metin} o={ac(f, kSon + 10, 20)}>{t(dil, "No sunrise. Ever again.", "Bir daha hiç gün doğmadan.")}</Yazi>
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ right: 120, top: 120 }} o={ac(f, 20)} />
    </AbsoluteFill>
  );
};

export const SAHNE_U4: Record<string, React.FC<SahneProps>> = {
  kanca: KancaSahnesi, kurallar: KurallarSahnesi, isik: IsikSahnesi, yorunge: YorungeSahnesi,
  soguma: SogumaSahnesi, sekiz: SekizSahnesi, kapanis: KapanisSahnesi,
};
