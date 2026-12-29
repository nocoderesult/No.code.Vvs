// Din planul scris de Claude (reclama.json) face planul motorului: secunde, cadre scoase din filmări, muzică pe bătaie. Tot aici sunt verificările.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import { info, scoate, POZA, SUNET } from './cadre.mjs';
import { ritm } from './ritm.mjs';
import { pregatestePoza } from './poza.mjs';

// cât ține de obicei fiecare scenă, în secunde; durata reală se rotunjește la bătăi
export const TIPURI = {
  schita: 2.05,
  compas: 2.05,
  macheta: 3.1,
  lumina: 2.6,
  beat: 2.4,
  plansa: 3.1,
  oferta: 2.6,
  final: 2.7,
  aprinde: 3.6,
  aproape: 2.4,
  afis: 4.6,
};
const PRODUS = /^(aprinde|aproape|afis)$/; // stilul „produs”: o singură poză, o singură propoziție
const LITERE = new Set(Object.keys(JSON.parse(fs.readFileSync(new URL('./bodoni.json', import.meta.url), 'utf8')).glyphs));
const curat = (s) =>
    String(s || '')
      .replace(/\*/g, '')
      .replace(/\s+/g, ' ')
      .trim(),
  cuvinte = (s) => curat(s).split(' ').filter(Boolean).length;
export const mareDin = (t) => (String(t).match(/\*(.+?)\*([.!?,…]?)/) || []).slice(1).join('');

