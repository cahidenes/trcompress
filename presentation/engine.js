// Tokenizers, arithmetic coder and model runner. Runs inside a Web Worker (and in Node for tests).
const utf8 = new TextEncoder(), BYTE2CH = [], CH2BYTE = {};
{ // GPT-2's printable stand-ins for the 256 byte values
  let n = 0;
  for (let b = 0; b < 256; b++) {
    const ok = (b >= 33 && b <= 126) || (b >= 161 && b <= 172) || b >= 174;
    BYTE2CH[b] = String.fromCharCode(ok ? b : 256 + n++);
    CH2BYTE[BYTE2CH[b]] = b;
  }
}

class Tokenizer {
  constructor(d) {
    this.kind = d.kind; this.vocab = d.vocab; this.bos = d.bos; this.size = d.vocab.length;
    this.id = new Map(d.vocab.map((s, i) => [s, i]));
    this.re = new RegExp(d.regex, "gu");
    const [a, b, c] = d.merges;
    this.merged = c; this.rank = new Map();
    for (let i = 0; i < a.length; i++) this.rank.set(a[i] * 262144 + b[i], i);
    const esc = d.added.map(i => d.vocab[i]).sort((x, y) => y.length - x.length).map(s => s.replace(/[.*+?^${}()|[\]\\/]/g, "\\$&"));
    this.added = esc.length ? new RegExp("(" + esc.join("|") + ")", "u") : null;
  }
  bpe(ids) {
    for (;;) {
      let best = Infinity, at = -1;
      for (let i = 0; i + 1 < ids.length; i++) {
        const r = this.rank.get(ids[i] * 262144 + ids[i + 1]);
        if (r < best) { best = r; at = i; }
      }
      if (at < 0) return ids;
      ids.splice(at, 2, this.merged[best]);
    }
  }
  encode(text) {
    const out = [];
    if (this.kind === "bytes") {
      for (const m of text.match(this.re) || []) out.push(...this.bpe([...utf8.encode(m)].map(b => this.id.get(BYTE2CH[b]))));
      return out;
    }
    for (const part of this.added ? text.split(this.added) : [text]) {
      if (!part) continue;
      if (this.added && this.added.test(part) && this.id.has(part)) { out.push(this.id.get(part)); continue; }
      const ids = [];
      for (const ch of part.replaceAll(" ", "▁")) {
        if (this.id.has(ch)) ids.push(this.id.get(ch));
        else for (const b of utf8.encode(ch)) ids.push(this.id.get(`<0x${b.toString(16).toUpperCase().padStart(2, "0")}>`));
      }
      out.push(...this.bpe(ids));
    }
    return out;
  }
  bytes(id) {
    const s = this.vocab[id];
    if (this.kind === "bytes") return Uint8Array.from([...s].map(c => CH2BYTE[c] ?? 63));
    const m = /^<0x([0-9A-F]{2})>$/.exec(s);
    return m ? Uint8Array.of(parseInt(m[1], 16)) : utf8.encode(s.replaceAll("▁", " "));
  }
  // Printable form; a token holding only part of a character is shown as hex bytes, e.g. ‹C5›.
  show(id) {
    const b = this.bytes(id);
    try { return new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(b); }
    catch { return [...b].map(x => (x < 128 ? String.fromCharCode(x) : `‹${x.toString(16).toUpperCase()}›`)).join(""); }
  }
}

// Integer arithmetic coder (Witten-Neal-Cleary) with 48-bit registers. Every bit is credited to
// the token being coded when that bit became certain.
const TOP = 1n << 48n, HALF = TOP >> 1n, QTR = TOP >> 2n, FREQ = 2 ** 30;
class Encoder {
  constructor() { this.lo = 0n; this.hi = TOP - 1n; this.pend = 0; }
  bit(b) { this.buf += b + (b ? "0" : "1").repeat(this.pend); this.pend = 0; }
  encode(cumLo, freq, total) {
    this.buf = "";
    const r = this.hi - this.lo + 1n, t = BigInt(total);
    this.hi = this.lo + r * BigInt(cumLo + freq) / t - 1n;
    this.lo += r * BigInt(cumLo) / t;
    for (;;) {
      if (this.hi < HALF) this.bit(0);
      else if (this.lo >= HALF) { this.bit(1); this.lo -= HALF; this.hi -= HALF; }
      else if (this.lo >= QTR && this.hi < 3n * QTR) { this.pend++; this.lo -= QTR; this.hi -= QTR; }
      else break;
      this.lo *= 2n; this.hi = this.hi * 2n + 1n;
    }
    return this.buf;
  }
  finish() { this.buf = ""; this.pend++; this.bit(this.lo < QTR ? 0 : 1); return this.buf; }
}
class Decoder {
  constructor(bits) { this.bits = bits; this.pos = 0; this.lo = 0n; this.hi = TOP - 1n; this.v = 0n; for (let i = 0; i < 48; i++) this.v = this.v * 2n + this.next(); }
  next() { return this.bits[this.pos++] === "1" ? 1n : 0n; }
  decode(freqs, total) {
    const r = this.hi - this.lo + 1n, t = BigInt(total), target = Number(((this.v - this.lo + 1n) * t - 1n) / r);
    let c = 0, i = 0;
    while (c + freqs[i] <= target) c += freqs[i++];
    this.hi = this.lo + r * BigInt(c + freqs[i]) / t - 1n;
    this.lo += r * BigInt(c) / t;
    for (;;) {
      if (this.hi < HALF) { /* shift only */ }
      else if (this.lo >= HALF) { this.lo -= HALF; this.hi -= HALF; this.v -= HALF; }
      else if (this.lo >= QTR && this.hi < 3n * QTR) { this.lo -= QTR; this.hi -= QTR; this.v -= QTR; }
      else return i;
      this.lo *= 2n; this.hi = this.hi * 2n + 1n; this.v = this.v * 2n + this.next();
    }
  }
}

