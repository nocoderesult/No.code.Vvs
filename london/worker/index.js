// London Coffee Pub pe Cloudflare.
// Fișierele din public/ (meniul) sunt servite direct de Cloudflare; aici ajung doar cererile
// care nu sunt fișiere: chemarea ospătarului (/api/chemare), verificarea (/api/stare)
// și adresele inexistente (primesc pagina 404).
//
// Chemarea pleacă spre ntfy (aplicația de notificări de pe telefonul de la bar).
// Topicul stă ca secret în Cloudflare (NTFY_TOPIC), nu în browser și nu în GitHub.

const MESE = { i: { n: 7, nume: 'Masa', zona: 'Interior' }, t: { n: 6, nume: 'Terasa, masa', zona: 'Terasă' } };
const PLATI = ['card', 'cash'];
const PRODUS_OK = /^[\p{L}\p{N} '’(),.&+\-–]{1,48}$/u;
const PAUZA_MS = 15_000;      // aceeași cerere de la aceeași masă: cel mult o dată la 15 s (în aplicație, 2 minute)
const MAX_PE_MINUT = 40;      // plafon pentru tot localul, ca o rafală trimisă de cineva să nu inunde telefonul
const ultimele = new Map();   // ținute în memorie, per instanță Cloudflare
let minut = { start: 0, n: 0 };

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/chemare') return chemare(request, env, url);
    if (url.pathname === '/api/stare') return json({ ok: true, chemare: Boolean(env.NTFY_TOPIC), cont: Boolean(env.NTFY_TOKEN) });
    return env.ASSETS.fetch(request);
  },
};

async function chemare(request, env, url) {
  if (request.method !== 'POST') return json({ ok: false, eroare: 'metoda' }, 405, { Allow: 'POST' });

  // doar de pe pagina meniului (browserele trimit Origin la POST)
  const origin = request.headers.get('Origin');
  if (origin && origin !== url.origin) return json({ ok: false, eroare: 'origine' }, 403);

  const text = await request.text();
  if (text.length > 1000) return json({ ok: false, eroare: 'prea-mare' }, 413);
  let d;
  try { d = JSON.parse(text); } catch { return json({ ok: false, eroare: 'format' }, 400); }
  if (!d || typeof d !== 'object') return json({ ok: false, eroare: 'format' }, 400);

  const masa = validMasa(d.masa);
  const cerere = d.cerere === 'ospatar' || d.cerere === 'nota' ? d.cerere : null;
  const plata = d.plata == null || d.plata === '' ? null : PLATI.includes(d.plata) ? d.plata : false;
  const produs = d.produs == null || d.produs === '' ? null : typeof d.produs === 'string' && PRODUS_OK.test(d.produs.trim()) ? d.produs.trim() : false;
  if (!masa || !cerere || plata === false || produs === false) return json({ ok: false, eroare: 'date' }, 400);
  if (cerere === 'nota' && !plata) return json({ ok: false, eroare: 'date' }, 400);

  if (!env.NTFY_TOPIC) return json({ ok: false, eroare: 'neconfigurat' }, 503);

  const acum = Date.now();
  const cheie = masa.id + ':' + cerere;
  if (acum - (ultimele.get(cheie) || 0) < PAUZA_MS) return json({ ok: false, eroare: 'prea-des' }, 429);
  if (acum - minut.start > 60_000) minut = { start: acum, n: 0 };
  if (minut.n >= MAX_PE_MINUT) return json({ ok: false, eroare: 'prea-des' }, 429);

  const titlu = masa.eticheta + ' · ' + (cerere === 'ospatar' ? (produs ? 'Comandă: ' + produs : 'Cheamă ospătarul') : 'Cere nota (' + plata + ')');
  const mesaj = cerere === 'ospatar'
    ? (produs ? 'Clientul vrea să comande: ' + produs + '.' : 'Clientul cheamă ospătarul la masă.')
    : 'Plată: ' + plata + '.';

  const headers = { 'Content-Type': 'application/json' };
  if (env.NTFY_TOKEN) headers.Authorization = 'Bearer ' + env.NTFY_TOKEN;
  let r;
  try {
    r = await fetch((env.NTFY_URL || 'https://ntfy.sh').replace(/\/+$/, '') + '/', {
      method: 'POST',
      headers,
      body: JSON.stringify({
        topic: env.NTFY_TOPIC,
        title: titlu,
        message: mesaj,
        priority: 5,
        tags: [cerere === 'ospatar' ? 'bell' : 'receipt', masa.zona],
      }),
      signal: AbortSignal.timeout(8000),
    });
  } catch (e) {
    console.warn('ntfy indisponibil:', String(e));
    return json({ ok: false, eroare: 'ntfy' }, 502);
  }
  if (!r.ok) {
    // 429 = s-a atins limita zilnică ntfy (250 de mesaje pe zi pe planul gratuit)
    console.warn('ntfy a refuzat:', r.status);
    return json({ ok: false, eroare: 'ntfy' }, 502);
  }

  ultimele.set(cheie, acum);
  minut.n++;
  if (ultimele.size > 200) for (const [k, t] of ultimele) if (acum - t > PAUZA_MS) ultimele.delete(k);
  return json({ ok: true });
}

function validMasa(v) {
  const m = /^([it])(\d{1,2})$/.exec(String(v ?? '').toLowerCase());
  if (!m) return null;
  const z = MESE[m[1]], nr = Number(m[2]);
  if (nr < 1 || nr > z.n) return null;
  return { id: m[1] + nr, eticheta: z.nume + ' ' + nr, zona: z.zona };
}

function json(data, status = 200, extra = {}) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...extra },
  });
}
