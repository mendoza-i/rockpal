/* THE HERO. Three rocks on a little hill, and the word RockPal made of soft letters.
   The big rock is heavy: it lands on the letters and squashes them. Anyone can be picked up, dropped and petted.
   Sizes are in world units: a tall letter is 2 high. */
const Hero = (() => {
  if (!Stage.ok) return null;
  const T = THREE, canvas = document.getElementById("hero-3d"), hero = document.getElementById("home"), pitch = hero.querySelector(".pitch"), hint = hero.querySelector(".hint");
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(20, 1, 0.5, 120), clamp = T.MathUtils.clamp;
  const { light, floor } = Stage.sun(scene, { x: -5, y: 11, z: 9, reach: 9.5, power: 1.9, map: 2048 });
  scene.remove(floor);
  scene.environmentIntensity = 0.78;

  /* the hill */
  const hill = new T.Mesh(new T.SphereGeometry(46, 128, 48, 0, Math.PI * 2, 0, 0.9), new T.MeshStandardMaterial({ color: "#ffb3c8", roughness: 0.95 }));
  hill.position.set(0, -46, -2.5); hill.scale.set(1.5, 1, 1); hill.receiveShadow = true; scene.add(hill);
  const ground = (x, z) => Math.sqrt(Math.max(0, 46 * 46 - (x / 1.5) ** 2 - (z + 2.5) ** 2)) - 46;

  /* ---- soft letters ---- */
  const SIZE = 2, N = 40, FREE = 3.1, roof = new Float32Array(N).fill(FREE), speed = new Float32Array(N);
  const field = { value: roof }, cell = { value: 1 }, start = { value: 0 };
  const bend = (shader, own, shadow) => {
    Object.assign(shader.uniforms, { uField: field, uCell: cell, uStart: start }, own);
    shader.vertexShader = `uniform float uField[${N}]; uniform float uCell, uStart, uX, uH, uSoft;
      float squash(float wx) {
        float k = clamp((wx - uStart) / uCell, 0., ${N - 1}. - .001); int a = int(k); float t = mix(uField[a], uField[a + 1], k - float(a));
        float s = 1. - log(1. + exp((1. - min(t, ${FREE.toFixed(1)}) / uH) * 12.)) / 12. + max(0., t - ${FREE.toFixed(1)}) / ${FREE.toFixed(1)};
        return mix(1., max(.14, s), uSoft);
      }
      ` + shader.vertexShader
      .replace(shadow ? "\0" : "#include <beginnormal_vertex>", `#include <beginnormal_vertex>
        float wx = uX + position.x * ${SIZE}.; float sq = squash(wx); float ds = (squash(wx + .05) - squash(wx - .05)) / .1 * ${SIZE}.;
        float fat = 1. + (1. - sq) * .55;
        objectNormal = vec3(objectNormal.x - objectNormal.y * position.y * ds / sq, objectNormal.y / sq, objectNormal.z / fat);`)
      .replace("#include <begin_vertex>", !shadow
        ? "vec3 transformed = vec3(position.x, position.y * sq, position.z * fat);"
        : `float sq = squash(uX + position.x * ${SIZE}.); vec3 transformed = vec3(position.x, position.y * sq, position.z * (1. + (1. - sq) * .55));`);
  };
  const letters = MODELS.toys.letters.map((l, i) => {
    const own = { uX: { value: 0 }, uH: { value: l.h * SIZE }, uSoft: { value: 1 } };
    const m = Stage.puffy("#ff7096").clone(); m.onBeforeCompile = (s) => bend(s, own); m.customProgramCacheKey = () => "letter";
    const shade = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking }); shade.onBeforeCompile = (s) => bend(s, own, true); shade.customProgramCacheKey = () => "lettershade";
    const mesh = new T.Mesh(Stage.shape(l.m), m); mesh.customDepthMaterial = shade; mesh.castShadow = mesh.receiveShadow = true; mesh.scale.setScalar(SIZE); mesh.frustumCulled = false;
    scene.add(mesh); return { ...l, mesh, own, pop: 0, vpop: 0 };
  });

  /* ---- the three friends ---- */
  const friends = [["classic", 1.28], ["mini", 0.80], ["luxury", 0.84]].map(([kind, size]) => {
    const f = Friends.make(kind); f.root.scale.setScalar(size); scene.add(f.root);
    return Object.assign(f, { size, x: 0, y: 0, z: 0, vx: 0, vy: 0, tilt: 0, vtilt: 0, squish: 0, vsquish: 0, held: null, home: 0, handle: hero.querySelector(`[data-friend="${kind}"]`) });
  });
  const big = friends[0];

  /* ---- scenery ---- */
  const daisies = [], floaters = [];
  for (let i = 0; i < 26; i++) { const m = new T.Mesh(Stage.shape(MODELS.wear.daisy), Stage.soft()); m.castShadow = m.receiveShadow = true; scene.add(m); daisies.push(m); }
  const cloud = (() => { const g = new T.Group(), m = Stage.puffy("#ffffff", { roughness: 1, clearcoat: 0, emissive: "#fff3f6", emissiveIntensity: 0.85 }), b = new T.SphereGeometry(1, 28, 20); for (const [x, y, z, r] of [[0, 0, 0, 1], [1.05, -0.2, 0.1, 0.74], [-1.05, -0.18, 0, 0.78], [0.45, 0.42, -0.1, 0.72], [1.8, -0.42, 0, 0.46], [-1.8, -0.4, 0.1, 0.48]]) { const s = new T.Mesh(b, m); s.position.set(x, y, z); s.scale.set(r, r * 0.92, r * 0.8); g.add(s); } return g; })();
  const addFloater = (thing, x, y, z, s, spin = 0) => { thing.scale.setScalar(s); scene.add(thing); floaters.push({ thing, x, y, z, s, spin, t: Math.random() * 9 }); };
  addFloater(cloud, -1, 0.80, -6, 0.92); addFloater(cloud.clone(), 1, 0.90, -7, 0.80);
  const toy = (shape, color) => new T.Mesh(Stage.shape(MODELS.toys[shape]), Stage.puffy(color));
  addFloater(toy("heart", "#ff6d92"), -0.86, 0.50, -1, 0.62, 0.35); addFloater(toy("star", "#ffd36b"), 0.86, 0.58, -1, 0.62, -0.3); addFloater(toy("heart", "#cbb6fb"), 0.95, 0.30, -2, 0.44, -0.4); addFloater(toy("star", "#ffffff"), -0.96, 0.28, -2, 0.42, 0.3);

  /* ---- layout: one line on wide screens, two lines on phones ---- */
  let two = null, base = 0, rowX = 0, rowW = 1, unit = 60, halfW = 6, view;
  const place = (list, y, z = 0) => { const w = list.at(-1).x + list.at(-1).w - list[0].x, x0 = -w * SIZE / 2; for (const l of list) { l.px = x0 + (l.x - list[0].x) * SIZE; l.py = y; l.own.uX.value = l.px; l.mesh.position.set(l.px, y, z); } return [x0, w * SIZE]; };
  function layout(phone) {
    if (phone === two) return;
    two = phone;
    if (two) { place(letters.slice(4), 0); base = 1.98; [rowX, rowW] = place(letters.slice(0, 4), base); letters.forEach((l, i) => { l.own.uSoft.value = i < 4 ? 1 : 0; }); }
    else { base = 0; [rowX, rowW] = place(letters, 0); letters.forEach((l) => { l.own.uSoft.value = 1; }); }
    start.value = rowX; cell.value = rowW / (N - 1);
    big.size = two ? 1.02 : 1.28; friends[1].size = two ? 0.66 : 0.86; friends[2].size = two ? 0.66 : 0.88;
    big.home = rowX + rowW * (two ? 0.56 : 0.60);
    friends[1].home = two ? -2.55 : -5.9; friends[2].home = two ? 2.62 : 5.95; friends[1].z = two ? 0.75 : 1.1; friends[2].z = two ? 0.65 : 1.0;
    friends.forEach((f) => { f.root.scale.setScalar(f.size); f.x = f.home; });
    roof.fill(FREE); speed.fill(0);
    let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    daisies.forEach((m, i) => {
      const side = i % 2 ? 1 : -1, near = i < 14, x = near ? side * ((two ? 1.6 : 2.2) + rnd() * (two ? 1.9 : 6)) : side * (4 + rnd() * 9), z = near ? 1.9 + rnd() * 1.5 : -2.4 - rnd() * 5, s = near ? 0.34 + rnd() * 0.3 : 0.4 + rnd() * 0.3;
      m.visible = !(two && x < 1.2 && z > 1.8);                         // leaves room for the hint on phones
      m.position.set(x, ground(x, z) + 0.05, z); m.scale.setScalar(s); m.rotation.set(0.38 + rnd() * 0.3, rnd() * 6, (rnd() - 0.5) * 0.5, "ZXY");
    });
  }
  const lookY = { v: 1.5 }, sway = { x: 0, y: 0 };
  function fit(w, h) {
    layout(w < 640);
    const text = pitch.getBoundingClientRect(), top = hero.getBoundingClientRect().top, used = text.bottom - top, pad = two ? 74 : Math.min(76, h * 0.10) + 38, tall = two ? 6.35 : 4.15;
    unit = Math.min(w / (two ? 6.9 : 14.4), Math.max(34, (h - used - pad - 12) / tall));
    halfW = w / unit / 2;
    camera.userData.dist = h / unit / 2 / Math.tan(camera.fov * Math.PI / 360); lookY.v = (h / 2 - pad) / unit;
    aim();
  }
  function aim() {
    const d = camera.userData.dist, e = 0.13 + sway.y * 0.03; camera.position.set(sway.x * 1.5, lookY.v + d * Math.sin(e), d * Math.cos(e)); camera.lookAt(sway.x * 0.2, lookY.v, 0); camera.updateMatrixWorld();
  }

  /* ---- physics ---- */
  const GRAVITY = 24, TOUCH = 1.72, REST = 1.02, SPRING = GRAVITY / (TOUCH - REST);
  const under = (wx) => { const w = big.d.w * big.size, t = (wx - (big.x + big.d.x0 * big.size)) / w; if (t < 0 || t > 1) return 99; const k = t * 32, i = Math.min(31, k | 0); return big.y - base + big.size * (big.d.under[i] + (big.d.under[i + 1] - big.d.under[i]) * (k - i)); };
  const edge = (f) => f === big ? [rowX + big.d.w * big.size * 0.42, rowX + rowW - big.d.w * big.size * 0.42] : [-halfW + 0.9 * f.size, halfW - 0.9 * f.size];
  function step(dt) {
    for (const f of friends) {
      const ox = f.vx, oy = f.vy, [lo, hi] = edge(f), low = f === big ? base : ground(f.x, f.z);
      if (f.held) { f.vx += ((f.held.x - f.x) * 420 - f.vx * 34) * dt; f.vy += ((f.held.y - f.y) * 420 - f.vy * 34) * dt; }
      else {
        f.vy -= GRAVITY * dt;
        if (f === big) { const deep = TOUCH - (f.y - base); if (deep > 0) { f.vy += (SPRING * deep + Math.max(0, deep - 0.95) * 60 - f.vy * 5) * dt; f.vx -= f.vx * 7 * dt; } }
      }
      f.x += f.vx * dt; f.y += f.vy * dt;
      if (f.x < lo) { f.x = lo; f.vx *= -0.3; } if (f.x > hi) { f.x = hi; f.vx *= -0.3; }
      const least = low + (f === big ? 0.24 : 0);
      if (f.y < least) { f.y = least; if (f.vy < -1.4 && f !== big) { f.vsquish -= f.vy * 0.55; f.vy *= -0.24; } else f.vy = Math.max(0, f.vy); f.vx -= f.vx * Math.min(1, 9 * dt); }
      const lean = f.held ? clamp(-f.vx * 0.045, -0.34, 0.34) : 0; f.vtilt += ((lean - f.tilt) * 150 - f.vtilt * 12) * dt; f.tilt += f.vtilt * dt;
      f.vsquish += (-f.squish * 260 - f.vsquish * 13) * dt; f.squish += f.vsquish * dt;
      f.pushX = clamp(-(f.vx - ox) / dt * 1.6, -240, 240); f.pushY = clamp((f.vy - oy) / dt * -1.8, -300, 300);
    }
    for (let i = 0; i < N; i++) { const l = roof[Math.max(0, i - 1)], r = roof[Math.min(N - 1, i + 1)]; speed[i] += ((FREE - roof[i]) * 210 + (l + r - 2 * roof[i]) * 2200 - speed[i] * 8) * dt; }
    for (let i = 0; i < N; i++) { roof[i] += speed[i] * dt; const u = under(rowX + i * cell.value); if (roof[i] > u) { roof[i] = u; speed[i] = Math.min(speed[i], big.vy); } }
    for (const l of letters) if (l.go) { l.vpop += ((1 - l.pop) * 190 - l.vpop * 13) * dt; l.pop += l.vpop * dt; }
  }
  function settle() {
    for (const f of friends) { Object.assign(f, { vx: 0, vy: 0, tilt: 0, vtilt: 0, squish: 0, vsquish: 0 }); f.y = f === big ? base + REST : ground(f.x, f.z); }
    letters.forEach((l) => { l.pop = 1; l.vpop = 0; l.go = true; }); speed.fill(0); roof.fill(FREE);
    for (let n = 0; n < 160; n++) for (let i = 0; i < N; i++) roof[i] = Math.min((FREE * 210 + (roof[Math.max(0, i - 1)] + roof[Math.min(N - 1, i + 1)]) * 2200) / 4610, under(rowX + i * cell.value));
  }

  /* ---- hearts when someone is petted ---- */
  const hearts = Array.from({ length: 14 }, () => { const m = new T.Mesh(Stage.shape(MODELS.toys.heart), Stage.puffy("#ff5f88")); m.visible = false; scene.add(m); return { m, life: 0 }; });
  function love(f, many = 5) {
    f.love = 1.6; if (isStill()) return;
    for (let i = 0; i < many; i++) { const h = hearts.find((h) => h.life <= 0); if (!h) return; Object.assign(h, { life: 1.3 + Math.random() * 0.5, vx: (Math.random() - 0.5) * 3, vy: 2.4 + Math.random() * 1.8, s: 0.26 + Math.random() * 0.2, r: Math.random() * 6 }); h.m.position.set(f.x + (Math.random() - 0.5) * 1.2, f.y + f.d.h * f.size * 0.9, f.z + 0.9); }
  }

  const tell = (f, what) => hero.dispatchEvent(new CustomEvent("rock", { detail: { f, what } }));   // front.js listens and shows the name card
  let clock = 0, begun = false, after = null;
  const spot = new T.Vector3();
  function frame(dt, now) {
    if (!dt) settle();
    else {
      clock += dt; const n = Math.max(1, Math.round(dt * 240)); for (let i = 0; i < n; i++) step(dt / n);
      const mx = pointer.on ? pointer.x : 0, my = pointer.on ? pointer.y : 0; sway.x += (mx - sway.x) * Math.min(1, dt * 2.5); sway.y += (my - sway.y) * Math.min(1, dt * 2.5); aim();
    }
    letters.forEach((l) => { const p = Math.max(0.001, l.pop); l.mesh.scale.set(SIZE * (0.75 + 0.25 * p), SIZE * p, SIZE * (0.75 + 0.25 * p)); });
    for (const f of friends) { f.root.position.set(f.x, f.y, f.z); f.root.rotation.z = f.tilt; const q = clamp(f.squish, -0.22, 0.22); f.body.scale.set(1 + q * 0.6, 1 - q, 1 + q * 0.6); f.root.rotation.y = f === big ? 0 : (f.home < 0 ? 0.26 : -0.26); f.see(dt, view); }
    for (const o of floaters) { const t = clock * 0.5 + o.t; o.thing.position.set(o.x * (halfW * 0.86) + Math.sin(t * 0.5) * 0.25, 0.3 + o.y * (view.h / unit) * 0.82 + Math.sin(t) * 0.16, o.z); o.thing.rotation.set(0.05, Math.sin(t * 0.8) * 0.4 + (o.spin ? 0 : 0.05), o.spin + Math.sin(t * 0.7) * 0.08); }
    for (const h of hearts) { h.life -= dt; h.m.visible = h.life > 0; if (h.m.visible) { h.vy -= 1.2 * dt; h.m.position.x += h.vx * dt; h.m.position.y += h.vy * dt; h.vx *= 1 - dt; h.m.scale.setScalar(h.s * Math.min(1, h.life * 2.4)); h.m.rotation.set(0, Math.sin(clock * 5 + h.r) * 0.7, Math.sin(clock * 3 + h.r) * 0.3); } }
    for (const f of friends) {   // keep each invisible button over its rock
      const w = f.d.w * f.size, hgt = f.d.h * f.size; spot.set(f.x, f.y + hgt / 2, f.z).project(camera);
      const k = camera.userData.dist / (camera.userData.dist - f.z), W = Math.max(46, w * unit * k), H = Math.max(46, hgt * unit * k);
      f.box = { x: (spot.x + 1) / 2 * view.w - W / 2, y: (1 - spot.y) / 2 * view.h - H / 2, w: W, h: H };
      f.handle.style.cssText = `width:${W.toFixed(1)}px;height:${H.toFixed(1)}px;transform:translate(${f.box.x.toFixed(1)}px,${f.box.y.toFixed(1)}px)`;
    }
    after?.(dt);
  }

  /* ---- hands ---- */
  const pointer = { x: 0, y: 0, on: false };
  hero.addEventListener("pointermove", (e) => { if (e.pointerType !== "mouse") return; const b = hero.getBoundingClientRect(); pointer.on = true; pointer.x = (e.clientX - b.left) / b.width * 2 - 1; pointer.y = (e.clientY - b.top) / b.height * 2 - 1; }, { passive: true });
  hero.addEventListener("pointerleave", () => { pointer.on = false; });
  const ray = new T.Raycaster(), sheet = new T.Plane(), hitAt = new T.Vector3(), mouse = new T.Vector2();
  const touch = (e, z) => { const b = canvas.getBoundingClientRect(); mouse.set((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2); ray.setFromCamera(mouse, camera); sheet.set(new T.Vector3(0, 0, 1), -z); return ray.ray.intersectPlane(sheet, hitAt); };
  for (const f of friends) {
    const b = f.handle;
    const hop = (dx = 0) => { hint.classList.add("gone"); love(f); tell(f, "touch"); if (isStill()) { f.x = clamp(f.x + dx, ...edge(f)); view.dirty = true; Stage.wake(); return; } f.vy = f === big ? 8.4 : 7.4; f.vx = dx * 4.4; f.vsquish = 3; Stage.wake(); };
    b.addEventListener("pointerdown", (e) => {
      if (e.button) return; const p = touch(e, f.z); if (!p) return;
      f.held = { dx: p.x - f.x, dy: p.y - f.y, x: f.x, y: f.y + (e.pointerType === "mouse" ? 0.14 : 0), px: e.clientX, py: e.clientY, far: 0 }; f.love = 3; b.setPointerCapture(e.pointerId); hint.classList.add("gone"); tell(f, "lift");
    });
    b.addEventListener("pointermove", (e) => {
      if (!f.held) { f.love = Math.max(f.love, 0.35); return; }
      f.held.far = Math.max(f.held.far, Math.hypot(e.clientX - f.held.px, e.clientY - f.held.py)); const p = touch(e, f.z); if (!p) return;
      const [lo, hi] = edge(f); f.held.x = clamp(p.x - f.held.dx, lo - 0.4, hi + 0.4); f.held.y = clamp(p.y - f.held.dy, (f === big ? base + 0.3 : ground(f.x, f.z)), view.h / unit - f.d.h * f.size - 0.9); f.love = 1;
      if (isStill()) { f.x = clamp(f.held.x, lo, hi); view.dirty = true; Stage.wake(); }
    });
    const drop = (e) => { if (!f.held) return; const tap = e.type === "pointerup" && f.held.far < 8; f.held = null; if (tap) return hop(); tell(f, "touch"); f.vx = clamp(f.vx, -11, 11); f.vy = clamp(f.vy, -9, 8); };
    b.addEventListener("pointerup", drop); b.addEventListener("pointercancel", drop); b.addEventListener("lostpointercapture", drop);
    b.addEventListener("keydown", (e) => { const way = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (way) { e.preventDefault(); hop(way); } });
    b.addEventListener("click", (e) => { if (e.detail === 0) hop(); });
  }

  view = Stage.view({ canvas, scene, camera, frame, fit });
  layout(canvas.clientWidth < 640);
  new ResizeObserver(() => { view.w = 0; view.dirty = true; Stage.wake(); }).observe(pitch);
  /* the entrance, once: letters pop up, the big rock drops, the other two hop in */
  if (isStill()) settle();
  else {
    friends.forEach((f, i) => { f.y = 14 + i * 5; f.vy = 0; });
    letters.forEach((l, i) => setTimeout(() => { l.go = true; }, 120 + i * 70));
  }
  return { view, friends, floaters, love, settle, onframe: (f) => { after = f; } };
})();
