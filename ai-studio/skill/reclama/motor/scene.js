// Scenele S&T. Fiecare primește timpul ei (u, în secunde) și desenează tot cadrul; nimic nu ține minte ce a fost înainte.
import * as T from 'three';
import { FontLoader } from 'three/addons/loaders/FontLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import {
  W,
  H,
  FPS,
  C,
  FONT,
  cl,
  mix,
  pas,
  io,
  io3,
  iese,
  iese5,
  intra,
  arc,
  zar,
  rgba,
  auriu,
  ZGOMOT,
  SPOT,
  Ecran,
  Metal,
  Monograma,
  Fundal,
  Final,
  compas,
  aura,
  finisaj,
  stea,
} from '/m/st.js';

// ---- imagini, cu memorie scurtă
const mem = new Map();
export const imagine = (url) => {
  if (mem.has(url)) {
    const v = mem.get(url);
    mem.delete(url);
    mem.set(url, v);
    return v;
  }
  const im = new Image();
  im.src = url;
  const p = im.decode().then(
    () => im,
    () => {
      throw new Error('nu găsesc ' + url);
    },
  );
  mem.set(url, p);
  if (mem.size > 14) mem.delete(mem.keys().next().value);
  return p;
};
const textura = () => {
  const t = new T.Texture();
  t.minFilter = t.magFilter = T.LinearFilter;
  t.generateMipmaps = false;
  t.colorSpace = T.NoColorSpace;
  return t;
};

// ---- o filmare așezată pe ecran. inalt: cât de înaltă e pe ecran (1920 = tot ecranul); centru: punctul din filmare care cade la (540, fy)
export class Film {
  constructor(d) {
    Object.assign(this, { inalt: 1920, centru: [0.5, 0.5], fy: 960, n: 1, sus: 340, jos: 260, spre: 1.06 }, d);
    this.tF = textura();
    this.tL = textura();
    this.u = {
      tF: { value: this.tF },
      tL: { value: this.tL },
      src: { value: new T.Vector2(this.w, this.h) },
      poz: { value: new T.Vector4() },
      fade: { value: new T.Vector2(this.sus, this.jos) },
      t: { value: 0 },
      lum: { value: 1 },
      expu: { value: 1 },
      pal: { value: this.pal ? 1 : 0 },
    };
  }
  async masoara() {
    const c = document.createElement('canvas');
    c.width = 96;
    c.height = 54;
    const x = c.getContext('2d', { willReadFrequently: true }),
      v = [];
    for (const q of [0.1, 0.5, 0.9]) {
      x.drawImage(await imagine(`${this.dir}/f/${String(1 + Math.floor(q * (this.n - 1))).padStart(4, '0')}.jpg`), 0, 0, 96, 54);
      const d = x.getImageData(0, 0, 96, 54).data;
      for (let i = 0; i < d.length; i += 4) v.push((d[i] * 0.2126 + d[i + 1] * 0.7152 + d[i + 2] * 0.0722) / 255);
    }
    v.sort((a, b) => a - b);
    const p = v[Math.floor(v.length * 0.93)],
      md = v.reduce((a, b) => a + b, 0) / v.length;
    this.u.expu.value = cl(Math.min(0.66 / p, 0.34 / md), 0.5, 1.5) * (this.lumina || 1);
  }
  k(u) {
    return cl(Math.round((u + (this.dupa || 0)) * FPS), 0, this.n - 1);
  }
  centrul(u) {
    const c = this.centru;
    if (typeof c[0] === 'number') return c;
    let i = 0;
    while (i < c.length - 2 && u > c[i + 1][0]) i++;
    const a = c[i],
      b = c[i + 1] || a,
      k = io(pas(u, a[0], b[0] === a[0] ? a[0] + 1 : b[0]));
    return [mix(a[1], b[1], k), mix(a[2], b[2], k)];
  }
  async pune(u, dur = 2.5, linii = false) {
    const nr = String(this.k(u) + 1).padStart(4, '0');
    const [f, l] = await Promise.all([imagine(`${this.dir}/f/${nr}.jpg`), linii ? imagine(`${this.dir}/d/${nr}.jpg`) : null]);
    if (this.tF.image !== f) {
      this.tF.image = f;
      this.tF.needsUpdate = true;
    }
    if (l && this.tL.image !== l) {
      this.tL.image = l;
      this.tL.needsUpdate = true;
    }
    const z = mix(1, this.spre, cl((u + (this.dupa || 0)) / (this.tot || dur))),
      s = Math.max(this.inalt / this.h, W / this.w) * z;
    let [cx, cy] = this.centrul(u + (this.dupa || 0));
    const lw = W / 2 / s / this.w;
    cx = cl(cx, lw, 1 - lw);
    this.s = s;
    let fy = this.fy;
    if (this.h * s >= H - 1 && !this.liber) fy = cl(fy, H - (1 - cy) * this.h * s, cy * this.h * s);
    this.u.poz.value.set(cx * this.w, cy * this.h, fy, s);
    this.u.t.value = u;
    return this;
  }
}
const FILM = `varying vec2 u; uniform sampler2D tF,tL; uniform vec2 src,fade; uniform vec4 poz; uniform float t,lum,expu,pal; ${ZGOMOT}${SPOT}
  vec3 paleta(vec3 s){ vec3 l=pow(s,vec3(2.2)); float m=max(l.r,max(l.g,l.b)), L=dot(l,vec3(.36,.40,.24)); float d=(l.r-l.b)/(m+.012), g=smoothstep(.16,.42,l.g/(l.r+.004)), w=mix(smoothstep(.05,.34,d),smoothstep(.10,.95,d),g);
  vec3 cald=mix(vec3(l.r*1.04,l.g*.90+max(l.b-l.g,0.)*.22,l.b*.55-max(l.b-l.g,0.)*.45), L*vec3(1.22,1.00,.70), g*.85); return pow(mix(L*vec3(.90,.99,1.10),cald,w)*1.5,vec3(1.14)); }
  vec2 px(){ return vec2(u.x*${W}.,(1.-u.y)*${H}.); }
  vec2 laSursa(vec2 p){ return (poz.xy+(p-vec2(${W / 2}.,poz.z))/poz.w)/src; }
  float margine(vec2 p){ float a=poz.z-poz.y*poz.w,b=a+src.y*poz.w; float s=a>1.?smoothstep(a+4.,a+fade.x,p.y):1., j=b<${H - 1}.?smoothstep(b-4.,b-fade.y,p.y):1.; return s*s*j; }
  vec3 grad(vec3 c, vec2 p){ float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,mix(.55,.90,smoothstep(.03,.45,l))); c=pow(max(c,0.),vec3(.90)); c=c*c*(3.-2.*c)*.55+c*.45; c*=mix(vec3(.80,.92,1.10),vec3(1.045,1.0,.925),smoothstep(.04,.5,l)); c=mix(vec3(.018,.023,.032),c,smoothstep(-.02,.16,l)*.94+.06); return c; }
  vec3 noapte(vec2 p){ return mix(vec3(.0135,.0165,.0225),vec3(.026,.034,.047),(1.-p.y/${H}.)*.8); }
  vec3 real(vec2 p){ vec2 q=laSursa(p); vec3 o=texture2D(tF,vec2(q.x,1.-q.y)).rgb*expu, c=pal>.5?pow(1.-exp(-1.9*paleta(o)),vec3(.70)):grad(o,p); vec2 d=(p-vec2(${W / 2}.,poz.z))/vec2(900.,1050.); c*=mix(1.10,.62,smoothstep(.15,1.15,length(d))); return mix(noapte(p),c*lum,margine(p)); }
  float caroiaj(vec2 p, float pasul, float gr){ vec2 g=abs(fract(p/pasul-.5)-.5)*pasul; return 1.-smoothstep(gr*.5,gr*.5+1.,min(g.x,g.y)); }
  float linii(vec2 p){ float b=floor(t*9.); vec2 w=vec2(vn(p*.013+b*7.1),vn(p*.013+b*3.7+40.))-.5; vec2 q=laSursa(p+w*3.2); if(q.x<0.||q.x>1.||q.y<0.||q.y>1.) return 0.; float l=texture2D(tL,vec2(q.x,1.-q.y)).r; l=clamp(l*1.95-.06,0.,1.); return l*(.62+.62*vn(p*.55+b*11.))*margine(p); }
  vec3 plansa(vec2 p, float al){ vec3 c=noapte(p)*1.25+vec3(.006,.009,.014); c+=vec3(.55,.66,.80)*(caroiaj(p-vec2(${W / 2}.,960.),24.,1.)*.022+caroiaj(p-vec2(${W / 2}.,960.),120.,1.2)*.055)*al; return c; }
  vec3 creion(float l){ return mix(vec3(.60,.69,.80),vec3(.95,.97,1.),l)*l; }`;

