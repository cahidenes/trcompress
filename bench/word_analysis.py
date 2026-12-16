"""Paired model comparisons and word-level analysis from per-token bits (entropy.py --dump).

Models use different tokenizers, so their tokens cannot be paired directly. Every token's bits
are moved onto the word (whitespace-separated unit of the text) its first visible character
belongs to; a whitespace-only token goes to the next word. Words, and paragraphs of words, are
then units every model shares.

  1. Paired tests (results/paired_tests.csv): for every pair of models and every dataset, the
     difference in bits/byte with a 95% paired bootstrap CI over paragraphs (blank-line separated
     blocks; FLORES: sentences) and a sign-flip permutation p-value on paragraph-level differences.
  3. Word categories (results/word_categories.csv): bits per word by category (numbers, proper
     nouns, punctuation, long words, frequency band, first vs repeated mention) for each model,
     and where a reference model wins or loses against the others (results/word_diffs.md).

Usage: python bench/word_analysis.py [--ref Bilge-9B] [--chunk 512] [--context 0]
(--context K reads the dumps made with entropy.py --dump --context K and writes *_K<K> outputs)
"""

import argparse
import itertools
import re
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA, RES = ROOT / "data", ROOT / "results"
TOK = RES / "tokbits"
WORD = re.compile(r"\S+")
LETTER = re.compile(r"[^\W\d_]", re.UNICODE)
TR_LOWER = str.maketrans({"I": "ı", "İ": "i"})
MIN_BLOCKS = 40
SENT_END = (".", "!", "?", "…", ":", "»", '"', "”")


def words_of(text: str):
    """Word spans, a char -> word index map (whitespace belongs to the following word) and the
    paragraph index of every word."""
    spans = [(m.start(), m.end()) for m in WORD.finditer(text)]
    owner = np.empty(len(text), dtype=np.int32)
    prev = 0
    for i, (s, e) in enumerate(spans):
        owner[prev:e] = i
        prev = e
    owner[prev:] = max(len(spans) - 1, 0)
    # paragraphs: blank-line separated blocks (FLORES has one sentence per line, no blank lines)
    # sets made of a few long documents (minutes, gazette, news) fall back to lines: too few blocks
    sep = "\n\n" if text.count("\n\n") >= MIN_BLOCKS else "\n"
    para, p = np.empty(len(spans), dtype=np.int32), 0
    breaks = [m.start() for m in re.finditer(re.escape(sep), text)]
    bi = 0
    for i, (s, _) in enumerate(spans):
        while bi < len(breaks) and breaks[bi] < s:
            p += 1
            bi += 1
        para[i] = p
    return spans, owner, para


def multiword_share(text: str, f: Path) -> float:
    """Share of tokens that span a word boundary (e.g. Kumru's "lerden gelen "). For such
    tokenizers bits shift between neighbouring words, so word-level comparisons are unfair."""
    z = np.load(f)
    return float(np.mean([bool(re.search(r"\S\s+\S", text[s:e])) for s, e in zip(z["start"], z["end"])]))


def word_bits(text: str, owner: np.ndarray, n_words: int, f: Path) -> np.ndarray:
    z = np.load(f)
    bits, start, end = z["bits"].astype(np.float64), z["start"], z["end"]
    out = np.zeros(n_words)
    for b, s, e in zip(bits, start, end):
        j = s
        while j < e and text[j].isspace():
            j += 1
        idx = owner[min(j, len(text) - 1)] if len(text) else 0
        out[idx] += b
    if abs(out.sum() - bits.sum()) > 1e-6 * max(1, bits.sum()):
        raise RuntimeError(f"{f.name}: bits lost in word mapping")
    return out


