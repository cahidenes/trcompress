"use strict";
const D = JSON.parse(document.getElementById("data").textContent);
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const fmt = (x, d = 2) => x.toFixed(d), root = document.documentElement, tip = $("#tip");

/* ---------- deck: navigation, overview, animation ---------- */
const frames = $$(".frame"), main = frames.filter(f => !("detail" in f.dataset)), cells = $$(".cell"), MAP = $("#f-map");
let cur = null, zoom = null; // the open slide, and the open box when that slide is the map
const over = () => document.body.classList.contains("over"), editing = () => document.body.classList.contains("edit");
const calm = matchMedia("(prefers-reduced-motion: reduce)");
function fit() {
  root.style.setProperty("--fit", Math.min(innerWidth / 1600, innerHeight / 900));
  if (over()) root.style.setProperty("--thumb", frames[0].clientWidth / 1600);
}
// Run a DOM change inside a view transition: "next" / "prev" slide sideways, "zoom" grows or shrinks the slide.
let moves = 0;
function animate(kind, change) {
  if (!kind || !document.startViewTransition || calm.matches || document.hidden) return change();
  const n = ++moves;
  root.dataset.move = kind;
  const t = document.startViewTransition(change);
  t.ready.catch(() => {});
  t.finished.finally(() => { if (n === moves) delete root.dataset.move; });
}
function apply() {
  const big = over();
  $$(".frame").forEach(x => x.classList.toggle("on", x.classList.contains("clone") ? big && zoom?.id === x.dataset.cell : x === cur && !(big && zoom)));
  cells.forEach(c => { const on = c === zoom; c.classList.toggle("zoomed", on); c.querySelector(".page").inert = !on; c.tabIndex = zoom ? -1 : 0; });
  const w = $("#world");
  w.classList.toggle("in", !!zoom);
  if (zoom) for (const a of "xy") w.style.setProperty("--z" + a, zoom.style.getPropertyValue("--" + a)); // kept while zooming out
  $("#unzoom").classList.toggle("shown", !!zoom);
  const i = main.indexOf(cur);
  $("#count").textContent = i < 0 || zoom ? "" : `${i + 1} / ${main.length}`;
  document.body.classList.toggle("ondark", !!cur.querySelector(".slide.dark") && !big);
  if (cur.id === "f-video" && !big) startVideo(false); else stopVideo();
  showSite(cur.id === "f-next" && !big);
  playDream(cur.id === "f-thanks" && !big);
  if (cur.id === "f-thanks") miniRefs();
  playStreams(zoom?.id === "d-codec" && !big);
  squeeze(cur);
  try { history.replaceState(null, "", "#" + (zoom?.id || cur.id || "s" + (i + 1))); } catch {}
}
// The References button is the page itself in small, with a line drawn in place of every text.
function miniRefs() {
  const m = $("#refmini"), c = [...$("#f-refs .slide").children].map(x => x.cloneNode(true));
  m.replaceChildren(...c); m.inert = true;
  $("#reftitle").textContent = $("#f-refs h2").textContent; // stands above the box and moves to its place on the page
  m.querySelector("h2").style.visibility = "hidden";
  m.querySelectorAll("a,button").forEach(a => { const s = el("span", a.className, a.textContent); s.classList.toggle("link", a.tagName === "A"); a.replaceWith(s); });
  m.querySelectorAll("[contenteditable]").forEach(x => x.removeAttribute("contenteditable"));
  const texts = document.createTreeWalker(m, NodeFilter.SHOW_TEXT), all = [];
  while (texts.nextNode()) if (texts.currentNode.data.trim()) all.push(texts.currentNode);
  all.forEach(t => t.replaceWith(el("span", "ln", t.data.trim())));
}
function show(f, cell = null, kind) {
  const from = cur;
  if (f !== from || cell !== zoom) document.activeElement?.blur?.();
  cur = f; zoom = cell; // at once, so that fast key presses add up; the page follows in apply()
  if (kind === undefined && from && /^f-(thanks|refs) f-(thanks|refs)$/.test(from.id + " " + f.id) && from !== f) kind = "refs"; // the button grows into the page
  if (kind === undefined) kind = !from || from === f ? null : frames.indexOf(f) >= frames.indexOf(from) ? "next" : "prev";
  tip.style.display = "none";
  animate(kind, apply);
}
const open = id => { const x = document.getElementById(id); if (x.classList.contains("cell")) show(MAP, x); else show(x); };
const step = d => {
  if (zoom) return show(MAP);
  if (!main.includes(cur)) return show($("#f-thanks"));
  const f = main[Math.max(0, Math.min(main.length - 1, main.indexOf(cur) + d))];
  if (f !== cur) show(f);
};
function overview(on) {
  animate("zoom", () => {
    document.body.classList.toggle("over", on);
    document.body.classList.add("still"); // the map must not run its own zoom at the same time
    $$(".clone").forEach(c => c.remove());
    if (on) for (const c of cells) { // every box of the map gets its own thumbnail
      const f = el("section", "frame clone"), s = el("div", "slide");
      s.append(...[...c.querySelector(".page").children].map(x => x.cloneNode(true)));
      s.querySelectorAll("[id]").forEach(x => x.removeAttribute("id"));
      f.dataset.cell = c.id; f.append(s); $("#deck").append(f);
    }
    $$(".frame").forEach(f => { if (on) f.tabIndex = 0; else f.removeAttribute("tabindex"); });
    $$(".slide").forEach(s => { s.inert = on; });
    fit(); apply();
    if (on) { const f = $(".frame.on"); f.scrollIntoView({ block: "center" }); f.focus({ preventScroll: true }); } else document.body.scrollTop = 0;
    requestAnimationFrame(() => requestAnimationFrame(() => document.body.classList.remove("still")));
  });
}
function choose(f) { // a thumbnail
  if (f.classList.contains("clone")) { cur = MAP; zoom = document.getElementById(f.dataset.cell); } else { cur = f; zoom = null; }
}
addEventListener("resize", fit);
$("#deck").addEventListener("click", e => { const f = over() && e.target.closest(".frame"); if (f) { choose(f); $$(".frame").forEach(x => x.classList.toggle("on", x === f)); overview(false); e.stopPropagation(); } });
document.addEventListener("click", e => {
  if (over()) return;
  const b = e.target.closest("[data-go]"), c = e.target.closest(".cell");
  if (b && !(editing() && e.target.closest("[contenteditable]"))) open(b.dataset.go);
  else if (c && !zoom) show(MAP, c);
});
$("#prev").onclick = () => step(-1);
$("#next").onclick = () => step(1);
$("#grid").onclick = () => overview(true);
$("#full").onclick = () => document.fullscreenElement ? document.exitFullscreen() : root.requestFullscreen();
addEventListener("keydown", e => {
  const t = e.target;
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s" && editing()) { e.preventDefault(); save(); return; }
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (t.matches?.("textarea,[contenteditable]")) {
    if (e.key === "Escape" || (e.key === "Enter" && t.tagName === "TEXTAREA")) { e.preventDefault(); t.blur(); }
    return;
  }
  if (t.matches?.("input[type=range]") && /^Arrow|^Page/.test(e.key)) return; // keyboard users can move sliders
  const k = e.key;
  if (over()) {
    const all = $$(".frame"), i = all.findIndex(f => f.classList.contains("on")), d = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: 4, ArrowUp: -4 }[k];
    if (d) { e.preventDefault(); const f = all[Math.max(0, Math.min(all.length - 1, i + d))]; choose(f); all.forEach(x => x.classList.toggle("on", x === f)); f.focus(); }
    else if (k === "Enter" || k === " ") { e.preventDefault(); overview(false); }
    else if (k === "Escape") overview(false);
    return;
  }
  if (t.matches?.(".cell") && (k === "Enter" || k === " ")) { e.preventDefault(); show(MAP, t); return; }
  if (k === " " && t.matches?.("button,input,a")) return;
  if (k === "ArrowRight" || k === "PageDown" || k === " ") { e.preventDefault(); step(1); }
  else if (k === "ArrowLeft" || k === "PageUp") { e.preventDefault(); step(-1); }
  else if (k === "ArrowUp") { e.preventDefault(); overview(true); }
  else if (k === "Escape" && (zoom || !main.includes(cur))) step(-1);
  else if (k === "Home") show(main[0]);
  else if (k === "End") show(main[main.length - 1]);
  else if (k === "f") $("#full").click();
});
// After a mouse drag or a click, give the arrow keys back to the slides.
$$("input").forEach(i => i.addEventListener("pointerup", () => setTimeout(() => i.blur())));

