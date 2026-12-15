// Meniul London Coffee Pub: cuprins, capitole, căutare, fișa produsului, tema zi/seară, chemarea ospătarului și nota.
(function () {
"use strict";
/* ---- setări ---- */
var CFG = {
  api: "/api/chemare",                               /* serverul (worker/index.js) trimite mai departe la telefonul de la bar */
  review: "https://www.google.com/maps/search/?api=1&query=London%20Coffee%20Pub%20Salonta",
  cooldown: 120000                                   /* aceeași cerere de la aceeași masă: o dată la 2 minute */
};
var TABLES = { i: { n: 7, l: "Masa" }, t: { n: 6, l: "Terasa, masa" } };   /* la fel în worker/index.js */
var PAIR = { cafea: ["Croissante"], ceai: ["Croissante"], gustari: ["Cappuccino", "Latte"] };   /* „merge bine cu” */
/* cei 14 alergeni din Regulamentul UE 1169/2011; în menu.js se scriu cu cheile din stânga (al: ["lapte"]) */
var ALERGENI = { gluten: "gluten", crustacee: "crustacee", oua: "ouă", peste: "pește", arahide: "arahide", soia: "soia", lapte: "lapte",
  nuci: "fructe cu coajă lemnoasă", telina: "țelină", mustar: "muștar", susan: "susan", sulfiti: "dioxid de sulf și sulfiți", lupin: "lupin", moluste: "moluște" };
var M = window.LONDON_MENU || { categorii: [] };
var demo = /[?&]demo=1(&|$)/.test(location.search);   /* ?demo=1: arăți meniul cuiva fără să suni la bar */
var ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI"];

function $(id) { return document.getElementById(id); }
function h(tag, attrs) {
  var el = document.createElement(tag);
  if (attrs) Object.keys(attrs).forEach(function (k) { var v = attrs[k]; if (v == null || v === false) return;
    if (k === "class") el.className = v; else if (k === "text") el.textContent = v; else if (k.slice(0, 2) === "on") el.addEventListener(k.slice(2), v); else el.setAttribute(k, v === true ? "" : v); });
  for (var i = 2; i < arguments.length; i++) add(el, arguments[i]);
  return el;
}
function add(el, c) { if (c == null || c === false) return; if (Array.isArray(c)) { c.forEach(function (x) { add(el, x); }); return; } el.append(c.nodeType ? c : document.createTextNode(String(c))); }
function store(kind) { var s = null; try { s = window[kind]; s.setItem("_t", "1"); s.removeItem("_t"); } catch (e) { s = null; } return {
  get: function (k) { try { return s ? s.getItem("lp-" + k) : null; } catch (e) { return null; } },
  set: function (k, v) { try { if (s) s.setItem("lp-" + k, v); } catch (e) {} } }; }
var ls = store("localStorage"), ss = store("sessionStorage");
function norm(s) { return String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); }
var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
function pl(n) { return n === 1 ? "1 sortiment" : (n % 100 >= 20 || (n >= 20 && n % 100 === 0) ? n + " de sortimente" : n + " sortimente"); }
function two(n) { return (n < 10 ? "0" : "") + n; }
function cap(s) { return s ? s[0].toUpperCase() + s.slice(1) : s; }

/* poze: lazy, apar lin când s-au încărcat; „mic” = varianta de 192 px pentru pozele rotunde */
function pic(key, cls, eager, small) {
  var el = document.createElement("img");
  el.className = "lz" + (cls ? " " + cls : ""); el.alt = ""; el.decoding = "async"; el.width = el.height = small ? 192 : 560;
  el.setAttribute("loading", eager ? "eager" : "lazy");
  el.addEventListener("load", function () { el.classList.add("ok"); });
  el.addEventListener("error", function () { el.classList.add("ok"); el.style.visibility = "hidden"; });
  el.src = "img/" + (small ? "m/" : "") + key + ".webp";
  return el;
}
var ICONS = {
  panini: '<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 35c0-9 11-15 25-15s25 6 25 15"/><path d="M7 35h50v4c0 3-2 5-5 5H12c-3 0-5-2-5-5z"/><path d="M10 44c2 4 6 6 11 6h22c5 0 9-2 11-6"/><path d="M20 27l5-4M30 26l5-4M40 27l5-4"/></svg>',
  sandvis: '<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 22c0-5 10-9 24-9s24 4 24 9v2H8z"/><path d="M6 30c4-3 8 3 13 0s8 3 13 0 8 3 13 0 9 3 13 0"/><path d="M9 36h46"/><path d="M8 42h48v3c0 3-2 5-5 5H13c-3 0-5-2-5-5z"/></svg>'
};
function svg(str) { var s = h("span"); s.innerHTML = str; return s.firstChild; }
function icon(k) { return svg(ICONS[k] || ICONS.sandvis); }
var X_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
var BELL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 16h12l-1.5-2V10a4.5 4.5 0 0 0-9 0v4z"/><path d="M10 19a2 2 0 0 0 4 0"/></svg>';
/* prețul apare doar ca număr; că e în lei scrie o dată, sus în cuprins și jos în subsol */
function price(p) { return p != null ? h("span", { class: "pr", text: String(p) }) : h("span", { class: "pr na", text: "Preț la cerere" }); }
function lei(p) { return p != null ? ", " + p + " lei" : ", preț la cerere"; }

/* ---- tema zi / seară (theme.js o alege înainte să apară pagina) ---- */
var TH = window.LondonTheme, root = document.documentElement, modeBtn = $("mode");
function modeLabel() { var d = TH.get() === "dark"; modeBtn.setAttribute("aria-label", d ? "Treci pe tema de zi" : "Treci pe tema de seară"); modeBtn.title = d ? "Tema de zi" : "Tema de seară"; }
var vtBusy = false;
function switchTheme(t, from) {
  if (TH.get() === t || vtBusy) return;
  var go = function () { if (from) TH.choose(t); else TH.apply(t); modeLabel(); };
  if (!document.startViewTransition || reduced || document.hidden || document.body.classList.contains("intro-on")) { go(); return; }
  var cls = from ? "vt-c" : "vt-f"; root.classList.add(cls); vtBusy = true;
  var vt = document.startViewTransition(go), end = function () { root.classList.remove(cls); vtBusy = false; };
  vt.ready.then(function () {
    if (!from) return;
    var r = Math.hypot(Math.max(from.x, innerWidth - from.x), Math.max(from.y, innerHeight - from.y)), at = "px at " + from.x + "px " + from.y + "px)";
    root.animate({ clipPath: ["circle(0" + at, "circle(" + r + at] }, { duration: 560, easing: "cubic-bezier(.4,0,.2,1)", pseudoElement: "::view-transition-new(root)" });
  }).catch(function () {});
  vt.finished.then(end, end);
}
if (TH) {
  modeLabel();
  modeBtn.addEventListener("click", function () {
    var r = modeBtn.getBoundingClientRect();
    switchTheme(TH.get() === "dark" ? "light" : "dark", { x: Math.round(r.left + r.width / 2), y: Math.round(r.top + r.height / 2) });
  });
  /* la apus (sau când telefonul trece singur pe întunecat) meniul se schimbă lin, dacă n-ai ales tu altă temă */
  var follow = function () { if (!TH.chosen() && $("scrim").hidden) switchTheme(TH.auto()); };
  setInterval(follow, 60000);
  document.addEventListener("visibilitychange", function () { if (!document.hidden) follow(); });
  try { var mq = window.matchMedia("(prefers-color-scheme: dark)"); if (mq.addEventListener) mq.addEventListener("change", follow); else mq.addListener(follow); } catch (e) {}
} else modeBtn.hidden = true;

/* ---- masa (din codul QR: ?masa=i3 sau ?masa=t2) ---- */
var params = new URLSearchParams(location.search);
if (params.get("verifica") === "1") document.body.classList.add("review");
function validTable(t) { var m = /^([it])(\d{1,2})$/.exec(String(t || "").toLowerCase()); return m && +m[2] >= 1 && +m[2] <= TABLES[m[1]].n ? m[1] + (+m[2]) : null; }
function tableLabel(t) { return TABLES[t[0]].l + " " + t.slice(1); }
var table = validTable(params.get("masa")) || validTable(ss.get("masa"));
if (table) ss.set("masa", table);
function showTable() {
  $("tableTxt").textContent = table ? tableLabel(table) : "Alege masa";
  $("helloK").textContent = table ? tableLabel(table) + (table[0] === "i" ? " · Interior" : "") : "London Coffee Pub · Salonta";
}

/* ---- ora din zi: salutul, recomandările și bula evidențiată ---- */
var hr = new Date().getHours();
var mood = hr < 11 ? { g: "Bună dimineața", s: "Cafeaua e gata.", cat: "cafea", key: "dimineata", when: "dimineața asta" }
  : hr < 18 ? { g: "Bună ziua", s: "O cafea bună sau un ceai cald?", cat: "cafea", key: "zi", when: "după-amiaza asta" }
  : { g: "Bună seara", s: "Cocktailurile te așteaptă.", cat: "cocktail", key: "seara", when: "seara asta" };
$("helloH").textContent = mood.g + ".";

/* ---- intrarea: sticla 3D; bulele cu categoriile ies din sticlă și devin iconițele din bara de sus ---- */
var secs = [];
function runIntro() {
  var intro = $("intro"); if (!intro) return;
  $("greet").textContent = mood.g; $("greetSub").textContent = mood.s;
  if (ss.get("intro") === "1") { intro.remove(); document.body.classList.add("ready"); return; }
  document.body.classList.add("lock", "intro-on");
  if (TH) TH.chrome("#0B0907");
  var finished = false, faded = false, ctl = null, bubbles = [];
  function cleanup() {
    if (ctl) ctl.stop(); intro.remove(); bubbles.forEach(function (b) { b.remove(); });
    document.body.classList.remove("lock", "intro-on");
    document.querySelectorAll(".tab.land").forEach(function (t) { t.classList.remove("land"); });
    if (TH) TH.chrome(TH.color());
    window.scrollTo(0, 0); revealNow();
  }
  function done() {
    if (finished) return; finished = true; ss.set("intro", "1");
    if (faded) { cleanup(); return; }
    document.body.classList.add("ready"); intro.classList.add("fade");
    setTimeout(cleanup, reduced ? 0 : 460);
  }
  function fallback() { setTimeout(done, 900); }
  $("skip").addEventListener("click", function (e) { e.stopPropagation(); done(); });
  if (reduced || !window.LondonIntro) { fallback(); return; }

  /* bulele ies din gura sticlei și urcă într-un fagure; categoria momentului e în centru, puțin mai mare */
  function spawn(origin) {
    if (finished) return;
    var cats = M.categorii.filter(function (c) { return c.id !== mood.cat; }).concat(M.categorii.filter(function (c) { return c.id === mood.cat; }));
    var W = innerWidth, H = innerHeight, n = cats.length;
    var size = Math.round(Math.min(88, (W - 44) / 4.05)), step = size + 9, rows = [], left = n, r = 0;
    while (left > 0) { var k = Math.min(left, r % 2 ? 4 : 3); rows.push(k); left -= k; r++; }
    var rowH = step * 0.87, span = (rows.length - 1) * rowH;
    var cy = Math.max(Math.min(H * 0.4, origin.y - 120 - span / 2), 138 + span / 2);  /* deasupra gurii sticlei, sub antet */
    var slots = [];
    rows.forEach(function (k, ri) { for (var j = 0; j < k; j++) slots.push([W / 2 + (j - (k - 1) / 2) * step, cy - span / 2 + ri * rowH]); });
    var mid = Math.floor(rows.length / 2), midStart = rows.slice(0, mid).reduce(function (a, b) { return a + b; }, 0), center = midStart + Math.floor((rows[mid] - 1) / 2);
    var order = slots.map(function (_, i) { return i; }).filter(function (i) { return i !== center; }); order.push(center);
    cats.forEach(function (c, i) {
      var sl = slots[order[i]], isNow = c.id === mood.cat, sc = isNow ? 1.14 : 1;
      var glass = h("i"), img = h("img", { src: "img/t/" + c.tab + ".webp", alt: "", decoding: "async" }), lbl = h("b", { text: c.titlu });
      if (c.titlu.length > 9) lbl.style.fontSize = "13.5px";
      var b = h("div", { class: "cb" + (isNow ? " now" : ""), "data-id": c.id, "aria-hidden": "true" }, glass, img, lbl);
      b.style.width = b.style.height = size + "px"; b.style.margin = (-size / 2) + "px 0 0 " + (-size / 2) + "px";
      b._x = sl[0]; b._y = sl[1]; b._s = sc; b._size = size; b._glass = glass; b._img = img; b._lbl = lbl;
      document.body.append(b); bubbles.push(b);
      b.animate([{ transform: "translate(" + origin.x + "px," + origin.y + "px) scale(.2)", opacity: 0 }, { opacity: 1, offset: .3 },
        { transform: "translate(" + sl[0] + "px," + sl[1] + "px) scale(" + sc + ")", opacity: 1 }],
        { duration: 560, delay: i * 28, easing: "cubic-bezier(.3,1.3,.5,1)", fill: "both" });
    });
    setTimeout(toTabs, 560 + (n - 1) * 28 + 120);
  }
  /* fiecare bulă zboară în bara de sus și se micșorează exact peste poza categoriei ei */
  function toTabs() {
    if (finished) return;
    faded = true; document.body.classList.add("ready"); intro.classList.add("fade");
    var end = 0, dur = 520;
    bubbles.forEach(function (b, i) {
      var tab = document.querySelector('.tab[data-id="' + b.getAttribute("data-id") + '"]'); if (!tab) return;
      var r = (tab.querySelector("img") || tab).getBoundingClientRect(), s = r.width / b._size;
      var delay = b.classList.contains("now") ? (bubbles.length - 1) * 22 + 60 : i * 22, o = { duration: dur, delay: delay, fill: "both" };
      b.animate([{ transform: "translate(" + b._x + "px," + b._y + "px) scale(" + b._s + ")" }, { transform: "translate(" + (r.left + r.width / 2) + "px," + (r.top + r.height / 2) + "px) scale(" + s + ")" }],
        { duration: dur, delay: delay, easing: "cubic-bezier(.55,0,.2,1)", fill: "both" });
      b._lbl.animate([{ opacity: 1 }, { opacity: 0, offset: .3 }, { opacity: 0 }], o);
      b._img.animate([{ opacity: 0 }, { opacity: 0, offset: .4 }, { opacity: 1, offset: .85 }, { opacity: 1 }], o);
      b._glass.animate([{ opacity: 1 }, { opacity: 1, offset: .5 }, { opacity: 0 }], o);
      setTimeout(function () { tab.classList.add("land"); }, delay + dur - 60);
      setTimeout(function () { b.style.visibility = "hidden"; }, delay + dur + 220);
      end = Math.max(end, delay + dur + 240);
    });
    setTimeout(done, end);
  }
  ctl = window.LondonIntro.start({ root: intro, hint: $("hint"), skip: $("skip"), table: table ? tableLabel(table) : null, clock: window.__lpClock,
    onReady: function () { requestAnimationFrame(function () { $("pre").classList.add("off"); }); },
    onOpen: function () { $("skip").classList.add("off"); },
    onBubbles: spawn, fallback: fallback });
  setTimeout(function () { if (!finished && $("pre") && !$("pre").classList.contains("off")) $("pre").classList.add("off"); }, 5000);
}

/* ---- meniul: cuprins, apoi capitole numerotate ---- */
var tabs = $("tabs"), menu = $("menu"), toc = $("toc"), ITEMS = [], BYNAME = {};
function reg(el, pr, cat, grp) {
  var it = { el: el, pr: pr, cat: cat, grp: grp || null, s: norm([pr.n, pr.d, pr.t, cat.titlu, grp && grp.titlu].join(" ")) };
  ITEMS.push(it); BYNAME[pr.n] = it; return it;
}
function note(pr) { return pr.nota ? h("span", { class: "chk", text: "De verificat: " + pr.nota }) : null; }
/* un rând: poza rotundă, numele și prețul pe aceeași linie, dedesubt descrierea */
function row(pr, cat, grp) {
  var b = h("button", { type: "button", class: "row item", "aria-label": pr.n + lei(pr.p) },
    h("span", { class: "md" + (pr.img ? "" : " ico") }, pr.img ? pic(pr.img, null, false, true) : icon(pr.icon)),
    h("span", { class: "rb" },
      h("span", { class: "r1" }, h("span", { class: "cn", text: pr.n }), price(pr.p)),
      pr.t ? h("span", { class: "ct", text: pr.t }) : null,
      pr.d ? h("span", { class: "cd", text: pr.d }) : null,
      pr.q ? h("span", { class: "cq", text: pr.q }) : null,
      pr.v ? h("span", { class: "cv" }, pr.v.map(function (x) { return h("span", null, x[0], h("b", { text: String(x[1]) })); })) : null,
      note(pr)));
  var li = h("li", null, b), it = reg(li, pr, cat, grp);
  b.addEventListener("click", function () { openItem(it); });
  return li;
}
/* spirtoase: doar text, numele în stânga, prețul în dreapta */
function line(pr, cat, grp) {
  var b = h("button", { type: "button", class: "ln1 item", "aria-label": pr.n + lei(pr.p) }, h("span", { class: "gn", text: pr.n }), pr.q ? h("span", { class: "cq", text: pr.q }) : null, price(pr.p));
  var li = h("li", null, b, note(pr)), it = reg(li, pr, cat, grp);
  b.addEventListener("click", function () { openItem(it); });
  return li;
}
function group(g, cat) {
  var lis = g.produse.map(function (pr) { return line(pr, cat, g); });
  var d = h("div", { class: "grp" }, h("div", { class: "gh" }, h("span", { class: "md" }, pic(g.img, null, false, true)), h("h3", { text: g.titlu })), h("ul", { class: "lines" }, lis));
  d._items = lis; return d;
}
/* răcoritoare: o linie pe marcă; aromele sunt butoane („Fanta portocale” devine „Portocale” sub „Fanta”);
   prețul stă lângă marcă dacă e același la toate */
function flavour(n, g) {
  var b = g.titlu.split(" ")[0] + " ", whole = g.titlu + " ";
  var rest = n.indexOf(whole) === 0 ? n.slice(whole.length) : n.indexOf(b) === 0 ? n.slice(b.length) : n;
  return cap(rest);
}
function brand(g, cat) {
  var same = g.produse.every(function (p) { return p.p === g.produse[0].p; }), first = g.produse[0];
  var chips = g.produse.map(function (pr) {
    var b = h("button", { type: "button", class: "fl1 item", "aria-label": pr.n + lei(pr.p) }, flavour(pr.n, g), same ? null : price(pr.p));
    var it = reg(b, pr, cat, g); b.addEventListener("click", function () { openItem(it); });
    return b;
  });
  var li = h("li", null, h("div", { class: "br" },
    h("span", { class: "md" + (first.img ? "" : " ico") }, first.img ? pic(first.img, null, false, true) : icon()),
    h("div", { class: "rb" }, h("div", { class: "r1" }, h("h3", { text: g.titlu }), same ? price(first.p) : null), h("div", { class: "fl" }, chips))));
  li._items = chips; return li;
}
M.categorii.forEach(function (c, ci) {
  var count = 0, groups = [], body;
  if (c.stil === "grupuri") body = h("div", { class: "grps" }, c.grupuri.map(function (g) { count += g.produse.length; var d = group(g, c); groups.push(d); return d; }));
  else if (c.stil === "mic") body = h("ul", { class: "brands" }, c.grupuri.map(function (g) { count += g.produse.length; var d = brand(g, c); groups.push(d); return d; }));
  else {
    body = h("ul", { class: "rows" });
    if (c.produse) c.produse.forEach(function (pr) { count++; body.append(row(pr, c, null)); });
    else c.grupuri.forEach(function (g) { g.produse.forEach(function (pr) { count++; body.append(row(pr, c, g)); }); });
  }
  var num = ROMAN[ci] || String(ci + 1);
  var sec = h("section", { class: "sec", id: "s-" + c.id, "aria-labelledby": "h-" + c.id },
    h("header", { class: "ch rv" },
      h("p", { class: "ck" }, h("span", { class: "rn", text: num }), h("span", { class: "ln", "aria-hidden": "true" }), h("span", { class: "bk", text: pl(count) })),
      h("h2", { id: "h-" + c.id, text: c.titlu }),
      c.sub ? h("p", { class: "cs", text: c.sub }) : null),
    h("div", { class: "bn rv" }, pic(c.img)),
    body,
    c.extra ? h("div", { class: "extra" }, h("h3", { text: c.extra.titlu }), c.extra.text ? h("p", { text: c.extra.text }) : null, h("div", { class: "chips" }, c.extra.lista.map(function (x) { return h("span", { text: x }); }))) : null,
    c.nota ? h("p", { class: "chk", text: "De verificat: " + c.nota }) : null);
  sec._cat = c; sec._bk = sec.querySelector(".bk"); sec._groups = groups; secs.push(sec); menu.append(sec);
  function go() { var t = $("s-" + c.id); if (t) t.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "start" }); }
  var tb = h("button", { type: "button", class: "tab", "data-id": c.id }, pic("t/" + c.tab, null, true), c.titlu);
  tb.addEventListener("click", go);
  sec._tab = tb; tabs.append(tb);
  var tc = h("button", { type: "button", "aria-label": c.titlu + ", " + pl(count) }, h("span", { class: "rn", "aria-hidden": "true", text: num }), h("span", { class: "tn", text: c.titlu }), h("span", { class: "tc", "aria-hidden": "true", text: String(count) }));
  tc.addEventListener("click", go);
  sec._toc = h("li", null, tc); sec._tc = tc; toc.append(sec._toc);
});

