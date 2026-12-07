// U7 tam video sahneleri (pilot sahnelerine ek). Bütün sayılar src/veri/u7_modeller.json.
// Haritalar Sahneler.tsx'teki Harita ile aynı izdüşüm; Manhattan haritası ayrı veriden (süre HESAPLANMADI, araç sayısı yok).
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useSolma } from "../../kit/efekt";
import { SinifRozeti } from "../../kit/hud";
import { BASLIK, MONO } from "../../kit/stil";
import { sayi, SahneProps } from "../u1/ortak";
import { Etiket, kis } from "../u2/Sahneler";
import { Rozet, t, useSoz, Yazi } from "../u3/Sahneler";
import { ac, AMBER, Harita, KREM, KIRMIZI, M, MAVI, SEH as SEH0, SIRA, SOLUK, YESIL } from "./Sahneler";

type D1 = { deger: number[] };
type SehirT2 = { ad: { en: string; tr: string }; arac: D1; serit: { deger: number }; alan_km2: { deger: number }; arac_per_serit: D1;
  t90_ani: D1; t90_planli: D1; t90_planli_gun: D1; t90_ters_gun: D1; t90_tum_gun: D1 };
const SEH = SEH0 as unknown as Record<string, SehirT2>;

type Tema = SahneProps["tema"];
const ad = (k: string, dil: string) => (dil === "tr" ? SEH[k].ad.tr : SEH[k].ad.en);
const aralik = (v: number[], dil: string, ondalik = 1) => (v[0] === v[1] ? sayi(v[0], dil, ondalik) : `${sayi(v[0], dil, ondalik)}–${sayi(v[1], dil, ondalik)}`);
const Kaynak: React.FC<{ dil: string; tema: Tema; en: string; tr: string }> = ({ dil, tema, en, tr }) => (
  <Yazi x={60} y={1010} boy={17} renk={tema.ikincil} gen={1800}>{t(dil, en, tr)}</Yazi>
);
const OSM_EN = "Map data © OpenStreetMap contributors (ODbL) · BBBike extracts, Dec 2026 · grey lines: motorways and trunk roads";
const OSM_TR = "Harita verisi © OpenStreetMap katkıcıları (ODbL) · BBBike kesitleri, Ara 2026 · gri çizgiler: otoyollar ve ana arterler";

