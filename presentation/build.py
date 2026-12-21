"""Assemble presentation.html: one self-contained file with slides, data, fonts and two small LLMs.

  .venv/bin/python presentation/build.py MODELDIR ASSETDIR

MODELDIR: output of build_models.py for gpt2 and trgpt2, and for gemma and bilge (tokenizers only).
ASSETDIR: ort.wasm.bundle.min.mjs + ort-wasm-simd-threaded.wasm (npm onnxruntime-web), poster.jpg, bilge.jpg (site snapshot, 1200x985),
          avatar.jpg (3Blue1Brown channel icon), pi.svg (a pi creature from github.com/3b1b/3Blue1Brown.com),
          sans-{latin,latin-ext}-{400,600,700}.woff2 and mono-{latin,latin-ext}-500.woff2 (IBM Plex).
Numbers come from results/*.csv through bench/report_data.py, plus two measurements made for the slides:
cpu_estimates.jsonl (cpu_estimate.py) and trgpt2_presets.csv (bench/run.py --single on TR-GPT2, 512 context tokens).
"""
import base64
import gzip
import html
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT, M, A = HERE.parent, Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT))
from bench.baselines import COMPRESSORS, bench  # noqa: E402

NEW = {"wiki_tr_dec": "Wikipedia", "talk_tr_dec": "Discussion pages", "parl_tr_dec": "Parliament", "law_tr_dec": "Law", "news_tr_dec": "News"}
OLD = {"wiki_tr": "Wikipedia", "wiki_tr_new": "Wikipedia, recent", "lit_tr": "Literature", "talk_tr": "Discussion pages", "flores_tr": "FLORES"}
ABOUT = {"wiki_tr": "Encyclopedia articles", "wiki_tr_new": "Articles from the last 30 days", "lit_tr": "Literary prose", "talk_tr": "Informal conversation",
         "flores_tr": "Sentences translated from English", "wiki_tr_dec": "Articles created after the models", "talk_tr_dec": "New comments only",
         "parl_tr_dec": "Minutes of the national assembly", "law_tr_dec": "Resmî Gazete, the official gazette", "news_tr_dec": "bianet news and columns"}

with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, ROOT / "bench/report_data.py", tmp], check=True, stdout=subprocess.DEVNULL, cwd=ROOT)
    T = {p.stem: pd.DataFrame(json.loads(p.read_text())["rows"]) for p in Path(tmp).glob("*.json")}
F = T["facts"].set_index("key").value

# Models: ideal size and measured speed, both on the unseen sets.
sp = T["codec"][T["codec"].dataset == "new_avg"].set_index("model")
m = T["models"].sort_values("new_avg")
assert (sp.batch[m.model] == 32).all()
models = [{"model": r.model, "group": r.group, "params": r.params_b, "bpb": r.new_avg, "kbps": sp.compress_kBps[r.model]} for r in m.itertuples()]
b = pd.read_csv(ROOT / "results/baselines.csv")
b = b[b.full & b.dataset.isin(NEW)]
# The fast compressors were not run on wiki_tr_dec; fill that in here (same code, whole file).
text, extra = (ROOT / "data/wiki_tr_dec.txt").read_bytes(), []
for name, (c, d) in COMPRESSORS.items():
    if not ((b.method == name) & (b.dataset == "wiki_tr_dec")).any():
        size, tc, _ = bench(text, c, d)
        extra.append({"method": name, "dataset": "wiki_tr_dec", "bits_per_byte": 8 * size / len(text), "compress_kBps": len(text) / 1024 / tc})
b = pd.concat([b, pd.DataFrame(extra)])
g = b.groupby("method").agg(n=("dataset", "nunique"), bpb=("bits_per_byte", "mean"), kbps=("compress_kBps", "mean"))
assert (g.n == 5).all()
g = g.drop(index=["ts_zip (CPU)", "nncp (CPU)"])  # neural compressors, not classical
classic = [{"model": i.split(" ")[0], "bpb": r.bpb, "kbps": r.kbps} for i, r in g.iterrows()]

ad = T["adaptation"]
ad, adapt = ad[ad.context == 0], []
for a_ in ["TR-Gemma-9B", "TR-Llama-8B"]:
    x = ad[ad.adapted == a_].set_index("dataset")
    names = [(k, "new", v + " (unseen)") for k, v in NEW.items()] + [(k, "old", v) for k, v in OLD.items()] + [("wiki_en_dec", "en", "English Wikipedia")]
    assert (x.p_value[[n[0] for n in names]] < .001).all()
    adapt.append({"adapted": a_, "base": x.base.iloc[0], "rows": [{"name": n, "kind": k, "v": x.change_pct[d], "base": x.bpb_base[d], "adapted": x.bpb_adapted[d]} for d, k, n in names]})
