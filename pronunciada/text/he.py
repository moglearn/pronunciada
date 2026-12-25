"""Modern Hebrew as spoken in Israel (the general accent): א and ע are not said, ר is a uvular ʁ, ח and כ are both χ.

Vowels are normally not written, except by the letters ו and י. Text with its points is read from the points. Other words are
looked up in data/lex/he.tsv.gz (made by scripts/build_he_lexicon.py), whole or after taking off the small words written onto
them (ו ש ה ב ל כ מ).

Sounds are written with one letter each: x for ח and כ, c ts, $ sh, j J C for the foreign sounds of ג׳ ז׳ צ׳. Capitals are places where
people differ, both ways accepted: B K P after a small word (bekfar or bexfar), I for i or e (bitkufa or betkufa), A for e or a.
"""
from __future__ import annotations

import functools
import re
import unicodedata

from . import _eu_common as C
from . import _he_words as T
from . import _loan as L
from ._rules import RuleG2P
from .generic import word_from_ipa

# --------------------------------------------------------------------------- points

_PLAIN = dict(zip("אבגדהוזחטיכךלמםנןסעפףצץקרשת", "'bgdhwzHTykklmmnns`ppccqr$t"))
_POINT = {"\u05b0": "", "\u05b1": "e", "\u05b2": "a", "\u05b3": "o", "\u05b4": "i", "\u05b5": "e", "\u05b6": "e", "\u05b7": "a", "\u05b8": "a", "\u05b9": "o", "\u05ba": "o",
          "\u05bb": "u", "\u05c7": "o"}
_SHVA, _HIRIQ, _TSERE, _SEGOL, _PATAH, _QAMATS, _QUBUTS, _DAGESH, _SIN = "\u05b0", "\u05b4", "\u05b5", "\u05b6", "\u05b7", "\u05b8", "\u05bb", "\u05bc", "\u05c2"
_SOFT, _HARD = str.maketrans("bkp", "vxf"), str.maketrans("vxf", "bkp")
_V = frozenset("aeiou")
_SAID = str.maketrans({"'": "", "`": "", "H": "x", "T": "t", "q": "k", "S": "s", "w": "v"})


def _cells(word: str) -> list[list]:
    """[letter, vowel point, dagesh, sin, a silent ו follows, its place among the letters] for every letter that is not silent. "*" after a
    letter marks one that is written only because the text has no points; the word list is made from such text."""
    cells: list[list] = []
    place = -1
    for ch in unicodedata.normalize("NFKD", word):
        if ch in _PLAIN:
            place += 1
            cells.append([_PLAIN[ch], None, False, False, False, place])
        elif not cells:
            continue
        elif ch in _POINT:
            cells[-1][1] = ch
        elif ch == _DAGESH:
            cells[-1][2] = True
        elif ch == _SIN:
            cells[-1][3] = True
        elif ch == "*":
            last = cells.pop()
            if cells and last[0] == "w":
                cells[-1][4] = True
        elif ch in "'׳’" and cells[-1][0] in "gzc":
            cells[-1][0] = {"g": "j", "z": "J", "c": "C"}[cells[-1][0]]
    return cells


def _starts(cells: list[list]) -> list[int]:
    """The places where the word and the small words written onto it begin."""
    out, i = [0], 0
    while i + 2 < len(cells):
        (x, p, dot), (y, q, hard) = cells[i][:3], cells[i + 1][:3]
        strong = hard or y in "'`hHr"
        if not (x == "w" and i == 0 and (dot or p in (_SHVA, _PATAH, _QAMATS, _HIRIQ)) or x == "$" and p == _SEGOL and strong
                or x == "k" and p == _SHVA and y == "$" and q == _SEGOL or x in "hbkl" and (p in (_QAMATS, _SEGOL) and strong or p == _PATAH and hard)
                or x == "m" and (p == _HIRIQ and hard or p == _TSERE and strong) or x in "bkl" and p == _SHVA):
            break
        i += 1
        out.append(i)
    return out


