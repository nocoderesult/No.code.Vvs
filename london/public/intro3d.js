/* London Coffee Pub: intrarea 3D „Deschide London”.
   Sigla (medalionul de pe gâtul sticlei) -> camera se retrage și arată sticla -> atingi (sau aștepți puțin) ->
   folia se rupe, dopul sare cu blitz, undă aurie, spumă și sclipiri -> bulele cu categoriile ies din sticlă
   (le animă pagina) și devin bara de categorii.
   Ca să curgă lin: shaderele și texturile se pregătesc înainte de primul cadru, particulele sunt câteva
   obiecte mari (nu sute de obiecte mici), nimic nu se alocă în timpul animației, iar pe telefoanele mai
   slabe rezoluția scade singură. */
(function () {
"use strict";
var T3 = window.THREE;

/* ---- timpii intrării (secunde) ---- */
var HOLD = 0.35;     // sigla stă pe ecran cât se stinge sigla din pagină
var REVEAL = 1.3;    // camera se retrage până la sticla întreagă
var AUTO = 1.5;      // fără atingere, sticla se deschide singură după atât
var POP = 0.18;      // de la atingere până sare dopul
var CATS = 0.3;      // de la atingere până ies bulele cu categorii

/* curbe de mișcare, ca în CSS: cubic-bezier(x1, y1, x2, y2) */
function bezier(x1, y1, x2, y2) {
  function A(a, b) { return 1 - 3 * b + 3 * a; } function B(a, b) { return 3 * b - 6 * a; } function C(a) { return 3 * a; }
  function at(t, a, b) { return ((A(a, b) * t + B(a, b)) * t + C(a)) * t; }
  function slope(t, a, b) { return 3 * A(a, b) * t * t + 2 * B(a, b) * t + C(a); }
  return function (x) {
    if (x <= 0) return 0; if (x >= 1) return 1;
    var t = x;
    for (var i = 0; i < 8; i++) { var s = slope(t, x1, x2); if (Math.abs(s) < 1e-6) break; t -= (at(t, x1, x2) - x) / s; }
    if (t < 0 || t > 1) { var lo = 0, hi = 1; t = x; for (var j = 0; j < 20; j++) { if (at(t, x1, x2) < x) lo = t; else hi = t; t = (lo + hi) / 2; } }
    return at(t, y1, y2);
  };
}
var glide = bezier(0.42, 0, 0.12, 1);     // retragerea camerei: pornește hotărât, se așază lung
var swing = bezier(0.3, 0, 0.15, 1);      // camera urcă după dop
function outCubic(t) { return 1 - Math.pow(1 - t, 3); }
function clamp01(t) { return t < 0 ? 0 : t > 1 ? 1 : t; }
function lerp(a, b, t) { return a + (b - a) * t; }
var seed = 7; function rnd() { seed = seed * 16807 % 2147483647; return (seed - 1) / 2147483646; }

/* ---- texturi desenate pe canvas ---- */
var TEX = [];
function canvasTex(w, h, draw, srgb) {
  var c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  var t = new T3.CanvasTexture(c); if (srgb) t.encoding = T3.sRGBEncoding; t.anisotropy = 4; TEX.push(t); return t;
}
function emblem(g, cx, cy, r, gold) {   /* cercul, cele două linii și LONDON, ca pe perete */
  g.strokeStyle = gold; g.fillStyle = gold;
  g.lineWidth = r * 0.028; g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.stroke();
  var lw = r * 1.46, lh = r * 0.034;
  g.fillRect(cx - lw / 2, cy - r * 0.31, lw, lh); g.fillRect(cx - lw / 2, cy + r * 0.27, lw, lh);
  var fs = r * 0.42; g.font = "600 " + fs + "px Cinzel, Georgia, serif"; g.textAlign = "center"; g.textBaseline = "alphabetic";
  var w = g.measureText("LONDON").width, s = Math.min(1, (r * 1.7) / w);
  g.save(); g.translate(cx, cy + fs * 0.33 * s); g.scale(s, s); g.fillText("LONDON", 0, 0); g.restore();
}
function noiseTex() {
  return canvasTex(256, 256, function (g, w, h) {
    var d = g.createImageData(w, h); for (var i = 0; i < d.data.length; i += 4) { var v = 110 + rnd() * 120; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
    g.putImageData(d, 0, 0);
  }, false);
}
function radial(stops, size, srgb) {
  return canvasTex(size || 128, size || 128, function (g, w) {
    var gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
    stops.forEach(function (s) { gr.addColorStop(s[0], s[1]); });
    g.fillStyle = gr; g.fillRect(0, 0, w, w);
  }, srgb);
}
function bubbleTex() {   /* bulă de șampanie: margine luminoasă și o sclipire sus-stânga */
  return canvasTex(128, 128, function (g) {
    var gr = g.createRadialGradient(64, 64, 34, 64, 64, 62);
    gr.addColorStop(0, "rgba(255,240,200,0.03)"); gr.addColorStop(.72, "rgba(255,226,160,0.22)"); gr.addColorStop(.92, "rgba(255,238,196,0.95)"); gr.addColorStop(1, "rgba(255,236,190,0)");
    g.fillStyle = gr; g.beginPath(); g.arc(64, 64, 62, 0, Math.PI * 2); g.fill();
    g.fillStyle = "rgba(255,255,255,.9)"; g.beginPath(); g.ellipse(44, 40, 11, 6, -0.6, 0, Math.PI * 2); g.fill();
  }, false);
}
function starTex() {     /* sclipire în patru raze */
  return canvasTex(128, 128, function (g) {
    var c = 64;
    [[1, 0.09], [0.55, 0.05]].forEach(function (p, i) {
      g.save(); g.translate(c, c); g.rotate(i * Math.PI / 4);
      for (var k = 0; k < 2; k++) {
        var gr = g.createLinearGradient(-c * p[0], 0, c * p[0], 0);
        gr.addColorStop(0, "rgba(255,236,190,0)"); gr.addColorStop(.5, "rgba(255,248,226,1)"); gr.addColorStop(1, "rgba(255,236,190,0)");
        g.fillStyle = gr; g.fillRect(-c * p[0], -c * p[1] / 2, c * p[0] * 2, c * p[1]); g.rotate(Math.PI / 2);
      }
      g.restore();
    });
    var gl = g.createRadialGradient(c, c, 0, c, c, 22); gl.addColorStop(0, "rgba(255,250,235,1)"); gl.addColorStop(1, "rgba(255,220,150,0)");
    g.fillStyle = gl; g.fillRect(0, 0, 128, 128);
  }, false);
}
function ringTex() {     /* unda aurie de la deschidere */
  return canvasTex(256, 256, function (g) {
    var gr = g.createRadialGradient(128, 128, 84, 128, 128, 126);
    gr.addColorStop(0, "rgba(255,226,160,0)"); gr.addColorStop(.62, "rgba(255,232,180,.95)"); gr.addColorStop(.75, "rgba(255,210,130,.45)"); gr.addColorStop(1, "rgba(255,200,120,0)");
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  }, true);
}

/* puncte cu mărime și transparență proprii, desenate într-un singur pas (bule, bokeh, praf, sclipiri) */
function spritePoints(n, tex, opts) {
  opts = opts || {};
  var pos = new Float32Array(n * 3), size = new Float32Array(n), alpha = new Float32Array(n);
  var geo = new T3.BufferGeometry();
  geo.setAttribute("position", new T3.BufferAttribute(pos, 3).setUsage(T3.DynamicDrawUsage));
  geo.setAttribute("size", new T3.BufferAttribute(size, 1).setUsage(T3.DynamicDrawUsage));
  geo.setAttribute("alpha", new T3.BufferAttribute(alpha, 1).setUsage(T3.DynamicDrawUsage));
  var mat = new T3.ShaderMaterial({
    uniforms: { map: { value: tex }, scale: { value: 400 }, tint: { value: new T3.Color(opts.tint || 0xffffff) } },
    vertexShader: "attribute float size; attribute float alpha; uniform float scale; varying float vA;\n" +
      "void main() { vA = alpha; vec4 mv = modelViewMatrix * vec4(position, 1.0);\n" +
      "  gl_PointSize = alpha > 0.0 ? size * scale * projectionMatrix[1][1] / -mv.z : 0.0; gl_Position = projectionMatrix * mv; }",
    fragmentShader: "uniform sampler2D map; uniform vec3 tint; varying float vA;\n" +
      "void main() { vec4 c = texture2D(map, vec2(gl_PointCoord.x, 1.0 - gl_PointCoord.y)); gl_FragColor = vec4(c.rgb * tint, c.a * vA); }",
    transparent: true, depthWrite: false, depthTest: opts.depthTest !== false, blending: T3.AdditiveBlending
  });
  var pts = new T3.Points(geo, mat); pts.frustumCulled = false;
  return { pts: pts, pos: pos, size: size, alpha: alpha, n: n, mat: mat,
    flush: function () { var a = geo.attributes; a.position.needsUpdate = a.size.needsUpdate = a.alpha.needsUpdate = true; } };
}

/* lumina pentru reflexii: un studio întunecat și cald, cu panouri moi (aurul rămâne auriu, nu se albește) */
function studioEnv(renderer, pmrem) {
  var s = new T3.Scene(), junk = [];
  function add(geo, col, k, side) { var m = new T3.Mesh(geo, new T3.MeshBasicMaterial({ color: new T3.Color(col).multiplyScalar(k), side: side || T3.DoubleSide })); junk.push(m); s.add(m); return m; }
  add(new T3.BoxGeometry(24, 14, 24), 0x2a1f16, 0.09, T3.BackSide);
  [[4, 8, -6, 1.5, 4.5, 0xfff0dc, 3.2],     // cheia, stânga-față
   [3, 6, 6, 0.5, 5, 0xffe2bc, 0.9],        // umplere, dreapta-față
   [7, 4, 0, 2.5, 8, 0xffe8c8, 0.5],        // lumină moale din spatele camerei
   [1.2, 9, 5.5, 1, -4, 0xffc27a, 5],       // contur cald, dreapta-spate
   [1, 9, -5.5, 1, -4, 0xffd7a0, 3],        // contur, stânga-spate
   [6, 4, 0, 7, 1, 0xffe8c8, 1.1]           // tavan
  ].forEach(function (q) { var m = add(new T3.PlaneGeometry(q[0], q[1]), q[5], q[6]); m.position.set(q[2], q[3], q[4]); m.lookAt(0, 0.5, 0); });
  var tex = pmrem.fromScene(s, 0.04).texture;
  junk.forEach(function (m) { m.geometry.dispose(); m.material.dispose(); });
  return tex;
}

function lathe(points, segs) {
  var pts = new T3.SplineCurve(points.map(function (p) { return new T3.Vector2(p[0], p[1]); })).getPoints(120);
  return new T3.LatheGeometry(pts, segs || 96);
}

/* profilul sticlei de spumant (rază, înălțime) */
var BOTTLE = [[0, -1.62], [0.36, -1.62], [0.43, -1.57], [0.445, -1.45], [0.445, 0.2], [0.44, 0.42], [0.405, 0.6], [0.33, 0.8], [0.24, 0.97], [0.175, 1.1], [0.152, 1.24], [0.145, 1.45], [0.147, 1.58], [0.158, 1.63], [0.16, 1.68], [0.135, 1.71], [0, 1.715]];
function bottleRadius(y) {
  for (var i = 1; i < BOTTLE.length; i++) if (BOTTLE[i][1] >= y) { var a = BOTTLE[i - 1], b = BOTTLE[i]; return lerp(a[0], b[0], (y - a[1]) / ((b[1] - a[1]) || 1)); }
  return 0.15;
}

function start(o) {
  var root = o.root, clockFn = o.clock || function () { return performance.now(); };
  var W = window.innerWidth, H = window.innerHeight, dpr = Math.min(window.devicePixelRatio || 1, 2);
  var renderer;
  try { renderer = new T3.WebGLRenderer({ antialias: true, powerPreference: "high-performance", stencil: false }); }
  catch (e) { o.fallback(); return null; }
  renderer.setPixelRatio(dpr);
  renderer.setSize(W, H);
  renderer.outputEncoding = T3.sRGBEncoding;
  renderer.toneMapping = T3.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;
  renderer.localClippingEnabled = true;
  renderer.domElement.className = "i3d-canvas";
  root.insertBefore(renderer.domElement, root.firstChild);

  var scene = new T3.Scene(); scene.background = new T3.Color(0x0a0806);
  var pmrem = new T3.PMREMGenerator(renderer);
  scene.environment = studioEnv(renderer, pmrem);
  var camera = new T3.PerspectiveCamera(30, W / H, 0.05, 80);

  /* lumini: cheie caldă care mătură sticla, contur auriu din spate, umplere slabă */
  var key = new T3.DirectionalLight(0xffe3bd, 1.35); key.position.set(-4.5, 4, 5); scene.add(key);
  var rim = new T3.DirectionalLight(0xffc97e, 3.4); rim.position.set(3.5, 2.5, -4); scene.add(rim);
  var rim2 = new T3.DirectionalLight(0xffd9a0, 1.8); rim2.position.set(-3.5, 1, -3); scene.add(rim2);
  scene.add(new T3.AmbientLight(0x2a2018, 0.55));

  /* fundalul: lambriu încălzit de lumină, adâncime cu bokeh și praf auriu în lumină */
  var wallTex = canvasTex(512, 256, function (g, w, h) {
    g.fillStyle = "#0a0806"; g.fillRect(0, 0, w, h);
    for (var x = 0; x < w; x += 32) { var gr = g.createLinearGradient(x, 0, x + 32, 0); gr.addColorStop(0, "#0b0806"); gr.addColorStop(.5, "#2e2016"); gr.addColorStop(1, "#0b0806"); g.fillStyle = gr; g.fillRect(x, 0, 32, h); }
  }, true);
  wallTex.wrapS = wallTex.wrapT = T3.RepeatWrapping; wallTex.repeat.set(10, 2);
  var wall = new T3.Mesh(new T3.PlaneGeometry(40, 16), new T3.MeshBasicMaterial({ map: wallTex, toneMapped: false, color: 0x7a6a5a }));
  wall.position.set(0, 1, -6); scene.add(wall);
  var halo = new T3.Sprite(new T3.SpriteMaterial({ map: radial([[0, "rgba(255,214,150,.62)"], [.22, "rgba(255,190,110,.22)"], [1, "rgba(0,0,0,0)"]], 128, true), blending: T3.AdditiveBlending, depthWrite: false, toneMapped: false }));
  halo.position.set(0.35, 0.25, -3); halo.scale.set(8.2, 8.2, 1); scene.add(halo);
  var shade = new T3.Mesh(new T3.PlaneGeometry(26, 18), new T3.MeshBasicMaterial({ map: radial([[0, "rgba(6,5,4,0)"], [.45, "rgba(6,5,4,0)"], [1, "rgba(6,5,4,.92)"]], 256, true), transparent: true, depthWrite: false, toneMapped: false }));
  shade.position.set(0.2, 0.2, -5.6); scene.add(shade);

  var bokeh = spritePoints(22, radial([[0, "rgba(255,214,160,.45)"], [.78, "rgba(255,206,140,.55)"], [.9, "rgba(255,220,170,.8)"], [1, "rgba(255,200,130,0)"]]), { tint: 0xffd9a8 });
  var bk = [];
  for (var i = 0; i < bokeh.n; i++) bk.push({ x: (rnd() - .5) * 7, y: -2 + rnd() * 6, z: -5 + rnd() * 1.6, s: 0.25 + rnd() * 0.75, a: 0.05 + rnd() * 0.13, sp: 0.04 + rnd() * 0.08, ph: rnd() * 6.28 });
  scene.add(bokeh.pts);
  var dust = spritePoints(46, radial([[0, "rgba(255,240,210,1)"], [.3, "rgba(255,220,160,.5)"], [1, "rgba(0,0,0,0)"]], 64), { tint: 0xffe6b8 });
  var du = [];
  for (i = 0; i < dust.n; i++) du.push({ x: (rnd() - .5) * 4, y: -2.2 + rnd() * 5.2, z: -1.8 + rnd() * 2.8, s: 0.012 + rnd() * 0.028, a: 0.25 + rnd() * 0.5, sp: 0.05 + rnd() * 0.12, ph: rnd() * 6.28 });
  scene.add(dust.pts);

  /* sticla */
  var bottle = new T3.Group(); scene.add(bottle);
  var glass = new T3.MeshPhysicalMaterial({ color: 0x020e07, roughness: 0.08, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.04, envMapIntensity: 1.3, specularIntensity: 1 });
  bottle.add(new T3.Mesh(lathe(BOTTLE, 96), glass));

  /* tejgheaua: lumina caldă reflectată și umbra de sub sticlă */
  var floor = new T3.Mesh(new T3.PlaneGeometry(7, 3.2), new T3.MeshBasicMaterial({ map: canvasTex(256, 128, function (g, w, h) {
    var gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, "rgba(255,200,130,.34)"); gr.addColorStop(.5, "rgba(255,180,110,.08)"); gr.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    var sh = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w * 0.1); sh.addColorStop(0, "rgba(0,0,0,.85)"); sh.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = sh; g.fillRect(0, 0, w, h);
  }, true), transparent: true, depthWrite: false, toneMapped: false }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -1.625; bottle.add(floor);

  var noise = noiseTex(); noise.wrapS = noise.wrapT = T3.RepeatWrapping; noise.repeat.set(3, 3);
  var GOLD = "#D9B566";

  /* eticheta: neagră, cu sigla aurie, „EST. 2026” și masa clientului */
  var LT = 2.5, LH = 1.08, LR = 0.452, LW = 1024, LHpx = Math.round(LW * LH / (LR * LT));
  function spaced(g, txt, x, y, sp) {
    var widths = txt.split("").map(function (ch) { return g.measureText(ch).width; }), total = widths.reduce(function (a, b) { return a + b; }, 0) + sp * (txt.length - 1), cx = x - total / 2;
    g.textAlign = "left"; txt.split("").forEach(function (ch, i) { g.fillText(ch, cx, y); cx += widths[i] + sp; }); g.textAlign = "center";
  }
  function drawLabel(g, w, h, ink, bg, metal) {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.strokeStyle = ink; g.lineWidth = 4; g.strokeRect(31, 31, w - 62, h - 62); g.lineWidth = 1.5; g.strokeRect(43, 43, w - 86, h - 86);
    emblem(g, w / 2, h * 0.43, Math.min(w, h) * 0.255, ink);
    g.fillStyle = ink; g.textAlign = "center";
    g.font = "500 " + Math.round(h * 0.045) + "px Cinzel, Georgia, serif";
    spaced(g, "COFFEE  PUB", w / 2, h * 0.79, h * 0.016);
    g.font = "500 " + Math.round(h * 0.03) + "px Inter, system-ui, sans-serif";
    spaced(g, (o.table ? o.table.toUpperCase() + "  ·  " : "") + "SALONTA  ·  EST. 2026", w / 2, h * 0.86, h * 0.01);
    if (!metal) { g.globalAlpha = .06; for (var i = 0; i < 600; i++) { g.fillStyle = rnd() > .5 ? "#fff" : "#000"; g.fillRect(rnd() * w, rnd() * h, 2, 2); } g.globalAlpha = 1; }
  }
  var labelMap = canvasTex(LW, LHpx, function (g, w, h) { drawLabel(g, w, h, GOLD, "#0e0c0a", false); }, true);
  var labelMetal = canvasTex(LW, LHpx, function (g, w, h) { drawLabel(g, w, h, "#ffffff", "#000000", true); }, false);
  var label = new T3.Mesh(new T3.CylinderGeometry(LR, LR, LH, 96, 1, true, -LT / 2, LT),
    new T3.MeshStandardMaterial({ map: labelMap, metalnessMap: labelMetal, metalness: 1, roughness: 0.4 }));
  label.position.y = -0.52; bottle.add(label);

  /* folia aurie de pe gât (planul de tăiere coboară când se rupe) */
  var cut = new T3.Plane(new T3.Vector3(0, -1, 0), 2.2);
  var foilPts = BOTTLE.filter(function (p) { return p[1] >= 0.98 && p[1] <= 1.63; }).map(function (p) { return [p[0] + 0.012, p[1]]; });
  foilPts.unshift([bottleRadius(0.95) + 0.012, 0.95]);
  foilPts = foilPts.concat([[0.172, 1.7], [0.178, 1.79], [0.168, 1.85], [0.125, 1.895], [0, 1.905]]);
  var foilMat = new T3.MeshStandardMaterial({ color: 0xc89b45, metalness: 1, roughness: 0.3, envMapIntensity: 1, clippingPlanes: [cut], side: T3.DoubleSide, emissive: 0x6a4a14, emissiveIntensity: 0 });
  bottle.add(new T3.Mesh(lathe(foilPts, 80), foilMat));

  /* medalionul: sigla de pe perete, pe gâtul sticlei */
  var MY = 1.16, MR = 0.118, FOIL = 0.012;
  var rTop = bottleRadius(MY + MR) + FOIL, rBot = bottleRadius(MY - MR) + FOIL, TILT = Math.atan2(rBot - rTop, 2 * MR), MZ = (rTop + rBot) / 2 + 0.014;
  var medMap = canvasTex(1024, 1024, function (g, w) {
    var gr = g.createRadialGradient(w * .42, w * .38, 10, w / 2, w / 2, w * .5); gr.addColorStop(0, "#fbecc0"); gr.addColorStop(.55, "#ddb862"); gr.addColorStop(1, "#a07a34");
    g.fillStyle = gr; g.beginPath(); g.arc(w / 2, w / 2, w * .5, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#0e0c0a"; g.beginPath(); g.arc(w / 2, w / 2, w * .44, 0, Math.PI * 2); g.fill();
    emblem(g, w / 2, w / 2, w * .37, GOLD);
  }, true);
  var medMetal = canvasTex(512, 512, function (g, w) {
    g.fillStyle = "#fff"; g.fillRect(0, 0, w, w); g.fillStyle = "#000"; g.beginPath(); g.arc(w / 2, w / 2, w * .44, 0, Math.PI * 2); g.fill(); emblem(g, w / 2, w / 2, w * .37, "#fff");
  }, false);
  var medal = new T3.Mesh(new T3.CylinderGeometry(MR, MR, 0.014, 64),
    [new T3.MeshStandardMaterial({ color: 0xb8892e, metalness: 1, roughness: .3 }), new T3.MeshStandardMaterial({ map: medMap, metalnessMap: medMetal, metalness: 1, roughness: .3, emissive: 0xffffff, emissiveMap: medMap, emissiveIntensity: .3 }), new T3.MeshStandardMaterial({ color: 0x6b4a2f })]);
  medal.rotation.set(Math.PI / 2 - TILT, Math.PI / 2, 0); medal.position.set(0, MY, MZ); bottle.add(medal);

  /* dopul, ascuns sub folie */
  var cork = new T3.Mesh(lathe([[0, 1.55], [0.125, 1.55], [0.128, 1.7], [0.152, 1.72], [0.166, 1.78], [0.158, 1.835], [0.118, 1.868], [0, 1.876]], 48),
    new T3.MeshStandardMaterial({ color: 0x5c3a1e, roughness: .9, metalness: 0, bumpMap: noise, bumpScale: .008 }));
  var corkGroup = new T3.Group(); corkGroup.add(cork); bottle.add(corkGroup);

  /* deschiderea: spumă, sclipiri aurii, fulgi de folie (fiecare e un singur obiect) */
  var MOUTH = new T3.Vector3(0, 1.74, 0);
  var dotTex = radial([[0, "rgba(255,255,255,1)"], [.25, "rgba(255,255,255,.35)"], [1, "rgba(0,0,0,0)"]], 128, true);
  function makeBurst(n, color, size, speed, spread, life, grav) {
    var pos = new Float32Array(n * 3), col = new Float32Array(n * 3), vel = [], age = [], ttl = [], base = new T3.Color(color);
    for (var i = 0; i < n; i++) {
      var th = rnd() * Math.PI * 2, ph = rnd() * spread, sp = speed * (0.45 + rnd() * 0.8);
      vel.push(new T3.Vector3(Math.sin(ph) * Math.cos(th) * sp, Math.cos(ph) * sp, Math.sin(ph) * Math.sin(th) * sp + 0.25 * sp * rnd()));
      age.push(-rnd() * 0.18); ttl.push(life * (0.5 + rnd() * 0.7));
      pos[i * 3] = MOUTH.x; pos[i * 3 + 1] = MOUTH.y; pos[i * 3 + 2] = MOUTH.z;
    }
    var geo = new T3.BufferGeometry();
    geo.setAttribute("position", new T3.BufferAttribute(pos, 3).setUsage(T3.DynamicDrawUsage));
    geo.setAttribute("color", new T3.BufferAttribute(col, 3).setUsage(T3.DynamicDrawUsage));
    var pts = new T3.Points(geo, new T3.PointsMaterial({ size: size, map: dotTex, vertexColors: true, transparent: true, depthWrite: false, blending: T3.AdditiveBlending, toneMapped: false }));
    pts.visible = false; pts.frustumCulled = false; bottle.add(pts);
    return { pts: pts,
      step: function (dt) {
        for (var i = 0; i < n; i++) {
          age[i] += dt; var a = age[i], j = i * 3;
          if (a < 0) { col[j] = col[j + 1] = col[j + 2] = 0; continue; }
          var k = 1 - a / ttl[i]; if (k <= 0) { col[j] = col[j + 1] = col[j + 2] = 0; continue; }
          var v = vel[i]; v.y -= grav * dt; v.multiplyScalar(1 - 1.4 * dt);
          pos[j] += v.x * dt; pos[j + 1] += v.y * dt; pos[j + 2] += v.z * dt;
          var f = k * k * (0.65 + 0.35 * Math.sin(a * 40 + i));
          col[j] = base.r * f; col[j + 1] = base.g * f; col[j + 2] = base.b * f;
        }
        geo.attributes.position.needsUpdate = true; geo.attributes.color.needsUpdate = true;
      } };
  }
  var spray = makeBurst(460, 0xfff4e0, 0.05, 4.4, 0.4, 1.1, 3.2);
  var glitter = makeBurst(380, 0xf3cf7a, 0.045, 5.6, 0.6, 1.4, 2.2);
  var flakes = makeBurst(70, 0xd9b566, 0.06, 1.7, 1.2, 0.8, 4);

  var flash = new T3.Sprite(new T3.SpriteMaterial({ map: radial([[0, "rgba(255,250,235,1)"], [.25, "rgba(255,215,140,.5)"], [1, "rgba(0,0,0,0)"]], 128, true), blending: T3.AdditiveBlending, depthWrite: false, toneMapped: false, transparent: true, opacity: 0 }));
  flash.position.copy(MOUTH); flash.scale.set(0.01, 0.01, 1); bottle.add(flash);
  var ring = new T3.Sprite(new T3.SpriteMaterial({ map: ringTex(), blending: T3.AdditiveBlending, depthWrite: false, toneMapped: false, transparent: true, opacity: 0 }));
  ring.position.copy(MOUTH); ring.scale.set(0.01, 0.01, 1); bottle.add(ring);

  var fizz = spritePoints(70, bubbleTex(), { tint: 0xfff1d6 });
  var fz = [];
  for (i = 0; i < fizz.n; i++) fz.push({ delay: 0.02 + rnd() * 1.1, x: (rnd() - .5) * 0.22, z: (rnd() - .5) * 0.26, sp: 1.1 + rnd() * 1.9, wob: rnd() * 6, s: 0.035 + rnd() * 0.1, drift: (rnd() - .5) * 1.5 });
  bottle.add(fizz.pts);
  var glint = spritePoints(14, starTex(), { tint: 0xfff3d8, depthTest: false });
  var gl = [];
  for (i = 0; i < glint.n; i++) gl.push({ x: (rnd() - .5) * 1.6, y: MOUTH.y + 0.2 + rnd() * 1.6, z: 0.3 + rnd() * 0.4, s: 0.1 + rnd() * 0.16, sp: 2 + rnd() * 3, ph: rnd() * 6.28, from: 0.15 + rnd() * 0.5 });
  bottle.add(glint.pts);

  var SPRITES = [bokeh, dust, fizz, glint];
  function setScale() { var s = renderer.getDrawingBufferSize(new T3.Vector2()).y * 0.5; SPRITES.forEach(function (p) { p.mat.uniforms.scale.value = s; }); }

  /* camera: din fața medalionului (cât sigla din pagină) spre sticla întreagă */
  function fitDistance(height, width) {
    var vf = 2 * Math.tan(T3.MathUtils.degToRad(camera.fov / 2));
    return Math.max(height / vf, width / (vf * camera.aspect));
  }
  var camA = new T3.Vector3(), camB = new T3.Vector3(), lookA = new T3.Vector3(), lookB = new T3.Vector3(), look = new T3.Vector3();
  function frameShots() {
    camera.aspect = W / H; camera.updateProjectionMatrix();
    var dClose = fitDistance(MR * 2.6, MR * 2.7);
    camA.set(0, MY, MZ + dClose); lookA.set(0, MY, MZ);
    var dFar = fitDistance(5.6, 2.1);
    camB.set(dFar * 0.1, -0.05, dFar); lookB.set(0, -0.14, 0);
  }
  frameShots(); setScale();
  camera.position.copy(camA); look.copy(lookA); camera.lookAt(look);

  /* tot ce se desenează se pregătește acum, nu la prima apariție (altfel sacadează la deschidere) */
  [spray, glitter, flakes].forEach(function (b) { b.pts.visible = true; });
  renderer.compile(scene, camera);
  TEX.forEach(function (t) { renderer.initTexture(t); });
  [spray, glitter, flakes].forEach(function (b) { b.pts.visible = false; });

  var hint = o.hint, skipBtn = o.skip;
  var tmp = new T3.Vector3();
  function screenOf(v3) { tmp.copy(v3); bottle.localToWorld(tmp); tmp.project(camera); return { x: (tmp.x * .5 + .5) * W, y: (-tmp.y * .5 + .5) * H }; }

  var clock = 0, last = 0, rv = 0, reveal = 0, revealEnd = -1, idleAt = -1, tOpen = -1, rush = false, tapped = false, popped = false, catsOut = false, readySent = false, done = false;
  function openNow() {
    if (tOpen >= 0 || done) return; tOpen = clock; rush = false;
    hint.classList.remove("on");
    if (tapped && navigator.vibrate) try { navigator.vibrate([10, 30, 18]); } catch (e) {}   /* doar dacă a atins omul */
    if (o.onOpen) o.onOpen();
  }
  function open() { if (tOpen >= 0 || done) return; if (reveal < 1) { rush = true; hint.classList.remove("on"); } else openNow(); }
  root.addEventListener("pointerdown", function (e) { if (e.target === skipBtn) return; tapped = true; open(); });

  /* rezoluție adaptivă: dacă primele cadre sunt lente, desenează mai puțini pixeli */
  var frames = 0, slow = 0, drops = 0;
  function adapt(raw) {
    frames++;
    if (frames <= 8 || drops >= 2 || dpr <= 1 || tOpen >= 0) return;
    slow += raw;
    if (frames === 32) {
      if (slow / 24 > 0.027) { dpr = Math.max(1, dpr - 0.5); renderer.setPixelRatio(dpr); setScale(); drops++; }
      frames = 8; slow = 0;
    }
  }

  function loop() {
    var now = clockFn(), raw = last ? (now - last) / 1000 : 0; last = now;
    var dt = Math.min(raw, 0.1); clock += dt;
    adapt(raw);

    /* 1. retragerea camerei de pe sigla spre sticla întreagă (mai repede, dacă s-a atins deja) */
    if (clock > HOLD) rv += dt * (rush ? 4.5 : 1);
    reveal = clamp01(rv / REVEAL);
    var e = glide(reveal);
    camera.position.lerpVectors(camA, camB, e);
    camera.position.x += Math.sin(e * Math.PI) * 0.8;                       /* arc, nu linie dreaptă */
    look.lerpVectors(lookA, lookB, e);
    bottle.rotation.y = lerp(0, -0.18, e);
    key.position.x = lerp(-4.5, 2.2, e);                                       /* lumina trece peste sticlă */
    if (reveal >= 1) {
      if (revealEnd < 0) revealEnd = clock;
      var idle = clock - revealEnd;
      bottle.rotation.y += Math.sin(idle * 0.8) * 0.1;
      camera.position.y += Math.sin(idle * 1.1) * 0.025;
      if (tOpen < 0) {
        if (rush) openNow();
        else {
          if (idleAt < 0) { idleAt = clock; hint.classList.add("on"); }
          foilMat.emissiveIntensity = 0.25 + 0.25 * Math.sin(idle * 3.2 - 1.57);   /* folia pulsează: aici atingi */
          if (clock - idleAt > AUTO) openNow();
        }
      }
    }

    /* 2. deschiderea */
    if (tOpen >= 0) {
      var k = clock - tOpen;
      foilMat.emissiveIntensity = Math.max(0, foilMat.emissiveIntensity - dt * 3);
      cut.constant = lerp(2.2, 1.6, outCubic(clamp01(k / 0.16)));             /* folia se rupe */
      if (!flakes.pts.visible) flakes.pts.visible = true;
      flakes.step(dt);
      if (k > 0.05 && k < POP) corkGroup.rotation.z = Math.sin(k * 110) * 0.07;  /* dopul tremură */
      if (k >= POP) {
        var p = k - POP, c = clamp01(p / 0.6), ce = outCubic(c);
        corkGroup.position.set(ce * 1.2, ce * 5.6, ce * 2.4); corkGroup.rotation.set(ce * 10, 0, ce * 4); corkGroup.visible = c < 1;
        if (!popped) { popped = true; spray.pts.visible = glitter.pts.visible = true; }
        spray.step(dt); glitter.step(dt);
        var f = clamp01(p / 0.42); flash.material.opacity = Math.sin(f * Math.PI) * 0.95; var fs = 0.2 + f * 3.4; flash.scale.set(fs, fs, 1); flash.visible = f < 1;
        var q = clamp01(p / 0.5); ring.material.opacity = Math.pow(1 - q, 1.5) * 0.85; var rs = 0.15 + outCubic(q) * 2.6; ring.scale.set(rs, rs, 1); ring.visible = q < 1;
        var amp = 0.045 * Math.pow(1 - clamp01(p / 0.35), 2);                    /* un mic șoc al camerei */
        camera.position.x += Math.sin(k * 97) * amp; camera.position.y += Math.cos(k * 83) * amp;
        for (var b = 0; b < fizz.n; b++) {                                         /* bulele urcă din sticlă */
          var B = fz[b], a = p - B.delay, j = b * 3;
          if (a < 0) { fizz.alpha[b] = 0; continue; }
          fizz.pos[j] = B.x + Math.sin(a * 3 + B.wob) * 0.06 + B.drift * a * 0.25;
          fizz.pos[j + 1] = MOUTH.y + a * B.sp + a * a * 0.5; fizz.pos[j + 2] = B.z;
          fizz.size[b] = B.s * (0.6 + a * 0.9); fizz.alpha[b] = Math.min(1, a * 5) * (1 - clamp01((a - 1.5) / 0.6));
        }
        fizz.flush();
        for (b = 0; b < glint.n; b++) {                                            /* sclipiri în jurul gâtului */
          var G = gl[b], ga = p - G.from;
          glint.pos[b * 3] = G.x; glint.pos[b * 3 + 1] = G.y + ga * 0.3; glint.pos[b * 3 + 2] = G.z;
          glint.size[b] = G.s; glint.alpha[b] = ga < 0 ? 0 : Math.pow(Math.max(0, Math.sin(ga * G.sp + G.ph)), 10) * clamp01(ga * 4);
        }
        glint.flush();
      }
      var up = swing(clamp01((k - 0.02) / 0.5));                                   /* camera urcă după dop */
      look.y += up * 2.5; camera.position.y += up * 1.5; camera.position.z -= up * 1.0;
    }

    /* 3. fundalul trăiește: bokeh și praf auriu */
    for (var n = 0; n < bokeh.n; n++) {
      var K = bk[n], m = n * 3;
      bokeh.pos[m] = K.x + Math.sin(clock * K.sp + K.ph) * 0.25; bokeh.pos[m + 1] = K.y + Math.cos(clock * K.sp * 0.8 + K.ph) * 0.2; bokeh.pos[m + 2] = K.z;
      bokeh.size[n] = K.s; bokeh.alpha[n] = K.a * (0.75 + 0.25 * Math.sin(clock * 0.9 + K.ph));
    }
    bokeh.flush();
    for (n = 0; n < dust.n; n++) {
      var D = du[n], dy = (D.y + clock * D.sp + 2.2) % 5.2 - 2.2, d3 = n * 3;
      dust.pos[d3] = D.x + Math.sin(clock * 0.5 + D.ph) * 0.15; dust.pos[d3 + 1] = dy; dust.pos[d3 + 2] = D.z;
      dust.size[n] = D.s; dust.alpha[n] = D.a * (0.55 + 0.45 * Math.sin(clock * 1.7 + D.ph)) * clamp01((2.6 - Math.abs(dy - 0.4)) / 0.6);
    }
    dust.flush();

    camera.lookAt(look);
    renderer.render(scene, camera);
    if (tOpen >= 0 && !catsOut && clock - tOpen >= CATS) { catsOut = true; camera.updateMatrixWorld(); o.onBubbles(screenOf(MOUTH)); }
    if (!readySent) { readySent = true; if (o.onReady) o.onReady(); }
  }
  renderer.setAnimationLoop(loop);

  function onResize() { W = window.innerWidth; H = window.innerHeight; renderer.setSize(W, H); frameShots(); setScale(); }
  window.addEventListener("resize", onResize);

  return {
    open: open,
    stop: function () {
      if (done) return; done = true;
      renderer.setAnimationLoop(null); window.removeEventListener("resize", onResize);
      scene.traverse(function (n) { if (n.geometry) n.geometry.dispose(); if (n.material) [].concat(n.material).forEach(function (m) { m.dispose(); }); });
      TEX.forEach(function (t) { t.dispose(); }); TEX = [];
      pmrem.dispose(); scene.environment.dispose(); renderer.dispose(); renderer.domElement.remove();
    }
  };
}

window.LondonIntro = { start: function (o) { if (!T3 || !T3.WebGLRenderer) { o.fallback(); return null; } return start(o); } };
})();
