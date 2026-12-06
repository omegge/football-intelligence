import { ThreeCanvas } from "@remotion/three";
import { useMemo } from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { useSolma } from "../../kit/efekt";
import { UfukSahnesi } from "../../kit/gokyuzu/UfukSahnesi";
import { KURE_RENK, StilizeKure } from "../../kit/harita/StilizeKure";
import { SinifRozeti } from "../../kit/hud";
import { Kamera, ekranKonumu, kameraYolu, V3 } from "../../kit/kamera";
import { BASLIK, MONO, Sinif, Tema } from "../../kit/stil";
import { Ay } from "../../kit/uzay/Ay";
import { Dunya } from "../../kit/uzay/Dunya";
import { AY_DOKU, DUNYA_DOKU, useDokularHazir } from "../../kit/uzay/dokular";
import { Yildizlar } from "../../kit/uzay/Yildizlar";
import testler from "../../../kayit/u1_model_testleri.json";
import { M, MESAFE_SIMDI, MESAFE_YENI, R_KM, SahneProps, sayi } from "./ortak";

const kis = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const yum = Easing.bezier(0.45, 0, 0.2, 1);
const t = (dil: string, en: string, tr: string) => (dil === "tr" ? tr : en);

const Uzay: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { width, height } = useVideoConfig();
  const hazir = useDokularHazir([DUNYA_DOKU, AY_DOKU]);
  if (!hazir) return null;
  return <ThreeCanvas width={width} height={height}>{children}</ThreeCanvas>;
};

/** Büyük değer kutusu (başlık + değer + sınıf rozeti). */
const Deger: React.FC<{ baslik: string; deger: React.ReactNode; sinif: Sinif; dil: string; tema: Tema; giris: number; sag?: boolean; ust?: number; alt?: string; boy?: number; kenar?: number }> = ({
  baslik, deger, sinif, dil, tema, giris, sag = false, ust = 100, alt, boy = 72, kenar = 120,
}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [giris, giris + 12], [0, 1], kis);
  return (
    <div style={{ position: "absolute", [sag ? "right" : "left"]: kenar, top: ust, textAlign: sag ? "right" : "left", opacity: o, translate: `0px ${(1 - o) * 14}px` }}>
      <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{baslik}</div>
      <div style={{ fontFamily: MONO, fontSize: boy, fontWeight: 600, color: tema.metin, lineHeight: 1.1 }}>{deger}</div>
      {alt && <div style={{ fontFamily: MONO, fontSize: 24, color: tema.ikincil, margin: "4px 0 6px" }}>{alt}</div>}
      <SinifRozeti sinif={sinif} dil={dil} tema={tema} />
    </div>
  );
};

/** Çekim seçici: sahne süresini kesirlerle çekimlere böler. */
const cekim = (f: number, sure: number, sinirlar: number[]) => {
  let i = 0;
  while (i < sinirlar.length && f >= sure * sinirlar[i]) i++;
  return i;
};

