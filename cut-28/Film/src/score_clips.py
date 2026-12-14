"""Score the three source excerpts on the local machine. Optional at film build time."""

import json
import sys
from pathlib import Path

import soundfile as sf
from timecode import voices


def measure():
    import pronunciada as pr

    records = {}
    for _, lang, s, e, label, _ in voices:
        wave, sr = sf.read("assets/" + lang + ".wav", dtype="float32")
        audio = wave[round(s * sr) : round(e * sr)]
        model = pr.Scorer(lang)
        data = model.score((audio, sr), label).to_dict()
        # Omit transient wall-clock timings when archiving a run for comparison.
        data.pop("timing_ms", None)
        records[lang] = {"start": s, "end": e, "rate": sr, "frames": len(audio), "output": data}
    return {"engine": "pronunciada", "version": pr.__version__, "clips": records}


if __name__ == "__main__":
    result = measure()
    path = Path("assets/clip_scores.json")
    for lang, record in result["clips"].items():
        words = record["output"]["words"]
        print(lang, [(w["text"], w["start"], w["end"], w["prob"]) for w in words])
    if "--write" in sys.argv:
        path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    else:
        reference = json.loads(path.read_text())["clips"]
        for lang, record in result["clips"].items():
            a = record["output"]["words"]
            b = reference[lang]["output"]["words"]
            assert len(a) == len(b)
            for x, y in zip(a, b):
                assert all(x[k] == y[k] for k in ["text", "start", "end"])
                assert abs(x["prob"] - y["prob"]) < 1.0e-5
        print("All displayed word scores and alignments match the saved results.")