def paired(diff_by_para: np.ndarray, bytes_by_para: np.ndarray, n: int = 5000, seed: int = 0):
    """Bootstrap CI of sum(diff)/sum(bytes) over paragraphs, and a sign-flip permutation p-value
    for the paired per-paragraph differences."""
    rng = np.random.default_rng(seed)
    k = len(diff_by_para)
    idx = rng.integers(0, k, size=(n, k))
    est = diff_by_para[idx].sum(1) / bytes_by_para[idx].sum(1)
    lo, hi = np.percentile(est, [2.5, 97.5])
    obs = diff_by_para.sum()
    signs = rng.choice([-1.0, 1.0], size=(n, k))
    null = (signs * diff_by_para).sum(1)
    p = (np.sum(np.abs(null) >= abs(obs)) + 1) / (n + 1)
    return float(lo), float(hi), float(p)


def categories(text, spans, para):
    """Category flags for every word (a word can be in several)."""
    toks = [text[s:e] for s, e in spans]
    core = [re.sub(r"^\W+|\W+$", "", w) for w in toks]
    norm = [c.translate(TR_LOWER).lower() for c in core]
    freq = Counter(n for n in norm if n)
    seen_doc, cats = set(), []
    for i, (w, c, n) in enumerate(zip(toks, core, norm)):
        f = []
        if not c:
            f.append("punct only")
        elif any(ch.isdigit() for ch in c):
            f.append("number")
        else:
            sent_start = i == 0 or para[i] != para[i - 1] or toks[i - 1].endswith(SENT_END)
            if c[:1].isupper() and not sent_start:
                f.append("capitalized mid-sentence (names)")
            if sent_start:
                f.append("sentence start")
            if len(c) >= 12:
                f.append("long word (>=12 chars)")
            elif len(c) <= 3:
                f.append("short word (<=3 chars)")
            if re.search(r"[qwxQWX]", c):
                f.append("has q/w/x (foreign)")
            band = freq[n]
            f.append("rare (1x in set)" if band == 1 else "common (>=20x in set)" if band >= 20 else "mid (2-19x)")
            f.append("repeat mention" if n in seen_doc else "first mention")
            seen_doc.add(n)
        cats.append(f)
    return cats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="Bilge-9B")
    ap.add_argument("--chunk", type=int, default=512)
    ap.add_argument("--context", type=int, default=0, help="dumps made with this sliding-window context")
    ap.add_argument("--dtype", default=None, help="only dumps of this dtype (default: any)")
    ap.add_argument("--others", nargs="*", help="models the reference is compared with in word_diffs "
                    "(default: every other model with a fair tokenizer)")
    args = ap.parse_args()

    dumps = {}
    for f in sorted(TOK.glob(f"*__L{args.chunk}_K{args.context}_*.npz")):
        model, ds, rest = f.stem.split("__")
        dtype = rest.split("_", 2)[2]
        if args.dtype and dtype != args.dtype:
            continue
        dumps.setdefault(ds, {})[model] = f
    if not dumps:
        raise SystemExit(f"no dumps in {TOK}; run entropy.py --dump first")

    title = "# Where the reference model wins and loses (word level)" + (f", sliding-window context {args.context} tokens" if args.context else "")
    pair_rows, cat_rows, md = [], [], [title + "\n"]
    for ds, files in sorted(dumps.items()):
        text = (DATA / f"{ds}.txt").read_text(encoding="utf-8")
        spans, owner, para = words_of(text)
        wbytes = np.array([len(text[(spans[i - 1][1] if i else 0):e].encode()) for i, (s, e) in enumerate(spans)], float)
        wb = {m: word_bits(text, owner, len(spans), f) for m, f in files.items()}
        npara = int(para.max()) + 1
        pbytes = np.bincount(para, weights=wbytes, minlength=npara)
        pbits = {m: np.bincount(para, weights=v, minlength=npara) for m, v in wb.items()}
        total = pbytes.sum()

        # 1. paired tests between all models
        for a, b in itertools.combinations(sorted(wb), 2):
            d = pbits[a] - pbits[b]
            lo, hi, p = paired(d, pbytes)
            bpb_a, bpb_b = pbits[a].sum() / total, pbits[b].sum() / total
            pair_rows.append({"dataset": ds, "model_a": a, "model_b": b, "bpb_a": bpb_a, "bpb_b": bpb_b,
                              "diff_bpb": bpb_a - bpb_b, "diff_pct": 100 * (bpb_a / bpb_b - 1),
                              "ci95_lo": lo, "ci95_hi": hi, "p_value": p,
                              "a_better_paras_pct": 100 * float((d < 0).mean()), "n_paras": npara})

        # 3. word categories - only tokenizers whose tokens stay inside one word, and whose
        # whitespace leads the token (a trailing-space tokenizer pays for "a word ends here" on
        # the previous word, which shifts bits between neighbours)
        def fair(m):
            z = np.load(files[m])
            toks = [text[a:b] for a, b in zip(z["start"][:2000], z["end"][:2000])]
            trailing = np.mean([t[-1:].isspace() and not t.isspace() for t in toks if t])
            return multiword_share(text, files[m]) < 0.002 and trailing < 0.05
        excluded = sorted(m for m in wb if not fair(m))
        wb = {m: v for m, v in wb.items() if m not in excluded}
        cats = categories(text, spans, para)
        names = sorted({c for f in cats for c in f})
        for c in names:
            m = np.array([c in f for f in cats])
            for model, v in wb.items():
                cat_rows.append({"dataset": ds, "category": c, "model": model,
                                 "words_pct": 100 * m.mean(), "bits_pct": 100 * v[m].sum() / v.sum(),
                                 "bits_per_word": v[m].mean(), "bits_per_byte": v[m].sum() / wbytes[m].sum()})
        others = [m for m in wb if m != args.ref and (not args.others or m in args.others)]
        if args.ref in wb and others:
            mean_other = np.mean(np.stack([wb[m] for m in others]), axis=0)
            gain = mean_other - wb[args.ref]  # >0: ref spends fewer bits than the others' mean
            md.append(f"\n## {ds}\n\n{args.ref} vs the mean of {', '.join(others)}: "
                      f"{gain.sum() / total:+.3f} bpb overall ({100 * gain.sum() / mean_other.sum():+.1f}% of their bits)."
                      + (f" Left out (tokens cross word boundaries or carry trailing spaces): {', '.join(excluded)}." if excluded else "")
                      + "\n")
            md.append("| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |")
            md.append("|:--|--:|--:|--:|--:|--:|")
            for c in names:
                m = np.array([c in f for f in cats])
                md.append(f"| {c} | {100 * m.mean():.1f} | {wb[args.ref][m].mean():.2f} | {mean_other[m].mean():.2f} | "
                          f"{100 * gain[m].sum() / mean_other[m].sum():+.1f} | {100 * gain[m].sum() / gain.sum():+.0f}% |")
            # word types where ref is best / worst in total (summed over occurrences)
            agg = pd.DataFrame({"w": [text[s:e] for s, e in spans], "gain": gain, "ref": wb[args.ref],
                                "other": mean_other})
            agg["w"] = agg.w.str.replace(r"^\W+|\W+$", "", regex=True)
            g = agg[agg.w != ""].groupby("w").agg(n=("gain", "size"), gain=("gain", "sum"), ref=("ref", "mean"),
                                                  other=("other", "mean"))
            for title, part in [("biggest wins", g.nlargest(12, "gain")), ("biggest losses", g.nsmallest(12, "gain"))]:
                md.append(f"\n{args.ref} {title} (bits summed over all occurrences vs the others' mean):\n")
                md.append("| word | n | total bits saved | ref bits/occ | others' mean bits/occ |")
                md.append("|:--|--:|--:|--:|--:|")
                md += [f"| {w} | {int(r.n)} | {r.gain:+.0f} | {r.ref:.1f} | {r.other:.1f} |" for w, r in part.iterrows()]

    sfx = f"_K{args.context}" if args.context else ""
    outs = [f"paired_tests{sfx}.csv", f"word_categories{sfx}.csv", f"word_diffs{sfx}.md"]
    pd.DataFrame(pair_rows).to_csv(RES / outs[0], index=False)
    pd.DataFrame(cat_rows).to_csv(RES / outs[1], index=False)
    (RES / outs[2]).write_text("\n".join(md) + "\n")
    print("wrote", ", ".join(f"results/{o}" for o in outs))


if __name__ == "__main__":
    main()
