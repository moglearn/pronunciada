"""Behavior fixed in 1.5.0 after a review of the whole library."""
import json
import threading
import urllib.error
import urllib.request

import numpy as np
import pytest

import pronunciada
from pronunciada import mismatch as M
from pronunciada.audio import AudioError, load_audio
from pronunciada.scorer import _short_phrase


def said(text, lang):
    return ["".join(p["ipa"] for y in w["syllables"] for p in y["phones"]) for w in pronunciada.phones_for(text, lang)["words"]]


def test_one_wrong_word_fails_a_short_phrase():
    assert _short_phrase(0.9, [0.97, 0.95]) == pytest.approx(0.9)
    assert _short_phrase(0.9, [0.97, 0.95, 0.96, 0.01]) < 0.5


def test_mismatch_only_lowers():
    assert M.lower(0.9, 0.0) == pytest.approx(0.9)
    assert M.lower(0.9, 8.0) < 0.05


@pytest.mark.parametrize("text, lang, want", [
    ("5 g", "en", "gɹæmz"), ("1 l", "en", "litɜ˞"), ("100 m", "de", "meːtəʀ"), ("1 g", "es", "gramo"), ("1 l", "it", "litro"),
    ("5 m", "ru", None), ("5 g", "pt", "gɾamas")])
def test_units(text, lang, want):
    if want:
        assert said(text, lang)[-1] == want


def test_russian_gram_or_year():
    assert said("10 г", "ru")[-1] != said("1990 г.", "ru")[-1]


def test_letters_after_a_number_stay_letters():
    assert said("5G", "en")[-1] == "dʒi"
    assert said("5 M", "en")[-1] == "ɛm"


def test_accents_and_joined_letters():
    assert said("café", "en") == said("cafe", "en")
    assert said("ﬁne ﬂow", "en") == said("fine flow", "en")
    assert said("don＇t", "en") == said("don't", "en")


def test_french_and_portuguese_words():
    assert said("fasse blog Kong sherpa", "fr") == ["fas", "blɔg", "kɔ̃g", "ʃəʁpa"]
    assert said("pirâmides", "pt")[0].startswith("piɾam")


def test_korean_units():
    assert said("5 kg", "ko")[-1] == "kʰillokərem"


def test_mandarin_units():
    pytest.importorskip("pypinyin")
    assert said("5 kg", "zh") == said("5 公斤", "zh")
    assert said("2 kg", "zh") == said("两公斤", "zh") or "".join(said("2 kg", "zh")) == "".join(said("两公斤", "zh"))


def test_hints():
    with pytest.raises(ValueError, match="did you mean 'ja'"):
        pronunciada.phones_for("x", "jp")
    with pytest.raises(ValueError, match="did you mean 'zh'"):
        pronunciada.phones_for("x", "cn")
    with pytest.raises(AudioError, match="samples, sample_rate"):
        load_audio((16000, np.zeros(100, np.float32)))


def test_server_methods_and_port():
    from pronunciada.server import make_server, serve

    httpd = make_server(port=0)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        for m in ("OPTIONS", "PATCH"):
            with pytest.raises(urllib.error.HTTPError) as e:
                urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/score", method=m))
            assert e.value.code == 405 and "error" in json.load(e.value)
        with pytest.raises(ValueError, match="another port"):
            serve(port=port)
    finally:
        httpd.shutdown()
        httpd.server_close()
    with pytest.raises(ValueError, match="another port"):
        serve(port=99999)


def test_every_data_file_has_its_license_on_record():
    from pathlib import Path

    data = Path(pronunciada.__file__).parent / "data"
    known = json.loads((data / "LICENSES_SHIPPED.json").read_text(encoding="utf-8"))["files"]
    own = {"LICENSES_SHIPPED.json", "carrier/ATTRIBUTION.txt"}        # lex/ and cjk/: lex/SOURCES-eu.txt, docs/LICENSING.md
    files = [f.relative_to(data).as_posix() for f in data.rglob("*") if f.is_file() and not f.name.startswith(".")]
    assert not [f for f in files if f not in known and f not in own and not f.startswith(("lex/", "cjk/"))]


def test_onnxruntime_reports_are_off():
    import os
    import subprocess
    import sys

    env = {k: v for k, v in os.environ.items() if k != "ORT_DISABLE_TELEMETRY"}
    out = subprocess.run([sys.executable, "-c", "import os, pronunciada; print(os.environ['ORT_DISABLE_TELEMETRY'])"],
                         env=env, capture_output=True, text=True)
    assert out.stdout.strip() == "1", out.stderr


@pytest.mark.parametrize("threads", ["2", -1, 2.5, True])
def test_threads_that_are_not_a_count(threads):
    from pronunciada import Scorer

    with pytest.raises(ValueError, match="threads must be"):
        Scorer("en", threads=threads)


def test_sentence_probability_reads_the_sounds():
    from pronunciada.judge import sentence

    assert sentence(0.95, [0.97] * 10) > 0.95                     # a good reading stays near the top
    assert sentence(0.75, [0.95] * 8 + [0.02] * 5) < 0.5          # five wrong sounds fail it, whatever the heads say
    assert sentence(0.2, [0.95] * 10) < 0.5
    assert sentence(0.7, []) == pytest.approx(0.7)
    assert sentence(0.7, [None, 0.95]) == pytest.approx(sentence(0.7, [0.95]))


def test_japanese_old_spelling():
    pytest.importorskip("pyopenjtalk")
    from pronunciada.text import ja

    g = ja.build()
    say = lambda t: "".join(p.ipa for p in g(t).phones)  # noqa: E731
    for old, new in (("不審に思つた", "不審に思った"), ("持つていつて", "持っていって"), ("きれいになつて", "きれいになって"),
                     ("そう言ふ", "そう言う"), ("いゝ人", "いい人"), ("小供が", "子供が")):
        assert say(old) == say(new), old
    for t in ("立つたびに", "立つため", "一つたべた", "五つたまご", "打つ手がない"):   # today's spelling is left alone
        assert ja._modern(t) == t
