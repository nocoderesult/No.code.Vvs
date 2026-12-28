// 006 „Lasă burgerul”: un afiș care strigă, dezlipit bucată cu bucată până rămâne produsul.
import * as THREE from 'three';
import { C } from '/m/brand.js';
import { AF, afis, LIPITE, lipit, fonturiAfis } from '/f/afis.js';
import { Foaie } from '/f/hartie.js';

const L = 1080,
  H = 1920;
const B = 60 / 105; // o bătaie. Palmele piesei cad pe bătăile fără soț până la 13, basul intră pe 14
const T = {
  semne: 3.5,
  fonturi: 6.9,
  flacari: 10.1,
  mare: 11.5, // se dezlipește afișul întreg
  jos: 14, // rămâne burgerul, intră basul
  prim: 18, // de aproape
  reclama: 22,
  strange: 25.6, // reclama se strânge în cartonaș
  doua: 26, // afișul e trântit lângă ea
  intreb: 26.8,
  cade: 29.05, // și scapă din colț
  oferta: 30,
  impreuna: 34.3,
  run: 37,
  gata: 43.4,
};
const TAIE = [18, 19.5, 21, 22]; // prim-planurile, pe notele basului
const LITERE = [37.5, 37.75, 38]; // R, U, N
const GALBEN = '#ffc52e'; // un singur cuvânt din tot clipul
const c = document.getElementById('c'),
  x = c.getContext('2d');
const lim = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const p01 = (t, a, b) => lim((t - a) / (b - a));
const iesi = (k) => 1 - Math.pow(1 - lim(k), 4);
const neted = (k) => ((k = lim(k)), k * k * (3 - 2 * k));
const brusc = (k) => ((k = lim(k)), k < 0.5 ? 8 * k ** 4 : 1 - 8 * (1 - k) ** 4); // pleacă încet, trece repede, se oprește încet
const intre = (a, b, k) => a + (b - a) * k;

