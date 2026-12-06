// U5 tam video ek sahneleri. Sayılar src/veri/u5_modeller.json (hesap/u5_modeller.py, NASA/JPL verisi, erişim 2026-12-05T02:48Z).
// Şema sahneleri (teleskop kör noktası, atmosfer, YR4 bulutu) GORSEL rozetlidir; ölçek iddiası taşımaz.
// Odaklama sahnesi: yörüngeler Dünya kütleçekimi altında sayısal olarak tümlenir (yalnız Dünya, 2 cisim).
import { geoEquirectangular, geoPath } from "d3-geo";
import { useMemo } from "react";
import { AbsoluteFill, interpolate, random, useCurrentFrame } from "remotion";
import { useSolma } from "../../kit/efekt";
import { useKara } from "../../kit/harita/StilizeKure";
import { SinifRozeti } from "../../kit/hud";
import { BASLIK, MONO } from "../../kit/stil";
import { sayi, SahneProps } from "../u1/ortak";
import { Etiket, kis } from "../u2/Sahneler";
import { Rozet, t, useSoz, Yazi } from "../u3/Sahneler";
import testler from "../../veri/u5_testler.json";
import atestopu from "../../veri/u5_atestopu.json";
import noktalar from "../../veri/u5_noktalar.json";
import { ac, ApophisSahnesi, CelyabinskSahnesi, KancaSahnesi, KapanisSahnesi, KIRMIZI, KREM, M, MAVI, SayacSahnesi, SOLUK, TAS } from "./Sahneler";

const YESIL = "#9be38f";
const N = noktalar as number[][];
const AT = atestopu as number[][];
const V_KACIS = 11.186; // km/s, √(2GM/R)
const yuzde = (v: number, dil: string, ond = 1) => (dil === "tr" ? `%${sayi(v, dil, ond)}` : `${sayi(v, dil, ond)}%`);

/** Ay yörüngesi diski: uzaklık doğrusal, açı = yılın günü (canlandırma). */
const Disk: React.FC<{ cx: number; cy: number; R: number; o?: number; ince?: boolean }> = ({ cx, cy, R, o = 1, ince }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: o }}>
    <circle cx={cx} cy={cy} r={R} fill="none" stroke="rgba(238,243,250,0.4)" strokeDasharray="4 8" />
    <circle cx={cx} cy={cy} r={Math.max(3, (R * 6371) / 384399)} fill={MAVI} />
    {N.map((p, i) => {
      const a = (p[0] % 1) * Math.PI * 2 - Math.PI / 2; const r = p[1] * R; const eski = p[0] < 2000;
      return <circle key={i} cx={cx + Math.cos(a) * r} cy={cy + Math.sin(a) * r} r={ince ? 1.6 : 2.2} fill={eski ? "none" : TAS} stroke={eski ? SOLUK : "none"} strokeWidth={1} opacity={eski ? 0.8 : 0.5} />;
    })}
  </svg>
);

