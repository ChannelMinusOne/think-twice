"use strict";
const $ = id => document.getElementById(id);
const add = (parent, tag, name, text) => { const e = document.createElement(tag); if (name) e.className = name; if (text) e.textContent = text; parent.append(e); return e; };
const NUMBER = /(?<![\d.,])(\$?)38(?!\d|\.\d)/g;

// lines: element, words before it, words up to its end. marks: every "38" and "$38", with the flips so far and which way it's written
let lines = [], marks = [], dones = [], at = { lines: [], marks: [], dones: [] };
function build(text) {
  const box = $("story"); box.textContent = "";
  let words = 0, flips = 0, way = null;
  for (const line of text.split("\n")) {
    if (!line.trim()) continue;
    const p = add(box, "p"); let last = 0;
    for (const m of line.matchAll(NUMBER)) {
      const dollar = m[1] === "$", b = add(p, "b", dollar ? "d" : "", m[0]);
      b.before(line.slice(last, m.index)); last = m.index + m[0].length;
      if (way === null && !dollar) continue;
      if (way !== null && dollar !== way) flips++;
      way = dollar; marks.push([b, flips, way]);
    }
    p.append(line.slice(last));
    const w = line.trim().split(/\s+/), n = w.filter(x => x === "Done.").length;
    lines.push([p, words, words + w.length]); words += w.length;
    if (n) dones.push([p, (dones.length ? dones[dones.length - 1][1] : 0) + n]);
  }
}
const topOf = e => e.getBoundingClientRect().top + scrollY;
function measure() {
  const box = $("story").getBoundingClientRect();
  at.lines = lines.map(([p, a, b]) => { const r = p.getBoundingClientRect(); return [r.top + scrollY, r.bottom + scrollY, a, b]; });
  at.marks = marks.map(([b]) => { const r = b.getBoundingClientRect(); return r.top + scrollY + r.height * (r.left - box.left) / box.width; });   // from left to right within a line
  at.dones = dones.map(([p]) => p.getBoundingClientRect().bottom + scrollY);
  show();
}
function above(list, y, key) {
  let a = 0, b = list.length;
  while (a < b) { const m = (a + b) >> 1; if (key(list[m]) <= y) a = m + 1; else b = m; }
  return a;
}
function show() {
  const y = scrollY + innerHeight * .7, l = at.lines[above(at.lines, y, x => x[0]) - 1], m = above(at.marks, y, x => x), d = above(at.dones, y, x => x);
  $("words").textContent = (l ? Math.round(l[2] + (l[3] - l[2]) * Math.min(1, (y - l[0]) / (l[1] - l[0]))) : 0).toLocaleString("en-US");
  $("flips").textContent = m ? marks[m - 1][1] : 0; $("dones").textContent = d ? dones[d - 1][1] : 0;
  $("sign").classList.toggle("on", !!m && marks[m - 1][2]);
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
