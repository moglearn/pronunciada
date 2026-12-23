"""Issue 23: written-out Russian entries in a foreign notation, or with a wrong sound, scored low on correct speech."""
import gzip

import pytest

from pronunciada.text import _eu_common as C
from pronunciada.text import get_g2p
from pronunciada.text import ru


def sounds(word):
    r = get_g2p("ru")(word)
    assert not r.warnings
    return [p.ipa for p in r.phones]


@pytest.mark.parametrize("word, i, want", [
    ("друг", -1, "k"), ("ног", -1, "k"), ("кто", 0, "k"), ("война", 0, "v"), ("лучше", 2, "ʈʂ"),
    ("печь", -1, "ʈʂ"), ("логика", 2, "g"), ("жить", 0, "ʐ"), ("ты", 0, "t"), ("что-то", 0, "ʂ"),
    ("что-нибудь", 0, "ʂ"), ("считает", 0, "ʂʲ"), ("хорошо", -2, "ʂ"), ("бог", -1, "x")])
def test_sound(word, i, want):
    assert sounds(word)[i] == want


def test_no_foreign_symbols_left():
    with gzip.open(C.lex_path("ru.tsv.gz"), "rt", encoding="utf-8") as f:
        for line in f:
            w, _, v = line.rstrip("\n").partition("\t")
            if w[:1] == "#" or v.isdigit():
                continue
            left = {x.rstrip("1") for x in ru.written_out(w, v)} & set(ru.EXC_SYMBOL)
            assert not left, (w, v, left)
