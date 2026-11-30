"""Layer 2: language-model statistics (no entropy coder needed).

The ideal arithmetic-coded size of a text is sum_i -log2 p(token_i | context), so one teacher-
forced forward pass per chunk tells us how well a model WOULD compress, which lets us evaluate
models far too big for the real codec on this laptop.

For every (model, dataset, chunk length) it writes one row to results/entropy.csv:
  bits_per_byte, bits_per_char, bits_per_token, perplexity, theoretical compressed KB,
  top-1 / top-10 / top-100 accuracy (rank of the true token; drives the rank+RLE coder),
  share of bits spent on word-initial vs. word-continuation (suffix) tokens, throughput.
and per-position mean bits to results/entropy_positions.csv (how much context helps).

Usage:
  python bench/entropy.py --models TR-GPT2-124M Qwen2.5-0.5B --datasets flores_tr flores_en
  python bench/entropy.py --where big --dtype bfloat16       # on the larger machine
"""

import argparse
import gc
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bench.registry import MODELS, by_label  # noqa: E402
from trcompress.model import LM, detokenize, split_chunks  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA, RESULTS = ROOT / "data", ROOT / "results"
WORDCH = re.compile(r"\w", re.UNICODE)
POS_BINS = [0, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096]


def token_kinds(text: str, spans) -> np.ndarray:
    """0 = word-initial, 1 = word-continuation (e.g. Turkish suffixes), 2 = other (punct/space)."""
    kinds = np.full(len(spans), 2, dtype=np.int8)
    for i, (s, e) in enumerate(spans):
        j = s
        while j < e and text[j].isspace():
            j += 1
        if j >= e or not WORDCH.match(text[j]):
            continue
        kinds[i] = 1 if j > 0 and WORDCH.match(text[j - 1]) else 0
    return kinds


def run_one(lm: LM, text: str, chunk_len: int, max_logit_bytes: float) -> dict:
    tok = lm.tok
    enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
    ids, spans = enc["input_ids"], enc["offset_mapping"]
    lossless = detokenize(tok, ids) == text
    kinds = token_kinds(text, spans)
    chunks = split_chunks(ids, chunk_len)

    batch = 4  # logits are computed in slices now, so memory is dominated by the model itself
    bits_l, ranks_l = [], []
    t0 = time.perf_counter()
    for i in range(0, len(chunks), batch):
        for bits, ranks in lm.chunk_logprobs(chunks[i : i + batch], want_rank=True):
            bits_l.append(bits)
            ranks_l.append(ranks)
    secs = time.perf_counter() - t0
    bits = np.concatenate(bits_l)
    ranks = np.concatenate(ranks_l)
    pos = np.concatenate([np.arange(len(c)) for c in chunks])

    n_bytes, n_chars, n_tok = len(text.encode("utf-8")), len(text), len(ids)
    total = float(bits.sum())
    row = {
        "tokens": n_tok,
        "bytes": n_bytes,
        "lossless_tokenizer": lossless,
        "total_bits": total,
        "theoretical_kb": total / 8 / 1024,
        "bits_per_byte": total / n_bytes,
        "bits_per_char": total / n_chars,
        "bits_per_token": total / n_tok,
        "perplexity": float(2 ** (total / n_tok)),
        "ratio": 8 * n_bytes / total,
        "top1_pct": 100 * float((ranks == 0).mean()),
        "top10_pct": 100 * float((ranks < 10).mean()),
        "top100_pct": 100 * float((ranks < 100).mean()),
        "mean_log2_rank1": float(np.log2(ranks + 1).mean()),
        "tokens_per_sec": n_tok / secs,
        "seconds": secs,
    }
    for k, name in enumerate(["initial", "cont", "other"]):
        m = kinds == k
        row[f"{name}_tok_pct"] = 100 * float(m.mean())
        row[f"{name}_bits_pct"] = 100 * float(bits[m].sum() / total) if total else 0.0
        row[f"{name}_bits_per_tok"] = float(bits[m].mean()) if m.any() else float("nan")
    # positional curve: mean bits per token in log2-spaced position bins
    pos_rows = []
    for lo, hi in zip(POS_BINS[:-1], POS_BINS[1:]):
        m = (pos >= lo) & (pos < hi)
        if m.any():
            pos_rows.append({"pos_lo": lo, "pos_hi": hi, "n": int(m.sum()),
                             "bits_per_token": float(bits[m].mean())})
    return row, pos_rows


def append_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    df = pd.DataFrame(rows)
    if path.exists():
        df = pd.concat([pd.read_csv(path), df], ignore_index=True)
        keys = [c for c in ["model", "dataset", "chunk_len", "pos_lo"] if c in df.columns]
        df = df.drop_duplicates(subset=keys, keep="last")
    df.to_csv(path, index=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", help="labels from bench/registry.py")
    ap.add_argument("--where", choices=["local", "big", "all"], default="local")
    ap.add_argument("--datasets", nargs="*")
    ap.add_argument("--chunk", type=int, nargs="*", default=[512])
    ap.add_argument("--dtype", default="float32", choices=["float32", "bfloat16", "float16"])
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--max-kb", type=int, default=0, help="truncate each dataset (0 = full)")
    ap.add_argument("--logit-mem-gb", type=float, default=1.5)
    ap.add_argument("--threads", type=int)
    args = ap.parse_args()

    entries = [by_label(m) for m in args.models] if args.models else \
        [e for e in MODELS if args.where in ("all", e.where)]
    files = sorted(DATA.glob("*.txt"))
    if args.datasets:
        files = [f for f in files if f.stem in args.datasets]
    texts = {}
    for f in files:
        t = f.read_text(encoding="utf-8")
        if args.max_kb:
            t = t.encode()[: args.max_kb * 1024].decode("utf-8", "ignore")
        texts[f.stem] = t
    RESULTS.mkdir(exist_ok=True)

    for e in entries:
        t0 = time.time()
        try:
            lm = LM.load(e.hf_id, threads=args.threads, dtype=getattr(torch, args.dtype))
            if args.device != "cpu":
                lm.model.to(args.device)
        except Exception as ex:
            print(f"!! {e.label}: {type(ex).__name__}: {ex}"[:300], flush=True)
            continue
        diff = lm.check_sliced_head()
        print(f"== {e.label} loaded in {time.time() - t0:.0f}s (sliced-head check: max diff {diff:.2e})", flush=True)
        if diff > 1e-3:
            print(f"!! {e.label}: sliced LM head disagrees with the model's forward; skipping", flush=True)
            continue
        for name, text in texts.items():
            for L in args.chunk:
                if L >= lm.max_context:
                    continue
                row, pos_rows = run_one(lm, text, L, args.logit_mem_gb * 2**30)
                meta = {"model": e.label, "hf_id": e.hf_id, "group": e.group, "params_m": e.params_m,
                        "dataset": name, "chunk_len": L, "dtype": args.dtype}
                append_csv(RESULTS / "entropy.csv", [{**meta, **row}])
                append_csv(RESULTS / "entropy_positions.csv",
                           [{"model": e.label, "dataset": name, "chunk_len": L, **p} for p in pos_rows])
                print(f"   {name:12s} L={L:5d}  {row['bits_per_byte']:.3f} bpb  "
                      f"{row['bits_per_char']:.3f} bpc  top1={row['top1_pct']:.1f}%  "
                      f"cont-bits={row['cont_bits_pct']:.0f}%  ({row['tokens_per_sec']:.0f} tok/s)",
                      flush=True)
        del lm
        gc.collect()


if __name__ == "__main__":
    main()
