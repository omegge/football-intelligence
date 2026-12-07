// U7 "How Long Would It Take to Evacuate a City?" sahneleri.
// Bütün sayılar src/veri/u7_modeller.json (hesap/u7_video_veri.py ← u7_sonuc.json, u7_talep.json, cikis_*.json).
// Haritalar: OSM idari sınırı (Douglas-Peucker 0,004° sadeleştirilmiş), yerel eşdikdörtgen izdüşüm, kuzey yukarı.
// Çıkış noktaları: sınırı dışarı doğru geçen motorway/trunk/primary yolları (sıyırma geçişleri hariç); daire alanı ∝ şerit.
// Merkezden çıkışlara akan noktalar CANLANDIRMA'dır (gerçek güzergâh değil).
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useSolma } from "../../kit/efekt";
import { BASLIK, MONO } from "../../kit/stil";
import { sayi, SahneProps } from "../u1/ortak";
import { Etiket, kis } from "../u2/Sahneler";
import { Rozet, t, useSoz, Yazi } from "../u3/Sahneler";
import veri from "../../veri/u7_modeller.json";

type Cikis = { xy: number[]; serit: number; sinif: string; ad: string | null };
type SehirT = {
  ad: { en: string; tr: string }; arac: { deger: number[] }; serit: { deger: number }; alan_km2: { deger: number };
  t90_planli: { deger: number[] }; t90_planli_gun: { deger: number[] }; sinir: number[][][]; iskelet: string; cikislar: Cikis[];
};
export const M = veri;
export const SEH = veri.sehirler as unknown as Record<string, SehirT>;
export const SIRA = veri.sira as string[];
export const AMBER = "#ffb54a", MAVI = "#5fd4ff", KREM = "#fff6e0", KIRMIZI = "#ff6a5a", SOLUK = "#7f8ca3", YESIL = "#7fe0a0";
const SINIF_RENK: Record<string, string> = { motorway: KIRMIZI, trunk: AMBER, primary: KREM };
export const ac = (f: number, k: number, d = 12) => interpolate(f, [k, k + d], [0, 1], kis);
const ad = (k: string, dil: string) => (dil === "tr" ? SEH[k].ad.tr : SEH[k].ad.en);
const aralik = (v: number[], dil: string, ondalik = 1) => (v[0] === v[1] ? sayi(v[0], dil, ondalik) : `${sayi(v[0], dil, ondalik)}–${sayi(v[1], dil, ondalik)}`);
const milyon = (v: number[], dil: string) => aralik(v.map((x) => x / 1e6), dil, 2);

/** Rastgele görünen ama kareye bağlı (deterministik) sayı. */
const hash = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

