// U5 "1,669 Asteroids Passed Closer Than the Moon" sahneleri. Bütün sayılar src/veri/u5_modeller.json (hesap/u5_modeller.py, JPL verisi).
// Noktalar: src/veri/u5_noktalar.json → [yıl kesri, yer merkezinden uzaklık (Ay mesafesi = 1), H].
// Ölçek notları: sayaç diskinde uzaklık doğrusal (Ay yörüngesi = disk kenarı), açı = yılın günü (CANLANDIRMA, gerçek yön değil).
// Apophis şeması doğrusal ve gerçek ölçekli (Dünya yarıçapı, GEO halkası, geçiş uzaklığı).
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useSolma } from "../../kit/efekt";
import { BASLIK, MONO } from "../../kit/stil";
import { sayi, SahneProps } from "../u1/ortak";
import { Etiket, kis } from "../u2/Sahneler";
import { Rozet, t, useSoz, Yazi } from "../u3/Sahneler";
import { DunyaUzay } from "../u4/Sahneler";
import veri from "../../veri/u5_modeller.json";
import noktalar from "../../veri/u5_noktalar.json";

export const M = veri;
const N = noktalar as number[][];
export const TAS = "#ffb06a", MAVI = "#5fd4ff", KREM = "#fff6e0", KIRMIZI = "#ff7a6a", SOLUK = "#7f8ca3";
export const ac = (f: number, k: number, d = 12) => interpolate(f, [k, k + d], [0, 1], kis);

/** Yükseklik cetveli: 0–500 km doğrusal. */
const Cetvel: React.FC<{ x: number; y: number; h: number; f: number; dil: string; tema: SahneProps["tema"]; isaretler: { km: number; ad: string; renk: string; giris: number; nokta?: boolean }[] }> = ({ x, y, h, f, dil, tema, isaretler }) => {
  const py = (km: number) => y + h - (km / 500) * h;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <rect x={x - 40} y={y + h} width={560} height={14} fill={MAVI} opacity={0.35} />
      <line x1={x} y1={y} x2={x} y2={y + h} stroke={tema.cizgi} strokeWidth={1.5} />
      {[0, 100, 200, 300, 400, 500].map((k) => (
        <g key={k}><line x1={x - 8} y1={py(k)} x2={x} y2={py(k)} stroke={tema.cizgi} /><text x={x - 16} y={py(k) + 6} fill={tema.ikincil} fontFamily={MONO} fontSize={18} textAnchor="end">{k} km</text></g>
      ))}
      {isaretler.map((m, i) => (
        <g key={i} opacity={ac(f, m.giris)}>
          <line x1={x} y1={py(m.km)} x2={x + 480} y2={py(m.km)} stroke={m.renk} strokeWidth={m.nokta ? 2.5 : 1.5} strokeDasharray={m.nokta ? undefined : "6 6"} />
          {m.nokta && <circle cx={x + interpolate(f, [m.giris, m.giris + 90], [0, 480], kis)} cy={py(m.km)} r={7} fill={m.renk} />}
          <text x={x + 490} y={py(m.km) + 7} fill={m.renk} fontFamily={BASLIK} fontSize={22}>{m.ad}</text>
        </g>
      ))}
      <text x={x} y={y + h + 44} fill={tema.ikincil} fontFamily={BASLIK} fontSize={18}>{t(dil, "Height above the surface (linear)", "Yüzeyden yükseklik (doğrusal)")}</text>
    </svg>
  );
};

