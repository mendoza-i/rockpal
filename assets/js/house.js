/* THEIR HOUSE. A tiny room with real light painted onto it, once for each of six hours.
   The room and its light are big, so they load only when someone opens this page. */
const Home = (() => {
  const day = document.getElementById("house"), note = document.getElementById("hour-note"), buttons = [...day.querySelectorAll(".hours button")], house = day.querySelector(".house"), tip = house.querySelector(".tip");
  let hour = "09", chosen = false, room = null;
  const set = (h) => {
    hour = h; day.dataset.hour = h;
    buttons.forEach((b) => { b.setAttribute("aria-pressed", b.dataset.hour === h); if (b.dataset.hour === h) note.textContent = b.dataset.note; });
    room?.show(h);
  };
  buttons.forEach((b) => b.addEventListener("click", () => { chosen = true; set(b.dataset.hour); }));
  /* The day moves on by itself until someone picks an hour */
  setInterval(() => {
    if (chosen || isStill() || document.hidden || house.classList.contains("away")) return;
    const i = buttons.findIndex((b) => b.dataset.hour === hour); set(buttons[(i + 1) % buttons.length].dataset.hour);
  }, 5200);
  if (!Stage.ok) { tip.hidden = true; return { set }; }

  const T = THREE, folder = "assets/house/";
  const load = (name) => new Promise((done, fail) => { const s = document.createElement("script"); s.src = folder + name + ".js"; s.onload = done; s.onerror = fail; document.head.append(s); });
  const lights = {};
  window.houseLight = (h, src) => { const i = new Image(); lights[h] = { i, ready: new Promise((r) => { i.onload = r; }) }; i.src = src; };

  let asked = false;
  const fetchRoom = async () => {
    if (asked) return; asked = true;
    try { await Promise.all([load("room"), load("light-" + hour)]); await build(); }
    catch (why) { console.warn("The house stays a picture:", why); return; }      // no luck? the still picture stays
    for (const b of buttons) if (!lights[b.dataset.hour]) await load("light-" + b.dataset.hour).catch(() => {});
  };
  new IntersectionObserver(([e]) => { if (e.isIntersecting) fetchRoom(); }).observe(house);
  document.querySelectorAll('a[href="#house"]').forEach((a) => a.addEventListener("pointerenter", fetchRoom, { once: true }));   // a head start when someone points at the link

  async function build() {
    const canvas = document.getElementById("house-3d"), scene = new T.Scene(), camera = new T.PerspectiveCamera(22, 1, 1, 90), world = new T.Group(); scene.add(world);
    const paint = (h) => { if (!lights[h]) return null; if (!lights[h].t) { const t = lights[h].t = new T.Texture(lights[h].i); t.colorSpace = T.NoColorSpace; t.generateMipmaps = false; t.minFilter = T.LinearFilter; lights[h].ready.then(() => { t.needsUpdate = true; }); } return lights[h].t; };
    await lights[hour].ready;
    const u = { a: { value: paint(hour) }, b: { value: paint(hour) }, k: { value: 1 } };
    const skin = new T.ShaderMaterial({ uniforms: u, vertexShader: "varying vec2 v; void main() { v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }", fragmentShader: "uniform sampler2D a, b; uniform float k; varying vec2 v; void main() { gl_FragColor = vec4(mix(texture2D(a, v).rgb, texture2D(b, v).rgb, k), 1.); }" });
    for (const piece of HOUSE.m) world.add(new T.Mesh(Stage.shape(piece), skin));

    /* loose pupils, and the old photos in the frames. They follow the light of the hour. */
    const glow = { "06": "#f6d9d3", "09": "#fffaf4", "12": "#ffffff", "17": "#f8cfc0", "21": "#d9b9d2", "03": "#a9aee6" }, tint = new T.Color(glow[hour]);
    const dark = new T.MeshBasicMaterial({ color: "#2a1020", toneMapped: false }), spark = new T.MeshBasicMaterial({ color: tint, toneMapped: false });
    const pals = HOUSE.eyes.map((f) => { const eyes = f.eyes.map((e, i) => { const y = Friends.eyeball(e, f.r, f.pupil, i, dark, spark); world.add(y.g); return y; }); return { eyes, glance: [0, 0], next: 0, pushX: 0, pushY: 0, love: 0, grow: 1, big: f.pupil > 0.8 }; });
    const frames = ["first-day", "reunion", "beach"].map((name, i) => {
      const f = HOUSE.frames[i], t = new T.Texture(), pic = new Image(), m = new T.MeshBasicMaterial({ map: t, toneMapped: false, color: tint }); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8;
      const a = f.w / f.h; pic.onload = () => { const p = pic.width / pic.height; t.repeat.set(Math.min(1, a / p), Math.min(1, p / a)); t.offset.set((1 - t.repeat.x) / 2, (1 - t.repeat.y) / 2); t.image = pic; t.needsUpdate = true; view.dirty = true; Stage.wake(); }; pic.src = HOUSE.photos[name];
      const q = new T.Mesh(new T.PlaneGeometry(f.w, f.h), m); q.position.set(...f.p); world.add(q); return m;
    });

    /* look around: drag, or arrow keys. It never turns far enough to see behind the walls. */
    const handle = house.querySelector(".turn"), lo = -24, hi = 25; let held = null, angle = 0, speed = 0, clock = 0, tall = 0, wide = 0;
    handle.addEventListener("pointerdown", (e) => { if (e.button) return; held = { x: e.clientX, a: angle }; handle.setPointerCapture(e.pointerId); });
    handle.addEventListener("pointermove", (e) => { if (!held) return; const a = T.MathUtils.clamp(held.a + (e.clientX - held.x) * 0.14, lo, hi); speed = (a - angle) * 20; angle = a; tip.classList.add("gone"); view.dirty = true; Stage.wake(); });
    for (const n of ["pointerup", "pointercancel", "lostpointercapture"]) handle.addEventListener(n, () => { held = null; });
    handle.addEventListener("keydown", (e) => { const way = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!way) return; e.preventDefault(); tip.classList.add("gone"); if (isStill()) { angle = T.MathUtils.clamp(angle + way * 8, lo, hi); view.dirty = true; Stage.wake(); } else speed += way * 42; });

    const view = Stage.view({
      canvas, scene, camera,
      fit: (w, h, c) => { const need = Math.max(12.9 / (w / h), 10.3); c.userData.d = need / 2 / Math.tan(c.fov * Math.PI / 360); },
      frame: (dt) => {
        clock += dt; if (!held) { angle += speed * dt; speed *= Math.exp(-3.4 * dt); if (angle < lo || angle > hi) { angle = T.MathUtils.clamp(angle, lo, hi); speed = 0; } }
        const a = (31 - T.MathUtils.clamp(angle + (held ? 0 : Math.sin(clock * 0.35) * 3.5), lo - 3, hi + 3)) * Math.PI / 180, d = camera.userData.d, e = 0.44; camera.position.set(Math.sin(a) * Math.cos(e) * d, 1.72 + Math.sin(e) * d, Math.cos(a) * Math.cos(e) * d); camera.lookAt(0, 1.72, 0); camera.updateMatrixWorld();
        u.k.value = dt ? Math.min(1, u.k.value + dt / 1.1) : 1;
        const g = new T.Color(glow[hour]); tint.lerp(g, dt ? Math.min(1, dt * 3) : 1); frames.forEach((m) => m.color.copy(tint)); spark.color.copy(tint);
        pals.forEach((p) => Friends.see(p, dt, view));
      }
    });
    room = { show: async (h) => {
      if (!lights[h]) await load("light-" + h).catch(() => {});
      if (!lights[h]) return; await lights[h].ready; if (hour !== h) return;
      u.a.value = u.b.value; u.b.value = paint(h); u.k.value = 0; view.dirty = true; Stage.wake();
    } };
    house.classList.add("ready");
    if (u.b.value !== paint(hour)) room.show(hour);
  }
  return { set };
})();
