import React, { useLayoutEffect, useMemo } from "react";
import * as THREE from "three";
import { Brat, Bucata, GLSL_GURA, Gura, OCHI, dinti, gene, limba, margini, ochi, pleoapa, spranceana, trup } from "./blupJeleu";

// Blup în 3D, același ca în filmele din Blender: corpul, gura, dinții, limba, mânuțele, pleoapele și sprâncenele vin din blupJeleu.ts
// (formulele din blender/blup.py), iar aici sunt materialele: jeleul cu marginile mai luminoase și obrajii, ochiul cu irisul prună.
// Până pe 31 decembrie episodul automat avea alt Blup, cu ochi mici, gură cât un nasture și brațe butuc (GRESELI 2.116).

export const PINK = "#FF4F8B";
const ROZ: [number, number, number] = [1.0, 0.085, 0.25]; // culorile din Blender, liniare
const GALBEN: [number, number, number] = [1.0, 0.62, 0.008];
const MARIME = 0.92; // corpul din filme e mai înalt decât cel vechi (1,95 față de 1,72): așa încape în aceleași cadre
export const BODY_H = 1.95 * MARIME;
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));

export type Face3D = "happy" | "wow" | "smile" | "curious" | "ras";
export type Fata = Gura & { lid: number; happy: number; iris: number; brow: number; tilt: number };
export const FETE: Record<Face3D, Fata> = {
  happy: { open: 0.6, width: 1, smile: 1, round: 0, lid: 0, happy: 0, iris: 1, brow: 0.35, tilt: 0 },
  smile: { open: 0.06, width: 0.92, smile: 1, round: 0, lid: 0, happy: 0, iris: 1, brow: 0.1, tilt: 0 },
  curious: { open: 0.2, width: 0.62, smile: 0.7, round: 0, lid: -0.06, happy: 0, iris: 1, brow: 0.7, tilt: 0.35 }, // „tilt” peste 0 = capetele dinspre nas sus (mirat); sub 0 = încruntat
  wow: { open: 0.72, width: 1, smile: 1, round: 1, lid: -0.14, happy: 0, iris: 0.88, brow: 1.25, tilt: 0.35 },
  ras: { open: 0.85, width: 1.05, smile: 1, round: 0, lid: 0, happy: 1, iris: 1, brow: 0.8, tilt: 0 }, // râde cu ochii închiși
};
export const amesteca = (a: Fata, b: Fata, k: number): Fata => Object.fromEntries(Object.keys(a).map((n) => [n, a[n as keyof Fata] + (b[n as keyof Fata] - a[n as keyof Fata]) * k])) as Fata;

const geometrie = (m: Bucata, ins?: Float32Array) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(m.pos, 3));
  g.setAttribute("normal", new THREE.BufferAttribute(m.nor, 3));
  g.setAttribute("ins", new THREE.BufferAttribute(ins ?? new Float32Array(m.nv).fill(1), 1));
  g.setIndex(new THREE.BufferAttribute(m.idx, 1));
  return g;
};
const neteda = (m: Bucata) => {
  const g = geometrie(m);
  g.computeVertexNormals();
  return g;
};
// geometria cadrului ăsta; cea de la cadrul dinainte se aruncă (altfel se adună în memorie sute)
const useGeometrie = (fa: () => THREE.BufferGeometry | null, cand: React.DependencyList) => {
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const g = useMemo(fa, cand);
  useLayoutEffect(() => () => g?.dispose(), [g]);
  return g;
};

// jeleul: marginile mai luminoase, obrajii roșii, gura întunecată; culorile se socotesc la fiecare pixel, deci buzele ies curate
const jeleu = (culoare: [number, number, number], cuFata: boolean) => {
  const U = { uG: { value: new THREE.Vector4(0.5, 1, 1, 0) } };
  const m = new THREE.MeshPhysicalMaterial({ color: new THREE.Color(...culoare), roughness: 0.42, clearcoat: 0.55, clearcoatRoughness: 0.3 });
  m.defines = { ...m.defines, ...(cuFata ? { CU_FATA: "" } : {}) };
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader
      .replace("#include <common>", "#include <common>\nattribute float ins;\nvarying vec3 vB;\nvarying float vIns;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvB = position;\nvIns = ins;");
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", `#include <common>\nvarying vec3 vB;\nvarying float vIns;\n${GLSL_GURA}`)
      .replace(
        "#include <normal_fragment_maps>",
        `#include <normal_fragment_maps>
  float margine = 1. - pow(clamp(abs(dot(normal, normalize(vViewPosition))), 0., 1.), .7);
  vec3 cul = diffuseColor.rgb;
  float inGura = 0.;
  float tare = max(cul.r, max(cul.g, cul.b));
  cul = mix(cul, mix(vec3(tare), cul, .86) * 1.35, margine);
#ifdef CU_FATA
  float ob = vB.y < 0. ? exp(-(pow((vB.x - .60) / .17, 2.) + pow((vB.z - .93) / .115, 2.))) + exp(-(pow((vB.x + .60) / .17, 2.) + pow((vB.z - .93) / .115, 2.))) : 0.;
  cul = mix(cul, vec3(1., .10, .17), .42 * ob);
  float gm = vB.y < -.30 ? gura(vB.x, vB.z) : 1.;
  if (gm < .03 && vIns < 0.) gm = min(gm, .006 - .022 * clamp((-vIns - .030) / .035, 0., 1.));
  inGura = 1. - smoothstep(-.012, .004, gm);
  cul = mix(cul, vec3(.055, .004, .014), inGura);
#endif
  diffuseColor.rgb = cul;`,
      )
      .replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\n  totalEmissiveRadiance += diffuseColor.rgb * .17;")
      // în gură nu lucește nimic: cerul se oglindea pe pereții ei și ieșeau gri
      .replace("#include <lights_physical_fragment>", "#include <lights_physical_fragment>\n  material.clearcoat *= 1. - inGura;\n  material.specularColor *= 1. - inGura;\n  material.specularF90 *= 1. - inGura;");
  };
  return { m, U };
};

