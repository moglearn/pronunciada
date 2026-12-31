"""Print a timed recording script for a human voice-over or a new language."""

import csv
from pathlib import Path

import soundfile as sf
from cut_clock import SECONDS, seconds_for
from narrator import lines, take_file
from timecode import BUILD, en_on, ref_on, replay, replay_in, replay_out, voices


def script(folder=BUILD):
    p = Path(folder) / "Voiceover.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    examples = [
        (seconds_for(en_on), seconds_for(en_on) + 2.136),
        (seconds_for(replay), seconds_for(replay) + replay_out - replay_in),
    ]
    examples.extend((seconds_for(b), seconds_for(b) + hi - lo) for b, _, lo, hi, _, _ in voices)
    examples.append(
        (seconds_for(ref_on), seconds_for(ref_on) + sf.info("assets/reference.wav").duration)
    )
    last = 0
    with p.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f)
        out.writerow(
            ["Cue", "Start seconds", "End seconds", "Length seconds", "Line", "Source take"]
        )
        for i, (at, key, text) in enumerate(lines, 1):
            file = take_file(key)
            info = sf.info(file)
            end = at + info.duration
            assert info.channels == 1 and info.samplerate == 48000
            if (
                at < last
                or end > SECONDS
                or any(end > start and at < finish for start, finish in examples)
            ):
                raise ValueError(f"Voice cue {i} overlaps another voice")
            last = end
            out.writerow(
                [i, f"{at:.3f}", f"{end:.3f}", f"{info.duration:.3f}", text, file.as_posix()]
            )
    print("Timed script checked against the speech examples and written to", p)


if __name__ == "__main__":
    script()