// ---------------------------------------------------------------- Kurallar
export const KurallarSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kKayit = useSoz(["record", "kayt"], sure, sure * 0.12);
  const kEtiket = useSoz(["label", "etiketi"], sure, sure * 0.4);
  const kSehir = useSoz(["city", "sehre"], sure, sure * 0.75);
  const kart = (giris: number, ust: string, alt: React.ReactNode, y: number, renk = tema.metin) => (
    <div style={{ position: "absolute", left: 120, top: y, opacity: ac(f, giris), translate: `0px ${(1 - ac(f, giris)) * 14}px`, width: 760 }}>
      <div style={{ fontFamily: BASLIK, fontSize: 42, fontWeight: 600, color: renk }}>{ust}</div>
      <div style={{ fontFamily: BASLIK, fontSize: 24, color: tema.ikincil, marginTop: 6 }}>{alt}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Disk cx={1400} cy={520} R={400} o={0.45 + 0.4 * ac(f, kKayit, 30)} ince />
      {kart(kKayit, t(dil, "1 dot = 1 NASA/JPL record", "1 nokta = 1 NASA/JPL kaydı"), t(dil, "downloaded 5 Dec 2026 · nothing invented, nothing moved", "5 Ara 2026'da indirildi · hiçbiri uydurulmadı, hiçbiri kaydırılmadı"), 220)}
      {kart(kEtiket, t(dil, "Every number is labelled", "Her sayı etiketli"), (
        <div style={{ display: "flex", gap: 12, marginTop: 8 }}>{(["OLCUM", "ANALITIK", "OLCEKLEME"] as const).map((s) => <SinifRozeti key={s} sinif={s} dil={dil} tema={tema} />)}</div>
      ), 420)}
      {kart(kSehir, t(dil, "✕ No damage estimates", "✕ Hasar tahmini yok"), t(dil, "no city, no casualties, no craters", "şehir yok, kayıp yok, krater yok"), 640, KIRMIZI)}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Ölçek: Ay mesafesi
export const OlcekSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kAy = useSoz(["orbits", "donuyor"], sure, sure * 0.15);
  const kGeo = useSoz(["ring", "halkas"], sure, sure * 0.3);
  const kIss = useSoz(["station", "istasyonu"], sure, sure * 0.5);
  const kDunya = useSoz(["itself", "kendisi"], sure, sure * 0.65);
  const kBahce = useSoz(["yard", "bahcemiz"], sure, sure * 0.8);
  const x0 = 200, y0 = 500, s = 1520 / 384399;
  const Re = 6371 * s;
  const zx = 1180, zy = 780, zr = 120, zs = 0.2; // büyüteç: px/km
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <circle cx={x0} cy={y0} r={1520} fill={TAS} opacity={0.06 * ac(f, kBahce, 20)} />
        <circle cx={x0} cy={y0} r={1520} fill="none" stroke={tema.cizgi} strokeDasharray="4 8" opacity={0.4 + 0.6 * ac(f, kAy)} />
        <circle cx={x0 + 1520} cy={y0} r={Math.max(4, 1737 * s)} fill={KREM} opacity={0.5 + 0.5 * ac(f, kAy)} />
        <text x={x0 + 1520} y={y0 - 30} fill={KREM} fontFamily={BASLIK} fontSize={26} textAnchor="middle" opacity={0.5 + 0.5 * ac(f, kAy)}>{t(dil, "Moon", "Ay")}</text>
        <text x={x0 + 1520} y={y0 + 46} fill={tema.ikincil} fontFamily={MONO} fontSize={20} textAnchor="middle" opacity={ac(f, kAy)}>{sayi(384399, dil)} km</text>
        <circle cx={x0} cy={y0} r={42164 * s} fill="none" stroke={MAVI} strokeDasharray="3 5" opacity={ac(f, kGeo)} />
        <text x={x0 + 42164 * s + 12} y={y0 - 120} fill={MAVI} fontFamily={BASLIK} fontSize={22} opacity={ac(f, kGeo)}>{t(dil, "geostationary ring · 35,786 km up", "sabit yörünge halkası · 35.786 km")}</text>
        <circle cx={x0} cy={y0} r={Re} fill={MAVI} opacity={0.5 + 0.5 * ac(f, kDunya)} />
        <circle cx={x0} cy={y0} r={Re + 14} fill="none" stroke={KREM} strokeWidth={2} opacity={ac(f, kDunya) * (1 - ac(f, kDunya + 60))} />
        <line x1={x0 + Re * 0.7} y1={y0 + Re * 0.7} x2={zx - zr * 0.7} y2={zy - zr * 0.7} stroke={tema.cizgi} opacity={ac(f, kIss) * 0.6} />
        <g opacity={ac(f, kIss)}>
          <clipPath id="u5buyutec"><circle cx={zx} cy={zy} r={zr} /></clipPath>
          <circle cx={zx} cy={zy} r={zr} fill={tema.zemin} stroke={tema.cizgi} />
          <g clipPath="url(#u5buyutec)">
            <rect x={zx - zr} y={zy + 40} width={2 * zr} height={zr} fill={MAVI} opacity={0.8} />
            <line x1={zx - zr} y1={zy + 40 - 418 * zs} x2={zx + zr} y2={zy + 40 - 418 * zs} stroke={KREM} strokeWidth={2} />
          </g>
          <text x={zx + zr + 16} y={zy + 40 - 418 * zs + 6} fill={KREM} fontFamily={BASLIK} fontSize={20}>{t(dil, "Space Station 413–423 km", "Uzay İstasyonu 413–423 km")}</text>
          <text x={zx + zr + 16} y={zy + 40 + 6} fill={tema.ikincil} fontFamily={BASLIK} fontSize={18}>{t(dil, "surface (magnified ×50)", "yüzey (×50 büyütülmüş)")}</text>
        </g>
      </svg>
      <Rozet sinif="OLCUM" dil={dil} tema={tema} stil={{ left: 120, top: 240 }} />
      <Yazi x={120} y={170} boy={40} renk={tema.metin} o={ac(f, 84)}>{t(dil, "Earth to Moon, one scale", "Dünya’dan Ay’a, tek ölçek")}</Yazi>
      <Yazi x={x0 + 1520} y={y0 + 80} hiza="center" gen={400} boy={48} mono renk={KREM} o={ac(f, kAy)}>{t(dil, "1 lunar distance", "1 Ay mesafesi")}</Yazi>
      <Yazi x={120} y={1010} boy={18} renk={tema.ikincil}>{t(dil, "Linear scale: Earth, geostationary ring and Moon's distance all to scale", "Doğrusal ölçek: Dünya, sabit yörünge halkası ve Ay uzaklığı aynı ölçekte")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Geriye hesap: geçiş yılı vs keşif yılı
export const GeriyeSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kBos = useSoz(["hollow", "bos"], sure, sure * 0.1);
  const k97 = useSoz(["never", "oldugu"], sure, sure * 0.2);
  const kBak = useSoz(["watching", "bakmyor"], sure, sure * 0.55);
  const kDikkat = useSoz(["attention", "dikkatimizin"], sure, sure * 0.9);
  const L = M.once2000_liste.deger as number[][];
  const X = (y: number) => 180 + ((y - 1900) / 100) * 900;
  const Y = (y: number) => 840 - ((y - 1900) / 130) * 640;
  const ciz = interpolate(f, [kBos, kBos + sure * 0.35], [1900, 2000], kis);
  const gec = L.map((p) => p[1] - p[0]).sort((a, b) => a - b);
  const medyan = (gec[49] + gec[50]) / 2;
  const isaret = [1914, 1957, 1982];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={X(1900)} y1={Y(1900)} x2={X(2000)} y2={Y(1900)} stroke={tema.cizgi} />
        <line x1={X(1900)} y1={Y(1900)} x2={X(1900)} y2={Y(2030)} stroke={tema.cizgi} />
        {[1900, 1925, 1950, 1975, 2000].map((y) => <text key={"x" + y} x={X(y)} y={Y(1900) + 30} fill={tema.ikincil} fontFamily={MONO} fontSize={17} textAnchor="middle">{y}</text>)}
        {[1900, 1950, 2000, 2026].map((y) => <text key={"y" + y} x={X(1900) - 12} y={Y(y) + 6} fill={tema.ikincil} fontFamily={MONO} fontSize={17} textAnchor="end">{y}</text>)}
        <line x1={X(1900)} y1={Y(1900)} x2={X(2000)} y2={Y(2000)} stroke={YESIL} strokeDasharray="6 6" opacity={0.7} />
        <text x={X(1990)} y={Y(1990) + 36} fill={YESIL} fontFamily={BASLIK} fontSize={18} textAnchor="end">{t(dil, "seen at the time", "o anda görüldü")}</text>
        {L.filter((p) => p[0] <= ciz).map((p, i) => {
          const zaman = p[1] <= p[0] + 0.1; const vurgu = isaret.includes(p[0]) ? ac(f, kBak) : 0;
          return (
            <g key={i}>
              {!zaman && <line x1={X(p[0])} y1={Y(p[0])} x2={X(p[0])} y2={Y(p[1])} stroke={SOLUK} strokeWidth={0.8} opacity={0.35 + 0.5 * vurgu} />}
              <circle cx={X(p[0])} cy={Y(p[1])} r={zaman ? 6 : 4 + 2 * vurgu} fill={zaman ? TAS : "none"} stroke={zaman ? "none" : vurgu ? KREM : SOLUK} strokeWidth={1.4} opacity={zaman ? ac(f, k97) : 0.9} />
            </g>
          );
        })}
      </svg>
      <Yazi x={180} y={130} boy={26} renk={tema.metin}>{t(dil, "The 100 passes before 2000: when they happened → when the rock was first seen", "2000 öncesi 100 geçiş: ne zaman oldu → kaya ilk ne zaman görüldü")}</Yazi>
      <Yazi x={180} y={175} boy={20} renk={tema.ikincil}>{t(dil, "x: year of the pass · y: first observation (JPL SBDB)", "x: geçiş yılı · y: ilk gözlem (JPL SBDB)")}</Yazi>
      <Etiket ust={t(dil, "Not seen at the time", "O anda görülmedi")} deger={`97 / 100`} alt={t(dil, "found later, orbits run backwards", "sonradan bulundu, yörünge geriye işletildi")} sinif="OLCUM" dil={dil} tema={tema} giris={k97} stil={{ left: 1260, top: 230 }} boy={64} />
      <Etiket ust={t(dil, "Typical delay", "Tipik gecikme")} deger={`${sayi(medyan, dil)} ${t(dil, "years", "yıl")}`} alt={t(dil, "median, pass → first observation", "medyan, geçiş → ilk gözlem")} sinif="ANALITIK" dil={dil} tema={tema} giris={kBak} stil={{ left: 1260, top: 520 }} boy={56} />
      <Yazi x={1260} y={790} boy={34} renk={KREM} o={ac(f, kDikkat)} gen={600}>{t(dil, "A record of our attention.", "Dikkatimizin kaydı.")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Teleskoplar: kırpışma + kör nokta
export const TeleskopSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kKor = useSoz(["blind", "kor"], sure, sure * 0.6);
  const kGunes = useSoz(["sun", "gunes"], sure, sure * 0.72);
  const poz = Math.floor(f / 24) % 3;
  const yildiz = useMemo(() => Array.from({ length: 90 }, (_, i) => [random("y" + i) * 640, random("z" + i) * 420, 0.6 + random("p" + i) * 1.8]), []);
  const px = 80, py = 220;
  const ex = 1460, ey = 560, er = 70;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g opacity={1 - 0.5 * ac(f, kKor)}>
          <rect x={px} y={py} width={640} height={420} fill="#0a0e16" stroke={tema.cizgi} />
          {yildiz.map(([x, y, r], i) => <circle key={i} cx={px + x} cy={py + y} r={r} fill={KREM} opacity={0.8} />)}
          <circle cx={px + 250 + poz * 60} cy={py + 260 - poz * 22} r={2.6} fill={KREM} />
          <circle cx={px + 250 + poz * 60} cy={py + 260 - poz * 22} r={14} fill="none" stroke={TAS} strokeWidth={2} />
          <text x={px} y={py - 16} fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{t(dil, `exposure ${poz + 1} / 3`, `poz ${poz + 1} / 3`)}</text>
        </g>
        <g opacity={0.3 + 0.7 * ac(f, kKor)}>
          <circle cx={1880} cy={ey} r={120} fill="#ffd27a" opacity={ac(f, kGunes)} />
          <path d={`M ${ex} ${ey} L ${ex + 380} ${ey - 260} A 470 470 0 0 1 ${ex + 380} ${ey + 260} Z`} fill={KIRMIZI} opacity={0.18} />
          <path d={`M ${ex} ${ey} L ${ex - 420} ${ey - 300} A 520 520 0 0 0 ${ex - 420} ${ey + 300} Z`} fill={MAVI} opacity={0.12} />
          <circle cx={ex} cy={ey} r={er} fill={MAVI} />
          <path d={`M ${ex} ${ey - er} A ${er} ${er} 0 0 0 ${ex} ${ey + er} Z`} fill="#05070c" opacity={0.65} />
          <text x={ex - 260} y={ey - 320} fill={MAVI} fontFamily={BASLIK} fontSize={24} textAnchor="middle">{t(dil, "night side: telescopes look here", "gece yüzü: teleskoplar buraya bakar")}</text>
          <text x={ex + 250} y={ey + 320} fill={KIRMIZI} fontFamily={BASLIK} fontSize={24} textAnchor="middle">{t(dil, "blind spot: daytime sky", "kör nokta: gündüz göğü")}</text>
        </g>
      </svg>
      <Yazi x={px} y={680} boy={26} renk={tema.metin} gen={700}>{t(dil, "Same patch of sky, minutes apart: the stars stay, the asteroid moves.", "Aynı gök parçası, dakikalar arayla: yıldızlar kalır, asteroit kayar.")}</Yazi>
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ left: px, top: 780 }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- İsimler: 2020 VT4
const HARF = "ABCDEFGHJKLMNOPQRSTUVWXY"; // I yok (yarım ay harfleri)
const SIRA = "ABCDEFGHJKLMNOPQRSTUVWXYZ"; // I yok (sıra harfleri, 25)
export const IsimlerSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kYil = useSoz(["discovery", "kesif"], sure, sure * 0.22);
  const kHarf = useSoz(["first", "ilk"], sure, sure * 0.32);
  const kSira = useSoz(["second", "ikinci"], sure, sure * 0.5);
  const kKalici = useSoz(["permanent", "kalc"], sure, sure * 0.8);
  const AYLAR_EN = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");
  const AYLAR_TR = "Oca Şub Mar Nis May Haz Tem Ağu Eyl Eki Kas Ara".split(" ");
  const sira = 4 * 25 + SIRA.indexOf("T") + 1;
  const parca = (metin: string, k: number, renk: string) => <span style={{ color: f >= k ? renk : tema.metin }}>{metin}</span>;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 150, textAlign: "center", fontFamily: MONO, fontSize: 150, fontWeight: 600, opacity: 1 - 0.7 * ac(f, kKalici) }}>
        {parca("2020 ", kYil, KREM)}{parca("V", kHarf, TAS)}{parca("T4", kSira, MAVI)}
      </div>
      <Yazi x={560} y={350} boy={26} renk={KREM} o={ac(f, kYil) * (1 - ac(f, kKalici))}>{t(dil, "year of discovery", "keşif yılı")}</Yazi>
      <svg width={1920} height={1080} style={{ position: "absolute" }} opacity={ac(f, kHarf) * (1 - ac(f, kKalici))}>
        {HARF.split("").map((h, i) => {
          const x = 150 + i * 68; const v = h === "V" || h === "A";
          return (
            <g key={h}>
              <rect x={x} y={460} width={58} height={70} rx={6} fill={v ? TAS : "none"} fillOpacity={v ? 0.25 : 0} stroke={v ? TAS : tema.cizgi} />
              <text x={x + 29} y={507} fill={v ? TAS : tema.metin} fontFamily={MONO} fontSize={30} textAnchor="middle">{h}</text>
              {i % 2 === 0 && <text x={x + 63} y={560} fill={tema.ikincil} fontFamily={MONO} fontSize={16} textAnchor="middle">{(dil === "tr" ? AYLAR_TR : AYLAR_EN)[i / 2]}</text>}
            </g>
          );
        })}
        <text x={150} y={440} fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "first letter = half-month (no I): A = 1–15 Jan … V = 1–15 Nov", "ilk harf = ayın yarısı (I yok): A = 1–15 Oca … V = 1–15 Kas")}</text>
      </svg>
      <Yazi x={150} y={620} boy={30} renk={MAVI} o={ac(f, kSira) * (1 - ac(f, kKalici))} gen={1600}>
        {t(dil, `T4: T is the 19th letter (no I), the 4 means 4 full laps of 25 → 4 × 25 + 19 = ${sira}th rock designated in that half-month`, `T4: T 19. harf (I yok), 4 ise 25'lik 4 tam tur demek → 4 × 25 + 19 = o yarım ayda adlandırılan ${sira}. kaya`)}
      </Yazi>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ left: 150, top: 720 }} o={ac(f, kSira) * (1 - ac(f, kKalici))} />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 440, textAlign: "center", opacity: ac(f, kKalici) }}>
        <div style={{ fontFamily: MONO, fontSize: 110, fontWeight: 600, color: KREM }}>99942</div>
        <div style={{ fontFamily: BASLIK, fontSize: 40, color: TAS, marginTop: 10 }}>Apophis · (2004 MN4)</div>
        <div style={{ fontFamily: BASLIK, fontSize: 24, color: tema.ikincil, marginTop: 14 }}>{t(dil, "permanent number after the orbit is secured · provisional name kept in brackets", "yörünge kesinleşince kalıcı numara · geçici ad parantez içinde kalır")}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- En yakın on (tablo)
