"""Lossless round-trip tests for the codec.

Fast by default (turkish-gpt2 124M, CPU). Set TRC_TEST_DEVICE=cuda to test on a GPU and
TRC_TEST_MODELS="id1,id2" to test other models, e.g.
  TRC_TEST_MODELS=unsloth/gemma-3-270m,Qwen/Qwen2.5-0.5B pytest -q
"""

import os

import numpy as np
import pytest

from trcompress.codec import RoundTripError, Stats, compress, decompress
from trcompress.coders import CODERS, rle_pack, rle_unpack
from trcompress.model import LM

MODELS = os.environ.get("TRC_TEST_MODELS", "ytu-ce-cosmos/turkish-gpt2").split(",")
DEVICE = os.environ.get("TRC_TEST_DEVICE", "cpu")  # e.g. TRC_TEST_DEVICE=cuda

CASES = {
    "empty": "",
    "one_char": "a",
    "dotless_i": "ı",
    "turkish": "Çalışkanlığından dolayı öğretmenlerinin takdirini kazanmıştı. İĞÜŞÖÇ ığüşöç",
    "mixed": "Bugün meeting var, deadline'ı kaçırmayalım! See you at 15:30 😀",
    "whitespace": "  a\t\tb\r\nc \n\n\n   \t",
    "unicode": "naïve café – “quotes” — 中文 العربية ﬁ  nbsp ​zwsp",
    "digits": "3,14159 26535 89793 23846 TL %18 KDV 1.234.567,89",
}


@pytest.fixture(scope="module", params=MODELS)
def lm(request):
    return LM.load(request.param, device=DEVICE)


@pytest.mark.parametrize("coder", CODERS)
@pytest.mark.parametrize("case", list(CASES))
def test_roundtrip(lm, coder, case):
    text = CASES[case]
    try:
        blob = compress(lm, text, coder=coder, chunk_len=16, batch=3)
    except RoundTripError:
        pytest.skip(f"{lm.name} tokenizer is not lossless on case {case!r}")
    assert decompress(lm, blob) == text


def test_long_text_multiple_batches(lm):
    text = ("Türkiye Cumhuriyeti, Anadolu ve Doğu Trakya'da yer alan bir ülkedir. " * 20).strip()
    st = Stats()
    blob = compress(lm, text, coder="ac", chunk_len=32, batch=2, stats=st)  # many chunks, >1 group
    assert decompress(lm, blob) == text
    assert st.bits_per_byte < 8


@pytest.mark.parametrize("coder", CODERS)
@pytest.mark.parametrize("chunk,batch,context", [(16, 3, 8), (16, 2, 40), (32, 1, 32), (8, 5, 8)])
def test_context_roundtrip(lm, coder, chunk, batch, context):
    text = ("Türkiye Cumhuriyeti, Anadolu ve Doğu Trakya'da yer alan bir ülkedir. Başkenti "
            "Ankara, en kalabalık şehri İstanbul'dur. " * 6).strip()
    assert decompress(lm, compress(lm, text, coder=coder, chunk_len=chunk, batch=batch,
                                   context=context)) == text


def test_context_saves_bits(lm):
    text = ("Türkiye Cumhuriyeti, Anadolu ve Doğu Trakya'da yer alan bir ülkedir. " * 20).strip()
    cold, warm = Stats(), Stats()
    compress(lm, text, chunk_len=16, batch=2, context=0, stats=cold)
    compress(lm, text, chunk_len=16, batch=2, context=32, stats=warm)
    assert warm.payload_bytes < cold.payload_bytes


def test_v1_file_still_decodes(lm):
    """A TRC1 file (no context field, old chunk grouping) must still decompress."""
    import zlib

    from trcompress.codec import MAGIC_V1, _groups, _varint
    from trcompress.coders import make_encoder
    from trcompress.model import split_chunks, tokenize
    text = "Merhaba dünya, bu eski biçimde sıkıştırılmış bir denemedir. " * 4
    ids = tokenize(lm.tok, text)
    chunks, enc, ci = split_chunks(ids, 16), make_encoder("ac"), 0
    for lengths in _groups(len(ids), 16, 3):
        group = chunks[ci : ci + len(lengths)]
        ci += len(lengths)

        def cb(t, active, probs, group=group):
            toks = np.array([group[b][t] for b in active], dtype=np.int64)
            enc.encode_step(toks, probs)
            return toks
        lm.step_chunks(lengths, cb)
    data, mb = text.encode(), lm.name.encode()
    blob = (MAGIC_V1 + _varint(len(mb)) + mb + bytes([CODERS.index("ac")]) + _varint(16) + _varint(3)
            + _varint(len(ids)) + _varint(len(data)) + zlib.crc32(data).to_bytes(4, "little")
            + enc.finish())
    assert decompress(lm, blob) == text


def test_corrupted_file_detected(lm):
    text = "Merhaba dünya, bu bir denemedir."
    blob = bytearray(compress(lm, text, coder="rank-zlib"))
    from trcompress.codec import read_header
    _, payload = read_header(bytes(blob))
    blob[len(blob) - len(payload) - 1] ^= 1  # tamper with the stored CRC32
    with pytest.raises(ValueError):
        decompress(lm, bytes(blob))


def test_rle_pack_roundtrip():
    rng = np.random.default_rng(0)
    for _ in range(50):
        ranks = [int(x) if rng.random() < 0.3 else 0 for x in rng.geometric(0.05, rng.integers(0, 300))]
        assert rle_unpack(rle_pack(ranks)) == ranks
