// O foaie care se dezlipește: partea ridicată se înfășoară pe un cilindru, apoi continuă drept. Se vede și spatele.
import * as THREE from 'three';

const albe = (c, urma) => {
  // spatele: aceeași formă, hârtie albă; la afiș se străvede puțin tiparul
  const o = document.createElement('canvas');
  o.width = c.width;
  o.height = c.height;
  const x = o.getContext('2d');
  x.drawImage(c, 0, 0);
  x.globalCompositeOperation = 'source-atop';
  x.fillStyle = '#fdfdfd';
  x.globalAlpha = 1 - urma;
  x.fillRect(0, 0, o.width, o.height);
  return o;
};
const textura = (r, c) => {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = Math.min(16, r.capabilities.getMaxAnisotropy());
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  return t;
};

export class Foaie {
  constructor(r, panza, { w, h, x, y, z = 0, rot = 0, colt = [1, -1], seg = 84, lucios = true, urma = 0.02, R = 70 }) {
    Object.assign(this, { w, h, R });
    const g = (this.g = new THREE.PlaneGeometry(w, h, Math.round((seg * w) / Math.max(w, h)) + 8, Math.round((seg * h) / Math.max(w, h)) + 8));
    this.p0 = g.attributes.position.array.slice();
    const l = Math.hypot(w * colt[0], h * colt[1]);
    this.d = [(-colt[0] * w) / l, (-colt[1] * h) / l]; // direcția în care merge dezlipirea, din colț spre colțul opus
    this.max = (w * Math.abs(this.d[0]) + h * Math.abs(this.d[1])) / 2;
    const fata = textura(r, panza),
      spate = textura(r, albe(panza, urma)),
      com = { alphaTest: 0.5, alphaToCoverage: true };
    const mf = new THREE.MeshPhysicalMaterial({
      map: fata,
      roughness: lucios ? 0.42 : 0.66,
      clearcoat: lucios ? 0.8 : 0.18,
      clearcoatRoughness: 0.22,
      ...com,
    });
    const ms = new THREE.MeshStandardMaterial({
      map: spate,
      color: '#f1f6ff',
      roughness: 0.9,
      envMapIntensity: 0.4,
      emissive: '#ffffff',
      emissiveMap: spate,
      emissiveIntensity: 0.16,
      side: THREE.BackSide,
      ...com,
    });
    this.o = new THREE.Group();
    const a = new THREE.Mesh(g, mf),
      b = new THREE.Mesh(g, ms);
    a.castShadow = a.receiveShadow = true; // spatele nu prinde umbră: e cel mai sus și rămâne alb
    a.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: fata, alphaTest: 0.5, side: THREE.DoubleSide });
    this.o.add(a, b);
    this.baza = [x - 540, 960 - y, z];
    this.rot = (-rot * Math.PI) / 180;
    this.o.rotation.z = this.rot;
    this.frunte = -1;
    this.pune(0);
  }
  // k: cât s-a dezlipit (0 lipită, 1 toată); fuga: cât a zburat după ce s-a desprins; aer: cât mai are până se lipește; ung: cât se îndoaie partea ridicată
  pune(k, { ung = 2.7, fuga = 0, aer = 0, R = this.R } = {}) {
    this.o.visible = fuga < 1 && aer < 1;
    if (!this.o.visible) return;
    const { d, max, p0, g } = this,
      P = g.attributes.position.array,
      N = g.attributes.normal.array,
      c = k <= 0 ? -max - 1 : -max + (2 * max + R * 1.2) * k,
      A = ung * Math.min(1, k / 0.14 + 0.0001),
      sA = Math.sin(A),
      cA = Math.cos(A);
    for (let i = 0; i < p0.length; i += 3) {
      const x = p0[i],
        y = p0[i + 1],
        u = x * d[0] + y * d[1],
        s = c - u;
      let du = 0,
        z = 0,
        nu = 0,
        nz = 1;
      if (s > 0) {
        const a = Math.min(s / R, A),
          rest = s - a * R;
        du = c - R * Math.sin(a) - rest * Math.cos(a) - u;
        z = R * (1 - Math.cos(a)) + rest * Math.sin(a);
        nu = Math.sin(a);
        nz = Math.cos(a);
      }
      P[i] = x + d[0] * du;
      P[i + 1] = y + d[1] * du;
      P[i + 2] = z;
      N[i] = d[0] * nu;
      N[i + 1] = d[1] * nu;
      N[i + 2] = nz;
    }
    g.attributes.position.needsUpdate = g.attributes.normal.needsUpdate = true;
    g.computeBoundingSphere();
    const [bx, by, bz] = this.baza,
      cr = Math.cos(this.rot),
      sr = Math.sin(this.rot),
      wx = d[0] * cr - d[1] * sr,
      wy = d[0] * sr + d[1] * cr,
      f = fuga * fuga * 1700 + fuga * 900;
    this.o.position.set(bx + wx * f, by + wy * f - aer * 130, bz + fuga * 620 + aer * 820);
    this.o.rotation.set(-wy * fuga * 0.5 - aer * 0.5, wx * fuga * 0.5, this.rot + fuga * 0.5 * Math.sign(wx || 1) + aer * 0.3);
  }
}
