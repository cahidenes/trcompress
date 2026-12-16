#!/usr/bin/env bash
# GPU runs for the 2026-12-14 round (all 4-bit NF4), one model at a time, each started only
# when no other process is using the GPU (fetch -> run -> evict):
#   probe   Gemma4-E4B: which modules nf4 breaks (bench/nf4_probe.py)
#   full    the big_machine.py set (L2 chunk 512 on all datasets, chunk sweep, codec 64 KB)
#   dump    per-token bits at K=0 on all datasets (paired tests, word analysis)
#   ctx     sliding-window sweep K=128/512 on the Turkish datasets, and K=1536 with per-token dump
# Usage: bench/gap_runs.sh STEP:LABEL ...   e.g. bench/gap_runs.sh probe:Gemma4-E4B full,dump,ctx:Llama3-8B
set -u
cd "$(dirname "$0")/.."
PY=.venv/bin/python
TR=(wiki_tr wiki_tr_new lit_tr talk_tr flores_tr)
ALL=(flores_tr flores_en wiki_tr wiki_tr_new lit_tr talk_tr wiki_en)
CODEC_DS=(wiki_tr wiki_tr_new lit_tr talk_tr flores_tr wiki_en)

hf_id() { $PY -c "import sys; sys.path.insert(0, '.'); from bench.registry import by_label; print(by_label('$1').hf_id)"; }

# Wait until the GPU has no compute process but ours and at least 14 GB free.
wait_gpu() {
  local said=0
  while true; do
    local procs free
    procs=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader | grep -c .)
    free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
    if [ "$procs" -eq 0 ] && [ "$free" -ge 14000 ]; then return; fi
    [ $said -eq 0 ] && echo "   $(date +%H:%M) waiting for the GPU ($procs compute processes, $free MiB free)" && said=1
    sleep 60
  done
}

step() {  # name log cmd...
  local name=$1 log=$2; shift 2
  wait_gpu
  echo "\$ $*" >> "$log"
  if "$@" >> "$log" 2>&1; then echo "   $(date +%H:%M) ok $name"; else echo "   $(date +%H:%M) !! $name (see $log)"; fi
}

for job in "$@"; do
  steps=${job%%:*}; m=${job#*:}
  id=$(hf_id "$m")
  log=logs/gap_$m.log
  echo "== $(date +%H:%M) $m ($id): $steps"
  if ! $PY bench/hf_cache.py fetch "$id" >> "$log" 2>&1; then echo "!! $m: fetch failed (gated?)"; continue; fi
  ent=($PY bench/entropy.py --models "$m" --device cuda --dtype nf4)
  # 7-9B nf4 with 2048-token windows: one window per forward pass fits 16 GB
  big=$($PY -c "import sys; sys.path.insert(0, '.'); from bench.registry import by_label; print(int((by_label('$m').params_m or 0) > 6000))")
  kb=(); [ "$big" = 1 ] && kb=(--batch 1)
  cb=32; [ "$big" = 1 ] && cb=8
  for s in ${steps//,/ }; do
    case $s in
      probe) step "nf4 probe" "$log" $PY bench/nf4_probe.py --model "$m" ;;
      full)
        step "L2 chunk 512" "$log" "${ent[@]}" --chunk 512 --datasets "${ALL[@]}"
        step "L2 chunk sweep" "$log" "${ent[@]}" --chunk 64 128 256 1024 2048 4096 --datasets wiki_tr lit_tr flores_tr
        codec=($PY bench/run.py --models "$m" --device cuda --dtype nf4 --chunks 512 --kb 64 --batches $cb)
        step "codec ac" "$log" "${codec[@]}" --coders ac --datasets "${CODEC_DS[@]}"
        step "codec rank" "$log" "${codec[@]}" --coders rank-zlib rank-xz --datasets wiki_tr flores_tr ;;
      dump) step "dump K=0" "$log" "${ent[@]}" --chunk 512 --dump --datasets "${ALL[@]}" ;;
      ctx)
        step "context 128/512" "$log" "${ent[@]}" --chunk 512 --context 128 512 --datasets "${TR[@]}"
        step "context 1536 + dump" "$log" "${ent[@]}" --chunk 512 --context 1536 --dump "${kb[@]}" --datasets "${TR[@]}" ;;
      *) echo "!! unknown step $s" ;;
    esac
  done
  [ "${KEEP:-0}" = 1 ] || { $PY bench/hf_cache.py evict "$id" >> "$log" 2>&1 && echo "   evicted $m"; }
done
echo "ALL DONE $(date +%H:%M)"
