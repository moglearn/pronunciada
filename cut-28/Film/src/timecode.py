"""One edit for picture, mix, effects and the captions. Drawing times are quarter notes. See cut_clock.py."""

import json
import os
from pathlib import Path

from cut_clock import BEAT

BUILD = Path(os.environ.get("FILM_BUILD", "build"))


def read(file):
    return json.loads((Path("assets") / file).read_text())


EN = "It was a beautiful day for a float."
english = read("en.json")["words"]
en_start, en_end = 0.56, 2.696
en_on = 5.72
en_take = en_on - en_start / BEAT
replay = 12.02
replay_in, replay_out = 2.071, 2.611
focus_letter = 11.62
expected_l = next(p for p in english[-1]["phones"] if p["ipa"] == "l")
drop_letter = replay + ((expected_l["start"] + expected_l["end"]) / 2 - replay_in) / BEAT
answer = 13.26
credit_beat = 14.21
voices = [
    (26.10, "es", 0.66, 1.498, "Los luchadores", "Spanish"),
    (29.10, "ja", 1.567, 2.323, "その ため", "Japanese"),
    (32.10, "ko", 0.589, 1.461, "하지만 여전히", "Korean"),
]
clips = read("clip_scores.json")["clips"]
for b, key, lo, hi, phrase, lang in voices:
    row = clips[key]
    assert (lo, hi, phrase) == (row["start"], row["end"], row["output"]["text"])
reference = read("reference.json")["output"]["words"][0]
# Sync the reference to the existing animation, not its leading silence.
restore = 52.98 / BEAT
ref_on = restore - next(q["start"] for q in reference["phones"] if q["ipa"] == "l") / BEAT
trials = read("accuracy.json")
results = [r for g in trials for r in g["tests"]]
ahead = sum(t["difference"] > 0 for t in results)
losses = sum(t["p"] < 0.05 and t["difference"] < 0 for t in results)
assert losses == 0 and ahead == 153 and len(results) == 163
daily = read("downloads.json")
assert len(daily) == 26 and sum(d["downloads"] for d in daily) == 11377

# Release folder. Master stems and uncompressed intermediates stay in BUILD.
PUBLISH = Path(os.environ.get("FILM_OUTPUT", "build/Release"))

# The terminal animation and individual keystrokes share these cues.
PACKAGE = "pip install pronunciada"
TYPE_B = [
    84.886,
    85.085,
    85.233,
    85.363,
    85.573,
    85.671,
    85.816,
    85.987,
    86.177,
    86.30,
    86.393,
    86.515,
    86.681,
    86.801,
    86.926,
    87.061,
    87.187,
    87.264,
    87.38,
    87.517,
    87.608,
    87.698,
    87.82,
]
assert len(TYPE_B) == len(PACKAGE)
