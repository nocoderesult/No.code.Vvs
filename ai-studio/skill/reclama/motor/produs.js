// Stilul „produs”: o singură poză, lumină bună, o singură propoziție. Produsul e luminat, restul camerei e stins, iar textul stă pe loc gol.
import * as T from 'three';
import { W, H, FPS, C, cl, mix, pas } from '/m/st.js';

const neted = (k) => ((k = cl(k)), k * k * (3 - 2 * k)),
  iesi = (k) => 1 - (1 - cl(k)) ** 4;

// ---- textul: o singură literă, două grosimi, la stânga, pe aceeași margine
export const MARG = 84,
  MARE = 122,
  RAND = 1.03,
  SUS = 440;
const litera = (x, gr, m, sp) => {
  x.font = `${gr} ${m}px Geist`;
  x.letterSpacing = sp * m + 'px';
  x.textAlign = 'left';
  x.textBaseline = 'alphabetic';
};
const lat = (x, s, gr, m, sp = -0.045) => (litera(x, gr, m, sp), x.measureText(s).width);
// rupe propoziția în cel mult trei rânduri cât mai egale; dacă omul (sau Claude) a pus deja „\n”, rămâne cum a scris
export function randuri(x, text, { m = MARE, max = W - 2 * MARG, gr = 600, min = 84 } = {}) {
  const T = String(text || '')
    .replace(/\*/g, '')
    .trim();
  if (!T) return { L: [], m };
  const incape = (L, m) => L.every((s) => lat(x, s, gr, m) <= max);
  for (; m >= min; m -= 2) {
    if (T.includes('\n')) {
      const L = T.split(/\s*\n\s*/);
      if (incape(L, m)) return { L, m };
      continue;
    }
    if (incape([T], m)) return { L: [T], m };
    const q = T.split(/\s+/);
    for (let n = 2; n <= (m > 104 ? 2 : 3); n++) {
      let bun = null;
      const cauta = (de, L) => {
        if (L.length === n - 1) {
          const Z = [...L, q.slice(de).join(' ')],
            l = Math.max(...Z.map((s) => lat(x, s, gr, m)));
          if (de < q.length && l <= max && (!bun || l < bun.l)) bun = { L: Z, l };
          return;
        }
        for (let i = de + 1; i < q.length; i++) cauta(i, [...L, q.slice(de, i).join(' ')]);
      };
      cauta(0, []);
      if (bun) return { L: bun.L, m };
    }
  }
  return { L: T.split(/\s*\n\s*/), m: min };
}
export function rand(x, s, px, y, m, { gr = 600, col = C.hartie, sp = -0.045, k = 1, a = 1, dy = 0 } = {}) {
  if (k <= 0 || a <= 0) return;
  x.save();
  x.beginPath();
  x.rect(0, y - m * 1.04, W, m * 1.4);
  x.clip();
  x.globalAlpha *= a;
  litera(x, gr, m, sp);
  x.fillStyle = col;
  x.fillText(s, px, y + (1 - iesi(k)) * m * 1.15 + dy);
  x.restore();
}
// titlul urcă din spatele unei linii și pleacă repede; de < 0 înseamnă că e pe ecran din primul cadru
const titlu = (x, R, u, de, pana) => {
  if (u < de || u >= pana + 0.16) return;
  const a = 1 - pas(u, pana, pana + 0.16);
  R.L.forEach((s, i) => rand(x, s, MARG, SUS + i * R.m * RAND, R.m, { k: pas(u, de + i * 0.07, de + i * 0.07 + 0.6), a, dy: -22 * (1 - a) }));
};
// sus, în stânga: numele firmei sau, dacă nu e dat, monograma S&T
function semnul(x, A) {
  const P = A.P;
  if (P.nume) return rand(x, P.nume, MARG, 290, 40, { gr: 600, sp: -0.02 });
  if (P.semn === false) return;
  const k = 0.0404;
  x.save();
  x.translate(MARG + 771 * k, 268 - 545 * k);
  x.scale(k, k);
  x.globalAlpha = 0.92;
  x.fillStyle = C.aur;
  for (const L of Object.values(A.M.d.litere)) x.fill(new Path2D(L), 'evenodd');
  x.restore();
}

