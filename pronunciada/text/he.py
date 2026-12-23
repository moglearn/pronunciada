"""Modern Hebrew as spoken in Israel (the general accent): א and ע are not said, ר is a uvular ʁ, ח and כ are both χ.

Vowels are normally not written, except by the letters ו and י. Text with its points is read from the points. Other words are
looked up in _he_words.py after taking off the small words written onto them (ו ש ה ב ל כ מ) and the endings, with the verb
forms made by rule; a word that is not there gets the vowels its pattern most often has, and where the pattern leaves a vowel
open the other vowels are accepted too. Words are handled in the plain letters of _he_words.py.
"""
from __future__ import annotations

import functools
import re
import unicodedata

from . import _eu_common as C
from . import _he_words as T
from ._rules import RuleG2P
from .generic import word_from_ipa

# --------------------------------------------------------------------------- letters

_PLAIN = dict(zip("אבגדהוזחטיכךלמםנןסעפףצץקרשת", "'bgdhwzHTykklmmnns`ppccqr$t"))
_SAME = str.maketrans("vfxSjJCIOU", "bpk$gzciou")
_CONS = frozenset("'`bvgdhwzHTykxlmnspfcqr$StjJC")
_V = frozenset("aeiouIOUE")


def spelled(v: str) -> str:
    """The letters a word given by its sounds is written with; a doubled ו or י counts once."""
    out = []
    n = len(v)
    for i, c in enumerate(v):
        if c in "ae":
            if i == n - 1:
                out.append("h")
        elif c in "IOUA":
            pass
        elif c in "iE":
            out.append("y")
        elif c in "ou":
            out.append("w")
        else:
            out.append(c.translate(_SAME))
    return re.sub("yy+", "y", re.sub("ww+", "w", "".join(out)))


def _fit(v: str, full: str) -> float:
    """What it costs when a reading has the letters ו and י doubled in other places than the text."""
    x = re.sub("iy(?!im$|ot$)", "Iy", v)
    want = "".join("ww" if c == "w" and 0 < i < len(x) - 1 else spelled(c + "'")[:-1] if c not in "ae" else "" for i, c in enumerate(x))
    a, b = [(m[0][0], len(m[0])) for m in re.finditer("w+|y+", want)], [(m[0][0], len(m[0])) for m in re.finditer("w+|y+", full)]
    if len(a) != len(b):
        return 0.0
    return sum(0.4 if c == "w" else 0.25 for (c, m), (_, n) in zip(a, b) if min(m, 2) != min(n, 2))


def _letters(word: str) -> str:
    return "".join(_PLAIN.get(ch, "") for ch in unicodedata.normalize("NFKD", word))


def _once(s: str) -> str:
    return re.sub("yy+", "y", re.sub("ww+", "w", s))


def _key(word: str) -> str:
    """The letters a word is looked up by."""
    return _once(_letters(word))


# --------------------------------------------------------------------------- verbs

_SOFT, _HARD = str.maketrans("bkp", "vxf"), str.maketrans("vxf", "bkp")


def _cut(s: str) -> str:
    """A stem without its last vowel, as before -a -u -im: katav katv, nixnas nixnes (never three consonants together)."""
    m = re.match(r"(.*?)([aeo])a?([^aeiouIOUE])$", s)
    if re.search(r"[ei]a[H`]$", s):
        return s[:-3] + s[-1] if s[-3] == "e" else s[:-2] + s[-1]
    if not m or s[-2] in "iuIU":
        return s
    a, v, c = m.groups()
    if len(a) < 2:
        return s
    if len(a) > 1 and a[-1] not in _V and a[-2] not in _V:
        return a + "e" + c
    return a + c


def _past(p: str):
    if p[-1] == "a":
        st = p[:-1]
        c, s = st + "i", st
        yield from (st + "ta", s + "u")
    else:
        if re.search(r"[ei]a[H`]$", p):
            c = p[:-3] + "a" + p[-1]
        else:
            k = max(p.rfind(x) for x in "aeiou")
            c = p[:k] + "a" + p[k + 1:] if p[k] in "aei" and len(p) > 3 and p[-1] != "'" else p
        s = p if len(p) <= 3 else _cut(p)
        yield from (s + "a", s + "u")
    yield p
    yield from (c + e for e in ("ti", "tA", "t", "nu", "tem"))


