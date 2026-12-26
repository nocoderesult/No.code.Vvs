// 003 · Un rând. Tot filmul într-o pagină: window.gata → durata; window.seek(t) → desenează exact cadrul de la t.
// Montajul complicat (un oraș de blocuri) se strânge într-o linie, linia devine rândul din Claude Code, iar din rând iese reclama.
import * as T from 'three';
import {
  W,
  H,
  FPS,
  C,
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
  renderer,
  fonturi,
  Fundal,
  Final,
  Monograma,
  aura,
  finisaj,
} from '/m/st.js';
import { Fraza, semn, fontMare, imagine, curata, umbraText, umbra, cercRosu } from '/m/scene.js';
import { Lume, panza, tex, bloc } from '/f/lume.js';

const v = document.getElementById('c').getContext('2d'),
  gl = document.createElement('canvas'),
  [foaie, x] = panza(W, H),
  [medie, mm] = panza(W, H);
let D, Q, r, M, oras, masa, strada, fin, Z;

// ---- textul de sus: întâi conturul, apoi aurul; cuvintele mici vin pe rând
const titlu = (z, u, { iesi = 1e9, la = 0.1, luciu = 0.75, um = 1, dur = 0.34 } = {}) => {
  const al = 1 - io(pas(u, iesi, iesi + 0.14)),
    m = z.mare;
  if (al <= 0 || u < 0) return;
  if (um) umbraText(x, z.y0, z.jos, um * al * pas(u, 0, 0.12));
  m.contur(x, z.x, z.yb, z.k, io3(pas(u, -0.12, la + 0.16)), { gros: 2.2, al: 0.95 * al * (1 - pas(u, la + 0.2, la + dur + 0.1)) });
  curata(r);
  m.metal.desen(r, {
    x: z.x,
    y: z.yb,
    k: z.k,
    front: mix(-300, m.lat + 420, io(pas(u, la, la + dur))),
    luciu: mix(-900, m.lat + 900, io(pas(u, luciu, luciu + 0.7))),
  });
  x.save();
  x.globalAlpha = al;
  umbra(x, gl);
  x.drawImage(gl, 0, 0);
  x.restore();
  z.mici(x, u, { iesi });
};
const linieAur = (x0, x1, y, al, g = 3) => {
  if (al <= 0) return;
  const q = x.createLinearGradient(x0, 0, x1, 0);
  q.addColorStop(0, rgba(C.aurJos, 0.15));
  q.addColorStop(0.5, C.aurSus);
  q.addColorStop(1, rgba(C.aurJos, 0.15));
  x.save();
  x.globalAlpha = al;
  x.shadowColor = rgba(C.aur, 0.9);
  x.shadowBlur = 26;
  x.fillStyle = q;
  x.fillRect(x0, y - g / 2, x1 - x0, g);
  x.fillRect(x0, y - g / 2, x1 - x0, g);
  x.restore();
};
const imag = (dir, n) => imagine(`/l/${dir}/${String(n).padStart(4, '0')}.jpg`);