export const EnyakinTamSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kUc11 = useSoz(["last", "gecen"], sure, sure * 0.3);
  const k7 = useSoz(["spotted", "fark"], sure, sure * 0.5);
  const kIki = useSoz(["second", "ikincisi"], sure, sure * 0.62);
  const kUc = useSoz(["third", "ucuncusu"], sure, sure * 0.72);
  const L = M.en_yakin10.deger as { ad: string; tarih: string; yukseklik_km: number; v_kms: number; cap_m: number[] }[];
  const vurgu = (i: number) => (i === 0 ? ac(f, kUc11) : i === 1 ? ac(f, kIki) : i === 2 ? ac(f, kUc) : 0);
  const bar = (km: number) => (km / 3400) * 400;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={120} y={110} boy={34} renk={tema.metin}>{t(dil, "The 10 closest passes on record (impacts excluded)", "Kayıtlardaki en yakın 10 geçiş (çarpmalar hariç)")}</Yazi>
      <Rozet sinif="OLCUM" dil={dil} tema={tema} stil={{ left: 120, top: 160 }} />
      <div style={{ position: "absolute", left: 120, top: 210, fontFamily: MONO, fontSize: 18, color: tema.ikincil, display: "flex", width: 1300 }}>
        <span style={{ width: 200 }}>{t(dil, "name", "ad")}</span><span style={{ width: 190 }}>{t(dil, "date (UTC)", "tarih (UTC)")}</span>
        <span style={{ width: 520 }}>{t(dil, "height above surface (km)", "yüzeyden yükseklik (km)")}</span><span style={{ width: 110 }}>km/s</span><span>{t(dil, "size (rough)", "boyut (kaba)")}</span>
      </div>
      {L.map((x, i) => {
        const g = ac(f, 10 + i * 6); const v = vurgu(i);
        return (
          <div key={x.ad} style={{ position: "absolute", left: 120, top: 250 + i * 62, opacity: g * (1 - 0.45 * Math.max(0, ac(f, kUc11) - v)), display: "flex", alignItems: "center", width: 1300, fontFamily: MONO, fontSize: 24, color: v > 0.5 ? KREM : tema.metin }}>
            <span style={{ width: 200 }}>{x.ad}</span>
            <span style={{ width: 190, fontSize: 20 }}>{x.tarih.slice(0, 11)}</span>
            <span style={{ width: 520, display: "flex", alignItems: "center", gap: 12 }}>
              <span style={{ display: "inline-block", height: 14, width: bar(x.yukseklik_km) * g, background: v > 0.5 ? TAS : SOLUK }} />{sayi(x.yukseklik_km, dil)}
            </span>
            <span style={{ width: 110 }}>{sayi(x.v_kms, dil, 1)}</span>
            <span>{sayi(x.cap_m[0], dil, 1)}–{sayi(x.cap_m[1], dil, 1)} m</span>
          </div>
        );
      })}
      <Etiket ust={t(dil, "2025 UC11 · spotted before arrival", "2025 UC11 · gelmeden fark edildi")} deger={t(dil, "≈ 7 h", "≈ 7 sa")} alt={t(dil, "South Pacific · 30 Oct 2025", "Güney Pasifik · 30 Eki 2025")} sinif="OLCUM" dil={dil} tema={tema} giris={k7} stil={{ left: 1480, top: 260 }} boy={56} />
      <Yazi x={120} y={1010} boy={18} renk={tema.ikincil}>{t(dil, "NASA/JPL CAD · sizes from brightness, reflectivity 0.05–0.25 assumed", "NASA/JPL CAD · boyutlar parlaklıktan, yansıtıcılık 0,05–0,25 varsayımı")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Boyut: parlaklıktan çap
export const BoyutSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kKoyu = useSoz(["dark", "koyu"], sure, sure * 0.25);
  const kAralik = useSoz(["range", "aralk"], sure, sure * 0.4);
  const kUc = useSoz(["somewhere", "yakn"], sure, sure * 0.5);
  const kVt = useSoz(["from", "deki"], sure, sure * 0.6);
  const kApo = useSoz(["apophis"], sure, sure * 0.85);
  const X = (m: number) => 820 + ((Math.log10(m) + 1) / 4) * 940; // 0,1 m – 1.000 m log
  const satir = (y: number, ad: string, lo: number, hi: number, g: number, nokta?: number) => (
    <g opacity={g}>
      <text x={800} y={y + 6} fill={tema.metin} fontFamily={MONO} fontSize={22} textAnchor="end">{ad}</text>
      <line x1={X(lo)} y1={y} x2={X(hi)} y2={y} stroke={TAS} strokeWidth={10} strokeLinecap="round" />
      {nokta && <circle cx={X(nokta)} cy={y} r={9} fill={KREM} />}
      <text x={X(hi) + 18} y={y + 7} fill={tema.ikincil} fontFamily={MONO} fontSize={20}>{nokta ? `${sayi(lo, dil)} ↔ ${sayi(nokta, dil)} m` : `${sayi(lo, dil, lo < 1 ? 1 : 0)}–${sayi(hi, dil, hi < 1 ? 1 : 0)} m`}</text>
    </g>
  );
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g opacity={ac(f, 12)}>
          <circle cx={260} cy={420} r={130} fill="#3a3f48" />
          <circle cx={560} cy={420} r={58} fill="#e8e2d2" />
        </g>
        <g opacity={ac(f, kKoyu)}>
          <text x={410} y={630} fill={tema.metin} fontFamily={BASLIK} fontSize={26} textAnchor="middle">{t(dil, "same brightness in a telescope", "teleskopta aynı parlaklık")}</text>
          <text x={260} y={590} fill={tema.ikincil} fontFamily={BASLIK} fontSize={20} textAnchor="middle">{t(dil, "large, dark", "büyük, koyu")}</text>
          <text x={560} y={590} fill={tema.ikincil} fontFamily={BASLIK} fontSize={20} textAnchor="middle">{t(dil, "small, shiny", "küçük, parlak")}</text>
        </g>
        <g opacity={ac(f, kAralik)}>
          <line x1={X(0.1)} y1={760} x2={X(1000)} y2={760} stroke={tema.cizgi} />
          {[0.1, 1, 10, 100, 1000].map((m) => <text key={m} x={X(m)} y={792} fill={tema.ikincil} fontFamily={MONO} fontSize={17} textAnchor="middle">{sayi(m, dil, m < 1 ? 1 : 0)} m</text>)}
        </g>
        {satir(420, "2025 UC11", (M.uc11_cap_m.deger as number[])[0], (M.uc11_cap_m.deger as number[])[1], ac(f, kUc))}
        {satir(520, "2020 VT4", 5.0, 11.3, ac(f, kVt))}
        {satir(620, "Apophis", 340, 342, ac(f, kApo), 342)}
      </svg>
      <Yazi x={820} y={170} boy={30} renk={tema.metin} o={ac(f, kAralik)}>{t(dil, "Size from brightness: D = 1329 km / √p · 10^(−H/5)", "Parlaklıktan boyut: D = 1329 km / √p · 10^(−H/5)")}</Yazi>
      <Yazi x={820} y={220} boy={22} renk={tema.ikincil} o={ac(f, kAralik)} gen={980}>{t(dil, "p = reflectivity, unknown for most rocks: 0.05–0.25 gives a ×2.2 range", "p = yansıtıcılık, çoğu kaya için bilinmiyor: 0,05–0,25 aralığı ×2,2 belirsizlik verir")}</Yazi>
      <Rozet sinif="OLCEKLEME" dil={dil} tema={tema} stil={{ left: 820, top: 290 }} o={ac(f, kAralik)} />
      <Yazi x={820} y={850} boy={22} renk={tema.ikincil} o={ac(f, kApo)} gen={1000}>{t(dil, "Apophis: reflectivity measured (0.35) → formula 342 m · NASA 340 m (test passed)", "Apophis: yansıtıcılık ölçülmüş (0,35) → formül 342 m · NASA 340 m (test geçti)")}</Yazi>
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ left: 160, top: 680 }} o={ac(f, kKoyu)} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Atmosfer: ateş topları
export const AtmosferSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kSensor = useSoz(["sensors", "sensorleri"], sure, sure * 0.5);
  const yol = Math.min(1, Math.max(0, ((f - 10) % 150) / 120));
  const x = 200 + yol * 620, y = 120 + yol * 560;
  const parca = yol > 0.72;
  const yillar: Record<number, number> = {};
  AT.forEach((p) => { yillar[p[3]] = (yillar[p[3]] ?? 0) + 1; });
  const maxY = Math.max(...Object.values(yillar));
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs><linearGradient id="u5hava" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#05070c" /><stop offset="1" stopColor="#1a3550" /></linearGradient></defs>
        <rect x={80} y={80} width={900} height={760} fill="url(#u5hava)" />
        <rect x={80} y={820} width={900} height={20} fill="#2b4a2f" />
        {!parca && <line x1={x - 120 * Math.min(1, yol * 3)} y1={y - 108 * Math.min(1, yol * 3)} x2={x} y2={y} stroke={yol > 0.35 ? "#ffd27a" : SOLUK} strokeWidth={yol > 0.35 ? 6 : 2} strokeLinecap="round" />}
        {!parca && <circle cx={x} cy={y} r={yol > 0.35 ? 12 : 5} fill={yol > 0.35 ? "#fff1c4" : SOLUK} />}
        {parca && [0, 1, 2, 3, 4, 5].map((i) => {
          const d = (yol - 0.72) * 600; const a = 0.6 + (i - 2.5) * 0.12;
          return <circle key={i} cx={x - 40 + Math.cos(a) * d * (0.6 + 0.1 * i)} cy={y - 30 + Math.sin(a) * d * 0.5} r={Math.max(0, 5 - d / 60)} fill="#ffd27a" opacity={Math.max(0, 1 - d / 260)} />;
        })}
      </svg>
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ left: 100, top: 100 }} />
      <Yazi x={100} y={870} boy={22} renk={tema.ikincil} gen={880}>{t(dil, "Entry faster than 11 km/s → heating → break-up high in the air (schematic)", "Saniyede 11 km'den hızlı giriş → ısınma → havada yüksekte parçalanma (şema)")}</Yazi>
      <Etiket ust={t(dil, "Large fireballs logged since 1988", "1988'den beri kaydedilen büyük ateş topları")} deger={sayi(M["ateştopu_sayisi"].deger, dil)} alt={t(dil, "US government sensors · published by NASA/JPL", "ABD devlet sensörleri · NASA/JPL yayımlıyor")} sinif="OLCUM" dil={dil} tema={tema} giris={kSensor} stil={{ left: 1080, top: 160 }} boy={72} />
      <svg width={1920} height={1080} style={{ position: "absolute" }} opacity={ac(f, kSensor + 30)}>
        {Object.entries(yillar).map(([yy, n]) => {
          const xx = 1080 + (Number(yy) - 1988) * 19; const h = (n / maxY) * 220;
          return <rect key={yy} x={xx} y={800 - h} width={14} height={h} fill={TAS} opacity={0.8} />;
        })}
        <text x={1080} y={830} fill={tema.ikincil} fontFamily={MONO} fontSize={16}>1988</text>
        <text x={1080 + 38 * 19} y={830} fill={tema.ikincil} fontFamily={MONO} fontSize={16} textAnchor="end">2026</text>
        <text x={1080} y={560} fill={tema.ikincil} fontFamily={BASLIK} fontSize={18}>{t(dil, "per year, the 888 with a published position", "yıllık, konumu yayımlanmış 888 tanesi")}</text>
      </svg>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Harita: ateş topu konumları
