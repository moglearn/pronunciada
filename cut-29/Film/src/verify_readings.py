"""Check the English score and the moment the reference L returns."""

import json
from pathlib import Path

import pronunciada as pr
import soundfile as sf
from cut_clock import seconds_for
from timecode import ref_on, restore


def verify(model, name, saved):
    audio, sr = sf.read("assets/" + name + ".wav", dtype="float32")
    results = model.score((audio, sr), saved["text"]).to_dict()
    for a, b in zip(results["words"], saved["words"], strict=True):
        assert all(a[k] == b[k] for k in ("text", "start", "end")), (
            a["text"],
            b["text"],
            a["start"],
            b["start"],
        )
        assert abs(a["prob"] - b["prob"]) < 1e-5, (a["text"], a["prob"], b["prob"])
    word = results["words"][-1]
    phone = next(x for x in word["phones"] if x["ipa"] == "l")
    print(
        f"{name} · {word['text']} {word['prob']:.4f}, /l/ {phone['prob']:.4f} at {phone['start']:.3f} seconds"
    )
    return word, phone


if __name__ == "__main__":
    model = pr.Scorer("en", threads=2)
    learner, miss = verify(model, "learner", json.loads(Path("assets/en.json").read_text()))
    reference, correct = verify(
        model, "reference", json.loads(Path("assets/reference.json").read_text())["output"]
    )
    assert round(learner["prob"], 2) == 0.20 and round(reference["prob"], 2) == 1.0
    assert next(x["prob"] for x in learner["phones"] if x["ipa"] == "l") < 0.25
    assert abs(seconds_for(ref_on) + correct["start"] - seconds_for(restore)) < 0.0001
    print(f"Reference /l/ starts at {seconds_for(restore):.3f} s in the film.")