// ---- 1. ORAȘUL: un montaj cât un cartier, cu piste, cadre, unde și curbe
class Oras {
  async pregateste() {
    const L = (this.L = new Lume(r, { fov: 38, ceata: 0.075, spot: [-5, 8, 3.2], la: [1.4, 0, -1.8], tare: 235, unghi: 0.66, cer: 0.3 }));
    const [c, k] = panza(4096, 4096),
      N = 16,
      h = 256,
      P = await Promise.all(['aluat', 'crestat', 'cuptor', 'taiat'].flatMap((n) => [1, 2, 3].map((i) => imagine(`/l/brut/${n}-${i}.jpg`)))),
      et = ['Dizolvare 12f', 'Corecție culoare', 'Mască 04', 'Stabilizare', 'Curbă viteză', 'Cadru cheie', 'Titlu 02', 'Zgomot'];
    k.fillStyle = '#e4e7eb';
    k.fillRect(0, 0, 4096, 4096);
    const fel = ['fx', 'text', 'fx', 'film', 'film', 'fx', 'film', 'film', 'text', 'film', 'unda', 'unda', 'fx', 'unda', 'unda', 'unda'];
    this.fel = fel;
    for (let i = 0; i < N; i++) {
      const y = i * h;
      k.save();
      k.beginPath();
      k.rect(0, y, 4096, h);
      k.clip();
      if (fel[i] === 'film') {
        for (let q = 0; q < 12; q++) k.drawImage(P[(q * 5 + i * 3) % 12], q * 342, y + 44, 340, h - 52);
        k.fillStyle = '#1b222c';
        k.font = '500 30px Mono';
        for (let q = 0; q < 6; q++)
          k.fillText(['aluat_03', 'crestat_01', 'cuptor_07', 'taiat_02'][(q + i) % 4] + `.mp4  00:0${q}:1${i % 10}`, q * 690 + 14, y + 33);
      } else if (fel[i] === 'unda') {
        k.fillStyle = '#46505e';
        for (let q = 0; q < 1024; q++) {
          const a = (0.15 + 0.85 * Math.abs(Math.sin(q * 0.043 + i) * Math.sin(q * 0.011 + i * 2))) * (0.35 + 0.65 * zar(q + i * 99)) * h * 0.42;
          k.fillRect(q * 4, y + h / 2 - a, 2.6, 2 * a);
        }
      } else {
        k.fillStyle = fel[i] === 'fx' ? '#cfd5dc' : '#f2f4f6';
        k.fillRect(0, y, 4096, h);
        k.strokeStyle = 'rgba(27,34,44,.28)';
        k.lineWidth = 5;
        k.beginPath();
        if (fel[i] === 'fx')
          for (let q = -h; q < 4096; q += 34) {
            k.moveTo(q, y + h);
            k.lineTo(q + h, y);
          }
        k.stroke();
        k.fillStyle = '#1b222c';
        k.font = '700 74px Mono';
        for (let q = 0; q < 6; q++) k.fillText(et[(q * 3 + i) % 8], q * 690 + 26, y + 154);
      }
      k.restore();
    }
    const t = tex(c);
    t.wrapS = T.RepeatWrapping;
    const sus = new T.MeshStandardMaterial({ map: t, roughness: 0.75 }),
      F = [L.alb, L.alb, sus, L.alb, L.alb, L.alb];
    this.B = [];
    let s = 3;
    for (let i = 0; i < N; i++) {
      const z = 1.5 - i * 0.6,
        inalt = { film: 0.34, unda: 0.2, text: 0.15, fx: 0.1 }[fel[i]];
      for (let a = -8 + zar(++s); a < 11;) {
        const l = mix(0.45, 2.3, zar(++s) ** 1.5),
          g = zar(++s) < 0.22 ? mix(0.3, 1.1, zar(++s)) : 0.035,
          m = new T.Mesh(bloc(l, inalt, 0.5, [a / 8, (a + l) / 8, 1 - (i + 1) / N, 1 - i / N]), F);
        m.castShadow = m.receiveShadow = true;
        m.position.set(a + l / 2, inalt / 2, z);
        L.S.add(m);
        this.B.push({ m, z, h: inalt, x: a + l / 2, q: zar(s + 50) });
        a += l + g;
      }
    }
    // curbele de mișcare, cu cadrele lor cheie
    this.aur = new T.MeshStandardMaterial({
      color: new T.Color(0.86, 0.72, 0.5),
      emissive: new T.Color(0.32, 0.25, 0.15),
      metalness: 0.4,
      roughness: 0.35,
    });
    this.K = new T.Group();
    for (let i = 0; i < 9; i++) {
      const z = 1.1 - i * 0.95,
        p = Array.from({ length: 7 }, (_, j) => new T.Vector3(-5 + j * 2.1 + zar(i * 9 + j) * 0.9, 0.42 + zar(i * 31 + j * 7) * 0.62, z));
      const u = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(p), 120, 0.0085, 6), this.aur);
      this.K.add(u);
      for (const q of p) {
        const d = new T.Mesh(new T.OctahedronGeometry(0.05), this.aur);
        d.position.copy(q);
        this.K.add(d);
      }
    }
    L.S.add(this.K);
    // capul de redare: o lamă de lumină peste toate pistele
    this.cap = new T.Group();
    const lama = new T.Mesh(new T.BoxGeometry(0.02, 0.02, 12), this.aur),
      geam = new T.Mesh(
        new T.PlaneGeometry(12, 0.5),
        new T.MeshBasicMaterial({ color: C.aur, transparent: true, opacity: 0.16, side: T.DoubleSide, depthWrite: false }),
      );
    geam.rotation.y = Math.PI / 2;
    geam.position.y = -0.25;
    this.cap.add(lama, geam);
    L.S.add(this.cap);
  }
  // u: de la începutul filmului; s: secunda la care începe strângerea
  desen(u, s) {
    const L = this.L,
      e = io3(pas(u, s - 0.02, s + 0.66)),
      cx = mix(0.4, 1.5, u / s) * (1 - e) + 1.9 * e;
    L.priveste(
      [cx - mix(1.5, 0, e), mix(mix(1.75, 2.15, u / s), 3.1, e), mix(3.5, 4.9, e)],
      [cx + mix(0.35, 0, e), 0, mix(-1.35, 0, e)],
      mix(-0.05, 0, e),
      0.13,
    );
    for (const b of this.B) {
      const t0 = s + 0.02 + 0.2 * b.q + 0.012 * Math.abs(b.z),
        q = io3(pas(u, t0, t0 + 0.42)),
        val = u < s ? 0.05 * Math.max(0, Math.sin(b.x * 1.3 - u * 5 + b.z)) : 0;
      b.m.position.z = mix(b.z, 0, q);
      b.m.scale.set(1, mix(1 + val * 3, 0.05, q), mix(1, 0.05, q));
      b.m.position.y = (b.h * b.m.scale.y) / 2;
      b.m.visible = u < s + 0.66;
    }
    const k = 1 - io(pas(u, s, s + 0.26));
    this.K.visible = k > 0.01;
    this.K.scale.y = Math.max(0.01, k);
    this.cap.position.set(cx - 0.75 + u * 0.55, 0.52, -3.4);
    this.cap.visible = u < s;
    L.desen(x, gl, { t: u + 2, ceata: 1, lum: mix(1.05, 0.3, e), repede: this.repede(u, s) > 1 });
    this.linie = L.pe([cx, 0.012, 0])[1];
  }
  repede = (u, s) => (u > s && u < s + 0.6 ? 4 : 1);
}

