"""Stretches of the text that were not read (pronunciada/unread.py)."""
import json
from pathlib import Path

import numpy as np
import pytest

from pronunciada import unread as U

SAMPLES = Path(__file__).resolve().parents[1] / "site/samples"
RNG = np.random.default_rng(3)


def _text(n_words: int) -> list[list[int]]:
    return [list(RNG.integers(5, 60, RNG.integers(2, 9))) for _ in range(n_words)]


def _heard(words, slips: float = 0.0) -> list[int]:
    """The symbols of the words, some of them heard as another one or not at all."""
    out = []
    for s in (s for w in words for s in w):
        r = RNG.random()
        if r < slips / 2:
            out.append(int(RNG.integers(5, 60)))
        elif r > slips / 2 and r < slips:
            continue
        else:
            out.append(int(s))
    return out


def test_a_whole_reading_is_left_alone():
    words = _text(30)
    assert U.said_words(_heard(words), words) is None
    assert U.said_words([], words) is None
    for _ in range(20):
        words = _text(30)
        said = U.said_words(_heard(words, 0.4), words)      # a hard accent
        assert said is None or sum(said) >= 27


@pytest.mark.parametrize("read", [[(0, 12)], [(20, 32)], [(10, 20)], [(0, 10), (22, 32)], [(5, 12), (18, 27)]])
@pytest.mark.parametrize("slips", [0.0, 0.25])
def test_the_words_that_were_read_are_found(read, slips):
    wrong = 0
    for _ in range(10):
        words = _text(32)
        on = [any(a <= k < b for a, b in read) for k in range(32)]
        said = U.said_words(_heard([w for w, x in zip(words, on) if x], slips), words)
        wrong += sum(a != b for a, b in zip(on, said))
    assert wrong <= (3 if slips == 0 else 16)               # of 320


def test_short_gaps_are_left_to_the_alignment():
    words = [[5, 6, 7, 8]] * 4 + [[10 + k, 20 + k, 30 + k] for k in range(8)]
    assert U.said_words(_heard(words[:2] + words[4:]), words) is None          # two words of the text
    assert U.said_words([5, 6, 7], words[:3]) is None                          # a phrase


def test_numbers_do_not_count_as_words_that_left_no_trace():
    """The speech model often hears nothing in a number that a native speaker reads out fast."""
    words = [[5 + (3 * k + i) % 50 for i in range(6)] for k in range(30)]
    four = sum(words[:10] + words[14:], [])
    assert U.said_words(four, words) == [not 10 <= k < 14 for k in range(30)]
    assert U.said_words(four, words, [k in (10, 12) for k in range(30)]) is None
    six = sum(words[:10] + words[16:], [])
    assert U.said_words(six, words, [k == 12 for k in range(30)]) == [not 10 <= k < 16 for k in range(30)]


def test_of_two_places_that_fit_alike_the_reader_stopped_early():
    ending = [[7, 8], [9, 10]]
    a, b = _text(8) + ending, _text(8) + ending
    assert U.said_words(_heard(a), a + b) == [True] * 10 + [False] * 10


def test_what_was_said_twice_does_not_hide_what_was_not():
    for _ in range(10):
        a, b, c = _text(12), _text(12), _text(12)
        for heard, said in ((a + a + b, "aab"), (b + a + b, "ab"), (a + c, "ac")):
            assert U.said_words(_heard(heard, 0.1), a + b + c) == [x in said for x in "abc" for _ in range(12)]


def test_one_sentence_of_a_long_text():
    parts = [_text(12) for _ in range(14)]
    for k in (0, 6, 13):
        heard = _heard([w for i, p in enumerate(parts) for w in p if i != k], 0.1)
        assert U.said_words(heard, sum(parts, [])) == [i != k for i in range(14) for _ in range(12)]


def test_words_covered_by_other_sounds_were_not_left_out():
    """Noise or a second voice: the model hears something else for as long as the words last."""
    for _ in range(20):
        a, b, c = _text(8), _text(6), _text(8)
        other = [int(x) for x in RNG.integers(60, 90, sum(map(len, b)))]
        assert U.said_words(_heard(a) + other + _heard(c), a + b + c) is None


def test_the_first_copy_of_a_repeated_text_was_read():
    wrong = 0
    for _ in range(40):
        a = _text(16)
        said = U.said_words(_heard(a, 0.15), a + a)
        wrong += said != [True] * 16 + [False] * 16
    assert wrong <= 4


@pytest.fixture(scope="module")
def clean():
    """A scorer, a recording of one sentence, and the sentence."""
    import pronunciada
    from pronunciada.audio import load_audio

    text = json.loads((SAMPLES / "en-clean.json").read_text(encoding="utf-8"))["meta"]["text"]
    return pronunciada.Scorer("en"), load_audio(SAMPLES / "en-clean.mp3"), text