// ---------------------------------------------------------------- Kurallar
export const KurallarSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const k = [useSoz(["measured", "olculdu"], sure, sure * 0.15), useSoz(["calculated", "hesaplandi"], sure, sure * 0.35), useSoz(["illustration", "canlandirma"], sure, sure * 0.5)];
  const kHayir = useSoz(["hurt", "zarar"], sure, sure * 0.8);
  const satir: [Parameters<typeof SinifRozeti>[0]["sinif"], string, string][] = [
    ["OLCUM", "official count or field study", "resmi sayım ya da saha çalışması"],
    ["ANALITIK", "our calculation · code is public", "bizim hesabımız · kod açık"],
    ["GORSEL", "helps you see the idea · not real traffic", "fikri göstermek için · gerçek trafik değil"],
  ];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      {satir.map(([s, en, tr], i) => (
        <div key={s} style={{ position: "absolute", left: 300, top: 250 + i * 150, opacity: 0.25 + 0.75 * ac(f, k[i]), display: "flex", alignItems: "center", gap: 40 }}>
          <div style={{ transform: "scale(1.8)", transformOrigin: "left center", width: 400 }}><SinifRozeti sinif={s} dil={dil} tema={tema} /></div>
          <div style={{ fontFamily: BASLIK, fontSize: 36, color: tema.metin }}>{t(dil, en, tr)}</div>
        </div>
      ))}
      <Yazi x={300} y={130} boy={44} renk={tema.metin}>{t(dil, "How to read every number", "Her sayı nasıl okunur")}</Yazi>
      <Yazi x={300} y={760} boy={36} renk={KIRMIZI} o={ac(f, kHayir)}>{t(dil, "✕ No casualty estimates. We have no model for that.", "✕ Can kaybı tahmini yok. Bunun için modelimiz yok.")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Mississauga 1979: 284 nokta = 284.000 kişi
export const MississaugaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const N = M.mississauga.nufus.deger / 1000, K = M.mississauga.kisi.deger / 1000;
  const kKisi = useSoz(["two", "iki"], sure, sure * 0.35);
  const p = interpolate(f, [kKisi, kKisi + 90], [0, 1], kis);
  const sutun = 24, r = 9, x0 = 160, y0 = 300;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={160} y={150} boy={44} renk={tema.metin}>Mississauga, {t(dil, "November 1979", "Kasım 1979")}</Yazi>
      <Yazi x={160} y={210} boy={22} renk={tema.ikincil}>{t(dil, "Chlorine train derailment · each dot = 1,000 people", "Klorlu tren kazası · her nokta = 1.000 kişi")}</Yazi>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {Array.from({ length: N }, (_, i) => {
          const x = x0 + (i % sutun) * 2.6 * r, y = y0 + Math.floor(i / sutun) * 2.6 * r;
          const dolu = i < K * p;
          return <circle key={i} cx={x} cy={y} r={r} fill={dolu ? AMBER : "none"} stroke={dolu ? AMBER : SOLUK} strokeWidth={1.5} opacity={ac(f, i * 0.08, 6)} />;
        })}
      </svg>
      <Etiket ust={t(dil, "People moved out", "Tahliye edilen")} deger={`${sayi(M.mississauga.kisi.deger, dil)}`} alt={t(dil, `of ${sayi(M.mississauga.nufus.deger, dil)} residents`, `${sayi(M.mississauga.nufus.deger, dil)} kişilik nüfustan`)} sinif="OLCUM" dil={dil} tema={tema} giris={kKisi} stil={{ left: 1000, top: 300 }} boy={60} />
      <Etiket ust={t(dil, "Time", "Süre")} deger={t(dil, `< ${M.mississauga.saat.deger} h`, `< ${M.mississauga.saat.deger} sa`)} sinif="OLCUM" dil={dil} tema={tema} giris={kKisi + 40} stil={{ left: 1000, top: 560 }} boy={60} />
      <Kaynak dil={dil} tema={tema} en="Source: Wikipedia, '1979 Mississauga train derailment' (citing Havey et al. 1980, p. 6)" tr="Kaynak: Wikipedia, '1979 Mississauga train derailment' (Havey vd. 1980, s. 6)" />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Rita 2005
export const RitaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const kKisi = useSoz(["somewhere", "iki"], sure, sure * 0.2);
  const kKuyruk = useSoz(["traffic", "trafik"], sure, sure * 0.55);
  const kOlum = useSoz(["deaths", "olum"], sure, sure * 0.75);
  // 100 mil kuyruk: soldan sağa dolan, duran araç sırası (CANLANDIRMA)
  const p = interpolate(f, [kKuyruk, kKuyruk + 60], [0, 1], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={160} y={130} boy={44} renk={tema.metin}>{t(dil, "Hurricane Rita · Houston, September 2005", "Rita Kasırgası · Houston, Eylül 2005")}</Yazi>
      <Etiket ust={t(dil, "People who left", "Yola çıkan")} deger={`${aralik(M.rita.kisi_milyon.deger, dil)} ${t(dil, "M", "mn")}`} sinif="OLCUM" dil={dil} tema={tema} giris={kKisi} stil={{ left: 160, top: 230 }} boy={56} />
      <Etiket ust={t(dil, "Traffic jams", "Trafik kuyruğu")} deger={t(dil, "> 100 miles", "> 160 km")} sinif="OLCUM" dil={dil} tema={tema} giris={kKuyruk} stil={{ left: 760, top: 230 }} boy={56} />
      <Etiket ust={t(dil, "Deaths linked to the evacuation", "Tahliyeyle ilişkili ölüm")} deger={`≈${M.rita.olum.deger}`} alt={t(dil, "more than the storm killed directly", "fırtınanın doğrudan öldürdüğünden fazla")} sinif="OLCUM" dil={dil} tema={tema} giris={kOlum} stil={{ left: 1320, top: 230 }} boy={56} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={160} y={620} width={1600} height={70} fill="rgba(238,243,250,0.05)" />
        {Array.from({ length: 64 }, (_, i) => (
          <rect key={i} x={170 + i * 25} y={636 + (i % 2) * 20} width={18} height={14} rx={3} fill={AMBER} opacity={i / 64 < p ? 0.85 : 0} />
        ))}
      </svg>
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ left: 160, top: 720 }} o={p} />
      <Kaynak dil={dil} tema={tema} en="Source: Wikipedia, 'Hurricane Rita evacuation' and 'Hurricane Rita' (raw text, accessed 6 Dec 2026)" tr="Kaynak: Wikipedia, 'Hurricane Rita evacuation' ve 'Hurricane Rita' (ham metin, erişim 6 Ara 2026)" />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Tek şerit (tam)
