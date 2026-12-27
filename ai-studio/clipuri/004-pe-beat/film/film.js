// 004 · Pe beat. Fără voce: scrisul roșu întreabă, literele de aur răspund, totul pe loviturile melodiei. window.gata → durata; window.seek(t) → cadrul de la t.
import * as T from 'three';
import { W, H, FPS, C, FONT, cl, mix, pas, io, io3, iese, iese5, intra, arc, zar, rgba, renderer, fonturi, Final, Monograma } from '/m/st.js';
import { semn, imagine } from '/m/scene.js';
import { Asfalt, GRAD, Litere, literele, panza, textura, pune, aur, lovituri, v3 } from '/f/asfalt.js';
import { markerul, Scris, trage } from '/f/marker.js';

const gl = document.getElementById('c'),
  [foaie, x] = panza(W, H),
  [tabla, tb] = panza(W, H);
let r, A, M, D, ov, fin;
const b = (n) => 0.01 + n * 0.38936; // bătaia n din melodie
const KICK = [6, 7, 8, 9, 10, 11, 12, 13].map((n) => [b(n), n === 6 ? 1.6 : 0.8]),
  BAS = [17, 19.5, 22, 25, 27.5, 30, 33, 35.5, 38, 41, 43.5, 46].map((n) => [b(n), 1.15]),
  PALME = [16, 17.5, 20, 21.5, 24, 25.5, 28, 29.5, 32, 33.5, 36, 37.5, 40, 41.5, 44, 45.5].map((n) => [b(n), 0.4]),
  TOT = [...KICK, [b(14), 1.0], ...BAS, ...PALME].sort((p, q) => p[0] - q[0]);
// scenele: unde începe fiecare
const S = { B: b(6), C: b(10), D: b(17), E: b(25), E2: b(30), F: b(33), G: b(38), H: b(46), sf: 20.3 };
const O = {}; // obiectele din lume

// ---- texte: rândul mic e alb, cuvântul mare e aur 3D
class Titlu {
  constructor(mic, mare, t0, t1, { y = 640, lat = 800, max = 250, sus = 66, iute = 15, taie = -1, plus = 0 } = {}) {
    Object.assign(this, { mic: mic.split(' '), t0, t1, y, iute, taie });
    this.L = new Litere(mare, { lat, gros: 0.2, plus });
    if (this.L.em > max) this.L = new Litere(mare, { em: max, gros: 0.2, plus });
    this.L.G.position.set(0, H / 2 - y, 0);
    this.yMic = y - this.L.em * 0.76 - sus * 0.62;
    this.px = sus;
    A.fata.S.add(this.L.G);
    this.lit = this.L.cuv.flatMap((g) => g.children);
  }
  stare(t) {
    const u = t - this.t0,
      G = this.L.G;
    G.visible = u > 0.14 && t < this.t1 && t >= this.taie;
    if (!G.visible) return;
    this.lit.forEach((m, i) => {
      const q = u - 0.16 - i * 0.028;
      m.visible = q > 0;
      m.rotation.x = -1.75 * (1 - arc(q, this.iute, 0.62));
      m.position.z = 160 * (1 - iese5(q / 0.3));
    });
    this.L.mat.envMapIntensity = 0.62 + 0.4 * lovituri(t, TOT, 6);
  }
  scrie(t) {
    const u = t - this.t0;
    if (u < 0 || t >= this.t1 || t < this.taie) return;
    x.save();
    x.font = `700 ${this.px}px ${FONT.text}`;
    x.textBaseline = 'alphabetic';
    x.shadowColor = 'rgba(0,0,0,.75)';
    x.shadowBlur = 22;
    const sp = this.px * 0.27,
      l = this.mic.map((q) => x.measureText(q).width),
      tot = l.reduce((p, q) => p + q, 0) + sp * (l.length - 1);
    let X = W / 2 - tot / 2;
    this.mic.forEach((q, i) => {
      const k = iese5((u - i * 0.07) / 0.32);
      if (k > 0) {
        x.globalAlpha = cl(k * 1.4);
        x.fillStyle = C.hartie;
        x.fillText(q, X, this.yMic + 46 * (1 - k));
      }
      X += l[i] + sp;
    });
    x.restore();
  }
}

// ---- mașina: filmarea se adaugă ca lumină peste noapte, farul devine mult mai luminos decât restul
const FM = { w: 7.0, h: 3.69, z: -2, y: 1.6, x: 0.12 };
const cadruFar = (t) => {
  const f = Math.floor(t * FPS + 1e-3);
  if (t < 2.21) return cl(f - 2, 0, 63);
  if (t < S.B) return Math.round(mix(64, 97, intra(pas(t, 2.21, S.B))));
  if (t < S.G) return Math.min(311, 98 + f - Math.floor(S.B * FPS));
  return Math.min(311, 180 + f - Math.floor(S.G * FPS));
};
const far = (f) => {
  const k = cl((f - 98) / 214);
  return [FM.x + (mix(0.5785, 0.5545, k) - 0.5) * FM.w, FM.y + (0.5 - mix(0.362, 0.392, k)) * FM.h, FM.z];
};
const MSJ = ['Fă-mi o reclamă', 'pentru detailing auto.'];
const FELII = [0, 0.19, 0.4, 0.6, 0.8, 1],
  LAME = [
    [b(20), 2],
    [b(20.5), 4],
    [b(21), 1],
    [b(21.5), 3],
  ],
  FL = { w: 2.0, h: 1.41, d: 3.3, y: 1.0 };
const D2 = b(19.5) - 0.006; // de aici filmarea e un bloc de timp
const LOVESTE = [b(22.5), b(23), b(23.5), b(24)]; // bucățile intră în ecran

