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


MODELS = [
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

ALL_TOKENIZERS = MODELS + TOKENIZER_ONLY


def by_label(label: str) -> Entry:
    for e in ALL_TOKENIZERS:
        if e.label == label or e.hf_id == label:
            return e
    raise KeyError(label)
