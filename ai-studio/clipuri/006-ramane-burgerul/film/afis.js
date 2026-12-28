// Afișul strident și abțibildurile lui. Sunt desenate, nu fotografiate: rămân clare la orice mărime.
export const AF = { x: 60, y: 680, w: 960, h: 1120 }; // unde stă afișul în cadru
const Q = 2; // pixeli de textură la un pixel de cadru

const panza = (w, h) => {
  const c = document.createElement('canvas');
  c.width = w * Q;
  c.height = h * Q;
  const x = c.getContext('2d');
  x.scale(Q, Q);
  x.lineJoin = 'round';
  x.textAlign = 'center';
  return [c, x];
};
const contur = (x, s, px, py, umplere, linii) => {
  for (const [g, col] of linii) {
    x.lineWidth = g;
    x.strokeStyle = col;
    x.strokeText(s, px, py);
  }
  x.fillStyle = umplere;
  x.fillText(s, px, py);
};
const degrade = (x, y0, y1, ...cul) => {
  const g = x.createLinearGradient(0, y0, 0, y1);
  cul.forEach((c, i) => g.addColorStop(i / (cul.length - 1), c));
  return g;
};

export function afis(burger, M) {
  const [c, x] = panza(AF.w, AF.h),
    cx = AF.w / 2,
    cy = M.cy;
  x.fillStyle = '#e8190f';
  x.fillRect(0, 0, AF.w, AF.h);
  const n = 26;
  for (let i = 0; i < n; i++) {
    const a = ((i + 0.25) / n) * Math.PI * 2;
    x.beginPath();
    x.moveTo(cx, cy);
    x.lineTo(cx + 1500 * Math.cos(a), cy + 1500 * Math.sin(a));
    x.lineTo(cx + 1500 * Math.cos(a + Math.PI / n), cy + 1500 * Math.sin(a + Math.PI / n));
    x.fillStyle = '#ffd60a';
    x.fill();
  }
  const g = x.createRadialGradient(cx, cy, 80, cx, cy, 760);
  g.addColorStop(0, 'rgba(255,246,150,.95)');
  g.addColorStop(0.42, 'rgba(255,205,0,.55)');
  g.addColorStop(1, 'rgba(226,20,10,.55)');
  x.fillStyle = g;
  x.fillRect(0, 0, AF.w, AF.h);
  // puncte de tipar ieftin, spre margini
  x.fillStyle = 'rgba(196,8,4,.5)';
  for (let j = 0; j * 15 < AF.h + 15; j++)
    for (let i = 0; i * 26 < AF.w + 26; i++) {
      const px = i * 26 + (j % 2) * 13,
        py = j * 15,
        r = Math.max(0, Math.hypot(px - cx, (py - cy) * 0.86) - 330) / 72;
      if (r > 0.4) {
        x.beginPath();
        x.arc(px, py, Math.min(r, 8.5), 0, 7);
        x.fill();
      }
    }
  // burgerul decupat, cu margine albă și umbră tare
  const masca = document.createElement('canvas');
  masca.width = burger.width;
  masca.height = burger.height;
  const m = masca.getContext('2d');
  const tent = (col) => {
    m.globalCompositeOperation = 'source-over';
    m.clearRect(0, 0, masca.width, masca.height);
    m.drawImage(burger, 0, 0);
    m.globalCompositeOperation = 'source-in';
    m.fillStyle = col;
    m.fillRect(0, 0, masca.width, masca.height);
  };
  const [bx, by, bw, bh] = M.burger,
    inel = (r, dx, dy) => {
      for (let i = 0; i < 40; i++) x.drawImage(masca, bx + dx + r * Math.cos((i / 40) * 6.2832), by + dy + r * Math.sin((i / 40) * 6.2832), bw, bh);
    };
  tent('#8e0700');
  inel(15, 16, 20);
  tent('#ffffff');
  inel(15, 0, 0);
  x.filter = 'saturate(1.75) contrast(1.1) brightness(1.2)';
  x.drawImage(burger, bx, by, bw, bh);
  x.filter = 'none';
  return c;
}

const stea = (x, cx, cy, r1, r2, n) => {
  x.beginPath();
  for (let i = 0; i < n * 2; i++) {
    const a = (i / (n * 2)) * Math.PI * 2 - Math.PI / 2,
      r = i % 2 ? r2 : r1;
    x[i ? 'lineTo' : 'moveTo'](cx + r * Math.cos(a), cy + r * Math.sin(a));
  }
  x.closePath();
};
const pastila = (x, a, b, w, h, r) => {
  x.beginPath();
  x.roundRect(a, b, w, h, r);
};

