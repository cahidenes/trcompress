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

# Follow-up (2026-12-11): Bilge-9B, paired tests, word-level analysis, context across chunks

New this round: Bilge-9B (TÜBİTAK BİLGEM, `BILGEM-AI/Bilge-9B-base`, Qwen3 architecture, 9.0B, released
2026-07) joined the lineup, and the codec can now condition each chunk on the text before it.
Gemma4-E4B's runs for this section failed twice: it needs the whole 16 GB card in bf16, and
another job was using part of it (rerun `bench/analysis_runs.sh Gemma4-E4B` on an idle GPU); EuroLLM1.5-9B could not be rerun (its gated repo no longer grants this
account access), so the paired / word / context results below cover Bilge-9B, TR-Gemma-9B,
Qwen3.5-9B, Ministral3-8B and Kumru-2B. Numbers are nf4, chunk 512.

## Bilge-9B

| | wiki_tr | wiki_tr_new | lit_tr | talk_tr | flores_tr | flores_en | wiki_en |
|:--|--:|--:|--:|--:|--:|--:|--:|
| bits/byte | 0.863 | **0.854** | 1.158 | 1.039 | **0.842** | 0.844 | 0.861 |
| rank of 36 (both lineups) | 4 | 1 (EuroLLM 0.855) | 3 | 3 | 1 | 17 | 17 |

- **No sign of Wikipedia memorization.** Its unseen-article score is *better* than its old-article
  score (−1.0%); every other model gets worse on wiki_tr_new (median +3.8%, EuroLLM +9.5%).
  Part of the other models' wiki_tr advantage is memorized text (see the word analysis below).
- **Turkish-first tokenizer.** 144k vocabulary, 1.20 tokens per Turkish word (the lowest of all
  tokenizers measured), 6.0 bytes per token, and fewer tokens for Turkish than for the same
  FLORES content in English (TR/EN 0.92). It pays the most bits per token (5.05 on flores_tr vs
  about 3.4 for the 8-9B multilinguals) but its tokens are so long that it wins per byte.
- **Turkish and English cost about the same.** Total bits for FLORES TR / EN = 1.12, against
  1.27-1.42 for every other model of 7B and up (EuroLLM 1.27, TR-Gemma 1.32, TR-Llama 1.42). The flip side is English itself: 8-15% worse than TR-Gemma, Qwen3.5-9B
  and Ministral3-8B on wiki_en / flores_en (all p < 0.001).
- **FLORES caveat.** Its flores_tr lead (−6 to −11% vs the others) is its biggest; we cannot rule
  out FLORES in its training data (the model card is gated and was not read).
- Real codec (64 KB, cold chunks): best on flores_tr (0.867) and wiki_tr_new (0.881), round trips
  all fine, 1.0-1.4 KB/s at batch 8, 7.1 GB peak VRAM.

## 1. Paired significance tests (`bench/word_analysis.py` → `results/paired_tests.csv`)

Every model is scored on the same text, so differences can be tested paired. Tokenizers differ,
so per-token bits (`entropy.py --dump`) are summed per paragraph (blank-line blocks; FLORES:
sentences), and each pair is compared over paragraphs: 95% bootstrap CI of the bits/byte
difference and a sign-flip permutation p-value. This is tighter than the old unpaired CIs
(±1.7%): on FLORES a 1% difference is significant.

Bilge-9B vs each model (negative = Bilge needs fewer bits):

| dataset | TR-Gemma-9B | Qwen3.5-9B | Ministral3-8B | Kumru-2B |
|:--|--:|--:|--:|--:|
| wiki_tr_new | −5.4% | −6.3% | −6.2% | −12.3% |
| wiki_tr | +0.0% (p=0.96) | −2.7% | −0.6% (p=0.50) | −7.7% |
| lit_tr | −2.6% | −7.8% | −10.5% | **+6.1%** |
| talk_tr | −2.3% (p=0.003) | −5.7% | −8.8% | −0.9% (p=0.27) |
| flores_tr | −8.1% | −10.6% | −10.2% | −6.5% |
| flores_en | +8.9% | +8.3% | +10.1% | −20.6% |
| wiki_en | +15.0% | +14.6% | +15.0% | −25.1% |

