import { ThreeCanvas } from "@remotion/three";
import { createContext, useContext } from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { HalkaGokyuzu } from "../../kit/gokyuzu/HalkaGokyuzu";
import { UfukSahnesi } from "../../kit/gokyuzu/UfukSahnesi";
import { SinifRozeti } from "../../kit/hud";
import { ekranKonumu, Kamera, kameraYolu, V3 } from "../../kit/kamera";
import { useSolma } from "../../kit/efekt";
import { BASLIK, MONO, Sinif, Tema } from "../../kit/stil";
import { Dunya } from "../../kit/uzay/Dunya";
import { DUNYA_DOKU, useDokularHazir } from "../../kit/uzay/dokular";
import { Yildizlar } from "../../kit/uzay/Yildizlar";
import { BANTLAR, EGIM, M, METIN, R_KM, sayi, SahneProps, sehir, Sehir } from "./ortak";

export const kis = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Bölümün kelime zamanlaması: sahneler görüntüyü anlatımla eşlemek için kullanır (ör. şehir adı söylenince panel değişir). */
type ZB = { kelimeler: { k: string; bas: number; son: number }[]; bas_sn: number; fps: number };
export const ZamanBaglam = createContext<ZB | null>(null);
export const sade = (x: string) => x.toLocaleLowerCase("tr").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z]/g, "");
/** Bölüm içinde, verilen köklerden biriyle başlayan ilk kelimenin kare numarası (yoksa null). */
export const kelimeKaresi = (b: ZB | null, kokler: string[], sure: number) => {
  if (!b) return null;
  const w = b.kelimeler.find((x) => x.bas >= b.bas_sn - 0.05 && x.bas < b.bas_sn + sure / b.fps && kokler.some((k) => sade(x.k).startsWith(k)));
  return w ? Math.round((w.bas - b.bas_sn) * b.fps) : null;
};
export const E = (EGIM * Math.PI) / 180;
export const IC = BANTLAR[0].ic, DIS = BANTLAR[BANTLAR.length - 1].dis;

export const Uzay: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { width, height } = useVideoConfig();
  const hazir = useDokularHazir([DUNYA_DOKU]);
  if (!hazir) return null;
  return <ThreeCanvas width={width} height={height}>{children}</ThreeCanvas>;
};

export const Etiket: React.FC<{ ust: string; deger: React.ReactNode; alt?: string; sinif: Sinif; dil: string; tema: Tema; giris: number; stil?: React.CSSProperties; boy?: number }> = ({
  ust, deger, alt, sinif, dil, tema, giris, stil, boy = 64,
}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [giris, giris + 12], [0, 1], kis);
  return (
    <div style={{ position: "absolute", opacity: o, translate: `0px ${(1 - o) * 14}px`, ...stil }}>
      <div style={{ fontFamily: BASLIK, fontSize: 28, color: tema.ikincil }}>{ust}</div>
      <div style={{ fontFamily: MONO, fontSize: boy, fontWeight: 600, color: tema.metin, lineHeight: 1.1, margin: "4px 0 8px" }}>{deger}</div>
      {alt && <div style={{ fontFamily: BASLIK, fontSize: 22, color: tema.ikincil, marginBottom: 10, maxWidth: 560 }}>{alt}</div>}
      <SinifRozeti sinif={sinif} dil={dil} tema={tema} />
    </div>
  );
};

/** Yerden gökyüzü: ufuk sahnesi + hesaplanan halka kemeri. */
export const Gok: React.FC<{ ad: Sehir; dek: number; saat: number; azMerkez: number; k: number; ak: number; golgeEtiketi?: string }> = ({ ad, dek, saat, azMerkez, k, ak, golgeEtiketi }) => (
  <UfukSahnesi ayX={0} ayY={0} ayCap={0} alacakaranlik={ak} ayYok tohum={ad.length}
    gokKatmani={<HalkaGokyuzu enlem={sehir(ad).enlem} dek={dek} saat={saat} bantlar={BANTLAR} azMerkez={azMerkez} k={k} golgeEtiketi={golgeEtiketi} />} />
);

