"""Layer 3 on ONE CPU core: the real codec (bench/run.py --single), fp32, 1 thread, pinned.

Same setting as the GPU codec rows (64 KB per dataset, chunk 512, batch 32), so sizes and speeds
can be compared. Two phases, both written to results/codec_cpu1.csv:
  parallel  up to --jobs runs at once, each pinned to its own core. Covers every model x dataset.
            The runs share memory bandwidth, L3 and the power budget, so these times are
            UPPER BOUNDS on the 1-core time, and P-cores are faster than E-cores.
  solo      one run at a time on a P-core with the machine otherwise idle: the true 1-core time.
Column `parallel` is the most runs that were active at any moment of that run (1 = solo).

A separate CSV because run.py's codec.csv update is not safe with concurrent writers.
Finished jobs are skipped on restart. Logs: logs/cpu1/.

Usage: python bench/cpu1.py [--jobs 16] [--phase solo parallel] [--only LABEL ...]
"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bench.big_machine import CODEC_DS, KEEP_MAX_M  # noqa: E402
from bench.registry import MODELS  # noqa: E402

OUT = ROOT / "results" / "codec_cpu1.csv"
LOGS = ROOT / "logs" / "cpu1"
RANK_DS = ["wiki_tr", "flores_tr"]  # rank coders only here, as on the GPU


def cpu_list(path: str) -> list[int]:
    out = []
    for part in Path(path).read_text().strip().split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def core_types() -> dict[int, str]:
    """Core id -> "P" / "E", P-cores first (all "P" on a non-hybrid CPU)."""
    try:
        p, e = cpu_list("/sys/devices/cpu_core/cpus"), cpu_list("/sys/devices/cpu_atom/cpus")
    except FileNotFoundError:
        p, e = sorted(os.sched_getaffinity(0)), []
    return {**{c: "P" for c in p}, **{c: "E" for c in e}}


def cpu_name() -> str:
    for line in Path("/proc/cpuinfo").read_text().splitlines():
        if line.startswith("model name"):
            return line.split(":", 1)[1].strip()
    return "unknown"


def available_gb() -> float:
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable"):
            return int(line.split()[1]) / 2**20
    return 0.0


def need_gb(e) -> float:
    """Peak RAM of one run: fp32 weights, loading, KV cache, and [32, vocab] distributions."""
    return 4 * e.params_m / 1000 * 1.25 + 3.0


def save(rows: list[dict]) -> None:
    df = pd.DataFrame(rows)
    if OUT.exists():
        df = pd.concat([pd.read_csv(OUT), df], ignore_index=True)
    tmp = OUT.with_suffix(".tmp")
    df.to_csv(tmp, index=False)
    tmp.replace(OUT)


def done_keys() -> set:
    if not OUT.exists():
        return set()
    df = pd.read_csv(OUT)
    return set(zip(df.model, df.dataset, df.coder, df.phase))


def run_phase(phase: str, jobs: list, cores: list[int], types: dict, args) -> list[str]:
    free, running, failed = list(cores), [], []
    budget = available_gb() - args.reserve_gb
    while jobs or running:
        # Start whatever fits: the first queued job within the RAM budget, on the first free core.
        while free and jobs:
            used = sum(need_gb(r["e"]) for r in running)
            i = next((i for i, (e, _, _) in enumerate(jobs) if used + need_gb(e) <= budget), None)
            if i is None:
                if not running:
                    failed += [f"{e.label}/{ds} (RAM)" for e, ds, _ in jobs]
                    jobs.clear()
                break
            e, ds, coders = jobs.pop(i)
            core = free.pop(0)
            name = f"{phase}_{e.label}_{ds}_{'+'.join(coders)}"
            cmd = ["taskset", "-c", str(core), sys.executable, "bench/run.py", "--single",
                   "--models", e.label, "--datasets", ds, "--coders", *coders, "--threads", "1",
                   "--kb", str(args.kb), "--chunks", "512", "--batches", str(args.batch)]
            env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                   "HF_HUB_OFFLINE": "1", "CUDA_VISIBLE_DEVICES": ""}
            out, err = open(LOGS / f"{name}.jsonl", "w"), open(LOGS / f"{name}.err", "w")
            p = subprocess.Popen(cmd, stdout=out, stderr=err, cwd=ROOT, env=env)
            out.close(), err.close()
            running.append({"p": p, "e": e, "ds": ds, "coders": coders, "core": core,
                            "name": name, "t0": time.time(), "peak": 0})
        for r in running:
            r["peak"] = max(r["peak"], len(running))
        time.sleep(1)
        for r in [r for r in running if r["p"].poll() is not None]:
            running.remove(r)
            free.append(r["core"])
            free.sort(key=cores.index)
            rows = [json.loads(x) for x in (LOGS / f"{r['name']}.jsonl").read_text().splitlines()]
            good = [x for x in rows if "error" not in x]
            for x in good:
                x.update(hardware=cpu_name(), phase=phase, core=r["core"],
                         core_type=types[r["core"]], parallel=r["peak"])
                print(f"{phase:8s} {x['model']:15s} {x['dataset']:11s} {x['coder']:9s} "
                      f"core {x['core']:2d}{x['core_type']} x{x['parallel']:<2d} {x['bits_per_byte']:.3f} bpb  "
                      f"enc {x['compress_s']:.0f}s dec {x['decompress_s']:.0f}s  ok={x['roundtrip_ok']}  "
                      f"{x['peak_rss_mb']:.0f} MB", flush=True)
            if good:
                save(good)
            if r["p"].returncode or len(good) != len(r["coders"]):
                failed.append(r["name"])
                print(f"!! {r['name']} rc={r['p'].returncode}, {len(good)}/{len(r['coders'])} rows, "
                      f"see logs/cpu1/{r['name']}.err", flush=True)
    return failed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=16)
    ap.add_argument("--phase", nargs="+", default=["solo", "parallel"], choices=["parallel", "solo"])
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--kb", type=int, default=64)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--solo-datasets", nargs="+", default=["wiki_tr"])
    ap.add_argument("--reserve-gb", type=float, default=4, help="RAM left for the rest of the system")
    args = ap.parse_args()
    LOGS.mkdir(parents=True, exist_ok=True)
    types = core_types()
    models = [e for e in MODELS if e.params_m <= KEEP_MAX_M and (not args.only or e.label in args.only)]
    models.sort(key=lambda e: -e.params_m)  # longest runs first, small ones fill the gaps
    failed = []
    for phase in args.phase:
        done = done_keys()
        if phase == "parallel":
            want = [(e, ds, (c,)) for e in models for ds in CODEC_DS
                    for c in ("ac", "rank-zlib", "rank-xz") if c == "ac" or ds in RANK_DS]
            cores = list(types)[: args.jobs]
        else:
            want = [(e, ds, ("ac",)) for e in reversed(models) for ds in args.solo_datasets]
            cores = [2 if types.get(2) == "P" else next(iter(types))]
        jobs = [j for j in want if (j[0].label, j[1], j[2][0], phase) not in done]
        print(f"== {phase}: {len(jobs)} runs on cores {cores}", flush=True)
        failed += run_phase(phase, jobs, cores, types, args)
    print(f"!! failed: {' '.join(failed)}" if failed else "ALL DONE", flush=True)
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
