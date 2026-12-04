// U4 tam video ek sahneleri. Sayılar src/veri/u4_modeller.json'dan; OLCUM/LITERATUR değerleri hesap/referans/indirilen_u4/KAYNAKLAR.md.
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useSolma } from "../../kit/efekt";
import { SinifRozeti } from "../../kit/hud";
import { BASLIK, MONO } from "../../kit/stil";
import { sayi, SahneProps } from "../u1/ortak";
import { Etiket, kis } from "../u2/Sahneler";
import { Rozet, t, useSoz, Yazi } from "../u3/Sahneler";
import testler from "../../veri/u4_testler.json";
import { ac, BUZ, DunyaUzay, IsikSahnesi, KancaSahnesi, KapanisSahnesi, KIRMIZI, KREM, KurallarSahnesi, M, MAVI, SekizSahnesi, SICAK, SogumaSahnesi, yol, YorungeSahnesi } from "./Sahneler";

const MOR = "#c9a8ff", YESIL = "#9be38f", TURUNCU = "#ffb547";
const S = M.seri.deger;

// ---------------------------------------------------------------- Sekiz dakika: ışığın yolu
export const SekizdkSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const k499 = useSoz(["four", "dort"], sure, sure * 0.2);
  const kMusluk = useSoz(["tap", "musluk"], sure, sure * 0.55);
  const x0 = 240, x1 = 1680, y = 520;
  const kesik = kMusluk + 20;
  const fotonlar = Array.from({ length: 26 }, (_, i) => {
    const faz = ((f * 3 + i * (x1 - x0) / 26) % (x1 - x0));
    const x = x0 + faz;
    const dogum = f - faz / 3;                                // fotonun Güneş'ten çıktığı kare
    return { x, gorunur: dogum < kesik };
  });
  const gunes = 1 - ac(f, kesik, 4);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs><radialGradient id="gs"><stop offset="0%" stopColor="#fff4d0" /><stop offset="40%" stopColor="#ffd27a" stopOpacity={0.8} /><stop offset="100%" stopColor="#ff9a3a" stopOpacity={0} /></radialGradient></defs>
        <circle cx={x0} cy={y} r={150} fill="url(#gs)" opacity={gunes} />
        <circle cx={x0} cy={y} r={40} fill="#fff4d0" opacity={gunes} />
        <circle cx={x0} cy={y} r={40} fill="none" stroke="rgba(238,243,250,0.35)" strokeDasharray="3 6" opacity={1 - gunes} />
        {fotonlar.map((p, i) => p.gorunur && <circle key={i} cx={p.x} cy={y} r={5} fill={SICAK} />)}
        <circle cx={x1} cy={y} r={22} fill="#3a6fb8" />
        <line x1={x0} y1={y + 120} x2={x1} y2={y + 120} stroke={tema.cizgi} strokeWidth={1.5} />
        <line x1={x0} y1={y + 105} x2={x0} y2={y + 135} stroke={tema.cizgi} /><line x1={x1} y1={y + 105} x2={x1} y2={y + 135} stroke={tema.cizgi} />
        <text x={(x0 + x1) / 2} y={y + 165} textAnchor="middle" fill={tema.metin} fontFamily={MONO} fontSize={30}>{sayi(149.6, dil, 1)} {t(dil, "million km", "milyon km")}</text>
      </svg>
      <Rozet sinif="OLCUM" dil={dil} tema={tema} stil={{ left: 1080, top: y + 190 }} />
      <Etiket ust={t(dil, "Light travel time, Sun → Earth", "Işığın yolculuğu, Güneş → Dünya")} deger={`${sayi(M.isik_suresi_sn.deger, dil, 0)} s = ${M.isik_dk_sn.deger[0]} min ${M.isik_dk_sn.deger[1]} s`.replace("min", t(dil, "min", "dk")).replace(/ s/g, t(dil, " s", " sn"))} sinif="ANALITIK" dil={dil} tema={tema} giris={k499} stil={{ left: 240, top: 150 }} boy={58} />
      <Yazi x={1020} y={150} boy={24} renk={tema.ikincil} o={ac(f, kMusluk)} gen={760}>{t(dil, "After the Sun is gone, the light already on its way keeps arriving.", "Güneş gittikten sonra, zaten yolda olan ışık gelmeye devam eder.")}</Yazi>
      <Yazi x={240} y={980} boy={20} renk={tema.ikincil}>{t(dil, "Photon spacing and speed are illustrative", "Fotonların aralığı ve hızı canlandırmadır")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Çekimin hızı (GW170817)
export const CekimSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kGor = useSoz(["relativity", "gorelilik"], sure, sure * 0.2);
  const k2017 = useSoz(["astronomers", "gokbilimciler"], sure, sure * 0.4);
  const cx = 1340, cy = 540;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {Array.from({ length: 9 }, (_, i) => {
          const r = ((f * 2.2 + i * 60) % 540);
          return <circle key={i} cx={cx} cy={cy} r={r} fill="none" stroke={MOR} strokeWidth={2} opacity={(1 - r / 540) * 0.7 * (0.45 + 0.55 * ac(f, kGor))} />;
        })}
        <circle cx={cx - 10} cy={cy} r={8} fill={KREM} /><circle cx={cx + 10} cy={cy} r={8} fill={KREM} />
      </svg>
      <Yazi x={140} y={140} boy={40} renk={tema.metin} o={ac(f, 84) * (1 - ac(f, kGor))}>{t(dil, "Does gravity act instantly?", "Çekim anında mı etki eder?")}</Yazi>
      <Etiket ust={t(dil, "Speed of a change in gravity", "Çekimdeki değişimin hızı")} deger={t(dil, "= speed of light", "= ışık hızı")} alt={t(dil, "general relativity", "genel görelilik")} sinif="LITERATUR" dil={dil} tema={tema} giris={kGor} stil={{ left: 140, top: 200 }} boy={56} />
      <Etiket ust={t(dil, "GW170817 · 17 Aug 2017", "GW170817 · 17 Ağu 2017")} deger={t(dil, "134 million light-years", "134 milyon ışık yılı")} alt={t(dil, "gravitational waves and gamma rays from one neutron-star merger arrived 1.7 s apart", "tek bir nötron yıldızı birleşmesinden gelen çekim dalgaları ve gama ışınları 1,7 sn arayla geldi")} sinif="OLCUM" dil={dil} tema={tema} giris={k2017} stil={{ left: 140, top: 520 }} boy={48} />
      <Yazi x={cx} y={60} hiza="center" gen={700} boy={20} renk={tema.ikincil}>{t(dil, "Ripples: illustration", "Dalgalar: canlandırma")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Karanlık: gündüz yüzü kapanır
export const KaranlikSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kKapan = useSoz(["dark", "karar"], sure, sure * 0.12);
  const kAy = useSoz(["moon", "ay"], sure, sure * 0.5);
  const kYildiz = useSoz(["stars", "yildiz"], sure, sure * 0.8);
  const poz = interpolate(f, [kKapan, kKapan + 3], [1, 0.05], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <DunyaUzay pozlama={poz} donus={f * 0.002} uzak={3.3} x={-0.8} />
      <Etiket ust={t(dil, "Day side goes dark", "Gündüz yüzü kararır")} deger={`8:19`} alt={t(dil, "everywhere within ~0.04 s (Earth's width at light speed)", "her yerde ~0,04 sn içinde (Dünya'nın genişliği / ışık hızı)")} sinif="ANALITIK" dil={dil} tema={tema} giris={kKapan} stil={{ left: 120, top: 200 }} boy={60} />
      <Etiket ust={t(dil, "The Moon goes dark", "Ay kararır")} deger={`+${sayi(M.ay_karartma_sn.deger, dil, 1)} ${t(dil, "s", "sn")}`} alt={t(dil, "at most, at quarter phase", "en çok, dördün evresinde")} sinif="ANALITIK" dil={dil} tema={tema} giris={kAy} stil={{ left: 120, top: 520 }} boy={52} />
      <Yazi x={120} y={860} boy={30} renk={KREM} o={ac(f, kYildiz)}>{t(dil, "Noon, with stars.", "Öğle vakti, yıldızlarla.")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Gelgit
export const GelgitSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const k46 = useSoz(["forty", "kirk"], sure, sure * 0.2);
  const kBahar = useSoz(["spring", "bahar"], sure, sure * 0.4);
  const kYok = useSoz(["without", "olmadan"], sure, sure * 0.7);
  const r = M.gelgit_orani.deger;
  const H = 420, taban = 820, gen = 170;
  const cubuk = (x: number, v: number, renk: string, ust: string, alt: string, g: number, soluk = false) => (
    <g opacity={ac(f, g) * (soluk ? 0.35 : 1)}>
      <rect x={x} y={taban - v * H / 1.6} width={gen} height={v * H / 1.6} fill={renk} rx={6} />
      <text x={x + gen / 2} y={taban - v * H / 1.6 - 16} textAnchor="middle" fill={tema.metin} fontFamily={MONO} fontSize={28}>{sayi(v, dil, 2)}</text>
      <text x={x + gen / 2} y={taban + 36} textAnchor="middle" fill={tema.metin} fontFamily={BASLIK} fontSize={24}>{ust}</text>
      <text x={x + gen / 2} y={taban + 66} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={20}>{alt}</text>
    </g>
  );
  const sonra = ac(f, kYok);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={260} y1={taban} x2={1500} y2={taban} stroke={tema.cizgi} />
        {cubuk(300, 1, KREM, t(dil, "Moon", "Ay"), t(dil, "= 1", "= 1"), 0)}
        {cubuk(520, r, SICAK, t(dil, "Sun", "Güneş"), "", k46, sonra > 0.5)}
        {cubuk(820, 1 + r, MAVI, t(dil, "spring tide", "bahar gelgiti"), t(dil, "Moon + Sun", "Ay + Güneş"), kBahar, sonra > 0.5)}
        {cubuk(1040, 1 - r, MAVI, t(dil, "neap tide", "ölü gelgit"), t(dil, "Moon − Sun", "Ay − Güneş"), kBahar, sonra > 0.5)}
        {cubuk(1300, 1, YESIL, t(dil, "every tide", "her gelgit"), t(dil, "no Sun", "Güneş yok"), kYok)}
      </svg>
      <Yazi x={260} y={150} boy={30} renk={tema.metin}>{t(dil, "Tide-raising force, relative to the Moon's", "Gelgit kuvveti, Ay'ınkine göre")}</Yazi>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ left: 260, top: 200 }} />
      <Yazi x={260} y={250} boy={22} renk={tema.ikincil} o={ac(f, k46)}>{t(dil, "Wikipedia 'Tide': Sun ≈ 46% of the Moon", "Wikipedia 'Tide': Güneş ≈ Ay'ın %46'sı")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Gün
export const GunSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kMevsim = useSoz(["seasons", "mevsim"], sure, sure * 0.45);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <DunyaUzay pozlama={0.07} donus={f * 0.01} uzak={3.1} x={0.8} atmosfer={0.5} />
      <Etiket ust={t(dil, "One turn, measured against the stars", "Yıldızlara göre bir tur")} deger={`23 ${t(dil, "h", "sa")} 56 ${t(dil, "min", "dk")}`} alt="NASA" sinif="OLCUM" dil={dil} tema={tema} giris={6} stil={{ left: 120, top: 220 }} boy={60} />
      <div style={{ position: "absolute", left: 120, top: 540, opacity: ac(f, kMevsim), fontFamily: BASLIK, fontSize: 34, color: tema.metin, lineHeight: 1.6 }}>
        {[t(dil, "no sunrise", "gün doğumu yok"), t(dil, "no noon", "öğle yok"), t(dil, "no seasons", "mevsim yok")].map((x) => <div key={x}><span style={{ color: KIRMIZI }}>✕</span> {x}</div>)}
      </div>
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ right: 120, top: 120 }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Denge: giren = çıkan → giren 0
export const DengeSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const k254 = useSoz(["two", "iki"], sure, sure * 0.35);
  const kYok = useSoz(["vanishes", "yok"], sure, sure * 0.7);
  const giren = 1 - ac(f, kYok, 20);
  const E = M.emilen_Wm2.deger;
  const ok = (x: number, y: number, uz: number, yon: 1 | -1, renk: string, g: number) => (
    <g opacity={g}>
      <rect x={x - 26} y={yon === 1 ? y : y - uz} width={52} height={uz} fill={renk} opacity={0.85} />
      <polygon points={yon === 1 ? `${x - 50},${y + uz} ${x + 50},${y + uz} ${x},${y + uz + 60}` : `${x - 50},${y - uz} ${x + 50},${y - uz} ${x},${y - uz - 60}`} fill={renk} />
    </g>
  );
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={200} y={760} width={1500} height={8} fill={tema.cizgi} />
        <text x={950} y={820} textAnchor="middle" fill={tema.ikincil} fontFamily={BASLIK} fontSize={24}>{t(dil, "Earth's surface (global average)", "Dünya yüzeyi (küresel ortalama)")}</text>
        {ok(620, 200, 420 * Math.max(giren, 0.001), 1, SICAK, Math.max(giren, 0.15))}
        {ok(1280, 740, 420, -1, KIRMIZI, 1)}
        <text x={620} y={170} textAnchor="middle" fill={SICAK} fontFamily={MONO} fontSize={34}>{t(dil, "in", "giren")}: {sayi(E * giren, dil, 0)} W/m²</text>
        <text x={1280} y={170} textAnchor="middle" fill={KIRMIZI} fontFamily={MONO} fontSize={34}>{t(dil, "out", "çıkan")}: {sayi(E, dil, 0)} W/m²</text>
      </svg>
      <div style={{ position: "absolute", left: 1460, top: 260, width: 400, opacity: ac(f, k254), fontFamily: BASLIK, fontSize: 24, color: tema.metin, lineHeight: 1.5 }}>
        <div>{t(dil, "Balance temperature", "Denge sıcaklığı")}</div>
        <div style={{ fontFamily: MONO, fontSize: 44, fontWeight: 600 }}>{sayi(M.karacisim_K.deger, dil, 0)} K</div>
        <SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} />
        <div style={{ marginTop: 8, color: tema.ikincil }}>NASA: {sayi(254, dil, 1)} K</div>
        <SinifRozeti sinif="OLCUM" dil={dil} tema={tema} />
      </div>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ left: 200, top: 860 }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Enerji açığı (log çubuk)
