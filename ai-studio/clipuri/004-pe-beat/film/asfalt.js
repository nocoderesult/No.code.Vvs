// Lumea filmului: noapte, ploaie, asfalt ud cu reflexii, faruri în ceață și litere de aur. Culorile vin din motor/brand.js.
import * as T from 'three';
import { FontLoader } from 'three/addons/loaders/FontLoader.js';
import { W, H, FPS, ZGOMOT, Ecran, cl, zar } from '/m/st.js';

const HF = T.HalfFloatType;
const rt = (w, h, o = {}) =>
  new T.WebGLRenderTarget(w, h, { type: HF, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false, ...o });
export const panza = (w, h) => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return [c, c.getContext('2d')];
};
export const v3 = (...a) => new T.Vector3(...a);
const LUMINI = 3,
  UNDE = 6;

// ---- filmările: aduse toate în paleta S&T. Ce e rece devine oțel, ce e cald (faruri, semnalizare, interior) rămâne cald.
export const GRAD = `
vec3 grad(vec3 s){ vec3 l=pow(s,vec3(2.2)); float m=max(l.r,max(l.g,l.b)), L=dot(l,vec3(.36,.40,.24)); float d=(l.r-l.b)/(m+.012), g=smoothstep(.16,.42,l.g/(l.r+.004)), w=mix(smoothstep(.05,.34,d),smoothstep(.10,.95,d),g);
  vec3 cald=mix(vec3(l.r*1.04,l.g*.90+max(l.b-l.g,0.)*.22,l.b*.55-max(l.b-l.g,0.)*.45), L*vec3(1.22,1.00,.70), g*.85); return pow(mix(L*vec3(.90,.99,1.10),cald,w)*1.5,vec3(1.14)); }`;
export const textura = () => {
  const t = new T.Texture();
  t.minFilter = t.magFilter = T.LinearFilter;
  t.generateMipmaps = false;
  t.colorSpace = T.NoColorSpace;
  return t;
};
export const pune = (t, im) => {
  if (t.image === im) return;
  t.image = im;
  t.needsUpdate = true;
};

// ---- studioul care se vede în aur: panouri înguste în beznă, ca metalul să aibă contrast
const mediu = (r) => {
  const E = new T.Scene(),
    panou = (w, h, i, p, cul = [1, 0.95, 0.86], benzi = 0) => {
      let map = null;
      if (benzi) {
        const [c, x] = panza(256, 64),
          g = x.createLinearGradient(0, 0, 256, 60);
        for (const [q, l] of [
          [0, 0.3],
          [0.16, 0.36],
          [0.27, 0.95],
          [0.36, 0.5],
          [0.52, 0.3],
          [0.66, 0.6],
          [0.73, 1],
          [0.8, 0.46],
          [1, 0.3],
        ])
          g.addColorStop(q, `rgb(${l * 255},${l * 255},${l * 255})`);
        x.fillStyle = g;
        x.fillRect(0, 0, 256, 64);
        map = new T.CanvasTexture(c);
      }
      const m = new T.Mesh(
        new T.PlaneGeometry(w, h),
        new T.MeshBasicMaterial({ map, color: new T.Color(...cul.map((k) => k * i)), side: T.DoubleSide }),
      );
      m.position.set(...p);
      m.lookAt(0, 0, 0);
      E.add(m);
    };
  E.background = new T.Color(0.008, 0.011, 0.016);
  panou(10, 1.6, 9, [0, 7, 3]);
  panou(15, 5, 2.6, [0, 1.2, 8], [1, 0.96, 0.9], 1);
  panou(1.2, 8, 9, [-7, 1.5, 1.5], [0.8, 0.92, 1.1]);
  panou(1.0, 7, 7, [7, 1, 1.5], [1, 0.86, 0.66]);
  panou(9, 0.7, 1.4, [0, -5, 6]);
  return new T.PMREMGenerator(r).fromScene(E, 0.02).texture;
};
export const aur = (o = {}) =>
  new T.MeshStandardMaterial({ color: new T.Color(0.9, 0.7, 0.43), metalness: 1, roughness: 0.23, envMapIntensity: 1, ...o });

