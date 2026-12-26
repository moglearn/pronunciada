"""Letters of other languages: a name keeps all its sounds."""
import pytest

from pronunciada.text import es, it, pt, ru, zh


def said(g, text):
    return "".join(p.ipa for p in g(text).phones)


@pytest.fixture(scope="module")
def readers():
    return {"es": es.build(), "pt": pt.build(), "it": it.build(), "ru": ru.build(), "zh": zh.build()}


@pytest.mark.parametrize("lang,text,want", [
    ("es", "Yōko", "joko"), ("es", "Łódź", "lods"), ("es", "Škoda", "eskoda"), ("es", "Sophia", "sofia"),
    ("es", "Christina", "kristina"), ("es", "Schubert", "subert"), ("es", "noche", "notʃe"), ("es", "España", "espaɲa"),
    ("pt", "Novák", "novaki"), ("pt", "España", "espaɲa"), ("pt", "Sophia", "sofia"), ("pt", "Washington", "waʃington"),
    ("pt", "chave", "ʃavi"), ("it", "Yōko", "joko"), ("it", "Novák", "novak"), ("it", "Dvořák", "dvorak"),
])
def test_foreign_names(readers, lang, text, want):
    assert said(readers[lang], text) == want


@pytest.mark.parametrize("text,want", [
    ("сегодняшний", "sivodzniʂnij"), ("находящегося", "naxodzʲaʂʲɛvasʲa"), ("оставшегося", "astafʂɨvasʲa"),
    ("какого-либо", "kakovɑɭiba"), ("кое-что", "kajiʂto"), ("чего-то", "ʈʂivota"), ("как-то", "kɑkta"),
    ("немного", "nimnoga"), ("нестрого", "nʲɛstraga"), ("взаимного", "vzaimnɑva"), ("Диего", "dzijɛga"),
])
def test_russian_hard_and_soft_g(readers, text, want):
    assert said(readers["ru"], text) == want


@pytest.mark.parametrize("text,want", [
    ("缅甸", [3, 4]), ("朝鲜", [2, 3]), ("藏传佛教", [4, 2, 2, 4]), ("西藏", [1, 4]), ("纯朴", [2, 3]), ("丙子", [2, 3]),
    ("应天府", [4, 1, 3]), ("尼泊尔", [2, 2, 3]), ("葛根", [2, 1]), ("仿佛", [3, 2]),
])
def test_chinese_tones(readers, text, want):
    r = readers["zh"](text)
    assert [s.tone for s in r.syllables] == want


@pytest.mark.parametrize("text,want", [
    ("昨年、国へ帰った。", "クニ"), ("この店は安い。", "ミセ"), ("人間の身体の構造", "シンタイ"), ("種の起源", "シュ"),
    ("所謂生活の道具", "イワユル"), ("部屋の灯りをつける。", "アカリ"), ("実をいうと困る。", "ジツ"),
    ("これ以上長い規約を読む人いないよ", "ヒト"), ("大勢が決した。", "タイセー"), ("風邪薬を飲む。", "カゼグスリ"),
])
def test_japanese_words_in_context(text, want):
    from pronunciada.text import ja
    r = ja.build()(text)
    kana = "".join(getattr(m, "text", "") for m in getattr(r, "syllables", []))
    assert want in kana or want in str(r), kana


@pytest.mark.parametrize("text,tone", [
    ("年代为清代。", 2), ("毛四叶葎为茜草科拉拉藤属下的一个变种。", 2), ("我为你骄傲。", 4), ("博物馆为市民提供服务。", 4),
])
def test_chinese_wei(text, tone):
    from pronunciada.text import zh
    r = zh.build()(text)
    assert [s.tone for s in r.syllables if s.text == "为"][0] == tone


@pytest.mark.parametrize("text,word,tones", [
    ("则继续率起义军同清军战斗。", "率", [4]), ("失业率为百分之五。", "失业率", None), ("甘肃醉鱼草为玄参科的植物。", "玄参科", [2, 1, 1]),
    ("重整藩中财政。", "重整", None),
])
def test_chinese_words_in_context(text, word, tones):
    from pronunciada.text import zh
    r = zh.build()(text)
    i = [w.text for w in r.words].index(word)
    said = "".join(p.ipa for p in r.phones if p.word == i)
    assert said.startswith({"率": "ʂw", "失业率": "ʂ", "玄参科": "ɕɥœnʂ", "重整": "ʈʂʰ"}[word])
    if tones:
        assert [s.tone for s in r.syllables if s.word == i] == tones