export const SeritSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const k600 = useSoz(["six", "alti"], sure, sure * 0.3);
  const kTers = useSoz(["reverse", "karsi"], sure, sure * 0.6);
  const kJasper = useSoz(["wildfire", "jasper"], sure, sure * 0.85);
  const yY = 260, x0 = 120, x1 = 1800;
  const ters = ac(f, kTers, 30);
  const arac = (y: number, hiz: number, renk: string, n: number) => Array.from({ length: n }, (_, i) => (
    <rect key={`${y}-${i}`} x={x0 + ((f * hiz + i * ((x1 - x0) / n)) % (x1 - x0))} y={y - 12} width={50} height={24} rx={6} fill={renk} opacity={0.85} />));
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={x0} y={yY - 36} width={x1 - x0 + 60} height={72} fill="rgba(238,243,250,0.06)" />
        {arac(yY, 6, AMBER, 14)}
        <g opacity={ters}>
          <rect x={x0} y={yY + 50} width={x1 - x0 + 60} height={72} fill="rgba(238,243,250,0.06)" />
          {arac(yY + 86, 6, YESIL, 18)}
        </g>
      </svg>
      <Yazi x={120} y={150} boy={28} renk={tema.metin}>{t(dil, "Evacuation flow per lane, measured in real evacuations", "Gerçek tahliyelerde ölçülen şerit başına akış")}</Yazi>
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ right: 60, top: 150 }} />
      <Etiket ust={t(dil, "Normal direction", "Normal yön")} deger={t(dil, "≈600 / h / lane", "≈600 / sa / şerit")} alt={t(dil, "hurricanes Ivan 2004, Katrina 2005, Gustav 2008 · below an ordinary morning peak", "Ivan 2004, Katrina 2005, Gustav 2008 kasırgaları · sıradan sabah zirvesinin altında")} sinif="LITERATUR" dil={dil} tema={tema} giris={k600} stil={{ left: 120, top: 460 }} boy={52} />
      <Etiket ust={t(dil, "Contraflow (all lanes outbound)", "Ters yön (bütün şeritler dışarı)")} deger={t(dil, "800–1,000 / h / lane", "800–1.000 / sa / şerit")} alt={t(dil, "we use 800, motorways only", "biz 800 kullanıyoruz, yalnızca otoyollarda")} sinif="LITERATUR" dil={dil} tema={tema} giris={kTers} stil={{ left: 760, top: 460 }} boy={52} />
      <Etiket ust={t(dil, "Jasper wildfire, 2024", "Jasper orman yangını, 2024")} deger={t(dil, "≈800 / h", "≈800 / sa")} alt={t(dil, "single-lane highway, for hours", "tek şeritli yol, saatlerce")} sinif="LITERATUR" dil={dil} tema={tema} giris={kJasper} stil={{ left: 1400, top: 460 }} boy={52} />
      <Kaynak dil={dil} tema={tema} en="Dixit, Wolshon & Montz 2011, TRB Annual Meeting (OpenAlex W277532857) · Borody et al. 2026, Transp. Res. Interdiscip. Perspect. 36:101861" tr="Dixit, Wolshon ve Montz 2011, TRB Yıllık Toplantısı (OpenAlex W277532857) · Borody vd. 2026, Transp. Res. Interdiscip. Perspect. 36:101861" />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Sınır ve sıyırma testi: Manhattan
type MC = { xy: number[]; serit: number; sinif: string; ad: string | null; radyal: boolean };
export const SinirSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const D = M.manhattan as unknown as { sinir: number[][][]; iskelet: string; cikislar: MC[]; serit: { deger: number }; serit_radyal: { deger: number } };
  const kMan = useSoz(["manhattan"], sure, sure * 0.6);
  const kDuz = useSoz(["fixed", "duzelttik"], sure, sure * 0.85);
  const ekle = ac(f, kDuz, 20);
  const xs = D.sinir.flat().map((q) => q[0]), ys = D.sinir.flat().map((q) => q[1]);
  const mx = (Math.min(...xs) + Math.max(...xs)) / 2, my = (Math.min(...ys) + Math.max(...ys)) / 2;
  const s = 820 / (Math.max(...ys) - Math.min(...ys)), cx = 1240, cy = 540;
  const X = (x: number) => cx + (x - mx) * s, Y = (y: number) => cy - (y - my) * s;
  const RENK: Record<string, string> = { motorway: KIRMIZI, trunk: AMBER, primary: KREM };
  const sayac = Math.round(interpolate(ekle, [0, 1], [D.serit_radyal.deger, D.serit.deger]));
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }} opacity={ac(f, 6, 30)}>
        <path d={D.iskelet} transform={`translate(${cx - mx * s} ${cy + my * s}) scale(${s} ${-s})`} fill="none" stroke={tema.metin} strokeOpacity={0.3} strokeWidth={1.3} vectorEffect="non-scaling-stroke" />
        {D.sinir.map((h, i) => <path key={i} d={"M" + h.map((q) => `${X(q[0]).toFixed(1)},${Y(q[1]).toFixed(1)}`).join("L") + "Z"} fill="rgba(95,212,255,0.06)" stroke={MAVI} strokeWidth={2} />)}
        {D.cikislar.map((c, i) => {
          const op = c.radyal ? 1 : ekle;
          const gw = (c.ad ?? "").includes("George Washington");
          return (
            <g key={i} opacity={op}>
              <circle cx={X(c.xy[0])} cy={Y(c.xy[1])} r={4 + 3.5 * Math.sqrt(c.serit)} fill="none" stroke={RENK[c.sinif]} strokeWidth={2.4} />
              {gw && <text x={X(c.xy[0]) - 20} y={Y(c.xy[1]) - 6} fill={KREM} fontFamily={BASLIK} fontSize={20} textAnchor="end">George Washington Bridge</text>}
            </g>
          );
        })}
      </svg>
      <Yazi x={100} y={150} boy={40} renk={tema.metin}>{t(dil, "Counting the exits", "Çıkışları saymak")}</Yazi>
      <Yazi x={100} y={210} boy={24} renk={tema.ikincil} gen={680}>{t(dil, "Every motorway, trunk and primary road crossing the official boundary outward, with its lanes (OpenStreetMap)", "Resmi sınırı dışarı doğru geçen her otoyol, ana arter ve birincil yol, şeritleriyle (OpenStreetMap)")}</Yazi>
      <Etiket ust={t(dil, "Manhattan · outbound lanes", "Manhattan · dışarı giden şerit")} deger={<span style={{ color: ekle > 0.5 ? YESIL : KIRMIZI }}>{sayac}</span>}
        alt={ekle > 0.5 ? t(dil, "after fixing the rule, checked against the bridge & tunnel list", "kural düzeltildikten sonra, köprü ve tünel listesiyle sınandı") : t(dil, "first version: too strict, dropped real bridges", "ilk sürüm: fazla katı, gerçek köprüleri attı")}
        sinif="ANALITIK" dil={dil} tema={tema} giris={kMan} stil={{ left: 100, top: 420 }} boy={72} />
      <Kaynak dil={dil} tema={tema} en={OSM_EN} tr={OSM_TR} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Kalkış eğrisi (varsayım)
