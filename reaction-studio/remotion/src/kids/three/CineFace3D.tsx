import { ThreeCanvas } from "@remotion/three";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { SpeechTrack } from "../../character/types";
import { ANIMALS_3D } from "./Animals3D";
import { BlupMesh, ContactShadow, Face3D } from "./BlupMesh";
import { Post } from "./Post";
import { Bush } from "./ToyWorld";
import { BUSH_S, BUSH_TOP, BUSH_Z, HEAD_TOP, Meadow, Rig, makeScatter } from "./WordsShow3D";

// „Cine face MUUU?”: episodul pe care robotul îl face singur, montat ca filmele din Blender. Momentele vin gata socotite din
// studio/kids_cine_face.py, pe bătăile muzicii (120 pe minut, 15 cadre): glasul se aude din primul cadru, iar primul răspuns
// vine la secunda 2. Trei animale, apoi o păcăleală: din ultimul tufiș se aude iar primul animal, dar el e deja lângă Blup;
// sare afară „cel mic”. La final intră toți înapoi în tufiș, iar ultimul cadru e cel de dinaintea primului.
// Aici e doar imaginea, fără text și fără sunet: scrisul, ceasul și muzica se pun în Python, ca la filme.

export type CineRound = {
  slug: string; // „mic” = păcăleala
  s: number; // începe runda (Blup pornește spre tufiș; prima rundă începe la 0, deja acolo)
  snd: number; // glasul din tufiș
  rv: number; // răspunsul: sare afară
  name: number; // Blup îi spune numele
  again: number; // își face glasul încă o dată, la vedere
  ex: number; // pleacă mai departe
  sound: SpeechTrack;
  again_t?: SpeechTrack;
};
export type CineProps = { rounds: CineRound[]; end: number; total: number; beat: number; blup: { at: number; t: SpeechTrack }[] };

const PAS = 6.4; // de la un tufiș la altul
const BDX = 1.2;
const BLUP_DX = -1.12; // Blup față de tufiș
const BLUP_Z = 1.0;
const BLUP_S = 0.82;
const ANIMAL_S = 0.9;
const MIC_S = 0.5;
export const SHOW: [number, number] = [0.42, 0.45]; // unde aterizează cine sare afară (x față de tufiș, z)
// Cine se ascunde își arată peste tufiș doar creștetul (urechi, moț, creastă) și jumătatea de sus a ochilor. Cu aceeași bucată la vedere
// pentru toți, rața, găina și purcelușul își arătau și ciocul sau râtul: răspunsul se vedea înaintea întrebării (GRESELI 2.115). Aici e
// înălțimea ochilor fiecărei figurine din Animals3D.tsx, verificată de kids_check.
export const OCHI: Record<string, number> = { dog: 1.26, chicken: 1.29, pig: 1.19, cow: 1.32, cat: 1.16, duck: 1.23, horse: 1.47, lion: 1.28, elephant: 1.36 };
const PESTE_OCHI = 0.08; // marginea tufișului trece puțin peste mijlocul ochilor
const IN_SPATE: Record<string, number> = { horse: 0.32, elephant: 0.5 }; // botul și trompa ieșeau prin tufiș: ei stau mai în spatele lui
const WALK = 37.5; // cadre de mers: cinci țopăieli, fiecare atinge pământul pe o optime din muzică
const HOPS = 5;
const JUMP = 10;
const SPERIAT = 0.95; // la răspuns, Blup tresare și sare înapoi atât: în prim-plan rămâne doar cine a sărit din tufiș

type V3 = [number, number, number];
type Shot = { pos: V3; at: V3 };
const c01 = (v: number) => Math.max(0, Math.min(1, v));
const smooth = (u: number) => c01(u) * c01(u) * (3 - 2 * c01(u));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const lerp3 = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const outBack = (u: number) => 1 + 2.2 * Math.pow(c01(u) - 1, 3) + 1.2 * Math.pow(c01(u) - 1, 2);