// ---- cuvinte mari din conturul Bodoni: pot fi trase cu creionul sau turnate în aur
let BOD;
export const fontMare = async () => {
  BOD = await (await fetch('/m/bodoni.json')).json();
};
const masor = document.createElement('canvas').getContext('2d');
const glifa = (g, x0) => {
  const a = g.o.trim().split(/\s+/);
  let i = 0,
    d = '',
    X = 0,
    Y = 0;
  const n = () => +a[i++];
  while (i < a.length) {
    const c = a[i++];
    if (c === 'm') {
      if (d) d += 'Z';
      X = n();
      Y = n();
      d += `M${x0 + X} ${-Y}`;
    } else if (c === 'l') {
      X = n();
      Y = n();
      d += `L${x0 + X} ${-Y}`;
    } else if (c === 'q') {
      const x = n(),
        y = n(),
        x1 = n(),
        y1 = n();
      d += `Q${x0 + x1} ${-y1} ${x0 + x} ${-y}`;
    } else if (c === 'b') {
      const x = n(),
        y = n(),
        x1 = n(),
        y1 = n(),
        x2 = n(),
        y2 = n();
      d += `C${x0 + x1} ${-y1} ${x0 + x2} ${-y2} ${x0 + x} ${-y}`;
    }
  }
  return d ? d + 'Z' : '';
};
export class Cuvant {
  // unități: 1000 = mărimea fontului; baza literelor la y = 0
  constructor(text) {
    this.text = text;
    const e = 1000 / BOD.resolution;
    masor.font = '600 1000px Bodoni';
    masor.fontKerning = 'normal';
    this.lit = [];
    [...text].forEach((c, i, L) => {
      const g = BOD.glyphs[c];
      if (!g) {
        if (c.trim()) throw new Error(`Litera „${c}” lipsește din fontul mare. Folosește litere, cifre și . , ! ?`);
        return;
      }
      const x0 = masor.measureText(L.slice(0, i + 1).join('')).width - masor.measureText(c).width;
      const d = glifa(g, x0 / e);
      if (d) this.lit.push(d);
    });
    this.e = e;
    this.lat = masor.measureText(text).width;
    let a = 1e9,
      b = -1e9,
      s = 1e9,
      j = -1e9;
    const NS = 'http://www.w3.org/2000/svg';
    this.cai = [];
    for (const d of this.lit)
      for (const c of d.split(/(?=M)/)) {
        const p = document.createElementNS(NS, 'path');
        p.setAttribute('d', c);
        this.cai.push([new Path2D(c), p.getTotalLength()]);
        for (const m of c.matchAll(/(-?[\d.]+) (-?[\d.]+)/g)) {
          a = Math.min(a, m[1] * e);
          b = Math.max(b, m[1] * e);
          s = Math.min(s, m[2] * e);
          j = Math.max(j, m[2] * e);
        }
      }
    this.cutie = [a, s, b - a, j - s];
  }
  // liniile foarte subțiri din Bodoni dispar pe telefon: la mărimea k, orice linie trebuie să aibă cel puțin vreo 6 pixeli
  intareste(k) {
    this.plus = Math.max(0, 6.4 / k - 11);
    return this;
  }
  get metal() {
    return (this._m ||= new Metal(
      (x) => {
        x.scale(this.e, this.e);
        x.strokeStyle = '#fff';
        x.lineJoin = 'round';
        x.lineWidth = (this.plus || 0) / this.e;
        this.lit.forEach((d) => {
          const p = new Path2D(d);
          x.fill(p);
          if (this.plus) x.stroke(p);
        });
      },
      this.cutie,
      { rez: 1, tesit: 11, gros: 8 },
    ));
  }
  umple(x, px, py, k, cul) {
    x.save();
    x.translate(px, py);
    x.scale(k * this.e, k * this.e);
    x.fillStyle = cul;
    this.lit.forEach((d) => x.fill(new Path2D(d)));
    x.restore();
  }
  contur(x, px, py, k, p, { al = 1, gros = 2, cul = C.aurSus, treapta = 0.35 } = {}) {
    x.save();
    x.translate(px, py);
    const s = k * this.e;
    x.scale(s, s);
    x.lineWidth = gros / s;
    x.strokeStyle = cul;
    x.globalAlpha = al;
    x.lineJoin = 'round';
    const n = this.cai.length;
    this.cai.forEach(([c, l], i) => {
      const q = cl(p * (1 + treapta) - (treapta * i) / n);
      if (q <= 0) return;
      if (q < 1) x.setLineDash([l * q, l + 10]);
      else x.setLineDash([]);
      x.stroke(c);
    });
    x.restore();
  }
}

// ---- propoziția: „Azi e doar *aluat*.” Cuvântul dintre steluțe e cel mare; restul se citește înainte și după el
export class Fraza {
  constructor(text, { y = 366, latime = 880, max = 420, mic = 62, stanga = false } = {}) {
    const m = text.match(/^(.*?)\*(.+?)\*([.!?,…]?)(.*)$/s);
    if (!m) throw new Error(`Pune cuvântul important între steluțe: „${text}”`);
    this.text = text.replace(/\*/g, '');
    this.mic = mic;
    const rupe = (s) => {
      masor.font = `600 ${mic}px Manrope`;
      const L = [];
      let r = '';
      for (const w of s.trim().split(/\s+/).filter(Boolean)) {
        const q = r ? r + ' ' + w : w;
        if (masor.measureText(q).width > latime && r) {
          L.push(r);
          r = w;
        } else r = q;
      }
      if (r) L.push(r);
      return L;
    };
    this.sus = rupe(m[1]);
    this.josl = rupe(m[4]);
    this.mare = new Cuvant(m[2] + m[3]);
    const [a, s, w, h] = this.mare.cutie;
    this.k = Math.min(latime / w, max / 1000);
    this.mare.intareste(this.k);
    const lh = mic * 1.24;
    this.y0 = y;
    this.ySus = this.sus.map((_, i) => y + mic * 0.78 + i * lh);
    const yb = (this.sus.length ? this.ySus.at(-1) + mic * 0.36 : y) - s * this.k;
    this.yb = yb;
    this.x = stanga ? 90 - a * this.k : W / 2 - (a + w / 2) * this.k;
    this.yJos = this.josl.map((_, i) => yb + (s + h) * this.k + mic * 1.05 + i * lh);
    this.jos = this.josl.length ? this.yJos.at(-1) + mic * 0.3 : yb + (s + h) * this.k;
    this.stanga = stanga;
  }
  mici(x, u, { iesi = 1e9, cul = C.hartie } = {}) {
    x.save();
    x.font = `600 ${this.mic}px Manrope`;
    x.textBaseline = 'alphabetic';
    let nr = 0;
    const scrie = (L, Y, t0) =>
      L.forEach((r, i) => {
        const cv = r.split(' ');
        const lat = x.measureText(r).width;
        let X = this.stanga ? 90 : W / 2 - lat / 2;
        for (const w of cv) {
          const q = iese5(pas(u, t0 + nr * 0.055, t0 + nr * 0.055 + 0.42)) * (1 - io(pas(u, iesi, iesi + 0.16)));
          if (q > 0) {
            x.globalAlpha = q;
            x.shadowColor = 'rgba(0,0,0,.75)';
            x.shadowBlur = 26;
            x.shadowOffsetY = 3;
            x.fillStyle = cul;
            x.fillText(w, X, Y[i] + (1 - q) * 30);
            x.shadowBlur = 5;
            x.shadowOffsetY = 1;
            x.fillText(w, X, Y[i] + (1 - q) * 30);
          }
          X += x.measureText(w + ' ').width;
          nr++;
        }
      });
    scrie(this.sus, this.ySus, 0.06);
    nr = 0;
    scrie(this.josl, this.yJos, 0.5);
    x.restore();
  }
  // liniile de construcție ale cuvântului: linia de bază, linia de sus, marginile
  schele(x, p, al = 1) {
    if (p <= 0 || al <= 0) return;
    const [a, s, w, h] = this.mare.cutie,
      k = this.k,
      l = this.x + a * k,
      r = l + w * k,
      t = this.yb + s * k,
      b = this.yb;
    x.save();
    x.lineWidth = 1.3;
    x.strokeStyle = rgba(C.hartie, 0.3 * al);
    const L = (x0, y0, x1, y1, d) => {
      const q = io3(pas(p, d, d + 0.6));
      if (q <= 0) return;
      x.beginPath();
      x.moveTo(x0, y0);
      x.lineTo(mix(x0, x1, q), mix(y0, y1, q));
      x.stroke();
    };
    L(l - 60, b, r + 60, b, 0);
    L(r + 60, t, l - 60, t, 0.08);
    L(l, t - 46, l, b + 46, 0.16);
    L(r, b + 46, r, t - 46, 0.22);
    x.strokeStyle = rgba(C.aur, 0.42 * al);
    const y = b + 30,
      q = io3(pas(p, 0.4, 1));
    if (q > 0) {
      x.beginPath();
      x.moveTo(mix((l + r) / 2, l, q), y);
      x.lineTo(mix((l + r) / 2, r, q), y);
      if (q > 0.95)
        for (const e of [l, r]) {
          x.moveTo(e - 8, y + 8);
          x.lineTo(e + 8, y - 8);
        }
      x.stroke();
    }
    x.restore();
  }
}

const peBataie = (A, t, imp = 2) => {
  const b = (A.P.bataie || 0.5) / imp;
  return Math.max(1, Math.round(t / b)) * b;
};
export const curata = (r) => {
  r.setRenderTarget(null);
  r.setClearColor(0, 0);
  r.clear();
};
export const semn = (x, M, al) => {
  if (al <= 0) return;
  const y = 268,
    k = 0.06;
  x.save();
  x.globalAlpha = al;
  const g = auriu(x, y - 500 * k, y + 500 * k);
  x.translate(W / 2, y - 500 * k);
  x.scale(k, k);
  x.fillStyle = C.aur;
  x.shadowColor = 'rgba(0,0,0,.6)';
  x.shadowBlur = 10;
  for (const L of Object.values(M.d.litere)) x.fill(new Path2D(L), 'evenodd');
  x.restore();
  x.save();
  x.globalAlpha = al * 0.55;
  x.fillStyle = C.aur;
  for (const z of [-1, 1]) {
    const l = 96;
    x.fillRect(z < 0 ? W / 2 - 74 - l : W / 2 + 74, y, l, 1.4);
  }
  x.restore();
};
export const umbraText = (x, sus, jos, al) => {
  const g = x.createLinearGradient(0, sus - 160, 0, jos + 170);
  g.addColorStop(0, rgba(C.noapte, 0));
  g.addColorStop(0.28, rgba(C.noapte, 0.62 * al));
  g.addColorStop(0.72, rgba(C.noapte, 0.55 * al));
  g.addColorStop(1, rgba(C.noapte, 0));
  x.fillStyle = g;
  x.fillRect(0, Math.max(0, sus - 160), W, jos - sus + 330);
};