// ---- 2. RÂNDUL: fereastra Claude Code, desenată din înregistrarea adevărată a terminalului
const PATRU = { '█': 15, '▐': 10, '▌': 5, '▀': 3, '▄': 12, '▛': 7, '▜': 11, '▙': 13, '▟': 14, '▝': 2, '▘': 1, '▗': 8, '▖': 4 };
// culorile terminalului: cele 256 standard; 174 e portocaliul lui Claude, care în culori întregi e cel de mai jos
const ansi = (n) => {
  if (n === 174) return '#d77757';
  if (n < 16) return { 1: '#d4705f', 3: C.aur, 4: '#7d93b5', 8: C.ceata, 15: C.hartie }[n] || C.text;
  const h = (v) => v.toString(16).padStart(2, '0'),
    q = (v) => (v ? 55 + v * 40 : 0);
  if (n > 231) return '#' + h(8 + (n - 232) * 10).repeat(3);
  n -= 16;
  return '#' + h(q(Math.floor(n / 36))) + h(q(Math.floor(n / 6) % 6)) + h(q(n % 6));
};
const celule = (rand, X, Y, cw, lh) => {
  let col = 0;
  for (const [t, st] of rand) {
    const [f, b, d] = st.split('|');
    x.font = `${b === '1' ? 700 : 500} ${(cw / 0.6).toFixed(2)}px Mono`;
    x.fillStyle = f === '' || f === 'null' ? C.text : f[0] === '#' ? f : ansi(+f);
    x.globalAlpha = d === '1' ? 0.6 : 1;
    for (const c of t) {
      const a = X + col++ * cw,
        q = PATRU[c];
      if (q)
        for (let i = 0; i < 4; i++)
          q & (1 << i) && x.fillRect(a + ((i % 2) * cw) / 2 - 0.3, Y - lh * 0.74 + ((i >> 1) * lh) / 2 - 0.3, cw / 2 + 0.6, lh / 2 + 0.6);
      else if (c === '❯') {
        x.save();
        x.lineWidth = 3.6;
        x.strokeStyle = C.aur;
        x.globalAlpha = 1;
        x.beginPath();
        x.moveTo(a + 3, Y - 22);
        x.lineTo(a + 14, Y - 11);
        x.lineTo(a + 3, Y);
        x.stroke();
        x.restore();
      } else if (c !== '─' && c.trim()) x.fillText(c, a, Y);
    }
  }
  x.globalAlpha = 1;
};
class Rand {
  constructor() {
    this.cw = 20.6;
    this.lh = 47;
    this.x = W / 2 - 24 * this.cw;
  }
  async pregateste() {
    // 70 de cadre din fiecare filmare: cartonașele rulează, nu stau
    this.im = await Promise.all(
      ['aluat', 'crestat', 'cuptor', 'taiat'].map((n) => Promise.all(Array.from({ length: 70 }, (_, i) => imag('mic/' + n, i + 1)))),
    );
  }
  // u: de la începutul scenei; linie: unde e linia strânsă din blocuri
  desen(u, linie) {
    const { t0, enter } = Q,
      zo = mix(0.95, 1, pas(u, 0.5, Q.C - t0)), // fereastra vine încet spre noi
      y0 = 1128 + (linie - 1128) / zo,
      { cw, lh } = this,
      t = u + t0,
      E = D.ecrane[Math.max(0, D.taste.filter((q) => q <= t).length)],
      d = io3(pas(u, 0.58, 0.95)),
      sus = mix(y0, 1128, d),
      jos = mix(y0, 1128 + 2 * lh + 38, d),
      Y = 1128 - 5 * lh - 26;
    const lin = iese(pas(u, 0.3, 0.6)),
      fl = Math.exp(-Math.pow((t - enter - 0.03) / 0.07, 2));
    x.save();
    x.translate(W / 2, 1128);
    x.scale(zo, zo);
    x.translate(-W / 2, -1128);
    if (d > 0) {
      const p = iese5(pas(u, 0.62, 1.0)),
        a = mix(sus, Y, p),
        b = mix(jos, jos + 34, p);
      x.save();
      x.globalAlpha = 0.93 * pas(u, 0.58, 0.72);
      x.shadowColor = 'rgba(0,0,0,.7)';
      x.shadowBlur = 60;
      x.fillStyle = C.fond;
      x.beginPath();
      x.roundRect(26, a, W - 52, b - a, 22);
      x.fill();
      x.shadowBlur = 0;
      x.strokeStyle = rgba(C.hartie, 0.16);
      x.lineWidth = 1.5;
      x.stroke();
      x.clip();
      x.globalAlpha = p;
      E.rand.slice(1, 5).forEach((q, i) => celule(q, this.x, Y + 58 + i * lh, cw, lh));
      x.globalAlpha = 1;
      const m = E.rand.findIndex((q) => q.some((w) => w[0].includes('❯'))),
        j = E.rand.findIndex((q, i) => i > m && q.some((w) => w[0].includes('─')));
      if (d > 0.7) E.rand.slice(m, j).forEach((q, i) => celule(q, this.x, sus + 52 + i * lh, cw, lh));
      // cursorul: capul de redare al montajului, rămas la capătul rândului
      const [r0, c0] = this.capat(E.rand.slice(m, j));
      x.fillStyle = C.aur;
      if (t < enter) x.fillRect(this.x + c0 * cw + 1, sus + 52 + r0 * lh - 31, cw - 3, 39);
      x.restore();
    }
    linieAur(30, W - 30, sus, lin, 3 + 5 * fl);
    if (d > 0) linieAur(30, W - 30, jos, 1, 3 + 5 * fl);
    // cele patru filmări din folder; la Enter intră în rând
    this.im.forEach((L, i) => {
      const im = L[cl(Math.floor((u - 0.95) * FPS), 0, L.length - 1)],
        p = arc(u - 0.95 - i * 0.07, 13, 0.75),
        z = intra(pas(t, enter + 0.04 + i * 0.035, enter + 0.27 + i * 0.035));
      if (p <= 0 || z >= 1) return;
      const w = 236,
        h = 133,
        cx = mix(48 + w / 2 + i * 249, W / 2, z),
        cy = mix(1398 + 66 + (1 - p) * 160, jos, z),
        s = mix(1, 0.12, z);
      x.save();
      x.globalAlpha = cl(p * 1.5) * (1 - pas(z, 0.7, 1));
      x.translate(cx, cy);
      x.scale(s, s);
      x.shadowColor = 'rgba(0,0,0,.6)';
      x.shadowBlur = 24;
      x.shadowOffsetY = 10;
      x.fillStyle = C.hartie;
      x.fillRect(-w / 2 - 4, -h / 2 - 4, w + 8, h + 8);
      x.shadowColor = 'transparent';
      x.drawImage(im, -w / 2, -h / 2, w, h);
      x.font = '500 25px Mono';
      x.textAlign = 'center';
      x.fillStyle = C.ceata;
      x.fillText(['aluat', 'crestat', 'cuptor', 'taiat'][i] + '.mp4', 0, h / 2 + 40);
      x.restore();
    });
    x.restore();
    this.sus = 1128 + (sus - 1128) * zo;
    this.jos = 1128 + (jos - 1128) * zo;
  }
  capat(R) {
    let r0 = 0,
      c0 = 2;
    R.forEach((q, i) => {
      const n = [
        ...q
          .map((w) => w[0])
          .join('')
          .trimEnd(),
      ].length;
      if (n > 2 || i === 0) [r0, c0] = [i, Math.max(2, n)];
    });
    return [r0, c0];
  }
}

