/* ADOPT: three short steps (rock, clothes, name), then the papers.
   Prices are read from the page, so change them in index.html and everything follows. */
const Shop = (() => {
  const form = document.getElementById("papers"), model = document.querySelector(".model"), plate = document.getElementById("plate");
  const nameBox = document.getElementById("name"), nameError = document.getElementById("name-error"), submit = document.getElementById("submit"), total = document.getElementById("total");
  const paper = document.getElementById("certificate");
  const money = (n) => "$" + n.toFixed(2);

  const kinds = Object.fromEntries([...document.querySelectorAll(".kind")].map((el) => [el.dataset.rock, {
    price: Number(el.dataset.price), title: el.querySelector("h2").textContent
  }]));
  /* One price per rock, copied to every place that shows it */
  for (const [kind, { price }] of Object.entries(kinds)) {
    document.querySelector(`.kind.${kind} .price`).textContent = money(price);
    document.querySelectorAll(`[data-copy="${kind}-price"]`).forEach((el) => { el.textContent = money(price); });
  }

  const picked = (name) => form.querySelector(`input[name="${name}"]:checked`);
  function choice() {
    const rock = picked("rock").value, hat = picked("hat"), bed = picked("bed");
    const extras = [hat, bed].filter((x) => x.value).map((x) => ({ name: x.dataset.name, price: Number(x.dataset.price) }));
    return { rock, hat: hat.value, bed: bed.value, extras, title: kinds[rock].title, name: nameBox.value.trim().replace(/\s+/g, " "), total: kinds[rock].price + extras.reduce((sum, x) => sum + x.price, 0) };
  }

  /* The dressing table: a live rock you can turn while it tries things on */
  const table = (() => {
    if (!Stage.ok) return { dress(c) { document.getElementById("dress-poster").src = `assets/img/${c.rock}.webp`; }, photo: (c) => `assets/img/${c.rock}.webp` };
    const T = THREE, canvas = document.getElementById("dress-3d"), scene = new T.Scene(), camera = new T.PerspectiveCamera(20, 1, 0.5, 60);
    const { floor } = Stage.sun(scene, { x: -3.5, y: 8, z: 5.5, reach: 3.6, power: 1.8, shade: 0.24 }); scene.environmentIntensity = 0.75;
    const rocks = {}, spot = new T.Group(), cushion = new T.Mesh(Stage.shape(MODELS.wear.cushion), Stage.soft()); scene.add(spot); cushion.castShadow = cushion.receiveShadow = true; cushion.scale.setScalar(1.12); spot.add(cushion);
    const stand = Friends.turntable(model.querySelector(".turn"), { rest: -0.12, sway: 0.13 });
    let now = null, wearing = "", drop = 0, vdrop = 0, lift = 0, puff = 0;
    const place = (h, w) => { const k = Math.max(1, h / w); camera.position.set(0, 3.1, 14.4 * k); camera.lookAt(0, 1.38, 0); };
    const view = Stage.view({
      canvas, scene, camera, fit: (w, h) => place(h, w),
      frame: (dt) => {
        spot.rotation.y = stand.step(dt);
        const up = cushion.visible ? 0.50 : 0; lift = dt ? lift + (up - lift) * Math.min(1, dt * 9) : up;
        vdrop += ((0 - drop) * 210 - vdrop * 15) * dt; drop += vdrop * dt; if (!dt) drop = 0;
        puff = dt ? puff + (1 - puff) * Math.min(1, dt * 9) : 1; cushion.scale.setScalar(1.12 * Math.max(0.01, puff));
        now.root.position.y = lift; if (now.hat) now.hat.children.forEach((m) => { m.userData.y ??= m.position.y; m.position.y = m.userData.y + Math.max(-0.03, drop) * 1.6; });
        now.see(dt, view);
      }
    });
    stand.onmove = () => { view.dirty = true; Stage.wake(); };
    model.querySelector(".turn").addEventListener("click", () => { now.love = 1.6; if (!isStill()) vdrop = 5; });
    return {
      dress(c) {
        const f = rocks[c.rock] ??= Friends.make(c.rock);
        if (f !== now) { if (now) spot.remove(now.root); spot.add(f.root); now = f; wearing = null; }
        if (wearing !== c.hat) { f.wear(c.hat); wearing = c.hat; if (c.hat) { drop = 0.9; vdrop = 0; f.love = 1.4; } }
        if (!!c.bed !== cushion.visible) { cushion.visible = !!c.bed; puff = 0; }
        view.dirty = true; Stage.wake();
      },
      /* A still picture for the adoption papers */
      photo() {
        const c = document.createElement("canvas"), old = { r: spot.rotation.y, d: drop, on: floor.visible }; c.width = 960; c.height = 900;
        spot.rotation.y = -0.1; drop = 0; puff = 1; cushion.scale.setScalar(1.12); lift = cushion.visible ? 0.50 : 0; now.root.position.y = lift; if (now.hat) now.hat.children.forEach((m) => { m.position.y = m.userData.y ?? m.position.y; });
        now.eyes.forEach((e) => { e.x = 0; e.y = -0.15; }); now.see(0, view);
        camera.aspect = 960 / 900; place(900, 960); camera.updateProjectionMatrix(); Stage.snap(scene, camera, c);
        spot.rotation.y = old.r; view.w = 0; view.dirty = true; Stage.wake();
        return c.toDataURL("image/png");
      }
    };
  })();

  let step = 1;
  function update() {
    const c = choice();
    table.dress(c);
    plate.textContent = c.name; plate.parentElement.hidden = !c.name;
    total.textContent = money(c.total);
    submit.textContent = step < 3 ? "Next" : c.name ? `Adopt ${c.name}` : "Adopt a rock";
    document.getElementById("sum").textContent = [c.title, ...c.extras.map((x) => x.name)].join(", ");
  }

  /* One step at a time. Back never loses an answer. */
  const steps = [...form.querySelectorAll(".step")], back = document.getElementById("back"), progress = document.getElementById("progress");
  function go(n, quiet) {
    step = n;
    steps.forEach((el) => { el.hidden = Number(el.dataset.step) !== n; });
    form.querySelectorAll(".progress i").forEach((el, i) => el.classList.toggle("done", i < n));
    progress.textContent = `Step ${n} of 3`; back.hidden = n === 1; update();
    if (!quiet) (n === 3 ? nameBox : steps[n - 1].querySelector("input:checked")).focus({ preventScroll: true });
  }
  back.addEventListener("click", () => go(step - 1));
  form.addEventListener("input", (e) => {
    if (e.target === nameBox) fail("");
    update();
    if (e.target.name === "hat" && Friends) { const b = model.getBoundingClientRect(); Friends.lookAt(b.left + b.width / 2, b.top, 1100); }   // it looks up at its new hat
  });
  const fail = (text) => { nameError.textContent = text; text ? nameBox.setAttribute("aria-invalid", "true") : nameBox.removeAttribute("aria-invalid"); };

  const names = ["Cliff", "Sandy", "Rocco", "Clay", "Opal", "Flint", "Slate", "Gemma", "Sir Sits", "Rosie", "Pebble", "Biscuit", "Mochi", "Clover"];
  let turn = Math.floor(Math.random() * names.length);
  document.getElementById("suggest").addEventListener("click", () => { turn = (turn + 1) % names.length; nameBox.value = names[turn]; fail(""); update(); });

  function pick(kind) { form.querySelector(`#rock-${kind}`).checked = true; update(); }
  /* "Adopt this rock" already answers the first question, so it skips to the second */
  document.getElementById("rock-adopt").addEventListener("click", (e) => { pick(e.currentTarget.dataset.pick); go(2, true); });

  /* The papers */
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    if (step < 3) return go(step + 1);
    const c = choice();
    if (!c.name) { fail("Give your rock a name first."); nameBox.focus(); return; }
    const photo = document.getElementById("cert-photo"); photo.src = table.photo(c); photo.alt = `${c.name}, ${c.extras.length ? "with a " + c.extras.map((x) => x.name).join(" and a ") : "looking its best"}`;
    document.getElementById("cert-name").textContent = c.name;
    const wearing = c.extras.map((x) => (x.name === "pink cushion" ? "sitting on a " : "wearing a ") + x.name).join(", ");
    document.getElementById("cert-text").textContent = `is a ${c.title}${wearing ? ", " + wearing + "," : ""} and now has a home.`;
    document.getElementById("cert-date").textContent = "Adopted on " + new Date().toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });
    document.getElementById("order").value = `Hi RockPal! I'd like to adopt a rock.\nRock: ${c.title}\nExtras: ${c.extras.map((x) => x.name).join(" and ") || "none"}\nName on the papers: ${c.name}\nTotal before delivery: ${money(c.total)}`;
    say(ready);
    paper.showModal();
    paper.scrollTop = 0;
  });
  const status = document.getElementById("order-status"), ready = "This is a demo shop. Nothing was sent or charged.";
  const say = (text) => { status.textContent = text; };
  document.getElementById("order-copy").addEventListener("click", async () => {
    say(await copy(document.getElementById("order")) ? "Copied. This is a demo shop, so nothing was sent or charged." : "Your browser blocked copying. The text is selected, so press Ctrl+C or hold to copy.");
  });
  document.getElementById("cert-close").addEventListener("click", () => paper.close());
  const print = document.getElementById("cert-print");
  print.hidden = self !== top;                          // embedded previews can't print
  print.addEventListener("click", () => { document.body.classList.add("printing"); window.print(); });
  addEventListener("afterprint", () => document.body.classList.remove("printing"));

  go(1, true);
  return { money, kinds, pick };
})();

/* Copies a text box. Returns false when the browser says no. */
async function copy(box) {
  try { await navigator.clipboard.writeText(box.value); return true; }
  catch { box.focus(); box.select(); try { return document.execCommand("copy"); } catch { return false; } }
}