const SehirHud: React.FC<{ ad: Sehir; dil: "en" | "tr"; tema: Tema; yon: "guney" | "dogu"; giris: number; deger?: boolean }> = ({ ad, dil, tema, yon, giris, deger = true }) => {
  const T = METIN[dil]; const s = sehir(ad); const f = useCurrentFrame();
  const h = s.dis_kenar_yukseklik;
  return (
    <>
      <div style={{ position: "absolute", left: 110, top: 90, opacity: interpolate(f, [0, 10], [0, 1], kis) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 56, fontWeight: 600, color: tema.metin }}>{T.sehirAd[ad] ?? ad}</div>
        <div style={{ fontFamily: MONO, fontSize: 26, color: tema.ikincil, marginTop: 4 }}>{T.enlem(s.enlem)} · {T.bakis(T.yon[yon])}</div>
        <div style={{ marginTop: 10 }}><SinifRozeti sinif="GORSEL" dil={dil} tema={tema} /></div>
      </div>
      {deger && (
        <Etiket ust={T.disKenar} sinif="ANALITIK" dil={dil} tema={tema} giris={giris} stil={{ right: 110, top: 90, textAlign: "right" }}
          deger={h > 0 ? `${sayi(h, dil, 1)}°` : `${sayi(h, dil, 1)}°`} alt={h > 0 ? T.ufukUstu : dil === "tr" ? "ufkun hemen altında · kırılmayla sınırda" : "just below the horizon · borderline with refraction"} />
      )}
    </>
  );
};

/* 1. KANCA — İstanbul, yaz gecesi, güneye bakış */
export const KancaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 1, 10);
  const t = f / sure;
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <Gok ad="Istanbul" dek={EGIM} saat={interpolate(t, [0, 1], [20.2, 21.4])} azMerkez={180 + 4 * Math.sin(t * 2)} k={interpolate(t, [0, 1], [15.5, 13.6])} ak={interpolate(t, [0, 0.8], [0.85, 0.08], kis)}
        golgeEtiketi={t > 0.6 ? METIN[dil].golgeBosluk : undefined} />
      <SehirHud ad="Istanbul" dil={dil} tema={tema} yon="guney" giris={Math.round(sure * 0.45)} />
    </AbsoluteFill>
  );
};

/* 2. KURALLAR — Satürn'ün halkaları Dünya'ya ölçeklenir */
export const KuralSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10); const T = METIN[dil];
  const kam = kameraYolu(f, [
    { kare: 0, konum: [1.0, 5.2, 11.0], hedef: [0, 0, 0], fov: 36 },
    { kare: sure, konum: [4.6, 4.4, 6.4], hedef: [0, 0.1, 0], fov: 38 },
  ], 0.005);
  const gorunur = interpolate(f, [sure * 0.15, sure * 0.45], [0, 1], kis);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera {...kam} />
        <Yildizlar />
        <Dunya gunesYon={[0.8, 0.6, 0.5]} ayKonum={[999, 0, 0]} donus={-2.2 + f * 0.003} egiklik={E} halka={{ bantlar: BANTLAR, gorunur }} />
      </Uzay>
      <div style={{ position: "absolute", left: 110, top: 100, opacity: interpolate(f, [6, 18], [0, 1], kis) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 44, fontWeight: 600, color: tema.metin, maxWidth: 760 }}>{T.oran}</div>
        <div style={{ fontFamily: BASLIK, fontSize: 26, color: tema.ikincil, marginTop: 8 }}>{T.oranAlt}</div>
        <div style={{ fontFamily: MONO, fontSize: 26, color: tema.ikincil, marginTop: 14 }}>C · B · Cassini · A  —  R♄ / R⊕ = {sayi(60268 / R_KM, dil, 2)}</div>
      </div>
    </AbsoluteFill>
  );
};

