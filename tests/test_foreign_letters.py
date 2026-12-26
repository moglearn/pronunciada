"""Letters of other languages: a name keeps all its sounds."""
import pytest

from pronunciada.text import es, it, pt, ru, zh


def said(g, text):
    return "".join(p.ipa for p in g(text).phones)


@pytest.fixture(scope="module")
def readers():
    return {"es": es.build(), "pt": pt.build(), "it": it.build(), "ru": ru.build(), "zh": zh.build()}


@pytest.mark.parametrize("lang,text,want", [
    ("es", "Yōko", "joko"), ("es", "Łódź", "lods"), ("es", "Škoda", "skoda"), ("es", "Sophia", "sofia"),
    ("es", "Christina", "kristina"), ("es", "Schubert", "subert"), ("es", "noche", "notʃe"), ("es", "España", "espaɲa"),
    ("pt", "Novák", "novak"), ("pt", "España", "espaɲa"), ("pt", "Sophia", "sofia"), ("pt", "Washington", "waʃington"),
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
    ("大勢が決した。", "タイセー"), ("風邪薬を飲む。", "カゼグスリ"),
])
def test_japanese_words_in_context(text, want):
    from pronunciada.text import ja
    r = ja.build()(text)
    kana = "".join(getattr(m, "text", "") for m in getattr(r, "syllables", []))
    assert want in kana or want in str(r), kana