// Nimic din pajiște nu crește în fâșia prin care trec eroii: o margaretă ieșea prin burta lui Blup chiar în primul cadru (GRESELI
// 2.113). Ce cădea acolo se mută puțin mai în față, spre cameră; ce era în spate, la marginea cărării, dispare. Verificat de
// scripts/pajiste.mjs, din kids_check.
export const FASIE: [number, number] = [-0.66, BLUP_Z + 1.07 * BLUP_S * 1.1]; // de la spatele animalelor la burta lui Blup, cu tremurat cu tot
export const RAZE = { flowers: (q: number[]) => 0.1 * q[3] + 0.05, tufts: (q: number[]) => 0.08 * q[2] + 0.03, shrooms: (q: number[]) => 0.14 * q[2] };
export const pajiste = (n: number) => {
  const S = makeScatter(n * PAS, Array.from({ length: n }, (_, k) => k * PAS + BDX));
  const muta = <Q extends unknown[]>(v: Q[], raza: (q: number[]) => number): Q[] =>
    v.flatMap((q) => {
      const [x, z] = q as unknown as [number, number];
      const m = raza(q as unknown as number[]);
      if (z + m <= FASIE[0] || z - m >= FASIE[1]) return [q];
      return z < 0 ? [] : [[x, FASIE[1] + m + 0.4 * z, ...q.slice(2)] as unknown as Q];
    });
  return { ...S, flowers: muta(S.flowers, RAZE.flowers), tufts: muta(S.tufts, RAZE.tufts), shrooms: muta(S.shrooms, RAZE.shrooms) };
};

// frunzele care zboară din tufiș când sare cineva afară; cele care vin spre cameră se duc pe lângă el, ca să nu-i treacă peste ochi
// (GRESELI 2.114, verificat de scripts/pajiste.mjs). Locul e față de tufiș.
export const FRUNZE = 18;
export const frunza = (i: number, f: number, seed: number) => {
  const r = (k: number) => ((Math.sin((i + 1) * 12.9898 * k + seed * 78.233) * 43758.5453) % 1 + 1) % 1;
  const T = f / 30;
  const a = (i / FRUNZE) * Math.PI * 2 + r(1) * 0.5;
  const v = 1.5 + 1.6 * r(2);
  const y = 1.5 + (2.6 + 1.7 * r(3)) * T - 4.6 * T * T;
  const x = Math.sin(a) > 0 ? SHOW[0] * smooth(T * 4) + Math.sign(Math.cos(a) || 1) * Math.max(0.78, Math.abs(Math.cos(a))) * Math.max(2.1, v) * T : Math.cos(a) * v * T;
  return { pos: [x, y, BUSH_Z + 0.8 + Math.sin(a) * v * T * 0.8] as V3, rot: [f * 0.25 * (r(5) - 0.5) * 2, a + f * 0.2, f * 0.3 * (r(6) - 0.5) * 2] as V3, s: 0.8 + 0.5 * r(4) };
};
const Leaves: React.FC<{ x: number; f: number; seed: number }> = ({ x, f, seed }) => {
  if (f < 0 || f > 30) return null;
  return (
    <group position={[x, 0, 0]}>
      {Array.from({ length: FRUNZE }, (_, i) => {
        const { pos, rot, s } = frunza(i, f, seed);
        return (
          <mesh key={i} position={pos} rotation={rot} scale={[0.12 * s, 0.03 * s, 0.075 * s]} castShadow>
            <sphereGeometry args={[1, 14, 10]} />
            <meshStandardMaterial color={["#4FA24A", "#6BBB52", "#3D8B3C"][i % 3]} roughness={0.6} />
          </mesh>
        );
      })}
    </group>
  );
};