// ---- imaginea: poza, cu fundalul prelungit, mișcată după adâncime și luminată
const gl = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
gl.setSize(L, H, false);
gl.setClearColor(0, 0);
gl.shadowMap.enabled = true;
gl.shadowMap.type = THREE.VSMShadowMap;
const incarca = async (u, srgb) => {
  const t = await new THREE.TextureLoader().loadAsync(u);
  t.anisotropy = 16;
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  return t;
};
const M = await (await fetch('/l6/masuri.json')).json();
const [tSc, tAd] = await Promise.all([incarca('/l6/scena.jpg'), incarca('/l6/adancime.png')]);
const S0 = 880 / (M.cutie[2] - M.cutie[0]); // la încadrarea de bază burgerul are 880 de pixeli
const BAZA = { x: (M.cutie[0] + M.cutie[2]) / 2, y: M.cutie[1] + (960 - 900) / S0, z: S0 };
const U = {
  T: { value: tSc },
  D: { value: tAd },
  S: { value: new THREE.Vector2(...M.scena) },
  cam: { value: new THREE.Vector3(BAZA.x, BAZA.y, BAZA.z) },
  par: { value: new THREE.Vector2() },
  lum: { value: 1 }, // cât de aprinsă e lumina pe burger
  banda: { value: 9 }, // unde e fâșia de lumină care trece peste el
  perete: { value: 1 },
  sem: { value: 0 },
  zid: { value: 0 }, // lampa de pe perete, cât stă afișul lipit
  abur: { value: 0 }, // burgerul e cald: un abur subțire, doar pe fundalul din spatele lui
  tp: { value: 0 },
  chifla: { value: new THREE.Vector3((M.cutie[0] + M.cutie[2]) / 2, M.cutie[1], M.cutie[2] - M.cutie[0]) },
};
const ecran = new THREE.Mesh(
  new THREE.PlaneGeometry(2, 2),
  new THREE.ShaderMaterial({
    uniforms: U,
    depthTest: false,
    depthWrite: false,
    vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `
      precision highp float; varying vec2 v;
      uniform sampler2D T, D; uniform vec2 S, par; uniform vec3 cam; uniform vec3 chifla; uniform float lum, banda, perete, sem, zid, abur, tp;
      float zg(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
      float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(zg(i),zg(i+vec2(1.,0.)),f.x), mix(zg(i+vec2(0.,1.)),zg(i+vec2(1.,1.)),f.x), f.y); }
      float fb(vec2 p){ float a=.5, s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p+3.1; a*=.5; } return s; }
      void main(){
        vec2 f = vec2(v.x*1080., (1.-v.y)*1920.);
        vec2 p = cam.xy + (f - vec2(540.,960.))/cam.z, q = p;
        for(int i=0;i<5;i++) q = p + par*(texture2D(D, vec2(q.x, S.y-q.y)/S).r - .55);
        vec3 c = pow(texture2D(T, vec2(q.x, S.y-q.y)/S).rgb, vec3(2.2));
        float l = dot(c, vec3(.2126,.7152,.0722));
        float d = (f.x + (f.y-1100.)*.35)/1080. - banda;            // fâșia, puțin înclinată
        float b = exp(-d*d*16.);
        c *= mix(.055, 1., lum) + b*(1.-lum)*.9;                       // înainte să se aprindă, doar fâșia arată burgerul
        c += (1.-c)*c*b*lum*smoothstep(.1,.6,l)*1.15;                   // apoi lucirile pozei prind lumină când trece fâșia, fără să ardă
        if(abur > .001){
          vec2 a = (q - chifla.xy)/chifla.z; a.y = -a.y;                 // în lățimi de burger, zero pe creasta chiflei
          vec2 s = vec2(a.x*3.4, a.y*1.7 - tp*.62);
          float w = fb(s + vec2(0., -tp*.25)), e = fb(s*1.25 + 2.1*vec2(w, fb(s + 5.2)) - .4);
          float m = exp(-a.x*a.x/(.05 + .16*max(a.y,0.))) * smoothstep(-.22, .06, a.y) * (1. - smoothstep(.16, .62, a.y));
          m *= 1. - smoothstep(.2, .45, texture2D(D, vec2(q.x, S.y-q.y)/S).r);
          c += vec3(.8,.86,.95) * pow(smoothstep(.42, .95, e), 1.4) * m * abur * (.35 + .65*lum + b);
        }
        // marginile cad în negru, sus e loc curat pentru text
        float sus = smoothstep(760., 120., f.y), jos = smoothstep(1420., 1920., f.y);
        vec2 r = (f - vec2(540.,1060.))/vec2(900.,1240.);
        c *= 1. - .62*sus - .72*jos - .25*smoothstep(.55,1.25,length(r));
        c *= perete;
        c += zid*vec3(.0135,.0155,.0195)*exp(-dot((f-vec2(500.,900.))/vec2(760.,900.),(f-vec2(500.,900.))/vec2(760.,900.)))*(.9+.2*zg(floor(q*.35)));
        vec3 o = pow(max(c,0.), vec3(1./2.2));
        o = max(o, vec3(5.,6.,8.)/255.*.9);
        o += (zg(gl_FragCoord.xy + sem*17.31) - .5)*2.2/255.;           // grăunte fin: fără dungi în negru
        gl_FragColor = vec4(o, 1.);
      }`,
  }),
);
const s1 = new THREE.Scene();
s1.add(ecran);
const plat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

// ---- hârtia
const s2 = new THREE.Scene(),
  DEP = 3400,
  cam = new THREE.PerspectiveCamera((2 * Math.atan(960 / DEP) * 180) / Math.PI, L / H, 200, DEP + 60);
cam.position.z = DEP;
const pm = new THREE.PMREMGenerator(gl);
{
  // studioul din jur: întuneric și două lămpi mari, în părți. Ce e drept rămâne curat, doar îndoitura prinde luciu
  const e = new THREE.Scene(),
    lampa = (px, py, pz, w, h, i) => {
      const m = new THREE.Mesh(
        new THREE.PlaneGeometry(w, h),
        new THREE.MeshBasicMaterial({ color: new THREE.Color(i, i * 0.97, i * 0.92), side: THREE.DoubleSide }),
      );
      m.position.set(px, py, pz);
      m.lookAt(0, 0, 0);
      e.add(m);
    };
  e.add(new THREE.Mesh(new THREE.SphereGeometry(20), new THREE.MeshBasicMaterial({ color: '#07080a', side: THREE.BackSide })));
  lampa(-7, 6.5, 3.2, 9, 5, 7);
  lampa(8, -2, 4, 2.2, 9, 3.4);
  s2.environment = pm.fromScene(e, 0.02).texture;
}
s2.environmentIntensity = 0.9;
s2.add(new THREE.AmbientLight('#eef2ff', 0.62));
const cheie = new THREE.DirectionalLight('#fff4e4', 2.75);
cheie.position.set(-760, 1150, 1500);
cheie.castShadow = true;
Object.assign(cheie.shadow.camera, { left: -900, right: 900, top: 1250, bottom: -1250, near: 100, far: 4200 });
cheie.shadow.mapSize.set(1024, 1400);
cheie.shadow.radius = 7;
cheie.shadow.blurSamples = 14;
cheie.shadow.bias = -0.0006;
s2.add(cheie, cheie.target);
const perete = new THREE.Mesh(new THREE.PlaneGeometry(1600, 2600), new THREE.ShadowMaterial({ opacity: 0.62 }));
perete.position.z = -1;
perete.receiveShadow = true;
s2.add(perete);

