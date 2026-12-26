"""French names, foreign words and other words that are not in the word list."""
import pytest

from pronunciada.text import fr


@pytest.fixture(scope="module")
def said():
    g = fr.build()
    return lambda text: "".join(p.ipa for p in g(text).phones)


@pytest.mark.parametrize("text,want", [
    ("Laurent", "loʁɑ̃"), ("Vincent", "vɛ̃sɑ̃"), ("hâtif", "atif"), ("Perpignan", "pɛʁpiɲɑ̃"), ("Bruno", "bʁyno"),
    ("Yves", "iv"), ("Marcel", "maʁsɛl"), ("Inès", "inɛs"), ("Nîmes", "nim"), ("Auxerre", "osɛʁ"), ("Hans", "ɑ̃s"),
    ("Jean-Jacques", "ʒɑ̃ʒak"), ("Saint-Étienne", "sɛ̃tetjɛn"), ("Seine", "sɛn"), ("publique", "pyblik"),
    ("extérieure", "ɛksteʁjœʁ"), ("reçoit", "ʁəswa"), ("trop", "tʁo"), ("Montpellier", "mɔ̃pəlje"),
    ("Aisne", "ɛn"), ("Deschamps", "deʃɑ̃"),
])
def test_names_and_rare_words(said, text, want):
    assert said(text) == want


@pytest.mark.parametrize("text,want", [
    ("school", "skul"), ("William", "wiljam"), ("Hollywood", "ɔliwud"), ("Washington", "waʃiŋtɔn"),
    ("Besson", "bɛsɔ̃"), ("Breton", "bʁətɔ̃")])
def test_english_words_and_french_names(said, text, want):
    assert said(text) == want


@pytest.mark.parametrize("text,want", [("les hameaux", "leamo"), ("les huîtres", "lezɥitʁ"), ("les hommes", "lezɔm")])
def test_liaison_before_h(said, text, want):
    assert said(text) == want


@pytest.mark.parametrize("text,want", [("disait-il", "dizɛtil"), ("allez-y", "alezi"), ("a-t-elle", "atɛl")])
def test_inversion(said, text, want):
    assert said(text) == want


def test_the_table_is_read_as_written():
    g = fr.build()
    for word, raw in g.names.items():
        assert g._cache(word)[0] == tuple(tuple(p.split(" ")) for p in raw.split("\t")), word
