"""English words the list does not have: British spellings, derived words, compounds, and the table of names."""
import pytest

from pronunciada.text import _eu_common as C
from pronunciada.text._loan import english
from pronunciada.text.en import build

G = build()


def said(word):
    return "".join(p.ipa for p in G(word).phones)


@pytest.mark.parametrize("word, sounds", [
    ("organised", "ɔɹgənaɪzd"), ("analysed", "ænəlaɪzd"), ("colourful", "kəlɜ˞fəl̴"), ("centres", "sɛntɜ˞z"),     # British spelling
    ("grammars", "gɹæmɜ˞z"), ("purplish", "pɜ˞plɪʃ"), ("re-elected", "ɹiɪlɛktəd"),                              # derived words
    ("carriageway", "kæɹɪdʒweɪ"), ("Motorsport", "moʊtɜ˞spɔɹt"), ("frontman", "fɹəntmən"),                       # compounds
    ("Pembrokeshire", "pɛmbɹoʊkʃɜ˞"), ("plc", "piɛl̴si"),
    ("Mughal", "mugəl̴"), ("Kowloon", "kaʊlun"), ("Guelph", "gwɛl̴f"), ("Hertfordshire", "hɑɹtfɜ˞dʃɜ˞"),         # the table
    ("catchphrase", "kætʃfɹeɪz"), ("directed", "daɪɹɛktɪd"),
])
def test_reading(word, sounds):
    assert said(word) == sounds


@pytest.mark.parametrize("word, sounds", [("career", "kɜ˞ɪɹ"), ("history", "hɪstɜ˞i"), ("spelt", "spɛl̴t"), ("promise", "pɹɑməs"), ("four", "fɔɹ")])
def test_other_words_stay(word, sounds):
    assert said(word) == sounds


def test_two_readings():
    ph = G("current").phones
    assert [p.ipa for p in ph] == ["k", "ɜ˞", "ə", "n", "t"] and len(ph[1].alts) > 1


def test_other_languages_borrow_only_english_names():
    assert english("cheltenham") and english("birmingham")
    assert english("thessaloniki") is None and english("nicht") is None


def test_table_is_valid():
    assert len(G.names) > 600
    for word, readings in G.names.items():
        for p in C.split_prons(readings):
            sounds = [C.parse_phone(x) for x in G.rewrite(p, word)]
            assert all(C.is_valid(s) for s, _ in sounds), word
            assert sum(st == 1 for _, st in sounds) == 1, word
