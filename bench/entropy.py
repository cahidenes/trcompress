"""Layer 2: language-model statistics (no entropy coder needed).

The ideal arithmetic-coded size of a text is sum_i -log2 p(token_i | context), so one teacher-
forced forward pass per chunk tells us how well a model WOULD compress, which lets us evaluate
models far too big for the real codec on this laptop.

For every (model, dataset, chunk length) it writes one row to results/entropy.csv:
  bits_per_byte, bits_per_char, bits_per_token, perplexity, theoretical compressed KB,
  95% bootstrap CI of bits/byte (resampling chunks; chunks of one corpus are not fully
  independent, so read it as the sampling noise of the text, not of the model),
  top-1 / top-10 / top-100 accuracy (rank of the true token; drives the rank+RLE coder),
  share of bits spent on word-initial vs. word-continuation (suffix) tokens, throughput.
and per-position mean bits to results/entropy_positions.csv (how much context helps).

Usage:
  python bench/entropy.py --models TR-GPT2-124M Qwen2.5-0.5B --datasets flores_tr flores_en
  python bench/entropy.py --where big --dtype bfloat16 --device cuda --gpu-mem-gb 13   # GPU box
"""

import argparse
import gc
import itertools
import platform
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


def bootstrap_bpb(chunk_bits: np.ndarray, chunk_bytes: np.ndarray, n: int = 2000, seed: int = 0):
    """Percentile 95% CI and standard error of sum(bits)/sum(bytes), resampling whole chunks."""
    k = len(chunk_bits)
    if k < 2:
        return float("nan"), float("nan"), float("nan")
    idx = np.random.default_rng(seed).integers(0, k, size=(n, k))
    est = chunk_bits[idx].sum(1) / chunk_bytes[idx].sum(1)
    lo, hi = np.percentile(est, [2.5, 97.5])
    return float(lo), float(hi), float(est.std(ddof=1))


