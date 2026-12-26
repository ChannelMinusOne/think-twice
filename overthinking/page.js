"use strict";
const $ = id => document.getElementById(id);
const add = (parent, tag, name, text) => { const e = document.createElement(tag); if (name) e.className = name; if (text) e.textContent = text; parent.append(e); return e; };
const NUMBER = /(?<![\d.,])(\$?)38(?!\d|\.\d)/g;

// every line of the thoughts: where it stands on the page, how many words, flips and Dones there are up to its end, and which way it was last written
let lines = [], at = [];
function build(text) {
  const box = $("story"); box.textContent = "";
  let words = 0, flips = 0, dones = 0, way = null;
  for (const line of text.split("\n")) {
    if (!line.trim()) continue;
    const p = add(box, "p"); let last = 0;
    for (const m of line.matchAll(NUMBER)) {
      p.append(line.slice(last, m.index)); add(p, "b", m[1] ? "d" : "", m[0]); last = m.index + m[0].length;
      const dollar = m[1] === "$";
      if (way === null ? dollar : dollar !== way) { if (way !== null) flips++; way = dollar; }
    }
    p.append(line.slice(last));
    const w = line.trim().split(/\s+/); words += w.length; dones += w.filter(x => x === "Done.").length;
    lines.push([p, words, flips, dones, way]);
  }
}
const topOf = e => e.getBoundingClientRect().top + scrollY;
function measure() { at = lines.map(x => topOf(x[0])); show(); }
function show() {
  const y = scrollY + innerHeight * .75; let a = 0, b = at.length;
  while (a < b) { const m = (a + b) >> 1; if (at[m] <= y) a = m + 1; else b = m; }
  const [, words, flips, dones, way] = a ? lines[a - 1] : [0, 0, 0, 0, null];
  $("words").textContent = words.toLocaleString("en-US"); $("flips").textContent = flips; $("dones").textContent = dones;
  $("sign").classList.toggle("on", !!way);
}

let rolling = 0;
function halt() { cancelAnimationFrame(rolling); rolling = 0; $("roll").textContent = "Scroll for me"; }
function roll() {
  if (rolling) return halt();
  const from = Math.max(scrollY, topOf($("story")) - innerHeight * .3), to = topOf($("fix")) - innerHeight * .4, begin = performance.now(), length = 45000, k = 4.6;
  if (to - from < 200) return scrollTo(0, 0);
  $("roll").textContent = "Stop";
  let last = 0;
  const frame = now => {
    const t = Math.min(1, (now - begin) / length), f = (Math.exp(k * t) - 1) / (Math.exp(k) - 1);   // reading speed at first, then faster and faster
    const y = from + (to - from) * f, far = Math.abs(y - scrollY) > innerHeight * .5;
    if (t === 1 || !far || now - last > 90) { scrollTo(0, y); last = now; }
    if (t < 1) rolling = requestAnimationFrame(frame); else halt();
  };
  rolling = requestAnimationFrame(frame);
}
$("roll").addEventListener("click", roll);
for (const kind of ["wheel", "touchstart", "keydown"]) addEventListener(kind, () => { if (rolling) halt(); }, { passive: true });
let wait = 0;
addEventListener("scroll", () => { if (!wait) wait = requestAnimationFrame(() => { wait = 0; show(); }); }, { passive: true });
addEventListener("resize", measure);

fetch("table.json").then(r => r.json()).then(rows => {
  for (const r of rows) { const tr = add($("table"), "tr", r.length === 1 ? "who" : ""); r.forEach(x => add(tr, "td", "", String(x))); if (r.length === 1) tr.firstChild.colSpan = 3; }
}).then(() => fetch("umbrella.txt")).then(r => r.text()).then(text => { build(text); measure(); })
  .catch(() => { $("story").textContent = "The words didn't load. They're in the repository: overthinking/umbrella.txt"; });
