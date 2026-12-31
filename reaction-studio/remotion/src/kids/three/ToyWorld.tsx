import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";

// Lumea de jucărie a lui Blup, în 3D: cer cald de după-amiază, dealuri moi care se pierd în ceață, o cărare,
// copaci-jucărie, tufișuri lucioase, un gard, flori și smocuri de iarbă. Totul din forme simple, generat în cod.

export const rnd = (seed: number) => {
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return () => (s = (s * 16807) % 2147483647) / 2147483647;
};

export const HORIZON_COLOR = "#EDCFAE";

// cerul: gradient vertical (albastru moale sus, crem cald la orizont) și strălucirea soarelui; e fundalul scenei
export type Cer = { sus: string; mijloc: string; jos: string; zare: string; alb?: boolean };
const CALD: Cer = { sus: "#4F9BD6", mijloc: "#8FC3E6", jos: "#EAD5BE", zare: HORIZON_COLOR };
export const Sky: React.FC<{ sun?: [number, number]; cer?: Cer }> = ({ sun = [0.18, 0.2], cer = CALD }) => {
  const { scene } = useThree();
  useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 270;
    c.height = 480;
    const g = c.getContext("2d")!;
    const lin = g.createLinearGradient(0, 0, 0, 480);
    lin.addColorStop(0, cer.sus);
    lin.addColorStop(0.4, cer.mijloc);
    lin.addColorStop(0.62, cer.jos);
    lin.addColorStop(1, cer.zare);
    g.fillStyle = lin;
    g.fillRect(0, 0, 270, 480);
    // „alb” = ziua: raza portocalie peste cerul albastru îl făcea cenușiu pe jumătate din imagine
    const [r0, miez, halo, stins] = cer.alb ? [150, "255,255,250,1", "255,253,238,0.6", "235,247,255,0"] : [260, "255,246,222,0.95", "255,228,180,0.55", "255,210,160,0"];
    const rad = g.createRadialGradient(270 * sun[0], 480 * sun[1], 0, 270 * sun[0], 480 * sun[1], r0);
    rad.addColorStop(0, `rgba(${miez})`);
    rad.addColorStop(0.12, `rgba(${halo})`);
    rad.addColorStop(1, `rgba(${stins})`);
    g.fillStyle = rad;
    g.fillRect(0, 0, 270, 480);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    scene.background = tex;
  }, [scene, sun, cer]);
  return null;
};

// pământul: un câmp cu pete moi de verde (culori pe vârfuri, din sinusuri: fără tipar care se repetă)
// lumina „de studio” pentru reflexii: o cupolă cu cer cald și trei surse rotunde și moi (soarele cald din stânga-față,
// cerul de sus, o lumină roz din spate). RoomEnvironment avea panouri dreptunghiulare, care se vedeau pe corpul lucios al
// lui Blup ca niște ferestre; cu surse rotunde, luciul arată ca pe o jucărie de vinil.
export const SoftEnv: React.FC<{ intensity?: number }> = ({ intensity = 0.55 }) => {
  const { gl, scene } = useThree();
  useMemo(() => {
    const env = new THREE.Scene();
    const R = 50;
    const geo = new THREE.SphereGeometry(R, 64, 32);
    const pos = geo.attributes.position;
    const col = new Float32Array(pos.count * 3);
    const top = new THREE.Color("#A9CBEB");
    const mid = new THREE.Color("#FFF0DE");
    const bot = new THREE.Color("#6E9E57");
    const c = new THREE.Color();
    for (let i = 0; i < pos.count; i++) {
      const y = pos.getY(i) / R;
      if (y > 0) c.copy(mid).lerp(top, Math.pow(y, 0.6));
      else c.copy(mid).lerp(bot, Math.min(1, -y * 3));
      col[i * 3] = c.r;
      col[i * 3 + 1] = c.g;
      col[i * 3 + 2] = c.b;
    }
    geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
    env.add(new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
    const lamp = (p: [number, number, number], r: number, color: string, k: number) => {
      const m = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k) }));
      m.position.set(...p);
      env.add(m);
    };
    lamp([-22, 20, 24], 7.5, "#FFE4C4", 5);
    lamp([10, 40, 6], 10, "#E2EEFF", 1.6);
    lamp([24, 10, -26], 6, "#FFC6D9", 2.6);
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(env, 0.03).texture;
    scene.environmentIntensity = intensity;
    pm.dispose();
  }, [gl, scene, intensity]);
  return null;
};

