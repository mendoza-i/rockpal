/* THE ROCKS. A live portrait for each one, and the card that opens with the details. */
{
  const card = document.getElementById("rock-card"), get = (id) => document.getElementById(id);
  let stage = null;

  if (Stage.ok) {
    const T = THREE, light = (scene, shade) => { Stage.sun(scene, { x: -3, y: 7, z: 5, reach: 3.2, power: 1.8, shade }); scene.environmentIntensity = 0.75; };

    /* the three on the page: they wake up when you point at them */
    document.querySelectorAll("[data-portrait]").forEach((canvas) => {
      const kind = canvas.dataset.portrait, scene = new T.Scene(), camera = new T.PerspectiveCamera(20, 1, 0.5, 60), f = Friends.make(kind), home = { mini: 0.2, classic: 0, luxury: -0.2 }[kind];
      light(scene, 0.2); scene.add(f.root); let clock = Math.random() * 6, hop = 0, vhop = 0;
      canvas.closest(".kind").addEventListener("pointerenter", () => { f.love = 1.2; if (!isStill()) vhop = 3.6; });
      const view = Stage.view({
        canvas, scene, camera, fit: (w, h, c) => { c.position.set(0, 2.5, 10.8 * Math.max(1, h / w)); c.lookAt(0, 1.18, 0); },
        frame: (dt) => { clock += dt; f.root.rotation.y = home + Math.sin(clock * 0.6) * 0.1; vhop -= 22 * dt; hop += vhop * dt; if (hop < 0) { hop = 0; vhop = vhop < -1.5 ? -vhop * 0.3 : 0; } f.root.position.y = hop; f.see(dt, view); }
      });
    });

    /* the one in the card: turn it all the way around */
    const scene = new T.Scene(), camera = new T.PerspectiveCamera(20, 1, 0.5, 60), rocks = {}, stand = Friends.turntable(card.querySelector(".turn"), { rest: 0, sway: 0.18 }), tip = card.querySelector(".tip");
    light(scene, 0.22); let now = null;
    const view = Stage.view({ canvas: get("rock-3d"), scene, camera, fit: (w, h, c) => { c.position.set(0, 2.6, 11.2 * Math.max(1, h / w)); c.lookAt(0, 1.1, 0); }, frame: (dt) => { now.root.rotation.y = stand.step(dt); now.see(dt, view); } });
    stand.onmove = () => { tip.classList.add("gone"); view.dirty = true; Stage.wake(); };
    card.querySelector(".turn").addEventListener("click", () => { now.love = 1.6; });
    now = rocks.classic = Friends.make("classic"); scene.add(now.root);
    stage = (kind) => { scene.remove(now.root); now = rocks[kind] ??= Friends.make(kind); scene.add(now.root); now.love = 1.4; stand.angle = isStill() ? 0 : -0.8; stand.speed = 0; stand.idle = 9; view.dirty = true; Stage.wake(); };   // it turns to face you
  }

  document.querySelectorAll("[data-open]").forEach((b) => b.addEventListener("click", () => {
    const el = b.closest(".kind"), kind = el.dataset.rock;
    get("rock-title").textContent = el.querySelector("h2").textContent;
    get("rock-more").replaceChildren(...[...el.querySelector(".more").children].map((n) => n.cloneNode(true)));
    get("rock-price").textContent = el.querySelector(".price").textContent;
    get("rock-poster").src = `assets/img/${kind}.webp`;
    get("rock-look").dataset.rock = kind; get("rock-adopt").dataset.pick = kind;
    stage?.(kind); card.showModal(); get("rock-title").focus();
  }));
}
