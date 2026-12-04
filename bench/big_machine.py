"""Full benchmark on the GPU machine, one model at a time (download -> run -> evict).

Everything runs in 4-bit NF4 (bitsandbytes, bf16 compute): even the 9B models fit in VRAM, so
there is no CPU offload. Per model (bench/registry.py order, smallest first):
  L2 main      entropy.py   nf4, every dataset in full, chunk 512
  L2 context   entropy.py   nf4, chunks 64..4096 on wiki_tr / lit_tr / flores_tr
  L2 bf16 ref  entropy.py   bf16, every dataset, chunk 512 - what 4-bit costs (models <= BF16_REF_MAX_M)
  L3 codec     run.py       nf4 on the GPU, 64 KB per dataset, chunk 512, batch 32:
                            ac on 6 datasets, rank-zlib / rank-xz on wiki_tr + flores_tr
Models bigger than KEEP_MAX_M are evicted from the HF cache afterwards (disk is limited); the
next model is downloaded while the current one runs, once there is room for it. Logs go to
logs/big_<label>.log.

Usage: python bench/big_machine.py [--only LABEL ...] [--skip-l3]
"""

import argparse
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bench.hf_cache import evict, fetch  # noqa: E402
from bench.registry import MODELS  # noqa: E402

PY = sys.executable
LOGS = ROOT / "logs"
ALL_DS = ["flores_tr", "flores_en", "wiki_tr", "wiki_tr_new", "lit_tr", "talk_tr", "wiki_en"]
CODEC_DS = ["wiki_tr", "wiki_tr_new", "lit_tr", "talk_tr", "flores_tr", "wiki_en"]
BF16_REF_MAX_M = 4500  # bf16 weights fit fully in VRAM (reference run for the 4-bit cost)
QUANT = "nf4"
KEEP_MAX_M = 2000     # keep small models cached for later CPU runs / ablations
DISK_SLACK_GB = 8     # free space to keep beyond the next model's download


def run(cmd: list[str], log) -> int:
    log.write(f"\n$ {' '.join(cmd)}\n")
    log.flush()
    t = time.time()
    rc = subprocess.call(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=ROOT)
    log.write(f"# exit {rc} after {time.time() - t:.0f}s\n")
    log.flush()
    return rc


def steps(e, args) -> list[list[str]]:
    p = e.params_m or 0
    ent = [PY, "bench/entropy.py", "--models", e.label, "--device", "cuda"]
    out = [] if args.codec_only else [
        ent + ["--dtype", QUANT, "--chunk", "512", "--datasets", *ALL_DS],
        ent + ["--dtype", QUANT, "--chunk", "64", "128", "256", "1024", "2048", "4096",
               "--datasets", "wiki_tr", "lit_tr", "flores_tr"],
    ]
    if p <= BF16_REF_MAX_M and not args.codec_only:
        out.append(ent + ["--dtype", "bfloat16", "--chunk", "512", "--datasets", *ALL_DS])
    if args.skip_l3:
        return out
    codec = [PY, "bench/run.py", "--models", e.label, "--device", "cuda", "--dtype", QUANT,
             "--chunks", "512", "--kb", "64", "--batches", str(args.codec_batch)]
    out += [codec + ["--coders", "ac", "--datasets", *CODEC_DS],
            codec + ["--coders", "rank-zlib", "rank-xz", "--datasets", "wiki_tr", "flores_tr"]]
    return out


def download_gb(hf_id: str) -> float:
    """Bytes the download will take (bf16 safetensors ~ 2 bytes/param; fall back to that)."""
    try:
        from huggingface_hub import HfApi
        files = HfApi().model_info(hf_id, files_metadata=True).siblings
        st = {f.rfilename: f.size or 0 for f in files if f.rfilename.endswith(".safetensors")}
        if any(n.startswith("model") for n in st):  # hf_cache.fetch skips the Mistral duplicate
            st = {n: v for n, v in st.items() if not n.startswith("consolidated")}
        st = list(st.values())
        if st:
            return sum(st) / 1e9
    except Exception:
        pass
    return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--skip-l3", action="store_true")
    ap.add_argument("--codec-only", action="store_true", help="only the bench/run.py codec steps")
    ap.add_argument("--codec-batch", type=int, default=32,
                    help="chunks per forward pass for codec steps (8 fits 7-9B nf4 in 16 GB)")
    args = ap.parse_args()
    models = sorted(MODELS, key=lambda e: e.params_m or 0)
    if args.only:
        models = [e for e in models if e.label in args.only]
    LOGS.mkdir(exist_ok=True)

    pre: dict[str, threading.Thread] = {}
    evicted: dict[str, threading.Event] = {}

    def prefetch(e, cur):
        gone = evicted.setdefault(cur.label, threading.Event())
        def go():
            dl = download_gb(e.hf_id) or 2 * (e.params_m or 0) / 1e3
            need = dl + DISK_SLACK_GB
            # Waiting only helps if the current model gets evicted afterwards; small models are
            # kept, so waiting on them would deadlock. Then just download if it fits at all.
            if (cur.params_m or 0) > KEEP_MAX_M:
                # Once it is evicted nothing else frees space, so stop waiting then.
                while shutil.disk_usage(ROOT).free / 1e9 < need and not gone.wait(20):
                    pass
            free = shutil.disk_usage(ROOT).free / 1e9
            if free < dl + 1:
                print(f"!! prefetch {e.label}: needs {dl:.1f} GB, only {free:.1f} GB free", flush=True)
                return
            if free < need:
                print(f"   warn: prefetch {e.label} with only {free:.1f} GB free", flush=True)
            try:
                fetch(e.hf_id)
            except Exception as ex:  # the main loop retries and reports
                print(f"!! prefetch {e.label}: {ex}", flush=True)
        pre[e.label] = threading.Thread(target=go, daemon=True)
        pre[e.label].start()

    for i, e in enumerate(models):
        t0 = time.time()
        if e.label in pre:
            pre[e.label].join()
        gb = fetch(e.hf_id)
        if i + 1 < len(models):
            prefetch(models[i + 1], e)
        print(f"== [{i + 1}/{len(models)}] {e.label} ({gb:.1f} GB on disk)", flush=True)
        with open(LOGS / f"big_{e.label}.log", "a") as log:
            for cmd in steps(e, args):
                rc = run(cmd, log)
                print(f"   {'ok ' if rc == 0 else f'!! rc={rc}'} {' '.join(cmd[1:3])} "
                      f"{' '.join(c for c in cmd[3:] if not c.startswith('/'))[:110]}", flush=True)
        if (e.params_m or 0) > KEEP_MAX_M:
            print(f"   evicted {evict(e.hf_id):.1f} GB", flush=True)
        evicted.setdefault(e.label, threading.Event()).set()
        print(f"   done in {(time.time() - t0) / 60:.1f} min, disk free "
              f"{shutil.disk_usage(ROOT).free / 1e9:.0f} GB", flush=True)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