// ---- 1. SCHIȚA: filmarea e trasă cu creionul, apoi o lamă de lumină trece și o face reală
export class Schita {
  constructor(A, d) {
    this.A = A;
    this.d = d;
    this.f = new Film(d.film);
    this.z = new Fraza(d.text, d.fraza);
    this.e = new Ecran(
      `${FILM} uniform float des,front; uniform vec2 foc;
    void main(){ vec2 p=px(); float ax=p.x+(p.y-960.)*.30, v=smoothstep(front+3.,front-3.,ax); vec3 r=v>0.?real(p):vec3(0.); vec3 s=vec3(0.); if(v<1.){ float n=fbm(p*.0042), d=distance(p,foc)/1500.; float q=des*1.65-d-n*.42; float a=smoothstep(0.,.05,q), varf=exp(-pow((q-.015)/.03,2.)); s=plansa(p,smoothstep(0.,.35,des*1.2-d*.4)); float l=linii(p); s+=creion(l)*a*(1.+1.6*varf); }
      vec3 c=mix(s,r,v); float k=ax-front; float lama=exp(-abs(k)/13.)*1.5+exp(-abs(k)/80.)*.55+(k<0.?exp(k/260.)*.26:0.); c+=vec3(1.,.965,.89)*lama*step(-500.,front)*step(front,2100.); c+=(h21(p+t)-.5)/255.; gl_FragColor=vec4(min(c,vec3(1.)),1.); }`,
      { ...this.f.u, des: { value: 0 }, front: { value: -9e3 }, foc: { value: new T.Vector2(W / 2, this.f.fy) } },
    );
  }
  get lov() {
    return peBataie(this.A, this.d.dur * 0.5, 1);
  }
  get repere() {
    return { creion: [0.02, this.lov - 0.1], lama: this.lov };
  }
  async desen(x, gl, r, u) {
    const D = this.d.dur,
      z = this.z,
      L0 = this.lov,
      a = L0 - 0.17,
      b = L0 + 0.19;
    await this.f.pune(u, D, true);
    const g = pas(u, a, b),
      front = u < a ? -9e3 : mix(-420, 1520, io(g));
    this.e.u.des.value = iese(pas(u, -0.12, a * 1.02));
    this.e.u.front.value = front;
    curata(r);
    this.e.desen(r);
    x.drawImage(gl, 0, 0);
    const c = io3(pas(u, 0.06, a * 0.98));
    if (u > a) umbraText(x, z.y0, z.jos, pas(u, a, b));
    z.schele(x, pas(u, 0, a * 0.8), 1 - pas(u, b, b + 0.25));
    // același front, măsurat în unitățile cuvântului: lama trece prin literă și o lasă de aur
    const M = z.mare,
      fr = (front - z.x) / z.k + 40;
    if (g < 1) M.contur(x, z.x, z.yb, z.k, c, { gros: 2.2, al: 0.95 });
    if (u >= a) {
      curata(r);
      M.metal.desen(r, { x: z.x, y: z.yb, k: z.k, front: g >= 1 ? 1e4 : fr, luciu: mix(-900, M.lat + 900, io(pas(u, b + 0.1, D - 0.05))) });
      umbra(x, gl);
      x.drawImage(gl, 0, 0);
      aura(x, gl, 0.5);
    }
    z.mici(x, u);
  }
}
export const umbra = (x, gl, b = 12) => {
  x.save();
  x.globalAlpha = 0.7;
  x.filter = `brightness(0) blur(${b}px)`;
  x.drawImage(gl, 2, 8);
  x.restore();
};

// ---- 2. COMPASUL: vârful se înfige în mijloc, brațul se rotește și deschide filmarea într-un cerc, apoi cercul cuprinde ecranul
export class Compasul {
  constructor(A, d) {
    this.A = A;
    this.d = d;
    this.f = new Film(d.film);
    this.z = new Fraza(d.text, d.fraza);
    this.c = d.cerc || [W / 2, this.f.fy];
    this.R = d.raza || 400;
    this.e = new Ecran(
      `${FILM} uniform float R,th,des,plin; uniform vec2 ce;
    void main(){ vec2 p=px(),q=p-ce; float d=length(q),a=atan(q.x,-q.y); if(a<0.) a+=6.2831853; float sect=smoothstep(th+.004,th-.004,a), inr=smoothstep(R+1.,R-1.,d), v=max(inr*sect,plin); vec3 r=v>0.?real(p):vec3(0.); vec3 s=vec3(0.); if(v<1.){ s=plansa(p,1.)+creion(linii(p))*des*mix(.62,.34,smoothstep(R*.9,R*2.,d)); }
      vec3 c=mix(s,r,v); float in1=exp(-abs(d-R)/1.6)*sect*(1.-plin), raza=(a<th&&d<R)?exp(-(th-a)*d/46.)*.55*(1.-step(6.27,th)):0.; c+=vec3(1.,.95,.85)*(in1*1.1+exp(-abs(d-R)/26.)*.22*sect*(1.-plin)+raza); c+=(h21(p+t)-.5)/255.; gl_FragColor=vec4(min(c,vec3(1.)),1.); }`,
      { ...this.f.u, R: { value: 0 }, th: { value: 0 }, des: { value: 1 }, plin: { value: 0 }, ce: { value: new T.Vector2(...this.c) } },
    );
  }
  get repere() {
    const D = this.d.dur;
    const o = this.lov;
    return { vine: 0.02, trage: [0.2, o - 0.1], deschide: o };
  }
  get lov() {
    return peBataie(this.A, this.d.dur * 0.5, 1);
  }
  async desen(x, gl, r, u) {
    const D = this.d.dur,
      z = this.z,
      [cx, cy] = this.c,
      a = 0.2,
      o = this.lov,
      b = o - 0.1;
    await this.f.pune(u, D, true);
    const g = io(pas(u, a, b)),
      th = g * Math.PI * 2 + (g >= 1 ? 0.1 : 0),
      od = pas(u, o, o + 0.34),
      R = this.R * iese5(pas(u, 0, a + 0.1)) * (1 + 0.02 * Math.sin(u * 3)) + 1500 * intra(od);
    Object.entries({ R, th, des: iese(pas(u, 0, 0.2)), plin: od >= 1 ? 1 : 0 }).forEach(([k, v]) => {
      this.e.u[k].value = v;
    });
    curata(r);
    this.e.desen(r);
    x.drawImage(gl, 0, 0);
    if (od < 1) {
      const al = 1 - pas(od, 0, 0.5);
      x.save();
      x.lineWidth = 1.3;
      for (const [f, w] of [
        [1.17, 0.26],
        [0.5, 0.2],
        [1.52, 0.12],
      ]) {
        x.strokeStyle = rgba(C.hartie, w * al);
        x.beginPath();
        x.arc(cx, cy, R * f, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * io3(pas(u, 0.05, a + 0.5)));
        x.stroke();
      }
      x.strokeStyle = rgba(C.aur, 0.4 * al);
      const l = this.R * 1.3 * io3(pas(u, 0, 0.35));
      x.beginPath();
      x.moveTo(cx - l, cy);
      x.lineTo(cx + l, cy);
      x.moveTo(cx, cy - l);
      x.lineTo(cx, cy + l);
      x.stroke();
      x.restore();
    }
    if (u > o) umbraText(x, z.y0, z.jos, pas(u, o, o + 0.3));
    const M = z.mare,
      w = io3(pas(u, 0.04, b));
    if (od < 1) M.contur(x, z.x, z.yb, z.k, w, { gros: 2.2, al: 0.95 * (1 - od) });
    z.schele(x, pas(u, 0, 0.7), 1 - pas(u, o, o + 0.3));
    if (u >= o - 0.06) {
      curata(r);
      M.metal.desen(r, {
        x: z.x,
        y: z.yb,
        k: z.k,
        front: mix(-300, M.lat + 500, io(pas(u, o - 0.06, o + 0.3))),
        luciu: mix(-900, M.lat + 900, io(pas(u, o + 0.45, D))),
      });
      umbra(x, gl);
      x.drawImage(gl, 0, 0);
      aura(x, gl, 0.5);
    }
    const af = 1 - pas(u, o - 0.02, o + 0.16);
    if (af > 0) {
      const n = g > 0 && g < 1 ? 9 : 1;
      urme(
        x,
        n,
        (q, i) =>
          unealta(
            q,
            cx,
            cy,
            this.R * iese5(pas(u, 0, a + 0.1)),
            -Math.PI / 2 + io(pas(u + ((i / n) * 0.55) / FPS, a, b)) * Math.PI * 2,
            1,
            iese5(pas(u, 0, a + 0.06)),
          ),
        af,
      );
    }
    z.mici(x, u);
  }
}
// mai multe poziții ale aceluiași obiect într-un singur cadru
let pU;
const urme = (x, n, f, al = 1) => {
  if (n < 2) {
    x.save();
    x.globalAlpha = al;
    f(x, 0);
    x.restore();
    return;
  }
  pU ||= [0, 1].map(() => {
    const c = document.createElement('canvas');
    c.width = W;
    c.height = H;
    return c;
  });
  const [a, b] = pU.map((c) => c.getContext('2d'));
  b.clearRect(0, 0, W, H);
  for (let i = 0; i < n; i++) {
    a.clearRect(0, 0, W, H);
    f(a, i);
    b.globalCompositeOperation = 'lighter';
    b.globalAlpha = 1 / n;
    b.drawImage(pU[0], 0, 0);
  }
  x.save();
  x.globalAlpha = al;
  x.drawImage(pU[1], 0, 0);
  x.restore();
};
// compasul de metal, văzut puțin de sus: vârful în (cx,cy), creionul pe cerc
const unealta = (x, cx, cy, R, th, al, vine) => {
  const px = cx + R * Math.cos(th),
    py = cy + R * Math.sin(th),
    L = 505,
    mx = (cx + px) / 2,
    my = (cy + py) / 2,
    h = Math.sqrt(Math.max(1, L * L - (R * R) / 4)) * 0.86,
    hx = mx + 26,
    hy = my - h - (1 - vine) * 260;
  x.save();
  x.globalAlpha = al * vine;
  const picior = (tx, ty, creion) => {
    const a = Math.atan2(ty - hy, tx - hx),
      l = Math.hypot(tx - hx, ty - hy);
    x.save();
    x.translate(hx, hy);
    x.rotate(a);
    x.shadowColor = 'rgba(0,0,0,.65)';
    x.shadowBlur = 22;
    x.shadowOffsetX = 26;
    x.shadowOffsetY = 34;
    const g = x.createLinearGradient(0, -11, 0, 11);
    g.addColorStop(0, '#6c6256');
    g.addColorStop(0.28, C.aurSus);
    g.addColorStop(0.5, C.aur);
    g.addColorStop(0.78, C.aurJos);
    g.addColorStop(1, '#3a3026');
    x.fillStyle = g;
    x.beginPath();
    x.moveTo(10, -12);
    x.lineTo(l * 0.66, -7.5);
    x.lineTo(l * 0.68, -9.5);
    x.lineTo(l * 0.76, -9.5);
    x.lineTo(l * 0.78, -4.5);
    x.lineTo(creion ? l - 26 : l - 40, -3.4);
    x.lineTo(l, 0);
    x.lineTo(creion ? l - 26 : l - 40, 3.4);
    x.lineTo(l * 0.78, 4.5);
    x.lineTo(l * 0.76, 9.5);
    x.lineTo(l * 0.68, 9.5);
    x.lineTo(l * 0.66, 7.5);
    x.lineTo(10, 12);
    x.closePath();
    x.fill();
    x.shadowColor = 'transparent';
    x.fillStyle = 'rgba(255,250,238,.75)';
    x.fillRect(14, -4.6, l * 0.64, 1.5);
    x.fillStyle = creion ? '#20242b' : C.hartie;
    x.beginPath();
    x.moveTo(l - 26, -3.2);
    x.lineTo(l, 0);
    x.lineTo(l - 26, 3.2);
    x.fill();
    x.restore();
  };
  picior(cx, cy, false);
  picior(px, py, true);
  x.shadowColor = 'rgba(0,0,0,.6)';
  x.shadowBlur = 16;
  x.shadowOffsetY = 14;
  const G = x.createRadialGradient(hx - 9, hy - 10, 2, hx, hy, 32);
  G.addColorStop(0, '#fffaf0');
  G.addColorStop(0.35, C.aur);
  G.addColorStop(1, '#5b4a32');
  x.fillStyle = G;
  x.beginPath();
  x.arc(hx, hy, 27, 0, 7);
  x.fill();
  x.fillStyle = G;
  x.fillRect(hx - 6, hy - 78, 12, 54);
  x.beginPath();
  x.arc(hx, hy, 8, 0, 7);
  x.fillStyle = '#2a241b';
  x.fill();
  x.restore();
};

