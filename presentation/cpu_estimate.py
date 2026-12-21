"""One-core CPU speed of models that are too slow to time in full (fp32, 32 streams, like bench/cpu1.py).

Speed does not depend on the values of the weights, so no weights are downloaded: the model is built from its
config with random values, a coding step is timed with few layers at two depths (KV cache at 256 tokens, the
middle of a 512-token chunk), and the time is extrapolated linearly to the full depth.
Against the solo runs in results/codec_cpu1.csv it gives 77-118% of the measured speed for LFM, Granite and
Qwen3.5-0.8B, but 160-210% for the GPT-2 models: their steps are so short that copying the KV cache, which grows
with depth and length, dominates. So measured values are used where they exist.
Prints one JSON row per model.   Usage: python presentation/cpu_estimate.py LABEL ...
"""
import json
import os
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoConfig, AutoModelForCausalLM

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bench.registry import by_label  # noqa: E402
from trcompress.coders import make_encoder  # noqa: E402

B, CTX, CORE = 32, 256, 2


def step_time(name, layers):
    cfg = AutoConfig.from_pretrained(name).get_text_config()
    if getattr(cfg, "layer_types", None):
        cfg.layer_types = cfg.layer_types[:layers]
    cfg.num_hidden_layers = layers
    with torch.device("meta"):
        m = AutoModelForCausalLM.from_config(cfg, dtype=torch.float32)
    m.to_empty(device="cpu")
    for t in [*m.parameters(), *m.buffers()]:
        if t.is_floating_point():
            t.data.uniform_(-0.02, 0.02)
    m.eval()
    ids = torch.randint(10, 1000, (B, CTX))
    os.sched_setaffinity(0, range(8))
    torch.set_num_threads(8)  # the prefill is not timed
    past = m(ids, use_cache=True, logits_to_keep=1).past_key_values
    torch.set_num_threads(1)
    os.sched_setaffinity(0, {CORE})
    ts, coder, true = [], make_encoder("ac"), np.arange(B)
    for _ in range(7):
        t = time.perf_counter()
        out = m(ids[:, :1], past_key_values=past, use_cache=True)
        past = out.past_key_values
        coder.encode_step(true, torch.softmax(out.logits[:, -1].float(), -1).numpy())
        ts.append(time.perf_counter() - t)
    os.sched_setaffinity(0, range(os.cpu_count()))
    return statistics.median(ts[1:])


with torch.no_grad():
    for label in sys.argv[1:]:
        try:
            name = by_label(label).hf_id
            cfg = AutoConfig.from_pretrained(name).get_text_config()
            full, (a, b) = cfg.num_hidden_layers, (4, 8) if cfg.num_hidden_layers >= 12 else (2, 4)
            ta, tb = step_time(name, a), step_time(name, b)
            s = ta + (tb - ta) / (b - a) * (full - a)
            print(json.dumps({"model": label, "layers": full, "step_s": s, "tokens_per_s": B / s}), flush=True)
        except Exception as e:
            print(json.dumps({"model": label, "error": f"{type(e).__name__}: {e}"[:300]}), flush=True)