/** Şehir haritası: sınır + çıkış noktaları + (isteğe bağlı) merkezden çıkışlara akan araç noktaları. */
export const Harita: React.FC<{
  k: string; cx: number; cy: number; olcek?: number; kutu?: [number, number]; p?: number; akis?: number; cikisO?: number; etiket?: boolean; dil: string; tema: SahneProps["tema"];
}> = ({ k, cx, cy, olcek, kutu = [900, 700], p = 1, akis = 0, cikisO = 1, etiket = false, dil, tema }) => {
  const f = useCurrentFrame();
  const S = SEH[k];
  const xs = S.sinir.flat().map((q) => q[0]), ys = S.sinir.flat().map((q) => q[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const s = olcek ?? Math.min(kutu[0] / (x1 - x0), kutu[1] / (y1 - y0));
  const mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
  const X = (x: number) => cx + (x - mx) * s, Y = (y: number) => cy - (y - my) * s;
  const yolUz = S.sinir.reduce((a, h) => a + h.slice(1).reduce((b, q, i) => b + Math.hypot(q[0] - h[i][0], q[1] - h[i][1]), 0), 0) * s;
  const parcalar: React.ReactNode[] = [];
  if (akis > 0) {
    S.cikislar.forEach((c, i) => {
      const n = Math.min(10, 2 + c.serit * 2);
      const L = Math.hypot(c.xy[0], c.xy[1]) * s;
      for (let j = 0; j < n; j++) {
        const u = ((f * 2.2) / Math.max(L, 80) + j / n + hash(i * 31 + j) * 0.3) % 1;
        parcalar.push(<circle key={`${i}-${j}`} cx={X(c.xy[0] * u)} cy={Y(c.xy[1] * u)} r={2.2} fill={AMBER} opacity={akis * (0.25 + 0.6 * u)} />);
      }
    });
  }
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
      <path d={S.iskelet} transform={`translate(${cx - mx * s} ${cy + my * s}) scale(${s} ${-s})`} fill="none" stroke={tema.metin}
        strokeOpacity={0.32 * p} strokeWidth={1.3} vectorEffect="non-scaling-stroke" strokeLinejoin="round" />
      {S.sinir.map((h, i) => (
        <path key={i} d={"M" + h.map((q) => `${X(q[0]).toFixed(1)},${Y(q[1]).toFixed(1)}`).join("L") + "Z"}
          fill={`rgba(95,212,255,${0.06 * p})`} stroke={MAVI} strokeWidth={2} strokeDasharray={yolUz} strokeDashoffset={yolUz * (1 - p)} />
      ))}
      {parcalar}
      {S.cikislar.map((c, i) => {
        const o = cikisO * ac(f, 4 + (i % 12) * 1.5, 10);
        return (
          <g key={i} opacity={o}>
            <circle cx={X(c.xy[0])} cy={Y(c.xy[1])} r={3 + 3.2 * Math.sqrt(c.serit)} fill="none" stroke={SINIF_RENK[c.sinif]} strokeWidth={2.2} />
            <circle cx={X(c.xy[0])} cy={Y(c.xy[1])} r={2.5} fill={SINIF_RENK[c.sinif]} />
            {etiket && <text x={X(c.xy[0]) + 10 + 3.2 * Math.sqrt(c.serit)} y={Y(c.xy[1]) + 6} fill={tema.ikincil} fontFamily={MONO} fontSize={16}>{c.serit}</text>}
          </g>
        );
      })}
      <circle cx={X(0)} cy={Y(0)} r={5} fill={KREM} opacity={p} />
    </svg>
  );
};

const OsmNot: React.FC<{ dil: string; tema: SahneProps["tema"]; ek?: string }> = ({ dil, tema, ek }) => (
  <Yazi x={60} y={1010} boy={17} renk={tema.ikincil}>
    {t(dil, "Map data © OpenStreetMap contributors (ODbL) · BBBike extracts, Dec 2026", "Harita verisi © OpenStreetMap katkıcıları (ODbL) · BBBike kesitleri, Ara 2026")}{ek ? ` · ${ek}` : ""}
  </Yazi>
);

const Lejant: React.FC<{ dil: string; tema: SahneProps["tema"]; x: number; y: number; o?: number }> = ({ dil, tema, x, y, o = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, opacity: o, fontFamily: BASLIK, fontSize: 19, color: tema.ikincil, lineHeight: 1.6 }}>
    {([["motorway", t(dil, "motorway", "otoyol")], ["trunk", t(dil, "trunk road", "ana arter")], ["primary", t(dil, "primary road", "birincil yol")]] as const).map(([s, a]) => (
      <div key={s}><span style={{ display: "inline-block", width: 14, height: 14, borderRadius: 7, border: `2.5px solid ${SINIF_RENK[s]}`, marginRight: 10, verticalAlign: "middle" }} />{a}</div>
    ))}
    <div>{t(dil, "circle area ∝ outbound lanes", "daire alanı ∝ dışarı giden şerit")}</div>
  </div>
);

// ---------------------------------------------------------------- 1. Kanca: İstanbul
export const KancaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const I = SEH.istanbul;
  const kArac = useSoz(["four", "dort"], sure, sure * 0.2);
  const kSerit = useSoz(["twenty", "yirmi"], sure, sure * 0.5);
  const kGun = useSoz(["nine", "dokuz"], sure, sure * 0.8);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Harita k="istanbul" cx={760} cy={540} kutu={[1180, 760]} p={interpolate(f, [0, 50], [0, 1], kis)} akis={ac(f, kArac, 30)} cikisO={ac(f, kSerit - 10, 20)} dil={dil} tema={tema} />
      <Yazi x={80} y={70} boy={44} renk={tema.metin}>{t(dil, "Istanbul province", "İstanbul ili")}</Yazi>
      <Yazi x={80} y={126} boy={22} renk={tema.ikincil}>{t(dil, `${sayi(I.alan_km2.deger, dil)} km² · OSM administrative boundary`, `${sayi(I.alan_km2.deger, dil)} km² · OSM idari sınırı`)}</Yazi>
      <Etiket ust={t(dil, "Registered cars", "Kayıtlı otomobil")} deger={`${milyon(I.arac.deger, dil)} ${t(dil, "M", "mn")}`} alt={t(dil, "TÜİK, Nov 2024 – Apr 2026", "TÜİK, Kas 2024 – Nis 2026")} sinif="OLCUM" dil={dil} tema={tema} giris={kArac} stil={{ left: 1420, top: 150 }} boy={52} />
      <Etiket ust={t(dil, "Outbound main-road lanes", "Dışarı giden ana yol şeridi")} deger={I.serit.deger} alt={t(dil, "motorway + trunk + primary at the border", "sınırdaki otoyol + ana arter + birincil yol")} sinif="ANALITIK" dil={dil} tema={tema} giris={kSerit} stil={{ left: 1420, top: 420 }} boy={52} />
      <Etiket ust={t(dil, "Time until 90% of cars are out", "Araçların %90'ı çıkana kadar")} deger={<span style={{ color: AMBER }}>{aralik(I.t90_planli_gun.deger, dil)} {t(dil, "days", "gün")}</span>} alt={t(dil, "best case, departures spread over 12 h", "en iyi durum, kalkışlar 12 saate yayılmış")} sinif="ANALITIK" dil={dil} tema={tema} giris={kGun} stil={{ left: 1420, top: 690 }} boy={60} />
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ left: 80, top: 950 }} o={ac(f, kArac, 30)} />
      <OsmNot dil={dil} tema={tema} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 2. Yöntem: tek şerit + üç adım