await Promise.all(
  [...fonturiAfis, ['600 122px Geist', 'Lasă burgerul ĂÎȘȚâșț'], ['500 40px Geist', 'Lasă ĂÎȘȚâșț']].map(([f, s]) => document.fonts.load(f, s)),
);
const poza = new Image();
poza.src = '/l6/taiat.webp';
await poza.decode();
const inCadru = (a, b) => [540 + (a - BAZA.x) * S0, 960 + (b - BAZA.y) * S0];
const [ax, ay] = inCadru(M.taiat[0], M.taiat[1]),
  [zx, zy] = inCadru(M.taiat[2], M.taiat[3]);
const foi = {
  afis: new Foaie(gl, afis(poza, { cy: 1220 - AF.y, burger: [ax - AF.x, ay - AF.y, zx - ax, zy - ay] }), {
    w: AF.w,
    h: AF.h,
    x: AF.x + AF.w / 2,
    y: AF.y + AF.h / 2,
    colt: [1, -1],
    seg: 150,
    lucios: false,
    urma: 0.02,
    R: 150,
  }),
};
['flacari', 'titlu', 'azi', 'stea', 'slogan', 'nou', 'comenzi'].forEach((k, i) => {
  const l = LIPITE[k];
  foi[k] = new Foaie(gl, lipit(k), {
    w: l.m[0],
    h: l.m[1],
    x: l.loc[0],
    y: l.loc[1],
    rot: l.rot,
    colt: l.colt,
    z: 6 + i * 2.4,
    R: 46 + Math.min(...l.m) * 0.08,
  });
});
Object.values(foi).forEach((f) => s2.add(f.o));
// când pleacă fiecare: bătaia de pornire și cât ține dezlipirea, tot în bătăi; se desprind pe bătaie
const PLEACA = {
  stea: [4, 1],
  azi: [5.05, 0.95],
  nou: [6, 1],
  titlu: [7, 1],
  slogan: [7.6, 0.9],
  comenzi: [8.2, 0.8],
  flacari: [10.2, 0.8],
  afis: [T.mare, 2.45],
};
const VINE = { stea: 0.05 / B, azi: 1, nou: 2 }; // sunt trântite chiar sub ochii tăi: steaua în primele cadre, celelalte pe bătaie
const apropie = (b) => 1 + 0.0026 * b; // aparatul se apropie încet; afișul și poza de sub el cresc la fel, ca burgerul să rămână pe loc

// ---- textul: o singură literă, două grosimi, la stânga, pe aceeași margine
const MARG = 84,
  MARE = 122,
  RAND = 1.03;
function rand(s, px, y, m, { gr = 600, col = C.hartie, sp = -0.045, k = 1, a = 1, dy = 0 } = {}) {
  if (k <= 0 || a <= 0) return;
  x.save();
  x.beginPath();
  x.rect(0, y - m * 1.04, L, m * 1.4);
  x.clip();
  x.globalAlpha *= a;
  x.font = `${gr} ${m}px Geist`;
  x.letterSpacing = sp * m + 'px';
  x.textAlign = 'left';
  x.fillStyle = col;
  x.fillText(s, px, y + (1 - iesi(k)) * m * 1.15 + dy);
  x.restore();
}
function titlu(t, linii, de, pana, { y = 440, m = MARE, col, gr } = {}) {
  if (t < de || t >= pana + 0.16) return;
  const a = 1 - p01(t, pana, pana + 0.16);
  linii.forEach((s, i) => rand(s, MARG, y + i * m * RAND, m, { k: p01(t, de + i * 0.07, de + i * 0.07 + 0.6), a, dy: -22 * (1 - a), col, gr }));
}