// drum lin prin puncte puse la timpii lor
export const drum = (K, t) => {
  const n = K.length;
  if (t <= K[0][0]) return K[0][1].slice();
  if (t >= K[n - 1][0]) return K[n - 1][1].slice();
  let i = 0;
  while (t > K[i + 1][0]) i++;
  const [a, b] = [K[i], K[i + 1]],
    d = b[0] - a[0],
    q = (t - a[0]) / d,
    m = (j, c) => {
      if (j <= 0 || j >= n - 1) return 0;
      const [p, r, s] = [K[j - 1], K[j], K[j + 1]];
      return (s[1][c] - p[1][c]) / (s[0] - p[0]);
    };
  const q2 = q * q,
    q3 = q2 * q;
  return a[1].map((v, c) => (2 * q3 - 3 * q2 + 1) * v + (q3 - 2 * q2 + q) * d * m(i, c) + (-2 * q3 + 3 * q2) * b[1][c] + (q3 - q2) * d * m(i + 1, c));
};

// ---- 3. MACHETA: ecranul de dinainte devine o clădire dintr-o machetă albă; camera zboară printre blocuri până la următoarea filmare, unde cuvântul stă turnat în aur
export class Macheta {
  constructor(A, d, prev) {
    this.A = A;
    this.d = d;
    this.prev = prev;
    this.f = new Film({ fy: 690, ...d.film });
    this.z = new Fraza(d.text, { y: 1010, latime: 840, max: 330, ...d.fraza });
    this.fov = 36;
    this.ph = 3.2;
    this.pw = 1.8;
    this.d0 = this.ph / 2 / Math.tan((this.fov * Math.PI) / 360);
  }
  get repere() {
    const D = this.d.dur;
    return { iese: 0.02, zbor: [0.24, 0.24 + (this.sos - 0.24) * 0.75], ajunge: this.sos };
  }
  get sos() {
    return peBataie(this.A, Math.min(1.85, this.d.dur * 0.58));
  }
  async pregateste() {
    const r = this.A.r,
      S = (this.S = new T.Scene()),
      fund = new T.Color(0.0065, 0.0095, 0.0155);
    S.background = fund;
    S.fog = new T.FogExp2(fund, 0.04);
    this.cam = new T.PerspectiveCamera(this.fov, W / H, 0.05, 80);
    // lumini de studio, pentru aur
    const E = new T.Scene(),
      panou = (w, h, i, p) => {
        const m = new T.Mesh(
          new T.PlaneGeometry(w, h),
          new T.MeshBasicMaterial({ color: new T.Color(i * 1.0, i * 0.95, i * 0.86), side: T.DoubleSide }),
        );
        m.position.set(...p);
        m.lookAt(0, 0, 0);
        E.add(m);
      };
    E.background = new T.Color(0.02, 0.024, 0.03);
    panou(9, 3, 8, [0, 7, 3]);
    panou(5.5, 5.5, 2.1, [-1.2, 1.4, 8]);
    panou(1.8, 8, 7, [-7, 1.5, 4]);
    panou(1.4, 7, 3.2, [7, 1, 3]);
    panou(10, 1, 1.0, [0, -5, 6]);
    const pm = new T.PMREMGenerator(r);
    this.env = pm.fromScene(E, 0.03).texture;
    // podeaua: planșa tehnică
    const c = document.createElement('canvas');
    c.width = c.height = 2048;
    const x = c.getContext('2d');
    x.fillStyle = '#0b1017';
    x.fillRect(0, 0, 2048, 2048);
    x.strokeStyle = 'rgba(190,210,235,.10)';
    x.lineWidth = 1.2;
    x.beginPath();
    for (let i = 0; i <= 2048; i += 32) {
      x.moveTo(i, 0);
      x.lineTo(i, 2048);
      x.moveTo(0, i);
      x.lineTo(2048, i);
    }
    x.stroke();
    x.strokeStyle = 'rgba(200,220,240,.26)';
    x.lineWidth = 2;
    x.beginPath();
    for (let i = 0; i <= 2048; i += 256) {
      x.moveTo(i, 0);
      x.lineTo(i, 2048);
      x.moveTo(0, i);
      x.lineTo(2048, i);
    }
    x.stroke();
    x.lineWidth = 2.5;
    for (const [a, b, q, k] of [
      [1024, 1024, 420, 'rgba(238,240,242,.5)'],
      [1024, 1024, 250, 'rgba(205,182,138,.55)'],
      [540, 700, 300, 'rgba(238,240,242,.32)'],
      [1500, 1400, 360, 'rgba(205,182,138,.4)'],
    ]) {
      x.strokeStyle = k;
      x.beginPath();
      x.arc(a, b, q, 0, 7);
      x.stroke();
    }
    const tp = new T.CanvasTexture(c);
    tp.colorSpace = T.SRGBColorSpace;
    tp.wrapS = tp.wrapT = T.RepeatWrapping;
    tp.repeat.set(5, 5);
    tp.anisotropy = 8;
    const pod = new T.Mesh(new T.PlaneGeometry(70, 70), new T.MeshStandardMaterial({ map: tp, roughness: 0.82, metalness: 0 }));
    pod.rotation.x = -Math.PI / 2;
    pod.receiveShadow = true;
    S.add(pod);
    // blocurile albe
    const fz = document.createElement('canvas');
    fz.width = fz.height = 256;
    const q = fz.getContext('2d');
    q.fillStyle = '#eceef0';
    q.fillRect(0, 0, 256, 256);
    q.fillStyle = '#c3c8cf';
    for (let i = 0; i < 4; i++) q.fillRect(0, i * 64 + 58, 256, 6);
    q.fillStyle = '#d5d9de';
    for (let i = 0; i < 8; i++) q.fillRect(i * 32 + 28, 0, 4, 256);
    const tf = new T.CanvasTexture(fz);
    tf.colorSpace = T.SRGBColorSpace;
    tf.wrapS = tf.wrapT = T.RepeatWrapping;
    tf.anisotropy = 8;
    const alb = new T.MeshStandardMaterial({ map: tf, roughness: 0.78, metalness: 0 }),
      alb2 = new T.MeshStandardMaterial({ color: '#e9ebee', roughness: 0.7 });
    this.alb2 = alb2;
    const B = (this.B = { p: new T.Vector3(1.5, 2.15, -13), ry: -0.32 });
    B.n = new T.Vector3(Math.sin(B.ry), 0, Math.cos(B.ry));
    B.d = new T.Vector3(Math.cos(B.ry), 0, -Math.sin(B.ry));
    const bloc = (px, pz, w, h, l, ry = 0, mat = alb) => {
      const g = new T.BoxGeometry(w, h, l),
        uv = g.attributes.uv,
        n = g.attributes.normal;
      for (let i = 0; i < uv.count; i++) {
        const nx = Math.abs(n.getX(i)),
          ny = Math.abs(n.getY(i));
        uv.setXY(i, uv.getX(i) * (nx > 0.5 ? l : w) * 0.9, ny > 0.5 ? 0.02 : uv.getY(i) * h * 0.9);
      }
      const m = new T.Mesh(g, mat);
      m.position.set(px, h / 2, pz);
      m.rotation.y = ry;
      m.castShadow = m.receiveShadow = true;
      S.add(m);
      return m;
    };
    const L = [
      [-3.1, -1.4, 1.5, 3.1, 1.4],
      [3.0, -1.0, 1.3, 4.3, 1.5],
      [-4.9, -3.4, 1.7, 5.4, 1.6],
      [2.6, -3.6, 1.6, 2.1, 1.4],
      [-2.6, -4.6, 1.3, 1.7, 1.5],
      [4.8, -4.6, 1.8, 6.0, 1.8],
      [-3.7, -6.8, 1.6, 4.1, 1.5],
      [3.3, -6.6, 1.2, 3.3, 1.2],
      [-2.3, -8.7, 1.2, 2.5, 1.2],
      [5.0, -8.4, 1.6, 4.4, 1.4],
      [-4.8, -10.4, 1.9, 5.8, 1.7],
      [-2.2, -11.8, 1.3, 1.5, 1.2],
      [4.9, -11.8, 1.4, 5.1, 1.4],
      [-1.6, -15.4, 1.8, 4.6, 1.6],
      [4.4, -15.6, 1.9, 6.4, 1.7],
      [-5.0, -14.6, 1.7, 3.6, 1.7],
      [1.2, -17.8, 2.4, 6.8, 1.6],
      [-6.8, -7.0, 1.6, 2.7, 1.8],
      [7.0, -7.4, 1.7, 3.4, 1.8],
      [-6.6, -1.4, 1.6, 4.4, 1.6],
      [6.0, -1.0, 1.7, 2.6, 1.6],
      [-7.4, -11.8, 1.8, 6.2, 1.8],
      [7.6, -12.6, 1.8, 5.4, 1.8],
      [-1.0, -2.6, 0.7, 0.55, 0.7],
      [1.1, -5.4, 0.6, 0.8, 0.6],
      [-0.9, -7.4, 0.55, 0.5, 0.55],
    ];
    for (const [a, b, w, h, l] of L) bloc(a, b, w, h, l);
    // cele două ecrane: cel de dinainte și cel nou
    const ecran = (p, ry, tx) => {
      const G = new T.Group();
      const e = new T.Mesh(
        new T.PlaneGeometry(this.pw, this.ph),
        new T.ShaderMaterial({
          uniforms: { m: { value: tx }, l: { value: 1 } },
          vertexShader: 'varying vec2 u; void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
          fragmentShader:
            'varying vec2 u; uniform sampler2D m; uniform float l; void main(){ gl_FragColor=vec4(pow(texture2D(m,u).rgb,vec3(2.2))*l,1.); }',
        }),
      );
      const s = new T.Mesh(new T.BoxGeometry(this.pw + 0.14, this.ph + 0.14, 0.3), alb2);
      s.position.z = -0.16;
      s.castShadow = s.receiveShadow = true;
      G.add(e, s);
      G.position.copy(p);
      G.rotation.y = ry;
      S.add(G);
      return e;
    };
    const cp = document.createElement('canvas');
    cp.width = W;
    cp.height = H;
    const cx = cp.getContext('2d');
    if (this.prev) {
      cx.fillStyle = C.noapte;
      cx.fillRect(0, 0, W, H);
      await this.prev.desen(cx, this.A.gl, r, this.prev.dur - 1 / FPS);
      if (this.A.P.semn !== false && !this.prev.farasemn) semn(cx, this.A.M, 0.82);
    }
    const ta = new T.CanvasTexture(cp);
    ta.colorSpace = T.NoColorSpace;
    ta.generateMipmaps = true;
    ta.minFilter = T.LinearMipmapLinearFilter;
    ta.anisotropy = 4;
    this.a = new T.Vector3(0, 1.95, 0);
    this.eA = ecran(this.a, 0, ta);
    bloc(0, -0.62, 1.7, 0.36, 0.5, 0, alb2);
    this.rt = new T.WebGLRenderTarget(W, H, { minFilter: T.LinearMipmapLinearFilter, generateMipmaps: true, depthBuffer: false });
    this.rt.texture.anisotropy = 4;
    this.eB = ecran(B.p, B.ry, this.rt.texture);
    this.eF = new Ecran(
      `${FILM} uniform float yt; void main(){ vec2 p=px(); gl_FragColor=vec4(real(p)*mix(1.,.30,smoothstep(yt-190.,yt+20.,p.y)),1.); }`,
      { ...this.f.u, yt: { value: this.z.y0 } },
    );
    // soclul alb și cuvântul turnat în aur, în fața ecranului nou
    const F = new FontLoader().parse(BOD),
      z = this.z,
      un = 1.02,
      dist = this.d0 - un,
      pe = (2 * dist * Math.tan((this.fov * Math.PI) / 360)) / H,
      em = z.k * 1000 * pe,
      geo = [];
    masor.font = '600 1000px Bodoni';
    [...z.mare.text].forEach((ch, i, Q) => {
      if (!ch.trim()) return;
      const x0 = ((masor.measureText(Q.slice(0, i + 1).join('')).width - masor.measureText(ch).width) / 1000) * em;
      const sh = F.generateShapes(ch, em);
      const g = new T.ExtrudeGeometry(sh, { depth: 0.112, curveSegments: 16, bevelEnabled: false });
      g.translate(x0, 0, 0);
      geo.push(g);
    });
    this.aur = new T.MeshStandardMaterial({
      color: new T.Color(0.86, 0.735, 0.55),
      metalness: 1,
      roughness: 0.27,
      envMap: this.env,
      envMapIntensity: 1.35,
    });
    const cuv = new T.Mesh(mergeGeometries(geo), this.aur);
    cuv.castShadow = true;
    const G = new T.Group();
    G.position.copy(B.p).addScaledVector(B.n, un);
    G.rotation.y = B.ry;
    const yb = (H / 2 - z.yb) * pe,
      ox = (z.x - W / 2) * pe,
      coada = z.mare.cutie[1] + z.mare.cutie[3],
      ys = yb - (coada > 40 ? ((coada + 14) * em) / 1000 : 0); // p, g, ș și virgula coboară sub linie: soclul le face loc
    cuv.position.set(ox, yb + 0.004, -0.05);
    G.add(cuv);
    const M = z.mare,
      [ca, cs, cw, ch] = M.cutie,
      kk = 1000 / (cw + 60),
      u1 = em / 1000;
    M.metal.e.u.gros.value = 0;
    this.fata = { M, x: 40 - (ca - 30) * kk, y: 300 - (cs - 30) * kk, k: kk };
    this.rf = new T.WebGLRenderTarget(W, 1024, { depthBuffer: false, minFilter: T.LinearMipmapLinearFilter, generateMipmaps: true });
    this.rf.texture.anisotropy = 4;
    const pw = (cw + 60) * u1,
      hh = (ch + 60) * u1,
      gf = new T.PlaneGeometry(pw, hh),
      U = gf.attributes.uv,
      sx = (v) => (40 + v * 1000) / W,
      sy = (v) => 1 - (300 + v * (ch + 60) * kk) / H;
    for (let i = 0; i < 4; i++) U.setXY(i, sx(U.getX(i)), sy(1 - U.getY(i)));
    const fm = new T.Mesh(
      gf,
      new T.ShaderMaterial({
        uniforms: { m: { value: this.rf.texture }, l: { value: 1 } },
        transparent: true,
        premultipliedAlpha: true,
        blending: T.CustomBlending,
        blendSrc: T.OneFactor,
        blendDst: T.OneMinusSrcAlphaFactor,
        vertexShader: 'varying vec2 u; void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
        fragmentShader:
          'varying vec2 u; uniform sampler2D m; uniform float l; void main(){ vec4 c=texture2D(m,u); if(c.a<.01) discard; vec3 q=pow(c.rgb/c.a,vec3(2.2))*l; gl_FragColor=vec4(q*c.a,c.a); }',
      }),
    );
    fm.position.set(ox + (ca - 30) * u1 + pw / 2, yb + 0.004 - (cs - 30) * u1 - hh / 2, 0.066);
    G.add(fm);
    this.fm = fm;
    // soclul: o planșă tehnică, luminată doar sus
    const ks = document.createElement('canvas');
    ks.width = 1360;
    ks.height = 1360;
    const k2 = ks.getContext('2d'),
      gs = k2.createLinearGradient(0, 0, 0, 620);
    gs.addColorStop(0, '#222a36');
    gs.addColorStop(0.25, '#121821');
    gs.addColorStop(1, '#07090d');
    k2.fillStyle = gs;
    k2.fillRect(0, 0, 1360, 1360);
    const lin = (pas_, al, w) => {
      k2.lineWidth = w;
      for (let i = 0; i <= 1360; i += pas_) {
        const g = k2.createLinearGradient(0, 0, 0, 760);
        g.addColorStop(0, `rgba(200,218,240,${al})`);
        g.addColorStop(1, 'rgba(200,218,240,0)');
        k2.strokeStyle = g;
        k2.beginPath();
        k2.moveTo(i, 0);
        k2.lineTo(i, 1360);
        k2.stroke();
        if (i < 760) {
          k2.strokeStyle = `rgba(200,218,240,${al * (1 - i / 760)})`;
          k2.beginPath();
          k2.moveTo(0, i);
          k2.lineTo(1360, i);
          k2.stroke();
        }
      }
    };
    lin(17, 0.05, 1);
    lin(85, 0.13, 1.4);
    for (const [px, py, q, c] of [
      [680, 30, 330, 'rgba(238,240,242,.20)'],
      [680, 30, 210, 'rgba(205,182,138,.30)'],
      [380, 30, 150, 'rgba(205,182,138,.16)'],
      [990, 30, 170, 'rgba(238,240,242,.12)'],
    ]) {
      k2.lineWidth = 1.6;
      k2.strokeStyle = c;
      k2.beginPath();
      k2.arc(px, py, q, 0, Math.PI);
      k2.stroke();
    }
    k2.fillStyle = 'rgba(244,233,207,.75)';
    k2.fillRect(0, 0, 1360, 3);
    const kt = new T.CanvasTexture(ks);
    kt.colorSpace = T.SRGBColorSpace;
    kt.anisotropy = 8;
    const hs = B.p.y + ys,
      fs = new T.MeshBasicMaterial({ map: kt, fog: false }),
      ls = new T.MeshStandardMaterial({ color: '#1d2430', roughness: 0.5 }),
      gb = new T.BoxGeometry(3.4, hs, 0.62);
    const uvf = gb.attributes.uv;
    for (let i = 16; i < 20; i++) uvf.setXY(i, uvf.getX(i), 1 - (1 - uvf.getY(i)) * Math.min(1, hs / 3.4));
    const soc = new T.Mesh(gb, [ls, ls, ls, ls, fs, ls]);
    soc.position.set(0, (ys - B.p.y) / 2, -0.06);
    soc.castShadow = soc.receiveShadow = true;
    G.add(soc);
    S.add(G);
    // spoturi
    const spot = (p, la, i, ung, umbre) => {
      const s = new T.SpotLight(new T.Color(1, 0.955, 0.88), i, 0, ung, 0.75, 1.6);
      s.position.set(...p);
      s.target.position.set(...la);
      if (umbre) {
        s.castShadow = true;
        s.shadow.mapSize.set(2048, 2048);
        s.shadow.camera.near = 1;
        s.shadow.camera.far = 40;
        s.shadow.bias = -0.0004;
        s.shadow.normalBias = 0.025;
        s.shadow.radius = 5;
      }
      S.add(s, s.target);
      return s;
    };
    r.shadowMap.enabled = true;
    r.shadowMap.type = T.PCFShadowMap;
    spot([-6.5, 14, 6.5], [0.3, 0, -4.5], 640, 0.66, true);
    const f = B.p.clone().addScaledVector(B.n, 3.4).addScaledVector(B.d, -1.7);
    this.sB = spot([f.x, 6.4, f.z], [B.p.x + B.n.x * un, 1.3, B.p.z + B.n.z * un], 95, 0.42, true);
    S.add(new T.HemisphereLight(new T.Color(0.42, 0.5, 0.62), new T.Color(0.05, 0.06, 0.075), 0.42));
    this.hdr = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, samples: 4 });
    this.hdr0 = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType });
    this.post = new Ecran(
      `varying vec2 u; uniform sampler2D m; uniform float t,ceata; ${ZGOMOT}${SPOT} void main(){ vec3 c=texture2D(m,u).rgb; c=mix(c,1.-exp(-c*1.25)*1.02,smoothstep(.55,1.4,max(c.r,max(c.g,c.b)))); c=pow(max(c,0.),vec3(1./2.2)); float s=spot(u,t,.55,vec2(.46,1.12)); c+=vec3(.50,.565,.65)*s*.34*ceata; gl_FragColor=vec4(min(c,vec3(1.)),1.); }`,
      { m: { value: this.hdr.texture }, t: { value: 0 }, ceata: { value: 1 } },
    );
    // drumul camerei
    const s = this.sos,
      d0 = this.d0,
      fin = B.p.clone().addScaledVector(B.n, d0),
      v = (p) => [p.x, p.y, p.z];
    this.K = [
      [0, [0, this.a.y, d0]],
      [s * 0.3, [-1.5, 5.5, d0 + 4.6]],
      [s * 0.52, [-1.0, 6.0, 3.2]],
      [s * 0.76, [-0.2, 3.9, -3.6]],
      [s, v(fin)],
    ];
    this.Kt = [
      [0, [0, this.a.y, 0]],
      [s * 0.3, [0.35, 1.0, -2.2]],
      [s * 0.52, [0.6, 0.6, -6.5]],
      [s * 0.76, [1.25, 1.75, -12]],
      [s, v(B.p)],
    ];
    this.Kr = [
      [0, [0]],
      [s * 0.3, [-0.05]],
      [s * 0.52, [0.07]],
      [s * 0.76, [-0.07]],
      [s, [0]],
    ];
    r.compile(S, this.cam);
  }
  // timpul drumului: pleacă încet, trece repede printre blocuri, se așază lin
  tz(u) {
    const s = this.sos,
      q = cl(u / s);
    return s * (q < 1 ? mix(q, 1 - (1 - q) ** 2.4, 0.45 * io(q)) : 1);
  }
  async desen(x, gl, r, u) {
    const D = this.d.dur,
      z = this.z,
      s = this.sos;
    await this.f.pune(Math.max(0, u - s * 0.35), D);
    this.eF.desen(r, this.rt);
    const tz = this.tz(u),
      p = drum(this.K, tz),
      q = drum(this.Kt, tz),
      ro = drum(this.Kr, tz)[0],
      cam = this.cam;
    const im = u > s ? 0.16 * io((u - s) / Math.max(0.4, D - s)) : 0;
    cam.up.set(Math.sin(ro), Math.cos(ro), 0);
    cam.position.set(p[0] - this.B.n.x * im, p[1], p[2] - this.B.n.z * im);
    cam.lookAt(q[0], q[1], q[2]);
    this.aur.envMapRotation.y = mix(-1.0, 0.12, io(pas(u, s * 0.75, s + 0.55)));
    this.eA.material.uniforms.l.value = mix(1, 0.7, pas(u, 0, 0.3));
    const tinta = this.repede(u) > 1 ? this.hdr0 : this.hdr;
    this.post.u.m.value = tinta.texture;
    r.setRenderTarget(this.rf);
    r.setClearColor(0, 0);
    r.clear();
    const F = this.fata;
    F.M.metal.desen(r, { x: F.x, y: F.y, k: F.k, luciu: mix(-900, F.M.lat + 900, io(pas(u, s * 0.92, s + 0.75))) }, this.rf);
    r.setRenderTarget(tinta);
    r.setClearColor(0, 1);
    r.clear();
    r.render(this.S, cam);
    r.setRenderTarget(null);
    curata(r);
    this.post.u.t.value = u + 2;
    this.post.u.ceata.value = Math.min(pas(u, 0, 0.22), 1 - pas(u, s * 0.72, s));
    this.post.desen(r);
    x.drawImage(gl, 0, 0);
    if (u > s * 0.6) aura(x, gl, 0.34 * pas(u, s * 0.75, s + 0.15), 2.6);
    z.mici(x, u - s * 0.86);
  }
  semnul(u) {
    return pas(u, this.sos * 0.8, this.sos + 0.1);
  }
  repede(u) {
    return u > 0.05 && u < this.sos * 0.95 ? (u > this.sos * 0.38 && u < this.sos * 0.86 ? 10 : 6) : 1;
  }
}

