/* MOTIONS that every section shares: words arrive, soft reveal, resting loops, pause button.
   Without JavaScript, everything is simply visible. */
page.classList.add("motion");       // page and isStill() come from stage.js

/* Splits plain text into words that arrive one by one. The text itself never changes. */
function arrive(el, longest = 1200) {
  const parts = el.textContent.split(/(\s+)/);
  const count = parts.filter((part) => part.trim()).length;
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
  for (const { isIntersecting, target } of entries) {
    if (isIntersecting) { target.classList.add("seen"); reveal.unobserve(target); }
  }
}, { rootMargin: "0px 0px -8% 0px" });
document.querySelectorAll("[data-reveal]").forEach((el) => reveal.observe(el));

/* Loops rest when they are off screen */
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

/* BACK TO TOP. It appears as soon as you leave the first screen, and steps aside when it would cover the form's button.
   On phones it shares one bar with the main button. Inside the adoption form, the bar's button finishes the form. */
{
  const dock = document.querySelector(".dock"), up = dock.querySelector(".up"), go = dock.querySelector(".go");
  const form = document.getElementById("papers"), send = document.getElementById("submit");
  let adopting = false;
  const update = () => {
    const phone = innerWidth <= 640, past = scrollY > innerHeight * (phone ? 0.75 : 0.4), box = document.getElementById("adopt").getBoundingClientRect(), b = send.getBoundingClientRect();
    adopting = box.top < innerHeight * 0.55 && box.bottom > innerHeight * 0.4;
    const covers = !phone && [...document.querySelectorAll("[data-keep-clear]")].some((el) => { const r = el.getBoundingClientRect(); return r.right > innerWidth - 206 && r.bottom > innerHeight - 88 && r.top < innerHeight - 16; });
    up.hidden = !past || covers;
    go.hidden = !past || (b.top < innerHeight - 70 && b.bottom > 70);   // the form's own button is on screen
    go.textContent = adopting ? send.textContent : "Adopt a rock";
    dock.classList.toggle("on", past);
  };
  go.addEventListener("click", (event) => { if (adopting) { event.preventDefault(); form.requestSubmit(); } });
  form.addEventListener("input", () => setTimeout(update));
  form.addEventListener("click", () => setTimeout(update));
  addEventListener("scroll", update, { passive: true });
  addEventListener("resize", update);
  update();
  up.addEventListener("click", (event) => {
    event.preventDefault();
    scrollTo({ top: 0, behavior: isStill() ? "auto" : "smooth" });
    document.querySelector(".top .logo").focus({ preventScroll: true });
  });
}

/* THE MENU. A button on phones and tablets. Everywhere, the link of the section you are in is marked. */
{
  const menu = document.getElementById("menu"), nav = document.getElementById("nav"), links = [...nav.querySelectorAll("a")];
  const fold = (open) => { menu.setAttribute("aria-expanded", open); nav.classList.toggle("open", open); };
  menu.addEventListener("click", () => fold(menu.getAttribute("aria-expanded") !== "true"));
  nav.addEventListener("click", () => fold(false));
  addEventListener("keydown", (e) => { if (e.key === "Escape" && nav.classList.contains("open")) { fold(false); menu.focus(); } });
  addEventListener("pointerdown", (e) => { if (nav.classList.contains("open") && !e.target.closest(".top")) fold(false); });
  const here = () => links.forEach((a) => {
    const b = document.querySelector(a.getAttribute("href")).getBoundingClientRect(), line = innerHeight * 0.4;
    b.top < line && b.bottom > line ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current");
  });
  addEventListener("scroll", here, { passive: true }); addEventListener("resize", here); here();
}