const construieste = () => {
  O.gA = new T.Group();
  A.L.add(O.gA);
  O.masina = A.lumina(
    FM.w,
    FM.h,
    `uniform sampler2D tF; uniform float ex,hi,jos; void main(){ vec3 s=texture2D(tF,u).rgb; vec3 c=grad(s)*ex; c*=1.+hi*smoothstep(.80,1.,min(s.r,min(s.g,s.b))*1.15)+hi*.10*smoothstep(.0,.5,s.r-s.b); float a=smoothstep(0.,.10,u.x)*smoothstep(1.,.90,u.x)*smoothstep(1.,.74,u.y)*smoothstep(.02,.15,u.y); a*=mix(1.,smoothstep(.10,.62,u.y)*.85+.15,jos); gl_FragColor=vec4(c*a*al,1.); }`,
    { tF: { value: textura() }, ex: { value: 1 }, hi: { value: 0 }, jos: { value: 0 } },
  );
  O.masina.position.set(FM.x, FM.y, FM.z);
  O.halo = A.lumina(
    12,
    12,
    `uniform float ap,st; void main(){ vec2 d=(u-.5)*12.; float q=length(d),m=smoothstep(6.,2.5,q); float g=atan(d.y,d.x); float ra=pow(vn(vec2(g*5.+3.,t*.25)),2.)*.7+pow(vn(vec2(g*13.+9.,t*.4+4.)),3.)*.6;
      float c=exp(-q*q*34.)*2.2+.014/(q*q*1.6+.03)*exp(-q*.9)+ra*.12/(1.+q*q*1.4)*smoothstep(.05,.5,q); float s=exp(-abs(d.y)*95.)*exp(-abs(d.x)*.75)*.9+exp(-abs(d.y)*26.)*exp(-abs(d.x)*.55)*.05;
      gl_FragColor=vec4((c*vec3(1.,.80,.50)+s*st*vec3(1.,.90,.72))*ap*m*al,1.); }`,
    { ap: { value: 0 }, st: { value: 1 } },
  );
  O.halo2 = O.halo.clone();
  O.halo2.material = O.halo.material.clone();
  O.halo2.u = O.halo2.material.uniforms;
  O.halo2.scale.setScalar(0.45);
  O.gA.add(O.masina, O.halo, O.halo2);
  O.abur = [-2.6, -0.6].map((z, i) => {
    const m = A.lumina(
      16,
      7,
      `uniform float rece,cald,sem; uniform vec2 fp; uniform vec3 cul; void main(){ vec2 p=(u-.5)*vec2(16.,7.); float n=fbm(p*.55+vec2(t*.16+sem,sem*3.-t*.05)),n2=fbm(p*1.5-vec2(t*.22,sem)); float f=smoothstep(.30,.95,n*.8+n2*.45); float j=smoothstep(0.,.22,u.y)*smoothstep(1.,.45,u.y)*smoothstep(0.,.2,u.x)*smoothstep(1.,.8,u.x); float l=length(p-fp); gl_FragColor=vec4((vec3(.50,.58,.70)*rece*.024+cul*cald*.055/(1.+l*l*.55))*f*j*al,1.); }`,
      { rece: { value: 1 }, cald: { value: 0 }, sem: { value: i * 7.3 }, fp: { value: new T.Vector2() }, cul: { value: v3(1, 0.78, 0.48) } },
    );
    m.position.set(0, 3.2, z);
    return m;
  });
  // B: „Nici nu trebuie.”
  const lat = 1.46;
  O.gB = new T.Group();
  O.treb = new Litere('trebuie.', { lat });
  O.nici = new Litere('Nici nu', { em: O.treb.em, mat: O.treb.mat });
  O.treb.G.position.set(0, 0.012, 1.2);
  O.nici.G.position.set(-0.02, 0.012 + O.treb.em * 0.93, 1.2);
  O.gB.add(O.treb.G, O.nici.G);
  // C: mesajul scris din lumină și patru monitoare pe asfalt
  O.gC = new T.Group();
  const [mc, mx] = panza(1080, 260);
  O.mx = mx;
  O.mt = new T.CanvasTexture(mc);
  O.mt.colorSpace = T.NoColorSpace;
  O.msj = A.lumina(
    2.2,
    (2.2 * 260) / 1080,
    'uniform sampler2D tF; uniform float ex; void main(){ vec3 s=texture2D(tF,u).rgb; gl_FragColor=vec4(pow(s,vec3(2.2))*ex*al,1.); }',
    { tF: { value: O.mt }, ex: { value: 1.6 } },
  );
  O.gC.add(O.msj);
  O.mon = [0, 1, 2, 3].map((i) => {
    const e = A.ecran(0.52, 0.924, { gros: 0.05, parinte: O.gC });
    e.position.set((i - 1.5) * 0.59, 0.485, 0.15 - 0.12 * Math.abs(i - 1.5));
    e.rotation.y = -(i - 1.5) * 0.09;
    return e;
  });
  // D1: cadre prin care trece camera
  O.gD = new T.Group();
  O.por = [0, 1, 2].map((i) => {
    const e = A.ecran(2.25, 4, { gros: 0.02, parinte: O.gD });
    e.position.set(0, 2.005, -5.6 * i);
    return e;
  });
  // D2: filmarea ca bloc de timp, tăiată felii
  O.gF = new T.Group();
  const lt = new T.TextureLoader(),
    inc = (u) => {
      const t = lt.load(u);
      t.colorSpace = T.NoColorSpace;
      return t;
    },
    latura = inc('/l/latura.png'),
    capac = inc('/l/capac.png');
  O.fel = FELII.slice(0, -1).map((a, i) => {
    const z = FELII[i + 1],
      d = (z - a) * FL.d,
      f = (map, lim, tip) =>
        new T.ShaderMaterial({
          uniforms: { tF: { value: map }, lim: { value: new T.Vector2(a, z) }, tip: { value: tip }, ex: { value: 1 }, ram: { value: 0 } },
          vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
          fragmentShader: `varying vec2 u; uniform sampler2D tF; uniform vec2 lim; uniform float tip,ex,ram; ${GRAD} void main(){ vec2 q=u; if(tip>1.5) q=vec2(u.x,1.-mix(lim.y,lim.x,u.y)); else if(tip>.5) q=vec2(mix(lim.x,lim.y,u.x),u.y); vec3 c=grad(texture2D(tF,q).rgb)*ex*(tip>.5?1.5:1.25); vec2 e=min(u,1.-u); float m=min(e.x*(tip>.5&&tip<1.5?${(1).toFixed(1)}:2.),e.y*1.4); c+=vec3(1.,.72,.38)*(smoothstep(.014,.006,m)*(.35+ram*3.)+exp(-m*30.)*ram*.6); gl_FragColor=vec4(c,1.); }`,
        });
    const fata = f(textura(), 0, 0),
      lat2 = f(latura, 0, 1),
      cap = f(capac, 0, 2),
      neg = new T.MeshBasicMaterial({ color: '#020304' });
    const m = new T.Mesh(new T.BoxGeometry(FL.w, FL.h, d), [lat2, neg, cap, neg, fata, neg]);
    m.z0 = FL.d / 2 - a * FL.d - d / 2;
    m.mats = [fata, lat2, cap];
    m.a = a;
    O.gF.add(m);
    return m;
  });
  O.lame = LAME.map(([, k], i) => {
    const m = A.lumina(
      3.2,
      3.2,
      'uniform float p; void main(){ float d=u.y-p; float f=smoothstep(0.,.012,d)*exp(-d*3.4)*.55+exp(-abs(d)*90.)*3.; f*=smoothstep(0.,.12,u.x)*smoothstep(1.,.88,u.x); gl_FragColor=vec4(vec3(1.,.74,.40)*f*al,1.); }',
      {
        p: { value: 1 },
      },
    );
    m.position.set(0, 1.35, FL.d / 2 - FELII[k] * FL.d);
    O.gF.add(m);
    m.sc = A.scantei(130, i * 17.7);
    m.sc.u.lat.value.set(FL.w, FL.h, 0);
    return m;
  });
  // D3, E, F: ecranul uriaș
  O.gE = new T.Group();
  O.mare = A.ecran(2.25, 4, { gros: 0.3, parinte: O.gE });
  O.mare.position.set(0, 2.03, -4);
  // fiecare mărime de imagine are textura ei: placa video nu lasă o imagine mare peste una mică
  O.tV = textura();
  O.tAd = textura();
  O.tb = new T.CanvasTexture(tabla);
  O.tb.colorSpace = T.NoColorSpace;
  A.L.add(O.gB, O.gC, O.gD, O.gF, O.gE);
  O.intrebare = new Scris(['Nu știi', 'să montezi?'], { y: 520, em: 190, inter: 0.95 });
  O.asteptare = new Scris(['Tu', 'cât mai', 'aștepți?'], { y: 700, em: 282, inter: 1.0 });
  O.tC = new Titlu('Scrii un singur', 'mesaj.', S.C - 0.02, S.D);
  O.tD = new Titlu('Reclama se montează', 'singură.', S.D + 0.1, S.E);
  O.tE = new Titlu('Reclama e', 'gata.', S.E2 + 0.02, b(33.5), { iute: 21 });
  O.tG = new Titlu('Comentează', 'RUN', S.G - 0.15, 99, { y: 767, lat: 712, max: 400, sus: 70, iute: 27, taie: S.G, plus: 0.009 });
  O.tG.yMic = 388;
};