All p < 0.001 unless shown. **Ties** (p > 0.05): wiki_tr Bilge = TR-Gemma = Ministral3-8B;
talk_tr Bilge = Kumru = TR-Gemma (Kumru vs TR-Gemma p = 0.11); flores_tr and wiki_tr_new
Ministral3-8B = Qwen3.5-9B; English: TR-Gemma = Qwen3.5-9B = Ministral3-8B. Kumru-2B's lead on
literature is real (+6.1%, CI +5.0 to +6.6%).

## 3. Where Bilge wins and loses, word by word (`results/word_diffs.md`, `results/word_categories.csv`)

Each token's bits are moved to the word its first visible character belongs to, then words are
grouped into categories. Bilge vs the mean of TR-Gemma-9B, Qwen3.5-9B and Ministral3-8B, saving
in bits per word (negative = Bilge worse):

| category (share of words) | flores_tr | lit_tr | talk_tr | wiki_tr | wiki_tr_new |
|:--|--:|--:|--:|--:|--:|
| long words ≥12 chars (6%) | +10.0% | +6.5% | +6.7% | +5.9% | +9.4% |
| common words, ≥20× in the set (28%) | +9.5% | +5.3% | +5.8% | +3.6% | +7.1% |
| rare words, 1× in the set (24%) | +10.3% | +7.7% | +6.3% | −0.5% | +6.5% |
| names (capitalized mid-sentence, 15%) | +9.3% | +7.6% | +6.5% | +2.0% | +0.5% |
| numbers (4%) | −2.9% | +11.1% | −3.6% | −14.0% | −6.7% |
| punctuation-only (1%) | −2.7% | +13.9% | −9.8% | −10.1% | −8.3% |
| words with q/w/x (foreign, <1%) | +5.3% | +4.8% | −3.2% | −16.2% | −7.6% |

- **Bilge's edge is ordinary Turkish words**, above all long, heavily suffixed ones: +6 to +10%
  everywhere. Its 144k Turkish-heavy vocabulary covers whole inflected words.
- **On wiki_tr its edge on rare words and names vanishes** (−0.5%, +2.0%) while it stays on
  unseen articles: the other models are recalling those Wikipedia articles' names and rare
  words, which is the memorization the wiki_tr → wiki_tr_new gap showed.
- **Numbers, punctuation, foreign words are its weak spot.** One cause is visible in the
  tokenizer: before a number the space is a token of its own (`' yüzde'`, `' '`, `'10'`), so
  every number costs an extra prediction. Its biggest single losses are foreign names
  (Khailany, Rixner) and the «Kaynakça» (References) heading.
- Method caveat: Kumru-2B is left out of this part. Its tokenizer puts spaces at the *end* of
  tokens and has tokens spanning several words («lerden gelen »), so its bits shift onto the
  previous word. Its paragraph totals (the paired tests) are unaffected.

## 5. Context across chunks (`trcompress` TRC2 format, `--context`; `results/context.md`)

Until now every chunk was coded with no memory of the text before it, which threw away a large
part of the possible gain. Now the text is laid out as `batch` contiguous streams that run side
by side on the GPU; inside a stream every chunk is conditioned on up to `--context` preceding
tokens (decoded in an earlier round, not coded again). Only the first chunk of each stream starts
cold. Old TRC1 files still decode.

**Ideal size with a sliding window** (512-token chunks, every chunk but the first sees K tokens
before it), bits/byte:

| model | wiki_tr K=0 → 1536 | wiki_tr_new | lit_tr | talk_tr | flores_tr |
|:--|:--|:--|:--|:--|:--|
| Bilge-9B | 0.863 → 0.769 (−10.8%) | 0.854 → **0.738** (−13.5%) | 1.158 → 1.050 (−9.3%) | 1.039 → 0.934 (−10.1%) | 0.842 → **0.805** (−4.3%) |
| TR-Gemma-9B | 0.862 → **0.732** (−15.1%) | 0.902 → 0.741 (−17.9%) | 1.188 → 1.036 (−12.8%) | 1.064 → **0.921** (−13.4%) | 0.916 → 0.845 (−7.7%) |
| Ministral3-8B | 0.868 → 0.738 (−15.0%) | 0.910 → 0.746 (−18.0%) | 1.294 → 1.129 (−12.7%) | 1.139 → 0.974 (−14.5%) | 0.938 → 0.879 (−6.3%) |
| Qwen3.5-9B | 0.887 → 0.763 (−14.0%) | 0.911 → 0.760 (−16.6%) | 1.255 → 1.108 (−11.7%) | 1.103 → 0.961 (−12.9%) | 0.941 → 0.882 (−6.2%) |
| Kumru-2B | 0.935 → 0.832 (−10.9%) | 0.974 → 0.847 (−13.0%) | 1.091 → **0.981** (−10.1%) | 1.048 → 0.933 (−11.0%) | 0.900 → 0.863 (−4.1%) |

- **Context is worth 10-18%**: 128 tokens already give 60% of it, 512 tokens 85%.
- **It reshuffles the leaderboard.** The 8-9B multilinguals gain 13-18%, Bilge and Kumru only
  9-13.5%. With context TR-Gemma and Ministral3-8B beat Bilge on wiki_tr; on unseen articles
  Bilge, TR-Gemma and Ministral3-8B finish within 1% (0.738-0.746); TR-Gemma takes talk_tr; Bilge
  keeps FLORES, where sentences are short and context helps least. Bilge's lead is largely a
  short-context lead: it uses long context less well (it may have been trained on shorter
  sequences; not verified). Paired tests at K=1536: see below.
- **A sliding window beats long chunks**: 512 + 1536 context gives TR-Gemma 0.732 on wiki_tr,
  better than 4096-token cold chunks (0.749), because every token sees at least 1536 tokens.

**Real codec** (Bilge-9B, arithmetic coding, 8 streams, GPU; all round trips correct):

| text | K=0 | K=128 | K=512 | speed at K=512 |
|:--|--:|--:|--:|--:|
| wiki_tr_new, whole file (303 KB) | 0.856 | – | **0.766 (−10.5%)** | 1.19 KB/s (−7%) |
| wiki_tr_new, 64 KB | 0.881 | 0.837 | 0.809 (−8.2%) | 1.29 KB/s |
| lit_tr, 64 KB | 1.217 | 1.175 | 1.155 (−5.1%) | 0.97 KB/s |
| flores_tr, 64 KB | 0.868 | 0.853 | 0.847 (−2.4%) | 1.29 KB/s |