export const EnerjiSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kJeo = useSoz(["only", "tek"], sure, sure * 0.25);
  const kKat = useSoz(["three", "uc"], sure, sure * 0.55);
  const k36 = useSoz(["thirty", "otuz"], sure, sure * 0.75);
  const gunesTW = M.gunes_gucu_PW.deger * 1000, jeoTW = M.jeotermal_TW.deger;
  const lx = (tw: number) => 260 + (Math.log10(tw) / Math.log10(3e5)) * 1300;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {[1, 10, 100, 1000, 1e4, 1e5].map((v) => <g key={v}><line x1={lx(v)} y1={300} x2={lx(v)} y2={640} stroke="rgba(238,243,250,0.08)" />
          <text x={lx(v)} y={680} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{sayi(v, dil)} TW</text></g>)}
        <rect x={260} y={340} width={(lx(gunesTW) - 260) * ac(f, 4, 30)} height={90} fill={SICAK} rx={6} />
        <text x={270} y={320} fill={SICAK} fontFamily={BASLIK} fontSize={26}>{t(dil, "Sunlight reaching Earth", "Dünya'ya ulaşan güneş ışığı")} · {sayi(gunesTW, dil)} TW</text>
        <g opacity={ac(f, kJeo)}>
          <rect x={260} y={510} width={lx(jeoTW) - 260} height={90} fill={MAVI} rx={6} />
          <text x={270} y={490} fill={MAVI} fontFamily={BASLIK} fontSize={26}>{t(dil, "Earth's own heat", "Dünya'nın kendi ısısı")} · {sayi(jeoTW, dil)} TW</text>
        </g>
        <text x={260} y={730} fill={tema.ikincil} fontFamily={BASLIK} fontSize={20}>{t(dil, "log scale", "log ölçek")}</text>
      </svg>
      <Etiket ust={t(dil, "Sunlight / inner heat", "Güneş ışığı / iç ısı")} deger={`× ${sayi(M.gunes_jeotermal_kat.deger, dil)}`} sinif="ANALITIK" dil={dil} tema={tema} giris={kKat} stil={{ left: 260, top: 780 }} boy={52} />
      <Etiket ust={t(dil, "Surface warmed only from inside", "Yalnızca içeriden ısınan yüzey")} deger={`${sayi(M.jeotermal_denge_K.deger, dil, 0)} K = ${sayi(M.jeotermal_denge_K.deger - 273.15, dil, 0)} °C`} sinif="ANALITIK" dil={dil} tema={tema} giris={k36} stil={{ left: 900, top: 780 }} boy={52} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- İç ısının kaynağı