# CPU vs GPU for the best models. They are too slow to time in full on one core, so their CPU speed is estimated.
est = {r["model"]: r["tokens_per_s"] for r in map(json.loads, (HERE / "cpu_estimates.jsonl").read_text().splitlines())}
cpu = [{"model": n, "gpu": sp.compress_kBps[n], "cpu": est[n] * sp.compress_kBps[n] / sp.tokens_per_s[n]} for n in list(m.model[:6])]  # same 32 streams, same texts
# The two presets: whole unseen files.
q, group = T["presets"].set_index(["model", "preset"]), dict(zip(m.model, m.group))
presets = [{"model": n, "bpb": [q.new_avg[n, k] for k in ("Fast", "Small")], "kbps": [q.compress_kBps[n, k] for k in ("Fast", "Small")], "group": group[n]} for n in ("Bilge-9B", "EuroLLM1.5-9B", "Kumru-2B")]
t = pd.read_csv(HERE / "trgpt2_presets.csv")
assert t.roundtrip_ok.all() and (t.context == 512).all()
assert set(t.dataset) == set(NEW) | set(OLD) and len(t) == 20  # like report_data.py: size on the unseen sets, speed over all ten files
t["preset"] = t.batch.map({32: "Fast", 8: "Small"})
presets.append({"model": "TR-GPT2-124M", "group": group["TR-GPT2-124M"], "ctx": 512, "bpb": [t[(t.preset == k) & t.dataset.isin(NEW)].bits_per_byte.mean() for k in ("Fast", "Small")],
                "kbps": [t[t.preset == k].compress_kBps.mean() for k in ("Fast", "Small")]})
presets.sort(key=lambda r: r["bpb"][1])
data = {"models": models, "classic": classic, "adapt": adapt, "cpu": cpu, "presets": presets}

# Static (editable) table rows.
tk = pd.read_csv(ROOT / "results/tokenizers.csv")
tk = tk[tk.dataset.isin(NEW)].groupby("tokenizer").fertility.mean()
rows = [("Bilge", "Bilge-9B", "turkish"), ("TR-GPT2", "TR-GPT2-124M", "turkish"), ("Kumru", "Kumru-2B", "turkish"), ("Gemma3", "Gemma3-270M", "multilingual"), ("Gemma4", "Gemma4-E2B", "multilingual"),
        ("Llama3", "Llama3-8B", "multilingual"), ("Gemma2", "Gemma2-9B", "multilingual"), ("Qwen3.5", "Qwen3.5-9B", "multilingual"), ("Ministral3", "Ministral3-8B", "multilingual")]
rows.sort(key=lambda r: tk[r[1]])
tokrows = "".join(f'<tr class="{c}"><td style="width:150px">{n}</td><td><span class="hb" style="width:{tk[k] / 2.3 * 210:.0f}px"></span></td><td class="num"><b>{tk[k]:.2f}</b></td></tr>' for n, k, c in rows)
sets = lambda d: "<tbody>" + "".join(f'<tr><td>{n}</td><td class="small">{ABOUT[k]}</td><td class="num">{(ROOT / "data" / f"{k}.txt").stat().st_size / 1024:.0f} KB</td></tr>' for k, n in d.items()) + "</tbody>"
co = T["coders"].set_index("coder")
bar = lambda n, v: f'<span>{n}</span><div class="bar classic"><b style="width:{(1 + v / 100) * 480:.0f}px"></b>{100 + v:.0f}%</div>'
coders = "".join(bar(n, co.extra_bits_pct[k]) for n, k in [("Arithmetic coding", "ac"), ("Rank coding + xz", "rank-xz"), ("Rank coding + zlib", "rank-zlib")])
runs = pd.read_csv(ROOT / "results/codec.csv").roundtrip_ok
assert runs.all()
cover = json.loads((HERE / "cover.json").read_text())
box = lambda ts: "".join(f'<span class="tb">{html.escape(t)}</span>' for t in ts)
uri = lambda f, t: f"data:image/{t};base64," + base64.b64encode((A / f).read_bytes()).decode()
# The pi creature goes into the page as SVG, with its pupils (paths 3 and 4) movable: app.js points them at the mouse.
pi = (A / "pi.svg").read_text().strip().split("<path")
assert len(pi) == 7 and all('fill="black"' in x and "M2" in x for x in pi[3:5])
pi = pi[0].replace("<svg", '<svg class="pi" role="img" aria-label="Pi creature"') + "".join(f'<g class="pupil"><path{x.rstrip()}</g>' if i in (2, 3) else "<path" + x for i, x in enumerate(pi[1:]))
sub = {"tokrows": tokrows, "old": sets(OLD), "new": sets(NEW), "coders": coders, "pairs": int(co.pairs["ac"]), "runs": len(runs), "rho": f"{F.unseen_rho:.2f}",
       "over": f"{F.overhead_median_pct:.1f}", "cover": box(cover["tokens"]), "coverbits": box(cover["bits"]), "avatar": uri("avatar.jpg", "jpeg"), "pi": pi}