// Numele, mărimea, locul în cadru, rotirea (grade), colțul de unde se dezlipește (x, y) și desenul.
export const LIPITE = {
  titlu: {
    m: [860, 400],
    loc: [500, 806],
    rot: -5,
    colt: [1, 1],
    desen(x, w, h) {
      const L = [
        ['Burger', 300, 180, '182px Lobster'],
        ['DELICIOS', 512, 326, '158px Bangers'],
      ];
      for (const [s, a, b, f] of L) {
        x.font = f;
        x.lineWidth = 50;
        x.strokeStyle = '#fff';
        x.strokeText(s, a, b);
      }
      for (const [s, a, b, f] of L) {
        x.font = f;
        x.save();
        x.translate(5, 7);
        x.lineWidth = 20;
        x.strokeStyle = '#6d0500';
        x.strokeText(s, a, b);
        x.restore();
        contur(x, s, a, b, degrade(x, b - 130, b + 10, '#fff27a', '#ffb400', '#ff5a00'), [[18, '#a80a00']]);
      }
    },
  },
  slogan: {
    m: [640, 128],
    loc: [640, 1016],
    rot: 4,
    colt: [-1, -1],
    desen(x, w, h) {
      pastila(x, 8, 8, w - 16, h - 16, 56);
      x.fillStyle = '#fff';
      x.fill();
      pastila(x, 18, 18, w - 36, h - 36, 46);
      x.fillStyle = degrade(x, 18, h, '#b026ff', '#6a0dad');
      x.fill();
      x.font = '46px Pacifico';
      contur(x, 'Gustul care te cucerește...', w / 2, 79, '#fff', [[8, '#4a0080']]);
    },
  },
  stea: {
    m: [430, 430],
    loc: [842, 1212],
    rot: 11,
    colt: [-1, -1],
    desen(x, w) {
      const c = w / 2;
      stea(x, c, c, 212, 172, 18);
      x.fillStyle = '#fff';
      x.fill();
      stea(x, c, c, 196, 158, 18);
      x.fillStyle = '#e3120b';
      x.fill();
      stea(x, c, c, 174, 142, 18);
      x.fillStyle = degrade(x, 40, 390, '#fff04d', '#ffc400');
      x.fill();
      x.font = '92px Bangers';
      x.save();
      x.translate(c, c);
      x.rotate(-0.09);
      contur(x, 'SUPER', 0, -14, '#e3120b', [[16, '#fff']]);
      x.font = '86px Bangers';
      contur(x, 'OFERTĂ!!!', 0, 70, '#e3120b', [[16, '#fff']]);
      x.restore();
    },
  },
  azi: {
    m: [300, 300],
    loc: [206, 1366],
    rot: -13,
    colt: [1, -1],
    desen(x, w) {
      const c = w / 2;
      x.beginPath();
      x.arc(c, c, 144, 0, 7);
      x.fillStyle = '#fff';
      x.fill();
      x.beginPath();
      x.arc(c, c, 132, 0, 7);
      x.fillStyle = degrade(x, 20, 280, '#2ee66b', '#00962f');
      x.fill();
      x.setLineDash([12, 9]);
      x.lineWidth = 5;
      x.strokeStyle = '#fff';
      x.beginPath();
      x.arc(c, c, 116, 0, 7);
      x.stroke();
      x.setLineDash([]);
      x.font = '700 74px Comic';
      contur(x, 'DOAR', c, c - 6, '#fff', [[12, '#00541b']]);
      x.font = '700 84px Comic';
      contur(x, 'AZI!!!', c, c + 70, '#ffee00', [[12, '#00541b']]);
    },
  },
  nou: {
    m: [300, 190],
    loc: [886, 778],
    rot: 13,
    colt: [-1, -1],
    desen(x, w, h) {
      const o = (r, c) => {
        x.beginPath();
        x.ellipse(w / 2, h / 2, w / 2 - r, h / 2 - r, 0, 0, 7);
        x.fillStyle = c;
        x.fill();
      };
      o(6, '#fff');
      o(16, degrade(x, 10, h, '#ff4fa3', '#d6006c'));
      x.font = '76px Guy';
      contur(x, 'NOU!!!', w / 2, h / 2 + 27, '#fff', [[14, '#7d003f']]);
    },
  },
  flacari: {
    m: [1010, 330],
    loc: [540, 1668],
    rot: 0,
    colt: [1, -1],
    desen(x, w, h) {
      const limbi = (n, inalt, baza, faza) => {
        x.beginPath();
        x.moveTo(14, h - 14);
        for (let i = 0; i < n; i++) {
          const a = 14 + ((w - 28) * i) / n,
            L = (w - 28) / n,
            v = inalt * (0.66 + 0.34 * Math.abs(Math.sin(i * 2.4 + faza)));
          x.lineTo(a, h - baza);
          x.bezierCurveTo(a + L * 0.05, h - baza - v * 0.35, a + L * 0.62, h - baza - v * 0.45, a + L * 0.38, h - baza - v);
          x.bezierCurveTo(a + L * 0.95, h - baza - v * 0.72, a + L * 1.12, h - baza - v * 0.3, a + L, h - baza);
        }
        x.lineTo(w - 14, h - 14);
        x.closePath();
      };
      limbi(9, 214, 74, 0.4);
      x.lineWidth = 26;
      x.strokeStyle = '#fff';
      x.stroke();
      x.fillStyle = '#e3120b';
      x.fill();
      limbi(9, 152, 60, 0.9);
      x.fillStyle = '#ff7a00';
      x.fill();
      limbi(9, 92, 48, 1.7);
      x.fillStyle = '#ffe100';
      x.fill();
    },
  },
  comenzi: {
    m: [820, 118],
    loc: [566, 1722],
    rot: -2,
    colt: [1, -1],
    desen(x, w, h) {
      pastila(x, 6, 6, w - 12, h - 12, 18);
      x.fillStyle = '#fff';
      x.fill();
      pastila(x, 15, 15, w - 30, h - 30, 11);
      x.fillStyle = degrade(x, 15, h, '#1e6bff', '#0a2fb8');
      x.fill();
      x.font = '57px Guy';
      contur(x, 'COMENZI:', 188, 80, '#ffee00', [[12, '#04135e']]);
      x.font = '700 63px Comic';
      contur(x, '07XX XXX XXX', 562, 81, '#fff', [[12, '#04135e']]);
    },
  },
};
export const lipit = (k) => {
  const l = LIPITE[k],
    [c, x] = panza(...l.m);
  l.desen(x, ...l.m);
  return c;
};
export const fonturiAfis = [
  ['178px Lobster', 'Burger'],
  ['46px Pacifico', 'cucerește...'],
  ['92px Bangers', 'OFERTĂ'],
  ['700 74px Comic', 'DOAR 07X'],
  ['57px Guy', 'COMENZI NOU!'],
];
