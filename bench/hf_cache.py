"""Download / evict model weights in the Hugging Face cache (for machines with limited disk).

Only the files a causal LM needs are fetched: config, tokenizer, and ONE weight format
(safetensors if the repo has it, else PyTorch .bin). Duplicates such as `original/*.pth`,
GGUF, ONNX, Flax or TF weights are skipped.

Usage:
  python bench/hf_cache.py fetch Qwen3-4B TR-Gemma-9B      # registry labels or HF ids
  python bench/hf_cache.py evict Qwen3-4B
  python bench/hf_cache.py ls
"""

import argparse
import errno
import sys
import time
from pathlib import Path

from huggingface_hub import HfApi, scan_cache_dir, snapshot_download
from huggingface_hub.errors import (
    EntryNotFoundError, GatedRepoError, RepositoryNotFoundError, RevisionNotFoundError,
)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bench.registry import by_label  # noqa: E402

COMMON = ["*.json", "tokenizer*", "*.model", "*.tiktoken", "vocab*", "merges.txt", "*.txt"]
RETRIES = 6           # attempts per fetch; waits 30, 60, ... 150 s in between (~7.5 min total)
RETRY_WAIT_S = 30
# Errors that retrying cannot fix: wrong/gated repo, or a full disk.
FATAL = (RepositoryNotFoundError, GatedRepoError, RevisionNotFoundError, EntryNotFoundError)
SKIP = ["original/*", "*.gguf", "onnx/*", "*.onnx", "*.msgpack", "*.h5", "*.ot", "*.pth", "training_args.bin"]


def _hf_id(name: str) -> str:
    try:
        return by_label(name).hf_id
    except KeyError:
        return name


def fetch(name: str) -> float:
    """Download a model, retrying transient network errors; returns the size in GB.

    Partial downloads resume from the cache, so a retry only fetches what is missing.
    """
    repo = _hf_id(name)
    for attempt in range(1, RETRIES + 1):
        try:
            return _fetch_once(repo)
        except FATAL:
            raise
        except OSError as ex:
            if ex.errno == errno.ENOSPC or attempt == RETRIES:
                raise
            err = ex
        except Exception as ex:  # httpx / requests connection errors, timeouts, 5xx
            if attempt == RETRIES:
                raise
            err = ex
        wait = RETRY_WAIT_S * attempt
        print(f"   retry {attempt}/{RETRIES - 1} fetching {repo} in {wait}s: "
              f"{type(err).__name__}: {err}", flush=True)
        time.sleep(wait)
    raise AssertionError("unreachable")


def _fetch_once(repo: str) -> float:
    files = HfApi().model_info(repo).siblings
    has_st = any(s.rfilename.endswith(".safetensors") for s in files)
    allow = COMMON + (["*.safetensors"] if has_st else ["*.bin"])
    skip = list(SKIP)
    if any(s.rfilename.startswith("model") and s.rfilename.endswith(".safetensors") for s in files):
        skip.append("consolidated*.safetensors")  # Mistral-native duplicate of the HF shards
    path = Path(snapshot_download(repo, allow_patterns=allow, ignore_patterns=skip))
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file()) / 1e9


def evict(name: str) -> float:
    """Delete every cached revision of a model; returns freed GB."""
    repo = _hf_id(name)
    cache = scan_cache_dir()
    revs = [r.commit_hash for e in cache.repos if e.repo_id == repo for r in e.revisions]
    if not revs:
        return 0.0
    strat = cache.delete_revisions(*revs)
    strat.execute()
    return strat.expected_freed_size / 1e9


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "evict", "ls"])
    ap.add_argument("models", nargs="*")
    a = ap.parse_args()
    if a.cmd == "ls":
        for e in sorted(scan_cache_dir().repos, key=lambda e: -e.size_on_disk):
            print(f"{e.size_on_disk / 1e9:7.2f} GB  {e.repo_id}")
        return
    for m in a.models:
        t = time.time()
        gb = fetch(m) if a.cmd == "fetch" else evict(m)
        dt = time.time() - t
        print(f"{a.cmd} {m}: {gb:.2f} GB in {dt:.0f}s" + (f" ({gb * 1000 / dt:.0f} MB/s)" if a.cmd == "fetch" and dt > 1 else ""),
              flush=True)


if __name__ == "__main__":
    main()