// ---- 4. LUMINA: beznă, apoi o lampă aprinde cuvântul; filmarea se vede doar prin litere, iar camera trece printr-o literă și intră în ea
export class Lumina {
  constructor(A, d) {
    this.A = A;
    this.d = d;
    this.f = new Film(d.film);
    this.z = new Fraza(d.text, { y: 700, latime: 940, max: 480, mic: 66, ...d.fraza });
    this.cv = document.createElement('canvas');
    this.cv.width = W;
    this.cv.height = H;
    this.cx = this.cv.getContext('2d');
    this.tm = new T.CanvasTexture(this.cv);
    this.tm.colorSpace = T.NoColorSpace;
    this.tm.generateMipmaps = false;
    this.tm.minFilter = T.LinearFilter;
    this.half = new T.WebGLRenderTarget(W / 2, H / 2, { depthBuffer: false });
    // punctul prin care trece camera: cel mai gros loc din cuvânt, cât mai aproape de mijloc
    const M = this.z.mare,
      [a, s, w, h] = M.cutie;
    masor.save?.();
    const c = document.createElement('canvas'),
      k = 0.25;
    c.width = Math.ceil(w * k);
    c.height = Math.ceil(h * k);
    const q = c.getContext('2d', { willReadFrequently: true });
    M.umple(q, -a * k, -s * k, k, '#fff');
    const p = q.getImageData(0, 0, c.width, c.height).data;
    let best = [-1, 0, 0];
    for (let y = 6; y < c.height - 6; y += 2)
      for (let x = 6; x < c.width - 6; x += 2) {
        if (p[(y * c.width + x) * 4 + 3] < 200) continue;
        let r0 = 1;
        while (
          r0 < 60 &&
          [
            [1, 0],
            [-1, 0],
            [0, 1],
            [0, -1],
            [0.7, 0.7],
            [-0.7, 0.7],
            [0.7, -0.7],
            [-0.7, -0.7],
          ].every(([dx, dy]) => {
            const X = Math.round(x + dx * r0),
              Y = Math.round(y + dy * r0);
            return X >= 0 && Y >= 0 && X < c.width && Y < c.height && p[(Y * c.width + X) * 4 + 3] > 128;
          })
        )
          r0++;
        const sc = r0 - Math.abs(x / c.width - 0.5) * 9;
        if (sc > best[0]) best = [sc, x / k + a, y / k + s, r0 / k];
      }
    this.tin = best.slice(1);
    this.raze = new Ecran(
      `varying vec2 u; uniform sampler2D m; uniform vec2 L; uniform float t; ${ZGOMOT} void main(){ vec2 d=(L-u)/${30}.*.62; float a=0.,g=1.,j=h21(u*900.+t); for(int i=0;i<30;i++){ a+=texture2D(m,u+d*(float(i)+j)).r*g; g*=.935; } gl_FragColor=vec4(vec3(a/11.),1.); }`,
      { m: { value: this.tm }, L: { value: new T.Vector2(0.5, 1.32) }, t: { value: 0 } },
    );
    this.e = new Ecran(
      `${FILM} uniform sampler2D m,rz; uniform float apr,plin,cald; void main(){ vec2 p=px(); float a=texture2D(m,u).r; vec3 r=real(p); vec3 q=mix(r*1.75+vec3(.12,.10,.075),vec3(.97,.90,.78)*(.50+1.15*dot(r,vec3(.33))),cald); q+=vec3(1.,.95,.86)*.55*clamp(a-texture2D(m,u+vec2(0.,.0032)).r,0.,1.)*(1.-plin); vec3 c=noapte(p)*.8; float z=texture2D(rz,u).r, n=fbm(vec2(p.x*.004+t*.12,p.y*.0022-t*.2)); c+=vec3(.93,.90,.83)*z*(.34+.85*n)*apr*(1.-plin); c+=vec3(.50,.565,.65)*spot(u,t,.36,vec2(.5,1.13))*.40*apr*(1.-plin); c=mix(c,mix(q,r,plin),a*mix(apr,1.,plin)); c+=(h21(p+t)-.5)/255.; gl_FragColor=vec4(min(c,vec3(1.)),1.); }`,
      { ...this.f.u, m: { value: this.tm }, rz: { value: this.half.texture }, apr: { value: 0 }, plin: { value: 0 }, cald: { value: 0.5 } },
    );
  }
  get apr() {
    return (this.A.P.bataie || 0.5) / 2;
  }
  get ies() {
    const D = this.d.dur,
      b = (this.A.P.bataie || 0.5) / 2;
    return peBataie(this.A, D - b);
  }
  get repere() {
    return { aprinde: this.apr, trece: this.ies - 0.85, gata: this.ies };
  }
  async desen(x, gl, r, u) {
    const D = this.d.dur,
      z = this.z,
      M = z.mare;
    await this.f.pune(u, D);
    const E0 = this.ies,
      S0 = E0 - 0.85,
      a = this.apr,
      q = u - a,
      apr = q <= 0 ? 0 : q < 0.05 ? 0.85 : q < 0.09 ? 0.25 : q < 0.13 ? 1 : q < 0.16 ? 0.6 : 1,
      g = pas(u, S0, E0),
      zoom = Math.exp(intra(g) * 4.2 + io(pas(u, 0, S0)) * 0.05),
      [tx, ty] = this.tin,
      px = z.x + tx * z.k,
      py = z.yb + ty * z.k,
      k = z.k * zoom,
      cx = mix(px, W / 2, io(g)),
      cy = mix(py, H / 2, io(g));
    const c = this.cx;
    c.fillStyle = '#000';
    c.fillRect(0, 0, W, H);
    if (g < 1) M.umple(c, cx - tx * k, cy - ty * k, k, '#fff');
    else {
      c.fillStyle = '#fff';
      c.fillRect(0, 0, W, H);
    }
    this.tm.needsUpdate = true;
    const plin = io(pas(g, 0.55, 0.95));
    this.raze.u.t.value = u;
    r.setRenderTarget(null);
    this.raze.desen(r, this.half);
    this.e.u.apr.value = apr;
    this.e.u.plin.value = plin;
    this.e.u.cald.value = mix(0.66, 0, io(pas(g, 0.05, 0.5)));
    curata(r);
    this.e.desen(r);
    x.drawImage(gl, 0, 0);
    if (g < 0.6) aura(x, gl, 0.42 * apr * (1 - g / 0.6), 2.2);
    z.mici(x, u - a + 0.06, { iesi: S0 - a + 0.1 });
  }
  semnul(u) {
    return cl(1 - pas(u, this.ies - 0.8, this.ies - 0.6) + pas(u, this.ies, this.ies + 0.2));
  }
  repede(u) {
    return u > this.ies - 0.62 && u < this.ies ? 8 : 1;
  }
}

