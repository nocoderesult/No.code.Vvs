// 005 · O singură poză. Un burger cade în foc, urcă, coboară prin ingrediente și se adună la loc; apoi se vede că totul a pornit dintr-o poză.
// window.gata → durata; window.seek(t) → cadrul de la t.
import * as T from 'three';
import { W, H, FPS, C, FONT, cl, mix, pas, io, io3, iese, iese5, intra, arc, zar, renderer, fonturi, Final, Monograma } from '/m/st.js';
import { semn, imagine } from '/m/scene.js';
import { panza, pune, lovituri, literele, v3 } from '/v/asfalt.js';
import { markerul, trage } from '/v/marker.js';
import { Foc, incarca, MASA, D, YC } from '/f/foc.js';
import { Cuvant, fontul } from '/f/litere.js';

const gl = document.getElementById('c'),
  [foaie, x] = panza(W, H),
  [plansa, px] = panza(1024, 1024),
  [tabla, tb] = panza(W / 2, H / 2),
  STIL = JSON.parse(new URLSearchParams(location.search).get('stil') || '{}');
const SCHITA = new URLSearchParams(location.search).has('schita'); // probă de mișcare, fără urme de viteză
const DOAR = new URLSearchParams(location.search).get('doar')?.split(','); // pentru probe: numai unele obiecte
let r, A, M, ov, fin, tK;
const TB = 0.48, // 125 de bătăi pe minut
  b = (n) => TB * (n + 1);
const NUME = ['jos', 'carne', 'muraturi', 'salata', 'chifla', 'bacon'], // ordinea de desenat
  TURN = ['jos', 'muraturi', 'carne', 'salata', 'bacon', 'chifla'], // ordinea din burger, de jos în sus
  O = {},
  S = {};
const GALBEN = '#ffc52e'; // numai pentru RUN și ce ține de el; cuvintele mari sunt albe, cu josul cald
const T1 = b(4), // sare în aer
  T2 = b(17), // totul se oprește: rămâne poza
  T3 = b(24), // poza se desface în straturi
  T4 = b(32), // burgerul se adună
  T5 = b(35.2), // comentează…
  TR = b(36), // …RUN: cade pe cea mai tare bătaie din a doua parte a melodiei
  TF = b(40), // monograma
  DUR = TF + 1.95;
const RUN = b(22.7);
// loviturile mari: când și cât de tare
const LOV = [
  [b(0), 1.5],
  [T1, 0.8],
  [b(12), 0.8],
  [b(12.75), 0.7],
  [b(13.4), 0.7],
  [b(14), 1.7],
  [RUN, 0.3],
  [T3, 1.6],
  [b(28), 0.5],
  [b(29), 0.9],
  [b(30), 0.4],
  [T4, 1.9],
  [TR, 0.6],
];
const zg = (t, s) => {
  // tremur lin, fără salturi
  const i = Math.floor(t),
    f = t - i,
    k = f * f * (3 - 2 * f);
  return mix(zar(i * 1.37 + s), zar((i + 1) * 1.37 + s), k) * 2 - 1;
};
// drum prin puncte-cheie: [moment, valoare, felul în care ajunge acolo]
const drum = (t, K) => {
  if (t <= K[0][0]) return K[0][1];
  for (let i = 1; i < K.length; i++)
    if (t < K[i][0]) {
      const [a, p] = K[i - 1],
        [c, q, e = io] = K[i];
      return mix(p, q, e((t - a) / (c - a)));
    }
  return K[K.length - 1][1];
};
const lin = (k) => k,
  cade = (k) => k * k,
  cade3 = (k) => k ** 3,
  sare = (u, h = 0.5) => (u <= 0 ? 0 : 1 + h * Math.exp(-u * 7) * Math.sin(u * 19) - Math.exp(-u * 16)); // ajunge, trece puțin, revine

// ---- cuvinte mari în față, în pixeli; vin din adâncime pe bătaie
class Mare {
  constructor(text, t0, t1, { y = 640, lat = 900, max = 330, bat = null, ...cul } = {}) {
    Object.assign(this, { t0, t1, bat, y });
    this.L = new Cuvant(text, { lat, max, ...STIL, ...cul });
    this.L.G.position.set(0, H / 2 - y, 0);
    this.sus = y - this.L.em * (/[ĂÂÎ]/.test(text) ? 1.09 : 0.88) - 30; // aici se așază rândul mic
    A.fata.S.add(this.L.G);
  }
  stare(t) {
    const G = this.L.G;
    G.visible = t >= this.t0 && t < this.t1;
    if (!G.visible) return;
    this.L.cuv.forEach((g, j) => {
      const u = t - (this.bat ? this.bat[j] : this.t0 + j * 0.06),
        k = iese5(u / 0.2);
      g.visible = u >= 0;
      g.position.z = 620 * (1 - k);
      g.rotation.x = -0.5 * (1 - k);
      g.position.y = -30 * (1 - k);
    });
    this.L.nor.material.uniforms.al.value = 0.72 * cl((t - this.t0) / 0.12);
    this.L.u.lu.value = mix(-4, 9, pas(t, this.t0 + 0.25, this.t0 + 1.0));
  }
}
const scrie = (s, y, u, { px = 66, al = 1, X0 = W / 2, gros = 800, cul = C.hartie } = {}) => {
  x.save();
  x.font = `${gros} ${px}px ${FONT.text}`;
  x.shadowColor = 'rgba(0,0,0,.95)';
  const q = s.split(' '),
    sp = px * 0.26,
    l = q.map((w) => x.measureText(w).width);
  let X = X0 - (l.reduce((a, c) => a + c, 0) + sp * (q.length - 1)) / 2;
  q.forEach((w, i) => {
    const k = iese5((u - i * 0.045) / 0.26);
    if (k > 0) {
      x.globalAlpha = cl(k * 1.4) * al;
      x.fillStyle = cul;
      for (const bl of [70, 34, 10]) {
        x.shadowBlur = bl;
        x.fillText(w, X, y + 36 * (1 - k));
      }
    }
    X += l[i] + sp;
  });
  x.restore();
};

// ---- unde stă fiecare strat, când e desfăcut și când plutește sus
const DESF = { jos: 0, muraturi: 0.15, carne: 0.33, salata: 0.56, bacon: 0.78, chifla: 1.02 },
  ADANC = { jos: 0, muraturi: 0.13, carne: 0.27, salata: 0.42, bacon: 0.6, chifla: 0.5 },
  SUS = { chifla: 7.7, bacon: 5.75, salata: 3.85, carne: 1.95 },
  CEN = { chifla: 0.542, bacon: 0.343, salata: 0.128, carne: 0.013 };