/* recomandările casei */
var picks = $("picks"), PICKS = [];
$("picksS").textContent = "Alese pentru " + mood.when;
((M.recomandari || {})[mood.key] || []).forEach(function (n, i) {
  var it = BYNAME[n]; if (!it || !it.pr.img) return;
  var pr = it.pr;
  var b = h("button", { type: "button", class: "pk", "aria-label": pr.n + lei(pr.p) },
    pic(pr.img, null, i < 2), h("span", { class: "no", text: "Nº " + two(i + 1) }),
    h("span", { class: "pt" }, h("span", { class: "k", text: it.cat.titlu }), h("span", { class: "n", text: pr.n }), pr.t ? h("span", { class: "t", text: pr.t }) : null,
      h("span", { class: "pp" + (pr.p == null ? " na" : ""), text: pr.p != null ? String(pr.p) : "La cerere" })));
  b.addEventListener("click", function () { openItem(it); });
  b._it = it; PICKS.push(b); picks.append(b);
});

/* modul de verificare pentru proprietar (?verifica=1): ce date mai lipsesc */
if (document.body.classList.contains("review")) {
  var miss = function (f) { return ITEMS.filter(function (it) { return it.pr[f] == null; }).length; };
  $("tocW").before(h("p", { class: "chk", text: "Mod verificare. Din " + ITEMS.length + " produse lipsesc: cantitatea (ml sau g) la " + miss("q") + ", alergenii la " + miss("al") + ", prețul la " + miss("p") + ". Notele roșii arată ce mai e de confirmat." }));
}

