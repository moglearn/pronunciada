"""Japanese town names, readings given in brackets, and spellings the analyser takes apart (pronunciada/text/_ja_names.py)."""
import pytest

pytest.importorskip("pyopenjtalk")

from pronunciada.text import ja  # noqa: E402

G = ja.build()


@pytest.mark.parametrize("text, word, said", [
    ("沖縄県金武町", "金武町", "kintʃoː"), ("金武町役場へ行く。", "金武町", "kintʃoː"), ("熊本市南区に住む", "熊本市南区", "kumamotoʃiminamiku"),
    ("愛媛県松前町", "松前町", "masakitʃoː"), ("北海道松前町", "松前町", "matsumaetʃoː"), ("奈良県三郷町", "三郷町", "saŋgoːtʃoː"),
    ("浴衣（ゆかた）を着る", "浴衣", "jukata"), ("横浜の関内（かんない）で", "関内", "kannai"), ("二言（ふたこと）で", "二言（ふたこと）", "futakoto"),
    ("彼は立ち上った", "立ち上っ", "tatʃiaga"), ("湯気が立ち上った", "立ち上っ", "tatʃinobo"), ("お互に助ける", "お互", "otagai"),
    ("造り物の感じ", "物", "mono"), ("雨が降りそう", "降り", "furi"), ("電車を降りそう", "降り", "ori"), ("その床板を", "床板", "jukaita"),
    ("紙の有効活用", "紙", "kami"), ("然らばと言って", "然ら", "ʃikara"),
])
def test_towns_brackets_and_old_spellings(text, word, said):
    ref = G(text)
    assert said in ["".join(p.ipa for p in ref.phones if p.word == i) for i, w in enumerate(ref.words) if w.text.startswith(word)]


def test_a_remark_in_brackets_is_still_read():
    assert [w.text for w in G("田中（など）が来た。").words][:2] == ["田中", "など"]


def test_every_word_keeps_its_place_in_the_text():
    text = "私は浴衣（ゆかた）を着て、熊本市南区で立ち上った。"
    for w in ja.build()(text).words:
        assert w.text in text
