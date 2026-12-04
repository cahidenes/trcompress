# trcompress: LLM-based lossless compression of Turkish text

An LLMZip-style compressor: a language model predicts the next token, and an entropy coder
turns those predictions into bits. The repo also holds a benchmark suite that compares
tokenizers, language models and classic compressors on Turkish.

## Setup

```bash
uv sync --extra dev          # Python 3.12, CPU build of PyTorch
uv run pytest -q             # lossless round-trip tests (turkish-gpt2 124M)
```

## Compressor

```bash
uv run trcompress compress   -m ytu-ce-cosmos/turkish-gpt2 input.txt out.trc   # -c ac|rank-zlib|rank-xz
uv run trcompress decompress out.trc restored.txt                              # model read from header
```

- **How it works.** The text is tokenized once and split into chunks of `--chunk` tokens.
  Chunks are stepped through the model `--batch` at a time, using KV-caching.
- **Coders.**
  - `ac` range-codes each token with the model's full distribution (via `constriction`).
  - `rank-*` stores the rank of the true token (zero-run RLE + zlib/xz), like LLMZip.
- **Determinism.** The encoder and decoder run the same incremental code path with the same
  batch shapes, so they see bit-identical probabilities. Decode on the same kind of hardware
  that was used to encode. The file stores a CRC32, so a mismatch is detected, never silent.
- **Start token.** Each chunk starts with the special tokens the model's own tokenizer adds
  (e.g. `<bos>` for Gemma/Llama). If it adds none (GPT-2, Qwen), the first token is coded
  uniformly. Using the wrong convention costs Gemma ~2.5 bits/token and breaks turkish-gpt2
  completely.

## Benchmarks (`bench/`)

| Script | Layer | Output |
|---|---|---|
| `fetch_data.py` | data | `data/wiki_tr`, `wiki_tr_new` (created in the last 30 days, after the models' training cutoffs), `lit_tr`, `talk_tr`, `wiki_en` |
| `tok_stats.py` | 1: tokenizers | `results/tokenizers.csv`, `results/tokenizer_vocab.csv` |
| `entropy.py` | 2: LM statistics (ideal size = cross-entropy) | `results/entropy.csv`, `results/entropy_positions.csv` |
| `run.py` | 3: real codec, timed | `results/codec.csv` |
| `baselines.py` | classic compressors | `results/baselines.csv` |
| `plots.py` | figures + tables | `results/fig/*.png`, `results/tables.md` |

Models are listed in `bench/registry.py`, where `where="local"` marks laptop-sized models and
`where="big"` marks statistics-only ones. FLORES-101 (`data/flores_tr.txt`, `data/flores_en.txt`,
CC-BY-SA) is the parallel TR/EN set.

> **RAM:** on an 8 GB machine, run only one model-loading job at a time.
> `bench/layer2_local.sh` runs the whole local Layer 2 sequentially.

## Running the big models on a GPU machine

```bash
uv sync --extra dev
# CUDA build of the locked torch version (2.15.0 ships cu132/cu134; cu132 runs on driver >= 580).
# Blackwell cards (RTX 50xx, sm_120) need cu128 or newer - the older cu126 builds do not run there.
uv pip install --python .venv/bin/python --reinstall "torch==2.15.0" \
    --index-url https://download.pytorch.org/whl/cu132 --extra-index-url https://pypi.org/simple
# From now on use .venv/bin/python (or `uv run --no-sync`): plain `uv run` re-syncs the CPU build.
TRC_TEST_DEVICE=cuda .venv/bin/python -m pytest -q
.venv/bin/python bench/big_machine.py --offload-codec     # everything, one model at a time
```

`bench/big_machine.py` downloads each model, runs Layer 2 (bf16 on all datasets, a context-length
sweep, fp32 for models up to 3.3B) and Layer 3 (the real codec on the GPU), then evicts models
bigger than 2B from the Hugging Face cache (`bench/hf_cache.py`), so ~60 GB of free disk is enough.
Models that do not fit in VRAM (7-9B in bf16 on a 16 GB card) run with `--gpu-mem-gb`: accelerate
keeps the layers that do not fit in CPU RAM and streams them in - the same weights and dtype,
just slower. Pass `--device cuda` to `trcompress compress/decompress` too, and decompress on the
same kind of device: CPU and GPU produce different floats, which the CRC check reports.
