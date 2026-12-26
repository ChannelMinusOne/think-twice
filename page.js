"use strict";
// Eight questions, four of them traps. At the end we look which number of laps answered most like you.
const box = document.getElementById("game");
const make = (tag, props, ...inside) => { const e = Object.assign(document.createElement(tag), props); e.append(...inside); return e; };
const TRAPS = [["price", 2], ["work", 1], ["doubling", 1]], PLAIN = [["work", 2], ["price", 1], ["doubling", 1]];

// The last number in the answer, the same rule as in score.py.
function number(text) {
  const found = text.match(/\d[\d,]*(?:\.\d+)?/g);
  return found ? parseFloat(found[found.length - 1].replaceAll(",", "")) : null;
}
const verdict = (q, text) => { const n = number(text); return n === q.right ? "right" : n === q.tempting ? "tempted" : "other"; };

const all = QUESTIONS.map(([kind, trap, story, text, right, tempting, answers]) => {
  const q = { kind, trap: !!trap, story, text, right, tempting, answers };
  q.laps = answers.map(a => verdict(q, a));
  return q;
});
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

function pick() {
  const stories = new Set(), chosen = [];
  const take = (trap, kind, count) => {
    // questions on which the laps disagree tell the most
    const pool = shuffle(all.filter(q => q.trap === trap && q.kind === kind && new Set(q.laps).size > 1));
    for (const q of pool) { if (!count) break; if (stories.has(q.story)) continue; stories.add(q.story); chosen.push(q); count--; }
  };
  TRAPS.forEach(([k, n]) => take(true, k, n)); PLAIN.forEach(([k, n]) => take(false, k, n));
  const first = chosen.shift();           // the bat and the ball come first
  return [first, ...shuffle(chosen)];
}

let game, mine, at, began;
function start() { game = pick(); mine = []; at = 0; began = Date.now(); ask(); }

function ask() {
  const q = game[at];
  const steps = make("div", { className: "steps" }, ...game.map((_, i) => make("i", { className: i < at ? "done" : i === at ? "now" : "" })));
  steps.setAttribute("aria-hidden", "true");
  const input = make("input", { type: "text", inputMode: "decimal", autocomplete: "off", id: "answer" });
  input.setAttribute("aria-label", `Question ${at + 1} of ${game.length}: your answer, a number`);
  const form = make("form", {}, input, make("button", { type: "submit" }, "Answer"));
  form.addEventListener("submit", e => {
    e.preventDefault();
    if (number(input.value) === null) { input.focus(); return; }
    mine.push(input.value.trim()); at++;
    if (at < game.length) ask(); else finish();
  });
  box.replaceChildren(steps, make("p", { className: "question" }, q.text), form);
  input.focus({ preventScroll: at === 0 });
}

function finish() {
  const seconds = Math.round((Date.now() - began) / 1000), v = game.map((q, i) => verdict(q, mine[i]));
  const count = (trap, what) => game.filter((q, i) => q.trap === trap && v[i] === what).length;
  const traps = game.filter(q => q.trap).length, fell = count(true, "tempted"), saw = count(false, "tempted"), good = v.filter(x => x === "right").length;
  // how often did each number of laps end up where you did?
  const alike = [0, 1, 2, 3].map(l => game.filter((q, i) => q.laps[l] === v[i]).length);
  const most = Math.max(...alike), laps = good === game.length ? 4 : alike.indexOf(most) + 1, none = most <= 2 && good < game.length;
  const title = none ? "You left the track." : `You run ${laps} lap${laps > 1 ? "s" : ""}.`;
  const caught = `You fell for ${fell} of the ${traps} traps and saw ${saw || "none"} that ${saw === 1 ? "wasn't" : "weren't"} there.`;
  const lines = [make("h2", { tabIndex: -1 }, title), make("p", {}, caught + ` ${good} of ${game.length} right, in ${seconds} seconds.`)];
  lines.push(make("p", { className: "soft small" }, none ? "None of the four settings answers like that." : good === game.length ? "Not one wrong. That is as many laps as there are." : `With ${laps} lap${laps > 1 ? "s" : ""} the model ends up where you did on ${alike[laps - 1]} of the ${game.length} questions. No other number of laps does better.`));
  const url = "https://channelminusone.github.io/think-twice/";
  const says = none ? `I left the track. Fell for ${fell} of ${traps} trick questions.` : `I run ${laps} lap${laps > 1 ? "s" : ""}. Fell for ${fell} of ${traps} trick questions, saw ${saw || "no"} trick${saw === 1 ? "" : "s"} that ${saw === 1 ? "wasn't" : "weren't"} there.`;
  const post = make("a", { className: "button", target: "_blank", rel: "noopener", href: `https://x.com/intent/post?text=${encodeURIComponent(says)}&url=${encodeURIComponent(url)}` }, "Post it");
  const again = make("button", { className: "quiet", type: "button" }, "Eight new ones"); again.addEventListener("click", start);
  const head = make("tr", {}, make("th", {}, ""), make("th", { className: "you" }, "you"), ...[1, 2, 3, 4].map(l => make("th", {}, `${l}`, make("span", { className: l > 1 ? "unit" : "" }, l > 1 ? " laps" : " lap"))));
  const rows = game.map((q, i) => make("tr", {}, make("td", {}, q.trap ? "trap" : "plain", make("div", { className: "soft small" }, q.text.split(/(?<=[.?]) /).slice(q.kind === "doubling" ? 1 : 0).join(" ").slice(0, 400))),
    make("td", { className: `you ${v[i]}` }, mine[i].slice(0, 9)), ...q.answers.map((a, l) => make("td", { className: q.laps[l] }, a.slice(0, 9)))));
  const table = make("div", { className: "scroll" }, make("table", {}, make("thead", {}, head), make("tbody", {}, ...rows)));
  const key = make("p", { className: "small" }, make("span", { className: "right" }, "right"), " · ", make("span", { className: "tempted" }, "fell for it, or saw a trap that isn't there"), " · ", make("span", { className: "other" }, "something else"));
  box.replaceChildren(...lines, make("div", { className: "buttons" }, post, again), key, table);
  box.querySelector("h2").focus({ preventScroll: true }); box.scrollIntoView({ block: "start", behavior: "smooth" });
}
document.getElementById("start").addEventListener("click", start);
