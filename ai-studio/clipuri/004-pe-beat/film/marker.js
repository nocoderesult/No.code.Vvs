// Scrisul roșu de marker: fiecare literă se scrie pe unde ar merge mâna, iar conturul „fierbe” ușor, ca desenat cadru cu cadru.
import { C, W, H, cl, zar } from '/m/st.js';
let M, stic;
const [pz, px] = [document.createElement('canvas')].map((c) => ((c.width = W), (c.height = H), [c, c.getContext('2d')]))[0];
export const markerul = async () => {
  M = await (await fetch(new URL('./marker.json', import.meta.url))).json();
  // urme uscate de marker: dungi fine care lasă fundalul să se vadă
  stic = document.createElement('canvas');
  stic.width = stic.height = 512;
  const x = stic.getContext('2d');
  for (let i = 0; i < 900; i++) {
    const a = zar(i) * 512,
      b = zar(i + 0.3) * 512,
      l = 30 + 150 * zar(i + 0.6);
    x.strokeStyle = `rgba(0,0,0,${0.1 + 0.5 * zar(i + 0.8) ** 2})`;
    x.lineWidth = 0.5 + 1.3 * zar(i + 0.1);
    x.beginPath();
    x.moveTo(a, b);
    x.quadraticCurveTo(a + l * 0.5, b + 8 * (zar(i + 0.4) - 0.5) - l * 0.1, a + l, b - l * 0.16);
    x.stroke();
  }
};
const lung = (p) => p.reduce((a, q, i) => (i ? a + Math.hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]) : 0), 0);
export class Scris {
  constructor(randuri, { x = W / 2, y = 400, em = 300, inter = 0.86, spatiu = 1.0, rot = -0.045 } = {}) {
    Object.assign(this, { x, y, em, rot });
    const k = (this.k = em / M.upm);
    this.L = [];
    randuri.forEach((r, j) => {
      const l = [...r].reduce((a, ch) => a + M.litere[ch].l * k * spatiu, 0);
      let X = -l / 2 + (j % 2 ? 14 : -14);
      for (const ch of r) {
        const g = M.litere[ch];
        if (g.d)
          this.L.push({ x: X, y: j * em * inter, d: g.d.map((d) => new Path2D(d)), t: g.t.map((t) => ({ ...t, l: lung(t.p) + 30 })), rand: j, g });
        X += g.l * k * spatiu;
      }
      this.lat = Math.max(this.lat || 0, l);
    });
    let s = 0;
    for (const q of this.L) {
      q.a = s;
      q.l = q.t.reduce((a, t) => a + t.l, 0) + 70;
      s += q.l;
    }
    this.tot = s;
    this.capat = [0, 1].map((j) => this.L.filter((q) => q.rand <= j).reduce((a, q) => Math.max(a, (q.a + q.l) / s), 0));
  }
  // p: cât s-a scris (0..1)
  desen(x, p, t, { al = 1, dx = 0, dy = 0, s = 1, cul = C.rosu } = {}) {
    if (p <= 0 || al <= 0) return;
    const f = Math.floor(t * 9) % 3,
      P = p * this.tot;
    px.setTransform(1, 0, 0, 1, 0, 0);
    px.clearRect(0, 0, W, H);
    px.translate(this.x + dx, this.y + dy);
    px.rotate(this.rot);
    px.scale(s, s);
    px.fillStyle = px.strokeStyle = cul;
    px.lineCap = px.lineJoin = 'round';
    for (const q of this.L) {
      const u = P - q.a;
      if (u <= 0) break;
      px.save();
      px.translate(q.x, q.y);
      px.scale(this.k, this.k);
      const d = q.d[f];
      if (u >= q.l) px.fill(d);
      else {
        px.clip(d);
        let r = u;
        for (const z of q.t) {
          if (r <= 0) break;
          px.lineWidth = z.r * 2 * 1.5;
          px.beginPath();
          let a = 0;
          px.moveTo(z.p[0][0], -z.p[0][1]);
          for (let i = 1; i < z.p.length; i++) {
            const [m, n] = [z.p[i - 1], z.p[i]],
              h = Math.hypot(n[0] - m[0], n[1] - m[1]);
            if (a + h > r) {
              const w = (r - a) / h;
              px.lineTo(m[0] + (n[0] - m[0]) * w, -(m[1] + (n[1] - m[1]) * w));
              break;
            }
            px.lineTo(n[0], -n[1]);
            a += h;
          }
          px.stroke();
          r -= z.l;
        }
      }
      px.restore();
    }
    this.uscat(x, al);
  }
  uscat(x, al) {
    px.setTransform(1, 0, 0, 1, 0, 0);
    px.globalCompositeOperation = 'destination-out';
    px.globalAlpha = 0.55;
    px.fillStyle = px.createPattern(stic, 'repeat');
    px.fillRect(0, 0, W, H);
    px.globalAlpha = 1;
    px.globalCompositeOperation = 'source-over';
    x.save();
    x.globalAlpha = al;
    x.shadowColor = 'rgba(0,0,0,.55)';
    x.shadowBlur = 18;
    x.shadowOffsetY = 4;
    x.drawImage(pz, 0, 0);
    x.restore();
  }
  // puncte din scris, pentru când sare cerneala în stropi
  stropi(n) {
    this.desen({ save() {}, restore() {}, drawImage() {} }, 1, 0);
    const d = px.getImageData(0, 0, W, H).data,
      o = [];
    for (let i = 0; o.length < n && i < n * 90; i++) {
      const a = Math.floor(zar(i + 0.17) * W),
        b = Math.floor(zar(i + 0.59) * H);
      if (d[(b * W + a) * 4 + 3] > 120) o.push([a, b, zar(i + 0.31), zar(i + 0.83)]);
    }
    return o;
  }
}
// o linie trasă cu markerul prin puncte date, cu grosime care variază
export const trage = (x, pct, p, t, { gros = 16, cul = C.rosu, al = 1, sem = 1 } = {}) => {
  if (p <= 0 || al <= 0) return;
  const f = Math.floor(t * 9) % 3,
    n = Math.max(2, Math.ceil(pct.length * cl(p)));
  x.save();
  x.globalAlpha = al;
  x.strokeStyle = x.fillStyle = cul;
  x.lineCap = 'round';
  x.shadowColor = 'rgba(0,0,0,.5)';
  x.shadowBlur = 12;
  const q = pct.slice(0, n).map(([a, b], i) => [a + 3.4 * (zar(i * 0.37 + f * 3.1 + sem) - 0.5), b + 3.4 * (zar(i * 0.53 + f * 5.7 + sem) - 0.5)]);
  for (let i = 1; i < q.length; i++) {
    x.lineWidth = gros * (0.72 + 0.4 * Math.sin((i / pct.length) * 5.1 + sem) ** 2);
    x.beginPath();
    x.moveTo(...(i > 1 ? [(q[i - 2][0] + q[i - 1][0]) / 2, (q[i - 2][1] + q[i - 1][1]) / 2] : q[0]));
    x.quadraticCurveTo(...q[i - 1], (q[i - 1][0] + q[i][0]) / 2, (q[i - 1][1] + q[i][1]) / 2);
    x.stroke();
  }
  x.restore();
};
