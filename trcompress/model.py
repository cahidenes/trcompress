"""Language-model wrapper: tokenization and deterministic next-token probabilities.

Two code paths:
  * `step_chunks`  - incremental KV-cache decoding, used by BOTH the encoder and the decoder of
                     the real codec, so they see bit-identical probabilities.
  * `chunk_logprobs` - teacher-forced full forward pass, used only for statistics (fast, but its
                     floats differ slightly from the incremental path, so it must never feed a coder).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Callable, Sequence

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")  # deterministic cuBLAS (codec needs it)
SLICE = 64  # positions per LM-head slice in chunk_logprobs (bounds memory to SLICE x vocab floats)
PREFILL = 512  # context tokens fed per forward pass; part of the format: encoder and decoder must agree


def load_tokenizer(name: str):
    return AutoTokenizer.from_pretrained(name, trust_remote_code=False)


def default_prefix(tok) -> list[int]:
    """Special tokens the model's own tokenizer puts in front of a text (e.g. <bos> for
    Gemma/Llama, nothing for GPT-2/Qwen). Using the model's training-time convention matters a
    lot: Gemma loses ~2.5 bits/token without <bos>, turkish-gpt2 collapses WITH <|endoftext|>."""
    bare = tok("x", add_special_tokens=False)["input_ids"]
    full = tok("x", add_special_tokens=True)["input_ids"]
    for k in range(len(full) - len(bare) + 1):
        if full[k : k + len(bare)] == bare:
            return list(full[:k])
    return []


def tokenize(tok, text: str) -> list[int]:
    return tok(text, add_special_tokens=False)["input_ids"]


def detokenize(tok, ids: Sequence[int]) -> str:
    return tok.decode(list(ids), skip_special_tokens=False, clean_up_tokenization_spaces=False)


@dataclass
class LM:
    name: str
    tok: object
    model: torch.nn.Module
    prefix: list[int]  # tokens fed before every chunk; empty -> first token coded uniformly

    @classmethod
    def load(cls, name: str, threads: int | None = None, dtype=torch.float32, device: str = "cpu",
             gpu_mem_gb: float | None = None, nf4_skip: tuple[str, ...] = ()) -> "LM":
        """`device="cuda"` puts the whole model on the GPU. With `gpu_mem_gb`, layers that do not
        fit in that budget are kept in CPU RAM and streamed in by accelerate (same weights, same
        dtype: slower, but numerically the same model - used for 7-9B models on a 16 GB card).
        `dtype` is a torch dtype or its name; "nf4" loads 4-bit NF4 weights (bitsandbytes, bf16
        compute, CUDA only). bitsandbytes keeps the LM head in bf16; `nf4_skip` lists more module
        name patterns (transformers' skip-module syntax) to keep in bf16."""
        if threads:
            torch.set_num_threads(threads)
        torch.use_deterministic_algorithms(True)
        tok = load_tokenizer(name)
        kw = {}
        if dtype == "nf4":
            if device == "cpu":
                raise ValueError("nf4 needs a CUDA device")
            from transformers import BitsAndBytesConfig
            kw = {"quantization_config": BitsAndBytesConfig(
                      load_in_4bit=True, bnb_4bit_quant_type="nf4",
                      bnb_4bit_compute_dtype=torch.bfloat16,
                      llm_int8_skip_modules=["lm_head", *nf4_skip] if nf4_skip else None),
                  "device_map": {"": device}}
            dtype = torch.bfloat16
        elif isinstance(dtype, str):
            dtype = getattr(torch, dtype)
        if gpu_mem_gb and device != "cpu" and not kw:
            kw = {"device_map": "auto", "max_memory": {0: f"{gpu_mem_gb}GiB", "cpu": "56GiB"}}
        try:
            model = AutoModelForCausalLM.from_pretrained(name, dtype=dtype, **kw)
        except ValueError as ex:  # e.g. mistral3: text LM only exists inside an image-text model
            if "Unrecognized configuration class" not in str(ex):
                raise
            from transformers import AutoModelForImageTextToText
            model = AutoModelForImageTextToText.from_pretrained(name, dtype=dtype, **kw)
        if not kw and device != "cpu":
            model.to(device)
        model.eval()
        return cls(name, tok, model, default_prefix(tok))

    @property
    def device(self) -> torch.device:
        """Where inputs go (with CPU offload, accelerate executes everything on the GPU)."""
        dmap = getattr(self.model, "hf_device_map", None) or {}
        gpus = [d for d in dmap.values() if isinstance(d, int) or str(d).startswith("cuda")]
        if gpus:
            return torch.device("cuda", gpus[0]) if isinstance(gpus[0], int) else torch.device(gpus[0])
        return self.model.get_input_embeddings().weight.device

    @property
    def filler_id(self) -> int:
        """Token fed to finished chunks / padding positions (its outputs are never used)."""
        for v in (*self.prefix, self.tok.eos_token_id, self.tok.pad_token_id, 0):
            if v is not None:
                return int(v)
        return 0

    @property
    def vocab_size(self) -> int:
        return int(self.model.get_output_embeddings().weight.shape[0])

    @property
    def max_context(self) -> int:
        # Multimodal configs (gemma4, mistral3) keep the LM's limits in text_config.
        cfg = self.model.config.get_text_config()
        for attr in ("max_position_embeddings", "n_positions", "n_ctx"):
            v = getattr(cfg, attr, None)
            if v:
                return int(v)
        return 2048

    @torch.no_grad()
    def step_chunks(
        self,
        lengths: Sequence[int],
        callback: Callable[[int, np.ndarray, np.ndarray], np.ndarray],
        contexts: Sequence[Sequence[int]] | None = None,
    ) -> None:
        """Run a batch of chunks token by token.

        At step t, `callback(t, active, probs)` receives the indices of chunks that still have a
        token to code and their next-token distributions (float32, shape [len(active), V]). It
        must return the true tokens for those chunks (the encoder knows them; the decoder decodes
        them). Finished chunks are fed the start token so the batch shape stays constant, which
        keeps the floating-point computation identical between encoder and decoder.

        `contexts` (one per chunk, all the same length) are already-known tokens fed after the
        prefix and before the chunk: they condition the first predictions but are not coded.
        """
        B, T = len(lengths), max(lengths) if lengths else 0
        lengths_np = np.asarray(lengths)
        V = self.vocab_size
        past = None
        dev = self.device
        ctx = [list(c) for c in contexts] if contexts is not None else [[] for _ in range(B)]
        if len(ctx) != B or len({len(c) for c in ctx}) > 1:
            raise ValueError("need one context per chunk, all of the same length")
        first = [self.prefix + c for c in ctx]
        inp = torch.tensor(first, dtype=torch.long, device=dev) if B and first[0] else None
        for t in range(T):
            if inp is None:  # no prefix/context: first token of every chunk is coded uniformly
                probs = np.full((B, V), 1.0 / V, dtype=np.float32)
            else:
                # A prefill needs only its last position: full logits are [B, context, V], which is
                # 6+ GB for 8 x 1536 tokens and Gemma's 256k vocabulary.
                # It is also fed in pieces: attention over a long prefill at once needs [B, heads, K, K].
                keep = {"logits_to_keep": 1} if inp.shape[1] > 1 else {}
                for piece in inp.split(PREFILL, dim=1):
                    out = self.model(input_ids=piece, past_key_values=past, use_cache=True, **keep)
                    past = out.past_key_values
                probs = torch.softmax(out.logits[:, -1, :].float(), dim=-1).cpu().numpy()
            active = np.nonzero(lengths_np > t)[0]
            nxt = callback(t, active, probs[active])
            feed = np.full(B, self.filler_id, dtype=np.int64)
            feed[active] = nxt
            inp = torch.from_numpy(feed).view(B, 1).to(dev)

    def _hidden(self, inp, mask):
        """Final hidden states of the model body (no LM head, so no [B, L, V] logits tensor)."""
        body = self.model.get_decoder() if hasattr(self.model, "get_decoder") else self.model.base_model
        dev = self.device
        return body(input_ids=inp.to(dev), attention_mask=mask.to(dev)).last_hidden_state

    def _logits(self, h):
        """LM head on a slice of hidden states, replicating the CausalLM post-processing
        (Granite's logits_scaling, Gemma's final softcap) in the head's own dtype, in the same
        order as transformers, so the result matches the model's forward bit for bit."""
        logits = self.model.get_output_embeddings()(h)
        cfg = self.model.config
        tcfg = cfg.get_text_config() if hasattr(cfg, "get_text_config") else cfg
        scale = getattr(cfg, "logits_scaling", None) or getattr(tcfg, "logits_scaling", None)
        if scale:
            logits = logits / scale
        cap = getattr(cfg, "final_logit_softcapping", None) or getattr(tcfg, "final_logit_softcapping", None)
        if cap:
            logits = logits / cap
            logits = torch.tanh(logits)
            logits = logits * cap
        return logits.float()

    @torch.no_grad()
    def check_sliced_head(self, n: int = 12) -> float:
        """Max |difference| between the sliced path and the model's own forward (should be ~0)."""
        inp = torch.tensor([(self.prefix + list(range(100, 100 + n)))[:n]])
        mask = torch.ones_like(inp)
        ref = self.model(input_ids=inp.to(self.device), attention_mask=mask.to(self.device)).logits.float()[0]
        got = self._logits(self._hidden(inp, mask)[0]).to(ref.device)
        return float((torch.log_softmax(ref, -1) - torch.log_softmax(got, -1)).abs().max())

    @torch.no_grad()
    def chunk_logprobs(self, chunks: Sequence[Sequence[int]], want_rank: bool = False,
                       contexts: Sequence[Sequence[int]] | None = None):
        """Teacher-forced log2-probabilities of every token in each chunk (statistics only).

        Returns a list of (bits[np.float64], ranks[np.int64] or None) per chunk, where
        bits[i] = -log2 p(chunk[i] | start, context, chunk[:i]). `contexts` (optional, one per
        chunk, lengths may differ) are known tokens placed before the chunk and not scored.
        """
        V = self.vocab_size
        ctx = [list(c) for c in contexts] if contexts is not None else [[] for _ in chunks]
        pres = [self.prefix + c for c in ctx]
        seqs = [pre + list(c[:-1]) for pre, c in zip(pres, chunks)]  # model inputs
        L = max(len(x) for x in seqs)
        res = []
        logp = None
        if L > 0:
            inp = torch.full((len(chunks), L), self.filler_id, dtype=torch.long)
            mask = torch.zeros((len(chunks), L), dtype=torch.long)
            for b, x in enumerate(seqs):
                if x:
                    inp[b, : len(x)] = torch.tensor(x)
                    mask[b, : len(x)] = 1
            hidden = self._hidden(inp, mask)  # [B, L, d] - full-vocab logits are built in slices below
        for b, c in enumerate(chunks):
            P = len(pres[b])
            tgt = torch.tensor(list(c))
            # position j of the input predicts input token j+1; with a prefix (+ context) of length
            # P the chunk's token i is predicted at position P-1+i. With P = 0 token 0 is uniform.
            first = 0 if P else 1
            bits = np.empty(len(c), dtype=np.float64)
            ranks = np.empty(len(c), dtype=np.int64) if want_rank else None
            if not P:
                bits[0] = np.log2(V)
                if want_rank:
                    ranks[0] = int(c[0])  # uniform distribution, ties broken by token id
            if len(c) > first:
                off = P - 1 if P else 0
                h = hidden[b, off : off + len(c) - first]
                t_all = tgt[first:]
                for s0 in range(0, len(h), SLICE):
                    lp = torch.log_softmax(self._logits(h[s0 : s0 + SLICE]), dim=-1)
                    tt = t_all[s0 : s0 + SLICE]
                    true_lp = lp.gather(1, tt[:, None].to(lp.device))[:, 0]
                    bits[first + s0 : first + s0 + len(tt)] = (-true_lp / np.log(2)).double().cpu().numpy()
                    if want_rank:
                        ranks[first + s0 : first + s0 + len(tt)] = (lp > true_lp[:, None]).sum(dim=1).cpu().numpy()
            res.append((bits, ranks))
        return res


def split_chunks(ids: Sequence[int], chunk_len: int) -> list[list[int]]:
    return [list(ids[i : i + chunk_len]) for i in range(0, len(ids), chunk_len)]
