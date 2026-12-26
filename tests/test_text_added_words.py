"""Words of the added languages that native speakers failed because the reader misread them."""
import pytest

from pronunciada.text import get_g2p, prepare_text


def said(lang, text):
    if lang == "th":
        pytest.importorskip("pythainlp")
    r = get_g2p(lang)(prepare_text(text, lang))
    r.validate()
    return ["".join(p.ipa for p in r.phones[w.phones[0]:w.phones[1]]) for w in r.words]


@pytest.mark.parametrize("lang, typed, meant", [
    ("uk", "вiн i я", "він і я"),                       # Latin i
    ("uk", "I менi якi", "І мені які"),
    ("bg", "мoже", "може"),                             # Latin o
    ("bg", "cтрана", "страна"),
    ("da", "gaar paa", "går på"),
    ("vi", "đc", "được"),
])
def test_read_as_the_word_meant(lang, typed, meant):
    assert said(lang, typed) == said(lang, meant)


def test_latin_words_stay_latin():
    assert said("uk", "група A") != said("uk", "група а")
    assert said("uk", "Pfizer") == ["pfizɛr"]
    assert said("bg", "Windows")
    assert said("da", "Baal") != said("da", "bål")


@pytest.mark.parametrize("lang, text, sounds", [
    ("el", "σ' αγαπώ", ["s", "agapo"]),
    ("el", "τ' άλλα", ["t", "ala"]),
    ("tr", "Türk'e", ["tyɾke"]),
    ("nl", "graanschuren", ["ɣraːnsxyːrən"]),
    ("nl", "getypt", ["ɣətiːpt"]),
    ("pl", "I w niedzielę", ["i", "v", "ɲɛdʑɛlɛ"]),
    ("hu", "shakespeare", ["ʃeːkspiːr"]),
    ("cs", "minecraft", ["majŋkraft"]),
    ("sk", "poobzeraj", ["poobzɛraj"]),
    ("sw", "chad", ["tʃad"]),
    ("ca", "Jesus", ["ʒəzus"]),
])
def test_sounds(lang, text, sounds):
    assert said(lang, text) == sounds


def test_a_letter_alone_keeps_its_name():
    assert said("el", "δ' τάξη")[0] == "ðelta"


def test_turkish_names_have_both_ways():
    from pronunciada.text.tr import build
    ways = build().say("ahmet'e")
    assert any("d" in w for w in ways) and any("t" in w for w in ways)
    assert not any("d" in w for w in build().say("türk'e"))