def _now(p: str):
    yield p
    if p[-1] == "e":
        yield from (p[:-1] + e for e in ("a", "im", "ot", "et"))
    elif re.search(r"ea[H`]$", p):
        yield from (p[:-3] + "a" + p[-1] + "at", p[:-3] + p[-1] + "im", p[:-3] + p[-1] + "ot")
    elif re.search(r"[eoa][^aeiou]$", p) and len(p) > 3:
        s = _cut(p) if p[-2] == "e" else p
        v = "a" if p[-1] in "H`" else "e"
        yield from ((p[:-2] + v + p[-1] + v + "t") if p[-1] != "'" else p + "t", s + "im", s + "ot")
        yield s + "E"
    else:
        s = p[:-2] + p[-1] if p.endswith(("iaH", "ia`")) else p
        yield from (s + e for e in ("a", "im", "ot"))


def _will(p: str):
    rest = p[1:]
    s = rest[:-1] if rest[-1] == "e" and p[-2] not in "aeiou" and spelled(p)[-1] == "h" else rest if rest[-2:-1] in ("u", "i") else _cut(rest)
    yield from ("y" + rest, "t" + rest, "n" + rest, "'" + ("e" + rest[1:] if rest[0] == "i" else rest))
    yield from ("y" + s + "u", "t" + s + "u", "t" + s + "i")


def _verb(entry: str):
    """Every form of a verb with what it costs."""
    full = entry.split(":")
    p, _, how = full[0].partition("~")
    nouns: list[str] = []
    if len(full) == 4:
        parts = full
    elif p[:2] == "hu":
        parts = [p, "mu" + p[2:], "yu" + p[2:], ""]
    elif p[:3] == "hit" and "i" not in p[3:]:
        parts = [p, "m" + p[1:], "y" + p[1:], "le" + p]
        if p[-1] not in "a'":
            nouns.append(_cut(p) + "ut")
    elif p[:2] == "hi":
        parts = [p, "ma" + p[2:], "ya" + p[2:], "leha" + p[2:]]
        nouns.append("ha" + re.sub("ia?(.)$", r"a\1a", p[2:]))
    elif p[1] == "u":
        parts = [p, "me" + p[0].translate(_SOFT) + p[1:], "ye" + p[0].translate(_SOFT) + p[1:], ""]
    elif p[1] == "o":                                               # `orer
        parts = [p, "me" + p, "ye" + p, "le" + p]
    elif p[1] in "ie":                                              # diber
        b = p[0].translate(_SOFT) + "a" + p[2:]
        weak = p[-1] == "a"
        parts = [p, "me" + (b[:-1] + "e" if weak else b), "ye" + (b[:-1] + "e" if weak else b), "le" + (b[:-1] + "ot" if weak else b)]
        if not weak:
            nouns.append(re.sub("ea?(.)$", lambda m: "u" + "a" * (m[1] in "H`") + m[1], p))
    else:                                                           # katav
        a, b, c = p[0], p[2], p[4]
        f = a.translate(_SOFT) + b.translate(_HARD)
        g = "a" * (c in "H`")
        parts = [p, a + "o" + b + "e" + g + c, "yi" + f + (how or "o") + c, "li" + f + "o" + g + c]
        nouns += [a + b + "i" + c + "a", a + b + "i" + c + "at", a + b + "i" + c + "ot"]
        pas = [a + "a" + b + "u" + g + c] + [a + b + "u" + c + e for e in ("a", "im", "ot")]
        yield from ((x, 0.5) for x in pas)
    for f, forms in zip((_past, _now, _will), parts):
        yield from ((x, 0.5 if f is _past and x[-1] == "t" else 0.3) for x in f(forms))
    if parts[3]:
        yield parts[3], 0.2
    for x in nouns:
        yield x, 0.3 if x[:2] == "ha" else 0.5
        if x[:2] == "ha" and x[-1] == "a":
            yield from ((x[:-1] + e, 0.3) for e in ("at", "ot"))
        if x[-1] not in "at":
            yield from ((x + "im", 0.5), (x + "E", 0.7))


