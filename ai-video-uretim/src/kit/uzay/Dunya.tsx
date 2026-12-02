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

/** Halka optik derinliği: 4 bant + hafif ince halkacık dokusu (CANLANDIRMA; ortalamayı korur). Gölge ve halka aynı işlevi kullanır. */
export const HALKA_GLSL = /* glsl */ `
float halkaTauAt(float r){
  float t = 0.0;
  for (int i = 0; i < 4; i++) { if (r >= halkaIc[i] && r < halkaDis[i]) t = halkaTau[i]; }
  float d = 1.0 + 0.22*sin(r*517.0) * sin(r*131.0 + 1.3);
  return t * d;
}`;

const frag = /* glsl */ `
uniform sampler2D gunduz;
uniform vec3 gunesYon;   // dünya uzayında, birim
uniform vec3 ayKonum;    // dünya uzayında
uniform float ayR;       // Ay yarıçapı (Dünya yarıçapı birimi)
uniform float gunesAciR; // Güneş açısal yarıçapı (rad)
uniform float pozlama;
uniform float golgeVurgu; // 0..1 yarı gölgeyi görünür kılmak için (görsel)
uniform float halkaVar;  // 1: halka gölgesi uygulanır
uniform vec3 halkaN;     // halka (ekvator) düzleminin dünya uzayındaki normali
uniform vec4 halkaIc; uniform vec4 halkaDis; uniform vec4 halkaTau; // 4 bant (R⊕ birimi), normal optik derinlik
varying vec3 vN; varying vec3 vP; varying vec2 vUv;
${HALKA_GLSL}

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
  // Halka gölgesi: yüzey noktasından Güneş'e giden ışının halka düzlemini kestiği yarıçaptaki geçirgenlik
  float halkaT = 1.0;
  if (halkaVar > 0.5) {
    float ln = dot(l, halkaN);
    float tt = -dot(vP, halkaN) / (abs(ln) < 1e-4 ? 1e-4 : ln);
    if (tt > 0.0) { vec3 P = vP + tt * l; halkaT = exp(-halkaTauAt(length(P)) / max(abs(ln), 1e-3)); }
  }
  isik *= halkaT;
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
  /** Halka: bantlar R⊕ biriminde (ekvator düzleminde). Verilirse halka çizilir ve Dünya'ya gölgesi düşer. */
  halka?: { bantlar: { ic: number; dis: number; tau: number }[]; gorunur?: number; renk?: [number, number, number] };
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
  halka,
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
      halkaVar: { value: 0 },
      halkaN: { value: new THREE.Vector3(0, 1, 0) },
      halkaIc: { value: new THREE.Vector4() },
      halkaDis: { value: new THREE.Vector4() },
      halkaTau: { value: new THREE.Vector4() },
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
  const hb = halkaBantVektor(halka?.bantlar);
  uniforms.halkaVar.value = halka ? 1 : 0;
  uniforms.halkaN.value.set(-Math.sin(egiklik), Math.cos(egiklik), 0); // grubun z dönüşüyle eğilen ekvator normali
  uniforms.halkaIc.value.copy(hb.ic); uniforms.halkaDis.value.copy(hb.dis); uniforms.halkaTau.value.copy(hb.tau);
  if (!doku) return null;
  return (
    <group rotation={[0, 0, egiklik]}>
      <mesh rotation={[0, donus, 0]}>
        <sphereGeometry args={[1, 128, 128]} />
        <shaderMaterial vertexShader={vert} fragmentShader={frag} uniforms={uniforms} />
      </mesh>
      {halka && <Halka bantlar={halka.bantlar} gunesYon={gunesYon} gorunur={halka.gorunur ?? 1} renk={halka.renk} pozlama={pozlama} egiklik={egiklik} />}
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

const halkaBantVektor = (b?: { ic: number; dis: number; tau: number }[]) => {
  const ic = new THREE.Vector4(), dis = new THREE.Vector4(), tau = new THREE.Vector4();
  (b ?? []).slice(0, 4).forEach((x, i) => { ic.setComponent(i, x.ic); dis.setComponent(i, x.dis); tau.setComponent(i, x.tau); });
  return { ic, dis, tau };
};

const halkaVert = /* glsl */ `
varying vec3 vP; varying vec2 vL;
void main(){
  vL = position.xy;
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vP = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;

/**
 * Halka parlaklığı: tek saçılma (Chandrasekhar), izotropik faz, tek saçılma albedosu w.
 *  Aydınlık yüz (gözlemci Güneş'le aynı tarafta): I = w/4 · μs/(μs+μv) · (1 − e^{−τ(1/μs+1/μv)})
 *  Karanlık yüz (ışık halkanın içinden geçerek gelir): I = w/4 · μs/(μs−μv) · (e^{−τ/μs} − e^{−τ/μv})
 * Dünya'nın gölgesindeki halka noktaları (silindirik gölge) karanlıktır. Opaklık: 1 − e^{−τ/μv}.
 */
const halkaFrag = /* glsl */ `
uniform vec3 gunesYon; uniform vec3 halkaN; uniform vec4 halkaIc; uniform vec4 halkaDis; uniform vec4 halkaTau;
uniform float gorunur; uniform vec3 renk; uniform float pozlama;
varying vec3 vP; varying vec2 vL;
${HALKA_GLSL}
void main(){
  float r = length(vL);
  float tau = halkaTauAt(r);
  if (tau <= 0.0) discard;
  vec3 l = normalize(gunesYon); vec3 v = normalize(cameraPosition - vP);
  float ms = max(abs(dot(l, halkaN)), 0.02); float mv = max(abs(dot(v, halkaN)), 0.02);
  float w = 0.6;
  float I;
  if (sign(dot(l, halkaN)) == sign(dot(v, halkaN))) I = w/4.0 * ms/(ms+mv) * (1.0 - exp(-tau*(1.0/ms + 1.0/mv)));
  else I = abs(ms - mv) < 1e-3 ? w/4.0 * tau/ms * exp(-tau/ms) : w/4.0 * ms/(ms-mv) * (exp(-tau/ms) - exp(-tau/mv));
  // Dünya'nın gölgesi (Dünya merkezi orijinde, yarıçap 1)
  float pl = dot(vP, l);
  float dik = dot(vP, vP) - pl*pl;
  float golge = pl < 0.0 ? smoothstep(0.97, 1.03, dik) : 1.0;
  I *= golge;
  float alfa = (1.0 - exp(-tau / mv)) * gorunur;
  vec3 c = renk * I * 6.0 * pozlama;
  c = clamp((c*(2.51*c+0.03))/(c*(2.43*c+0.59)+0.14), 0.0, 1.0);
  gl_FragColor = vec4(pow(c, vec3(1.0/2.2)), alfa);
}`;

const Halka: React.FC<{ bantlar: { ic: number; dis: number; tau: number }[]; gunesYon: [number, number, number]; gorunur: number; renk?: [number, number, number]; pozlama: number; egiklik: number }> = ({
  bantlar, gunesYon, gorunur, renk = [0.93, 0.85, 0.72], pozlama, egiklik,
}) => {
  const u = useMemo(() => ({
    gunesYon: { value: new THREE.Vector3() }, halkaN: { value: new THREE.Vector3() },
    halkaIc: { value: new THREE.Vector4() }, halkaDis: { value: new THREE.Vector4() }, halkaTau: { value: new THREE.Vector4() },
    gorunur: { value: 1 }, renk: { value: new THREE.Vector3() }, pozlama: { value: 1 },
  }), []);
  const hb = halkaBantVektor(bantlar);
  u.gunesYon.value.set(...gunesYon).normalize();
  u.halkaIc.value.copy(hb.ic); u.halkaDis.value.copy(hb.dis); u.halkaTau.value.copy(hb.tau);
  u.gorunur.value = gorunur; u.renk.value.set(...renk); u.pozlama.value = pozlama;
  u.halkaN.value.set(-Math.sin(egiklik), Math.cos(egiklik), 0); // yerel +z → grup +y → z ekseninde eğik
  const ic = Math.min(...bantlar.map((b) => b.ic)), dis = Math.max(...bantlar.map((b) => b.dis));
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]}>
      <ringGeometry args={[ic, dis, 720, 24]} />
      <shaderMaterial vertexShader={halkaVert} fragmentShader={halkaFrag} uniforms={u} transparent depthWrite={false} side={THREE.DoubleSide} />
    </mesh>
  );
};
