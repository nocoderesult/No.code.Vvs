// Lumea burgerului: masa și peretele proiectate din poză, straturile cu volum și lumină proprie, flăcări, fum, jar, semințe.
import * as T from 'three';
import { W, H, FPS, ZGOMOT, Ecran, cl, mix, zar } from '/m/st.js';
import { Asfalt, textura, panza, v3 } from '/v/asfalt.js';

// poza la scara 1536; 1000 de pixeli = o unitate, iar aparatul care „a făcut poza” stă la D în fața burgerului
export const CX = 677,
  CY = 930,
  D = 2.436,
  YC = 0.03,
  MASA = -0.437,
  LUM = 4;
const INV = 'vec3 inv(vec3 s){ vec3 y=min(pow(s,vec3(2.2)),vec3(.94)),a=2.51-2.43*y,b=.03-.59*y; return (-b+sqrt(b*b+.56*a*y))/(2.*a); }';
export const incarca = (url, { premul = false, mip = true } = {}) =>
  new Promise((ok, nu) => {
    const im = new Image();
    im.onload = () => {
      const t = new T.Texture(im);
      t.premultiplyAlpha = premul;
      t.colorSpace = T.NoColorSpace;
      t.generateMipmaps = mip;
      t.minFilter = mip ? T.LinearMipmapLinearFilter : T.LinearFilter;
      t.needsUpdate = true;
      ok(t);
    };
    im.onerror = () => nu(new Error('nu găsesc ' + url));
    im.src = url;
  });
const amestec = (o) => ({ transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, ...o });

