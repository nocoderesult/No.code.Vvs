// Lumea 3D a filmului: masa de lucru cu planșa tehnică, blocurile albe de machetă, spotul de sus și ceața. Culorile vin din motor/brand.js.
import * as T from 'three';
import { W, H, C, ZGOMOT, SPOT, Ecran, cl } from '/m/st.js';

export const panza = (w, h) => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return [c, c.getContext('2d')];
};
export const tex = (c, srgb = true) => {
  const t = new T.CanvasTexture(c);
  t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace;
  t.generateMipmaps = true;
  t.minFilter = T.LinearMipmapLinearFilter;
  t.anisotropy = 8;
  return t;
};
const podea = () => {
  const [c, x] = panza(2048, 2048);
  x.fillStyle = '#0b1017';
  x.fillRect(0, 0, 2048, 2048);
  for (const [p, k, w] of [
    [32, 'rgba(190,210,235,.10)', 1.2],
    [256, 'rgba(200,220,240,.26)', 2],
  ]) {
    x.strokeStyle = k;
    x.lineWidth = w;
    x.beginPath();
    for (let i = 0; i <= 2048; i += p) {
      x.moveTo(i, 0);
      x.lineTo(i, 2048);
      x.moveTo(0, i);
      x.lineTo(2048, i);
    }
    x.stroke();
  }
  x.lineWidth = 2.5;
  for (const [a, b, q, k] of [
    [1024, 1024, 420, 'rgba(238,240,242,.4)'],
    [1024, 1024, 250, 'rgba(205,182,138,.5)'],
    [540, 700, 300, 'rgba(238,240,242,.28)'],
    [1500, 1400, 360, 'rgba(205,182,138,.35)'],
  ]) {
    x.strokeStyle = k;
    x.beginPath();
    x.arc(a, b, q, 0, 7);
    x.stroke();
  }
  const t = tex(c);
  t.wrapS = t.wrapT = T.RepeatWrapping;
  t.repeat.set(6, 6);
  return t;
};
export class Lume {
  constructor(r, { fov = 36, ceata = 0.04, spot = [-5, 12, 6], la = [0.5, 0, -2], tare = 560, unghi = 0.7, cer = 0.5 } = {}) {
    this.r = r;
    const S = (this.S = new T.Scene()),
      fund = new T.Color(0.0065, 0.0095, 0.0155);
    S.background = fund;
    S.fog = new T.FogExp2(fund, ceata);
    this.cam = new T.PerspectiveCamera(fov, W / H, 0.05, 120);
    const p = new T.Mesh(new T.PlaneGeometry(96, 96), new T.MeshStandardMaterial({ map: podea(), roughness: 0.82 }));
    p.rotation.x = -Math.PI / 2;
    p.receiveShadow = true;
    S.add(p);
    this.alb = new T.MeshStandardMaterial({ color: '#e9ebee', roughness: 0.72 });
    r.shadowMap.enabled = true;
    r.shadowMap.type = T.PCFShadowMap;
    this.spot = this.lampa(spot, la, tare, unghi, true);
    this.cer = new T.HemisphereLight(new T.Color(0.42, 0.5, 0.62), new T.Color(0.05, 0.06, 0.075), cer);
    S.add(this.cer);
    this.hdr = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, samples: 4 });
    this.hdr0 = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType });
    this.post = new Ecran(
      `varying vec2 u; uniform sampler2D m; uniform float t,ceata,lum; ${ZGOMOT}${SPOT} void main(){ vec3 c=texture2D(m,u).rgb*lum; c=mix(c,1.-exp(-c*1.25)*1.02,smoothstep(.55,1.4,max(c.r,max(c.g,c.b)))); c=pow(max(c,0.),vec3(1./2.2)); c+=vec3(.50,.565,.65)*spot(u,t,.55,vec2(.46,1.12))*.34*ceata; gl_FragColor=vec4(min(c,vec3(1.)),1.); }`,
      { m: { value: null }, t: { value: 0 }, ceata: { value: 1 }, lum: { value: 1 } },
    );
  }
  lampa(p, la, i, unghi, umbre) {
    const s = new T.SpotLight(new T.Color(1, 0.955, 0.88), i, 0, unghi, 0.75, 1.6);
    s.position.set(...p);
    s.target.position.set(...la);
    if (umbre) {
      s.castShadow = true;
      s.shadow.mapSize.set(2048, 2048);
      s.shadow.camera.near = 1;
      s.shadow.camera.far = 50;
      s.shadow.bias = -0.0004;
      s.shadow.normalBias = 0.025;
      s.shadow.radius = 4;
    }
    this.S.add(s, s.target);
    return s;
  }
  // o foaie întinsă pe masă sau un ecran în picioare, cu imaginea de pe canvas
  foaie(c, w, { p = [0, 0.012, 0], plat = true, rot = 0, mat = 'lumina', gros = 0.02, rama = 0 } = {}) {
    const h = (w * c.height) / c.width,
      t = tex(c),
      G = new T.Group(),
      m = new T.Mesh(
        new T.PlaneGeometry(w, h),
        mat === 'hartie' ? new T.MeshStandardMaterial({ map: t, roughness: 0.9 }) : new T.MeshBasicMaterial({ map: t, fog: true }),
      );
    m.receiveShadow = true;
    const s = new T.Mesh(new T.BoxGeometry(w + rama, h + rama, gros), this.alb);
    s.position.z = -gros / 2 - 0.004;
    s.castShadow = s.receiveShadow = true;
    G.add(m, s);
    G.position.set(...p);
    if (plat) G.rotation.set(-Math.PI / 2, 0, rot);
    else G.rotation.y = rot;
    this.S.add(G);
    return { G, m, t, w, h };
  }
  // unde cade pe ecran un punct din lume
  pe(p) {
    const v = new T.Vector3(...p).project(this.cam);
    return [((v.x + 1) / 2) * W, ((1 - v.y) / 2) * H];
  }
  desen(x, gl, { t = 0, ceata = 1, lum = 1, repede = false } = {}) {
    const r = this.r,
      q = repede ? this.hdr0 : this.hdr;
    r.setRenderTarget(q);
    r.setClearColor(0, 1);
    r.clear();
    r.render(this.S, this.cam);
    r.setRenderTarget(null);
    r.setClearColor(0, 0);
    r.clear();
    Object.assign(this.post.u.m, { value: q.texture });
    this.post.u.t.value = t;
    this.post.u.ceata.value = ceata;
    this.post.u.lum.value = lum;
    this.post.desen(r);
    x.drawImage(gl, 0, 0);
  }
  priveste(p, la, ruliu = 0, jos = 0) {
    this.cam.up.set(Math.sin(ruliu), Math.cos(ruliu), 0);
    this.cam.position.set(...p);
    this.cam.lookAt(...la);
    if (jos) this.cam.setViewOffset(W, H, 0, -H * jos, W, H);
    else this.cam.clearViewOffset();
    this.cam.updateMatrixWorld();
    this.cam.updateProjectionMatrix();
  }
}
// bloc cu desen pe fața de sus; u0, u1: ce bucată din fâșia v0..v1 a hărții
export const bloc = (l, h, a, [u0, u1, v0, v1]) => {
  const g = new T.BoxGeometry(l, h, a),
    U = g.attributes.uv;
  for (let i = 8; i < 12; i++) U.setXY(i, U.getX(i) < 0.5 ? u0 : u1, U.getY(i) < 0.5 ? v0 : v1);
  return g;
};
