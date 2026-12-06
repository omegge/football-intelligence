import { useMemo } from "react";
import * as THREE from "three";

// Belirlenimci yıldız alanı: üstel parlaklık dağılımı, hafif renk sıcaklığı farkı, Samanyolu bandında yoğunlaşma.
const vert = /* glsl */ `
attribute float boy; attribute vec3 renk; varying vec3 vR; uniform float olcek;
void main(){ vR = renk; vec4 mv = modelViewMatrix*vec4(position,1.0); gl_PointSize = boy*olcek; gl_Position = projectionMatrix*mv; }`;
const frag = /* glsl */ `
varying vec3 vR; uniform float parlaklik;
void main(){ vec2 c = gl_PointCoord-0.5; float d = length(c); float a = smoothstep(0.5,0.0,d); a = a*a;
  gl_FragColor = vec4(vR*parlaklik, a); }`;

const rng = (tohum: number) => () => {
  tohum = (tohum * 1664525 + 1013904223) % 4294967296;
  return tohum / 4294967296;
};

export const Yildizlar: React.FC<{ sayi?: number; yaricap?: number; parlaklik?: number; tohum?: number; olcek?: number }> = ({
  sayi = 9000,
  yaricap = 2000,
  parlaklik = 1,
  tohum = 42,
  olcek = 1,
}) => {
  const geo = useMemo(() => {
    const r = rng(tohum);
    const p = new Float32Array(sayi * 3), c = new Float32Array(sayi * 3), b = new Float32Array(sayi);
    // Samanyolu bandı: normali eğik bir düzlem
    const bandN = new THREE.Vector3(0.3, 0.9, 0.3).normalize();
    for (let i = 0; i < sayi; i++) {
      let v = new THREE.Vector3();
      for (;;) {
        v.set(r() * 2 - 1, r() * 2 - 1, r() * 2 - 1);
        const L = v.length();
        if (L < 1e-3 || L > 1) continue;
        v.normalize();
        const bant = Math.exp(-Math.pow(v.dot(bandN) / 0.18, 2));
        if (r() < 0.35 + 0.65 * bant) break;
      }
      v = v.multiplyScalar(yaricap);
      p.set([v.x, v.y, v.z], i * 3);
      const sic = r();
      const col = sic < 0.15 ? [1.0, 0.82, 0.65] : sic < 0.3 ? [0.75, 0.85, 1.0] : [1, 1, 1];
      const mag = Math.pow(r(), 6);
      b[i] = 1.2 + 4.5 * mag;
      const g = 0.35 + 0.65 * mag;
      c.set([col[0] * g, col[1] * g, col[2] * g], i * 3);
    }
    const geom = new THREE.BufferGeometry();
    geom.setAttribute("position", new THREE.BufferAttribute(p, 3));
    geom.setAttribute("renk", new THREE.BufferAttribute(c, 3));
    geom.setAttribute("boy", new THREE.BufferAttribute(b, 1));
    return geom;
  }, [sayi, yaricap, tohum]);
  const u = useMemo(() => ({ parlaklik: { value: parlaklik }, olcek: { value: olcek } }), [parlaklik, olcek]);
  return (
    <points geometry={geo} frustumCulled={false}>
      <shaderMaterial vertexShader={vert} fragmentShader={frag} uniforms={u} transparent depthWrite={false} blending={THREE.AdditiveBlending} />
    </points>
  );
};