/* ---------- GÖKYÜZÜ ---------- */
export const GokyuzuSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const o = useSolma(sure, 10, 10);
  const c = cekim(f, sure, [0.42, 0.72]);
  const gunesR = (M.acisal_cap_derece.gunes / M.acisal_cap_derece.ay_yeni) * 180;
  return (
    <AbsoluteFill style={{ opacity: o }}>
      {c === 0 && (
        <AbsoluteFill>
          <UfukSahnesi ayX={760} ayY={470} ayCap={360} alacakaranlik={0.25} />
          <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
            <circle cx={1250} cy={470} r={gunesR} fill="none" stroke="#ffd38a" strokeWidth={3} strokeDasharray="10 8" opacity={interpolate(f, [20, 40], [0, 1], kis)} />
            <circle cx={1550} cy={470} r={90} fill="none" stroke="rgba(255,255,255,0.8)" strokeWidth={2.5} strokeDasharray="6 6" opacity={interpolate(f, [40, 60], [0, 1], kis)} />
          </svg>
          {[{ x: 760, a: t(dil, "New Moon", "Yeni Ay"), v: M.acisal_cap_derece.ay_yeni }, { x: 1250, a: t(dil, "Sun", "Güneş"), v: M.acisal_cap_derece.gunes }, { x: 1550, a: t(dil, "Today's Moon", "Bugünkü Ay"), v: M.acisal_cap_derece.ay_simdi }].map((k, i) => (
            <div key={i} style={{ position: "absolute", left: k.x - 160, width: 320, top: 690, textAlign: "center", opacity: interpolate(f, [20 + i * 20, 40 + i * 20], [0, 1], kis) }}>
              <div style={{ fontFamily: BASLIK, fontSize: 28, color: "#e9eef6" }}>{k.a}</div>
              <div style={{ fontFamily: MONO, fontSize: 40, fontWeight: 600, color: "#fff" }}>{sayi(k.v, dil, 2)}°</div>
            </div>
          ))}
          <div style={{ position: "absolute", left: 120, top: 100 }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /></div>
        </AbsoluteFill>
      )}
      {c === 1 && (
        <AbsoluteFill>
          <UfukSahnesi ayX={1450} ayY={260} ayCap={260} alacakaranlik={0} />
          <AbsoluteFill style={{ background: "radial-gradient(ellipse at 75% 20%, rgba(200,215,255,0.16), rgba(0,0,0,0) 60%)" }} />
          <Deger baslik={t(dil, "Full-Moon light", "Dolunay ışığı")} deger={<>{sayi(0.05, dil, 2)}–{sayi(0.1, dil, 1)} → {sayi(M.dolunay_aydinlatma_luks.deger[0], dil, 1)}–{sayi(M.dolunay_aydinlatma_luks.deger[1], dil, 1)} lx</>}
            sinif="OLCEKLEME" dil={dil} tema={tema} giris={Math.round(sure * 0.45)} />
        </AbsoluteFill>
      )}
      {c === 2 && (
        <AbsoluteFill style={{ backgroundColor: tema.zemin }}>
          <Uzay>
            <Kamera konum={[0, 0, 0.01]} hedef={[0, 0, -1]} fov={4.5} uzak={9000} />
            <Yildizlar sayi={26000} olcek={1.7} parlaklik={1.5} />
            <Ay konum={[interpolate(f, [sure * 0.72, sure], [-0.32, 0.32]) * 6, 0.05 * 6, -6 * 6.0]} yaricap={6 * 6 * Math.tan((M.acisal_cap_derece.ay_yeni / 2) * Math.PI / 180)} gunesYon={[0.2, 0.1, 1]} />
          </Uzay>
          <Deger baslik={t(dil, "Orbital speed", "Yörünge hızı")} deger={<>{sayi(M.yorunge_hizi_kms.simdi.deger, dil, 2)} → {sayi(M.yorunge_hizi_kms.yeni.deger, dil, 2)} km/s</>}
            sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.74)} />
          <div style={{ position: "absolute", right: 120, top: 100, fontFamily: MONO, fontSize: 22, color: tema.ikincil }}>
            <SinifRozeti sinif="GORSEL" dil={dil} tema={tema} boy={18} /> <span style={{ marginLeft: 8 }}>{t(dil, "motion sped up", "hareket hızlandırıldı")}</span>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

/* ---------- AY'DAN BAKIŞ: Ay ufkunun üzerinde Dünya (gerçek açısal boyut) ---------- */
const ayUfku = (w: number, taban: number) => {
  const p = [`M0,1080`];
  for (let x = 0; x <= w; x += 6) {
    const y = taban - 26 * Math.sin(x / 410 + 1.3) - 9 * Math.sin(x / 97 + 0.4) - 4 * Math.sin(x / 23);
    p.push(`L${x},${y.toFixed(1)}`);
  }
  p.push(`L${w},1080 Z`);
  return p.join(" ");
};

export const AydanBakisSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const o = useSolma(sure, 12, 10);
  const fov = interpolate(f, [0, sure], [14, 11], kis);
  const d = MESAFE_YENI;
  // Kamera Ay'da; Dünya ufkun biraz üstünde (görüş doğrultusu Dünya'nın hafif altına bakar)
  const { width, height } = useVideoConfig();
  const kam = { konum: [0, 0, d] as V3, hedef: [0, -1.1, 0] as V3, fov };
  const pxDerece = 1080 / fov;
  const dE = ekranKonumu([0, 0, 0], kam, width, height);
  const dunyaY = dE.y;
  const dunyaR = (M.dunya_acisal_cap_aydan_derece.yeni.deger / 2) * pxDerece;
  const bugunR = (M.dunya_acisal_cap_aydan_derece.simdi.deger / 2) * pxDerece;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: "#010205" }}>
      <Uzay>
        <Kamera {...kam} uzak={9000} />
        <Yildizlar />
        <Dunya gunesYon={[1, 0.15, 0.45]} ayKonum={[0, 0, 900]} donus={2.0 + f * 0.004} egiklik={0.25} />
      </Uzay>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="regolit" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#8c8a86" /><stop offset="0.18" stopColor="#5d5b58" /><stop offset="1" stopColor="#1a1a19" />
          </linearGradient>
        </defs>
        <path d={ayUfku(1920, dunyaY + dunyaR + 120)} fill="url(#regolit)" />
        <g opacity={interpolate(f, [sure * 0.35, sure * 0.45], [0, 1], kis)}>
          <circle cx={dE.x + dunyaR + bugunR * 2.2} cy={dunyaY} r={bugunR} fill="none" stroke="rgba(255,255,255,0.8)" strokeWidth={2.5} strokeDasharray="7 6" />
          <text x={dE.x + dunyaR + bugunR * 2.2} y={dunyaY + bugunR + 40} fill="#cfd7e6" fontFamily="Space Grotesk" fontSize={26} textAnchor="middle">{t(dil, "Earth today", "Bugünkü Dünya")}</text>
        </g>
      </svg>
      <Deger baslik={t(dil, "Earth seen from the Moon", "Ay'dan görülen Dünya")} deger={<>{sayi(M.dunya_acisal_cap_aydan_derece.simdi.deger, dil, 1)}° → {sayi(M.dunya_acisal_cap_aydan_derece.yeni.deger, dil, 1)}°</>}
        sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.3)} />
      <div style={{ position: "absolute", right: 120, top: 100, fontFamily: MONO, fontSize: 22, color: tema.ikincil }}><SinifRozeti sinif="GORSEL" dil={dil} tema={tema} boy={18} /> <span style={{ marginLeft: 8 }}>{t(dil, "lunar ground illustrative", "Ay zemini temsilidir")}</span></div>
    </AbsoluteFill>
  );
};