def pieces(cells: list[list], small=None) -> list[str]:
    """What each letter of a pointed word sounds like."""
    starts, n, out = _starts(cells), len(cells), []
    for i, (c, p, dot, sin, *_) in enumerate(cells):
        v = _POINT.get(p, "")
        after = cells[i + 1] if i + 1 < n else None
        last = "".join(out)[-1:]
        bare = i > 0 and cells[i - 1][1] is None and last not in _V
        final = i == n - 1
        if c == "w" and dot and not p and (bare or i == 0):         # shuruk
            out.append("u")
        elif c == "w" and v == "o" and bare:                        # holam on the vav
            out.append("o")
        elif c == "w" and v == "o" and not dot and _POINT.get(cells[i - 1][1] if i else None) == "o":      # marked twice
            out.append("")
        elif c == "w" and not p and not dot and (last in ("o", "u") or after and after[0] == "w"):
            out.append("")
        elif c == "y" and not p and not dot and not (after and after[0] == "w" and (after[2] or _POINT.get(after[1]) == "o")) \
                and (last in ("i", "e") or last == "a" and after and after[0] == "w" and i == n - 2):       # panav
            out.append("")
        elif final and c in "'h" and not v:
            out.append("")
        elif final and p == _PATAH and c in "H`h" and last in _V:   # the a before a last guttural
            out.append("a" + c.replace("h", ""))
        else:
            if c in "`'" and p in ("\u05b3", "\u05b2", _PATAH) and i and cells[i - 1][0] in "hmynt" and cells[i - 1][4] and last in ("o", "u"):
                out[-1], v = out[-1][:-1] + "u", "a"                # hu`avar, mu`amad
            if i in starts and i and cells[i - 1][0] in "bkl" and cells[i - 1][1] == _SHVA and last == "e" and c in "bkp" and not _to_do(cells, i):
                c = c.upper()
            elif c in "bkp" and not dot:
                c = c.translate(_SOFT)
            elif c == "$" and sin:
                c = "S"
            if p == _SHVA and after and _said_shva(cells, i, i in starts, small):
                v = "e"
            out.append(c + v)
    return [x.translate(_SAID) for x in out]


def _to_do(cells: list[list], i: int) -> bool:
    """Whether the word from place i on is a verb after le- (levaker, lefarsem), always with a soft letter."""
    return cells[i - 1][0] == "l" and cells[i][1] == _PATAH and len(cells) > i + 2 and _TSERE in (cells[i + 1][1], cells[i + 2][1] if cells[i + 1][1] == _SHVA else None)


def _said_shva(cells: list[list], i: int, start: bool, small) -> bool:
    """Whether a shva is an e."""
    c, after = cells[i][0], cells[i + 1]
    if start:
        return c in "mnlryw" or after[0] in "'`h" \
            or c in "bk" and small is not None and small(i) and not (c == "k" and after[0] == "$" and after[1] == _SEGOL) \
            or c == "t" and after[1] in (_PATAH, _QUBUTS) and i + 2 < len(cells) and cells[i + 2][2] and cells[i + 2][0] != "w"      # tedaber
    second = cells[i - 1][1] == _SHVA and after[1] != _SHVA and not (i > 1 and cells[i - 2][1] == _SHVA)
    return second or c == after[0]


def _once(v: str) -> str:
    """A doubled consonant is one sound."""
    return re.sub(r"([^aeiou])\1", r"\1", v)


def from_points(word: str, small=None) -> str:
    """The sounds of a pointed word. small(i) tells whether the ב or כ with a shva at place i is the small word (be-, ke-) or a part of the
    word (brit); the first is said with an e, and a ב כ פ after it hard or soft."""
    return _once("".join(pieces(_cells(word), small)))


def has_points(word: str) -> bool:
    return any("\u05b0" <= ch <= "\u05bc" or ch == "\u05c7" for ch in unicodedata.normalize("NFKD", word))


# --------------------------------------------------------------------------- looking words up

def _plain(word: str) -> str:
    """The spelling words are listed by: no points, plain marks."""
    word = word.replace("׳", "'").replace("״", '"').replace("’", "'").replace("”", '"').replace("“", '"')
    return "".join(ch for ch in unicodedata.normalize("NFKD", word) if ch in _PLAIN or ch in "'\"")


@functools.lru_cache(maxsize=1)
def _own() -> dict[str, list[str]]:
    return {w: r.replace("_", " ").split(",") for w, _, r in (x.partition("=") for x in (T.SMALL + T.SHORT).split())}


@functools.lru_cache(maxsize=1)
def _lex():
    return C.load_lexicon("he.tsv.gz")[0]


def _listed(w: str) -> list[str]:
    """The readings of a spelling in the list, the most common first."""
    return [x for x in (_lex().get(w) or "").split("|") if x]


def _known(w: str) -> list[str]:
    """The same with the words read by hand, which come first."""
    return _own().get(w) or _listed(w)


@functools.lru_cache(maxsize=20000)
def _readings(w: str) -> list[str]:
    """The readings of any spelling."""
    return _known(w) or _known(w.rstrip("'")) or _taken_apart(w) or _guess(w)