export const HaritaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kSina = useSoz(["tested", "snad"], sure, sure * 0.35);
  const k708 = useSoz(["ocean", "okyanus"], sure, sure * 0.5);
  const k73 = useSoz(["record", "kayd"], sure, sure * 0.65);
  const kara = useKara();
  const W = 1400, H = 700;
  const proj = useMemo(() => geoEquirectangular().scale(W / (2 * Math.PI)).translate([80 + W / 2, 140 + H / 2]), []);
  const yolu = useMemo(() => geoPath(proj), [proj]);
  const sirali = useMemo(() => [...AT].sort((a, b) => a[3] - b[3]), []);
  const kac = Math.floor(interpolate(f, [10, sure * 0.3], [0, sirali.length], kis));
  const pay = M.atestopu_okyanus_payi.deger as number;
  const cubuk = (y: number, ad: string, v: number, renk: string, g: number) => (
    <g opacity={g}>
      <text x={1540} y={y - 12} fill={tema.ikincil} fontFamily={BASLIK} fontSize={20}>{ad}</text>
      <rect x={1540} y={y} width={300} height={26} fill="none" stroke={tema.cizgi} />
      <rect x={1540} y={y} width={300 * v * g} height={26} fill={renk} />
      <text x={1840} y={y + 60} fill={tema.metin} fontFamily={MONO} fontSize={30} textAnchor="end">{yuzde(v * 100, dil)}</text>
    </g>
  );
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={80} y={140} width={W} height={H} fill="#0b1830" />
        {kara && <path d={yolu(kara) ?? ""} fill="#26324a" stroke="rgba(238,243,250,0.25)" strokeWidth={0.6} />}
        {sirali.slice(0, kac).map((p, i) => {
          const q = proj([p[0], p[1]]); if (!q) return null;
          const r = 2.5 + Math.max(0, Math.log10(p[2] * 10)) * 3;
          return <circle key={i} cx={q[0]} cy={q[1]} r={r} fill={TAS} opacity={0.75} />;
        })}
        {cubuk(330, t(dil, "Earth's surface that is ocean", "Dünya yüzeyinin okyanus payı"), 0.708, MAVI, ac(f, k708))}
        {cubuk(520, t(dil, "Fireballs over ocean", "Okyanus üstündeki ateş topları"), pay, TAS, ac(f, k73))}
      </svg>
      <Yazi x={80} y={80} boy={26} renk={tema.metin}>{t(dil, `${sayi(M.atestopu_konumlu.deger, dil)} fireballs with a published position, 1988–2026`, `Konumu yayımlanmış ${sayi(M.atestopu_konumlu.deger, dil)} ateş topu, 1988–2026`)}</Yazi>
      <Rozet sinif="OLCUM" dil={dil} tema={tema} stil={{ left: 80, top: 860 }} />
      <Yazi x={1540} y={210} boy={22} renk={tema.ikincil} o={ac(f, kSina)} gen={330}>{t(dil, "If they fall at random, these two should match.", "Rastgele düşüyorlarsa bu ikisi eşleşmeli.")}</Yazi>
      <Yazi x={1540} y={680} boy={22} renk={YESIL} o={ac(f, k73 + 30)} gen={330}>{t(dil, "✓ within expected scatter (±2σ, test passed)", "✓ beklenen saçılma içinde (±2σ, test geçti)")}</Yazi>
      <Yazi x={300} y={866} boy={18} renk={tema.ikincil}>{t(dil, "Dot size ∝ log energy · map: Natural Earth · data: NASA/JPL Fireball API", "Nokta boyu ∝ log enerji · harita: Natural Earth · veri: NASA/JPL Fireball API")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Hız: enerji korunumu
export const HizSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kIlk = useSoz(["first", "birincisi"], sure, sure * 0.12);
  const kIki = useSoz(["second", "ikincisi"], sure, sure * 0.35);
  const k11 = useSoz(["guarantees", "garanti"], sure, sure * 0.55);
  const kTest = useSoz(["checked", "snad"], sure, sure * 0.7);
  const x0 = 160, y0 = 820, w = 1000, h = 600;
  const X = (r: number) => x0 + ((60 - r) / 59) * w; // r: Dünya yarıçapı, 60 → 1
  const Y = (v: number) => y0 - (v / 25) * h;
  const egri = (vinf: number) => Array.from({ length: 120 }, (_, i) => { const r = 60 - (i / 119) * 59; return `${i ? "L" : "M"}${X(r).toFixed(1)},${Y(Math.sqrt(vinf * vinf + (V_KACIS * V_KACIS) / r)).toFixed(1)}`; }).join(" ");
  const enerji = testler.find((x) => x.ad.startsWith("Enerji korunumu"));
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={x0} y1={y0} x2={x0 + w} y2={y0} stroke={tema.cizgi} />
        <line x1={x0} y1={y0} x2={x0} y2={y0 - h} stroke={tema.cizgi} />
        {[0, 5, 10, 15, 20, 25].map((v) => <text key={v} x={x0 - 12} y={Y(v) + 6} fill={tema.ikincil} fontFamily={MONO} fontSize={17} textAnchor="end">{v}</text>)}
        {[60, 40, 20, 1].map((r) => <text key={r} x={X(r)} y={y0 + 30} fill={tema.ikincil} fontFamily={MONO} fontSize={17} textAnchor="middle">{r === 1 ? t(dil, "surface", "yüzey") : `${r} R⊕`}</text>)}
        <text x={x0} y={y0 - h - 20} fill={tema.ikincil} fontFamily={BASLIK} fontSize={20}>km/s</text>
        {[[0, SOLUK, kIki], [5, MAVI, kIlk], [12, TAS, kIlk + 15]].map(([v, renk, k]) => (
          <g key={v as number} opacity={ac(f, k as number)}>
            <path d={egri(v as number)} fill="none" stroke={renk as string} strokeWidth={3} />
            <text x={X(58)} y={Y(Math.sqrt((v as number) ** 2 + (V_KACIS * V_KACIS) / 58)) - 12} fill={renk as string} fontFamily={MONO} fontSize={18}>v∞ = {v as number}</text>
          </g>
        ))}
        <line x1={X(1)} y1={Y(V_KACIS)} x2={x0} y2={Y(V_KACIS)} stroke={KREM} strokeDasharray="5 5" opacity={ac(f, k11)} />
        <text x={X(1) - 10} y={Y(V_KACIS) + 28} fill={KREM} fontFamily={MONO} fontSize={20} textAnchor="end" opacity={ac(f, k11)}>11.2 km/s</text>
      </svg>
      <Yazi x={1240} y={180} boy={34} renk={tema.metin} o={ac(f, kIlk)}>v² = v∞² + 2GM / r</Yazi>
      <Yazi x={1240} y={240} boy={22} renk={tema.ikincil} o={ac(f, kIlk)} gen={600}>{t(dil, "v∞: speed far away (its own orbit) · 2GM/r: added by Earth's gravity", "v∞: uzaktaki hız (kendi yörüngesi) · 2GM/r: Dünya çekiminin eklediği")}</Yazi>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ left: 1240, top: 330 }} o={ac(f, kIlk)} />
      <Etiket ust={t(dil, "Checked against NASA records", "NASA kayıtlarıyla sınandı")} deger={`${sayi(1655, dil)} / ${sayi(1655, dil)} ✓`} alt={enerji ? (dil === "tr" ? enerji.detay : enerji.detay_en) : ""} sinif="ANALITIK" dil={dil} tema={tema} giris={kTest} stil={{ left: 1240, top: 470 }} boy={56} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Odaklama: sayısal yörüngeler