/* ---------- GELGİT FİZİĞİ: fark kuvveti ---------- */
export const GelgitFizikSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const o = useSolma(sure, 10, 10);
  const cx = 760, cy = 560, R = 300;
  const asama = interpolate(f, [sure * 0.15, sure * 0.35], [0, 1], kis); // 0: toplam çekim, 1: fark (gerilme)
  const yuzucu = interpolate(f, [sure * 0.55, sure * 0.85], [0, 1], { ...kis, easing: yum });
  const oklar = useMemo(() => Array.from({ length: 16 }, (_, i) => (i / 16) * Math.PI * 2), []);
  const ayX = 1700;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera konum={[0, 0, 6.2]} hedef={[0.85, 0, 0]} fov={32} />
        <Yildizlar parlaklik={0.6} />
        <Dunya gunesYon={[0.2, 0.3, 1]} ayKonum={[-500, 0, 0]} donus={f * 0.004} egiklik={0} />
      </Uzay>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <marker id="okk" markerWidth="10" markerHeight="10" refX="5" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill={tema.sinif.ANALITIK} /></marker>
          <marker id="okc" markerWidth="10" markerHeight="10" refX="5" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill={tema.sinif.SAYISAL} /></marker>
        </defs>
        <circle cx={ayX} cy={cy} r={34} fill="#bfc4cc" />
        <text x={ayX} y={cy + 80} fill={tema.ikincil} fontFamily="Space Grotesk" fontSize={26} textAnchor="middle">{t(dil, "Moon (not to scale)", "Ay (ölçeksiz)")}</text>
        {yuzucu < 0.02 && oklar.map((a, i) => {
          const px = cx + Math.cos(a) * R, py = cy + Math.sin(a) * R;
          const d = Math.hypot(ayX - px, cy - py), d0 = ayX - cx;
          const g = Math.pow(d0 / d, 2); // toplam çekim ∝ 1/d²
          const ux = (ayX - px) / d, uy = (cy - py) / d;
          const gx = ux * g - 1, gy = uy * g; // merkezi çekimi çıkar → gelgit kuvveti
          const vx = (1 - asama) * ux * g + asama * gx * 3.2, vy = (1 - asama) * uy * g + asama * gy * 3.2;
          const L = 90;
          return <line key={i} x1={px} y1={py} x2={px + vx * L} y2={py + vy * L} stroke={asama > 0.5 ? tema.sinif.SAYISAL : tema.sinif.ANALITIK} strokeWidth={3.5} markerEnd={asama > 0.5 ? "url(#okc)" : "url(#okk)"} />;
        })}
        {yuzucu >= 0.02 && [-1, 0, 1].map((k) => {
          const hiz = 1 + 0.35 * -k; // yakın (k=-1 → sağda) hızlı
          const x0 = cx + k * -R; const x = x0 + yuzucu * 260 * hiz;
          return <g key={k}><circle cx={x} cy={cy} r={16} fill={k === 0 ? "#e9eef6" : tema.sinif.SAYISAL} /><line x1={x} y1={cy} x2={x + 60 * hiz} y2={cy} stroke={tema.cizgi} strokeWidth={2} markerEnd="url(#okc)" /></g>;
        })}
      </svg>
      <Deger baslik={t(dil, "Pull", "Çekim")} deger={asama < 0.5 ? "∝ 1 / r²" : "∝ 1 / r³"} sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.05)} boy={64} />
      <Deger baslik={t(dil, "Half the distance", "Yarı mesafe")} deger={<>(½)⁻³ = ×{M.gelgit_kuvveti_kat.deger}</>} sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.4)} sag boy={72} />
    </AbsoluteFill>
  );
};