function softmax(logits, off, V) {
  let m = -Infinity, sum = 0;
  for (let i = 0; i < V; i++) if (logits[off + i] > m) m = logits[off + i];
  const p = new Float64Array(V);
  for (let i = 0; i < V; i++) sum += p[i] = Math.exp(logits[off + i] - m);
  for (let i = 0; i < V; i++) p[i] /= sum;
  return p;
}
function toFreqs(p) {
  const f = new Uint32Array(p.length), room = FREQ - p.length;
  let total = 0;
  for (let i = 0; i < p.length; i++) total += f[i] = 1 + Math.floor(p[i] * room);
  return [f, total];
}

// Predict and code every token. `forward(ids)` returns logits [T, V] for input ids. Models without a
// start token have nothing to predict the first token from, so it is coded with equal odds.
async function run(tok, forward, text, { k = 8, check = false } = {}) {
  const ids = tok.encode(text), V = tok.size, enc = new Encoder(), tokens = [], tables = [];
  if (!ids.length) return { tokens, bits: 0, bytes: 0 };
  const hasBos = tok.bos != null, input = hasBos ? [tok.bos, ...ids.slice(0, -1)] : ids.slice(0, -1);
  const logits = input.length ? await forward(input) : null;
  for (let i = 0; i < ids.length; i++) {
    const row = hasBos ? i : i - 1, cold = row < 0, id = ids[i];
    const p = cold ? new Float64Array(V).fill(1 / V) : softmax(logits, row * V, V);
    const [f, total] = cold ? [new Uint32Array(V).fill(1), V] : toFreqs(p);
    let lo = 0, rank = 1;
    for (let j = 0; j < V; j++) { if (j < id) lo += f[j]; if (p[j] > p[id]) rank++; }
    const top = [];
    if (!cold) for (let j = 0; j < V; j++) {
      if (top.length < k || p[j] > top[top.length - 1][1]) { top.push([j, p[j]]); top.sort((a, b) => b[1] - a[1]); if (top.length > k) top.pop(); }
    }
    const out = enc.encode(lo, f[id], total);
    if (check) tables.push([f, total]);
    tokens.push({ id, n: tok.bytes ? tok.bytes(id).length : 0, s: tok.show(id), p: p[id], cost: -Math.log2(f[id] / total), rank, cold, out, top: top.map(([j, q]) => ({ s: tok.show(j), p: q, hit: j === id })) });
  }
  tokens[tokens.length - 1].out += enc.finish();
  const stream = tokens.map(t => t.out).join(""), res = { tokens, bits: stream.length, bytes: utf8.encode(text).length };
  if (check) { const d = new Decoder(stream); res.ok = tables.every(([f, t], i) => d.decode(f, t) === ids[i]); }
  return res;
}

