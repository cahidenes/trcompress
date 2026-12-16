"""Command line interface.

  trcompress compress   -m ytu-ce-cosmos/turkish-gpt2 input.txt output.trc
  trcompress decompress output.trc restored.txt          (model is read from the file header)
"""

import argparse
import sys
from pathlib import Path

from .codec import Stats, compress, decompress, read_header
from .coders import CODERS
from .model import LM


def main(argv=None):
    ap = argparse.ArgumentParser(prog="trcompress", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("compress")
    c.add_argument("input")
    c.add_argument("output")
    c.add_argument("-m", "--model", default="ytu-ce-cosmos/turkish-gpt2")
    c.add_argument("-c", "--coder", choices=CODERS, default="ac")
    c.add_argument("--chunk", type=int, default=512, help="tokens per independently coded chunk")
    c.add_argument("--batch", type=int, default=8, help="parallel streams stepped through the model together")
    c.add_argument("--context", type=int,
                   help="tokens of preceding text each chunk is conditioned on (not coded again); "
                        "default 512, or less if the model's window is shorter")
    c.add_argument("--threads", type=int)
    c.add_argument("--device", default="cpu", help="cpu or cuda; decompress on the same kind of device")
    d = sub.add_parser("decompress")
    d.add_argument("input")
    d.add_argument("output")
    d.add_argument("--threads", type=int)
    d.add_argument("--device", default="cpu")
    args = ap.parse_args(argv)

    if args.cmd == "compress":
        text = Path(args.input).read_bytes().decode("utf-8")
        lm = LM.load(args.model, threads=args.threads, device=args.device)
        if args.context is None:  # ~10% smaller on long text for 5-16% more time (results/analysis.md)
            args.context = max(0, min(512, lm.max_context - len(lm.prefix) - args.chunk))
        st = Stats()
        blob = compress(lm, text, args.coder, args.chunk, args.batch, context=args.context, stats=st)
        Path(args.output).write_bytes(blob)
        print(f"{st.n_bytes} -> {st.total_bytes} bytes  ({st.bits_per_byte:.3f} bits/byte, "
              f"ratio {st.n_bytes / max(st.total_bytes, 1):.2f}x, {st.n_tokens} tokens, "
              f"{st.seconds:.1f}s)", file=sys.stderr)
    else:
        blob = Path(args.input).read_bytes()
        header, _ = read_header(blob)
        lm = LM.load(header["model"], threads=args.threads, device=args.device)
        text = decompress(lm, blob)
        Path(args.output).write_bytes(text.encode("utf-8"))
        print(f"restored {len(text.encode())} bytes, CRC ok", file=sys.stderr)


if __name__ == "__main__":
    main()