// ---- litere Bodoni cu grosime, pe cuvinte, ca să poată cădea pe rând
let FNT, BOD;
export const literele = async () => {
  BOD = await (await fetch('/m/bodoni.json')).json();
  FNT = new FontLoader().parse(BOD);
};
export class Litere {
  constructor(text, { lat = 2, em = 0, gros = 0.16, spatiu = 0.3, plus = 0, mat = aur() } = {}) {
    this.G = new T.Group();
    this.mat = mat;
    const adv = (ch) => BOD.glyphs[ch].ha / BOD.resolution,
      cuv = text.split(' ');
    let L = 0;
    const lung = cuv.map((q) => [...q].reduce((a, ch) => a + adv(ch), 0));
    L = lung.reduce((a, b) => a + b, 0) + spatiu * (cuv.length - 1);
    this.em = em || lat / L;
    this.lat = L * this.em;
    let X = -this.lat / 2;
    this.cuv = cuv.map((q, i) => {
      const g = new T.Group(),
        l = lung[i] * this.em;
      let u = -l / 2;
      for (const ch of q) {
        const geo = new T.ExtrudeGeometry(FNT.generateShapes(ch, this.em), {
          depth: gros * this.em,
          curveSegments: 12,
          bevelEnabled: true,
          bevelThickness: 0.022 * this.em,
          bevelSize: 0.011 * this.em,
          bevelOffset: (plus - 0.004) * this.em,
          bevelSegments: 3,
        });
        const m = new T.Mesh(geo, mat);
        m.position.x = u;
        g.add(m);
        u += adv(ch) * this.em;
      }
      g.position.x = X + l / 2;
      g.userData.x = g.position.x;
      X += l + spatiu * this.em;
      this.G.add(g);
      return g;
    });
  }
}