_PRE = ("ו", "ש", "כש", "מש", "לכש", "ה", "ב", "ל", "כ", "מ")


def _taken_apart(w: str, depth: int = 0) -> list[str]:
    """Readings of a word that is listed only without the small words before it."""
    for p in _PRE:
        rest = w[len(p):]
        if not w.startswith(p) or len(rest) < 2 + (p not in ("ו", "ש", "ה") and rest not in _own()):
            continue
        found = _known(rest) or (_taken_apart(rest, depth + 1) if depth < 2 else [])
        if found:
            return [y for x in found for y in _joined(p, rest, x)]
    return []


def _joined(p: str, rest: str, x: str) -> list[str]:
    if p == "ו":
        soft = x[0].translate(_SOFT) + x[1:]
        return ["ve" + x, "u" + soft] if rest[0] in "במפ" or x[0] not in "yaeiou" and x[1:2] not in _V else ["ve" + x]
    if p in ("ש", "כש", "מש", "לכש", "ה"):
        return [{"ש": "$e", "כש": "k$e", "מש": "mi$e", "לכש": "lix$e", "ה": "ha"}[p] + x]
    if p == "מ":
        return [("me" if rest[0] in "אהחער" else "mi") + x]
    return [{"ב": "b", "ל": "l", "כ": "k"}[p] + "A" + (x[0].upper() if x[0] in "bkp" else x[0]) + x[1:]]


# --------------------------------------------------------------------------- words that are not listed

CONTEXTS = 9


def context(w: str, i: int, before: str) -> list[str]:
    """What decides how letter i of a word sounds, from the most telling to the least: the letters around it and what was said before it
    (0 nothing, v a vowel, c one consonant, d two)."""
    x = "##" + w + "###"
    j = i + 2
    a, b, c, r = x[j - 2], x[j - 1], x[j], x[j + 1: j + 4]
    q = "0" if not before else "v" if before[-1] in _V else "c" if len(before) < 2 or before[-2] in _V else "d"
    return [f"{q}{a}{b}<{c}>{r}", f"{q}{a}{b}<{c}>{r[:2]}", f"{q}{b}<{c}>{r[:2]}", f"{q}<{c}>{r}", f"{q}<{c}>{r[:2]}", f"{q}{b}<{c}>{r[:1]}", f"{q}<{c}>{r[:1]}",
            f"{q}{b}<{c}>", f"{q}<{c}>"]


@functools.lru_cache(maxsize=1)
def _letters():
    return C.load_lexicon("he_lts.tsv.gz")[0]


def _guess(w: str) -> list[str]:
    """A word that is not listed, letter by letter."""
    table, out = _letters(), []
    word = w.replace('"', "").replace("'", "")
    marked = {len(w[:m.start()].replace("'", "")) - 1 for m in re.finditer("'", w)}
    for i in range(len(word)):
        x = next((v for k in context(word, i, "".join(out)) if (v := table.get(k)) is not None), "")
        if i in marked:
            x = x.replace({"ג": "g", "ז": "z", "צ": "c", "ץ": "c"}.get(word[i], "#"), {"ג": "j", "ז": "J"}.get(word[i], "C"), 1)
        out.append(x)
    return [v] if (v := re.sub(r"([iou])\1", r"\1", _once("".join(out)))) else []


# --------------------------------------------------------------------------- numbers

_ONES = [("efes",), ("axat", "exad"), ("$tayim", "$nayim"), ("$alo$", "$lo$a"), ("arba", "arbaa"), ("xame$", "xami$a"), ("$e$", "$i$a"), ("$eva", "$iva"),
         ("$mone", "$mona"), ("te$a", "ti$a"), ("eser", "asara")]
_TEEN = ["axat|axad", "$tem|$nem", "$lo$|$alo$|$lo$a", "arba|arbaa", "xame$|xami$a", "$e$|$i$a", "$va|$eva|$iva", "$mone|$mona", "t$a|te$a|ti$a"]
_TENS = ["esrim", "$lo$im", "arbaim", "xami$im", "$i$im", "$ivim", "$monim", "ti$im"]
_HUNDRED = ["mea", "matayim", "$lo$|$alo$", "arba", "xame$", "$e$", "$va|$eva", "$mone", "t$a|te$a"]
_THOUSAND = ["elef", "alpayim", "$lo$et", "arbaat", "xame$et", "$e$et", "$ivat", "$monat", "ti$at", "aseret"]


def _and(part: str, must: bool, before: str = "ve") -> str:
    ways = part.split("|")
    return "|".join([before + w for w in ways] + ([] if must else ways))


