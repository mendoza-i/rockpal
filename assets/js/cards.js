/* CARDS THAT OPEN. Rock details and album photos. Close with the X, Escape, or a click outside. */
document.querySelectorAll("dialog").forEach((d) => {
  d.querySelector(".close")?.addEventListener("click", () => d.close());
  d.addEventListener("click", (e) => { if (e.target === d) d.close(); });
});

/* A rock's details, with a big live rock to turn around. The words come from its card on the page. */
const openRock = (() => {
  const get = (id) => document.getElementById(id), card = get("rock-card");
  let show3d = null;

  if (Stage.ok) {
    const T = THREE, scene = new T.Scene(), camera = new T.PerspectiveCamera(20, 1, 0.5, 60), rocks = {}, handle = card.querySelector(".turn"), stand = Friends.turntable(handle, { rest: 0, sway: 0.18 }), tip = card.querySelector(".tip");
    Stage.sun(scene, { x: -3, y: 7, z: 5, reach: 3.2, power: 1.8, shade: 0.22 }); scene.environmentIntensity = 0.75;
    let now = null;
    const view = Stage.view({
      canvas: get("rock-3d"), scene, camera,
      fit: (w, h, c) => { c.position.set(0, 2.6, 11.2 * Math.max(1, h / w)); c.lookAt(0, 1.1, 0); },
      frame: (dt) => { if (!now) return; now.root.rotation.y = stand.step(dt); now.see(dt, view); }
    });
    stand.onmove = () => { tip.classList.add("gone"); view.dirty = true; Stage.wake(); };
    handle.addEventListener("click", () => { now.love = 1.6; });
    show3d = (kind) => {
      if (now) scene.remove(now.root);
      now = rocks[kind] ??= Friends.make(kind); scene.add(now.root); now.love = 1.4;
      stand.angle = isStill() ? 0 : -0.8; stand.speed = 0; stand.idle = 9;      // it turns to face you
      view.dirty = true; Stage.wake();
    };
  }

  const open = (kind) => {
    const el = document.querySelector(`.kind[data-rock="${kind}"]`);
    get("rock-title").textContent = el.querySelector("h3").textContent;
    get("rock-line").textContent = el.querySelector("p").textContent.split(". ")[0].replace(/\.?$/, ".");
    get("rock-more").replaceChildren(...[...el.querySelector(".more").children].map((n) => n.cloneNode(true)));
    get("rock-price").textContent = el.querySelector(".price").textContent;
    get("rock-poster").src = `assets/img/${kind}.webp`;
    get("rock-look").dataset.rock = kind;
    get("rock-adopt").dataset.pick = kind;
    show3d?.(kind);
    card.showModal();
    get("rock-title").focus();
  };
  document.querySelectorAll("[data-open]").forEach((button) => button.addEventListener("click", () => open(button.dataset.open)));
  get("rock-adopt").addEventListener("click", () => card.close());              // then the link jumps to the form
  return open;
})();

/* The album: a photo opens in its own card, with the arrow keys or buttons for the next one */
{
  const card = document.getElementById("photo-card"), img = document.getElementById("photo-img"), text = document.getElementById("photo-text"), photos = [...document.querySelectorAll(".photos button")];
  let i = 0;
  const show = (n) => {
    i = (n + photos.length) % photos.length;
    const p = photos[i].querySelector("img");
    img.src = p.getAttribute("src"); img.alt = p.alt; img.width = p.width; img.height = p.height;
    text.textContent = photos[i].querySelector("span").textContent;
  };
  photos.forEach((b, n) => b.addEventListener("click", () => { show(n); card.showModal(); document.getElementById("photo-next").focus(); }));
  document.getElementById("photo-back").addEventListener("click", () => show(i - 1));
  document.getElementById("photo-next").addEventListener("click", () => show(i + 1));
  card.addEventListener("keydown", (e) => { const way = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (way) { e.preventDefault(); show(i + way); } });
}