def run_one(lm: LM, text: str, chunk_len: int, batch: int = 4, context: int = 0,
            dump: Path | None = None) -> dict:
    tok = lm.tok
    enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
    ids, spans = enc["input_ids"], enc["offset_mapping"]
    lossless = detokenize(tok, ids) == text
    kinds = token_kinds(text, spans)
    chunks = split_chunks(ids, chunk_len)

    bits_l, ranks_l = [], []
    t0 = time.perf_counter()
    for i in range(0, len(chunks), batch):
        # sliding window: chunk k also sees up to `context` tokens before it (not scored)
        ctx = [ids[max(0, k * chunk_len - context) : k * chunk_len] for k in range(i, min(i + batch, len(chunks)))]
        for bits, ranks in lm.chunk_logprobs(chunks[i : i + batch], want_rank=True, contexts=ctx):
            bits_l.append(bits)
            ranks_l.append(ranks)
    secs = time.perf_counter() - t0
    bits = np.concatenate(bits_l)
    ranks = np.concatenate(ranks_l)
    pos = np.concatenate([np.arange(len(c)) for c in chunks])
    if dump is not None:  # per-token bits + character spans, for paired tests / word-level analysis
        dump.parent.mkdir(parents=True, exist_ok=True)
        sp = np.asarray(spans, dtype=np.int32).reshape(-1, 2)
        np.savez_compressed(dump, bits=bits.astype(np.float32), ranks=ranks.astype(np.int32),
                            start=sp[:, 0], end=sp[:, 1], kind=kinds, pos=pos.astype(np.int32))
    # bytes covered by each chunk: from its first token's start offset to the next chunk's
    starts = [0] + [spans[i][0] for i in range(chunk_len, len(ids), chunk_len)] + [len(text)]
    chunk_bytes = np.array([len(text[a:b].encode("utf-8")) for a, b in zip(starts[:-1], starts[1:])], float)
    chunk_bits = np.array([b.sum() for b in bits_l])
    ci_lo, ci_hi, se = bootstrap_bpb(chunk_bits, chunk_bytes)
    chunk_bpb = chunk_bits / np.maximum(chunk_bytes, 1)

    n_bytes, n_chars, n_tok = len(text.encode("utf-8")), len(text), len(ids)
    total = float(bits.sum())
    row = {
        "tokens": n_tok,
        "bytes": n_bytes,
        "lossless_tokenizer": lossless,
        "total_bits": total,
        "theoretical_kb": total / 8 / 1024,
        "bits_per_byte": total / n_bytes,
        "bpb_ci95_lo": ci_lo,
        "bpb_ci95_hi": ci_hi,
        "bpb_se": se,
        "n_chunks": len(chunks),
        "chunk_bpb_std": float(chunk_bpb.std(ddof=1)) if len(chunks) > 1 else float("nan"),
        "chunk_bpb_min": float(chunk_bpb.min()),
        "chunk_bpb_max": float(chunk_bpb.max()),
        "bits_per_char": total / n_chars,
        "bits_per_token": total / n_tok,
        "perplexity": float(2 ** (total / n_tok)),
        "ratio": 8 * n_bytes / total,
        "median_bits_per_token": float(np.median(bits)),
        "p90_bits_per_token": float(np.percentile(bits, 90)),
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
        if "context" in df.columns:
            df["context"] = df["context"].fillna(0).astype(int)  # rows from before `context`
        keys = [c for c in ["model", "dataset", "chunk_len", "context", "dtype", "pos_lo"] if c in df.columns]
        df = df.drop_duplicates(subset=keys, keep="last")
    df.to_csv(path, index=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", help="labels from bench/registry.py")
    ap.add_argument("--where", choices=["local", "big", "all"], default="local")
    ap.add_argument("--datasets", nargs="*")
    ap.add_argument("--chunk", type=int, nargs="*", default=[512])
    ap.add_argument("--dtype", default="float32", choices=["float32", "bfloat16", "float16", "nf4"])
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--gpu-mem-gb", type=float, help="GPU weight budget; the rest is CPU-offloaded")
    ap.add_argument("--batch", type=int, help="chunks per forward pass (default: 4096 // chunk_len)")
    ap.add_argument("--max-kb", type=int, default=0, help="truncate each dataset (0 = full)")
    ap.add_argument("--context", type=int, nargs="*", default=[0],
                    help="sliding window: tokens before each chunk it is conditioned on (not scored)")
    ap.add_argument("--dump", action="store_true",
                    help="save per-token bits to results/tokbits/<model>__<dataset>__L<chunk>_K<context>_<dtype>.npz")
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

    cuda = args.device != "cpu"
    hw = torch.cuda.get_device_name(0) if cuda else (platform.processor() or platform.machine())
    failed = []
    for e in entries:
        t0 = time.time()
        if cuda:
            torch.cuda.empty_cache()
            torch.cuda.reset_peak_memory_stats()
        try:
            lm = LM.load(e.hf_id, threads=args.threads, dtype=args.dtype,
                         device=args.device, gpu_mem_gb=args.gpu_mem_gb, nf4_skip=e.nf4_skip)
        except Exception as ex:
            print(f"!! {e.label}: {type(ex).__name__}: {ex}"[:300], flush=True)
            failed.append(e.label)
            continue
        load_s = time.time() - t0
        dt = args.dtype + ("-skip" if args.dtype == "nf4" and e.nf4_skip else "")  # recorded dtype
        dmap = getattr(lm.model, "hf_device_map", None) or {}
        offloaded = sum(1 for d in dmap.values() if d in ("cpu", "disk"))
        diff = lm.check_sliced_head()
        print(f"== {e.label} loaded in {load_s:.0f}s on {lm.device}"
              f"{f' ({offloaded} modules CPU-offloaded)' if offloaded else ''} "
              f"(sliced-head check: max diff {diff:.2e})", flush=True)
        if diff > 1e-3:
            print(f"!! {e.label}: sliced LM head disagrees with the model's forward; skipping", flush=True)
            failed.append(e.label)
            continue
        for name, text in texts.items():
            for L, K in itertools.product(args.chunk, args.context):
                if len(lm.prefix) + K + L > lm.max_context:
                    continue
                bs = args.batch or max(1, 4096 // (L + K))
                dump = RESULTS / "tokbits" / f"{e.label}__{name}__L{L}_K{K}_{dt}.npz" if args.dump else None
                row, pos_rows = run_one(lm, text, L, bs, K, dump)
                meta = {"model": e.label, "hf_id": e.hf_id, "group": e.group, "params_m": e.params_m,
                        "dataset": name, "chunk_len": L, "context": K, "dtype": dt,
                        "device": "cuda" if cuda else "cpu", "hardware": hw, "batch": bs,
                        "offloaded_modules": offloaded, "sliced_head_diff": diff, "load_s": load_s,
                        "peak_vram_gb": torch.cuda.max_memory_allocated() / 2**30 if cuda else 0.0,
                        "torch": torch.__version__, "date": time.strftime("%Y-%m-%d")}
                append_csv(RESULTS / "entropy.csv", [{**meta, **row}])
                append_csv(RESULTS / "entropy_positions.csv",
                           [{"model": e.label, "dataset": name, "chunk_len": L, "context": K,
                             "dtype": dt, **p}
                            for p in pos_rows])
                print(f"   {name:12s} L={L:5d} K={K:5d}  {row['bits_per_byte']:.3f} bpb "
                      f"[{row['bpb_ci95_lo']:.3f}, {row['bpb_ci95_hi']:.3f}]  "
                      f"{row['bits_per_char']:.3f} bpc  top1={row['top1_pct']:.1f}%  "
                      f"cont-bits={row['cont_bits_pct']:.0f}%  ({row['tokens_per_sec']:.0f} tok/s)",
                      flush=True)
        del lm
        gc.collect()
        if cuda:
            torch.cuda.empty_cache()
    if failed:  # non-zero so callers (big_machine.py) don't report a failed step as ok
        print(f"!! failed: {' '.join(failed)}", flush=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