export const KalkisSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const E = M.kalkis_egrisi;
  const k12 = useSoz(["twelve", "on"], sure, sure * 0.45);
  const x0 = 300, y0 = 820, w = 1300, h = 560;
  const X = (sa: number) => x0 + (sa / 24) * w, Y = (p: number) => y0 - p * h;
  const p = interpolate(f, [10, sure * 0.6], [0, 1], kis);
  const n = Math.max(2, Math.round(p * E.saat.length));
  const d = E.saat.slice(0, n).map((s, i) => `${i ? "L" : "M"}${X(s)},${Y(E.pay[i])}`).join("");
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={300} y={130} boy={34} renk={tema.metin}>{t(dil, "Share of households already on the road", "Yola çıkmış hanelerin payı")}</Yazi>
      <Yazi x={300} y={178} boy={22} renk={AMBER}>{t(dil, "Our assumption (smooth Rayleigh curve), not a measurement", "Bizim varsayımımız (düzgün Rayleigh eğrisi), ölçüm değil")}</Yazi>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {[0, 0.25, 0.5, 0.75, 1].map((q) => <g key={q}><line x1={x0} y1={Y(q)} x2={x0 + w} y2={Y(q)} stroke={tema.cizgi} strokeOpacity={0.2} /><text x={x0 - 16} y={Y(q) + 6} fill={tema.ikincil} fontFamily={MONO} fontSize={18} textAnchor="end">{q * 100}%</text></g>)}
        {[0, 6, 12, 18, 24].map((s) => <text key={s} x={X(s)} y={y0 + 34} fill={tema.ikincil} fontFamily={MONO} fontSize={18} textAnchor="middle">{s} {t(dil, "h", "sa")}</text>)}
        <path d={d} fill="none" stroke={AMBER} strokeWidth={4} />
        <g opacity={ac(f, k12)}>
          <line x1={X(12)} y1={y0} x2={X(12)} y2={Y(0.9)} stroke={KREM} strokeDasharray="6 6" />
          <line x1={x0} y1={Y(0.9)} x2={X(12)} y2={Y(0.9)} stroke={KREM} strokeDasharray="6 6" />
          <circle cx={X(12)} cy={Y(0.9)} r={8} fill={KREM} />
          <text x={X(12) + 18} y={Y(0.9) + 40} fill={KREM} fontFamily={BASLIK} fontSize={26}>{t(dil, "90% within 12 h", "%90'ı 12 saat içinde")}</text>
        </g>
      </svg>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ right: 60, top: 130 }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Kuyruk: İstanbul (üst araç sayısı)