// ---- 3. MASA: planșa cu cadre, foaia cu textul, rigla cu muzica; camera zboară de la una la alta
class Masa {
  async pregateste() {
    const L = (this.L = new Lume(r, { fov: 36, ceata: 0.03, spot: [1.5, 11, 5], la: [3.6, 0, -0.2], tare: 360, unghi: 0.8, cer: 0.7 }));
    // planșa făcută de skill în timpul înregistrării
    const im = (this.pl = await imagine('/l/vezi-1.jpg'));
    [this.c1, this.k1] = panza(im.width, im.height);
    this.A = L.foaie(this.c1, 3.6, { rot: 0.045, gros: 0.012 });
    this.cerc = D.cerc;
    // foaia cu textul reclamei
    [this.c2, this.k2] = panza(1300, 1180);
    this.B = L.foaie(this.c2, 1.3, { p: [3.0, 0.02, 0.1], rot: -0.02, mat: 'hartie', gros: 0.016 });
    // rigla cu muzica: unda adevărată a melodiei, cu tăieturile reclamei
    const pe = 0.74,
      dur = D.reclama,
      w = pe * dur;
    this.x0 = 5.4;
    this.pe = pe;
    [this.c3, this.k3] = panza(4096, 420);
    this.R = L.foaie(this.c3, w, { p: [this.x0 + w / 2, 0.012, 0.62], gros: 0.01 });
    this.E = await Promise.all(
      D.taieturi.map(async (t, i) => {
        const [c, k] = panza(540, 960);
        k.drawImage(
          await imag('r', i ? Math.round((t + ((D.taieturi[i + 1] ?? D.reclama) - t) * [0, 0.86, 0.9, 0.9, 0.7][i]) * 30) : 1),
          0,
          0,
          540,
          960,
        );
        const f = L.foaie(c, 0.9, { p: [this.x0 + 0.45 + t * pe, 0.86, 0], plat: false, gros: 0.09, rama: 0.05 });
        return f;
      }),
    );
    L.S.add(
      ...[-1.6, 1.9, 3.6, 5.0, 8.4, 10.6, 13.0].map((q, i) => {
        const h = [0.8, 0.5, 0.7, 0.9, 1.05, 1.3, 0.8][i],
          m = new T.Mesh(new T.BoxGeometry(0.9, h, 0.9), L.alb);
        m.position.set(q, h / 2, (i < 3 ? -2.8 : -5.6) - (i % 3) * 1.1);
        m.castShadow = m.receiveShadow = true;
        return m;
      }),
    );
  }
  loc(X, Y) {
    const { G, w, h } = this.A;
    G.updateMatrixWorld();
    return new T.Vector3((X / this.pl.width - 0.5) * w, -(Y / this.pl.height - 0.5) * h, 0).applyMatrix4(G.matrixWorld).toArray();
  }
  desen(t) {
    const { C: a, D: b, E: c, F: f } = Q,
      L = this.L,
      k = this.k1,
      [X, Y, rx, ry] = this.cerc,
      p = io(pas(t, a + 0.5, a + 0.78));
    if (t < b + 0.4) {
      k.drawImage(this.pl, 0, 0);
      if (p > 0) cercRosu(k, X, Y, rx, ry, p, 1, 9);
      this.A.t.needsUpdate = true;
    }
    if (t > a + 0.8 && t < c + 0.4) this.text(t - b);
    if (t > b + 0.6) this.rigla(t - c);
    // starea camerei la fiecare oprire: poziție, țintă
    const o0 = this.loc(820, 420),
      o1 = this.loc(X + 60, Y - 10),
      d0 = 0.8 / Math.tan((18 * Math.PI) / 180),
      S = [
        { p: [o0[0], 3.6, 2.0 + o0[2]], l: o0, r: -0.06 },
        { a: a - 0.1, b: a + 0.62, f: io3, p: [o1[0] + 0.05, 2.18, o1[2] + 1.37], l: [o1[0] - 0.065, 0, o1[2]], r: 0.05 },
        { a: b - 0.26, b: b + 0.18, f: io3, p: [3.0, 3.05, 1.95], l: [3.0, 0, 0.16], r: -0.02, sus: 0.3 },
        { a: c - 0.26, b: c + 0.24, f: io3, p: [this.x0 + 1.55, 2.7, 8.6], l: [this.x0 + 1.55, 0.66, 0], r: 0.02, sus: 0.3 },
        { a: f - 0.56, b: f, f: (q) => intra(q) * 0.5 + io3(q) * 0.5, p: [this.x0 + 0.45, 0.86, d0 + 0.002], l: [this.x0 + 0.45, 0.86, 0], r: 0 },
      ];
    let P = [...S[0].p, ...S[0].l, S[0].r],
      jos = 0.12;
    for (const s of S.slice(1)) {
      const q = s.f(pas(t, s.a, s.b)),
        n = [...s.p, ...s.l, s.r];
      P = P.map((w, i) => mix(w, n[i], q));
      P[1] += Math.sin(Math.PI * q) * (s.sus || 0);
      if (s === S.at(-1)) jos *= 1 - q;
    }
    const z = 1 - pas(t, f - 0.56, f - 0.3),
      m = Math.sin((t - a) * 1.7) * 0.03 * z;
    L.priveste([P[0] + m, P[1], P[2]], P.slice(3, 6), P[6], jos);
    L.desen(x, gl, { t, ceata: z, lum: 1, repede: this.repede(t) > 1 });
  }
  text(u) {
    const k = this.k2,
      N = D.text.reduce((q, l) => q + l.length, 0);
    let n = Math.floor(cl((u + 0.02) / 0.74) * N);
    k.fillStyle = '#c9cdd2';
    k.fillRect(0, 0, 1300, 1180);
    k.strokeStyle = 'rgba(60,80,110,.16)';
    k.lineWidth = 2;
    for (let i = 0; i < 7; i++) {
      k.beginPath();
      k.moveTo(60, 178 + i * 165);
      k.lineTo(1240, 178 + i * 165);
      k.stroke();
    }
    D.text.forEach((l, i) => {
      const y = 156 + i * 165;
      let X = 76;
      l.split(/(\*[^*]+\*)/).forEach((q) => {
        const aur = q[0] === '*',
          s = q.replace(/\*/g, '').slice(0, Math.max(0, n));
        n -= q.length;
        k.font = '600 108px BodoniTitlu';
        k.fillStyle = aur ? '#72542a' : '#10141b';
        k.fillText(s, X, y);
        const w = k.measureText(s).width;
        if (aur && s) k.fillRect(X, y + 20, w, 6);
        X += w;
        if (n < 1 && n > -q.length && s) {
          k.fillStyle = '#161b23';
          k.fillRect(X + 8, y - 84, 6, 104);
        }
      });
    });
    this.B.t.needsUpdate = true;
  }
  rigla(u) {
    const k = this.k3,
      n = D.unda.length,
      cap = cl((u + 0.1) / 1.15) * 4096;
    k.fillStyle = '#0a0e14';
    k.fillRect(0, 0, 4096, 420);
    k.fillStyle = 'rgba(238,240,242,.35)';
    for (let b = 0; b * D.bataie < D.reclama; b++) k.fillRect(((b * D.bataie) / D.reclama) * 4096, 0, 3, b % 4 ? 26 : 52);
    for (let i = 0; i < n; i++) {
      const X = (i / n) * 4096,
        a = 26 + 150 * D.unda[i] ** 1.3;
      k.fillStyle = X < cap ? C.aur : 'rgba(195,201,210,.34)';
      k.fillRect(X, 235 - a, (4096 / n) * 0.62, 2 * a);
    }
    k.fillStyle = C.aurSus;
    for (const t of D.taieturi) k.fillRect((t / D.reclama) * 4096, 0, 7, 420);
    this.R.t.needsUpdate = true;
    this.E.forEach((e, i) => {
      const q = i ? arc(u - 0.02 - (i * D.bataie) / 2, 15, 0.62) : 1;
      e.G.scale.setScalar(Math.max(0.001, q));
      e.G.position.y = 0.86 * q;
    });
  }
  repede(t) {
    const { C: a, D: b, E: c, F: f } = Q;
    for (const [p, q, n] of [
      [a - 0.1, a + 0.5, 9],
      [b - 0.22, b + 0.12, 10],
      [c - 0.22, c + 0.18, 10],
      [f - 0.42, f - 0.02, 10],
    ])
      if (t > p && t < q) return n;
    return 1;
  }
}

