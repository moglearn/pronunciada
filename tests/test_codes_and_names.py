"""Codes, signs, units, Roman numerals and foreign names inside a sentence, in the ten main languages."""
import pytest

pytest.importorskip("jieba")
pytest.importorskip("pyopenjtalk")

from pronunciada.text import get_g2p                                                         # noqa: E402
from pronunciada.text.base import prepare_text                                               # noqa: E402


def said(text, lang):
    r = get_g2p(lang)(prepare_text(text, lang))
    r.validate()
    return ["".join(p.ipa for p in r.phones[w.phones[0]:w.phones[1]]) for w in r.words], r


@pytest.mark.parametrize("text, lang, want", [
    ("A4 paper", "en", "eɪ fɔɹ peɪpɜ˞"), ("a cat", "en", "ɪ kæt"), ("am 3. Mai", "de", "am dʀɪtən mai"),
    ("le XVIIe siècle", "fr", "lə disɛtjɛm sjɛkl"), ("el siglo XIX", "es", "el siglo diesinwebe"), ("200 personas", "es", "dossientas personas"),
    ("il XIX secolo", "it", "il ditʃannovezimo sɛkolo"), ("2 horas", "pt", "duas ɔɾas"), ("3 km", "ru", "tri kiɭamʲɛtra"),
    ("XX век", "ru", "dvatsatɨj vʲɛk"), ("iPhone", "ru", "ajfon"), ("iPhone", "ko", "aipʰon")])
def test_reading(text, lang, want):
    assert " ".join(said(text, lang)[0]) == want


@pytest.mark.parametrize("lang", ["en", "es", "fr", "de", "it", "pt", "ru", "zh", "ja", "ko"])
@pytest.mark.parametrize("text", ["H5N1", "F-16", "A4", "MP3", "USB", "1/2", "-5 °C", "10:30", "$100", "5 m²", "www.google.com", "iPhone", "10+5=15",
                                  "1.000.000", "№ 5", "24/7", "25%", "3-5", "COVID-19"])
def test_every_word_has_sounds_and_a_label(text, lang):
    words, r = said(text, lang)
    assert all(words) and all(w.text.strip() and 0 <= w.char_span[0] < w.char_span[1] for w in r.words)
