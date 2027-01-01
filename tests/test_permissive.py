"""PRONUNCIADA_PERMISSIVE=1: Korean and Mandarin aspiration read the head fitted without share-alike data
(data/sounds/aspirated_head.npz, issue #14). Off by default, and the default entries stay as they were."""
import numpy as np
import pytest

from pronunciada import attr_heads as AH
from pronunciada import contrast_heads as CH


def _asp(lang):
    return next(e for e in CH.entries(lang) if e["contrast"] == "aspiration")


@pytest.mark.parametrize("lang", ["ko", "zh"])
def test_default_reads_attr_heads(monkeypatch, lang):
    monkeypatch.delenv("PRONUNCIADA_PERMISSIVE", raising=False)
    e = _asp(lang)
    assert "file" not in e and "permissive" not in e
    assert CH.heads_for(e) is AH.shipped()


@pytest.mark.parametrize("lang", ["ko", "zh"])
def test_switch_reads_the_separate_head(monkeypatch, lang):
    monkeypatch.delenv("PRONUNCIADA_PERMISSIVE", raising=False)
    base = _asp(lang)
    monkeypatch.setenv("PRONUNCIADA_PERMISSIVE", "1")
    e = _asp(lang)
    assert e["file"] == "aspirated_head.npz" and "permissive" not in e
    assert e["members"] == base["members"] and e["cap"] is True and e["s0"] != base["s0"]
    h = CH.heads_for(e)
    assert list(h.heads) == ["aspirated"] and h.heads["aspirated"]["classes"] == ["yes", "no"]
    # languages without such an entry are not touched
    assert [x.get("file") for x in CH.entries("ru")] == [None]


def test_evidence_differs_only_on_members(monkeypatch):
    rng = np.random.default_rng(0)
    ipa = ["k", "a", "pʰ", "i", "n", "tʃ"]
    V = rng.normal(size=(len(ipa), 1024)).astype(np.float32)
    monkeypatch.delenv("PRONUNCIADA_PERMISSIVE", raising=False)
    a = CH.evidence("ko", ipa, V)["aspiration"]
    monkeypatch.setenv("PRONUNCIADA_PERMISSIVE", "1")
    b = CH.evidence("ko", ipa, V)["aspiration"]
    mem = np.array([True, False, True, False, False, True])
    assert np.isfinite(a[mem]).all() and np.isfinite(b[mem]).all()
    assert np.isnan(a[~mem]).all() and np.isnan(b[~mem]).all()
    assert not np.allclose(a[mem], b[mem])


@pytest.mark.model
def test_korean_scores_with_the_switch(tts, monkeypatch):
    import pronunciada

    monkeypatch.setenv("PRONUNCIADA_PERMISSIVE", "1")
    res = pronunciada.Scorer("ko", threads=2).score(tts("The quick brown fox"), "오늘 아침에 빨래를 다 널고 나서 들어왔다")
    assert "head_cap_z" in res._pronunciada["tab"] and all(np.isfinite(w.prob) for w in res.words)


def test_the_second_network_is_left_out(monkeypatch):
    from pronunciada import judge

    monkeypatch.delenv("PRONUNCIADA_JUDGE", raising=False)
    monkeypatch.delenv("PRONUNCIADA_PERMISSIVE", raising=False)
    assert judge.enabled()
    monkeypatch.setenv("PRONUNCIADA_PERMISSIVE", "1")
    assert not judge.enabled()
