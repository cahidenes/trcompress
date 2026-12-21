"""Build the JSON files behind the report page from results/*.csv (4-bit NF4 rows only).

Gemma4-E4B is left out (NF4 breaks it, see results/analysis.md).
Usage: python bench/report_data.py OUTDIR
"""
import json
import sys
from itertools import combinations
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RES, OUT = ROOT / "results", Path(sys.argv[1])
TR = ["wiki_tr", "wiki_tr_new", "lit_tr", "talk_tr", "flores_tr"]
# Published after every model's weights were uploaded (bench/fetch_unseen.py).
NEW = ["wiki_tr_dec", "talk_tr_dec", "parl_tr_dec", "law_tr_dec", "news_tr_dec"]
DROP = {"Gemma4-E4B"}


def put(name, df, inputs):
    rows = json.loads(df.to_json(orient="records", double_precision=5))
    meta = [{"label": "bench/report_data.py", "value": Path(__file__).read_text(), "type": "code", "lang": "python"},
            {"label": "Input", "value": inputs}]
    (OUT / f"{name}.json").write_text(json.dumps({"rows": rows, "meta": meta}, ensure_ascii=False))
    print(name, df.shape)


# One row per model: ideal bits/byte (cold 512-token chunks), tokenizer fit, codec speed.
e = pd.read_csv(RES / "entropy.csv")
e = e[(e["dtype"] == "nf4") & ~e.model.isin(DROP) & (e.chunk_len == 512)]
cold = e[e.context.fillna(0) == 0]
m = cold.pivot_table(index=["model", "group", "params_m"], columns="dataset", values="bits_per_byte").reset_index()
m["tr_avg"] = m[TR].mean(axis=1)
m["new_avg"] = m[NEW].mean(axis=1)
m["en_avg"] = m[["wiki_en", "flores_en"]].mean(axis=1)
m["new_gap_pct"] = 100 * (m.wiki_tr_new / m.wiki_tr - 1)
bits = cold.pivot_table(index="model", columns="dataset", values="total_bits")
m["tr_en_bits"] = m.model.map(bits.flores_tr / bits.flores_en)
m["params_b"] = m.params_m / 1000
t = pd.read_csv(RES / "tokenizers.csv")
t = t[t.dataset == "flores_tr"].set_index("tokenizer")
# The two base models were not in the tokenizer run; their tokenizers are identical to the adapted
# models' (checked in bench/adaptation.py).
for b_, a_ in {"Llama3-8B": "TR-Llama-8B", "Gemma2-9B": "TR-Gemma-9B"}.items():
    t.loc[b_] = t.loc[a_]
m["tokens_per_word"], m["bytes_per_token"] = m.model.map(t.fertility), m.model.map(t.bytes_per_token)

# Codec: 64 KB samples, arithmetic coding, no context; batch 32 where it was measured, else 8.
c = pd.read_csv(RES / "codec.csv")
extra = pd.DataFrame([json.loads(x) for x in (RES / "codec_batch32.jsonl").read_text().splitlines()])
every = pd.concat([c, extra], ignore_index=True)
every = every[(every["dtype"] == "nf4") & ~every.model.isin(DROP) & (every.bytes < 70000) & (every.context.fillna(0) == 0)]
assert every.roundtrip_ok.all()
ac = every[every.coder == "ac"].drop_duplicates(["model", "dataset", "batch"], keep="last")
best = ac.sort_values("batch").drop_duplicates(["model", "dataset"], keep="last")
cols = ["model", "group", "dataset", "batch", "bits_per_byte", "compress_kBps", "decompress_kBps", "tokens_per_s", "peak_vram_mb"]
base = pd.read_csv(RES / "baselines.csv")
b64 = base[(base.size_kb == 64)].rename(columns={"method": "model"}).assign(group="classic")
b64.loc[b64.model.str.startswith("ts_zip"), "group"] = "english"
codec = pd.concat([best[cols], b64[[x for x in cols if x in b64]]], ignore_index=True)
codec = codec[codec.dataset.isin([*TR, *NEW, "wiki_en", "wiki_en_dec"])]


def mean_over(sets):
    return codec[codec.dataset.isin(sets)].groupby(["model", "group"]).agg(
        n=("dataset", "size"), batch=("batch", "max"), bits_per_byte=("bits_per_byte", "mean"),
        compress_kBps=("compress_kBps", "mean"), decompress_kBps=("decompress_kBps", "mean"),
        tokens_per_s=("tokens_per_s", "mean"), peak_vram_mb=("peak_vram_mb", "max")).reset_index()