export const KuyrukSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const E = M.egri_istanbul;
  const k12 = useSoz(["after", "on"], sure, sure * 0.35);
  const kZirve = useSoz(["peaks", "zirve"], sure, sure * 0.7);
  const x0 = 260, y0 = 840, w = 1400, h = 560, T = 240;
  const X = (sa: number) => x0 + (sa / T) * w, Y = (n: number) => y0 - (n / E.N) * h;
  const p = interpolate(f, [10, sure * 0.85], [0, 1], kis);
  const m = E.saat.filter((s) => s <= T).length; const n = Math.max(2, Math.round(p * m));
  const yol = (v: number[]) => E.saat.slice(0, n).map((s, i) => `${i ? "L" : "M"}${X(s).toFixed(1)},${Y(v[i]).toFixed(1)}`).join("");
  const alan = yol(E.yola_cikan) + E.saat.slice(0, n).map((_, j) => { const i = n - 1 - j; return `L${X(E.saat[i]).toFixed(1)},${Y(E.sinirdan_cikan[i]).toFixed(1)}`; }).join("") + "Z";
  const mil = (v: number) => sayi(v / 1e6, dil, 2);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={260} y={110} boy={30} gen={1000} renk={tema.metin}>{t(dil, `Istanbul · ${mil(E.N)} M cars · ${sayi(E.C, dil)} cars/h across the border`, `İstanbul · ${mil(E.N)} mn araç · sınırdan saatte ${sayi(E.C, dil)} araç`)}</Yazi>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {[0, 1, 2, 3, 4].map((q) => <g key={q}><line x1={x0} y1={Y(q * 1e6)} x2={x0 + w} y2={Y(q * 1e6)} stroke={tema.cizgi} strokeOpacity={0.2} /><text x={x0 - 16} y={Y(q * 1e6) + 6} fill={tema.ikincil} fontFamily={MONO} fontSize={18} textAnchor="end">{q} {t(dil, "M", "mn")}</text></g>)}
        {[0, 2, 4, 6, 8, 10].map((g) => <text key={g} x={X(g * 24)} y={y0 + 34} fill={tema.ikincil} fontFamily={MONO} fontSize={18} textAnchor="middle">{g} {t(dil, "d", "g")}</text>)}
        <path d={alan} fill={KIRMIZI} opacity={0.18} />
        <path d={yol(E.yola_cikan)} fill="none" stroke={AMBER} strokeWidth={4} />
        <path d={yol(E.sinirdan_cikan)} fill="none" stroke={MAVI} strokeWidth={4} />
        <g opacity={ac(f, kZirve)}>
          <line x1={X(E.kuyruk_max_saat.deger)} y1={Y(E.sinirdan_cikan[E.saat.indexOf(E.kuyruk_max_saat.deger)])} x2={X(E.kuyruk_max_saat.deger)} y2={Y(E.yola_cikan[E.saat.indexOf(E.kuyruk_max_saat.deger)])} stroke={KIRMIZI} strokeWidth={3} />
          <text x={X(E.kuyruk_max_saat.deger) + 16} y={Y(E.N * 0.5)} fill={KIRMIZI} fontFamily={BASLIK} fontSize={26}>{t(dil, `queue peak: ${mil(E.kuyruk_max.deger)} M cars at ${E.kuyruk_max_saat.deger} h`, `kuyruk zirvesi: ${E.kuyruk_max_saat.deger}. saatte ${mil(E.kuyruk_max.deger)} mn araç`)}</text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: 1300, top: 160, fontFamily: BASLIK, fontSize: 24, lineHeight: 1.6, color: tema.metin }}>
        <div><span style={{ color: AMBER }}>━</span> {t(dil, "left home", "evden çıkan")}</div>
        <div><span style={{ color: MAVI }}>━</span> {t(dil, "crossed the border", "sınırı geçen")}</div>
        <div style={{ opacity: ac(f, k12) }}>{t(dil, `at 12 h: ${mil(E.yola_cikan_12sa.deger)} M vs ${sayi(E.sinirdan_cikan_12sa.deger, dil)}`, `12. saatte: ${mil(E.yola_cikan_12sa.deger)} mn / ${sayi(E.sinirdan_cikan_12sa.deger, dil)}`)}</div>
      </div>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ right: 60, top: 110 }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Şehir kartı (10 şehir)