def _spoken(n: int) -> list[str]:
    """The words of a number, each as its sounds, with the ways of saying it between "|": both genders, and "and" where some say it."""
    if n <= 10:
        return ["|".join(_ONES[n])]
    if n < 20:
        return [_TEEN[n - 11], "esre|asar"]
    if n < 100:
        return [_TENS[n // 10 - 2]] + ([_and("|".join(_ONES[n % 10]), True)] if n % 10 else [])
    for size, word in ((10**9, "milyard"), (10**6, "milyon"), (1000, "elef")):
        if n >= size:
            k, left = divmod(n, size)
            if size == 1000 and k <= 10:
                out = [_THOUSAND[k - 1]] + (["alafim"] if k > 2 else [])
            else:
                out = ([] if k == 1 else ["$ne"] if k == 2 else _spoken(k)) + [word]
            break
    else:
        k, left = divmod(n, 100)
        out = [_HUNDRED[k - 1]] + (["meot"] if k > 2 else [])
    if left:
        rest = _spoken(left)
        last = len(rest) == 1 or len(rest) == 2 and (left < 20 or left % 100 == 0 or 2000 < left <= 10000 and left % 1000 == 0)
        out += ([_and(rest[0], False)] + rest[1:]) if last else rest
    return out


# --------------------------------------------------------------------------- sounds

_IPA = {"b": "b", "v": "v", "g": "g", "d": "d", "h": "h", "z": "z", "x": "χ", "t": "t", "y": "j", "k": "k", "l": "l", "m": "m", "n": "n",
        "s": "s", "p": "p", "f": "f", "c": "ts", "r": "ʁ", "$": "ʃ", "j": "dʒ", "J": "ʒ", "C": "tʃ", "a": "a", "e": "e", "i": "i", "o": "o", "u": "u"}
_EITHER = {"B": "bv", "K": "kx", "P": "pf", "I": "ie", "A": "ea"}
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
        s = _slot(_IPA[_EITHER.get(c, c)[0]])
        if c in _EITHER:
            other, more = _slot(_IPA[_EITHER[c][1]])
            s[1].update(more | {other: OFTEN})
        if c == "y" and (v[i - 1: i] == "i" and v[i + 1: i + 2] or i == 0 and v[1:2] == "i"):
            s[1][""] = OFTEN
        out.append(s)
    return out


_NAMES = dict(zip("abcdefghijklmnopqrstuvwxyz", "ey bi si di i ef ji eC ay jey key el em en o pi kyu ar es ti yu vi dabelyu eks vay zi".split()))
_BRAND = {"new": "nyu", "york": "york", "youtube": "yutub", "tom": "tom"}
_LATIN = (("sch|sh", "$"), ("tch|ch", "C"), ("th", "t"), ("ph", "f"), ("ck|q|c(?![eiy])", "k"), ("c", "s"), ("x", "ks"), ("oo|ou", "u"), ("ee|ea", "i"), ("w", "v"),
          ("(?<![aeou])y(?![aeiou])", "i"), ("(?<=[^aeiou])e$", ""), (r"([^aeiou])\1", r"\1"))
_ENGLISH = {"ɹ": "r", "l̴": "l", "ɜ˞": "er", "ə˞": "er", "æ": "e", "ʌ": "a", "ə": "e", "ɛ": "e", "ɔ": "o", "ɑ": "a", "ɪ": "i", "ʊ": "u", "eɪ": "ey", "oʊ": "o", "ɔɪ": "oy", "aɪ": "ay",
            "aʊ": "au", "tʃ": "C", "dʒ": "j", "θ": "t", "ð": "d", "ʃ": "$", "ʒ": "J", "ŋ": "n", "w": "v", "ɡ": "g", "ɾ": "t"}


def _foreign(word: str) -> list[str]:
    """A word in Latin letters: an English one as Israelis say it, another one by its letters."""
    parts = [x for x in re.split("[^a-z]+", L.plain(word.lower())) if x]
    if len(parts) != 1:                                             # park-hopper
        v = "".join(_foreign(x)[0] for x in parts)
        return [v] if v else []
    word = parts[0]
    if word in _BRAND:
        return [_BRAND[word]]
    sounds = L.english(word)
    v = "".join(_ENGLISH.get(x, x) for x in sounds or ())
    if v and all(c in _IPA for c in v):
        return [_once(v)]
    for a, b in _LATIN:
        word = re.sub(a, b, word)
    return [word] if word else []


class Hebrew(RuleG2P):
    lang = "he"
    decimal_comma = False
    POINT = "נקודה"
    SIGN = {"%": "אחוזים", "°": "מעלות", "°C": "מעלות צלזיוס", "°F": "מעלות פרנהייט", "$": "דולר", "€": "אירו", "£": "פאונד", "₪": "שקלים", "&": "ו", "+": "פלוס", "=": "שווה"}
    PARTS = {"1/2": "חצי", "1/3": "שליש", "2/3": "שני שליש", "1/4": "רבע", "3/4": "שלושה רבעים"}
    UNIT = {"מ'": "מטר", "מ": "מטר", "קמ": "קילומטר", "קג": "קילוגרם", "ג'": "גרם", "קמש": "קילומטר לשעה",
            "km": "קילומטר", "m": "מטר", "cm": "סנטימטר", "mm": "מילימטר", "kg": "קילוגרם", "g": "גרם"}

    def number(self, digits: str) -> list[str] | None:
        s = re.sub("[\u00a0\u202f ,]", "", digits)
        if re.fullmatch(r"\d{1,3}(\.\d{3}){2,}", s):
            s = s.replace(".", "")
        whole, _, rest = s.partition(".")
        if not whole.isdecimal() or rest and not rest.isdecimal():
            return None
        if len(whole) > 12:
            return ["=" + _spoken(int(d))[0] for d in whole]
        out = _spoken(int(whole))
        if rest:
            out += ["nekuda"] + ["efes"] * (len(rest) - len(rest.lstrip("0")))
            if rest.strip("0"):
                out += [x for d in rest for x in _spoken(int(d))] if len(rest) > 2 else _spoken(int(rest))
        return ["=" + x for x in out]

    def _tokens(self, text):
        # the mark inside a short form keeps it one word; one written twice (""), as in tables, keeps its length
        text = re.sub('(?<=[א-ת])["”“״]{1,2}(?=[א-ת])', lambda m: "״" + "\u034f" * (len(m[0]) - 1), text)
        text = re.sub(r"(?<![\d.])(\d{1,2})\.(\d{1,2})\.(\d{4}|\d{2})(?![\d.]*\d)", r"\1 \2 \3", text)      # a date
        out = []
        for t, span, words in super()._tokens(text):
            t = t.replace("\u034f", "")
            if words and words[0][0] != "=":
                if re.search("[א-ת]", t):
                    words = self._short(_plain(t), text[span[1] - 1: span[1] + 1]) or ([x for x in re.split("[-‐‑]", t) if x] if words == [t] else words)
                elif t.isascii() and t.isalpha() and (len(t) == 1 or t.isupper() and t.lower() not in L.LoanG2P.AS_WORD
                                                      and (len(t) < 4 or not re.search("[AEIOU]", t))):
                    words = ["=" + "".join(_NAMES[c] for c in t.lower())]
            out.append((t, span, words))
        return out

    def _short(self, w: str, end: str) -> list[str] | None:
        """The words a short form stands for, with a small word before it (בארה״ב). end: the last character of the word and the next one."""
        w = w.rstrip("'") + "'" if re.search("['’׳]", end) else w
        if w[-1:] != "'" and '"' not in w:
            return None
        for p in ("", *_PRE):
            full = _own().get(w[len(p):]) if w.startswith(p) else None
            if full:
                first, *rest = full[0].split(" ")
                if rest:
                    return ["=" + "|".join(_joined(p, w[len(p):], first) if p else [first])] + ["=" + x for x in rest]
                return ["=" + "|".join(y for x in full for y in (_joined(p, w[len(p):], x) if p else [x]))]
        return None

    def readings(self, word: str, before: str = "", after: str = "") -> list[str]:
        """The readings of a word in the letters of the list, the usual one first."""
        if word[0] == "=":
            return word[1:].split("|")
        w = _plain(word)
        if not w.strip("'\""):
            return _foreign(word)
        if has_points(word):
            return [from_points(word, lambda i: not (r := _known(w)) or any(x[1:2] == "e" for x in r))]
        out = []
        for x in _readings(w):
            if x[0] == "u" and w[0] == "ו" and len(w) > 2 and w[1] != "ו":            # u- before a cluster and before ב מ פ, or simply ve-
                out += [x, "ve" + x[1:2].translate(_HARD if w[1] in "בכפ" else {}) + x[2:]]
            else:
                out.append(x)
        return list(dict.fromkeys(out))[: self.WAYS]

    def slots(self, word: str, before: str, after: str) -> list[list[Slot]]:
        return [_sounds(v) for v in self.readings(word, before, after) if v]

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
            ways = sorted(ways, key=len, reverse=True)              # the longest first: what another way lacks can be left out of it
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


def build() -> Hebrew:
    return Hebrew()
