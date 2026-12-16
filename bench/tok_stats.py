"""Layer 1: tokenizer statistics on Turkish (and English control) text.

For each tokenizer and each data/*.txt corpus it reports how many tokens a text costs, how
words are split, and whether tokenization is lossless. Writes:
  results/tokenizers.csv        one row per (tokenizer, dataset)
  results/tokenizer_vocab.csv   one row per tokenizer (vocab-level stats)

Usage: python bench/tok_stats.py [--datasets flores_tr flores_en ...] [--only LABEL ...]
"""

import argparse
import hashlib
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bench.registry import ALL_TOKENIZERS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA, RESULTS = ROOT / "data", ROOT / "results"
WORD = re.compile(r"\w+", re.UNICODE)
TR_CHARS = set("çğıöşüÇĞİÖŞÜâîûÂÎÛ")


class Tok:
    """Uniform wrapper over HF and tiktoken tokenizers: ids, char offsets, decode, vocab."""

    def __init__(self, entry):
        self.entry = entry
        if entry.tiktoken:
            import tiktoken
            self.tt = tiktoken.get_encoding(entry.tiktoken)
            self.hf = None
        else:
            from transformers import AutoTokenizer
            self.hf = AutoTokenizer.from_pretrained(entry.hf_id)
            self.tt = None

    @property
    def vocab_size(self) -> int:
        return self.tt.n_vocab if self.tt else len(self.hf)

    def encode(self, text: str):
        """Return (ids, [(start, end) char spans])."""
        if self.tt:
            ids = self.tt.encode(text, disallowed_special=())
            _, starts = self.tt.decode_with_offsets(ids)
            ends = starts[1:] + [len(text)]
            return ids, list(zip(starts, ends))
        enc = self.hf(text, add_special_tokens=False, return_offsets_mapping=True)
        return enc["input_ids"], enc["offset_mapping"]

    def decode(self, ids) -> str:
        if self.tt:
            return self.tt.decode(ids)
        return self.hf.decode(ids, skip_special_tokens=False, clean_up_tokenization_spaces=False)

    def unk_id(self):
        return None if self.tt else self.hf.unk_token_id

    def vocab_strings(self):
        if self.tt:
            for i in range(self.tt.n_vocab):
                try:
                    yield self.tt.decode_single_token_bytes(i).decode("utf-8", "replace")
                except KeyError:
                    continue
        else:
            for i in range(len(self.hf)):
                yield self.hf.decode([i])

    def fingerprint(self) -> str:
        """Hash of the vocabulary, to detect models that share one tokenizer."""
        h = hashlib.sha1()
        if self.tt:
            h.update(self.entry.tiktoken.encode())
        else:
            for t, i in sorted(self.hf.get_vocab().items(), key=lambda x: x[1]):
                h.update(f"{i}:{t}\n".encode())
        return h.hexdigest()[:12]


def text_stats(tok: Tok, text: str) -> dict:
    ids, spans = tok.encode(text)
    lossless = tok.decode(ids) == text

    words = [(m.start(), m.end()) for m in WORD.finditer(text)]
    # number of tokens overlapping each word
    starts = np.array([s for s, _ in spans], dtype=np.int64)
    ends = np.array([e for _, e in spans], dtype=np.int64)
    order = np.argsort(starts, kind="stable")
    starts, ends = starts[order], ends[order]
    per_word = np.empty(len(words), dtype=np.int64)
    for k, (ws, we) in enumerate(words):
        lo = np.searchsorted(ends, ws, side="right")   # first token ending after word start
        hi = np.searchsorted(starts, we, side="left")  # first token starting at/after word end
        cand = slice(max(lo - 2, 0), hi)
        s, e = starts[cand], ends[cand]
        per_word[k] = max(int(((s < we) & (e > ws)).sum()), 1)

    n_tok, n_words = len(ids), max(len(words), 1)
    n_chars, n_bytes = len(text), len(text.encode("utf-8"))
    unk = tok.unk_id()
    return {
        "tokens": n_tok,
        "words": len(words),
        "chars": n_chars,
        "bytes": n_bytes,
        "tokens_per_1k_words": 1000 * n_tok / n_words,
        "tokens_per_1k_chars": 1000 * n_tok / n_chars,
        "chars_per_token": n_chars / n_tok,
        "bytes_per_token": n_bytes / n_tok,
        "fertility": float(per_word.mean()) if len(words) else 0.0,
        "pct_words_split": 100 * float((per_word >= 2).mean()) if len(words) else 0.0,
        "pct_words_3plus": 100 * float((per_word >= 3).mean()) if len(words) else 0.0,
        "unk_rate_pct": 100 * (sum(1 for i in ids if i == unk) / n_tok if unk is not None else 0.0),
        "lossless": lossless,
    }


