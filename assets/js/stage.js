/* STAGE. The small 3D engine behind every live scene.
   One hidden renderer draws all of them and copies each picture into its own canvas, so phones only carry one.
   If a browser can't do 3D, HAS3D is false and the page shows still pictures instead. */
const page = document.documentElement;
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const isStill = () => reduced.matches || page.classList.contains("still");

const Stage = (() => {
  let gl = null;
  try {
    gl = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" });
    gl.toneMapping = THREE.NeutralToneMapping;
    gl.toneMappingExposure = 1.04;
    gl.shadowMap.enabled = true;
    gl.shadowMap.type = THREE.PCFSoftShadowMap;
    gl.setScissorTest(true);
    gl.setClearColor(0, 0);
  } catch { gl = null; }
  if (!gl) { page.classList.add("no3d"); return { ok: false, view: () => null }; }
  page.classList.add("has3d");

  /* A soft pink photo studio: this is what the shiny things reflect */
  const env = (() => {
    const s = new THREE.Scene(), panel = (color, power, w, h, x, y, z) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(power), side: THREE.DoubleSide }));
      m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m);
    };
    const room = new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffe6ec").multiplyScalar(0.92), side: THREE.BackSide }));
    s.add(room);
    const floor = new THREE.Mesh(new THREE.CircleGeometry(19, 32), new THREE.MeshBasicMaterial({ color: new THREE.Color("#f9a9c0").multiplyScalar(0.62) }));
    floor.rotation.x = -Math.PI / 2; floor.position.y = -7; s.add(floor);
    panel("#fffaf4", 9, 8, 5, -7, 11, 7); panel("#fff1e0", 3.2, 4, 10, 12, 4, 2); panel("#e9e4ff", 2.2, 10, 4, 0, 6, -13);
    const p = new THREE.PMREMGenerator(gl), t = p.fromScene(s, 0.04).texture; p.dispose(); return t;
  })();

  const views = [];
  let size = { w: 0, h: 0 }, quality = 1, slow = 0, last = 0, running = false;
  const seen = new IntersectionObserver((list) => {
    for (const e of list) { const v = views.find((v) => v.canvas === e.target); if (v) { v.on = e.isIntersecting; if (v.on) { v.dirty = true; wake(); } } }
  }, { rootMargin: "60px" });

  /* canvas: where to draw. frame(dt, seconds): moves things. fit(width, height): places the camera. */
  function view({ canvas, scene, camera, frame, fit, dpr = 2 }) {
    const v = { canvas, scene, camera, frame, fit, dpr, on: false, dirty: true, w: 0, h: 0, pen: canvas.getContext("2d") };
    scene.environment = env;
    views.push(v); seen.observe(canvas);
    new ResizeObserver(() => { v.w = 0; v.dirty = true; wake(); }).observe(canvas);
    return v;
  }
  function measure(v) {
    const w = v.canvas.clientWidth, h = v.canvas.clientHeight; if (!w || !h) return false;
    if (v.w !== w || v.h !== h) { v.w = w; v.h = h; v.camera.aspect = w / h; v.fit?.(w, h, v.camera); v.camera.updateProjectionMatrix(); }
    return true;
  }
  function draw(v) {
    const { w, h } = v;
    const d = Math.min(devicePixelRatio || 1, v.dpr) * quality, W = Math.round(w * d), H = Math.round(h * d);
    if (v.canvas.width !== W || v.canvas.height !== H) { v.canvas.width = W; v.canvas.height = H; }
    if (W > size.w || H > size.h) { size = { w: Math.max(W, size.w), h: Math.max(H, size.h) }; gl.setSize(size.w, size.h, false); }
    gl.setViewport(0, 0, W, H); gl.setScissor(0, 0, W, H); gl.clear(); gl.render(v.scene, v.camera);
    v.pen.clearRect(0, 0, W, H); v.pen.drawImage(gl.domElement, 0, size.h - H, W, H, 0, 0, W, H);
  }
  /* One picture, at any size, into a loose canvas */
  function snap(scene, camera, c) {
    if (c.width > size.w || c.height > size.h) { size = { w: Math.max(c.width, size.w), h: Math.max(c.height, size.h) }; gl.setSize(size.w, size.h, false); }
    gl.setViewport(0, 0, c.width, c.height); gl.setScissor(0, 0, c.width, c.height); gl.clear(); gl.render(scene, camera);
    c.getContext("2d").drawImage(gl.domElement, 0, size.h - c.height, c.width, c.height, 0, 0, c.width, c.height);
  }
  function loop(now) {
    const raw = (now - last) / 1000, dt = Math.min(0.05, raw); last = now;
    const live = views.filter((v) => v.on);
    if (!live.length || document.hidden) { running = false; return; }
    const still = isStill();
    let any = false;
    for (const v of live) {
      if ((still && !v.dirty) || !measure(v)) continue;
      v.frame?.(still ? 0 : dt, now / 1000); draw(v); v.dirty = false; any = true;
    }
    if (!still && raw < 0.4) {                                      // too slow? draw fewer pixels
      slow = raw > 0.028 ? slow + 1 : Math.max(0, slow - 2);
      if (slow > 40 && quality > 0.5) { quality *= 0.8; slow = 0; }
    }
    if (still && !any) { running = false; return; }
    requestAnimationFrame(loop);
  }
  function wake() { if (!running) { running = true; last = performance.now(); requestAnimationFrame(loop); } }
  document.addEventListener("visibilitychange", wake);
  addEventListener("stillchange", () => { views.forEach((v) => { v.dirty = true; }); wake(); });

  /* ---- turning saved shapes into 3D ---- */
  const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
  const cache = new Map();
  function shape(m) {
    if (cache.has(m)) return cache.get(m);
    const g = new THREE.BufferGeometry(), q = new Uint16Array(bytes(m.p).buffer), n = q.length / 3, p = new Float32Array(q.length);
    for (let i = 0; i < q.length; i++) p[i] = q[i] * m.s + m.o[i % 3];
    g.setAttribute("position", new THREE.BufferAttribute(p, 3));
    if (m.n) { const a = new Int8Array(bytes(m.n).buffer), f = new Float32Array(a.length); for (let i = 0; i < a.length; i++) f[i] = a[i] / 127; g.setAttribute("normal", new THREE.BufferAttribute(f, 3)); }
    if (m.u) g.setAttribute("uv", new THREE.BufferAttribute(new Uint16Array(bytes(m.u).buffer), 2, true));
    if (m.c) { const c = bytes(m.c), l = new Float32Array(c.length); for (let i = 0; i < c.length; i++) { const x = c[i] / 255; l[i] = x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; } g.setAttribute("color", new THREE.BufferAttribute(l, 3)); }
    const raw = bytes(m.i).buffer;
    g.setIndex(new THREE.BufferAttribute(n < 65536 ? new Uint16Array(raw) : new Uint32Array(raw), 1));
    cache.set(m, g); return g;
  }
  function picture(src) {
    if (cache.has(src)) return cache.get(src);
    const t = new THREE.Texture(), i = new Image(); t.colorSpace = THREE.SRGBColorSpace; t.flipY = true; t.anisotropy = 4;
    i.onload = () => { t.image = i; t.needsUpdate = true; views.forEach((v) => { v.dirty = true; }); wake(); }; i.src = src;
    cache.set(src, t); return t;
  }
  const paints = {};
  const puffy = (color, more = {}) => paints[color + JSON.stringify(more)] ??= new THREE.MeshPhysicalMaterial({ color, roughness: 0.24, clearcoat: 0.3, clearcoatRoughness: 0.1, ...more });
  const soft = () => paints.soft ??= new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.75, sheen: 0.6, sheenRoughness: 0.5, sheenColor: new THREE.Color("#fff0f4") });

  function sun(scene, { x = -4, y = 8, z = 6, reach = 8, power = 2.1, map = 1024, shade = 0.24 } = {}) {
    const l = new THREE.DirectionalLight("#fff4e6", power); l.position.set(x, y, z); l.castShadow = true;
    Object.assign(l.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 0.5, far: 40 }); l.shadow.mapSize.set(map, map); l.shadow.radius = 7; l.shadow.bias = -0.0006; l.shadow.normalBias = 0.03;
    scene.add(l, l.target);
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.ShadowMaterial({ color: "#a02c58", opacity: shade })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
    return { light: l, floor };
  }
  return { ok: true, gl, view, snap, wake, shape, picture, puffy, soft, sun, views };
})();
