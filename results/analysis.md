# Results review (2026-12-04)

A check of `results/*.csv` for errors and gaps, the fixes and reruns that followed, and a few
extra metrics. All numbers are bits per byte (bpb, lower is better) at chunk length 512, in each
model's reported precision (see "Which precision is reported"), unless stated otherwise.

## Problems found and what was done

| # | Problem | Effect | Action |
|---|---|---|---|
| 1 | **nf4 breaks Gemma4-E4B.** At 4-bit it scored 1.375 on wiki_tr, worse than the smaller Gemma4-E2B (0.956). On the same 48 KB, 4-bit vs bf16: wiki_tr 1.298 vs **0.773**, wiki_en 1.293 vs **0.794**, top-1 accuracy 43% vs 61%. Every other model loses 1-10% to nf4; this one loses 64%. | Its nf4 entropy and codec rows say nothing about the model. | Added bf16 reference rows (CPU-offloaded, labelled `bfloat16`) for all 7 datasets. `plots.py` reports E4B from bf16 and leaves it out of the codec figures, which only have nf4 rows for it. The nf4 rows stay in the CSVs. |
| 2 | **`max_context` read the wrong config.** Gemma4 and Mistral3 are multimodal; their LM limit sits in `text_config`, so the code fell back to 2048. | Chunk lengths 2048/4096 were silently skipped for Gemma4-E2B/E4B and Ministral3-3B/8B. | Fixed in `trcompress/model.py` (`config.get_text_config()`). Reran 2048/4096 for Gemma4-E2B and Ministral3-3B/8B (skipped for E4B, whose nf4 is broken). |
| 3 | **Qwen3.5-2B context sweep crashed** with `CUDA error: the launch timed out` (the GPU also drives the display, and the driver kills kernels that run too long). Only flores_tr up to 1024 had been written. | Missing rows, and in averaged tables 512 looked worse than 256. | Reran; the sweep is now complete and goes down with context as expected. |
| 4 | **`plots.py` mixed precisions.** 15 models have both nf4 and bf16 rows (12 also fp32), and the pivots averaged them or plotted them twice. | Figures and `tables.md` showed blends of 4-bit and 16-bit results. | Added `primary()`: one precision per model (nf4 > bf16 > fp32, with E4B forced to bf16). Tables now include a `dtype` column. |
| 5 | **The context-length figure was empty.** It plotted whichever dataset was in the first CSV row (flores_en has no sweep). | Empty `lm_chunk_length.png`. | It now uses wiki_tr. |

All figures and `results/tables.md` have been regenerated.

Checked and fine: no duplicate rows, all 360 codec round trips succeeded, the sliced-head check
diff is 0 everywhere, nothing unexpectedly offloaded, bpb goes down with context for every model
(except broken E4B-nf4), and only XGLM's tokenizer is lossy (already known).

### Caveats (not bugs)
- **Negative coding overhead** (39 rows, down to −0.86%) for small nf4 / GPT-2 models. The
  "ideal" is a batched teacher-forced forward pass, while the coder runs incrementally with a
  KV cache, and the two give slightly different numbers. So `coding_overhead_pct` is only good to
  about ±0.9%. Median overhead is +0.15%.
- **Codec bpb is not comparable with entropy bpb.** The codec uses the first 64 KB of each
  dataset, which is not representative: wiki_en's first 64 KB is about 10% harder for every
  model; wiki_tr's is 6-9% easier for strong Turkish models and harder for English-centric ones.
- **Codec speeds are only comparable within one batch size.** Olmo3-7B, TR-Gemma-9B and
  Qwen3.5-9B ran at batch 8, the rest at 32, which makes the batch-8 models about 3× slower.
- **wiki_tr_new is a different distribution, not just newer.** Classical compressors find it
  *easier* than wiki_tr (ppmd 1.96 vs 2.47: new articles are templated), while every LLM finds it
  harder (new names and facts). So the "new gap" is only meaningful for comparing models with
  each other.

## Leaderboard (Turkish, sorted by unseen articles)

