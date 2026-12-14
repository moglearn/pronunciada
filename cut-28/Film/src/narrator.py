"""Each paragraph starts at its first caption. All times are seconds."""

import json
import os
from pathlib import Path

VOICE = os.environ.get("FILM_VOICE", "Charon")
if VOICE != "Charon":
    raise ValueError(f"Choose an included narrator, received {VOICE!r}")
folder = Path("assets/voice") / VOICE
script = json.loads((folder / "script.json").read_text(encoding="utf-8"))


def take_file(key):
    return folder / (key + ".flac")


lines = []
narration_captions = []
for cue in script:
    captions = cue["captions"]
    words = " ".join(" ".join(c["text"].split()) for c in captions)
    lines.append((captions[0]["start"], cue["take"], words))
    narration_captions.extend((c["start"], c["stop"], c["text"]) for c in captions)
assert len({key for _, key, _ in lines}) == len(lines)
