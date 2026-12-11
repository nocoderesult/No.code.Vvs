/* London Coffee Pub: intrarea 3D „Deschide London”.
   Medalionul (sigla de pe perete) -> camera se retrage și dezvăluie sticla -> clientul atinge ->
   folia se rupe, dopul sare, sclipiri și spumă -> bule aurii cu categoriile -> bulele devin bara de categorii.
   Randare în timp real (Three.js r147), deci fluidă la rata ecranului. */
(function () {
"use strict";
var T3 = window.THREE;

function ease(t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }   /* cubic in-out */
function easeOut(t) { return 1 - Math.pow(1 - t, 3); }
function clamp01(t) { return t < 0 ? 0 : t > 1 ? 1 : t; }
function lerp(a, b, t) { return a + (b - a) * t; }
var seed = 7; function rnd() { seed = seed * 16807 % 2147483647; return (seed - 1) / 2147483646; }

/* ---- texturi desenate pe canvas ---- */
function canvasTex(w, h, draw, srgb) {
  var c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  var t = new T3.CanvasTexture(c); if (srgb) t.encoding = T3.sRGBEncoding; t.anisotropy = 8; return t;
}
function emblem(g, cx, cy, r, gold, opts) {   /* cercul, cele două linii și LONDON, ca pe perete */
  opts = opts || {};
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
function glowTex(inner, outer) {
  return canvasTex(128, 128, function (g) {
    var gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, inner); gr.addColorStop(.25, outer); gr.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  }, true);
}
function bubbleTex() {
  return canvasTex(128, 128, function (g) {
    var gr = g.createRadialGradient(64, 64, 40, 64, 64, 62);
    gr.addColorStop(0, "rgba(255,240,200,0.02)"); gr.addColorStop(.75, "rgba(255,226,160,0.25)"); gr.addColorStop(.92, "rgba(255,236,190,0.95)"); gr.addColorStop(1, "rgba(255,236,190,0)");
    g.fillStyle = gr; g.beginPath(); g.arc(64, 64, 62, 0, Math.PI * 2); g.fill();
    g.fillStyle = "rgba(255,255,255,.85)"; g.beginPath(); g.ellipse(44, 40, 10, 6, -0.6, 0, Math.PI * 2); g.fill();
  }, true);
}

function lathe(points, segs) {
  var pts = new T3.SplineCurve(points.map(function (p) { return new T3.Vector2(p[0], p[1]); })).getPoints(140);
  return new T3.LatheGeometry(pts, segs || 96);
}

/* profilul sticlei de spumant (rază, înălțime) */
var BOTTLE = [[0, -1.62], [0.36, -1.62], [0.43, -1.57], [0.445, -1.45], [0.445, 0.2], [0.44, 0.42], [0.405, 0.6], [0.33, 0.8], [0.24, 0.97], [0.175, 1.1], [0.152, 1.24], [0.145, 1.45], [0.147, 1.58], [0.158, 1.63], [0.16, 1.68], [0.135, 1.71], [0, 1.715]];
function bottleRadius(y) {   /* raza aproximativă la o înălțime, pentru medalion și gura sticlei */
  for (var i = 1; i < BOTTLE.length; i++) if (BOTTLE[i][1] >= y) { var a = BOTTLE[i - 1], b = BOTTLE[i]; return lerp(a[0], b[0], (y - a[1]) / ((b[1] - a[1]) || 1)); }
  return 0.15;
}

function start(o) {
  var root = o.root, done = false, opened = false, t0 = 0, tOpen = 0, idleSince = 0;
  var W = window.innerWidth, H = window.innerHeight;
  var renderer;
  try { renderer = new T3.WebGLRenderer({ antialias: true, powerPreference: "high-performance" }); }
  catch (e) { o.fallback(); return; }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(W, H);
  renderer.outputEncoding = T3.sRGBEncoding;
  renderer.toneMapping = T3.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.08;
  renderer.localClippingEnabled = true;
  renderer.domElement.className = "i3d-canvas";
  root.insertBefore(renderer.domElement, root.firstChild);

  var scene = new T3.Scene(); scene.background = new T3.Color(0x0b0907);
  var pmrem = new T3.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new T3.RoomEnvironment(), 0.04).texture;
  var camera = new T3.PerspectiveCamera(30, W / H, 0.05, 80);

  /* lumini: cheie caldă, contur auriu din spate, umplere slabă */
  var key = new T3.DirectionalLight(0xffe3bd, 1.3); key.position.set(-3, 4, 5); scene.add(key);
  var rim = new T3.DirectionalLight(0xffc97e, 3.2); rim.position.set(3.5, 2.5, -4); scene.add(rim);
  var rim2 = new T3.DirectionalLight(0xffd9a0, 1.6); rim2.position.set(-3.5, 1, -3); scene.add(rim2);
  scene.add(new T3.AmbientLight(0x2a2018, 0.6));

  /* peretele cu lambriu, ca la London, și lumina caldă din spatele sticlei */
  var wallTex = canvasTex(512, 512, function (g, w, h) {
    g.fillStyle = "#0b0907"; g.fillRect(0, 0, w, h);
    for (var x = 0; x < w; x += 32) { var gr = g.createLinearGradient(x, 0, x + 22, 0); gr.addColorStop(0, "#0d0906"); gr.addColorStop(.5, "#35251a"); gr.addColorStop(1, "#0d0906"); g.fillStyle = gr; g.fillRect(x + 2, 0, 22, h); }
  }, true);
  wallTex.wrapS = wallTex.wrapT = T3.RepeatWrapping; wallTex.repeat.set(10, 4);
  var wall = new T3.Mesh(new T3.PlaneGeometry(40, 16), new T3.MeshBasicMaterial({ map: wallTex, toneMapped: false, color: 0x8a7a6a }));
  wall.position.set(0, 1, -6); scene.add(wall);
  var halo = new T3.Sprite(new T3.SpriteMaterial({ map: glowTex("rgba(255,214,150,.55)", "rgba(255,190,110,.18)"), blending: T3.AdditiveBlending, depthWrite: false, toneMapped: false }));
  halo.position.set(0.9, 0.1, -5.9); halo.scale.set(9, 9, 1); scene.add(halo);

  /* sticla */
  var bottle = new T3.Group(); scene.add(bottle);
  var glass = new T3.MeshPhysicalMaterial({ color: 0x010603, roughness: 0.08, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.04, envMapIntensity: 1.25, specularIntensity: 1 });
  bottle.add(new T3.Mesh(lathe(BOTTLE, 110), glass));

  var noise = noiseTex(); noise.wrapS = noise.wrapT = T3.RepeatWrapping; noise.repeat.set(3, 3);
  var GOLD = "#D9B566";

  /* eticheta: neagră, cu sigla aurie, „EST. 2026” și masa clientului */
  var LT = 2.5, LH = 1.08, LR = 0.452, LW = 1536, LHpx = Math.round(LW * LH / (LR * LT));
  function drawLabel(g, w, h, ink, bg, metal) {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.strokeStyle = ink; g.lineWidth = 5; g.strokeRect(46, 46, w - 92, h - 92); g.lineWidth = 2; g.strokeRect(64, 64, w - 128, h - 128);
    emblem(g, w / 2, h * 0.43, Math.min(w, h) * 0.255, ink);
    g.fillStyle = ink; g.textAlign = "center";
    g.font = "500 " + Math.round(h * 0.045) + "px Cinzel, Georgia, serif";
    spaced(g, "COFFEE  PUB", w / 2, h * 0.79, h * 0.016);
    g.font = "500 " + Math.round(h * 0.03) + "px Inter, system-ui, sans-serif";
    spaced(g, (o.table ? o.table.toUpperCase() + "  ·  " : "") + "SALONTA  ·  EST. 2026", w / 2, h * 0.86, h * 0.01);
    if (!metal) { g.globalAlpha = .06; for (var i = 0; i < 900; i++) { g.fillStyle = rnd() > .5 ? "#fff" : "#000"; g.fillRect(rnd() * w, rnd() * h, 2, 2); } g.globalAlpha = 1; }
  }
  function spaced(g, txt, x, y, sp) {
    var widths = txt.split("").map(function (ch) { return g.measureText(ch).width; }), total = widths.reduce(function (a, b) { return a + b; }, 0) + sp * (txt.length - 1), cx = x - total / 2;
    g.textAlign = "left"; txt.split("").forEach(function (ch, i) { g.fillText(ch, cx, y); cx += widths[i] + sp; }); g.textAlign = "center";
  }
  var labelMap = canvasTex(LW, LHpx, function (g, w, h) { drawLabel(g, w, h, GOLD, "#0e0c0a", false); }, true);
  var labelMetal = canvasTex(LW, LHpx, function (g, w, h) { drawLabel(g, w, h, "#ffffff", "#000000", true); }, false);
  var label = new T3.Mesh(new T3.CylinderGeometry(LR, LR, LH, 120, 1, true, -LT / 2, LT),
    new T3.MeshPhysicalMaterial({ map: labelMap, metalnessMap: labelMetal, metalness: 1, roughness: 0.42, clearcoat: 0.5, clearcoatRoughness: 0.3 }));
  label.position.y = -0.52; bottle.add(label);

  /* folia aurie de pe gât, cu marginea de rupere (planul de tăiere coboară când se deschide) */
  var cut = new T3.Plane(new T3.Vector3(0, -1, 0), 2.2);
  var foilPts = BOTTLE.filter(function (p) { return p[1] >= 0.98 && p[1] <= 1.63; }).map(function (p) { return [p[0] + 0.012, p[1]]; });
  foilPts.unshift([bottleRadius(0.95) + 0.012, 0.95]);
  foilPts = foilPts.concat([[0.172, 1.7], [0.178, 1.79], [0.168, 1.85], [0.125, 1.895], [0, 1.905]]);
  var foilMat = new T3.MeshStandardMaterial({ color: 0xc9a14a, metalness: 1, roughness: 0.3, bumpMap: noise, bumpScale: 0.006, clippingPlanes: [cut], side: T3.DoubleSide });
  bottle.add(new T3.Mesh(lathe(foilPts, 96), foilMat));

  /* medalionul: sigla de pe perete, pe gâtul sticlei */
  var MY = 1.16, MR = 0.118, MZ = bottleRadius(MY) + 0.03;
  var medMap = canvasTex(1024, 1024, function (g, w) {
    var gr = g.createRadialGradient(w * .42, w * .38, 10, w / 2, w / 2, w * .5); gr.addColorStop(0, "#f6e2a6"); gr.addColorStop(.55, "#c9a14a"); gr.addColorStop(1, "#7a5a22");
    g.fillStyle = gr; g.beginPath(); g.arc(w / 2, w / 2, w * .5, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#0e0c0a"; g.beginPath(); g.arc(w / 2, w / 2, w * .44, 0, Math.PI * 2); g.fill();
    emblem(g, w / 2, w / 2, w * .37, GOLD);
  }, true);
  var medMetal = canvasTex(512, 512, function (g, w) {
    g.fillStyle = "#fff"; g.fillRect(0, 0, w, w); g.fillStyle = "#000"; g.beginPath(); g.arc(w / 2, w / 2, w * .44, 0, Math.PI * 2); g.fill(); emblem(g, w / 2, w / 2, w * .37, "#fff");
  }, false);
  var medal = new T3.Mesh(new T3.CylinderGeometry(MR, MR, 0.014, 72),
    [new T3.MeshStandardMaterial({ color: 0xb8892e, metalness: 1, roughness: .3 }), new T3.MeshPhysicalMaterial({ map: medMap, metalnessMap: medMetal, metalness: 1, roughness: .32, clearcoat: .6 }), new T3.MeshStandardMaterial({ color: 0x6b4a2f })]);
  medal.rotation.x = Math.PI / 2; medal.position.set(0, MY, MZ); bottle.add(medal);

  /* dopul, ascuns sub folie */
  var cork = new T3.Mesh(lathe([[0, 1.55], [0.125, 1.55], [0.128, 1.7], [0.152, 1.72], [0.166, 1.78], [0.158, 1.835], [0.118, 1.868], [0, 1.876]], 64),
    new T3.MeshStandardMaterial({ color: 0x5c3a1e, roughness: .9, metalness: 0, bumpMap: noise, bumpScale: .008 }));
  var corkGroup = new T3.Group(); corkGroup.add(cork); bottle.add(corkGroup);

  /* particule: spumă, sclipiri aurii, fulgi de folie, bule */
  var MOUTH = new T3.Vector3(0, 1.74, 0);
  function makeBurst(n, color, size, speed, spread, life, grav) {
    var pos = new Float32Array(n * 3), col = new Float32Array(n * 3), vel = [], age = [], ttl = [], base = new T3.Color(color);
    for (var i = 0; i < n; i++) {
      var th = rnd() * Math.PI * 2, ph = rnd() * spread, sp = speed * (0.45 + rnd() * 0.8);
      vel.push(new T3.Vector3(Math.sin(ph) * Math.cos(th) * sp, Math.cos(ph) * sp, Math.sin(ph) * Math.sin(th) * sp + 0.25 * sp * rnd()));
      age.push(-rnd() * 0.25); ttl.push(life * (0.5 + rnd() * 0.7));
      pos[i * 3] = MOUTH.x; pos[i * 3 + 1] = MOUTH.y; pos[i * 3 + 2] = MOUTH.z;
    }
    var geo = new T3.BufferGeometry(); geo.setAttribute("position", new T3.BufferAttribute(pos, 3)); geo.setAttribute("color", new T3.BufferAttribute(col, 3));
    var pts = new T3.Points(geo, new T3.PointsMaterial({ size: size, map: glowTex("rgba(255,255,255,1)", "rgba(255,255,255,.35)"), vertexColors: true, transparent: true, depthWrite: false, blending: T3.AdditiveBlending, toneMapped: false }));
    pts.visible = false; pts.frustumCulled = false; bottle.add(pts);
    return { pts: pts, pos: pos, col: col, vel: vel, age: age, ttl: ttl, base: base, grav: grav, n: n,
      step: function (dt) {
        var any = false;
        for (var i = 0; i < this.n; i++) {
          this.age[i] += dt; var a = this.age[i];
          if (a < 0) { this.col[i * 3] = this.col[i * 3 + 1] = this.col[i * 3 + 2] = 0; any = true; continue; }
          var k = 1 - a / this.ttl[i]; if (k <= 0) { this.col[i * 3] = this.col[i * 3 + 1] = this.col[i * 3 + 2] = 0; continue; }
          any = true; var v = this.vel[i]; v.y -= this.grav * dt; v.multiplyScalar(1 - 1.4 * dt);
          this.pos[i * 3] += v.x * dt; this.pos[i * 3 + 1] += v.y * dt; this.pos[i * 3 + 2] += v.z * dt;
          var tw = 0.65 + 0.35 * Math.sin(a * 40 + i), f = k * k * tw;
          this.col[i * 3] = this.base.r * f; this.col[i * 3 + 1] = this.base.g * f; this.col[i * 3 + 2] = this.base.b * f;
        }
        this.pts.geometry.attributes.position.needsUpdate = true; this.pts.geometry.attributes.color.needsUpdate = true; return any;
      } };
  }
  var spray = makeBurst(650, 0xfff4e0, 0.05, 4.2, 0.42, 1.25, 3.2);
  var glitter = makeBurst(520, 0xf3cf7a, 0.045, 5.4, 0.62, 1.6, 2.2);
  var flakes = makeBurst(90, 0xd9b566, 0.06, 1.6, 1.2, 0.9, 4);
  var flash = new T3.Sprite(new T3.SpriteMaterial({ map: glowTex("rgba(255,250,235,1)", "rgba(255,215,140,.5)"), blending: T3.AdditiveBlending, depthWrite: false, toneMapped: false, transparent: true, opacity: 0 }));
  flash.position.copy(MOUTH); flash.scale.set(0.01, 0.01, 1); bottle.add(flash);
  var bubbleMat = new T3.SpriteMaterial({ map: bubbleTex(), blending: T3.AdditiveBlending, depthWrite: false, toneMapped: false, transparent: true });
  var bubbles = [];
  for (var bi = 0; bi < 150; bi++) {
    var s = new T3.Sprite(bubbleMat); s.visible = false; scene.add(s);
    bubbles.push({ s: s, delay: 0.25 + rnd() * 1.4, x: (rnd() - .5) * 0.25, z: (rnd() - .5) * 0.3, sp: 0.9 + rnd() * 1.8, wob: rnd() * 6, size: 0.03 + rnd() * 0.1, drift: (rnd() - .5) * 1.6 });
  }

  /* camera: din fața medalionului, spre sticla întreagă */
  function fitDistance(height, width) {
    var vf = 2 * Math.tan(T3.MathUtils.degToRad(camera.fov / 2));
    return Math.max(height / vf, width / (vf * camera.aspect));
  }
  var camA = new T3.Vector3(), camB = new T3.Vector3(), lookA = new T3.Vector3(), lookB = new T3.Vector3();
  function frameShots() {
    camera.aspect = W / H; camera.updateProjectionMatrix();
    var dClose = fitDistance(MR * 2.6, MR * 2.3);
    camA.set(0, MY, MZ + dClose); lookA.set(0, MY, MZ);
    var dFar = fitDistance(5.3, 2.0);
    camB.set(dFar * 0.1, 0.1, dFar); lookB.set(0, -0.62, 0);
  }
  frameShots();
  var look = new T3.Vector3();

  /* stratul HTML: indiciu, buton „Sari”, bulele cu categorii */
  var hint = o.hint, skipBtn = o.skip;
  function screenOf(v3) { var v = v3.clone(); bottle.localToWorld(v); v.project(camera); return { x: (v.x * .5 + .5) * W, y: (-v.y * .5 + .5) * H }; }

  function open() {
    if (opened || done || !t0) return; opened = true; tOpen = (performance.now() - t0) / 1000;
    hint.classList.remove("on");
    if (navigator.vibrate) try { navigator.vibrate([12, 40, 24]); } catch (e) {}
  }
  root.addEventListener("pointerdown", function (e) { if (e.target === skipBtn) return; if (reveal >= .92) open(); });

  var reveal = 0, popped = false, bubblesOut = false, readySent = false, last = performance.now();
  function loop() {
    var now = performance.now(), dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (!t0) t0 = now;
    var t = (now - t0) / 1000;
    /* 1. retragerea camerei: 0,4 s pe medalion, apoi 2,4 s până la sticla întreagă */
    reveal = clamp01((t - 0.45) / 2.4);
    var e = ease(reveal);
    camera.position.lerpVectors(camA, camB, e);
    camera.position.x += Math.sin(e * Math.PI) * 0.9;          /* arc lin, nu linie dreaptă */
    look.lerpVectors(lookA, lookB, e);
    bottle.rotation.y = lerp(0, -0.18, e) + (reveal >= 1 ? Math.sin((t - 2.85) * 0.7) * 0.12 : 0);
    if (reveal >= 1 && !opened) {
      if (!idleSince) { idleSince = t; hint.classList.add("on"); }
      if (t - idleSince > 4.2) open();
      camera.position.y += Math.sin(t * 0.9) * 0.03;
    }
    /* 2. deschiderea */
    if (opened) {
      var k = t - tOpen;
      cut.constant = lerp(2.2, 1.6, easeOut(clamp01(k / 0.38)));                    /* folia se rupe */
      if (k > 0.02 && !flakes.pts.visible) flakes.pts.visible = true;
      if (k > 0.3 && k < 0.5) corkGroup.rotation.z = Math.sin(k * 90) * 0.06;       /* dopul tremură */
      if (k >= 0.5) {                                                                 /* POP */
        var c = clamp01((k - 0.5) / 0.9), ce = easeOut(c);
        corkGroup.position.set(ce * 1.3, ce * 5.2, ce * 2.6); corkGroup.rotation.set(ce * 9, 0, ce * 4);   /* zboară spre cameră și iese din cadru */
        corkGroup.visible = c < 1;
        if (!popped) { popped = true; spray.pts.visible = glitter.pts.visible = true; }
        var f = clamp01((k - 0.5) / 0.55); flash.material.opacity = Math.sin(f * Math.PI) * 0.95; var fs = 0.2 + f * 3.2; flash.scale.set(fs, fs, 1);
      }
      if (flakes.pts.visible) flakes.step(dt);
      if (popped) { spray.step(dt); glitter.step(dt); }
      /* camera urmărește bulele în sus */
      var up = ease(clamp01((k - 0.55) / 1.7));
      look.y += up * 2.1; camera.position.y += up * 1.3; camera.position.z -= up * 1.2;
      bubbles.forEach(function (b) {
        var a = k - 0.5 - b.delay; if (a < 0) return; b.s.visible = true;
        var y = MOUTH.y + a * b.sp + a * a * 0.4;
        var wv = new T3.Vector3(b.x + Math.sin(a * 3 + b.wob) * 0.06 + b.drift * a * 0.25, y, b.z);
        bottle.localToWorld(wv); b.s.position.copy(wv); var sz = b.size * (0.6 + a * 0.9); b.s.scale.set(sz, sz, 1);
        b.s.material.opacity = 1;
      });
      if (k > 0.95 && !bubblesOut) { bubblesOut = true; o.onBubbles(screenOf(MOUTH)); }
    }
    camera.lookAt(look);
    renderer.render(scene, camera);
    if (!readySent) { readySent = true; if (o.onReady) o.onReady(); }
  }
  renderer.setAnimationLoop(loop);

  function onResize() { W = window.innerWidth; H = window.innerHeight; renderer.setSize(W, H); frameShots(); }
  window.addEventListener("resize", onResize);

  return {
    open: open,
    stop: function () {
      if (done) return; done = true;
      renderer.setAnimationLoop(null); window.removeEventListener("resize", onResize);
      scene.traverse(function (n) { if (n.geometry) n.geometry.dispose(); if (n.material) [].concat(n.material).forEach(function (m) { if (m.map) m.map.dispose(); m.dispose(); }); });
      pmrem.dispose(); renderer.dispose(); renderer.domElement.remove();
    }
  };
}

window.LondonIntro = { start: function (o) { if (!T3 || !T3.WebGLRenderer || !T3.RoomEnvironment) { o.fallback(); return null; } return start(o); } };
})();
