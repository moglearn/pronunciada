"""Italian names and foreign words that the word list does not have or misreads."""
import pytest

from pronunciada.text import it


@pytest.fixture(scope="module")
def said():
    g = it.build()
    return lambda text: "".join(p.ipa for p in g(text).phones)


@pytest.mark.parametrize("text,want", [
    ("Charles", "tʃarls"), ("football", "futbol"), ("James", "dʒejms"), ("school", "skul"), ("Angeles", "andʒeles"),
    ("Jacques", "ʒak"), ("show", "ʃow"), ("cover", "kover"), ("league", "lig"), ("Mozilla", "modzilla"),
    ("Shanghai", "ʃangaj"), ("Batman", "bɛtmɛn"), ("Washington", "woʃington")])
def test_names_and_foreign_words(said, text, want):
    assert said(text) == want


@pytest.mark.parametrize("text,want", [
    ("riuscì", "riuʃi"), ("cercavano", "tʃerkavano"), ("trovano", "trovano"), ("trattandosi", "trattandosi"), ("c'è", "tʃɛ"),
    ("così", "kosi"), ("piú", "pju"), ("abbandono", "abbandono"), ("signor", "siɲor"), ("zio", "dzio"),
    ("prezioso", "pretsjoso"), ("delimitazione", "delimitatsjone")])
def test_native_words(said, text, want):
    assert said(text) == want


def test_the_table_is_read_as_written():
    g = it.build()
    for word, raw in g.names.items():
        if word not in g.own:
            assert g._cache(word)[0][0] == tuple(g.rewrite(raw.split("\t")[0].split(" "), word)), word