const GM_R = 398600.4418 / 6371; // (km/s)² · R⊕
const yorunge = (b: number, vinf: number) => {
  let x = -14, y = b; const r0 = Math.hypot(x, y);
  let vx = Math.sqrt(vinf * vinf + (2 * GM_R) / r0), vy = 0;
  const p: number[][] = [[x, y]]; const dt = 0.004 / Math.max(1, vinf / 5);
  for (let i = 0; i < 20000; i++) {
    const r = Math.hypot(x, y); if (r < 1) return { p, carpti: true };
    const a = -GM_R / (r * r * r);
    vx += a * x * dt; vy += a * y * dt; x += vx * dt; y += vy * dt;
    if (i % 6 === 0) p.push([x, y]);
    if (x > 11 || Math.abs(y) > 9) break;
  }
  return { p, carpti: false };
};
export const OdakSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const k12 = useSoz(["arriving", "gelen"], sure, sure * 0.2);
  const k5 = useSoz(["slower", "yavas"], sure, sure * 0.55);
  const yavas = f >= k5;
  const v = yavas ? 5 : 12;
  const yollar = useMemo(() => ({
    12: Array.from({ length: 13 }, (_, i) => yorunge(-3 + i * 0.5, 12)),
    5: Array.from({ length: 13 }, (_, i) => yorunge(-3 + i * 0.5, 5)),
  }), []);
  const cx = 820, cy = 540, s = 52;
  const etkin = Math.sqrt(1 + (V_KACIS * V_KACIS) / (v * v));
  const ciz = interpolate(f, [yavas ? k5 : 6, (yavas ? k5 : 6) + 70], [0, 1], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {yollar[v].map((y, i) => {
          const n = Math.max(2, Math.floor(y.p.length * ciz));
          const d = y.p.slice(0, n).map((q, j) => `${j ? "L" : "M"}${(cx + q[0] * s).toFixed(1)},${(cy - q[1] * s).toFixed(1)}`).join(" ");
          return <path key={i} d={d} fill="none" stroke={y.carpti ? TAS : SOLUK} strokeWidth={y.carpti ? 2.4 : 1.4} opacity={0.9} />;
        })}
        <circle cx={cx} cy={cy} r={s} fill={MAVI} />
        <circle cx={cx} cy={cy} r={s * etkin} fill="none" stroke={KREM} strokeDasharray="6 6" opacity={ac(f, yavas ? k5 + 40 : k12 + 20)} />
        <line x1={cx - 14 * s} y1={cy - s * etkin} x2={cx} y2={cy - s * etkin} stroke={KREM} strokeDasharray="2 6" opacity={0.5 * ac(f, yavas ? k5 + 40 : k12 + 20)} />
      </svg>
      <Etiket ust={t(dil, `Effective target at ${v} km/s`, `${v} km/s'de etkin hedef`)} deger={`× ${sayi(etkin, dil, 2)}`} alt={t(dil, "√(1 + v_esc² / v∞²) · Earth's width", "√(1 + v_kaçış² / v∞²) · Dünya genişliği")} sinif="ANALITIK" dil={dil} tema={tema} giris={yavas ? k5 + 20 : k12} stil={{ left: 1500, top: 260 }} boy={64} />
      <Yazi x={1500} y={600} boy={20} renk={tema.ikincil} gen={380}>{t(dil, "Paths computed step by step under Earth's gravity alone. Orange: hits.", "Yollar yalnız Dünya çekimiyle adım adım hesaplandı. Turuncu: çarpanlar.")}</Yazi>
      <Rozet sinif="SAYISAL" dil={dil} tema={tema} stil={{ left: 1500, top: 700 }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Önceden görülenler: 2008 TC3
export const OncedenSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const k20 = useSoz(["hours", "saat"], sure, sure * 0.15);
  const kSudan = useSoz(["sudanese", "sudan"], sure, sure * 0.45);
  const k13 = useSoz(["since", "gunden"], sure, sure * 0.75);
  const met = M.tc3_meteorit.deger as number[];
  const x0 = 160, w = 1100;
  const imle = interpolate(f, [k20, k20 + sure * 0.3], [0, 1], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={x0} y={140} boy={34} renk={tema.metin}>2008 TC3 · 6–7 {t(dil, "Oct 2008", "Eki 2008")}</Yazi>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={x0} y1={360} x2={x0 + w} y2={360} stroke={tema.cizgi} />
        {Array.from({ length: 21 }, (_, i) => <line key={i} x1={x0 + (i / 20) * w} y1={352} x2={x0 + (i / 20) * w} y2={368} stroke={tema.cizgi} />)}
        <rect x={x0} y={346} width={w * imle} height={28} fill={TAS} opacity={0.35} />
        <circle cx={x0} cy={360} r={10} fill={MAVI} opacity={ac(f, k20)} />
        <circle cx={x0 + w} cy={360} r={10} fill={KIRMIZI} opacity={ac(f, k20 + 20)} />
        <text x={x0} y={320} fill={MAVI} fontFamily={BASLIK} fontSize={22} opacity={ac(f, k20)}>{t(dil, "discovered (Arizona)", "keşif (Arizona)")}</text>
        <text x={x0 + w} y={320} fill={KIRMIZI} fontFamily={BASLIK} fontSize={22} textAnchor="end" opacity={ac(f, k20 + 20)}>{t(dil, "impact, Sudan", "çarpma, Sudan")}</text>
        <text x={x0 + w / 2} y={410} fill={tema.metin} fontFamily={MONO} fontSize={24} textAnchor="middle" opacity={ac(f, k20)}>{t(dil, "≈ 20 hours", "≈ 20 saat")}</text>
        <g opacity={ac(f, k13)}>
          {Array.from({ length: M.tahmin_edilen_carpma.deger }, (_, i) => <rect key={i} x={x0 + i * 56} y={700} width={44} height={44} rx={6} fill={TAS} opacity={ac(f, k13 + i * 3)} />)}
          <text x={x0} y={680} fill={tema.ikincil} fontFamily={BASLIK} fontSize={22}>{t(dil, "impacts predicted in advance, 2008–2026", "önceden tahmin edilen çarpmalar, 2008–2026")}</text>
        </g>
      </svg>
      <Etiket ust={t(dil, "Meteorites recovered", "Bulunan göktaşları")} deger={`≈ ${sayi(met[0], dil)} · ${sayi(met[1], dil, 1)} kg`} alt={t(dil, "Nubian Desert, Sudan", "Nübye Çölü, Sudan")} sinif="OLCUM" dil={dil} tema={tema} giris={kSudan} stil={{ left: 1380, top: 220 }} boy={48} />
      <Etiket ust={t(dil, "Predicted impacts · average warning", "Tahmin edilen çarpmalar · ortalama uyarı")} deger={`${M.tahmin_edilen_carpma.deger} · ≈ ${M.tahmin_ort_saat.deger} ${t(dil, "h", "sa")}`} sinif="OLCUM" dil={dil} tema={tema} giris={k13 + 20} stil={{ left: 1380, top: 560 }} boy={48} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 2024 YR4: belirsizlik bulutu (şema)
export const Yr4Sahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const k31 = useSoz(["briefly", "ksa"], sure, sure * 0.15);
  const kSifir = useSoz(["zero", "sfr"], sure, sure * 0.32);
  const kBulut = useSoz(["cloud", "bulutu"], sure, sure * 0.55);
  const kKuc = useSoz(["shrink", "kucult"], sure, sure * 0.7);
  const kKay = useSoz(["slides", "kayar"], sure, sure * 0.88);
  const ex = 1000, ey = 600, er = 26;
  const rx = interpolate(f, [kBulut, kKuc, kKuc + 60, kKay, kKay + 50], [620, 620, 150, 150, 60], kis);
  const ry = interpolate(f, [kBulut, kKuc, kKuc + 60, kKay, kKay + 50], [110, 110, 32, 32, 12], kis);
  const dx = interpolate(f, [kKay, kKay + 50], [40, 160], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Etiket ust={t(dil, "2024 YR4 · peak impact chance for 2032", "2024 YR4 · 2032 için tepe çarpma olasılığı")} deger={yuzde((M.yr4_max.deger as number) * 100, dil)} alt={t(dil, "18 Feb 2025 · ruled out a week later (NASA)", "18 Şub 2025 · bir hafta sonra dışlandı (NASA)")} sinif="OLCUM" dil={dil} tema={tema} giris={k31} stil={{ left: 120, top: 120 }} boy={64} />
      <Yazi x={120} y={350} boy={44} mono renk={YESIL} o={ac(f, kSifir)}>→ ≈ 0</Yazi>
      <svg width={1920} height={1080} style={{ position: "absolute" }} opacity={0.35 + 0.65 * ac(f, kBulut)}>
        <ellipse cx={ex + dx} cy={ey} rx={rx} ry={ry} fill={TAS} opacity={0.18} stroke={TAS} strokeDasharray="5 5" transform={`rotate(-8 ${ex + dx} ${ey})`} />
        <circle cx={ex} cy={ey} r={er} fill={MAVI} />
        <text x={ex} y={ey + 180} fill={tema.metin} fontFamily={BASLIK} fontSize={26} textAnchor="middle">
          {f < kKuc ? t(dil, "huge cloud: Earth covers a tiny share", "dev bulut: Dünya küçük bir payı kaplar") : f < kKay ? t(dil, "smaller cloud: Earth covers more → odds rise", "küçülen bulut: Dünya daha çok kaplar → olasılık artar") : t(dil, "cloud slides off Earth → odds drop to ≈ 0", "bulut Dünya'dan kayar → olasılık ≈ 0'a iner")}
        </text>
      </svg>
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ left: 1500, top: 880 }} o={ac(f, kBulut)} />
      <Yazi x={120} y={1010} boy={18} renk={tema.ikincil} o={ac(f, kBulut)}>{t(dil, "Cloud of possible positions: schematic, not to scale", "Olası konumlar bulutu: şema, ölçekli değil")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Büyükler: ≥ 140 m geçişler
export const BuyuklerSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kH = useSoz(["hazardous", "tehlikeli"], sure, sure * 0.15);
  const kOn = useSoz(["ten", "on"], sure, sure * 0.3);
  const kDokuz = useSoz(["afterwards", "sonradan"], sure, sure * 0.45);
  const kBir = useSoz(["radar", "radarla"], sure, sure * 0.7);
  const B = M.buyuk_1LD.deger as { ad: string; yil: number; ld: number; ilk_gozlem?: string }[];
  const sonra = M.buyuk_sonradan.deger as string[];
  const AD: Record<string, string> = { "308635": "2005 YU55", "153814": "2001 WN5", "99942": "Apophis" };
  const X = (y: number) => 140 + ((y - 1900) / 200) * 1300;
  const Y = (ld: number) => 820 - ld * 560;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={X(1900)} y1={Y(0)} x2={X(2100)} y2={Y(0)} stroke={tema.cizgi} />
        <line x1={X(2026.93)} y1={Y(0)} x2={X(2026.93)} y2={Y(1.05)} stroke={tema.cizgi} strokeDasharray="3 6" />
        <text x={X(2026.93) + 8} y={Y(1.05)} fill={tema.ikincil} fontFamily={BASLIK} fontSize={18}>{t(dil, "today", "bugün")}</text>
        {[1900, 1950, 2000, 2050, 2100].map((y) => <text key={y} x={X(y)} y={Y(0) + 30} fill={tema.ikincil} fontFamily={MONO} fontSize={17} textAnchor="middle">{y}</text>)}
        {[0, 0.5, 1].map((d) => <text key={d} x={X(1900) - 12} y={Y(d) + 6} fill={tema.ikincil} fontFamily={MONO} fontSize={17} textAnchor="end">{sayi(d, dil, 1)}</text>)}
        <text x={X(1900)} y={Y(1.12)} fill={tema.ikincil} fontFamily={BASLIK} fontSize={18}>{t(dil, "distance (Moon = 1)", "uzaklık (Ay = 1)")}</text>
        {B.map((x, i) => {
          const gelecek = x.yil >= 2027; const geç = sonra.includes(x.ad); const g = ac(f, kOn + i * 4);
          const ilk = x.ilk_gozlem ? Number(x.ilk_gozlem.slice(0, 4)) : null;
          const renk = gelecek ? MAVI : geç ? SOLUK : TAS;
          return (
            <g key={x.ad + x.yil} opacity={g}>
              {geç && ilk && <line x1={X(x.yil)} y1={Y(x.ld)} x2={X(ilk)} y2={Y(x.ld)} stroke={SOLUK} strokeDasharray="3 4" opacity={ac(f, kDokuz)} />}
              {geç && ilk && <circle cx={X(ilk)} cy={Y(x.ld)} r={3} fill={SOLUK} opacity={ac(f, kDokuz)} />}
              <circle cx={X(x.yil)} cy={Y(x.ld)} r={9} fill={geç ? "none" : renk} stroke={renk} strokeWidth={2} />
              {(!geç || gelecek) && <text x={X(x.yil) + 14} y={Y(x.ld) - 12} fill={renk} fontFamily={MONO} fontSize={17} opacity={gelecek ? 1 : ac(f, kBir)}>{AD[x.ad] ?? x.ad}</text>}
            </g>
          );
        })}
      </svg>
      <Etiket ust={t(dil, "“Potentially hazardous” size", "“Potansiyel tehlikeli” boyut")} deger="≈ 140 m" alt={t(dil, `H ≤ 22 → ≈ ${M.h22_cap_m.deger} m (reflectivity 0.14)`, `H ≤ 22 → ≈ ${M.h22_cap_m.deger} m (yansıtıcılık 0,14)`)} sinif="ANALITIK" dil={dil} tema={tema} giris={kH} stil={{ left: 1500, top: 140 }} boy={48} />
      <Etiket ust={t(dil, "Past big passes seen only afterwards", "Yalnızca sonradan görülen geçmiş büyük geçişler")} deger={`${sonra.length} / ${M.buyuk_1LD_gecmis_sayi.deger}`} alt={t(dil, "dashed: years until first observation", "kesikli: ilk gözleme kadar geçen yıllar")} sinif="OLCUM" dil={dil} tema={tema} giris={kDokuz} stil={{ left: 1500, top: 440 }} boy={48} />
      <Yazi x={1500} y={760} boy={20} renk={tema.ikincil} o={ac(f, kBir)} gen={380}>{t(dil, "Orange: 2005 YU55, Nov 2011, tracked by telescopes and Goldstone radar", "Turuncu: 2005 YU55, Kas 2011, teleskoplar ve Goldstone radarıyla izlendi")}</Yazi>
      <Yazi x={140} y={1010} boy={18} renk={tema.ikincil}>{t(dil, "Blue: known future passes · NASA/JPL CAD + SBDB", "Mavi: bilinen gelecek geçişler · NASA/JPL CAD + SBDB")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Gelecek: bilinen geçişler + Sentry
export const GelecekSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kWn5 = useSoz(["june", "haziran"], sure, sure * 0.15);
  const kRisk = useSoz(["risk"], sure, sure * 0.45);
  const kBin = useSoz(["more", "fazlas"], sure, sure * 0.55);
  const kEn = useSoz(["highest", "yuksek"], sure, sure * 0.68);
  const kTor = useSoz(["torino"], sure, sure * 0.93);
  const G = M.gelecek_liste.deger as number[][];
  const X = (y: number) => 120 + ((y - 2026) / 75) * 760;
  const Y = (ld: number) => 600 - ld * 380;
  const D = M.sentry_dagilim.deger as Record<string, number>;
  const maxD = Math.max(...Object.values(D));
  const hx = (k: number) => 1040 + (k + 10) * 76;
  const en = M.sentry_en_yuksek.deger as { ad: string; olasilik: number; cap_m: number; aralik: string };
  const buyuk = M.sentry_buyuk_olasiliklar.deger as number[];
  const ilk = ac(f, 6) * (1 - ac(f, kRisk) * 0.6);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g opacity={ilk}>
          <line x1={X(2026)} y1={Y(0)} x2={X(2101)} y2={Y(0)} stroke={tema.cizgi} />
          {[2026, 2050, 2075, 2100].map((y) => <text key={y} x={X(y)} y={Y(0) + 28} fill={tema.ikincil} fontFamily={MONO} fontSize={16} textAnchor="middle">{y}</text>)}
          {G.map((p, i) => {
            const buyukMu = p[2] <= 22;
            return <circle key={i} cx={X(p[0])} cy={Y(p[1])} r={buyukMu ? 8 : 3.5} fill={buyukMu ? MAVI : SOLUK} opacity={ac(f, 6 + i * 0.6)} />;
          })}
          <text x={X(2028.42) + 14} y={Y(0.647) - 12} fill={MAVI} fontFamily={MONO} fontSize={17} opacity={ac(f, kWn5)}>2001 WN5 · {t(dil, "Jun 2028", "Haz 2028")} · ≈ {sayi((M.wn5_2028.deger as { cap_km: number }).cap_km * 1000, dil)} m</text>
          <text x={X(2026)} y={Y(1.15)} fill={tema.metin} fontFamily={BASLIK} fontSize={24}>{t(dil, `${M.gelecek_1LD_sayisi.deger} known passes inside the Moon's orbit, to 2100`, `2100'e kadar Ay'ın yörüngesi içinden ${M.gelecek_1LD_sayisi.deger} bilinen geçiş`)}</text>
          <text x={X(2026)} y={Y(1.15) + 30} fill={tema.ikincil} fontFamily={BASLIK} fontSize={18}>{t(dil, "large dots: H ≤ 22 (≈ 140 m or more) · height = distance, Moon = 1", "büyük noktalar: H ≤ 22 (≈ 140 m ve üstü) · yükseklik = uzaklık, Ay = 1")}</text>
        </g>
        <g opacity={ac(f, kRisk)}>
          <text x={1040} y={170} fill={tema.metin} fontFamily={BASLIK} fontSize={24}>{t(dil, `NASA Sentry risk list: ${sayi(M.sentry_sayisi.deger, dil)} objects`, `NASA Sentry risk listesi: ${sayi(M.sentry_sayisi.deger, dil)} cisim`)}</text>
          <text x={1040} y={200} fill={tema.ikincil} fontFamily={BASLIK} fontSize={18}>{t(dil, "number of objects by cumulative impact chance (log scale)", "kümülatif çarpma olasılığına göre cisim sayısı (log ölçek)")}</text>
          {Object.entries(D).map(([k, n]) => {
            const kk = Number(k); if (kk < -10) return null; const h = (n / maxD) * 300;
            return (
              <g key={k}>
                <rect x={hx(kk)} y={600 - h} width={62} height={h} fill={kk >= -3 ? KIRMIZI : TAS} opacity={0.8} />
                <text x={hx(kk) + 31} y={592 - h} fill={tema.metin} fontFamily={MONO} fontSize={15} textAnchor="middle">{n}</text>
              </g>
            );
          })}
          {[-10, -8, -6, -4, -2, 0].map((k) => <text key={k} x={hx(k)} y={628} fill={tema.ikincil} fontFamily={MONO} fontSize={15} textAnchor="middle">10^{k}</text>)}
          <line x1={hx(-3)} y1={250} x2={hx(-3)} y2={610} stroke={KREM} strokeDasharray="5 5" opacity={ac(f, kBin)} />
          <text x={hx(-3) - 8} y={250} fill={KREM} fontFamily={BASLIK} fontSize={18} textAnchor="end" opacity={ac(f, kBin)}>{t(dil, "1 in 1,000", "binde bir")}</text>
          {buyuk.map((p, i) => <circle key={i} cx={hx(Math.log10(p))} cy={660} r={5} fill={MAVI} opacity={ac(f, kEn + 40)} />)}
          <text x={1040} y={700} fill={MAVI} fontFamily={BASLIK} fontSize={18} opacity={ac(f, kEn + 40)}>{t(dil, `the ${buyuk.length} objects ≥ 140 m: all below 1 in 1,000`, `≥ 140 m olan ${buyuk.length} cisim: hepsi binde birin altında`)}</text>
        </g>
      </svg>
      <Etiket ust={t(dil, "Below 1 in 1,000", "Binde birin altında")} deger={yuzde(M.sentry_binde_bir_alti.deger * 100, dil)} sinif="OLCUM" dil={dil} tema={tema} giris={kBin} stil={{ left: 120, top: 720 }} boy={44} />
      <Etiket ust={t(dil, `Highest: ${en.ad} · ≈ ${en.cap_m} m`, `En yüksek: ${en.ad} · ≈ ${en.cap_m} m`)} deger={`≈ ${yuzde(en.olasilik * 100, dil, 0)}`} alt={t(dil, `cumulative, ${en.aralik}`, `kümülatif, ${en.aralik}`)} sinif="OLCUM" dil={dil} tema={tema} giris={kEn} stil={{ left: 560, top: 720 }} boy={44} />
      <Yazi x={1040} y={760} boy={30} renk={YESIL} o={ac(f, kTor)}>{t(dil, `Torino scale > 0: ${M.sentry_torino_sifir_ustu.deger} objects`, `Torino ölçeği > 0: ${M.sentry_torino_sifir_ustu.deger} cisim`)}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Modellemediklerimiz
export const ModellenmeyenSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const maddeler: [string, string, string[]][] = [
    ["Our own impact probabilities (only NASA's)", "Kendi çarpma olasılıklarımız (yalnızca NASA'nınkiler)", ["probabilities", "olasl"]],
    ["Damage, casualties, craters", "Hasar, kayıp, krater", ["damage", "hasar"]],
    ["Exact sizes (×2 uncertain unless measured)", "Kesin boyutlar (ölçülmediyse ×2 belirsiz)", ["factor", "yanst"]],
    ["Rocks that passed unseen and were never found", "Görülmeden geçip hiç bulunamayan kayalar", ["incomplete", "eksik"]],
  ];
  const kSon = useSoz(["certainly", "kesinlikle"], sure, sure * 0.85);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={160} y={140} boy={44} renk={tema.metin}>{t(dil, "What we didn't do", "Yapmadıklarımız")}</Yazi>
      {maddeler.map(([en, tr, k], i) => <Madde key={en} i={i} metin={t(dil, en, tr)} kokler={k} sure={sure} />)}
      <Yazi x={160} y={720} boy={36} renk={KREM} o={ac(f, kSon)}>{t(dil, `True number of close passes > ${sayi(M.kayit_sayisi_1LD.deger, dil)}`, `Yakın geçişlerin gerçek sayısı > ${sayi(M.kayit_sayisi_1LD.deger, dil)}`)}</Yazi>
    </AbsoluteFill>
  );
};
const Madde: React.FC<{ i: number; metin: string; kokler: string[]; sure: number }> = ({ i, metin, kokler, sure }) => {
  const f = useCurrentFrame(); const k = useSoz(kokler, sure, sure * (0.1 + i * 0.18));
  return <div style={{ position: "absolute", left: 160, top: 260 + i * 100, opacity: ac(f, k), fontFamily: BASLIK, fontSize: 36, color: "#eef3fa" }}><span style={{ color: KIRMIZI }}>✕</span> {metin}</div>;
};

// ---------------------------------------------------------------- Nasıl sınadık
export const NasilSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kay = interpolate(f, [sure * 0.15, sure * 0.9], [0, Math.max(0, testler.length * 52 - 660)], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={120} y={100} boy={44} renk={tema.metin}>{t(dil, `${testler.length} automatic tests · ${testler.filter((x) => x.gecti).length} passed`, `${testler.length} otomatik test · ${testler.filter((x) => x.gecti).length} geçti`)}</Yazi>
      <div style={{ position: "absolute", left: 120, top: 200, width: 1680, height: 700, overflow: "hidden" }}>
        <div style={{ transform: `translateY(${-kay}px)` }}>
          {testler.map((x, i) => (
            <div key={i} style={{ display: "flex", gap: 20, alignItems: "baseline", height: 52, opacity: ac(f, 6 + i * 4), fontFamily: BASLIK, fontSize: 24, color: "#eef3fa" }}>
              <span style={{ color: x.gecti ? YESIL : KIRMIZI, fontFamily: MONO }}>{x.gecti ? "✓" : "✗"}</span>
              <span style={{ flex: 1, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{dil === "tr" ? x.ad : x.ad_en}</span>
              <span style={{ fontFamily: MONO, fontSize: 18, color: "#8e9bb0", maxWidth: 560, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", textAlign: "right" }}>{dil === "tr" ? x.detay : x.detay_en}</span>
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Pilot sahnelerinin tam sürüm ekleri
const CelyabinskTam: React.FC<SahneProps> = (p) => {
  const f = useCurrentFrame();
  const kKor = useSoz(["blind", "kor"], p.sure, p.sure * 0.7);
  const k16 = useSoz(["struck", "carpt"], p.sure, p.sure * 0.88);
  return (
    <AbsoluteFill>
      <CelyabinskSahnesi {...p} />
      <Yazi x={140} y={140} boy={26} renk={KIRMIZI} o={ac(f, kKor)}>{t(p.dil, "Came from the Sun's direction: the blind spot", "Güneş yönünden geldi: kör nokta")}</Yazi>
      <Yazi x={140} y={190} boy={22} renk={p.tema.ikincil} o={ac(f, k16)} gen={900}>{t(p.dil, `Same day: 2012 DA14 passed safely, ${M.duende_saat_sonra.deger} h later, as predicted`, `Aynı gün: 2012 DA14, ${M.duende_saat_sonra.deger} saat sonra, tahmin edildiği gibi güvenle geçti`)}</Yazi>
    </AbsoluteFill>
  );
};
const ApophisTam: React.FC<SahneProps> = (p) => {
  const f = useCurrentFrame();
  const kGoz = useSoz(["naked", "cplak"], p.sure, p.sure * 0.85);
  return (
    <AbsoluteFill>
      <ApophisSahnesi {...p} />
      <Yazi x={1300} y={110} boy={22} renk={KREM} o={ac(f, kGoz)} gen={560}>{t(p.dil, "Naked-eye visible from Europe, Africa, western Asia", "Avrupa, Afrika, batı Asya'dan çıplak gözle görülebilir")}</Yazi>
    </AbsoluteFill>
  );
};

export const SAHNE_U5_TAM: Record<string, React.FC<SahneProps>> = {
  kanca: KancaSahnesi, kurallar: KurallarSahnesi, olcek: OlcekSahnesi, sayac: SayacSahnesi, geriye: GeriyeSahnesi, teleskop: TeleskopSahnesi,
  isimler: IsimlerSahnesi, enyakin: EnyakinTamSahnesi, boyut: BoyutSahnesi, atmosfer: AtmosferSahnesi, harita: HaritaSahnesi,
  celyabinsk: CelyabinskTam, hiz: HizSahnesi, odak: OdakSahnesi, onceden: OncedenSahnesi, yr4: Yr4Sahnesi, buyukler: BuyuklerSahnesi,
  apophis: ApophisTam, gelecek: GelecekSahnesi, modellenmeyen: ModellenmeyenSahnesi, nasil: NasilSahnesi, kapanis: KapanisSahnesi,
};
