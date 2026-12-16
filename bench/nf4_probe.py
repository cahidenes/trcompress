"""Which modules does NF4 break? Loads one model in 4-bit several times, each time keeping a
different set of modules in bf16, and scores the first --kb KB of a few datasets.

Written for Gemma4-E4B, which nf4 breaks (1.30 vs 0.77 bits/byte in bf16 on 48 KB of wiki_tr;
results/analysis.md). Prints and appends to results/nf4_probe.csv.

Usage: python bench/nf4_probe.py --model Gemma4-E4B [--kb 48] [--datasets wiki_tr wiki_en]
"""

import argparse
import sys
import time
from pathlib import Path

import pandas as pd
import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bench.entropy import run_one  # noqa: E402
from bench.registry import by_label  # noqa: E402
from trcompress.model import LM  # noqa: E402

PL = ("per_layer_input_gate", "per_layer_projection", "per_layer_model_projection")
VARIANTS = {
    "all linear (default)": (),
    "per-layer projections": PL,
    "per-layer + k/v": PL + ("k_proj", "v_proj"),
    "per-layer + attention": PL + ("q_proj", "k_proj", "v_proj", "o_proj"),
    "per-layer + mlp": PL + ("gate_proj", "up_proj", "down_proj"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Gemma4-E4B")
    ap.add_argument("--kb", type=int, default=48)
    ap.add_argument("--datasets", nargs="+", default=["wiki_tr", "wiki_en"])
    ap.add_argument("--variants", nargs="*", help="subset of the variant names")
    args = ap.parse_args()
    e = by_label(args.model)
    texts = {d: (ROOT / "data" / f"{d}.txt").read_bytes()[: args.kb * 1024].decode("utf-8", "ignore")
             for d in args.datasets}
    out = ROOT / "results" / "nf4_probe.csv"
    for name, skip in VARIANTS.items():
        if args.variants and name not in args.variants:
            continue
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        t0 = time.time()
        lm = LM.load(e.hf_id, dtype="nf4", device="cuda", nf4_skip=skip)
        n4 = sum(1 for m in lm.model.modules() if type(m).__name__ == "Linear4bit")
        rows = []
        for d, text in texts.items():
            r, _ = run_one(lm, text, 512, 8)
            rows.append({"model": e.label, "variant": name, "skip": " ".join(skip), "dataset": d,
                         "kb": args.kb, "bits_per_byte": r["bits_per_byte"], "top1_pct": r["top1_pct"],
                         "linear4bit_modules": n4,
                         "peak_vram_gb": torch.cuda.max_memory_allocated() / 2**30})
            print(f"{name:24s} {d:10s} {r['bits_per_byte']:.3f} bpb  top1={r['top1_pct']:.1f}%  "
                  f"({n4} Linear4bit, {time.time() - t0:.0f}s)", flush=True)
        pd.DataFrame(rows).to_csv(out, mode="a", header=not out.exists(), index=False)
        del lm
        torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