export class Asfalt {
  constructor(r) {
    this.r = r;
    const S = (this.S = new T.Scene()),
      f = (this.fund = new T.Color(0.0036, 0.005, 0.008));
    S.background = f;
    S.fog = new T.FogExp2(f, 0.05);
    S.environment = mediu(r);
    this.L = new T.Group();
    S.add(this.L);
    this.cam = new T.PerspectiveCamera(40, W / H, 0.05, 90);
    this.lumini = Array.from({ length: LUMINI }, () => ({ p: v3(0, 3, 0), d: v3(0, 0, 1), k: new T.Color(0, 0, 0), con: 0.5 }));
    this.unde = Array.from({ length: UNDE }, () => new T.Vector4(0, 0, 0, 0));
    this.refl = rt(W / 2, H / 2, { depthBuffer: true, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter });
    this.ms = rt(W, H, { depthBuffer: true, samples: 4 });
    this.unu = rt(W, H, { depthBuffer: true });
    this.acum = rt(W, H);
    this.q4 = [rt(270, 480), rt(270, 480)];
    this.q8 = [rt(135, 240), rt(135, 240)];
    this.q16 = [rt(68, 120), rt(68, 120)];
    this.rz = [rt(270, 480), rt(270, 480)];
    this.dg = [rt(135, 240), rt(135, 240)];
    this.p = {};
    const dep = H / 2 / Math.tan(Math.PI / 12);
    this.fata = { S: new T.Scene(), cam: new T.PerspectiveCamera(30, W / H, 200, 9000) };
    this.fata.cam.position.z = dep;
    this.fata.S.environment = S.environment;
    this.umbra = { al: 0, jos: 0.42 };
    this.podea();
    this.ploaie();
    this.trepte();
    this.ap = 0;
  }
  // asfaltul: bălți care oglindesc clar, asfalt care întinde reflexia, cercuri de ploaie și unda de la fiecare lovitură
  podea() {
    this.uP = {
      refl: { value: this.refl.texture },
      ochi: { value: v3() },
      fund: { value: this.fund },
      tp: { value: 0 },
      umed: { value: 1 },
      und: { value: this.unde },
      lp: { value: this.lumini.map((l) => l.p) },
      ld: { value: this.lumini.map(() => new T.Vector4()) },
      lc: { value: this.lumini.map((l) => l.k) },
    };
    const m = new T.ShaderMaterial({
      uniforms: this.uP,
      fog: false,
      vertexShader: `varying vec3 P; varying vec4 Q; void main(){ vec4 w=modelMatrix*vec4(position,1.); P=w.xyz; Q=projectionMatrix*viewMatrix*w; gl_Position=Q; }`,
      fragmentShader: `varying vec3 P; varying vec4 Q; uniform sampler2D refl; uniform vec3 ochi,fund; uniform float tp,umed; uniform vec4 und[${UNDE}]; uniform vec3 lp[${LUMINI}],lc[${LUMINI}]; uniform vec4 ld[${LUMINI}]; ${ZGOMOT}
      vec2 h22(vec2 p){ vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); a+=dot(a,a.yzx+33.33); return fract((a.xx+a.yz)*a.zy); }
      vec2 inel(vec2 p, float t){ vec2 g=floor(p),f=fract(p),o=vec2(0.); for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec2 c=vec2(float(i),float(j)),h=h22(g+c); float ph=fract(t*(.8+.5*h.y)+h.x*9.1); vec2 d=f-c-h; float l=length(d),w=l-ph*.8; o+=d/(l+.02)*sin(w*40.)*exp(-w*w*150.)*(1.-ph)*(1.-ph); } return o; }
      void main(){ vec3 V=ochi-P; float dist=length(V); V/=dist; vec2 s=Q.xy/Q.w*.5+.5;
        float b=smoothstep(.43,.57,fbm(P.xz*.42+vec2(3.1,8.7))), apr=1./(1.+dist*dist*.022);
        float gr=vn(P.xz*36.)*.6+vn(P.xz*93.)*.4;
        vec2 n=(vec2(vn(P.xz*29.+7.),vn(P.xz*29.+91.))-.5)*(1.-b*.93)*1.0*apr;
        n+=inel(P.xz*2.4,tp)*mix(.35,1.,b)*apr*.85+inel(P.xz*4.9+40.,tp*1.3)*.45*apr*b;
        float ser=0.;
        for(int i=0;i<${UNDE};i++){ vec4 a=und[i]; if(a.w<=0.) continue; vec2 d=P.xz-a.xy; float l=length(d),w=(l-a.z*6.)/.20,e=exp(-w*w)*a.w*exp(-a.z*3.); n+=d/(l+.05)*e*1.5*cos(w*2.4); ser+=e; }
        float lod=mix(3.4,.5,b), sy=mix(.048,.010,b), sw=0.; vec3 R=vec3(0.);
        for(int i=0;i<7;i++){ float k=(float(i)-3.)/3.,w=1.-.6*abs(k); R+=w*textureLod(refl,s+n*vec2(.030,.055)+vec2(0.,k*sy),lod).rgb; sw+=w; } R/=sw;
        float fr=mix(.34,1.,pow(1.-clamp(V.y,0.,1.),2.2));
        vec3 alb=vec3(.020,.023,.028)*(.45+gr)*mix(1.,.3,b), c=alb*.10;
        for(int i=0;i<${LUMINI};i++){ vec3 l=lp[i]-P; float d2=dot(l,l); l/=sqrt(d2); float con=smoothstep(ld[i].w,ld[i].w+.38,dot(-l,ld[i].xyz)); vec3 h=normalize(l+V); float sp=pow(max(dot(normalize(vec3(n.x*.5,1.,n.y*.5)),h),0.),mix(30.,200.,b)); c+=lc[i]*con/(1.+d2*.30)*(alb*max(l.y,.05)*7.+sp*.26); }
        c+=R*fr*mix(.55,.95,b)*umed+ser*vec3(.55,.46,.32)*.07;
        float cz=1.-exp(-pow(dist*.05,2.)); gl_FragColor=vec4(mix(c,fund,cz),1.); }`,
    });
    this.jos = new T.Mesh(new T.PlaneGeometry(120, 120), m);
    this.jos.rotation.x = -Math.PI / 2;
    this.S.add(this.jos);
  }
  ploaie(n = 1500) {
    const g = new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1, 1)),
      a = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) {
      const z = zar(i + 0.3);
      a.set([(zar(i) - 0.5) * 9, zar(i + 0.7) * 8, -7 + z * 13, zar(i + 0.9)], i * 4);
    }
    g.instanceCount = n;
    g.setAttribute('a', new T.InstancedBufferAttribute(a, 4));
    this.uR = {
      tp: { value: 0 },
      lung: { value: 0.3 },
      al: { value: 1 },
      cx: { value: v3() },
      lp: this.uP.lp,
      lc: this.uP.lc,
    };
    const m = new T.ShaderMaterial({
      uniforms: this.uR,
      transparent: true,
      depthWrite: false,
      blending: T.AdditiveBlending,
      vertexShader: `attribute vec4 a; varying vec2 q; varying vec3 l; uniform float tp,lung; uniform vec3 cx,lp[${LUMINI}],lc[${LUMINI}];
      void main(){ q=uv; float y=mod(a.y-tp*(8.+2.5*a.w),8.); vec3 c=vec3(cx.x+a.x+(y-4.)*.045,y,cx.z+a.z); vec3 d=normalize(c-cameraPosition), dr=normalize(cross(vec3(0.,1.,0.),d)); float ds=distance(c,cameraPosition);
        l=vec3(.010,.013,.017); for(int i=0;i<${LUMINI};i++){ vec3 w=lp[i]-c; l+=lc[i]*.020/(1.+dot(w,w)*.9); } l*=smoothstep(.4,1.6,ds);
        vec3 p=c+dr*position.x*mix(.006,.011,a.w)*(1.+ds*.05)+vec3(.045,1.,0.)*position.y*lung*(.6+.8*a.w); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
      fragmentShader: `varying vec2 q; varying vec3 l; uniform float al; void main(){ float f=smoothstep(0.,.5,q.x)*smoothstep(1.,.5,q.x)*smoothstep(0.,.55,q.y)*smoothstep(1.,.9,q.y); gl_FragColor=vec4(l*f*al,1.); }`,
    });
    this.rain = new T.Mesh(g, m);
    this.rain.frustumCulled = false;
    this.S.add(this.rain);
  }
  // un panou care se adaugă ca lumină (negrul nu se vede): filmarea mașinii, halouri, ceață
  lumina(w, h, frag, u = {}, { aditiv = true } = {}) {
    const m = new T.Mesh(
      new T.PlaneGeometry(w, h),
      new T.ShaderMaterial({
        uniforms: { t: { value: 0 }, al: { value: 1 }, ...u },
        transparent: aditiv,
        depthWrite: !aditiv,
        blending: aditiv ? T.AdditiveBlending : T.NoBlending,
        side: T.DoubleSide,
        vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
        fragmentShader: `varying vec2 u; uniform float t,al; ${ZGOMOT}${GRAD} ${frag}`,
      }),
    );
    m.u = m.material.uniforms;
    this.L.add(m);
    return m;
  }
  // ecran cu filmare: pal = cât din culoarea noastră (0 pentru imagini deja gata), ram = conturul de aur, gol = trecerea prin mijloc
  ecran(w, h, { gros = 0.12, parinte = this.L } = {}) {
    const G = new T.Group(),
      m = new T.Mesh(
        new T.PlaneGeometry(w, h),
        new T.ShaderMaterial({
          uniforms: Object.fromEntries(
            Object.entries({ tF: textura(), ex: 1, pal: 1, ram: 0, gol: 0, prins: 1, asp: w / h, z: 1, tenta: v3(1, 1, 1) }).map(([k, v]) => [
              k,
              { value: v },
            ]),
          ),
          side: T.DoubleSide,
          vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
          fragmentShader: `varying vec2 u; uniform sampler2D tF; uniform float ex,pal,ram,gol,prins,asp,z; uniform vec3 tenta; ${GRAD}
          vec3 inv(vec3 s){ vec3 y=min(pow(s,vec3(2.2)),vec3(.94)),a=2.51-2.43*y,b=.03-.59*y; return (-b+sqrt(b*b+.56*a*y))/(2.*a); }
          void main(){ vec2 d=(u-.5)*vec2(asp,1.); float q=length(d); if(gol>0.&&q<gol) discard; vec3 s=texture2D(tF,(u-.5)/z+.5).rgb; vec3 c=mix(inv(s),grad(s),pal)*ex*tenta;
            float l=abs(u.y-.5)*2.; c*=smoothstep(prins,prins-.02,l); c+=vec3(1.,.9,.7)*(1.-step(1.,prins))*exp(-abs(l-prins)*40.)*3.;
            float e=min(min(u.x,1.-u.x)*asp,min(u.y,1.-u.y)); c+=vec3(1.,.74,.40)*ram*(smoothstep(.0085,.004,e)*3.2+exp(-e*46.)*.35); if(gol>0.) c+=vec3(1.,.80,.48)*(exp(-(q-gol)*60.)*4.+exp(-(q-gol)*12.)*.5);
            gl_FragColor=vec4(c,1.); }`,
        }),
      );
    m.position.z = gros / 2 + 0.002;
    G.add(m);
    if (gros > 0.01) {
      const c = new T.Mesh(
        new T.BoxGeometry(w + 0.03, h + 0.03, gros),
        new T.MeshStandardMaterial({ color: '#0b0d11', roughness: 0.35, metalness: 0.6, envMapIntensity: 0.35 }),
      );
      G.add(c);
      G.cutie = c;
    }
    G.m = m;
    G.u = m.material.uniforms;
    parinte.add(G);
    return G;
  }
  // scântei: sar din locul în care taie lama
  scantei(n, sem) {
    const g = new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1, 1)),
      a = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) a.set([zar(i + sem), zar(i + sem + 0.31), zar(i + sem + 0.62), zar(i + sem + 0.93)], i * 4);
    g.instanceCount = n;
    g.setAttribute('a', new T.InstancedBufferAttribute(a, 4));
    const m = new T.Mesh(
      g,
      new T.ShaderMaterial({
        uniforms: { u: { value: -1 }, o: { value: v3() }, lat: { value: v3(2, 1.4, 0) } },
        transparent: true,
        side: T.DoubleSide,
        depthWrite: false,
        blending: T.AdditiveBlending,
        vertexShader: `attribute vec4 a; varying float l; varying vec2 q; uniform float u; uniform vec3 o,lat; void main(){ q=uv; vec3 v=vec3((a.x-.5)*5.,a.y*4.2,(a.z-.3)*6.)*(.4+a.w); vec3 p=o+vec3((a.z-.5)*lat.x,(a.x-.5)*lat.y,0.)+v*u-vec3(0.,4.9*u*u,0.); vec3 w=v-vec3(0.,9.8*u,0.); vec3 e=normalize(p-cameraPosition),dr=normalize(cross(w,e)); l=u<0.?0.:max(0.,1.-u/(.25+.45*a.w)); vec3 k=p+dr*position.x*.015+normalize(w)*position.y*(.05+length(w)*.02); gl_Position=projectionMatrix*viewMatrix*vec4(k,1.); }`,
        fragmentShader: `varying float l; varying vec2 q; void main(){ float f=smoothstep(0.,.5,q.x)*smoothstep(1.,.5,q.x)*smoothstep(0.,.9,q.y); gl_FragColor=vec4(vec3(1.,.70,.34)*f*l*l*9.,1.); }`,
      }),
    );
    m.frustumCulled = false;
    m.u = m.material.uniforms;
    this.S.add(m);
    return m;
  }
  trepte() {
    const V = 'varying vec2 u; uniform sampler2D m; ';
    this.eAd = new Ecran(
      `${V} uniform float k; void main(){ gl_FragColor=vec4(texture2D(m,u).rgb*k,1.); }`,
      { m: { value: null }, k: { value: 1 } },
      { transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor },
    );
    this.eUm = new Ecran(
      `varying vec2 u; uniform float al,jos; void main(){ float g=smoothstep(jos,jos+.20,1.-u.y); gl_FragColor=vec4(vec3(mix(1.-al,1.,g)),1.); }`,
      { al: { value: 0 }, jos: { value: 0.4 } },
      { transparent: true, blending: T.CustomBlending, blendSrc: T.ZeroFactor, blendDst: T.SrcColorFactor },
    );
    this.ePrag = new Ecran(
      `${V} uniform vec2 px; uniform float prag; void main(){ vec3 c=vec3(0.); for(int i=0;i<4;i++){ vec2 o=vec2(i<2?-1.:1.,(i==0||i==2)?-1.:1.); c+=min(texture2D(m,u+o*px).rgb,vec3(6.)); } c*=.25; float l=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(c*smoothstep(prag*.6,prag*1.6,l),1.); }`,
      { m: { value: null }, px: { value: new T.Vector2(1 / W, 1 / H) }, prag: { value: 1 } },
    );
    this.eGa = new Ecran(
      `${V} uniform vec2 d; void main(){ vec3 c=texture2D(m,u).rgb*.2042; c+=(texture2D(m,u+d*1.4).rgb+texture2D(m,u-d*1.4).rgb)*.2806*.98; c+=(texture2D(m,u+d*3.3).rgb+texture2D(m,u-d*3.3).rgb)*.1173; gl_FragColor=vec4(c,1.); }`,
      { m: { value: null }, d: { value: new T.Vector2() } },
    );
    this.eRz = new Ecran(
      `${V} uniform vec2 c; uniform float p,t; ${ZGOMOT} void main(){ vec2 d=(c-u)*p,q=u+d*h21(u*vec2(271.,483.)+t); vec3 s=vec3(0.); float w=1.,z=0.; for(int i=0;i<16;i++){ s+=texture2D(m,q).rgb*w; z+=w; w*=.94; q+=d; } gl_FragColor=vec4(s/z,1.); }`,
      { m: { value: null }, c: { value: new T.Vector2(0.5, 0.5) }, p: { value: 0 }, t: { value: 0 } },
    );
    this.eDg = new Ecran(
      `${V} uniform float d; void main(){ vec3 s=vec3(0.); float z=0.; for(int i=-7;i<=7;i++){ float k=float(i),w=exp(-abs(k)*.20); s+=texture2D(m,u+vec2(k*d,0.)).rgb*w; z+=w; } gl_FragColor=vec4(s/z,1.); }`,
      { m: { value: null }, d: { value: 0 } },
    );
    this.eFi = new Ecran(
      `varying vec2 u; uniform sampler2D a,b4,b8,b16,rz,dg,ov; uniform vec2 ct; uniform float expo,ca,bl,ra,du,fl,vig,gran,t,neg,ovk,unda,undr;
      ${ZGOMOT} vec3 film(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
      void main(){ vec2 as=vec2(${(W / H).toFixed(4)},1.),q=u-ct; float r=length(q*as); vec2 w=u-q/(r+.001)*exp(-pow((r-undr)/.07,2.))*unda; vec2 d=w-ct; float k=ca*(.35+2.2*r*r);
        vec3 c=vec3(texture2D(a,w-d*k).r,texture2D(a,w).g,texture2D(a,w+d*k).b);
        c+=texture2D(b4,w).rgb*bl*.35+texture2D(b8,w).rgb*bl*.45+texture2D(b16,w).rgb*bl*.55+texture2D(rz,w).rgb*vec3(1.,.80,.54)*ra+texture2D(dg,w).rgb*vec3(1.,.93,.80)*du;
        c=film(c*expo); c=pow(c,vec3(1./2.2)); float l=dot(c,vec3(.3,.59,.11)); c+=mix(vec3(-.004,.001,.010),vec3(.012,.003,-.012),smoothstep(.05,.7,l));
        c*=1.-vig*smoothstep(.28,.95,length((u-.5)*vec2(.86,1.)));
        c=mix(c,1.-c,neg); c=mix(c,vec3(1.,.965,.89),fl);
        vec4 o=texture2D(ov,u); c=c*(1.-o.a*ovk)+o.rgb*ovk;
        c+=(h21(u*vec2(${W}.,${H}.)+fract(t*7.13)*91.)-.5)*gran*(1.-.5*l); gl_FragColor=vec4(c,1.); }`,
      Object.fromEntries(
        [
          ...'a b4 b8 b16 rz dg ov'.split(' ').map((k) => [k, null]),
          ...'expo ca bl ra du fl vig gran t neg ovk unda undr'.split(' ').map((k) => [k, 0]),
        ]
          .map(([k, z]) => [k, { value: z }])
          .concat([['ct', { value: new T.Vector2(0.5, 0.5) }]]),
      ),
    );
  }
  priveste(p, la, { fov = 40, ruliu = 0 } = {}) {
    const c = this.cam;
    c.fov = fov;
    c.up.set(Math.sin(ruliu), Math.cos(ruliu), 0);
    c.position.set(...p);
    c.lookAt(...la);
    c.updateProjectionMatrix();
    c.updateMatrixWorld();
  }
  pe(p) {
    const v = v3(...p).project(this.cam);
    return [((v.x + 1) / 2) * W, ((1 - v.y) / 2) * H, v.z];
  }
  una(tinta, jit) {
    const r = this.r;
    this.uP.ochi.value.copy(this.cam.position);
    this.lumini.forEach((l, i) => this.uP.ld.value[i].set(...l.d.clone().normalize().toArray(), l.con));
    // oglinda: aceeași lume, cu susul în jos
    this.L.scale.y = -1;
    this.jos.visible = this.rain.visible = false;
    r.setRenderTarget(this.refl);
    r.clear();
    r.render(this.S, this.cam);
    this.L.scale.y = 1;
    this.jos.visible = true;
    this.rain.visible = this.uR.al.value > 0;
    const F = this.fata;
    for (const c of [this.cam, F.cam]) jit ? c.setViewOffset(W, H, jit[0], jit[1], W, H) : c.clearViewOffset();
    r.setRenderTarget(tinta);
    r.clear();
    r.render(this.S, this.cam);
    if (this.umbra.al > 0.002) {
      this.eUm.u.al.value = this.umbra.al;
      this.eUm.u.jos.value = this.umbra.jos;
      this.eUm.desen(r, tinta);
      r.setRenderTarget(tinta);
    }
    if (F.S.children.some((o) => o.visible)) {
      r.clearDepth();
      r.render(F.S, F.cam);
    }
    this.cam.clearViewOffset();
  }
  trece(e, m, tinta, u = {}) {
    e.u.m.value = m.texture;
    for (const k in u) e.u[k].value = u[k];
    e.desen(this.r, tinta);
  }
  // un cadru: n imagini în timpul cât stă obturatorul deschis, apoi lumina care se revarsă, razele, granulația
  arata(t, n, stare, ov) {
    const r = this.r;
    r.setClearColor(0, 1);
    let A;
    if (n <= 1) {
      stare(t);
      this.una(this.ms);
      A = this.ms;
    } else {
      r.setRenderTarget(this.acum);
      r.clear();
      for (let i = 0; i < n; i++) {
        stare(t + ((i + 0.5) / n - 0.5) * (0.62 / FPS));
        this.una(this.unu, [((i * 0.7549 + 0.2) % 1) - 0.5, ((i * 0.5698 + 0.6) % 1) - 0.5]);
        this.trece(this.eAd, this.unu, this.acum, { k: 1 / n });
      }
      stare(t);
      A = this.acum;
    }
    const p = {
        expo: 1,
        ca: 0.0025,
        bl: 0.5,
        ra: 0.5,
        du: 0.35,
        fl: 0,
        vig: 0.5,
        gran: 0.05,
        neg: 0,
        prag: 0.9,
        centru: null,
        unda: 0,
        undr: 0,
        ovk: 1,
        ...this.p,
      },
      v = new T.Vector2(),
      ga = (L, a, k = 1) => {
        const [x, y] = [L[0].width, L[0].height];
        this.trece(this.eGa, a, L[1], { d: v.clone().set(k / x, 0) });
        this.trece(this.eGa, L[1], L[0], { d: v.clone().set(0, k / y) });
      };
    this.trece(this.ePrag, A, this.q4[0], { prag: p.prag });
    const ct = p.centru ? v.clone().set(p.centru[0] / W, 1 - p.centru[1] / H) : v.clone().set(0.5, 0.5);
    this.trece(this.eRz, this.q4[0], this.rz[1], { c: ct, p: 0.92 / 16, t });
    this.trece(this.eRz, this.rz[1], this.rz[0], { c: ct, p: 0.92 / 230, t: t + 3 });
    this.trece(this.eDg, this.q4[0], this.dg[1], { d: 1 / 135 });
    this.trece(this.eDg, this.dg[1], this.dg[0], { d: 6 / 135 });
    ga(this.q4, this.q4[0]);
    ga(this.q8, this.q4[0], 1.1);
    ga(this.q16, this.q8[0], 1.2);
    const u = this.eFi.u;
    Object.assign(u.a, { value: A.texture });
    u.b4.value = this.q4[0].texture;
    u.b8.value = this.q8[0].texture;
    u.b16.value = this.q16[0].texture;
    u.rz.value = this.rz[0].texture;
    u.dg.value = this.dg[0].texture;
    u.ov.value = ov;
    u.ct.value.copy(ct);
    for (const k of 'expo ca bl ra du fl vig gran neg ovk unda undr'.split(' ')) u[k].value = p[k];
    u.t.value = t;
    this.eFi.desen(r, null);
  }
}
export const lovituri = (t, L, k) => L.reduce((a, [h, v = 1]) => (t >= h ? a + v * Math.exp(-(t - h) * k) : a), 0);
export const inainte = (t, h, d) => cl((t - (h - d)) / d) * (t < h ? 1 : 0);