// ciupercuțe de jucărie (pălărie roșie cu buline albe)
export const Mushroom: React.FC<{ x: number; z: number; s: number; r?: number; c?: string }> = ({ x, z, s, r = 0, c = "#E5484D" }) => (
  <group position={[x, 0, z]} scale={s} rotation={[0, r, 0.08 * Math.sin(r * 3)]}>
    <mesh position={[0, 0.09, 0]} castShadow>
      <cylinderGeometry args={[0.045, 0.06, 0.18, 16]} />
      <meshPhysicalMaterial color="#FFF3E2" roughness={0.5} clearcoat={0.3} />
    </mesh>
    <mesh position={[0, 0.17, 0]} scale={[1, 0.72, 1]} castShadow>
      <sphereGeometry args={[0.13, 28, 16, 0, Math.PI * 2, 0, Math.PI / 2]} />
      <meshPhysicalMaterial color={c} roughness={0.35} clearcoat={0.6} clearcoatRoughness={0.25} side={THREE.DoubleSide} />
    </mesh>
    {[[0, 1.2], [0.9, 0.62], [2.1, 0.72], [3.3, 0.6], [4.5, 0.7], [5.6, 0.55]].map(([a, el], i) => {
      const ph = el;
      return (
        <mesh key={i} position={[0.13 * Math.sin(ph) * Math.cos(a), 0.17 + 0.13 * 0.72 * Math.cos(ph), 0.13 * Math.sin(ph) * Math.sin(a)]} scale={[1, 0.5, 1]}>
          <sphereGeometry args={[0.024, 10, 8]} />
          <meshStandardMaterial color="#FFFFFF" roughness={0.5} />
        </mesh>
      );
    })}
  </group>
);

// fluturi: două aripi care bat, pe un drum lin (o buclă care se reia exact după `period` secunde)
export const Butterfly: React.FC<{ x: number; y: number; z: number; t: number; seed: number; c: string; period?: number }> = ({ x, y, z, t, seed, c, period = 12 }) => {
  const w = (2 * Math.PI) / period;
  const px = x + 0.9 * Math.sin(w * t + seed) + 0.25 * Math.sin(3 * w * t + seed * 2);
  const py = y + 0.25 * Math.sin(2 * w * t + seed * 1.7) + 0.06 * Math.sin(t * 9 + seed);
  const pz = z + 0.5 * Math.cos(w * t + seed);
  const dx = 0.9 * w * Math.cos(w * t + seed) + 0.75 * w * Math.cos(3 * w * t + seed * 2);
  const dz = -0.5 * w * Math.sin(w * t + seed);
  const yaw = Math.atan2(dx, dz);
  const flap = 0.15 + 1.0 * Math.abs(Math.sin(t * 11 + seed));
  return (
    <group position={[px, py, pz]} rotation={[0, yaw, 0]} scale={0.55}>
      {[-1, 1].map((sd) => (
        <group key={sd} rotation={[0, 0, sd * flap]}>
          <mesh position={[sd * 0.11, 0.02, 0.02]} rotation={[-Math.PI / 2, 0, 0]} scale={[1, 1.25, 1]}>
            <circleGeometry args={[0.1, 20]} />
            <meshStandardMaterial color={c} roughness={0.6} side={THREE.DoubleSide} />
          </mesh>
          <mesh position={[sd * 0.085, 0.01, -0.1]} rotation={[-Math.PI / 2, 0, 0]}>
            <circleGeometry args={[0.065, 16]} />
            <meshStandardMaterial color={c} roughness={0.6} side={THREE.DoubleSide} />
          </mesh>
        </group>
      ))}
      <mesh rotation={[Math.PI / 2, 0, 0]}>
        <capsuleGeometry args={[0.018, 0.14, 4, 8]} />
        <meshStandardMaterial color="#4A3550" roughness={0.6} />
      </mesh>
    </group>
  );
};

