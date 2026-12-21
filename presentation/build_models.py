"""Turn GPT-2 and TR-GPT2 into small 4-bit ONNX files that run in the browser, and pack the tokenizers.

  python build_models.py {gpt2,trgpt2,gemma,bilge} OUTDIR     (needs onnx, numpy, safetensors, regex)

Each model takes `ids` [T] and returns `logits` [T, V] (T <= MAXT, no KV cache: the demo texts are
short). Weights are block-wise 4-bit (block 32, MSE-optimal scale), with the embedding table
shared between input and output. For Gemma and Bilge only the tokenizer is written. Gemma's vocabulary is cut to Latin-script tokens; the tokenizer's
byte fallback still covers every other character.
"""
import glob
import gzip
import json
import struct
import sys
from pathlib import Path

import numpy as np
import onnx
from onnx import TensorProto as TP, helper as h, numpy_helper as nh
from safetensors import safe_open

MAXT, BLK = 256, 32
ACC = 4
HUBS = ["/media/cahid/62E4748AE47461E9/hf_cache/hub", str(Path.home() / ".cache/huggingface/hub")]
REPO = {"gpt2": "openai-community--gpt2", "trgpt2": "ytu-ce-cosmos--turkish-gpt2",
        "gemma": "unsloth--gemma-3-270m", "bilge": "BILGEM-AI--Bilge-9B-base"}


def find(model, name):
    for hub in HUBS:
        for f in glob.glob(f"{hub}/models--{REPO[model]}/snapshots/*/{name}"):
            return f
    raise FileNotFoundError(f"{model}/{name}")