# --------------------------------------------------------------------------- the lists, by spelling

def _names(entry: str):
    """Every form of a noun or adjective."""
    b, _, s = entry.partition("/")
    yield b, 0.0
    if not s:
        if not b.endswith("ut"):
            return
        s = b[:-1] + "y"
    if b[-1] == "i" and len(b) > 3:
        yield from ((s + e, 0.2) for e in ("it", "iyim", "iyot", "im"))
        yield s + "iyut", 0.4
        return
    if s.endswith("uy") and b.endswith("ut"):
        yield s + "ot", 0.1
    fem = b[-1] == "a"
    yield from ((s + e, 0.5 if fem and e == "im" else 0.2) for e in ("im", "ot"))
    yield from ((s + e, 0.3 if fem or e != "at" else 0.6) for e in ("a", "at", "E"))
    if fem:
        yield from ((s + "at" + e, 0.5) for e in ("o", "a", "am", "an", "enu", "i", "xem", "xA"))
    elif b.endswith("ut"):
        yield from ((b + e, 0.5) for e in ("o", "a", "am", "enu", "i"))
    else:
        m = re.fullmatch("([^aeiou])e([^aeiou])e([^aeiou`H'y])", b)      # sefer: sifro, melex: malko
        for t in [m[1] + x + m[2] + m[3].translate(_HARD) for x in "ia"] if m else [s]:
            yield from ((t + e, 0.5) for e in ("o", "am", "an", "enu", "i", "it", "xem", "xA", "ex", "et"))
    yield from ((s + e, 0.6) for e in ("av", "eha", "Ehem", "Ehen", "Enu", "exA", "Exem", "otav", "oteha", "otEhem", "otEnu"))


@functools.lru_cache(maxsize=1)
def _tables():
    small: dict[str, list[str]] = {}
    exact: dict[str, list[str]] = {}
    for line in T.SMALL.split() + T.FOREIGN.split():
        w, _, r = line.partition("=")
        exact.setdefault(_strip(w), []).extend(r.split(","))
        small.setdefault(_key(w), []).extend(r.split(","))
    words: dict[str, dict[str, float]] = {}

    def add(v: str, cost: float) -> None:
        d = words.setdefault(spelled(v), {})
        v = v.replace("A", "a")
        d[v] = min(cost, d.get(v, 9.0))
        for m in re.finditer("(?<=[^aeiouIOUEy])i(?=[^aeiouIOUEy](.?))", v):    # an i that is often not written: mixtav, higia`
            d = words.setdefault(spelled(v[: m.start()] + "I" + v[m.end():]), {})
            c = cost if v[:2] in ("hi", "ni", "mi") and not m.start() > 1 or m[1] and m[1] not in _V else cost + 0.4
            d[v] = min(c, d.get(v, 9.0))
    for e in dict.fromkeys(T.NAMES.split()):
        for v, c in _names(e):
            add(v, c)
    for e in dict.fromkeys(T.VERBS.split()):
        for v, c in _verb(e):
            add(v, c)
    return exact, small, words


def _strip(w: str) -> str:
    return w.replace("׳", "'").replace("״", '"').replace("’", "'").replace("”", '"')


# --------------------------------------------------------------------------- taking words apart

# Vowels that are not known: 1 a (or e, i), 2 e (or a), 3 o (or u), 4 e (or a) of a prefix, 5 u (or o), 6 i (or e),
# 7 a, e, i, o or nothing, 8 a (or e), 9 e or nothing. B K P: b or v, k or x, p or f.
_OPEN = {"1": "aei", "2": "ea", "3": "ou", "4": "ea", "5": "uo", "6": "ie", "7": "aeio-", "8": "ae", "9": "e-"}
_PRE = [("w", "ve"), ("$", "$e"), ("k$", "k$e"), ("m$", "mi$e"), ("lk$", "lexe$e"), ("h", "ha"), ("b", "b4"), ("l", "l4"), ("k", "k4"), ("m", "m6"), ("mh", "meha")]


