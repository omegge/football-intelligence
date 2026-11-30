import { useMemo } from "react";
import * as THREE from "three";
import { dokuAl, DUNYA_DOKU } from "./dokular";

/**
 * Fiziksel tabanlı (basitleştirilmiş) Dünya:
 *  - NASA Blue Marble günışığı dokusu, güneş yönüne göre Lambert aydınlatma, yumuşak terminatör + alacakaranlık tonu
 *  - Okyanus parlaması (doku renginden çıkarılan su maskesi)
 *  - Ay gölgesi: her yüzey noktasında Güneş diskinin Ay diski tarafından örtülen kesri (dairesel kesişim alanı)
 *    → tam gölge (umbra) ve yarı gölge (penumbra) gerçek geometriden çıkar. Birimler: 1 = Dünya yarıçapı.
 *  - Atmosfer: ayrı kabukta Fresnel kenar parlaması (eklemeli karışım)
 */
const vert = /* glsl */ `
varying vec3 vN; varying vec3 vP; varying vec2 vUv;
void main(){
  vUv = uv;
  vec4 wp = modelMatrix * vec4(position,1.0);
  vP = wp.xyz;
  vN = normalize(mat3(modelMatrix) * normal);
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;

const frag = /* glsl */ `
uniform sampler2D gunduz;
uniform vec3 gunesYon;   // dünya uzayında, birim
uniform vec3 ayKonum;    // dünya uzayında
uniform float ayR;       // Ay yarıçapı (Dünya yarıçapı birimi)
uniform float gunesAciR; // Güneş açısal yarıçapı (rad)
uniform float pozlama;
uniform float golgeVurgu; // 0..1 yarı gölgeyi görünür kılmak için (görsel)
varying vec3 vN; varying vec3 vP; varying vec2 vUv;

float ortusme(float rs, float rm, float d){
  // iki dairenin (yarıçap rs, rm; merkez uzaklığı d) kesişim alanı / güneş diski alanı
  if (d >= rs + rm) return 0.0;
  if (d <= abs(rm - rs)) return rm >= rs ? 1.0 : (rm*rm)/(rs*rs);
  float a = rs*rs*acos(clamp((d*d + rs*rs - rm*rm)/(2.0*d*rs),-1.0,1.0));
  float b = rm*rm*acos(clamp((d*d + rm*rm - rs*rs)/(2.0*d*rm),-1.0,1.0));
  float c = 0.5*sqrt(max(0.0,(-d+rs+rm)*(d+rs-rm)*(d-rs+rm)*(d+rs+rm)));
  return (a + b - c) / (3.14159265*rs*rs);
}