// ---- BEAT: mai multe filmări tăiate pe bătaie. La fiecare tăietură imaginea sare spre tine, culorile se despart o clipă și trece o lumină peste cadru
export class Beat {
  constructor(A, d) {
    this.d = d;
    this.L = d.cadre.map((c) => new Film(c.film));
    this.z = new Fraza(d.text, { y: 366, latime: 900, max: 420, mic: 66, ...d.fraza });
    const v = (value) => ({ value });
    this.q = { zm: v(1), rot: v(0), ca: v(0), rad: v(0), fl: v(0), tr: v(-999), sus: v(0), dir: v(new T.Vector2()) };
    this.E = this.L.map(
      (f) =>
        new Ecran(
          `${FILM} uniform float zm,rot,ca,rad,fl,tr,sus; uniform vec2 dir;
          vec3 ia(vec2 d){ return real(vec2(${W / 2}.,${H / 2}.)+d); }
          void main(){ vec2 p=px(), q=(p-vec2(${W / 2}.,${H / 2}.))/zm; float c=cos(rot),s=sin(rot); q=mat2(c,-s,s,c)*q;
            vec3 r=vec3(0.); float j=h21(u*913.+t); int n=abs(rad)+length(dir)*.002>.004?9:1;
            for(int i=0;i<9;i++){ if(i>=n) break; float k=n>1?(float(i)+j)/9.-.5:0.; vec2 d=q*(1.+k*rad)+dir*k; r+=ca>.0006?vec3(ia(d*(1.+ca)).r,ia(d).g,ia(d*(1.-ca)).b):ia(d); }
            r/=float(n); r=mix(r,r*.18+noapte(p)*.6,smoothstep(.52,.24,p.y/${H}.)*sus);
            float x=(p.x+p.y*.3-tr)/110.; r+=vec3(1.,.84,.58)*exp(-x*x)*.9*fl+vec3(1.,.95,.86)*fl;
            gl_FragColor=vec4(min(r+(h21(p+t)-.5)/255.,vec3(1.)),1.); }`,
          { ...f.u, ...this.q },
        ),
    );
  }
  async pregateste() {
    for (const f of this.L) await f.masoara();
  }
  get repere() {
    return { taie: this.d.cadre.map((c) => c.t0) };
  }
  async desen(x, gl, r, u) {
    const L = this.d.cadre,
      i = Math.max(
        0,
        L.findLastIndex((c) => u >= c.t0 - 1e-4),
      ),
      c = L[i],
      v = u - c.t0,
      f = this.L[i],
      q = this.q,
      s = i % 2 ? 1 : -1,
      e = Math.exp(-v * 11),
      ies = L[i + 1] ? intra(pas(u, L[i + 1].t0 - 0.07, L[i + 1].t0)) : 0;
    await f.pune(v, c.dur);
    q.zm.value = 1.06 + 0.32 * e + (0.05 * v) / c.dur + 0.14 * ies;
    q.rot.value = s * (0.06 * e - 0.006);
    q.ca.value = 0.024 * e;
    q.rad.value = 0.4 * Math.exp(-v * 15) + 0.22 * ies;
    q.dir.value.set(i % 3 === 1 ? s * 760 * Math.exp(-v * 22) : 0, i % 3 === 2 ? 760 * Math.exp(-v * 22) : 0);
    q.fl.value = (i ? 0.34 : 0.6) * Math.exp(-v * 24);
    q.tr.value = mix(-500, 2300, pas(v, 0, 0.42));
    q.sus.value = io(pas(u, 0, 0.1));
    curata(r);
    this.E[i].desen(r);
    x.drawImage(gl, 0, 0);
    // cuvântul de aur intră din față și tresare la fiecare tăietură
    const z = this.z,
      M = z.mare,
      [a, b, w, h] = M.cutie,
      k = z.k * (1 + 0.55 * Math.exp(-u * 17) + 0.035 * e);
    curata(r);
    M.metal.desen(r, {
      x: z.x + (a + w / 2) * (z.k - k),
      y: z.yb + (b + h / 2) * (z.k - k),
      k,
      front: M.lat + 400,
      luciu: mix(-1200, M.lat + 1200, pas(v, 0, 0.5)),
    });
    x.globalAlpha = cl(u / 0.05);
    umbra(x, gl, 14);
    x.globalAlpha = cl(u / 0.05);
    x.drawImage(gl, 0, 0);
    x.globalAlpha = 1;
    aura(x, gl, 0.45 + 0.5 * e);
    z.mici(x, u + 0.1);
  }
  repede(u) {
    return this.d.cadre.some((c) => (u >= c.t0 && u < c.t0 + 0.07) || (u > c.t0 - 0.05 && u < c.t0)) ? 5 : 1;
  }
}

