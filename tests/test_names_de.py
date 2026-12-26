"""German names and foreign words: the table, English words, compounds, spelling rules."""
import pytest

from pronunciada.text import _eu_common as C
from pronunciada.text.de import build

G = build()


def said(word):
    return "".join(p.ipa for p in G(word).phones)


@pytest.mark.parametrize("word, sounds", [
    ("George", "dʒɔʀtʃ"), ("James", "dʒeːms"), ("Mary", "mɛːʀiː"), ("Navy", "neːviː"), ("Joe", "dʒoː"),      # English
    ("Jacques", "ʒak"), ("Pierre", "pjɛːɐ"), ("Francesco", "fʀantʃɛskoː"), ("Miguel", "miːgɛl"),             # the table
    ("Vorburg", "foːɐbʊʀk"), ("absenken", "apzɛŋkən"), ("zweigeschossiger", "tsvaigəʃɔsɪgəʀ"),               # compounds
    ("Fernsehproduktionen", "fɛʀnzeːpʀoːdʊktsjoːnən"), ("umgebaut", "ʊmgəbaut"),
    ("Rasmussen", "ʀasmʊsən"), ("Markow", "maʀkɔf"), ("Teltow", "tɛltoː"), ("gestrichelt", "gəʃtʀɪçəlt"),    # rules
    ("Jahr", "jɑːʀ"), ("Flucht", "flʊxt"), ("MHD", "ɛmhɑːdeː"),
])
def test_reading(word, sounds):
    assert said(word) == sounds


@pytest.mark.parametrize("word, sounds", [("du", "duː"), ("los", "loːs"), ("las", "lɑːs"), ("mein", "main"), ("Kasten", "kastən")])
def test_german_words_stay(word, sounds):
    assert said(word) == sounds


def test_written_en_may_end_in_n():
    ph = G("daneben").phones[-1]
    assert ph.ipa == "m" and "n" in dict(ph.alts)


def test_table_is_valid():
    assert len(G.names) > 600
    for word, readings in G.names.items():
        for p in C.split_prons(readings):
            sounds = G.rewrite(p, word)
            assert sounds and all(C.is_valid(C.parse_phone(x)[0]) for x in sounds), word
