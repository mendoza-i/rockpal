/* FRIENDS. Builds a rock you can look at, dress and pet. The shapes come from models.js. */
const Friends = (() => {
  if (!Stage.ok) return null;
  const T = THREE, V = (a) => new T.Vector3(...a), up = new T.Vector3(0, 0, 1);
  const ink = new T.MeshPhysicalMaterial({ color: "#2a1020", roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.1 });
  const white = new T.MeshPhysicalMaterial({ color: "#ffffff", roughness: 0.25, clearcoat: 0.25, clearcoatRoughness: 0.1 });
  const gold = new T.MeshPhysicalMaterial({ color: "#f0b64a", roughness: 0.25, metalness: 0.75, clearcoat: 0.6 });
  const spark = new T.MeshBasicMaterial({ color: "#ffffff", toneMapped: false });
  const ball = new T.SphereGeometry(1, 40, 24), dot = new T.CircleGeometry(1, 28);

  /* where everyone is looking: a point on the screen, or nowhere */
  const look = { x: 0, y: 0, until: 0 };
  const lookAt = (x, y, ms = 2600) => { look.x = x; look.y = y; look.until = performance.now() + ms; };
  addEventListener("pointermove", (e) => { if (e.pointerType === "mouse") lookAt(e.clientX, e.clientY); }, { passive: true });
  addEventListener("pointerdown", (e) => lookAt(e.clientX, e.clientY, 1600), { passive: true });
  addEventListener("focusin", (e) => { const b = e.target.getBoundingClientRect?.(); if (b?.width) lookAt(b.left + b.width / 2, b.top + b.height / 2); });
  let push = 0, lastY = scrollY;
  addEventListener("scroll", () => { push += T.MathUtils.clamp(scrollY - lastY, -50, 50); lastY = scrollY; }, { passive: true });
  const glances = [[0, 0], [0, 0], [-0.8, 0], [0.8, 0], [0.1, -0.8], [-0.5, 0.7], [0.6, 0.6]];

  /* One loose pupil with two sparkles. e: where it sits and which way it faces. */
  function eyeball(e, r, size, i, dark = ink, light = spark) {
    const g = new T.Group(), pupil = new T.Group(), p = r * size, disc = new T.Mesh(ball, dark);
    g.position.copy(V(e.p)); g.quaternion.setFromUnitVectors(up, V(e.a).normalize()); disc.scale.set(p, p, p * 0.22); pupil.add(disc);
    for (const [x, y, s] of [[-0.32, 0.36, 0.27], [0.34, -0.36, 0.13]]) { const k = new T.Mesh(dot, light); k.scale.setScalar(p * s); k.position.set(p * x, p * y, p * 0.225); pupil.add(k); }
    g.add(pupil); return { g, pupil, x: 0, y: -1, vx: 0, vy: 0, loose: 0.85 + i * 0.16, room: r * (1 - size) * 0.94, z: r * 0.34 };
  }

  /* Loose pupils: they have weight, they swing, they bounce off the edge */
  const at = new T.Vector3(), q = new T.Quaternion(), ax = new T.Vector3(), ay = new T.Vector3();
  function see(me, dt, view) {
    const now = performance.now(), watching = now < look.until, box = watching ? view.canvas.getBoundingClientRect() : null;
    if (!watching && now > me.next) { me.glance = glances[Math.floor(Math.random() * glances.length)]; me.next = now + 1500 + Math.random() * 2400; }
    me.grow += ((me.love > 0 ? 1.13 : 1) - me.grow) * Math.min(1, dt * 7); me.love = Math.max(0, me.love - dt);
    for (const e of me.eyes) {
      let [tx, ty] = me.glance;
      if (watching) {
        e.g.getWorldPosition(at); at.project(view.camera);
        const dx = look.x - (box.left + (at.x + 1) / 2 * box.width), dy = (box.top + (1 - at.y) / 2 * box.height) - look.y, far = Math.hypot(dx, dy) || 1, reach = Math.min(1, far / 90);
        e.g.getWorldQuaternion(q); ax.set(1, 0, 0).applyQuaternion(q); ay.set(0, 1, 0).applyQuaternion(q);     // the eye may be tilted or turned
        tx = (dx * ax.x + dy * ax.y) / far * reach; ty = (dx * ay.x + dy * ay.y) / far * reach;
      }
      for (let k = 0; k < 3 && dt; k++) {
        const s = dt / 3;
        e.vx += ((tx - e.x) * 130 - e.vx * 7 * e.loose + me.pushX) * s; e.vy += ((ty - e.y) * 130 - e.vy * 7 * e.loose + me.pushY + push * 5) * s;
        e.x += e.vx * s; e.y += e.vy * s;
        const r = Math.hypot(e.x, e.y);
        if (r > 1) { const nx = e.x / r, ny = e.y / r, out = e.vx * nx + e.vy * ny; e.x = nx; e.y = ny; if (out > 0) { e.vx -= 1.5 * out * nx; e.vy -= 1.5 * out * ny; } }
      }
      if (!dt) { e.x = 0; e.y = -0.35; }
      const slack = e.room / Math.max(1, me.grow); e.pupil.position.set(e.x * slack, e.y * slack, e.z); e.pupil.scale.setScalar(me.big ? 1 : me.grow);
    }
    me.pushX *= 0.8; me.pushY *= 0.8;
  }

  function make(kind, { shadow = true } = {}) {
    const d = MODELS.friends[kind], root = new T.Group(), body = new T.Group(); root.add(body);
    const paint = Stage.picture(d.tex), shiny = kind === "luxury";
    const stone = new T.Mesh(Stage.shape(d.m), new T.MeshPhysicalMaterial({ color: { classic: "#e2e6ea", mini: "#cbdce8", luxury: "#e9e0f2" }[kind], map: paint, bumpMap: paint, bumpScale: shiny ? 0 : 1.1, roughness: shiny ? 0.2 : 0.78, clearcoat: shiny ? 0.4 : 0, clearcoatRoughness: 0.08, sheen: shiny ? 0 : 0.35, sheenColor: new T.Color("#ffe9ee"), sheenRoughness: 0.6 }));
    stone.castShadow = shadow; stone.receiveShadow = true; body.add(stone);

    const eyes = d.eyes.map((e, i) => {
      const eye = eyeball(e, d.r, d.pupil, i), back = new T.Mesh(ball, white); back.scale.set(d.r, d.r, d.r * 0.36); back.castShadow = shadow; eye.g.add(back);
      if (shiny) { const r = new T.Mesh(ball, gold); r.scale.set(d.r * 1.13, d.r * 1.13, d.r * 0.24); eye.g.add(r); }
      body.add(eye.g); return eye;
    });
    const mouth = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(d.smile.map(V)), 32, 0.028, 10), ink); body.add(mouth);
    for (const p of [d.smile[0], d.smile.at(-1)]) { const c = new T.Mesh(ball, ink); c.scale.setScalar(0.028); c.position.copy(V(p)); body.add(c); }

    const me = { kind, d, root, body, eyes, glance: [0, 0], next: 0, pushX: 0, pushY: 0, love: 0, grow: 1, hat: null, big: d.pupil > 0.8 };
    me.see = (dt, view) => see(me, dt, view);
    me.wear = (name) => {
      if (me.hat) { body.remove(me.hat); me.hat = null; }
      if (!name) return;
      const g = new T.Group(), bow = name === "bow", spot = d.tops[bow ? "side" : "hat"];
      const m = new T.Mesh(Stage.shape(bow ? MODELS.toys.bow : MODELS.wear[name]), bow ? Stage.puffy("#ff7d9e") : Stage.soft()); m.castShadow = true; m.receiveShadow = true;
      if (bow) { const k = new T.Mesh(ball, Stage.puffy("#ff7d9e")); k.scale.set(0.17, 0.2, 0.17); k.position.z = 0.05; g.add(k); m.scale.setScalar(0.86); g.add(m); g.position.copy(V(spot.p)).add(new T.Vector3(0.02, 0.06, 0.12)); g.rotation.set(-0.42, 0.25, -0.42); }
      else {
        const [size, sink, lean] = { tophat: [1, 0.09, -0.12], party: [1, 0.08, 0.12], beanie: [1.3, 0.3, -0.05], flowers: [1.22, 0.14, 0] }[name];
        m.scale.setScalar(size * (kind === "luxury" ? 0.92 : 1)); g.add(m); g.position.copy(V(spot.p)); g.position.y -= sink; g.rotation.set(name === "flowers" ? 0.16 : 0.05, 0, lean);
      }
      me.hat = g; body.add(g);
    };
    return me;
  }
  addEventListener("scroll", () => { requestAnimationFrame(() => { push *= 0.6; }); }, { passive: true });
  setInterval(() => { push *= 0.3; if (Math.abs(push) < 0.5) push = 0; }, 80);
  /* A stand you can turn: drag sideways, or use the arrow keys. Used by the family portraits and the dressing table. */
  function turntable(handle, { rest = 0, sway = 0.16 } = {}) {
    const t = { angle: rest, speed: 0, held: null, idle: 0, touched: false }; let clock = Math.random() * 6;
    handle.addEventListener("pointerdown", (e) => { if (e.button) return; t.held = { x: e.clientX, a: t.angle }; handle.setPointerCapture(e.pointerId); Stage.wake(); });
    handle.addEventListener("pointermove", (e) => { if (!t.held) return; const a = t.held.a + (e.clientX - t.held.x) * 0.011; t.speed = (a - t.angle) * 30; t.angle = a; t.touched = true; t.idle = 0; t.onmove?.(); });
    const drop = () => { t.held = null; }; for (const n of ["pointerup", "pointercancel", "lostpointercapture"]) handle.addEventListener(n, drop);
    handle.addEventListener("keydown", (e) => { const way = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!way) return; e.preventDefault(); t.idle = 0; t.touched = true; if (isStill()) { t.angle += way * 0.5; t.onmove?.(); } else t.speed += way * 3.4; });
    t.step = (dt) => {
      if (!dt) return t.angle;
      clock += dt; t.idle += dt;
      if (!t.held) { t.angle += t.speed * dt; t.speed *= Math.exp(-2.6 * dt); if (t.idle > 1.6) { const home = rest + Math.round((t.angle - rest) / (Math.PI * 2)) * Math.PI * 2; t.angle += (home - t.angle) * Math.min(1, dt * 1.4); } }   // then it turns back to face you
      return t.angle + (t.held ? 0 : Math.sin(clock * 0.7) * sway);
    };
    return t;
  }
  return { make, lookAt, V, eyeball, see, turntable, spark };
})();