/* 3. HALKA — yükseklikler, ISS, Roche */
export const HalkaSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10); const T = METIN[dil];
  const { width, height } = useVideoConfig();
  const kam = kameraYolu(f, [
    { kare: 0, konum: [3.2, 4.8, 6.6], hedef: [0.2, 0.1, 0], fov: 40 },
    { kare: sure, konum: [2.6, 4.2, 5.6], hedef: [0.4, 0.2, 0], fov: 42 },
  ], 0.004);
  const yon = (r: number, a: number): V3 => { // grup yerel (r cos a, 0, r sin a) → z ekseninde E kadar eğik
    const x = r * Math.cos(a), z = r * Math.sin(a);
    return [x * Math.cos(E), x * Math.sin(E), z];
  };
  const a = 0.25; // halkanın kameraya göre sağ ön tarafı
  const pIc = ekranKonumu(yon(IC, a), kam, width, height), pDis = ekranKonumu(yon(DIS, a), kam, width, height);
  const iss = 1 + 415 / R_KM;
  const ICL = { x: width - 560, y: height - 330 }, DISL = { x: width - 560, y: 300 }; // etiket bağlantı noktaları (sabit HUD yerleri)
  const h = M.halka_km;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera {...kam} />
        <Yildizlar />
        <Dunya gunesYon={[0.8, 0.6, 0.5]} ayKonum={[999, 0, 0]} donus={-1.6 + f * 0.003} egiklik={E} halka={{ bantlar: BANTLAR }} />
        <group rotation={[0, 0, E]}>
          <mesh rotation={[-Math.PI / 2, 0, 0]}>
            <ringGeometry args={[iss - 0.004, iss + 0.004, 256]} />
            <meshBasicMaterial color={tema.sinif.SAYISAL} transparent opacity={interpolate(f, [sure * 0.45, sure * 0.55], [0, 0.9], kis)} />
          </mesh>
        </group>
      </Uzay>
      <svg width={width} height={height} style={{ position: "absolute", inset: 0, opacity: interpolate(f, [10, 22], [0, 1], kis) }}>
        {[[pIc, ICL], [pDis, DISL]].map(([p, q], i) => <g key={i}><circle cx={p.x} cy={p.y} r={6} fill={tema.metin} /><line x1={p.x} y1={p.y} x2={q.x} y2={q.y} stroke={tema.cizgi} strokeWidth={2} /></g>)}
      </svg>
      <Etiket ust={T.icKenar} deger={`${sayi(h.yukseklik_ic, dil)} km`} sinif="ANALITIK" dil={dil} tema={tema} giris={10} boy={48}
        stil={{ left: ICL.x + 20, top: ICL.y - 30 }} />
      <Etiket ust={T.disKenarK} deger={`${sayi(h.yukseklik_dis, dil)} km`} sinif="ANALITIK" dil={dil} tema={tema} giris={22} boy={48}
        stil={{ left: DISL.x + 20, top: DISL.y - 120 }} />
      <Etiket ust={T.iss} deger={`${sayi(415, dil)} km`} sinif="OLCUM" dil={dil} tema={tema} giris={Math.round(sure * 0.5)} boy={48}
        stil={{ left: 110, bottom: 220 }} />
      <Etiket ust={T.roche} deger={`${sayi(M.roche_buz_km.deger, dil)} km`} alt={T.rocheAlt} sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.7)} boy={48}
        stil={{ left: 110, top: 100 }} />
    </AbsoluteFill>
  );
};

/* 4. ŞEHİRLER — Quito, İstanbul, Londra, Reykjavik */
const SEHIR_SIRA: { ad: Sehir; az: number; k: number; yon: "guney" | "dogu" }[] = [
  { ad: "Quito", az: 90, k: 9.6, yon: "dogu" },
  { ad: "Istanbul", az: 180, k: 13.6, yon: "guney" },
  { ad: "London", az: 180, k: 13.6, yon: "guney" },
  { ad: "Reykjavik", az: 180, k: 13.6, yon: "guney" },
];
const SEHIR_KOK: Record<string, string[]> = { Quito: ["quito", "kito"], Istanbul: ["istanbul"], London: ["london", "londra"], Reykjavik: ["reykjavik", "reykyavik"] };
export const SehirlerSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 1, 10);
  const zb = useContext(ZamanBaglam);
  // Panel başlangıçları: şehir adının söylendiği andan 0,4 sn önce (bulunamazsa eşit bölme). İlk panel 0'da başlar.
  const esit = sure / SEHIR_SIRA.length;
  const bas = SEHIR_SIRA.map((s, i) => (i === 0 ? 0 : Math.max(0, (kelimeKaresi(zb, SEHIR_KOK[s.ad], sure) ?? Math.round(i * esit)) - 12)));
  const bitis = (i: number) => (i + 1 < bas.length ? bas[i + 1] : sure);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      {SEHIR_SIRA.map((s, i) => {
        const parca = Math.max(20, bitis(i) - bas[i]);
        const yerel = f - bas[i];
        if (yerel < -10 || yerel > parca + 10) return null;
        const op = interpolate(yerel, [-10, 4, parca - 4, parca + 10], [0, 1, 1, 0], kis);
        return (
          <AbsoluteFill key={s.ad} style={{ opacity: op }}>
            <Gok ad={s.ad} dek={EGIM} saat={21.3 + (yerel / parca) * 0.3} azMerkez={s.az + (yerel / parca - 0.5) * 6} k={s.k * (1.04 - 0.04 * (yerel / parca))} ak={0.06} />
            <SehirHudYerel ad={s.ad} dil={dil} tema={tema} yon={s.yon} yerel={yerel} />
          </AbsoluteFill>
        );
      })}
    </AbsoluteFill>
  );
};
const SehirHudYerel: React.FC<{ ad: Sehir; dil: "en" | "tr"; tema: Tema; yon: "guney" | "dogu"; yerel: number }> = ({ ad, dil, tema, yon, yerel }) => (
  <AbsoluteFill style={{ opacity: interpolate(yerel, [0, 10], [0, 1], kis) }}>
    <SehirHud ad={ad} dil={dil} tema={tema} yon={yon} giris={-999} />
  </AbsoluteFill>
);