On a 64 KB sample each of the 8 streams has only 2-3 chunks, so a third of the chunks start
cold; on the whole file the saving matches the ideal. Coding overhead stays at 0.1-0.3%.
**CPU** (granite-4.0-1b, fp32, 8 threads, 32 KB of wiki_tr_new, 8 streams; the CPU was shared
with another job, so times are rough): K=0 → 5586 bytes, 273 s to compress / 237 s to decompress;
K=512 → 5063 bytes (−9.4%), 288 s / 274 s (+5% / +16%). Round trips correct. On CPU the context
prefill is a batched forward pass next to 512 sequential decode steps, so it adds little.
**`--context` now defaults to 512** (lowered automatically when prefix + context + chunk exceeds
the model's window); `--context 0` gives the old behaviour.

## 1 + 3 with context: paired tests and word analysis at K=1536 (`results/*_K1536.*`)

Same tests on per-token bits from `entropy.py --dump --context 1536` (512-token chunks, every chunk
but the first sees the 1536 tokens before it), Turkish datasets.

Bilge-9B vs each model, K=0 → K=1536 (negative = Bilge needs fewer bits; p < 0.001 unless shown):

| dataset | TR-Gemma-9B | Qwen3.5-9B | Ministral3-8B | Kumru-2B |
|:--|:--|:--|:--|:--|
| wiki_tr_new | −5.4% → −0.4% (p=0.61) | −6.3% → −2.9% | −6.2% → −1.1% (p=0.09) | −12.3% → −12.9% |
| wiki_tr | +0.0% (p=0.96) → **+5.1%** | −2.7% → +0.9% (p=0.27) | −0.6% (p=0.50) → **+4.3%** | −7.7% → −7.6% |
| lit_tr | −2.6% → **+1.3%** | −7.8% → −5.2% | −10.5% → −7.0% | +6.1% → +7.1% |
| talk_tr | −2.3% (p=0.003) → **+1.4%** (p=0.001) | −5.7% → −2.8% | −8.8% → −4.1% | −0.9% (p=0.27) → +0.1% (p=0.83) |
| flores_tr | −8.1% → −4.7% | −10.6% → −8.8% | −10.2% → −8.4% | −6.5% → −6.7% |

- **With long context TR-Gemma-9B is the better Turkish model** on wiki_tr, literature and
  conversation (+1.3 to +5.1%, all significant); unseen articles are a tie with TR-Gemma and
  Ministral3-8B. Bilge keeps a significant lead only on FLORES (short unrelated sentences) and over
  Qwen3.5-9B and Kumru-2B.
- Bilge vs Kumru-2B does not move: the two Turkish-first models gain about equally from context.
- Practical reading: for the codec, which now uses context, Bilge's cold-chunk lead is mostly
  gone; at K=512 (the codec default) the gap is in between (ideal sizes in `results/context.md`).

Where the lead goes (Bilge's saving per word vs the mean of TR-Gemma-9B, Qwen3.5-9B and
Ministral3-8B, K=0 → K=1536):

| category | flores_tr | lit_tr | talk_tr | wiki_tr | wiki_tr_new |
|:--|:--|:--|:--|:--|:--|
| first mention of a word | +10.4 → +8.5% | +7.6 → +5.5% | +6.4 → +4.0% | +0.7 → −2.7% | +5.9 → +2.5% |
| repeat mention | +9.5 → +6.7% | +6.3 → +2.1% | +6.4 → +1.0% | +5.2 → −0.4% | +7.8 → +2.5% |
| names (capitalized mid-sentence) | +9.3 → +6.6% | +7.6 → +1.5% | +6.5 → +0.9% | +2.0 → −3.1% | +0.5 → −6.5% |
| long words (≥12 chars) | +10.0 → +8.1% | +6.5 → +3.9% | +6.7 → +1.1% | +5.9 → −0.0% | +9.4 → +3.5% |
| numbers | −2.9 → −5.0% | +11.1 → −7.5% | −3.6 → −8.9% | −14.0 → −20.4% | −6.7 → −14.1% |

- **The multilinguals use context to copy.** Bilge's lead shrinks most on repeated words and
  names, those already in the text, and least on first mentions: its edge on words it has not
  seen yet in the document holds, its use of what it has just read is weaker (consistent with
  training on shorter sequences; not verified).
- Numbers and foreign words, already its weak spot, get worse with context: the others copy
  figures and names from earlier text.
- FLORES moves least (short unrelated sentences, little to copy).

## Open items (new)
- Gemma4-E4B and EuroLLM1.5-9B (access re-granted 2026-12-12) are not in the paired / word / context results; `bench/analysis_runs.sh Gemma4-E4B EuroLLM1.5-9B` on an idle GPU adds them.

# Follow-up (2026-12-14): stronger baselines, full coverage, base vs Turkish-adapted models

All model results in this round are 4-bit NF4 (bitsandbytes, bf16 compute), chunk 512, as before.
New runs: `bench/gap_runs.sh` (GPU, logs in `logs/gap_*.log`), `bench/baselines_ext.py` (CPU),
`bench/nf4_probe.py`, `bench/adaptation.py`.

## 1. Stronger classical baselines (`bench/baselines_ext.py`, `bench/build_tools.sh`)

Added the strongest non-LLM compressors and one small LLM compressor, each with a round-trip check:
cmix v21 (no English dictionary), paq8px -9L (PAQ8 + LSTM), NNCP 2024-06-05 (online-trained
Transformer, CPU) and ts_zip 2024-03-02 (RWKV-169M, mostly English, CPU). Bits/byte on the whole file:

| method | wiki_tr | wiki_tr_new | lit_tr | talk_tr | flores_tr | wiki_en | flores_en | speed |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| **paq8px -9L** | **1.844** | **1.698** | **1.848** | **1.918** | 1.952 | 1.933 | 2.100 | 4.8 KB/s |
| cmix v21 | 1.854 | 1.710 | 1.862 | 1.932 | 1.968 | 1.938 | 2.107 | 1.6 KB/s |
| ts_zip (LLM, 169M) | 1.917 | 1.903 | 2.176 | 1.969 | **1.846** | **1.094** | **1.027** | 1.1 KB/s |
| ppmd o6 (old best) | 2.217 | 1.998 | 2.129 | 2.214 | 2.182 | 2.307 | 2.354 | |
| nncp (default profile) | 3.353 | 3.194 | 3.089 | 3.608 | 3.191 | 3.497 | 3.457 | 6.0 KB/s |

- **paq8px is the strongest non-LLM baseline**, 10-17% better than ppmd; cmix is within 1% of it
  (cmix is tuned on enwik with an English dictionary, which we leave out for Turkish).
- **Against the best non-LLM compressor, the best LLM codec still wins 1.9-2.9×** on the 64 KB
  samples (real codec, cold chunks, K=0): wiki_tr 0.746 vs 2.129 (2.9×), wiki_en 0.790 vs 2.137
  (2.7×), flores_tr 0.868 vs 2.352 (2.7×), talk_tr 1.037 vs 2.142, wiki_tr_new 0.881 vs 1.741,
  lit_tr 1.149 vs 2.226 (1.9-2.1×). With ppmd as the reference it was 2.2-3.3×.
- **ts_zip shows the language gap of a small English LLM**: 1.03-1.09 on English, the best of all
  non-codec methods there, but 1.85-2.18 on Turkish, no better than paq8px. Its model is ~50×
  smaller than our 9B models, so it is a reference point, not a like-for-like LLM comparison.
- **NNCP does poorly at this size** (3.1-3.6). Its default model is sized for 100 MB+ inputs and
  learns online from nothing. The `lstm` profile does better on 64 KB of wiki_tr (3.26 vs 4.13)
  but its output did not decompress correctly in this release (with 1 or 8 threads), so it is not
  reported. NNCP's published results are for enwik8/9; these files are 150-350 KB.
- Speeds are rough: the four ran side by side, next to the GPU jobs.

## 2. Full coverage: every top model in the paired / context analyses

EuroLLM1.5-9B, Llama3-8B, Gemma2-9B and TR-Llama-8B now have per-token dumps at K=0 (all datasets)
and K=1536 (Turkish datasets) and the context sweep, next to Bilge-9B, TR-Gemma-9B, Qwen3.5-9B,
Ministral3-8B and Kumru-2B. Ideal bits/byte from the dumps:

| model | wiki_tr | wiki_tr_new | lit_tr | talk_tr | flores_tr | wiki_tr @1536 | wiki_tr_new @1536 | lit_tr @1536 | talk_tr @1536 | flores_tr @1536 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| EuroLLM1.5-9B | **0.780** | 0.855 | 1.173 | **1.034** | 0.872 | **0.665** | **0.723** | 1.031 | **0.902** | 0.819 |
| Bilge-9B | 0.863 | **0.854** | 1.158 | 1.039 | **0.842** | 0.769 | 0.738 | 1.050 | 0.934 | **0.805** |
| TR-Gemma-9B | 0.862 | 0.902 | 1.188 | 1.064 | 0.916 | 0.732 | 0.741 | 1.036 | 0.921 | 0.845 |
| Ministral3-8B | 0.868 | 0.910 | 1.294 | 1.139 | 0.938 | 0.738 | 0.746 | 1.129 | 0.974 | 0.879 |
| Qwen3.5-9B | 0.887 | 0.911 | 1.255 | 1.103 | 0.941 | 0.763 | 0.760 | 1.108 | 0.961 | 0.882 |
| Gemma2-9B | 0.881 | 0.929 | 1.262 | 1.104 | 0.926 | 0.746 | 0.762 | 1.103 | 0.955 | 0.863 |
| Llama3-8B | 0.901 | 0.972 | 1.317 | 1.157 | 0.993 | 0.772 | 0.814 | 1.161 | 1.005 | 0.934 |
| Kumru-2B | 0.935 | 0.974 | **1.091** | 1.048 | 0.900 | 0.832 | 0.847 | **0.981** | 0.933 | 0.863 |
| TR-Llama-8B | 0.971 | 1.009 | 1.478 | 1.295 | 0.979 | 0.837 | 0.851 | 1.292 | 1.118 | 0.930 |

Paired tests (`results/paired_tests*.csv`; p < 0.001 unless stated):
- **Cold chunks (K=0)**: Bilge = EuroLLM on wiki_tr_new (0.2%, p = 0.83) and on talk_tr (0.5%,
  p = 0.50; Kumru also tied, p = 0.12). Bilge leads flores_tr (3.5% ahead of EuroLLM), Kumru leads
  lit_tr (6.1% ahead of Bilge), EuroLLM leads wiki_tr by 9.5% (partly memorization, see the
  wiki_tr -> wiki_tr_new gap in the first section).
- **With 1536 tokens of context, EuroLLM leads three of the five Turkish sets**: wiki_tr_new
  (2.1% ahead of Bilge), talk_tr (2.1% ahead of TR-Gemma), wiki_tr (9.1%). Kumru-2B keeps
  literature (5.1% ahead of EuroLLM) and Bilge keeps FLORES (1.7% ahead).
- English: the best model on wiki_en and flores_en is the 2024 Llama3-8B base (0.706 / 0.743),
  2.7-3.0% ahead of the next (EuroLLM, Ministral3-8B).
- The Bilge word-level analysis (`results/word_diffs*.md`) is rerun against the same three models as
  before (TR-Gemma-9B, Qwen3.5-9B, Ministral3-8B); its conclusions do not change.

**Gemma4-E4B cannot be run fairly in 4-bit** (`bench/nf4_probe.py`, `results/nf4_probe.csv`, 48 KB):

| modules kept in bf16 (rest NF4) | wiki_tr | wiki_en | top-1 (wiki_tr) |
|:--|--:|--:|--:|
| none (standard NF4) | 1.299 | 1.296 | 43.3% |
| per-layer-embedding projections (~85M params) | 1.017 | 0.973 | 51.6% |
| + k/v projections | 0.918 | 0.904 | 55.2% |
| + all attention | 0.851 | 0.852 | 57.8% |
| + all MLP instead of attention | 0.872 | 0.862 | 57.2% |
| (bf16 reference, earlier run) | 0.773 | 0.794 | 61% |

The damage is spread over every module type: even with all attention or all MLP layers in bf16 it
stays 10-13% worse than bf16, against 1-5% for other models. Since this study is about 4-bit
models, Gemma4-E4B is now left out of the figures and tables (`bench/plots.py`, `NF4_BROKEN`); its
rows stay in the CSVs. The finding itself is worth reporting: Gemma4's per-layer-embedding
architecture is far more sensitive to bitsandbytes NF4 than the other 20+ models.

## 3. What Turkish training adds: adapted model vs its own base (`results/adaptation.md`)

TR-Llama-8B is Llama-3-8B fully fine-tuned on 30 GB of Turkish; TR-Gemma-9B is Gemma-2-9B with
Turkish continual pre-training, then SFT and DPO (so it is not a pure base model). Each pair shares
its tokenizer exactly (checked), so the difference is the training alone. Paired over paragraphs,
negative = the Turkish model needs fewer bits:

| dataset | TR-Gemma-9B vs Gemma2-9B, K=0 | K=1536 | TR-Llama-8B vs Llama3-8B, K=0 | K=1536 |
|:--|--:|--:|--:|--:|
| wiki_tr | −2.1% | −1.9% | **+7.7%** | **+8.4%** |
| wiki_tr_new | −2.9% | −2.7% | **+3.8%** | **+4.7%** |
| lit_tr | −5.9% | −6.0% | **+12.3%** | **+11.2%** |
| talk_tr | −3.6% | −3.5% | **+11.9%** | **+11.3%** |
| flores_tr | −1.2% | −2.2% | −1.4% | −0.4% (p = 0.11) |
| flores_en | +0.9% | | +3.6% | |
| wiki_en | +2.3% | | +4.8% | |

All p < 0.001 unless shown; 95% CIs are about ±0.3-1 percentage point.

- **Turkish training helps TR-Gemma modestly (1-6%) and costs it a little English (1-2%).** The
  gain is largest on literature and conversation, where the base is weakest, and does not shrink
  with context. It is concentrated in first mentions, rare words, names and long words (+2 to
  +8% on those words); on short and very common words and numbers it is about even or slightly
  worse (+2 to −7% on the Turkish sets).
- **TR-Llama-8B is worse than its own base on Turkish** (+4 to +12%), except on FLORES, and worse
  on English too. By word: it loses on ordinary Turkish words (common words −13 to −16% on wiki_tr
  and literature) and most on formatting it apparently never saw in training: Wikipedia section
  headings (`== ... ==`, 48-62% more bits on punctuation-only words in wiki), the `&mdash;`
  dialogue marks of the literature set. Its only gain is FLORES, where it is better on first
  mentions, long and rare words (+5 to +7%), the news-like text it was trained on (or FLORES
  contamination; see the first section).
- Its memorization gap halves (+7.9% → +4.0%), but because its wiki_tr score got worse, not because
  wiki_tr_new got better. Gemma2 → TR-Gemma: +5.5% → +4.7%.
- The gain from context is the same before and after adaptation (Gemma2 6.8-18.0%, TR-Gemma
  7.7-17.9%; Llama3 6.0-16.3%, TR-Llama 5.0-15.6%): adaptation does not change how well the model
  uses long context.
- Caveat: TR-Llama's 4-bit cost was never measured in bf16 (all runs are 4-bit by design). Both
  models in each pair share the architecture and the same NF4 setup, so quantization should hit
  them about equally, but that is an assumption.

## Updated answer: are Turkish-specific models better?

- **Adapting a multilingual model to Turkish is not reliably a gain.** Done well (TR-Gemma) it buys
  1-6%; done poorly (TR-Llama) it loses 4-12% against the model it started from. What matters is
  the training, not the label.
- **The best 9B multilingual model (EuroLLM1.5-9B) is the strongest Turkish model overall.** It
  leads or ties 3 of 5 Turkish sets cold and leads 3 of 5 with context (wiki_tr partly through
  Wikipedia memorization); the other two go to Turkish-first models.
- **Turkish-first models still have clear niches:** Kumru-2B is best on literature at a quarter of
  the size, and Bilge-9B on FLORES and (cold) on unseen articles. Per parameter, Turkish-first
  models remain far ahead (Kumru-2B vs 2B multilinguals, previous sections).
- A tokenizer explains most of the cross-model gap (r = 0.92 with the TR/EN token ratio), but the
  two adapted pairs show the training data matters on its own: same tokenizer, ±12%.

## Open items
- NNCP with a profile that suits small inputs and round-trips (or the GPU build) would make it a
  fairer baseline.
- The earlier sections' Gemma4-E4B numbers come from bf16 runs; they are kept as history.

## Speed at 32 streams for Bilge-9B and TR-Gemma-9B (2026-12-15)

Both were timed with 8 streams before, against 32 for most models. Rerun at 32 (64 KB, K=0, arithmetic
coding, all round trips correct; `results/codec_batch32.jsonl`), mean of the five Turkish sets:
Bilge-9B 1.22 -> 3.39 KB/s (2.8x, 8.4 GB), TR-Gemma-9B 0.59 -> 1.05 KB/s (1.8x, 9.6 GB). Bilge-9B is now
faster than EuroLLM1.5-9B (1.88 KB/s) at about the same size (0.962 vs 0.966 bpb), so the speed/size
frontier on Turkish is Bilge-9B, Kumru-2B, TR-GPT2-124M. Qwen3.5-9B, Gemma2-9B, Llama3-8B and Olmo3-7B
still only have 8-stream timings.

# Follow-up (2026-12-15): do the rankings hold on unseen text?

Eight corpora from `bench/fetch_unseen.py`, published after every model's weights were uploaded (except
`mfa_tr`/`mfa_en`, which predate Bilge-9B's upload and are left out of the means). All 28 models; tables in
`results/unseen.md` (`bench/unseen_report.py`), paired tests in `results/paired_tests*.csv`.

- **Yes.** Mean over 5 old vs 5 new Turkish sets: Spearman 0.992, 10 of 378 model pairs swap. Within one
  genre (Wikipedia, discussion pages, English Wikipedia): 0.989-0.995.
- **The top five reshuffle** (cold, old -> new mean bpb): Bilge-9B 0.951 -> 0.742 (3rd -> 1st), Gemma4-E4B
  0.945 -> 0.752 (2nd, bf16, no paired test on new text), Kumru-2B 0.990 -> 0.765 (5th -> 3rd),
  EuroLLM1.5-9B 0.943 -> 0.774 (1st -> 4th), TR-Gemma-9B 0.986 -> 0.796 (4th -> 5th).
- **Genre is the likely reason.** Bilge beats EuroLLM on law, parliament and news (p = 0.0002 each) and ties
  on new Wikipedia and discussion pages. Kumru ties Bilge on law and news, beats it on parliament, and loses
  on Wikipedia and discussion pages. The old sets had no law, parliament or news text.
- **With 1536 tokens of context** Bilge still beats EuroLLM on law and parliament, news and discussion pages
  are ties, and EuroLLM wins on new Wikipedia (by 0.036 bpb).
- **Lower bpb on the new sets is mostly easier text:** paq8px, with no pretraining, drops 15% too
  (2.12 -> 1.79 at 64 KB; LLMs above: 17-22%). Do not read the absolute drop as a model effect.
- **Memorization:** no model stands out. EuroLLM's change on wiki_tr -> wiki_tr_dec is 1.1 points from the
  median; Bilge is the outlier (-7.2), being unusually weak on wiki_tr. This does not exclude memorization
  shared by all models.
- **Turkish adaptation:** same picture as before. TR-Gemma-9B beats Gemma2-9B on every new Turkish set;
  TR-Llama-8B (0.991) is worse than Llama3-8B (0.885).

This revises "EuroLLM1.5-9B is the strongest Turkish model overall" above: that holds on the old sets; on the
new mix, cold, Bilge-9B leads. Which is best depends on genre and context.

Limits: the new texts span days and few sources, and the paired tests treat paragraphs of one document as
independent, so p-values are optimistic. Three codec runs (wiki_en_dec; Gemma2-9B, TR-Gemma-9B, Olmo3-7B) ran
out of GPU memory and passed on retry with `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`; all 270 codec
runs on the new text round-trip. Gemma4-E4B has no codec run.

# Follow-up (2026-12-17): two presets on whole files

Real codec, whole files, 4-bit, arithmetic coding, 512-token chunks (`bench/preset_runs.sh`): **Fast** = 32 streams,
512 tokens of context; **Small** = 8 streams, 1536. TR-Gemma-9B runs Fast with 16 streams (32 would need an estimated
17 GB), so its Fast speed is not directly comparable. All 80 runs round-trip. Bits per byte, mean of five files; speed is
the mean over ten.

| Model | Preset | original | unseen | KB/s | peak GPU GB |
|---|---|---|---|---|---|
| EuroLLM1.5-9B | Fast | 0.869 | 0.714 | 1.83 | 11.5 |
| EuroLLM1.5-9B | Small | 0.839 | 0.678 | 0.62 | 8.9 |
| Bilge-9B | Fast | 0.906 | 0.704 | 2.96 | 10.9 |
| Bilge-9B | Small | 0.870 | 0.672 | 1.05 | 8.6 |
| TR-Gemma-9B | Fast (16) | 0.894 | 0.718 | 0.60 | 11.6 |
| TR-Gemma-9B | Small | 0.870 | 0.690 | 0.29 | 11.6 |
| Kumru-2B | Fast | 0.924 | 0.723 | 6.25 | 3.5 |
| Kumru-2B | Small | 0.901 | 0.692 | 2.64 | 2.4 |

- Small saves 3.2-4.2% of the bits; Fast is 2.1-3.0x as fast.
- Smallest: EuroLLM1.5-9B on the original sets, Bilge-9B on the unseen ones. paq8px on the same whole files needs 2.2x
  and 2.4x as many bits.
- Open: three Bilge-9B Fast files (wiki_tr_dec, wiki_tr_new, lit_tr) are 2.2-2.8% above their ideal size; all other
  runs are within 1.2%. They decode correctly; the cause is unknown. It inflates Bilge's gain from Small.