export const Ground: React.FC = () => {
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(140, 140, 180, 180);
    g.rotateX(-Math.PI / 2);
    const pos = g.attributes.position;
    const col = new Float32Array(pos.count * 3);
    const a = new THREE.Color("#4F9E3A");
    const b = new THREE.Color("#69B44C");
    const d = new THREE.Color("#3F8A31");
    const c = new THREE.Color();
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const z = pos.getZ(i);
      const n = 0.5 + 0.25 * Math.sin(x * 0.31 + z * 0.17) + 0.15 * Math.sin(x * 0.83 - z * 0.61 + 1.3) + 0.1 * Math.sin(x * 1.7 + z * 1.9);
      c.copy(a).lerp(n > 0.5 ? b : d, Math.abs(n - 0.5) * 1.4);
      col[i * 3] = c.r;
      col[i * 3 + 1] = c.g;
      col[i * 3 + 2] = c.b;
    }
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    return g;
  }, []);
  return (
    <mesh geometry={geo} receiveShadow>
      <meshStandardMaterial vertexColors roughness={0.95} />
    </mesh>
  );
};

// cărarea: o panglică pe pământ, de-a lungul unei curbe, cu marginile puțin mai închise
export const PATH_PTS: [number, number][] = [
  [1.6, 9], [0.4, 3.5], [0, 0], [-0.9, -4], [0.5, -9], [2.6, -15], [3.2, -24],
];
const Path: React.FC = () => {
  const geo = useMemo(() => {
    const curve = new THREE.CatmullRomCurve3(PATH_PTS.map(([x, z]) => new THREE.Vector3(x, 0, z)));
    const N = 200;
    const pos: number[] = [];
    const col: number[] = [];
    const idx: number[] = [];
    const mid = new THREE.Color("#E2BC80");
    const edge = new THREE.Color("#C4955A");
    const W = 1.55;
    for (let i = 0; i <= N; i++) {
      const u = i / N;
      const p = curve.getPointAt(u);
      const tg = curve.getTangentAt(u);
      const nx = -tg.z;
      const nz = tg.x;
      const w = W * (1 + 0.08 * Math.sin(u * 37));
      for (let k = 0; k <= 4; k++) {
        const s = k / 4 - 0.5;
        pos.push(p.x + nx * s * w, 0.008, p.z + nz * s * w);
        const e = Math.abs(s) * 2;
        const c = mid.clone().lerp(edge, e * e);
        col.push(c.r, c.g, c.b);
      }
    }
    for (let i = 0; i < N; i++)
      for (let k = 0; k < 4; k++) {
        const a = i * 5 + k;
        idx.push(a, a + 1, a + 5, a + 1, a + 6, a + 5);
      }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  }, []);
  return (
    <mesh geometry={geo} receiveShadow>
      <meshStandardMaterial vertexColors roughness={0.9} />
    </mesh>
  );
};

// copacii: verzi, unii înfloriți (roz) și câțiva verde-gălbui, ca lumea să nu fie un singur verde
const CANOPY: [string, string, string][] = [
  ["#4FA94A", "#6CC25E", "#61B957"],
  ["#F4A7BE", "#FBC4D3", "#F7B5C8"],
  ["#5AB552", "#7ACB63", "#6CC25E"],
  ["#9CCB4E", "#B6DA66", "#A8D35A"],
  ["#4FA94A", "#6CC25E", "#61B957"],
];
export const Tree: React.FC<{ x: number; z: number; s: number; t: number; i: number }> = ({ x, z, s, t, i }) => {
  const [c0, c1, c2] = CANOPY[i % CANOPY.length];
  return (
  <group position={[x, 0, z]} scale={s} rotation={[0, i, 0.025 * Math.sin(t * 1.1 + i)]}>
    <mesh position={[0, 0.55, 0]} castShadow>
      <cylinderGeometry args={[0.1, 0.15, 1.1, 14]} />
      <meshStandardMaterial color="#A0714A" roughness={0.75} />
    </mesh>
    <mesh position={[0, 1.45, 0]} castShadow receiveShadow>
      <sphereGeometry args={[0.72, 36, 26]} />
      <meshPhysicalMaterial color={c0} roughness={0.55} clearcoat={0.35} clearcoatRoughness={0.4} />
    </mesh>
    <mesh position={[0.32, 1.85, 0.18]} castShadow>
      <sphereGeometry args={[0.46, 30, 22]} />
      <meshPhysicalMaterial color={c1} roughness={0.55} clearcoat={0.35} clearcoatRoughness={0.4} />
    </mesh>
    <mesh position={[-0.36, 1.7, 0.1]} castShadow>
      <sphereGeometry args={[0.4, 28, 20]} />
      <meshPhysicalMaterial color={c2} roughness={0.55} clearcoat={0.35} clearcoatRoughness={0.4} />
    </mesh>
  </group>
  );
};