export class Foc extends Asfalt {
  // masa și peretele: aceeași poză fără burger, aruncată de aparat peste un plan culcat și unul în picioare
  podea() {
    this.uM = {
      tF: { value: null },
      lum: { value: 1 },
      cald: { value: 0 },
      fc: { value: v3(0, 0, -0.4) },
      umb: { value: 1 },
      ochi: { value: v3() },
      tai: { value: 0 },
    };
    const m = new T.ShaderMaterial({
      uniforms: this.uM,
      vertexShader: 'varying vec3 P; void main(){ vec4 w=modelMatrix*vec4(position,1.); P=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
      fragmentShader: `varying vec3 P; uniform sampler2D tF; uniform float lum,cald,umb,tai; uniform vec3 fc;
        void main(){ float k=${D.toFixed(4)}/max(${D.toFixed(4)}-P.z,.05); vec2 q=vec2(${CX}.+1000.*P.x*k, ${(CY - YC * 1000).toFixed(1)}-1000.*(P.y-${YC.toFixed(3)})*k); vec2 uv=vec2((q.x+400.)/2236.,1.-(q.y+900.)/3236.);
          vec3 a=pow(texture2D(tF,clamp(uv,.002,.998),.4).rgb,vec3(2.2)); float jos=step(P.y,${(MASA + 0.004).toFixed(4)}); vec2 d=P.xz-vec2(-.02,-.30); float r=length(d*vec2(1.,1.25));
          float f=1./(1.+dot(P-fc,P-fc)*2.2); vec3 c=a*lum*mix(.75,1.,jos); c+=(a*4.+vec3(.006,.004,.002))*vec3(1.,.42,.12)*cald*f*mix(.35,1.,jos);
          c*=1.-umb*jos*smoothstep(.95,.30,r)*.86; c*=smoothstep(3.4,.9,length(P.xy*vec2(.9,.55)-vec2(0.,.1)))*mix(1.,smoothstep(1.9,.7,P.z),jos); gl_FragColor=vec4(mix(c,vec3(.0036,.005,.008),tai),1.); }`,
    });
    this.camera_ = new T.Group();
    const masa = new T.Mesh(new T.PlaneGeometry(14, 9), m),
      perete = new T.Mesh(new T.PlaneGeometry(26, 16), m);
    masa.rotation.x = -Math.PI / 2;
    masa.position.set(0, MASA, -2.3);
    perete.position.set(0, MASA + 8, -6);
    this.camera_.add(masa, perete);
    this.S.add(this.camera_);
  }
  ploaie() {
    this.uP = { value: 0 };
    this.uL = {
      lp: { value: Array.from({ length: LUM }, () => v3(0, 0, 2)) },
      lc: { value: Array.from({ length: LUM }, () => v3()) },
      lf: { value: Array.from({ length: LUM }, () => 1) },
      foc: { value: 2.4 },
      dia: { value: 0 },
      mort: { value: 0 },
      foto: { value: v3(1, 1, 1) },
      rimc: { value: v3() },
    };
    this.jarul();
  }
  una(tinta, jit) {
    const r = this.r,
      F = this.fata;
    for (const c of [this.cam, F.cam]) jit ? c.setViewOffset(W, H, jit[0], jit[1], W, H) : c.clearViewOffset();
    r.setRenderTarget(tinta);
    r.clear();
    r.render(this.S, this.cam);
    if (F.S.children.some((o) => o.visible)) {
      r.clearDepth();
      r.render(F.S, F.cam);
    }
    this.cam.clearViewOffset();
  }
  // un strat al burgerului: relief din harta de adâncime, partea ascunsă apare doar când se desprinde
  strat(nume, q, [tC, tN, tD, tM], ord, { luc = 0.6, pic = 0, mg = [120, 120, 120, 120] } = {}) {
    const { gw, gh, w, h } = q,
      cen = v3((q.x + w / 2 - CX) / 1000, (CY - q.y - h / 2) / 1000, -0.12),
      pos = [],
      uv = [],
      ad = [],
      ix = [],
      nx = gw + 3;
    for (let j = -1; j <= gh + 1; j++)
      for (let i = -1; i <= gw + 1; i++) {
        const u = i < 0 ? -mg[0] / w : i > gw ? 1 + mg[1] / w : i / gw,
          v = j < 0 ? -mg[2] / h : j > gh ? 1 + mg[3] / h : j / gh;
        pos.push((q.x + u * w - CX) / 1000, (CY - q.y - v * h) / 1000, 0);
        uv.push(u, 1 - v);
        ad.push(q.z[cl(j, 0, gh) * (gw + 1) + cl(i, 0, gw)]);
      }
    for (let j = 0; j < gh + 2; j++)
      for (let i = 0; i < gw + 2; i++) {
        const a = j * nx + i;
        ix.push(a, a + nx, a + 1, a + 1, a + nx, a + nx + 1);
      }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2));
    g.setAttribute('ad', new T.Float32BufferAttribute(ad, 1));
    g.setIndex(ix);
    const m = new T.Mesh(
      g,
      new T.ShaderMaterial(
        amestec({
          depthWrite: true,
          defines: { ...(tD && { DESF: 1 }), ...(pic && { PIC: 1 }) }, // DESF: are și o variantă desfăcută, din desfacut.py
          uniforms: {
            ...this.uL,
            ...(tD && { tD: { value: tD }, tM: { value: tM } }),
            tC: { value: tC },
            tN: { value: tN },
            dim: { value: new T.Vector2(w * 2, h * 2) },
            col: { value: new T.Vector2(q.x, q.y) },
            rel: { value: 1 },
            desf: { value: 0 },
            luc: { value: luc },
            rim: { value: 1 },
            al: { value: 1 },
            intins: { value: 0 },
            cul: { value: v3(1, 1, 1) },
          },
          vertexShader: `attribute float ad; uniform float rel; varying vec2 u; varying vec3 P,tx,ty,tz; void main(){ u=uv; float z=ad*rel; vec3 p=vec3(vec2(0.,${YC.toFixed(3)})+(position.xy-vec2(0.,${YC.toFixed(3)}))*(${D.toFixed(4)}-z)/${D.toFixed(4)},z); vec4 w=modelMatrix*vec4(p,1.); P=w.xyz; mat3 m=mat3(modelMatrix); tx=m[0]; ty=m[1]; tz=m[2]; gl_Position=projectionMatrix*viewMatrix*w; }`,
          fragmentShader: `varying vec2 u; varying vec3 P,tx,ty,tz; uniform sampler2D tC,tN; uniform vec2 dim,col; uniform float rel,desf,luc,rim,al,intins,foc,dia,mort; uniform vec3 foto,rimc,cul; uniform vec3 lp[${LUM}],lc[${LUM}]; uniform float lf[${LUM}]; ${INV}
          vec2 cura(vec2 q){ ${
            pic
              ? `vec2 p=vec2(col.x+q.x*dim.x*.5, col.y+(1.-q.y)*dim.y*.5); float y=p.y-846.; if(y>0.&&p.x>1060.&&p.x<1160.){ float L0=196.,Lt=74.,L1=L0+intins; float s=y>L1-Lt?y-intins:y*(L0-Lt)/(L1-Lt); float g=clamp(y/(L1-Lt),0.,1.); float xc=mix(1096.,1106.,clamp(s/L0,0.,1.)); p.x=xc+(p.x-xc)*(1.+.9*intins/300.*sin(3.1416*g)*step(y,L1-Lt)); p.y=846.+s; } return vec2((p.x-col.x)/(dim.x*.5),1.-(p.y-col.y)/(dim.y*.5));`
              : 'return q;'
          } }
          #ifdef DESF
          uniform sampler2D tD,tM;
          #endif
          float ks;
          #ifdef DESF
          vec4 ct(vec2 q,float lo){ if(ks>.999) return textureLod(tD,q,lo); vec4 c=textureLod(tC,q,lo)*textureLod(tN,q,max(lo-1.,0.)).b; return ks<.001?c:mix(c,textureLod(tD,q,lo),ks); }
          #else
          vec4 ct(vec2 q,float lo){ vec4 c=textureLod(tC,q,lo); return ks>.999?c:c*mix(textureLod(tN,q,max(lo-1.,0.)).b,1.,ks); }
          #endif
          void main(){ vec2 q=cura(u); ks=desf;
          #ifdef PIC
            { vec2 p=vec2(col.x+q.x*dim.x*.5,col.y+(1.-q.y)*dim.y*.5); ks=max(ks,(1.-mort)*step(1008.,p.x)*step(p.x,1166.)*smoothstep(812.,828.,p.y)); } // scurgerea groasă rămâne și la burgerul strâns
          #endif
            float ds=length(P-cameraPosition), rc=dia*abs(1./ds-1./foc)*900.; vec2 dx=dFdx(u*dim),dy=dFdy(u*dim); float sc=sqrt(max(abs(dx.x*dy.y-dx.y*dy.x),1e-6)); vec4 c;
            vec3 nt; float l0=max(log2(max(1.,sc))-.35,0.), l1=max(l0-1.,0.);
            if(rc<.7){
            #ifdef DESF
              if(ks>.999){ c=textureLod(tD,q,l0); nt=textureLod(tM,q,l1).rgb; }
              else { nt=textureLod(tN,q,l1).rgb; c=textureLod(tC,q,l0)*nt.b; if(ks>.001){ c=mix(c,textureLod(tD,q,l0),ks); nt.rg=mix(nt.rg,textureLod(tM,q,l1).rg,ks); } }
            #else
              nt=textureLod(tN,q,l1).rgb; c=textureLod(tC,q,l0)*mix(nt.b,1.,ks);
            #endif
            } else { float R=rc*sc, lo=log2(max(1.,R*.55)); c=ct(q,lo)*1.5; for(int i=0;i<9;i++){ float a=float(i)*2.39996,k=sqrt((float(i)+.6)/9.); c+=ct(q+vec2(cos(a),sin(a))*k*R/dim,lo); } c/=10.5; nt=textureLod(tN,q,l1+1.5).rgb;
            #ifdef DESF
              if(ks>.001) nt.rg=mix(nt.rg,textureLod(tM,q,l1+1.5).rg,ks);
            #endif
            }
            vec2 e=step(vec2(0.),q)*step(q,vec2(1.)); float A=c.a*al*mix(1.,e.x*e.y,step(rc,.7)); if(A<.012) discard;
            vec3 s=clamp(c.rgb/max(c.a,.004),0.,1.), a=pow(s,vec3(2.2))*cul; float L=dot(a,vec3(.3,.59,.11)); vec2 n2=(nt.rg*2.-1.)*rel; vec3 N=normalize(tx*n2.x+ty*n2.y+tz*sqrt(max(1.-dot(n2,n2),.02))), V=normalize(cameraPosition-P);
            vec3 o=a*foto; for(int i=0;i<${LUM};i++){ vec3 l=lp[i]-P; float d2=dot(l,l); l*=inversesqrt(d2); float at=1./(1.+d2*lf[i]), df=clamp((dot(N,l)+.30)/1.30,0.,1.); vec3 hh=normalize(l+V); float sp=pow(max(dot(N,hh),0.),34.); o+=lc[i]*at*(a*df*df*2.4+sp*luc*(.03+L*.85)); }
            float mg=1.-smoothstep(.40,.97,textureLod(tC,q,5.2).a); o+=rimc*rim*mg*(a*1.6+.035)*(.35+.65*max(dot(N,normalize(vec3(N.x,N.y*.6-.2,.15))),0.));
            o=mix(o,inv(s)*foto,mort); gl_FragColor=vec4(o*A,A); }`,
        }),
      ),
    );
    m.frustumCulled = false;
    m.renderOrder = ord;
    m.onBeforeRender = (r) => r.clearDepth();
    m.position.copy(cen).negate();
    const G = new T.Group();
    G.add(m);
    this.S.add(G);
    G.cen = cen;
    G.u = m.material.uniforms;
    G.m = m;
    G.nume = nume;
    G.pune = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1) => {
      G.position.set(cen.x + x, cen.y + y, cen.z + z);
      G.rotation.set(rx, ry, rz);
      G.scale.set(sx, sy, 1);
    };
    G.pune();
    return G;
  }
  // flacără sau fum filmat pe negru: se adună ca lumină, cu aceleași culori de foc peste tot
  flacara(w, h, ord, { fum = false, marg = [0.3, 0.3, 0.05, 0.38] } = {}) {
    const m = new T.Mesh(
      new T.PlaneGeometry(w, h),
      new T.ShaderMaterial({
        uniforms: {
          tF: { value: textura() },
          al: { value: 1 },
          og: { value: 0 },
          pra: { value: fum ? 0.12 : 0.03 },
          cul: { value: v3(1, 1, 1) },
          sus: { value: 1 },
          mj: { value: marg[2] },
        },
        transparent: true,
        depthWrite: false,
        depthTest: ord < 10,
        side: T.DoubleSide,
        blending: T.AdditiveBlending,
        vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
        fragmentShader: `varying vec2 u; uniform sampler2D tF; uniform float al,og,pra,sus,mj; uniform vec3 cul; void main(){ vec2 q=vec2(og>.5?1.-u.x:u.x,u.y); vec3 s=texture2D(tF,q).rgb; float g=smoothstep(0.,${marg[0]},u.x)*smoothstep(1.,${(1 - marg[1]).toFixed(3)},u.x)*smoothstep(0.,mj,u.y)*smoothstep(sus,sus-${marg[3]},u.y+.05*sin(u.x*17.+u.y*9.)); g*=g;
          ${fum ? 'float l=max(s.r-pra,0.)/(1.-pra); vec3 c=pow(l,1.7)*cul;' : 'float l=max(dot(s,vec3(.62,.30,.08))-pra,0.); l=pow(l,1.75); vec3 c=vec3(l*2.35,pow(l,1.75)*1.0,pow(l,3.)*.38)*cul;'} gl_FragColor=vec4(c*al*g,1.); }`,
      }),
    );
    m.renderOrder = ord;
    m.u = m.material.uniforms;
    m.frustumCulled = false;
    this.S.add(m);
    return m;
  }
  // jar care urcă peste tot în lume; cel de aproape e mare și moale, ca prin obiectiv
  jarul(n = 260) {
    const g = new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1, 1)),
      a = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) a.set([zar(i + 0.13), zar(i + 0.37), zar(i + 0.61), zar(i + 0.89)], i * 4);
    g.instanceCount = n;
    g.setAttribute('a', new T.InstancedBufferAttribute(a, 4));
    this.uJ = { t: { value: 0 }, al: { value: 0 }, sus: { value: 1 }, foc: this.uL.foc };
    this.jar = new T.Mesh(
      g,
      new T.ShaderMaterial({
        uniforms: this.uJ,
        transparent: true,
        depthWrite: false,
        depthTest: false,
        blending: T.AdditiveBlending,
        vertexShader: `attribute vec4 a; varying vec2 q; varying float l,mo; uniform float t,sus,foc; void main(){ q=uv*2.-1.; float R=4.6,v=mix(.35,1.5,a.w)*sus; vec3 c=cameraPosition; vec3 p; p.z=mix(-2.2,1.5,a.z); p.y=c.y+mod(a.y*R+v*t-c.y,R)-R*.5; p.x=(a.x-.5)*3.6+sin(t*(1.+a.w*2.)+a.y*40.)*.07+sin(p.y*2.3+a.x*20.)*.10; float d=max(c.z-p.z,.12), coc=abs(1./d-1./foc)*.026, s=mix(.0020,.0050,a.w*a.w); float r=s+coc*d*.62; mo=smoothstep(.0,.02,coc*d); l=(s*s)/(r*r)*mix(9.,26.,a.y)*(.55+.45*sin(t*(9.+17.*a.x)+a.y*50.)); l=min(l,14.); l*=smoothstep(.12,.45,d); vec4 m=viewMatrix*vec4(p,1.); m.xy+=position.xy*2.*r*vec2(1.,mix(1.5,1.,mo)); gl_Position=projectionMatrix*m; }`,
        fragmentShader: `varying vec2 q; varying float l,mo; uniform float al; void main(){ float r=length(q); float f=mix(exp(-r*r*5.),smoothstep(1.,.82,r)*(.75+.35*r),mo); gl_FragColor=vec4(vec3(1.,.40,.10)*f*l*al*step(r,1.),1.); }`,
      }),
    );
    this.jar.frustumCulled = false;
    this.jar.renderOrder = 60;
    this.S.add(this.jar);
  }
  // semințe, firimituri și picături: corpuri mici cu lumină, care sar la impact sau plutesc
  boabe(n, sem, { fel = 'seminte', ord = 40 } = {}) {
    const g = new T.InstancedBufferGeometry().copy(new T.SphereGeometry(1, 12, 9)),
      a = new Float32Array(n * 4),
      c = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) {
      a.set([zar(i + sem), zar(i + sem + 0.31), zar(i + sem + 0.62), zar(i + sem + 0.93)], i * 4);
      c.set([zar(i + sem + 0.17), zar(i + sem + 0.47), zar(i + sem + 0.71), zar(i + sem + 0.05)], i * 4);
    }
    g.instanceCount = n;
    g.setAttribute('a', new T.InstancedBufferAttribute(a, 4));
    g.setAttribute('c', new T.InstancedBufferAttribute(c, 4));
    const MAR = {
        seminte: 'vec3(.0098,.0185,.0062)',
        firimituri: 'vec3(.012,.010,.011)*(.35+1.3*c.x)',
        picaturi: 'vec3(.011,.014,.011)*(.4+1.2*c.x*c.x)',
      }[fel],
      CUL = {
        seminte: 'vec3(.86,.66,.36)',
        firimituri: 'mix(vec3(.42,.17,.045),vec3(.75,.42,.14),k)',
        picaturi: 'mix(vec3(.95,.38,.05),vec3(.80,.22,.03),k)',
      }[fel];
    const m = new T.Mesh(
      g,
      new T.ShaderMaterial({
        uniforms: {
          ...this.uL,
          t: { value: -1 },
          o: { value: v3() },
          lat: { value: v3(1, 0.1, 0.5) },
          put: { value: v3(1, 1, 1) },
          plut: { value: 0 },
          jos: { value: MASA },
          al: { value: 1 },
          gr: { value: 1 },
          pasi: this.uP,
        },
        transparent: true,
        depthTest: true,
        depthWrite: false,
        // M: elipsa pe care o face bobul pe ecran; D: drumul lui cât ține o copie
        vertexShader: `attribute vec4 a,c; varying vec3 N,P,C,M; varying vec2 D; varying float k; uniform float t,plut,jos,gr,pasi; uniform vec3 o,lat,put; mat3 rot(vec3 u,float g){ float s=sin(g),q=cos(g),i=1.-q; return mat3(q+u.x*u.x*i,u.y*u.x*i+u.z*s,u.z*u.x*i-u.y*s,u.x*u.y*i-u.z*s,q+u.y*u.y*i,u.z*u.y*i+u.x*s,u.x*u.z*i+u.y*s,u.y*u.z*i-u.x*s,q+u.z*u.z*i); }
          void main(){ k=c.x; float u=max(t,0.); vec3 s=${MAR}; vec3 p0=o+vec3((a.x-.5)*lat.x,(a.y-.5)*lat.y,(a.z-.5)*lat.z); vec3 v=vec3((a.x-.5)*3.2+(c.y-.5)*.8,.6+a.w*2.6,(a.z-.42)*3.)*put; vec3 p=p0+v*u-vec3(0.,gr*2.6*u*u,0.); if(plut<.5&&p.y<jos+.008){ p.y=jos+.008; }
            p=mix(p,p0+vec3(sin(u*.7+a.x*9.)*.05,cos(u*.6+a.y*9.)*.05+(c.z-.5)*u*.12,sin(u*.5+a.z*9.)*.04),plut); mat3 R=rot(normalize(c.xyz-.5+1e-3),a.w*20.+u*(3.+9.*c.w)*mix(1.,.22,plut)); vec3 dp=(v-vec3(0.,gr*5.2*u,0.))*pasi*(1.-plut)*step(jos+.0081,p.y); float ld=length(dp); float rp=smoothstep(.3,1.2,ld/(2.*s.x)); vec3 q=position*s*(1.+.12*rp); ${fel === 'seminte' ? 'q.xz*=mix(mix(1.15,.35,smoothstep(-.2,1.,position.y)),1.,rp);' : ''} N=R*normalize(position/s*.01); P=p+R*q; if(ld>1e-5){ vec3 d=dp/ld; float c=dot(N,d); P+=dp*.55*clamp(c*3.,-1.,1.); N=normalize(N-d*c*clamp(ld*140.,0.,.94)+vec3(0.,0.,.02)); } mat3 vr=mat3(viewMatrix)*R; vec3 e0=vr[0]*s.x,e1=vr[1]*s.y,e2=vr[2]*s.z; vec3 Q=vec3(e0.x*e0.x+e1.x*e1.x+e2.x*e2.x,e0.x*e0.y+e1.x*e1.y+e2.x*e2.y,e0.y*e0.y+e1.y*e1.y+e2.y*e2.y); M=vec3(Q.z,-Q.y,Q.x)/max(Q.x*Q.z-Q.y*Q.y,1e-14); C=(viewMatrix*vec4(p,1.)).xyz; D=(mat3(viewMatrix)*dp).xy; if(t<0.) P=vec3(0.,-99.,0.); gl_Position=projectionMatrix*viewMatrix*vec4(P,1.); }`,
        fragmentShader: `varying vec3 N,P,C,M; varying vec2 D; varying float k; uniform vec3 foto; uniform float al; uniform vec3 lp[${LUM}],lc[${LUM}]; uniform float lf[${LUM}]; void main(){ vec3 n=normalize(N),V=normalize(cameraPosition-P),a=${CUL}; vec3 o=a*foto*(.10+.55*max(dot(n,normalize(vec3(.5,.8,.6))),0.)); for(int i=0;i<${LUM};i++){ vec3 l=lp[i]-P; float d2=dot(l,l); l*=inversesqrt(d2); float at=1./(1.+d2*lf[i]); o+=lc[i]*at*(a*clamp((dot(n,l)+.4)/1.4,0.,1.)*1.3+pow(max(dot(n,normalize(l+V)),0.),${fel === 'picaturi' ? '60.)*1.4' : '26.)*.12'}); }
          // cât din timp stă bobul peste punctul ăsta: așa se topește pe drumul lui, ca într-o filmare, fără trepte și fără margini tăiate
          vec3 w=(viewMatrix*vec4(P,1.)).xyz; vec2 x=w.xy*(C.z/w.z)-C.xy, md=vec2(M.x*D.x+M.y*D.y,M.y*D.x+M.z*D.y), mx=vec2(M.x*x.x+M.y*x.y,M.y*x.x+M.z*x.y); float A=dot(D,md),B=dot(x,md),q=sqrt(max(B*B-A*(dot(x,mx)-1.),0.));
          gl_FragColor=vec4(o,al*(A>.02?mix(1.,clamp(min((B+q)/A,.5)-max((B-q)/A,-.5),0.,1.),smoothstep(.02,.3,A)):1.)); }`,
      }),
    );
    m.frustumCulled = false;
    m.renderOrder = ord;
    m.u = m.material.uniforms;
    this.S.add(m);
    return m;
  }
  // căldura din spatele ingredientului: o pată de lumină moale, ca un reflector cu gel
  halo(w, h, ord = 2) {
    const m = new T.Mesh(
      new T.PlaneGeometry(w, h),
      new T.ShaderMaterial({
        uniforms: { al: { value: 0 }, t: { value: 0 }, cul: { value: v3(1, 0.36, 0.1) } },
        transparent: true,
        depthWrite: false,
        depthTest: false,
        blending: T.AdditiveBlending,
        vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
        fragmentShader: `varying vec2 u; uniform float al,t; uniform vec3 cul; ${ZGOMOT} void main(){ float r=length((u-.5)*2.); float n=fbm(u*3.+vec2(t*.12,-t*.2)); gl_FragColor=vec4(cul*pow(max(1.-r,0.),1.8)*(.55+.9*n)*al,1.); }`,
      }),
    );
    m.renderOrder = ord;
    m.u = m.material.uniforms;
    m.frustumCulled = false;
    this.S.add(m);
    return m;
  }
  // unda de făină și fum care pleacă de sub burger când cade
  puf(ord = 5) {
    const m = new T.Mesh(
      new T.PlaneGeometry(5, 2.6),
      new T.ShaderMaterial({
        uniforms: { t: { value: 0 }, al: { value: 0 }, sem: { value: 0 }, cul: { value: v3(1, 0.62, 0.34) } },
        transparent: true,
        depthWrite: false,
        depthTest: false,
        blending: T.AdditiveBlending,
        vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
        fragmentShader: `varying vec2 u; uniform float t,al,sem; uniform vec3 cul; ${ZGOMOT} void main(){ vec2 p=(u-vec2(.5,.26))*vec2(5.,2.6); float r=length(vec2(p.x,p.y>0.?p.y*2.1:p.y*8.)), R=.45+1.75*(1.-exp(-t*3.4)); float n=fbm(p*2.3+vec2(sem,-t*.5))*.65+fbm(p*6.+vec2(-t*.6,sem))*.45; float d=smoothstep(R+.22,R-.05,r+n*.35)*smoothstep(R-1.15,R-.05,r+n*.25); d*=smoothstep(.22,.75,n+.18)*smoothstep(-.30,-.04,p.y)*smoothstep(0.,.1,u.x)*smoothstep(1.,.9,u.x)*smoothstep(1.,.75,u.y); gl_FragColor=vec4(cul*d*al*exp(-t*2.6),1.); }`,
      }),
    );
    m.renderOrder = ord;
    m.u = m.material.uniforms;
    m.frustumCulled = false;
    this.S.add(m);
    return m;
  }
  // poza ca obiect: subțire ca hârtia, cu semnul S&T pe spate
  cartela(tP, tG, tK, tS) {
    const G = new T.Group(),
      M = 1.536,
      f = (z, ry, frag) => {
        const m = new T.Mesh(
          new T.PlaneGeometry(M, M),
          new T.ShaderMaterial(
            amestec({
              uniforms: {
                tP: { value: tP },
                tG: { value: tG },
                tK: { value: tK },
                tS: { value: tS },
                gol: { value: 0 },
                lin: { value: 0 },
                lum: { value: 1 },
                al: { value: 1 },
                lu: { value: -9 },
                mar: { value: 1 },
              },
              depthTest: false,
              depthWrite: false,
              vertexShader:
                'varying vec2 u; varying vec3 P; void main(){ u=uv; vec4 w=modelMatrix*vec4(position,1.); P=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
              fragmentShader: `varying vec2 u; varying vec3 P; uniform sampler2D tP,tG,tK,tS; uniform float gol,lin,lum,al,lu,mar; ${INV} void main(){ vec2 d=abs(u-.5)-.5+.022; float r=length(max(d,0.))+min(max(d.x,d.y),0.)-.022; float A=smoothstep(.0012,-.0012,r)*al; if(A<.01) discard; ${frag} float s=exp(-pow((u.x+u.y*.35-lu)/.085,2.)); c+=vec3(1.,.94,.82)*s*.16; gl_FragColor=vec4(c*lum*A,A); }`,
            }),
          ),
        );
        m.position.z = z;
        m.rotation.y = ry;
        m.renderOrder = 8;
        G.add(m);
        return m;
      };
    G.fata = f(
      0,
      0,
      'vec3 c=inv(mix(texture2D(tP,u).rgb,texture2D(tG,(vec2(400.,3236.-900.-1536.)+u*1536.)/vec2(2236.,3236.)).rgb,gol)); vec3 k=texture2D(tK,u).rgb; c+=vec3(1.,.74,.38)*k.r*lin*2.4; c+=vec3(.9,.8,.6)*smoothstep(-.0035,-.001,r)*.35*mar;',
    );
    G.fata.material.side = T.FrontSide;
    G.spate = f(
      -0.004,
      Math.PI,
      'vec3 c=vec3(.0105,.0125,.016); float g=texture2D(tS,u).a; c=mix(c,vec3(.62,.46,.24)*(.55+.9*u.y),g); c+=vec3(.5,.42,.3)*smoothstep(-.0035,-.001,r)*.35*mar;',
    );
    G.spate.material.side = T.FrontSide;
    // muchia: o linie subțire de lumină când o vezi din lateral
    G.muchie = new T.Mesh(
      new T.BoxGeometry(M - 0.03, M - 0.03, 0.007),
      new T.MeshBasicMaterial({ color: new T.Color(0.5, 0.42, 0.3), depthTest: false, transparent: true }),
    );
    G.muchie.position.z = -0.002;
    G.muchie.renderOrder = 7;
    G.add(G.muchie);
    G.cen = v3((768 - CX) / 1000, (CY - 768) / 1000, 0);
    G.position.copy(G.cen);
    this.S.add(G);
    return G;
  }
  // imaginea finală: aer fierbinte peste foc, halou cald în jurul luminii, umbre ușor reci, contrast de film
  trepte() {
    super.trepte();
    this.eUr = new Ecran(
      'varying vec2 u; uniform sampler2D m; uniform float d; void main(){ vec3 s=vec3(0.); for(int i=0;i<8;i++) s+=texture2D(m,u+vec2(0.,((float(i)+.5)/8.-.5)*d)).rgb; gl_FragColor=vec4(s/8.,1.); }',
      { m: { value: null }, d: { value: 0 } },
    );
    const u = { ...this.eFi.u };
    for (const k of ['hz', 'hy', 'sat', 'hal']) u[k] = { value: 0 };
    u.tx = { value: new T.Vector2(2, 2) }; // banda cu litere, pe care aerul fierbinte nu o mișcă
    this.eFi = new Ecran(
      `varying vec2 u; uniform sampler2D a,b4,b8,b16,rz,dg,ov; uniform vec2 ct; uniform vec2 tx; uniform float expo,ca,bl,ra,du,fl,vig,gran,t,neg,ovk,unda,undr,hz,hy,sat,hal;
      ${ZGOMOT} vec3 film(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
      void main(){ vec2 as=vec2(${(W / H).toFixed(4)},1.),q=u-ct; float r=length(q*as); vec2 w=u-q/(r+.001)*exp(-pow((r-undr)/.07,2.))*min(unda,r*.25);
        if(hz>0.){ vec2 e=vec2(vn(vec2(u.x*26.,u.y*34.-t*5.2)),vn(vec2(u.x*26.+40.,u.y*34.-t*5.8)))-.5; w+=e*hz*smoothstep(hy-.10,hy+.12,u.y)*smoothstep(1.,hy+.25,u.y)*(1.-smoothstep(tx.x-.03,tx.x,u.y)*smoothstep(tx.y+.03,tx.y,u.y))*vec2(1.,.7); }
        vec2 d=w-ct; float k=ca*(.35+2.2*r*r); vec3 c=vec3(texture2D(a,w-d*k).r,texture2D(a,w).g,texture2D(a,w+d*k).b);
        vec3 g8=texture2D(b8,w).rgb; c+=texture2D(b4,w).rgb*bl*.30+g8*bl*.40*mix(vec3(1.),vec3(1.5,.62,.22),hal)+texture2D(b16,w).rgb*bl*.50*mix(vec3(1.),vec3(1.35,.66,.30),hal)+texture2D(rz,w).rgb*vec3(1.,.66,.36)*ra+texture2D(dg,w).rgb*vec3(1.,.8,.55)*du;
        c=film(c*expo); c=pow(c,vec3(1./2.2)); float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,1.+sat*smoothstep(.02,.25,l)); c+=mix(vec3(-.006,.002,.013),vec3(.012,.004,-.014),smoothstep(.04,.62,l)); c=mix(c,c*c*(3.-2.*c),.22);
        c*=1.-vig*smoothstep(.30,.98,length((u-.5)*vec2(.86,1.)));
        c=mix(c,1.-c,neg); c=mix(c,vec3(1.,.93,.80),fl);
        vec4 o=texture2D(ov,u); c=c*(1.-o.a*ovk)+o.rgb*ovk;
        c+=(h21(u*vec2(${W}.,${H}.)+fract(t*7.13)*91.)-.5)*gran*(1.-.5*l); gl_FragColor=vec4(max(c,vec3(.012,.015,.02)*(1.-o.a)),1.); }`,
      u,
    );
  }
  // la mișcare foarte rapidă, golurile dintre imagini se umplu cu o urmă verticală
  trece(e, m, tinta, u) {
    if (e === this.ePrag && m === this.acum && this.gol > 1.2) {
      super.trece(this.eUr, this.acum, this.unu, { d: this.gol / H });
      super.trece(this.eUr, this.unu, this.acum, { d: (this.gol * 0.6) / H });
    }
    super.trece(e, m, tinta, u);
  }
  arata(t, n, stare, ov) {
    this.uP.value = 0.62 / 30 / n; // cât durează o copie: atât se întind boabele pe drumul lor
    for (const k of ['hz', 'hy', 'sat', 'hal']) this.eFi.u[k].value = this.p[k] ?? { hz: 0, hy: 0.4, sat: 0.1, hal: 1 }[k];
    this.eFi.u.tx.value.set(...(this.p.tx ?? [2, 2]));
    super.arata(t, n, stare, ov);
  }
}