def _prefixes(s: str):
    """(sounds, rest, cost) for the small words that can be written before a word."""
    stack = [("", s, 0.0, 0)]
    order = {"w": 1, "$": 2, "k$": 2, "m$": 2, "lk$": 2, "h": 4, "b": 3, "l": 3, "k": 3, "m": 3, "mh": 4}
    while stack:
        pre, r, c, last = stack.pop()
        yield pre, r, c
        for x, v in _PRE:
            if order[x] > last and r.startswith(x) and len(r) > len(x) + 1:
                stack.append((pre + v, r[len(x):], c + (0.25 if x in "wh$" else 0.4), order[x]))


def _join(pre: str, v: str) -> str:
    if pre and v[0] in "bkp":
        return pre + (v[0] if pre.endswith("ha") else v[0].upper()) + v[1:]
    return pre + v


@functools.lru_cache(maxsize=20000)
def _readings(s: str, full: str = "") -> tuple[tuple[float, str], ...]:
    _, small, words = _tables()
    out: dict[str, float] = {}
    for pre, r, c in _prefixes(s):
        found = [(v, k) for v, k in words.get(r, {}).items()]
        tail = next((full[j:] for j in range(len(full)) if _once(full[j:]) == r), "") if found and len(full) > len(s) or "y" in r or "w" in r else ""
        if r in small and len(r) > 1:
            found += [(v, 0.2 * k) for k, v in enumerate(small[r])]
        if pre and len(r) < 3 and r not in small:
            c += 0.4
        for v, k in found:
            if tail:
                k += _fit(v, tail)
            x = _join(pre, v)
            if pre.endswith("ha") and (v[-1] == "E" or v in ("bEt", "dvar", "$nat", "`et")):       # bound forms take no article
                k += 0.6
            out[x] = min(out.get(x, 99.0), c + k)
    if not out:
        for x, c in _guess(full or s):
            out[x] = c
    return tuple(sorted(((c, v) for v, c in out.items())))[:8]


# --------------------------------------------------------------------------- words that are in no list

_K = "(ww|[^wy])"
_SHAPES = [(re.compile("^" + a.replace("C", _K) + "$"), b) for a, b in (x.split("=") for x in """
htCCCwt=hit1a23ut htCCCw=hit1a23u htCCCty=hit1a2a3ti htCCC=hit1a2e3 mtCCCym=mit1a23im mtCCCt=mit1a2e3et mtCCC=mit1a2e3 ytCCC=yit1a2e3 ytCCCw=yit1a23u lhtCCC=lehit1a2e3
nCCC=ni12a3 nCCCw=ni12e3u nCCCh=ni12e3a nCCCym=ni12a3im nCCCt=ni12e3et nCCCwt=ni12a3ot mwCCC=mu12a3 mwCCCym=mu12a3im mwCCCt=mu12e3et mwCCCwt=mu12a3ot hwCCC=hu12a3 hwCCCw=hu12e3u hwCCCh=hu12e3a
mCwCCym=me1u2a3im mCwCCt=me1u2e3et mCwCCwt=me1u2a3ot mCCCCym=me12a34im mCCCCt=me12a3e4et mCCCCwt=me12a34ot
hCCCh=ha12a3a hCCCt=ha12a3at hCCCwt=ha12a3ot hCCyC=hi12i3 mCCyC=ma12i3 mCCyCym=ma12i3im mCCyCh=ma12i3a yCCyC=ya12i3 lhCCyC=leha12i3 lCCwC=li12o3 yCCwC=yi12o3 tCCwC=ti12o3
mCCCh=mi12a3a mCCCt=mi12e3et mCCCym=mi12a3im mCCCwt=mi12a3ot mCwCC=me1u2a3 mCCC=me1a2e3 lCCC=le1a2e3 yCCC=ye1a2e3 tCCwCh=ti12o3et tCCyC=ta12i3
CyCwC=1i2u3 CyCwCym=1i2u3im CwCC=1o2e3 CwCCt=1o2e3et CwCCym=1o23im CwCCwt=1o23ot CCyCh=12i3a CCyCt=12i3at CCyCwt=12i3ot CCwCh=12u3a CCwCym=12u3im CCwCwt=12u3ot CCwCt=12u3at
CCyC=1a2i3 CCwC=1a2u3 CCCwt=1a23ut CCCwn=1i23on CCCym=12a3im CCCh=1a23a CyCC=1i2e3 CyCwn=1i2on CwCh=1o2a CyCh=1i2a CCh=1a2a
CCC=1#22#73 CC=1#12
""".split())]
_TAILS = [("wtyw", "otav"), ("wtyh", "oteha"), ("wtyhm", "otEhem"), ("yhm", "Ehem"), ("yhn", "Ehen"), ("ynw", "Enu"), ("yw", "av"), ("yywt", "iyot"), ("yym", "iyim"), ("ywt", "iyot"), ("yh", "ya"), ("ym", "im"), ("wt", "ot"), ("yt", "it"), ("y", "i"), ("h", "a"), ("t", "et"), ("w", "5"), ("ny", "ani"), ("nyt", "anit"), ("wn", "on"), ("", "")]


