#!/usr/bin/env bash
# GPU runs for the follow-up analysis (2026-12-11), one model at a time (fetch -> run -> evict):
#   1. per-token bits (entropy.py --dump), chunk 512, all datasets -> paired tests, word analysis
#   2. sliding-window context sweep (entropy.py --context), chunk 512, Turkish datasets
#   3. real codec with context (run.py --contexts), Bilge-9B only
# Usage: bench/analysis_runs.sh [LABEL ...]   (default: the top Turkish models)
set -u
cd "$(dirname "$0")/.."
PY=.venv/bin/python
TR=(wiki_tr wiki_tr_new lit_tr talk_tr flores_tr)
ALL=(flores_tr flores_en wiki_tr wiki_tr_new lit_tr talk_tr wiki_en)
MODELS=("${@:-Bilge-9B Kumru-2B TR-Gemma-9B Qwen3.5-9B Ministral3-8B Gemma4-E4B EuroLLM1.5-9B}")
read -r -a MODELS <<< "${MODELS[*]}"

hf_id() { $PY -c "import sys; sys.path.insert(0, '.'); from bench.registry import by_label; print(by_label('$1').hf_id)"; }

for m in "${MODELS[@]}"; do
  id=$(hf_id "$m")
  log=logs/analysis_$m.log
  echo "== $m ($id)"
  if ! $PY bench/hf_cache.py fetch "$id" >> "$log" 2>&1; then echo "!! $m: fetch failed (gated?)"; continue; fi
  # Gemma4-E4B is broken by nf4 (results/analysis.md): bf16, partly CPU-offloaded. Needs the GPU to
  # itself: its 5 GB per-layer embedding is moved onto the GPU at every forward (and a budget
  # of 6 GB breaks loading: "Tensor on device meta").
  if [ "$m" = Gemma4-E4B ]; then q=(--dtype bfloat16 --gpu-mem-gb 12); else q=(--dtype nf4); fi
  ent=($PY bench/entropy.py --models "$m" --device cuda "${q[@]}" --chunk 512)
  "${ent[@]}" --dump --datasets "${ALL[@]}" >> "$log" 2>&1 && echo "   ok dump" || echo "   !! dump"
  "${ent[@]}" --context 128 512 1536 --datasets "${TR[@]}" >> "$log" 2>&1 && echo "   ok context sweep" || echo "   !! context sweep"
  if [ "$m" = Bilge-9B ]; then
    run=($PY bench/run.py --models "$m" --device cuda --dtype nf4 --chunks 512 --coders ac)
    "${run[@]}" --datasets wiki_tr_new lit_tr flores_tr --kb 64 --batches 8 --contexts 0 128 512 >> "$log" 2>&1 \
      && echo "   ok codec 64KB" || echo "   !! codec 64KB"
    "${run[@]}" --datasets wiki_tr_new --kb 0 --batches 8 --contexts 0 512 >> "$log" 2>&1 \
      && echo "   ok codec full" || echo "   !! codec full"
  fi
  $PY bench/hf_cache.py evict "$id" >> "$log" 2>&1 && echo "   evicted"
done
echo "ALL DONE"