// Ce nu poate fi randat e eroare; ce arată sau se citește prost e avertisment.
export function verifica(P, dir) {
  const er = [],
    av = [],
    S = P.scene;
  if (!Array.isArray(S) || !S.length) return { er: ['Planul nu are scene.'], av };
  const semne = (t, i) => {
    const lipsa = [...new Set([...t].filter((c) => c.trim() && !LITERE.has(c)))];
    if (lipsa.length) er.push(`Scena ${i}: fontul mare nu are ${lipsa.map((c) => `„${c}”`).join(', ')}. Folosește litere, cifre și . , ! ? - &`);
  };
  S.forEach((s, k) => {
    const i = k + 1,
      prev = S[k - 1];
    if (!TIPURI[s.tip]) return er.push(`Scena ${i}: tipul „${s.tip}” nu există. Ai: ${Object.keys(TIPURI).join(', ')}.`);
    if (s.tip === 'final') {
      if (k !== S.length - 1) er.push(`Scena ${i}: „final” stă la sfârșit.`);
      if (s.nume) semne(s.nume, i);
      return;
    }
    if (PRODUS.test(s.tip)) {
      if (s.tip !== 'aproape' && !curat(s.text)) er.push(`Scena ${i}: „${s.tip}” are nevoie de „text”.`);
      if (s.tip === 'aproape' && !(Array.isArray(s.detalii) && s.detalii.length && s.detalii.every((q) => q?.length >= 2)))
        er.push(`Scena ${i}: „aproape” are nevoie de „detalii”: [[x, y, mărime], …], cu x și y de la 0 la 1.`);
      const f = filmul(S, k);
      if (!f) er.push(`Scena ${i}: lipsește „film”, adică poza.`);
      else if (!POZA.test(f.film)) er.push(`Scena ${i}: „${s.tip}” merge cu o poză, nu cu o filmare.`);
      else if (!fs.existsSync(path.resolve(dir, f.film))) er.push(`Scena ${i}: nu găsesc „${f.film}” în ${dir}.`);
      for (const [camp, t] of Object.entries({ text: s.text, rand: s.rand })) av.push(...striga(t).map((q) => `Scena ${i}, „${camp}”: ${q}`));
      if (cuvinte(s.text) > 8) av.push(`Scena ${i}: ${cuvinte(s.text)} cuvinte. O propoziție bună are cel mult 7.`);
      return;
    }
    if (s.tip === 'macheta' && !prev) er.push('Scena 1: „macheta” pleacă din imaginea scenei de dinainte, deci nu poate fi prima.');
    if (s.tip === 'oferta') {
      if (!s.titlu) er.push(`Scena ${i}: „oferta” are nevoie de „titlu”.`);
      else {
        semne(s.titlu, i);
        if (s.titlu.length > 20) av.push(`Scena ${i}: titlul are ${s.titlu.length} semne și o să iasă mic. Merge bine până la 18.`);
      }
      if (curat(s.rand).length > 34) av.push(`Scena ${i}: rândul al doilea e lung (${curat(s.rand).length} semne). Merge bine până la 30.`);
    } else if (s.text || s.tip !== 'plansa') {
      const n = (String(s.text || '').match(/\*/g) || []).length;
      if (n !== 2) er.push(`Scena ${i}: pune cuvântul important între steluțe, o singură dată: „Le prăjim *încet*,”`);
      else {
        const m = mareDin(s.text);
        semne(m, i);
        if (m.length > 11) av.push(`Scena ${i}: „${m}” are ${m.length} semne și o să iasă mic. Cuvântul mare merge până la 9–10.`);
        if (cuvinte(s.text) > 8) av.push(`Scena ${i}: ${cuvinte(s.text)} cuvinte sunt prea multe pentru o scenă. Lasă cel mult 6–7.`);
      }
    }
    if (s.tip === 'beat') {
      if (!Array.isArray(s.cadre) || s.cadre.length < 2)
        return er.push(`Scena ${i}: „beat” are nevoie de „cadre”, cel puțin două: [{ "film": "../a.mp4", "de": 1 }, …].`);
      s.cadre.forEach((c, j) => {
        if (!c.film || !fs.existsSync(path.resolve(dir, c.film))) er.push(`Scena ${i}, cadrul ${j + 1}: nu găsesc „${c.film || 'film'}” în ${dir}.`);
      });
      return;
    }
    const f = filmul(S, k);
    if (!f) return er.push(`Scena ${i}: lipsește „film”.`);
    const cale = path.resolve(dir, f.film);
    if (!fs.existsSync(cale)) return er.push(`Scena ${i}: nu găsesc „${f.film}” în ${dir}.`);
    if (s.continua && !prev) er.push('Scena 1 nu are ce continua.');
    for (const [x, y] of Array.isArray(s.subiect?.[0]) ? s.subiect.map((q) => q.slice(1)) : s.subiect ? [s.subiect] : [])
      if (!(x >= 0 && x <= 1 && y >= 0 && y <= 1)) er.push(`Scena ${i}: „subiect” se scrie [x, y], de la 0 la 1.`);
  });
  if (!P.muzica) {
    const D = new Set(
        S.flatMap((s) => [s.film, ...(s.cadre || []).map((c) => c.film)])
          .map((f) => f && path.dirname(path.resolve(dir, f)))
          .filter((d) => d && fs.existsSync(d)),
      ),
      m = [...D].flatMap((d) =>
        fs
          .readdirSync(d)
          .filter((f) => SUNET.test(f) && !f.startsWith('.'))
          .map((f) => path.relative(dir, path.join(d, f))),
      );
    if (m.length) av.push(`Omul a pus muzică în folder, dar planul nu o folosește. Adaugă "muzica": "${m[0]}".`);
  }
  if (S.filter((s) => s.tip === 'plansa').length > 1) av.push('Cercul roșu are putere o singură dată. Lasă o singură „plansa”.');
  if (!/schita|compas|lumina|beat|aprinde|afis/.test(S[0].tip))
    av.push('Prima scenă merge cel mai bine „schita”, „lumina” sau „beat”: oprește degetul.');
  return { er, av };
}
// ce face o reclamă să pară ieftină. Sunt sfaturi, nu erori: dacă omul chiar așa vrea, așa rămâne
const GOALE =
  /\b(cel mai (bun|bună|tare|mare)|cea mai (bună|tare|mare)|cele mai bune|delicios|delicioas[ăe]|calitate|premium|de top|excelent|perfect|unic|savuros|irezistibil|super|mega|gustul care|nu rata|profit[ăa] acum)/i;
const striga = (t) => {
  const s = curat(t),
    o = [];
  if (!s) return o;
  if (/!/.test(s)) o.push('scoate semnul de exclamare; propoziția trebuie să țină și fără el.');
  if (/\p{Lu}{4,}/u.test(s.replace(/\d[\dX ]*/g, ''))) o.push('fără majuscule; mărimea literei face treaba asta.');
  const g = s.match(GOALE);
  if (g) o.push(`„${g[0]}” poate spune oricine. Scrie ceva ce se vede în poză sau ce știe doar firma asta.`);
  if (/\p{Extended_Pictographic}/u.test(s)) o.push('fără emoji.');
  return o;
};
// filmarea unei scene; „continua”: true ia filmarea scenei de dinainte, de unde a rămas. În stilul „produs” poza se scrie o singură dată
const filmul = (S, k) => {
  if (PRODUS.test(S[k].tip)) while (k > 0 && !S[k].film) k--;
  while (k > 0 && S[k].continua) k--;
  return S[k].film ? S[k] : null;
};

