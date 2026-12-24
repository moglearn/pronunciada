"""Readings that depend on the words around them, and numbers and signs in the added languages."""
import pytest

from pronunciada.text import get_g2p, prepare_text


def said(lang, text):
    if lang in ("zh", "ja"):
        pytest.importorskip({"zh": "jieba", "ja": "pyopenjtalk"}[lang])
    r = get_g2p(lang)(prepare_text(text, lang))
    r.validate()
    return r, {w.text: "".join(p.ipa for p in r.phones[w.phones[0]:w.phones[1]]) for w in r.words}


@pytest.mark.parametrize("lang, text, word, sounds", [
    ("zh", "音乐节", "音乐节", "inɥœtɕjɛ"),
    ("zh", "中国银行", "中国银行", "ʈʂʊŋkwɔinxɑŋ"),
    ("zh", "他变得很快", "变得", "pjɛntɤ"),
    ("zh", "你得去", "得", "teɪ"),
    ("zh", "识字率为90%", "识字率", "ʂɨtsɯly"),
    ("zh", "公元前323年", "323", "sanɑɻsan"),
    ("zh", "2小时", "2", "ljɑŋ"),
    ("zh", "2019年", "2019", "ɑɻliŋitɕjoʊ"),
    ("zh", "9:30开始", "9", "tɕjoʊtjɛn"),
    ("ja", "この種の動物", "種", "ʃu"),
    ("ja", "種をまく", "種", "tane"),
    ("ja", "買って。", "買っ", "ka"),
    ("ja", "静か。", "静か", "ʃizuka"),
    ("ja", "20m進む", "m", "meːtoru"),
    ("ko", "34개", "34개", "sɔrenneke"),
    ("ko", "30명", "30명", "samʃimmjɔŋ"),
    ("ko", "2배", "2배", "tube"),
    ("ko", "5달러", "5달러", "otallɔ"),
    ("ko", "16세기", "16세기", "ʃimnjukseki"),
    ("ko", "꽃잎", "꽃잎", "konnip"),
    ("nl", "in 1998", "1998", "neːɣəntiːnɦɔndərtɑxtɛnneːɣəntəx"),
    ("nl", "om 11:00 uur", "11", "ɛlf"),
    ("cs", "v roce 1965", "1965", "dɛvatɛnaːtsɛtʃɛdɛsaːtpjɛt"),
    ("uk", "3-х", "3-х", "trʲox"),
    ("uk", "5-ти", "5-ти", "pjɑtɨ"),
    ("fi", "syyskuun 16. päivään", "16", "kuːdenteːntoistɑ"),
    ("nb", "den 21. mars", "21", "çʉːəfœʂʈə"),
    ("ca", "la 7a illa", "7a", "sətɛnə"),
    ("tr", "5'inci yıl", "5'inci", "beʃindʒi"),
    ("tr", "Canada", "Canada", "kanada"),
    ("hr", "u 11:00 h", "11:00", "jɛdanaɛst"),
])
def test_reading(lang, text, word, sounds):
    assert said(lang, text)[1][word] == sounds


RULE_READ = "nl sv da nb pl cs sk uk bg hr ro ca el hu fi tr ar he hi vi th id ms sw fil".split()


@pytest.mark.parametrize("lang", RULE_READ)
def test_a_million_in_either_notation(lang):
    a, b = (said(lang, t)[0] for t in ("1,000,000", "1.000.000"))
    assert [p.ipa for p in a.phones] == [p.ipa for p in b.phones] and len(a.phones) < 25


@pytest.mark.parametrize("lang", ["sv", "pl", "hu", "fi", "tr", "cs"])
def test_text_in_capitals_is_not_spelled_out(lang):
    text = {"sv": "var är min bok", "pl": "to jest kot", "hu": "egy van az asztal alatt", "fi": "se on iso talo",
            "tr": "bu ev çok iyi", "cs": "to je pes"}[lang]
    up = text.replace("i", "İ").upper() if lang == "tr" else text.upper()
    assert [p.ipa for p in said(lang, up)[0].phones] == [p.ipa for p in said(lang, text)[0].phones]


def test_a_written_clock_time_keeps_its_place():
    r, _ = said("ja", "朝9:05に800 kmを走る")
    assert [tuple(w.char_span) for w in r.words][:4] == [(0, 1), (1, 2), (2, 3), (3, 5)]
    assert "km" in [w.text for w in r.words] and not r.warnings