// bilele de sus ale tufișului: ele îi fac creasta, peste care scoate capul cine se ascunde (CineFace3D.creasta)
export const CREASTA: [number, number, number, number, string][] = [[0, 0.86, 0, 0.58, "#3F9C47"], [-0.32, 0.92, 0.12, 0.4, "#48A64F"], [0.34, 0.9, 0.08, 0.42, "#44A24C"]];
// tufișul lucios (din bile), cu flori mici; în el se ascund prietenii
// „puls” = cât se umflă ca un jeleu, când se mișcă ceva în el
export const Bush: React.FC<{ x: number; z: number; s?: number; seed?: number; shake?: number; puls?: number; t?: number }> = ({ x, z, s = 1, seed = 3, shake = 0, puls = 0, t = 0 }) => {
  const parts = useMemo(() => {
    const R = rnd(seed * 977 + 13);
    const balls: [number, number, number, number, string][] = [];
    const ring = 7;
    for (let i = 0; i < ring; i++) {
      const a = (i / ring) * Math.PI * 2 + R() * 0.4;
      balls.push([Math.cos(a) * 0.62, 0.42 + R() * 0.12, Math.sin(a) * 0.45, 0.46 + R() * 0.1, i % 2 ? "#2F8A3C" : "#378F42"]);
    }
    balls.push(...CREASTA);
    const fl: [number, number, number, string][] = [];
    for (let i = 0; i < 22; i++) {
      const b = balls[Math.floor(R() * balls.length)];
      const a = R() * Math.PI * 2;
      const e = R() * 0.9;
      const dx = Math.cos(a) * Math.cos(e) * b[3];
      const dy = Math.sin(e) * b[3];
      const dz = Math.abs(Math.sin(a)) * Math.cos(e) * b[3];
      fl.push([b[0] + dx, b[1] + dy, b[2] + dz, ["#FFFFFF", "#FFD23F", "#A98BFF"][i % 3]]); // fără roz: chiar în spatele capului lui Blup, o floare roz părea un cucui (GRESELI 2.122)
    }
    return { balls, fl };
  }, [seed]);
  const sh = shake * Math.sin(t * 38);
  return (
    <group position={[x, 0, z]} scale={[s * (1 - 0.035 * puls), s * (1 + 0.07 * puls), s * (1 - 0.035 * puls)]} rotation={[0, 0, 0.05 * sh]}>
      {parts.balls.map(([bx, by, bz, r, c], i) => (
        <mesh key={i} position={[bx, by, bz]} castShadow receiveShadow>
          <sphereGeometry args={[r, 32, 24]} />
          <meshPhysicalMaterial color={c} roughness={0.42} clearcoat={0.6} clearcoatRoughness={0.25} />
        </mesh>
      ))}
      {parts.fl.map(([fx, fy, fz, c], i) => (
        <mesh key={i} position={[fx, fy, fz]}>
          <sphereGeometry args={[0.07, 12, 10]} />
          <meshStandardMaterial color={c} roughness={0.5} />
        </mesh>
      ))}
    </group>
  );
};

export const Fence: React.FC<{ x0: number; x1: number; z: number }> = ({ x0, x1, z }) => {
  const n = Math.round((x1 - x0) / 0.9);
  return (
    <group>
      {Array.from({ length: n + 1 }, (_, i) => (
        <mesh key={i} position={[x0 + (i * (x1 - x0)) / n, 0.42, z]} castShadow>
          <capsuleGeometry args={[0.06, 0.72, 6, 12]} />
          <meshStandardMaterial color="#F1DDBD" roughness={0.6} />
        </mesh>
      ))}
      {[0.32, 0.62].map((y) => (
        <mesh key={y} position={[(x0 + x1) / 2, y, z + 0.03]} castShadow>
          <boxGeometry args={[x1 - x0, 0.07, 0.05]} />
          <meshStandardMaterial color="#E8CFA6" roughness={0.6} />
        </mesh>
      ))}
    </group>
  );
};