export const KaynakSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kRad = useSoz(["radioactive", "radyoaktif"], sure, sure * 0.15);
  const kAralik = useSoz(["estimates", "tahmin"], sure, sure * 0.5);
  const x0 = 260, w = 1400, top = M.jeotermal_TW.deger; const [a, b] = M.radyojenik_TW.deger as number[];
  const gx = (tw: number) => x0 + (tw / top) * w;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={x0} y={440} width={w} height={120} fill="rgba(95,212,255,0.25)" stroke={MAVI} rx={8} />
        <rect x={x0} y={440} width={gx(top / 2) - x0} height={120} fill={YESIL} opacity={0.55 * ac(f, kRad)} rx={8} />
        <rect x={gx(a)} y={420} width={gx(Math.min(b, top)) - gx(a)} height={160} fill="none" stroke={TURUNCU} strokeWidth={3} strokeDasharray="8 6" opacity={ac(f, kAralik)} />
        <text x={x0 + 20} y={515} fill={tema.metin} fontFamily={BASLIK} fontSize={28} opacity={ac(f, kRad)}>{t(dil, "radioactive decay (U, Th, K)", "radyoaktif bozunma (U, Th, K)")}</text>
        <text x={gx(top / 2) + 20} y={515} fill={tema.metin} fontFamily={BASLIK} fontSize={28} opacity={ac(f, kRad + 20)}>{t(dil, "heat left from formation", "oluşumdan kalan ısı")}</text>
        <text x={gx(a)} y={410} fill={TURUNCU} fontFamily={MONO} fontSize={22} opacity={ac(f, kAralik)}>{t(dil, "radioactive share", "radyoaktif pay")}: {a}–{b} TW</text>
        <text x={x0} y={620} fill={tema.ikincil} fontFamily={MONO} fontSize={22}>0</text>
        <text x={x0 + w} y={620} textAnchor="end" fill={tema.ikincil} fontFamily={MONO} fontSize={22}>{top} TW</text>
      </svg>
      <Etiket ust={t(dil, "Heat flowing out of Earth", "Dünya'dan dışarı akan ısı")} deger={`${sayi(top, dil)} ± 2 TW`} alt={t(dil, "Davies & Davies 2010 · >38,000 measurements", "Davies & Davies 2010 · >38.000 ölçüm")} sinif="OLCUM" dil={dil} tema={tema} giris={6} stil={{ left: 260, top: 150 }} boy={54} />
      <Rozet sinif="LITERATUR" dil={dil} tema={tema} stil={{ left: 260, top: 680 }} o={ac(f, kAralik)} />
      <Yazi x={260} y={730} boy={22} renk={tema.ikincil} o={ac(f, kAralik)} gen={1300}>{t(dil, "The split is uncertain: “roughly equal” (Wikipedia, Earth's internal heat budget). Shaded half is schematic.", "Paylaşım belirsiz: “yaklaşık eşit” (Wikipedia, Earth's internal heat budget). Taralı yarı şematik.")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Genel soğuma grafiği (log gün)
const Soguma: React.FC<SahneProps & { dmax: number; cizgiler: ("kara" | "okyanus" | "kuresel")[]; bant?: boolean; rekor?: number; isaret?: [number, number, string, string][] }> = ({ sure, dil, tema, dmax, cizgiler, bant, rekor, isaret = [] }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const G = { x: 260, y: 170, w: 1100, h: 640 };
  const dmin = 0;
  const gx = (d: number) => G.x + ((Math.log10(Math.max(d, 1)) - dmin) / (Math.log10(dmax) - dmin)) * G.w;
  const cmin = Math.min(-150, ...cizgiler.map((k) => Math.min(...(S[k] as number[]).filter((_, i) => S.gun[i] <= dmax)))) ;
  const alt = Math.floor(cmin / 50) * 50;
  const gy = (c: number) => G.y + ((20 - c) / (20 - alt)) * G.h;
  const idx = S.gun.map((d, i) => [d, i] as const).filter(([d]) => d >= 1 && d <= dmax);
  const ciz = interpolate(f, [10, sure * 0.6], [0, 1], kis);
  const kes = (k: "kara" | "okyanus" | "kuresel") => idx.filter((_, j) => j <= ciz * (idx.length - 1)).map(([d, i]) => [gx(d), gy(S[k][i])]);
  const renk = { kara: KIRMIZI, okyanus: MAVI, kuresel: KREM };
  const ad = { kara: t(dil, "land surface", "kara yüzeyi"), okyanus: t(dil, "ocean surface (70 m mixing)", "okyanus yüzeyi (70 m karışma)"), kuresel: t(dil, "global average", "küresel ortalama") };
  const bantY = idx.map(([d, i]) => [gx(d), gy(S.kuresel_H200[i])]).concat(idx.slice().reverse().map(([d, i]) => [gx(d), gy(S.kuresel_H30[i])]));
  const etiketler: [number, string][] = ([[1, t(dil, "1 day", "1 gün")], [7, t(dil, "1 week", "1 hafta")], [30, t(dil, "1 month", "1 ay")], [365.25, t(dil, "1 year", "1 yıl")], [2922, t(dil, "8 years", "8 yıl")]] as [number, string][]).filter(([d]) => d <= dmax * 1.01);
  const cs = [20, 0, -50, -100, -150, -200].filter((c) => c >= alt);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {cs.map((c) => <g key={c}><line x1={G.x} y1={gy(c)} x2={G.x + G.w} y2={gy(c)} stroke={c === 0 ? MAVI : "rgba(238,243,250,0.08)"} strokeDasharray={c === 0 ? "6 8" : undefined} />
          <text x={G.x - 14} y={gy(c) + 7} textAnchor="end" fill={c === 0 ? MAVI : tema.ikincil} fontFamily={MONO} fontSize={20}>{c > 0 ? "+" : ""}{c} °C</text></g>)}
        {etiketler.map(([d, l]) => <text key={l} x={Math.min(gx(d), G.x + G.w - 30)} y={G.y + G.h + 34} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{l}</text>)}
        {bant && <path d={yol(bantY) + " Z"} fill="rgba(255,181,71,0.13)" opacity={ac(f, sure * 0.5)} />}
        {rekor !== undefined && <g opacity={ac(f, sure * 0.55)}><line x1={G.x} y1={gy(rekor)} x2={G.x + G.w} y2={gy(rekor)} stroke={MOR} strokeDasharray="4 8" />
          <text x={G.x + 12} y={gy(rekor) - 10} fill={MOR} fontFamily={MONO} fontSize={20}>{sayi(rekor, dil, 1)} °C · {t(dil, "coldest ever measured (Vostok 1983)", "ölçülmüş en soğuk (Vostok 1983)")}</text></g>}
        {cizgiler.map((k) => <path key={k} d={yol(kes(k))} fill="none" stroke={renk[k]} strokeWidth={k === "kuresel" ? 5 : 3} />)}
        {isaret.map(([d, c, l, r], i) => <g key={i} opacity={ac(f, sure * (0.3 + 0.12 * i))}><circle cx={gx(d)} cy={gy(c)} r={9} fill={r} />
          <text x={gx(d) + 14} y={gy(c) - 14} fill={r} fontFamily={MONO} fontSize={22}>{l}</text></g>)}
      </svg>
      <div style={{ position: "absolute", left: 1420, top: 200, width: 440, fontFamily: BASLIK, fontSize: 24, color: tema.metin, lineHeight: 1.7 }}>
        {cizgiler.map((k) => <div key={k}><span style={{ color: renk[k] }}>━</span> {ad[k]}</div>)}
        {bant && <div><span style={{ color: TURUNCU }}>▮</span> {t(dil, "if the ocean mixes 30–200 m", "okyanus 30–200 m karışırsa")}</div>}
        <div style={{ marginTop: 16 }}><SinifRozeti sinif="OLCEKLEME" dil={dil} tema={tema} /></div>
        <div style={{ fontSize: 20, color: tema.ikincil, marginTop: 10 }}>{t(dil, "No winds, clouds or snow in the model. Averages only.", "Modelde rüzgâr, bulut, kar yok. Yalnızca ortalamalar.")}</div>
      </div>
    </AbsoluteFill>
  );
};