def vocab_stats(tok: Tok) -> dict:
    n = tr = clean_words = 0
    for s in tok.vocab_strings():
        n += 1
        if any(c in TR_CHARS for c in s):
            tr += 1
    return {"vocab_size": tok.vocab_size, "vocab_tr_char_tokens": tr,
            "vocab_tr_char_pct": 100 * tr / max(n, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="*")
    ap.add_argument("--only", nargs="*", help="tokenizer labels")
    args = ap.parse_args()
    RESULTS.mkdir(exist_ok=True)
    files = sorted(DATA.glob("*.txt"))
    if args.datasets:
        files = [f for f in files if f.stem in args.datasets]
    texts = {f.stem: f.read_text(encoding="utf-8") for f in files}
    print("datasets:", {k: f"{len(v.encode()) // 1024} KB" for k, v in texts.items()})

    rows, vrows, seen = [], [], {}
    for e in ALL_TOKENIZERS:
        if args.only and e.label not in args.only:
            continue
        t0 = time.time()
        try:
            tok = Tok(e)
        except Exception as ex:  # missing / broken repo: record and continue
            print(f"!! {e.label}: {type(ex).__name__}: {ex}"[:300])
            continue
        fp = tok.fingerprint()
        shared = seen.setdefault(fp, e.label)
        vrows.append({"tokenizer": e.label, "hf_id": e.hf_id, "group": e.group,
                      "same_tokenizer_as": shared if shared != e.label else "",
                      "fingerprint": fp, **vocab_stats(tok)})
        for name, text in texts.items():
            rows.append({"tokenizer": e.label, "group": e.group, "dataset": name,
                         **text_stats(tok, text)})
        r = [x for x in rows if x["tokenizer"] == e.label]
        msg = "  ".join(f"{x['dataset']}: fert={x['fertility']:.2f}" for x in r[:3])
        print(f"{e.label:16s} V={tok.vocab_size:>7d}  {msg}  ({time.time() - t0:.0f}s)", flush=True)

    df, vdf = pd.DataFrame(rows), pd.DataFrame(vrows)
    # Turkish "token tax" on the parallel FLORES set: tokens(TR) / tokens(EN) for the same content
    if {"flores_tr", "flores_en"} <= set(texts):
        piv = df.pivot(index="tokenizer", columns="dataset", values="tokens")
        vdf["flores_tr_en_token_ratio"] = vdf["tokenizer"].map(piv["flores_tr"] / piv["flores_en"])
    out = RESULTS / "tokenizers.csv"
    if out.exists():  # keep rows of datasets / tokenizers not measured now
        old = pd.read_csv(out)
        redone = old.dataset.isin(df.dataset) & old.tokenizer.isin(df.tokenizer)
        df = pd.concat([old[~redone], df], ignore_index=True)
    df.to_csv(out, index=False)
    if "flores_tr_en_token_ratio" in vdf:  # a full run; partial ones leave the vocab table alone
        vdf.to_csv(RESULTS / "tokenizer_vocab.csv", index=False)
    print(f"wrote {RESULTS / 'tokenizers.csv'} and {RESULTS / 'tokenizer_vocab.csv'}")


if __name__ == "__main__":
    main()
