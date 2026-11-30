#!/usr/bin/env bash
# Layer 2 on the laptop: one model at a time (RAM limit), local models (<= 774M) in fp32.
# 1B+ models run on the bigger machine: bf16 is emulated and very slow on this CPU.
# FLORES (full) was run separately: bench/entropy.py --where local --datasets flores_tr flores_en
set -u
cd "$(dirname "$0")/.."
uv run python bench/entropy.py --where local --datasets wiki_tr wiki_tr_new lit_tr --max-kb 150 2>&1 \
  | grep --line-buffered -E "==|bpb|!!"
echo "LAYER2 DONE"