// ---- 5. OFERTA: filmarea rămâne pe tot ecranul, sub spot; titlul, rândul al doilea și, dacă e nevoie, un buton
export class Oferta {
  constructor(A, d, prev) {
    this.A = A;
    this.d = d;
    this.prev = prev;
    this.f = new Film(d.film);
    this.e = new Ecran(
      `${FILM} uniform float st; void main(){ vec2 p=px(); vec3 c=real(p); float k=smoothstep(.95,.30,p.y/${H}.); c=mix(c,c*mix(1.,.26,k)+noapte(p)*k*.6,st); c+=vec3(.50,.565,.65)*spot(u,t+2.,.42,vec2(.5,1.13))*.42*st; c+=(h21(p+t)-.5)/255.; gl_FragColor=vec4(min(c,vec3(1.)),1.); }`,
      { ...this.f.u, st: { value: 0 } },
    );
    this.T = new Cuvant(d.titlu);
    const [a, s, w, h] = this.T.cutie;
    this.k = Math.min(900 / w, 0.27);
    this.T.intareste(this.k);
    this.yb = d.y || 560;
    this.x = W / 2 - (a + w / 2) * this.k;
  }
  get repere() {
    return { titlu: 0.1, rand: 0.55 };
  }
  async desen(x, gl, r, u) {
    const D = this.d.dur;
    await this.f.pune(u, D);
    this.e.u.st.value = io(pas(u, 0, 0.45));
    curata(r);
    this.e.desen(r);
    x.drawImage(gl, 0, 0);
    const M = this.T,
      k = this.k;
    M.contur(x, this.x, this.yb, k, io3(pas(u, 0.02, 0.5)), { gros: 2, al: 1 - pas(u, 0.5, 0.7) });
    curata(r);
    M.metal.desen(r, {
      x: this.x,
      y: this.yb,
      k,
      front: mix(-300, M.lat + 400, io(pas(u, 0.22, 0.68))),
      luciu: mix(-1200, M.lat + 1200, io(pas(u, 0.95, 1.7))),
    });
    umbra(x, gl, 14);
    x.drawImage(gl, 0, 0);
    aura(x, gl, 0.45);
    const q = iese5(pas(u, 0.5, 1.0));
    if (q > 0 && this.d.rand) {
      x.save();
      x.textAlign = 'center';
      x.font = `italic 600 ${this.d.marime || 92}px BodoniTitlu`;
      while (x.measureText(this.d.rand).width > 900) x.font = x.font.replace(/(\d+)px/, (_, n) => `${n - 4}px`);
      x.globalAlpha = q;
      x.fillStyle = C.hartie;
      x.shadowColor = 'rgba(0,0,0,.7)';
      x.shadowBlur = 24;
      x.shadowOffsetY = 3;
      const y = this.yb + 142;
      x.fillText(this.d.rand, W / 2, y + (1 - q) * 36);
      x.shadowBlur = 0;
      x.fillStyle = C.aur;
      x.fillRect(W / 2 - 150 * q, y + 56, 300 * q, 2);
      x.restore();
    }
    if (this.d.buton) {
      const b = arc(u - 0.85, 15, 0.7);
      if (b > 0) {
        x.save();
        x.font = '700 46px Manrope';
        const w = Math.max(420, x.measureText(this.d.buton).width + 130),
          h = 112,
          y = this.yb + 330,
          ap = Math.exp(-Math.pow((u - D * 0.74) / 0.07, 2)),
          s = (0.86 + 0.14 * b) * (1 - 0.05 * ap);
        x.translate(W / 2, y);
        x.scale(s, s);
        x.globalAlpha = cl(b * 1.4);
        x.shadowColor = 'rgba(0,0,0,.55)';
        x.shadowBlur = 34;
        x.shadowOffsetY = 14;
        const g = x.createLinearGradient(0, -h / 2, 0, h / 2);
        g.addColorStop(0, C.aurSus);
        g.addColorStop(0.55, C.aur);
        g.addColorStop(1, '#a88d60');
        x.fillStyle = g;
        x.beginPath();
        x.roundRect(-w / 2, -h / 2, w, h, h / 2);
        x.fill();
        x.shadowColor = 'transparent';
        x.fillStyle = C.noapte;
        x.textAlign = 'center';
        x.textBaseline = 'middle';
        x.fillText(this.d.buton, 0, 3);
        x.restore();
      }
    }
  }
}