def _fill(v: str) -> str:
    """b k p are hard at the start and after a consonant, soft after a vowel; both are accepted in a guess."""
    v = re.sub("ww", "v", v)
    v = re.sub("([iueo356])([H`])$", r"\1a\2", v)                  # an a before a last guttural
    v = re.sub(r"^((?:ve|\$e|ha|[blk]4|m6|lexe\$e|k\$e)*)(['`H])(?=[^aeiou0-9])", r"\1\2a", v)
    v = re.sub(r"^((?:ve|\$e|ha)*)([^aeiou0-9])(?=[^aeiou0-9])", r"\g<1>\g<2>9", v)
    out = ""
    for i, c in enumerate(v):
        out += c.upper() if c in "bkp" and i and (v[i - 1] in _V or v[i - 1] in _OPEN) else c
    return out


def _by_letters(s: str) -> str:
    s = re.sub("yy", "Y", re.sub("ww", "v", s))
    out, n = "", len(s)
    for i, c in enumerate(s):
        if c == "Y":
            out += "y6" if i + 1 < n and s[i + 1] in "mt" else "y"
            continue
        nxt, prev = s[i + 1: i + 2], out[-1:]
        if c in "wy" and i and prev not in _V and prev not in _OPEN and not (nxt and nxt in "'hw" and i + 2 == n and c == "y"):
            out += "3" if c == "w" else "6"
        elif c == "w" and i == 0 or c == "w" and i:
            out += "v" if i == 0 or prev in "aeio" else "3"
        elif c == "h" and i == n - 1 and i:
            out += "" if prev in _V or prev in _OPEN else "a"
        elif c == "'" and i and prev not in _V:
            out += "a" if not (nxt and nxt in "wy") else "'"
        else:
            out += c
            if nxt and nxt not in "wy" and not (nxt in "h'" and i + 2 == n):
                out += "1" if i == 0 and n > 2 else "7"
    return out


def _guess(s: str) -> list[tuple[str, float]]:
    out = []
    cuts = [("", s, 0.0)] + [(p, r, c) for p, r, c in _prefixes(s) if p and len(r) > 2]
    for pre, r, c in cuts[:3]:
        for a, b in [("", "")] + _TAILS:
            x = r[: len(r) - len(a)]
            if not r.endswith(a) or len(x) < 2 + bool(a) or a and x[-1] in "wy":
                continue
            for rx, form in _SHAPES:
                m = rx.match(x)
                if m and not (len(m.groups()) == 2 and (a or pre)):
                    v = re.sub(r"#(\d)|(\d)", lambda k: {"1": "8", "2": "2", "7": "7"}[k[1]] if k[1] else m[int(k[2])], form)
                    if a and form.startswith("1#2"):
                        v = m[1] + "7" + m[2] + "7" + m[3]
                    return [(_fill(pre + v + b), 5.0)]
    return [(_fill(_by_letters(s)), 9.0)]


# --------------------------------------------------------------------------- points

_POINT = {"\u05b0": "", "\u05b1": "e", "\u05b2": "a", "\u05b3": "o", "\u05b4": "i", "\u05b5": "e", "\u05b6": "e", "\u05b7": "a", "\u05b8": "a", "\u05b9": "o", "\u05ba": "o", "\u05bb": "u", "\u05c7": "o"}
_DAGESH, _SIN = "\u05bc", "\u05c2"