const KAYNAK: Record<string, [string, string, "OLCUM" | "ANALITIK"]> = {
  la: ["Derived lower bound: households × share with a car (US Census ACS 2019–2023)", "Türetilmiş alt sınır: hane × arabalı hane payı (ABD Nüfus Bürosu ACS 2019–2023)", "ANALITIK"],
  paris: ["DRIEAT Île-de-France: fewer than 600,000 private cars (2021)", "DRIEAT Île-de-France: 600.000'den az özel otomobil (2021)", "OLCUM"],
  tokyo: ["Kanto District Transport Bureau (MLIT), 31 Mar 2025, passenger cars excl. kei", "Kanto Bölge Ulaştırma Müdürlüğü (MLIT), 31 Mart 2025, kei hariç binek", "OLCUM"],
  seul: ["Seoul Metropolitan Government, registered vehicles, 2024", "Seul Büyükşehir Belediyesi, kayıtlı taşıt, 2024", "OLCUM"],
  londra: ["Transport for London, Travel in London 2024 (cars registered in 2023)", "Londra Ulaşım İdaresi, Travel in London 2024 (2023 kayıtlı otomobil)", "OLCUM"],
  newyork: ["NYC DOT 1.9 M / NYS DMV 2.24 M registered vehicles (2023)", "NYC DOT 1,9 mn / NYS DMV 2,24 mn kayıtlı taşıt (2023)", "OLCUM"],
  berlin: ["Amt für Statistik Berlin-Brandenburg, cars (2022)", "Amt für Statistik Berlin-Brandenburg, otomobil (2022)", "OLCUM"],
  moskova: ["Russian Interior Ministry via statbase.ru, passenger cars (2025)", "Rusya İçişleri Bakanlığı (statbase.ru), binek otomobil (2025)", "OLCUM"],
  mexico: ["INEGI 2023, all registered motor vehicles (counted where registered)", "INEGI 2023, bütün kayıtlı motorlu taşıtlar (tescil yerine göre)", "OLCUM"],
  istanbul: ["TÜİK cars: Nov 2024 – Apr 2026 (as reported in the press)", "TÜİK otomobil: Kas 2024 – Nis 2026 (basında aktarılan)", "OLCUM"],
};
const SehirKart = (k: string): React.FC<SahneProps> => ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const S = SEH[k]; const [ken, ktr, ks] = KAYNAK[k];
  const kSerit = useSoz(["lanes", "lane", "serit"], sure, sure * 0.45);
  const kSonuc = useSoz(["result", "sonuc"], sure, sure * 0.8);
  const gun = S.t90_planli_gun.deger, sa = S.t90_planli.deger;
  const sure_metin = gun[1] >= 2 ? `${aralik(gun, dil)} ${t(dil, "days", "gün")}` : `${aralik(sa, dil, 0)} ${t(dil, "hours", "saat")}`;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Harita k={k} cx={640} cy={560} kutu={[1080, 760]} p={ac(f, 0, 40)} akis={ac(f, kSerit, 30) * 0.8} cikisO={ac(f, kSerit - 10, 20)} dil={dil} tema={tema} />
      <Yazi x={80} y={70} boy={46} renk={tema.metin}>{ad(k, dil)}</Yazi>
      <Yazi x={80} y={128} boy={21} renk={tema.ikincil}>{sayi(S.alan_km2.deger, dil)} km² · {t(dil, "OSM administrative boundary", "OSM idari sınırı")}</Yazi>
      <Etiket ust={ks === "ANALITIK" ? t(dil, "Cars (lower bound)", "Otomobil (alt sınır)") : ["seul", "newyork", "mexico"].includes(k) ? t(dil, "Registered vehicles", "Kayıtlı taşıt") : t(dil, "Registered cars", "Kayıtlı otomobil")} deger={`${aralik(S.arac.deger.map((x) => x / 1e6), dil, 2)} ${t(dil, "M", "mn")}`} alt={t(dil, ken, ktr)} sinif={ks} dil={dil} tema={tema} giris={10} stil={{ left: 1320, top: 160 }} boy={50} />
      <Etiket ust={t(dil, "Outbound main-road lanes", "Dışarı giden ana yol şeridi")} deger={S.serit.deger} alt={t(dil, `${sayi(S.arac_per_serit.deger[1], dil)} cars per lane`, `şerit başına ${sayi(S.arac_per_serit.deger[1], dil)} araç`)} sinif="ANALITIK" dil={dil} tema={tema} giris={kSerit} stil={{ left: 1320, top: 450 }} boy={50} />
      <Etiket ust={t(dil, "90% of cars across the line", "Araçların %90'ı sınırın dışında")} deger={<span style={{ color: gun[1] >= 4 ? KIRMIZI : AMBER }}>{sure_metin}</span>} alt={t(dil, "best case · departures over 12 h", "en iyi durum · kalkışlar 12 saate yayılmış")} sinif="ANALITIK" dil={dil} tema={tema} giris={kSonuc} stil={{ left: 1320, top: 700 }} boy={58} />
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ left: 80, top: 950 }} o={ac(f, kSerit, 30)} />
      <Kaynak dil={dil} tema={tema} en={OSM_EN} tr={OSM_TR} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Yatay çubuk grafiği yardımcısı
const Cubuklar: React.FC<{ dil: string; tema: Tema; degerler: Record<string, number[]>; maks: number; birim: (v: number[]) => string; renk?: (k: string) => string; zaman: number[]; ondalik?: number }> = ({ dil, tema, degerler, maks, birim, renk, zaman }) => {
  const f = useCurrentFrame();
  const x0 = 470, w = 1150, y0 = 190, h = 74;
  const px = (v: number) => (v / maks) * w;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      {SIRA.map((k, i) => {
        const v = degerler[k], a = ac(f, zaman[i], 16), y = y0 + i * h, r = renk ? renk(k) : MAVI;
        return (
          <g key={k} opacity={0.3 + 0.7 * ac(f, zaman[i] - 4, 8)}>
            <text x={x0 - 24} y={y + 38} fill={tema.metin} fontFamily={BASLIK} fontSize={28} textAnchor="end">{ad(k, dil)}</text>
            <rect x={x0} y={y + 14} width={px(v[0]) * a} height={38} fill={r} opacity={0.9} />
            {v[1] > v[0] && <rect x={x0 + px(v[0]) * a} y={y + 14} width={(px(v[1]) - px(v[0])) * a} height={38} fill={r} opacity={0.4} />}
            <text x={x0 + px(v[1]) * a + 14} y={y + 42} fill={tema.metin} fontFamily={MONO} fontSize={24} opacity={a}>{birim(v)}</text>
          </g>
        );
      })}
    </svg>
  );
};