// ---- poza: produsul e un strat, fundalul alt strat, fiecare mișcat după cât e de departe
const mem = new Map();
class Poza {
  static ia(d) {
    if (!mem.has(d.dir)) mem.set(d.dir, new Poza(d));
    return mem.get(d.dir);
  }
  constructor(d) {
    this.d = d;
    const [x0, y0, x1, y1] = d.cutie;
    this.B = [x0 * d.w, y0 * d.h, x1 * d.w, y1 * d.h];
  }
  async incarca() {
    const ia = async (n, mip) => {
      const t = await new T.TextureLoader().loadAsync(`${this.d.dir}/${n}`);
      t.colorSpace = T.NoColorSpace;
      t.anisotropy = 16;
      t.generateMipmaps = mip;
      t.minFilter = mip ? T.LinearMipmapLinearFilter : T.LinearFilter;
      return t;
    };
    const [tP, tM, tD, tF, tFD] = await Promise.all([
      ia('poza.jpg', true),
      ia('masca.png', true),
      ia('adancime.png'),
      ia('fundal.png', true),
      ia('fundal-ad.png'),
    ]);
    const d = this.d,
      B = this.B,
      v = (q) => ({ value: q });
    // cât de aprins rămâne fundalul: o poză făcută pe alb e stinsă mult, una deja întunecată aproape deloc
    const f = d.stins ?? cl(0.06 / Math.max(d.fund, 0.004), 0.05, 1);
    // produsul: negrul la negru și albul aproape de alb, dar cel mult o treime de treaptă de lumină în plus
    const [jos, sus] = d.niveluri,
      n0 = Math.min(jos * 0.8, 0.02),
      n1 = cl((d.lumina || 1) * (0.8 / Math.max(sus - n0, 0.05)), 0.8, 1.35);
    this.u = {
      P: v(tP),
      A: v(tM),
      D: v(tD),
      F: v(tF),
      FD: v(tFD),
      S: v(new T.Vector2(d.w, d.h)),
      B: v(new T.Vector4(...B)),
      cam: v(new T.Vector3()),
      par: v(new T.Vector2()),
      niv: v(new T.Vector2(n0, n1)),
      stins: v(f),
      zona: v(d.fel === 'zona' ? 1 : 0),
      lum: v(1),
      banda: v(9),
      abur: v(0),
      tp: v(0),
      sem: v(0),
      loc: v(1),
    };
    const s = new T.Scene();
    s.add(
      new T.Mesh(
        new T.PlaneGeometry(2, 2),
        new T.ShaderMaterial({ uniforms: this.u, depthTest: false, depthWrite: false, vertexShader: VS, fragmentShader: FS }),
      ),
    );
    this.s = s;
    this.c = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  }
  // unde stă camera ca produsul să cadă în zona lui: pe toată lățimea, sub text. Ce e tăiat în poză se duce la marginea ecranului
  baza({ sus = 800, jos = 1560, lat = 880 } = {}) {
    const d = this.d,
      [x0, y0, x1, y1] = this.B,
      w = x1 - x0,
      h = y1 - y0,
      a = d.atinge,
      inalt = h / w > 1.25;
    let z = inalt ? Math.min(1080 / h, 760 / w) : Math.min(lat / w, (jos - sus) / h);
    if (a.stanga || a.dreapta) z = Math.max(z, (a.stanga && a.dreapta ? W * 1.02 : 980) / w);
    let cx = (x0 + x1) / 2,
      cy = inalt ? y0 - (sus - 40) / z + H / 2 / z : (y0 + y1) / 2 - ((sus + jos) / 2 - H / 2) / z;
    if (a.stanga && !a.dreapta) cx = x0 + W / 2 / z;
    if (a.dreapta && !a.stanga) cx = x1 - W / 2 / z;
    if (a.jos) cy = Math.min(cy, d.h - H / 2 / z);
    return { x: cx, y: cy, z };
  }
  desen(x, gl, r, q, { u = 0, lum = 1, banda = 9, abur = 0, loc = 1 } = {}) {
    const U = this.u;
    U.cam.value.set(q.x, q.y, q.z);
    U.par.value.set(q.px || 0, q.py || 0);
    U.lum.value = lum;
    U.banda.value = banda;
    U.abur.value = abur;
    U.tp.value = u;
    U.loc.value = loc;
    U.sem.value = Math.round(u * FPS) % 97;
    r.setRenderTarget(null);
    r.setClearColor(0, 0);
    r.clear();
    r.render(this.s, this.c);
    x.drawImage(gl, 0, 0);
  }
}
const VS = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }',
  FS = `
  precision highp float; varying vec2 v;
  uniform sampler2D P,A,D,F,FD; uniform vec2 S,par,niv; uniform vec3 cam; uniform vec4 B; uniform float stins,zona,lum,banda,abur,tp,sem,loc;
  float zg(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
  float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(zg(i),zg(i+vec2(1.,0.)),f.x), mix(zg(i+vec2(0.,1.)),zg(i+vec2(1.,1.)),f.x), f.y); }
  float fb(vec2 p){ float a=.5, s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p+3.1; a*=.5; } return s; }
  vec2 uv(vec2 p){ return vec2(p.x, S.y-p.y)/S; }
  vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
  void main(){
    vec2 f = vec2(v.x*1080., (1.-v.y)*1920.), p = cam.xy + (f - vec2(540.,960.))/cam.z, q = p, g = p;
    for(int i=0;i<5;i++){ q = p + par*(texture2D(D, uv(q)).r - .55); g = p + par*(texture2D(FD, uv(g)).r - .55); }
    vec2 lp = vec2(B.z-B.x, B.w-B.y), bz = vec2((B.x+B.z)*.5, B.w);          // lățimea și înălțimea produsului, punctul unde stă pe masă

    // fundalul: poza fără produs. Lângă produs rămâne masa adevărată, mai departe se pierde în neclar
    vec2 af = max(max(-g, g - S), 0.);                                       // cât am ieșit din poză
    float afara = length(af)/lp.x, marg = min(min(g.x, S.x-g.x), min(g.y, S.y-g.y))/lp.x;
    vec2 cu = uv(clamp(g, vec2(2.), S-2.));
    vec3 neclar = lin(textureLod(F, cu, clamp(afara*9., 0., 6.)).rgb), clar = lin(texture2D(P, cu).rgb);
    float departe = length((g - bz)/vec2(lp.x*1.15, lp.x*.75));
    float ac = texture2D(A, cu, 3.).r;
    float kc = (1.-smoothstep(.55, 1.15, departe))*smoothstep(0., .10, marg)*(1.-smoothstep(.004, .05, ac));
    vec3 b = mix(neclar, clar, kc);
    float lb = dot(b, vec3(.2126,.7152,.0722));
    b = mix(vec3(lb)*vec3(.86,.95,1.10), b, mix(.62, 1., kc));                // cu cât e mai departe, cu atât e mai aproape de negrul rece al mărcii
    float balta = exp(-dot((g-bz)/vec2(lp.x*.95, lp.x*.62), (g-bz)/vec2(lp.x*.95, lp.x*.62))*.9);
    b *= mix(stins, mix(stins, 1., min(1., stins*2.4 + .12)), balta) * mix(.55, 1., balta);
    vec2 um = (g - vec2(bz.x, bz.y - lp.y*.02))/vec2(lp.x*.56, lp.x*.085);
    b *= 1. - .55*exp(-dot(um,um)*1.3)*(1.-zona);                             // umbra de sub produs

    // produsul: marginea ia culoarea de puțin mai înăuntru, ca să nu rămână dungă din fundalul vechi
    vec2 t = 3.*S.x/2048./S*vec2(1.,1.);
    float a = texture2D(A, uv(q)).r;
    vec2 gr = vec2(texture2D(A, uv(q)+vec2(t.x,0.)).r - texture2D(A, uv(q)-vec2(t.x,0.)).r, texture2D(A, uv(q)-vec2(0.,t.y)).r - texture2D(A, uv(q)+vec2(0.,t.y)).r);
    vec3 c = lin(texture2D(P, uv(q + gr*(1.-a)*5.*S.x/2048.)).rgb);
    c = max(c - niv.x, 0.)*niv.y;
    if(q.x<0.||q.y<0.||q.x>S.x||q.y>S.y) a = 0.;
    c *= 1. - .30*(1.-smoothstep(.55, .98, a))*(1.-zona);
    c = mix(b, c, a);
    float l = dot(c, vec3(.2126,.7152,.0722));

    // lumina: o fâșie puțin înclinată care trece peste produs; înainte să se aprindă, doar ea îl arată
    float d = (f.x + (f.y-1100.)*.35)/1080. - banda, fa = exp(-d*d*16.);
    c *= mix(.055, 1., lum) + fa*(1.-lum)*.9;
    c += (1.-c)*c*fa*lum*smoothstep(.1,.6,l)*1.1*mix(.25,1.,a);
    if(abur > .001){
      vec2 h = (g - vec2(bz.x, B.y))/lp.x; h.y = -h.y;
      vec2 s = vec2(h.x*3.4, h.y*1.7 - tp*.62);
      float w = fb(s + vec2(0., -tp*.25)), e = fb(s*1.25 + 2.1*vec2(w, fb(s + 5.2)) - .4);
      float m = exp(-h.x*h.x/(.05 + .16*max(h.y,0.))) * smoothstep(-.22, .06, h.y) * (1. - smoothstep(.16, .62, h.y));
      c += vec3(.8,.86,.95) * pow(smoothstep(.42, .95, e), 1.4) * m * (1.-a) * abur * (.35 + .65*lum + fa);
    }
    // sus e loc curat pentru text, jos stă interfața aplicației
    float sus = (1.-smoothstep(120., 780., f.y))*loc, jos = smoothstep(1420., 1920., f.y);
    vec2 r = (f - vec2(540.,1060.))/vec2(900.,1240.);
    c *= (1. - .72*sus)*(1. - .72*jos)*(1. - .25*smoothstep(.55,1.25,length(r)));
    c = mix(c, min(c, vec3(.035,.038,.045)), (1.-smoothstep(420., 700., f.y))*loc*(1.-a));   // sub text, fundalul nu trece de un gri închis
    vec3 o = max(pow(max(c,0.), vec3(1./2.2)), vec3(5.,6.,8.)/255.*.9);
    o += (zg(gl_FragCoord.xy + sem*17.31) - .5)*2.4/255.;                      // grăunte fin: fără dungi în negru
    gl_FragColor = vec4(o, 1.);
  }`;