def _pointed(word: str) -> str | None:
    """The sounds as the points have them, or None for a word without points."""
    cells: list[list] = []
    for ch in unicodedata.normalize("NFKD", word):
        if ch in _PLAIN:
            cells.append([_PLAIN[ch], None, False, False])
        elif cells and ch in _POINT:
            cells[-1][1] = ch
        elif cells and ch == _DAGESH:
            cells[-1][2] = True
        elif cells and ch == _SIN:
            cells[-1][3] = True
        elif cells and ch in "'׳’" and cells[-1][0] in "gzc":
            cells[-1][0] = {"g": "j", "z": "J", "c": "C"}[cells[-1][0]]
    if not any(c[1] or c[2] for c in cells):
        return None
    out, n = "", len(cells)
    for i, (c, p, dot, sin) in enumerate(cells):
        v = _POINT.get(p, "")
        after = cells[i + 1] if i + 1 < n else None
        bare = i and cells[i - 1][1] in (None, "\u05b0") and not out[-1:] in _V
        if c == "w" and dot and not p and (bare or i == 0):         # shuruk
            out += "u"
            continue
        if c == "w" and v == "o" and (bare or not i):               # holam on the vav
            out += "o"
            continue
        if c == "w" and not p and out[-1:] == "o":
            continue
        if c == "y" and not p and not dot and i and out[-1:] in ("i", "e"):
            continue
        if c == "h" and i == n - 1 and not dot:
            continue
        if c == "$" and sin:
            c = "S"
        if c in "bkp" and not dot:
            c = c.translate(_SOFT)
        if i == n - 1 and c in "H`" and p == "\u05b7" or i == n - 1 and c == "h" and p == "\u05b7":
            out += "a" + c                                          # the a before a last guttural
            continue
        out += c + v
        if p == "\u05b0" and after:                                 # shva: said at the start before m n l r y and between like sounds
            start = i == 0 and (c in "mnlryv" or after[0] in "'`h")
            two = i and cells[i - 1][1] == "\u05b0"
            if start or two or c == after[0].translate(_SOFT) or i and dot and c not in "bkpt":
                out += "e"
            elif i == 0:
                out += "9"
    return out


# --------------------------------------------------------------------------- sounds

_IPA = {"b": "b", "v": "v", "w": "v", "g": "g", "d": "d", "h": "h", "z": "z", "H": "χ", "x": "χ", "T": "t", "t": "t", "y": "j", "k": "k", "q": "k", "l": "l", "m": "m", "n": "n",
        "s": "s", "S": "s", "p": "p", "f": "f", "c": "ts", "r": "ʁ", "$": "ʃ", "j": "dʒ", "J": "ʒ", "C": "tʃ", "B": "b", "K": "k", "P": "p"}
_TWO = {"B": "v", "K": "χ", "P": "f"}
OFTEN = C.P_COMMON
ALSO: dict[str, tuple[str, ...]] = {
    "χ": ("x",), "ʁ": ("r", "ɾ"), "h": ("",), "a": ("ɐ", "ɑ", "ʌ"), "e": ("ɛ",), "o": ("ɔ",), "i": ("ɪ",), "u": ("ʊ",),
}
Slot = tuple[str, dict]


def _slot(ipa: str) -> Slot:
    return ipa, {a: OFTEN for a in ALSO.get(ipa, ())}


def _sounds(v: str) -> list[Slot]:
    out: list[Slot] = []
    for i, c in enumerate(v):
        if c in "'`":
            continue
        if c in _IPA:
            s = _slot(_IPA[c])
            if c in _TWO:
                s[1].update(_slot(_TWO[c])[1] | {_TWO[c]: OFTEN})
            if c == "y" and v[i - 1: i] in ("i", "E") and v[i + 1: i + 2]:
                s[1][""] = OFTEN
            out.append(s)
        elif c in _OPEN:
            qs = _OPEN[c]
            alts: dict[str, float] = {}
            for q in qs:
                alts |= {"": OFTEN} if q == "-" else {q: OFTEN} | _slot(q)[1]
            alts.pop(qs[0], None)
            out.append((qs[0], alts))
        else:
            out.append(_slot({"I": "i", "O": "o", "U": "u", "E": "e"}.get(c, c)))
    return out


