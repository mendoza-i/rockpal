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

/* Corner buttons: back to top and the main action appear after the first screen.
   On phones they share one bar. Inside the adoption form, the bar's button finishes the form. */
{
  const dock = document.querySelector(".dock"), up = dock.querySelector(".up"), go = dock.querySelector(".go");
  const form = document.getElementById("papers"), send = document.getElementById("submit");
  let adopting = false;
  const update = () => {
    const past = scrollY > innerHeight * 0.8, box = document.getElementById("adopt").getBoundingClientRect(), b = send.getBoundingClientRect();
    adopting = box.top < innerHeight * 0.55 && box.bottom > innerHeight * 0.4;
    up.hidden = !past;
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