// ---- FINALUL: monograma S&T
export class FinalST {
  constructor(A, d) {
    this.d = d;
    this.farasemn = !d.nume;
    this.F = new Final(A.r, A.M.d, d.nume ? new Cuvant(d.nume) : null);
    const n = this.F.nume;
    if (n) n.intareste(Math.min(900 / n.cutie[2], 0.42));
  }
  get repere() {
    return { final: 0 };
  }
  async desen(x, gl, r, u) {
    this.F.desen(x, gl, u);
    if (this.d.rand) {
      const q = iese5(pas(u, 1.15, 1.7));
      x.save();
      x.textAlign = 'center';
      x.font = 'italic 600 74px BodoniTitlu';
      x.globalAlpha = q;
      x.fillStyle = C.hartie;
      x.shadowColor = 'rgba(0,0,0,.8)';
      x.shadowBlur = 22;
      x.fillText(this.d.rand, W / 2, 1330 + (1 - q) * 30);
      x.restore();
    }
  }
}

// ---- PLANȘA: toate filmările, mărunt, pe masa de lumină; markerul roșu o încercuiește pe cea bună, iar camera intră în ea. O singură dată într-un clip.
export class Plansa {
  constructor(A, d) {
    this.A = A;
    this.d = d;
    this.f = new Film(d.film);
    this.z = d.text ? new Fraza(d.text, { y: 366, ...d.fraza }) : null;
    this.e = new Ecran(`${FILM} void main(){ gl_FragColor=vec4(real(px()),1.); }`, this.f.u);
    this.col = d.coloane || 3;
    this.cw = 452;
    this.ch = 254;
    this.gx = 20;
    this.gy = 66;
  }
  get repere() {
    const D = this.d.dur;
    return { apar: [0.02, D * 0.28], cerc: D * 0.36, intra: D * 0.7 };
  }
  async pregateste() {
    const L = this.d.cadre,
      n = L.length,
      col = this.col,
      r = Math.ceil(n / col);
    this.im = await Promise.all(L.map(imagineTinuta));
    this.ales = this.d.ales ?? Math.floor(r / 2) * col + 1;
    this.lat = col * this.cw + (col - 1) * this.gx;
    this.inal = r * (this.ch + this.gy);
    this.poz = (i) => [(i % col) * (this.cw + this.gx) - this.lat / 2, Math.floor(i / col) * (this.ch + this.gy) - this.inal / 2];
  }
  async desen(x, gl, r, u) {
    const D = this.d.dur,
      [ax, ay] = this.poz(this.ales),
      mx = ax + this.cw / 2,
      my = ay + this.ch / 2,
      g = pas(u, D * 0.7, D * 0.97),
      e = intra(g) * 0.55 + io3(g) * 0.45,
      rot = mix(-0.105, -0.075, io(u / (D * 0.7))) * (1 - e),
      s0 = mix(1.02, 1.13, io(u / (D * 0.75))),
      kf = Math.max(H / this.ch, W / this.cw),
      s = s0 * Math.pow(kf / s0, e),
      fx = mix(W / 2 + mix(-34, 6, u / D), W / 2, e),
      fy = mix(this.d.cy || 1090, H / 2, e);
    x.save();
    x.fillStyle = '#07090d';
    x.fillRect(0, 0, W, H);
    const gr = x.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1150);
    gr.addColorStop(0, 'rgba(64,76,94,.55)');
    gr.addColorStop(1, 'rgba(10,13,18,0)');
    x.fillStyle = gr;
    x.fillRect(0, 0, W, H);
    x.translate(fx, fy);
    x.rotate(rot);
    x.scale(s, s);
    x.translate(-mx, -my);
    x.fillStyle = 'rgba(238,240,242,.035)';
    x.strokeStyle = 'rgba(200,218,240,.16)';
    x.lineWidth = 1.2;
    const rn = Math.ceil(this.im.length / this.col);
    for (let j = 0; j < rn; j++) {
      const y = j * (this.ch + this.gy) - this.inal / 2;
      x.fillStyle = '#0c0f14';
      x.fillRect(-this.lat / 2 - 900, y - 30, this.lat + 1800, this.ch + 60);
      x.fillStyle = 'rgba(200,212,228,.20)';
      for (let q = -this.lat / 2 - 880; q < this.lat / 2 + 880; q += 34) {
        x.beginPath();
        x.roundRect(q, y - 22, 17, 12, 3);
        x.roundRect(q, y + this.ch + 10, 17, 12, 3);
        x.fill();
      }
    }
    this.im.forEach((im, i) => {
      const [a, b] = this.poz(i),
        t0 = 0.03 + (Math.abs((i % this.col) - 1) + Math.floor(i / this.col)) * 0.045,
        q = iese5(pas(u, t0, t0 + 0.4)),
        ales = i === this.ales,
        st = ales ? 1 : mix(1, 0.42, pas(u, D * 0.38, D * 0.52));
      if (q <= 0) return;
      x.globalAlpha = q;
      const k = Math.max(this.cw / im.width, this.ch / im.height),
        w = im.width * k,
        h = im.height * k;
      x.save();
      x.beginPath();
      x.rect(a, b, this.cw, this.ch);
      x.clip();
      x.filter = `saturate(.78) brightness(${(st * mix(1.6, 0.96, q)).toFixed(3)})`;
      x.drawImage(im, a + (this.cw - w) / 2, b + (this.ch - h) / 2, w, h);
      x.restore();
      x.globalAlpha = 1;
    });
    const c = io(pas(u, D * 0.36, D * 0.56));
    if (c > 0) cercRosu(x, mx, my, this.cw * 0.6, this.ch * 0.74, c, 1 - pas(g, 0.35, 0.7));
    x.restore();
    if (g > 0.55) {
      const al = io(pas(g, 0.55, 0.95));
      await this.f.pune(Math.max(0, u - D * 0.8), D);
      curata(r);
      this.e.desen(r);
      x.save();
      x.globalAlpha = al;
      x.drawImage(gl, 0, 0);
      x.restore();
    }
    if (this.z) {
      const al = 1 - pas(g, 0, 0.3);
      if (al > 0) {
        umbraText(x, this.z.y0, this.z.jos, 0.9 * al * pas(u, 0, 0.3));
        const M = this.z.mare;
        curata(r);
        M.metal.desen(r, {
          x: this.z.x,
          y: this.z.yb,
          k: this.z.k,
          front: mix(-300, M.lat + 400, io(pas(u, 0.12, 0.55))),
          luciu: mix(-900, M.lat + 900, io(pas(u, 0.8, D * 0.7))),
        });
        x.save();
        x.globalAlpha = al;
        umbra(x, gl);
        x.drawImage(gl, 0, 0);
        x.restore();
        this.z.mici(x, u, { iesi: D * 0.7 });
      }
    }
  }
  repede(u) {
    const D = this.d.dur;
    return u > D * 0.74 && u < D * 0.97 ? 7 : 1;
  }
}
const tinute = new Map();
const imagineTinuta = (u) => {
  if (!tinute.has(u)) {
    const im = new Image();
    im.src = u;
    tinute.set(
      u,
      im.decode().then(() => im),
    );
  }
  return tinute.get(u);
};
// cercul tras cu markerul: puțin strâmb, cu capătul trecut peste început și cu grosime care variază
export const cercRosu = (x, cx, cy, a, b, p, al = 1, gros = 11) => {
  if (al <= 0) return;
  x.save();
  x.globalAlpha = al;
  x.lineCap = 'round';
  x.strokeStyle = C.rosu;
  const N = 130,
    tot = Math.PI * 2 * 1.1,
    P = (i) => {
      const q = (i / N) * tot - 2.15,
        m = 1 + 0.035 * Math.sin(q * 2 + 0.7) + (0.055 * i) / N;
      return [cx + Math.cos(q) * a * m, cy + Math.sin(q) * b * m];
    };
  const n = Math.floor(N * p);
  for (const [w, o] of [
    [1.0, 0.9],
    [0.55, 0.35],
  ]) {
    for (let i = 0; i < n; i++) {
      const [x0, y0] = P(i),
        [x1, y1] = P(i + 1);
      x.globalAlpha = al * o;
      x.lineWidth = gros * w * (0.82 + 0.3 * Math.sin(i * 0.13 + 1) + 0.1 * zar(i)) * Math.min(1, 0.45 + i / 14) * Math.min(1, 0.4 + (N - i) / 16);
      x.beginPath();
      x.moveTo(x0, y0);
      x.lineTo(x1, y1);
      x.stroke();
    }
  }
  x.restore();
};
