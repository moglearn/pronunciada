"""Text with letters stored in pieces (macOS file names, some editors) must read the same as whole letters."""
import unicodedata

import pytest

from pronunciada.text import get_g2p, prepare_text


@pytest.mark.parametrize("lang, text", [("ja", "ほとんどのテレビ番組は、大衆が喜ぶ"), ("ko", "안녕하세요 반갑습니다"), ("fr", "très gêné à Noël")])
def test_decomposed_text_reads_the_same(lang, text):
    a, b = (get_g2p(lang)(prepare_text(unicodedata.normalize(f, text), lang)) for f in ("NFC", "NFD"))
    assert [p.ipa for p in a.phones] == [p.ipa for p in b.phones] and len(a.words) == len(b.words)