const OPRIRI = [
  // [strat, sosire, plecare, cuvânt mare, cuvânt mic, lățimea, cât de sus stă cuvântul, cât de jos cel mic]
  ['chifla', b(4.95), b(6), 'CHIFLĂ', 'caldă', 1.36, 0.43, 0.46],
  ['bacon', b(6.42), b(8), 'BACON', 'crocant', 1.2, 0.24, 0.33],
  ['salata', b(8.42), b(10), 'CHEDDAR', 'topit', 1.1, 0.29, 0.42],
  ['carne', b(10.42), b(11.7), 'CARNE', 'la grătar', 1.3, 0.26, 0.36],
];
const CADE = { carne: b(12), salata: b(12.75), bacon: b(13.4), chifla: b(14) };
const strivit = (t, h, k = 1) => (t < h ? 0 : k * Math.exp(-(t - h) * 9) * Math.cos((t - h) * 34)); // burgerul se turtește și revine

const straturi = (t) => {
  const st = {},
    faza = t < T1 ? 0 : t < T2 ? 1 : t < T3 ? 2 : t < T4 ? 3 : 4;
  for (const n of NUME) {
    let X = 0,
      y = 0,
      z = 0,
      rx = 0,
      ry = 0,
      rz = 0,
      d = 0,
      rel = 1;
    const s = zar(n.length * 3.1 + n.charCodeAt(0));
    if (faza === 0) {
      const k =
        1 -
        drum(t, [
          [-0.1, 0],
          [0.2, 0.2, lin],
          [b(0), 1, cade3],
        ]);
      y = DESF[n] * 0.84 * k;
      rz = (s - 0.5) * 0.16 * k;
      rx = 0.1 * k;
      d = cl(k * 6);
      y -= DESF[n] * 0.1 * io(pas(t, b(3.5), T1)); // se strânge ca un arc înainte să sară
    } else if (faza === 1) {
      if (SUS[n]) {
        const c = CADE[n],
          op = OPRIRI.find((q) => q[0] === n),
          u = t - op[1],
          urca = iese5(pas(t, T1, b(5.0)));
        if (t < c) {
          const plut = SUS[n] - (n === 'chifla' ? 0.1 * (t - op[1]) : 0.06 * u),
            P =
              n === 'carne'
                ? [
                    [op[2], 0],
                    [c, 1, cade],
                  ]
                : [
                    [c - 0.31, 0],
                    [c, 1, cade],
                  ];
          const f = drum(t, P),
            de =
              n === 'carne' || t < b(11.9)
                ? plut * urca
                : n === 'chifla'
                  ? drum(t, [
                      [b(13.1), 2.4],
                      [b(13.72), 0.66, iese],
                      [b(14), 0.6, lin],
                    ])
                  : 2.4;
          y = n === 'chifla' && t > b(11.9) ? (t < b(13.78) ? de : mix(0.62, 0, cade(pas(t, b(13.78), c)))) : mix(de, 0, f);
          const liber = cl(y / 0.6);
          ry = 0.44 * Math.sin(cl(u / 1.4, -0.6, 1) * 1.5 - 0.5) * liber;
          rx = (n === 'chifla' ? 0.1 : -0.1 + 0.1 * Math.sin(u * 1.4)) * liber;
          rz = ((s - 0.5) * 0.24 + 0.05 * Math.sin(u * 1.7)) * liber;
          d = 1;
        } else {
          const peste = { carne: CADE.salata, salata: CADE.bacon, bacon: CADE.chifla }[n]; // rămâne întreg până îl acoperă următorul
          d = peste ? 1 - pas(t, peste, peste + 0.1) : 0;
        }
      } else d = t < CADE.carne ? (n === 'muraturi' ? 1 : 0) : 0;
    } else if (faza === 2) rel = 1 - io(pas(t, T2, b(17.5)));
    else if (faza === 3) {
      const u = t - T3,
        e = sare(u, 0.55),
        k = io(pas(t, b(25.9), b(27.4))),
        g = drum(t, [
          [b(30.9), 0],
          [b(31.45), -0.1, io],
          [T4, 1, cade3],
        ]);
      y = DESF[n] * (0.34 * e * (1 - k) + 0.9 * k) * (1 - g);
      z = ADANC[n] * 1.25 * e * (1 - k) - 0.0 * k;
      rz = ((s - 0.5) * 0.2 * k + 0.03 * Math.sin(t * 1.3 + s * 6) * k) * (1 - cl(g));
      ry = 0.12 * Math.sin(t * 0.9 + s * 6) * k * (1 - cl(g));
      rx = 0.08 * k * (1 - cl(g));
      d = cl(e * 5) * (g > 0.96 ? 1 - pas(g, 0.96, 1) : 1);
      rel = iese(pas(t, b(25.3), b(27)));
    }
    st[n] = { x: X, y, z, rx, ry, rz, d, rel };
  }
  // turtirea la fiecare cădere: cele de sus coboară mai mult
  const L =
      faza === 0
        ? [[b(0), 1]]
        : faza === 1
          ? [
              [b(12), 0.35],
              [b(12.75), 0.35],
              [b(13.4), 0.4],
              [b(14), 1.1],
            ]
          : faza === 4
            ? [[T4, 1.25]]
            : [],
    sq = L.reduce((a, [h, k]) => a + strivit(t, h, k), 0);
  TURN.forEach((n, i) => {
    const jos = st[n].y < 0.3 && faza !== 3;
    if (jos) st[n].y -= sq * 0.017 * i;
    st[n].sy = 1 - sq * 0.05 * jos;
    st[n].sx = 1 + sq * 0.025 * jos;
  });
  return st;
};
// ---- aparatul de filmat
const camera = (t) => {
  let a = 0,
    d = D,
    X = -0.01,
    y = 0.4,
    dy = 0, // cu cât stă aparatul mai jos decât locul la care se uită
    fov = 56,
    Z = -0.1,
    ruliu = 0;
  if (t < T1) {
    a = drum(t, [
      [0, -0.13],
      [T1, 0.1, lin],
    ]);
    d = drum(t, [
      [0, 3.24],
      [b(0), 3.05, io],
      [b(0) + 0.3, 2.7, iese],
      [T1, 2.46, lin],
    ]);
    y = drum(t, [
      [0, 1.0],
      [0.3, 0.92, lin],
      [b(0), 0.57, cade],
      [T1, 0.48, lin],
    ]); // cade odată cu burgerul
    dy = 0.36;
  } else if (t < T2) {
    const Y = (n) => SUS[n] + CEN[n] + 0.1;
    y = drum(t, [
      [T1, 0.48],
      [b(4.98), Y('chifla') + 0.1, iese5],
      [b(5.86), Y('chifla') - 0.02, lin],
      [b(6.42), Y('bacon') + 0.05, io3],
      [b(7.86), Y('bacon') - 0.06, lin],
      [b(8.42), Y('salata') + 0.02, io3],
      [b(9.86), Y('salata') - 0.12, lin],
      [b(10.42), Y('carne') + 0.06, io3],
      [b(11.66), Y('carne') - 0.02, lin],
      [b(12), 0.44, cade],
      [b(13.6), 0.56, io],
      [b(14), 0.5, cade],
      [T2, 0.5, lin],
    ]);
    a = drum(t, [
      [T1, 0.1],
      [b(6), -0.1, io],
      [b(8), 0.1, io],
      [b(10), -0.12, io],
      [b(12), 0.05, io],
      [b(14), -0.1, io],
      [T2, 0.13, lin],
    ]);
    d = drum(t, [
      [T1, 2.46],
      [b(5), 2.66],
      [b(5.9), 2.48, lin],
      [b(6.42), 2.14],
      [b(7.9), 1.98, lin],
      [b(8.42), 1.92],
      [b(9.9), 1.68, lin],
      [b(10.42), 2.42],
      [b(11.6), 2.26, lin],
      [b(12), 2.6],
      [b(13.9), 2.72, lin],
      [b(14) + 0.25, 2.62, iese],
      [T2, 2.42, lin],
    ]);
    X = drum(t, [
      [b(5.9), 0.03],
      [b(6.42), -0.01],
      [b(7.9), -0.01],
      [b(8.42), 0.2],
      [b(9.9), 0.2],
      [b(10.42), 0.05],
      [b(11.6), 0.05],
      [b(12), -0.01],
    ]);
    dy = drum(t, [
      [T1, 0.36],
      [b(5), 0.05],
      [b(11.7), 0.05],
      [b(12.6), 0.34],
      [T2, 0.4, lin],
    ]);
  } else if (t < T3) {
    // aparatul ajunge exact unde a stat cel care a făcut poza, apoi se trage înapoi
    const k = io(pas(t, T2, b(17.62))),
      q = io(pas(t, b(17.3), b(18.4)));
    a = 0.13 * (1 - k);
    X = -0.01 * (1 - k);
    Z = -0.1 * (1 - k);
    d = mix(2.42, mix(D, 2.95, q), k);
    y = mix(0.5, mix(YC, -0.02, q), k);
    dy = 0.4 * (1 - k);
    fov = mix(56, 62, k);
    d -= 0.13 * pas(t, b(18.4), b(22.8));
    d = mix(d, 2.62, io3(pas(t, b(22.8), T3)));
    y = mix(y, 0.12, io3(pas(t, b(22.8), T3)));
  } else if (t < T4) {
    a = drum(t, [
      [T3, 0],
      [b(24.9), -0.56, iese],
      [b(27.4), 0.36, io],
      [b(31), 0.14, io],
      [T4, 0, io],
    ]);
    d = drum(t, [
      [T3, 2.62],
      [b(24.8), 3.55, iese],
      [b(27.4), 4.3, io],
      [b(31.2), 3.7, io],
      [T4, 2.85, cade],
    ]);
    y = drum(t, [
      [T3, 0.12],
      [b(24.8), 0.7, iese],
      [b(27.4), 1.14, io],
      [b(31.3), 1.05, io],
      [T4, 0.55, cade],
    ]);
    X = drum(t, [
      [T3, 0],
      [b(25.6), 0.1, io],
      [b(27.6), 0.1],
      [b(28.8), 0, io],
    ]);
    Z = drum(t, [
      [T3, 0],
      [b(24.8), 0.36, iese],
      [b(27.4), -0.06, io],
      [T4, -0.1],
    ]);
    fov = drum(t, [
      [T3, 62],
      [b(25), 56],
    ]);
    dy = drum(t, [
      [T3, 0],
      [b(27.4), 0.05],
      [b(29), 0.3],
      [T4, 0.36],
    ]);
  } else {
    a = drum(t, [
      [T4, 0],
      [T4 + 0.2, -0.13, iese],
      [T5, 0.1, lin],
      [TF + 0.3, 0.2, lin],
    ]);
    d = drum(t, [
      [T4, 2.85],
      [T4 + 0.28, 2.66, iese],
      [T5 - 0.1, 2.44, lin],
      [T5 + 0.35, 2.75, io],
      [TF, 2.85, lin],
    ]);
    y = drum(t, [
      [T4, 0.55],
      [T4 + 0.3, 0.62, io],
      [T5 - 0.1, 0.58, lin],
      [T5 + 0.35, 0.97, io],
      [TF, 1.01, lin],
    ]);
    dy = 0.42;
  }
  const la = [X, y, Z],
    p = [Math.sin(a) * d + X, y - dy, Math.cos(a) * d + Z];
  // zguduitura de la lovituri și mâna care ține aparatul
  const q = LOV.reduce((s, [h, k]) => (t >= h ? s + k * Math.exp(-(t - h) * 7.5) : s), 0) * 0.02 + 0.006 * pas(t, RUN, T3) * (t < T3 ? 1 : 0),
    sx = zg(t * 26, 3) * q,
    sy = zg(t * 26, 11) * q,
    m = 0.006 * (t > b(17.2) && t < T3 ? 0.25 : 1);
  la[0] += sx + zg(t * 0.9, 5) * m;
  la[1] += sy + zg(t * 0.8, 9) * m;
  p[0] += sx * 0.6 + zg(t * 0.7, 17) * m * 1.6;
  p[1] += sy * 0.6 + zg(t * 0.75, 23) * m;
  return { p, la, fov, ruliu: ruliu + sx * 0.5 };
};
const palpaie = (t, s = 0) => 0.86 + 0.16 * zg(t * 9, s) + 0.08 * zg(t * 23, s + 5);
const cartea = (t) => {
  // poza: apare peste burger, se răsucește într-o parte ca să se vadă că e plată, apoi așteaptă
  return {
    al: pas(t, b(17.42), b(17.66)) * (t < T3 ? 1 : 1 - pas(t, T3 + 0.05, b(26.6))),
    ry:
      drum(t, [
        [b(18.2), 0],
        [b(19.05), -1.16, io],
        [b(19.8), 0.24, io],
        [b(20.4), -0.05, io],
        [b(20.95), 0, io],
      ]) +
      0.05 * Math.sin((t - b(20.9)) * 3.1) * pas(t, b(20.9), b(21.2)) * (1 - io(pas(t, b(22.7), b(23.6)))),
    urca: io(pas(t, b(19.6), b(20.5))),
  };
};

