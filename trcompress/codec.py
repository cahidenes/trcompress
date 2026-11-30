"""LLM-based lossless text codec.

File layout (.trc), all integers are LEB128 varints:
  b"TRC1" | len(model) model(UTF-8) | coder id (1 byte) | chunk_len | batch | n_tokens | n_bytes
  | CRC32 of the text (4 bytes LE) | payload (coder output)

Text is tokenized once, split into fixed-length chunks, and chunks are coded in batches of
`batch` chunks that are stepped through the model in lock-step. Every chunk starts from the
model's start token (no context carried across chunks), which is what makes batching possible.
The decoder rebuilds the exact same batches, so it sees bit-identical probabilities.
"""

from __future__ import annotations

import time
import zlib
from dataclasses import dataclass, field

import numpy as np
import torch

from .coders import CODERS, make_decoder, make_encoder
from .model import LM, detokenize, split_chunks, tokenize

MAGIC = b"TRC1"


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
    """Chunk lengths, grouped into batches (shared by encoder and decoder)."""
    lengths = [chunk_len] * (n_tokens // chunk_len)
    if n_tokens % chunk_len:
        lengths.append(n_tokens % chunk_len)
    return [lengths[i : i + batch] for i in range(0, len(lengths), batch)]


def compress(lm: LM, text: str, coder: str = "ac", chunk_len: int = 512, batch: int = 8,
             stats: Stats | None = None) -> bytes:
    t0 = time.perf_counter()
    if chunk_len >= lm.max_context:
        raise ValueError(f"chunk_len {chunk_len} exceeds model context {lm.max_context}")
    data = text.encode("utf-8")
    ids = tokenize(lm.tok, text)
    if detokenize(lm.tok, ids) != text:
        raise RoundTripError(f"tokenizer of {lm.name} does not round-trip this text losslessly")

    chunks = split_chunks(ids, chunk_len)
    enc = make_encoder(coder)
    ci = 0
    for lengths in _groups(len(ids), chunk_len, batch):
        group = chunks[ci : ci + len(lengths)]
        ci += len(lengths)

        def cb(t, active, probs, group=group):
            toks = np.fromiter((group[b][t] for b in active), dtype=np.int64, count=len(active))
            enc.encode_step(toks, probs)
            return toks

        lm.step_chunks(lengths, cb)
    payload = enc.finish()

    mb = lm.name.encode()
    hb = (_varint(len(mb)) + mb + bytes([CODERS.index(coder)]) + _varint(chunk_len) + _varint(batch)
          + _varint(len(ids)) + _varint(len(data)) + zlib.crc32(data).to_bytes(4, "little"))
    out = MAGIC + hb + payload
    if stats is not None:
        stats.n_bytes, stats.n_chars, stats.n_tokens = len(data), len(text), len(ids)
        stats.header_bytes = len(hb)
        stats.payload_bytes = len(payload)
        stats.seconds = time.perf_counter() - t0
    return out


def read_header(blob: bytes) -> tuple[dict, bytes]:
    if blob[:4] != MAGIC:
        raise ValueError("not a trcompress file")
    n, pos = _read_varint(blob, 4)
    h = {"model": blob[pos : pos + n].decode()}
    pos += n
    h["coder"] = CODERS[blob[pos]]
    pos += 1
    for key in ("chunk", "batch", "ntok", "nbytes"):
        h[key], pos = _read_varint(blob, pos)
    h["crc"] = int.from_bytes(blob[pos : pos + 4], "little")
    return h, blob[pos + 4 :]


def decompress(lm: LM, blob: bytes) -> str:
    header, payload = read_header(blob)
    if header["model"] != lm.name:
        raise ValueError(f"file was compressed with {header['model']}, not {lm.name}")
    dec = make_decoder(header["coder"], payload)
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
    text = detokenize(lm.tok, ids)
    data = text.encode("utf-8")
    if len(data) != header["nbytes"] or zlib.crc32(data) != header["crc"]:
        raise ValueError("decompression failed: CRC mismatch (non-deterministic model output?)")
    return text