// ---- 4. STRADA: magazinele vecine se aprind cu reclame, al tău rămâne în întuneric
class Strada {
  async pregateste() {
    const L = (this.L = new Lume(r, { fov: 36, ceata: 0.012, spot: [-13, 24, 16], la: [0, 6, -6], tare: 260, unghi: 0.62, cer: 0.16 })),
      n = Math.round(D.reclama * 30);
    this.cadre = await Promise.all([0.93, 0.13, 0.3, 0.55, 0.785, 0.15].map((q) => imag('r', Math.round(q * n))));
    this.tx = this.cadre.map((im) => {
      const [c, k] = panza(540, 960);
      k.drawImage(im, 0, 0, 540, 960);
      return tex(c);
    });
    const [g, k] = panza(256, 256),
      gr = k.createRadialGradient(128, 128, 0, 128, 128, 128);
    gr.addColorStop(0, 'rgba(255,226,170,1)');
    gr.addColorStop(0.35, 'rgba(230,190,125,.42)');
    gr.addColorStop(1, 'rgba(200,160,100,0)');
    k.fillStyle = gr;
    k.fillRect(0, 0, 256, 256);
    const tg = tex(g),
      A = (this.A = []),
      sw = 1.3,
      sh = (sw * 16) / 9;
    let s = 1;
    for (let j = 1; j < 8; j++) {
      const t = new T.Mesh(new T.BoxGeometry(40, j * 2.35, 2.7), L.alb);
      t.position.set(0, (j * 2.35) / 2, -j * 2.7 + 0.35);
      t.castShadow = t.receiveShadow = true;
      L.S.add(t);
    }
    for (let j = 0; j < 8; j++)
      for (let i = -4; i <= 4; i++) {
        const X = i * 2.75 + (j % 2 ? 1.375 : 0),
          Z = -j * 2.7,
          Yj = j * 2.35, // magazinele urcă pe trepte, ca să li se vadă tuturor vitrina
          h = 3.0 + 0.5 * zar(++s * 3),
          G = new T.Group(),
          c = new T.Mesh(new T.BoxGeometry(2.2, h, 1.8), L.alb),
          a = new T.Mesh(new T.BoxGeometry(1.75, 0.09, 0.62), L.alb),
          e = new T.Mesh(new T.PlaneGeometry(sw, sh), new T.MeshBasicMaterial({ map: this.tx[(i + 4 + j * 2) % 6], fog: true })),
          m = (q) => new T.MeshBasicMaterial({ map: tg, transparent: true, blending: T.AdditiveBlending, depthWrite: false, opacity: q, fog: false }),
          jos = new T.Mesh(new T.PlaneGeometry(4.2, 3.4), m(0)),
          h2 = new T.Mesh(new T.PlaneGeometry(3.0, 4.2), m(0));
        c.position.y = h / 2;
        c.castShadow = c.receiveShadow = true;
        a.position.set(0, sh + 0.52, 1.15);
        a.rotation.x = 0.22;
        a.castShadow = true;
        e.position.set(0, sh / 2 + 0.24, 0.915);
        h2.position.set(0, sh / 2 + 0.24, 0.908);
        jos.rotation.x = -Math.PI / 2;
        jos.position.set(0, 0.03, 2.3);
        G.add(c, a, e, jos, h2);
        G.position.set(X, Yj, Z);
        L.S.add(G);
        A.push({ G, e, jos, h2, i, j, X, Y: Yj, Z, h, r: zar(s * 7) });
      }
    this.eu = A.find((q) => q.i === 0 && q.j === 2);
    this.vecin = A.find((q) => q.i === -1 && q.j === 2);
    this.vecin.e.material.map = this.tx[0];
    [this.cE, this.kE] = panza(540, 960);
    this.eu.e.material.map = this.tE = tex(this.cE);
    this.sh = sh;
    this.d0 = sh / 2 / Math.tan((18 * Math.PI) / 180);
    this.lampaMea = L.lampa([this.eu.X + 1.2, this.eu.Y + 9, this.eu.Z + 7.5], [this.eu.X, this.eu.Y + 1.2, this.eu.Z + 0.9], 0, 0.27, true);
  }
  // ce rulează în vitrina ta
  arata(im) {
    if (im === this.acum) return;
    this.acum = im;
    this.kE.drawImage(im, 0, 0, 540, 960);
    this.tE.needsUpdate = true;
  }
  // u: de la începutul scenei; h: secunda (tot de aici) la care începe „Comentează RUN”
  desen(u, h, run) {
    const L = this.L,
      V = this.vecin,
      E = this.eu,
      y = this.sh / 2 + 0.24,
      e = iese(pas(u, 0, 0.95)) * 0.35 + io3(pas(u, 0, 0.95)) * 0.65,
      g = io3(pas(u, h - 0.1, h + 0.75)),
      lin = (a, b, q) => a.map((w, i) => mix(w, b[i], q)),
      dr = pas(u, 0.6, h);
    let p = lin([V.X, V.Y + y, V.Z + 0.915 + this.d0], [E.X - 0.5 + dr * 0.35, E.Y + 3.2, E.Z + 20.6 - dr * 1.1], e),
      l = lin([V.X, V.Y + y, V.Z], [E.X + 0.1, E.Y + 1.7, E.Z], e);
    const o = pas(u, h, h + 2.7);
    p = lin(p, [E.X + 0.75 - 1.3 * o, E.Y + 2.1, E.Z + 8.7 - 0.3 * o], g);
    l = lin(l, [E.X, E.Y + 1.75, E.Z], g);
    L.priveste(p, l, Math.sin(Math.PI * e) * 0.05 * (1 - g), 0.13 * e + 0.16 * g);
    for (const q of this.A) {
      const on = q === V ? 1 : q === E ? 0 : this.aprins(q, u),
        st = mix(1, 0.12, g),
        eu = q === E ? io(pas(u, run, run + 0.12)) : 0,
        k = on * st + eu;
      q.e.material.color.setScalar(q === E && !eu ? 0 : 0.02 + 1.05 * k);
      q.jos.material.opacity = 0.7 * k;
      q.h2.material.opacity = 0.6 * k;
    }
    this.lampaMea.intensity = 125 * io(pas(u, run - 0.02, run + 0.1));
    L.spot.intensity = mix(175, 45, g);
    L.cer.intensity = mix(0.13, 0.06, g);
    L.desen(x, gl, { t: u + 5, ceata: 0.7 * e, lum: 1, repede: this.repede(u, h) > 1 });
    // în vitrina stinsă scrie a cui e
    const al = iese(pas(u, 0.95, 1.2)) * (1 - pas(u, h - 0.1, h + 0.12));
    if (al > 0) {
      const [a, b] = L.pe([E.X, E.Y + y, E.Z + 0.93]);
      x.save();
      x.globalAlpha = al;
      x.textAlign = 'center';
      x.fillStyle = C.hartie;
      x.font = '700 60px Manrope';
      x.fillText('firma', a, b - 10);
      x.fillText('ta', a, b + 54);
      x.restore();
    }
  }
  aprins(q, u) {
    const d = Math.hypot(q.X - this.vecin.X, q.Y - this.vecin.Y),
      a = 0.42 + Math.floor(d * 0.62 + q.r * 1.4) * (D.bataie / 4),
      k = u - a;
    return k < 0 ? 0 : k < 0.05 ? 0.9 : k < 0.09 ? 0.35 : 1;
  }
  repede = (u, h) => (u < 0.8 ? 10 : u > h && u < h + 0.6 ? 5 : 1);
}