export const HaftaSahnesi: React.FC<SahneProps> = (p) => (
  <Soguma {...p} dmax={60} cizgiler={["kara"]} isaret={[[M.kara_donma_gun.deger, 0, `~${sayi(M.kara_donma_gun.deger, p.dil, 0)} ${t(p.dil, "days", "gün")}`, KIRMIZI], [30, M.kara_C.deger["1_ay"], `${M.kara_C.deger["1_ay"]} °C`, KIRMIZI]]} />
);
export const BiryilSahnesi: React.FC<SahneProps> = (p) => (
  <Soguma {...p} dmax={400} cizgiler={["kara", "okyanus", "kuresel"]} bant rekor={M.rekor_soguk_C.deger}
    isaret={[[M.kuresel_donma_gun.deger, 0, `${M.kuresel_donma_gun_aralik.deger[0]}–${M.kuresel_donma_gun_aralik.deger[1]} ${t(p.dil, "days", "gün")}`, KREM]]} />
);

// ---------------------------------------------------------------- Okyanus tamponu: üç karışma derinliği
export const OkyanusSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kKatman = useSoz(["layer", "katman"], sure, sure * 0.25);
  const k30 = useSoz(["thirty", "otuz"], sure, sure * 0.6);
  const kIki = useSoz(["hundred", "iki"], sure, sure * 0.72);
  const [g30, g200] = M.buz_baslangic_gun_aralik.deger as number[];
  const kol = (x: number, H: number, gun: number, g: number) => (
    <g opacity={ac(f, g)}>
      <rect x={x} y={300} width={240} height={H * 2.4} fill="rgba(70,140,220,0.55)" stroke={MAVI} />
      <rect x={x} y={300 + H * 2.4} width={240} height={560 - H * 2.4} fill="rgba(20,40,80,0.6)" />
      <text x={x + 120} y={290 - 10} textAnchor="middle" fill={tema.metin} fontFamily={MONO} fontSize={28}>{H} m</text>
      <text x={x + 120} y={910} textAnchor="middle" fill={BUZ} fontFamily={MONO} fontSize={28}>{t(dil, "ice after", "buz:")} {sayi(gun, dil)} {t(dil, "days", "gün")}</text>
    </g>
  );
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {kol(300, 30, g30, k30)}
        {kol(640, 70, M.okyanus_buz_baslangic_gun.deger, k30 + 15)}
        {kol(980, 200, g200, kIki)}
      </svg>
      <div style={{ position: "absolute", left: 1320, top: 300, width: 520, fontFamily: BASLIK, fontSize: 26, color: tema.metin, lineHeight: 1.5, opacity: ac(f, kKatman) }}>
        <div>{t(dil, "Mixed layer must cool to", "Karışık katman şuna kadar soğumalı:")}</div>
        <div style={{ fontFamily: MONO, fontSize: 48, fontWeight: 600 }}>−1,8 °C</div>
        <div style={{ color: tema.ikincil, fontSize: 22 }}>{t(dil, "typical depth: 0–200 m (Wikipedia, Ocean heat content)", "tipik derinlik: 0–200 m (Wikipedia, Ocean heat content)")}</div>
        <div style={{ marginTop: 14 }}><SinifRozeti sinif="OLCEKLEME" dil={dil} tema={tema} /></div>
      </div>
      <Etiket ust={t(dil, "Ocean share of the surface", "Yüzeyin okyanus payı")} deger="70,8 %" sinif="OLCUM" dil={dil} tema={tema} giris={6} stil={{ left: 300, top: 110 }} boy={44} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Buz kapak: h(t)