export const CineFace3D: React.FC<CineProps> = ({ rounds: rs, end, total, beat, blup }) => {
  const f = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const n = rs.length;
  const L = n * PAS;
  const back = end + WALK + 14; // de aici ceasul mișcărilor mici (clipit, respirat) merge spre 0, ca bucla să nu sară
  const fv = f >= back ? f - total : f;
  const t = fv / fps;
  const out = f >= end;
  const ri = out ? n : rs.findIndex((r) => f < r.ex);
  const R = rs[Math.min(ri, n - 1)];
  const bx = (k: number) => k * PAS + BDX;
  const stop = (k: number) => bx(k) + BLUP_DX;
  const onBeat = Math.abs(Math.sin((fv / beat) * Math.PI));
  const amp = (tr: SpeechTrack | undefined, at: number) => (tr && f >= at ? tr.amp[f - at] ?? 0 : 0);

  // —— mersul: cinci țopăieli de la un tufiș la altul; înaintează doar cât e în aer ——
  const win = (k: number): [number, number] => [rs[k - 1].ex, rs[k - 1].ex + WALK];
  let wk = 0;
  let wu = -1;
  for (let k = 1; k <= n; k++) {
    const [a, b] = win(k);
    if (f >= a && f < b) {
      wk = k;
      wu = (f - a) / (b - a);
    }
  }
  const prog = (g: number, lin = false) => {
    let x = 0;
    for (let k = 1; k <= n; k++) {
      const [a, b] = win(k);
      const u = c01((g - a) / (b - a)) * HOPS;
      x += lin ? smooth(u / HOPS) : (Math.min(HOPS - 1e-6, u) === u ? Math.floor(u) + smooth(u - Math.floor(u)) : HOPS) / HOPS;
    }
    return stop(0) + PAS * x;
  };
  // tresărirea: sare înapoi când iese cineva din tufiș și își revine în primii pași spre tufișul următor
  const back0 = rs.reduce((x, r, k) => {
    const a = r.slug === "mic" ? r.rv + 40 : win(k + 1)[0]; // la păcăleală vine înapoi lângă cel mic, să râdă împreună
    return x + SPERIAT * smooth((f - r.rv) / JUMP) * (1 - smooth((f - a) / 16));
  }, 0);
  const bX = prog(f) - back0;
  const camB = prog(f, true);
  const walking = wu >= 0;
  const hopPh = (o: number) => (((wu * HOPS + o) % 1) + 1) % 1;

  // —— camera ——
  const Q = (k: number, u = 0): Shot => ({ pos: [bx(k) - 0.84 + 0.04 * u, 1.45, 8.7 - 0.7 * u], at: [bx(k) - 0.74 + 0.08 * u, 1.42 - 0.02 * u, -0.1] });
  const A = (k: number, u = 0): Shot => ({ pos: [bx(k) + SHOW[0] - 0.12, 1.25, 5.75 - 0.35 * u], at: [bx(k) + SHOW[0] - 0.02, 1.06, 0.2] });
  const M = (k: number, u = 0): Shot => ({ pos: [bx(k) + SHOW[0] - 0.1, 0.95, 4.75 - 0.3 * u], at: [bx(k) + SHOW[0] - 0.02, 0.78, 0.3] });
  const W = (k: number, u = 0): Shot => ({ pos: [bx(k) - 1.22, 1.85, 11.6 - 0.5 * u], at: [bx(k) - 1.17, 1.85, -0.1] });
  const T = (k: number, u = 0): Shot => ({ pos: [bx(k) - 0.98, 1.75, 11.9 - 0.5 * u], at: [bx(k) - 0.93, 1.75, 0.1] });
  const follow = (x: number): Shot => ({ pos: [x - 0.2, 1.85, 11.8], at: [x - 0.62, 1.8, 0.2] });
  const fuga = (x: number): Shot => ({ pos: [x + 0.25, 1.85, 12.2], at: [x + 0.02, 1.8, 0.2] }); // la final: cel mic fuge în față, Blup și primul animal după el
  const keys: { at: number; dur: number; s: (g: number) => Shot }[] = [];
  rs.forEach((r, k) => {
    const mic = r.slug === "mic";
    if (k > 0) keys.push({ at: r.s - 2, dur: 10, s: () => follow(camB) });
    keys.push({ at: k === 0 ? -999 : r.snd - 14, dur: k === 0 ? 1 : 16, s: (g) => (mic ? W : Q)(k, smooth((g - r.snd) / (r.rv - r.snd))) });
    keys.push({ at: r.rv + 2, dur: 11, s: (g) => (mic ? M : A)(k, smooth((g - r.rv) / 60)) });
    if (mic) keys.push({ at: r.rv + 46, dur: 12, s: (g) => T(k, smooth((g - r.rv - 46) / 44)) });
  });
  keys.push({ at: end - 4, dur: 9, s: () => fuga(prog(f + 2.5, true)) });
  keys.push({ at: end + WALK - 4, dur: 14, s: () => W(n, 0.3) });
  keys.push({ at: total - 44, dur: 40, s: () => Q(n, smooth((0 - rs[0].snd) / (rs[0].rv - rs[0].snd))) });
  let cam: Shot = keys[0].s(f);
  for (const k of keys.slice(1)) {
    if (f < k.at) break;
    const u = smooth((f - k.at) / k.dur);
    const s = k.s(f);
    cam = { pos: lerp3(cam.pos, s.pos, u), at: lerp3(cam.at, s.at, u) };
  }
  // o mică tresărire a camerei când aterizează cineva
  for (const r of rs) {
    const u = f - r.rv - JUMP;
    if (u >= 0 && u < 8) cam = { pos: [cam.pos[0], cam.pos[1] - 0.05 * Math.exp(-u / 2.2) * Math.cos(u * 1.6), cam.pos[2]], at: cam.at };
  }
  cam = { pos: [cam.pos[0] + 0.02 * Math.sin(t * 0.7), cam.pos[1] + 0.015 * Math.sin(t * 0.9), cam.pos[2]], at: cam.at };

  // —— cine e în urma lui Blup: cel găsit ultimul e cel mai aproape, dar la păcăleală primul animal trece în față, să se vadă ——
  const TRICK = n - 1;
  const slot = (j: number) => {
    const last = Math.min(ri, n - 1);
    const s0 = Math.max(0, last - 1 - j);
    const fin = (j - 0 + (j === 0 ? 0 : 0)) as number; // la păcăleală: primul animal pe locul 0, ceilalți după el
    const k = ri < TRICK ? 0 : ri > TRICK ? 1 : smooth((f - rs[TRICK].s) / WALK);
    return lerp(s0, fin, k);
  };
  const near = (() => {
    // cât merg, vin aproape; la întrebări rămân mai în spate, în afara cadrului (altfel li s-ar tăia fața la margine)
    if (ri >= TRICK) return 1;
    return walking ? smooth(wu * 5) * (1 - smooth((wu - 0.86) * 7)) : 0;
  })();
  // la păcăleală se vede doar primul animal; ceilalți stau mai în spate, în afara cadrului
  const rar = 0.95 + 0.6 * (ri === TRICK ? smooth((f - rs[TRICK].s - WALK + 8) / 8) : 0);
  const behind = (j: number): V3 => [bX - 1.42 - rar * slot(j) - 0.95 * (1 - near), 0, BLUP_Z - 0.35 - 0.3 * slot(j)];

  // —— la final sar toți înapoi în tufiș: întâi cel mic, apoi ceilalți, iar primul animal ultimul, cu urechile la vedere ——
  const inBush = (j: number) => end + 60 - JUMP + (j === TRICK ? 0 : j === 0 ? n - 1 : n - 1 - j) * 7.5; // ating frunzele pe muzică (INAPOI = 60 din kids_cine_face.py)

  type APose = { pos: V3; rot: number; s: V3; open: number; joy: number; look: [number, number]; face: Face3D; cheer: number };
  const who = (j: number): APose | null => {
    const r = rs[j];
    const mic = r.slug === "mic";
    const top = mic ? 1.72 * MIC_S : (HEAD_TOP[r.slug] ?? 1.7) * ANIMAL_S;
    const hideY = -top - 0.1;
    const peekY = BUSH_TOP - (mic ? top - 0.2 : ((OCHI[r.slug] ?? 1.25) + PESTE_OCHI) * ANIMAL_S);
    const b = bx(j);
    const hid: V3 = [b + 0.08, 0, BUSH_Z - 0.25 - (IN_SPATE[r.slug] ?? 0)];
    const show: V3 = [b + SHOW[0], 0, SHOW[1]];
    const P: APose = { pos: show, rot: -0.12, s: [1, 1, 1], open: 0, joy: 0, look: [0, 0], face: "happy", cheer: 0 };
    const idle = 0.05 * onBeat;
    // finalul
    if (f >= inBush(j)) {
      const v = c01((f - inBush(j)) / JUMP);
      const bn = bx(n);
      const from: V3 = mic ? [bn + SHOW[0], 0, SHOW[1]] : behind(j);
      const to: V3 = [bn + 0.08, j === 0 ? peekY : hideY, hid[2]];
      if (v >= 1 && j !== 0) return null;
      const w = v >= 1 ? 0.03 * Math.sin(fv * 0.3) : 0;
      return { ...P, pos: [lerp(from[0], to[0], smooth(v)), lerp(from[1], to[1], v * v) + 1.9 * Math.sin(v * Math.PI) + w, lerp(from[2], to[2], smooth(v))], rot: v >= 1 ? 0.1 * Math.sin(fv * 0.25) : 0.5 * (1 - v), joy: 1, look: [0, v >= 1 ? 0.1 : 0] };
    }
    if (ri < j) return null;
    if (ri === j && !out) {
      // ascuns: la glas i se văd o clipă urechile, apoi iar, pe ultimele bătăi ale ceasului
      if (f < r.rv) {
        if (f < r.snd - 6 && j > 0) return null;
        const q1 = j === 0 ? 1 : outBack((f - r.snd) / 7) * (1 - smooth((f - r.snd - 22) / 6));
        const q2 = outBack((f - (r.rv - 24)) / 8) * (f >= r.rv - 24 ? 1 : 0);
        const down = smooth((f - (r.rv - 4)) / 4); // se ghemuiește înainte să sară
        const pk = Math.max(j === 0 ? 1 : 0, f >= r.snd ? q1 : 0, q2);
        const y = lerp(hideY, peekY, Math.min(1.06, pk)) + 0.03 * Math.sin(fv * 0.3) + 0.05 * amp(r.sound, r.snd) - 0.35 * down;
        return { ...P, pos: [hid[0], y, hid[2]], rot: 0.1 * Math.sin(fv * 0.25), open: amp(r.sound, r.snd), look: [-0.2, 0.05] };
      }
      const v = c01((f - r.rv) / JUMP);
      const land = f - r.rv - JUMP;
      const sq = land >= 0 ? Math.exp(-land / 3.6) * Math.cos(land * 0.85) * 0.17 : -0.1 * Math.sin(v * Math.PI);
      const o = r.again_t ? amp(r.again_t, r.again) : amp(r.sound, r.again);
      let y = lerp(peekY - 0.35, 0, v * v) + 1.2 * Math.sin(v * Math.PI);
      if (land >= 0) y += idle;
      const a2 = f - r.again;
      if (a2 >= 0 && a2 < 14) y += 0.2 * Math.sin((a2 / 14) * Math.PI);
      return { ...P, pos: [lerp(hid[0], show[0], smooth(v)), Math.max(0, y), lerp(hid[2], show[2], smooth(v))], s: [1 + sq, 1 - sq, 1 + sq], open: o, joy: land >= 0 && a2 >= 0 ? 0.8 : 0.3, look: f < r.name + 12 && !mic ? [-0.45, 0.05] : [0, 0.02], cheer: mic && land >= 0 ? 1 : 0, face: mic && v < 1 ? "wow" : "happy" };
    }
    if (mic) {
      // cel găsit ultimul se ascunde primul: fuge înaintea lui Blup, în același ritm (în urma lui i-ar trece prin față)
      const h = walking ? 0.34 * Math.sin(Math.PI * hopPh(0)) : idle;
      return { ...P, pos: [bx(TRICK) + SHOW[0] + prog(f) - stop(TRICK), h, SHOW[1]], rot: walking ? 0.8 : 0.1, joy: 1, look: [0.35, 0.05], cheer: 0.6 };
    }
    // găsit: din locul unde a sărit pleacă după Blup
    const goA = r.ex;
    const u = smooth((f - goA) / 16);
    const sl = behind(j);
    const h = walking ? 0.34 * Math.sin(Math.PI * hopPh(0.25 + 0.3 * j)) : idle;
    const pos: V3 = f < goA + 16 ? [lerp(show[0], sl[0], u), h, lerp(show[2], sl[2], u)] : [sl[0], h, sl[2]];
    let y = pos[1];
    let look: [number, number] = [0.4, 0];
    let rot = walking ? 0.85 : 0.35;
    let open = 0;
    const TR = rs[TRICK];
    if (j === 0 && ri === TRICK && !walking) {
      // „Muuu!” se aude din tufiș, dar primul animal e aici: tresare și se uită într-acolo
      const e = f - TR.snd - 8;
      if (e >= 0 && e < 12) y += 0.45 * Math.sin((e / 12) * Math.PI);
      look = e >= 0 && f < TR.rv ? [0.75, 0.05] : [0.3, 0];
      rot = e >= 0 && f < TR.rv ? 0.6 : 0.25;
      open = e >= 0 && e < 30 ? 0.35 : 0;
    }
    return { ...P, pos: [pos[0], y, pos[2]], rot, joy: out || (ri === TRICK && f >= TR.rv) ? 1 : 0.3, look, open, face: "happy", cheer: 0 };
  };

  // —— tufișurile ——
  const shakeOf = (k: number) => {
    const kk = k % n;
    let s = 0.05;
    if (kk === ri && !out) {
      s = Math.max(s, f >= R.snd ? 0.35 + 1.5 * amp(R.sound, R.snd) : 0.12);
      if (f >= R.rv - 45 && f < R.rv) s = Math.max(s, 0.45 + 0.5 * Math.exp(-(((f - R.rv + 45) % beat) as number) / 3));
      const u = f - R.rv;
      if (u >= 0) s = u < 20 ? 2.2 * Math.exp(-u / 4) : 0.05;
    }
    if (k === n && out)
      for (let j = 0; j < n; j++) {
        const u = f - inBush(j) - JUMP + 2;
        if (u >= 0) s = Math.max(s, 1.6 * Math.exp(-u / 4), 0.35);
      }
    if (k === 0 && f < 30) s = Math.max(s, 0.35);
    return s;
  };

  // —— Blup ——
  const talking = blup.find((v) => f >= v.at && f < v.at + v.t.duration * fps);
  const talk = talking ? Math.min(1, (talking.t.amp[f - talking.at] ?? 0) * 1.3) : null;
  let face: Face3D = "smile";
  let look: [number, number] = [0.05, 0.02];
  let yaw = 0.18;
  let cheer = 0;
  let wave = 0;
  let hop = 0;
  const reveal = f - R.rv;
  if (out) {
    face = "happy";
    const e = f - (total - 20);
    if (!walking) {
      look = [0.55, 0.1];
      yaw = 0.42;
      if (f >= total - 46 && e < 0) {
        look = [0.05, 0.02];
        yaw = 0.2;
      }
    }
  } else if (reveal >= 0) {
    face = reveal < 12 ? "wow" : "happy";
    cheer = reveal < 26 ? smooth(reveal / 5) * (1 - smooth((reveal - 18) / 8)) : 0;
    look = [0.6, 0.05];
    yaw = 0.45;
    if (reveal < JUMP) hop = reveal / JUMP;
  } else if (f >= R.snd) {
    face = "curious";
    const g = f - R.snd;
    const toKid = ri === 0 ? 0 : smooth((g - 24) / 6) * (1 - smooth((f - R.rv + 20) / 6)); // la întrebare se uită la copil, apoi iar la tufiș
    look = [lerp(0.65, 0.05, toKid), 0.08];
    yaw = lerp(0.5, 0.14, toKid);
    if (ri === TRICK && g > 6) {
      // se uită la animalul de lângă el: „dar tu ești aici!”
      const k = smooth((g - 8) / 6) * (1 - smooth((g - 30) / 6));
      look = [lerp(look[0], -0.7, k), look[1]];
      yaw = lerp(yaw, -0.5, k);
      face = k > 0.4 ? "wow" : "curious";
    }
  }
  if (f >= total - 20 || f < 2) {
    face = "curious";
    look = [0.65, 0.08];
    yaw = 0.5;
  }
  if (walking) {
    hop = hopPh(0);
    look = [0.35, 0.02];
    yaw = 0.62;
    face = "happy";
  }
  const inTrick = f >= rs[TRICK].rv && f < end;
  if (inTrick && reveal > 24) hop = ((reveal - 24) % beat) / beat;

  const scatter = useMemo(() => pajiste(n), [n]);
  const focus: V3 = [cam.at[0], 0.9, lerp(cam.at[2], 0.3, 0.5)];
  const people = rs.map((r, j) => ({ r, a: who(j) }));
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={width} height={height} dpr={0.75} shadows camera={{ position: cam.pos, fov: 38, near: 0.1, far: 220 }} gl={{ antialias: false, toneMapping: THREE.NoToneMapping }}>
        <Rig pos={cam.pos} at={cam.at} />
        <Meadow L={L} scatter={scatter} camX={cam.pos[0]} t={t} total={total} />
        {Array.from({ length: n + 1 }, (_, k) => (
          <Bush key={k} x={bx(k)} z={BUSH_Z} s={BUSH_S} seed={3 + (k % n)} shake={shakeOf(k)} t={t} />
        ))}
        {rs.map((r, k) => (
          <Leaves key={k} x={bx(k)} f={f - r.rv} seed={k + 1} />
        ))}
        <group position={[bX, 0, BLUP_Z]} rotation={[0, yaw + 0.05 * Math.sin(t * 0.9), 0]} scale={BLUP_S}>
          <ContactShadow r={1.3} k={1 - 0.6 * Math.sin(c01(hop) * Math.PI)} />
          <BlupMesh t={t} face={face} hop={hop} wave={wave} cheer={cheer} talk={talk} look={look} />
        </group>
        {people.map(({ r, a }, j) => {
          if (!a) return null;
          const y = Math.max(0, a.pos[1]);
          if (r.slug === "mic")
            return (
              <group key={j} position={a.pos} rotation={[0, a.rot, 0]} scale={[MIC_S * a.s[0], MIC_S * a.s[1], MIC_S * a.s[2]]}>
                {a.pos[1] > -0.05 ? <ContactShadow r={1.2} k={c01(1 - y * 0.9)} /> : null}
                <BlupMesh t={t + 1.1} face={a.face} talk={a.open > 0.02 ? a.open : null} look={a.look} cheer={a.cheer} color="#FFD02E" sheen="#FFF3B8" cheek="#FF9A6B" />
              </group>
            );
          const An = ANIMALS_3D[r.slug];
          return (
            <group key={j} position={a.pos} rotation={[0, a.rot, 0]} scale={[ANIMAL_S * a.s[0], ANIMAL_S * a.s[1], ANIMAL_S * a.s[2]]}>
              {a.pos[1] > -0.05 ? <ContactShadow r={0.85} k={c01(1 - y * 0.8)} /> : null}
              <An t={t + j * 1.3} open={a.open} look={a.look} joy={a.joy} />
            </group>
          );
        })}
        <Post width={width} height={height} focus={focus} range={2.4} bokeh={4.2} grain={0.08} vignette={0.36} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