// Random bits read as a compressed file: decoding them gives a random text, as likely as the model thinks it is.
// Every start is a hidden line break. Texts end with a sentence; ones that are too long, mostly symbols, or about
// touchy subjects are thrown away and new bits are drawn.
const TOUCHY = /bet(?!\p{L})|güncel adres|(para|bonus) yatır|gavur|şizofren|sik(iş|er|tir|im)|sex|seks|porn|escort|erotik|orospu|fahişe|pezevenk|yarra[kğ]|(?<!\p{L})göt(?!ür)|(?<!\p{L})am(ı|cık)(?!\p{L})|(?<!\p{L})meme(?!l)|vajina|penis|çıplak|tecavüz|taciz|istismar|cinsel|intihar|öldür|katlia|soykırım|cinayet|ceset|terör|pkk|ypg|fetö|gülen|işid|bomba|şehit|savaş|ermeni|kürt|yahudi|israil|suriyeli|mülteci|siyon|allah|peygamber|kuran|erdoğan|kılıçdar|imamoğlu|bahçeli|demirtaş|atatürk|akp|chp|mhp|hdp|darbe|parti|bahis|casino|kumar|bonus|https?|www/iu;
async function dream(tok, forward, { draw = n => [...crypto.getRandomValues(new Uint8Array(n))].map(x => x & 1).join(""), min = 12, max = 30, room = 190 } = {}) {
  const V = tok.size, start = tok.encode("\n"), ban = [];
  for (let i = 0; i < V; i++) if (tok.vocab[i] === "<|endoftext|>" || tok.vocab[i].includes("Ċ")) ban.push(i);
  for (let tries = 0; ; tries++) {
    const bits = draw(1200), dec = new Decoder(bits), enc = new Encoder(), ids = [], tokens = [];
    let text = "", done = false;
    while (!done && ids.length < max) {
      const logits = await forward([...start, ...ids]), p = softmax(logits, logits.length - V, V);
      for (const i of ban) p[i] = 0;
      const [f, total] = toFreqs(p), id = dec.decode(f, total);
      let lo = 0;
      for (let j = 0; j < id; j++) lo += f[j];
      tokens.push({ id, s: tok.show(id), n: tok.bytes(id).length, out: enc.encode(lo, f[id], total) });
      ids.push(id);
      text = new TextDecoder().decode(Uint8Array.from(ids.flatMap(i => [...tok.bytes(i)])));
      done = ids.length >= min && /[^\d\s.][.!?]["”’']?$/.test(text);
      if (tries < 12 && (TOUCHY.test(text.toLocaleLowerCase("tr")) || tokens.reduce((a, t) => a + t.out.length, 0) > room)) break;
    }
    // End with as many of the random bits as it takes to leave no other text possible.
    let n = tokens.reduce((a, t) => a + t.out.length, 0), v = 0n, m = 0;
    const from = n;
    do { v = v * 2n + BigInt(bits[n++]); if (!m++) n += enc.pend; } while (v << BigInt(48 - m) < enc.lo || (v + 1n << BigInt(48 - m)) - 1n > enc.hi);
    tokens[tokens.length - 1].out += bits.slice(from, n);
    const letters = (text.match(/[\p{L}\s]/gu) || []).length / text.length;
    if (tries < 12 && (!done || n > room || letters < .85 || text.includes("\uFFFD") || TOUCHY.test(text.toLocaleLowerCase("tr")))) continue;
    return { tokens, bits: bits.slice(0, n), text, tries };
  }
}

const unzip = async bytes => new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
function b64(parts) { // base64 strings (each a multiple of 4 characters) -> one Uint8Array
  const size = parts.reduce((n, s) => n + s.length * 3 / 4 - (s.endsWith("==") ? 2 : s.endsWith("=") ? 1 : 0), 0), out = new Uint8Array(size);
  let at = 0;
  for (let i = 0; i < parts.length; i++) {
    const bin = atob(parts[i]);
    parts[i] = null;
    for (let j = 0; j < bin.length; j++) out[at++] = bin.charCodeAt(j);
  }
  return out;
}

if (typeof WorkerGlobalScope !== "undefined") {
  let ort, chain = Promise.resolve();
  const toks = {}, nets = {};
  const forward = name => async ids => (await nets[name].run({ ids: new ort.Tensor("int64", BigInt64Array.from(ids, BigInt), [ids.length]) })).logits.data;
  const jobs = {
    // On file:// pages Chrome allows neither module workers nor imports of the page's blob URLs, but a
    // classic worker may import a blob URL it made itself.
    async runtime({ code, wasm }) {
      ort = await import(URL.createObjectURL(new Blob(code, { type: "text/javascript" })));
      ort.env.wasm.numThreads = 1;
      ort.env.wasm.wasmBinary = await unzip(b64(wasm));
      ort.env.logLevel = "error";
    },
    async tokenizer({ name, data }) { toks[name] = new Tokenizer(JSON.parse(new TextDecoder().decode(await unzip(b64(data))))); },
    async model({ name, data }) { nets[name] = await ort.InferenceSession.create(b64(data), { executionProviders: ["wasm"] }); },
    async encode({ name, text }) { const t = toks[name]; return t.encode(text).map(id => ({ id, s: t.show(id) })); },
    // GPT-2 was trained with <|endoftext|> between texts, so given as `start` it lets the first token be predicted too.
    run: ({ name, text, start }) => run(start ? Object.create(toks[name], { bos: { value: toks[name].id.get(start) } }) : toks[name], forward(name), text),
  };
  const turn = f => { const p = chain.then(f); chain = p.catch(() => {}); return p; };
  // A dream takes seconds, so it queues for each token on its own and the demos can cut in between.
  // The timeout matters: without it the worker never gets to read new messages while a dream runs.
  const start = (job, arg) => job === "dream" ? dream(toks[arg.name], async ids => { await new Promise(r => setTimeout(r)); return turn(() => forward(arg.name)(ids)); }) : turn(() => jobs[job](arg));
  self.onmessage = ({ data: { n, job, arg } }) => start(job, arg).then(ok => self.postMessage({ n, ok }), e => self.postMessage({ n, err: String(e && e.message || e) }));
} else if (typeof module !== "undefined") module.exports = { Tokenizer, Encoder, Decoder, run, dream };