/* ---------- KIYILAR: ölçülmüş gerçek örnekler + modellenmedi ---------- */
export const KiyilarSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const o = useSolma(sure, 10, 10);
  const don: [number, number] = [interpolate(f, [0, sure], [-70, 10]), 30];
  const ornekler = [
    { ad: t(dil, "Bay of Fundy · up to ~16 m", "Fundy Körfezi · ~16 m'ye kadar"), lon: -65, lat: 45, k: sure * 0.08 },
    { ad: t(dil, "Mediterranean · tens of cm", "Akdeniz · onlarca cm"), lon: 18, lat: 37, k: sure * 0.22 },
  ];
  const r = 380, cx = 960, cy = 580;
  const proj = (lon: number, lat: number) => {
    const l = ((lon + don[0]) * Math.PI) / 180, p = (lat * Math.PI) / 180, p0 = (don[1] * Math.PI) / 180;
    const x = Math.cos(p) * Math.sin(l), y = Math.cos(p0) * Math.sin(p) - Math.sin(p0) * Math.cos(p) * Math.cos(l);
    const gor = Math.sin(p0) * Math.sin(p) + Math.cos(p0) * Math.cos(p) * Math.cos(l) > 0;
    return { x: cx + r * x, y: cy - r * y, gor };
  };
  const damga = interpolate(f, [sure * 0.62, sure * 0.7], [0, 1], { ...kis, easing: Easing.bezier(0.2, 1.6, 0.4, 1) });
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <StilizeKure cx={cx} cy={cy} r={r} donus={[-don[0], don[1]]} gunesAlt={[-don[0] + 40, 10]} renk={KURE_RENK.olcum} />
      {ornekler.map((e, i) => {
        const p = proj(e.lon, e.lat);
        const g = interpolate(f, [e.k, e.k + 12], [0, 1], kis) * (p.gor ? 1 : 0);
        return (
          <div key={i} style={{ position: "absolute", left: p.x, top: p.y, opacity: g }}>
            <div style={{ position: "absolute", left: -9, top: -9, width: 18, height: 18, borderRadius: 9, border: `3px solid ${tema.sinif.OLCUM}` }} />
            <div style={{ position: "absolute", left: 22, top: -20, whiteSpace: "nowrap", fontFamily: MONO, fontSize: 28, color: tema.metin, textShadow: "0 2px 8px #000" }}>{e.ad}</div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 120, top: 100 }}>
        <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil }}>{t(dil, "Today's measured tides", "Bugün ölçülen gelgitler")}</div>
        <div style={{ marginTop: 10 }}><SinifRozeti sinif="OLCUM" dil={dil} tema={tema} /></div>
      </div>
      <div style={{ position: "absolute", left: 960 - 430, top: 470, width: 860, textAlign: "center", opacity: damga, scale: String(1.25 - 0.25 * damga), rotate: "-4deg",
        fontFamily: MONO, fontSize: 44, fontWeight: 600, color: tema.sinif.OLCEKLEME, border: `4px dashed ${tema.sinif.OLCEKLEME}`, padding: "18px 10px", background: "rgba(5,7,12,0.82)" }}>
        {t(dil, "City-level tides: NOT MODELLED", "Şehir bazında gelgit: MODELLENMEDİ")}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- BAHAR / ÖLÜ GELGİT: analitik eğriler (M2 + S2, denge gelgiti) ---------- */
export const BaharOluSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const o = useSolma(sure, 10, 10);
  const ilerle = interpolate(f, [sure * 0.02, sure * 0.7], [0.03, 1], kis);
  const egri = (ayGelgit: number, gunesGelgit: number, tSyn: number, w: number, h: number, olcek: number) => {
    const pts: string[] = [];
    const N = 900;
    const gunler = 30;
    const wM2 = (2 * Math.PI) / (gelgitP(tSyn) / 24);
    for (let i = 0; i <= N * ilerle; i++) {
      const g = (i / N) * gunler;
      const y = ayGelgit * Math.cos(wM2 * g) + gunesGelgit * Math.cos(2 * Math.PI * 2 * g);
      pts.push(`${(i / N) * w},${h / 2 - y * olcek}`);
    }
    return pts.join(" ");
  };
  const gelgitP = (tSyn: number) => 24 / (1 - 1 / tSyn) / 2;
  const A0 = 1, S = M.gunes_ay_gelgit_orani.simdi.deger;
  const { width, height } = useVideoConfig();
  const dk = height > width; // dikey (Shorts) tuval
  const W = dk ? width - 140 : 1500, H = dk ? 230 : 300, sol = dk ? 70 : 210;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      {[{ y: dk ? 720 : 170, a: A0, s: S, ts: 29.53, ad: t(dil, "Today", "Bugün"), r: "#c9d2e0", olc: 52 }, { y: dk ? 1000 : 520, a: 8 * A0, s: S, ts: M.sinodik_ay_gun.yeni.deger, ad: t(dil, "Moon at half distance", "Ay yarı mesafede"), r: tema.sinif.SAYISAL, olc: 15 }].map((k, i) => (
        <div key={i} style={{ position: "absolute", left: sol, top: k.y }}>
          <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil, marginBottom: 6 }}>{k.ad} · {t(dil, "30 days", "30 gün")}</div>
          <svg width={W} height={H}>
            <line x1={0} y1={H / 2} x2={W} y2={H / 2} stroke="rgba(255,255,255,0.12)" />
            <polyline points={egri(k.a, k.s, k.ts, W, H, k.olc)} fill="none" stroke={k.r} strokeWidth={1.6} />
          </svg>
        </div>
      ))}
      <Deger baslik={t(dil, "Sun's share of the tide", "Gelgitte Güneş'in payı")} deger={(() => { const a = sayi(M.gunes_ay_gelgit_orani.simdi.deger * 100, dil, 0), b = sayi(M.gunes_ay_gelgit_orani.yeni.deger * 100, dil, 1); return dil === "tr" ? <>%{a} → %{b}</> : <>{a}% → {b}%</>; })()}
        sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.6)} sag ust={dk ? 540 : 70} boy={60} kenar={dk ? 70 : 120} />
      <div style={{ position: "absolute", left: sol, right: dk ? 70 : undefined, top: dk ? 1290 : 870, fontFamily: MONO, fontSize: dk ? 19 : 22, color: tema.ikincil }}>
        {t(dil, "Idealized equilibrium tide, Moon + Sun only (M2 + S2). Lower curve drawn at ¼ vertical scale.", "İdeal denge gelgiti, yalnızca Ay + Güneş (M2 + S2). Alttaki eğri dikeyde ¼ ölçekli.")}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- GÜNÜN RİTMİ: ay doğuşu kadranları ---------- */
