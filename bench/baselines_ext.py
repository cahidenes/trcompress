"""Strong external baselines: the best context-mixing / neural compressors, run as programs.

  cmix v21        context mixing + LSTM (Byron Knoll), no English dictionary
  paq8px -9L      PAQ8 context mixing with an LSTM model
  nncp            Transformer trained online while compressing (Fabrice Bellard), CPU
  ts_zip          RWKV-169M LLM compressor (Fabrice Bellard), mostly English-trained; CPU

Several methods can run at once (separate processes): the CSV update is file-locked.

Programs are expected under tools/ (bench/build_tools.sh builds / downloads them; tools/ is not
in git). Each runs on the 64 KB prefix and the whole file of every dataset, with a round-trip
check. Rows are added to results/baselines.csv (same columns as bench/baselines.py).

Usage: python bench/baselines_ext.py [--methods cmix paq8px nncp ts_zip] [--sizes 64 0]
"""

import argparse
import fcntl
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
T = ROOT / "tools"
DATA, RESULTS = ROOT / "data", ROOT / "results"
NNCP = T / "nncp" / "nncp-2024-06-05"
TSZ = T / "tszip" / "ts_zip-2024-03-02"

# name -> (label, compress argv(in, out), decompress argv(in, out), cwd)
METHODS = {
    "cmix": ("cmix v21", lambda i, o: [T / "cmix" / "cmix", "-c", i, o],
             lambda i, o: [T / "cmix" / "cmix", "-d", i, o], None),
    "paq8px": ("paq8px -9L", lambda i, o: [T / "paq8px" / "build" / "paq8px", "-9L", i, o],
               lambda i, o: [T / "paq8px" / "build" / "paq8px", "-d", i, o], None),
    # default (Transformer) profile. Its model is sized for 100 MB+ inputs, so it does poorly on
    # these 150-350 KB files; the "lstm" profile compresses better (3.26 vs 4.13 bits/byte on 64 KB
    # of wiki_tr) but does not decompress correctly in this release (checked with -T 1 and -T 8).
    "nncp": ("nncp (CPU)", lambda i, o: [NNCP / "nncp", "-q", "-T", "8", "c", i, o],
             lambda i, o: [NNCP / "nncp", "-q", "-T", "8", "d", i, o], NNCP),
    "ts_zip": ("ts_zip (CPU)", lambda i, o: [TSZ / "ts_zip", "-q", "-T", "8", "c", i, o],
               lambda i, o: [TSZ / "ts_zip", "-q", "-T", "8", "d", i, o], TSZ),
}


def bench(data: bytes, comp, decomp, cwd) -> tuple[int, float, float]:
    with tempfile.TemporaryDirectory() as d:
        src, arc, back = Path(d) / "in.txt", Path(d) / "in.cmp", Path(d) / "out.txt"
        src.write_bytes(data)
        t = time.perf_counter()
        subprocess.run([str(x) for x in comp(src, arc)], check=True, cwd=cwd, capture_output=True)
        tc = time.perf_counter() - t
        t = time.perf_counter()
        subprocess.run([str(x) for x in decomp(arc, back)], check=True, cwd=cwd, capture_output=True)
        td = time.perf_counter() - t
        if back.read_bytes() != data:
            raise RuntimeError("round trip failed")
        return arc.stat().st_size, tc, td


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--methods", nargs="*", default=list(METHODS))
    ap.add_argument("--datasets", nargs="*")
    ap.add_argument("--sizes", type=int, nargs="*", default=[64, 0])
    args = ap.parse_args()
    files = sorted(DATA.glob("*.txt"))
    if args.datasets:
        files = [f for f in files if f.stem in args.datasets]
    out = RESULTS / "baselines.csv"
    for key in args.methods:
        label, c, d, cwd = METHODS[key]
        if not shutil.which(str(c(Path("x"), Path("y"))[0])):
            print(f"!! {key}: not built ({c(Path('x'), Path('y'))[0]}); run bench/build_tools.sh")
            continue
        for f in files:
            full = f.read_bytes()
            for kb in args.sizes:
                if kb and len(full) < kb * 1024:
                    continue
                data = full if kb == 0 else full[: kb * 1024].decode("utf-8", "ignore").encode()
                size, tc, td = bench(data, c, d, cwd)
                row = {"method": label, "dataset": f.stem, "size_kb": kb or round(len(data) / 1024),
                       "full": kb == 0, "bytes": len(data), "compressed": size,
                       "bits_per_byte": 8 * size / len(data), "ratio": len(data) / size,
                       "compress_kBps": len(data) / 1024 / tc, "decompress_kBps": len(data) / 1024 / td}
                with open(out.with_suffix(".lock"), "w") as lk:
                    fcntl.flock(lk, fcntl.LOCK_EX)
                    old = pd.read_csv(out)
                    old = old[~((old.method == label) & (old.dataset == f.stem) & (old.size_kb == row["size_kb"]))]
                    pd.concat([old, pd.DataFrame([row])]).to_csv(out, index=False)
                print(f"{label:14s} {f.stem:12s} {row['size_kb']:4d} KB  {row['bits_per_byte']:.3f} bpb  "
                      f"{row['compress_kBps']:.2f} KB/s", flush=True)


if __name__ == "__main__":
    main()