def load_weights(model):
    path = find(model, "model.safetensors")
    with open(path, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        head = json.loads(f.read(n))
        head.pop("__metadata__", None)
        base, out = 8 + n, {}
        for k, v in head.items():
            a, b = v["data_offsets"]
            f.seek(base + a)
            raw = f.read(b - a)
            if v["dtype"] == "BF16":
                x = (np.frombuffer(raw, "<u2").astype(np.uint32) << 16).view(np.float32)
            elif v["dtype"] == "F32":
                x = np.frombuffer(raw, "<f4")
            else:
                continue  # GPT-2's uint8 causal-mask buffers
            out[k.removeprefix("transformer.").removeprefix("model.")] = x.reshape(v["shape"])
    return out


def quant(w):
    """[N, K] floats -> ([N, blocks, 16] packed nibbles, [N, blocks] scales); value = (q - 8) * scale."""
    n, k = w.shape
    assert k % BLK == 0
    b = w.reshape(-1, BLK).astype(np.float32)
    peak = b[np.arange(len(b)), np.abs(b).argmax(1)]
    base = peak / -8.0
    base[base == 0] = 1e-8
    best, bs, bq = np.full(len(b), np.inf, np.float32), base.copy(), np.zeros(b.shape, np.uint8)
    for m in np.linspace(0.65, 1.1, 10, dtype=np.float32):
        s = base * m
        q = np.clip(np.rint(b / s[:, None]), -8, 7)
        err = ((q * s[:, None] - b) ** 2).sum(1)
        up = err < best
        best[up], bs[up], bq[up] = err[up], s[up], (q[up] + 8).astype(np.uint8)
    packed = bq[:, 0::2] | (bq[:, 1::2] << 4)
    return packed.reshape(n, k // BLK, BLK // 2), bs.reshape(n, k // BLK)


class G:
    def __init__(self):
        self.nodes, self.init, self.n = [], [], 0

    def c(self, x, name=None):
        self.n += 1
        name = name or f"c{self.n}"
        self.init.append(nh.from_array(np.asarray(x), name))
        return name

    def op(self, kind, *inp, out=None, domain="", **kw):
        self.n += 1
        out = out or f"t{self.n}"
        self.nodes.append(h.make_node(kind, list(inp), [out], domain=domain, **kw))
        return out

    def lin(self, x, w, bias=None):
        """x @ w.T + bias for w [out, in], stored in 4 bits."""
        q, s = quant(w)
        return self.nbits(x, self.c(q), self.c(s), w.shape, bias)

    def nbits(self, x, q, s, shape, bias=None, out=None):
        y = self.op("MatMulNBits", x, q, s, domain="com.microsoft", K=shape[1], N=shape[0], bits=4,
                    block_size=BLK, accuracy_level=ACC, out=out if bias is None else None)
        return y if bias is None else self.op("Add", y, self.c(bias))

    def embed(self, ids, q, s, d):
        """Rows of a packed table, unpacked with standard ops so the table can be shared with the head."""
        r = self.op("Gather", q, ids, axis=0)
        lo = self.op("BitwiseAnd", r, self.c(np.uint8(15)))
        hi = self.op("BitShift", r, self.c(np.uint8(4)), direction="RIGHT")
        ax = self.c(np.array([-1], np.int64))
        x = self.op("Concat", self.op("Unsqueeze", lo, ax), self.op("Unsqueeze", hi, ax), axis=-1)
        x = self.op("Reshape", x, self.c(np.array([0, 0, BLK], np.int64)))
        x = self.op("Sub", self.op("Cast", x, to=TP.FLOAT), self.c(np.float32(8)))
        x = self.op("Mul", x, self.op("Unsqueeze", self.op("Gather", s, ids, axis=0), ax))
        return self.op("Reshape", x, self.c(np.array([0, d], np.int64)))

    def heads(self, x, n, d):
        return self.op("Transpose", self.op("Reshape", x, self.c(np.array([-1, n, d], np.int64))), perm=[1, 0, 2])

    def attn(self, q, k, v, scale, mask, out_dim):
        a = self.op("Mul", self.op("MatMul", q, self.op("Transpose", k, perm=[0, 2, 1])), self.c(np.float32(scale)))
        a = self.op("Softmax", self.op("Add", a, mask), axis=-1)
        y = self.op("Transpose", self.op("MatMul", a, v), perm=[1, 0, 2])
        return self.op("Reshape", y, self.c(np.array([-1, out_dim], np.int64)))

    def prefix(self, table, T, axes):
        z = self.c(np.zeros(len(axes), np.int64))
        ends = T if len(axes) == 1 else self.op("Concat", *[T] * len(axes), axis=0)
        return self.op("Slice", self.c(table), z, ends, self.c(np.array(axes, np.int64)))

    def save(self, path, V):
        g = h.make_graph(self.nodes, "lm", [h.make_tensor_value_info("ids", TP.INT64, ["T"])],
                         [h.make_tensor_value_info("logits", TP.FLOAT, ["T", V])], self.init)
        m = h.make_model(g, opset_imports=[h.make_opsetid("", 20), h.make_opsetid("com.microsoft", 1)], ir_version=9)
        onnx.save(m, path)


MASK = np.triu(np.full((1, MAXT, MAXT), -1e9, np.float32), 1)


def build_gpt2(w, path):
    g, d, H = G(), 768, 12
    T = g.op("Shape", "ids")
    # All embedding rows share a large offset, which 4 bits cannot hold next to the small differences
    # (GPT-2: 3.0 -> 4.1 bits/byte). Store it once; in the head it shifts all logits equally, so it cancels.
    mean = w["wte.weight"].mean(0)
    q, s = quant(w["wte.weight"] - mean)
    q, s = g.c(q), g.c(s)
    x = g.op("Add", g.op("Add", g.embed("ids", q, s, d), g.c(mean)), g.prefix(w["wpe.weight"][:MAXT], T, [0]))
    mask = g.prefix(MASK, T, [1, 2])
    ln = lambda x, n: g.op("LayerNormalization", x, g.c(w[n + ".weight"]), g.c(w[n + ".bias"]), axis=-1, epsilon=1e-5)
    for i in range(12):
        p = f"h.{i}."
        y = g.lin(ln(x, p + "ln_1"), w[p + "attn.c_attn.weight"].T, w[p + "attn.c_attn.bias"])
        qkv = [g.op("Slice", y, g.c(np.array([j * d])), g.c(np.array([(j + 1) * d])), g.c(np.array([1]))) for j in range(3)]
        y = g.attn(*[g.heads(t, H, 64) for t in qkv], 1 / 8, mask, d)
        x = g.op("Add", x, g.lin(y, w[p + "attn.c_proj.weight"].T, w[p + "attn.c_proj.bias"]))
        y = g.lin(ln(x, p + "ln_2"), w[p + "mlp.c_fc.weight"].T, w[p + "mlp.c_fc.bias"])
        y = g.op("Gelu", y, approximate="tanh")
        x = g.op("Add", x, g.lin(y, w[p + "mlp.c_proj.weight"].T, w[p + "mlp.c_proj.bias"]))
    g.nbits(ln(x, "ln_f"), q, s, w["wte.weight"].shape, out="logits")
    g.save(path, len(w["wte.weight"]))


def latin(tok):
    """Tokens written only with ASCII, Latin letters, common punctuation and symbols."""
    return all(c in "▁\n\t" or 0x20 <= ord(c) < 0x7F or 0xA0 <= ord(c) < 0x250 or 0x2010 <= ord(c) < 0x2040
               or c in "₺€™→−•…" for c in tok)


def tokenizer(model):
    """Compact tokenizer: gzip JSON {kind, regex, vocab: [str], merges: [left ids, right ids, merged ids], added}."""
    t = json.load(open(find(model, "tokenizer.json"), encoding="utf-8"))
    vocab, merges = t["model"]["vocab"], [m.split(" ") if isinstance(m, str) else m for m in t["model"]["merges"]]
    added = {a["content"]: a["id"] for a in t["added_tokens"]}
    if model == "gemma":
        full = {**vocab, **added}
        keep = sorted(i for s, i in full.items() if i in (1, 2) or (latin(s) and not s.startswith("<unused")
                      and s not in ("<pad>", "<unk>", "<mask>", "[multimodal]", "<image_soft_token>")))
        new = {old: k for k, old in enumerate(keep)}
        vocab = {s: new[i] for s, i in vocab.items() if i in new}
        added = {s: new[i] for s, i in added.items() if i in new and i > 2 and not s.startswith("<0x")}
    else:
        vocab, added = {**vocab, **added}, {}
    merges = [(vocab[a], vocab[b], vocab[a + b]) for a, b in merges if a in vocab and b in vocab and a + b in vocab]
    words = [""] * (max([*vocab.values(), *added.values()]) + 1)
    for s, i in vocab.items():
        words[i] = s
    for s, i in added.items():
        words[i] = s
    pre = t["pre_tokenizer"].get("pretokenizers", [{}])[0].get("pattern", {}).get("Regex")
    rx = pre or r"'s|'t|'re|'ve|'m|'ll|'d| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+"
    out = {"kind": "spm" if model == "gemma" else "bytes", "regex": rx, "vocab": words,
           "merges": [list(c) for c in zip(*merges)], "added": sorted(added.values()),
           "bos": words.index("<bos>") if model == "gemma" else None}
    return out


if __name__ == "__main__":
    model, out = sys.argv[1], Path(sys.argv[2])
    tok = tokenizer(model)
    (out / f"{model}.tok.gz").write_bytes(gzip.compress(json.dumps(tok, ensure_ascii=False, separators=(",", ":")).encode(), 9))
    print(model, "vocab", len(tok["vocab"]), "merges", len(tok["merges"][0]))
    if model in ("gpt2", "trgpt2"):
        build_gpt2(load_weights(model), out / f"{model}.onnx")