const Kadran: React.FC<{ cx: number; cy: number; r: number; gecikmeDk: number; gun: number; renk: string; ad: string; tema: Tema; dil: string }> = ({ cx, cy, r, gecikmeDk, gun, renk, ad, tema, dil }) => {
  const saat = (18 * 60 + gecikmeDk * gun) % 1440; // gün 0'da ay 18:00'de doğar (temsili başlangıç)
  const a = (saat / 1440) * Math.PI * 2 - Math.PI / 2;
  const izler = Array.from({ length: Math.floor(gun) + 1 }, (_, i) => ((18 * 60 + gecikmeDk * i) % 1440) / 1440 * Math.PI * 2 - Math.PI / 2);
  const hh = Math.floor(saat / 60), mm = Math.floor(saat % 60);
  return (
    <g>
      <circle cx={cx} cy={cy} r={r} fill="none" stroke="rgba(255,255,255,0.18)" strokeWidth={2} />
      {Array.from({ length: 24 }, (_, i) => { const b = (i / 24) * Math.PI * 2 - Math.PI / 2; return <line key={i} x1={cx + Math.cos(b) * (r - (i % 6 ? 10 : 22))} y1={cy + Math.sin(b) * (r - (i % 6 ? 10 : 22))} x2={cx + Math.cos(b) * r} y2={cy + Math.sin(b) * r} stroke="rgba(255,255,255,0.35)" strokeWidth={2} />; })}
      {izler.map((b, i) => <circle key={i} cx={cx + Math.cos(b) * (r + 26)} cy={cy + Math.sin(b) * (r + 26)} r={5} fill={renk} opacity={0.35} />)}
      <line x1={cx} y1={cy} x2={cx + Math.cos(a) * (r - 30)} y2={cy + Math.sin(a) * (r - 30)} stroke={renk} strokeWidth={5} strokeLinecap="round" />
      <circle cx={cx + Math.cos(a) * (r + 26)} cy={cy + Math.sin(a) * (r + 26)} r={14} fill={renk} />
      <text x={cx} y={cy + 14} fill={tema.metin} fontFamily="JetBrains Mono" fontSize={44} fontWeight={600} textAnchor="middle">{String(hh).padStart(2, "0")}:{String(mm).padStart(2, "0")}</text>
      <text x={cx} y={cy + r + 90} fill={tema.ikincil} fontFamily="Space Grotesk" fontSize={30} textAnchor="middle">{ad}</text>
      <text x={cx} y={cy + r + 130} fill={renk} fontFamily="JetBrains Mono" fontSize={28} textAnchor="middle">+{Math.floor(gecikmeDk / 60) ? `${Math.floor(gecikmeDk / 60)}${dil === "tr" ? " sa " : " h "}` : ""}{Math.round(gecikmeDk % 60)}{dil === "tr" ? " dk" : " min"} / {dil === "tr" ? "gün" : "day"}</text>
    </g>
  );
};

export const GunRitmiSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const o = useSolma(sure, 10, 10);
  const gun = interpolate(f, [sure * 0.1, sure * 0.6], [0, 7], kis);
  const gecikme = (dk: number) => dk;
  const ga = (h: number) => `${Math.floor(h)}${dil === "tr" ? " sa " : " h "}${Math.round((h % 1) * 60)}${dil === "tr" ? " dk" : " min"}`;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <Kadran cx={620} cy={470} r={230} gecikmeDk={gecikme(M.ay_dogus_gecikmesi_dk.simdi.deger)} gun={gun} renk="#c9d2e0" ad={t(dil, "Moonrise today", "Bugün ay doğuşu")} tema={tema} dil={dil} />
        <Kadran cx={1300} cy={470} r={230} gecikmeDk={gecikme(M.ay_dogus_gecikmesi_dk.yeni.deger)} gun={gun} renk={tema.sinif.SAYISAL} ad={t(dil, "Moonrise, Moon at half distance", "Ay doğuşu, yarı mesafe")} tema={tema} dil={dil} />
      </svg>
      <div style={{ position: "absolute", left: 120, top: 80, fontFamily: MONO, fontSize: 40, color: tema.metin }}>{t(dil, "Day", "Gün")} {sayi(gun, dil, 1)}</div>
      <Deger baslik={t(dil, "High tide every", "Yüksek su her")} deger={<>{ga(M.gelgit_araligi_saat.simdi.deger)} → {ga(M.gelgit_araligi_saat.yeni.deger)}</>} sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.62)} sag ust={80} boy={52} />
      <div style={{ position: "absolute", left: 120, bottom: 200 }}><SinifRozeti sinif="ANALITIK" dil={dil} tema={tema} /> <span style={{ fontFamily: MONO, fontSize: 20, color: tema.ikincil, marginLeft: 10 }}>{t(dil, "average; varies with latitude and season", "ortalama; enlem ve mevsime göre değişir")}</span></div>
    </AbsoluteFill>
  );
};