const construieste = async () => {
  const R = await (await fetch('/l/str/relief.json')).json();
  O.contur = await (await fetch('/l/str/contur.json')).json();
  const DOUA = ['chifla', 'carne', 'salata', 'jos']; // au și varianta desfăcută: miezul, crusta, foaia de cașcaval și felia de jos
  const F = {
    jos: { luc: 0.8 },
    muraturi: { luc: 0.9 },
    carne: { luc: 1 },
    salata: { luc: 0.8, pic: 1, mg: [120, 120, 120, 420] },
    chifla: { luc: 0.75 },
    bacon: { luc: 0.8 },
  };
  await Promise.all(
    NUME.map(
      async (n) =>
        (S[n] = await Promise.all(
          (DOUA.includes(n) ? ['', '_d'] : ['']).flatMap((v) => [
            incarca(`/l/str/${n}${v}.webp`, { premul: true }),
            incarca(`/l/str/${n}${v}_n.png`),
          ]),
        )),
    ),
  );
  NUME.forEach((n, i) => (O[n] = A.strat(n, R[n], S[n], 20 + i, F[n])));
  const tG = (A.uM.tF.value = await incarca('/l/str/fundal.jpg')),
    tP = await incarca('/l/str/poza.jpg');
  tK = new T.CanvasTexture(plansa);
  tK.colorSpace = T.NoColorSpace;
  const [ps, sx] = panza(1024, 1024);
  sx.translate(512, 512 - 500 * 0.36);
  sx.scale(0.36, 0.36);
  sx.fillStyle = '#fff';
  for (const L of Object.values(M.d.litere)) sx.fill(new Path2D(L), 'evenodd');
  const tS = new T.CanvasTexture(ps);
  tS.colorSpace = T.NoColorSpace;
  O.carte = A.cartela(tP, tG, tK, tS);
  O.halo = A.halo(4.2, 4.2);
  // focul: spatele (rama mare din jurul burgerului), stânga, dreapta, fața
  O.f1 = A.flacara(4.3, 2.42, 3);
  O.f2 = A.flacara(1.9, 3.38, 4);
  O.f3 = A.flacara(1.9, 3.38, 4);
  O.f4 = A.flacara(1.7, 3.02, 45);
  O.f5 = A.flacara(3.6, 2.02, 46);
  O.fum = A.flacara(4.6, 2.6, 6, { fum: true, marg: [0.2, 0.2, 0.2, 0.3] });
  O.fum2 = A.flacara(3.4, 1.9, 47, { fum: true, marg: [0.25, 0.25, 0.25, 0.35] });
  O.puf = A.puf(7);
  O.sem = A.boabe(70, 3.3, { ord: 41 });
  O.sar = A.boabe(60, 8.1, { fel: 'seminte', ord: 42 });
  O.fir = A.boabe(90, 5.7, { fel: 'firimituri', ord: 42 });
  O.pic = A.boabe(26, 9.2, { fel: 'picaturi', ord: 43 });
  // cuvintele din lume, în spatele ingredientelor
  O.cuv = OPRIRI.map(([n, , , mare, mic, lat, sus]) => {
    const L = new Cuvant(mare, { lat, ...STIL });
    L.G.position.set(n === 'salata' ? 0.2 : 0, SUS[n] + CEN[n] + sus, -0.62);
    A.S.add(L.G);
    return L;
  });
  O.foame = new Cuvant('FOAME?', { lat: 1.42, ...STIL });
  O.foame.G.position.set(0, 0.86, -0.62);
  A.S.add(O.foame.G);
  O.t = {
    poza1: new Mare('SINGURĂ POZĂ.', -1, T1, { y: 604, lat: 930, max: 260 }),
    asta: new Mare('POZA.', b(18.15), b(20.1), { y: 1610, lat: 620, max: 205 }),
    strat: new Mare('STRAT.', b(24.6), b(27.75), { y: 604, lat: 640, max: 185 }),
    trei: new Mare('LUMINĂ, FOC, FUM.', b(28), b(31.4), { y: 584, lat: 960, max: 300, bat: [b(28), b(29), b(30)] }),
    tau: new Mare('TĂU.', T4 + 0.22, T5 - 0.1, { y: 700, lat: 700, max: 250 }),
    run: new Mare('RUN', TR - 0.05, TF, { y: 832, lat: 700, max: 380, sus: '#ffd84f', jos: '#ffad14' }),
  };
};
// culorile flăcărilor din foc.js, de la întuneric la vârf, pentru focul desenat peste final
const JAR = Uint8ClampedArray.from({ length: 768 }, (_, i) => {
  const l = Math.max(Math.floor(i / 3) / 255 - 0.03, 0) ** 1.75,
    c = [l * 2.35, l ** 1.75, l ** 3 * 0.38][i % 3] * 1.45;
  return 255 * ((c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14)) ** (1 / 2.2);
});
const inFoc = (t) => t > b(39); // flăcările care umplu cadrul la sfârșit
const acopera = (t) => (t > b(39.3) && t < TF ? intra(pas(t, b(39.3), TF)) : 0);
const VID = [
  // [obiect, folder, câte cadre, cadrul de la momentul t]: alese pe porțiunile în care focul e viu, dar nu ars
  ['f1', 'inel', 330, (t) => 40 + t * 27],
  ['f2', 'spate', 330, (t) => 60 + t * 28],
  ['f3', 'sus', 300, (t) => 172 + t * 28 + (t > T3 ? 105 : 0)],
  ['f4', 'sus', 300, (t) => 186 + (t - b(39)) * 40],
  ['f5', 'izb', 260, (t) => (inFoc(t) ? 78 + (t - b(39)) * 36 : 66 + (t - b(10)) * 27)],
  ['fum', 'abur', 330, (t) => 30 + t * 24],
  ['fum2', 'ceata', 260, (t) => 20 + t * 24],
];
const timp = (t) => (t > T2 && t < T3 ? T2 + 0.12 * iese(pas(t, T2, T2 + 0.4)) : t); // la pauză, focul încremenește
const cadre = async (t) => {
  await Promise.all(
    VID.map(async ([o, d, n, cadrul]) => {
      if (!O[o].visible || O[o].u.al.value <= 0.002) return;
      const f = 1 + (Math.max(0, Math.floor(cadrul(timp(t)))) % n);
      pune(O[o].u.tF.value, await imagine(`/l/foc/${d}/${String(f).padStart(4, '0')}.jpg`));
    }),
  );
};
// cât arde focul și cât e aprinsă lumina, de-a lungul filmului
const cateFoc = (t) =>
  t < T2 ? 1 : t < T3 ? 1 - io(pas(t, T2 + 0.02, b(17.46))) : t < b(29) ? 0 : t < T5 ? 1 : mix(1, 0.62, io(pas(t, T5, T5 + 0.4)));
