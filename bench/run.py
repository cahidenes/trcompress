"""Layer 3: run the real codec (compress + decompress + verify) and time it.

For each (model, coder, dataset, chunk_len, batch) writes a row to results/codec.csv with the
actual compressed size (with and without the file header), the ideal size predicted by the
model's cross-entropy on the same chunking, compression/decompression throughput, and peak RAM.
Each model runs in its own subprocess so peak memory is measured per model.

Usage:
  python bench/run.py --models TR-GPT2-124M Qwen2.5-0.5B --datasets wiki_tr flores_tr --kb 16
  python bench/run.py --models TR-GPT2-124M --chunks 64 128 256 512 --coders ac     # ablation
  python bench/run.py --models Qwen3-4B --device cuda --dtype bfloat16             # on a GPU
  python bench/run.py --models Bilge-9B --device cuda --dtype nf4 --contexts 0 256 512  # context
"""

import argparse
import itertools
import json
import platform
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
DATA, RESULTS = ROOT / "data", ROOT / "results"


def load_text(name: str, kb: int) -> str:
    t = (DATA / f"{name}.txt").read_text(encoding="utf-8")
    if kb:
        t = t.encode()[: kb * 1024].decode("utf-8", "ignore")
    return t


def single(args) -> None:
    """Child process: one model, all requested configs. Prints one JSON row per config."""
    import torch

    from bench.registry import by_label
    from trcompress.codec import RoundTripError, Stats, compress, decompress, plan
    from trcompress.model import LM, tokenize

    e = by_label(args.models[0])
    t0 = time.perf_counter()
    cuda = args.device != "cpu"
    lm = LM.load(e.hf_id, threads=args.threads, dtype=args.dtype, device=args.device,
                 gpu_mem_gb=args.gpu_mem_gb, nf4_skip=e.nf4_skip)
    load_s = time.perf_counter() - t0
    hw = torch.cuda.get_device_name(0) if cuda else (platform.processor() or platform.machine())
    for ds in args.datasets:
        text = load_text(ds, args.kb)
        ids = tokenize(lm.tok, text)
        for L, K in itertools.product(args.chunks, args.contexts):
            if len(lm.prefix) + K + L > lm.max_context:
                continue
            for B in args.batches:
                # ideal size = cross-entropy on exactly the codec's layout (streams + context),
                # computed teacher-forced round by round (one round at a time fits 7-9B models)
                ideal_bits = 0.0
                for rnd in plan(len(ids), L, B, K):
                    step = args.ideal_batch or min(args.batches)
                    for i in range(0, len(rnd), step):
                        part = rnd[i : i + step]
                        ideal_bits += float(sum(b.sum() for b, _ in lm.chunk_logprobs(
                            [ids[p.start : p.start + p.length] for p in part],
                            contexts=[ids[p.start - p.ctx : p.start] for p in part])))
                for coder in args.coders:
                    if cuda:
                        torch.cuda.reset_peak_memory_stats()
                    st = Stats()
                    try:
                        blob = compress(lm, text, coder=coder, chunk_len=L, batch=B, context=K, stats=st)
                    except RoundTripError:
                        print(json.dumps({"model": e.label, "dataset": ds, "error": "tokenizer not lossless"}))
                        break
                    t = time.perf_counter()
                    ok = decompress(lm, blob) == text
                    dec_s = time.perf_counter() - t
                    n = st.n_bytes
                    row = {
                        "model": e.label, "group": e.group, "params_m": e.params_m, "dataset": ds,
                        "device": "cuda" if cuda else "cpu", "dtype": args.dtype + ("-skip" if args.dtype == "nf4" and e.nf4_skip else ""), "hardware": hw,
                        "threads": torch.get_num_threads(), "gpu_mem_gb": args.gpu_mem_gb or 0,
                        "coder": coder, "chunk_len": L, "batch": B, "context": K, "bytes": n, "tokens": st.n_tokens,
                        "compressed": st.total_bytes, "payload": st.payload_bytes, "header": st.header_bytes,
                        "bits_per_byte": 8 * st.total_bytes / n,
                        "payload_bits_per_byte": 8 * st.payload_bytes / n,
                        "ideal_bits_per_byte": ideal_bits / n,
                        "coding_overhead_pct": 100 * (8 * st.payload_bytes / ideal_bits - 1) if ideal_bits else 0,
                        "ratio": n / st.total_bytes,
                        "compress_s": st.seconds, "decompress_s": dec_s,
                        "compress_kBps": n / 1024 / st.seconds, "decompress_kBps": n / 1024 / dec_s,
                        "tokens_per_s": st.n_tokens / st.seconds,
                        "roundtrip_ok": ok, "load_s": load_s,
                        "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
                        "peak_vram_mb": torch.cuda.max_memory_allocated() / 2**20 if cuda else 0.0,
                        "torch": torch.__version__, "date": time.strftime("%Y-%m-%d"),
                    }
                    print(json.dumps(row), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--datasets", nargs="+", default=["wiki_tr"])
    ap.add_argument("--coders", nargs="+", default=["ac", "rank-zlib", "rank-xz"])
    ap.add_argument("--chunks", type=int, nargs="+", default=[512])
    ap.add_argument("--batches", type=int, nargs="+", default=[8])
    ap.add_argument("--contexts", type=int, nargs="+", default=[0],
                    help="tokens of preceding text each chunk is conditioned on")
    ap.add_argument("--ideal-batch", type=int, default=0,
                    help="sequences at once for the ideal size (0 = smallest of --batches); lower it on OOM")
    ap.add_argument("--kb", type=int, default=16, help="KB of each dataset to compress (0 = all)")
    ap.add_argument("--threads", type=int)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--gpu-mem-gb", type=float, help="GPU weight budget; the rest is CPU-offloaded")
    ap.add_argument("--dtype", default="float32", choices=["float32", "bfloat16", "float16", "nf4"])
    ap.add_argument("--single", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.single:
        return single(args)

    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / "codec.csv"
    failed = []
    for m in args.models:
        cmd = [sys.executable, __file__, "--single", "--models", m, "--datasets", *args.datasets,
               "--coders", *args.coders, "--chunks", *map(str, args.chunks),
               "--batches", *map(str, args.batches), "--contexts", *map(str, args.contexts),
               "--kb", str(args.kb), "--ideal-batch", str(args.ideal_batch),
               "--device", args.device, "--dtype", args.dtype]
        if args.gpu_mem_gb:
            cmd += ["--gpu-mem-gb", str(args.gpu_mem_gb)]
        if args.threads:
            cmd += ["--threads", str(args.threads)]
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        for line in proc.stdout:
            row = json.loads(line)
            if "error" in row:
                print(f"!! {row}", flush=True)
                failed.append(m)
                continue
            print(f"{row['model']:14s} {row['device']:4s} {row['dataset']:11s} {row['coder']:9s} L={row['chunk_len']:4d} "
                  f"B={row['batch']:2d} K={row['context']:4d}  {row['bits_per_byte']:.3f} bpb (ideal {row['ideal_bits_per_byte']:.3f}, "
                  f"overhead {row['coding_overhead_pct']:+.2f}%)  enc {row['compress_kBps']:.2f} KB/s  "
                  f"dec {row['decompress_kBps']:.2f} KB/s  ok={row['roundtrip_ok']}  "
                  f"{row['peak_rss_mb']:.0f} MB", flush=True)
            df = pd.DataFrame([row])
            if out.exists():
                df = pd.concat([pd.read_csv(out), df], ignore_index=True)
                df["context"] = df["context"].fillna(0).astype(int)  # rows from before `context`
                keys = ["model", "dataset", "bytes", "coder", "chunk_len", "batch", "context", "device", "dtype"]
                df = df.drop_duplicates(subset=[k for k in keys if k in df.columns], keep="last")
            df.to_csv(out, index=False)
        err = proc.stderr.read()
        if proc.wait() != 0:
            print(f"!! {m} exited with code {proc.returncode}: {err.strip()[-500:]}", flush=True)
            failed.append(m)
    if failed:  # non-zero so callers (big_machine.py) don't report a failed step as ok
        print(f"!! failed: {' '.join(dict.fromkeys(failed))}", flush=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