class Scena {
  constructor(A, d) {
    this.A = A;
    this.d = d;
    this.farasemn = this.farafinisaj = true; // își pune singură semnul și grăuntele
    this.p = Poza.ia(d.poza);
  }
  async pregateste() {
    await (this.p.gata ||= this.p.incarca());
    const x = document.createElement('canvas').getContext('2d');
    this.R = randuri(x, this.d.text);
    this.rj = String(this.d.rand || '')
      .split(/\s*\n\s*/)
      .filter(Boolean);
    let m = 44;
    while (m > 34 && this.rj.some((s) => lat(x, s, 500, m, -0.02) > W - 2 * MARG)) m--;
    this.mj = m;
    this.cald = this.d.abur ? 0.17 : 0;
  }
}

// 1. se aprinde lumina: textul e întreg din primul cadru, produsul se ghicește, apoi vine lumina pe bătaie
export class Aprinde extends Scena {
  get repere() {
    return { aprinde: this.aprind };
  }
  get aprind() {
    return (this.d.aprinde || 2) * (this.A.P.bataie || 0.5);
  }
  async desen(x, gl, r, u) {
    const D = this.d.dur,
      a = this.aprind,
      q = this.p.baza(),
      k = u / D;
    this.p.desen(
      x,
      gl,
      r,
      { ...q, z: q.z * mix(1, 1.035, k), px: mix(26, -26, neted(k)) },
      {
        u,
        lum: mix(0.2, 1, iesi(pas(u, a - 0.03, a + 0.5))),
        banda: u < a ? mix(-0.35, 0.75, neted(pas(u, 0, a))) : mix(-0.6, 1.7, pas(u, a - 0.1, a + 1.7)),
        abur: this.cald * pas(u, a, a + 1),
      },
    );
    titlu(x, this.R, u, -9, D - (this.d.pleaca === false ? -1 : 0.14));
    semnul(x, this.A);
  }
}
// 2. de aproape: aceeași poză, câte o bucată pe fiecare lovitură
export class Aproape extends Scena {
  get repere() {
    return { taie: this.d.detalii.map((q) => q.t0) };
  }
  async desen(x, gl, r, u) {
    const L = this.d.detalii,
      i = Math.max(
        0,
        L.findLastIndex((q) => u >= q.t0 - 1e-6),
      ),
      { loc, t0, dur } = L[i],
      k = pas(u, t0, t0 + dur),
      d = this.p.d,
      s = i % 2 ? -1 : 1,
      z = Math.max(W / d.w, H / d.h) * loc[2],
      vx = (s * 100) / z,
      vy = ((i % 3) - 1) * (26 / z);
    // nu iese din poză: la margine rămâne doar cât e adevărat
    const tine = (v, tot, ecran) => cl(v, Math.min(tot / 2, ecran / 2 / z + 60 / z), Math.max(tot / 2, tot - ecran / 2 / z - 60 / z));
    this.p.desen(
      x,
      gl,
      r,
      {
        x: tine(loc[0] * d.w, d.w, W) + vx * (k - 0.5),
        y: tine(loc[1] * d.h, d.h, H) + vy * (k - 0.5),
        z: z * (1 + 0.035 * k),
        px: vx * (k - 0.5),
        py: vy * 0.5 * (k - 0.5),
      },
      {
        u,
        banda: mix(-0.35, 1.35, k),
        loc: 0,
      },
    );
  }
}
// 3. reclama: produsul, o propoziție și unde îl găsești
export class Afis extends Scena {
  get repere() {
    return { titlu: 0.06, rand: this.rj?.length ? 0.4 : 0 };
  }
  async desen(x, gl, r, u) {
    const D = this.d.dur,
      q = this.p.baza(),
      k = u / D;
    this.p.desen(
      x,
      gl,
      r,
      { ...q, z: q.z * mix(1, 1.045, k), px: mix(-24, 24, k) },
      { u: u + 5, banda: mix(-0.6, 1.8, pas(u, 0.3, 2.3)), abur: this.cald },
    );
    titlu(x, this.R, u, 0.06, 99);
    const y = SUS + (this.R.L.length - 1) * this.R.m * RAND + 98;
    this.rj.forEach((s, i) =>
      rand(x, s, MARG, y + i * 58, this.mj, { k: pas(u, 0.36 + i * 0.07, 0.96 + i * 0.07), gr: 500, col: C.text, sp: -0.02 }),
    );
    semnul(x, this.A);
  }
}