// ---- filmul
window.gata = (async () => {
  D = await (await fetch('/l/film.json')).json();
  Q = D.q;
  await Promise.all([fonturi(), fontMare()]);
  r = renderer(gl);
  M = new Monograma(await (await fetch('/m/monograma.json')).json());
  Z = {
    A: new Fraza('Nu știi să *montezi?*', { max: 330 }),
    B: new Fraza('Uite cum face Claude o *reclamă* dintr-un singur mesaj.', { max: 300 }),
    C: new Fraza('Alege *cadrele.*', { max: 300 }),
    D: new Fraza('Scrie *textul.*', { max: 300 }),
    E: new Fraza('Și le pune pe *muzică.*', { max: 300 }),
    G: new Fraza('*Concurența ta* poate face asta diseară.', { max: 300, latime: 920, y: 372 }),
    H: new Fraza('Comentează *RUN* și îți trimit skillul.', { max: 640, latime: 900, mic: 68, y: 420 }),
  };
  oras = new Oras();
  masa = new Masa();
  strada = new Strada();
  const rd = (window.rd = new Rand());
  await Promise.all([oras.pregateste(), masa.pregateste(), strada.pregateste(), rd.pregateste()]);
  fin = new Final(r, M.d);
  return Q.sf;
})();
// întuneric în spatele titlului și al semnăturii, de sus până sub text
const noapteSus = (jos, al) => {
  const g = x.createLinearGradient(0, 0, 0, jos + 190);
  [
    [0, 0.66],
    [0.45, 0.8],
    [0.78, 0.7],
    [1, 0],
  ].forEach(([a, b]) => g.addColorStop(a, `rgba(5,6,8,${b * al})`));
  x.fillStyle = g;
  x.fillRect(0, 0, W, jos + 190);
};
const una = async (t) => {
  x.globalAlpha = 1;
  x.globalCompositeOperation = 'source-over';
  x.filter = 'none';
  x.setTransform(1, 0, 0, 1, 0, 0);
  x.fillStyle = C.noapte;
  x.fillRect(0, 0, W, H);
  let s = 0.82;
  if (t < Q.C) {
    oras.desen(t, Q.B);
    // la sfârșit, cele două linii ale rândului se deschid ca o ușă spre masă
    if (t >= Q.B) {
      const u = t - Q.B;
      window.rd.desen(u, oras.linie);
      titlu(Z.B, u, { iesi: Q.C - Q.B - 0.2 });
      const d = pas(t, Q.C - 0.24, Q.C);
      if (d > 0) {
        const a = mix(window.rd.sus, -20, intra(d) * 0.6 + io(d) * 0.4),
          b = mix(window.rd.jos, H + 20, intra(d) * 0.6 + io(d) * 0.4);
        x.save();
        x.beginPath();
        x.rect(0, a, W, b - a);
        x.clip();
        masa.desen(t);
        x.restore();
        linieAur(0, W, a, 1, 5);
        linieAur(0, W, b, 1, 5);
      }
    }
    if (t < Q.B + 0.14) titlu(Z.A, t + 0.42, { la: 0.1, iesi: Q.B + 0.42 });
  } else if (t < Q.F) {
    masa.desen(t);
    noapteSus(Z.C.jos, 0.75 * pas(t, Q.C, Q.C + 0.3) * (1 - pas(t, Q.D - 0.15, Q.D + 0.1)));
    if (t < Q.D + 0.1) titlu(Z.C, t - Q.C, { iesi: Q.D - Q.C - 0.08, la: 0.06 });
    if (t >= Q.D && t < Q.E + 0.1) titlu(Z.D, t - Q.D, { iesi: Q.E - Q.D - 0.08, la: 0.06 });
    if (t >= Q.E) titlu(Z.E, t - Q.E, { iesi: Q.F - Q.E - 0.38, la: 0.06 });
    s *= 1 - pas(t, Q.F - 0.3, Q.F - 0.1);
  } else if (t < Q.G) {
    x.drawImage(await imag('r', 1 + Math.min(D.cadre - 1, Math.floor((t - Q.F) * FPS + 1e-3))), 0, 0, W, H);
    s = 0;
  } else if (t < Q.I) {
    const u = t - Q.G,
      h = Q.H - Q.G;
    strada.arata(await imag('r', 1 + Math.min(D.cadre - 1, Math.floor((D.taieturi.at(-1) + Math.max(0, t - D.run)) * FPS))));
    strada.desen(u, h, D.run - Q.G);
    s *= pas(u, 0.1, 0.4);
    noapteSus(mix(Z.G.jos, Z.H.jos, io(pas(u, h - 0.2, h + 0.4))), pas(u, 0.1, 0.5));
    if (t < Q.H + 0.05) titlu(Z.G, u - 0.12, { iesi: h - 0.22, la: 0.05, um: 0.6 });
    if (t >= Q.H) {
      const z = Z.H,
        w = t - Q.H,
        k = D.run - Q.H;
      const m = z.mare;
      m.contur(x, z.x, z.yb, z.k, io3(pas(w, 0.05, k)), { gros: 3, al: 1 - pas(w, k + 0.05, k + 0.25) });
      curata(r);
      const b = 1 + 0.06 * Math.exp(-pas(w, k, k + 1) * 9) * (w >= k ? 1 : 0),
        kk = z.k * b;
      m.metal.desen(r, {
        x: z.x - ((b - 1) * m.lat * z.k) / 2,
        y: z.yb + ((b - 1) * 330 * z.k) / 1,
        k: kk,
        front: mix(-400, m.lat + 500, io(pas(w, k - 0.04, k + 0.16))),
        luciu: mix(-1100, m.lat + 1100, io(pas(w, k + 0.45, k + 1.2))),
      });
      umbra(x, gl, 18);
      x.drawImage(gl, 0, 0);
      aura(x, gl, 0.5 + 0.7 * Math.exp(-Math.pow((w - k - 0.08) / 0.12, 2)));
      z.mici(x, w);
    }
  } else {
    fin.desen(x, gl, t - Q.I);
    s = 0;
  }
  semn(x, M, s);
};
const cate = (t) => {
  if (t < Q.C) return Math.max(oras.repede(t, Q.B), t > Q.C - 0.24 ? 3 : 1);
  if (t < Q.F) return masa.repede(t);
  if (t < Q.G) return 1;
  return t < Q.I ? strada.repede(t - Q.G, Q.H - Q.G) : 1;
};
// pentru verificare: când și unde stă fiecare propoziție
window.texte = () =>
  [
    ['A', 0, Q.B],
    ['B', Q.B, Q.C],
    ['C', Q.C, Q.D],
    ['D', Q.D, Q.E],
    ['E', Q.E, Q.F - 0.3],
    ['G', Q.G + 0.1, Q.H - 0.1],
    ['H', Q.H, Q.I],
  ].map(([k, a, b]) => ({ k, a, b, sus: Z[k].y0, jos: Z[k].jos, lat: Z[k].mare.lat * Z[k].k }));
window.seek = async (t) => {
  t = cl(t, 0, Q.sf - 1e-4);
  const K = window.schita ? 1 : cate(t),
    cap = [Q.C, Q.F, Q.G, Q.I, Q.sf].find((q) => t < q) - 1e-4;
  for (let k = 0; k < K; k++) {
    await una(Math.min(t + (k * 0.5) / K / FPS, cap));
    mm.globalAlpha = 1 / (k + 1);
    mm.drawImage(foaie, 0, 0);
  }
  v.globalAlpha = 1;
  v.drawImage(medie, 0, 0);
  if (t < Q.F || t >= Q.G) finisaj(v, Math.round(t * FPS));
};