// ---- ploaia: merge încet, îngheață, pornește din nou. Timpul ei e adunat dinainte, ca orice cadru să iasă la fel.
const viteza = (t) =>
  t < 2.1
    ? 0.42
    : t < S.B
      ? 0.06
      : t < b(14)
        ? 0.95
        : t < S.D
          ? mix(0.5, 0.03, pas(t, b(14), b(14) + 0.25))
          : t < S.F
            ? 0.9
            : t < S.G - 0.08
              ? 0.16
              : 0.9;
const TP = [0];
for (let i = 1; i <= 24 * 120; i++) TP[i] = TP[i - 1] + viteza(i / 120) / 120;
const timpPloaie = (t) => {
  const q = cl(t, 0, 23.9) * 120,
    i = Math.floor(q);
  return mix(TP[i], TP[i + 1], q - i);
};
const tremur = (t, tare) => {
  const e = lovituri(t, TOT, 9) * tare;
  return [e * Math.sin(t * 71 + 1), e * Math.sin(t * 83 + 2.4), e * Math.sin(t * 59 + 0.7)];
};
const cade = (o, t, h, de = 1.5) => {
  // cade de sus și se oprește exact pe bătaie
  const q = pas(t, h - 0.11, h);
  o.visible = q > 0;
  o.position.y = (1 - intra(q)) * de + (t > h ? 0.03 * Math.exp(-(t - h) * 16) * Math.abs(Math.sin((t - h) * 34)) : 0);
};
const unde = (t, L) => L.filter(([h]) => t >= h && t < h + 1.6).forEach(([h, a, c, v], i) => i < 6 && A.unde[i].set(a, c, t - h, v));
const lum = (i, p, d, con, k, f) => {
  const l = A.lumini[i];
  l.p.set(...p);
  l.d.set(...d);
  l.con = con;
  l.k.setRGB(...k).multiplyScalar(f);
};
const ceata = (t, tp, { cald = 0, rece = 1, p = [0, 1.5], cul = [1, 0.78, 0.48] } = {}) =>
  O.abur.forEach((m, i) => {
    m.u.t.value = tp * 1.3 + 5 * i;
    m.u.cald.value = cald;
    m.u.rece.value = rece;
    m.u.cul.value.set(...cul);
    m.u.fp.value.set(p[0] - m.position.x, p[1] - m.position.y);
  });

// ---- mașina cu farurile ei
const masina = (t, tp, ap, pe, jos = 0) => {
  const L = far(O.f),
    M0 = O.masina.u;
  O.gA.visible = true;
  M0.ex.value = ap ? 1.05 + 0.35 * pe : mix(0.75, 1.0, pas(t, 0, 1.4)) + (t > 1.957 ? 0.25 * Math.exp(-(t - 1.957) * 6) : 0);
  M0.hi.value = ap ? 1.7 + 1.6 * pe : 0.4;
  M0.jos.value = jos;
  O.halo.position.set(L[0], L[1], L[2] + 0.12);
  O.halo.u.ap.value = ap;
  O.halo.u.st.value = 0.8 + 1.2 * pe;
  O.halo.u.t.value = O.halo2.u.t.value = tp * 1.2 + 2;
  O.halo2.position.set(L[0] - 0.236 * FM.w, L[1] + 0.045 * FM.h, L[2] + 0.1);
  O.halo2.u.ap.value = ap * 0.55;
  ceata(t, tp, { cald: ap * 1.2, p: L });
  lum(0, [L[0], L[1], L[2] + 0.1], [-0.25, -0.42, 1], 0.45, [1, 0.78, 0.48], ap * 2.2);
  return L;
};
const post = (o) => Object.assign(A.p, o);
// fulgerul: două pâlpâiri scurte, pe bătăile 2 și 4
const fulger = (t) => {
  let s = 0;
  for (const [h, v] of [
    [0, 0.8],
    [b(2), 1],
    [b(2) + 0.1, 0.7],
    [b(4), 0.55],
    [b(4) + 0.08, 0.4],
  ])
    if (t >= h) s += v * Math.exp(-(t - h) * 13);
  return s;
};