// ochiul: alb, iris prună cu lumină jos, pupilă mare, două luminițe fixe; „uPriv” rotește privirea (spre −y = în față)
const materialOchi = () => {
  const U = { uPriv: { value: new THREE.Vector3(0, -1, 0) }, uIris: { value: 1 } };
  const m = new THREE.MeshPhysicalMaterial({ color: "#FFFFFF", roughness: 0.45, specularIntensity: 0.5 });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vB;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvB = position;");
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vB;\nuniform vec3 uPriv;\nuniform float uIris;\nfloat unghi(vec3 a, vec3 b) { return acos(clamp(dot(a, normalize(b)), -1., 1.)); }")
      .replace(
        "#include <color_fragment>",
        `#include <color_fragment>
  vec3 nn = normalize(vB);
  float an = unghi(nn, uPriv), gr = clamp((.45 - nn.z) / 1.07, 0., 1.);
  vec3 iris = mix(vec3(.060, .008, .030), vec3(.80, .16, .22), gr);
  iris = mix(iris, vec3(.022, .003, .012), smoothstep(.65 * uIris, .75 * uIris, an));
  iris = mix(vec3(.004, .001, .003), iris, smoothstep(.435 * uIris, .505 * uIris, an));
  diffuseColor.rgb = mix(iris, vec3(.93, .94, .97), smoothstep(.782 * uIris, .818 * uIris, an));
  float lum = max(1. - smoothstep(.215, .255, unghi(nn, vec3(-.40, -1., .50))), 1. - smoothstep(.087, .123, unghi(nn, vec3(.36, -1., -.36))));`,
      )
      .replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\n  totalEmissiveRadiance += vec3(1.25) * lum;");
  };
  return { m, U };
};

export type BlupPose = {
  t: number; // secunde, pentru clipit și respirat
  face?: Face3D;
  fata?: Fata; // în loc de „face”: o față amestecată (trecerea lină de la o față la alta)
  look?: [number, number];
  hop?: number; // 0..1, faza unui salt (0 = pe pământ)
  wave?: number; // 0..1, cât de tare face cu mâna
  talk?: number | null; // 0..1, amplitudinea vocii (gura); lipsă = fața de mai sus
  cheer?: number; // 0..1, ambele mâini sus
  brate?: [Brat, Brat]; // în loc de „wave” și „cheer”
  salt?: number; // cât de sus sare la „hop” (1 = cât la mers)
  turtit?: number; // înălțimea lui (1 = normal; sub 1 = se strânge înainte să sară)
  color?: "roz" | "galben"; // galben = „cel mic”
};