export const lucru = (fisier) =>
  path.join(os.tmpdir(), 'reclama-st', crypto.createHash('sha1').update(path.resolve(fisier)).digest('hex').slice(0, 12));
const DE = { schita: 1180, compas: 1130, lumina: 1180, oferta: 1180, plansa: 1100 };
// cum se așază filmarea pe ecran: „subiect” e punctul din filmare care trebuie văzut, „marime” cât de aproape
const asezare = (s, i) => {
  const lat = i.w >= i.h,
    m = s.marime || 1,
    c = s.subiect || [0.5, 0.5];
  if (s.tip === 'beat') return { inalt: 1920 * Math.max(1, m), centru: c, fy: s.linie || 1120, sus: 460, liber: true };
  if (s.tip === 'macheta')
    return lat
      ? { inalt: 1010 * m, centru: c, fy: 660, sus: 420, jos: 200 }
      : { inalt: 1920 * Math.max(1, m), centru: c, fy: 660, sus: 420, jos: 200 };
  return { inalt: (lat ? 1420 : 1920) * m, centru: c, fy: s.linie || DE[s.tip] };
};

const cl0 = (v, max) => Math.max(0, Math.min(v, max));
export async function pregateste(fisier, { spune = () => {} } = {}) {
  const P = JSON.parse(fs.readFileSync(fisier, 'utf8')),
    dir = path.dirname(path.resolve(fisier)),
    L = lucru(fisier),
    S = P.scene;
  const { er, av } = verifica(P, dir);
  if (er.length) throw new Error('Planul are de corectat:\n- ' + er.join('\n- '));
  fs.mkdirSync(L, { recursive: true });
  let muz = null,
    q = null,
    bataie = 60 / (P.bpm || 117);
  if (P.muzica) {
    muz = path.resolve(dir, P.muzica);
    if (!fs.existsSync(muz)) throw new Error(`Nu găsesc muzica „${P.muzica}”.`);
    q = ritm(muz, { bpm: P.bpm });
    bataie = q.bataie;
    spune(`Muzica: ${q.bpm} bătăi pe minut, pornește de la ${(P.start ?? q.start).toFixed(1)} s.`);
  }
  let t = 0;
  const sc = S.map((s) => {
    // „beat”: fiecare filmare ține o bătaie; la piesele lente, o jumătate
    const cadre = s.tip === 'beat' ? s.cadre.map((c) => ({ ...c, batai: c.batai || (bataie > 0.55 ? 0.5 : 1) })) : null;
    if (cadre) {
      let q = 0;
      for (const c of cadre) {
        Object.assign(c, { t0: q * bataie, dur: c.batai * bataie });
        q += c.batai;
      }
      s = { ...s, cadre, batai: q };
    }
    if (s.tip === 'aproape') {
      // fiecare detaliu ține un număr întreg de bătăi, cam 0,9 s: destul cât să-l vezi, tăiat fix pe muzică
      let q = 0;
      const detalii = s.detalii.map(([x, y, z = 2.4, b]) => {
        const n = b || Math.max(1, Math.round(0.9 / bataie)),
          o = { loc: [x, y, z], t0: q * bataie, dur: n * bataie };
        q += n;
        return o;
      });
      s = { ...s, detalii, batai: q };
    }
    const batai = s.batai || Math.max(3, Math.round(TIPURI[s.tip] / bataie)),
      dur = s.tip === 'final' ? s.dur || TIPURI.final : batai * bataie;
    const o = { ...s, t0: t, dur, batai: s.tip === 'final' ? undefined : batai };
    t += dur;
    return o;
  });
  // scenele legate între ele folosesc aceeași bucată de filmare, scoasă o singură dată
  const cap = [];
  sc.forEach((s, k) => {
    if (s.tip === 'final' || s.tip === 'beat' || PRODUS.test(s.tip)) return;
    if (s.continua && cap.at(-1)) cap.at(-1).push(k);
    else cap.push([k]);
  });
  await Promise.all(
    cap.map(async (G) => {
      const s0 = sc[G[0]],
        f = path.resolve(dir, s0.film),
        tot = G.reduce((a, k) => a + sc[k].dur, 0),
        i = info(f),
        poza = POZA.test(f),
        linii = G.some((k) => /schita|compas/.test(sc[k].tip)),
        viteza = s0.viteza || 1;
      let de = s0.de || 0;
      const trebuie = tot * viteza * (i.fps > 40 ? 1 : 30 / i.fps);
      if (!poza && i.dur && de + trebuie > i.dur + 0.05) {
        const nou = Math.max(0, i.dur - trebuie);
        av.push(
          `„${s0.film}” se termină prea repede de la secunda ${de}: am pornit de la ${nou.toFixed(1)}${nou === 0 && trebuie > i.dur ? ', iar ultimul cadru rămâne pe loc' : ''}.`,
        );
        de = nou;
      }
      const o = await scoate({ film: f, de, dur: tot, iesire: `${L}/${G[0]}`, linii, viteza });
      let dupa = 0;
      const a0 = asezare(s0, o);
      for (const k of G) {
        const s = sc[k],
          a = k === G[0] || s.subiect || s.marime ? asezare({ ...s0, ...s }, o) : { ...a0, fy: s.tip === 'macheta' ? 660 : a0.fy };
        s.film = { ...a, pal: P.paleta ? 1 : 0, dir: `/l/${G[0]}`, w: o.w, h: o.h, n: o.n, dupa, tot, ...(s.lumina ? { lumina: s.lumina } : {}) };
        delete s.lumina;
        dupa += s.dur;
      }
    }),
  );
  await Promise.all(
    sc.flatMap((s, k) =>
      (s.tip === 'beat' ? s.cadre : []).map(async (c, j) => {
        const f = path.resolve(dir, c.film),
          i = info(f),
          viteza = c.viteza || 1,
          de = POZA.test(f) ? 0 : cl0(c.de || 0, i.dur - c.dur * viteza),
          o = await scoate({ film: f, de, dur: c.dur, iesire: `${L}/${k}-${j}`, viteza });
        c.film = {
          ...asezare({ ...c, tip: 'beat' }, o),
          pal: P.paleta ? 1 : 0,
          dir: `/l/${k}-${j}`,
          w: o.w,
          h: o.h,
          n: o.n,
          tot: c.dur,
          ...(c.lumina ? { lumina: c.lumina } : {}),
        };
      }),
    ),
  );
  // stilul „produs”: fiecare poză e pregătită o singură dată, chiar dacă apare în mai multe scene
  const poze = new Map();
  for (const [k, s] of sc.entries())
    if (PRODUS.test(s.tip)) {
      const f = path.resolve(dir, filmul(S, k).film);
      if (!poze.has(f))
        poze.set(f, { ...(await pregatestePoza(f, `${L}/p${poze.size}`, { loc: filmul(S, k).loc, spune })), dir: `/l/p${poze.size}` });
      const { urma, ...m } = poze.get(f),
        q = { ...m, ...(s.lumina ? { lumina: s.lumina } : {}), ...(s.stins != null ? { stins: s.stins } : {}) };
      s.poza = q;
      delete s.film;
      if (s.tip === 'aproape')
        for (const { loc } of s.detalii) {
          const max = +(1.6 / Math.max(1080 / m.w, 1920 / m.h)).toFixed(1); // peste atât, poza nu mai are amănunte de arătat
          if (loc[2] > max) {
            av.push(
              `Poza are ${m.original[0]}×${m.original[1]}: la mărimea ${loc[2]} iese neclară, am lăsat ${Math.max(1, max)}. Cu o poză mai mare se vede mai bine.`,
            );
            loc[2] = Math.max(1, max);
          }
        }
    }
  // planșa cu multe cadre: ia cadre din toate filmările planului, cu cel ales în mijloc
  for (const s of sc)
    if (s.tip === 'plansa') {
      const { planse } = await import('./cadre.mjs');
      const F = [...new Set([...(s.din || []), ...S.map((z) => z.film).filter(Boolean)])].map((f) => path.resolve(dir, f));
      s.ales = 4;
      s.cadre = (await planse(F, 12, `${L}/planse`, { ales: s.ales, primul: `${L}/${s.film.dir.slice(3)}/f/0001.jpg` })).map((n) => `/l/planse/${n}`);
    }
  const plan = { dur: t, bataie, semn: P.semn !== false, ...(P.nume ? { nume: curat(P.nume) } : {}), scene: sc };
  fs.writeFileSync(`${L}/plan.json`, JSON.stringify(plan));
  return { plan, L, muzica: muz, start: P.start ?? q?.start ?? 0, av, dir };
}
export const citit = (P) =>
  P.scene
    .map((s) =>
      s.tip === 'oferta'
        ? [s.titlu, s.rand, s.buton].filter(Boolean).map(curat).join(' · ')
        : s.tip === 'afis'
          ? [s.text, s.rand].filter(Boolean).map(curat).join(' · ')
          : s.tip === 'final'
            ? s.nume
              ? curat(s.nume)
              : 'S&T'
            : curat(s.text),
    )
    .filter(Boolean)
    .join(' / ');