const scene = {
  A(t, tp) {
    const L = masina(t, tp, 0, 0),
      k = io(t / 2.35) * 0.7 + (t / 2.35) * 0.3,
      z = intra(pas(t, 2.12, S.B)),
      f = fulger(t);
    O.masina.u.ex.value += 1.5 * f;
    lum(1, [-1.5, 7, 0.5], [0.1, -1, -0.1], -0.2, [0.66, 0.8, 1], 0.4 + 7 * f);
    ceata(t, tp, { rece: 1 + 5 * f });
    A.uR.al.value = 2.4 + 5 * f;
    A.priveste([mix(0.95, 0.05, k), mix(1.3, 0.95, k), mix(8.3, 6.6, k) - 0.5 * z], [mix(0.32, 0, k), mix(1.66, 1.74, k), -2], {
      fov: 40 - 5 * z,
      ruliu: mix(-0.022, 0, k),
    });
    post({ centru: A.pe(L), ra: 0, du: 0.08 + 0.1 * f, ca: 0.002 + 0.006 * f, expo: 1 + 0.25 * f });
  },
  B(t, tp) {
    const pe = lovituri(t, KICK, 5.5),
      ap = 0.62 + 0.55 * Math.exp(-(t - S.B) * 4) + 0.24 * pe,
      L = masina(t, tp, ap, pe, pas(t, S.B, b(7))),
      k = pas(t, S.B, S.C),
      p = lovituri(t, KICK, 7),
      [sx, sy, sr] = tremur(t, 0.03),
      z = intra(pas(t, S.C - 0.12, S.C));
    O.gB.visible = true;
    O.nici.cuv[0].visible = true;
    O.nici.cuv[0].position.y = 0;
    cade(O.nici.cuv[1], t, b(7));
    cade(O.treb.cuv[0], t, b(8));
    unde(t, [
      [b(6), L[0], 0.4, 1.0],
      [b(6), -0.3, 1.25, 0.7],
      [b(7), 0.5, 1.25, 0.6],
      [b(8), 0, 1.25, 1.1],
      [b(9), 0, 1.25, 0.6],
    ]);
    A.priveste([mix(-0.62, 0.42, io(k)) + sx, 0.62 + sy, 5.7 - 0.35 * k], [mix(0.1, -0.02, k) + sx * 0.6 + 7 * z, 1.36 + sy, 0], {
      fov: 44 - 1.8 * p,
      ruliu: 0.2 * sr + mix(-0.02, 0.012, k) - 0.08 * z,
    });
    A.S.environmentRotation.set(0, mix(-0.5, 0.55, k) + 0.25 * pe, 0);
    O.treb.mat.envMapIntensity = 0.75 + 0.7 * pe;
    post({
      centru: A.pe(L),
      ra: 0.11 + 0.15 * pe,
      du: 0.12 + 0.14 * pe,
      fl: 0.85 * Math.exp(-(t - S.B) * 26),
      unda: 0.05 * Math.exp(-(t - S.B) * 5),
      undr: (t - S.B) * 1.9,
      expo: 1 + 0.25 * pe,
    });
  },
  C(t, tp) {
    const u = t - S.C,
      [sx, sy, sr] = tremur(t, 0.016),
      w = Math.exp(-u * 13),
      z = pas(t, b(16.1), S.D),
      en = b(16),
      jos = io(pas(t, en + 0.02, b(16.6)));
    O.gC.visible = true;
    // mesajul: după Enter se strânge într-o linie de lumină și cade în asfalt
    O.msj.position.set(0, mix(1.7, 0.02, intra(jos)), 0.2);
    O.msj.scale.set(1 + 0.5 * jos, mix(1, 0.03, iese(jos * 1.6)), 1);
    O.msj.u.ex.value = 1.5 + 3.5 * (t >= en ? Math.exp(-(t - en) * 9) : 0) + 5 * jos;
    O.msj.visible = jos < 1;
    const c = O.cur;
    lum(
      0,
      [(c[0] / 1080 - 0.5) * 2.2, O.msj.position.y + (0.5 - c[1] / 260) * 0.53, 0.5],
      [0, -0.75, 0.6],
      -0.2,
      [1, 0.42, 0.24],
      (0.55 + 0.25 * lovituri(t, TOT, 8)) * pas(u, 0.05, 0.3) * (1 - jos),
    );
    let apr = 0;
    O.mon.forEach((e, i) => {
      const h = b(11 + i),
        q = pas(t, h, h + 0.14),
        f = t >= en ? Math.exp(-Math.max(0, t - en - i * 0.05) * 5) * (t >= en + i * 0.05 ? 1 : 0) : 0;
      e.u.prins.value = q < 1 ? Math.max(0.012, iese(q)) : 1.02;
      e.u.ex.value = q > 0 ? 0.95 + 2.2 * Math.exp(-(t - h) * 12) + 0.8 * f : 0;
      e.u.ram.value = 0.12 + 0.5 * (q > 0 ? Math.exp(-(t - h) * 7) : 0) + 1.2 * f;
      apr += q;
    });
    lum(1, [0, 0.7, 0.4], [0, -0.45, 1], 0.1, [0.75, 0.82, 1], 0.2 * apr);
    unde(t, [
      [b(11), -0.88, 0.2, 0.4],
      [b(12), -0.3, 0.2, 0.4],
      [b(13), 0.3, 0.2, 0.4],
      [b(14), 0.88, 0.2, 0.7],
      [en, 0, 0.3, 0.7],
      [b(16.6), 0, 0.3, 1.6],
    ]);
    ceata(t, tp, { cald: 0.5 * pas(u, 0, 0.4), rece: 1.1, p: [0, 1.2], cul: [1, 0.55, 0.32] });
    const zz = z * z * z,
      m = O.mon[1].position,
      fin1 = 0.462 / Math.tan((20 * Math.PI) / 180) + m.z + 0.03;
    A.priveste(
      [mix(mix(-0.3, 0.22, pas(u, 0, 2.6)) + sx, m.x + fin1 * 0.0, zz), mix(1.02 + sy, m.y, zz), mix(mix(6.25, 5.75, pas(u, 0, 2.6)), fin1, zz)],
      [mix(sx * 0.5 - 3.3 * w, m.x, zz), mix(1.42 + sy, m.y, zz), 0],
      { fov: 40, ruliu: 0.15 * sr + 0.07 * w },
    );
    post({ ra: 0, du: 0.1, centru: [540, 960], bl: 0.4 });
    A.umbra.al = 0.7 * pas(u, 0.05, 0.3) * (1 - z);
  },
  D(t, tp) {
    const h = [17.5, 18.5, 19.5].map(b),
      [sx, sy, sr] = tremur(t, 0.02);
    A.umbra.al = 0.95 * pas(t, S.D, S.D + 0.2) * (1 - pas(t, S.E - 0.25, S.E - 0.05));
    if (t < D2) {
      // trece prin cadre: fiecare se deschide din mijloc exact pe bătaie
      O.gD.visible = true;
      const z0 = 4.289 + 0.012,
        zi = (i) => -5.6 * i + 2.5;
      const i = h.findIndex((q) => t < q),
        a = i ? h[i - 1] : S.D,
        q = pas(t, a, h[i]);
      const z = mix(i ? zi(i - 1) : z0, zi(i), i ? 1 - (1 - q) ** 2.6 : q);
      O.por.forEach((e, k) => {
        const g = pas(t, h[k] - 0.05, h[k] + 0.13);
        e.u.gol.value = g > 0 ? 0.001 + iese(g) * 0.75 : 0;
        e.visible = g < 1;
        e.cutie.visible = g <= 0;
        e.u.ex.value = 1.05 + 0.5 * lovituri(t, TOT, 9);
        e.u.ram.value = 0.55;
      });
      lum(0, [0, 2, zi(i) - 2.4], [0, -0.5, 1], 0, [0.8, 0.85, 1], 0.7);
      ceata(t, tp, { cald: 0.6, p: [0, 2] });
      A.priveste([sx, 2.0 + sy, z], [sx * 0.5, 2.0, z - 5], {
        fov: 50 - 1.6 * lovituri(t, TOT, 8),
        ruliu: 0.3 * sr + 0.05 * Math.sin((t - S.D) * 5),
      });
      post({ centru: [540, 960], ra: 0.05, ca: 0.004 + 0.012 * lovituri(t, TOT, 9), fl: 0.3 * Math.exp(-(t - S.D) * 22) });
      return;
    }
    const u = t - h[2],
      v = t - b(22),
      ex = iese5((u + 0.02) / 0.42),
      sus = arc(v, 8, 0.7);
    O.gF.visible = t < LOVESTE[3] + 0.02;
    O.gE.visible = v > -0.05;
    O.gF.position.set(0, FL.y, 0);
    const spre = v3(0, 2.03, -3.7);
    O.fel.forEach((m, i) => {
      let z = m.z0 * ex,
        ry = 0;
      LAME.forEach(([q, k], j) => {
        const s = arc(t - q, 17, 0.55);
        z += (i < k ? 0.17 : -0.17) * s;
        ry += (i < k ? 1 : -1) * 0.02 * s * (j % 2 ? 1 : -1);
      });
      m.scale.set(1, 1, Math.max(0.02, ex));
      m.position.set(0, 0, z);
      m.rotation.set(0, ry, 0);
      m.visible = true;
      m.mats.forEach((q) => {
        q.uniforms.ram.value =
          lovituri(
            t,
            LAME.map(([q0]) => [q0, 0.7]),
            5,
          ) + (v > 0 ? 0.5 * Math.exp(-v * 4) : 0);
        q.uniforms.ex.value = 1.1 + 0.3 * lovituri(t, TOT, 8);
      });
      if (v > 0) {
        const X = [-0.55, 0.62, -0.5, 0.52, 0.4][i],
          Y = [0.2, 1.25, 1.0, -0.35, 2.0][i];
        m.position.set(X * sus, Y * sus, mix(z, z * 0.8 + 0.4, sus));
        m.rotation.set(-0.12 * sus, ry + [0.35, -0.4, 0.3, -0.3, 0.25][i] * sus, [0.1, -0.12, 0.08, 0.3, -0.06][i] * sus);
        const o = [0, 2, 4, 1].indexOf(i);
        if (o >= 0) {
          const q = pas(t, LOVESTE[o] - 0.3, LOVESTE[o]),
            k = intra(q);
          m.position.lerp(spre.clone().sub(O.gF.position), k);
          m.rotation.x *= 1 - k;
          m.rotation.y = mix(m.rotation.y, 0, k);
          m.rotation.z = mix(m.rotation.z, o % 2 ? Math.PI : -Math.PI, k) * (q < 1 ? 1 : 0);
          m.scale.multiplyScalar(mix(1, 0.8, k));
          m.visible = q < 1;
        } else {
          const q = pas(t, b(23.7), b(24.7));
          m.position.y -= 3.4 * q * q;
          m.rotation.z += 1.2 * q * q;
          O.refuz = m;
        }
      }
    });
    O.lame.forEach((m, i) => {
      const q = t - LAME[i][0],
        p = pas(q, -0.1, 0);
      m.visible = p > 0 && q < 0.5;
      m.u.p.value = 1 - 0.97 * intra(p) - 0.0;
      m.u.al.value = q < 0 ? 1 : Math.exp(-q * 9);
      m.sc.visible = q >= 0 && q < 0.7;
      m.sc.u.u.value = q;
      m.sc.u.o.value.set(0, FL.y - 0.1, m.position.z);
    });
    // ecranul uriaș primește bucățile
    const n = LOVESTE.filter((q) => t >= q).length,
      G = O.mare;
    G.u.pal.value = 1;
    G.u.ex.value = n ? 0.9 + 1.4 * Math.exp(-(t - LOVESTE[n - 1]) * 9) : 0;
    G.u.ram.value =
      0.18 +
      1.1 *
        lovituri(
          t,
          LOVESTE.map((q) => [q, 1]),
          6,
        );
    G.u.prins.value = 1.02;
    G.u.z.value = 1;
    G.cutie.scale.z = 1;
    unde(
      t,
      [
        [h[2], 0, 0, 1.2],
        ...LAME.map(([q, k]) => [q, 0, FL.d / 2 - FELII[k] * FL.d, 0.7]),
        [b(22), 0, 0, 1.2],
        ...LOVESTE.map((q) => [q, 0, -3.6, 0.9]),
      ].slice(t > b(22) ? 5 : 0),
    );
    lum(0, [0, 3.6, 1], [0, -1, -0.2], 0.2, [1, 0.8, 0.52], 0.5 + 1.3 * lovituri(t, TOT, 7));
    lum(1, [0, 1.5, -3.4], [0, -0.4, 1], 0, [0.85, 0.88, 1], n ? 0.9 : 0.1);
    ceata(t, tp, { cald: 0.7 + 0.8 * lovituri(t, TOT, 7), p: [0, 1.5] });
    const c = io(pas(t, b(21.8), b(23.2))),
      g = pas(t, b(24.1), S.E),
      gg = g * g * (2.2 - 1.2 * g),
      ya = mix(0.62, 0.36, pas(u, 0, 1)),
      pt = 0.5;
    const p0 = [Math.sin(ya) * Math.cos(pt) * 8.5, 0.8 + Math.sin(pt) * 8.5, Math.cos(ya) * Math.cos(pt) * 8.5 - 0.2];
    const P = [mix(p0[0], 0, c) + sx, mix(p0[1], 1.35, c) + sy, mix(p0[2], 6.6, c)],
      Q = [sx * 0.5 - 0.1 * (1 - c), mix(1.75, 2.2, c), mix(-0.25, -4, c)];
    A.priveste(
      [mix(P[0], 0, gg), mix(P[1], 2.03, gg), mix(P[2], -3.848 + 4.289, gg)],
      [mix(Q[0], 0, gg), mix(Q[1], 2.03, gg), -4 * Math.max(c, gg) + Q[2] * 0],
      {
        fov: mix(44, 50, Math.max(c * 0.6, gg)) - 1.5 * lovituri(t, TOT, 8) * (1 - gg),
        ruliu: 0.3 * sr * (1 - gg) + mix(0.03, 0, c),
      },
    );
    post({
      centru: [540, 960],
      ra: 0.05 + 0.08 * lovituri(t, TOT, 8),
      ca: 0.003 + 0.012 * lovituri(t, TOT, 9),
      fl: Math.max(0.4 * Math.exp(-u * 22), v > 0 ? 0.25 * Math.exp(-v * 20) : 0),
      bl: 0.36,
    });
  },
  E(t, tp) {
    const u = t - S.E2,
      [sx, sy, sr] = tremur(t, 0.012),
      k = u > 0 ? iese5(u / 1.0) * 0.96 + 0.04 * pas(u, 0, 1.4) : 0,
      p = lovituri(t, BAS, 7);
    O.gE.visible = true;
    const G = O.mare.u;
    G.pal.value = 0;
    G.tenta.value.set(1, 1, 1);
    G.ex.value = 1 + 0.12 * p;
    G.ram.value = 0.35 * k;
    G.prins.value = 1.02;
    G.z.value = 1 + 0.03 * p * (1 - k);
    lum(0, [0, 2.2, -3.6], [0, -0.45, 1], 0, [1, 0.9, 0.76], 1.1 * k);
    ceata(t, tp, { cald: 0.8 * k, p: [0, 2.2] });
    unde(t, [[S.E2, 0, 1.5, 1.1]]);
    A.priveste([mix(0, 0.42, k) + sx * k, mix(2.03, 1.15, k) + sy * k, mix(-3.848 + 4.289, 8.0, k)], [mix(0, -0.02, k), mix(2.03, 3.15, k), -4], {
      fov: mix(50, 42, k),
      ruliu: 0.2 * sr * k,
    });
    A.umbra.al = 0.9 * pas(u, 0.1, 0.5);
    A.umbra.jos = 0.28;
    post({
      centru: A.pe([0, 2.4, -3.8]),
      ra: 0.05 * k,
      ca: 0.001 + 0.01 * p,
      fl: 0.45 * Math.exp(-(t - S.E) * 20),
      vig: 0.45 * k,
      bl: 0.12 + 0.22 * k,
      gran: 0.035,
      du: 0.08 * k,
    });
  },
  F(t, tp) {
    // se stinge tot; pe ecranul negru scrie markerul, iar asfaltul se face roșu
    const u = t - S.F,
      [sx, sy] = tremur(t, 0.008),
      G = O.mare.u,
      q = pas(u, 0, 0.16),
      s = pas(t, b(33.5), b(35.5)),
      ros = io(s) * (0.85 + 0.15 * lovituri(t, TOT, 5));
    O.gE.visible = true;
    G.pal.value = 0;
    G.z.value = 1;
    G.ram.value = 0.1;
    G.prins.value = q < 1 ? Math.max(0.004, 1 - iese(q)) : 1.02;
    G.ex.value = q < 1 ? 1 + 2 * q : 2.6 + 0.7 * lovituri(t, TOT, 6);
    G.tenta.value.set(1, q < 1 ? 1 : 0.42, q < 1 ? 1 : 0.36);
    lum(0, [0, 2.0, -3.5], [0, -0.5, 1], -0.1, [1, 0.13, 0.08], 2.6 * ros);
    ceata(t, tp, { cald: 0.9 * ros, rece: 0.6, p: [0, 2], cul: [1, 0.16, 0.1] });
    unde(t, [
      [S.F, 0, -2.5, 0.8],
      [b(35.5), 0, -3, 0.9],
    ]);
    const k = io(pas(u, 0.08, 1.5)) * 0.93 + 0.07 * pas(u, 0, 1.95);
    A.priveste([mix(0.42, -0.12, k) + sx, mix(1.15, 1.3, k) + sy, mix(8.0, 3.3, k)], [0, mix(3.15, 2.3, k), -4], { fov: 42 });
    post({ centru: [540, 900], ra: 0.03, bl: 0.42, vig: 0.6, ca: 0.002 + 0.01 * lovituri(t, BAS, 9) });
  },
  G(t, tp) {
    const u = t - S.G,
      pe = lovituri(
        t,
        TOT.filter(([h]) => h >= S.G - 0.01),
        5.5,
      ),
      ap = 0.55 + 0.6 * Math.exp(-u * 4) + 0.22 * pe,
      L = masina(t, tp, ap, pe, 1),
      k = pas(t, S.G, S.H),
      [sx, sy, sr] = tremur(t, 0.022),
      z = intra(pas(t, S.H - 0.1, S.H));
    unde(t, [
      [S.G, L[0], 0.2, 1.4],
      [b(40), 0, 1.2, 0.5],
      [b(41), 0, 0.6, 1.1],
      [b(43.5), 0, 0.6, 1.1],
    ]);
    A.umbra.al = 0.86;
    A.umbra.jos = 0.44;
    A.priveste([mix(-0.7, 0.55, io(k)) + sx, 0.72 + sy, mix(6.3, 5.5, k) - 1.4 * z], [mix(0.16, 0.05, k) + sx * 0.5, 2.62 + sy, -2], {
      fov: 44 - 1.4 * lovituri(t, BAS, 7),
      ruliu: 0.2 * sr + mix(-0.02, 0.015, k),
    });
    post({
      centru: A.pe(L),
      ra: 0.1 + 0.13 * pe,
      du: 0.1 + 0.12 * pe,
      fl: 0.8 * Math.exp(-u * 24) + 0.5 * z,
      unda: 0.045 * Math.exp(-u * 5),
      undr: u * 1.9,
      expo: 0.95 + 0.2 * pe,
    });
  },
  H(t) {
    post({ expo: 0, ra: 0, du: 0, bl: 0, vig: 0 });
  },
};
const care = (t) => (t < S.B ? 'A' : t < S.C ? 'B' : t < S.D ? 'C' : t < S.E ? 'D' : t < S.F ? 'E' : t < S.G ? 'F' : t < S.H ? 'G' : 'H');
const stare = (t) => {
  const q = O.scena; // toate imaginile unui cadru sunt din aceeași scenă
  const [a, z] = O.capete;
  t = cl(t, a, z);
  for (const k of ['gA', 'gB', 'gC', 'gD', 'gF', 'gE']) O[k].visible = false;
  A.lumini.forEach((l) => l.k.setRGB(0, 0, 0));
  A.unde.forEach((l) => (l.w = 0));
  O.lame.forEach((m) => (m.sc.visible = false));
  A.umbra.al = 0;
  A.umbra.jos = 0.36;
  const tp = timpPloaie(t);
  A.uP.tp.value = A.uR.tp.value = tp;
  A.uR.lung.value = mix(0.035, 0.46, cl(viteza(t) / 0.95));
  A.uR.al.value = q === 'H' ? 0 : 1;
  A.uR.cx.value.set(0, 0, q === 'D' && t < D2 ? A.cam.position.z - 3 : 0);
  A.p = { expo: 1, ca: 0.0022 + 0.014 * lovituri(t, TOT, 9), bl: 0.32, ra: 0, du: 0.1, fl: 0, vig: 0.55, unda: 0 };
  ceata(t, tp);
  [O.tC, O.tD, O.tE, O.tG].forEach((z) => z.stare(t));
  A.fata.S.environmentRotation.set(0, 0.34 * Math.sin(t * 1.9) + 0.22 * lovituri(t, TOT, 5), 0);
  scene[q](t, tp);
};
const APROAPE = [
  [b(6), 0.2, 6],
  [b(7), 0.12, 8],
  [b(8), 0.12, 8],
  [b(10), 0.24, 16],
  [b(16.72), 0.16, 14],
  [b(17.5) + 0.03, 0.09, 20],
  [b(18.5) + 0.03, 0.09, 20],
  [b(19.5), 0.12, 12],
  [b(22.1), 0.14, 7],
  [b(23.1), 0.42, 7],
  [b(24.6), 0.2, 10],
  [b(30.2), 0.2, 10],
  [b(38), 0.1, 4],
  [b(45.9), 0.08, 5],
];
const cate = (t) => APROAPE.reduce((a, [h, d, n]) => (Math.abs(t - h) < d ? Math.max(a, n) : a), 1);

