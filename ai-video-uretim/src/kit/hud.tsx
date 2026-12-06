import { Easing, interpolate, useCurrentFrame } from "remotion";
import { BASLIK, MONO, SINIF_ETIKET, Sinif, Tema } from "./stil";

const kis = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const yay = Easing.bezier(0.16, 1, 0.3, 1);

/** Hesap sınıfı rozeti: bilimsel dürüstlüğü görsel dilin parçası yapar. */
export const SinifRozeti: React.FC<{ sinif: Sinif; dil: string; tema: Tema; boy?: number }> = ({ sinif, dil, tema, boy = 22 }) => (
  <span
    style={{
      fontFamily: MONO,
      fontSize: boy,
      letterSpacing: 2,
      color: tema.sinif[sinif],
      border: `1.5px ${sinif === "GORSEL" ? "dashed" : "solid"} ${tema.sinif[sinif]}`,
      padding: "3px 10px",
      borderRadius: 4,
      whiteSpace: "nowrap",
    }}
  >
    {sinif === "OLCEKLEME" ? "≈ " : ""}
    {SINIF_ETIKET[dil][sinif]}
  </span>
);

/** Sayaç: değer kareye bağlı olarak akar. */
export const Sayac: React.FC<{ bas: number; son: number; kareBas: number; kareSon: number; ondalik?: number; dil?: string; birim?: string }> = ({
  bas,
  son,
  kareBas,
  kareSon,
  ondalik = 0,
  dil = "en",
  birim = "",
}) => {
  const f = useCurrentFrame();
  const v = interpolate(f, [kareBas, kareSon], [bas, son], { ...kis, easing: Easing.bezier(0.33, 0, 0.2, 1) });
  const s = v.toLocaleString(dil === "tr" ? "tr-TR" : "en-US", { minimumFractionDigits: ondalik, maximumFractionDigits: ondalik });
  return (
    <span style={{ fontVariantNumeric: "tabular-nums" }}>
      {s}
      {birim}
    </span>
  );
};

/** Ölçüm etiketi: bir ekran noktasına bağlı, çizilerek açılan çağrı çizgisi + değer kutusu. */
export const OlcumEtiketi: React.FC<{
  x: number; y: number; dx?: number; dy?: number; baslik: string; deger: React.ReactNode; sinif: Sinif; dil: string; tema: Tema; giris: number; cikis?: number; hizala?: "sol" | "sag";
}> = ({ x, y, dx = 160, dy = -120, baslik, deger, sinif, dil, tema, giris, cikis = 1e9, hizala = "sol" }) => {
  const f = useCurrentFrame();
  const cizim = interpolate(f, [giris, giris + 14], [0, 1], { ...kis, easing: yay });
  const kutu = interpolate(f, [giris + 8, giris + 22], [0, 1], { ...kis, easing: yay });
  const sonuk = interpolate(f, [cikis, cikis + 10], [1, 0], kis);
  const ex = x + dx * cizim, ey = y + dy * cizim;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: sonuk, pointerEvents: "none" }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <circle cx={x} cy={y} r={7 * cizim} fill="none" stroke={tema.sinif[sinif]} strokeWidth={2} />
        <line x1={x} y1={y} x2={ex} y2={ey} stroke={tema.cizgi} strokeWidth={2} />
        <line x1={ex} y1={ey} x2={ex + (hizala === "sol" ? 40 : -40) * cizim} y2={ey} stroke={tema.cizgi} strokeWidth={2} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: hizala === "sol" ? ex + 52 : undefined,
          right: hizala === "sag" ? 1920 - ex + 52 : undefined,
          top: ey - 44,
          opacity: kutu,
          translate: `0px ${(1 - kutu) * 12}px`,
          textAlign: hizala === "sol" ? "left" : "right",
        }}
      >
        <div style={{ fontFamily: BASLIK, fontSize: 30, color: tema.ikincil, marginBottom: 4 }}>{baslik}</div>
        <div style={{ fontFamily: MONO, fontSize: 56, fontWeight: 600, color: tema.metin, lineHeight: 1.05 }}>{deger}</div>
        <div style={{ marginTop: 10 }}>
          <SinifRozeti sinif={sinif} dil={dil} tema={tema} />
        </div>
      </div>
    </div>
  );
};

/** İki ekran noktası arasında uçları çentikli ölçü çizgisi. */
export const OlcuCizgisi: React.FC<{ a: { x: number; y: number }; b: { x: number; y: number }; etiket: React.ReactNode; tema: Tema; giris: number; renk?: string }> = ({
  a, b, etiket, tema, giris, renk,
}) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [giris, giris + 18], [0, 1], { ...kis, easing: yay });
  const bx = a.x + (b.x - a.x) * t, by = a.y + (b.y - a.y) * t;
  const ang = Math.atan2(b.y - a.y, b.x - a.x), nx = -Math.sin(ang) * 14, ny = Math.cos(ang) * 14;
  const c = renk ?? tema.cizgi;
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        <line x1={a.x} y1={a.y} x2={bx} y2={by} stroke={c} strokeWidth={2} strokeDasharray="10 8" />
        <line x1={a.x - nx} y1={a.y - ny} x2={a.x + nx} y2={a.y + ny} stroke={c} strokeWidth={2} />
        {t > 0.98 && <line x1={b.x - nx} y1={b.y - ny} x2={b.x + nx} y2={b.y + ny} stroke={c} strokeWidth={2} />}
      </svg>
      <div style={{ position: "absolute", left: (a.x + b.x) / 2 - 300, width: 600, top: (a.y + b.y) / 2 - 78, textAlign: "center", opacity: t,
        fontFamily: MONO, fontSize: 44, fontWeight: 600, color: tema.metin, textShadow: "0 2px 12px rgba(0,0,0,0.9)" }}>
        {etiket}
      </div>
    </div>
  );
};

/** Sahne başlığı / bölüm künyesi (kısa, köşede). */
export const Kunye: React.FC<{ ust: string; alt?: string; tema: Tema; giris: number; cikis: number }> = ({ ust, alt, tema, giris, cikis }) => {
  const f = useCurrentFrame();
  const o = Math.min(interpolate(f, [giris, giris + 12], [0, 1], kis), interpolate(f, [cikis - 12, cikis], [1, 0], kis));
  return (
    <div style={{ position: "absolute", left: 120, top: 100, opacity: o, translate: `${(1 - o) * -20}px 0px` }}>
      <div style={{ fontFamily: MONO, fontSize: 24, letterSpacing: 4, color: tema.sinif.SAYISAL }}>{ust}</div>
      {alt && <div style={{ fontFamily: BASLIK, fontSize: 64, fontWeight: 700, color: tema.metin, marginTop: 8, maxWidth: 1100, lineHeight: 1.05 }}>{alt}</div>}
    </div>
  );
};