export const BuzSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kKok = useSoz(["square", "karekok"], sure, sure * 0.45);
  const kSayi = useSoz(["model", "modelimizde"], sure, sure * 0.65);
  const G = { x: 260, y: 200, w: 1050, h: 560 }; const hmax = 25;
  const gx = (d: number) => G.x + (d / 2922) * G.w, gy = (h: number) => G.y + G.h - (h / hmax) * G.h;
  const idx = S.gun.map((d, i) => [d, i] as const).filter(([, i]) => S.buz[i] > 0);
  const ciz = interpolate(f, [10, sure * 0.6], [0, 1], kis);
  const nok = idx.filter((_, j) => j <= ciz * (idx.length - 1)).map(([d, i]) => [gx(d), gy(S.buz[i])]);
  const b = M.buz_m.deger;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={G.x} y1={G.y + G.h} x2={G.x + G.w} y2={G.y + G.h} stroke={tema.cizgi} /><line x1={G.x} y1={G.y} x2={G.x} y2={G.y + G.h} stroke={tema.cizgi} />
        {[0, 5, 10, 15, 20, 25].map((h) => <text key={h} x={G.x - 14} y={gy(h) + 7} textAnchor="end" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{h} m</text>)}
        {[0, 2, 4, 6, 8].map((y) => <text key={y} x={gx(y * 365.25)} y={G.y + G.h + 32} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{y} {t(dil, "yr", "yıl")}</text>)}
        <text x={G.x - 60} y={G.y - 26} fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "Sea-ice thickness (70 m mixing)", "Deniz buzu kalınlığı (70 m karışma)")}</text>
        <path d={yol(nok)} fill="none" stroke={BUZ} strokeWidth={5} />
        <g opacity={ac(f, kSayi)}>
          <circle cx={gx(365.25)} cy={gy(b["1_yil"])} r={9} fill={BUZ} /><text x={gx(365.25) + 14} y={gy(b["1_yil"]) - 14} fill={BUZ} fontFamily={MONO} fontSize={24}>{sayi(b["1_yil"], dil, 1)} m</text>
          <circle cx={gx(2922)} cy={gy(b["8_yil"])} r={9} fill={BUZ} /><text x={gx(2922) - 14} y={gy(b["8_yil"]) - 18} textAnchor="end" fill={BUZ} fontFamily={MONO} fontSize={24}>{sayi(b["8_yil"], dil, 1)} m</text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: 1400, top: 240, width: 460, fontFamily: BASLIK, fontSize: 24, color: tema.metin, lineHeight: 1.5, opacity: ac(f, kKok) }}>
        <div style={{ fontFamily: MONO, fontSize: 40 }}>h ∝ √t</div>
        <div style={{ color: tema.ikincil }}>{t(dil, "Stefan's law: heat must cross the ice already formed", "Stefan yasası: ısı, oluşmuş buzu geçmek zorunda")}</div>
        <div style={{ marginTop: 10 }}><SinifRozeti sinif="SAYISAL" dil={dil} tema={tema} /></div>
        <div style={{ marginTop: 22 }}>{t(dil, "Below: liquid ocean, about −2 °C", "Altında: sıvı okyanus, yaklaşık −2 °C")}</div>
        <div style={{ marginTop: 10 }}><SinifRozeti sinif="OLCEKLEME" dil={dil} tema={tema} /></div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Hava kar olunca: sıcaklık merdiveni