// ---- desen peste imagine: scrisul roșu, rândurile mici, stropii
const stropi = (u) => {
  x.fillStyle = C.rosu;
  for (const [a, c, m, n] of O.stropi) {
    const dx = a - 540,
      dy = c - 610,
      q = 1 / (0.35 + m * 0.9),
      k = 1 - Math.exp(-u * 7 * q),
      X = a + dx * k * 2.2 * q + (n - 0.5) * 340 * k,
      Y = c + dy * k * 3.4 * q + 1100 * u * u + (m - 0.5) * 300 * k,
      R = (2 + 6.5 * n * n) * (1 + k * 1.2) * (1 - pas(u, 0.25, 0.75));
    if (R > 0.2) {
      x.beginPath();
      x.ellipse(X, Y, R * (1 + 2.6 * Math.exp(-u * 9)), R, Math.atan2(dy, dx), 0, 7);
      x.fill();
    }
  }
};
const scrieMesaj = (t) => {
  const m = O.mx,
    n = Math.floor(mix(0, MSJ[0].length + MSJ[1].length, pas(t, S.C + 0.16, b(14.1)))),
    fs = 72,
    cw = fs * 0.6,
    x0 = 540 - (24 * cw) / 2;
  m.clearRect(0, 0, 1080, 260);
  m.fillStyle = '#000';
  m.fillRect(0, 0, 1080, 260);
  m.font = `500 ${fs}px ${FONT.mono}`;
  m.textBaseline = 'alphabetic';
  m.fillStyle = '#d77757';
  m.fillText('❯', x0, 100);
  m.fillStyle = C.hartie;
  const a = MSJ[0].slice(0, n),
    c = MSJ[1].slice(0, Math.max(0, n - MSJ[0].length));
  m.fillText(a, x0 + 2 * cw, 100);
  m.fillText(c, x0 + 2 * cw, 205);
  const r2 = n > MSJ[0].length,
    X = x0 + 2 * cw + (r2 ? c.length : a.length) * cw + 6,
    Y = r2 ? 205 : 100;
  O.cur = [X + 20, Y - 26];
  if (n < 37 || Math.floor((t - b(14.1)) * 4) % 2 === 0) {
    m.fillStyle = '#d77757';
    m.fillRect(X, Y - 60, 34, 76);
  }
  O.mt.needsUpdate = true;
};
const cerc = (cx, cy, a, c) =>
  Array.from({ length: 64 }, (_, i) => {
    const g = -2.2 + (i / 63) * 7.1,
      k = 1 + 0.05 * Math.sin(i * 0.31) + (i / 63) * 0.05;
    return [cx + Math.cos(g) * a * k, cy + Math.sin(g) * c * k];
  });
