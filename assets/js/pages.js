/* PAGES. Shows one page at a time, opens and closes cards, and runs the shared motion.
   The address decides the page: #rocks, #house, #album, #adopt or #help. So links can be shared and the back button works.
   Without JavaScript, every page is simply visible, one after another. */
const page = document.documentElement;
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const isStill = () => reduced.matches || page.classList.contains("still");
page.classList.add("motion");

const Pages = (() => {
  const views = [...document.querySelectorAll(".view")], menu = document.getElementById("menu"), nav = document.getElementById("nav");
  const wanted = () => views.find((v) => v.id === location.hash.slice(1));
  let now = null;

  function show(next, first) {
    if (next === now) return;
    const swap = () => {
      now = next;
      views.forEach((v) => v.classList.toggle("on", v === next));
      document.querySelectorAll(".top a").forEach((a) => a.getAttribute("href") === "#" + next.id ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
      document.title = next.dataset.title;
      scrollTo({ top: 0, behavior: "instant" });
    };
    document.querySelectorAll("dialog[open]").forEach((d) => d.close());
    fold(false);
    if (first || isStill() || !document.startViewTransition) swap(); else document.startViewTransition(swap);
    if (!first) setTimeout(() => next.querySelector("h1").focus({ preventScroll: true }), 60);   // screen readers hear the new page
  }

  /* the menu on phones */
  const fold = (open) => { menu.setAttribute("aria-expanded", open); nav.classList.toggle("open", open); };
  menu.addEventListener("click", () => fold(menu.getAttribute("aria-expanded") !== "true"));
  addEventListener("keydown", (e) => { if (e.key === "Escape" && nav.classList.contains("open")) { fold(false); menu.focus(); } });
  addEventListener("pointerdown", (e) => { if (nav.classList.contains("open") && !e.target.closest(".top")) fold(false); });

  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  addEventListener("hashchange", () => show(wanted() || (location.hash ? now : views[0])));
  document.addEventListener("click", (e) => {
    const link = e.target.closest('a[href^="#"]'); if (!link) return;
    if (link.getAttribute("href") === "#main") { e.preventDefault(); now.querySelector("h1").focus(); return; }
    if (link.getAttribute("href") === "#" + now.id) { e.preventDefault(); fold(false); document.querySelectorAll("dialog[open]").forEach((d) => d.close()); toTop(); }   // already here
  });
  show(wanted() || views[0], true);
  return { get now() { return now; } };
})();

/* BACK TO TOP. A big labelled button that follows you once you scroll, and one at the end of every page. */
function toTop() { scrollTo({ top: 0, behavior: isStill() ? "instant" : "smooth" }); }
{
  const up = document.querySelector(".up"), end = document.querySelector(".totop");
  const meets = (a, b) => a.width && b.width && a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
  const update = () => {
    const long = page.scrollHeight > innerHeight + 80, foot = end.getBoundingClientRect();
    end.hidden = !long;
    let show = long && scrollY > 120 && !(foot.height && foot.top < innerHeight - 10);      // the one in the footer takes over
    if (show) {                                                                       // never sit on top of the form's buttons
      const w = innerWidth <= 640 ? 150 : 200, box = { left: innerWidth - w, right: innerWidth, top: innerHeight - 90, bottom: innerHeight, width: w };
      show = ![...document.querySelectorAll("[data-keep-clear]")].some((el) => meets(el.getBoundingClientRect(), box));
    }
    up.hidden = !show;
  };
  for (const b of [up, end]) b.addEventListener("click", () => { toTop(); document.querySelector(".top .logo").focus({ preventScroll: true }); });
  addEventListener("scroll", update, { passive: true });
  addEventListener("resize", update);
  new ResizeObserver(update).observe(document.body);
  update();
}

/* CARDS. Close with the X, Escape, or a click outside. */
document.querySelectorAll("dialog").forEach((d) => {
  d.querySelector(".close")?.addEventListener("click", () => d.close());
  d.addEventListener("click", (e) => { if (e.target === d) d.close(); });
});
document.querySelectorAll("[data-card]").forEach((b) => b.addEventListener("click", () => { const d = document.getElementById(b.dataset.card); d.showModal(); d.querySelector("h2")?.focus(); }));

/* The album: a photo opens in its own card */
{
  const card = document.getElementById("photo-card"), img = document.getElementById("photo-img"), text = document.getElementById("photo-text"), photos = [...document.querySelectorAll(".photos button")];
  let i = 0;
  const show = (n) => { i = (n + photos.length) % photos.length; const p = photos[i].querySelector("img"); img.src = p.getAttribute("src"); img.alt = p.alt; img.width = p.getAttribute("width"); img.height = p.getAttribute("height"); text.textContent = photos[i].querySelector("span").textContent; };
  photos.forEach((b, n) => b.addEventListener("click", () => { show(n); card.showModal(); document.getElementById("photo-next").focus(); }));
  document.getElementById("photo-back").addEventListener("click", () => show(i - 1));
  document.getElementById("photo-next").addEventListener("click", () => show(i + 1));
  card.addEventListener("keydown", (e) => { const way = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (way) { e.preventDefault(); show(i + way); } });
}

/* MOTION. Words arrive once, one group fades in, loops rest when nobody can see them. */
function arrive(el, longest = 1200) {
  const parts = el.textContent.split(/(\s+)/), count = parts.filter((part) => part.trim()).length;
  el.style.setProperty("--step", Math.min(60, longest / count) + "ms");
  let i = 0;
  el.replaceChildren(...parts.map((part) => {
    if (!part.trim()) return document.createTextNode(part);
    const word = Object.assign(document.createElement("span"), { className: "word-in", textContent: part });
    word.style.setProperty("--i", i++);
    return word;
  }));
}
document.querySelectorAll("[data-words]").forEach((el) => arrive(el));

const reveal = new IntersectionObserver((entries) => {
  for (const { isIntersecting, target } of entries) if (isIntersecting) { target.classList.add("seen"); reveal.unobserve(target); }
});
document.querySelectorAll("[data-reveal]").forEach((el) => reveal.observe(el));

const rest = new IntersectionObserver((entries) => {
  for (const { isIntersecting, target } of entries) target.classList.toggle("away", !isIntersecting);
});
document.querySelectorAll("[data-loop]").forEach((el) => rest.observe(el));

const motionButton = document.getElementById("motion");
motionButton.hidden = reduced.matches;
motionButton.addEventListener("click", () => {
  const still = page.classList.toggle("still");
  motionButton.textContent = still ? "Play animations" : "Pause animations";
  dispatchEvent(new Event("stillchange"));
});
reduced.addEventListener("change", () => { motionButton.hidden = reduced.matches; dispatchEvent(new Event("stillchange")); });
