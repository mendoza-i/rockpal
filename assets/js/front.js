/* THE FRONT PAGE. A name card for the rock you touch, and four live cards:
   what the rocks are doing right now, today's look, a pile of photos, and a question that turns over. */
{
  const get = (id) => document.getElementById(id), one = (n) => Math.floor(Math.random() * n), phone = () => innerWidth <= 640;

  /* ---- the name card ---- */
  if (Hero) {
    const tag = get("tag"), hero = get("home"), pitch = hero.querySelector(".pitch"), at = { x: 0, y: 0 }, goal = { x: 0, y: 0 };
    let who = null, wait = 0, hover = 0, touched = false, fresh = false;
    const hide = () => { clearTimeout(wait); clearTimeout(hover); tag.hidden = true; who = null; };
    const show = (f) => {
      if (who === f) return;
      const el = document.querySelector(`.kind[data-rock="${f.kind}"]`);
      get("tag-name").textContent = el.querySelector("h3").textContent;
      get("tag-line").textContent = el.querySelector("p").textContent.split(". ")[1];
      get("tag-price").textContent = el.querySelector(".price").textContent;
      get("tag-adopt").dataset.pick = get("tag-open").dataset.kind = f.kind;
      tag.classList.remove("pop"); tag.hidden = false; void tag.offsetWidth; tag.classList.add("pop");
      who = f; fresh = true; Hero.view.dirty = true; Stage.wake();
    };
    const soon = (f, ms) => { clearTimeout(wait); wait = setTimeout(() => show(f), ms); };

    /* above the small rocks, beside the big one, and never on top of the words */
    Hero.onframe((dt) => {
      if (!who) return;
      const text = pitch.getBoundingClientRect(), top = hero.getBoundingClientRect().top, below = text.bottom - top, w = tag.offsetWidth, h = tag.offsetHeight, W = Hero.view.w, H = Hero.view.h, b = who.box;
      let x, y, side = "";
      if (phone()) { x = 0; y = Math.min(H, innerHeight - Math.max(top, 0)) - h - 8; }        // a slim bar under the rocks
      else if (who.kind === "classic") {
        const right = b.x + b.w + w < W - 12; side = right ? "right" : "left"; x = right ? b.x + b.w + 2 : b.x - w - 2; y = Math.max(below - 40, b.y + b.h * 0.42 - h);
      } else { x = Math.min(W - w - 16, Math.max(16, b.x + b.w / 2 - w / 2)); y = Math.max(below - 60, b.y - h - 16); tag.style.setProperty("--tail", (b.x + b.w / 2 - x) + "px"); }
      y = Math.min(y, H - h);
      if (fresh || Math.hypot(x - goal.x, y - goal.y) > 9) { goal.x = x; goal.y = y; }      // ignores tiny wobbles, so the buttons hold still
      const k = fresh || !dt || Math.hypot(goal.x - at.x, goal.y - at.y) < 0.4 ? 1 : Math.min(1, dt * 10); fresh = false; at.x += (goal.x - at.x) * k; at.y += (goal.y - at.y) * k;
      tag.classList.toggle("right", side === "right"); tag.classList.toggle("left", side === "left");
      tag.style.translate = `${at.x.toFixed(1)}px ${at.y.toFixed(1)}px`;
    });
    hero.addEventListener("rock", ({ detail: { f, what } }) => { touched = true; if (what === "lift") hide(); else soon(f, 420); });
    for (const f of Hero.friends) {
      f.handle.addEventListener("pointerenter", (e) => { if (e.pointerType === "mouse" && !f.held) { touched = true; clearTimeout(hover); hover = setTimeout(() => show(f), 160); } });
      f.handle.addEventListener("pointerleave", () => clearTimeout(hover));
      f.handle.addEventListener("focus", () => { if (f.handle.matches(":focus-visible")) soon(f, 60); });
    }
    get("tag-open").addEventListener("click", (e) => openRock(e.currentTarget.dataset.kind));
    addEventListener("keydown", (e) => { if (e.key === "Escape" && !document.querySelector("dialog[open]")) hide(); });
    addEventListener("pointerdown", (e) => { if (phone() && who && !e.target.closest(".tag, .hold")) hide(); });
    if (innerWidth > 900) setTimeout(() => { if (!touched) show(Hero.friends[0]); }, isStill() ? 0 : 3200);      // the big one says hello first
  }

  /* ---- right now at their house: follows the visitor's own clock ---- */
  {
    const card = get("now");
    const tick = () => {
      const d = new Date(), t = d.getHours() + d.getMinutes() / 60, hour = t < 4.5 ? "03" : t < 8 ? "06" : t < 11 ? "09" : t < 15 ? "12" : t < 19 ? "17" : "21";
      get("now-time").textContent = d.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" }).replace(" ", "\u00a0") + ", their house";
      get("now-line").textContent = document.querySelector(`.hours [data-hour="${hour}"] span`).textContent;
      if (card.dataset.hour !== hour) { card.dataset.hour = hour; get("now-pic").src = `assets/img/now-${hour}.webp`; }
    };
    tick(); setInterval(tick, 10000);
    card.addEventListener("click", () => document.querySelector(`.hours [data-hour="${card.dataset.hour}"]`).click());
  }

  /* ---- today's look: a new outfit every day, or whenever you ask for one ---- */
  {
    const form = get("papers"), kinds = Object.keys(Shop.kinds), hats = [...form.querySelectorAll('[name="hat"]')].filter((x) => x.value), bed = get("bed-cushion");
    const looks = []; for (const k of kinds) for (const hat of hats) for (const sits of [false, true]) looks.push({ k, hat, sits });
    let i = (Math.floor(Date.now() / 864e5) * 7) % looks.length, wear = null;
    if (Stage.ok) {
      const T = THREE, scene = new T.Scene(), camera = new T.PerspectiveCamera(20, 1, 0.5, 60), rocks = {}, spot = new T.Group(), cushion = new T.Mesh(Stage.shape(MODELS.wear.cushion), Stage.soft());
      Stage.sun(scene, { x: -3.5, y: 8, z: 5.5, reach: 3.6, power: 1.8, shade: 0.22 }); scene.environmentIntensity = 0.75; scene.add(spot);
      cushion.castShadow = cushion.receiveShadow = true; cushion.scale.setScalar(1.12); spot.add(cushion);
      let now = null, clock = 0, spin = 0, hop = 0, vhop = 0;
      const view = Stage.view({
        canvas: get("today-3d"), scene, camera, fit: (w, h, c) => { const k = Math.max(1, h / w * 0.96); c.position.set(0, 3.2, 14.2 * k); c.lookAt(0, 1.55, 0); },
        frame: (dt) => { if (!now) return; clock += dt; spin *= Math.exp(-4 * dt); if (!dt) spin = hop = 0; vhop -= 24 * dt; hop += vhop * dt; if (hop < 0) { hop = 0; vhop = vhop < -1.5 ? -vhop * 0.3 : 0; } spot.rotation.y = Math.sin(clock * 0.6) * 0.18 + spin; now.root.position.y = (cushion.visible ? 0.5 : 0) + hop; now.see(dt, view); }
      });
      wear = (l, again) => { if (now) spot.remove(now.root); now = rocks[l.k] ??= Friends.make(l.k); spot.add(now.root); now.wear(l.hat.value); cushion.visible = l.sits; now.love = 1.3; if (again && !isStill()) { spin = -Math.PI * 2; if (hop < 0.05) vhop = 6; } view.dirty = true; Stage.wake(); };
    }
    const show = (again) => {
      const l = looks[i], total = Shop.kinds[l.k].price + Number(l.hat.dataset.price) + (l.sits ? Number(bed.dataset.price) : 0);
      get("today-line").textContent = `${Shop.kinds[l.k].title} in a ${l.hat.dataset.name}${l.sits ? ", on a " + bed.dataset.name : ""}. ${Shop.money(total)}`;
      get("today-poster").src = `assets/img/${l.k}.webp`; wear?.(l, again);
    };
    get("today-next").addEventListener("click", () => { let n; do n = one(looks.length); while (looks[n].k === looks[i].k && looks[n].hat === looks[i].hat); i = n; show(true); });
    get("today-adopt").addEventListener("click", () => { const l = looks[i]; l.hat.checked = true; (l.sits ? bed : get("bed-none")).checked = true; Shop.pick(l.k); });
    show(false);
  }

  /* ---- a pile of photos: the top one slides away, and a tap opens it ---- */
  {
    const pile = get("stack"), photos = [...document.querySelectorAll(".photos button")]; let top = 0;
    const cards = [0, 1, 2].map((n) => { const c = document.createElement("span"); c.className = "shot"; c.append(new Image(), document.createElement("span")); pile.append(c); return c; });
    const fill = (c, n) => { const p = photos[n % photos.length]; c.firstChild.src = p.querySelector("img").getAttribute("src"); c.firstChild.alt = ""; c.lastChild.textContent = p.querySelector("span").textContent.split(/[.!]/)[0]; };
    cards.forEach((c, n) => { c.dataset.at = n; fill(c, n); });
    setInterval(() => {
      if (isStill() || document.hidden || pile.matches(":hover, :focus-visible") || pile.getBoundingClientRect().bottom < 0) return;
      const gone = cards.shift(); gone.dataset.at = "off"; cards.forEach((c, n) => { c.dataset.at = n; }); top = (top + 1) % photos.length;
      setTimeout(() => { gone.style.transition = "none"; gone.dataset.at = 2; fill(gone, top + 2); void gone.offsetWidth; gone.style.transition = ""; }, 560); cards.push(gone);
    }, 3400);
    pile.addEventListener("click", () => photos[top].click());
  }

  /* ---- a question that turns over. The words come from the Questions section. ---- */
  {
    const card = get("flip"), all = [...document.querySelectorAll(".qa details")]; let i = one(all.length);
    const ask = () => { card.querySelector("b").textContent = all[i].querySelector("summary").textContent.trim(); };
    ask();
    card.addEventListener("click", () => {
      if (card.classList.toggle("on")) { const a = all[i].querySelector("p").textContent; card.querySelector(".tell span").textContent = a; get("flip-say").textContent = a; }
      else { i = (i + 1) % all.length; ask(); get("flip-say").textContent = card.querySelector("b").textContent; }
    });
  }
}