/* ---------- editing and saving ---------- */
let dirty = false;
const EDITABLE = "h1,h2,h3,p,li p,.steps li p,ol:not(.agenda):not(.steps) > li,td,th,.agenda b,.agenda span,.lab > span,.legend > span,.note,.hub,.small,label";
$("#pencil").onclick = () => {
  const on = document.body.classList.toggle("edit");
  $$(".slide").forEach(s => s.querySelectorAll(EDITABLE).forEach(x => {
    if (x.closest("[data-live]") || x.querySelector("[data-live],input,textarea") || x.parentElement.closest("[contenteditable]")) return;
    if (on) x.setAttribute("contenteditable", "plaintext-only"); else x.removeAttribute("contenteditable");
  }));
  $("#pencil").title = on ? "Stop editing" : "Edit text";
};
document.addEventListener("input", e => { if (editing() && e.target.matches("[contenteditable],textarea")) { dirty = true; $("#barmsg").textContent = "Unsaved changes"; } });
document.addEventListener("click", e => { if (editing() && e.target.closest("[contenteditable]")) e.preventDefault(); }, true);
document.addEventListener("keydown", e => { // space and Enter would press a button around the text
  if (e.target.matches?.("[contenteditable]") && e.target.closest("button") && (e.key === " " || e.key === "Enter")) { e.preventDefault(); if (e.key === " ") document.execCommand("insertText", false, " "); }
});
document.addEventListener("keyup", e => { if (e.target.matches?.("button [contenteditable]") && e.key === " ") e.preventDefault(); });
addEventListener("beforeunload", e => { if (dirty) e.preventDefault(); });

// The saved file is this page with everything generated by scripts removed, so it starts clean.
function pageParts() {
  const parts = ["<!DOCTYPE html>\n<html lang=\"en\">\n", document.head.outerHTML, "\n<body>\n"];
  const clean = c => {
    c.querySelectorAll("[data-live]").forEach(x => { x.replaceChildren(); });
    c.querySelectorAll("[contenteditable]").forEach(x => x.removeAttribute("contenteditable"));
    c.querySelectorAll(".clone").forEach(x => x.remove());
    c.querySelectorAll(".cell").forEach(x => { x.className = "cell"; x.removeAttribute("tabindex"); });
    c.querySelectorAll(".shown").forEach(x => x.classList.remove("shown"));
    c.querySelectorAll("#world").forEach(x => { x.className = "world"; x.removeAttribute("style"); });
    c.querySelectorAll(".stage").forEach(x => { x.className = "stage"; });
    c.querySelectorAll(".ghost").forEach(x => x.remove());
    c.querySelectorAll(".pupil").forEach(x => x.removeAttribute("style"));
    c.querySelectorAll("#drsent").forEach(x => x.removeAttribute("class"));
    c.querySelectorAll("[inert]").forEach(x => x.removeAttribute("inert"));
    c.querySelectorAll(".frame").forEach(x => { x.className = "frame"; x.removeAttribute("tabindex"); });
    return c;
  };
  for (const n of document.body.children) {
    if (n.dataset.blob) { parts.push(`<script type="text/plain" data-blob="${n.dataset.blob}">`, n.textContent, "</" + "script>\n"); continue; }
    const c = n.cloneNode(true);
    const from = n.querySelectorAll("textarea"), to = c.querySelectorAll("textarea");
    from.forEach((t, i) => { to[i].textContent = t.value; });
    parts.push(clean(c).outerHTML, "\n");
  }
  parts.push("</body>\n</html>\n");
  return parts;
}
async function save() {
  const msg = $("#barmsg"), name = decodeURIComponent(location.pathname.split("/").pop()) || "presentation.html";
  document.activeElement?.blur?.();
  let handle = null;
  if (window.showSaveFilePicker) {
    try { handle = await showSaveFilePicker({ suggestedName: name, types: [{ description: "Web page", accept: { "text/html": [".html"] } }] }); }
    catch (e) { if (e.name === "AbortError") return; }
  }
  msg.textContent = "Saving…";
  await new Promise(r => setTimeout(r, 30));
  try {
    const blob = new Blob(pageParts(), { type: "text/html" });
    if (handle) { const w = await handle.createWritable(); await w.write(blob); await w.close(); msg.textContent = "Saved"; }
    else { const a = el("a"); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); msg.textContent = "Saved to your downloads"; }
    dirty = false;
  } catch (e) { msg.textContent = "Could not save: " + e.message; }
}
$("#save").onclick = save;

