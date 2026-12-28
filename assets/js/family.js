/* FAMILY PORTRAITS. One small live scene per rock. Drag to turn them. The last one peeks over the big button. */
if (Stage.ok) {
  const T = THREE;
  const heart = () => { const m = new T.Mesh(Stage.shape(MODELS.toys.heart), Stage.puffy("#ff5f88")); m.visible = false; return m; };

  document.querySelectorAll("[data-portrait]").forEach((canvas) => {
    const kind = canvas.dataset.portrait, scene = new T.Scene(), camera = new T.PerspectiveCamera(20, 1, 0.5, 60), f = Friends.make(kind), handle = canvas.parentElement.querySelector(".turn");
    Stage.sun(scene, { x: -3, y: 7, z: 5, reach: 3.2, power: 1.8, shade: 0.2 }); scene.environmentIntensity = 0.75; scene.add(f.root);
    const stand = Friends.turntable(handle, { rest: { mini: 0.24, classic: 0, luxury: -0.24 }[kind] }), love = Array.from({ length: 5 }, heart); love.forEach((h) => scene.add(h));
    let joy = 0, hop = 0, vhop = 0;
    const pet = () => { f.love = 1.6; if (!isStill()) { joy = 1.4; vhop = 5; } Stage.wake(); };
    handle.addEventListener("click", () => { if (Math.abs(stand.speed) < 0.6) pet(); });
    handle.addEventListener("pointerenter", () => { f.love = Math.max(f.love, 0.9); });
    const view = Stage.view({
      canvas, scene, camera,
      fit: (w, h, c) => { c.position.set(0, 2.5, 10.6 * Math.max(1, h / w)); c.lookAt(0, 1.18, 0); },
      frame: (dt) => {
        f.root.rotation.y = stand.step(dt);
        vhop -= 22 * dt; hop += vhop * dt; if (hop < 0) { hop = 0; vhop = vhop < -1.5 ? -vhop * 0.3 : 0; }
        f.root.position.y = hop; joy = Math.max(0, joy - dt);
        love.forEach((h, i) => { const t = 1.4 - joy - i * 0.09; h.visible = joy > 0 && t > 0; if (h.visible) { h.position.set(Math.sin(i * 2.6) * (0.5 + t * 0.7), f.d.h + 0.1 + t * 1.1, 0.7); h.scale.setScalar(0.26 * Math.min(1, t * 5) * Math.min(1, joy * 3)); h.rotation.y = Math.sin(t * 6 + i) * 0.7; } });
        f.see(dt, view);
      }
    });
    stand.onmove = () => { view.dirty = true; Stage.wake(); };
  });

  const canvas = document.getElementById("peek-3d"), scene = new T.Scene(), camera = new T.PerspectiveCamera(20, 2, 0.5, 60), f = Friends.make("mini", { shadow: false });
  Stage.sun(scene, { x: -3, y: 7, z: 6, reach: 3, power: 1.8, shade: 0 }); scene.environmentIntensity = 0.75; scene.add(f.root); f.wear("flowers");
  let t = 0;
  const view = Stage.view({ canvas, scene, camera, fit: (w, h, c) => { const d = 1.72 / 2 / Math.tan(Math.PI / 18); c.position.set(0, 1.27, d); c.lookAt(0, 1.27, 0); }, frame: (dt) => { t += dt; f.root.position.y = Math.sin(t * 0.8) * 0.06; f.root.rotation.z = Math.sin(t * 0.5) * 0.05; f.see(dt, view); } });
}
