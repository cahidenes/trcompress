#!/usr/bin/env bash
# The benchmark of big_machine.py + gap_runs.sh on the post-cutoff corpora (bench/fetch_unseen.py),
# one model at a time (fetch -> run -> evict), strongest models first:
#   main    ideal size, 4-bit NF4, chunk 512, all new datasets (+ per-token dump for TOP models)
#   bf16    the same in bf16 for models up to 4.5B, and for Gemma4-E4B (nf4 breaks it)
#   sweep   chunk lengths 64..4096 on three datasets
#   codec   real codec, 64 KB samples, batch 32 (round trips checked)
#   ctx     TOP models: sliding-window context 128/512, and 1536 with per-token dump
# A step whose log already says "ok" in logs/unseen_done.txt is skipped, so it can be restarted.
# Usage: bench/unseen_runs.sh [LABEL ...]
set -u
cd "$(dirname "$0")/.." > /dev/null
PY=.venv/bin/python
DONE=logs/unseen_done.txt; touch "$DONE"
TR=(wiki_tr_dec talk_tr_dec parl_tr_dec law_tr_dec news_tr_dec mfa_tr)
ALL=("${TR[@]}" mfa_en wiki_en_dec)
CODEC=(wiki_tr_dec talk_tr_dec parl_tr_dec law_tr_dec news_tr_dec wiki_en_dec)
SWEEP=(wiki_tr_dec parl_tr_dec news_tr_dec)
TOP=" Bilge-9B EuroLLM1.5-9B TR-Gemma-9B Gemma2-9B Ministral3-8B Qwen3.5-9B Kumru-2B TR-Llama-8B Llama3-8B "
REST="Gemma4-E4B Qwen3.5-4B Gemma4-E2B Ministral3-3B Granite4.1-8B Olmo3-7B SmolLM3-3B Granite4.1-3B
  LFM2.5-2.6B Qwen3.5-2B LFM3-1.7B Granite4.0-1B LFM2.5-1.2B Qwen3.5-0.8B LFM2.5-350M Granite4.0-350M
  LFM2.5-230M TR-GPT2-124M GPT2-124M"
MODELS=("$@"); [ $# -eq 0 ] && read -r -a MODELS <<< "$(echo $TOP $REST)"

info() { $PY -c "import sys; sys.path.insert(0, '.'); from bench.registry import by_label as b; e = b('$1'); print(e.hf_id, int(e.params_m))"; }

wait_gpu() {
  while [ "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader | grep -c .)" -ne 0 ] ||
        [ "$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)" -lt 14000 ]; do sleep 30; done
}

step() {  # name cmd...
  local key="$m|$1"; shift
  grep -qxF "$key" "$DONE" && return
  wait_gpu
  echo "\$ $*" >> "$log"
  if "$@" >> "$log" 2>&1; then echo "$key" >> "$DONE"; echo "   $(date +%H:%M) ok $key"
  else echo "   $(date +%H:%M) !! $key (see $log)"; fi
}

for m in "${MODELS[@]}"; do
  read -r id p <<< "$(info "$m")"
  log=logs/unseen_$m.log
  echo "== $(date +%H:%M) $m"
  if ! $PY bench/hf_cache.py fetch "$id" >> "$log" 2>&1; then echo "!! $m: fetch failed"; continue; fi
  ent=($PY bench/entropy.py --models "$m" --device cuda)
  if [ "$m" = Gemma4-E4B ]; then
    step bf16 "${ent[@]}" --dtype bfloat16 --gpu-mem-gb 12 --chunk 512 --datasets "${ALL[@]}"
  else
    top=0; [[ "$TOP" == *" $m "* ]] && top=1
    dump=(); [ $top = 1 ] && dump=(--dump)
    kb=(); [ "$p" -gt 6000 ] && kb=(--batch 1)
    step main "${ent[@]}" --dtype nf4 --chunk 512 "${dump[@]}" --datasets "${ALL[@]}"
    if [ $top = 1 ]; then
      step ctx "${ent[@]}" --dtype nf4 --chunk 512 --context 128 512 --datasets "${TR[@]}"
      step ctx1536 "${ent[@]}" --dtype nf4 --chunk 512 --context 1536 --dump "${kb[@]}" --datasets "${TR[@]}"
    fi
    [ "$p" -le 4500 ] && step bf16 "${ent[@]}" --dtype bfloat16 --chunk 512 --datasets "${ALL[@]}"
    codec=($PY bench/run.py --models "$m" --device cuda --dtype nf4 --chunks 512 --kb 64 --batches 32)
    step codec "${codec[@]}" --coders ac --datasets "${CODEC[@]}"
    step codec-rank "${codec[@]}" --coders rank-zlib rank-xz --datasets wiki_tr_dec parl_tr_dec
    step sweep "${ent[@]}" --dtype nf4 --chunk 64 128 256 1024 2048 4096 --datasets "${SWEEP[@]}"
  fi
  $PY bench/hf_cache.py evict "$id" >> "$log" 2>&1
done
echo "ALL DONE $(date +%H:%M)"