/* ---------- video ---------- */
// YouTube refuses embeds from pages opened as local files (error 153), so those go through Embedly's player page.
const YT = "https://www.youtube.com/embed/qbsb9DpdZ6s?autoplay=1";
function stopVideo() {
  const p = $("#player");
  if (p.firstChild?.tagName === "IMG") return;
  const img = el("img"), b = el("button");
  img.src = $("#poster").textContent; img.alt = "";
  b.setAttribute("aria-label", "Play the video");
  b.onclick = () => startVideo(true);
  p.replaceChildren(img, b);
}
// Embedly's player ignores autoplay, so for local files it loads with the slide: one click plays it.
function startVideo(clicked) {
  const p = $("#player"), local = location.protocol === "file:";
  if (p.querySelector("iframe") || !(clicked || (local && navigator.onLine))) return;
  {
    const f = el("iframe");
    f.src = local ? "https://cdn.embedly.com/widgets/media.html?type=text%2Fhtml&schema=youtube&src=" + encodeURIComponent(YT) : YT;
    f.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture"; f.allowFullscreen = true;
    f.referrerPolicy = "strict-origin-when-cross-origin"; f.title = "3Blue1Brown video";
    p.replaceChildren(f);
  }
}
stopVideo();
// The pi creature watches the mouse. Eye centers and sizes are those of the drawing.
{
  const pupils = $$(".pi .pupil"), rest = [8.35, -8.2];
  document.addEventListener("mousemove", e => {
    if (cur?.id !== "f-video" || over()) return;
    const r = $(".pi").getBoundingClientRect(), k = 480 / r.width, mx = (e.clientX - r.left) * k, my = (e.clientY - r.top) * k;
    pupils.forEach((p, i) => {
      const x = mx - (220.55 + 55 * i), y = my - 114.7, d = Math.hypot(x, y) || 1, far = Math.min(1, d / 40);
      const dx = x / d * 10.3 * far, dy = y / d * (y > 0 ? 4.6 : 10.3) * far; // the body covers the bottom of the eyes
      p.style.transform = `translate(${dx - rest[0]}px,${dy - rest[1]}px)`;
    });
  });
  root.addEventListener("mouseleave", () => pupils.forEach(p => p.removeAttribute("style"))); // back to the original look
}
// The Bilge site is loaded live while its slide is open; a snapshot shows until it is ready, or offline.
function showSite(on) {
  const box = $("#site");
  if (!on || !box.firstChild) { const i = el("img"); i.src = $("#sitepic").textContent; i.alt = "Snapshot of the Bilge models page"; box.replaceChildren(i); }
  if (!on) return;
  if (box.querySelector("iframe") || !navigator.onLine) return;
  const f = el("iframe");
  f.src = "https://www.bilge.gov.tr/acik-modellerimiz/"; f.title = "Bilge models, bilge.gov.tr";
  f.style.visibility = "hidden"; f.onload = () => { f.style.visibility = ""; };
  box.append(f);
}
// A clicked embed swallows the arrow keys; hand them back once the mouse is over the slide again.
document.addEventListener("mousemove", e => {
  if (document.activeElement?.tagName !== "IFRAME" || e.target.tagName === "IFRAME") return;
  const d = $("#deck");
  d.tabIndex = -1; d.focus({ preventScroll: true }); d.removeAttribute("tabindex");
});

/* ---------- a good guess costs few bits ---------- */
{
  const G = [["Ankara", .489], ["olan", .0937], ["İstanbul", .0299], ["İzmir", .0178], ["Berlin", .0091], ["muz", 4.1e-7]];
  const pick = i => {
    const [w, p] = G[i], bits = -Math.log2(p);
    $$("#guesses .guess").forEach((b, j) => b.classList.toggle("sel", i === j));
    $("#blank").textContent = w;
    $("#guesscost").textContent = `“${w}” costs ${fmt(bits, 1)} bits`;
    $("#guessbits").replaceChildren(...Array.from({ length: Math.round(bits) }, () => el("i")));
  };
  G.forEach(([w, p], i) => {
    const b = el("button", "guess"), t = el("span", "track"), f = el("b");
    f.style.width = p * 200 + "%"; t.append(f);
    b.append(el("span", "", w), t, el("span", "num", p < 1e-4 ? "0.00004%" : fmt(p * 100, 1) + "%"));
    b.onclick = () => pick(i);
    $("#guesses").append(b);
  });
  pick(0);
}

/* ---------- toy arithmetic coder ---------- */
const svgEl = (t, a, s) => { const e = document.createElementNS("http://www.w3.org/2000/svg", t); for (const k in a) e.setAttribute(k, a[k]); if (s != null) e.textContent = s; return e; };
{
  const W = [["a", .6, 0], ["b", .3, 1], ["c", .1, 3]], S = svgEl, msg = [0, 1], MAX = 6, num = v => String(+v.toFixed(6));
  const btns = W.map(([w, p, c], i) => { const b = el("button", "chip c" + c, `${w}  ${p * 100}%`); b.onclick = () => { if (msg.length < MAX) { msg.push(i); draw(); } }; return b; });
  const undo = el("button", "btn alt", "Undo"); undo.onclick = () => { msg.pop(); draw(); };
  $("#toybtns").append(...btns, undo);
  $("#toyscale").onchange = () => draw();
  const shortest = (lo, hi) => { for (let n = 1; ; n++) { const k = Math.ceil(lo * 2 ** n - 1e-9); if ((k + 1) / 2 ** n <= hi + 1e-12) return k.toString(2).padStart(n, "0"); } };
  function draw() {
    const scale = $("#toyscale").checked, s = S("svg", { width: 1420, height: 510, viewBox: "0 0 1420 510" }), X = 120, L = 1180, H = 90;
    let lo = 0, hi = 1;
    for (let r = 0; r <= Math.min(msg.length, MAX - 1); r++) { // the last letter only gets marked, no new row
      // scaled: every range is stretched to the full width; unscaled: it keeps its true place on the line
      const y = 4 + r * H, last = r === msg.length, end = r === MAX - 1, x0 = scale ? X : X + lo * L, w0 = scale ? L : (hi - lo) * L;
      let a = 0;
      if (!scale) s.append(S("path", { d: `M${X} ${y + 22}H${X + L}`, stroke: "var(--line)", "stroke-width": 2 }));
      W.forEach(([w, p, c], i) => {
        const x = x0 + a * w0, pw = p * w0, on = msg[r] === i, [nx, nw] = scale ? [X, L] : [x, pw];
        if (on && !end) s.append(S("path", { d: `M${x} ${y + 44}L${nx} ${y + H}H${nx + nw}L${x + pw} ${y + 44}Z`, fill: `var(--k${c})`, opacity: .4 }));
        s.append(S("rect", { x: x + Math.min(1, pw / 8), y, width: Math.max(pw - 2, pw * .75), height: 44, rx: Math.min(5, pw / 4), fill: `var(--k${c})`, stroke: on ? "var(--ink)" : "none", "stroke-width": pw > 12 ? 3 : 1.5, opacity: on || last ? 1 : .55 }));
        if (pw > 18) s.append(S("text", { x: x + pw / 2, y: y + 30, "text-anchor": "middle", "font-size": 22, "font-weight": on ? 700 : 400, fill: "var(--ink)" }, w));
        a += p;
      });
      s.append(S("text", { x: x0 - 12, y: y + 30, "text-anchor": "end", "font-size": 20, fill: "var(--soft)", stroke: "#fff", "stroke-width": 8, "paint-order": "stroke" }, num(lo)), S("text", { x: x0 + w0 + 12, y: y + 30, "font-size": 20, fill: "var(--soft)", stroke: "#fff", "stroke-width": 8, "paint-order": "stroke" }, num(hi)));
      if (!last) { let c = 0; for (let i = 0; i < msg[r]; i++) c += W[i][1]; const w = hi - lo; [lo, hi] = [lo + w * c, lo + w * (c + W[msg[r]][1])]; }
    }
    $("#toy").replaceChildren(s);
    $("#toyseq").textContent = msg.map(i => W[i][0]).join(" ") || "–";
    $("#toyrange").textContent = `${num(lo)} – ${num(hi)}`;
    $("#toycode").textContent = msg.length ? shortest(lo, hi) : "–";
    btns.forEach(b => { b.disabled = msg.length >= MAX; b.style.opacity = b.disabled ? .4 : 1; }); undo.disabled = !msg.length;
  }
  draw();
}