/* căutare și filtrul fără alcool */
var noAlc = false;
function filter() {
  var words = norm($("q").value).split(/\s+/).filter(Boolean), any = 0, cats = 0;
  ITEMS.forEach(function (it) { it.el.hidden = (noAlc && it.cat.alcool) || !words.every(function (w) { return it.s.indexOf(w) >= 0; }); });
  secs.forEach(function (sec) {
    sec._groups.forEach(function (g) { g.hidden = g._items.every(function (x) { return x.hidden; }); });
    var n = 0; ITEMS.forEach(function (it) { if (it.cat === sec._cat && !it.el.hidden) n++; });
    var ex = sec.querySelector(".extra"); if (ex) ex.hidden = words.length > 0;
    sec._bk.textContent = words.length ? (n === 1 ? "1 rezultat" : n + " rezultate") : pl(n);
    sec._tc.querySelector(".tc").textContent = String(n); sec._tc.setAttribute("aria-label", sec._cat.titlu + ", " + pl(n));
    sec.hidden = n === 0; sec._tab.hidden = n === 0; sec._toc.hidden = n === 0;
    if (n) cats++; any += n;
  });
  toc.style.setProperty("--rows", String(Math.max(1, Math.ceil(cats / 2))));
  $("tocW").hidden = words.length > 0 || any === 0;
  var vis = 0; PICKS.forEach(function (b) { b.hidden = noAlc && b._it.cat.alcool; if (!b.hidden) vis++; });
  $("picksW").hidden = words.length > 0 || vis === 0;
  $("empty").hidden = any > 0;
  revealNow();
}
$("q").addEventListener("input", filter);
$("q").addEventListener("keydown", function (e) { if (e.key === "Enter") this.blur(); });
$("fa").addEventListener("click", function () { noAlc = !noAlc; this.setAttribute("aria-pressed", noAlc ? "true" : "false"); filter(); });

