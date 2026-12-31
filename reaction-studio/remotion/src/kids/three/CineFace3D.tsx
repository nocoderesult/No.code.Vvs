import { ThreeCanvas } from "@remotion/three";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { SpeechTrack } from "../../character/types";
import { ANIMALS_3D } from "./Animals3D";
import { BlupMesh, ContactShadow, FETE, Face3D, Fata, amesteca } from "./BlupMesh";
import type { Brat } from "./blupJeleu";
import { Post } from "./Post";
import { Bush, CREASTA } from "./ToyWorld";
import { BUSH_S, BUSH_TOP, BUSH_Z, HEAD_TOP, Meadow, Rig, ZI, makeScatter } from "./WordsShow3D";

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
export const SHOW: [number, number] = [0.5, 1.3]; // unde aterizează cine sare afară (x față de tufiș, z): lângă Blup, spre privitor, deci mare
// Cine se ascunde își arată peste tufiș doar creștetul (urechi, moț, creastă) și jumătatea de sus a ochilor. Cu aceeași bucată la vedere
// pentru toți, rața, găina și purcelușul își arătau și ciocul sau râtul: răspunsul se vedea înaintea întrebării (GRESELI 2.115). OCHI =
// înălțimea ochilor fiecărei figurine din Animals3D.tsx, verificată de kids_check; PESTE = cât trece marginea tufișului peste mijlocul
// ochilor: mai mult la cine are ciocul sau botul chiar între ochi.
export const OCHI: Record<string, number> = { dog: 1.26, chicken: 1.29, pig: 1.19, cow: 1.32, cat: 1.16, duck: 1.23, horse: 1.47, lion: 1.28, elephant: 1.36 };
const PESTE: Record<string, number> = { dog: 0.02, chicken: 0.04, pig: 0.03, cow: 0.02, horse: 0.05 };
// cât stă fiecare mai în spatele tufișului, după cât îi iese botul în față: altfel botul trecea prin frunze și se vedea (GRESELI 2.121)
const IN_SPATE: Record<string, number> = { dog: 0.24, chicken: 0.2, pig: 0.24, cow: 0.3, cat: 0.06, duck: 0.2, horse: 0.42, lion: 0.06, elephant: 0.54 };
const WALK = 37.5; // cadre de mers: cinci țopăieli, fiecare atinge pământul pe o optime din muzică
const HOPS = 5;
// La drum, Blup sare peste prietenul abia găsit, ca la „capra”: o săritură cât trei țopăieli, iar prietenul se lasă în jos. Pe pământ, la mijlocul
// drumului, treceau unul prin altul (GRESELI 2.123; scripts/pajiste.mjs verifică la fiecare cadru că nu se mai ating).
const CAPRA = 3;
const SALT_CAPRA = 2.6; // de câte ori mai sus decât o țopăială
const SARE = 1.9; // cât de sus sar prietenii când vin și ei peste „capră”
const FERIT = 0.34; // cât se trage „capra” înapoi pe sub Blup, ca el să aterizeze pe loc liber
const RAR = 1.5; // cât loc e între doi prieteni care merg unul după altul
const LANGA = 1.66; // cât loc e între Blup și primul prieten de lângă el: cât să nu-i ajungă mâna la gura lui (GRESELI 2.124)
const JUMP = 10;
const SPERIAT = 0.22; // la răspuns, Blup tresare și sare înapoi atât, cât să-i facă loc celui care a sărit din tufiș
const LOC = 0.85; // cât se mai dă înapoi la prim-planul animalului: altfel rămânea în cadru doar un braț roz, fără față
// cât numără ceasul, cine se ascunde scoate capul pe fiecare bătaie, când din stânga, când din dreapta tufișului (x), apoi din mijloc, de unde
// și sare; în margini tufișul e mai scund, deci capul iese mai puțin (jos)
export const IVIRI: { x: number; jos: number }[] = [{ x: -0.34, jos: 0.1 }, { x: 0.42, jos: 0.115 }, { x: 0.08, jos: 0 }];

