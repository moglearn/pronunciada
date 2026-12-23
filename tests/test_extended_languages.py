"""The languages read by spelling rules: everyday words, numbers and awkward text."""
import unicodedata

import pytest

from pronunciada.text import get_g2p, prepare_text
from pronunciada.text.base import RULES

# word -> sounds, as a learner's dictionary has them (sounds that may be left out are written)
WORDS = {
    "ar": {"كتاب": "kitaːb", "شمس": "ʃams", "قلم": "qɑlam"}, "bg": {"хляб": "xlʲap", "къща": "kɤʃta"},
    "ca": {"casa": "kazə", "llum": "ʎum"}, "cs": {"děkuji": "ɟɛkuji", "muž": "muʃ"}, "da": {"rød": "ʁœð", "syv": "syw"},
    "el": {"σχολείο": "sxolio", "ευχαριστώ": "efxaristo"}, "fi": {"yö": "yø", "kaksi": "kɑksi"},
    "fil": {"ngayon": "ŋajon", "mga": "maŋa"}, "he": {"שלום": "ʃalom", "תודה": "toda"},
    "hi": {"खाना": "kʰaːnaː", "नमस्ते": "nəməst̪eː"}, "hr": {"kuća": "kutɕa", "konj": "kɔɲ"},
    "hu": {"szép": "seːp", "gyerek": "ɟɛrɛk"}, "id": {"nyamuk": "ɲamuk", "cantik": "tʃantik"},
    "ms": {"ayam": "ajam", "kucing": "kutʃiŋ"}, "nb": {"kjøre": "çøːrə", "tog": "toːg"},
    "nl": {"huis": "hœɥs", "goed": "ɣuːt"}, "pl": {"dzień": "dʑɛɲ", "woda": "vɔda"}, "ro": {"ceai": "tʃaj", "casă": "kasə"},
    "sk": {"chlieb": "xljɛp", "kôň": "kwoɲ"}, "sv": {"sju": "ɧʉː", "gammal": "gamal"}, "sw": {"nyumba": "ɲumba", "ng'ombe": "ŋombe"},
    "th": {"น้ำ": "naːm", "โรงเรียน": "roːŋriən"}, "tr": {"çocuk": "tʃodʒuk", "dağ": "daː"},
    "uk": {"хліб": "xɭʲib", "ніч": "nʲiʈʂ"}, "vi": {"người": "ŋɯəj", "năm": "nam"},
}


def said(lang: str, text: str) -> str:
    return "".join(p.ipa for p in get_g2p(lang)(prepare_text(text, lang)).phones)


@pytest.mark.parametrize("lang", sorted(WORDS))
def test_everyday_words(lang):
    letters = str.maketrans("", "", "ʔ")
    assert {w: said(lang, w).translate(letters).removesuffix("u" if lang == "ar" else "-") for w in WORDS[lang]} == WORDS[lang]


@pytest.mark.parametrize("lang", sorted(RULES))
def test_numbers_units_and_split_accents(lang):
    g, word = get_g2p(lang), next(iter(WORDS[lang]))
    for text in ("90 km/h", "30 m2", "12 km²", "-5 °C", "25 %", "1.234,5", "1 000 €", "$5", "2026"):
        ref = g(f"{word} {text}")
        ref.validate()
        assert len(ref.words) > 1 and not ref.warnings, text
    assert len(said(lang, f"{word} RSPCA")) - len(said(lang, word)) > 7           # spelled, letter by letter
    for w in WORDS[lang]:
        assert said(lang, unicodedata.normalize("NFD", w)) == said(lang, w)


def test_every_rule_language_is_tested():
    assert set(WORDS) == set(RULES)