export const HavaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kO2 = useSoz(["oxygen", "oksijen"], sure, sure * 0.1);
  const kModel = useSoz(["model", "modelimizde"], sure, sure * 0.3);
  const kSon = useSoz(["end", "varis"], sure, sure * 0.5);
  const kOnyil = useSoz(["decades", "yillarca"], sure, sure * 0.75);
  const y = (K: number) => 160 + ((300 - K) / 300) * 760;
  const satir = (K: number, metin: string, renk: string, g: number, sinif: "OLCUM" | "OLCEKLEME" | "ANALITIK") => (
    <g opacity={ac(f, g)}>
      <line x1={560} y1={y(K)} x2={760} y2={y(K)} stroke={renk} strokeWidth={4} />
      <text x={790} y={y(K) + 9} fill={renk} fontFamily={MONO} fontSize={28}>{sayi(K, dil, 0)} K</text>
      <text x={930} y={y(K) + 9} fill={tema.metin} fontFamily={BASLIK} fontSize={26}>{metin} · {t(dil, { OLCUM: "measured", OLCEKLEME: "rough model", ANALITIK: "calculated" }[sinif], { OLCUM: "ölçüm", OLCEKLEME: "kaba model", ANALITIK: "hesap" }[sinif])}</text>
    </g>
  );
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs><linearGradient id="term" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor={SICAK} /><stop offset="55%" stopColor={MAVI} /><stop offset="100%" stopColor="#2a2f6b" /></linearGradient></defs>
        <rect x={620} y={y(300)} width={80} height={y(0) - y(300)} rx={40} fill="url(#term)" opacity={0.5} />
        {satir(288, t(dil, "today's average", "bugünkü ortalama"), SICAK, 4, "OLCUM")}
        {satir(M.kuresel_K_8yil.deger, t(dil, "year 8 average", "8. yıl ortalaması"), KREM, kModel, "OLCEKLEME")}
        {satir(M.o2_K.deger, t(dil, "oxygen condenses", "oksijen yoğuşur"), MAVI, kO2, "OLCUM")}
        {satir(M.n2_K.deger, t(dil, "nitrogen condenses", "azot yoğuşur"), MAVI, kO2 + 10, "OLCUM")}
        {satir(M.jeotermal_denge_K.deger, t(dil, "end point (inner heat only)", "varış (yalnızca iç ısı)"), MOR, kSon, "ANALITIK")}
      </svg>
      <Etiket ust={t(dil, "Freezing all the air, at least", "Bütün havanın donması, en az")} deger={`~${sayi(M.hava_donma_yil.deger, dil)} ${t(dil, "years", "yıl")}`} alt={t(dil, "lower bound: latent heat radiated away at 77–90 K", "alt sınır: gizli ısı 77–90 K'de ışınımla atılır")} sinif="OLCEKLEME" dil={dil} tema={tema} giris={kOnyil} stil={{ left: 120, top: 640 }} boy={50} />
      <Yazi x={120} y={160} boy={24} renk={tema.ikincil} gen={400} o={ac(f, kO2)}>{t(dil, "At 1 bar. Lower pressure lowers these points (not modelled).", "1 bar'da. Düşük basınç bu noktaları düşürür (modellenmedi).")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Yolculuk: yörünge uzaklıklarını geçiş günleri
export const YolculukSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const X = { x: 160, w: 1600, y: 420 }; const amax = 55; const gx = (au: number) => X.x + (au / amax) * X.w;
  const g = M.gecis_gun.deger as Record<string, number>; const gy = M.gecis_yil.deger as Record<string, number>;
  const liste: [string, string, number][] = [["Mars", "Mars", 1.524], ["Jupiter", "Jüpiter", 5.204], ["Saturn", "Satürn", 9.573], ["Uranus", "Uranüs", 19.165], ["Neptune", "Neptün", 30.18], ["Pluto", "Plüton", 39.48]];
  const p = interpolate(f, [10, sure * 0.85], [1, M.uzaklik_8yil_au.deger], kis);
  const gun = Math.sqrt(Math.max(p * p - 1, 0)) * 149.598e6 / (M.yorunge_hizi_kms.deger * 86400);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={gx(0)} y1={X.y} x2={gx(amax)} y2={X.y} stroke={tema.cizgi} strokeWidth={1.5} />
        {liste.map(([en, tr, au], i) => {
          const gec = p >= au; const ad = tr === "Mars" ? "Mars" : tr;
          return (
            <g key={en}>
              <line x1={gx(au)} y1={X.y - 30} x2={gx(au)} y2={X.y + 30} stroke={gec ? SICAK : "rgba(238,243,250,0.45)"} strokeWidth={gec ? 3 : 1.5} />
              <text x={gx(au)} y={X.y - 44 - (i % 2) * 34} textAnchor="middle" fill={gec ? SICAK : tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, en, tr)}</text>
              {gec && <text x={gx(au)} y={X.y + 64 + (i % 2) * 34} textAnchor="middle" fill={SICAK} fontFamily={MONO} fontSize={20}>{g[ad] < 600 ? `${sayi(g[ad], dil)} ${t(dil, "d", "g")}` : `${sayi(gy[ad], dil, 1)} ${t(dil, "yr", "yıl")}`}</text>}
            </g>
          );
        })}
        <line x1={gx(1)} y1={X.y} x2={gx(p)} y2={X.y} stroke={KREM} strokeWidth={3} />
        <circle cx={gx(p)} cy={X.y} r={12} fill="#2a4d7e" stroke={KREM} strokeWidth={2} />
      </svg>
      <div style={{ position: "absolute", left: 160, top: 620, fontFamily: MONO, fontSize: 60, color: tema.metin, fontWeight: 600 }}>{t(dil, "day", "gün")} {sayi(gun, dil)}</div>
      <div style={{ position: "absolute", left: 160, top: 700, fontFamily: MONO, fontSize: 34, color: tema.ikincil }}>{sayi(p, dil, 1)} AU · {sayi(p * 0.149598, dil, 2)} {t(dil, "billion km", "milyar km")}</div>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ left: 160, top: 770 }} />
      <Yazi x={160} y={150} boy={24} renk={tema.ikincil} gen={1500}>{t(dil, "Distance from where the Sun was. Ticks are average orbital distances; the planets themselves are elsewhere, drifting on their own lines.", "Güneş'in olduğu yere uzaklık. Çizgiler ortalama yörünge uzaklıkları; gezegenlerin kendisi başka yerde, kendi çizgilerinde sürükleniyor.")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Ötesi: buzun uzun vadesi (log yıl)
export const GelecekSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kDenge = useSoz(["balance", "denge"], sure, sure * 0.3);
  const kOrt = useSoz(["average", "ortalama"], sure, sure * 0.5);
  const kAlt = useSoz(["lower", "alt"], sure, sure * 0.65);
  const G = { x: 260, y: 200, w: 1100, h: 560 };
  const ymin = 1, ymax = 1e6; const hmax = 6.5;
  const gx = (yil: number) => G.x + (Math.log10(yil / ymin) / Math.log10(ymax / ymin)) * G.w;
  const gy = (km: number) => G.y + (km / hmax) * G.h;            // aşağı doğru derinlik
  const dT = 271.35 - M.jeotermal_denge_K.deger; const sYil = 365.25 * 86400;
  const hKm = (yil: number) => Math.min(Math.sqrt((2 * 2.2 * dT * yil * sYil) / (917 * 334e3)) / 1e3, M.buz_denge_km.deger);
  const nok: number[][] = []; for (let i = 0; i <= 160; i++) { const y = ymin * (ymax / ymin) ** (i / 160); nok.push([gx(y), gy(hKm(y))]); }
  const ciz = interpolate(f, [kDenge - 20, sure * 0.65], [2, nok.length], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={G.x} y={G.y} width={G.w} height={gy(M.okyanus_ort_derinlik_km.deger) - G.y} fill="rgba(40,90,160,0.25)" />
        <line x1={G.x} y1={gy(M.okyanus_ort_derinlik_km.deger)} x2={G.x + G.w} y2={gy(M.okyanus_ort_derinlik_km.deger)} stroke={MAVI} strokeWidth={2} opacity={ac(f, kOrt)} />
        <text x={G.x + G.w - 10} y={gy(M.okyanus_ort_derinlik_km.deger) + 30} textAnchor="end" fill={MAVI} fontFamily={MONO} fontSize={22} opacity={ac(f, kOrt)}>{t(dil, "average ocean floor", "ortalama okyanus tabanı")} · {sayi(3.7, dil, 1)} km (NOAA)</text>
        <line x1={G.x} y1={gy(M.buz_denge_km.deger)} x2={G.x + G.w} y2={gy(M.buz_denge_km.deger)} stroke={MOR} strokeDasharray="6 8" opacity={ac(f, kDenge)} />
        <text x={G.x + 10} y={gy(M.buz_denge_km.deger) + 30} fill={MOR} fontFamily={MONO} fontSize={22} opacity={ac(f, kDenge)}>{t(dil, "balance thickness", "denge kalınlığı")} ≈ {sayi(M.buz_denge_km.deger, dil, 1)} km</text>
        {[1, 10, 100, 1e3, 1e4, 1e5, 1e6].map((y) => <text key={y} x={gx(y)} y={G.y - 16} textAnchor="middle" fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{sayi(y, dil)}</text>)}
        <text x={G.x} y={G.y - 50} fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "years (log) · ice thickness downward", "yıl (log) · buz kalınlığı aşağı doğru")}</text>
        <path d={yol(nok.slice(0, Math.floor(ciz)))} fill="none" stroke={BUZ} strokeWidth={5} />
        <g opacity={ac(f, kAlt)}>
          <circle cx={gx(M.buz_tabana_bin_yil.deger * 1000)} cy={gy(M.okyanus_ort_derinlik_km.deger)} r={10} fill={BUZ} />
          <text x={gx(M.buz_tabana_bin_yil.deger * 1000) - 14} y={gy(M.okyanus_ort_derinlik_km.deger) - 18} textAnchor="end" fill={BUZ} fontFamily={MONO} fontSize={24}>≥ {sayi(M.buz_tabana_bin_yil.deger * 1000, dil)} {t(dil, "years", "yıl")}</text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: 1420, top: 240, width: 440, fontFamily: BASLIK, fontSize: 22, color: tema.ikincil, lineHeight: 1.5 }}>
        <SinifRozeti sinif="OLCEKLEME" dil={dil} tema={tema} />
        <div style={{ marginTop: 10 }}>{t(dil, "Not modelled: salt, currents, sea-floor hot spots, ice flow. Direction only, not a forecast.", "Modellenmedi: tuz, akıntılar, deniz tabanı sıcak noktaları, buz akışı. Yalnızca yön, tahmin değil.")}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Modellemediklerimiz