/* bara de categorii urmărește capitolul de pe ecran */
function headerH() { return $("hd").getBoundingClientRect().height; }
function setHd() { document.documentElement.style.setProperty("--hd", Math.round(headerH() + 6) + "px"); }
function current(sec) {
  secs.forEach(function (s) { s._tab.removeAttribute("aria-current"); });
  if (!sec) return;
  var t = sec._tab; t.setAttribute("aria-current", "true");
  var x = t.offsetLeft - (tabs.clientWidth - t.offsetWidth) / 2;
  tabs.scrollTo({ left: Math.max(0, x), behavior: reduced ? "auto" : "smooth" });
}
var ticking = false, lastSec = null;
function onScroll() {
  if (ticking) return; ticking = true;
  requestAnimationFrame(function () {
    ticking = false;
    var line = headerH() + 24, cur = null;
    for (var i = 0; i < secs.length; i++) { if (secs[i].hidden) continue; if (secs[i].getBoundingClientRect().top <= line) cur = secs[i]; else break; }
    if (cur !== lastSec) { lastSec = cur; current(cur); }
  });
}
addEventListener("scroll", onScroll, { passive: true });
addEventListener("resize", function () { setHd(); onScroll(); });

/* titlurile de capitol și pozele lor apar lin la derulare */
var io = null;
if ("IntersectionObserver" in window && !reduced) {
  io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }); }, { rootMargin: "0px 0px -6% 0px" });
  document.querySelectorAll(".rv").forEach(function (el) { io.observe(el); });
} else document.querySelectorAll(".rv").forEach(function (el) { el.classList.add("in"); });
function revealNow() { if (!io) return; var vh = innerHeight; document.querySelectorAll(".rv:not(.in)").forEach(function (el) { var r = el.getBoundingClientRect(); if (r.top < vh && r.bottom > 0) el.classList.add("in"); }); }