avg, navg = mean_over(TR), mean_over(NEW)
assert (avg.n == 5).all(), avg[avg.n != 5]
navg = navg[navg.n == 5]  # some classical compressors have no 64 KB row for one new set
assert set(navg.model) >= set(m.model)
codec = pd.concat([avg.drop(columns="n").assign(dataset="tr_avg"), navg.drop(columns="n").assign(dataset="new_avg"),
                   codec], ignore_index=True)
codec["minutes_per_mb"] = 1024 / codec.compress_kBps / 60
a = avg.set_index("model")
m["codec_kBps"], m["batch"], m["vram_gb"] = m.model.map(a.compress_kBps), m.model.map(a.batch), m.model.map(a.peak_vram_mb) / 1024
put("models", m.sort_values("tr_avg"), "results/entropy.csv, tokenizers.csv, codec.csv, codec_batch32.jsonl")
put("codec", codec, "results/codec.csv, codec_batch32.jsonl, baselines.csv")

# Same model, same text, two batch sizes.
bt = ac[ac.dataset.isin(TR)].groupby(["model", "batch"]).compress_kBps.agg(["mean", "size"]).reset_index()
bt = bt[bt["size"] == 5].pivot(index="model", columns="batch", values="mean").dropna().reset_index()
bt.columns = ["model", "kBps_batch8", "kBps_batch32"]
bt["speedup"] = bt.kBps_batch32 / bt.kBps_batch8
put("batch", bt, "results/codec_batch32.jsonl, codec.csv")

# Coders on identical samples.
k = every[every.dataset.isin(["wiki_tr", "flores_tr"])].drop_duplicates(["model", "dataset", "batch", "coder"], keep="last")
k = k.pivot_table(index=["model", "dataset", "batch"], columns="coder", values=["bits_per_byte", "compress_kBps"]).dropna()
put("coders", pd.DataFrame([{"coder": n, "extra_bits_pct": 100 * (k.bits_per_byte[n] / k.bits_per_byte["ac"] - 1).median(),
     "speed_ratio": (k.compress_kBps[n] / k.compress_kBps["ac"]).median(), "pairs": len(k)} for n in ["ac", "rank-xz", "rank-zlib"]]),
    "results/codec.csv")

# Context sweep.
x = e[e.context.fillna(0) > 0][["model", "group", "dataset", "context", "bits_per_byte"]]
x = x[x.dataset.isin(TR + NEW)]
z = cold[cold.model.isin(x.model) & cold.dataset.isin(TR + NEW)][["model", "group", "dataset", "bits_per_byte"]].assign(context=0)
x = pd.concat([z, x], ignore_index=True)
for name, sets in (("tr_avg", TR), ("new_avg", NEW)):
    xa = x[x.dataset.isin(sets)].groupby(["model", "group", "context"]).bits_per_byte.agg(["mean", "size"]).reset_index()
    assert (xa["size"] == 5).all()
    x = pd.concat([x, xa.rename(columns={"mean": "bits_per_byte"}).drop(columns="size").assign(dataset=name)], ignore_index=True)
x["context"] = x.context.astype(int)
put("context", x, "results/entropy.csv")

# Adapted model vs its base. The new sets are only in the paired tests, which store base minus adapted.
ad = pd.read_csv(RES / "adaptation.csv")
extra = []
for k_, file in ((0, "paired_tests.csv"), (1536, "paired_tests_K1536.csv")):
    w = pd.read_csv(RES / file)
    for base_, tr_ in (("Llama3-8B", "TR-Llama-8B"), ("Gemma2-9B", "TR-Gemma-9B")):
        w_ = w[(w.model_a == base_) & (w.model_b == tr_) & w.dataset.isin([*NEW, "wiki_en_dec"])]
        extra.append(pd.DataFrame({"adapted": tr_, "base": base_, "dataset": w_.dataset, "context": k_, "bpb_base": w_.bpb_a,
            "bpb_adapted": w_.bpb_b, "change_pct": 100 * (w_.bpb_b / w_.bpb_a - 1), "ci95_lo_pct": -100 * w_.ci95_hi / w_.bpb_a,
            "ci95_hi_pct": -100 * w_.ci95_lo / w_.bpb_a, "p_value": w_.p_value}))