type V3 = [number, number, number];
type Shot = { pos: V3; at: V3 };
const c01 = (v: number) => Math.max(0, Math.min(1, v));
const smooth = (u: number) => c01(u) * c01(u) * (3 - 2 * c01(u));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const lerp3 = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
// planurile, față de tufiș: Q = întrebarea; B = Blup și cine a sărit afară, cât el îi spune numele; A = prim-plan, cât își face glasul;
// M = prim-planul celui mic. Le citește și scripts/pajiste.mjs, ca verificarea frunzelor să se uite mereu prin camera adevărată.
export const PLANURI: Record<"Q" | "B" | "A" | "M", (u: number) => Shot> = {
  Q: (u) => ({ pos: [-0.88 + 0.04 * u, 1.45, 8.9 - 0.95 * u], at: [-0.78 + 0.07 * u, 1.42 - 0.03 * u, -0.1] }),
  B: (u) => ({ pos: [-0.5, 1.45, 9.35 - 0.25 * u], at: [-0.46, 1.3, 0.2] }),
  A: (u) => ({ pos: [SHOW[0] - 0.12, 1.25, 6.15 - 0.25 * u], at: [SHOW[0] - 0.02, 1.02, 0.9] }),
  M: (u) => ({ pos: [SHOW[0] - 0.05, 0.95, 5.4 - 0.3 * u], at: [SHOW[0] + 0.04, 0.74, 1.0] }),
};
const outBack = (u: number) => 1 + 2.2 * Math.pow(c01(u) - 1, 3) + 1.2 * Math.pow(c01(u) - 1, 2);

// —— ascunzișul ——
// creasta tufișului la x față de mijlocul lui (cât de sus acoperă)
export const creasta = (x: number) => BUSH_S * Math.max(...CREASTA.map(([bx, by, , r]) => (Math.abs(x / BUSH_S - bx) < r ? by + Math.sqrt(r * r - (x / BUSH_S - bx) ** 2) : 0)));
// cât se leagănă tufișul înainte de răspuns: la glasul „tare” (0–1), apoi pe fiecare bătaie a ceasului
export const leganat = (f: number, r: { snd: number; rv: number }, beat: number, tare: number) => {
  const u = f - r.rv + 3 * beat;
  return Math.max(f >= r.snd ? 0.3 + 0.9 * tare : 0.12, u >= 0 && f < r.rv ? 0.4 + 0.6 * Math.exp(-(u % beat) / 3) : 0);
};
// la ce înălțime stă fiecare ca să i se vadă din mijlocul tufișului doar atât; cel mic își arată numai creștetul galben
export const PEEK = (slug: string) => BUSH_TOP - (slug === "mic" ? 1.72 * MIC_S - 0.2 : ((OCHI[slug] ?? 1.25) + (PESTE[slug] ?? 0)) * ANIMAL_S - 0.035 * (IN_SPATE[slug] ?? 0));
const JOS = (slug: string) => -(slug === "mic" ? 1.72 * MIC_S : (HEAD_TOP[slug] ?? 1.7) * ANIMAL_S) - 0.1; // ascuns de tot
/** Unde stă cine se ascunde, la cadrul f: x față de tufiș, înălțimea, adâncimea și cât e întors. „prima” = prima rundă, care pornește cu glasul deja în aer. Nu se ridică
    niciodată peste PEEK: la glas tresare în jos, iar gura stă închisă (deschisă, îi dădea capul pe spate și i se vedea ciocul, iar trompa
    elefantului ieșea deasupra tufișului). Verificat la toate animalele, în fiecare cadru, de scripts/pajiste.mjs. */