// ---------------------------------------------------------------- 1. Kanca: 2020 VT4
export const KancaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 6, 8);
  const kIss = useSoz(["station", "istasyonu"], sure, sure * 0.35);
  const k15 = useSoz(["fifteen", "found", "buldu"], sure, sure * 0.75);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <div style={{ position: "absolute", inset: 0, opacity: 0.85 }}><DunyaUzay pozlama={1} donus={0.3 + f * 0.0008} uzak={3.4} x={-0.9} /></div>
      <Cetvel x={160} y={260} h={520} f={f} dil={dil} tema={tema} isaretler={[
        { km: M.vt4_yukseklik_km.deger, ad: "2020 VT4 · 375 km", renk: TAS, giris: 10, nokta: true },
        { km: 418, ad: t(dil, "Space Station 413–423 km", "Uzay İstasyonu 413–423 km"), renk: MAVI, giris: kIss },
        { km: 100, ad: t(dil, "edge of space 100 km", "uzayın sınırı 100 km"), renk: SOLUK, giris: kIss + 10 },
      ]} />
      <Rozet sinif="OLCUM" dil={dil} tema={tema} stil={{ left: 160, top: 200 }} o={ac(f, 10)} />
      <Etiket ust={t(dil, "Discovered", "Keşif")} deger={t(dil, "15 h after", "15 sa sonra")} alt={t(dil, "the closest approach (ATLAS, Mauna Loa)", "en yakın geçişten (ATLAS, Mauna Loa)")} sinif="OLCUM" dil={dil} tema={tema} giris={k15} stil={{ left: 1320, top: 640 }} boy={56} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 2. Sayaç: 1900 → bugün