// ---- unde e camera la fiecare moment
function camera(t) {
  const b = t / B;
  if (b < T.prim) {
    const k = neted(p01(b, T.mare, T.prim + 1));
    return { x: BAZA.x, y: BAZA.y + 70 * k, z: BAZA.z * apropie(Math.max(b, T.mare)), px: intre(30, -30, k), py: 0 };
  }
  if (b < T.reclama) {
    const P = [
      [1470, 4560, 1.0, 120, 26],
      [2540, 5120, 1.12, -110, 34],
      [2960, 4640, 0.94, 90, -30],
    ];
    const n = TAIE.findIndex((q, i) => b < TAIE[i + 1]),
      k = p01(b, TAIE[n], TAIE[n + 1]),
      [cx, cy, z, vx, vy] = P[n];
    return { x: cx + vx * (k - 0.5), y: cy + vy * (k - 0.5), z: z * (1 + 0.035 * k), px: vx * (k - 0.5), py: vy * 0.5 * (k - 0.5) };
  }
  const k = p01(b, T.reclama, T.doua + 1);
  return { x: BAZA.x, y: BAZA.y + 70 / S0, z: BAZA.z * intre(1.0, 1.04, k), px: intre(-24, 24, k), py: 0 };
}

const oferta = (b) => {
  const u = p01(b, T.oferta, T.gata);
  return { x: BAZA.x, y: BAZA.y - 1230 + 90 * u, z: BAZA.z * 1.14, px: intre(-20, 20, u), py: 0 };
};

const ABUR = +(new URLSearchParams(location.search).get('abur') ?? 0.17);
const picteaza = () => x.drawImage(gl.domElement, 0, 0);
const fundal = document.createElement('canvas'); // cât camera stă pe loc, fundalul se desenează o singură dată pe cadru
fundal.width = L;
fundal.height = H;
let tinut = '';
function imagine(q, { lum = 1, banda = 9, per = 1, zid = 0, t = 0, abur = 0 } = {}) {
  const k = abur ? '' : JSON.stringify([q, lum, banda, per, zid, Math.round(t * 30)]);
  if (k && k === tinut) return x.drawImage(fundal, 0, 0);
  U.abur.value = abur * ABUR;
  U.tp.value = t;
  U.cam.value.set(q.x, q.y, q.z);
  U.par.value.set(q.px || 0, q.py || 0);
  U.sem.value = Math.round(t * 30) % 97;
  U.lum.value = lum;
  U.banda.value = banda;
  U.perete.value = per;
  U.zid.value = zid;
  gl.clear();
  gl.render(s1, plat);
  picteaza();
  if (k) fundal.getContext('2d').drawImage(gl.domElement, 0, 0);
  tinut = k;
}
function hartii(b, t, repaus = false) {
  let tremur = 0;
  for (const [k, f] of Object.entries(foi)) {
    const [d, n] = PLEACA[k],
      v = (b - d) / n,
      sosit = t - (VINE[k] ?? -9) * B,
      aer = repaus ? 0 : lim(-sosit / 0.12);
    // câteva colțuri stau puțin ridicate din prima clipă: se vede că se pot dezlipi. Al afișului, abia când nu mai e nimic peste el
    const colt = ({ stea: 0.075, titlu: 0.035, afis: 0.06 * p01(b, T.flacari + 0.7, T.mare) }[k] || 0) * (1 + 0.16 * Math.sin(t * 2.1 + d));
    const bate = sosit > 0 && sosit < 0.6 && !repaus ? 0.09 * Math.exp(-sosit * 8) * (0.5 + 0.5 * Math.cos(sosit * 55)) : 0;
    if (sosit > 0 && sosit < 0.4 && !repaus) tremur += 6 * Math.exp(-sosit * 15) * Math.cos(sosit * 80);
    f.pune(Math.max(colt, bate, Math.pow(lim(v), 1.7)), { aer, fuga: v > 1 ? ((v - 1) * n * B) / 0.42 : 0, ung: k === 'afis' ? 2.85 : 2.6 });
  }
  cam.zoom = repaus ? 1 : apropie(b);
  cam.updateProjectionMatrix();
  gl.clear();
  gl.render(s2, cam);
  x.drawImage(gl.domElement, tremur * 0.4, tremur);
}

