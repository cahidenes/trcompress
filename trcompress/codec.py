"""LLM-based lossless text codec.

File layout (.trc), all integers are LEB128 varints:
  b"TRC2" | len(model) model(UTF-8) | coder id (1 byte) | chunk_len | batch | context | n_tokens
  | n_bytes | CRC32 of the text (4 bytes LE) | payload (coder output)
(TRC1 files, without `context`, are still decoded with their old layout.)

Text is tokenized once and split into fixed-length chunks. The chunks are laid out as `batch`
contiguous streams that are stepped through the model in lock-step (see plan()); inside a
stream each chunk is conditioned on up to `context` tokens of the text before it, which the
decoder has already restored. The decoder rebuilds the exact same rounds, so it sees
bit-identical probabilities.
"""

from __future__ import annotations

import time
import zlib
from dataclasses import dataclass, field

import numpy as np
import torch

from .coders import CODERS, make_decoder, make_encoder
from .model import LM, detokenize, split_chunks, tokenize

MAGIC = b"TRC2"     # adds `context`; stream layout (see plan())
MAGIC_V1 = b"TRC1"  # still readable


class RoundTripError(ValueError):
    pass


def _varint(n: int) -> bytes:
    out = bytearray()
    while n >= 0x80:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    out.append(n)
    return bytes(out)


def _read_varint(buf: bytes, pos: int) -> tuple[int, int]:
    n = shift = 0
    while True:
        b = buf[pos]
        pos += 1
        n |= (b & 0x7F) << shift
        if b < 0x80:
            return n, pos
        shift += 7


@dataclass
class Stats:
    n_bytes: int = 0
    n_chars: int = 0
    n_tokens: int = 0
    header_bytes: int = 0
    payload_bytes: int = 0
    seconds: float = 0.0
    extra: dict = field(default_factory=dict)

    @property
    def total_bytes(self) -> int:
        return len(MAGIC) + self.header_bytes + self.payload_bytes

    @property
    def bits_per_byte(self) -> float:
        return 8 * self.total_bytes / max(self.n_bytes, 1)