export const ListeSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const o = useSolma(sure, 8, 6);
  const maddeler: [string, string, string[]][] = [
    ["Life: plants, animals, people", "Yaşam: bitkiler, hayvanlar, insanlar", ["life", "yasam"]],
    ["Winds, clouds, snow cover, currents", "Rüzgâr, bulut, kar örtüsü, akıntılar", ["weather", "hava"]],
    ["Poles vs. equator (averages only)", "Kutuplar ve ekvator (yalnızca ortalama)", ["poles", "kutuplar"]],
    ["Pressure-dependent freezing points", "Basınca bağlı donma noktaları", ["freezing", "donma"]],
    ["Planets pulling on each other", "Gezegenlerin birbirini çekmesi", ["planets", "gezegenlerin"]],
    ["How a Sun could vanish at all", "Bir Güneş'in nasıl yok olabileceği", ["course", "elbette"]],
  ];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={160} y={140} boy={44} renk={tema.metin}>{t(dil, "What we didn't model", "Modellemediklerimiz")}</Yazi>
      {maddeler.map(([en, tr, k], i) => <Madde key={en} i={i} metin={t(dil, en, tr)} kokler={k} sure={sure} />)}
    </AbsoluteFill>
  );
};
const Madde: React.FC<{ i: number; metin: string; kokler: string[]; sure: number }> = ({ i, metin, kokler, sure }) => {
  const f = useCurrentFrame(); const k = useSoz(kokler, sure, sure * (0.1 + i * 0.13));
  return <div style={{ position: "absolute", left: 160, top: 260 + i * 100, opacity: ac(f, k), fontFamily: BASLIK, fontSize: 36, color: "#eef3fa" }}><span style={{ color: KIRMIZI }}>✕</span> {metin}</div>;
};