// ---- semnul S&T: aurul lui e singurul aur din clip
const semn = new Image();
semn.src = '/m/monograma.svg';
await semn.decode();
function sigla(px, y, h, a = 1, luciu = -1) {
  if (a <= 0) return;
  const w = (h * 1542) / 1090;
  x.save();
  x.globalAlpha = a;
  if (luciu < 0) x.drawImage(semn, px, y, w, h);
  else {
    const o = (sigla.o ||= document.createElement('canvas'));
    o.width = Math.ceil(w);
    o.height = Math.ceil(h);
    const k = o.getContext('2d');
    k.drawImage(semn, 0, 0, w, h);
    k.globalCompositeOperation = 'source-atop';
    const m = intre(-0.4, 1.4, luciu) * w,
      g = k.createLinearGradient(m - w * 0.22, 0, m + w * 0.22, h * 0.35);
    g.addColorStop(0, 'rgba(255,250,235,0)');
    g.addColorStop(0.5, 'rgba(255,250,235,.95)');
    g.addColorStop(1, 'rgba(255,250,235,0)');
    k.fillStyle = g;
    k.fillRect(0, 0, w, h);
    x.drawImage(o, px, y);
  }
  x.restore();
}

// ---- cele două reclame, una lângă alta: aceeași poză, aceeași mărime
const CARD = { w: 440, h: 513, x: MARG + 440 + 32, y: 690, sus: 270 };
const cadruIntreg = document.createElement('canvas');
cadruIntreg.width = L;
cadruIntreg.height = H;
let stanga; // afișul întreg, cu tot ce avea lipit pe el
// reclama nouă, de la tot ecranul (k = 1) la cartonașul din dreapta (k = 0); nu se întinde, doar se decupează
function fereastra(k, creste = 0) {
  const w = intre(CARD.w, L, k) * (1 + creste),
    h = intre(CARD.h, H, k) * (1 + creste),
    px = intre(CARD.x, 0, k), // crește doar spre dreapta: între ele rămâne loc
    py = intre(CARD.y + CARD.h / 2, H / 2, k) - h / 2;
  x.save();
  if (k < 1) {
    // lumina ei cade pe perete, ca de la o vitrină
    const g = x.createRadialGradient(px + w / 2, py + h * 0.55, w * 0.3, px + w / 2, py + h * 0.55, w * 1.35);
    g.addColorStop(0, `rgba(205,217,235,${0.17 * (1 - k)})`);
    g.addColorStop(1, 'rgba(205,217,235,0)');
    x.fillStyle = g;
    x.fillRect(0, 0, L, H);
    x.fillStyle = C.noapte;
    x.shadowColor = `rgba(0,0,0,${0.75 * (1 - k)})`;
    x.shadowBlur = 46;
    x.shadowOffsetY = 20;
    x.fillRect(px, py, w, h);
    x.shadowColor = 'transparent';
  }
  x.imageSmoothingQuality = 'high';
  x.drawImage(cadruIntreg, 0, CARD.sus * (1 - k), L, (h * L) / w, px, py, w, h);
  if (k < 1) {
    x.strokeStyle = `rgba(238,240,242,${0.2 * (1 - k)})`;
    x.lineWidth = 1.5;
    x.strokeRect(px + 0.75, py + 0.75, w - 1.5, h - 1.5);
  }
  x.restore();
}
// afișul mic: vine din aer pe perete, puțin strâmb, tremură din ce în ce mai tare, apoi scapă dintr-un colț și cade
function afisMic(vine, sta, cade) {
  if (vine <= 0) return;
  const s = (CARD.w / AF.w) * (1 + 0.55 * (1 - vine)),
    atarna = Math.min(cade, 0.24) / 0.24,
    pica = Math.max(0, cade - 0.2),
    leagana = vine < 1 ? 0 : 1.5 * Math.exp(-sta * 5) * Math.cos(sta * 26) + (cade > 0 ? 0 : 0.55 * Math.pow(sta / 1.75, 2) * Math.sin(sta * 15));
  x.save();
  x.globalAlpha = lim(vine * 4);
  x.translate(MARG + 20, CARD.y + 16 + 2600 * pica * pica); // colțul din stânga sus: ultimul care ține
  x.rotate(((-1.6 + (1 - vine) * 9 + leagana + 15 * atarna * atarna + 60 * pica) * Math.PI) / 180);
  x.scale(s, s);
  x.imageSmoothingQuality = 'high';
  x.shadowColor = 'rgba(0,0,0,.7)';
  x.shadowBlur = 34 + 60 * lim(cade * 3);
  x.shadowOffsetX = 4 + 30 * lim(cade * 3);
  x.shadowOffsetY = 16 + 30 * lim(cade * 3);
  x.drawImage(stanga, -(AF.x + 20 / s), -(AF.y + 16 / s));
  x.restore();
}
const linie = (y, k, a = 0.26) => {
  if (k <= 0) return;
  x.save();
  x.globalAlpha = a;
  x.fillStyle = C.hartie;
  x.fillRect(MARG, y, (L - 2 * MARG) * iesi(k), 2);
  x.restore();
};

