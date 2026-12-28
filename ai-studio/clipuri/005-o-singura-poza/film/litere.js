// Cuvintele mari: litere groase, cu fața într-o culoare plină (se citește și peste foc, și peste negru) și muchii închise.
import * as T from 'three';
import { FontLoader } from 'three/addons/loaders/FontLoader.js';
const F = {};
export const fontul = async (n) => {
  const d = await (await fetch(new URL(`./${n}.json`, import.meta.url))).json();
  F[n] = { d, f: new FontLoader().parse(d) };
};
const INV = 'vec3 inv(vec3 s){ vec3 y=min(pow(s,vec3(2.2)),vec3(.965))*.86,a=2.51-2.43*y,b=.03-.59*y; return (-b+sqrt(b*b+.56*a*y))/(2.*a); }';
export class Cuvant {
  // lat = lățimea dorită; dacă literele ies mai înalte decât max, se micșorează
  constructor(
    text,
    {
      font = 'anton',
      lat = 2,
      max = 0,
      gros = 0.12,
      spatiu = 0.24,
      aer = 0.012,
      sus = '#ffffff',
      jos = '#ffe6bd',
      muchie = [0.045, 0.012, 0.004],
      umbra = 0.72,
    } = {},
  ) {
    const { d, f } = F[font],
      adv = (ch) => d.glyphs[ch].ha / d.resolution + aer,
      cuv = text.split(' '),
      lung = cuv.map((q) => [...q].reduce((a, ch) => a + adv(ch), 0)),
      L = lung.reduce((a, b) => a + b, 0) + spatiu * (cuv.length - 1);
    this.em = lat / L;
    if (max && this.em > max) this.em = max;
    this.lat = L * this.em;
    this.G = new T.Group();
    this.u = {
      sus: { value: new T.Color(sus).convertLinearToSRGB() },
      jos: { value: new T.Color(jos).convertLinearToSRGB() },
      em: { value: this.em },
      lu: { value: -9 },
      al: { value: 1 },
      ex: { value: 1 },
    };
    const fata = new T.ShaderMaterial({
        uniforms: this.u,
        vertexShader:
          'varying vec3 p,w; void main(){ p=position; vec4 q=modelMatrix*vec4(position,1.); w=q.xyz; gl_Position=projectionMatrix*viewMatrix*q; }',
        fragmentShader: `varying vec3 p,w; uniform vec3 sus,jos; uniform float em,lu,ex; ${INV} void main(){ vec3 c=mix(jos,sus,smoothstep(0.,.72,p.y/em)); c=inv(c)*ex; float s=exp(-pow((w.x/em+w.y/em*.4-lu)/.32,2.)); gl_FragColor=vec4(c*(1.+s*.5)+s*.12,1.); }`,
      }),
      lateral = new T.MeshBasicMaterial({ color: new T.Color(...muchie) });
    this.lit = [];
    let X = -this.lat / 2;
    this.cuv = cuv.map((q, i) => {
      const g = new T.Group(),
        l = lung[i] * this.em;
      let u = -l / 2;
      for (const ch of q) {
        const geo = new T.ExtrudeGeometry(f.generateShapes(ch, this.em), {
          depth: gros * this.em,
          curveSegments: 10,
          bevelEnabled: true,
          bevelThickness: 0.012 * this.em,
          bevelSize: 0.012 * this.em,
          bevelOffset: 0,
          bevelSegments: 2,
        });
        const m = new T.Mesh(geo, [fata, lateral]);
        m.position.x = u;
        g.add(m);
        this.lit.push(m);
        u += adv(ch) * this.em;
      }
      g.position.x = X + l / 2;
      X += l + spatiu * this.em;
      this.G.add(g);
      return g;
    });
    // un nor întunecat în spatele cuvântului: focul nu mai mănâncă literele
    const w = this.lat + this.em * 1.5,
      h = this.em * 2.3;
    this.nor = new T.Mesh(
      new T.PlaneGeometry(w, h),
      new T.ShaderMaterial({
        uniforms: { al: { value: umbra }, a: { value: new T.Vector2(w, h).divideScalar(this.em) } },
        transparent: true,
        depthWrite: false,
        vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
        fragmentShader:
          'varying vec2 u; uniform float al; uniform vec2 a; void main(){ vec2 d=max(abs(u-.5)*a-(a*.5-vec2(.95)),0.); float k=smoothstep(.95,0.,length(d)); gl_FragColor=vec4(.004,.003,.003,k*k*al); }',
      }),
    );
    this.nor.position.set(0, this.em * 0.37, -0.05 * this.em);
    this.nor.renderOrder = 8;
    this.G.add(this.nor);
  }
}