/* 5. KIŞ GÖLGESİ — kuzey kışı, halka gölgesi kuzey orta enlemlerde */
export const GolgeSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 10); const T = METIN[dil];
  const kam = kameraYolu(f, [
    { kare: 0, konum: [5.6, 3.0, 2.0], hedef: [0, 0.35, 0], fov: 34 },
    { kare: sure, konum: [4.8, 2.8, 0.8], hedef: [0, 0.4, 0], fov: 32 },
  ], 0.004);
  const bant = M.kis_gundonumu_ogle_golge_bandi.deger;
  const ist = sehir("Istanbul").kis_gundonumu_isik_kaybi;
  const yuzde = (x: number) => (dil === "tr" ? `%${Math.round(x * 100)}` : `${Math.round(x * 100)}%`);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera {...kam} />
        <Yildizlar />
        <Dunya gunesYon={[1, 0, 0]} ayKonum={[999, 0, 0]} donus={-0.6 + f * 0.004} egiklik={E} halka={{ bantlar: BANTLAR }} />
      </Uzay>
      <Etiket ust={T.kisGolge} deger={`${sayi(bant[0], dil, 1)}° – ${sayi(bant[1], dil, 1)}°`} alt={T.kisGolgeAlt} sinif="ANALITIK" dil={dil} tema={tema} giris={12}
        stil={{ left: 110, top: 100 }} />
      <Etiket ust={T.kayip} deger={`${yuzde(ist.dusuk)} – ${yuzde(ist.yuksek)}`} alt={T.kayipNot} sinif="SAYISAL" dil={dil} tema={tema} giris={Math.round(sure * 0.45)}
        stil={{ right: 110, top: 100, textAlign: "right" }} />
    </AbsoluteFill>
  );
};

/* 6. KAPANIŞ */
export const KapanisSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame(); const o = useSolma(sure, 8, 1); const T = METIN[dil];
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <AbsoluteFill style={{ opacity: interpolate(f, [sure * 0.55, sure * 0.75], [1, 0.25], kis) }}>
        <Gok ad="Istanbul" dek={EGIM} saat={interpolate(f, [0, sure], [23.2, 24.0])} azMerkez={180} k={13.6} ak={0.04} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center", opacity: interpolate(f, [sure * 0.6, sure * 0.75], [0, 1], kis) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 76, fontWeight: 600, color: tema.metin }}>{T.slogan}</div>
        <div style={{ fontFamily: BASLIK, fontSize: 24, color: tema.ikincil, marginTop: 24 }}>{T.kaynak}</div>
      </div>
    </AbsoluteFill>
  );
};

export const SAHNE_U2: Record<string, React.FC<SahneProps>> = {
  kanca: KancaSahnesi, kurallar: KuralSahnesi, halka: HalkaSahnesi, sehirler: SehirlerSahnesi, golge: GolgeSahnesi, kapanis: KapanisSahnesi,
};
