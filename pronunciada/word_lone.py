"""The word model for a one-word prompt (data/calib/word_lone.json).

The shipped word model was trained on words inside sentences. A word recorded on its own gives it
inputs it never saw (no neighbouring words, less context for the speech model) and it turns harsh: of
learner words that five experts rated 10 / 10 it scored 3.7 % below 0.5 inside the sentence and 12.7 %
alone. For a prompt of one word the word's lenient and strict log-odds come from this model instead: two
logistic regressions on the shipped word model's own inputs and outputs, fitted on real recordings
(speechocean762 train words cut out of their sentences, with their expert ratings, and Common Voice
single-word clips of native speakers in seven languages against their own and against another word):
bench/shortword/lone_fit.py, results/shortword_lone.md. Prompts of two or more words are untouched.

Switch: PRONUNCIADA_WORD_LONE=0 (the sentence-trained word model for every prompt).
"""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

import numpy as np

LANGS = ("en", "de", "es", "fr", "pt", "ru", "ja")      # the languages it was checked on (real single words)


@lru_cache(maxsize=None)
def _load() -> dict | None:
    p = Path(__file__).parent / "data" / "calib" / "word_lone.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text())
    for k in ("mu", "sd"):
        d[k] = np.asarray(d[k], np.float64)
    for k in ("len", "str"):
        d[k]["w"] = np.asarray(d[k]["w"], np.float64)
    return d


def params(lang: str) -> dict | None:
    if os.environ.get("PRONUNCIADA_WORD_LONE", "1").strip().lower() in ("0", "off", "false", "no"):
        return None
    d = _load()
    return d if d is not None and lang in d.get("langs", LANGS) else None


def features(P: dict, W: dict, zl: float, zs: float, reg: float) -> np.ndarray:
    """The model's inputs for the one word of the prompt, in P["features"] order. W: the word table
    (features.word_table) of a one-word reference; zl / zs: the shipped word model's lenient / strict
    log-odds; reg: its 0-10 word accuracy."""
    g = lambda k: float(np.asarray(W[k], np.float64)[0]) if k in W else float("nan")  # noqa: E731
    n = max(g("n_phones"), 1.0)
    v = {"zl": float(zl), "zs": float(min(zs, zl)), "reg": float(reg), "log_n_phones": float(np.log(n)),
         "frames_per_phone": g("word_frames") / n}
    out = []
    for k in P["features"]:
        x = v[k] if k in v else g(k)
        if k.endswith("_min2") and not np.isfinite(x):     # a one-sound word has no second-lowest sound
            x = g(k[:-1])
        out.append(x)
    return np.asarray(out, np.float64)


def logits(P: dict, x: np.ndarray) -> tuple[float, float]:
    """(lenient, strict) log-odds; strict is capped at lenient. A missing input counts as average."""
    z = (x - P["mu"]) / P["sd"]
    z = np.clip(np.where(np.isfinite(z), z, 0.0), -P["clip"], P["clip"])
    zl = float(z @ P["len"]["w"] + P["len"]["b"])
    return zl, min(float(z @ P["str"]["w"] + P["str"]["b"]), zl)