export const ivire = (slug: string, f: number, r: { snd: number; rv: number }, beat: number, prima: boolean, tare: number, faza = f) => {
  const g0 = r.rv - 3 * beat;
  const i = f < g0 - 2 ? -1 : Math.min(2, Math.floor((f - g0 + 2) / beat));
  const u = i < 0 ? f - r.snd : f - (g0 + i * beat - 2); // cadre de când a pornit în sus
  const cat = i < 0 ? (prima ? 10 : 13) : i < 2 ? 10 : 99; // cât stă la vedere înainte să se ascundă la loc
  const sus = i < 0 && prima ? 1 - smooth((u - cat) / 4) : f < r.snd ? 0 : outBack(u / 4.5) * (1 - smooth((u - cat) / 3.5));
  const loc = i < 0 ? { x: 0.08, jos: 0 } : IVIRI[i];
  const down = smooth((f - (r.rv - 4)) / 4); // se ghemuiește înainte să sară
  return { x: loc.x, y: lerp(JOS(slug), PEEK(slug) - loc.jos, Math.min(1, sus)) - 0.02 + 0.02 * Math.sin(faza * 0.3) - 0.03 * tare - 0.35 * down, z: BUSH_Z - 0.25 - (IN_SPATE[slug] ?? 0), rot: 0.1 * Math.sin(faza * 0.25) - 0.35 * loc.x };
};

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

const FER = 5; // câte cadre se amestecă la trecerea lui Blup de la o stare la alta
type Stare = { F: Fata; look: [number, number]; yaw: number; sus: [number, number]; lean: number; sz: number }; // sus = mâinile, stânga și dreapta: 0 atârnă, 1 sus