/* ---------- the engine worker ---------- */
let worker, seq = 0, fatal = null;
const waiting = new Map(), ready = {}, blobs = {};
const call = (job, arg) => new Promise((ok, no) => { waiting.set(++seq, [ok, no]); worker.postMessage({ n: seq, job, arg }); });
const once = name => ready[name] ||= (() => { let ok, no; const p = new Promise((a, b) => { ok = a; no = b; }); p.catch(() => {}); p.ok = ok; p.no = no; return p; })();
async function boot() {
  $$("script[data-blob]").forEach(s => (blobs[s.dataset.blob] ||= []).push(s));
  const take = n => { if (!blobs[n]) throw new Error(n + " is missing from this file"); return blobs[n].map(s => s.textContent); };
  try {
    worker = new Worker(URL.createObjectURL(new Blob([$("#engine").textContent], { type: "text/javascript" })));
    worker.onmessage = ({ data: { n, ok, err } }) => { const [a, b] = waiting.get(n); waiting.delete(n); err ? b(new Error(err)) : a(ok); };
    worker.onerror = e => { waiting.forEach(([, no]) => no(new Error(e.message || "worker failed"))); waiting.clear(); };
    for (const n of ["gemma", "bilge", "gpt2", "trgpt2"]) { await call("tokenizer", { name: n, data: take(n + ".tok") }); once(n + ".tok").ok(); }
    await call("runtime", { code: take("ort"), wasm: take("wasm") });
    for (const n of ["gpt2", "trgpt2"]) { await call("model", { name: n, data: take(n) }); once(n).ok(); }
  } catch (e) {
    console.error(e); fatal = e;
    ["gemma", "bilge", "gpt2", "trgpt2"].forEach(n => { once(n + ".tok").no(e); once(n).no(e); });
  }
}

// Text box -> latest-only async work.
function live(box, work, fail) {
  let t, busy = false, again = false;
  const go = async () => {
    if (busy) { again = true; return; }
    busy = true;
    try { await work(box.value); } catch (e) { fail(e); }
    squeeze(box.closest(".frame"));
    busy = false;
    if (again) { again = false; go(); }
  };
  box.addEventListener("input", () => { squeeze(box.closest(".frame")); clearTimeout(t); t = setTimeout(go, 220); });
  go();
}
function fillChip(c, s) { // spaces and line breaks become visible marks
  c.replaceChildren();
  for (const part of s.split(/( |\n)/)) if (part) c.append(part === " " ? el("i", "", "·") : part === "\n" ? el("i", "", "↵") : part);
  return c;
}
const chips = (box, toks) => box.replaceChildren(...toks.map((t, i) => { const c = fillChip(el("span", "chip c" + i % 6), t.s); c.dataset.i = i; return c; }));
function bitSpans(box, toks, dense, denser) {
  const n = toks.reduce((a, t) => a + t.out.length, 0);
  box.classList.toggle("dense", n > dense && n <= denser); box.classList.toggle("denser", n > denser);
  box.replaceChildren(...toks.flatMap((t, i) => { if (!t.out) return []; const s = el("span", "c" + i % 6, t.out); s.dataset.i = i; return [s]; }));
}
function hover(...boxes) { // hovering a token marks its bits, and the other way round
  for (const b of boxes) b.addEventListener("mouseover", e => { const i = e.target.closest("[data-i]")?.dataset.i; boxes.forEach(x => [...x.children].forEach(c => c.classList.toggle("hl", i != null && c.dataset.i === i))); });
  for (const b of boxes) b.addEventListener("mouseleave", () => boxes.forEach(x => [...x.children].forEach(c => c.classList.remove("hl"))));
}
// Shrink tokens and bits until they fit their panel, and keep the typed text on one line.
function squeeze(frame) {
  if (over() || !frame.classList.contains("on")) return;
  for (const t of frame.querySelectorAll("textarea")) t.style.fontSize = Math.max(17, Math.min(27, (t.clientWidth - 40) / (t.value.length || 1) / .53)) + "px";
  for (const panel of frame.querySelectorAll(".panel, .chipline")) {
    const parts = [...panel.querySelectorAll(".chips,.bits")], end = panel.querySelector(".sum");
    if (!parts.length) continue;
    for (let z = 1; ; z *= .93) {
      parts.forEach(x => { x.style.zoom = z; });
      const limit = end ? end.getBoundingClientRect().top : panel.getBoundingClientRect().bottom;
      if (z < .35 || parts[parts.length - 1].getBoundingClientRect().bottom <= limit - 6) break;
    }
  }
}
const explain = e => "The demo could not start: " + e.message;
const pct = p => p >= .1 ? fmt(p * 100, 0) + "%" : p >= .001 ? fmt(p * 100, 1) + "%" : p >= 1e-6 ? +(p * 100).toPrecision(2) + "%" : "<0.0001%";

