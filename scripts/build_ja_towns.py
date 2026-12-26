"""pronunciada/data/lex/ja_towns.txt: readings of the Japanese cities, wards, towns and villages that Open JTalk misreads.

    python scripts/build_ja_towns.py utf_ken_all.csv

utf_ken_all.csv: Japan Post's postal code table (www.post.japanpost.jp/service/search/zipcode/download), on which Japan Post
claims no copyright and which may be freely distributed.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

from pronunciada import phones_from_kana
from pronunciada.text import _ja_names, ja

OUT = Path(__file__).resolve().parents[1] / "pronunciada/data/lex/ja_towns.txt"
HEAD = """# Readings of the Japanese cities, wards, towns and villages that Open JTalk misreads: prefecture, then name and reading.
# Source: Japan Post, postal code data (utf_ken_all.csv); Japan Post claims no copyright on it. scripts/build_ja_towns.py
"""
APART = ("滝上町", "豊浦町", "琴浦町", "小海町")                      # タキノ-ウエ: the ウ is a vowel of its own


def towns(path: str) -> list[tuple[str, str, str]]:
    """(prefecture, name without its county, katakana)"""
    said = {(r[6], r[7]): r[4] for r in csv.reader(open(path, encoding="utf-8"))}
    out = []
    for (pref, name), kana in said.items():
        county = re.match("(.+?郡)(.+[町村])$", name)
        island = re.match("(三宅島|八丈島)(.+)$", name)
        if county:
            name, kana = county[2], re.match(".+グン(.+)$", kana)[1]
        elif island:
            name, kana = island[2], re.match(".+?[シジ]マ(.+)$", kana)[1]
        out.append((pref, name, kana))
    return out


def sounds(ref) -> str:
    """Broad sounds, for comparing two readings: long and short vowels alike."""
    p = "".join(p["ipa"] for w in ref["words"] for s in w["syllables"] for p in s["phones"])
    p = re.sub("[ŋɴmɲ](?=[^aeiou]|$)", "n", p).replace("ː", "").replace("ou", "o").replace("ei", "e")
    return re.sub(r"(.)\1", r"\1", p)


def main() -> None:
    _ja_names._towns = lambda: (re.compile("(?!)"), {})             # what the analyser says without the table
    g2p = ja.build()
    spoken = lambda t: sounds({"words": [{"syllables": [{"phones": [{"ipa": p.ipa} for p in g2p(t).phones]}]}]})  # noqa: E731
    all_towns = towns(sys.argv[1])
    wrong = {n for p, n, k in all_towns if spoken(n) != sounds(phones_from_kana(k)) or not spoken(p + n).endswith(sounds(phones_from_kana(k))[1:])}
    by: dict[str, list[str]] = {}
    for p, n, k in all_towns:
        if n in wrong:
            by.setdefault(p, []).append(f"{n} {k if n in APART else _ja_names.long_vowels(k)}")
    OUT.write_text(HEAD + "".join(f"{p} {' '.join(v)}\n" for p, v in by.items()), encoding="utf-8")
    print(len(all_towns), "names,", len(wrong), "misread")


if __name__ == "__main__":
    main()
