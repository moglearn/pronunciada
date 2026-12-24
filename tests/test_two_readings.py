"""A word with two dictionary readings that differ in stress (a REcord, to reCORD) demands neither stress."""
import pytest

from pronunciada.text import get_g2p


def stresses(lang, text, k=0):
    r = get_g2p(lang)(text)
    return [s.stress for s in r.syllables[slice(*r.words[k].syllables)]]


@pytest.mark.parametrize("lang, word", [("en", "record"), ("en", "present"), ("en", "permit"), ("de", "dazu"),
                                        ("ru", "большая"), ("ru", "стены"), ("ru", "слова"), ("ru", "одновременно"),
                                        ("ru", "творог")])
def test_free(lang, word):
    assert set(stresses(lang, word)) == {None}


@pytest.mark.parametrize("lang, word, want", [
    ("en", "table", 0), ("en", "is", 0), ("de", "guten", 0), ("ru", "после", 0), ("ru", "звонит", 1),
    ("ru", "расскажите", 2), ("ru", "нападать", 2), ("ru", "мучение", 1), ("ru", "полкило", 2), ("ru", "слышать", 0),
    ("ru", "спешить", 1), ("ru", "общежитие", 2), ("ru", "оптовый", 1), ("ru", "выигрыш", 0), ("ru", "стена", 1),
    ("ru", "змея", 1), ("ru", "село", 1), ("ru", "подешеветь", 3), ("ru", "совершеннолетие", 3),
    ("ru", "звонить", 1), ("ru", "жара", 1), ("ru", "прибытие", 1), ("ru", "трудолюбие", 2), ("ru", "по-моему", 1),
    ("ru", "по-своему", 1), ("ru", "подразделение", 3), ("ru", "стихотворение", 3), ("ru", "расставание", 2),
    ("ru", "происшествие", 2), ("ru", "предчувствие", 1), ("ru", "облегчит", 2), ("ru", "витя", 0)])
def test_fixed(lang, word, want):
    s = stresses(lang, word)
    assert (s.index(1) if 1 in s else 0) == want


def test_an_accent_mark_decides():
    assert stresses("ru", "творо\u0301г") == [0, 1]
