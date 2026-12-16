"""Tables for the context experiments (chunk 512 + K tokens of preceding text) -> results/context.md

  * ideal (entropy.py --context): every chunk but the first sees K tokens before it (one stream)
  * real codec (run.py --contexts): B parallel streams, so the first chunk of each stream is cold
"""

from pathlib import Path

import pandas as pd

RES = Path(__file__).resolve().parent.parent / "results"


def main():
    out = ["# Context carried across chunks (chunk = 512 tokens)\n"]
    e = pd.read_csv(RES / "entropy.csv")
    e["context"] = e.get("context", 0)
    e["context"] = e["context"].fillna(0).astype(int)
    e = e[e.chunk_len == 512]
    have = e[e.context > 0][["model", "dtype"]].drop_duplicates()
    e = e.merge(have, on=["model", "dtype"])
    if len(e):
        out.append("## Ideal size with a sliding window (bits/byte; % = saving vs K=0)\n")
        for ds, d in e.groupby("dataset"):
            p = d.pivot_table(index="model", columns="context", values="bits_per_byte")
            if 0 not in p:
                continue
            t = p.copy()
            for k in [c for c in p.columns if c]:
                t[f"save@{k}"] = (100 * (1 - p[k] / p[0])).round(1).astype(str) + "%"
            t = t.sort_values(max(p.columns))
            out.append(f"### {ds}\n\n" + t.round(3).to_markdown() + "\n")
        # same table, ranked at the largest context: does the leaderboard change?
        k = e.context.max()
        r = e[e.context.isin([0, k])].pivot_table(index="model", columns=["context", "dataset"], values="bits_per_byte")
        out.append(f"## Rank by dataset, cold (K=0) vs K={k}\n\n" + r.rank().astype(int).to_markdown() + "\n")
    c = pd.read_csv(RES / "codec.csv")
    if "context" in c:
        c["context"] = c["context"].fillna(0).astype(int)
        m = c[["model", "dtype"]].drop_duplicates().merge(
            c[c.context > 0][["model", "dtype"]].drop_duplicates(), on=["model", "dtype"])
        c = c.merge(m, on=["model", "dtype"])
        c = c[(c.chunk_len == 512) & (c.coder == "ac")]
        if len(c):
            c["kb"] = (c.bytes / 1024).round().astype(int)
            t = c[["model", "dataset", "kb", "batch", "context", "bits_per_byte", "ideal_bits_per_byte",
                   "coding_overhead_pct", "compress_kBps", "decompress_kBps", "roundtrip_ok"]]
            t = t.sort_values(["model", "dataset", "kb", "batch", "context"])
            out.append("## Real codec (arithmetic coding, nf4, GPU)\n\n" + t.round(3).to_markdown(index=False) + "\n")
    (RES / "context.md").write_text("\n".join(out))
    print("wrote", RES / "context.md")


if __name__ == "__main__":
    main()