slides = (HERE / "slides.html").read_text()
for k, v in sub.items():
    assert "{{" + k + "}}" in slides, k
    slides = slides.replace("{{" + k + "}}", str(v))
assert "{{" not in slides

b64 = lambda x: base64.b64encode(x).decode()
fonts = "".join(f'@font-face{{font-family:"Plex {f.title()}";font-weight:{w};src:url(data:font/woff2;base64,{b64((A / f"{f}-{s}-{w}.woff2").read_bytes())}) format("woff2");unicode-range:{u}}}'
                for f, ws in (("sans", (400, 600, 700)), ("mono", (500,))) for w in ws
                for s, u in (("latin-ext", "U+100-2BA,U+1E00-1EFF,U+20A0-20AB"), ("latin", "U+0-FF,U+131,U+152-153,U+2BB-2DC,U+2000-206F,U+20AC,U+2122,U+2190-2193,U+2212")))
ICON = {"prev": "M15 5l-7 7 7 7", "next": "M9 5l7 7-7 7", "grid": "M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z", "full": "M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5",
        "pencil": "M4 20l1-5L16 4l4 4L9 19z"}
TITLE = {"prev": "Previous slide", "next": "Next slide", "grid": "All slides (up arrow)", "full": "Full screen (F)", "pencil": "Edit text"}
ui = "".join(f'<button class="ui" id="{k}" title="{TITLE[k]}" aria-label="{TITLE[k]}"><svg viewBox="0 0 24 24"><path d="{d}"/></svg></button>\n' for k, d in ICON.items())

CHUNK = 6 << 20  # raw bytes per script tag; a multiple of 3 so every piece decodes on its own
out = HERE / "presentation.html"
with open(out, "w", encoding="utf-8") as f:
    f.write(f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Compressing Turkish Text Using LLMs</title>
<style>{fonts}
{(HERE / "style.css").read_text()}</style></head>
<body>
{slides}
{ui}<div id="count" data-live></div>
<div id="bar"><span id="barmsg">Click any outlined text to edit</span><button id="save">Save</button></div>
<div class="tip" id="tip"></div>
<script type="application/json" id="data">{json.dumps(data, ensure_ascii=False)}</script>
<script type="text/plain" id="poster">data:image/jpeg;base64,{b64((A / "poster.jpg").read_bytes())}</script>
<script type="text/plain" id="sitepic">data:image/jpeg;base64,{b64((A / "bilge.jpg").read_bytes())}</script>
<script type="text/plain" id="engine">{(HERE / "engine.js").read_text()}</script>
<script>{(HERE / "app.js").read_text()}</script>
""")

    def blob(name, raw, text=False):
        parts = [raw.decode()] if text else [b64(raw[i:i + CHUNK]) for i in range(0, len(raw), CHUNK)]
        for s in parts:
            assert "</script" not in s.lower()
            f.write(f'<script type="text/plain" data-blob="{name}">{s}</script>\n')

    for n in ("gemma", "bilge", "gpt2", "trgpt2"):
        blob(n + ".tok", (M / f"{n}.tok.gz").read_bytes())
    blob("ort", (A / "ort.wasm.bundle.min.mjs").read_bytes(), text=True)
    blob("wasm", gzip.compress((A / "ort-wasm-simd-threaded.wasm").read_bytes(), 9))
    for n in ("gpt2", "trgpt2"):
        blob(n, (M / f"{n}.onnx").read_bytes())
    f.write("</body>\n</html>\n")
print(out, f"{out.stat().st_size / 1e6:.0f} MB")
