"""Classic general-purpose compressors as baselines.

Each dataset is compressed whole and as prefixes of several sizes (classic compressors need
data to "warm up", LLM compressors do not), measuring size and (de)compression speed.
Writes results/baselines.csv.

Usage: python bench/baselines.py [--datasets ...] [--sizes 1 4 16 64 0]   (KB, 0 = full)
"""

import argparse
import bz2
import gzip
import lzma
import sys
import time
from pathlib import Path

import brotli
import pandas as pd
import pyppmd
import zstandard

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
ROOT = Path(__file__).resolve().parent.parent
DATA, RESULTS = ROOT / "data", ROOT / "results"

COMPRESSORS = {
    "gzip -9": (lambda b: gzip.compress(b, 9, mtime=0), gzip.decompress),
    "bzip2 -9": (lambda b: bz2.compress(b, 9), bz2.decompress),
    "xz -9e": (lambda b: lzma.compress(b, preset=9 | lzma.PRESET_EXTREME), lzma.decompress),
    "zstd -22": (lambda b: zstandard.ZstdCompressor(level=22).compress(b),
                 lambda b: zstandard.ZstdDecompressor().decompress(b)),
    "brotli -11": (lambda b: brotli.compress(b, quality=11, lgwin=24), brotli.decompress),
    # PPMd var.H, order 6, 256 MB: the PPM text model used by 7-Zip; strongest classic baseline here
    "ppmd o6": (lambda b: len(b).to_bytes(4, "little") + pyppmd.compress(b, max_order=6, mem_size=256 << 20),
                lambda b: pyppmd.decompress(b[4:], max_order=6, mem_size=256 << 20)),
}


def bench(data: bytes, comp, decomp, reps: int = 3) -> tuple[int, float, float]:
    best_c = best_d = float("inf")
    for _ in range(reps):
        t = time.perf_counter(); blob = comp(data); best_c = min(best_c, time.perf_counter() - t)
        t = time.perf_counter(); out = decomp(blob); best_d = min(best_d, time.perf_counter() - t)
        assert out == data, "baseline round-trip failed"
    return len(blob), best_c, best_d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="*")
    ap.add_argument("--sizes", type=int, nargs="*", default=[1, 4, 16, 64, 0])
    args = ap.parse_args()
    files = sorted(DATA.glob("*.txt"))
    if args.datasets:
        files = [f for f in files if f.stem in args.datasets]
    rows = []
    for f in files:
        full = f.read_bytes()
        for kb in args.sizes:
            data = full if kb == 0 else full[: kb * 1024].decode("utf-8", "ignore").encode()
            if kb and len(full) < kb * 1024:
                continue
            for name, (c, d) in COMPRESSORS.items():
                size, tc, td = bench(data, c, d)
                rows.append({"method": name, "dataset": f.stem, "size_kb": kb or round(len(data) / 1024),
                             "full": kb == 0, "bytes": len(data), "compressed": size,
                             "bits_per_byte": 8 * size / len(data), "ratio": len(data) / size,
                             "compress_kBps": len(data) / 1024 / tc, "decompress_kBps": len(data) / 1024 / td})
        full_rows = [r for r in rows if r["dataset"] == f.stem and r["full"]]
        print(f.stem, "  ".join(f"{r['method']}={r['bits_per_byte']:.3f}" for r in full_rows), flush=True)
    RESULTS.mkdir(exist_ok=True)
    out, new = RESULTS / "baselines.csv", pd.DataFrame(rows)
    if out.exists():  # keep other datasets and the baselines_ext.py methods
        old = pd.read_csv(out)
        redone = old.method.isin(new.method) & old.dataset.isin(new.dataset)
        new = pd.concat([old[~redone], new], ignore_index=True)
    new.to_csv(out, index=False)


if __name__ == "__main__":
    main()