export const BlupMesh: React.FC<BlupPose> = ({ t, face = "happy", fata, look = [0.12, 0.04], hop = 0, wave = 0, talk = null, cheer = 0, brate, salt = 1, turtit = 1, color = "roz" }) => {
  const M = useMemo(() => {
    const cul = color === "galben" ? GALBEN : ROZ;
    return {
      corp: jeleu(cul, true),
      pleoape: jeleu(cul, false),
      ochi: materialOchi(),
      dinti: new THREE.MeshPhysicalMaterial({ color: new THREE.Color(0.95, 0.93, 0.9), roughness: 0.4 }),
      limba: new THREE.MeshPhysicalMaterial({ color: new THREE.Color(0.93, 0.11, 0.2), roughness: 0.5 }),
      spranceana: new THREE.MeshPhysicalMaterial({ color: new THREE.Color(0.085, 0.006, 0.022), roughness: 0.7, specularIntensity: 0.3, side: THREE.DoubleSide }),
      loc: [ochi(-1), ochi(1)],
    };
  }, [color]);
  const F = fata ?? FETE[face];
  const vorbeste = talk != null;
  const G: Gura = vorbeste ? { open: Math.max(0.05, 0.1 + 0.72 * talk), width: 1 - 0.2 * talk, smile: Math.max(0.6, F.smile), round: 0 } : { open: F.open, width: F.width, smile: F.smile, round: F.round };
  // brațele: la salut dreapta flutură sus, la bucurie sunt amândouă sus
  const B: [Brat, Brat] = brate ?? ([-1, 1].map((s) => {
    const w = s > 0 ? wave : 0;
    return { lift: 0.24 + 0.03 * Math.sin(t * 2.4 + s) + w * (0.72 + 0.14 * Math.sin(t * 12)) + cheer * (0.7 + 0.08 * Math.sin(t * 14 + s)), fwd: 0 };
  }) as [Brat, Brat]);
  // respiră și se turtește la aterizare: volumul rămâne același
  const air = Math.sin(clamp(hop, 0, 1) * Math.PI);
  const land = hop > 0.85 ? Math.sin(((hop - 0.85) / 0.15) * Math.PI) : 0;
  const sy = (1 + 0.018 * Math.sin(t * 2.4)) * (1 + 0.1 * air - 0.15 * land) * turtit;
  const sxz = 1 / Math.sqrt(sy);
  const clip = (() => {
    const c = (t + 0.7) % 3.4;
    return c > 3.2 ? Math.sin(((c - 3.2) / 0.2) * Math.PI) : 0;
  })();
  const [sus, jos] = margini(F.lid + (1 - F.lid) * clip, F.happy);
  const inchis = clamp(1 - (sus - jos - 6) / 26, 0, 1);

  const corp = useGeometrie(() => {
    const m = trup(G, B);
    return geometrie(m, m.ins);
  }, [G.open, G.width, G.smile, G.round, B[0].lift, B[0].fwd, B[1].lift, B[1].fwd]);
  const gD = useGeometrie(() => { const m = dinti(G); return m && geometrie(m); }, [G.open, G.width, G.smile, G.round]);
  const gL = useGeometrie(() => { const m = limba(G); return m && geometrie(m); }, [G.open, G.width, G.smile, G.round]);
  const pS = useGeometrie(() => neteda(pleoapa(sus, true)), [sus]);
  const pJ = useGeometrie(() => neteda(pleoapa(jos, false)), [jos]);
  const gG = useGeometrie(() => (inchis > 0.01 ? neteda(gene(sus < jos ? (sus + jos) / 2 : sus - 2, inchis)) : null), [sus, jos, inchis]);
  const s0 = useGeometrie(() => neteda(spranceana(-1, F.brow, F.tilt)), [F.brow, F.tilt]);
  const s1 = useGeometrie(() => neteda(spranceana(1, F.brow, F.tilt)), [F.brow, F.tilt]);
  M.corp.U.uG.value.set(G.open, G.width, G.smile, G.round);
  M.ochi.U.uPriv.value.set(look[0] * 0.62, -1, look[1] * 0.62).normalize();
  M.ochi.U.uIris.value = F.iris;
  return (
    <group position={[0, 0.9 * salt * air * air, 0]} scale={MARIME}>
      <group scale={[sxz, sy, sxz]}>
        {/* de aici în jos, coordonatele din Blender: −y spre privitor, z în sus */}
        <group rotation={[-Math.PI / 2, 0, 0]}>
          {corp ? <mesh geometry={corp} material={M.corp.m} castShadow receiveShadow /> : null}
          {gD ? <mesh geometry={gD} material={M.dinti} /> : null}
          {gL ? <mesh geometry={gL} material={M.limba} /> : null}
          {M.loc.map(({ c, rz, rx }, i) => (
            <group key={i} position={c} rotation={[rx, 0, rz, "ZXY"]} scale={OCHI.r}>
              <mesh material={M.ochi.m}>
                <sphereGeometry args={[1, 48, 32]} />
              </mesh>
              {pS ? <mesh geometry={pS} material={M.pleoape.m} /> : null}
              {pJ ? <mesh geometry={pJ} material={M.pleoape.m} /> : null}
              {gG ? <mesh geometry={gG} material={M.spranceana} /> : null}
            </group>
          ))}
          {s0 ? <mesh geometry={s0} material={M.spranceana} /> : null}
          {s1 ? <mesh geometry={s1} material={M.spranceana} /> : null}
        </group>
      </group>
    </group>
  );
};

// umbra moale de contact de sub personaj (ca la randările de studio): un disc cu gradient, pus pe pământ
let _shadowTex: THREE.Texture | null = null;
const shadowTex = () => {
  if (_shadowTex) return _shadowTex;
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const g = c.getContext("2d")!;
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, "rgba(40,20,30,0.55)");
  gr.addColorStop(0.5, "rgba(40,20,30,0.25)");
  gr.addColorStop(1, "rgba(40,20,30,0)");
  g.fillStyle = gr;
  g.fillRect(0, 0, 128, 128);
  _shadowTex = new THREE.CanvasTexture(c);
  return _shadowTex;
};

export const ContactShadow: React.FC<{ x?: number; z?: number; r?: number; k?: number }> = ({ x = 0, z = 0, r = 1.25, k = 1 }) => (
  <mesh position={[x, 0.004, z]} rotation={[-Math.PI / 2, 0, 0]} scale={[r * (1 + 0.4 * (1 - k)), r * (1 + 0.4 * (1 - k)), 1]} renderOrder={1}>
    <planeGeometry args={[2, 2]} />
    <meshBasicMaterial map={shadowTex()} transparent opacity={k} depthWrite={false} />
  </mesh>
);