// câmpul de mesaj: poza lângă un rând scris pe loc
const MESAJ = 'Fă-mi o reclamă din poza asta';
function mesaj(t, vine, scrie, apasa, a) {
  const e = iesi(p01(t, vine, vine + 0.5));
  if (e <= 0 || a <= 0) return;
  const y = 772 + (1 - e) * 40,
    h = 112,
    w = L - 2 * MARG;
  x.save();
  x.globalAlpha = a * e;
  x.beginPath();
  x.roundRect(MARG + 1, y, w - 2, h, 28);
  x.fillStyle = 'rgba(238,240,242,.07)';
  x.fill();
  x.lineWidth = 2;
  x.strokeStyle = 'rgba(238,240,242,.3)';
  x.stroke();
  x.save();
  x.beginPath();
  x.roundRect(MARG + 16, y + 16, 80, 80, 16);
  x.clip();
  x.imageSmoothingQuality = 'high';
  x.drawImage(tSc.image, 420, 3260, 3560, 3560 * 0.86, MARG + 10, y + 16, 93, 80);
  x.restore();
  const n = Math.floor(lim((t - scrie) / (apasa - 0.2 - scrie)) * MESAJ.length),
    s = MESAJ.slice(0, n);
  x.font = '500 43px Geist';
  x.letterSpacing = '-0.7px';
  x.fillStyle = C.hartie;
  x.fillText(s, MARG + 120, y + 71);
  if (t < apasa) x.fillRect(MARG + 124 + x.measureText(s).width, y + 34, 3, 46);
  // butonul: se aprinde când mesajul e gata și se strânge când e apăsat
  const plin = n >= MESAJ.length,
    ap = Math.max(0, 1 - Math.abs(t - apasa) / 0.13),
    bx = MARG + w - 56,
    by = y + 56,
    q = 38 * (1 - 0.14 * ap);
  x.beginPath();
  x.arc(bx, by, q, 0, 7);
  x.fillStyle = plin ? C.hartie : 'rgba(238,240,242,.16)';
  x.fill();
  x.strokeStyle = plin ? C.noapte : 'rgba(238,240,242,.55)';
  x.lineWidth = 5;
  x.lineCap = x.lineJoin = 'round';
  x.beginPath();
  x.moveTo(bx, by + 15);
  x.lineTo(bx, by - 15);
  x.moveTo(bx - 13, by - 3);
  x.lineTo(bx, by - 16);
  x.lineTo(bx + 13, by - 3);
  x.stroke();
  x.restore();
}

function reclama(t, a = 1) {
  // reclama nouă: poza, o propoziție și unde suni. Același telefon ca pe afiș
  const de = (T.reclama + 0.1) * B;
  imagine(camera(t), {
    t,
    abur: 1,
    banda: t / B < T.doua ? intre(-0.6, 1.8, p01(t / B, T.reclama + 0.5, T.reclama + 3.4)) : intre(-0.6, 1.8, p01(t / B, T.intreb, T.cade)),
  });
  x.globalAlpha = a;
  titlu(t, ['Se mănâncă', 'cu două mâini.'], de, 99);
  rand('Comenzi: 07XX XXX XXX', MARG, 664, 44, { k: p01(t, de + 0.3, de + 0.9), gr: 500, col: C.text, sp: -0.02 });
  x.globalAlpha = 1;
}