export const YontemSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const k600 = useSoz(["six", "alti"], sure, sure * 0.35);
  const kAdim = useSoz(["official", "resmi"], sure, sure * 0.6);
  const kOsm = useSoz(["open", "border", "sinir"], sure, sure * 0.75);
  const kCik = useSoz(["let", "yola"], sure, sure * 0.9);
  // Tek şerit: araçlar sabit aralıkla soldan sağa; 600 araç/sa = 6 sn'de bir araç (canlandırmada 10× hızlı).
  const yY = 300, x0 = 120, x1 = 1800;
  const araclar = Array.from({ length: 14 }, (_, i) => {
    const x = x0 + ((f * 6 + i * 120) % (x1 - x0));
    return <rect key={i} x={x} y={yY - 14} width={54} height={28} rx={6} fill={AMBER} opacity={0.85} />;
  });
  const adimlar: [string, string, number][] = [
    [t(dil, "1 · Official car count", "1 · Resmi araç sayısı"), t(dil, "national & city statistics offices", "ulusal ve kent istatistik kurumları"), kAdim],
    [t(dil, "2 · Every main road crossing the border", "2 · Sınırı geçen her ana yol"), t(dil, "OpenStreetMap, lanes per direction", "OpenStreetMap, yön başına şerit"), kOsm],
    [t(dil, "3 · 600 cars per hour per lane", "3 · Şerit başına saatte 600 araç"), t(dil, "→ time until 90% are out", "→ %90'ı çıkana kadar geçen süre"), kCik],
  ];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={x0} y={yY - 40} width={x1 - x0 + 60} height={80} fill="rgba(238,243,250,0.06)" />
        <line x1={x0} y1={yY - 40} x2={x1 + 60} y2={yY - 40} stroke={tema.cizgi} strokeWidth={2} />
        <line x1={x0} y1={yY + 40} x2={x1 + 60} y2={yY + 40} stroke={tema.cizgi} strokeWidth={2} />
        {araclar}
      </svg>
      <Yazi x={120} y={160} boy={30} renk={tema.metin}>{t(dil, "One lane during a mass evacuation", "Kitlesel tahliyede tek şerit")}</Yazi>
      <Rozet sinif="GORSEL" dil={dil} tema={tema} stil={{ right: 60, top: 160 }} />
      <Etiket ust={t(dil, "Sustained evacuation flow", "Sürdürülebilir tahliye akışı")} deger={t(dil, "≈600 cars / h / lane", "≈600 araç / sa / şerit")}
        alt={t(dil, "Dixit, Wolshon & Montz 2011: traffic counts from hurricanes Ivan, Katrina, Gustav", "Dixit, Wolshon ve Montz 2011: Ivan, Katrina, Gustav kasırgalarında sayım verisi")}
        sinif="LITERATUR" dil={dil} tema={tema} giris={k600} stil={{ left: 120, top: 380 }} boy={56} />
      {adimlar.map(([a, b, k], i) => (
        <div key={i} style={{ position: "absolute", left: 1000, top: 400 + i * 150, opacity: ac(f, k), translate: `${(1 - ac(f, k)) * 20}px 0px` }}>
          <div style={{ fontFamily: BASLIK, fontSize: 34, color: tema.metin }}>{a}</div>
          <div style={{ fontFamily: BASLIK, fontSize: 22, color: tema.ikincil, marginTop: 6 }}>{b}</div>
        </div>
      ))}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 3. Sıralama: 10 şehir