const cataLumina = (t) => (t < T2 ? 1 : t < T3 ? 1 - io(pas(t, T2, b(17.5))) : t < b(28) ? 0 : iese(pas(t, b(28), b(28) + 0.1)));
const lumini = (t, c) => {
  const L = A.uL,
    tt = timp(t),
    kF = cateFoc(t),
    kL = cataLumina(t),
    f = palpaie(tt) * kF,
    l = lovituri(t, LOV, 4) * kF,
    set = (i, p, cul, k, cad = 1.2) => {
      L.lp.value[i].set(...p);
      L.lc.value[i].set(cul[0] * k, cul[1] * k, cul[2] * k);
      L.lf.value[i] = cad;
    };
  const FOC = [1, 0.42, 0.12],
    CALD = [1, 0.82, 0.6],
    RECE = [0.55, 0.78, 1],
    Y = c.la[1],
    X = c.la[0],
    pal = mix(1, 0.5, io(pas(t, T5, T5 + 0.4))) * (1 - 0.9 * acopera(t));
  A.uM.cald.value = 0.5 * f + 0.45 * l;
  A.uM.lum.value = 0.38 * kL * pal * (t < T2 ? pas(Math.abs(Y - 0.42), 1.5, 0.35) : 1);
  A.uM.tai.value = t < T2 ? 0 : t < T3 ? pas(t, T2 + 0.05, b(17.62)) : 1 - iese(pas(t, b(28), b(28.4)));
  // înainte de „lumină”, straturile sunt chiar bucăți din poză, stinse; după, primesc lumina reclamei
  const crud = t >= T3 && t < b(28) ? 1 : t < T2 || t >= T4 ? 0 : t < T3 ? io(pas(t, T2, b(17.5))) : 1 - kL;
  L.mort.value = crud;
  const g = t < T3 ? 1 : mix(1, 0.62, io(pas(t, T3 + 0.1, b(25.6))));
  L.foto.value.setScalar(mix(0.88 * pal, g, crud));
  L.rimc.value.set(1.5 * f + 0.16, 0.6 * f + 0.12, 0.16 * f + 0.1).multiplyScalar(kL);
  set(0, [X - 0.75, Y - 0.75, 0.55], FOC, 1.0 * f + 0.8 * l, 1.1);
  set(1, [X + 0.85, Y - 0.7, 0.35], FOC, 0.95 * palpaie(tt, 4) * kF + 0.7 * l, 1.1);
  const mat = ((((t - b(0)) / (TB * 4)) % 1) + 1) % 1; // o lumină trece încet prin față, ca să alunece luciul pe chiflă și pe cascaval
  set(
    2,
    [X + mat * 3.4 - 1.7, Y + 0.75, 1.35],
    CALD,
    (0.62 + 1.6 * Math.exp(-Math.max(0, t - b(28)) * 5) * (t >= b(28) && t < T4 ? 1 : 0)) * kL * pal,
    0.7,
  );
  set(3, [X - 1.4, Y + 1.3, -0.2], RECE, 0.5 * kL * pal, 0.5);
  L.foc.value = Math.hypot(c.p[0] - c.la[0], c.p[1] - c.la[1], c.p[2] - c.la[2] - 0.12);
  L.dia.value = 0.045 * (t > b(4.5) && t < b(11.8) ? 1 : 0);
  A.uJ.t.value = tt;
  A.uJ.al.value = 0.9 * (t < T2 ? 1 : t < T3 ? 1 - pas(t, T2 + 0.1, b(18.2)) : 0.16 + 0.84 * pas(t, b(29), b(29.6)));
};
const stare = (t) => {
  const c = camera(t),
    st = straturi(t),
    kF = cateFoc(t),
    k3 = t >= T3 && t < T4;
  A.priveste(c.p, c.la, { fov: c.fov, ruliu: c.ruliu });
  lumini(t, c);
  const q = cartea(t),
    faraBurger = t >= b(17.66) && t < T3;
  for (const n of NUME) {
    const s = st[n],
      G = O[n];
    G.pune(s.x, s.y, s.z, s.rx, s.ry, s.rz, s.sx, s.sy);
    G.u.desf.value = cl(s.d);
    G.u.rel.value = s.rel;
    G.u.rim.value = k3 ? 1 : 1;
    G.visible = !faraBurger && Math.abs(G.position.y - c.la[1]) < 2.2;
  }
  // cascavalul se întinde cât stă aparatul pe el
  O.salata.u.intins.value =
    t < T1
      ? 30 * pas(t, b(0), T1)
      : t < CADE.salata
        ? 80 * io(pas(t, b(8.2), b(10.3)))
        : t < T2
          ? 40 * pas(t, b(14), T2)
          : t > T4
            ? 45 * pas(t, T4, T5)
            : 0;
  // poza
  O.carte.visible = q.al > 0.004;
  if (O.carte.visible) {
    const G = O.carte,
      fu = G.fata.material.uniforms,
      su = G.spate.material.uniforms,
      dep = t < T3 ? 0 : iese(pas(t, T3, b(26))),
      tr = 0.004 * pas(t, RUN, T3) * (t < T3 ? 1 : 0);
    G.position.set(
      G.cen.x * (1 - 0.94 * q.urca * (t < T3 ? 1 : 0)) * 1 + zg(t * 40, 2) * tr,
      G.cen.y + 0.0 * q.urca + zg(t * 40, 7) * tr,
      -1.9 * dep,
    );
    if (t < T3) G.position.x = mix(G.cen.x, 0, io(pas(t, b(17.66), b(18.3))) * (1 - io3(pas(t, b(22.8), T3))));
    G.rotation.set(0, q.ry, 0);
    fu.al.value = q.al;
    su.al.value = fu.lum.value = 1;
    fu.gol.value = t >= T3 ? 1 : 0;
    fu.lum.value = t < T3 ? 1 : mix(1, 0.3, pas(t, T3, b(25.4)));
    fu.lin.value = t < T3 ? io(pas(t, RUN, b(23.4))) * 1.0 : 1 - pas(t, T3, T3 + 0.25);
    fu.lu.value = mix(-0.5, 1.9, pas(t, b(20.0), b(21.2)));
    fu.mar.value = su.mar.value = 1 - 0.85 * pas(Math.abs(cartea(t + 0.02).ry - q.ry), 0.01, 0.07);
    G.muchie.visible = Math.abs(Math.cos(q.ry)) < 0.12;
  }
  const f = palpaie(timp(t)),
    l = lovituri(t, LOV, 3.2),
    Y = c.la[1];
  const F = (o, X, y, z, al, og = 0, sus = 1, mj = 0.05) => {
    o.visible = al > 0.003;
    o.position.set(X, y, z);
    o.scale.set(1, 1, 1);
    o.u.al.value = al;
    o.u.og.value = og;
    o.u.sus.value = sus;
    if (!o.fum) o.u.mj.value = mj;
  };
  const jos = pas(Math.abs(Y - 0.42), 2.2, 0.5) * kF, // cât se vede baza
    ap = t >= b(29) && t < T4 ? iese(pas(t, b(29), b(29.8))) : 1, // aprinderea
    bum = t >= b(29) && t < T4 ? 1.1 * Math.exp(-(t - b(29)) * 4) : 0;
  F(O.f1, 0, MASA + 1.1, -0.95, (0.4 + 0.3 * l + bum) * jos * (0.8 + 0.2 * f), 0, 0.12 + 0.9 * ap);
  F(O.f2, -0.95, MASA + 1.55, -0.75, (0.34 + 0.2 * l + bum) * jos, 0, (0.12 + 0.9 * ap) * 0.86);
  F(O.f3, 0.98, MASA + 1.5, -0.75, (0.32 + 0.2 * l + bum) * jos, 1, (0.12 + 0.9 * ap) * 0.86);
  F(O.f4, 0.1, -9, 0.5, 0);
  F(O.f5, 0, -9, 0.5, 0);
  const kFum =
    t < T2 ? 0.05 : t < T3 ? 0.05 * kF : t < b(30) ? 0 : t < T4 ? 0.05 + 0.32 * Math.exp(-(t - b(30)) * 1.6) * pas(t, b(30), b(30.25)) : 0.06;
  F(O.fum, 0.1, Y + 0.55, -1.2, kFum);
  F(O.fum2, 0, Y - 0.35, 0.7, t >= b(30) && t < T4 ? 0.16 * pas(t, b(30), b(30.3)) * (1 - pas(t, b(31), T4)) : 0);
  // carnea: singurul ingredient care trece prin flăcări adevărate
  const kc = pas(t, b(10), b(10.4)) * (1 - pas(t, b(11.55), b(11.95)));
  if (kc > 0) {
    const y = SUS.carne + CEN.carne;
    F(O.f1, 0, y + 0.3, -0.95, 0.5 * kc, 0, 1, 0.36);
    F(O.f5, 0.05, y - 0.92, 0.42, 0.42 * kc);
    F(O.f2, -0.6, y + 0.35, -0.7, 0.32 * kc, 0, 1, 0.4);
    F(O.f3, 0.65, y + 0.3, -0.7, 0.32 * kc, 1, 1, 0.4);
  }
  // trecerea spre final: focul umple cadrul
  const k = acopera(t);
  if (k > 0) {
    for (const o of [O.f1, O.f2, O.f3]) o.u.al.value *= 1 - 0.8 * k;
    F(O.f5, 0, c.la[1] - 0.95 + 0.75 * k, 0.9, 1.05 * k ** 0.6);
    F(O.f4, 0, c.la[1] - 0.6 + 0.4 * k, 1.0, 0.5 * k ** 0.6);
  }
  const ic = OPRIRI.findIndex(([, a, z]) => t > a - 0.45 && t < z + 0.2);
  O.halo.visible = (t > T1 && t < b(12)) || (k3 && t > b(28)) || t < 0;
  O.halo.position.set(c.la[0], Y + 0.05, -1.3);
  O.halo.u.t.value = t;
  O.halo.u.al.value = t < b(12) ? 0.085 : 0.05;
  O.cuv.forEach((L, i) => {
    const [, a, z] = OPRIRI[i];
    L.G.visible = t > a - 0.35 && t < z + 0.25 && t < b(12);
    L.u.lu.value = mix(-3, 6, pas(t, a, a + 0.8));
  });
  O.foame.G.visible = t >= b(14) + 0.1 && t < T2 + 0.05;
  if (O.foame.G.visible) {
    const k = iese5((t - b(14) - 0.1) / 0.26);
    O.foame.G.position.y = 0.9 - 0.5 * (1 - k);
    O.foame.G.scale.setScalar(0.8 + 0.2 * k);
    O.foame.u.lu.value = mix(-3, 6, pas(t, b(14.6), b(16.4)));
  }
  const P = (o, h, k, at, lat, put, gr = 1) => {
    const u = t - h;
    o.visible = u >= 0 && u < k;
    o.u.t.value = u;
    o.u.o.value.set(...at);
    o.u.lat.value.set(...lat);
    o.u.put.value.set(...put);
    o.u.gr.value = gr;
    o.u.plut.value = 0;
  };
  const h1 = [b(0), b(14), T4].filter((h) => t >= h).pop() ?? b(0);
  P(O.fir, h1, 1.7, [0, -0.32, 0.0], [1.3, 0.12, 0.9], [0.8, 0.62, 0.8]);
  P(O.pic, h1, 1.5, [0, -0.02, 0.05], [1.2, 0.2, 0.6], [0.75, 0.62, 0.8]);
  P(O.sar, h1, 1.8, [0, 0.62, 0.0], [1.0, 0.15, 0.7], [0.55, 0.55, 0.6]);
  if (faraBurger) O.fir.visible = O.pic.visible = O.sar.visible = false;
  // semințele care rămân în aer lângă chiflă
  const us = t - b(4.3);
  O.sem.visible = us > 0 && t < b(6.4);
  O.sem.u.t.value = us;
  O.sem.u.o.value.set(0, SUS.chifla + CEN.chifla + 0.1, 0.05);
  O.sem.u.lat.value.set(1.6, 1.7, 1.1);
  O.sem.u.plut.value = 1;
  O.puf.position.set(0, MASA + 0.62, -0.35);
  O.puf.u.t.value = Math.max(0, t - h1);
  O.puf.u.al.value = t >= h1 ? 0.34 : 0;
  O.puf.visible = t >= h1 && t < h1 + 1.6 && !faraBurger;
  O.puf.u.sem.value = h1;
  Object.values(O.t).forEach((m) => m.stare(t));
  if (DOAR) for (const k of ['f1', 'f2', 'f3', 'f4', 'f5', 'fum', 'fum2', 'halo', 'puf', ...NUME]) O[k].visible &&= DOAR.includes(k);
};
// câte imagini intră într-un cadru: cu cât se mișcă mai repede, cu atât mai multe
const viteza = (t) => {
  const e = 0.5 / FPS,
    a = camera(t - e),
    z = camera(t + e),
    p = straturi(t - e),
    q = straturi(t + e),
    dv = z.la[1] - a.la[1];
  let v = Math.hypot(...a.la.map((k, i) => k - z.la[i]), (a.p[0] - z.p[0]) * 0.35) + Math.abs(a.p[2] - z.p[2]) * 0.4;
  const vc = Math.abs(dv);
  for (const n of NUME)
    if (Math.abs(q[n].y + O[n].cen.y - z.la[1]) < 1.9) v = Math.max(v, Math.abs(q[n].y - p[n].y - dv), Math.abs(q[n].z - p[n].z) * 0.4);
  const c0 = cartea(t - e),
    c1 = cartea(t + e);
  if (t > T2 && t < T3) v = Math.max(v, Math.abs(c1.ry - c0.ry) * 0.9);
  return [v * 700 * 0.62, vc * 700 * 0.62];
};
const cate = (p) => (p < 2.5 ? 1 : p < 9 ? 4 : p < 26 ? 7 : p < 60 ? 11 : p < 130 ? 16 : 24);

