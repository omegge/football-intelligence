import { useMemo } from "react";
import * as THREE from "three";
import { dokuAl, AY_DOKU } from "./dokular";

// Ay: NASA LROC renk dokusu (SVS CGI Moon Kit), Lommel–Seeliger benzeri regolit aydınlatması (dolunayda kenar kararması az).
const vert = /* glsl */ `
varying vec3 vN; varying vec3 vP; varying vec2 vUv;
void main(){ vUv = uv; vec4 wp = modelMatrix*vec4(position,1.0); vP = wp.xyz; vN = normalize(mat3(modelMatrix)*normal);
  gl_Position = projectionMatrix*viewMatrix*wp; }`;
const frag = /* glsl */ `
uniform sampler2D doku; uniform vec3 gunesYon; uniform float pozlama; uniform vec3 renkCarp;
varying vec3 vN; varying vec3 vP; varying vec2 vUv;
void main(){
  vec3 n = normalize(vN); vec3 v = normalize(cameraPosition - vP); vec3 l = normalize(gunesYon);
  float mu0 = max(dot(n,l),0.0); float mu = max(dot(n,v),0.0);
  float ls = mu0 / (mu0 + mu + 1e-4) * 2.0;            // Lommel–Seeliger
  vec3 c = texture2D(doku, vUv).rgb * renkCarp;
  vec3 s = c * ls * pozlama + c * 0.003;
  s = s/(1.0+s);
  gl_FragColor = vec4(pow(s, vec3(1.0/2.2)), 1.0);
}`;

export const Ay: React.FC<{
  konum: [number, number, number];
  gunesYon: [number, number, number];
  yaricap?: number;
  donus?: number;
  pozlama?: number;
  renkCarp?: [number, number, number];
}> = ({ konum, gunesYon, yaricap = 1737.4 / 6371, donus = 0, pozlama = 2.2, renkCarp = [1, 1, 1] }) => {
  const doku = dokuAl(AY_DOKU);
  const u = useMemo(
    () => ({ doku: { value: null as THREE.Texture | null }, gunesYon: { value: new THREE.Vector3() }, pozlama: { value: pozlama }, renkCarp: { value: new THREE.Vector3(1, 1, 1) } }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [],
  );
  u.doku.value = doku;
  u.gunesYon.value.set(...gunesYon).normalize();
  u.pozlama.value = pozlama;
  u.renkCarp.value.set(...renkCarp);
  if (!doku) return null;
  return (
    <mesh position={konum} rotation={[0, donus, 0]} scale={yaricap}>
      <sphereGeometry args={[1, 96, 96]} />
      <shaderMaterial vertexShader={vert} fragmentShader={frag} uniforms={u} />
    </mesh>
  );
};