void main(){
  vec3 n = normalize(vN);
  vec3 v = normalize(cameraPosition - vP);
  vec3 l = normalize(gunesYon);
  float ndl = dot(n, l);
  vec3 renk = texture2D(gunduz, vUv).rgb;
  // doku SRGBColorSpace: donanım örneklemede doğrusala çevirir (ikinci kez çevirme)
  // Ay tutulması (güneş tutulması) gölgesi
  vec3 m = ayKonum - vP; float dm = length(m);
  float aciAy = asin(clamp(ayR / dm, 0.0, 1.0));
  float ayrik = acos(clamp(dot(m/dm, l), -1.0, 1.0));
  float ortu = dot(m, l) > 0.0 ? ortusme(gunesAciR, aciAy, ayrik) : 0.0;
  float isik = smoothstep(-0.12, 0.35, ndl) * (0.35 + 0.65*max(ndl, 0.0));
  isik *= (1.0 - ortu);
  // alacakaranlık tonu
  float alaca = exp(-pow((ndl - 0.02)*16.0, 2.0));
  vec3 alacaRenk = renk * vec3(1.0, 0.55, 0.3) * alaca * 0.6 * (1.0 - ortu) + vec3(0.12,0.05,0.02) * alaca * 0.08;
  // okyanus maskesi ve parlama
  float su = smoothstep(0.02, 0.10, renk.b - max(renk.r, renk.g) * 0.9);
  vec3 h = normalize(l + v);
  float parl = pow(max(dot(n, h), 0.0), 80.0) * su * 0.9 * (1.0 - ortu) * step(0.0, ndl);
  // atmosfer içi pus (kenarlarda maviye kayar)
  float kenar = pow(1.0 - max(dot(n, v), 0.0), 3.0);
  vec3 pus = vec3(0.25, 0.5, 1.0) * kenar * 0.45 * max(isik, 0.0);
  vec3 gece = renk * 0.004 + vec3(0.0004, 0.0008, 0.002);
  // gündüz tarafında atmosferik saçılma (okyanusları maviye çeker, kenara doğru artar)
  vec3 sacilma = vec3(0.005, 0.014, 0.04) * isik * (1.0 + 3.0 * kenar);
  vec3 sonuc = renk * isik * 1.5 + sacilma + gece + alacaRenk + parl * vec3(1.0, 0.95, 0.85) + pus;
  // tam gölge sınırını görsel olarak vurgula (isteğe bağlı, etiketli sahnelerde)
  sonuc *= pozlama;
  // ACES film ton eşleme (Narkowicz yaklaşımı)
  sonuc = clamp((sonuc*(2.51*sonuc+0.03))/(sonuc*(2.43*sonuc+0.59)+0.14), 0.0, 1.0);
  vec3 cikis = pow(sonuc, vec3(1.0/2.2));
  // ÖLÇÜM MODU: tam gölge (Güneş diski tamamen örtülü) macenta boyanır
  if (golgeVurgu > 0.5 && ortu > 0.999) cikis = vec3(1.0, 0.0, 1.0);
  gl_FragColor = vec4(cikis, 1.0);
}`;

const atmVert = vert;
const atmFrag = /* glsl */ `
uniform vec3 gunesYon; uniform float yogunluk;
varying vec3 vN; varying vec3 vP;
void main(){
  vec3 n = normalize(vN); vec3 v = normalize(cameraPosition - vP);
  float f = pow(1.0 - abs(dot(n, v)), 5.0);
  float aydin = clamp(dot(n, normalize(gunesYon)) + 0.25, 0.0, 1.0);
  vec3 c = mix(vec3(0.35, 0.6, 1.0), vec3(1.0, 0.6, 0.35), pow(1.0 - aydin, 6.0) * 0.6);
  gl_FragColor = vec4(c * f * aydin * yogunluk, f * aydin);
}`;

export type DunyaProps = {
  gunesYon: [number, number, number];
  ayKonum: [number, number, number];
  ayR?: number;
  donus?: number; // radyan, kare ile sürülür
  egiklik?: number;
  pozlama?: number;
  atmosfer?: number;
  gunesAciR?: number;
  golgeOlcum?: boolean;
};

export const Dunya: React.FC<DunyaProps> = ({
  gunesYon,
  ayKonum,
  ayR = 1737.4 / 6371,
  donus = 0,
  egiklik = 0.4091,
  pozlama = 1.0,
  atmosfer = 0.9,
  golgeOlcum = false,
  gunesAciR = 0.004652,
}) => {
  const doku = dokuAl(DUNYA_DOKU);
  const uniforms = useMemo(
    () => ({
      gunduz: { value: null as THREE.Texture | null },
      gunesYon: { value: new THREE.Vector3() },
      ayKonum: { value: new THREE.Vector3() },
      ayR: { value: ayR },
      gunesAciR: { value: gunesAciR },
      pozlama: { value: pozlama },
      golgeVurgu: { value: 0 },
    }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [],
  );
  const atmU = useMemo(() => ({ gunesYon: { value: new THREE.Vector3() }, yogunluk: { value: atmosfer } }), [atmosfer]);
  uniforms.gunduz.value = doku;
  uniforms.gunesYon.value.set(...gunesYon).normalize();
  uniforms.ayKonum.value.set(...ayKonum);
  uniforms.ayR.value = ayR;
  uniforms.pozlama.value = pozlama;
  uniforms.gunesAciR.value = gunesAciR;
  uniforms.golgeVurgu.value = golgeOlcum ? 1 : 0;
  atmU.gunesYon.value.set(...gunesYon).normalize();
  if (!doku) return null;
  return (
    <group rotation={[0, 0, egiklik]}>
      <mesh rotation={[0, donus, 0]}>
        <sphereGeometry args={[1, 128, 128]} />
        <shaderMaterial vertexShader={vert} fragmentShader={frag} uniforms={uniforms} />
      </mesh>
      <mesh scale={1.035}>
        <sphereGeometry args={[1, 96, 96]} />
        <shaderMaterial
          vertexShader={atmVert}
          fragmentShader={atmFrag}
          uniforms={atmU}
          transparent
          depthWrite={false}
          blending={THREE.AdditiveBlending}
          side={THREE.FrontSide}
        />
      </mesh>
    </group>
  );
};
