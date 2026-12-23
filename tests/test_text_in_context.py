"""Short forms, units and dictionary entries whose reading depends on the words around them."""
import pytest

from pronunciada.text import get_g2p


def said(lang, text):
    r = get_g2p(lang)(text)
    r.validate()
    return {w.text.rstrip("."): "".join(p.ipa for p in r.phones[w.phones[0]:w.phones[1]]) for w in r.words}


@pytest.mark.parametrize("lang, text, word, sounds", [
    ("en", "I said no.", "no", "noʊ"),                       # the word, at the end of a sentence
    ("en", "It is on page no. 5.", "no", "nəmbɜ˞"),          # short for number only before one
    ("en", "World War II ended.", "II", "tu"),
    ("fr", "Il est 8 h 46.", "h", "œʁ"),
    ("fr", "La lettre h est muette.", "h", "aʃ"),
    ("de", "Das war 300 v. Chr.", "v", "foːɐ"),
    ("de", "Das hat nichts mit mir zu tun.", "tun", "tuːn"),
    ("it", "I nemici arrivano.", "nemici", "nemitʃi"),       # c is soft before i: nemico, nemici
    ("it", "Le amiche arrivano.", "amiche", "amike"),
    ("it", "Lui la usa sempre.", "usa", "uza"),
    ("it", "Vive negli USA.", "USA", "uessea"),
    ("it", "Nel XV secolo.", "XV", "kwinditʃezimo"),
    ("es", "El siglo XVIII.", "XVIII", "diesiotʃo"),
    ("pt", "No século XVIII.", "XVIII", "dezojto"),
    ("ru", "Я помогу им.", "им", "im"),
])
def test_reading_in_context(lang, text, word, sounds):
    assert said(lang, text)[word] == sounds


def test_money_is_said_after_the_amount():
    words = said("en", "It costs $5 now.")
    assert "$" not in words and words["5"].endswith("dɑlɜ˞z")


def test_clock_zeros_are_not_said():
    assert "00" not in said("es", "A las 11:00 de la noche.")


def test_a_second_dictionary_reading_of_another_length_is_accepted():
    r = get_g2p("en")("discounted")                          # with or without the second t
    assert any(p.ipa == "t" and any(a == "" for a, _ in p.alts) for p in r.phones)


def test_number_words_that_may_be_left_out():
    r = get_g2p("de")("100 Fuß")                             # hundert or einhundert
    assert all(any(a == "" for a, _ in p.alts) for p in r.phones[:2])