// ---- ce se desenează peste imagine
const cutie = (t) => {
  // rândul în care se scrie cererea și tasta RUN
  const u = t - b(20.08);
  if (u < 0 || t >= T3) return;
  const k = iese5(u / 0.3) * (1 - io(pas(t, b(23.35), b(23.9)))),
    y0 = 1392 + 60 * (1 - k),
    MSJ = ['fă-mi o reclamă', 'din poza asta'],
    n = Math.floor(mix(0, 28.99, pas(t, b(20.2), b(22)))),
    fs = 62,
    cw = fs * 0.6;
  x.save();
  x.globalAlpha = k;
  x.fillStyle = 'rgba(9,12,17,.96)';
  x.strokeStyle = 'rgba(238,240,242,.26)';
  x.lineWidth = 2.5;
  x.beginPath();
  x.roundRect(96, y0, 888, 238, 26);
  x.fill();
  x.stroke();
  x.font = `600 ${fs}px ${FONT.mono}`;
  x.fillStyle = GALBEN;
  x.fillText('❯', 132, y0 + 96);
  x.fillStyle = C.hartie;
  const a = MSJ[0].slice(0, n),
    c = MSJ[1].slice(0, Math.max(0, n - MSJ[0].length));
  x.fillText(a, 132 + 1.7 * cw, y0 + 96);
  x.fillText(c, 132 + 1.7 * cw, y0 + 182);
  const r2 = n >= MSJ[0].length;
  if (t < b(22.4) && (n < 28 || Math.floor(t * 4) % 2 === 0)) {
    x.fillStyle = GALBEN;
    x.fillRect(132 + 1.7 * cw + (r2 ? c.length : a.length) * cw + 5, y0 + (r2 ? 182 : 96) - 52, 28, 64);
  }
  // tasta
  const kr = iese5((t - b(22.0)) / 0.2);
  if (kr > 0) {
    const ap = t < RUN ? 0 : Math.exp(-Math.pow((t - RUN - 0.05) / 0.07, 2)),
      X = 752,
      Y = y0 + 122 + 8 * ap + 14 * (1 - kr);
    x.globalAlpha = k * kr;
    x.fillStyle = '#8a5a08';
    x.beginPath();
    x.roundRect(X, y0 + 122 + 12, 200, 90, 18);
    x.fill();
    x.fillStyle = t >= RUN ? '#ffe08a' : GALBEN;
    x.beginPath();
    x.roundRect(X, Y, 200, 90, 18);
    x.fill();
    x.fillStyle = '#17110a';
    x.font = `800 54px ${FONT.text}`;
    x.textAlign = 'center';
    x.fillText('RUN', X + 100, Y + 64);
  }
  x.restore();
};
// liniile aurii care decupează straturile din poză
const decupaj = (t) => {
  if (t < RUN - 0.05 || t > T3 + 0.4) return;
  px.setTransform(1, 0, 0, 1, 0, 0);
  px.fillStyle = '#000';
  px.fillRect(0, 0, 1024, 1024);
  px.scale(1024 / 1536, 1024 / 1536);
  px.lineJoin = px.lineCap = 'round';
  TURN.forEach((n, i) => {
    const k = io(pas(t, RUN + 0.03 + i * 0.05, RUN + 0.36 + i * 0.05));
    if (k <= 0) return;
    for (const c of O.contur[n]) {
      const L = c.reduce((a, q, j) => a + Math.hypot(q[0] - c[(j + 1) % c.length][0], q[1] - c[(j + 1) % c.length][1]), 0);
      px.beginPath();
      c.forEach((q, j) => (j ? px.lineTo(...q) : px.moveTo(...q)));
      px.closePath();
      px.setLineDash([L * k, L + 5]);
      for (const [w, a] of [
        [16, 0.16],
        [5, 1],
      ]) {
        px.lineWidth = w;
        px.strokeStyle = `rgba(255,255,255,${a})`;
        px.stroke();
      }
    }
  });
  tK.needsUpdate = true;
};
// numele straturilor, cu linii subțiri, cât timp poza e desfăcută
const etichete = (t) => {
  const E = [
    ['chifla', 'chiflă', 1, 0.5, 0.1],
    ['bacon', 'bacon', -1, -0.4, 0.02],
    ['salata', 'cheddar', 1, 0.44, 0.02],
    ['carne', 'carne', -1, -0.5, 0.0],
    ['muraturi', 'murături', 1, 0.46, 0.0, 26],
  ];
  const ies = 1 - io(pas(t, b(27.6), b(28)));
  E.forEach(([n, s, d, dx, dy, jos = -46], i) => {
    const k = iese5((t - b(24.55) - i * 0.07) / 0.35) * ies;
    if (k <= 0) return;
    const p = A.pe([O[n].position.x + dx, O[n].position.y + dy, O[n].position.z + 0.1]),
      X = d > 0 ? 990 : 60,
      Y = p[1] + jos;
    x.save();
    x.globalAlpha = k;
    x.strokeStyle = C.hartie;
    x.lineWidth = 3;
    x.shadowColor = 'rgba(0,0,0,.9)';
    x.shadowBlur = 8;
    x.font = `700 50px ${FONT.mono}`;
    const w = x.measureText(s).width,
      z = d > 0 ? X - w : X + w;
    x.beginPath();
    x.moveTo(p[0], p[1]);
    x.lineTo(mix(p[0], z - d * 14, k), mix(p[1], Y + 14, k));
    x.lineTo(mix(p[0], X, k), Y + 14);
    x.stroke();
    x.fillStyle = C.hartie;
    x.beginPath();
    x.arc(p[0], p[1], 8, 0, 7);
    x.fill();
    x.fillStyle = C.hartie;
    x.textAlign = d > 0 ? 'right' : 'left';
    x.fillText(s, X, Y);
    x.restore();
  });
};
const cerc = (cx, cy, a, c) =>
  Array.from({ length: 64 }, (_, i) => {
    const g = -2.2 + (i / 63) * 7.1,
      k = 1 + 0.05 * Math.sin(i * 0.31) + (i / 63) * 0.05;
    return [cx + Math.cos(g) * a * k, cy + Math.sin(g) * c * k];
  });