/** Unde e fiecare la cadrul f: Blup, cine s-a ascuns, prietenii găsiți și camera. Stă separat de desen ca să-l citească și scripts/pajiste.mjs. */
export const miscari = ({ rounds: rs, end, total, beat }: CineProps, f: number, fps = 30) => {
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
  const capra = (k: number) => (k < n ? CAPRA : 0); // la ultimul drum, cel mic fuge înainte: Blup nu are peste cine sări
  const prog = (g: number, lin = false) => {
    let x = 0;
    for (let k = 1; k <= n; k++) {
      const [a, b] = win(k);
      const u = c01((g - a) / (b - a)) * HOPS;
      x += lin ? smooth(u / HOPS) : (u < capra(k) ? u : u < HOPS ? Math.floor(u) + smooth(u - Math.floor(u)) : HOPS) / HOPS;
    }
    return stop(0) + PAS * x;
  };
  // tresărirea: sare înapoi când iese cineva din tufiș și își revine în primii pași spre tufișul următor
  const back0 = rs.reduce((x, r, k) => {
    const a = r.slug === "mic" ? r.rv + 40 : win(k + 1)[0]; // la păcăleală vine înapoi lângă cel mic, să râdă împreună
    const loc = r.slug === "mic" ? 0.12 * smooth((f - r.rv) / JUMP) : LOC * smooth((f - r.again + 7) / 9);
    return x + (SPERIAT * smooth((f - r.rv) / JUMP) + loc) * (1 - (r.slug === "mic" ? smooth((f - a) / 16) : c01(((f - a) / WALK) * (HOPS / CAPRA)))); // la „capra” sare de unde e, cu viteza dreaptă
  }, 0);
  const bX = prog(f) - back0;
  const camB = prog(f, true);
  const walking = wu >= 0;
  const hopPh = (o: number) => (((wu * HOPS + o) % 1) + 1) % 1;

  // —— camera ——
  const plan = (q: keyof typeof PLANURI) => (k: number, u = 0): Shot => {
    const { pos, at } = PLANURI[q](u);
    return { pos: [bx(k) + pos[0], pos[1], pos[2]], at: [bx(k) + at[0], at[1], at[2]] };
  };
  const [Q, B, A, M] = [plan("Q"), plan("B"), plan("A"), plan("M")];
  const W = (k: number, u = 0): Shot => ({ pos: [bx(k) - 1.34, 1.85, 11.6 - 0.5 * u], at: [bx(k) - 1.29, 1.85, -0.1] });
  const T = (k: number, u = 0): Shot => ({ pos: [bx(k) - 1.02, 1.75, 12.9 - 0.3 * u], at: [bx(k) - 0.97, 1.75, 0.1] });
  const follow = (x: number): Shot => ({ pos: [x - 0.2, 1.85, 11.8], at: [x - 0.62, 1.8, 0.2] });
  const fuga = (x: number): Shot => ({ pos: [x + 0.25, 1.85, 12.2], at: [x + 0.02, 1.8, 0.2] }); // la final: cel mic fuge în față, Blup și primul animal după el
  const keys: { at: number; dur: number; s: (g: number) => Shot }[] = [];
  rs.forEach((r, k) => {
    const mic = r.slug === "mic";
    if (k > 0) keys.push({ at: r.s - 2, dur: 10, s: () => follow(camB) });
    keys.push({ at: k === 0 ? -999 : r.snd - 14, dur: k === 0 ? 1 : 16, s: (g) => (mic ? W : Q)(k, smooth((g - r.snd) / (r.rv - r.snd))) });
    keys.push({ at: r.rv + 2, dur: 11, s: (g) => (mic ? M : B)(k, smooth((g - r.rv) / 60)) });
    if (!mic) keys.push({ at: r.again - 5, dur: 12, s: (g) => A(k, smooth((g - r.again) / 30)) });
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

  // —— cine e în urma lui Blup: în ordinea în care au fost găsiți, deci la păcăleală primul animal e chiar lângă el ——
  const TRICK = n - 1;
  const behind = (j: number): V3 => [bX - LANGA - RAR * j, 0, BLUP_Z - 0.35 - 0.3 * j];
  // unde stă prietenul j cât e Blup la tufișul k: puțin mai în spate, în afara cadrului (altfel i s-ar tăia fața la margine); la păcăleală, lângă Blup
  const locul = (j: number, k: number) => stop(k) - LANGA - RAR * j - (k === TRICK ? 0 : 0.95);
  // pe drumul spre tufișul k, prietenii vin după Blup și sar și ei peste cel abia găsit; el pornește după ce a trecut ultimul
  const vine = (j: number, k: number, e: number): number => {
    const own = lerp(locul(j, k - 1), locul(j, k), 1 - Math.pow(1 - c01(e / WALK), 1.35));
    return Math.min(own, j > 0 ? vine(j - 1, k, e) - 1.42 : prog(rs[k - 1].ex + e) - (SPERIAT + LOC) * (1 - c01((e / WALK) * (HOPS / CAPRA))) - LANGA);
  };
  const pleaca = (k: number) => {
    let e = 19.5;
    while (k > 1 && e < WALK - 5 && vine(k - 2, k, e) < bx(k - 1) + SHOW[0] + 1.42) e += 0.5;
    return e;
  };

  // —— la final sar toți înapoi în tufiș: întâi cel mic, apoi ceilalți, iar primul animal ultimul, cu urechile la vedere ——
  const inBush = (j: number) => end + 60 - JUMP + (j === TRICK ? 0 : j === 0 ? n - 1 : n - 1 - j) * 7.5; // ating frunzele pe muzică (INAPOI = 60 din kids_cine_face.py)

  type APose = { pos: V3; rot: number; s: V3; open: number; joy: number; look: [number, number]; face: Face3D; cheer: number };
  const who = (j: number): APose | null => {
    const r = rs[j];
    const mic = r.slug === "mic";
    const peekY = PEEK(r.slug);
    const b = bx(j);
    const hid: V3 = [b + 0.08, 0, ivire(r.slug, f, rs[0], beat, true, 0).z];
    const show: V3 = [b + SHOW[0], 0, SHOW[1]];
    const P: APose = { pos: show, rot: -0.12, s: [1, 1, 1], open: 0, joy: 0, look: [0, 0], face: "happy", cheer: 0 };
    const idle = 0.05 * onBeat;
    // finalul
    if (f >= inBush(j)) {
      const v = c01((f - inBush(j)) / JUMP);
      const bn = bx(n);
      const from: V3 = mic ? [bn + SHOW[0], 0, SHOW[1]] : behind(j);
      const to: V3 = [bn + 0.08, j === 0 ? peekY : JOS(r.slug), hid[2]];
      if (v >= 1 && j !== 0) return null;
      const w = v >= 1 ? 0.02 * Math.sin(fv * 0.3) - 0.02 : 0;
      return { ...P, pos: [lerp(from[0], to[0], smooth(v)), lerp(from[1], to[1], v * v) + 1.9 * Math.sin(v * Math.PI) + w, lerp(from[2], to[2], smooth(v))], rot: v >= 1 ? 0.1 * Math.sin(fv * 0.25) - 0.35 * 0.08 : 0.5 * (1 - v), joy: 1, look: v >= 1 ? [-0.25, 0.05] : [0, 0] };
    }
    if (ri < j) return null;
    if (ri === j && !out) {
      // ascuns: la glas i se văd o clipă urechile, apoi iar, pe ultimele bătăi ale ceasului
      if (f < r.rv) {
        if (f < r.snd - 6 && j > 0) return null;
        const tare = amp(r.sound, r.snd);
        const faza = j === 0 ? fv : f - r.rv + rs[0].rv; // aceeași legănare în toate rundele: altfel, la ultima ivire, unii își arătau ochii și alții nu
        const q = ivire(r.slug, f, r, beat, j === 0, tare, faza);
        return { ...P, pos: [bx(j) + q.x, q.y, q.z], rot: q.rot, look: [-0.25, 0.05] };
      }
      const v = c01((f - r.rv) / JUMP);
      const land = f - r.rv - JUMP;
      const sq = land >= 0 ? Math.exp(-land / 3.6) * Math.cos(land * 0.85) * 0.17 : -0.1 * Math.sin(v * Math.PI);
      const o = r.again_t ? amp(r.again_t, r.again) : amp(r.sound, r.again);
      let y = lerp(peekY - 0.35, 0, v * v) + 1.2 * Math.sin(v * Math.PI);
      if (land >= 0) y += idle;
      const a2 = f - r.again;
      if (a2 >= 0 && a2 < 14) y += 0.2 * Math.sin((a2 / 14) * Math.PI);
      return { ...P, pos: [lerp(hid[0], show[0], smooth(v)), Math.max(0, y), lerp(hid[2], show[2], smooth(v))], s: [1 + sq, 1 - sq, 1 + sq], open: o, joy: land >= 0 && a2 >= 0 ? 0.8 : 0.3, look: f < r.again - 6 && !mic ? [-0.5, 0.02] : [0, 0.02], cheer: mic && land >= 0 ? 1 : 0, face: mic && v < 1 ? "wow" : "happy" };
    }
    if (mic) {
      // cel găsit ultimul se ascunde primul: fuge înaintea lui Blup, în același ritm (în urma lui i-ar trece prin față)
      const h = walking ? 0.34 * Math.sin(Math.PI * hopPh(0)) : idle;
      return { ...P, pos: [bx(TRICK) + SHOW[0] + prog(f) - stop(TRICK), h, SHOW[1]], rot: walking ? 0.8 : 0.1, joy: 1, look: [0.35, 0.05], cheer: 0.6 };
    }
    // găsit: din locul unde a sărit pleacă după Blup
    const sl = behind(j);
    const topaie = 0.34 * Math.sin(Math.PI * hopPh(0.25 + 0.3 * j));
    let pos: V3 = ri >= TRICK && !(walking && wk <= TRICK) ? [sl[0], walking ? topaie : idle, sl[2]] : [locul(j, ri), idle, sl[2]];
    let jos = 0; // cât stă ghemuit
    let rot = walking ? 0.85 : 0.35;
    if (walking && wk <= TRICK) {
      const e = f - rs[wk - 1].ex;
      if (j === wk - 1) {
        // el e „capra”: se lasă jos, se uită în sus la cine îi sare peste cap și abia apoi se pune la coadă
        const go = pleaca(wk);
        const u = smooth((e - go) / (WALK - go));
        jos = smooth(e / 4) * (1 - smooth((e - go) / 5));
        pos = [lerp(show[0] - FERIT * smooth((e - 6) / 10), locul(j, wk), u), topaie * smooth((e - go - 2) / 4), lerp(show[2], sl[2], u)];
        rot = lerp(-0.12, 0.85, smooth((e - 1) / 8));
      } else {
        const x = vine(j, wk, e);
        const dx = x - bx(wk - 1) - SHOW[0] + FERIT;
        const d = c01(dx > 0 ? dx / 2.4 : -dx / 1.65); // coboară mai departe decât urcă: urechile elefantului sunt late
        const b = Math.cos((d * Math.PI) / 2) ** 2;
        pos = [x, Math.max(topaie * (1 - b), SARE * b), sl[2]];
      }
    }
    let y = pos[1];
    let look: [number, number] = [0.4 - 0.25 * jos, 0.3 * jos];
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
    return { ...P, pos: [pos[0], y, pos[2]], s: [1 + 0.13 * jos, 1 - 0.2 * jos, 1 + 0.13 * jos], rot, joy: out || (ri === TRICK && f >= TR.rv) ? 1 : 0.3, look, open, face: "happy", cheer: 0 };
  };

  // —— săriturile lui Blup ——
  const reveal = f - R.rv;
  let hop = 0;
  let salt = 1;
  if (walking) {
    const u = wu * HOPS;
    const q = capra(wk);
    hop = u < q ? u / q : hopPh(0);
    salt = u < q ? SALT_CAPRA : 1;
  } else if (f >= 2 && f < 14) {
    hop = (f - 2) / 12; // tresare la primul glas
    salt = 0.6;
  } else if (!out && reveal >= 0 && reveal < JUMP) hop = reveal / JUMP;
  else if (!out && ri !== TRICK && f >= R.again - 7 && f < R.again + 3) {
    hop = (f - R.again + 7) / 10;
    salt = 0.35;
  } else if (ri === TRICK && !out && reveal > 24) hop = ((reveal - 24) % beat) / beat;

  // Ce face la cadrul g: fața, privirea, întoarcerea, mâinile, aplecarea și cât se turtește. Trecerea de la o stare la alta e lină fiindcă se ia
  // media ultimelor cadre. În primele 2 secunde tresare la glas (cadrul 2), apoi urmărește din ochi fiecare ivire: până pe 31 decembrie
  // stătea nemișcat până la răspuns, iar în primele 3 secunde pleca aproape jumătate din lume (GRESELI 1.26).
  const ASCULTA: [number, number] = [0.88, 0.84]; // amândouă mâinile la urechi: ascultă. Întinse în jos păreau cioturi: una peste tufiș, cealaltă tăiată de marginea ecranului
  const pas = (g: number) => rs.some((r) => g >= r.ex && g < r.ex + WALK);
  const stare = (g: number): Stare => {
    const s = poza(g);
    const m = ((g % total) + total) % total;
    if (m >= rs[n - 1].snd - 14 && m < rs[n - 1].rv && s.sus[0] < 0.8) s.sus = [0.88, s.sus[1]]; // la păcăleală ascultă cu amândouă mâinile la urechi: lăsată jos, cea din spate era un ciot peste prietenul de lângă el
    return s;
  };
  const poza = (g0: number): Stare => {
    const g = ((g0 % total) + total) % total;
    const S = (face: Face3D, look: [number, number], yaw: number, sus: [number, number] = [0.24, 0.24], lean = 0, sz = 1): Stare => ({ F: FETE[face], look, yaw, sus, lean, sz });
    const k = g >= end ? n : rs.findIndex((r) => g < r.ex);
    const r = rs[Math.min(k, n - 1)];
    if (g >= total - 20 || g < 2) return S("curious", [0.65, 0.1], 0.5, ASCULTA, 0.05); // ultimul cadru = primul
    const sare = k > 0 && k < n ? g - rs[k - 1].ex : 99;
    if (pas(g)) return S("happy", [sare < 20 ? 0.3 : 0.35, sare < 13 ? -0.16 : 0.02], sare < 20 ? 0.5 : 0.62, [0.95, 0.95]); // la „capra” se uită la prietenul de sub el; mâinile stau sus: întinse, îi ajungeau la gură celui de lângă el
    if (k === n) return g >= total - 46 ? S("happy", [0.05, 0.02], 0.2, [0.88, 0.88]) : S("happy", [0.55, 0.1], 0.42, [0.9, 0.9]);
    const e = g - r.rv;
    if (e >= 0) {
      if (r.slug === "mic") return e < 14 ? S("wow", [0.7, -0.25], 0.5, e < 3 ? [0.92, 0.92] : [0.1, 0.02]) : e < 38 ? S("happy", [0.7, -0.25], 0.5, [0.1, 0.02]) : S("ras", [0.3, -0.05], 0.3, [0.95, 0.95]); // în prim-planul celui mic, mâna lui Blup stă jos, altfel îi intra capătul în cadru
      if (e < 12) return S("wow", [0.7, 0.05], 0.5, [0.95, 0.95], -0.06);
      return g < r.again - 4 ? S("happy", [0.16, 0.02], 0.24, [0.3, 0.86]) : S("happy", [0.6, 0.02], 0.42, [0.8, 0.8]); // „Rața!”, spre copil, cu mâna ridicată spre ea
    }
    if (g < r.snd) return S("happy", [0.05, 0.02], 0.16, [0.74, 0.74]); // „Cine se ascunde?”, spre copil, cu mâinile a întrebare
    const b = Math.floor((g - (r.rv - 3 * beat)) / beat); // a câta bătaie a ceasului
    if (b < 0) {
      if (k === n - 1 && g >= r.snd + 4) return S("wow", [-0.75, 0.04], -0.42, [0.1, 0.92]); // se uită la animalul de lângă el: „dar tu ești aici!”
      if (k === 0) return S("wow", [0.12, 0.05], 0.2, [0.92, 0.92]);
      return S("curious", [0.6, 0.1], 0.46, ASCULTA, 0.06);
    }
    if (g >= r.rv - 4) return S("curious", [0.7, 0.08], 0.5, ASCULTA, 0.04, 0.9); // se strânge înainte să sară
    return S("curious", ([[0.5, 0.14], [0.85, 0.14], [0.68, 0.14]] as [number, number][])[Math.min(2, b)], [0.42, 0.58, 0.5][Math.min(2, b)], ASCULTA, [0.03, 0.11, 0.08][Math.min(2, b)]);
  };
  const st = Array.from({ length: FER }, (_, i) => stare(f - i));
  const med = (fa: (s: Stare) => number) => st.reduce((x, s) => x + fa(s), 0) / FER;
  const yaw = med((s) => s.yaw) + 0.05 * Math.sin(t * 0.9);
  const lean = med((s) => s.lean);
  const turtit = med((s) => s.sz);
  const brat = (i: 0 | 1) => ({ lift: med((s) => s.sus[i]) + 0.03 * Math.sin(t * 2.4 + i * 2) + (med((s) => s.sus[i]) > 0.8 ? 0.06 * Math.sin(t * 15 + i) : 0), fwd: 0 });
  return { n, L, t, out, ri, R, bx, amp, cam, TRICK, inBush, who, bX, hop, salt, med, yaw, lean, turtit, brate: [brat(0), brat(1)] as [Brat, Brat] };
};

export const CineFace3D: React.FC<CineProps> = (props) => {
  const { rounds: rs, end, total, beat, blup } = props;
  const f = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const { n, L, t, out, ri, R, bx, amp, cam, TRICK, inBush, who, bX, hop, salt, med, yaw, lean, turtit, brate } = miscari(props, f, fps);

  // —— tufișurile ——
  const shakeOf = (k: number) => {
    const kk = k % n;
    let s = 0.05;
    if (kk === ri && !out) {
      s = Math.max(s, leganat(f, R, beat, amp(R.sound, R.snd)));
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
  // tufișul tresare ca un jeleu: la glas, la fiecare ivire și când sare cineva din el
  const pulsOf = (k: number) => {
    if (k !== ri || out) return 0;
    const g0 = R.rv - 3 * beat;
    const lovit = f >= R.rv ? R.rv : f >= g0 ? g0 + Math.floor((f - g0) / beat) * beat : R.snd;
    const u = f - lovit;
    return u < 0 ? 0 : Math.max(f >= R.rv ? -1 : 0, (f >= R.rv ? 1.5 : 1) * Math.exp(-u / 4.5) * Math.cos(u * 0.8)); // sub zero s-ar face mai scund și s-ar vedea ciocul
  };

  // —— Blup ——
  const talking = blup.find((v) => f >= v.at && f < v.at + v.t.duration * fps);
  const talk = talking ? Math.min(1, (talking.t.amp[f - talking.at] ?? 0) * 1.3) : null;
  const fata = Object.fromEntries(Object.keys(FETE.happy).map((q) => [q, med((s) => s.F[q as keyof Fata])])) as Fata;
  const vorba = Array.from({ length: FER }, (_, i) => blup.some((v) => f - i >= v.at && f - i < v.at + v.t.duration * fps) ? 1 : 0).reduce<number>((x, v) => x + v, 0) / FER * (1 - smooth((f - total + 9) / 7)); // ultimul cadru are gura din primul
  const gura = amesteca(fata, { ...fata, open: 0.08 + 0.74 * (talk ?? 0), width: 1 - 0.24 * (talk ?? 0), smile: 0.8, round: 0 }, vorba);
  const look: [number, number] = [med((s) => s.look[0]), med((s) => s.look[1])];
  const scatter = useMemo(() => pajiste(n), [n]);
  const focus: V3 = [cam.at[0], 0.9, lerp(cam.at[2], 0.3, 0.5)];
  const people = rs.map((r, j) => ({ r, a: who(j) }));
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={width} height={height} dpr={0.75} shadows camera={{ position: cam.pos, fov: 38, near: 0.1, far: 220 }} gl={{ antialias: false, toneMapping: THREE.NoToneMapping }}>
        <Rig pos={cam.pos} at={cam.at} />
        <Meadow L={L} scatter={scatter} camX={cam.pos[0]} t={t} total={total} pal={ZI} />
        {Array.from({ length: n + 1 }, (_, k) => (
          <Bush key={k} x={bx(k)} z={BUSH_Z} s={BUSH_S} seed={3 + (k % n)} shake={shakeOf(k)} puls={pulsOf(k)} t={t} />
        ))}
        {rs.map((r, k) => (
          <Leaves key={k} x={bx(k)} f={f - r.rv} seed={k + 1} />
        ))}
        <group position={[bX, 0, BLUP_Z]} rotation={[0, yaw, -lean, "ZYX"]} scale={BLUP_S}>
          <ContactShadow r={1.3} k={1 - 0.6 * Math.sin(c01(hop) * Math.PI)} />
          <BlupMesh t={t} fata={gura} hop={hop} salt={salt} turtit={turtit} brate={brate} look={look} />
        </group>
        {people.map(({ r, a }, j) => {
          if (!a) return null;
          const y = Math.max(0, a.pos[1]);
          if (r.slug === "mic")
            return (
              <group key={j} position={a.pos} rotation={[0, a.rot, 0]} scale={[MIC_S * a.s[0], MIC_S * a.s[1], MIC_S * a.s[2]]}>
                {a.pos[1] > -0.05 ? <ContactShadow r={1.2} k={c01(1 - y * 0.9)} /> : null}
                <BlupMesh t={t + 1.1} face={a.face} talk={a.open > 0.02 ? a.open : null} look={a.look} cheer={a.cheer} color="galben" />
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
        <Post width={width} height={height} focus={focus} range={4.6} bokeh={2.6} grain={0.03} vignette={0.24} neutru sat={0.02} contrast={0.12} neted />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