function cadru(t) {
  const b = t / B,
    s = (k) => k * B;
  x.setTransform(1, 0, 0, 1, 0, 0);
  x.globalAlpha = 1;
  if (b < T.prim) {
    // 1. afișul care strigă și dezlipirea
    imagine(camera(t), {
      t,
      zid: 1 - neted(p01(b, T.mare, T.jos - 0.3)),
      lum: intre(0.26, 1, iesi(p01(b, T.jos - 0.05, T.jos + 0.8))),
      banda: intre(-0.6, 1.7, p01(b, T.jos - 0.3, T.jos + 3)),
      abur: p01(b, T.jos - 0.2, T.jos + 1.5),
    });
    // textul stă pe perete: hârtia trece peste el
    titlu(t, ['De ce pare ieftin', 'un burger bun?'], -9, s(T.semne) - 0.12);
    titlu(t, ['Scoate semnele', 'de exclamare.'], s(T.semne), s(T.fonturi) - 0.12);
    titlu(t, ['Scoate cele', 'cinci fonturi.'], s(T.fonturi), s(T.flacari) - 0.12);
    titlu(t, ['Scoate flăcările.'], s(T.flacari), s(T.mare + 0.6));
    titlu(t, ['Lasă burgerul.'], s(T.jos - 0.35), s(T.prim) + 1);
    sigla(MARG, 246, 44, 0.92);
    if (b < T.jos + 1.2) hartii(b, t);
  } else if (b < T.reclama) {
    // 2. de aproape: aceeași poză, câte o bucată pe fiecare lovitură
    const n = TAIE.findIndex((q, i) => b < TAIE[i + 1]);
    imagine(camera(t), { t, banda: intre(-0.35, 1.35, p01(b, TAIE[n], TAIE[n + 1])) });
  } else if (b < T.strange - 0.45) {
    reclama(t);
  } else if (b < T.oferta + 0.45) {
    // 3. reclama se strânge într-un cartonaș, afișul e trântit lângă ea; după întrebare cade singur, iar reclama umple iar ecranul
    const mic = brusc(p01(b, T.strange - 0.45, T.strange + 0.45)),
      mare = brusc(p01(b, T.oferta - 0.45, T.oferta + 0.45));
    if (mare > 0) {
      const q = camera(t),
        o = oferta(b);
      imagine(Object.fromEntries(['x', 'y', 'z', 'px', 'py'].map((k) => [k, intre(q[k], o[k], mare)])), {
        t,
        abur: 1 - mare,
        lum: intre(1, 0.15, neted(p01(b, T.oferta - 0.2, T.oferta + 0.45))),
      });
      x.globalAlpha = 1 - p01(b, T.oferta - 0.4, T.oferta - 0.12);
      titlu(t, ['Se mănâncă', 'cu două mâini.'], 0, 99);
      rand('Comenzi: 07XX XXX XXX', MARG, 664, 44, { gr: 500, col: C.text, sp: -0.02 });
      x.globalAlpha = 1;
    } else reclama(t);
    cadruIntreg.getContext('2d').drawImage(c, 0, 0);
    imagine(BAZA, { t, per: 0, zid: 1.5 }); // peretele pe care a stat și afișul mare
    titlu(t, ['Aceeași poză.'], 0, 99);
    titlu(t, ['Altă reclamă.'], s(T.doua - 0.1), 99, { y: 440 + MARE * RAND });
    rand('De la care ai comanda?', MARG, 1322, 64, { k: p01(t, s(T.intreb), s(T.intreb) + 0.6), gr: 500, sp: -0.03 });
    afisMic(p01(t, s(T.doua) - 0.12, s(T.doua)), Math.max(0, t - s(T.doua)), Math.max(0, t - s(T.cade)));
    fereastra(mare > 0 ? mare : 1 - mic, 0.05 * neted(p01(b, T.doua, T.cade + 0.4)) * (1 - mare));
    if (mare > 0) titlu(t, ['Vrei și tu una?'], s(T.oferta + 0.1), 99);
  } else {
    // 4. oferta: scrii un mesaj, apeși, iar burgerul se luminează. Apoi ce ai de făcut
    const apas = 34,
      g = s(T.run) - 0.12,
      a = 1 - p01(t, g, g + 0.16);
    const lum = intre(0.15, 1, iesi(p01(b, apas, apas + 1.4))) * intre(1, 0.3, neted(p01(b, T.run - 0.2, T.run + 0.8)));
    imagine(oferta(b), {
      t,
      lum,
      abur: 0.45 * p01(b, apas, apas + 2),
      banda: b < T.run ? intre(-0.5, 1.7, p01(b, apas, apas + 2.6)) : intre(-0.5, 1.7, p01(b, 39.6, 42.6)),
    });
    if (a > 0) {
      const v = (de) => p01(t, s(de), s(de) + 0.6);
      titlu(t, ['Vrei și tu una?'], s(T.oferta + 0.1), g);
      linie(532, v(31), 0.26 * a);
      rand('O faci tu,', MARG, 634, 84, { k: v(31), a });
      rand('cu skillul nostru.', MARG, 722, 84, { k: v(31.12), a });
      mesaj(t, s(31.6), s(32), s(apas), a);
      linie(934, v(T.impreuna), 0.26 * a);
      rand('Sau o facem împreună.', MARG, 1036, 84, { k: v(T.impreuna), a });
    }
    if (b >= T.run) {
      rand('Comentează', MARG, 440, MARE, { k: p01(t, s(T.run), s(T.run) + 0.5) });
      x.save();
      x.font = '700 360px Geist';
      x.letterSpacing = '-18px';
      x.fillStyle = GALBEN;
      [...'RUN'].forEach((l, i) => b >= LITERE[i] && x.fillText(l, MARG - 22 + x.measureText('RUN'.slice(0, i)).width, 762));
      x.restore();
      rand('și îți trimit ce și cum.', MARG, 872, 62, { k: p01(t, s(39), s(39) + 0.6), gr: 500, col: '#d5dae1', sp: -0.03 });
      sigla(MARG, 1010, 118, neted(p01(t, s(40), s(40) + 0.6)), p01(t, s(41.5), s(41.5) + 1));
      rand('S&T Advertising', MARG + 196, 1085, 42, { k: p01(t, s(40.2), s(40.2) + 0.6), gr: 500, sp: -0.02 });
    }
  }
  if (b >= T.reclama && b < T.run) sigla(MARG, 246, 44, 0.92);
}
{
  // afișul întreg, păstrat pentru comparație: doar hârtia, fără perete
  x.clearRect(0, 0, L, H);
  hartii(3, 3 * B, true);
  stanga = document.createElement('canvas');
  stanga.width = L;
  stanga.height = H;
  stanga.getContext('2d').drawImage(c, 0, 0);
}

