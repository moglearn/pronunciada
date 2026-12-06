"""Expected sounds for your own sentences, as the file the browser build reads.

    python scripts/make_targets.py ja sentences.txt > targets.json

sentences.txt: one sentence per line. The output is a list of {"text", "target"}; hand a target to
`scorer.score(...)` (cpp/wasm/pronunciada.js, cpp/wasm/example.html). Needs the Python package with
the language's text extra, for example `pip install "pronunciada[ja]"`. Nothing here runs in the
browser: do it once for your content and ship the file with your page.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def target_for(text: str, lang: str) -> dict:
    """The expected sounds, with the two word marks the C++ core reads from the target (uncertain, oov)."""
    from pronunciada import uncertain_word as UW
    from pronunciada import word_lang as WL
    from pronunciada.core import phones_for, reference_from_target

    t = phones_for(text, lang)
    ref = reference_from_target(t, lang)
    for w, u, o in zip(t["words"], UW.flags(ref), WL.oov_words(ref)):
        w["uncertain"] = bool(u)
        w["oov"] = bool(o)
    return t


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    lang, path = sys.argv[1], Path(sys.argv[2])
    lines = [s.strip() for s in path.read_text(encoding="utf-8").splitlines() if s.strip()]
    out = [{"text": s, "target": target_for(s, lang)} for s in lines]
    json.dump(out, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