/* ---------- AY TUTULMASI: Dünya'nın gölge konisi ---------- */
export const AyTutulmasiSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const o = useSolma(sure, 10, 10);
  const gunes: V3 = [1, 0, 0];
  const d = MESAFE_YENI;
  const umbraR = (6371 - M.mesafe_km.yeni * (695700 - 6371) / 1.495978707e8) / R_KM; // Ay mesafesinde gölge yarıçapı
  const yz = interpolate(f, [sure * 0.1, sure * 0.9], [-2.2, 2.2], kis);
  const ay: V3 = [-d, 0.05, yz];
  const icerde = Math.max(0, Math.min(1, (umbraR - Math.hypot(ay[1], ay[2])) / (1737.4 / R_KM)));
  const kam = kameraYolu(f, [
    { kare: 0, konum: [-d + 1.6, 0.55, 2.1], hedef: [-d, 0, 0.2], fov: 34 },
    { kare: sure, konum: [-d + 1.3, 0.45, 2.4], hedef: [-d, 0, 0.4], fov: 32 },
  ], 0.01);
  const koni = useMemo(() => {
    const g = new THREE.CylinderGeometry(umbraR * 0.9, 1, d * 1.15, 64, 1, true);
    g.rotateZ(Math.PI / 2); g.translate(-d * 1.15 / 2, 0, 0);
    return g;
  }, [umbraR, d]);
  const aE = ekranKonumu(ay, kam, width, height);
  // Ay'ın ekrandaki yarıçapı: etiket diskin dışına konur (v1'de etiket Ay'ın arkasında kalıyordu)
  const aR = Math.abs(ekranKonumu([ay[0], ay[1] + 1737.4 / R_KM, ay[2]], kam, width, height).y - aE.y);
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera {...kam} />
        <Yildizlar />
        <mesh geometry={koni}><meshBasicMaterial color="#1a2a44" transparent opacity={0.12} depthWrite={false} side={THREE.FrontSide} /></mesh>
        <Ay konum={ay} gunesYon={gunes} pozlama={2.2 * (1 - 0.85 * icerde)} renkCarp={[1, 1 - 0.55 * icerde, 1 - 0.8 * icerde]} />
      </Uzay>
      <div style={{ position: "absolute", left: Math.min(width - 420, aE.x + aR + 40), top: Math.max(220, aE.y - aR - 60), fontFamily: MONO, fontSize: 24, color: tema.ikincil, opacity: interpolate(f, [sure * 0.2, sure * 0.3, sure * 0.68, sure * 0.76], [0, 1, 1, 0], kis) * (aE.x > -aR && aE.x < width + aR ? 1 : 0) }}>
        ↙ {t(dil, "Earth's shadow", "Dünya'nın gölgesi")}
      </div>
      <Deger baslik={t(dil, "Longest total lunar eclipse", "En uzun tam ay tutulması")} deger={<>~{sayi(M.ay_tutulmasi_tamlik_dk.yeni.deger, dil, 0)} {t(dil, "min", "dk")}</>}
        alt={t(dil, `model today ~${sayi(M.ay_tutulmasi_tamlik_dk.simdi.deger, dil, 0)} min · record ~107 min`, `model bugün ~${sayi(M.ay_tutulmasi_tamlik_dk.simdi.deger, dil, 0)} dk · rekor ~107 dk`)}
        sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.45)} />
      <div style={{ position: "absolute", right: 120, top: 100, fontFamily: MONO, fontSize: 22, color: tema.ikincil }}><SinifRozeti sinif="GORSEL" dil={dil} tema={tema} boy={18} /> <span style={{ marginLeft: 8 }}>{t(dil, "shadow cone and colour illustrative", "gölge konisi ve renk temsilidir")}</span></div>
    </AbsoluteFill>
  );
};

/* ---------- LAZER: gerçek zamanlı yankı ---------- */
export const LazerSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const o = useSolma(sure, 10, 10);
  const ikinci = f > sure * 0.6;
  const d = ikinci ? MESAFE_YENI : MESAFE_SIMDI;
  const rt = ikinci ? M.lazer_gidis_donus_sn.yeni.deger : M.lazer_gidis_donus_sn.simdi.deger;
  const bas = ikinci ? sure * 0.66 : sure * 0.25;
  const ts = Math.max(0, (f - bas) / fps);
  const faz = Math.min(1, ts / rt);
  const konum = faz < 0.5 ? faz * 2 : 2 - faz * 2;
  const ay: V3 = [d, 0, 0];
  const kam = { konum: [d / 2, 6, d * 0.62] as V3, hedef: [d / 2, 0, 0] as V3, fov: 72 };
  const a = ekranKonumu([6, 0, 0], kam, width, height);
  const b = ekranKonumu([d - 0.27 * 6, 0, 0], kam, width, height);
  const px = a.x + (b.x - a.x) * konum, py = a.y + (b.y - a.y) * konum;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera {...kam} uzak={9000} />
        <Yildizlar />
        <group scale={6}><Dunya gunesYon={[0.3, 0.4, 1]} ayKonum={[-400, 0, 0]} donus={f * 0.003} /></group>
        <Ay konum={ay} gunesYon={[0.3, 0.4, 1]} yaricap={0.2727 * 6} />
      </Uzay>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        {ts > 0 && faz < 1 && <circle cx={px} cy={py} r={9} fill="#7dff8a" />}
        {ts > 0 && faz < 1 && <circle cx={px} cy={py} r={26} fill="#7dff8a" opacity={0.25} />}
        <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke="rgba(125,255,138,0.25)" strokeWidth={2} strokeDasharray="4 8" />
      </svg>
      <Deger baslik={t(dil, "Laser echo, real time", "Lazer yankısı, gerçek zamanlı")} deger={<>{sayi(Math.min(ts, rt), dil, 2)} s</>} alt={`${t(dil, "round trip", "gidiş-dönüş")} ${sayi(rt, dil, 2)} s`} sinif="ANALITIK" dil={dil} tema={tema} giris={Math.round(sure * 0.2)} />
      <div style={{ position: "absolute", right: 120, top: 100, textAlign: "right" }}>
        <div style={{ fontFamily: BASLIK, fontSize: 28, color: tema.ikincil }}>Apollo 11 · 21.07.1969</div>
        <div style={{ marginTop: 8 }}><SinifRozeti sinif="OLCUM" dil={dil} tema={tema} /></div>
        <div style={{ fontFamily: MONO, fontSize: 22, color: tema.ikincil, marginTop: 12 }}>{t(dil, "Earth and Moon enlarged 6×; distance to scale", "Dünya ve Ay 6× büyütüldü; mesafe ölçekli")}</div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- GÜVENLİK: Roche, yörüngeler, Hill küresi ---------- */