def _groups(n_tokens: int, chunk_len: int, batch: int) -> list[list[int]]:
    """TRC1 layout: consecutive chunks, grouped into batches (shared by encoder and decoder)."""
    lengths = [chunk_len] * (n_tokens // chunk_len)
    if n_tokens % chunk_len:
        lengths.append(n_tokens % chunk_len)
    return [lengths[i : i + batch] for i in range(0, len(lengths), batch)]


@dataclass(frozen=True)
class Piece:
    start: int  # first token of the chunk
    length: int
    ctx: int    # tokens before `start` fed as (uncoded) context


def plan(n_tokens: int, chunk_len: int, batch: int, context: int) -> list[list[Piece]]:
    """TRC2 layout: the text is cut into `batch` contiguous streams of whole chunks. Round j codes
    chunk j of every stream, so the batch dimension runs over streams and, inside a stream, each
    chunk sees the `context` tokens before it - which the decoder has already decoded in earlier
    rounds. Only the first chunk of each stream starts cold. Every piece in a round has the same
    context length (min(context, j * chunk_len)), so a round is one rectangular prefill."""
    n_chunks = -(-n_tokens // chunk_len)
    per = -(-n_chunks // batch) if n_chunks else 0  # chunks per stream
    rounds = []
    for j in range(per):
        r = []
        for b in range(batch):
            c = b * per + j
            if j < per and c < n_chunks:
                start = c * chunk_len
                r.append(Piece(start, min(chunk_len, n_tokens - start), min(context, j * chunk_len)))
        if r:
            rounds.append(r)
    return rounds


def compress(lm: LM, text: str, coder: str = "ac", chunk_len: int = 512, batch: int = 8,
             context: int = 0, stats: Stats | None = None) -> bytes:
    """`context` > 0 conditions every chunk (except the first of each of the `batch` streams) on
    up to `context` preceding tokens. Longer context costs prefill time, not bits."""
    t0 = time.perf_counter()
    if len(lm.prefix) + context + chunk_len > lm.max_context:
        raise ValueError(f"prefix + context + chunk ({len(lm.prefix) + context + chunk_len}) "
                         f"exceeds model context {lm.max_context}")
    data = text.encode("utf-8")
    ids = tokenize(lm.tok, text)
    if detokenize(lm.tok, ids) != text:
        raise RoundTripError(f"tokenizer of {lm.name} does not round-trip this text losslessly")

    enc = make_encoder(coder)
    for rnd in plan(len(ids), chunk_len, batch, context):
        def cb(t, active, probs, rnd=rnd):
            toks = np.fromiter((ids[rnd[b].start + t] for b in active), dtype=np.int64, count=len(active))
            enc.encode_step(toks, probs)
            return toks

        lm.step_chunks([p.length for p in rnd], cb,
                       contexts=[ids[p.start - p.ctx : p.start] for p in rnd])
    payload = enc.finish()

    mb = lm.name.encode()
    hb = (_varint(len(mb)) + mb + bytes([CODERS.index(coder)]) + _varint(chunk_len) + _varint(batch)
          + _varint(context) + _varint(len(ids)) + _varint(len(data))
          + zlib.crc32(data).to_bytes(4, "little"))
    out = MAGIC + hb + payload
    if stats is not None:
        stats.n_bytes, stats.n_chars, stats.n_tokens = len(data), len(text), len(ids)
        stats.header_bytes = len(hb)
        stats.payload_bytes = len(payload)
        stats.seconds = time.perf_counter() - t0
    return out


def read_header(blob: bytes) -> tuple[dict, bytes]:
    if blob[:4] not in (MAGIC, MAGIC_V1):
        raise ValueError("not a trcompress file")
    n, pos = _read_varint(blob, 4)
    h = {"version": 2 if blob[:4] == MAGIC else 1, "model": blob[pos : pos + n].decode()}
    pos += n
    h["coder"] = CODERS[blob[pos]]
    pos += 1
    keys = ("chunk", "batch", "context", "ntok", "nbytes") if h["version"] == 2 else \
           ("chunk", "batch", "ntok", "nbytes")
    for key in keys:
        h[key], pos = _read_varint(blob, pos)
    h.setdefault("context", 0)
    h["crc"] = int.from_bytes(blob[pos : pos + 4], "little")
    return h, blob[pos + 4 :]


def decompress(lm: LM, blob: bytes) -> str:
    header, payload = read_header(blob)
    if header["model"] != lm.name:
        raise ValueError(f"file was compressed with {header['model']}, not {lm.name}")
    dec = make_decoder(header["coder"], payload)
    if header["version"] == 1:
        ids: list[int] = []
        for lengths in _groups(header["ntok"], header["chunk"], header["batch"]):
            out = [[] for _ in lengths]

            def cb(t, active, probs, out=out):
                toks = dec.decode_step(probs)
                for b, tok in zip(active, toks):
                    out[b].append(int(tok))
                return toks

            lm.step_chunks(lengths, cb)
            for c in out:
                ids.extend(c)
    else:
        buf = np.zeros(header["ntok"], dtype=np.int64)
        for rnd in plan(header["ntok"], header["chunk"], header["batch"], header["context"]):
            def cb(t, active, probs, rnd=rnd):
                toks = dec.decode_step(probs)
                for b, tok in zip(active, toks):
                    buf[rnd[b].start + t] = tok
                return toks

            # contexts come from earlier rounds of the same stream, so they are already decoded
            lm.step_chunks([p.length for p in rnd], cb,
                           contexts=[buf[p.start - p.ctx : p.start].tolist() for p in rnd])
        ids = buf.tolist()
    text = detokenize(lm.tok, ids)
    data = text.encode("utf-8")
    if len(data) != header["nbytes"] or zlib.crc32(data) != header["crc"]:
        raise ValueError("decompression failed: CRC mismatch (non-deterministic model output?)")
    return text