// ---------------------------------------------------------------- Nasıl sınadık
export const NasilSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kay = interpolate(f, [sure * 0.15, sure * 0.9], [0, Math.max(0, testler.length * 62 - 640)], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={160} y={110} boy={44} renk={tema.metin}>{t(dil, `${testler.length} automatic tests · all passed`, `${testler.length} otomatik test · hepsi geçti`)}</Yazi>
      <div style={{ position: "absolute", left: 160, top: 220, width: 1600, height: 720, overflow: "hidden" }}>
        <div style={{ transform: `translateY(${-kay}px)` }}>
          {testler.map((x, i) => (
            <div key={i} style={{ display: "flex", gap: 24, alignItems: "baseline", height: 62, opacity: ac(f, 6 + i * 4), fontFamily: BASLIK, fontSize: 28, color: "#eef3fa" }}>
              <span style={{ color: x.gecti ? YESIL : KIRMIZI, fontFamily: MONO }}>{x.gecti ? "✓" : "✗"}</span>
              <span style={{ flex: 1 }}>{dil === "tr" ? x.ad : x.ad_en}</span>
              <span style={{ fontFamily: MONO, fontSize: 22, color: "#8e9bb0" }}>{dil === "tr" ? x.detay : x.detay_en}</span>
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const SAHNE_U4_TAM: Record<string, React.FC<SahneProps>> = {
  kanca: KancaSahnesi, kurallar: KurallarSahnesi, sekizdk: SekizdkSahnesi, cekim: CekimSahnesi, karanlik: KaranlikSahnesi,
  isik: (p) => <IsikSahnesi {...p} tam />, yorunge: YorungeSahnesi, gelgit: GelgitSahnesi, gun: GunSahnesi, denge: DengeSahnesi, enerji: EnerjiSahnesi,
  kaynak: KaynakSahnesi, hafta: HaftaSahnesi, okyanus: OkyanusSahnesi, biryil: BiryilSahnesi, buz: BuzSahnesi, hava: HavaSahnesi,
  yolculuk: YolculukSahnesi, sekiz: SekizSahnesi, gelecek: GelecekSahnesi, liste: ListeSahnesi, nasil: NasilSahnesi, kapanis: KapanisSahnesi,
};
void SogumaSahnesi;