ad = pd.concat([ad, *extra], ignore_index=True)
assert not ad.duplicated(["adapted", "dataset", "context"]).any()
put("adaptation", ad, "results/adaptation.csv, paired_tests.csv, paired_tests_K1536.csv")
q = pd.read_csv(RES / "adaptation_categories.csv")
q = q[(q.context == 0) & q.dataset.isin(TR)].groupby(["adapted", "category"]).saving_pct.mean().reset_index()
q["change_pct"] = -q.saving_pct
put("wordtypes", q, "results/adaptation_categories.csv (mean of five Turkish sets)")
f = base[base.full].copy()
f = f.pivot_table(index="method", columns="dataset", values="bits_per_byte").reset_index()
f["tr_avg"], f["new_avg"] = f[TR].mean(axis=1), f[NEW].mean(axis=1, skipna=False)
f["compress_kBps"] = f.method.map(base[base.full & base.dataset.isin(TR)].groupby("method").compress_kBps.mean())
put("baselines", f.sort_values("tr_avg"), "results/baselines.csv, whole files")
u = pd.read_csv(RES / "codec_cpu1.csv")
u = u[(u.phase == "solo") & (u.coder == "ac")][["model", "group", "params_m", "compress_kBps", "bits_per_byte"]].rename(columns={"compress_kBps": "cpu_kBps"})
g = c[(c.dataset == "wiki_tr") & (c.coder == "ac") & (c["dtype"] == "nf4") & (c.bytes < 70000)].set_index("model").compress_kBps
u["gpu_kBps"] = u.model.map(g[~g.index.duplicated()])
u["gpu_times"] = u.gpu_kBps / u.cpu_kBps
put("cpu", u.sort_values("cpu_kBps", ascending=False), "results/codec_cpu1.csv (fp32, one core), codec.csv (4-bit, GPU)")
put("probe", pd.read_csv(RES / "nf4_probe.csv")[["variant", "dataset", "bits_per_byte", "top1_pct"]], "results/nf4_probe.csv")

# The two presets on whole files (bench/preset_runs.sh). TR-Gemma-9B has no room for 32 streams.
w = c[(c["dtype"] == "nf4") & (c.coder == "ac") & (c.chunk_len == 512) & (c.bytes > 70000) & c.dataset.isin(TR + NEW)]
fast = (w.context == 512) & (w.batch == w.model.map(lambda n: 16 if n == "TR-Gemma-9B" else 32))
small = (w.context == 1536) & (w.batch == 8)
w = pd.concat([w[fast].assign(preset="Fast"), w[small].assign(preset="Small")])
assert len(w) == 80 and w.roundtrip_ok.all() and not w.duplicated(["model", "preset", "dataset"]).any()
key = ["model", "group", "preset", "batch", "context"]
ps = w.pivot_table(index=key, columns="dataset", values="bits_per_byte").reset_index()
ps["tr_avg"], ps["new_avg"] = ps[TR].mean(axis=1), ps[NEW].mean(axis=1)
ps = ps.merge(w.groupby(key).agg(compress_kBps=("compress_kBps", "mean"), decompress_kBps=("decompress_kBps", "mean"),
    vram_gb=("peak_vram_mb", lambda v: v.max() / 1024), overhead_pct=("coding_overhead_pct", "median"),
    overhead_max_pct=("coding_overhead_pct", "max")).reset_index(), on=key)
ps["minutes_per_mb"] = 1024 / ps.compress_kBps / 60
ps["id"] = ps.model + " " + ps.preset
put("presets", ps.sort_values(["preset", "new_avg"]), "results/codec.csv, whole files")

# Single numbers quoted in the report's text.
mi, av = m.set_index("model"), avg.set_index("model")
ctx = x[(x.context == 1536) & (x.dataset == "tr_avg")].set_index("model").bits_per_byte
big = m[m.params_b >= 7]
F = {}
for g_ in ["turkish", "multilingual"]:
    F[f"big_{g_}_mean"] = big[big.group == g_].tr_avg.mean()
    F[f"big_{g_}_n"] = int((big.group == g_).sum())
    F[f"big_{g_}_en"] = big[big.group == g_].en_avg.mean()