const peste = (t) => {
  x.setTransform(1, 0, 0, 1, 0, 0);
  x.globalAlpha = 1;
  x.clearRect(0, 0, W, H);
  if (t >= TF) {
    const u = t - TF;
    fin.desen(x, gl, u + 0.5); // compasul lucrează încă din spatele flăcărilor, iar aurul se aprinde pe bătaia b(41)
    // ultimele scântei ale focului
    x.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 46; i++) {
      const v = 0.35 + 0.9 * zar(i + 0.2),
        Y = H + 60 - ((zar(i + 0.5) * 1900 + (u + 1) * v * 640) % 2100),
        X = zar(i + 0.8) * W + 26 * Math.sin(u * 2 + i),
        a = (0.35 + 0.65 * zar(i + 0.4)) * Math.exp(-u * 0.4) * cl((Y - 200) / 900),
        rr = 1.8 + 4 * zar(i + 0.9) ** 2;
      const g = x.createRadialGradient(X, Y, 0, X, Y, rr * 3.2);
      g.addColorStop(0, `rgba(255,190,90,${a})`);
      g.addColorStop(0.35, `rgba(255,146,44,${a * 0.5})`);
      g.addColorStop(1, 'rgba(255,146,44,0)');
      x.fillStyle = g;
      x.fillRect(X - 19, Y - 19, 38, 38);
    }
    const k = Math.exp(-u * 7) - 0.03;
    if (k > 0 && O.stins) {
      // aceleași flăcări care au umplut cadrul, coborând și stingându-se peste întuneric
      const w = 3413 * (1 + u * 0.4),
        Y0 = H - 1920 * (0.35 + 0.65 * k);
      tb.globalCompositeOperation = 'source-over';
      tb.clearRect(0, 0, W / 2, H / 2);
      tb.drawImage(O.stins, (W - w) / 4, Y0 / 2, w / 2, 960);
      const q = tb.getImageData(0, 0, W / 2, H / 2),
        d = q.data;
      for (let i = 0; i < d.length; i += 4) {
        const y = (i >> 2) / (W / 2),
          l = Math.round((0.62 * d[i] + 0.3 * d[i + 1] + 0.08 * d[i + 2]) * cl((y - Y0 / 2) / 450)) * 3;
        d[i] = JAR[l];
        d[i + 1] = JAR[l + 1];
        d[i + 2] = JAR[l + 2];
      }
      tb.putImageData(q, 0, 0);
      x.globalAlpha = cl(1.25 * k);
      x.drawImage(tabla, 0, 0, W, H);
      x.globalAlpha = 1;
    }
    x.globalCompositeOperation = 'source-over';
    const kc = iese5((u - 0.5) / 0.35);
    if (kc > 0) {
      x.save();
      x.globalAlpha = kc;
      x.font = `800 62px ${FONT.text}`;
      const a = 'Comentează ',
        wa = x.measureText(a).width,
        wb = x.measureText('RUN').width,
        X = W / 2 - (wa + wb) / 2;
      x.fillStyle = C.hartie;
      x.fillText(a, X, 1452 + 24 * (1 - kc));
      x.fillStyle = GALBEN;
      x.fillText('RUN', X + wa, 1452 + 24 * (1 - kc));
      x.restore();
    }
    return;
  }
  if (t < T1) scrie('Reclama asta a pornit de la o', O.t.poza1.sus, t + 0.6, { px: 66 });
  OPRIRI.forEach(([n, sosire, z, , mic, , , jos]) => {
    const a = sosire - (n === 'chifla' ? 0.13 : 0.02); // prima oprire e cea mai scurtă
    if (t < a || t > z + 0.02) return;
    const p = A.pe([n === 'salata' ? 0.0 : 0, SUS[n] + CEN[n] - jos, 0.1]);
    scrie(mic, p[1] + 40, t - a, { px: 104, X0: n === 'salata' ? 380 : W / 2 });
  });
  if (t >= b(14) + 0.1 && t < T2) scrie('Ți-e', 452, t - b(14) - 0.1, { px: 92 });
  if (t >= b(18.0) && t < b(20.1)) scrie('Asta e', O.t.asta.sus, t - b(18.0), { px: 84 });
  cutie(t);
  if (t >= b(24.45) && t < b(27.75)) scrie('Strat cu', O.t.strat.sus, t - b(24.45), { px: 78 });
  if (t >= b(24.5) && t < b(28.05)) etichete(t);
  if (t >= b(28) - 0.02 && t < b(31.4)) scrie('Am pus', O.t.trei.sus, t - b(28) + 0.02, { px: 84 });
  if (t >= T4 + 0.1 && t < T5 - 0.1) scrie('Putea fi burgerul', O.t.tau.sus, t - T4 - 0.1, { px: 78 });
  if (t >= T5) {
    scrie('Comentează', 420, t - T5, { px: 92 });
    trage(x, cerc(540, 668, 440, 206), io(pas(t, TR + 0.25, TR + 0.78)), t, { gros: 17, sem: 3 });
    scrie('și îți trimit ce și cum.', 1000, t - TR - 0.17, { px: 74 });
  }
  semn(x, M, 0.95);
};
window.gata = (async () => {
  await fonturi();
  await Promise.all([literele(), markerul(), fontul('anton')]);
  r = renderer(gl);
  A = new Foc(r);
  const MD = await (await fetch('/m/monograma.json')).json();
  M = new Monograma(MD);
  fin = new Final(r, MD);
  await construieste();
  ov = new T.CanvasTexture(foaie);
  ov.colorSpace = T.NoColorSpace;
  ov.premultiplyAlpha = true;
  ov.generateMipmaps = false;
  ov.minFilter = T.LinearFilter;
  return DUR;
})();
// între ce înălțimi stă cuvântul mare de pe ecran (0 jos, 1 sus): acolo aerul fierbinte nu îndoaie literele
const banda = () => {
  const q = [];
  for (const m of Object.values(O.t)) if (m.L.G.visible) q.push(m.y + 0.15 * m.L.em, m.y - 1.2 * m.L.em);
  for (const L of [...O.cuv, O.foame])
    if (L.G.visible) for (const k of [-0.15, 1.25]) q.push(A.pe([L.G.position.x, L.G.position.y + k * L.em, L.G.position.z])[1]);
  return q.length ? [1 - Math.max(...q) / H, 1 - Math.min(...q) / H] : [2, 2];
};
window.seek = async (t) => {
  t = cl(t, 0, DUR - 1e-4);
  window.schita = SCHITA;
  stare(t);
  decupaj(t);
  await cadre(t);
  O.stins = t >= TF && t < TF + 0.6 ? await imagine(`/l/foc/izb/${String(96 + Math.floor((t - TF) * 24)).padStart(4, '0')}.jpg`) : null;
  peste(t);
  ov.needsUpdate = true;
  const l = lovituri(t, LOV, 7),
    kF = cateFoc(t),
    kV = Math.max(kF, cataLumina(t)),
    [v, vc] = t < TF ? viteza(t) : [0, 0],
    n = window.schita ? 1 : cate(v),
    ap = t >= T3 ? t - T3 : 9;
  A.gol = !window.schita && n > 1 ? vc / n : 0;
  A.p = {
    expo: 1.08,
    bl: 0.03 + 0.23 * kV,
    ra: 0.025 * kV,
    du: 0.03 * kV,
    ca: 0.002 + 0.004 * l,
    vig: t > T2 && t < T3 ? 0.35 : 0.55,
    gran: 0.045,
    prag: 1.25,
    hz: 0.0035 * kF,
    hy: 0.34,
    sat: 0.12 * cataLumina(t),
    hal: 1,
    tx: banda(),
    unda: ap < 0.7 ? 0.03 * Math.exp(-ap * 4) : 0,
    undr: ap * 1.5,
  };
  A.arata(t, n, stare, ov);
};