/* ---- fereastra de jos ---- */
var scrim = $("scrim"), sheet = $("sheet"), toastT = null, closing = null;
function toast(t) { var el = $("toast"); el.textContent = t; el.classList.add("on"); clearTimeout(toastT); toastT = setTimeout(function () { el.classList.remove("on"); }, 3800); }
function openSheet(children, cls) {
  clearTimeout(closing); scrim.classList.remove("out");
  sheet.className = "sheet" + (cls ? " " + cls : ""); sheet.style.transform = ""; sheet.textContent = ""; add(sheet, children);
  scrim.hidden = false; sheet.scrollTop = 0; document.body.classList.add("lock");
  var f = sheet.querySelector("button, a"); if (f) f.focus({ preventScroll: true });
}
function closeSheet() {
  if (scrim.hidden) return;
  scrim.classList.add("out");
  closing = setTimeout(function () { scrim.hidden = true; scrim.classList.remove("out"); sheet.style.transform = ""; if (!document.body.classList.contains("intro-on")) document.body.classList.remove("lock"); }, reduced ? 0 : 260);
}
scrim.addEventListener("click", function (e) { if (e.target === scrim) closeSheet(); });
document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !scrim.hidden) closeSheet(); });
/* tragi fereastra în jos ca s-o închizi */
(function () {
  var y0 = null, dy = 0;
  sheet.addEventListener("touchstart", function (e) { if (sheet.scrollTop > 0) { y0 = null; return; } y0 = e.touches[0].clientY; dy = 0; }, { passive: true });
  sheet.addEventListener("touchmove", function (e) { if (y0 == null) return; dy = e.touches[0].clientY - y0; if (dy > 0) { sheet.style.transition = "none"; sheet.style.transform = "translateY(" + dy + "px)"; } }, { passive: true });
  sheet.addEventListener("touchend", function () { if (y0 == null) return; sheet.style.transition = ""; if (dy > 110) closeSheet(); else sheet.style.transform = ""; y0 = null; });
})();

