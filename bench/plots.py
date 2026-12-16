"""Build report figures (results/fig/*.png) and markdown tables (results/tables.md) from CSVs.

Usage: python bench/plots.py
Every section is skipped if its input CSV does not exist yet.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
FIG = RES / "fig"

# Validated categorical slots 1-3 (all-pairs safe) + neutral gray for classic baselines.
COLOR = {"turkish": "#257de0", "multilingual": "#f47230", "english": "#00b894", "classic": "#8a8a8a"}
MARKER = {"turkish": "o", "multilingual": "s", "english": "^", "classic": "D"}
NAME = {"turkish": "Turkish-specific", "multilingual": "Multilingual", "english": "English-centric",
        "classic": "Classic compressor"}
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 150, "savefig.bbox": "tight", "font.size": 9, "axes.titlesize": 10,
    "axes.edgecolor": MUTED, "axes.labelcolor": TEXT, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
})

tables: list[str] = []

# One precision per model, so figures/tables never mix or average dtypes: the 4-bit run where
# there is one (the current lineup), else bf16, else fp32 (the previous lineup).
# "nf4-skip" = nf4 with a few sensitive modules kept in bf16 (registry Entry.nf4_skip).
DTYPE_PREF = ["nf4-skip", "nf4", "bfloat16", "float32"]
# nf4 measurably breaks these (Gemma4-E4B: 1.30 vs 0.77 bits/byte on wiki_tr in bf16; no partial
# 4-bit setup gets within 10%, results/nf4_probe.csv). The study is about 4-bit models, so they
# are left out of figures and tables; their rows stay in the CSVs for the record.
NF4_BROKEN = {"Gemma4-E4B"}


# Published after the last weight upload of every model (bench/fetch_unseen.py): cannot be memorized.
UNSEEN_TR = ["wiki_tr_dec", "news_tr_dec", "parl_tr_dec", "law_tr_dec", "talk_tr_dec"]


def primary(df: pd.DataFrame) -> pd.DataFrame:
    """Keep each model's rows in its reported dtype only, and only cold-start chunks (context 0:
    the context-carrying runs are analysed separately in bench/context_report.py)."""
    if "context" in df:
        df = df[df.context.fillna(0) == 0]
    if df.empty or "dtype" not in df:
        return df
    have = df.groupby("model").dtype.agg(set)
    pick = {}
    for model, ds in have.items():
        pick[model] = None if model in NF4_BROKEN else next((d for d in DTYPE_PREF if d in ds), None)
    return df[df.dtype == df.model.map(pick)]


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)
    print("wrote", FIG / f"{name}.png")


def legend_groups(ax, groups, loc="best"):
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=COLOR[g], marker=MARKER[g], ls="", ms=7, label=NAME[g]) for g in groups]
    ax.legend(handles=h, loc=loc)


def hbar(ax, labels, values, groups, fmt="{:.0f}"):
    y = np.arange(len(labels))
    ax.barh(y, values, color=[COLOR[g] for g in groups], height=0.7, edgecolor="white", linewidth=1)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    for yi, v in zip(y, values):
        ax.text(v, yi, " " + fmt.format(v), va="center", fontsize=7.5, color=TEXT)


def md_table(title, df, floatfmt=".3f"):
    tables.append(f"\n### {title}\n\n" + df.to_markdown(index=False, floatfmt=floatfmt) + "\n")


# ------------------------------------------------------------------ Layer 1: tokenizers
def tokenizer_figs():
    p, pv = RES / "tokenizers.csv", RES / "tokenizer_vocab.csv"
    if not (p.exists() and pv.exists()):
        return
    d, v = pd.read_csv(p), pd.read_csv(pv)
    uniq = v[v.same_tokenizer_as.isna()].tokenizer
    # which models share each unique tokenizer (for labels)
    shared = v[v.same_tokenizer_as.notna()].groupby("same_tokenizer_as").tokenizer.apply(list).to_dict()

    for ds_tr, ds_en in [("flores_tr", "flores_en")]:
        tr = d[(d.dataset == ds_tr) & d.tokenizer.isin(uniq)].set_index("tokenizer")
        en = d[(d.dataset == ds_en) & d.tokenizer.isin(uniq)].set_index("tokenizer")
        tr = tr.sort_values("tokens_per_1k_words")

        fig, axes = plt.subplots(1, 2, figsize=(10, 5.2), sharey=True, sharex=True)
        hbar(axes[0], tr.index, tr.tokens_per_1k_words, tr.group)
        axes[0].set_title("Turkish: tokens per 1,000 words (FLORES, lower is better)", loc="left")
        hbar(axes[1], tr.index, en.loc[tr.index].tokens_per_1k_words, tr.group)
        axes[1].set_title("English: same content, same tokenizers", loc="left")
        legend_groups(axes[1], ["turkish", "multilingual", "english"], loc="upper center")
        axes[1].get_legend().set_bbox_to_anchor((0.5, -0.08))
        axes[1].get_legend()._ncols = 3
        save(fig, "tok_tokens_per_1k_words")

        fig, ax = plt.subplots(figsize=(6, 5.2))
        r = (tr.tokens / en.loc[tr.index].tokens).sort_values()
        hbar(ax, r.index, r.values, tr.loc[r.index].group, fmt="{:.2f}×")
        ax.axvline(1, color=MUTED, lw=1, ls="--")
        ax.set_title("Turkish token tax: tokens(TR) / tokens(EN) for the same sentences", loc="left")
        save(fig, "tok_tr_en_ratio")

        fig, ax = plt.subplots(figsize=(6, 5.2))
        s = tr.pct_words_split.sort_values()
        hbar(ax, s.index, s.values, tr.loc[s.index].group, fmt="{:.0f}%")
        ax.set_title("% of Turkish words split into 2+ tokens", loc="left")
        save(fig, "tok_pct_words_split")

        t = v[v.same_tokenizer_as.isna()].set_index("tokenizer").loc[tr.index]
        out = pd.DataFrame({
            "tokenizer": tr.index,
            "also used by": [", ".join(shared.get(k, [])) for k in tr.index],
            "group": tr.group.values,
            "vocab": t.vocab_size.values,
            "% vocab w/ TR chars": t.vocab_tr_char_pct.values.round(1),
            "TR tok/1k words": tr.tokens_per_1k_words.values.round(0),
            "EN tok/1k words": en.loc[tr.index].tokens_per_1k_words.values.round(0),
            "TR/EN": (tr.tokens / en.loc[tr.index].tokens).values.round(2),
            "fertility": tr.fertility.values.round(2),
            "% words split": tr.pct_words_split.values.round(1),
            "bytes/token": tr.bytes_per_token.values.round(2),
            "lossless": tr.lossless.values,
        })
        md_table("Layer 1 - tokenizers on FLORES (Turkish unless noted)", out, ".2f")


# ------------------------------------------------------------------ Layer 2: LM statistics
def entropy_figs():
    p = RES / "entropy.csv"
    if not p.exists():
        return
    e = primary(pd.read_csv(p))
    e512 = e[e.chunk_len == 512]

    # scaling: bits/byte vs parameters, one panel per Turkish dataset present
    for fig_name, want in [("lm_scaling", ["flores_tr", "wiki_tr", "wiki_tr_new", "lit_tr", "talk_tr"]),
                           ("lm_scaling_unseen", UNSEEN_TR)]:
        dsets = [x for x in want if x in set(e512.dataset)]
        if not dsets:
            continue
        fig, axes = plt.subplots(1, len(dsets), figsize=(4.2 * len(dsets), 3.6), sharey=True, squeeze=False)
        for ax, ds in zip(axes[0], dsets):
            sub = e512[e512.dataset == ds]
            for g in ["turkish", "multilingual", "english"]:
                s = sub[sub.group == g].sort_values("params_m")
                ax.scatter(s.params_m, s.bits_per_byte, color=COLOR[g], marker=MARKER[g], s=40,
                           edgecolor="white", linewidth=1.5, zorder=3)
                for _, r in s.iterrows():
                    ax.annotate(r.model, (r.params_m, r.bits_per_byte), fontsize=6.5, color=MUTED,
                                xytext=(4, 2), textcoords="offset points")
            ax.set_xscale("log")
            ax.set_xlabel("parameters (millions, log scale)")
            ax.set_title(ds, loc="left")
        axes[0][0].set_ylabel("bits per byte (lower is better)")
        legend_groups(axes[0][-1], ["turkish", "multilingual", "english"], loc="upper right")
        save(fig, fig_name)

    # leaderboard on text no model can have seen
    have = [x for x in UNSEEN_TR if x in set(e512.dataset)]
    if have:
        piv = e512[e512.dataset.isin(have)].pivot_table(index=["model", "group", "params_m"], columns="dataset",
                                                        values="bits_per_byte")[have].dropna()
        piv["mean"] = piv.mean(axis=1)
        md_table("Unseen Turkish text (published after 2026-12-11), bits/byte, chunk 512",
                 piv.sort_values("mean").reset_index(), ".3f")

    # same content in TR vs EN: total bits for FLORES
    if {"flores_tr", "flores_en"} <= set(e512.dataset):
        piv = e512.pivot_table(index=["model", "group", "params_m"], columns="dataset", values="total_bits").reset_index()
        piv = piv.sort_values("flores_tr")
        fig, ax = plt.subplots(figsize=(7, 0.32 * len(piv) + 1))
        y = np.arange(len(piv))
        ax.barh(y - 0.18, piv.flores_tr / 8 / 1024, height=0.36, color=[COLOR[g] for g in piv.group],
                edgecolor="white", label="Turkish")
        ax.barh(y + 0.18, piv.flores_en / 8 / 1024, height=0.36, color="white",
                edgecolor=[COLOR[g] for g in piv.group], linewidth=1.2, hatch="////", label="English")
        ax.set_yticks(y, piv.model)
        ax.invert_yaxis()
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("ideal compressed size (KB) of the same 2,009 FLORES sentences")
        ax.set_title("Same content, two languages: compressed size per model", loc="left")
        ax.legend(loc="lower right")
        save(fig, "lm_tr_vs_en_same_content")

    # where do the bits go: word-initial vs continuation tokens
    for ds in [x for x in ["flores_tr", "wiki_tr"] if x in set(e512.dataset)]:
        s = e512[e512.dataset == ds].sort_values("bits_per_byte")
        fig, ax = plt.subplots(figsize=(7, 0.32 * len(s) + 1))
        y = np.arange(len(s))
        left = np.zeros(len(s))
        shades = {"initial": "#257de0", "cont": "#9cc5f2", "other": "#d0d0d0"}
        lbl = {"initial": "word-initial tokens", "cont": "word-continuation (suffix) tokens",
               "other": "punctuation / whitespace"}
        for k in ["initial", "cont", "other"]:
            ax.barh(y, s[f"{k}_bits_pct"], left=left, height=0.7, color=shades[k], edgecolor="white",
                    linewidth=2, label=lbl[k])
            left += s[f"{k}_bits_pct"].values
        ax.set_yticks(y, s.model)
        ax.invert_yaxis()
        ax.set_xlim(0, 100)
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("% of all bits")
        ax.set_title(f"{ds}: share of coded bits by token kind", loc="left")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
        save(fig, f"lm_bits_by_token_kind_{ds}")

    # top-1 accuracy vs bits/byte
    sub = e512[e512.dataset.isin(["flores_tr", "wiki_tr"])]
    if len(sub):
        md_cols = ["model", "group", "params_m", "dtype", "dataset", "bits_per_byte", "bits_per_char", "bits_per_token",
                   "perplexity", "top1_pct", "top10_pct", "initial_bits_per_tok", "cont_bits_per_tok",
                   "cont_bits_pct", "lossless_tokenizer", "tokens_per_sec"]
        md_table("Layer 2 - model statistics (chunk 512)",
                 sub.sort_values(["dataset", "bits_per_byte"])[md_cols], ".2f")

    # fertility vs bits/byte
    tp = RES / "tokenizers.csv"
    if tp.exists() and "flores_tr" in set(e512.dataset):
        t = pd.read_csv(tp)
        t = t[t.dataset == "flores_tr"][["tokenizer", "fertility"]].rename(columns={"tokenizer": "model"})
        m = e512[e512.dataset == "flores_tr"].merge(t, on="model")
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        for g in ["turkish", "multilingual", "english"]:
            s = m[m.group == g]
            ax.scatter(s.fertility, s.bits_per_byte, s=18 + 6 * np.sqrt(s.params_m), color=COLOR[g],
                       marker=MARKER[g], edgecolor="white", linewidth=1.5, zorder=3, alpha=0.9)
            for _, r in s.iterrows():
                ax.annotate(r.model, (r.fertility, r.bits_per_byte), fontsize=6.5, color=MUTED,
                            xytext=(5, 2), textcoords="offset points")
        ax.set_xlabel("tokenizer fertility on Turkish (tokens per word)")
        ax.set_ylabel("bits per byte")
        ax.set_title("Does a better Turkish tokenizer mean better compression?\n(marker area ~ model size)",
                     loc="left")
        legend_groups(ax, ["turkish", "multilingual", "english"], loc="lower right")
        save(fig, "lm_fertility_vs_bpb")

    # contamination gap
    if {"wiki_tr", "wiki_tr_new"} <= set(e512.dataset):
        piv = e512.pivot_table(index=["model", "group", "dtype"], columns="dataset",
                               values="bits_per_byte").reset_index()
        piv["gap_pct"] = 100 * (piv.wiki_tr_new / piv.wiki_tr - 1)
        md_table("Contamination check - old vs. newly created Turkish Wikipedia articles (bits/byte)",
                 piv[["model", "group", "dtype", "wiki_tr", "wiki_tr_new", "gap_pct"]].sort_values("wiki_tr"), ".3f")

    # chunk length ablation
    if e.chunk_len.nunique() > 1:
        fig, ax = plt.subplots(figsize=(5.5, 3.6))
        sweep_ds = "wiki_tr" if "wiki_tr" in set(e.dataset) else e.dataset.iloc[0]
        for model, s in e[e.dataset == sweep_ds].groupby("model"):
            if s.chunk_len.nunique() < 2:
                continue
            s = s.sort_values("chunk_len")
            g = s.group.iloc[0]
            ax.plot(s.chunk_len, s.bits_per_byte, color=COLOR[g], marker=MARKER[g], lw=2, ms=6)
            ax.annotate(model, (s.chunk_len.iloc[-1], s.bits_per_byte.iloc[-1]), fontsize=7, color=MUTED,
                        xytext=(4, 0), textcoords="offset points")
        ax.set_xscale("log", base=2)
        ax.set_xlabel("chunk length (tokens of context)")
        ax.set_ylabel("bits per byte")
        ax.set_title(f"More context, fewer bits ({sweep_ds})", loc="left")
        save(fig, "lm_chunk_length")


# ------------------------------------------------------------------ Layer 3: codec + baselines
def codec_figs():
    pb, pc = RES / "baselines.csv", RES / "codec.csv"
    if not pb.exists():
        return
    b = pd.read_csv(pb)
    c = pd.read_csv(pc) if pc.exists() else pd.DataFrame()
    # NF4_BROKEN models have no codec rows in their reported dtype, so they drop out here.
    c = c[~c.model.isin(NF4_BROKEN) | (c.dtype != "nf4")] if len(c) else c
    c = primary(c)

    for ds in sorted(set(c.dataset)) if len(c) else []:
        cc = c[(c.dataset == ds)]
        kbs = (cc.bytes / 1024).round().astype(int)
        kb = int(kbs.mode().iloc[0])  # the common sample size (64 KB); drops whole-file runs
        cc = cc[kbs == kb]
        bb = b[(b.dataset == ds) & (b.size_kb == kb)]
        if bb.empty:
            continue
        rows = [{"label": r.method, "group": "classic", "bpb": r.bits_per_byte, "speed": r.compress_kBps,
                 "dspeed": r.decompress_kBps} for r in bb.itertuples()]
        for r in cc[cc.chunk_len == cc.chunk_len.max()].itertuples():
            rows.append({"label": f"{r.model} [{r.coder}]", "group": r.group, "bpb": r.bits_per_byte,
                         "speed": r.compress_kBps, "dspeed": r.decompress_kBps})
        df = pd.DataFrame(rows).sort_values("bpb")
        fig, ax = plt.subplots(figsize=(7, 0.28 * len(df) + 1))
        hbar(ax, df.label, df.bpb, df.group, fmt="{:.2f}")
        ax.set_xlabel("bits per byte (lower is better)")
        ax.set_title(f"{ds}, first {kb} KB: LLM codecs vs. classic compressors", loc="left")
        legend_groups(ax, ["turkish", "multilingual", "english", "classic"], loc="upper right")
        save(fig, f"codec_vs_baselines_{ds}")

        fig, ax = plt.subplots(figsize=(6, 4))
        for g in ["turkish", "multilingual", "english", "classic"]:
            s = df[df.group == g]
            ax.scatter(s.speed, s.bpb, color=COLOR[g], marker=MARKER[g], s=45, edgecolor="white",
                       linewidth=1.5, zorder=3)
            for _, r in s.iterrows():
                ax.annotate(r.label, (r.speed, r.bpb), fontsize=6, color=MUTED, xytext=(4, 2),
                            textcoords="offset points")
        ax.set_xscale("log")
        ax.set_xlabel("compression speed (KB/s, log scale)")
        ax.set_ylabel("bits per byte")
        ax.set_title(f"{ds}: compression ratio vs. speed", loc="left")
        legend_groups(ax, ["turkish", "multilingual", "english", "classic"], loc="upper right")
        save(fig, f"codec_pareto_{ds}")

        md_table(f"Layer 3 - real codec on {ds} (first {kb} KB) vs. classic compressors",
                 df.rename(columns={"speed": "compress KB/s", "dspeed": "decompress KB/s"}), ".3f")

    # classic compressors need warm-up: bpb vs input size
    full = b[b.dataset == "wiki_tr"] if "wiki_tr" in set(b.dataset) else b[b.dataset == b.dataset.iloc[0]]
    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    grays = ["#4d4d4d", "#666666", "#808080", "#999999", "#b3b3b3", "#333333"]
    marks = ["o", "s", "^", "D", "v", "P"]
    for (m, s), col, mk in zip(full.groupby("method"), grays, marks):
        s = s.sort_values("bytes")
        ax.plot(s.bytes / 1024, s.bits_per_byte, color=col, marker=mk, lw=1.5, ms=5, label=m)
    if len(c):
        for (model, coder), s in c[(c.dataset == full.dataset.iloc[0]) & (c.coder == "ac")].groupby(["model", "coder"]):
            g = s.group.iloc[0]
            ax.scatter(s.bytes / 1024, s.bits_per_byte, color=COLOR[g], marker=MARKER[g], s=40, zorder=3)
    ax.set_xscale("log")
    ax.set_xlabel("input size (KB, log scale)")
    ax.set_ylabel("bits per byte")
    ax.set_title(f"Classic compressors improve with input size ({full.dataset.iloc[0]})", loc="left")
    ax.legend(fontsize=7)
    save(fig, "baselines_vs_size")


def main():
    tokenizer_figs()
    entropy_figs()
    codec_figs()
    (RES / "tables.md").write_text("# Result tables\n" + "".join(tables))
    print("wrote", RES / "tables.md")


if __name__ == "__main__":
    sys.exit(main())