export const SayacSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kGeri = useSoz(["backwards", "geriye"], sure, sure * 0.8);
  const yil = interpolate(f, [20, sure * 0.72], [1900, 2026.93], kis);
  const cx = 620, cy = 560, R = 400;
  const gorunen = N.filter((p) => p[0] <= yil);
  const onyil = M.on_yil_sayisi.deger as Record<string, number>;
  const maxO = 1026;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <circle cx={cx} cy={cy} r={R} fill="none" stroke={tema.cizgi} strokeDasharray="4 8" />
        <circle cx={cx} cy={cy} r={R * 42164 / 384399} fill="none" stroke={tema.cizgi} strokeWidth={0.8} />
        <circle cx={cx} cy={cy} r={Math.max(3, R * 6371 / 384399)} fill={MAVI} />
        <circle cx={cx + R} cy={cy} r={6} fill={KREM} />
        <text x={cx + R + 14} y={cy + 6} fill={tema.ikincil} fontFamily={BASLIK} fontSize={20}>{t(dil, "Moon", "Ay")}</text>
        {gorunen.map((p, i) => {
          const a = (p[0] % 1) * Math.PI * 2 - Math.PI / 2; const r = p[1] * R; const yeni = yil - p[0] < 0.6;
          const eski = p[0] < 2000;
          return <circle key={i} cx={cx + Math.cos(a) * r} cy={cy + Math.sin(a) * r} r={yeni ? 4 : 2.2} fill={eski ? "none" : TAS} stroke={eski ? SOLUK : "none"} strokeWidth={1} opacity={yeni ? 1 : eski ? 0.7 : 0.55} />;
        })}
      </svg>
      <Yazi x={1120} y={170} boy={110} mono renk={KREM}>{Math.floor(yil)}</Yazi>
      <Yazi x={1120} y={300} boy={40} renk={TAS}>{sayi(gorunen.length, dil)} {t(dil, "passes inside the Moon's orbit", "geçiş, Ay'ın yörüngesinin içinden")}</Yazi>
      <Rozet sinif="OLCUM" dil={dil} tema={tema} stil={{ left: 1120, top: 360 }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {Object.entries(onyil).map(([k, v], i) => {
          const x = 1120 + i * 58; const g = Number(k) <= yil ? 1 : 0.15; const hh = (v / maxO) * 330;
          return (
            <g key={k} opacity={g}>
              <rect x={x} y={830 - hh} width={42} height={hh} fill={Number(k) < 2000 ? SOLUK : TAS} opacity={0.85} />
              <text x={x + 21} y={856} fill={tema.ikincil} fontFamily={MONO} fontSize={15} textAnchor="middle">{`'${k.slice(2)}`}</text>
              <text x={x + 21} y={822 - hh} fill={tema.metin} fontFamily={MONO} fontSize={15} textAnchor="middle">{v}</text>
            </g>
          );
        })}
      </svg>
      <div style={{ position: "absolute", left: 1120, top: 880, opacity: ac(f, kGeri), fontFamily: BASLIK, fontSize: 22, color: tema.ikincil, width: 700, lineHeight: 1.4 }}>
        <span style={{ display: "inline-block", width: 14, height: 14, border: `1.5px solid ${SOLUK}`, borderRadius: 7, marginRight: 10 }} />
        {t(dil, "before 2000: 97 of 100 calculated backwards from orbits found later — not seen at the time", "2000 öncesi: 100 geçişin 97'si sonradan bulunan yörüngelerden geriye hesap — o anda görülmedi")}
      </div>
      <Yazi x={220} y={1000} boy={18} renk={tema.ikincil}>{t(dil, "Distance from Earth's centre to scale · angle = day of year (illustration) · NASA/JPL CAD", "Dünya merkezinden uzaklık ölçekli · açı = yılın günü (canlandırma) · NASA/JPL CAD")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 3. En yakın: 2025 UC11
export const EnyakinSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kBoy = useSoz(["across", "kucuk"], sure, sure * 0.55);
  const kHava = useSoz(["air", "hava"], sure, sure * 0.8);
  const cap = M.uc11_cap_m.deger as number[];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Cetvel x={160} y={260} h={520} f={f} dil={dil} tema={tema} isaretler={[
        { km: M.en_yakin_km.deger, ad: "2025 UC11 · 228 km", renk: TAS, giris: 8, nokta: true },
        { km: M.vt4_yukseklik_km.deger, ad: "2020 VT4 · 375 km", renk: SOLUK, giris: 4 },
        { km: 100, ad: t(dil, "edge of space 100 km", "uzayın sınırı 100 km"), renk: SOLUK, giris: 4 },
      ]} />
      <Rozet sinif="OLCUM" dil={dil} tema={tema} stil={{ left: 160, top: 200 }} />
      <Etiket ust={t(dil, "2025 UC11 · 30 Oct 2025 · size", "2025 UC11 · 30 Eki 2025 · boyut")} deger={`${sayi(cap[0], dil, 1)}–${sayi(cap[1], dil, 1)} m`} alt={t(dil, "from brightness; reflectivity unknown (0.05–0.25)", "parlaklıktan; yansıtıcılık bilinmiyor (0,05–0,25)")} sinif="OLCEKLEME" dil={dil} tema={tema} giris={kBoy} stil={{ left: 1260, top: 260 }} boy={56} />
      <svg width={1920} height={1080} style={{ position: "absolute" }} opacity={ac(f, kBoy)}>
        <rect x={1300} y={800 - 180} width={44} height={180} rx={18} fill="none" stroke={tema.ikincil} strokeWidth={2} />
        <text x={1322} y={830} fill={tema.ikincil} fontFamily={MONO} fontSize={16} textAnchor="middle">1.8 m</text>
        <circle cx={1480} cy={800 - cap[1] * 50} r={cap[1] * 50} fill="none" stroke={TAS} strokeDasharray="4 4" />
        <circle cx={1480} cy={800 - cap[0] * 50} r={cap[0] * 50} fill={TAS} opacity={0.8} />
        <line x1={1260} y1={800} x2={1600} y2={800} stroke={tema.cizgi} />
      </svg>
      <Yazi x={1260} y={880} boy={26} renk={tema.metin} o={ac(f, kHava)}>{t(dil, "Metre-sized rocks burn up as fireballs", "Metre boyutlu kayalar ateş topu olarak yanar")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 4. Çelyabinsk
export const CelyabinskSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const k18 = useSoz(["wide", "genisliginde", "mlik"], sure, sure * 0.35);
  const kEn = useSoz(["kilotons", "kiloton"], sure, sure * 0.6);
  const olc = 14; // px / m
  const cubuk = [
    { ad: "2025 UC11", m: (M.uc11_cap_m.deger as number[])[1], renk: SOLUK },
    { ad: "2020 VT4", m: 11.3, renk: SOLUK },
    { ad: t(dil, "Chelyabinsk", "Çelyabinsk"), m: M.cel_cap_m.deger, renk: TAS },
  ];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={140} y1={820} x2={980} y2={820} stroke={tema.cizgi} />
        {cubuk.map((c, i) => {
          const g = i < 2 ? ac(f, 6 + i * 8) : ac(f, k18); const x = 220 + i * 260; const r = (c.m * olc) / 2;
          return (
            <g key={i} opacity={g}>
              <circle cx={x + 60} cy={820 - r} r={Math.max(r, 2)} fill={c.renk} opacity={0.85} />
              <text x={x + 60} y={860} fill={tema.metin} fontFamily={BASLIK} fontSize={22} textAnchor="middle">{c.ad}</text>
              <text x={x + 60} y={890} fill={tema.ikincil} fontFamily={MONO} fontSize={18} textAnchor="middle">{i === 2 ? `≈ ${sayi(c.m, dil, 0)} m` : `≤ ${sayi(c.m, dil, i ? 0 : 1)} m`}</text>
            </g>
          );
        })}
      </svg>
      <Yazi x={140} y={1010} boy={18} renk={tema.ikincil}>{t(dil, "Same scale · small ones: upper end of the size range", "Aynı ölçek · küçükler: boyut aralığının üst ucu")}</Yazi>
      <Etiket ust={t(dil, "Chelyabinsk · 15 Feb 2013", "Çelyabinsk · 15 Şub 2013")} deger={`${sayi(M.cel_carpma_kt.deger, dil)} kt`} alt={t(dil, `entry speed ${sayi(M.cel_hiz_kms.deger, dil, 1)} km/s · NASA/JPL fireball record`, `giriş hızı ${sayi(M.cel_hiz_kms.deger, dil, 1)} km/s · NASA/JPL ateş topu kaydı`)} sinif="OLCUM" dil={dil} tema={tema} giris={kEn} stil={{ left: 1180, top: 260 }} boy={64} />
      <Etiket ust={t(dil, "Size from energy + speed", "Enerji + hızdan boyut")} deger={`≈ ${sayi(M.cel_cap_m.deger, dil, 1)} m`} alt={t(dil, "stony density 3,300 kg/m³ assumed · NASA estimate 17–20 m", "taşlı yoğunluk 3.300 kg/m³ varsayımı · NASA tahmini 17–20 m")} sinif="ANALITIK" dil={dil} tema={tema} giris={k18} stil={{ left: 1180, top: 560 }} boy={48} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 5. Apophis 2029 (gerçek ölçek)
export const ApophisSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 6);
  const kGeo = useSoz(["geostationary", "sabit"], sure, sure * 0.55);
  const kNis = useSoz(["april", "nisan"], sure, sure * 0.35);
  const kVur = useSoz(["hit", "carpmayacak"], sure, sure * 0.85);
  const s = 300 / 42164; // px/km
  const cx = 700, cy = 540;
  const d = M.apophis_merkez_km.deger * s;
  const ilerle = interpolate(f, [kNis, sure * 0.95], [-1, 0.78], kis);
  const ax = cx + ilerle * 700, ay = cy - d;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <circle cx={cx} cy={cy} r={6378 * s} fill={MAVI} opacity={0.9} />
        <circle cx={cx} cy={cy} r={42164 * s} fill="none" stroke={MAVI} strokeWidth={1.5} strokeDasharray="3 6" opacity={0.4 + 0.6 * ac(f, kGeo)} />
        <text x={cx + 42164 * s * 0.72} y={cy + 42164 * s * 0.72 + 30} fill={MAVI} fontFamily={BASLIK} fontSize={22} opacity={ac(f, kGeo)}>{t(dil, "geostationary satellites · 35,786 km up", "sabit yörünge uyduları · 35.786 km")}</text>
        <line x1={cx - 700} y1={cy - d} x2={cx + 560} y2={cy - d} stroke={TAS} strokeWidth={1.5} strokeDasharray="8 6" opacity={ac(f, kNis)} />
        <circle cx={ax} cy={ay} r={6} fill={TAS} opacity={ac(f, kNis)} />
        <line x1={cx} y1={cy - 6378 * s} x2={cx} y2={cy - d} stroke={tema.ikincil} strokeWidth={1} opacity={ac(f, kNis + 20)} />
        <text x={cx + 10} y={cy - d / 2} fill={tema.metin} fontFamily={MONO} fontSize={20} opacity={ac(f, kNis + 20)}>{sayi(31600, dil)} km</text>
      </svg>
      <Yazi x={80} y={120} boy={44} renk={KREM} o={ac(f, 8)}>99942 Apophis</Yazi>
      <Yazi x={80} y={178} boy={24} renk={tema.ikincil} o={ac(f, 16)}>{t(dil, "≈ 340 m · discovered 2004", "≈ 340 m · 2004'te keşfedildi")}</Yazi>
      <Etiket ust={t(dil, "99942 Apophis · 13 Apr 2029", "99942 Apophis · 13 Nis 2029")} deger={`${sayi(31600, dil)} km`} alt={t(dil, "above the surface · 340 m wide", "yüzeyden · 340 m genişliğinde")} sinif="OLCUM" dil={dil} tema={tema} giris={kNis} stil={{ left: 1300, top: 220 }} boy={60} />
      <Etiket ust={t(dil, "Impact risk", "Çarpma riski")} deger={t(dil, "ruled out", "dışlandı")} alt={t(dil, "removed from NASA's Sentry list in 2021 (next 100 years)", "2021'de NASA Sentry listesinden çıkarıldı (önümüzdeki 100 yıl)")} sinif="OLCUM" dil={dil} tema={tema} giris={kVur} stil={{ left: 1300, top: 560 }} boy={48} />
      <Yazi x={80} y={1000} boy={18} renk={tema.ikincil}>{t(dil, "True scale: Earth, geostationary ring, Apophis pass · the Moon is 9× farther, far off-screen", "Gerçek ölçek: Dünya, sabit yörünge halkası, Apophis geçişi · Ay 9 kat uzakta, ekranın çok dışında")}</Yazi>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 6. Kapanış: yıllık sayılar
export const KapanisSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 14);
  const kBak = useSoz(["looking", "baktg", "bakyor"], sure, sure * 0.7);
  const y = M.yil_sayisi_2000.deger as Record<string, number>;
  const x0 = 260, w = 50, h0 = 820, olc = 2.6;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Yazi x={x0} y={150} boy={30} renk={tema.metin}>{t(dil, "Passes inside the Moon's orbit, per year (2026 to 5 Dec)", "Ay'ın yörüngesinin içinden geçişler, yıllık (2026: 5 Ara'ya kadar)")}</Yazi>
      <Rozet sinif="OLCUM" dil={dil} tema={tema} stil={{ left: x0, top: 198 }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {Object.entries(y).map(([k, v], i) => {
          const g = ac(f, 6 + i * 2.2, 8); const hh = v * olc * g;
          return (
            <g key={k}>
              <rect x={x0 + i * w} y={h0 - hh} width={w - 10} height={hh} fill={TAS} opacity={0.85} />
              {i % 5 === 0 || k === "2026" ? <text x={x0 + i * w + (w - 10) / 2} y={h0 + 30} fill={tema.ikincil} fontFamily={MONO} fontSize={17} textAnchor="middle">{k}</text> : null}
              {(k === "2000" || k === "2025") && <text x={x0 + i * w + (w - 10) / 2} y={h0 - hh - 10} fill={tema.metin} fontFamily={MONO} fontSize={18} textAnchor="middle" opacity={g}>{v}</text>}
            </g>
          );
        })}
        <line x1={x0} y1={h0} x2={x0 + 27 * w} y2={h0} stroke={tema.cizgi} />
      </svg>
      <Yazi x={960} y={920} hiza="center" gen={1400} boy={36} renk={KREM} o={ac(f, kBak)}>{t(dil, "Same sky. Better eyes.", "Aynı gökyüzü. Daha iyi gözler.")}</Yazi>
    </AbsoluteFill>
  );
};

export const SAHNE_U5: Record<string, React.FC<SahneProps>> = {
  kanca: KancaSahnesi, sayac: SayacSahnesi, enyakin: EnyakinSahnesi, celyabinsk: CelyabinskSahnesi, apophis: ApophisSahnesi, kapanis: KapanisSahnesi,
};