F["big_turkish_diff_pct"] = 100 * (F["big_turkish_mean"] / F["big_multilingual_mean"] - 1)
ng = big[(big.group == "multilingual") & (big.model != "Granite4.1-8B")].tr_avg.mean()
F["big_diff_no_granite_pct"] = 100 * (F["big_turkish_mean"] / ng - 1)
mid = m[m.params_b.between(1.5, 3.1) & (m.group == "multilingual")].sort_values("tr_avg").iloc[0]
F["kumru_vs_mid_pct"] = 100 * (mi.tr_avg["Kumru-2B"] / mid.tr_avg - 1)
print("best 1.5-3.1B multilingual:", mid.model, mid.tr_avg)
sm = m[m.params_b.between(0.1, 0.5) & (m.group == "multilingual")].sort_values("tr_avg").iloc[0]
F["gpt2_vs_small_pct"] = 100 * (mi.tr_avg["TR-GPT2-124M"] / sm.tr_avg - 1)
print("best small multilingual:", sm.model, sm.tr_avg)
F["paq_over_best_llm"] = av.bits_per_byte["paq8px -9L"] / av[av.group.isin(["turkish", "multilingual"])].bits_per_byte.min()
F["ppmd_speed_over_kumru"] = av.compress_kBps["ppmd o6"] / av.compress_kBps["Kumru-2B"]
F["kumru_speed_over_euro"] = av.compress_kBps["Kumru-2B"] / av.compress_kBps["EuroLLM1.5-9B"]
F["kumru_bits_over_euro_pct"] = 100 * (av.bits_per_byte["Kumru-2B"] / av.bits_per_byte["EuroLLM1.5-9B"] - 1)
F["min_per_mb_kumru"], F["min_per_mb_euro"] = (1024 / 60 / av.compress_kBps[k_] for k_ in ["Kumru-2B", "EuroLLM1.5-9B"])
F["ctx_gain_min_pct"], F["ctx_gain_max_pct"] = (lambda s: (s.min(), s.max()))(100 * (1 - ctx / mi.tr_avg[ctx.index]))
F["fertility_r"] = m.tokens_per_word.corr(m.flores_tr)
F["fertility_r_2b"] = m[m.params_b >= 2].tokens_per_word.corr(m[m.params_b >= 2].flores_tr)
F["gpu_over_cpu_min"], F["gpu_over_cpu_max"] = u.gpu_times.min(), u.gpu_times.max()
F["overhead_median_pct"] = ac.coding_overhead_pct.median()
# Old against new text.
old_, new_ = mi.tr_avg, mi.new_avg
F["unseen_rho"] = old_.rank().corr(new_.rank())
pairs = list(combinations(mi.index, 2))
F["unseen_swaps"], F["unseen_pairs"] = sum((old_[i] - old_[j]) * (new_[i] - new_[j]) < 0 for i, j in pairs), len(pairs)
nv = navg.set_index("model").bits_per_byte
F["paq_new_drop_pct"] = 100 * (1 - nv["paq8px -9L"] / av.bits_per_byte["paq8px -9L"])
F["paq_over_best_llm_new"] = nv["paq8px -9L"] / nv[mi.index].min()
nc = x[(x.context == 1536) & (x.dataset == "new_avg")].set_index("model").bits_per_byte
g_ = 100 * (1 - nc / new_[nc.index])
F["ctx_gain_new_min_pct"], F["ctx_gain_new_max_pct"] = g_.min(), g_.max()
s_ = 100 * (mi.wiki_tr_dec / mi.wiki_tr - 1)
F["euro_dec_change_pct"], F["median_dec_change_pct"] = s_["EuroLLM1.5-9B"], s_.median()
F["kumru_vs_mid_new_pct"] = 100 * (new_["Kumru-2B"] / new_[mid.model] - 1)
b16 = pd.read_csv(RES / "entropy.csv")
b16 = b16[(b16.model == "Gemma4-E4B") & (b16["dtype"] == "bfloat16") & (b16.chunk_len == 512) & (b16.context.fillna(0) == 0)]
b16 = b16.drop_duplicates("dataset", keep="last").set_index("dataset").bits_per_byte
F["e4b_bf16_old"], F["e4b_bf16_new"] = b16[TR].mean(), b16[NEW].mean()
pi = ps.set_index(["preset", "model"])
pf, pl = pi.loc["Fast"], pi.loc["Small"]
both = lambda t: t[["tr_avg", "new_avg"]].mean(axis=1)
save = 100 * (1 - both(pl) / both(pf))
F["preset_save_min_pct"], F["preset_save_max_pct"] = save.min(), save.max()
slow = (pf.compress_kBps / pl.compress_kBps)
F["preset_speed_min"], F["preset_speed_max"] = slow.min(), slow.max()
full = f.set_index("method").loc["paq8px -9L"]
F["paq_over_small_old"], F["paq_over_small_new"] = full.tr_avg / pl.tr_avg.min(), full.new_avg / pl.new_avg.min()
F["n_models"], F["n_roundtrips"] = len(m), len(every)
put("facts", pd.DataFrame([{"key": k_, "value": float(v_)} for k_, v_ in F.items()]), "the rows of the other files")