function closeBtn() { var b = h("button", { type: "button", class: "x", "aria-label": "Închide", onclick: closeSheet }); b.append(svg(X_ICON)); return b; }
function openItem(it) {
  var pr = it.pr, cat = it.cat, grp = it.grp, im = pr.img || (grp && grp.img);
  var rows = [h("div", { class: "prow" }, h("span", { text: pr.v ? (cat.id === "vin" ? "Sticlă" : "Simplu") : (cat.id === "spirtoase" ? "Porție" : "Preț") }), price(pr.p))];
  (pr.v || []).forEach(function (x) { rows.push(h("div", { class: "prow" }, h("span", { text: cap(x[0]) }), price(x[1]))); });
  /* cantitatea și alergenii (Ordinul ANPC 201/2022): apar când proprietarul le completează în menu.js */
  var facts = [];
  if (pr.q) facts.push(h("span", null, h("small", { text: cat.id === "gustari" ? "Gramaj" : "Cantitate" }), h("b", { text: pr.q })));
  if (pr.al) facts.push(h("span", null, h("small", { text: "Alergeni" }), h("b", { text: pr.al.length ? pr.al.map(function (k) { return ALERGENI[k] || k; }).join(", ") : "fără alergeni majori" })));
  var ask = !pr.q && !pr.al ? "Cantitatea și alergenii îi afli de la ospătar." : !pr.q ? "Cantitatea o afli de la ospătar." : !pr.al ? "Alergenii îi afli de la ospătar." : null;
  var syr = cat.extra && pr.v && /sirop/.test(pr.v[0][0]) ? cat.extra : null;
  var pairs = (PAIR[cat.id] || []).map(function (n) { return BYNAME[n]; }).filter(function (x) { return x && x !== it && !(noAlc && x.cat.alcool); });
  var order = h("button", { type: "button", class: "btn-gold" }); order.append(svg(BELL), document.createTextNode("Cheamă ospătarul să comanzi"));
  order.addEventListener("click", function () { send("call", "", function () { closeSheet(); toast((demo ? "Demo: " : "") + "Am anunțat ospătarul. Vine la " + tableLabel(table).toLowerCase() + " pentru " + pr.n + "."); }, pr.n); });
  openSheet([
    im ? h("div", { class: "dph" }, pic(im, null, true)) : h("div", { class: "dph ico" }, icon(pr.icon)),
    closeBtn(),
    h("div", { class: "db" },
      h("span", { class: "dk", text: cat.titlu + (grp && grp.titlu !== cat.titlu ? " · " + grp.titlu : "") }),
      h("h3", { id: "sheetT", text: pr.n }),
      pr.t ? h("p", { class: "dtg", text: pr.t }) : null,
      pr.d ? h("p", { class: "dd", text: pr.d }) : null,
      facts.length ? h("div", { class: "facts" }, facts) : null,
      h("div", { class: "prices" }, rows),
      ask ? h("p", { class: "ask", text: ask }) : null,
      syr ? h("p", { class: "pl", text: "Siropuri la alegere" }) : null,
      syr ? h("div", { class: "chips" }, syr.lista.map(function (x) { return h("span", { text: x }); })) : null,
      pairs.length ? h("p", { class: "pl", text: "Merge bine cu" }) : null,
      pairs.length ? h("div", { class: "pairs" }, pairs.map(function (x) {
        var b = h("button", { type: "button", class: "pi" }, x.pr.img ? pic(x.pr.img, null, true, true) : null, h("span", null, h("b", { text: x.pr.n }), h("small", { text: x.pr.p != null ? String(x.pr.p) : "Preț la cerere" })), h("span", { class: "arr", "aria-hidden": "true", text: "→" }));
        b.setAttribute("aria-label", x.pr.n + lei(x.pr.p));
        b.addEventListener("click", function () { openItem(x); }); return b; })) : null,
      pr.nota ? h("p", { class: "chk", text: "De verificat: " + pr.nota }) : null,
      cat.nota ? h("p", { class: "chk", text: "De verificat: " + cat.nota }) : null,
      order)
  ], "dt");
}

