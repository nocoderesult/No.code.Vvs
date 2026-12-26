// Kitul S&T: aceleași culori, aceleași fonturi, aceeași lumină și aceeași monogramă în orice clip.
import * as T from 'three';

export const W = 1080,
  H = 1920,
  FPS = 30;
import { C, FONT, fonturi } from '/m/brand.js';
export { C, FONT, fonturi };

// ---- timp și mișcare: totul depinde doar de t, deci același cadru iese la fel de fiecare dată
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mix = (a, b, k) => a + (b - a) * k;
export const pas = (t, a, b) => cl((t - a) / (b - a));
export const io = (x) => {
  x = cl(x);
  return x * x * (3 - 2 * x);
};
export const io3 = (x) => {
  x = cl(x);
  return x < 0.5 ? 4 * x ** 3 : 1 - (2 - 2 * x) ** 3 / 2;
};
export const iese = (x) => 1 - (1 - cl(x)) ** 3;
export const iese5 = (x) => 1 - (1 - cl(x)) ** 5;
export const intra = (x) => cl(x) ** 3;
export const arc = (t, w = 13, z = 0.75) => {
  if (t <= 0) return 0;
  const q = Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * t) * (Math.cos(q * w * t) + (z / q) * Math.sin(q * w * t));
};
export const zar = (n) => {
  const s = Math.sin(n * 127.1 + 11.7) * 43758.5453;
  return s - Math.floor(s);
};
export const rgba = (hex, a) => {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`;
};

// auriu vertical, pentru litere scrise pe canvas
export const auriu = (x, sus, jos) => {
  const g = x.createLinearGradient(0, sus, 0, jos);
  g.addColorStop(0, C.aurSus);
  g.addColorStop(0.48, C.aur);
  g.addColorStop(1, C.aurJos);
  return g;
};

// ---- GLSL comun
export const ZGOMOT = `
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*vn(p); p=p*2.03+17.1; a*=.5; } return s; }`;
// lumina de sus: conul de spot prin ceață ușoară. p: 0..1, cu y în sus
export const SPOT = `
float spot(vec2 p, float t, float lat, vec2 varf){ vec2 d=p-varf; d.x*=${(W / H).toFixed(4)}; float ad=max(-d.y,.001), k=abs(d.x)/ad; float con=smoothstep(lat*1.25,lat*.05,k)*smoothstep(1.02,.0,ad)*smoothstep(1.3,.2,ad); float c=fbm(vec2(p.x*3.2+t*.05,p.y*2.1-t*.09))*.75+fbm(vec2(p.x*9.-t*.08,p.y*5.+t*.05))*.35; return con*(.30+1.05*c*c+.25*c); }`;

const PLIN = 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }';
const patrat = new T.PlaneGeometry(2, 2),
  camera2 = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
export class Ecran {
  // un dreptunghi pe tot ecranul, cu shaderul lui
  constructor(frag, uniforms = {}, opt = {}) {
    this.m = new T.ShaderMaterial({
      vertexShader: PLIN,
      fragmentShader: frag,
      uniforms,
      depthTest: false,
      depthWrite: false,
      toneMapped: false,
      ...opt,
    });
    this.s = new T.Scene();
    this.s.add(new T.Mesh(patrat, this.m));
    this.u = uniforms;
  }
  desen(r, tinta = null) {
    r.setRenderTarget(tinta);
    r.render(this.s, camera2);
    r.setRenderTarget(null);
  }
}
export const renderer = (gl) => {
  const r = new T.WebGLRenderer({ canvas: gl, antialias: true, alpha: true, preserveDrawingBuffer: true });
  r.setPixelRatio(1);
  r.setSize(W, H, false);
  r.autoClear = false;
  r.toneMapping = T.NoToneMapping;
  r.outputColorSpace = T.LinearSRGBColorSpace;
  return r;
}; // culorile se scriu direct în sRGB

// fundalul gol: noapte, cu spotul aprins cât spune `lum`
export class Fundal {
  constructor() {
    this.e = new Ecran(
      `varying vec2 u; uniform float t,lum,lat; ${ZGOMOT}${SPOT}
    void main(){ vec3 c=mix(vec3(.0135,.0165,.0225),vec3(.026,.034,.047),smoothstep(0.,1.,u.y)*.8); float s=spot(u,t,lat,vec2(.5,1.13)); c+=vec3(.50,.565,.65)*s*lum*.60; c+=(h21(u*vec2(1080.,1920.)+t)-.5)/255.; gl_FragColor=vec4(c,1.); }`,
      { t: { value: 0 }, lum: { value: 1 }, lat: { value: 0.42 } },
    );
  }
  desen(r, t, lum = 1, lat = 0.42) {
    this.e.u.t.value = t;
    this.e.u.lum.value = lum;
    this.e.u.lat.value = lat;
    this.e.desen(r);
  }
}

// granulația și marginile întunecate: ultimul strat, la fel peste tot
let gran;
export const finisaj = (x, n, forta = 1) => {
  const g = x.createRadialGradient(W / 2, H * 0.47, 640, W / 2, H * 0.5, 1230);
  g.addColorStop(0, rgba(C.noapte, 0));
  g.addColorStop(1, rgba(C.noapte, 0.5 * forta));
  x.save();
  x.fillStyle = g;
  x.fillRect(0, 0, W, H);
  if (!gran) {
    gran = document.createElement('canvas');
    gran.width = gran.height = 512;
    const k = gran.getContext('2d'),
      d = k.createImageData(512, 512);
    for (let i = 0; i < d.data.length; i += 4) {
      const v = 128 + (zar(i * 0.37) - 0.5) * 130;
      d.data[i] = d.data[i + 1] = d.data[i + 2] = v;
      d.data[i + 3] = 255;
    }
    k.putImageData(d, 0, 0);
  }
  x.globalCompositeOperation = 'overlay';
  x.globalAlpha = 0.1;
  const a = Math.floor(zar(n) * 512),
    b = Math.floor(zar(n + 9) * 512);
  for (let i = -1; i < 3; i++) for (let j = -1; j < 5; j++) x.drawImage(gran, i * 512 + a, j * 512 + b);
  x.restore();
};

// ---- metalul S&T: orice formă plină (monogramă sau cuvânt) devine literă turnată, cu muchii teșite și urme de șlefuire.
// Adâncimea se scoate din distanța până la contur, deci merge pe orice font, fără modele 3D.
const INF = 1e20;
const edt1 = (f, o, pas_, n, d, v, z) => {
  let k = 0;
  v[0] = 0;
  z[0] = -INF;
  z[1] = INF;
  for (let q = 0; q < n; q++) d[q] = f[o + q * pas_];
  for (let q = 1; q < n; q++) {
    let s;
    do {
      const r = v[k];
      s = (d[q] - d[r] + q * q - r * r) / (q - r) / 2;
    } while (s <= z[k] && --k > -1);
    k++;
    v[k] = q;
    z[k] = s;
    z[k + 1] = INF;
  }
  k = 0;
  for (let q = 0; q < n; q++) {
    while (z[k + 1] < q) k++;
    const r = v[k];
    f[o + q * pas_] = d[r] + (q - r) * (q - r);
  }
};
const edt = (g, w, h) => {
  const m = Math.max(w, h),
    d = new Float64Array(m),
    v = new Int32Array(m),
    z = new Float64Array(m + 1);
  for (let x = 0; x < w; x++) edt1(g, x, w, h, d, v, z);
  for (let y = 0; y < h; y++) edt1(g, y * w, 1, w, d, v, z);
};
const netezit = (r, w, h, ture) => {
  let a = r.slice(),
    t = new Float32Array(w * h);
  const K = [0.0625, 0.25, 0.375, 0.25, 0.0625];
  for (let g = 0; g < ture; g++) {
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        let s = 0;
        for (let k = -2; k < 3; k++) s += K[k + 2] * a[y * w + Math.min(w - 1, Math.max(0, x + k))];
        t[y * w + x] = s;
      }
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        let s = 0;
        for (let k = -2; k < 3; k++) s += K[k + 2] * t[Math.min(h - 1, Math.max(0, y + k)) * w + x];
        a[y * w + x] = s;
      }
  }
  return a;
};
export const distante = (cv) => {
  const w = cv.width,
    h = cv.height,
    D = cv.getContext('2d').getImageData(0, 0, w, h).data,
    i = new Float64Array(w * h),
    o = new Float64Array(w * h);
  for (let p = 0; p < w * h; p++) {
    const a = D[p * 4 + 3] / 255;
    o[p] = a >= 1 ? 0 : a <= 0 ? INF : Math.max(0, 0.5 - a) ** 2;
    i[p] = a >= 1 ? INF : a <= 0 ? 0 : Math.max(0, a - 0.5) ** 2;
  }
  edt(o, w, h);
  edt(i, w, h);
  const r = new Float32Array(w * h);
  for (let p = 0; p < w * h; p++) r[p] = Math.sqrt(i[p]) - Math.sqrt(o[p]);
  return [netezit(r, w, h, 1), netezit(r, w, h, 7), maxim(r, w, h, 9)];
};
// cât de groasă e litera în jurul fiecărui punct (cea mai mare adâncime din vecinătate)
const maxim = (r, w, h, R) => {
  const t = new Float32Array(w * h),
    o = new Float32Array(w * h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      let m = -1e9;
      for (let k = -R; k <= R; k++) {
        const X = x + k;
        if (X >= 0 && X < w) m = Math.max(m, r[y * w + X]);
      }
      t[y * w + x] = m;
    }
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      let m = -1e9;
      for (let k = -R; k <= R; k++) {
        const Y = y + k;
        if (Y >= 0 && Y < h) m = Math.max(m, t[Y * w + x]);
      }
      o[y * w + x] = m;
    }
  return netezit(o, w, h, 2);
};
export class Metal {
  // deseneaza(ctx): umple forma în unități; [x0,y0,w,h]: cutia ei; rez: pixeli pe unitate în harta de adâncime; tesit: lățimea muchiei
  constructor(deseneaza, [x0, y0, w, h], { rez = 1, tesit = 14, gros = 7 } = {}) {
    const P = 40,
      cw = Math.ceil((w + 2 * P) * rez),
      ch = Math.ceil((h + 2 * P) * rez),
      c = document.createElement('canvas');
    c.width = cw;
    c.height = ch;
    const x = c.getContext('2d', { willReadFrequently: true });
    x.scale(rez, rez);
    x.translate(P - x0, P - y0);
    x.fillStyle = '#fff';
    deseneaza(x);
    const [r, r2, r3] = distante(c),
      H16 = new Uint16Array(cw * ch * 4);
    for (let i = 0; i < r.length; i++) {
      H16[4 * i] = T.DataUtils.toHalfFloat(cl(r[i] / rez, -200, 200));
      H16[4 * i + 1] = T.DataUtils.toHalfFloat(cl(r2[i] / rez, -200, 200));
      H16[4 * i + 2] = T.DataUtils.toHalfFloat(cl(r3[i] / rez, -200, 200));
    }
    const tx = new T.DataTexture(H16, cw, ch, T.RGBAFormat, T.HalfFloatType);
    tx.minFilter = tx.magFilter = T.LinearFilter;
    tx.needsUpdate = true;
    this.c = [x0 - P, y0 - P, w + 2 * P, h + 2 * P];
    this.lat = w;
    this.e = new Ecran(
      `varying vec2 u; uniform sampler2D d; uniform vec4 cutie; uniform vec2 loc; uniform float k,front,luciu,lum,tes,gros,cald; ${ZGOMOT}
      float D(vec2 p){ vec2 q=(p-cutie.xy)/cutie.zw; if(q.x<0.||q.y<0.||q.x>1.||q.y>1.) return -99.; return texture2D(d,q).r; }
      float N(vec2 p){ return texture2D(d,(p-cutie.xy)/cutie.zw).g; }
      void main(){ vec2 px=vec2(u.x*${W}.,(1.-u.y)*${H}.), p=(px-loc)/k; float dd=D(p), m=1./k; float ax=p.x+(p.y-500.)*.26, viz=smoothstep(front+24.,front-24.,ax);
        float a=smoothstep(-.6*m,.6*m,dd); float lateral=0.; for(int i=1;i<=6;i++) lateral=max(lateral,smoothstep(-.6*m,.6*m,D(p-vec2(.28,1.)*gros*float(i)/6.)));
        if((a+lateral)*viz<.004) discard;
        vec2 e=vec2(2.4,0.), g=vec2(N(p+e.xy)-N(p-e.xy),N(p+e.yx)-N(p-e.yx))/(2.*e.x); float cr=clamp(length(g),0.,1.); g/=max(length(g),1e-3);
        float te=min(tes,max(1.,texture2D(d,clamp((p-cutie.xy)/cutie.zw,0.,1.)).b*.46)); float muchie=1.-smoothstep(te*.78,te,dd); vec3 n=normalize(vec3(-g.x,g.y,mix(3.2,.86,muchie*cr)));      // y în sus
        vec2 q=vec2(p.x*.93+p.y*.36,p.y*.93-p.x*.36); float per=vn(vec2(q.x*.55,q.y*.014))*.55+vn(vec2(q.x*1.5,q.y*.03))*.45-.5; float y=(p.y-cutie.y)/cutie.w;
        float l1=max(dot(n,normalize(vec3(-.55,.78,.42))),0.), l2=max(dot(n,normalize(vec3(.85,-.25,.40))),0.), l3=max(dot(n,normalize(vec3(-.9,-.3,.35))),0.);
        float b=.10+1.02*pow(l1,1.7)+.36*pow(l2,3.)+.30*pow(l3,3.);
        float f=.650+.15*sin(y*5.6+.95+p.x*.0011)+.10*smoothstep(.55,0.,y)+per*.15; float l=mix(f,b,muchie);
        l+=.30*exp(-pow((dd-te*.92)/(te*.085+.35*m),2.))*(.35+.65*l1); l*=mix(.70,1.,smoothstep(0.,1.2*m+.6,dd));
        vec3 jos=vec3(.225,.180,.130),mij=vec3(.80,.725,.610),sus=vec3(.99,.965,.915); vec3 c=l<.62?mix(jos*.45,mij*.90,smoothstep(0.,.62,l)):mix(mij*.90,sus,smoothstep(.62,1.12,l));
        float s=exp(-pow((ax-luciu)/105.,2.)); c+=vec3(1.,.955,.87)*s*(.50+.55*l); c+=vec3(1.,.93,.80)*exp(-pow((ax-front)/20.,2.))*.9;
        vec3 cl2=mix(vec3(.10,.075,.05),vec3(.36,.28,.19),.5+.5*sin(p.x*.012+1.)); c=mix(cl2,c,a); float al=max(a,lateral)*viz; gl_FragColor=vec4(min(c*lum,vec3(1.))*al,al); }`,
      {
        d: { value: tx },
        cutie: { value: new T.Vector4(...this.c) },
        loc: { value: new T.Vector2() },
        k: { value: 1 },
        front: { value: 1e4 },
        luciu: { value: -1e4 },
        lum: { value: 1 },
        tes: { value: tesit },
        gros: { value: gros },
        cald: { value: 0 },
      },
      { transparent: true, premultipliedAlpha: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor },
    );
  }
  // x, y: unde cade originea unităților pe ecran; k: pixeli pe unitate; front, luciu: în unități, de la stânga la dreapta
  desen(r, { x, y, k, front = 1e4, luciu = -1e4, lum = 1 }, tinta = null) {
    const u = this.e.u;
    u.loc.value.set(x, y);
    u.k.value = k;
    u.front.value = front;
    u.luciu.value = luciu;
    u.lum.value = lum;
    this.e.desen(r, tinta);
  }
}

// ---- monograma: contururile din monograma.json
const NS = 'http://www.w3.org/2000/svg';
export class Monograma {
  constructor(d) {
    this.d = d;
    this.p = {};
    for (const [k, cale] of Object.entries(d.litere))
      this.p[k] = cale.split(/(?=M)/).map((c) => {
        const e = document.createElementNS(NS, 'path');
        e.setAttribute('d', c);
        return [new Path2D(c), e.getTotalLength()];
      });
    const L = d.latime / 2;
    this.m = new Metal((x) => Object.values(d.litere).forEach((c) => x.fill(new Path2D(c), 'evenodd')), [-L, -20, 2 * L, 1050]);
  }
  // cx, cy: mijlocul desenului pe ecran; k: pixeli pe unitate
  desen(r, { cx, cy, k, ...o }) {
    this.m.desen(r, { x: cx, y: cy - 500 * k, k, ...o });
  }
  contur(x, { cx, cy, k, p, al = 1, gros = 1.6, cul = C.aurSus }) {
    x.save();
    x.translate(cx, cy - 500 * k);
    x.scale(k, k);
    x.lineWidth = gros / k;
    x.strokeStyle = cul;
    x.globalAlpha = al;
    x.lineJoin = 'round';
    for (const L of Object.values(this.p))
      for (const [c, l] of L) {
        x.setLineDash([l * p, l + 10]);
        x.stroke(c);
      }
    x.restore();
  }
}

// ---- desenul din spatele monogramei: compasul, cercurile, axele, caroiajul. Unități: poza de profil (1080×1080), cu mijlocul în 0,0
const linie = (x, a, b, c, d, p) => {
  if (p <= 0) return;
  x.beginPath();
  const mx = (a + c) / 2,
    my = (b + d) / 2;
  x.moveTo(mix(mx, a, p), mix(my, b, p));
  x.lineTo(mix(mx, c, p), mix(my, d, p));
  x.stroke();
};
const cerc = (x, a, b, r, p, de = -Math.PI / 2) => {
  if (p <= 0) return;
  x.beginPath();
  x.arc(a, b, r, de - Math.PI * p, de + Math.PI * p);
  x.stroke();
};
export const compas = (x, { cx, cy, s, t, al = 1 }) => {
  // t: secunde de când începe desenul; tot desenul durează ~1 s
  const e = (a, b) => io3(pas(t, a, b));
  x.save();
  x.translate(cx, cy);
  x.scale(s, s);
  x.lineCap = 'round';
  const alb = (a) => {
      x.strokeStyle = rgba(C.hartie, a * al);
    },
    aur = (a) => {
      x.strokeStyle = rgba(C.aur, a * al);
    };
  x.lineWidth = 1.25 / s;
  const gp = e(0.45, 1.05);
  if (gp > 0) {
    x.save();
    x.beginPath();
    x.arc(0, 0, 262, 0, 7);
    x.clip();
    x.beginPath();
    x.rect(40, -165, 235 * gp, 330);
    x.clip();
    alb(0.13);
    x.beginPath();
    for (let i = 40; i <= 275; i += 9.6) {
      x.moveTo(i, -165);
      x.lineTo(i, 165);
    }
    for (let j = -165; j <= 165; j += 9.6) {
      x.moveTo(40, j);
      x.lineTo(275, j);
    }
    x.stroke();
    x.restore();
  }
  alb(0.5);
  x.lineWidth = 1.5 / s;
  cerc(x, 0, 0, 275, e(0, 0.7));
  alb(0.36);
  cerc(x, 0, 0, 263, e(0.06, 0.78));
  x.lineWidth = 1.2 / s;
  aur(0.34);
  cerc(x, -232, -5, 145, e(0.22, 0.85), Math.PI);
  alb(0.26);
  cerc(x, -4, -238, 145, e(0.16, 0.8));
  aur(0.3);
  cerc(x, 0, 214, 167, e(0.28, 0.95), Math.PI / 2);
  alb(0.3);
  cerc(x, 0, -188, 92, e(0.2, 0.8));
  cerc(x, 0, 180, 92, e(0.26, 0.88), Math.PI / 2);
  x.lineWidth = 1.5 / s;
  aur(0.62);
  linie(x, 0, -242, 0, 315, e(0, 0.55));
  alb(0.42);
  linie(x, -315, 0, 315, 0, e(0.05, 0.6));
  x.lineWidth = 1.2 / s;
  alb(0.34);
  linie(x, -272, -272, -40, -45, e(0.2, 0.75));
  aur(0.55);
  linie(x, 290, -290, 50, -50, e(0.24, 0.8));
  alb(0.3);
  linie(x, -272, 272, -110, 110, e(0.28, 0.85));
  linie(x, 195, 195, 272, 272, e(0.3, 0.85));
  linie(x, -20, -181, 322, -181, e(0.3, 0.8));
  linie(x, -300, 181, -200, 181, e(0.36, 0.85));
  linie(x, 40, 181, 290, 181, e(0.36, 0.85));
  linie(x, -59, -225, -59, -40, e(0.3, 0.8));
  linie(x, 286, -220, 286, -50, e(0.34, 0.85));
  linie(x, -258, 0, -258, 230, e(0.34, 0.85));
  linie(x, 0, -276, 168, -276, e(0.2, 0.7));
  const c = e(0, 0.35);
  if (c > 0) {
    alb(0.62 * c);
    x.lineWidth = 1.4 / s;
    x.beginPath();
    x.arc(0, -318, 11, 0, 7);
    x.stroke();
    x.strokeRect(-3, -344, 6, 14);
    const d = mix(4, 38, c);
    for (const z of [-1, 1]) {
      x.beginPath();
      x.moveTo(z * 5, -308);
      x.lineTo(z * d, -228);
      x.moveTo(z * 9, -311);
      x.lineTo(z * (d + 1), -240);
      x.stroke();
    }
  }
  x.restore();
};

// steaua de lumină de pe colțul lui T
export const stea = (x, a, b, r, al) => {
  if (al <= 0) return;
  x.save();
  x.globalCompositeOperation = 'lighter';
  const g = x.createRadialGradient(a, b, 0, a, b, r * 0.5);
  g.addColorStop(0, `rgba(255,250,238,${0.95 * al})`);
  g.addColorStop(0.12, `rgba(255,240,212,${0.5 * al})`);
  g.addColorStop(0.45, `rgba(244,225,190,${0.12 * al})`);
  g.addColorStop(1, 'rgba(244,225,190,0)');
  x.fillStyle = g;
  x.fillRect(a - r, b - r, 2 * r, 2 * r);
  for (const [dx, dy, l] of [
    [1, 0, 1],
    [0, 1, 1.25],
  ]) {
    const L = r * l,
      q = x.createLinearGradient(a - dx * L, b - dy * L, a + dx * L, b + dy * L);
    q.addColorStop(0, 'rgba(255,246,228,0)');
    q.addColorStop(0.5, `rgba(255,250,240,${0.95 * al})`);
    q.addColorStop(1, 'rgba(255,246,228,0)');
    x.fillStyle = q;
    x.beginPath();
    x.moveTo(a - dx * L, b - dy * L);
    x.lineTo(a + dy * 2.6, b + dx * 2.6);
    x.lineTo(a + dx * L, b + dy * L);
    x.lineTo(a - dy * 2.6, b - dx * 2.6);
    x.fill();
  }
  x.restore();
};

// ---- finalul S&T: se aprinde spotul, compasul desenează, literele se luminează. ~2,6 s
export class Final {
  constructor(r, date, nume = null) {
    this.r = r;
    this.f = new Fundal();
    this.m = new Monograma(date);
    this.nume = nume;
  }
  desen(x, gl, t, { cy = 930, s = 1.2, intra = 0.28 } = {}) {
    const r = this.r,
      z = mix(1, 1.045, io(t / 2.8)),
      S = s * z,
      k = 0.36417 * S,
      cx = W / 2 + 12.1 * S,
      L = 751,
      sp = iese(pas(t, 0.02, intra)) * (1 - 0.22 * Math.exp(-Math.pow((t - 0.16) / 0.035, 2)));
    const g = pas(t, 0.72, 1.22),
      front = mix(-L - 330, L + 60, io(g)),
      luciu = t < 1.3 ? -1e4 : mix(-L - 500, L + 500, io(pas(t, 1.32, 1.95)));
    r.setClearColor(0, 0);
    r.clear();
    this.f.desen(r, t + 3, sp);
    x.drawImage(gl, 0, 0);
    compas(x, { cx: W / 2, cy, s: S, t: t - 0.06, al: mix(1, 0.82, pas(t, 1.1, 1.6)) });
    if (this.nume) return this.cuNume(x, gl, t, { cy, S });
    r.clear();
    this.m.desen(r, { cx, cy, k, front, luciu, lum: 1 });
    umbra(x, gl, S);
    x.drawImage(gl, 0, 0);
    aura(x, gl, 0.55 + 0.35 * Math.exp(-Math.pow((t - 1.62) / 0.25, 2)));
    const c = io(pas(t, 0.22, 0.95)),
      al = 1 - pas(t, 0.95, 1.2);
    if (al > 0 && c > 0) this.m.contur(x, { cx, cy, k, p: c, al: 0.9 * al, gros: 1.7 });
    const u = t - 1.72;
    if (u > 0)
      stea(
        x,
        cx + 744 * k,
        cy - 500 * k + 6 * k,
        150 * S * (1 + 0.25 * u),
        Math.exp(-Math.pow((u - 0.16) / 0.15, 2)) + 0.16 * Math.exp(-u * 2.2) * cl(u / 0.1),
      );
  }
  // același final, cu numele altei firme în locul monogramei
  cuNume(x, gl, t, { cy, S }) {
    const r = this.r,
      M = this.nume,
      [a, s, w, h] = M.cutie,
      k = (Math.min(900 / w, 0.42) * S) / 1.2,
      px = W / 2 - (a + w / 2) * k,
      py = cy - (s + h / 2) * k,
      g = pas(t, 0.72, 1.22);
    r.clear();
    M.metal.desen(r, { x: px, y: py, k, front: mix(-300, w + 400, io(g)), luciu: t < 1.3 ? -1e4 : mix(-500, w + 700, io(pas(t, 1.32, 1.95))) });
    umbra(x, gl, S * 1.6);
    x.drawImage(gl, 0, 0);
    aura(x, gl, 0.5);
    const c = io(pas(t, 0.22, 0.95)),
      al = 1 - pas(t, 0.95, 1.2);
    if (al > 0 && c > 0) M.contur(x, px, py, k, c, { al: 0.9 * al, gros: 1.7 });
  }
}
// lumina care se revarsă din părțile foarte luminoase
let mic;
export const aura = (x, gl, al = 0.6, prag = 2.4) => {
  if (!mic) {
    mic = document.createElement('canvas');
    mic.width = W / 4;
    mic.height = H / 4;
  }
  const m = mic.getContext('2d');
  m.globalCompositeOperation = 'source-over';
  m.fillStyle = '#000';
  m.fillRect(0, 0, W / 4, H / 4);
  m.filter = `brightness(.6) contrast(${prag}) saturate(.35)`;
  m.drawImage(gl, 0, 0, W / 4, H / 4);
  m.filter = 'none';
  x.save();
  x.globalCompositeOperation = 'lighter';
  x.globalAlpha = al * 0.5;
  x.filter = 'blur(14px)';
  x.drawImage(mic, 0, 0, W, H);
  x.globalAlpha = al * 0.32;
  x.filter = 'blur(46px)';
  x.drawImage(mic, 0, 0, W, H);
  x.restore();
};
const umbra = (x, gl, S) => {
  x.save();
  x.globalAlpha = 0.6;
  x.filter = `brightness(0) blur(${(5 * S).toFixed(1)}px)`;
  x.drawImage(gl, 3 * S, 5 * S);
  x.restore();
};