export const Daisy: React.FC<{ x: number; z: number; c: string; s: number }> = ({ x, z, c, s }) => (
  <group position={[x, 0, z]} scale={s}>
    <mesh position={[0, 0.13, 0]}>
      <cylinderGeometry args={[0.012, 0.014, 0.26, 6]} />
      <meshStandardMaterial color="#3F8F3A" roughness={0.8} />
    </mesh>
    <group position={[0, 0.27, 0]} rotation={[0.5, 0, 0]}>
      {Array.from({ length: 6 }, (_, i) => {
        const a = (i / 6) * Math.PI * 2;
        return (
          <mesh key={i} position={[Math.cos(a) * 0.055, Math.sin(a) * 0.055, 0]} scale={[1, 1, 0.35]}>
            <sphereGeometry args={[0.042, 10, 8]} />
            <meshStandardMaterial color={c} roughness={0.5} />
          </mesh>
        );
      })}
      <mesh position={[0, 0, 0.01]} scale={[1, 1, 0.6]}>
        <sphereGeometry args={[0.035, 12, 10]} />
        <meshStandardMaterial color="#FFC531" roughness={0.45} />
      </mesh>
    </group>
  </group>
);

export const Tuft: React.FC<{ x: number; z: number; s: number; r: number }> = ({ x, z, s, r }) => (
  <group position={[x, 0, z]} scale={s} rotation={[0, r, 0]}>
    {[-0.05, 0, 0.05].map((dx, i) => (
      <mesh key={i} position={[dx, 0.1, 0]} rotation={[0, 0, -dx * 4]}>
        <coneGeometry args={[0.03, 0.22, 6]} />
        <meshStandardMaterial color={i === 1 ? "#4E9F3F" : "#5BAE48"} roughness={0.8} />
      </mesh>
    ))}
  </group>
);

export const Cloud: React.FC<{ x: number; y: number; z: number; s: number }> = ({ x, y, z, s }) => (
  <group position={[x, y, z]} scale={s}>
    {[
      [0, 0, 0, 1],
      [1.1, -0.15, 0.1, 0.78],
      [-1.05, -0.2, 0.05, 0.72],
      [0.45, 0.45, -0.1, 0.7],
      [-0.4, 0.35, 0, 0.62],
    ].map(([cx, cy, cz, r], i) => (
      <mesh key={i} position={[cx, cy, cz]}>
        <sphereGeometry args={[r, 24, 18]} />
        <meshStandardMaterial color="#FFFFFF" emissive="#FFF1E2" emissiveIntensity={0.35} roughness={0.9} fog={false} />
      </mesh>
    ))}
  </group>
);

// distanța de la cărare (în planul XZ), ca florile și iarba să nu crească pe ea
const pathCurve = new THREE.CatmullRomCurve3(PATH_PTS.map(([x, z]) => new THREE.Vector3(x, 0, z)));
const pathSamples = pathCurve.getSpacedPoints(300);
const distToPath = (x: number, z: number) => {
  let m = 1e9;
  for (const p of pathSamples) m = Math.min(m, (p.x - x) ** 2 + (p.z - z) ** 2);
  return Math.sqrt(m);
};