_NAMES = dict(zip("abcdefghijklmnopqrstuvwxyz", "'Ey bi si di 'i 'ef ji 'EC 'ay jEy qEy 'el 'em 'en 'o pi qyu 'ar 'es Ti yu vi dabelyu 'eqs vay zi".split()))
_LATIN = dict(zip("abcdefghijklmnopqrstuvwxyz", "a b q d e f g h i j q l m n o p q r s T u v v qs i z".split()))


class Hebrew(RuleG2P):
    lang = "he"
    decimal_comma = False
    COUNT = ("0 אפס;1 (אחת|אחד);2 (שתיים|שניים|שני|שתי);3 (שלוש|שלושה);4 (ארבע|ארבעה);5 (חמש|חמישה);6 (שש|שישה);7 (שבע|שבעה);8 שמונה;9 (תשע|תשעה);10 (עשר|עשרה);"
             "11 (אחת עשרה|אחד עשר);12 (שתים עשרה|שנים עשר);13 (שלוש עשרה|שלושה עשר);14 (ארבע עשרה|ארבעה עשר);15 (חמש עשרה|חמישה עשר);16 (שש עשרה|שישה עשר);"
             "17 (שבע עשרה|שבעה עשר);18 (שמונה עשרה|שמונה עשר);19 (תשע עשרה|תשעה עשר);20 עשרים, עשרים ו>;30 שלושים, שלושים ו>;40 ארבעים, ארבעים ו>;50 חמישים, חמישים ו>;"
             "60 שישים, שישים ו>;70 שבעים, שבעים ו>;80 שמונים, שמונים ו>;90 תשעים, תשעים ו>;100 (מאה|מאה), מאה (|ו)>;200 מאתיים, מאתיים (|ו)>;300 < מאות, < מאות (|ו)>;"
             "1000 אלף, אלף (|ו)>;2000 אלפיים, אלפיים (|ו)>;3000 שלושת אלפים, שלושת אלפים (|ו)>;4000 ארבעת אלפים, ארבעת אלפים (|ו)>;5000 חמשת אלפים, חמשת אלפים (|ו)>;"
             "6000 ששת אלפים, ששת אלפים (|ו)>;7000 שבעת אלפים, שבעת אלפים (|ו)>;8000 שמונת אלפים, שמונת אלפים (|ו)>;9000 תשעת אלפים, תשעת אלפים (|ו)>;"
             "10000 עשרת אלפים, עשרת אלפים (|ו)>;11000 < אלף, < אלף (|ו)>;1000000 מיליון, מיליון (|ו)>;2000000 < מיליון, < מיליון (|ו)>;1000000000 מיליארד, מיליארד (|ו)>;"
             "2000000000 < מיליארד, < מיליארד (|ו)>")
    POINT = "נקודה"
    SIGN = {"%": "אחוז", "°": "מעלות", "°C": "מעלות צלזיוס", "°F": "מעלות פרנהייט", "$": "דולר", "€": "אירו", "£": "פאונד", "₪": "שקלים", "&": "ו", "+": "פלוס", "=": "שווה"}
    UNIT = {"ק״מ": "קילומטר", "קמ": "קילומטר", "ס״מ": "סנטימטר", "מ״מ": "מילימטר", "מ'": "מטר", "מ": "מטר", "ק״ג": "קילוגרם", "קג": "קילוגרם", "ג'": "גרם", "קמ״ש": "קילומטר לשעה",
            "קמש": "קילומטר לשעה", "km": "קילומטר", "m": "מטר", "cm": "סנטימטר", "mm": "מילימטר", "kg": "קילוגרם", "g": "גרם"}
    SHORT = {"וכו'": "וכולי", "וכו": "וכולי", "וגו'": "וגומר", "עמ'": "עמוד", "מס'": "מספר", "רח'": "רחוב", "ע\"י": "על ידי", "עי": "על ידי", "ע\"פ": "על פי", "בע\"מ": "בעירבון מוגבל",
             "לפנה\"ס": "לפני הספירה", "לפנהס": "לפני הספירה", "חז\"ל": "חזל", "שד'": "שדרות", "ר'": "רבי"}

    def _tokens(self, text):
        text = re.sub('(?<=[א-ת])["”“](?=[א-ת])', "״", text)         # the mark inside a short form keeps it one word
        split = lambda s: [p for p in re.split(r"[\s-]+", s) if p]
        return [(t, s, split(self.SHORT[k]) if (k := _strip(text[s[0]: s[1] + (text[s[1]: s[1] + 1] == "׳")])) in self.SHORT else ws)
                for t, s, ws in super()._tokens(text)]

    def readings(self, word: str, before: str = "", after: str = "") -> list[str]:
        """The likeliest readings in the letters of _he_words.py."""
        exact, small, _ = _tables()
        w = _strip(word)
        if w == "עשרה" and before in ("אחת", "שתים", "שתיים", "שלוש", "ארבע", "חמש", "שש", "שבע", "שמונה", "תשע"):
            return ["`esre"]
        if w in exact:
            return exact[w][:3]
        v = _pointed(w)
        if v is not None:
            return [v]
        for pre, r, _ in _prefixes(_raw(w)) if re.search("[\"']", w) else ():
            if pre:
                k = len(w) - len(r)
                if w[k:] in exact:
                    return [_join(pre, x) for x in exact[w[k:]][:2]]
        s = _key(w)
        if not s:
            x = [c for c in unicodedata.normalize("NFD", w) if c in _NAMES]
            return [] if not x else ["".join(_NAMES[c] for c in x)] if len(x) < 4 else ["".join(_LATIN[c] for c in x)]
        if '"' in w and len(s) > 1:                                 # an abbreviation, read as a word with a
            return ["a".join(s)]
        if len(s) == 1 and s in small:
            return small[s][:2]
        ways = _readings(s, _letters(w))
        out = [v for c, v in ways if c < ways[0][0] + MARGIN][:3]
        if re.search("[גזצץ]'", w) and ways[0][0] >= 5:
            hard = {"g": "j", "z": "J", "c": "C"}
            marks = [m.start() for m in re.finditer("'", w)]
            k = len(_key(w[: marks[0]]))
            g = _by_letters(s)
            n = 0
            for i, c in enumerate(g):
                n += c in _CONS or c in "36"
                if n == k:
                    return [_fill(g[:i] + hard.get(c, c) + g[i + 1:])]
        return out

    def slots(self, word: str, before: str, after: str) -> list[list[Slot]]:
        return [x for x in (_sounds(v) for v in self.readings(word, before, after) if v) if x]

    def say(self, word: str, before: str = "", after: str = "") -> list[str]:
        return ["".join(f"({x})" if "" in a else x for x, a in s) for s in self.slots(word, before, after)]

    @functools.lru_cache(maxsize=20000)
    def _slots(self, word: str, before: str, after: str):
        return self.slots(word, before, after)

    def _word(self, parts, shown, span, before, after, dropped):
        out = None
        for k, p in enumerate(parts):
            ways = self._slots(p, parts[k - 1] if k else before, parts[k + 1] if k + 1 < len(parts) else after)
            if not ways:
                return None
            w = word_from_ipa("".join(x if len(x) < 2 else x[0] + "͡" + x[1:] for x, _ in ways[0]), shown, span, dotted=False, stress=False, dropped=dropped)
            for q, (_, alts) in zip(w.phones, ways[0]):
                for a, pr in alts.items():
                    q.add_alt(a, pr)
            for v in ways[1:]:
                C.add_word_variant(w, [x for x, _ in v], C.P_COMMON)
            if out is None:
                out = w
            else:
                k = len(out.phones)
                out.phones += w.phones
                out.syls += [(a + k, b + k, s) for a, b, s in w.syls]
        return out


MARGIN = 0.15           # readings this close to the likeliest are accepted too


def _raw(w: str) -> str:
    """The word letter by letter, so that places in it can be counted."""
    return "".join(_PLAIN.get(ch, ch) for ch in w)


def build() -> Hebrew:
    return Hebrew()