const linie = (p, q, n = 14, ind = 0) =>
  Array.from({ length: n }, (_, i) => [mix(p[0], q[0], i / (n - 1)), mix(p[1], q[1], i / (n - 1)) + ind * Math.sin((i / (n - 1)) * Math.PI)]);
const mic = (s, y, u, { px = 66, al = 1 } = {}) => {
  x.save();
  x.font = `700 ${px}px ${FONT.text}`;
  x.shadowColor = 'rgba(0,0,0,.85)';
  x.shadowBlur = 26;
  const q = s.split(' '),
    sp = px * 0.27,
    l = q.map((w) => x.measureText(w).width);
  let X = W / 2 - (l.reduce((a, c) => a + c, 0) + sp * (q.length - 1)) / 2;
  q.forEach((w, i) => {
    const k = iese5((u - i * 0.07) / 0.3);
    if (k > 0) {
      x.globalAlpha = cl(k * 1.4) * al;
      x.fillStyle = C.hartie;
      x.fillText(w, X, y + 40 * (1 - k));
    }
    X += l[i] + sp;
  });
  x.restore();
};
const desenPeste = (t, q) => {
  x.setTransform(1, 0, 0, 1, 0, 0);
  x.globalAlpha = 1;
  x.clearRect(0, 0, W, H);
  if (q === 'H') {
    fin.desen(x, gl, t - S.H);
    x.globalAlpha = 0.62 * Math.exp(-(t - S.H) * 15); // lumina farurilor se stinge în beznă
    x.fillStyle = C.aurSus;
    x.fillRect(0, 0, W, H);
    x.globalAlpha = 1;
    return;
  }
  let s = cl(t / 0.3) * 0.95;
  if (q === 'A') {
    const z = intra(pas(t, 2.12, S.B));
    O.intrebare.desen(x, pas(t, -0.25, 1.62), t, { s: 1 + 0.03 * (t / 2.35) + 0.1 * z });
  }
  if (q === 'B') stropi(t - S.B);
  O.x?.forEach(([a, c], i) =>
    trage(x, linie(a, c, 14, i ? 16 : -16), pas(t, b(23) + i * 0.13, b(23) + 0.11 + i * 0.13), t, {
      gros: 30,
      sem: 5 + i,
      al: 1 - pas(t, b(24.5), b(24.8)),
    }),
  );
  O.tC.scrie(t);
  O.tD.scrie(t);
  O.tE.scrie(t);
  O.tG.scrie(t);
  if (q === 'E') s *= pas(t, S.E2, S.E2 + 0.3);
  if (q === 'G') {
    mic('și îți trimit skillul.', 940, t - b(41) + 0.06, { px: 66 });
    trage(x, cerc(540, 642, 482, 212), io(pas(t, b(39), b(40.4))), t, { gros: 16, sem: 3 });
  }
  semn(x, M, s * (q === 'E' && t < S.E2 ? 0 : 1));
};

