"""Entropy coders that turn per-step next-token distributions into bytes.

Both coders follow the same streaming interface so the codec loop does not care which is used:
  enc = XEncoder(); enc.encode_step(tokens, probs) ...; payload = enc.finish()
  dec = XDecoder(payload); tokens = dec.decode_step(probs) ...

ArithmeticCoder - range coding (constriction) with the LLM's full distribution: approaches the
                  model's cross-entropy.
RankCoder       - LLMZip's rank scheme: emit the rank of the true token in the sorted
                  distribution, then compress the rank stream (zero-run RLE + varint + zlib/xz).
                  Needs only the ORDER of the probabilities, so it is more robust to tiny float
                  differences, but it ignores how confident the model was.
"""

from __future__ import annotations

import lzma
import zlib

import constriction
import numpy as np

_CAT = constriction.stream.model.Categorical(perfect=False)


class ACEncoder:
    def __init__(self):
        self.enc = constriction.stream.queue.RangeEncoder()

    def encode_step(self, tokens: np.ndarray, probs: np.ndarray) -> None:
        self.enc.encode(np.asarray(tokens, dtype=np.int32), _CAT, probs.astype(np.float32, copy=False))

    def finish(self) -> bytes:
        return self.enc.get_compressed().tobytes()


class ACDecoder:
    def __init__(self, payload: bytes):
        words = np.frombuffer(payload, dtype=np.uint32).copy()
        self.dec = constriction.stream.queue.RangeDecoder(words)

    def decode_step(self, probs: np.ndarray) -> np.ndarray:
        return np.asarray(self.dec.decode(_CAT, probs.astype(np.float32, copy=False)), dtype=np.int64)


# ---------------------------------------------------------------- rank coder

def _order(probs: np.ndarray) -> np.ndarray:
    """Token ids sorted by descending probability, ties broken by id (deterministic)."""
    return np.argsort(-probs, axis=-1, kind="stable")


def ranks_of(tokens: np.ndarray, probs: np.ndarray) -> np.ndarray:
    # rank = #tokens strictly more probable + #equally probable tokens with smaller id
    p_true = probs[np.arange(len(tokens)), tokens][:, None]
    greater = (probs > p_true).sum(axis=1)
    ids = np.arange(probs.shape[1])[None, :]
    ties = ((probs == p_true) & (ids < tokens[:, None])).sum(axis=1)
    return (greater + ties).astype(np.int64)


def _varint(n: int, out: bytearray) -> None:
    while n >= 0x80:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    out.append(n)


def _read_varint(buf: memoryview, pos: int) -> tuple[int, int]:
    n = shift = 0
    while True:
        b = buf[pos]
        pos += 1
        n |= (b & 0x7F) << shift
        if b < 0x80:
            return n, pos
        shift += 7


def rle_pack(ranks: list[int]) -> bytes:
    """Zero-run RLE: each record is varint(zeros_before) varint(rank_after_zeros)."""
    out = bytearray()
    zeros = 0
    for r in ranks:
        if r == 0:
            zeros += 1
        else:
            _varint(zeros, out)
            _varint(r, out)
            zeros = 0
    _varint(zeros, out)  # trailing zeros
    return bytes(out)


def rle_unpack(data: bytes) -> list[int]:
    buf = memoryview(data)
    pos, out = 0, []
    while pos < len(buf):
        zeros, pos = _read_varint(buf, pos)
        out.extend([0] * zeros)
        if pos >= len(buf):
            break
        r, pos = _read_varint(buf, pos)
        out.append(r)
    return out


BACKENDS = {
    "zlib": (lambda b: zlib.compress(b, 9), zlib.decompress),
    "xz": (lambda b: lzma.compress(b, preset=9 | lzma.PRESET_EXTREME), lzma.decompress),
}


class RankEncoder:
    def __init__(self, backend: str = "xz"):
        self.backend = backend
        self.ranks: list[int] = []

    def encode_step(self, tokens: np.ndarray, probs: np.ndarray) -> None:
        self.ranks.extend(ranks_of(np.asarray(tokens), probs).tolist())

    def finish(self) -> bytes:
        return BACKENDS[self.backend][0](rle_pack(self.ranks))


class RankDecoder:
    def __init__(self, payload: bytes, backend: str = "xz"):
        self.ranks = rle_unpack(BACKENDS[backend][1](payload))
        self.pos = 0

    def decode_step(self, probs: np.ndarray) -> np.ndarray:
        n = probs.shape[0]
        r = self.ranks[self.pos : self.pos + n]
        self.pos += n
        return np.array([token_at_rank(probs[i], k) for i, k in enumerate(r)], dtype=np.int64)


def token_at_rank(p: np.ndarray, r: int) -> int:
    """Token at position r of `_order(p)` (descending probability, ties by id) without a full
    sort: O(V) selection instead of O(V log V). Exactly matches `_order(p)[r]`."""
    if r == 0:
        return int(np.argmax(p))  # first maximum = smallest id among ties
    v = p[np.argpartition(-p, r)[r]]  # value of the (r+1)-th largest probability
    above = np.flatnonzero(p > v)
    if r < len(above):
        # ranks below r are all strictly more probable than v: order them exactly
        sub = above[np.lexsort((above, -p[above]))]
        return int(sub[r])
    return int(np.flatnonzero(p == v)[r - len(above)])  # ties at v, ordered by id


def make_encoder(coder: str):
    if coder == "ac":
        return ACEncoder()
    if coder.startswith("rank"):
        return RankEncoder(coder.split("-")[1] if "-" in coder else "xz")
    raise ValueError(coder)


def make_decoder(coder: str, payload: bytes):
    if coder == "ac":
        return ACDecoder(payload)
    if coder.startswith("rank"):
        return RankDecoder(payload, coder.split("-")[1] if "-" in coder else "xz")
    raise ValueError(coder)


CODERS = ["ac", "rank-zlib", "rank-xz"]
