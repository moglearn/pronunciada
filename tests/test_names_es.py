"""Spanish names and foreign words that the word list does not have or misreads."""
import pytest

from pronunciada.text import es


@pytest.fixture(scope="module")
def said():
    g = es.build()
    return lambda text: "".join(p.ipa for p in g(text).phones)


@pytest.mark.parametrize("text,want", [
    ("York", "jork"), ("Washington", "wasinton"), ("James", "jeims"), ("Michael", "maikel"), ("John", "jon"),
    ("White", "wait"), ("Hollywood", "xoliwud"), ("software", "softwer"), ("Scott", "eskot"), ("Shakira", "ʃakira"),
    ("México", "mexiko"), ("Oaxaca", "waxaka"), ("Xalapa", "xalapa"), ("Texas", "texas"), ("Etxeberria", "etʃebeɾia"),
    ("Puigdemont", "putʃdemont")])
def test_names_and_foreign_words(said, text, want):
    assert said(text) == want


@pytest.mark.parametrize("text,want", [
    ("Jorge", "xorxe"), ("red", "ɾed"), ("come", "kome"), ("miles", "miles"), ("chocolate", "tʃokolate"), ("color", "kolor"),
    ("deshojar", "desoxar"), ("deshechos", "desetʃos"), ("Vicente", "bisente"), ("internet", "internet")])
def test_native_words(said, text, want):
    assert said(text) == want


def test_the_table_is_read_as_written():
    g = es.build()
    for word, raw in g.names.items():
        if word not in g.own:
            assert g._cache(word)[0][0] == tuple(g.rewrite(raw.split("\t")[0].split(" "), word)), word