// ---------------------------------------------------------------- Kapı başına araç
const KOK: Record<string, string[]> = {
  la: ["angeles"], paris: ["paris"], tokyo: ["tokyo"], seul: ["seoul", "seul"], londra: ["london", "londra"], newyork: ["york"],
  berlin: ["berlin"], moskova: ["moscow", "moskova"], mexico: ["mexico"], istanbul: ["istanbul"],
};
export const KapiBasinaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const o = useSolma(sure, 6, 8);
  const zaman = SIRA.map((k, i) => useSoz(KOK[k], sure, sure * (0.1 + i * 0.06)));
  const deg = Object.fromEntries(SIRA.map((k) => [k, SEH[k].arac_per_serit.deger]));
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={80} y={70} boy={34} renk={tema.metin}>{t(dil, "Cars per outbound main-road lane", "Dışarı giden ana yol şeridi başına araç")}</Yazi>
      <Yazi x={80} y={118} boy={21} renk={tema.ikincil}>{t(dil, "× 0.9 ÷ 600 cars/h ≈ the hours on the previous chart", "× 0,9 ÷ 600 araç/sa ≈ önceki grafikteki saatler")}</Yazi>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ right: 60, top: 70 }} />
      <Cubuklar dil={dil} tema={tema} degerler={deg} maks={160000} zaman={zaman} birim={(v) => aralik(v, dil, 0)} renk={(k) => (k === "istanbul" ? KIRMIZI : k === "mexico" ? AMBER : MAVI)} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Hep birlikte: tablo
