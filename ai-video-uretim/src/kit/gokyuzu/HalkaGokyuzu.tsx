import { useMemo } from "react";
import { useVideoConfig } from "remotion";

/**
 * Yerden görülen halka: her halka noktasının gökyüzündeki yükseklik/azimutu gerçek geometriyle hesaplanır
 * (hesap/u2_modeller.py meridyen_yukseklik ile aynı vektörler; R⊕ = 1, ekvator düzleminde yarıçap r).
 *  Gözlemci p = (cosφ, 0, sinφ); yukarı u = p; kuzey n = (−sinφ, 0, cosφ); doğu e = (0, 1, 0).
 *  Güneş yönü (Dünya'ya sabit çerçeve, yerel güneş saati t): H = (t − 12)·15°, s = (cosδ cosH, −cosδ sinH, sinδ).
 *  Dünya gölgesi (silindir): q·s < 0 ve |q|² − (q·s)² < 1.
 * İzdüşüm: silindirik (azimut ve yükseklik doğrusal), k piksel/derece; ekran merkezi azMerkez, ufuk ufukY'de.
 * Parlaklık (CANLANDIRMA): aydınlık yüz 1 − e^{−2τ}, karanlık yüz 0,9·τ·e^{−τ}; ufka yakın atmosferik sönümleme.
 */
export type Bant = { ic: number; dis: number; tau: number };

const D = Math.PI / 180;

export const halkaNoktasi = (phi: number, r: number, lam: number) => {
  const p = phi * D;
  const q = [r * Math.cos(lam), r * Math.sin(lam), 0];
  const o = [Math.cos(p), 0, Math.sin(p)];
  const v = [q[0] - o[0], q[1] - o[1], q[2] - o[2]];
  const L = Math.hypot(v[0], v[1], v[2]);
  const up = (v[0] * o[0] + v[2] * o[2]) / L;
  const nn = (-Math.sin(p) * v[0] + Math.cos(p) * v[2]) / L;
  const ee = v[1] / L;
  return { alt: Math.asin(up) / D, az: ((Math.atan2(ee, nn) / D) % 360 + 360) % 360, q };
};

export const HalkaGokyuzu: React.FC<{
  enlem: number; dek: number; saat: number; bantlar: Bant[];
  azMerkez: number; k: number; ufukY?: number; opaklik?: number; ornek?: number; golgeEtiketi?: string; kalinlik?: number;
}> = ({ enlem, dek, saat, bantlar, azMerkez, k, ufukY = 820, opaklik = 1, ornek = 110, golgeEtiketi, kalinlik = 2.4 }) => {
  const { width, height } = useVideoConfig();
  const yollar = useMemo(() => {
    const H = (saat - 12) * 15 * D, d = dek * D;
    const s = [Math.cos(d) * Math.cos(H), -Math.cos(d) * Math.sin(H), Math.sin(d)];
    const ic = Math.min(...bantlar.map((b) => b.ic)), dis = Math.max(...bantlar.map((b) => b.dis));
    const aydinlikYuz = Math.sign(enlem || 1e-9) === Math.sign(dek || 1e-9);
    const out: { d: string; renk: string; w: number }[] = [];
    const golgeNokta: { x: number; y: number }[] = []; // en dış örnekte gölgede kalan görünür noktalar
    for (let i = 0; i < ornek; i++) {
      const r = ic + ((i + 0.5) / ornek) * (dis - ic);
      const b = bantlar.find((x) => r >= x.ic && r < x.dis);
      const tau = b ? b.tau * (1 + 0.22 * Math.sin(r * 517) * Math.sin(r * 131 + 1.3)) : 0;
      if (tau <= 0.004) continue;
      let seg: string[] = [];
      let segParlak = 0, n = 0;
      const bitir = () => {
        if (seg.length > 1) {
          const p = segParlak / n;
          const g = Math.round(255 * Math.min(1, p));
          out.push({ d: seg.join(" "), renk: `rgba(${Math.min(255, g + 12)},${Math.round(g * 0.93)},${Math.round(g * 0.8)},${Math.min(1, 0.15 + 1.6 * p)})`, w: kalinlik });
        }
        seg = []; segParlak = 0; n = 0;
      };
      for (let j = -180; j <= 180; j += ornek > 150 ? 0.2 : 0.5) {
        const lam = j * D;
        const { alt, az, q } = halkaNoktasi(enlem, r, lam);
        let daz = az - azMerkez; if (daz > 180) daz -= 360; if (daz < -180) daz += 360;
        const x = width / 2 + daz * k, y = ufukY - alt * k;
        const gorunur = alt > 0 && x > -50 && x < width + 50 && y > -50;
        if (!gorunur) { bitir(); continue; }
        const qs = q[0] * s[0] + q[1] * s[1];
        const golgede = qs < 0 && r * r - qs * qs < 1;
        const temel = aydinlikYuz ? 1 - Math.exp(-2 * tau) : 0.9 * tau * Math.exp(-tau);
        const sonum = Math.exp(-0.28 * (1 / Math.max(Math.sin(Math.max(alt, 0.5) * D), 0.03) - 1));
        const p = golgede ? 0.01 : temel * sonum;
        if (golgede && i === ornek - 1) golgeNokta.push({ x, y });
        // gölge sınırında segmenti böl (keskin geçiş)
        if (n > 0 && Math.abs(p - segParlak / n) > 0.25) bitir();
        seg.push(`${seg.length ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`); segParlak += p; n++;
      }
      bitir();
    }
    const ge = golgeNokta.length ? { x: golgeNokta.reduce((a, b) => a + b.x, 0) / golgeNokta.length, y: Math.min(...golgeNokta.map((g) => g.y)) } : null;
    return { out, ge };
  }, [enlem, dek, saat, bantlar, azMerkez, k, ufukY, ornek, width, kalinlik]);
  return (
    <svg width={width} height={height} style={{ position: "absolute", inset: 0, opacity: opaklik }}>
      <defs>
        <filter id="halkaPus"><feGaussianBlur stdDeviation="0.8" /></filter>
      </defs>
      <g filter="url(#halkaPus)" style={{ mixBlendMode: "screen" }}>
        {yollar.out.map((y, i) => <path key={i} d={y.d} fill="none" stroke={y.renk} strokeWidth={y.w} strokeLinecap="round" />)}
      </g>
      {golgeEtiketi && yollar.ge && (
        <g>
          <line x1={yollar.ge.x} y1={yollar.ge.y - 12} x2={yollar.ge.x} y2={yollar.ge.y - 70} stroke="rgba(238,243,250,0.6)" strokeWidth={2} />
          <text x={yollar.ge.x} y={yollar.ge.y - 82} fill="rgba(238,243,250,0.85)" fontSize={24} textAnchor="middle" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>{golgeEtiketi}</text>
        </g>
      )}
    </svg>
  );
};