export const GuvenlikSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const o = useSolma(sure, 10, 10);
  const geri = interpolate(f, [sure * 0.55, sure * 0.85], [0, 1], { ...kis, easing: yum });
  const olcekKm = interpolate(geri, [0, 1], [500, 3600]); // piksel başına km
  const cx = 960, cy = 560;
  const halka = (km: number) => km / olcekKm;
  const halkalar = [
    { km: M.roche_km.akiskan, ad: t(dil, "Roche limit (fluid)", "Roche sınırı (akışkan)"), r: tema.sinif.OLCEKLEME, kesik: true, sinif: "ANALITIK" as Sinif },
    { km: M.mesafe_km.yeni, ad: t(dil, "New orbit", "Yeni yörünge"), r: tema.sinif.SAYISAL, kesik: false, sinif: "SAYISAL" as Sinif },
    { km: M.mesafe_km.simdi, ad: t(dil, "Today's orbit", "Bugünkü yörünge"), r: "#c9d2e0", kesik: false, sinif: "OLCUM" as Sinif },
    { km: M.hill_km, ad: t(dil, "Hill sphere (Earth's gravity wins)", "Hill küresi (Dünya'nın çekimi baskın)"), r: tema.sinif.ANALITIK, kesik: true, sinif: "ANALITIK" as Sinif },
  ];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <circle cx={cx} cy={cy} r={Math.max(2.5, 6371 / olcekKm)} fill="#2f6fd6" />
        {halkalar.map((h, i) => {
          const r = halka(h.km);
          const g = interpolate(f, [sure * (0.05 + i * 0.12), sure * (0.12 + i * 0.12)], [0, 1], kis);
          return (
            <g key={i} opacity={g}>
              <circle cx={cx} cy={cy} r={r} fill="none" stroke={h.r} strokeWidth={h.kesik ? 2.5 : 3.5} strokeDasharray={h.kesik ? "10 8" : undefined} />
              {r < 1400 && <text x={cx + r * 0.71 + 12} y={cy - r * 0.71 - 12} fill={h.r} fontFamily="JetBrains Mono" fontSize={24}>{h.ad} · {sayi(h.km, dil)} km</text>}
            </g>
          );
        })}
      </svg>
      <Deger baslik={t(dil, "Simulated distance, 60 days", "Simüle mesafe, 60 gün")} deger={<>{sayi(Math.round(M.nbody_yeni.r_min_km / 100) * 100, dil)}–{sayi(Math.round(M.nbody_yeni.r_max_km / 100) * 100, dil)} km</>}
        sinif="SAYISAL" dil={dil} tema={tema} giris={Math.round(sure * 0.45)} boy={52} />
      <div style={{ position: "absolute", right: 120, bottom: 200, fontFamily: MONO, fontSize: 22, color: tema.ikincil }}>{t(dil, "Distances to scale · Earth drawn to scale", "Mesafeler ölçekli · Dünya ölçekli")}</div>
    </AbsoluteFill>
  );
};