window.gata = (async () => {
  await Promise.all([fonturi(), literele(), markerul()]);
  D = await (await fetch('/l/film.json')).json();
  r = renderer(gl);
  A = new Asfalt(r);
  const MD = await (await fetch('/m/monograma.json')).json();
  M = new Monograma(MD);
  fin = new Final(r, MD);
  ov = new T.CanvasTexture(foaie);
  Object.assign(ov, { colorSpace: T.NoColorSpace, premultiplyAlpha: true, generateMipmaps: false, minFilter: T.LinearFilter });
  construieste();
  await new Promise((q) => setTimeout(q, 300));
  O.stropi = O.intrebare.stropi(1500);
  return S.sf;
})();
const cadru = (d, n) => imagine(`/l/${d}/${String(cl(Math.round(n), 1, D.n[d])).padStart(4, '0')}.jpg`);
window.seek = async (t) => {
  t = cl(t, 0, S.sf - 1e-4);
  const q = (O.scena = care(t)),
    L = [0, S.B, S.C, S.D, S.E, S.F, S.G, S.H, S.sf],
    i = L.findIndex((v) => t < v);
  O.capete = [L[i - 1], L[i] - 1e-4];
  if (q === 'D') O.capete = t < D2 ? [S.D, D2 - 1e-4] : [D2, S.E - 1e-4];
  const f = Math.floor(t * FPS + 1e-3);
  if ('ABG'.includes(q)) {
    O.f = cadruFar(t);
    pune(O.masina.u.tF.value, await cadru('far', O.f + 1));
  }
  if (q === 'C') {
    scrieMesaj(t);
    const v = ['v1', 'v4', 'v3', 'v5'];
    for (let k = 0; k < 4; k++) pune(O.mon[k].u.tF.value, await cadru(v[k], 1 + f - Math.floor(b(11 + k) * FPS)));
  }
  if (q === 'D') {
    if (t < D2) {
      const v = [
        ['v4', 12],
        ['v2', 17.5],
        ['v3', 18.5],
      ];
      for (let k = 0; k < 3; k++)
        if (t < b([17.5, 18.5, 19.5][k]) + 0.2)
          pune(O.por[k].u.tF.value, await cadru(v[k][0], (k === 1 ? 30 : 1) + f - Math.floor(b(v[k][1]) * FPS)));
    } else {
      for (const m of O.fel) pune(m.mats[0].uniforms.tF.value, await cadru('felie', 1 + m.a * 268 + (f - Math.floor(b(19.5) * FPS)) * 1));
      const n = LOVESTE.filter((z) => t >= z).length;
      O.mare.u.tF.value = O.tV;
      if (n) pune(O.tV, await cadru(['v1', 'v2', 'v5', 'v3'][n - 1], 40 + f - Math.floor(LOVESTE[n - 1] * FPS)));
    }
  }
  if (q === 'E' || (q === 'F' && t < S.F + 0.16))
    pune((O.mare.u.tF.value = O.tAd), await cadru('reclama', 1 + Math.round((t - S.E + D.reclama) * FPS)));
  if (q === 'F' && t >= S.F + 0.16) {
    tb.setTransform(1, 0, 0, 1, 0, 0);
    tb.fillStyle = '#000';
    tb.fillRect(0, 0, W, H);
    O.asteptare.desen(tb, pas(t, b(33.5), b(35.5)), t);
    O.mare.u.tF.value = O.tb;
    O.tb.needsUpdate = true;
  }
  O.x = null;
  if (q === 'D' && t >= b(23)) {
    // bucata care nu e bună: un X roșu, apoi cade în asfalt
    stare(t);
    const m = O.fel[3],
      z = m.geometry.parameters.depth / 2;
    m.updateWorldMatrix(true, false);
    const P = (a, c) => A.pe(m.localToWorld(v3(a * FL.w * 0.36, c * FL.h * 0.36, z)).toArray()).slice(0, 2);
    O.x = [
      [P(-1, 1), P(1, -1)],
      [P(1, 1), P(-1, -1)],
    ];
  }
  desenPeste(t, q);
  ov.needsUpdate = true;
  A.arata(t, window.schita ? 1 : cate(t), stare, ov);
};
