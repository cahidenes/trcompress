"""What does Turkish training add? Each Turkish model that was trained from an existing base
(bench.registry.ADAPTED_FROM) against that base, both in 4-bit NF4, with the same tokenizer.

From per-token dumps (entropy.py --dump) at K=0 and K=1536 and from results/entropy.csv:
  * bits/byte of base and adapted model per dataset, paired 95% CI and p-value over paragraphs
  * forgetting (English), memorization gap (wiki_tr -> wiki_tr_new), gain from context
  * where the gain comes from, by word category (as in word_analysis.py)
Writes results/adaptation.md and results/adaptation.csv.

Usage: python bench/adaptation.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bench.registry import ADAPTED_FROM, by_label  # noqa: E402
from bench.word_analysis import DATA, TOK, categories, paired, word_bits, words_of  # noqa: E402
from trcompress.model import load_tokenizer  # noqa: E402

RES = ROOT / "results"
DS = ["wiki_tr", "wiki_tr_new", "lit_tr", "talk_tr", "flores_tr", "flores_en", "wiki_en"]
CATS = ["first mention", "repeat mention", "capitalized mid-sentence (names)", "long word (>=12 chars)",
        "short word (<=3 chars)", "rare (1x in set)", "common (>=20x in set)", "number", "punct only",
        "has q/w/x (foreign)"]


def dump(model: str, ds: str, k: int) -> Path | None:
    f = sorted(TOK.glob(f"{model}__{ds}__L512_K{k}_nf4*.npz"))
    return f[0] if f else None


def same_tokenizer(a: str, b: str) -> bool:
    ta, tb = load_tokenizer(by_label(a).hf_id), load_tokenizer(by_label(b).hf_id)
    probe = (DATA / "wiki_tr.txt").read_text(encoding="utf-8")[:20000]
    return ta.get_vocab() == tb.get_vocab() and ta(probe)["input_ids"] == tb(probe)["input_ids"]


def main():
    rows, cat_rows = [], []
    md = ["# What Turkish training adds: adapted model vs its own base (4-bit NF4, chunk 512)\n"]
    for tr, base in ADAPTED_FROM.items():
        st = same_tokenizer(tr, base)
        md.append(f"\n## {tr} vs {base}\n\nSame tokenizer: {'yes' if st else '**no**'}. Negative = "
                  f"{tr} needs fewer bits. Paired 95% CI and sign-flip p over paragraphs.\n")
        md.append("| dataset | K | " + base + " | " + tr + " | change | 95% CI | p |")
        md.append("|:--|--:|--:|--:|--:|:--|--:|")
        for k in (0, 1536):
            for ds in DS:
                fa, fb = dump(tr, ds, k), dump(base, ds, k)
                if not (fa and fb):
                    continue
                text = (DATA / f"{ds}.txt").read_text(encoding="utf-8")
                spans, owner, para = words_of(text)
                wbytes = np.array([len(text[(spans[i - 1][1] if i else 0):e].encode())
                                   for i, (s, e) in enumerate(spans)], float)
                wa, wb = word_bits(text, owner, len(spans), fa), word_bits(text, owner, len(spans), fb)
                n = int(para.max()) + 1
                pbytes = np.bincount(para, weights=wbytes, minlength=n)
                pa, pb = (np.bincount(para, weights=w, minlength=n) for w in (wa, wb))
                lo, hi, p = paired(pa - pb, pbytes)
                tot = pbytes.sum()
                a, b = pa.sum() / tot, pb.sum() / tot
                rows.append({"adapted": tr, "base": base, "dataset": ds, "context": k, "bpb_base": b,
                             "bpb_adapted": a, "change_pct": 100 * (a / b - 1),
                             "ci95_lo_pct": 100 * lo / b, "ci95_hi_pct": 100 * hi / b, "p_value": p})
                md.append(f"| {ds} | {k} | {b:.3f} | {a:.3f} | {100 * (a / b - 1):+.1f}% | "
                          f"{100 * lo / b:+.1f} to {100 * hi / b:+.1f}% | {p:.3g} |")
                cats = categories(text, spans, para)
                for c in CATS:
                    m = np.array([c in f for f in cats])
                    if m.any():
                        cat_rows.append({"adapted": tr, "base": base, "dataset": ds, "context": k,
                                         "category": c, "words_pct": 100 * m.mean(),
                                         "base_bits_per_word": wb[m].mean(),
                                         "adapted_bits_per_word": wa[m].mean(),
                                         "saving_pct": 100 * (1 - wa[m].sum() / wb[m].sum())})
        r = pd.DataFrame([x for x in rows if x["adapted"] == tr])
        if len(r):
            r0 = r[r.context == 0].set_index("dataset")
            lines = []
            if {"wiki_tr", "wiki_tr_new"} <= set(r0.index):
                gap = lambda col: 100 * (r0.loc["wiki_tr_new", col] / r0.loc["wiki_tr", col] - 1)  # noqa: E731
                lines.append(f"- Memorization gap (wiki_tr -> wiki_tr_new, K=0): {base} {gap('bpb_base'):+.1f}%, "
                             f"{tr} {gap('bpb_adapted'):+.1f}%.")
            for col, who in (("bpb_base", base), ("bpb_adapted", tr)):
                k = r.pivot_table(index="dataset", columns="context", values=col)
                if 1536 in k and 0 in k:
                    s = (100 * (1 - k[1536] / k[0])).dropna()
                    lines.append(f"- Saving from 1536 tokens of context, {who}: "
                                 + ", ".join(f"{d} {v:.1f}%" for d, v in s.items()) + ".")
            md += ["", *lines]
        c = pd.DataFrame([x for x in cat_rows if x["adapted"] == tr])
        if len(c):
            t = c.pivot_table(index="category", columns=["context", "dataset"], values="saving_pct").round(1)
            t = t.reindex([x for x in CATS if x in t.index])
            md.append(f"\nSaving of {tr} over {base} by word category (% of the base's bits in that "
                      f"category; positive = Turkish training helps):\n")
            md.append(t.to_markdown())
    pd.DataFrame(rows).to_csv(RES / "adaptation.csv", index=False)
    pd.DataFrame(cat_rows).to_csv(RES / "adaptation_categories.csv", index=False)
    (RES / "adaptation.md").write_text("\n".join(md) + "\n")
    print("wrote results/adaptation.md, results/adaptation.csv, results/adaptation_categories.csv")


if __name__ == "__main__":
    main()