/* ---- ospătarul și nota ---- */
function pickTable(then) {
  function grid(k) { var out = [h("span", { class: "tl", text: k === "i" ? "Interior" : "Terasă" })]; for (var i = 1; i <= TABLES[k].n; i++) (function (id) { out.push(h("button", { type: "button", "aria-pressed": table === id ? "true" : "false", onclick: function () { table = id; ss.set("masa", id); showTable(); closeSheet(); if (then) setTimeout(then, 280); } }, String(id.slice(1)))); })(k + i); return out; }
  openSheet([h("h3", { id: "sheetT", text: "La ce masă ești?" }), h("p", { text: "Numărul e pe codul de pe masă." }), h("div", { class: "tables" }, grid("i"), grid("t")), h("button", { type: "button", class: "btn-ghost", onclick: closeSheet }, "Închide")]);
}
$("tableBadge").addEventListener("click", function () { pickTable(); });
var busy = false;
function send(kind, how, done, what) {
  if (busy) return;
  if (!table) { pickTable(function () { send(kind, how, done, what); }); return; }
  var key = "cd-" + kind + "-" + table, last = +(ls.get(key) || 0), left = CFG.cooldown - (Date.now() - last);
  if (left > 0) { toast("Am anunțat deja ospătarul. Poți trimite din nou în " + Math.ceil(left / 1000) + " s."); return; }
  var body = JSON.stringify({ masa: table, cerere: kind === "call" ? "ospatar" : "nota", plata: how || null, produs: what || null });
  var bs = [$("callBtn"), $("billBtn")]; bs.forEach(function (b) { b.disabled = true; }); busy = true;
  var go = demo ? Promise.resolve({ ok: true }) : fetch(CFG.api, { method: "POST", headers: { "Content-Type": "application/json" }, body: body });
  go.then(function (r) {
      if (r.ok) { ls.set(key, String(Date.now())); done(); return; }
      if (r.status === 429) { ls.set(key, String(Date.now())); toast("Ospătarul a fost deja anunțat pentru " + tableLabel(table).toLowerCase() + ". Vine imediat."); return; }
      throw r.status;
    })
    .catch(function () { toast("Nu s-a putut trimite. Fă-i semn ospătarului, te rugăm."); })
    .then(function () { busy = false; bs.forEach(function (b) { b.disabled = false; }); });
}
$("callBtn").addEventListener("click", function () {
  send("call", "", function () { toast((demo ? "Demo: " : "") + "Am anunțat ospătarul. Vine la " + tableLabel(table).toLowerCase() + "."); });
});
$("billBtn").addEventListener("click", function () {
  function choose(how) { send("bill", how, function () {
    openSheet([h("span", { class: "okmark", "aria-hidden": "true", text: "✓" }), h("h3", { id: "sheetT", text: "Nota vine imediat" }), h("p", { text: (demo ? "Demo. " : "") + "Ospătarul aduce nota la " + tableLabel(table).toLowerCase() + ", plată " + how + ". Mulțumim că ai fost la London!" }),
      h("a", { class: "btn-gold", href: CFG.review, target: "_blank", rel: "noopener" }, "Lasă-ne o recenzie pe Google"), h("button", { type: "button", class: "btn-ghost", onclick: closeSheet }, "Închide")]);
  }); }
  openSheet([h("h3", { id: "sheetT", text: "Cum plătești?" }), h("p", { text: table ? tableLabel(table) : "Alegi masa la pasul următor." }),
    h("div", { class: "opts2" }, h("button", { type: "button", class: "btn-gold", onclick: function () { choose("card"); } }, "Card"), h("button", { type: "button", class: "btn-gold", onclick: function () { choose("cash"); } }, "Cash")),
    h("button", { type: "button", class: "btn-ghost", onclick: closeSheet }, "Renunț")]);
});
$("rvw").href = CFG.review;

showTable(); filter(); setHd();
var fontsReady = document.fonts && document.fonts.load ? Promise.all([document.fonts.load("600 64px Cinzel"), document.fonts.load("500 32px Inter"), document.fonts.load("600 32px 'Cormorant Garamond'")]).catch(function () {}) : Promise.resolve();
Promise.race([fontsReady, new Promise(function (r) { setTimeout(r, 1500); })]).then(function () { setHd(); runIntro(); });
})();