// ---- ce se mișcă repede e făcut din mai multe clipe, adunate ca lumina într-un aparat (o jumătate de cadru cât stă deschis)
const REPEZI = [
  [0, 0.5, 8],
  [0.7, 1.4, 8],
  [1.7, 2.4, 8],
  [3.45, 11.4, 7],
  [11.4, 13.3, 8],
  [13.3, 14.9, 16],
  [T.strange - 0.45, T.doua + 0.1, 12],
  [T.cade, T.oferta + 0.45, 12],
  ...[T.reclama + 0.06, T.doua + 0.1, T.intreb, T.oferta + 0.45, 31, 31.6, T.impreuna, T.run, 39, 40].map((q) => [q, q + 0.45, 5]),
];
const lin = Float32Array.from({ length: 256 }, (_, i) => Math.pow(i / 255, 2.2)),
  inapoi = Uint8ClampedArray.from({ length: 8193 }, (_, i) => Math.round(255 * Math.pow(i / 8192, 1 / 2.2)));
const PROBA = new URLSearchParams(location.search).has('proba'); // fără clipe adunate, ca să iasă repede
window.seek = (t, n = PROBA ? 1 : REPEZI.find(([a, z]) => t / B >= a && t / B < z)?.[2] || 1) => {
  if (n < 2) return cadru(t);
  const S = new Float32Array(L * H * 4);
  let d;
  for (let i = 0; i < n; i++) {
    cadru(t + ((i + 0.5) / n - 0.5) / 60);
    d = x.getImageData(0, 0, L, H);
    const q = d.data;
    for (let j = 0; j < q.length; j += 4) {
      S[j] += lin[q[j]];
      S[j + 1] += lin[q[j + 1]];
      S[j + 2] += lin[q[j + 2]];
    }
  }
  const q = d.data,
    m = 8192 / n;
  for (let j = 0; j < q.length; j += 4) {
    q[j] = inapoi[(S[j] * m + 0.5) | 0];
    q[j + 1] = inapoi[(S[j + 1] * m + 0.5) | 0];
    q[j + 2] = inapoi[(S[j + 2] * m + 0.5) | 0];
  }
  x.putImageData(d, 0, 0);
};
cadru(0);
window.gata = T.gata * B;