export const ToyWorld: React.FC<{ t: number; bushes?: { x: number; z: number; s?: number; shake?: number }[] }> = ({ t, bushes = [] }) => {
  const scatter = useMemo(() => {
    const R = rnd(4242);
    const flowers: [number, number, string, number][] = [];
    const tufts: [number, number, number, number][] = [];
    const inView = (x: number, z: number) => Math.abs(x) < 0.6 + 0.22 * (9 - z);
    for (let i = 0; i < 1200 && flowers.length < 110; i++) {
      const x = (R() - 0.5) * 14;
      const z = 4.5 - R() * 22;
      if (!inView(x, z) || distToPath(x, z) < 1.0 || Math.hypot(x, z) < 1.4) continue;
      flowers.push([x, z, ["#FFFFFF", "#FFFFFF", "#FFD6E6", "#FFE58A", "#D9CCFF"][i % 5], 0.8 + R() * 0.6]);
    }
    for (let i = 0; i < 2000 && tufts.length < 200; i++) {
      const x = (R() - 0.5) * 16;
      const z = 4.8 - R() * 24;
      if (!inView(x, z) || distToPath(x, z) < 0.9 || Math.hypot(x, z) < 1.3) continue;
      tufts.push([x, z, 0.8 + R() * 0.9, R() * 6]);
    }
    return { flowers, tufts };
  }, []);
  return (
    <group>
      <Ground />
      <Path />
      {/* dealurile din spate, șterse de ceață */}
      {(
        [
          [-9, -26, 10, "#6DB14C"], [7, -30, 12, "#62A645"], [-1, -38, 15, "#78B957"], [-20, -34, 13, "#69AD4A"], [19, -24, 9, "#6EB24D"], [30, -40, 16, "#74B653"],
        ] as [number, number, number, string][]
      ).map(([x, z, r, c], i) => (
        <mesh key={i} position={[x, -r * 0.62, z]} receiveShadow>
          <sphereGeometry args={[r, 64, 40]} />
          <meshStandardMaterial color={c} roughness={0.9} />
        </mesh>
      ))}
      {(
        [
          [-2.6, -5.5, 1.25], [3.1, -7, 1.45], [-4.6, -11, 1.7], [5.2, -13, 1.9], [0.9, -16, 1.6], [-2.2, -20, 1.8], [6.5, -5, 1.3], [-6.2, -4, 1.35], [3.2, -24, 2.1],
        ] as [number, number, number][]
      ).map(([x, z, s], i) => (
        <Tree key={i} x={x} z={z} s={s} t={t} i={i} />
      ))}
      <Fence x0={-7} x1={-1.6} z={-4.6} />
      <Fence x0={1.9} x1={7.5} z={-4.6} />
      {bushes.map((b, i) => (
        <Bush key={i} x={b.x} z={b.z} s={b.s} seed={i + 3} shake={b.shake} t={t} />
      ))}
      <Bush x={-2.3} z={-2.4} s={0.8} seed={11} />
      <Bush x={3.4} z={-3.6} s={0.9} seed={12} />
      {scatter.flowers.map(([x, z, c, s], i) => (
        <Daisy key={i} x={x} z={z} c={c} s={s} />
      ))}
      {scatter.tufts.map(([x, z, s, r], i) => (
        <Tuft key={i} x={x} z={z} s={s} r={r} />
      ))}
      {/* prim-planul: flori și iarbă chiar lângă cameră (se estompează, dau adâncime) */}
      {(
        [
          [-0.95, 3.7, "#FFFFFF", 2.4], [-0.7, 4.15, "#FFD6E6", 2.0], [1.35, 3.6, "#FFFFFF", 2.2], [1.05, 4.2, "#FFE58A", 2.5], [-1.3, 3.0, "#D9CCFF", 1.8], [1.6, 2.9, "#FFD6E6", 1.7],
        ] as [number, number, string, number][]
      ).map(([x, z, c, s], i) => (
        <Daisy key={`fg${i}`} x={x} z={z} c={c} s={s} />
      ))}
      {(
        [
          [-1.1, 3.85, 3.0, 0.3], [1.5, 3.8, 3.2, 1.1], [-0.55, 4.35, 2.4, 2.2], [0.85, 4.4, 2.6, 0.8], [-1.45, 3.3, 2.6, 1.7], [1.8, 3.2, 2.4, 2.6],
        ] as [number, number, number, number][]
      ).map(([x, z, s, r], i) => (
        <Tuft key={`fgt${i}`} x={x} z={z} s={s} r={r} />
      ))}
      <Cloud x={-7} y={13} z={-44} s={2.2} />
      <Cloud x={9} y={16} z={-52} s={2.8} />
      <Cloud x={1} y={19} z={-60} s={2} />
    </group>
  );
};
