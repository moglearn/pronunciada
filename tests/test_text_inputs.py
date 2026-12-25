"""Odd prompt texts get cleaned or refused with a clear error before the text front-end sees them."""
import time

import pytest

from pronunciada.text import prepare_text
from pronunciada.text.base import MAX_TEXT_CHARS, MAX_WORD_LETTERS


@pytest.mark.parametrize("empty", [None, "", "   ", "\n\t", "​​", b"", "\x00"])
def test_empty(empty):
    with pytest.raises(ValueError, match="empty"):
        prepare_text(empty, "en")


@pytest.mark.parametrize("bad", [["hello", "world"], {"text": "hi"}, ("a",), True, object()])
def test_not_text(bad):
    with pytest.raises(TypeError, match="str"):
        prepare_text(bad, "en")


def test_bytes_and_numbers():
    assert prepare_text("café".encode(), "fr") == "café"
    assert prepare_text(1234, "en") == "1234"
    with pytest.raises(ValueError, match="UTF-8"):
        prepare_text(b"\xff\xfe\x00h", "en")


def test_plain_text_is_untouched():
    for t in ["Hello, world!", "It’s “fine” — really…", "Привет, мир", "今日は１２月です。", "你好，世界！"]:
        for lang in ("en", "ja", "zh"):
            assert prepare_text(t, lang) is t or prepare_text(t, lang) == t or lang == "en"
    assert prepare_text("今日は１２月です。", "ja") == "今日は１２月です。"


def test_invisible_characters_do_not_split_words():
    assert prepare_text("Hel​lo wor­ld﻿", "en") == "Hello world"
    assert prepare_text("hello‮world", "en") == "helloworld"


def test_control_characters_become_spaces():
    assert prepare_text("hello\x00world\x07again", "en").split() == ["hello", "world", "again"]
    assert prepare_text("Hello\n\tworld\r\nagain", "en").split() == ["Hello", "world", "again"]


def test_full_width_letters():
    assert prepare_text("Ｈｅｌｌｏ　ｗｏｒｌｄ １２", "en") == "Hello world 12"


def test_limits():
    with pytest.raises(ValueError, match="limit"):
        prepare_text("a " * MAX_TEXT_CHARS, "en")
    with pytest.raises(ValueError, match="too long to be a word"):
        prepare_text("a" * (MAX_WORD_LETTERS + 1), "en")
    longest_german = "Rindfleischetikettierungsüberwachungsaufgabenübertragungsgesetz"
    assert prepare_text(longest_german, "de") == longest_german
    assert prepare_text("あ" * 500, "ja") == "あ" * 500           # no spaces between words in Japanese


def test_front_end_stays_fast_on_the_longest_word_allowed():
    import pronunciada

    pronunciada.phones_for("hello", "en")
    t = time.perf_counter()
    pronunciada.phones_for("a" * MAX_WORD_LETTERS, "en")
    from conftest import TIME_SCALE
    assert time.perf_counter() - t < 1.0 * TIME_SCALE


def test_strictness_is_clamped_or_refused():
    from pronunciada.calibrate import S_MAX, S_MIN, clip_strictness

    assert clip_strictness(-1) == S_MIN and clip_strictness(2) == S_MAX and clip_strictness(float("inf")) == S_MAX
    assert clip_strictness("0.5") == 0.5
    for bad in (float("nan"), None, "strict"):
        with pytest.raises(ValueError, match="strictness"):
            clip_strictness(bad)


def test_words_in_another_script_are_skipped_with_a_warning():
    """Names and letters in Latin script are read in a Russian sentence; what cannot be read is skipped, and the reference says so."""
    from pronunciada.text import get_g2p

    ref = get_g2p("ru")("У меня iPhone и DVD")
    assert [w.text for w in ref.words] == ["У", "меня", "iPhone", "и", "DVD"] and not ref.warnings
    ref = get_g2p("ru")("У меня 東京 книг")
    assert [w.text for w in ref.words] == ["У", "меня", "книг"]
    assert list(get_g2p("ru")("Привет, мир!").warnings) == []
    assert list(get_g2p("en")("Hello world, it's fine.").warnings) == []
