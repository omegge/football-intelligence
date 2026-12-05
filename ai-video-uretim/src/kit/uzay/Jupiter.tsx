import { useMemo } from "react";
import * as THREE from "three";
import { dokuAl, JUPITER_DOKU } from "./dokular";

// Jüpiter (CANLANDIRMA): prosedürel bant dokusu, basıklık 0,935 (NASA kutup/ekvator yarıçapı 66.854/71.492 km),
// bulut tepesi için kenar kararması (μ^0,6), yumuşak gündüz-gece sınırı ve ince pus halkası.
const vert = /* glsl */ `
varying vec3 vN; varying vec3 vP; varying vec2 vUv;
void main(){ vUv = uv; vec4 wp = modelMatrix*vec4(position,1.0); vP = wp.xyz; vN = normalize(mat3(modelMatrix)*normal);
  gl_Position = projectionMatrix*viewMatrix*wp; }`;
const frag = /* glsl */ `
uniform sampler2D doku; uniform vec3 gunesYon; uniform float pozlama; uniform float kayma; uniform float isima;
varying vec3 vN; varying vec3 vP; varying vec2 vUv;
void main(){
  vec3 n = normalize(vN); vec3 v = normalize(cameraPosition - vP); vec3 l = normalize(gunesYon);
  float mu0 = dot(n,l); float mu = max(dot(n,v),0.0);
  float gun = smoothstep(-0.08, 0.25, mu0);
  float kenar = pow(max(mu,0.0), 0.6);
  vec3 c = texture2D(doku, vec2(fract(vUv.x + kayma), vUv.y)).rgb;
  c = pow(c, vec3(2.2));
  vec3 s = c * gun * kenar * pozlama * max(mu0, 0.0) * 1.6 + c * 0.01;
  float pus = pow(1.0 - mu, 4.0) * gun;
  s += vec3(0.85, 0.75, 0.6) * pus * 0.25;
  s += vec3(1.0, 0.45, 0.15) * isima * pow(1.0 - mu, 2.0);
  s = s/(1.0+s);
  gl_FragColor = vec4(pow(s, vec3(1.0/2.2)), 1.0);
}`;

export const Jupiter: React.FC<{
  konum?: [number, number, number];
  gunesYon: [number, number, number];
  yaricap?: number;
  kayma?: number;
  pozlama?: number;
  egim?: number;
  isima?: number;
}> = ({ konum = [0, 0, 0], gunesYon, yaricap = 1, kayma = 0, pozlama = 2.4, egim = 0.05, isima = 0 }) => {
  const doku = dokuAl(JUPITER_DOKU);
  const u = useMemo(
    () => ({ doku: { value: null as THREE.Texture | null }, gunesYon: { value: new THREE.Vector3() }, pozlama: { value: pozlama }, kayma: { value: 0 }, isima: { value: 0 } }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [],
  );
  u.doku.value = doku;
  u.gunesYon.value.set(...gunesYon).normalize();
  u.pozlama.value = pozlama;
  u.kayma.value = kayma;
  u.isima.value = isima;
  if (!doku) return null;
  return (
    <mesh position={konum} rotation={[egim, 0, 0]} scale={[yaricap, yaricap * 0.935, yaricap]}>
      <sphereGeometry args={[1, 128, 128]} />
      <shaderMaterial vertexShader={vert} fragmentShader={frag} uniforms={u} />
    </mesh>
  );
};
