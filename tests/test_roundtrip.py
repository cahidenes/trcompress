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
