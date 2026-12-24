"""Is this recording a reading of this text at all? Used in every language outside the ten core ones.

Those languages share one set of calibrators fitted on other languages, and on their own these gave another
sentence a passing probability in about one recording in ten (results/extended_languages.md). So the sounds the speech model
heard are compared with the sounds of the text by edit distance, against the best-fitting stretch of the
recording, so that saying more than the text costs nothing. The distance per sound of the text is the
mismatch: about 0.35 for native speakers, 0.75 for another sentence. Above a limit that native speakers
rarely reach, the log-odds of the sentence and of its words go down in proportion. Learners with a strong
accent get higher values than natives (up to about 0.65 for English learners whom raters accept), so the
penalty starts late and is gradual."""
from __future__ import annotations

import math

import numpy as np

SENTENCE, WORDS = 0.60, 0.66      # mismatch above which the sentence and the words lose log-odds
SHORT = 0.6                       # the limits are higher by this / the number of sounds
SLOPE = 40.0                      # log-odds lost per unit of mismatch above the limit
WARN = 0.05                       # this far above the sentence's limit, the result carries a warning
WARNING = "the recording does not seem to be a reading of this text"


def mismatch(lp: np.ndarray, phones) -> tuple[float, int]:
    """(edits per symbol of the text, symbols of the text). phones: the reference's sounds in IPA."""
    from .acoustic import NON_SPEECH
    from .text.ipa import to_ids

    want = [i for p in phones for i in to_ids(p)]
    ids = np.asarray(lp).argmax(-1) if len(lp) else np.zeros(0, np.int64)
    heard = ids[np.concatenate([[True], ids[1:] != ids[:-1]])] if len(ids) else ids
    heard = heard[heard >= NON_SPEECH]
    if not want:
        return 0.0, 0
    at = np.arange(len(heard) + 1)
    d = np.zeros(len(heard) + 1)
    for i, c in enumerate(want, 1):
        a = np.empty(len(heard) + 1)
        a[0] = i
        a[1:] = np.minimum(d[1:] + 1, d[:-1] + (heard != c))
        d = np.minimum.accumulate(a - at) + at
    return float(d.min()) / len(want), len(want)


def penalties(m: float, n: int, one_word: bool) -> tuple[float, float]:
    """Log-odds to take off (the sentence, each word). A prompt of one word is judged as a sentence."""
    if not n:
        return 0.0, 0.0
    s = SLOPE * max(0.0, m - SENTENCE - SHORT / n)
    return s, s if one_word else SLOPE * max(0.0, m - WORDS - SHORT / n)


def lower(p: float, by: float) -> float:
    if by <= 0:
        return p
    q = min(max(p, 1e-6), 1 - 1e-6)
    return 1.0 / (1.0 + math.exp(-(math.log(q / (1 - q)) - by)))
