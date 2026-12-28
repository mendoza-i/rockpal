/* CHAT HELPER. An automatic helper, not AI: it offers set questions, matches words and reads its answers from the page.
   To reuse it on another site, change CHAT and nothing else. */
const CHAT = {
  greeting: "Hi there! Want to bring a rock home? I can write your order with you in three taps. I’m an automatic helper, and nothing you type is sent or saved.",
  action: "Adopt a rock",
  steps: [
    { key: "rock", ask: "Which rock?", options: () => [...Object.values(Shop.kinds).map((k) => `${k.title}, ${Shop.money(k.price)}`), "Not sure yet"] },
    { key: "extras", ask: "Anything to go with it?", options: () => ["Something for its head", "A pink cushion", "Both", "Just the rock"] },
    { key: "when", ask: "When do you need it?", options: () => ["It’s for a birthday", "As soon as you can", "No rush"] }
  ],
  message: (a) => `Hi RockPal! I'd like to adopt a rock.\nRock: ${a.rock}\nExtras: ${a.extras}\nWhen: ${a.when}\nIs it available?`,
  next: "It’s yours once the shop confirms. This is a demo, so copy the message and nothing is sent.",
  channel: "",   // the shop's real chat link, such as an m.me address. Empty means: offer "Copy message".
  topics: [      // button (or none), words people type, and where the answer is on the page
    { button: "What’s in the box?", words: ["box", "include", "included", "comes with", "kasama", "laman", "package"], from: "#box .list li" },
    { button: "Prices", words: ["price", "how much", "cost", "magkano", "presyo", "hm", "cheap", "mura"], answer: () => Object.values(Shop.kinds).map((k) => `${k.title}: ${Shop.money(k.price)}`).join("\n") + "\nHats, bows and the cushion are extra. You’ll see the total as you choose." },
    { button: "Delivery", words: ["deliver", "delivery", "ship", "shipping", "arrive", "how long", "kailan", "dating", "padala", "deliber"], from: "#q-delivery p" },
    { button: "Returns", words: ["refund", "return", "exchange", "damaged", "broken", "cracked", "sira", "balik", "ibalik", "palit"], from: "#q-refunds p" },
    { button: "", words: ["real", "fake", "made of", "totoo", "granite", "amethyst", "pebble"], from: "#q-real p" },
    { button: "", words: ["care", "feed", "food", "eat", "alaga", "kain", "pakain", "clean", "wash", "walk"], from: "#q-care p" },
    { button: "", words: ["trick", "do anything", "what does it do", "ano ginagawa"], from: "#q-tricks p" },
    { button: "", words: ["size", "big", "small", "large", "laki", "maliit", "cm", "heavy"], answer: () => [...document.querySelectorAll(".kind")].map((k) => `${k.querySelector("h3").textContent}: ${k.querySelector(".size").textContent.toLowerCase()}`).join("\n") }
  ],
  // Checked first. These are safety questions, whatever else is in the sentence.
  safety: ["swallow", "choke", "choking", "allerg", "baby", "toddler", "infant", "kid", "child", "safe", "bata", "anak", "sanggol", "nalunok", "lunok", "dog ate", "cat ate"],
  emergency: ["swallowed", "choking", "nalunok", "ate it", "ate the", "ate one"],
  safetyFrom: "#q-kids p"
};