/* ---------- compressor slide ---------- */
{
  let res = null, at = 1;
  const slide = $("#cslide");
  const draw = () => {
    if (!res || !res.tokens.length) return;
    const T = res.tokens, t = T[at - 1], done = T.slice(0, at);
    slide.max = T.length; slide.value = at;
    $("#cprev").disabled = at <= 1; $("#cnext").disabled = at >= T.length;
    $("#cpos").textContent = `Token ${at} of ${T.length}`;
    [...$("#cchips").children].forEach((c, i) => { c.classList.toggle("later", i >= at); c.classList.toggle("now", i === at - 1); });
    const line = x => {
      const r = el("div", "pr" + (x.hit ? " hit c" + (at - 1) % 6 : "")), tr = el("span", "track"), b = el("b");
      b.style.width = Math.max(x.p * 100, .3) + "%"; tr.append(b);
      r.append(fillChip(el("span", "mono"), x.s), tr, el("span", "num", pct(x.p)));
      return r;
    };
    const rows = t.top.slice(0, t.rank > 7 ? 6 : 7).map(line);
    if (!rows.some(r => r.classList.contains("hit"))) rows.push(line({ s: t.s, p: t.p, hit: true }));
    $("#cpred").replaceChildren(...rows);
    $("#cverdict").textContent = `The real token was guess number ${t.rank.toLocaleString("en")}: ${fmt(t.cost, t.cost < 1 ? 2 : 1)} bits of information`;
    bitSpans($("#cbits"), done, 200, 420);
    const bits = done.reduce((a, x) => a + x.out.length, 0), raw = 8 * done.reduce((a, x) => a + x.n, 0);
    $("#csum").replaceChildren(el("b", "", `${raw} bits became ${bits}`), at < T.length ? ` (first ${at} token${at > 1 ? "s" : ""})` : bits ? `: ${fmt(raw / bits, 1)} times smaller, ${fmt(bits / raw * 8)} bits per byte` : "");
  };
  const set = v => { if (res) { at = Math.max(1, Math.min(res.tokens.length, v)); draw(); squeeze($("#f-comp")); } };
  $("#cnext").onclick = () => set(at + 1);
  $("#cprev").onclick = () => set(at - 1);
  slide.oninput = () => set(+slide.value);
  $("#cchips").onclick = e => { const c = e.target.closest("[data-i]"); if (c) set(+c.dataset.i + 1); };
  hover($("#cchips"), $("#cbits"));
  $("#cpred").textContent = "Loading the model…"; $("#cpred").classList.add("wait");
  window.demos = [() => live($("#ctext"), async text => {
    await once("gpt2.tok");
    const toks = await call("encode", { name: "gpt2", text });
    chips($("#cchips"), toks); $("#ccount").textContent = `${toks.length} token${toks.length === 1 ? "" : "s"}`;
    if (!toks.length) { res = null; $("#cpred").replaceChildren(); $("#cbits").replaceChildren(); ["#cverdict", "#csum", "#cpos"].forEach(s => { $(s).textContent = ""; }); return; }
    await once("gpt2");
    const r = await call("run", { name: "gpt2", text, start: "<|endoftext|>" });
    $("#cpred").classList.remove("wait");
    res = r; at = Math.min(at, r.tokens.length); draw();
  }, e => { $("#cpred").textContent = explain(e); })];
}

/* ---------- tokenizer slide ---------- */
demos.push(() => live($("#ttext"), async text => {
  const words = (text.match(/[\p{L}\p{N}]+/gu) || []).length;
  for (const [i, n] of ["gemma", "bilge"].entries()) {
    await once(n + ".tok");
    const t = await call("encode", { name: n, text });
    chips($("#tc" + i), t); $("#tc" + i).classList.toggle("dense", t.length > 26);
    $("#tn" + i).replaceChildren(el("b", "", `${t.length} token${t.length === 1 ? "" : "s"}`), ` for ${words} word${words === 1 ? "" : "s"}`);
  }
}, e => { $("#tn0").textContent = explain(e); }));

/* ---------- GPT-2 vs TR-GPT2 ---------- */
{
  const names = ["gpt2", "trgpt2"];
  hover($("#vc0"), $("#vb0")); hover($("#vc1"), $("#vb1"));
  const say = t => { const m = el("span", "wait", t); m.style.gridColumn = "1 / -1"; $("#vrace").replaceChildren(m); };
  say("Loading the models…");
  $$("[data-example]").forEach(b => { b.onclick = () => { const t = $("#vtext"); t.value = b.dataset.example; t.dispatchEvent(new Event("input", { bubbles: true })); b.blur(); }; });
  demos.push(() => live($("#vtext"), async text => {
    for (const [i, n] of names.entries()) { await once(n + ".tok"); const t = await call("encode", { name: n, text }); chips($("#vc" + i), t); $("#vn" + i).textContent = `${t.length} token${t.length === 1 ? "" : "s"}`; }
    for (const n of names) await once(n);
    const R = [];
    for (const n of names) R.push(await call("run", { name: n, text }));
    R.forEach((r, i) => bitSpans($("#vb" + i), r.tokens, 170, 330));
    const raw = R[0].bytes * 8, race = [["Original text", raw, "classic"], ["GPT-2", R[0].bits, "english"], ["TR-GPT2", R[1].bits, "turkish"]];
    $("#vrace").replaceChildren(...(raw ? race : []).flatMap(([n, b, c]) => {
      const bar = el("div", "bar " + c), f = el("b"); f.style.width = Math.min(1, b / Math.max(raw, R[0].bits, R[1].bits)) * 850 + "px";
      bar.append(f, `${b} bits`); if (n !== "Original text") { const s = el("span", "", `${fmt(b / raw * 8)} per byte`); s.style.cssText = "font-weight:400;color:var(--soft)"; bar.append(s); }
      return [el("span", "", n), bar];
    }));
  }, e => say(explain(e))));
}

