"""English words and names said with the sounds of Italian, Spanish or Portuguese.

The consonants follow the English sounds, the weak and the open vowels follow the letters, as speakers of these
languages do: Boston keeps its two o, Nelson and Hamilton end in -on, Harrison doubles its r in Italian.
"""
from __future__ import annotations

import re

from . import _eu_common as C
from ._eu_base import _english, primary_stress

_FITS = {"æ": "a", "ɑ": "ao", "ʌ": "uo", "ɛ": "ea", "ɪ": "iyeu", "i": "eiy", "oʊ": "o", "u": "uoe", "ʊ": "uo", "eɪ": "ae",
         "aɪ": "iy", "aʊ": "oa", "ɔ": "oau", "ɔɪ": "o", "ə": "aeiouy", "ə˞": "aeiouy", "ɜ˞": "eiouy"}
_WEAK = {"io": "o", "ia": "a", "eo": "o", "ou": "u", "ai": "e", "oo": "u", "y": "i", "ey": "i", "ie": "i"}
_GROUP = re.compile(r"(?<=q)u(?=[aeiou])|^y(?=[aeiou])|(?<=[aeo])w|[aeiou]+y?(?![aeiou])|[aeiou]+|y")


def _groups(w: str) -> list[tuple[str, int, int]]:
    """The vowel letters of a word, group by group, with their place."""
    out = []
    for m in _GROUP.finditer(w):
        g = m.group()
        if g == "w" and out and out[-1][2] == m.start():                    # Brown, Lewis
            out[-1] = (out[-1][0] + "w", out[-1][1], m.end())
        elif not (g == "u" and w[m.start() - 1:m.start()] == "q" or g == "y" and w[m.end():m.end() + 1] in tuple("aeiou")
                  and (m.start() == 0 or w[m.start() - 1] in "aeiou")):                       # yes, player
            out.append((g, m.start(), m.end()))
    return out


def _pair(vowels: list[str], groups: list) -> list:
    """For each vowel sound its letters (None when it has none): the cheapest pairing in order."""
    n, m = len(vowels), len(groups)
    best = {(0, 0): (0.0, [])}
    for i in range(n + 1):
        for j in range(m + 1):
            if (i, j) not in best:
                continue
            cost, got = best[i, j]
            steps = []
            if i < n and j < m:
                steps.append((i + 1, j + 1, 0.0 if groups[j][0][0] in _FITS.get(vowels[i], "") else 1.0, got + [groups[j]]))
            if j < m:
                steps.append((i, j + 1, 0.3 if groups[j][0] == "e" else 2.0, got))
            if i < n:
                steps.append((i + 1, j, 1.5, got + [None]))
            for a, b, c, g in steps:
                if (a, b) not in best or cost + c < best[a, b][0]:
                    best[a, b] = (cost + c, g)
    return best[n, m][1]


def adapted(w: str, loan: dict[str, str], double: bool = False) -> list[str] | None:
    """The sounds of an English word here, stress digit on the vowel. `loan` gives the sound for each English one;
    "le" is the vowel of -le (Google), `double` keeps double consonants long."""
    prons, oov, how = _english()._cache(w) if len(w) > 1 else ((), True, "")
    if not prons or oov or how != "lex":
        return None
    said = [C.parse_phone(x) for x in prons[0]]
    vowels = [k for k, (p, _) in enumerate(said) if p in _FITS]
    letters = dict(zip(vowels, _pair([said[k][0] for k in vowels], _groups(w))))
    out: list[str] = []
    for k, (ipa, st) in enumerate(said):
        g = letters.get(k)
        s = g[0] if g else ""
        x = loan.get(ipa, ipa)
        if ipa == "ə" and st == 1:                       # love, London, young
            x = loan["ʌ"]
        elif not g and ipa == "ɪ" and k + 1 < len(said) and said[k + 1][0] == "ɹ":       # player
            x = loan["ə"]
        elif ipa in ("ə", "ə˞", "ɜ˞") and s:
            v = _WEAK.get(s, s[0])
            if ipa == "ə" and s == "e" and re.fullmatch("les?", w[g[1] - 1:]):
                v = loan["le"]
            x = v + (" " + loan["ɹ"] if ipa != "ə" else "")
        elif ipa == "ɑ" and "a" in s:
            x = "a"
        elif ipa == "ɪ" and s[:1] == "e" and st != 1:
            x = "e"
        elif ipa == "oʊ" and s == "ow" and g[2] == len(w):
            x = loan.get("ow", x)
        elif double and k and k + 1 < len(said) and k not in letters and k - 1 in letters and k + 1 in letters \
                and letters[k - 1] and letters[k + 1]:
            mid = w[letters[k - 1][2]:letters[k + 1][1]]
            if len(mid) == 2 and (mid[0] == mid[1] or mid == "ck") and mid not in ("zz", "cc", "ww") \
                    and x not in ("ʃ", "j", "w"):
                x = f"{x[0]} {x}"
        elif ipa == "ŋ" and k == len(said) - 1:
            x = loan["ŋ"] + " g"                            # King: the g may be heard, see `soft_ends`
        elif ipa == "z" and ("z" not in w or k == len(said) - 1):
            x = loan.get("s_z", x)
        first = True
        for p in x.split():
            nucleus = C.is_nucleus_ipa(p) and first
            out.append(p + ("1" if nucleus and st == 1 else ""))
            first = first and not nucleus
    if not all(C.is_valid(C.parse_phone(p)[0]) for p in out):
        return None
    if not any(p.endswith("1") for p in out):
        for i, p in enumerate(out):
            if C.is_nucleus_ipa(p):
                out[i] = p + "1"
                break
    return out


def soft_ends(w: C.W) -> None:
    """The last g of King is said by some and left out by others."""
    if w.norm.endswith("ng") and len(w.phones) > 2 and w.phones[-1].ipa == "g" and w.phones[-2].ipa == "n":
        w.phones[-1].add_alt("", C.P_COMMON)


def flat_a(g, w: C.W, item: str) -> None:
    """Batman, Frank: the English open a is said e by some and a by others."""
    if g._cache(item)[2] != "english" and item not in g.names:
        return
    here, there = (g.as_loan(item, {**g.loan, "æ": v}) for v in (g.loan["æ"], "a"))
    if not here or here == there:
        return
    here, there = ([C.parse_phone(p)[0] for p in g.rewrite(x, item)] for x in (here, there))
    if [p.ipa for p in w.phones] != here or len(here) != len(there):
        return
    for p, x, y in zip(w.phones, here, there):
        if x != y:
            p.add_alt(y, C.P_COMMON)


def also_read(w: C.W, other: list[str], prior: float) -> None:
    """A second way to say the word, sound for sound; sounds it has beyond those of the word are not asked for."""
    here = [p.ipa for p in w.phones]
    if len(other) <= len(here):
        return C.add_word_variant(w, other, prior)
    k = 0
    for x, y in zip(other, C.align_alt(other, here) or ()):
        if y:
            if x != y and C.is_valid(x) and C.is_nucleus_ipa(x) == C.is_nucleus_ipa(y):
                w.phones[k].add_alt(x, prior)
            k += 1


def as_spelled(g, w: C.W, item: str, spelled: list[str]) -> None:
    """George, College: many read a foreign word as it is spelled, and then stress it as spelled."""
    if not w.phones or item not in g.names and g._cache(item)[2] != "english":
        return
    also_read(w, [C.parse_phone(p)[0] for p in spelled], C.P_MED)
    if len({primary_stress(p) for p in (g._cache(item)[0][0], spelled)} - {None}) > 1:
        w.info["free_stress"] = True