export const AyniAndaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const kLA = useSoz(["angeles"], sure, sure * 0.7);
  const sa = (v: number[]) => (v[1] >= 48 ? `${aralik(v.map((x) => x / 24), dil)} ${t(dil, "d", "g")}` : `${aralik(v, dil)} ${t(dil, "h", "sa")}`);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={380} y={90} boy={34} renk={tema.metin}>{t(dil, "Time until 90% are out", "%90'ı çıkana kadar geçen süre")}</Yazi>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ right: 60, top: 90 }} />
      <div style={{ position: "absolute", left: 380, top: 170, fontFamily: MONO, fontSize: 28, color: tema.metin }}>
        <div style={{ display: "flex", color: tema.ikincil, fontFamily: BASLIK, fontSize: 24, marginBottom: 12 }}>
          <div style={{ width: 420 }} /><div style={{ width: 380 }}>{t(dil, "everyone at once", "herkes aynı anda")}</div><div style={{ width: 380 }}>{t(dil, "spread over 12 h", "12 saate yayılmış")}</div>
        </div>
        {SIRA.map((k, i) => (
          <div key={k} style={{ display: "flex", height: 66, alignItems: "center", opacity: ac(f, 6 + i * 4), color: k === "la" && f > kLA ? AMBER : tema.metin }}>
            <div style={{ width: 420, fontFamily: BASLIK }}>{ad(k, dil)}</div>
            <div style={{ width: 380 }}>{sa(SEH[k].t90_ani.deger)}</div>
            <div style={{ width: 380 }}>{sa(SEH[k].t90_planli.deger)}</div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Hızlandırma: üç senaryo
export const HizlandirmaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const kTers = useSoz(["reverse", "ters"], sure, sure * 0.15);
  const kTum = useSoz(["second", "ikincisi"], sure, sure * 0.4);
  const x0 = 470, w = 1150, y0 = 200, h = 74, maks = 10;
  const px = (v: number) => (v / maks) * w;
  const seri: [string, string, string, number][] = [
    ["t90_planli_gun", t(dil, "main roads", "ana yollar"), MAVI, 0],
    ["t90_ters_gun", t(dil, "+ contraflow on motorways", "+ otoyollarda ters yön"), AMBER, kTers],
    ["t90_tum_gun", t(dil, "+ all smaller roads", "+ bütün küçük yollar"), YESIL, kTum],
  ];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={80} y={70} boy={34} renk={tema.metin}>{t(dil, "Days until 90% of cars are out, three road plans", "Araçların %90'ı çıkana kadar gün, üç yol planı")}</Yazi>
      <div style={{ position: "absolute", left: 80, top: 124, display: "flex", gap: 40, fontFamily: BASLIK, fontSize: 22, color: tema.ikincil }}>
        {seri.map(([, a, r, k]) => <div key={a} style={{ opacity: k ? ac(f, k) : 1 }}><span style={{ color: r }}>■</span> {a}</div>)}
      </div>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ right: 60, top: 70 }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {SIRA.map((k, i) => {
          const y = y0 + i * h; const S = SEH[k] as unknown as Record<string, { deger: number[] }>;
          return (
            <g key={k}>
              <text x={x0 - 24} y={y + 40} fill={tema.metin} fontFamily={BASLIK} fontSize={28} textAnchor="end">{ad(k, dil)}</text>
              {seri.map(([anahtar, , r, kk], j) => {
                const a = j === 0 ? ac(f, 4 + i * 2) : ac(f, kk + i * 2, 14); const v = S[anahtar].deger[1];
                return <g key={anahtar}><rect x={x0} y={y + 8 + j * 18} width={px(v) * a} height={16} fill={r} opacity={0.9} />
                  {j === 2 || k === "istanbul" ? <text x={x0 + px(v) * a + 10} y={y + 22 + j * 18} fill={tema.ikincil} fontFamily={MONO} fontSize={16} opacity={a}>{sayi(v, dil, 1)}</text> : null}</g>;
              })}
            </g>
          );
        })}
      </svg>
      <Yazi x={x0} y={960} boy={18} renk={tema.ikincil}>{t(dil, "Contraflow: both motorway carriageways outbound at 800 cars/h/lane; other lanes 600. Upper car count shown.", "Ters yön: otoyolun iki yönü de dışarı, 800 araç/sa/şerit; diğer şeritler 600. Üst araç sayısı gösteriliyor.")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Sınırlar (tam)
export const SinirlarSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const k = [useSoz(["one", "bir"], sure, sure * 0.08), useSoz(["two", "iki"], sure, sure * 0.3), useSoz(["three", "uc"], sure, sure * 0.55), useSoz(["four", "dort"], sure, sure * 0.82)];
  const m: [string, string, string, string][] = [
    ["Best case only", "no crashes, breakdowns or fuel stops · every lane full all the time", "Yalnızca en iyi durum", "kaza, arıza, yakıt molası yok · her şerit her an dolu"],
    ["City line ≠ safety", "Paris and LA borders are drawn tight, with more city beyond", "Şehir sınırı ≠ güvenlik", "Paris ve LA sınırları sıkı çizili, ötesinde yine şehir var"],
    ["Cars only", "trains, ferries, buses and walking: NOT CALCULATED (no tested model)", "Yalnızca otomobil", "tren, vapur, otobüs ve yürüyüş: HESAPLANMADI (sınanmış model yok)"],
    ["Different car definitions", "cars, all vehicles or derived lower bounds → shown as ranges", "Farklı araç tanımları", "otomobil, bütün taşıtlar ya da türetilmiş alt sınır → aralık olarak"],
  ];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={200} y={110} boy={44} renk={tema.metin}>{t(dil, "What this does not tell you", "Bunun söylemedikleri")}</Yazi>
      {m.map(([a, b, c, d], i) => (
        <div key={i} style={{ position: "absolute", left: 200, top: 230 + i * 165, opacity: ac(f, k[i]), translate: `${(1 - ac(f, k[i])) * 20}px 0px` }}>
          <div style={{ fontFamily: BASLIK, fontSize: 38, color: i === 2 ? AMBER : tema.metin }}>{i + 1} · {t(dil, a, c)}</div>
          <div style={{ fontFamily: BASLIK, fontSize: 26, color: tema.ikincil, marginTop: 8 }}>{t(dil, b, d)}</div>
        </div>
      ))}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Nasıl sınadık
export const NasilSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const kBerlin = useSoz(["berlin"], sure, sure * 0.6);
  const kHarita = useSoz(["map", "harita"], sure, sure * 0.78);
  const testler: [string, string, number][] = [
    ["Everyone at once → time = cars ÷ capacity", "Herkes aynı anda → süre = araç ÷ kapasite", 10],
    ["Unlimited roads → time = time to leave home", "Sınırsız yol → süre = evden çıkma süresi", 40],
    ["Tiny capacity → time ≈ cars ÷ capacity", "Çok dar kapasite → süre ≈ araç ÷ kapasite", 70],
    ["More lanes → always less time", "Daha çok şerit → her zaman daha kısa süre", 100],
    ["Never faster than the lower bound", "Hiçbir zaman alt sınırdan hızlı değil", 120],
    ["90% time ≤ last-car time", "%90 süresi ≤ son araç süresi", 140],
    ["Berlin from 2 data files: identical lanes", "Berlin 2 ayrı veri dosyasından: birebir aynı şeritler", kBerlin],
    ["Map exits = calculation exits (checked in code)", "Haritadaki çıkışlar = hesaptaki çıkışlar (kodda denetlendi)", kHarita],
  ];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={240} y={100} boy={42} renk={tema.metin}>{t(dil, "How we checked", "Nasıl sınadık")}</Yazi>
      {testler.map(([en, tr, k], i) => (
        <div key={i} style={{ position: "absolute", left: 240, top: 190 + i * 88, opacity: ac(f, k), fontFamily: BASLIK, fontSize: 32, color: tema.metin }}>
          <span style={{ color: YESIL, fontFamily: MONO, marginRight: 24 }}>✓</span>{t(dil, en, tr)}
        </div>
      ))}
      <Yazi x={240} y={920} boy={22} renk={tema.ikincil}>{t(dil, "Code: hesap/u7_model.py · hesap/u7_veri.py · hesap/u7_video_veri.py", "Kod: hesap/u7_model.py · hesap/u7_veri.py · hesap/u7_video_veri.py")}</Yazi>
    </AbsoluteFill>
  );
};

export const SAHNE_U7_TAM: Record<string, React.FC<SahneProps>> = {
  kurallar: KurallarSahnesi, mississauga: MississaugaSahnesi, rita: RitaSahnesi, serit: SeritSahnesi, sinir: SinirSahnesi,
  kalkis: KalkisSahnesi, kuyruk: KuyrukSahnesi, kapi_basina: KapiBasinaSahnesi, ayni_anda: AyniAndaSahnesi,
  hizlandirma: HizlandirmaSahnesi, sinirlar: SinirlarSahnesi, nasil: NasilSahnesi,
  ...Object.fromEntries(SIRA.map((k) => ["sehir_" + k, SehirKart(k)])),
};
