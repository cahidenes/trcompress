"""Models and tokenizers under study.

group:  "turkish"      - trained or continually pre-trained specifically for Turkish
        "multilingual" - general multilingual model
        "english"      - English-centric control
where:  "local"  - small enough to run the real codec on the dev laptop (CPU, 8 GB RAM)
        "big"    - statistics only (entropy.py), run on a larger machine
Llama/Gemma use the ungated `unsloth/` mirrors (same weights as the official gated repos).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    label: str
    hf_id: str
    group: str
    params_m: float | None = None  # millions of parameters
    where: str = "local"
    causal: bool = True            # False: tokenizer-only reference (no LM statistics)
    tiktoken: str | None = None    # tiktoken encoding name instead of an HF tokenizer
    nf4_skip: tuple[str, ...] = ()  # modules kept in bf16 under nf4 (see trcompress.model.LM.load)


# Current lineup (re-selected 2026-12-02: newest base checkpoints that fit a 16 GB GPU in 4-bit).
# Bilge-9B (2026-07) added 2026-12-11; the other Turkish anchors are from 2024-25.
MODELS = [
    # --- Turkish-specific
    Entry("TR-GPT2-124M", "ytu-ce-cosmos/turkish-gpt2", "turkish", 124),
    Entry("Kumru-2B", "vngrs/Kumru-2B-Base", "turkish", 2375, "big"),
    Entry("TR-Llama-8B", "ytu-ce-cosmos/Turkish-Llama-8b-v0.1", "turkish", 8030, "big"),
    Entry("TR-Gemma-9B", "ytu-ce-cosmos/Turkish-Gemma-9b-v0.1", "turkish", 9242, "big"),
    # TÜBİTAK BİLGEM, released 2026-07 (gated: accept the terms on the HF page first).
    Entry("Bilge-9B", "BILGEM-AI/Bilge-9B-base", "turkish", 9032, "big"),
    # --- multilingual (2025-26 base models)
    Entry("LFM2.5-230M", "LiquidAI/LFM2.5-230M-Base", "multilingual", 230),
    Entry("LFM2.5-350M", "LiquidAI/LFM2.5-350M-Base", "multilingual", 354),
    Entry("Granite4.0-350M", "ibm-granite/granite-4.0-350m-base", "multilingual", 352),
    Entry("Qwen3.5-0.8B", "Qwen/Qwen3.5-0.8B-Base", "multilingual", 873),
    Entry("LFM2.5-1.2B", "LiquidAI/LFM2.5-1.2B-Base", "multilingual", 1170, "big"),
    Entry("Granite4.0-1B", "ibm-granite/granite-4.0-1b-base", "multilingual", 1632, "big"),
    Entry("LFM3-1.7B", "LiquidAI/LFM3-1.7B-Base", "multilingual", 1729, "big"),
    Entry("Qwen3.5-2B", "Qwen/Qwen3.5-2B-Base", "multilingual", 2274, "big"),
    Entry("LFM2.5-2.6B", "LiquidAI/LFM2.5-2.6B-Base", "multilingual", 2697, "big"),
    Entry("Granite4.1-3B", "ibm-granite/granite-4.1-3b-base", "multilingual", 3403, "big"),
    Entry("Ministral3-3B", "mistralai/Ministral-3-3B-Base-2512", "multilingual", 3849, "big"),
    Entry("Qwen3.5-4B", "Qwen/Qwen3.5-4B-Base", "multilingual", 4660, "big"),
    Entry("Gemma4-E2B", "google/gemma-4-E2B", "multilingual", 5123, "big"),
    Entry("Gemma4-E4B", "google/gemma-4-E4B", "multilingual", 7996, "big"),
    Entry("Granite4.1-8B", "ibm-granite/granite-4.1-8b-base", "multilingual", 8381, "big"),
    # LFM2.5-8B-A1B excluded: 8.0 of its 8.7B params are fused 3-D MoE expert tensors, which
    # bitsandbytes does not quantize, so "nf4" still needs ~14.6 GB and OOMs a 16 GB card.
    # Entry("LFM2.5-8B-A1B", "LiquidAI/LFM2.5-8B-A1B-Base", "multilingual", 8468, "big"),
    Entry("Ministral3-8B", "mistralai/Ministral-3-8B-Base-2512", "multilingual", 8918, "big"),
    Entry("EuroLLM1.5-9B", "utter-project/EuroLLM1.5-9B-Base", "multilingual", 9152, "big"),
    Entry("Qwen3.5-9B", "Qwen/Qwen3.5-9B-Base", "multilingual", 9653, "big"),
    # --- bases of the two continually pre-trained Turkish models (added 2026-12-14), to measure
    #     what the Turkish training adds: TR-Llama-8B = Llama-3-8B fully fine-tuned on 30 GB of
    #     Turkish; TR-Gemma-9B = Gemma-2-9B + Turkish continual pre-training + SFT + DPO.
    Entry("Llama3-8B", "unsloth/llama-3-8b", "multilingual", 8030, "big"),
    Entry("Gemma2-9B", "unsloth/gemma-2-9b", "multilingual", 9242, "big"),
    # --- English-centric controls
    Entry("GPT2-124M", "openai-community/gpt2", "english", 124),
    Entry("SmolLM3-3B", "HuggingFaceTB/SmolLM3-3B-Base", "english", 3075, "big"),
    Entry("Olmo3-7B", "allenai/Olmo-3-1025-7B", "english", 7298, "big"),
]

# Previous lineup, measured in bf16 before the switch to 4-bit (results/*.csv rows with dtype
# bfloat16/float32). Kept so those rows still resolve by label; not run by big_machine.py.
PREVIOUS_GEN = [
    # --- Turkish-specific
    Entry("TR-GPT2-124M", "ytu-ce-cosmos/turkish-gpt2", "turkish", 124),
    Entry("TR-GPT2-355M", "ytu-ce-cosmos/turkish-gpt2-medium", "turkish", 355),
    Entry("TR-GPT2-774M", "ytu-ce-cosmos/turkish-gpt2-large", "turkish", 774),
    Entry("Kumru-2B", "vngrs/Kumru-2B-Base", "turkish", 2375, "big"),
    Entry("Trendyol-7B", "Trendyol/Trendyol-LLM-7b-base-v0.1", "turkish", 6839, "big"),
    Entry("TR-Llama-8B", "ytu-ce-cosmos/Turkish-Llama-8b-v0.1", "turkish", 8030, "big"),
    Entry("TR-Gemma-9B", "ytu-ce-cosmos/Turkish-Gemma-9b-v0.1", "turkish", 9242, "big"),
    # --- multilingual
    Entry("Gemma3-270M", "unsloth/gemma-3-270m", "multilingual", 268),
    Entry("Qwen2.5-0.5B", "Qwen/Qwen2.5-0.5B", "multilingual", 494),
    Entry("XGLM-564M", "facebook/xglm-564M", "multilingual", 564),
    Entry("Qwen3-0.6B", "Qwen/Qwen3-0.6B-Base", "multilingual", 596),
    Entry("Gemma3-1B", "unsloth/gemma-3-1b-pt", "multilingual", 1000, "big"),
    Entry("Llama3.2-1B", "unsloth/Llama-3.2-1B", "multilingual", 1236, "big"),
    Entry("mGPT-1.3B", "ai-forever/mGPT", "multilingual", 1300, "big"),
    Entry("Qwen2.5-1.5B", "Qwen/Qwen2.5-1.5B", "multilingual", 1544, "big"),
    Entry("Qwen3-1.7B", "Qwen/Qwen3-1.7B-Base", "multilingual", 1721, "big"),
    Entry("Gemma2-2B", "unsloth/gemma-2-2b", "multilingual", 2614, "big"),
    Entry("Qwen2.5-3B", "Qwen/Qwen2.5-3B", "multilingual", 3086, "big"),
    Entry("Llama3.2-3B", "unsloth/Llama-3.2-3B", "multilingual", 3213, "big"),
    Entry("Qwen3-4B", "Qwen/Qwen3-4B-Base", "multilingual", 4022, "big"),
    Entry("Gemma3-4B", "unsloth/gemma-3-4b-pt", "multilingual", 4300, "big"),
    Entry("Qwen2.5-7B", "Qwen/Qwen2.5-7B", "multilingual", 7616, "big"),
    Entry("Llama3.1-8B", "unsloth/Meta-Llama-3.1-8B", "multilingual", 8030, "big"),
    Entry("Qwen3-8B", "Qwen/Qwen3-8B-Base", "multilingual", 8191, "big"),
    # --- English-centric controls
    Entry("GPT2-124M", "openai-community/gpt2", "english", 124),
    Entry("SmolLM2-135M", "HuggingFaceTB/SmolLM2-135M", "english", 135),
    Entry("SmolLM2-360M", "HuggingFaceTB/SmolLM2-360M", "english", 362),
]

TOKENIZER_ONLY = [
    Entry("BERTurk", "dbmdz/bert-base-turkish-cased", "turkish", causal=False),
    Entry("Trendyol-8B-T1", "Trendyol/Trendyol-LLM-8B-T1", "turkish", causal=False),
    Entry("mT5", "google/mt5-base", "multilingual", causal=False),
    Entry("XLM-R", "FacebookAI/xlm-roberta-base", "multilingual", causal=False),
    Entry("GPT-4o (o200k)", "tiktoken:o200k_base", "multilingual", causal=False, tiktoken="o200k_base"),
    Entry("GPT-4 (cl100k)", "tiktoken:cl100k_base", "english", causal=False, tiktoken="cl100k_base"),
]

ALL_TOKENIZERS = MODELS + [e for e in PREVIOUS_GEN if e.label not in {m.label for m in MODELS}] + TOKENIZER_ONLY


# Turkish model -> the base model it was trained from (both in MODELS).
ADAPTED_FROM = {"TR-Llama-8B": "Llama3-8B", "TR-Gemma-9B": "Gemma2-9B"}


def by_label(label: str) -> Entry:
    for e in ALL_TOKENIZERS:
        if e.label == label or e.hf_id == label:
            return e
    raise KeyError(label)
