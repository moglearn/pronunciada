"""One-word prompts: recordings of a single word, scored with the right text and with three wrong ones.

    python -m bench.shortword.singles texts OUT [LANG ...]        # the texts, written once
    python -m bench.shortword.singles score OUT TAG LANG          # with the version on PYTHONPATH
    python -m bench.shortword.singles report OUT TAG [TAG ...]

Common Voice 22.0 clips (CC0) whose whole sentence is one word, speakers of the held-out half
(bench/shortword/cv_pick.py), at most four clips per word and 120 per language. The wrong texts are the same
word with one sound changed for a near one, with a sound added (as if the speaker had dropped it), and another
word of the set. Clips the audio check would send back are left out.
"""
from __future__ import annotations

import collections
import json
import pickle
import sys
import zlib
from pathlib import Path

import numpy as np

from bench.shortword.carriers import WORK

CV = WORK / "cv"
LANGS = ("en", "de", "es", "fr", "pt", "ru", "ja")
KINDS = ("sub", "drop", "other")
NAME = {"sub": "one sound changed", "drop": "one sound missing", "other": "another word"}


def texts(out: Path, lang: str) -> None:
    from bench.corrupt import Inventory, corrupt
    from pronunciada.text import get_g2p, prepare_text

    g = get_g2p(lang)
    rows = [json.loads(x) for x in (CV / f"manifest_{lang}.jsonl").read_text(encoding="utf-8").splitlines()]
    seen, keep = collections.Counter(), []
    for r in rows:
        if r.get("split") == "test" and (CV / "mp3" / lang / r["file"]).exists():
            seen[r["text"]] += 1
            if seen[r["text"]] <= 4:
                keep.append(r)
    keep = keep[:120]
    refs = [g(prepare_text(r["text"], lang)) for r in keep]
    inv, items = Inventory.from_references(refs), []
    for r, y in zip(keep, refs):
        if len(y.words) != 1 or len(y.phones) < 2:
            continue
        rng = np.random.default_rng(zlib.crc32(r["file"].encode()))
        e = {"right": y}
        for k, kind in (("sub", "phone_sub_near"), ("drop", "phone_ins")):
            e[k] = corrupt(y, [kind], inv, n_errors=1, seed=rng, strict=False).ref
        alt = [z for q, z in zip(keep, refs) if q["text"] != r["text"] and len(z.words) == 1 and len(z.phones) > 1]
        e["other"] = alt[int(rng.integers(len(alt)))]
        items.append((r["file"], e))
    (out / f"texts.{lang}.pkl").write_bytes(pickle.dumps(items))
    print(lang, len(items))


def score(out: Path, tag: str, lang: str) -> None:
    from pronunciada import Scorer
    from pronunciada.audio import load_audio

    s, rows = Scorer(lang, threads=1), []
    for file, e in pickle.loads((out / f"texts.{lang}.pkl").read_bytes()):
        wav, o = load_audio(str(CV / "mp3" / lang / file)), {}
        for k, ref in e.items():
            try:
                q = s.score(wav, ref)
            except ValueError:
                continue
            o[k] = (q.words[0].prob, bool((q.audio or {}).get("retry_recommended")))
        rows.append((file, o))
    (out / f"{tag}.{lang}.pkl").write_bytes(pickle.dumps(rows))
    print(lang, tag, len(rows))


def report(out: Path, tags: list[str]) -> None:
    langs = [l for l in LANGS if all((out / f"{t}.{l}.pkl").exists() for t in tags)]
    print("| language | words | version | right words failed | " + " | ".join(NAME[k] + ": caught" for k in KINDS) + " |")
    print("|---|---|---|" + "---|" * 4)
    pool: dict = {t: {k: [] for k in ("right", *KINDS)} for t in tags}
    for l in (*langs, "all"):
        if l != "all":
            data = {t: dict(pickle.loads((out / f"{t}.{l}.pkl").read_bytes())) for t in tags}
            ids = [i for i in data[tags[0]] if all(set(data[t].get(i, ())) == {"right", *KINDS} for t in tags)
                   and not data[tags[0]][i]["right"][1]]
        for t in tags:
            z = pool[t] if l == "all" else {k: [data[t][i][k][0] for i in ids] for k in pool[t]}
            if l != "all":
                for k in z:
                    pool[t][k] += z[k]
            f = {k: 100 * float(np.mean(np.asarray(v) < 0.5)) for k, v in z.items()}
            print(f"| {l} | {len(z['right'])} | {t} | {f['right']:.1f} % | " + " | ".join(f"{f[k]:.1f} %" for k in KINDS) + " |")


def main() -> None:
    cmd, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    if cmd == "texts":
        for l in sys.argv[3:] or LANGS:
            texts(out, l)
    elif cmd == "score":
        score(out, sys.argv[3], sys.argv[4])
    elif cmd == "report":
        report(out, sys.argv[3:])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
