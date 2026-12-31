"""Score the three source sentences on the local machine and keep the words heard in the film."""

import json
import sys
from pathlib import Path

import soundfile as sf
from timecode import voices


SENTENCES = {
    "es": "Los luchadores compañeros de Luna también le rindieron homenaje.",
    "ja": "そのため、単にラベルとして表記が追加されがちです。",
    "ko": "하지만 여전히 새에는 공룡처럼 보이게 하는 것들이 많습니다.",
}


def measure():
    import pronunciada as pr

    records = {}
    for _, lang, s, e, label, _ in voices:
        wave, sr = sf.read("assets/" + lang + ".wav", dtype="float32")
        data = pr.Scorer(lang).score((wave, sr), SENTENCES[lang]).to_dict()
        # Times count from the start of the excerpt.
        data["words"] = [w for w in data["words"] if s < w["start"] and w["end"] < e]
        for w in data["words"]:
            w["start"], w["end"] = round(w["start"] - s, 3), round(w["end"] - s, 3)
            for p in w["phones"]:
                p["start"], p["end"] = round(p["start"] - s, 3), round(p["end"] - s, 3)
        assert " ".join(w["text"] for w in data["words"]) == label
        # Omit transient wall-clock timings when archiving a run for comparison.
        data.pop("timing_ms", None)
        records[lang] = {"start": s, "end": e, "phrase": label, "output": data}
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