{
  const box = document.getElementById("chat"), open = document.getElementById("chat-open"), log = document.getElementById("chat-log"), choices = document.getElementById("chat-choices"), form = document.getElementById("chat-form"), text = document.getElementById("chat-text");
  open.hidden = false;
  let answers = {}, started = false, turn = 0;

  const read = (selector) => [...document.querySelectorAll(selector)].map((el) => el.textContent.trim().replace(/\s+/g, " ")).join("\n");
  const plain = (s) => s.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/[’']/g, "'");
  /* Whole words only, so "hm" is not found inside another word. Longer words may have an ending: "deliver" finds "delivered". */
  const has = (said, words) => words.some((w) => new RegExp(`(^|[^a-z])${w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}${w.length > 3 ? "" : "([^a-z]|$)"}`).test(said));

  function bubble(words, mine) {
    const el = document.createElement("p"); el.textContent = words; if (mine) el.className = "me";
    log.append(el); log.scrollTop = log.scrollHeight;
    if (!mine && !isStill() && !words.includes("\n")) arrive(el, 700);
    return el;
  }
  function offer(list) {
    choices.replaceChildren(...list.map(({ label, main, run }) => {
      const b = document.createElement("button"); b.type = "button"; b.textContent = label; if (main) b.className = "main";
      b.addEventListener("click", run); return b;
    }));
    log.scrollTop = log.scrollHeight;
  }
  /* A short pause with the sketched rock, then the whole answer at once */
  function reply(words, then) {
    const mine = ++turn; choices.replaceChildren();
    const finish = () => { if (mine !== turn) return; bubble(words); then?.(); };
    if (isStill()) return finish();
    const wait = document.createElement("div"); wait.className = "wait"; wait.setAttribute("aria-hidden", "true");
    wait.innerHTML = '<svg class="sketch" viewBox="0 0 48 42"><use href="#mark"/></svg>';
    log.append(wait); log.scrollTop = log.scrollHeight;
    setTimeout(() => { wait.remove(); finish(); }, 420);
  }

  const home = () => offer([{ label: CHAT.action, main: true, run: () => { bubble(CHAT.action, true); answers = {}; ask(0); } }, ...CHAT.topics.filter((t) => t.button).map((t) => ({ label: t.button, run: () => { bubble(t.button, true); reply(tell(t), home); } }))]);
  const tell = (t) => t.answer ? t.answer() : read(t.from);

  function ask(i) {
    const step = CHAT.steps[i];
    reply(step.ask, () => {
      offer([...step.options().map((o) => ({ label: o, run: () => { bubble(o, true); answers[step.key] = o; i + 1 < CHAT.steps.length ? ask(i + 1) : done(); } })),
        { label: i ? "Go back" : "Never mind", run: () => { bubble(i ? "Go back" : "Never mind", true); i ? ask(i - 1) : reply("No problem. What else would you like to know?", home); } }]);
      choices.querySelector("button")?.focus({ preventScroll: true });
    });
  }
  function done() {
    reply("Here’s your message. " + CHAT.next, () => {
      const note = document.createElement("textarea"); note.readOnly = true; note.rows = 6; note.value = CHAT.message(answers); note.setAttribute("aria-label", "Your message");
      log.append(note); log.scrollTop = log.scrollHeight;
      const buttons = [
        CHAT.channel ? { label: "Open chat", main: true, run: async () => { await copy(note); location.href = CHAT.channel; } }
                     : { label: "Copy message", main: true, run: async () => { const ok = await copy(note); reply(ok ? "Copied. Nothing was sent." : "Your browser blocked copying. The text is selected, so you can copy it by hand.", () => offer(buttons)); } },
        { label: "Go back", run: () => { bubble("Go back", true); ask(CHAT.steps.length - 1); } },
        { label: "Start again", run: () => { bubble("Start again", true); answers = {}; ask(0); } },
        { label: "Other questions", run: () => { bubble("Other questions", true); reply("Sure. What would you like to know?", home); } }
      ];
      offer(buttons);
    });
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const typed = text.value.trim(); if (!typed) return;
    text.value = ""; bubble(typed, true);
    const said = plain(typed);
    if (has(said, CHAT.emergency)) return reply("If someone has swallowed a part or is choking, call your local emergency number now. Don’t wait for a chat reply.", home);
    if (has(said, CHAT.safety)) return reply(read(CHAT.safetyFrom) + " For anything about health or allergies, please ask a person at the shop.", home);
    const topic = CHAT.topics.find((t) => has(said, t.words));
    if (topic) return reply(tell(topic), home);
    if (has(said, ["adopt", "order", "buy", "bili", "pabili", "want", "gusto", "get one", "available", "pwede"])) { answers = {}; return ask(0); }
    if (has(said, ["hi", "hello", "hey", "kumusta", "musta", "good morning", "good evening"])) return reply("Hi! Pick a question below, or start with a rock.", home);
    reply("I don’t know that one. I can answer the questions below or write an order with you.", home);
  });

  const phone = matchMedia("(max-width: 640px)");
  function toggle(show) {
    box.hidden = !show; open.setAttribute("aria-expanded", show);
    if (!show) { open.focus(); return; }
    if (!started) { started = true; bubble(CHAT.greeting); home(); }
    (phone.matches ? document.getElementById("chat-close") : text).focus({ preventScroll: true });
  }
  open.addEventListener("click", () => toggle(box.hidden));
  document.getElementById("chat-close").addEventListener("click", () => toggle(false));
  addEventListener("keydown", (e) => { if (e.key === "Escape" && !box.hidden) toggle(false); });
}