| model | params | dtype | wiki_tr_new | wiki_tr | lit_tr | talk_tr | flores_tr | wiki_en | new gap | wiki_tr @4096 |
|:--|--:|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| EuroLLM1.5-9B | 9.2B | nf4 | **0.855** | **0.780** | 1.173 | 1.034 | **0.872** | **0.726** | +9.5% | **0.679** |
| Gemma4-E4B | 8.0B | bf16 | 0.866 | 0.828 | 1.142 | **1.008** | 0.882 | 0.732 | +4.6% | – |
| TR-Gemma-9B | 9.2B | nf4 | 0.902 | 0.862 | 1.188 | 1.064 | 0.916 | 0.749 | +4.7% | 0.749 |
| Ministral3-8B | 8.9B | nf4 | 0.910 | 0.868 | 1.294 | 1.139 | 0.938 | 0.748 | +4.9% | 0.752 |
| Qwen3.5-9B | 9.7B | nf4 | 0.911 | 0.887 | 1.255 | 1.103 | 0.941 | 0.751 | +2.8% | 0.774 |
| Kumru-2B | 2.4B | nf4 | 0.974 | 0.935 | **1.091** | 1.048 | 0.900 | 1.149 | +4.2% | 0.846 |
| Qwen3.5-4B | 4.7B | nf4 | 1.002 | 0.972 | 1.361 | 1.181 | 1.015 | 0.798 | +3.1% | 0.852 |
| TR-Llama-8B | 8.0B | nf4 | 1.009 | 0.971 | 1.478 | 1.295 | 0.979 | 0.740 | +4.0% | 0.853 |
| Gemma4-E2B | 5.1B | nf4 | 1.012 | 0.956 | 1.278 | 1.124 | 0.979 | 0.817 | +5.9% | 0.852 |
| Ministral3-3B | 3.8B | nf4 | 1.013 | 0.969 | 1.417 | 1.230 | 1.022 | 0.809 | +4.5% | 0.851 |

95% CIs are about ±1.7% of bpb. They are unpaired, so conservative: all models score the same
chunks, and a paired test would be tighter. Under these CIs, EuroLLM is clearly best on
wiki_tr/wiki_tr_new/flores_tr, Kumru-2B clearly best on lit_tr, and talk_tr is a tie between
Gemma4-E4B, EuroLLM, Kumru and TR-Gemma.

## Extra metrics

**Cost of 4-bit (nf4 vs bf16, mean over datasets).** 1-5% for most models, about 10% for the
350M models (Granite4.0-350M, LFM2.5-350M), 5.4% for Gemma4-E2B, and **64% for Gemma4-E4B**.
Smaller models generally lose more, but Gemma4's architecture (per-layer embeddings) seems
fragile under bitsandbytes.

**Memorization signal.** EuroLLM has the largest wiki_tr → wiki_tr_new gap (+9.5%, median
+4.0%), so part of its wiki_tr lead is probably Wikipedia memorization. It still leads on
unseen articles. The ytu-cosmos models (TR-GPT2 ×3, TR-Llama) are the only ones that find
flores_tr easier than Wikipedia *relative to English* (excess −2 to −9% vs median +4.3%). That
fits a news-heavy training corpus and could also be FLORES contamination; aggregate numbers
can't tell the two apart.

**Same content, two languages (FLORES total bits TR/EN).** Multilingual 8-9B models need
1.27-1.37× more bits to say the same thing in Turkish; small English-centric models need 2.2-3.4×.
Turkish-specific models are below 1 (TR-GPT2 0.69-0.71, Kumru 0.95), meaning Turkish costs
them *fewer* bits than English. Across all models the ratio correlates with the tokenizer's TR/EN
token ratio at r = 0.92 (0.70 among models ≥2B): tokenizer fit explains most of the Turkish
penalty.

**Scaling (log-log slope of bpb vs params within a family).** Turkish improves faster with size
than English: each 10× in parameters cuts Turkish (wiki_tr_new) bpb by 30% for Qwen3.5, 45%
for LFM2.5 and 34% for Granite4, against 21-24% for English. English is closer to saturation at
these sizes.

**Where the bits go (wiki_tr).** In 8-9B models, word-initial tokens carry about 65% of all bits
(about 4.5 bits per token), while suffix and continuation pieces cost only about 1.5 bits each.
Small models still pay 4-6 bits per continuation token. Most of the remaining cost is choosing
the next word; Turkish morphology is nearly free for big models.

**Context.** Going from 64 to 1024 tokens saves 20-31% of bits, and 1024 to 4096 another 4-6%.
Bigger models gain more from context (TR-Gemma 31%, Ministral3-8B 31%, small LFM/Granite about
20%). At 4096 tokens EuroLLM reaches 0.679 bpb on wiki_tr.

**Against classical compressors (64 KB, real codec).** Each dataset's best LLM beats the best
classical compressor (ppmd o6) by 2.2-3.3×: wiki_tr 0.746 vs 2.466. The rank-xz / rank-zlib
coders are 31% / 46% worse than arithmetic coding (median), still well ahead of ppmd.

**Speed depends on the tokenizer.** At equal tokens/s, a tokenizer with more bytes per token
compresses faster: TR-GPT2-124M runs at 20 KB/s vs GPT2-124M's 10 KB/s (5.4 vs 2.2
bytes/token), and Kumru-2B (7.6 KB/s) is the fastest model ≥1B.

## Open items
- The Gemma4-E4B **codec** results are still nf4 only (invalid). A bf16 codec run with CPU offload
  would fill that in (slow: about 2.8k tok/s for entropy).
- A Gemma4-E4B bf16 context sweep (2048/4096) is not run.
- Codec batch sizes are mixed (8 vs 32); rerunning the three batch-8 models at 32 would make
  speeds comparable (about 1h45m).
- Consider a paired significance test (per-chunk bits are available inside `run_one`) for the close
  calls at the top.