/* ---------- NASIL: test listesi ---------- */
const TEST_EN: Record<string, string> = {
  "Kepler III — bugünkü yıldız ayı": "Kepler III — today's sidereal month",
  "Sinodik ay formülü": "Synodic month formula",
  "Teorik ay gelgiti": "Theoretical lunar tide",
  "Tam tutulma maks. genişlik": "Total eclipse, max. width",
  "Tam tutulma maks. süre": "Total eclipse, max. duration",
  "Ortalama mesafede umbra kısa": "Umbra too short at mean distance (annular)",
  "Yeni yörünge Roche sınırının dışında": "New orbit outside Roche limit",
  "Yeni yörünge Hill küresinin içinde": "New orbit inside Hill sphere",
  "Tam ay tutulması en uzun süre": "Longest total lunar eclipse (today)",
  "Ay doğuş gecikmesi": "Moonrise delay (today)",
  "M2 gelgit periyodu": "M2 tide period (today)",
  "Güneş/Ay gelgit oranı": "Sun/Moon tide ratio (today)",
  "Ay yörünge hızı": "Moon orbital speed (today)",
  "Lazer gidiş-dönüş süresi": "Laser round-trip time (today)",
  "N-cisim — bugünkü yıldız ayı": "N-body — today's sidereal month",
  "N-cisim, Güneş etkisini saf Kepler'den daha iyi yakalıyor": "N-body captures the Sun's effect better than pure Kepler",
  "N-cisim — yarı mesafe dönemi Kepler ile": "N-body — half-distance period vs Kepler",
  "N-cisim — yörünge kararlı": "N-body — orbit stable",
  "N-cisim — enerji korunumu": "N-body — energy conservation",
};
export const NasilSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const o = useSolma(sure, 10, 10);
  const liste = (testler as { test: string; gecti: boolean; detay: string }[]).map((x) => ({ ...x, test: dil === "tr" ? x.test : (TEST_EN[x.test.split(" (")[0]] ?? x.test) }));
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera konum={[2.6, 0.8, 2.4]} hedef={[0, 0, 0]} fov={40} />
        <Dunya gunesYon={[1, 0.3, 0.6]} ayKonum={[-500, 0, 0]} donus={f * 0.003} pozlama={0.35} atmosfer={0.4} />
      </Uzay>
      <AbsoluteFill style={{ background: "linear-gradient(to right, rgba(5,7,12,0.95) 0%, rgba(5,7,12,0.85) 55%, rgba(5,7,12,0.4) 100%)" }} />
      <div style={{ position: "absolute", left: 120, top: 90, fontFamily: BASLIK, fontSize: 40, fontWeight: 700, color: tema.metin }}>
        {t(dil, "Model tests against independent references", "Modellerin bağımsız referans testleri")}
      </div>
      <div style={{ position: "absolute", left: 120, top: 170, width: 1300 }}>
        {liste.map((x, i) => {
          const g = interpolate(f, [sure * 0.06 + i * (sure * 0.6 / liste.length), sure * 0.06 + i * (sure * 0.6 / liste.length) + 8], [0, 1], kis);
          return (
            <div key={i} style={{ display: "flex", gap: 18, fontFamily: MONO, fontSize: 21, lineHeight: "33px", opacity: g, color: tema.metin }}>
              <span style={{ color: x.gecti ? "#9be38f" : "#ff6b6b", width: 28 }}>{x.gecti ? "✓" : "✗"}</span>
              <span style={{ width: 640, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{x.test}</span>
              <span style={{ color: tema.ikincil, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", width: 620 }}>{x.detay}</span>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", right: 120, bottom: 200, textAlign: "right", opacity: interpolate(f, [sure * 0.7, sure * 0.78], [0, 1], kis) }}>
        <div style={{ fontFamily: BASLIK, fontSize: 28, color: tema.ikincil }}>{t(dil, "Eclipse shadow measured in render", "Render'da ölçülen tutulma gölgesi")}</div>
        <div style={{ fontFamily: MONO, fontSize: 48, fontWeight: 600, color: tema.metin }}>1.751 / 1.749 km</div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- MODELLENMEYENLER ---------- */
export const ModellenmeyenSahnesi: React.FC<SahneProps> = ({ sure, dil, tema }) => {
  const f = useCurrentFrame();
  const o = useSolma(sure, 10, 12);
  const kartlar = [
    t(dil, "Coastal flooding, city by city", "Şehir şehir kıyı taşkınları"),
    t(dil, "Earthquakes triggered by crustal tides", "Yer kabuğu gelgitlerinin tetiklediği depremler"),
    t(dil, "Brighter nights and wildlife", "Daha parlak geceler ve yaban hayatı"),
  ];
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: tema.zemin }}>
      <Uzay>
        <Kamera konum={[-2.4, 0.6, 2.2]} hedef={[0, 0, 0]} fov={38} />
        <Yildizlar parlaklik={0.6} />
        <Dunya gunesYon={[1, 0.2, 0]} ayKonum={[-500, 0, 0]} donus={1.2 + f * 0.002} />
      </Uzay>
      <div style={{ position: "absolute", left: 120, top: 240, display: "flex", flexDirection: "column", gap: 28 }}>
        {kartlar.map((k, i) => {
          const g = interpolate(f, [sure * (0.08 + i * 0.2), sure * (0.08 + i * 0.2) + 10], [0, 1], kis);
          return (
            <div key={i} style={{ opacity: g, translate: `${(1 - g) * -30}px 0px`, fontFamily: BASLIK, fontSize: 44, color: tema.metin, padding: "16px 26px", border: `2px dashed ${tema.sinif.OLCEKLEME}`, background: "rgba(5,7,12,0.75)", width: 900 }}>
              <span style={{ color: tema.sinif.OLCEKLEME, fontFamily: MONO, marginRight: 18 }}>✕</span>{k}
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 120, top: 120, fontFamily: MONO, fontSize: 28, letterSpacing: 3, color: tema.sinif.OLCEKLEME }}>{t(dil, "NOT MODELLED", "MODELLENMEDİ")}</div>
    </AbsoluteFill>
  );
};