MORE = "Afterwards we walked home along the river and talked about the summer."


@pytest.mark.model
def test_the_words_read_score_as_if_they_had_been_asked_for_alone(clean):
    s, wav, text = clean
    own = s.score(wav, text)
    n = len(own.words)
    for whole, at in ((f"{text} {MORE}", 0), (f"{MORE} {text}", 12), (f"{MORE} {text} {MORE}", 12)):
        r = s.score(wav, whole)
        assert [w.text for w in r.words] == [w.text for w in s.g2p(whole).words]
        read = r.words[at : at + n]
        assert [w.prob for w in read] == [w.prob for w in own.words]
        assert [(p.start, p.end) for w in read for p in w.phones] == [(p.start, p.end) for w in own.words for p in w.phones]
        rest = r.words[:at] + r.words[at + n :]
        assert rest and all(w.omitted and w.prob < 0.01 and w.phones and w.start == w.end for w in rest)
        assert r.prob < 0.5 <= own.prob
        assert r.completeness == pytest.approx(own.completeness * n / len(r.words))
        starts = [w.start for w in r.words]
        assert starts == sorted(starts)


@pytest.mark.model
def test_everything_that_asks_for_a_word_by_its_place_still_does(clean):
    from pronunciada.compat.azure import to_azure

    s, wav, text = clean
    own, r = s.score(wav, text), s.score(wav, f"{MORE} {text}")
    assert r.contrast(13, 0) == own.contrast(1, 0)
    assert r.contrast(2, 0)["prob"] is None
    with pytest.raises(IndexError):
        r.contrast(len(r.words), 0)
    d = s.details(r)
    assert d["omitted"].tolist() == [w.omitted for w in r.words] and d["omitted"][:12].all()
    assert len(d["phone_score"]) == sum(len(w.phones) for w in r.words)
    words = to_azure(r)["NBest"][0]["Words"]
    assert [w["PronunciationAssessment"]["ErrorType"] for w in words[:12]] == ["Omission"] * 12
    for strictness in (0.1, 0.9):
        a, b = s.score(wav, f"{MORE} {text}", strictness=strictness), s.rescore(r, strictness)
        assert a.prob == b.prob and [w.prob for w in a.words] == [w.prob for w in b.words]
    assert set(r.words[0].phones[0].features) == set(r.words[13].phones[0].features)
    json.dumps(r.to_dict())


@pytest.mark.model
def test_the_times_of_the_words_that_were_read(clean):
    s, wav, text = clean
    own = s.timings(wav, text)
    n = len(own.words)
    for whole, at in ((f"{text} {MORE}", 0), (f"{MORE} {text}", 12), (f"{MORE} {MORE} {MORE} {text}", 36)):
        t = s.timings(wav, whole)
        assert t.fits
        assert [(w.start, w.end) for w in t.words[at : at + n]] == [(w.start, w.end) for w in own.words]
        assert not any(w.found for w in t.words[:at] + t.words[at + n :])
    assert not s.timings(wav, f"{MORE} {MORE}").fits


def test_a_number_keeps_its_readings_when_a_part_of_the_text_was_not_read():
    """They are kept beside the fields of the reference, by the place of the word."""
    from pronunciada.text import get_g2p

    ref = get_g2p("en")("Tomorrow it rains. It was 1995 then.")
    skipped = 3
    ref.word_alternatives = {1: ["a"], 5: ["b"], 6: ["c"]}
    now = U.part(ref, [i >= skipped for i in range(len(ref.words))])
    assert now.word_alternatives == {2: ["b"], 3: ["c"]} and ref.word_alternatives == {1: ["a"], 5: ["b"], 6: ["c"]}


def test_the_times_of_other_speech_are_those_of_the_recording():
    """Silence may be added around the recording before it is heard."""
    from pronunciada import findings_delivery as D

    assert D._own({"edge": None}, 100) == D._t(100)
    assert D._own({"edge": (1.5, 3.0)}, 100) == round(D._t(100) - 1.5, 3)
    assert D._own({"edge": (5.0, 3.0)}, 100) == 0.0 and D._own({"edge": (0.0, 1.0)}, 100) == 1.0


@pytest.mark.model
def test_score_and_timings_agree_on_what_was_said(clean):
    scorer, wav, text = clean
    first = scorer.score(wav, text)
    stop = int((first.words[len(first.words) // 2].end + 0.03) * 16000)
    for clip in (wav, wav[:stop]):
        scored, timed = scorer.score(clip, text), scorer.timings(clip, text)
        assert [w.omitted for w in scored.words] == [not w.found for w in timed.words]


@pytest.mark.model
def test_a_text_far_too_long_has_no_contrasts(clean):
    scorer, wav, text = clean
    result = scorer.score(wav[:16000], " ".join([text] * 8))
    assert result.contrast(3, 0)["prob"] is None
