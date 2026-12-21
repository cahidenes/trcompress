#!/usr/bin/env bash
# The two presets on whole files: real codec, 4-bit NF4, arithmetic coding, 512-token chunks.
#   small  8 streams, 1536 tokens of context
#   fast   32 streams, 512 tokens of context (16 streams for TR-Gemma-9B, which runs out of memory at 32)
# One model at a time (fetch -> run -> evict). Steps in logs/preset_done.txt are skipped, so it can be
# restarted. Usage: bench/preset_runs.sh [LABEL ...]
set -u
cd "$(dirname "$0")/.." > /dev/null
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=.venv/bin/python
DONE=logs/preset_done.txt; mkdir -p logs; touch "$DONE"
DATA=(law_tr_dec news_tr_dec talk_tr_dec talk_tr flores_tr wiki_tr_dec parl_tr_dec wiki_tr wiki_tr_new lit_tr)
MODELS=("$@"); [ $# -eq 0 ] && MODELS=(TR-Gemma-9B Bilge-9B EuroLLM1.5-9B Kumru-2B)
bad=0
for m in "${MODELS[@]}"; do
  log=logs/preset_$m.log
  todo=0
  for d in "${DATA[@]}"; do for p in small fast; do grep -qxF "$m|$p|$d" "$DONE" || todo=1; done; done
  [ $todo = 0 ] && continue
  echo "== $(date +%H:%M) $m"
  id=$($PY -c "import sys; sys.path.insert(0, '.'); from bench.registry import by_label as b; print(b('$m').hf_id)")
  $PY bench/hf_cache.py fetch "$id" >> "$log" 2>&1 || { echo "!! $m: fetch failed"; bad=1; continue; }
  for p in fast small; do
    if [ $p = fast ]; then B=32 K=512; else B=8 K=1536; fi
    # 32 x 1024 cached tokens are ~11 GB for Gemma-2-9B, on top of the weights: too much for 16 GB
    [ $m = TR-Gemma-9B ] && [ $p = fast ] && B=16
    left=(); for d in "${DATA[@]}"; do grep -qxF "$m|$p|$d" "$DONE" || left+=("$d"); done
    [ ${#left[@]} = 0 ] && continue
    while [ "$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)" -lt 14000 ]; do sleep 30; done
    $PY bench/run.py --models "$m" --device cuda --dtype nf4 --coders ac --chunks 512 --batches $B \
      --contexts $K --kb 0 --ideal-batch 2 --datasets "${left[@]}" 2>&1 | tee -a "$log" | while read -r line; do
        echo "$(date +%H:%M) $line"
        for d in "${left[@]}"; do
          [[ "$line" == *" $d "*"ok=True"* ]] && echo "$m|$p|$d" >> "$DONE"
        done
      done
  done
  miss=0; for d in "${DATA[@]}"; do for p in small fast; do grep -qxF "$m|$p|$d" "$DONE" || miss=1; done; done
  if [ $miss = 0 ]; then $PY bench/hf_cache.py evict "$id" >> "$log" 2>&1; else echo "!! $m incomplete"; bad=1; fi
done
echo "ALL DONE $(date +%H:%M) bad=$bad"
exit $bad