/* ---------- charts ---------- */
const GROUP = { turkish: "Turkish-specific", multilingual: "Multi-language", english: "English-specific", classic: "Classical compressor" };
const params = b => b >= 1 ? fmt(b, 1) + "B" : Math.round(b * 1000) + "M";
const speed = k => k >= 1000 ? fmt(k / 1024, 0) + " MB/s" : k >= 10 ? fmt(k, 0) + " KB/s" : fmt(k, 1) + " KB/s";
function tipOn(node, lines) {
  node.addEventListener("mousemove", e => {
    tip.replaceChildren(...lines.map((l, i) => el(i ? "div" : "b", "", l))); tip.style.display = "block";
    tip.style.left = Math.min(e.clientX + 16, innerWidth - tip.offsetWidth - 10) + "px"; tip.style.top = Math.min(e.clientY + 16, innerHeight - tip.offsetHeight - 10) + "px";
  });
  node.addEventListener("mouseleave", () => { tip.style.display = "none"; });
}
{
  const box = $("#rank"), rows = D.models.map((m, i) => {
    const r = el("div", "row " + m.group), nm = el("span", "nm"), bar = el("span", "bar"), b = el("b");
    nm.append(el("i", "dot"), m.model.replace(/-[\d.]+[BM]$/, ""), el("small", "", params(m.params)));
    bar.append(b, fmt(m.bpb, 3)); r.append(el("span", "small", i + 1), nm, bar); box.append(r);
    return [r, b, m];
  });
  const H = 66, thumb = el("i", "thumb"), top = rows.length - 10;
  let first = 0, turn = 0;
  box.append(thumb);
  const draw = () => {
    const max = rows[first + 9][2].bpb;
    rows.forEach(([r, b, m], i) => { r.style.transform = `translateY(${(i - first) * H}px)`; r.style.opacity = i >= first && i < first + 10 ? 1 : 0; b.style.width = Math.min(1, m.bpb / max) * 520 + "px"; });
    thumb.style.height = 1000 / rows.length + "%"; thumb.style.top = first / rows.length * 100 + "%";
    $("#euro").style.opacity = first <= 2 ? 1 : .35;
  };
  $("#f-rank .slide").addEventListener("wheel", e => { // scrolling moves through the models
    e.preventDefault();
    turn += e.deltaMode ? e.deltaY * 30 : e.deltaY;
    const n = Math.trunc(turn / 60);
    if (n) { turn -= n * 60; first = Math.max(0, Math.min(top, first + n)); draw(); }
  }, { passive: false });
  draw();
}
{
  const S = svgEl, W = 1420, H = 650, L = 80, B = 590, T = 16, R = 1400;
  const draw = () => {
    const cl = $("#classic").checked, P = [...D.models.map(m => ({ n: m.model, g: m.group, x: m.kbps, y: m.bpb })), ...(cl ? D.classic.map(m => ({ n: m.model, g: "classic", x: m.kbps, y: m.bpb })) : [])];
    $("#lclassic").hidden = !cl;
    const x0 = Math.log10(.7), x1 = Math.log10(cl ? 60000 : 30), y0 = .4, y1 = 3.2;
    const X = v => L + (Math.log10(v) - x0) / (x1 - x0) * (R - L), Y = v => B - (v - y0) / (y1 - y0) * (B - T);
    const s = S("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}` });
    for (const v of [1, 1.5, 2, 2.5, 3]) s.append(S("path", { d: `M${L} ${Y(v)}H${R}`, stroke: "var(--line)" }), S("text", { x: L - 12, y: Y(v) + 6, "text-anchor": "end", "font-size": 18, fill: "var(--soft)" }, v.toFixed(1)));
    for (const v of cl ? [1, 10, 100, 1000, 10000] : [1, 2, 5, 10, 20]) s.append(S("path", { d: `M${X(v)} ${B}v7`, stroke: "var(--faint)" }), S("text", { x: X(v), y: B + 27, "text-anchor": "middle", "font-size": 18, fill: "var(--soft)" }, v >= 1000 ? v.toLocaleString("en") : v));
    s.append(S("path", { d: `M${L} ${B}H${R}`, stroke: "var(--faint)" }), S("text", { x: R, y: B + 52, "text-anchor": "end", "font-size": 19, fill: "var(--ink)" }, "Compression speed, KB per second (log scale), faster →"), S("text", { x: L + 8, y: T + 8, "font-size": 19, fill: "var(--ink)" }, "Bits per byte, smaller files ↓"));
    const front = P.filter(p => !P.some(q => q !== p && q.x >= p.x && q.y <= p.y)).sort((a, b) => a.x - b.x);
    s.append(S("path", { d: "M" + front.map(p => `${X(p.x)} ${Y(p.y)}`).join("L"), fill: "none", stroke: "var(--ink)", "stroke-width": 2.5, "stroke-dasharray": "8 6" }));
    const taken = P.map(p => [X(p.x) - 9, Y(p.y) - 9, 18, 18]);
    front.slice(1).forEach((q, i) => { for (let t = 0; t <= 1; t += .02) taken.push([X(front[i].x) * (1 - t) + X(q.x) * t - 2, Y(front[i].y) * (1 - t) + Y(q.y) * t - 2, 4, 4]); }); // labels avoid the line
    const hit = b => taken.some(t => b[0] < t[0] + t[2] && t[0] < b[0] + b[2] && b[1] < t[1] + t[3] && t[1] < b[1] + b[3]);
    for (const p of [...front, ...P.filter(p => !front.includes(p)).sort((a, b) => a.y - b.y)]) {
      const top = front.includes(p), x = X(p.x), y = Y(p.y), g = S("g", { class: p.g });
      if (top) g.append(S("circle", { cx: x, cy: y, r: 16, fill: "none", stroke: "var(--ink)", "stroke-width": 2.5 }));
      g.append(p.g === "classic" ? S("rect", { x: x - 8, y: y - 8, width: 16, height: 16, rx: 2, transform: `rotate(45 ${x} ${y})`, fill: "var(--c)", stroke: "#fff", "stroke-width": 2 }) : S("circle", { cx: x, cy: y, r: 9.5, fill: "var(--c)", stroke: "#fff", "stroke-width": 2 }));
      const fs = top ? 20 : 16, w = p.n.length * fs * .6, d = top ? 22 : 14;
      const spots = [[x + d, y - fs / 2], [x - d - w, y - fs / 2], [x - w / 2, y - d - fs], [x - w / 2, y + d - 2]];
      if (top) spots.unshift([x - w / 2, y - d - fs], [x - w / 2, y + d - 2], [x - w + 14, y - d - fs], [x - 14, y + d - 2]);
      for (const [bx, by] of spots) {
        const b = [bx, by, w, fs + 2];
        if (bx < L || bx + w > R + 15 || by + fs > B || by < T + 14 || hit(b)) continue;
        taken.push(b);
        g.append(S("text", { x: bx, y: by + fs * .85, "font-size": fs, "font-weight": top ? 700 : 400, fill: top ? "var(--ink)" : "var(--soft)" }, p.n));
        break;
      }
      const h = S("circle", { cx: x, cy: y, r: 18, fill: "transparent" }); g.append(h);
      tipOn(h, [p.n, GROUP[p.g], `${fmt(p.y, 3)} bits per byte`, speed(p.x), ...(top ? ["On the Pareto front"] : [])]);
      s.append(g);
    }
    $("#scatter").replaceChildren(s);
  };
  $("#classic").onchange = draw; draw();
}
{ // CPU vs GPU: one line per model, two dots
  const S = svgEl, n = D.cpu.length, gap = 88, bottom = 40 + n * gap, s = S("svg", { width: 1420, height: bottom + 50, viewBox: `0 0 1420 ${bottom + 50}` }), L = 290, R = 1230;
  const x0 = Math.log10(.004), x1 = Math.log10(40), X = v => L + (Math.log10(v) - x0) / (x1 - x0) * (R - L);
  for (const v of [.01, .1, 1, 10]) s.append(S("path", { d: `M${X(v)} 20V${bottom}`, stroke: "var(--line)", "stroke-width": 2 }), S("text", { x: X(v), y: bottom + 34, "text-anchor": "middle", "font-size": 22, fill: "var(--soft)" }, v + " KB/s"));
  s.append(S("text", { x: 1400, y: 16, "text-anchor": "end", "font-size": 22, fill: "var(--soft)" }, "GPU advantage"));
  D.cpu.forEach((m, i) => {
    const y = 74 + i * gap, a = X(m.cpu), b = X(m.gpu), g = S("g", {});
    g.append(S("text", { x: 0, y: y + 9, "font-size": 28, fill: "var(--ink)" }, m.model), S("path", { d: `M${a} ${y}H${b}`, stroke: "#c4ccd6", "stroke-width": 6 }), S("circle", { cx: a, cy: y, r: 14, fill: "#8b95a1" }), S("circle", { cx: b, cy: y, r: 14, fill: "var(--ink)" }),
      S("text", { x: a, y: y - 24, "text-anchor": "middle", "font-size": 22, fill: "var(--soft)" }, "≈ " + +m.cpu.toPrecision(2)), S("text", { x: b, y: y - 24, "text-anchor": "middle", "font-size": 22, fill: "var(--ink)" }, fmt(m.gpu, 1)),
      S("text", { x: 1400, y: y + 9, "text-anchor": "end", "font-size": 28, "font-weight": 700, fill: "var(--ink)" }, "≈ " + +(m.gpu / m.cpu).toPrecision(2) + "×"));
    const h = S("rect", { x: 0, y: y - 44, width: 1420, height: gap, fill: "transparent" }); g.append(h);
    tipOn(h, [m.model, `CPU: about ${+(1024 / m.cpu / 3600).toPrecision(2)} hours per MB (estimated)`, `GPU: ${fmt(1024 / m.gpu / 60, 1)} minutes per MB`]);
    s.append(g);
  });
  $("#cpu").append(s);
}
let playStreams; // the two presets: a section is coded token by token, then size against speed
{
  const S = svgEl, LEN = 4096, T = 640 / LEN, TIME = 15000, HOLD = 1200, FADE = 350, s = S("svg", { width: 1420, height: 236, viewBox: "0 0 1420 236" });
  const EMPTY = "#eceff3", OLD = "#bcc5d0", CTX = "#9cc6f5", NEXT = "var(--ink)";
  const bars = [["Fast", 32, 512, 0], ["Small", 8, 1536, 780]].map(([name, n, ctx, x0]) => {
    const w = 640 / n, k = n / 8 * 5, hx = x0 + k * w, end = x0 + 640, bar = (fill, more) => S("rect", { x: x0, y: 146, width: 0, height: 46, fill, ...more });
    s.append(S("text", { x: x0, y: 28, "font-size": 30, "font-weight": 700, fill: "var(--ink)" }, name), S("text", { x: end, y: 28, "text-anchor": "end", "font-size": 22, fill: "var(--soft)" }, `${n} parallel sections, context between ${ctx} and ${ctx + 512}`));
    for (let i = 0; i < n; i++) s.append(S("rect", { x: x0 + i * w + 1, y: 44, width: w - 2, height: 40, rx: 3, fill: i === k ? "#8b95a1" : "#d5dbe3" }));
    s.append(S("path", { d: `M${hx} 86L${x0} 144H${end}L${hx + w} 86Z`, fill: "#f3f5f8" }), bar(EMPTY, { width: 640 }));
    const g = S("g", {}), old = bar(OLD), blue = bar(CTX), next = bar(NEXT, { width: 7 }), count = S("text", { y: 176, "text-anchor": "middle", "font-size": 20, "font-weight": 600, fill: "var(--ink)", style: "font-variant-numeric:tabular-nums" });
    g.append(old, blue, next, count); s.append(g);
    return { ctx, x0, g, old, blue, next, count };
  });
  let kx = 0;
  for (const [c, t] of [[NEXT, "Next token"], [CTX, "Context the model reads"], [OLD, "Compressed, no longer read"], [EMPTY, "Not compressed yet"]]) {
    s.append(S("rect", { x: kx, y: 211, width: 18, height: 18, rx: 3, fill: c }), S("text", { x: kx + 27, y: 227, "font-size": 19, fill: "var(--ink)" }, t));
    kx += 62 + t.length * 9.4;
  }
  $("#streams").append(s);
  const draw = (pos, fade = 1) => { // `pos` tokens are done; every 512 the model starts over from its latest context
    const cs = Math.floor(Math.min(pos, LEN - 1) / 512) * 512;
    for (const { ctx, x0, g, old, blue, next, count } of bars) {
      const from = Math.max(0, cs - ctx), x = Math.min(pos * T, 633), w = Math.max(0, x - from * T);
      old.setAttribute("width", from * T); blue.setAttribute("x", x0 + from * T); blue.setAttribute("width", w); next.setAttribute("x", x0 + x);
      const n = Math.round(pos - from).toLocaleString("en");
      count.textContent = w > 56 ? n : ""; count.setAttribute("x", x0 + from * T + w / 2);
      g.setAttribute("opacity", fade);
    }
  };
  let raf = 0;
  playStreams = on => {
    if (calm.matches) return draw(2900);
    if (on === !!raf) return;
    cancelAnimationFrame(raf); raf = 0;
    if (!on) return;
    let t0 = 0;
    const tick = now => {
      t0 ||= now;
      const t = (now - t0) % (TIME + HOLD + FADE);
      draw(Math.min(1, t / TIME) * LEN, Math.min(1, t / FADE, (TIME + HOLD + FADE - t) / FADE));
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
  };
  draw(2900); // what the map and the overview show
  const H = 440, L = 80, R = 1400, B = 378, Y0 = 14, g = S("svg", { width: 1420, height: H, viewBox: `0 0 1420 ${H}` });
  const x0 = Math.log10(.45), x1 = Math.log10(25), X = v => L + (Math.log10(v) - x0) / (x1 - x0) * (R - L), Y = v => B - (v - .58) / .46 * (B - Y0);
  for (const v of [.7, .8, .9, 1]) g.append(S("path", { d: `M${L} ${Y(v)}H${R}`, stroke: "var(--line)" }), S("text", { x: L - 12, y: Y(v) + 6, "text-anchor": "end", "font-size": 18, fill: "var(--soft)" }, v.toFixed(1)));
  for (const v of [.5, 1, 2, 5, 10, 20]) g.append(S("path", { d: `M${X(v)} ${B}v7`, stroke: "var(--faint)" }), S("text", { x: X(v), y: B + 27, "text-anchor": "middle", "font-size": 18, fill: "var(--soft)" }, v));
  g.append(S("path", { d: `M${L} ${B}H${R}`, stroke: "var(--faint)" }), S("text", { x: R, y: B + 52, "text-anchor": "end", "font-size": 19, fill: "var(--ink)" }, "Compression speed, KB per second (log scale), faster →"), S("text", { x: L + 8, y: Y0 + 8, "font-size": 19, fill: "var(--ink)" }, "Bits per byte, smaller files ↓"));
  // where each label goes: anchor point (0 = Fast dot, 1 = Small dot), offset, alignment
  const spot = { "Bilge-9B": [1, -12, 34, "start"], "EuroLLM1.5-9B": [0, 12, -46, "end"], "Kumru-2B": [0, 26, -4, "start"], "TR-GPT2-124M": [0, 26, 74, "end"] };
  for (const m of D.presets) {
    const [a, b] = [0, 1].map(j => [X(m.kbps[j]), Y(m.bpb[j])]), q = S("g", { class: m.group }), n = m.model.replace(/-[\d.]+[BM]$/, ""), [at, dx, dy, side] = spot[m.model], [px, py] = at ? b : a;
    q.append(S("path", { d: `M${a}L${b}`, stroke: "var(--c)", "stroke-width": 4, opacity: .45 }), S("circle", { cx: a[0], cy: a[1], r: 11, fill: "var(--c)" }), S("circle", { cx: b[0], cy: b[1], r: 9, fill: "#fff", stroke: "var(--c)", "stroke-width": 4 }),
      S("text", { x: px + dx, y: py + dy, "text-anchor": side, "font-size": 21, "font-weight": 700, fill: "var(--ink)", stroke: "#fff", "stroke-width": 7, "paint-order": "stroke" }, n + (m.ctx ? ` (context ${m.ctx} in both)` : "")),
      S("text", { x: px + dx, y: py + dy + 22, "text-anchor": side, "font-size": 17, fill: "var(--soft)", stroke: "#fff", "stroke-width": 7, "paint-order": "stroke" }, `${fmt(m.bpb[0], 3)} → ${fmt(m.bpb[1], 3)} bits per byte, ${fmt(m.kbps[0], 1)} → ${fmt(m.kbps[1], 1)} KB/s`));
    ["Fast", "Small"].forEach((p, j) => { const [x, y] = j ? b : a, h = S("circle", { cx: x, cy: y, r: 18, fill: "transparent" }); tipOn(h, [`${n}, ${p}`, `${fmt(m.bpb[j], 3)} bits per byte`, speed(m.kbps[j])]); q.append(h); });
    g.append(q);
  }
  $("#presets").append(g);
}
{ // adapted model vs its base, change in %
  const S = svgEl, s = S("svg", { width: 1420, height: 620, viewBox: "0 0 1420 620" });
  D.adapt.forEach((A, k) => {
    const x0 = k * 730, zero = x0 + (k ? 280 : 540), sc = 13;
    s.append(S("text", { x: x0, y: 28, "font-size": 27, "font-weight": 600, fill: "var(--ink)" }, `${A.adapted} against ${A.base}`));
    A.rows.forEach((r, i) => {
      const y = 56 + i * 48 + (r.kind === "en" ? 20 : r.kind === "old" ? 10 : 0), w = Math.abs(r.v) * sc, good = r.v < 0, g = S("g", {});
      g.append(S("text", { x: x0, y: y + 25, "font-size": 21, fill: "var(--ink)" }, r.name), S("rect", { x: good ? zero - w : zero, y: y + 4, width: w, height: 28, rx: 3, fill: good ? "#1f8a70" : "#b4552d" }),
        S("text", { x: good ? zero - w - 8 : zero + w + 8, y: y + 26, "text-anchor": good ? "end" : "start", "font-size": 20, "font-weight": 600, fill: "var(--ink)" }, (good ? "−" : "+") + fmt(Math.abs(r.v), 1) + "%"));
      const h = S("rect", { x: x0, y, width: 680, height: 44, fill: "transparent" }); g.append(h);
      tipOn(h, [r.name, `${A.base}: ${fmt(r.base, 3)} bits per byte`, `${A.adapted}: ${fmt(r.adapted, 3)} bits per byte`]);
      s.append(g);
    });
    s.append(S("path", { d: `M${zero} 52V610`, stroke: "var(--ink)", "stroke-width": 1.5 }));
  });
  $("#adapt").append(s);
}

/* ---------- thanks: a random text is written, split into tokens and compressed, in a loop ---------- */
let playing = 0, brewing = false;
const dreams = []; // texts made ahead of time, so that the loop never has to stop for one
async function brew() {
  if (brewing) return;
  brewing = true;
  try { await once("trgpt2"); await once("gpt2"); while (dreams.length < 6) dreams.push(await call("dream", { name: "trgpt2" })); } catch (e) { fatal ||= e; }
  brewing = false;
}
function playDream(on) {
  if (!on) { playing = 0; return; }
  if (playing) return;
  const me = playing = Date.now() + Math.random(), wait = ms => new Promise((ok, no) => setTimeout(() => playing === me ? ok() : no(me), ms));
  const slide = $("#thanks"), stages = [$("#dr0"), $("#dr1")], A = $("#drsent"), B = $("#drout");
  const place = x => { const r = x.getClientRects()[0] || x.getBoundingClientRect(), s = slide.getBoundingClientRect(), k = s.width / 1600; return [(r.left - s.left) / k, (r.top - s.top) / k, r.height / k]; };
  const fly = (word, to, c) => { // a copy of the token shrinks into its bits
    const g = el("span", "ghost chip " + c, word.textContent.trim()), [x, y, h] = place(word), [u, v, q] = place(to);
    g.style.cssText = `left:${x}px;top:${y}px;font:400 32px "Plex Sans",sans-serif;transform-origin:0 0`; slide.append(g);
    g.animate([{ transform: "none", opacity: 1 }, { transform: `translate(${u - x}px,${v - y}px) scale(${q / h * .8})`, opacity: .5 }], { duration: 380, easing: "cubic-bezier(.4,0,.3,1)" }).finished.catch(() => {}).then(() => g.remove());
  };
  const clear = () => { stages.forEach(s => s.classList.remove("out")); A.classList.remove("typing"); A.replaceChildren(); B.replaceChildren(); $$(".ghost").forEach(x => x.remove()); };
  (async () => {
    for (;;) {
      clear(); A.classList.add("typing");
      let d;
      while (!(d = dreams.shift())) { if (fatal) throw fatal; await wait(100); }
      brew();
      // The text of each token; a character split over two tokens goes to the second one.
      const bytes = new TextEncoder().encode(d.text), dec = new TextDecoder();
      let end = 0;
      const T = d.tokens.map((t, i) => ({ c: "c" + i % 6, s: dec.decode(bytes.subarray(end, end += t.n), { stream: true }), out: t.out }));
      // The space before a word stays outside its inner span: at a line break it would be left behind on the line above.
      const a = T.map(t => { const x = el("span", t.c); x.append("", el("span", "w")); return x; }), b = T.map(t => t.out ? el("span", t.c + " off", t.out) : null);
      A.replaceChildren(...a);
      await wait(400);
      for (const [i, t] of T.entries()) for (const ch of t.s) { const [gap, w] = a[i].childNodes; (ch === " " && !w.textContent ? gap : w).textContent += ch; if (!calm.matches) await wait(26); }
      A.classList.remove("typing");
      await wait(700);
      for (const x of a) { x.classList.add("lit"); await wait(80); }
      await wait(700);
      B.replaceChildren(...b.filter(Boolean));
      for (const [i, t] of T.entries()) {
        a[i].classList.add("now");
        if (b[i] && t.s && !calm.matches) fly(a[i].lastChild, b[i], t.c);
        await wait(210);
        setTimeout(() => b[i]?.classList.remove("off"), 100);
        a[i].classList.remove("now"); a[i].classList.add("done");
      }
      await wait(800);
      a.forEach(x => x.classList.remove("done"));
      await wait(3000);
      stages.forEach(s => s.classList.add("out"));
      await wait(450);
    }
  })().catch(e => { if (e === me) return; console.error(e); playing = 0; clear(); });
}

/* ---------- start ---------- */
const start = document.getElementById(location.hash.slice(1));
fit();
if (start?.classList.contains("cell")) show(MAP, start);
else show(start?.classList.contains("frame") ? start : main[+(/^#s(\d+)$/.exec(location.hash)?.[1] || 1) - 1] || main[0]);
addEventListener("DOMContentLoaded", () => { boot(); demos.forEach(f => f()); brew(); });