const KOK: Record<string, string[]> = {
  la: ["angeles"], paris: ["paris"], tokyo: ["tokyo"], seul: ["seoul", "seul"], londra: ["london", "londra"], newyork: ["york"],
  berlin: ["berlin"], moskova: ["moscow", "moskova"], mexico: ["mexico"], istanbul: ["istanbul"],
};
export const SiralamaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const ZAMAN = SIRA.map((k, i) => useSoz(KOK[k], sure, sure * (0.15 + i * 0.08)));
  const x0 = 470, w = 1180, maks = 10, y0 = 190, h = 74;
  const px = (g: number) => (g / maks) * w;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={80} y={70} boy={34} renk={tema.metin}>{t(dil, "Days until 90% of cars have crossed the city line", "Araçların %90'ı şehir sınırını geçene kadar gün")}</Yazi>
      <Yazi x={80} y={118} boy={21} renk={tema.ikincil}>{t(dil, "Best case · 90% of drivers leave within 12 h · main roads only · 600 cars/h/lane", "En iyi durum · sürücülerin %90'ı 12 saat içinde yola çıkar · yalnızca ana yollar · 600 araç/sa/şerit")}</Yazi>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ right: 60, top: 70 }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {[0, 2, 4, 6, 8, 10].map((g) => (
          <g key={g}><line x1={x0 + px(g)} y1={y0 - 10} x2={x0 + px(g)} y2={y0 + 10 * h} stroke={tema.cizgi} strokeOpacity={0.25} />
            <text x={x0 + px(g)} y={y0 + 10 * h + 30} fill={tema.ikincil} fontFamily={MONO} fontSize={18} textAnchor="middle">{g}</text></g>
        ))}
        {SIRA.map((k, i) => {
          const g = SEH[k].t90_planli_gun.deger, a = ac(f, ZAMAN[i], 16), y = y0 + i * h;
          const renk = k === "istanbul" ? KIRMIZI : k === "mexico" ? AMBER : MAVI;
          return (
            <g key={k} opacity={0.3 + 0.7 * ac(f, ZAMAN[i] - 4, 8)}>
              <text x={x0 - 24} y={y + 38} fill={tema.metin} fontFamily={BASLIK} fontSize={28} textAnchor="end">{ad(k, dil)}</text>
              <rect x={x0} y={y + 14} width={px(g[0]) * a} height={38} fill={renk} opacity={0.9} />
              {g[1] > g[0] && <rect x={x0 + px(g[0]) * a} y={y + 14} width={(px(g[1]) - px(g[0])) * a} height={38} fill={renk} opacity={0.4} />}
              <text x={x0 + px(g[1]) * a + 14} y={y + 42} fill={tema.metin} fontFamily={MONO} fontSize={24} opacity={a}>
                {aralik(g, dil)} {t(dil, "d", "g")}  <tspan fill={tema.ikincil} fontSize={18}>({aralik(SEH[k].t90_planli.deger, dil, 0)} {t(dil, "h", "sa")})</tspan>
              </text>
            </g>
          );
        })}
      </svg>
      <Yazi x={x0} y={y0 + 10 * h + 56} boy={18} renk={tema.ikincil}>{t(dil, "Light segment = range from different official car counts. Tokyo: 23 special wards, cars excluding kei cars.", "Açık bölüm = farklı resmi araç sayılarından gelen aralık. Tokyo: 23 özel ilçe, kei araçlar hariç.")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 4. Darboğaz: Londra ↔ İstanbul (aynı ölçek)
export const DarbogazSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const kSerit = useSoz(["twenty", "yuz"], sure, sure * 0.45);
  const kKapi = useSoz(["door", "kapi"], sure, sure * 0.85);
  const olcek = 4.6; // px/km, iki haritada aynı
  const kart = (k: string, x: number, renk: string, gir: number) => (
    <div style={{ position: "absolute", left: x, top: 780, opacity: ac(f, gir) }}>
      <div style={{ fontFamily: BASLIK, fontSize: 36, color: tema.metin }}>{ad(k, dil)}</div>
      <div style={{ fontFamily: MONO, fontSize: 28, color: tema.ikincil, marginTop: 8 }}>{milyon(SEH[k].arac.deger, dil)} {t(dil, "M cars", "mn otomobil")}</div>
      <div style={{ fontFamily: MONO, fontSize: 44, color: renk, marginTop: 6 }}>{SEH[k].serit.deger} {t(dil, "lanes out", "çıkış şeridi")}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Harita k="londra" cx={430} cy={420} olcek={olcek} p={ac(f, 0, 40)} akis={0.8} dil={dil} tema={tema} />
      <Harita k="istanbul" cx={1330} cy={420} olcek={olcek} p={ac(f, 10, 40)} akis={0.8} dil={dil} tema={tema} />
      {kart("londra", 230, MAVI, 20)}
      {kart("istanbul", 1080, KIRMIZI, kSerit)}
      <Yazi x={80} y={60} boy={22} renk={tema.ikincil}>{t(dil, "Same scale · outbound main-road lanes at the administrative border", "Aynı ölçek · idari sınırda dışarı giden ana yol şeritleri")}</Yazi>
      <Rozet sinif="ANALITIK" dil={dil} tema={tema} stil={{ right: 60, top: 60 }} />
      <Lejant dil={dil} tema={tema} x={1560} y={760} />
      <Yazi x={80} y={110} boy={40} renk={KREM} o={ac(f, kKapi)}>{t(dil, "The cars are not the problem. The door is.", "Sorun araçlar değil. Sorun kapı.")}</Yazi>
      <OsmNot dil={dil} tema={tema} ek={t(dil, "grey lines: motorways and trunk roads", "gri çizgiler: otoyollar ve ana arterler")} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 5. Uyarı: en iyi durum + idari sınır
export const UyariSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const kSinir = useSoz(["crossing", "ayrica", "sehir"], sure, sure * 0.5);
  const kParis = useSoz(["paris"], sure, sure * 0.72);
  const maddeler = [t(dil, "no crashes", "kaza yok"), t(dil, "no fuel stops", "yakıt molası yok"), t(dil, "every lane full, all the time", "her şerit her an dolu")];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={100} y={150} boy={40} renk={tema.metin}>{t(dil, "Best case only", "Yalnızca en iyi durum")}</Yazi>
      {maddeler.map((m, i) => (
        <Yazi key={i} x={100} y={240 + i * 66} boy={32} renk={tema.ikincil} o={ac(f, 10 + i * 18)}>✕ {m}</Yazi>
      ))}
      <Yazi x={100} y={500} boy={30} renk={AMBER} o={ac(f, 70)} gen={760}>{t(dil, "Real evacuations are slower. Hurricane Rita, 2005: traffic jams over 100 miles long.", "Gerçek tahliyeler daha yavaş. Rita Kasırgası, 2005: 160 km'yi aşan trafik kuyrukları.")}</Yazi>
      <Yazi x={100} y={700} boy={32} renk={tema.metin} o={ac(f, kSinir)} gen={760}>{t(dil, "Crossing the city line ≠ being safe", "Şehir sınırını geçmek ≠ güvende olmak")}</Yazi>
      <Harita k="paris" cx={1380} cy={480} kutu={[760, 520]} p={0.45 + 0.55 * ac(f, kParis, 30)} akis={0.6} cikisO={0.3 + 0.7 * ac(f, kParis + 10, 20)} dil={dil} tema={tema} />
      <Yazi x={1380} y={800} hiza="center" gen={800} boy={28} renk={tema.metin} o={ac(f, kParis + 10)}>{t(dil, `City of Paris: ${sayi(SEH.paris.alan_km2.deger, dil)} km², ${SEH.paris.serit.deger} lanes out`, `Paris şehri: ${sayi(SEH.paris.alan_km2.deger, dil)} km², ${SEH.paris.serit.deger} çıkış şeridi`)}</Yazi>
      <Yazi x={1380} y={845} hiza="center" gen={800} boy={21} renk={tema.ikincil} o={ac(f, kParis + 10)}>{t(dil, "Beyond the ring road the suburbs begin at once", "Çevre yolunun hemen ardında banliyöler başlıyor")}</Yazi>
      <OsmNot dil={dil} tema={tema} ek={t(dil, "Rita: Wikipedia, 'Hurricane Rita evacuation'", "Rita: Wikipedia, 'Hurricane Rita evacuation'")} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 6. Kapanış
export const KapanisSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 14);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <div style={{ position: "absolute", inset: 0, opacity: 0.55 }}>
        <Harita k="istanbul" cx={960} cy={560} kutu={[1500, 700]} akis={1} dil={dil} tema={tema} />
      </div>
      <Yazi x={960} y={90} hiza="center" gen={1600} boy={52} renk={KREM} o={ac(f, 6, 20)}>{t(dil, "A city is only as big as its way out.", "Bir şehir, çıkış yolu kadar büyüktür.")}</Yazi>
    </AbsoluteFill>
  );
};

export const SAHNE_U7: Record<string, React.FC<SahneProps>> = {
  kanca: KancaSahnesi, yontem: YontemSahnesi, siralama: SiralamaSahnesi, darbogaz: DarbogazSahnesi, uyari: UyariSahnesi, kapanis: KapanisSahnesi,
};
