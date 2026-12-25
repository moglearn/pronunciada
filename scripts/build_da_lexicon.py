"""Danish pronunciations for pronunciada/text/da.py, from the NST lexicon (Språkbanken, National Library of Norway, CC0).

    python scripts/build_da_lexicon.py da_leksikon.tar.gz      # nb.no/sprakbanken, resource sbr-26
      -> pronunciada/data/lex/da.tsv.gz: word, tab, its pronunciations with "|" between them

The transcriptions are SAMPA. Here they become the sounds da.py works in: stød, stress and syllable marks are left out,
and P T K stand for the p t k that sound like b d g."""
import gzip
import re
import sys
import tarfile
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "pronunciada" / "data" / "lex" / "da.tsv.gz"
VOWEL = {"i": "i", "e": "e", "E": "ɛ", "a": "a", "A": "ɑ", "y": "y", "2": "ø", "9": "œ", "u": "u", "o": "o", "O": "ɔ", "Q": "ɒ", "@": "ə"}
OTHER = {"R": "ʁ", "D": "ð", "N": "ŋ", "p": "p", "t": "t", "k": "k", "f": "f", "h": "h", "l": "l", "m": "m", "n": "n", "s": "s", "j": "j", "w": "w", "v": "v",
         "r": "ʁ", "x": "k", "z": "s"}
SOFT = {"b": ("b", "P"), "d": ("d", "T"), "g": ("ɡ", "K")}


def convert(x: str) -> str | None:
    """'"sgRi:$v@' -> 'sKʁiːvə'; None: a sign that is not known."""
    x = x.replace("¤", '"').replace("?", "").replace("s'", "S").replace("'", "")
    out, stressed, syl = "", False, x.split("$")
    for k, s in enumerate(syl):
        if s == "fQ":
            out += "fʌ"
            continue
        stressed = s[:1] in ('"', "%")
        s = s.replace('"', "").replace("%", "")
        i, seen, first = 0, False, True
        while i < len(s):
            c = s[i]
            if c in VOWEL or c == "6":
                long = s[i + 1:i + 2] == ":"
                if c == "6":
                    rest = s[i + 1:]
                    full = not seen and (stressed or rest[:1] in ("w", "j", "m", "g", "b") or s[:i] == "k" and rest[:1] == "n")
                    v = "ʌ" if full else "ɐ"
                else:
                    v = "æ" if c == "a" and long else VOWEL[c]
                if out and out[-1] in "aæɑɛeiouyøœɔʌɒɐəː" and not seen:
                    out += "."
                out += v + "ː" * long
                seen, i = True, i + 1 + long
            elif c == "S":
                out += "ɕ"
                i += 1
            elif c in SOFT:
                nxt = re.match(r"[Rljvw]?([^Rljvw])", s[i + 1:])
                hard = not seen and out[-1:] != "s" and nxt and nxt[1] != "@" and (nxt[1] != "6" or stressed) and (stressed or not out)
                out += SOFT[c][not hard]
                i += 1
            elif c in OTHER:
                out += OTHER[c]
                i += 1
            elif c == ":":
                i += 1
            else:
                return None
    return out


V = "aæɑɛeiouyøœɔʌɒɐə"


def today(x: str) -> str:
    """The lexicon's careful older norm in the forms heard now, as the rules of da.py have them."""
    x = re.sub(rf"([{V}])ː?ɐ\.?(?=[{V.replace('ə', '')}])", r"\1ːʁ", x)                      # -ering: eːʁeŋ
    x = re.sub(rf"([{V}])ɐ\.?ə", r"\1ːɐ", x)
    x = re.sub("ʁ(ɛ|a|e|øː|ø|y)(?!ː)", lambda m: "ʁ" + {"ɛ": "a", "a": "ɑ", "e": "ɛ", "øː": "œː", "ø": "œ", "y": "œ"}[m[1]], x)     # r opens the vowel after it
    return x.replace("ʁæː", "ʁɑː")


def main(src: str) -> None:
    with tarfile.open(src) as t:
        raw = next(t.extractfile(m) for m in t if m.isfile() and m.name.endswith(".pron")).read().decode("latin-1")
    lex, odd = defaultdict(list), 0
    for line in raw.splitlines():
        r = line.split(";")
        w = r[0].lower()
        if len(r) < 24 or not re.fullmatch("[a-zæøåéüöä]+", w) or r[9] != "0" and r[9] != "":
            continue
        for x in (r[11], r[15], r[19], r[23]):
            v = convert(x) if x and "_" not in x else None
            odd += bool(x) and v is None
            v = today(v) if v and sys.argv[2:] != ["plain"] else v
            if v and v not in lex[w]:
                lex[w].append(v)
    rows = sorted((w, v[:3]) for w, v in lex.items() if v)
    with open(OUT, "wb") as fb, gzip.GzipFile(fileobj=fb, mode="wb", compresslevel=9, mtime=0) as f:
        f.write("".join(f"{w}\t{'|'.join(v)}\n" for w, v in rows).encode("utf-8"))
    print(len(rows), "words,", odd, "transcriptions not read,", round(OUT.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    main(sys.argv[1])
