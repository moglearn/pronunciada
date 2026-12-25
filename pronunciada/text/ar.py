"""Modern Standard Arabic as read aloud by educated speakers: full consonants, case endings mostly left out, ج as dʒ, ʒ or g.

Short vowels and doubling are normally not written. Text that has its marks is read from the marks. Other words are looked
up in _ar_words.py after taking off the small words written onto them (و ف ب ل ك س ال) and the endings, with the verb forms,
participles and verbal nouns made by rule; a word that is not there gets the vowels its pattern most often has, and where
the pattern leaves a vowel open the other vowels are accepted too. Words are handled in the plain letters of _ar_words.py.
"""
from __future__ import annotations

import functools
import re
import unicodedata

from . import _ar_words as T
from . import _eu_common as C
from . import _loan as L
from ._rules import RuleG2P
from .generic import _syllables, word_from_ipa

# --------------------------------------------------------------------------- letters

_PLAIN = dict(zip("ءأإؤئبتثجحخدذرزسشصضطظعغفقكلمنهويةىپچڤگژکیہە", "'''''btvjHxd*rzs$SDTZEgfqklmnhwypYPCVGJkyhp"))
_PLAIN |= {"آ": "'A", "ا": "A", "ٱ": "A", "ڨ": "G", "ڭ": "G"}
_MARK = {"\u064e": "a", "\u064f": "u", "\u0650": "i", "\u064b": "aN", "\u064c": "uN", "\u064d": "iN", "\u0652": "0", "\u0670": "A"}
_SHADDA = "\u0651"
_SUN = frozenset("tvd*rzs$SDTZln")
_V = frozenset("aiuAIUYeo")
_LONG = {"A": "A", "I": "y", "U": "w", "Y": "Y"}


def _parse(word: str) -> list[list]:
    """[letter, doubled, vowel mark or None ("0": none is said, "-i": not i)] for every letter of the text."""
    out: list[list] = []
    seat = ""
    for ch in unicodedata.normalize("NFKC", word):
        if ch in _PLAIN:
            if ch in "أؤئء" and len(out) > 1 and out[-1][0] not in "AYwy" and not out[-1][2]:
                seat = ch                                           # at the end of a word the seat shows the vowel before it
            else:
                seat = ""
            out += [[c, False, "i" if ch == "إ" else "-i" if ch == "أ" and len(out) < 4 else None] for c in _PLAIN[ch]]
        elif out and ch == _SHADDA:
            out[-1][1] = True
        elif out and ch in _MARK:
            out[-1][2] = _MARK[ch]
        elif ch not in "\u0640\u200c\u200d\u0653\u0654\u0655" and unicodedata.category(ch)[0] == "L":
            return []
    if seat:
        out[-2][2] = {"أ": "a", "ؤ": "u", "ئ": "i", "ء": "0"}[seat]
    return out


def spelled(v: str) -> str:
    """The letters a word given by its sounds is written with."""
    out, last = [], ""
    for i, c in enumerate(v):
        if c in _LONG:
            out.append(_LONG[c])
        elif c == "N":
            if last != "p" and not (last == "'" and out[-2:-1] == ["A"]):
                out.append("A")
        elif c in "aiueo":
            if i == 0:
                out.append("A")
        elif i and v[i - 1] == c:
            continue
        else:
            out.append(c)
        if c not in "aiueo":
            last = c
    return "".join(out)


def _fits(v: str, letters: list[list]) -> tuple[int, str]:
    """How many written marks a reading contradicts, and the reading with the marks put in."""
    k, bad, i, out = 0, 0, 0, ""
    while i < len(v):
        c = v[i]
        if i and (c in "aiueoN" or c in _OPEN):                     # belongs to the letter before
            out += c
            i += 1
            continue
        two = c not in _V and v[i + 1: i + 2] == c
        j = i + 1 + two
        x = v[j: j + 1] if c not in _LONG else ""
        said = {"A": "a", "Y": "a", "I": "i", "U": "u"}.get(x, x if x and x in "aiu" else "?" if x and x in _OPEN else "0")
        _, d, m = letters[k] if k < len(letters) else ("", False, None)
        out += v[i:j]
        if d and not two and k:
            bad += 1
            out += c
        bad += m == "-i" and said == "i"
        if m and m[0] in "aiu0" and x and said != m[0]:
            bad += said != "?"
            if said == "?" or x in "aiu":
                out += m[0].strip("0")
                j += 1
        i, k = j, k + 1
    return bad, out


# --------------------------------------------------------------------------- verbs

def _last(s: str, new: str) -> str:
    k = s.rfind("a")
    return s[:k] + new + s[k + 1:] if k >= 0 else s


def _verb(entry: str) -> dict[str, list[tuple[str, str]]]:
    """The stems of one verb: kind -> [(sounds, "a" active or "p" passive)], and the nouns made from it (kinds N, M).
    Kinds of the past: 0 he, f before -at, p before -U, c before -tu -nA; of the present (after its first letter and
    vowel): 0, s without an ending (after lam), p before -Un, i before -In."""
    past, _, how = entry.partition("~")
    out: dict[str, list] = {}
    put = lambda kind, *f: out.setdefault(kind, []).extend(f)
    two = past[-1] == past[-2] and past[-1] not in _V               # radd
    weak = past[-1] in "YA"                                         # ramY, daEA
    iy = past.endswith("iy")                                        # nasiy
    hollow = len(past) > 2 and past[-2] == "A" and not weak and (len(past) == 3 or past[-3] not in _V) and (
        how != "" or not re.fullmatch(r"(ta)?[^aiuAIUY]A[^aiuAIUY]", past))
    if how[:1] == "y":
        pv, body = how[1], how[2:]
    elif how:
        pv = "a"
        if len(how) == 1 and how in "UIA" or (weak or iy):
            how = how.upper() if not iy else "Y"
            body = past[0] + how + past[2] if len(past) == 3 and past[1] == "A" else past[0] + past[2] + how
        elif two:
            body = past[0] + how + past[-2:]
        elif past[0] == "w" and how in "ia":
            body = past[2] + how + past[4]
        elif past[0] == "'":
            body = past[0] + past[2] + how + past[4:]
        else:
            body = past[0] + past[2:3] + how + past[4:]
    elif past.startswith("ista"):
        pv, body = "a", past[1:]
        body = body[:-2] + "I" + body[-1] if hollow else body[:-3] + "i" + body[-2:] if two else body[:-1] + "I" if weak else _last(body, "i")
    elif past[0] == "i":
        pv, body = "a", past[1:]
        body = body if hollow or two else body[:-1] + "I" if weak else _last(body, "i")
    elif past[:2] == "'a" and not (len(past) > 4 and past[2] == past[3]):
        pv, body = "u", past[2:]
        body = body[:-2] + "I" + body[-1] if hollow else body[:-3] + "i" + body[-2:] if two else body[:-1] + "I" if weak else _last(body, "i")
    elif past[:2] == "ta" and past[3] in _V:
        pv, body = "a", past
    else:
        pv, body = "u", past[:-1] + "I" if weak else _last(past, "i")
    # the past before a consonant
    if hollow:
        v = {"U": "u", "I": "i", "A": "i"}.get(body[-2:-1], "a") if len(past) == 3 else "a"
        short = past[:-2] + v + past[-1]
    elif two:
        short = past[:-1] + ("i" if how == "a" else "a") + past[-1] if len(past) == 4 else _open(past)
    elif weak:
        short = past[:-1] + ("aw" if past[-1] == "A" else "ay")
    else:
        short = past[:-2] + "I" if iy else past
    put("0", (past, "a"))
    put("f", (past[:-1] if weak else past, "a"))
    put("p", (past[:-1] + "aw" if weak else past[:-2] + "U" if iy else past + "U", "a"))
    put("c", (short, "a"))

    def present(pv: str, body: str, voice: str) -> None:
        end = body[-1]
        put("P0", (pv + body, voice))
        cut = body[:-1] if end in "IUYA" else body
        if end in "IUYA":
            put("Ps", (pv + cut + {"I": "i", "U": "u"}.get(end, "a"), voice))
        elif body[-2] in "IUA":
            put("Ps", (pv + body[:-2] + {"I": "i", "U": "u", "A": "a"}[body[-2]] + end, voice))
        put("Pp", (pv + cut + ("aw" if end in "YA" else "U"), voice))
        put("Pi", (pv + cut + ("ay" if end in "YA" else "I"), voice))

    present(pv, body, "a")
    flat = body.replace("i", "a").replace("u", "a").replace("I", "Y" if body[-1] == "I" else "A").replace("U", "Y" if body[-1] == "U" else "A")
    if len(past) == 5 and how and past[0] == "w" and len(body) == 3:
        flat = past[2] + "a" + past[4]
        present("U", flat, "p")
    elif flat[0] == "w" and pv == "a" and flat[1:2] not in _V:
        present("U", flat[1:], "p")
    else:
        present("u", flat, "p")
    # the passive past
    if hollow:
        q = past[:-2].replace("a", "u").replace("i", "u") + "I" + past[-1]
    elif two:
        q = past[0] + "u" + past[2:] if len(past) == 4 else past[:-3].replace("a", "u").replace("i", "u") + ("i" if past[-3] == "a" and (past[:2] == "'a" or past[:3] == "ist") else "u") + past[-2:]
    else:
        root = past[:-1] + "ay" if weak else past
        k = max(root.rfind("a"), root.rfind("i"))
        q = root[:k].replace("a", "u").replace("i", "u").replace("A", "U") + "i" + root[k + 1:]
    put("0", (q, "p"))
    put("f", (q, "p"))
    put("p", (q[:-2] + "U" if q.endswith("iy") else q + "U", "p"))
    # participles and verbal nouns
    if how and entry.split("~")[1][:1] != "y":
        a, z = past[0], past[-1]
        if two:
            put("N", (a + "A" + z + z, ""), ("ma" + a + past[2] + "U" + z, ""))
        elif weak or iy:
            put("N", (a + "A" + past[2] + "I", ""))
        elif hollow:
            put("N", (a + "A'i" + z, ""))
        elif len(past) == 5:
            put("N", (a + "A" + past[2] + "i" + z, ""), ("ma" + a + past[2] + "U" + z, ""))
    elif not how:
        put("N", ("mu" + body, ""), ("mu" + flat, ""))
        b = past
        if b.startswith("ista"):
            put("M", ("isti" + (b[4:-2] + "A" + b[-1] + "ap" if hollow else _open(b[4:], "A") if two else b[4:-1] + "A'" if weak else _last(b[4:], "A")), ""))
        elif b[0] == "i":
            if hollow:
                put("M", (b[:-2] + "iyA" + b[-1], ""))
            elif two:
                put("M", (b[:-3] + "i" + b[-1] + "A" + b[-1], ""))
            else:
                k = b.rfind("a", 0, len(b) - 1)
                put("M", ((b[:k] + "i" + b[k + 1:-1] + "A'") if weak else re.sub(r"a(.+)a(.)$", r"i\1A\2", b), ""))
        elif b[:2] == "'a" and b[2] != b[3]:
            put("M", ("'i" + (b[2:-2] + "A" + b[-1] + "ap" if hollow else _open(b[2:], "A") if two else b[2:-1] + "A'" if weak else _last(b[2:], "A")), ""))
        elif b[:2] == "ta" and b[3] in _V:
            put("M", (b[:-1] + "I" if weak else _last(b, "u"), ""))
        elif b[1] == "A":
            put("M", ("mu" + b[:-1] + "Ap" if weak else "mu" + b + "ap", ""))
        elif len(b) == 6 and b[2] == b[3]:
            put("M", ("ta" + b[0] + b[2] + "I" + b[5], ""), ("ta" + b[0] + b[2] + "I" + b[5] + "At", ""))
        elif weak:
            put("M", ("ta" + b[0] + b[2] + "iyap", ""))
        elif len(b) == 6:
            put("M", (b + "ap", ""))
    return out


def _open(s: str, v: str = "a") -> str:
    """The doubled last consonant of a stem taken apart: Habb -> Hbab, marr -> mrar."""
    if len(s) > 4 and s[-3] == "a" and s[-4] not in _V and s[-5:-4] == "t" and s[0] == "i":
        return s[:-1] + v + s[-1]                                   # iHtall -> iHtalal
    return s[:-3] + s[-2] + v + s[-1]


# --------------------------------------------------------------------------- the lists, by spelling

_FLAT = lambda v: re.sub(r"iy(?![yaiuAIUYN]|$)", "I", re.sub(r"uw(?![waiuAIUYN]|$)", "U", v))


@functools.lru_cache(maxsize=1)
def _tables():
    small: dict[str, list[str]] = {}
    for line in (T.SMALL + T.FOREIGN).split():
        w, eq, r = line.partition("=")
        if eq:
            small.setdefault("".join(c for c, _, _ in _parse(w)), []).extend(r.split(","))
        else:
            for v in line.split(","):
                small.setdefault(spelled(v.split("+")[0]), []).append(v)
    names: dict[str, list[tuple[str, float]]] = {}

    def add(v: str, cost: float) -> None:
        v = re.sub("ataN$", "apaN", _FLAT(v))
        have = names.setdefault(spelled(v.split("+")[0]), [])
        if all(v != h for h, _ in have):
            have.append((v, cost))
    for v in (T.NAMES + T.MORE).split():
        add(v, 0.0)
    past: dict[str, list] = {}
    now: dict[str, list] = {}
    for e in dict.fromkeys(T.VERBS.split()):
        for kind, forms in _verb(e).items():
            for v, voice in forms:
                if kind in "NM":
                    add(v, 0.6)
                    continue
                v = _FLAT(v)
                D, key = (now, spelled(v[1:]) if v[0] != "U" else "w" + spelled(v[1:])) if kind[0] == "P" else (past, spelled(v))
                row = (kind[-1], v, 0.3 + 1.2 * (voice == "p"))
                if row not in D.setdefault(key, []):
                    D[key].append(row)
    return small, names, past, now


# --------------------------------------------------------------------------- taking words apart

_CASE = "uai"
# ending written -> [(sounds, needs a stem in -p, what vowel may follow, cost)]
_SUFFIX = {
    "p": [("ap", "")], "At": [("At", "ui")], "wn": [("Un", "a")], "yn": [("In", "a"), ("ayn", "i")], "An": [("An", "i")],
    "tAn": [("atAn", "i")], "tyn": [("atayn", "i")], "A": [("aN", "")], "y": [("iyy", _CASE), ("I", "")], "yp": [("iyyap", _CASE)],
    "yyn": [("iyyIn", "a"), ("iyyayn", "i")], "ywn": [("iyyUn", "a")], "yAt": [("iyyAt", "ui")], "yA": [("iyyaN", "")], "w": [("U", "")], "wA": [("U", "")],
}
_PRON = {"h": ("h", "ui"), "hA": ("hA", ""), "hm": ("hum", "u"), "hmA": ("humA", ""), "hn": ("hunn", "a"), "k": ("k", "ai"), "km": ("kum", "u"), "nA": ("nA", "")}
_OBJECT = {**_PRON, "ny": ("nI", "")}
_PREPOSITIONS = frozenset("في من إلى الى على عن مع بين خلال عند قبل بعد تحت فوق أمام خلف حول دون بدون منذ حتى لدى نحو ضد عبر غير كل بعض جميع معظم أي هذا هذه ذلك تلك "
                          "أكثر أقل أكبر أول أحد إحدى عدة ذات ذو نفس مثل".split())
MARGIN = 0.5            # readings this close to the likeliest are accepted too
_VERBAL = frozenset("قد لقد وقد فقد سوف لم لن أن لا ما كي لكي حتى الذي التي الذين والتي والذي كان كانت كانوا يكون عندما حيث كما إذا ولم ولا ولن وكان وكانت بأن أنه أنها يمكن يجب إذ لماذا كيف هل ربما".split())


_PERSON = re.compile(r"mu|ma.*U.$|.*iyy$|.A[^aiuA]{1,2}i.{1,2}$|'Ami|.a(.)\1A.$|.a[^aiu]I.$|.a(.)\2i.$|'a.+a.$|.*An$")


def _nouns(s: str) -> list[tuple[float, str, str]]:
    """(cost, sounds, vowels that may follow) for letters without prefixes."""
    _, names, _, _ = _tables()
    out = []

    def stems(x: str, cost: float):
        for v, c in names.get(x, ()):
            yield v, c + cost
    for v, c in stems(s, 0.0):
        w, _, e = v.partition("+")
        end = e or ("" if w[-1] in "NIAYU" else "ui" if w.endswith("At") else _CASE)
        out.append((c, w, end))
    whole = any(c == 0 for c, _, _ in out)
    for suf, ways in _SUFFIX.items():
        if len(s) > len(suf) + 1 and s.endswith(suf):
            x = s[: -len(suf)]
            for k, (v, end) in enumerate(ways):
                for w, c in stems(x, 0.3 + 0.35 * k + 0.4 * whole):
                    if w[-1] in "pNYAU+" or "+" in w or w[-1] == "I" and v[0] not in "aA":
                        continue
                    if suf in ("y", "yp", "yyn", "ywn", "yAt", "yA"):
                        c += 0.4 + 0.4 * w.endswith("iyy")
                    if v in ("In", "Un") and not _PERSON.match(w):  # $ahrayn, not $ahrIn
                        c += 1.0
                    if suf in ("w", "wA"):
                        c += 0.8
                    out.append((c, (w[:-1] + "iy" if w[-1] == "I" else w) + v, end or (_CASE if v == "ap" else "")))
                if suf in ("yp", "y", "yyn", "ywn", "yAt", "yA"):               # siyAsap -> siyAsiyy
                    out += [(c + 0.4, w[:-2] + v, end or _CASE * (v[-1] == "p")) for w, c in stems(x + "p", 0.3 + 0.35 * k) if w.endswith("ap") and v != "I"]
    for suf, (v, end) in _PRON.items():
        if len(s) > len(suf) + 1 and s.endswith(suf):
            x = s[: -len(suf)]
            for w, c in stems(x, 0.4):
                if w[-1] in "pN" or "+" in w:
                    continue
                link = "" if w[-1] in "AIU" else "6" if w.endswith("At") else "3"
                if suf == "h" and w[-1] in "IA":
                    c += 0.6
                out.append((c, w + link + v, end))
            if x[-1] == "t":
                out += [(c, w[:-1] + "t3" + v, end) for w, c in stems(x[:-1] + "p", 0.4) if w[-1] == "p"]
                out += [(c, w + "at3" + v, end) for w, c in stems(x[:-1], 0.8) if w[-1] not in "pNAIUY"]
            if x[-1] == "A":
                out += [(c, w[:-1] + "A" + v, end) for w, c in stems(x[:-1] + "Y", 0.4)]
            if len(x) > 3 and x.endswith("At"):
                out += [(c, w + "At6" + v, end) for w, c in stems(x[:-2], 0.5) if w[-1] not in "pNAIUY"]
                out += [(c, w[:-2] + "At6" + v, end) for w, c in stems(x[:-2] + "p", 0.5) if w[-1] == "p"]
            if len(x) > 3 and x[-1] in "yw":
                out += [(c, w + ("I" if x[-1] == "y" else "U") + v, end) for w, c in stems(x[:-1], 0.6) if w[-1] not in "pNAIUY"]
    if s.endswith("At") and len(s) > 3:
        out += [(c, w[:-2] + "At", "ui") for w, c in stems(s[:-2] + "p", 0.3) if w.endswith("ap")]
    for a, b, e in (("tAn", "atAn", "i"), ("tyn", "atayn", "i"), ("ty", "atI", "")):
        if s.endswith(a) and len(s) > len(a) + 1:
            out += [(c, w[:-2] + b, e) for w, c in stems(s[: -len(a)] + "p", 0.4) if w.endswith("ap")]
    if s.endswith("h") and len(s) > 2:                              # ه written for ة
        out += [(c, w, _CASE) for w, c in stems(s[:-1] + "p", 0.9)]
    return out


_PAST_END = {"": ("0", "", "a"), "t": ("f", "at", "i"), "wA": ("p", "", ""), "nA": ("c", "nA", ""), "tm": ("c", "tum", "u"), "n": ("c", "n", "a"), "A": ("f", "A", ""), "tA": ("f", "atA", "")}
_NOW_END = {"": ("0", "", "ua"), "wn": ("p", "n", "a"), "wA": ("p", "", ""), "yn": ("i", "n", "a"), "An": ("0", "An", "i"), "y": ("i", "", "")}


def _verbs(s: str) -> list[tuple[float, str, str]]:
    _, _, past, now = _tables()
    out = []

    def bare(x: str, more: float, obj) -> None:
        def give(cost, v, end):
            if obj is None:
                out.append((cost + more, v, end))
            elif obj[0] == "nI" or v[-1] in _V:
                out.append((cost + more, ("".join(v[:-1]) + "A" if v[-1] == "Y" else v) + ("i" if obj[0] == "nI" and v[-1] not in _V and end[:1] == "i" else end[:1] if v[-1] not in _V else "") + obj[0], obj[1]))
            else:
                out.append((cost + more, v + end[:1] + obj[0], obj[1]))
        for suf, (kind, v, end) in _PAST_END.items():
            w = x[: len(x) - len(suf)] if suf else x
            if not x.endswith(suf) or len(w) < 1:
                continue
            for key in ((w + "w",) if kind == "p" else (w,)):
                for k, f, c in past.get(key, ()):
                    if k == kind and not (suf == "" and obj and f[-1] == "Y"):
                        give(c + 0.1 * bool(suf) + 0.15 * (f[:2] == "ta"), f + v, end)
            if suf == "t":
                for k, f, c in past.get(w, ()):
                    if k == "c":
                        give(c + 0.7, f + "t", "u")
        if x[0] in "ytn'" and len(x) > 1:
            head = x[0]
            for suf, (kind, v, end) in _NOW_END.items():
                w = x[1: len(x) - len(suf)] if suf else x[1:]
                if not x.endswith(suf) or not w:
                    continue
                key = w + {"p": "w", "i": "y"}.get(kind, "")
                if suf in ("wA", "wn", "yn", "y") and head == "n":
                    continue
                for k, f, c in now.get(key, ()):
                    if k == kind or kind == "0" and k == "s" and not suf:
                        if kind == "0" and suf == "An" and f[-1] in _V:
                            continue
                        give(c + (0.8 if k == "s" else 0.0) + 0.2 * bool(suf) + 0.35 * (head in "n'"), head + f + v, "" if k == "s" or f[-1] in _V and not v else end)
    bare(s, 0.0, None)
    for suf, o in _OBJECT.items():
        if len(s) > len(suf) + 2 and s.endswith(suf):
            bare(s[: -len(suf)], 0.5, o)
            if s[: -len(suf)].endswith("w"):
                bare(s[: -len(suf)] + "A", 0.7, o)
    # imperatives of the regular verb: uktub, istaxdim
    if s[0] == "A" and len(s) > 3:
        for k, f, c in now.get(s[1:], ()):
            if k in "0s" and c < 1 and f[0] == "a" and f[1] not in _V and f[2:3] not in _V:
                out.append((c + 0.9, ("u" if re.search(r"u.$", f) else "i") + f[1:], "i"))
    return out


def _join(pre: str, article: bool, v: str) -> str:
    """Prefixes put before a word: the l of the article becomes the sun letter, an opening vowel is not said after another."""
    if article:
        if v[0] in _V:
            v = "al" + ("i" if v[0] != "a" else "") + v[1:]         # alistixdAm: al-istixdAm is said with one vowel
        else:
            v = "a" + (v[0] if v[0] in _SUN else "l") + v
    if pre and v[0] in "aiu":
        v = v[1:]
    return pre + v


_PRE = {"w": "wa", "f": "fa", "b": "bi", "l": "li", "k": "ka"}


def _known(s: str) -> list[tuple[float, str, str, str]]:
    """Every way to take the letters apart into words of the lists: (cost, sounds, vowels that may follow, "n" noun or
    "v" verb)."""
    small, _, _, _ = _tables()
    if s in small:
        return [(0.4 * k, _FLAT(v.partition("+")[0]), v.partition("+")[2], "s") for k, v in enumerate(small[s])]
    out: list[tuple[float, str, str, str]] = []
    splits = []
    for c1 in ("", "w", "f"):
        if not s.startswith(c1):
            continue
        r1 = s[len(c1):]
        for c2 in ("", "b", "l", "k"):
            if r1.startswith(c2) and len(r1) > len(c2):
                splits.append((c1, c2, r1[len(c2):]))
    for c1, c2, r in splits:
        pre = _PRE.get(c1, "") + _PRE.get(c2, "")
        cost = 0.5 * bool(c1) + 0.7 * bool(c2)
        art = None
        if r.startswith("Al") and len(r) > 3 and c2 != "l":
            art, more = r[2:], 0.0
        elif c2 == "l" and r[0] == "l" and len(r) > 2:
            art, more = r[1:], -0.5
        if art:
            for c, v, e in _nouns(art) + ([(1.0, x.partition("+")[0], x.partition("+")[2]) for x in small.get(art, ())]):
                if "N" not in v and not (v[-1] in "Uh" and v[-2] in "36"):
                    out.append((c + cost + more - 0.3, _join(pre, True, v), e, "n"))
            if art[0] == "A":
                for c, v, e in _nouns("'" + art[1:]):
                    out.append((c + cost + more + 0.2, _join(pre, True, v), e, "n"))
        if (c1 or c2) and r in small and r not in ("m", "s"):
            out += [(cost + 0.4 * k - 0.4 * (not c2), _join(pre, False, _FLAT(v.partition("+")[0])), v.partition("+")[2], "s") for k, v in enumerate(small[r])]
        for c, v, e in _nouns(r):
            out.append((c + cost, _join(pre, False, v), "ia" if c2 and len(e) > 1 else e, "n"))
        if c2 == "":
            out += [(c + cost, _join(pre, False, v), e, "v") for c, v, e in _verbs(r)]
            if r[0] == "s" and len(r) > 3 and r[1] in "ytn'":
                out += [(c + cost, _join(pre + "sa", False, v), "u" if e == "ua" else e, "v") for c, v, e in _verbs(r[1:]) if v[0] in "ytn'"]
        elif c2 == "l" and r[0] in "ytn'":
            out += [(c + cost, _join(pre, False, v), "a" if e == "ua" else e, "v") for c, v, e in _verbs(r) if v[0] in "ytn'"]
    return out


_RARER = re.compile("kuttAb|bID$|^'am$")         # كتاب is a book before it is writers, بيض eggs, أم a mother


@functools.lru_cache(maxsize=20000)
def _readings(s: str) -> tuple[tuple[float, str, str, str], ...]:
    """The readings of a word's letters, the likeliest first ("g": guessed from its pattern)."""
    out = _known(s)
    if not out:
        for a, b in (("^([wfblk]*(?:Al)?)A", r"\1'"), ("y$", "Y"), ("Y$", "y"), ("^([wfblk]*)'", r"\1A"), ("AY$", "Ay")):
            t = re.sub(a, b, s)                                     # hamza left off or put on, ى for ي
            if t != s:
                out = [(c + 1, v, e, k) for c, v, e, k in _known(t)]
                if out:
                    break
    if not out:
        out = _guess(s)
    best: dict[str, tuple] = {}
    for x in sorted(out, key=lambda t: (t[0] + 2 * bool(_RARER.search(t[1])))):
        best.setdefault(x[1], x)
    return tuple(best.values())[:8]


# --------------------------------------------------------------------------- words that are in no list

# Marks for a vowel that is not known: 1 a (or i, u), 2 i (or a, u), 3 u (or a, i), 4 a (or i), 5 a (or u), 6 i (or u),
# 7 a, i, u or nothing.
_OPEN = {"1": "aiu", "2": "iau", "3": "uai", "4": "ai", "5": "au", "6": "iu", "7": "aiu-", "8": "-aiu"}
_K = "([^AYp])"
_SHAPES = [(re.compile("^" + a.replace("C", _K) + "$"), b) for a, b in (x.split("=") for x in """
AstCCAC=isti12A3 AstCCC=ista12#43 AstCAC=ista1A2 mstCCC=musta12#43 mstCyC=musta1I2 mstCAC=musta1A2
AnCCAC=in1i2A3 AnCCC=in1a2a3 mnCCC=mun1a2i3 ACtCAC=i1ti2A3 ACtCC=i1ta2a3 mCtCC=mu1ta2#43 ACCAC='a12A3
mtCACC=muta1A2i3 mtCCC=muta1a22i3 tCACC=ta1A2u3 tCCyC=ta12I3 tCCC=ta1a22#53 mCCwC=ma12U3 mCACC=ma1A2i3 mCCyC=mi12I3 mCCAC=mi12A3
mCCC=mu1a22#43 mCyC=mu1I2 mCAC=ma1A2 mCCY=ma12Y mCC=ma1#12
CACC=1A2i3 CACwC=1A2U3 CwACC=1awA2i3 CCACyC=1a2A3I4 CCACC=1a2A3i4 CCAC=1#62A3 CCyC=1a2I3 CCwC=1u2U3 CCCA'=1u2a3A' CCA'=1#62A' CyC=1I2 CwC=1U2 CAC=1A2
'CCC='a12a3 'CACC='a1A2i3 'CCCA'='a12i3A' CCCwC=1u23U4 CCCAC=1#123A4 CCCyC=1i23I4 CCCC=1#12#83#14 CCC=1#12#73 CC=1#12
yCCC=ya12#13 ytCCC=yata1a22a3 ytCACC=yata1A2a3 ystCCC=yasta12i3 yCtCC=ya1ta2i3 ynCCC=yan1a2i3 yCACC=yu1A2i3 yCyC=yu1I2 yCwC=ya1U2 yCAC=yu1A2 yCCy=ya12I yCCY=yu12Y 'yCAC='I1A2
""".split())]
_TAILS = [("yAt", "iyyAt", "ui"), ("yyn", "iyyIn", "a"), ("ywn", "iyyUn", "a"), ("yp", "iyyap", _CASE), ("thA", "at3hA", ""), ("At", "At", "ui"), ("wn", "Un", "a"), ("yn", "In", "a"), ("hA", "3hA", ""),
          ("hm", "3hum", "u"), ("th", "at3h", "ui"), ("p", "ap", _CASE), ("An", "An", "i"), ("y", "iyy", _CASE), ("wA", "U", ""), ("A", "aN", ""), ("h", "3h", "ui"), ("nA", "nA", ""), ("t", "at", "i"), ("", "", _CASE)]


def _shape(s: str) -> str | None:
    for rx, form in _SHAPES:
        m = rx.match(s)
        if m:
            return re.sub(r"#(\d)|(\d)", lambda k: "ABCDEFGH"[int(k[1]) - 1].lower().translate(_MARKS) if k[1] else m[int(k[2])], form)
    return None


_MARKS = str.maketrans("abcdefgh", "12345678")


def _by_letters(s: str) -> str:
    """Names and other words without an Arabic pattern: long vowels as written, a vowel or nothing between consonants."""
    s = re.sub("ng$", "nG", s)
    out, n = "", len(s)
    for i, c in enumerate(s):
        nxt = s[i + 1] if i + 1 < n else ""
        prev = s[i - 1] if i else ""
        if nxt == "G":
            out += c
            continue
        if c == "A":
            out += "A" if i else "i" if nxt and nxt not in "wyA" else ""
        elif c == "p":
            out += "ap"
        elif c == "Y":
            out += "Y"
        elif c in "wy" and i and prev not in "AY" and out[-1:] not in _V and nxt not in ("A", "p", "Y"):
            out += "U" if c == "w" else "I"
        else:
            out += c
            if nxt and nxt not in "AYpwy":
                out += "1" if i == 0 else "8" if prev in "Awy" else "7"
            elif nxt and nxt in "wy" and s[i + 2: i + 3] in ("A", "p", "Y") and nxt:
                out += "6" if nxt == "y" else "3"
    return out


def _guess(s: str) -> list[tuple[float, str, str, str]]:
    m = re.match(r"^([wf]?)(?:([bk]?)(Al)(?=...)|(l)(l)(?=...))?", s)
    pre, art, r = "", False, s
    if m[3] or m[4]:
        pre, art, r = _PRE.get(m[1], "") + _PRE.get(m[2] or m[4] or "", ""), True, s[m.end():]
    tries = [(pre, r)]
    if not art and len(s) > 4 and s[0] in "wflbk":
        tries.append((_PRE[s[0]], s[1:]))
    for k, (p, x) in enumerate(tries):
        for a, b, e in _TAILS[-1:] * (x[:1] == "y") + _TAILS:
            if x.endswith(a) and len(x) - len(a) > 1:
                v = _shape(x[: len(x) - len(a)] if a else x)
                if v and (len(x) - len(a) > 2 or not a):
                    if art and b.endswith("N"):
                        continue
                    return [(5.0, _join(p, art, v + b), e, "g")]
    v = _by_letters(r)
    return [(9.0, _join(pre, art, v) if v else "", "" if v[-1:] in _V else _CASE, "g")] if v else []


_NAMES = dict(zip("abcdefghijklmnopqrstuvwxyz", "'ay bI sI dI 'I 'if jI 'it$ 'Ay jay kay 'il 'im 'in 'U bI kyU 'Ar 'is tI yU VI dablyU 'iks wAy zad".split()))
_LATIN = dict(zip("abcdefghijklmnopqrstuvwxyz", "a b k d i f G h i j k l m n o b k r s t u V w ks i z".split()))


# English words written in Latin letters, as they are said among Arabic ones
_BRAND = {"google": "GUGil", "facebook": "fIsbUk", "youtube": "yUtyUb", "twitter": "twItar", "iphone": "'AyfUn", "whatsapp": "wAts'Ab", "netflix": "nitfliks",
          "tom": "tUm"}
_ENGLISH = {"ɹ": "r", "l̴": "l", "ɜ˞": "Ir", "ə˞": "ar", "æ": "A", "ʌ": "a", "ə": "a", "ɛ": "i", "ɔ": "U", "ɑ": "U", "ɪ": "i", "ʊ": "u", "eɪ": "I", "oʊ": "U", "ɔɪ": "Uy",
            "aɪ": "Ay", "aʊ": "Aw", "i": "I", "u": "U", "p": "b", "tʃ": "t$", "dʒ": "j", "θ": "v", "ð": "*", "ʃ": "$", "ʒ": "J", "ŋ": "nG", "ɡ": "G", "ɾ": "t", "v": "V", "j": "y"}


def _latin(word: str) -> list[str]:
    """A word in Latin letters: an English one with the nearest Arabic sounds, a short one that is none letter by letter with
    the English names, a longer one as it is written."""
    low = word.lower()
    said = L.english(low) or () if len(low) > 2 else ()
    own = _BRAND.get(low) or len(said) <= len(low) and "".join("A" if x == "ɑ" and "o" not in low else _ENGLISH.get(x, x) for x in said)     # not "usb", listed by its letters
    if own and all(c in _IPA or c in _V for c in own):
        return ["'" * (own[0] in _V) + own]
    w = [c for c in unicodedata.normalize("NFD", word.lower()) if c in _NAMES]
    if not w:
        return []
    return ["".join(_NAMES[c] for c in w)] if len(w) < 4 else ["'" * (w[0] in "aeiou") + "".join(_LATIN[c] for c in w)]


def _marked(letters: list[list]) -> str:
    """The sounds as the marks have them."""
    letters = [[c, two, None if m == "-i" else m] for c, two, m in letters]
    out, n = "", len(letters)
    for i, (c, two, m) in enumerate(letters):
        nxt = letters[i + 1] if i + 1 < n else ["", False, None]
        prev = letters[i - 1] if i else ["", False, None]
        if c == "A":
            if 0 < i < 3 and out in ("wa", "fa", "bi", "ka", "wabi", "waka", "fabi") and nxt[0] == "l" and nxt[2] in (None, "0") and not m and i + 3 < n:
                pass                                                # the article after a prefix: wasla
            elif i == 0:
                out += (m if m and m in "aiu" else "a" if nxt[0] == "l" else "i")
            elif prev[2] and prev[2][-1] == "N" or prev[0] == "w" and i == n - 1 and out[-1:] in ("U", "w"):
                pass                                                # tanwin; the silent alif of -U
            elif m and m in "aiu":
                out = out.rstrip("a") + m if i and out[-1:] in _V else out + m
            elif out[-1:] == "a":
                out = out[:-1] + "A"
            elif out[-1:] in _V:
                pass                                                # wasla after a prefix
            elif nxt[0] == "l" and out:
                out += "a"
            else:
                out += "A"
            continue
        if c == "Y":
            out = out[:-1] + "Y" if out[-1:] == "a" else out if out[-1:] == "N" else out[:-1] + "I" if out[-1:] == "i" else out + "Y"
            continue
        if c in "wy" and not two and m in (None, "0") and out[-1:] == ("u" if c == "w" else "i") and (nxt[0] != "A" or i + 2 == n) or \
                c in "wy" and not two and m is None and i and out[-1:] not in _V and nxt[0] not in "Ap":
            out = (out[:-1] if out[-1:] in "iu" else out) + ("U" if c == "w" else "I")
            continue
        if c == "p":
            out = (out if out[-1:] == "a" else out + "a") + "p" + (m if m and m != "0" else "")
            continue
        if c == "l" and nxt[1] and nxt[0] in _SUN and not m and re.fullmatch(r"(wa|fa)?(bi|ka)?[ai]?|(wa|fa)?li", out) and out:
            continue                                                # the l of the article before a sun letter
        out += c * (1 + two)
        if m and m != "0":
            out += m
        elif m is None and nxt[0] and nxt[0] not in "AYwyp" and not (c == "l" and out in ("al", "wal", "fal", "bil", "kal")):
            out += "7"
    return out


# --------------------------------------------------------------------------- sounds

_IPA = {"'": "ʔ", "b": "b", "t": "t", "v": "θ", "j": "dʒ", "H": "ħ", "x": "x", "d": "d", "*": "ð", "r": "r", "z": "z", "s": "s", "$": "ʃ", "S": "sˤ", "D": "dˤ", "T": "tˤ",
        "Z": "ðˤ", "E": "ʕ", "g": "ɣ", "f": "f", "q": "q", "k": "k", "l": "l", "m": "m", "n": "n", "h": "h", "w": "w", "y": "j", "P": "p", "C": "tʃ", "V": "v", "G": "g", "J": "ʒ"}
_DARK = frozenset("SDTZq")
OFTEN = C.P_COMMON
# the ways a sound is realised or written by the speech model
# Arabic has one open vowel; how far back it is said depends on the consonants around it, the region and the reader
ALSO: dict[str, tuple[str, ...]] = {
    "dʒ": ("ʒ", "g"), "ħ": ("h",), "x": ("χ",), "ɣ": ("ʁ",), "g": ("ɣ", "ʁ"), "sˤ": ("s",), "dˤ": ("d",), "tˤ": ("t",), "ðˤ": ("zˤ", "z", "ð"), "ʕ": ("", "a", "ʔ"), "ʔ": ("",), "q": ("k",), "r": ("ɾ",),
    "a": ("æ", "ɛ", "ɑ"), "ɑ": ("a", "ɔ"), "i": ("ɪ", "e"), "u": ("ʊ", "o"), "aː": ("a", "æː", "ɛː", "æ", "ɛ", "ɑː"), "ɑː": ("ɑ", "aː", "a", "ɔː"), "iː": ("i", "eː"), "uː": ("u", "oː"),
}
Slot = tuple[str, dict]


def _vowel(q: str, long: bool, dark: bool) -> str:
    return ("ɑ" if dark and q == "a" else q) + ("ː" if long else "")


def _slot(ipa: str, more: dict | None = None) -> Slot:
    alts = {a: OFTEN for a in ALSO.get(ipa, ())}
    alts.update(more or {})
    alts.pop(ipa, None)
    return ipa, alts


def _sounds(v: str, end: str, before: str, after: str) -> list[Slot]:
    out: list[Slot] = []
    n = len(v)
    wasl = after[:1] == "ا" and after[1:2] not in ("", "ا")
    nisba = n - 3 if n > 4 and v.endswith("iyy") else n             # -iyy is said -ii where the case ending is dropped
    for i, c in enumerate(v):
        nxt = v[i + 1] if i + 1 < n else ""
        near = lambda: any(x in _DARK for x in (v[i - 1: i] or "", nxt))
        if c in _IPA:
            s = _slot(_IPA[c])
            if c == "j" and nxt == "j":
                s = _slot("d", {"ʒ": OFTEN, "g": OFTEN})
            if i > nisba:
                s = _slot("j", {"": OFTEN})
            out.append(s)
        elif c == "p":
            t = _slot("t", {} if end == "!" else {"": OFTEN})
            if i == n - 1 and not end:
                continue
            out.append(t if i == n - 1 else _slot("t"))
        elif c == "N":
            out.append(_slot("n"))
        elif c in _OPEN:
            qs = [_vowel(q, False, near()) if q != "-" else "" for q in _OPEN[c]]
            first = qs[0] or qs[1]
            alts: dict[str, float] = {}
            for q in qs:
                alts[q] = OFTEN
                alts.update({a: OFTEN for a in ALSO.get(q, ())} if q else {})
            alts.pop(first, None)
            out.append((first, alts))
        else:
            long = c in "AIUY"
            q = {"A": "a", "Y": "a", "I": "i", "U": "u"}.get(c, c)
            more: dict[str, float] = {}
            if i == 0 and before:                                   # an opening vowel is only said after a consonant
                more = {"": OFTEN, "i": OFTEN, "e": OFTEN}
            elif i == 0:
                out.append(_slot("ʔ"))
            if long and i == n - 1:
                more[_vowel(q, False, near())] = OFTEN
            if i == nisba:
                more = {**more, "iː": OFTEN}
            ipa = _vowel(q, long, near())
            out.append(_slot(ipa, more) if ipa in ALSO else (ipa, {**({q: OFTEN} if long else {}), **more}))
    if end and end != "!" and after:
        q = end[0]
        alts = {"": 0.0}
        for x in end:
            alts[x] = OFTEN
            alts.update({a: OFTEN for a in ALSO[x]})
        if wasl:
            alts.update({"i": OFTEN, "ɪ": OFTEN, "e": OFTEN})
        alts.pop(q, None)
        out.append((q, alts))
    return out


class Arabic(RuleG2P):
    lang = "ar"
    decimal_comma = False
    COUNT = ("0 صفر;1 (واحد|واحدة);2 (اثنان|اثنين);3 (ثلاثة|ثلاث);4 (أربعة|أربع);5 (خمسة|خمس);6 (ستة|ست);7 (سبعة|سبع);8 (ثمانية|ثماني);9 (تسعة|تسع);10 (عشرة|عشر);"
             "11 (أحد عشر|إحدى عشرة);12 (اثنا عشر|اثني عشر|اثنتا عشرة);13 (ثلاثة عشر|ثلاث عشرة);14 (أربعة عشر|أربع عشرة);15 (خمسة عشر|خمس عشرة);16 (ستة عشر|ست عشرة);"
             "17 (سبعة عشر|سبع عشرة);18 (ثمانية عشر|ثماني عشرة);19 (تسعة عشر|تسع عشرة);20 (عشرون|عشرين), > و(عشرون|عشرين);30 (ثلاثون|ثلاثين), > و(ثلاثون|ثلاثين);"
             "40 (أربعون|أربعين), > و(أربعون|أربعين);50 (خمسون|خمسين), > و(خمسون|خمسين);60 (ستون|ستين), > و(ستون|ستين);70 (سبعون|سبعين), > و(سبعون|سبعين);"
             "80 (ثمانون|ثمانين), > و(ثمانون|ثمانين);90 (تسعون|تسعين), > و(تسعون|تسعين);100 مئة, مئة و>;200 (مئتان|مئتين), (مئتان|مئتين) و>;300 ثلاثمئة, ثلاثمئة و>;"
             "400 أربعمئة, أربعمئة و>;500 خمسمئة, خمسمئة و>;600 ستمئة, ستمئة و>;700 سبعمئة, سبعمئة و>;800 ثمانمئة, ثمانمئة و>;900 تسعمئة, تسعمئة و>;1000 ألف, ألف و>;"
             "2000 (ألفان|ألفين), (ألفان|ألفين) و>;3000 < آلاف, < آلاف و>;11000 < ألف, < ألف و>;1000000 مليون, مليون و>;2000000 (مليونان|مليونين), (مليونان|مليونين) و>;"
             "3000000 < ملايين, < ملايين و>;11000000 < مليون, < مليون و>;1000000000 مليار, مليار و>;2000000000 (ملياران|مليارين), (ملياران|مليارين) و>;"
             "3000000000 < مليارات, < مليارات و>;11000000000 < مليار, < مليار و>")
    POINT = "فاصلة"
    SIGN = {"%": "بالمئة", "°": "درجة", "°C": "درجة مئوية", "°F": "درجة فهرنهايت", "$": "دولار", "€": "يورو", "£": "جنيه", "₪": "شيكل", "&": "و", "+": "زائد", "=": "يساوي"}
    UNIT = {"كم": "كيلومتر", "م": "متر", "سم": "سنتيمتر", "مم": "مليمتر", "ملم": "مليمتر", "كغ": "كيلوغرام", "كغم": "كيلوغرام", "كجم": "كيلوغرام", "غ": "غرام", "جم": "غرام",
            "ل": "لتر", "س": "ساعة", "km": "كيلومتر", "m": "متر", "cm": "سنتيمتر", "mm": "مليمتر", "kg": "كيلوغرام", "g": "غرام", "l": "لتر", "هـ": "هجرية"}
    PARTS = {"1/2": "نصف", "1/3": "ثلث", "2/3": "ثلثان", "1/4": "ربع", "3/4": "ثلاثة أرباع"}
    SHORT = {"د": "دكتور", "أ.د": "أستاذ دكتور", "إلخ": "إلى آخره", "الخ": "إلى آخره", "ق.م": "قبل الميلاد", "ص.ب": "صندوق بريد"}
    WORDS = frozenset({"د"})

    def _tokens(self, text):
        digits = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٪٫٬", "01234567890123456789%.,")
        return super()._tokens(text.translate(digits))

    def readings(self, word: str, before: str = "", after: str = "") -> list[tuple[str, str]]:
        """The likeliest readings in the letters of _ar_words.py, with the vowels that may follow each."""
        letters = _parse(word)
        if not letters:
            return [(v, "") for v in _latin(word)]
        tan = next((m for _, _, m in letters[-2:] if m and m[-1] == "N"), "")
        if tan and len(letters) > 2:                                # tanwin is read as it is written, the rest as without it
            rest = [[c, two, None if m == tan else m] for c, two, m in letters]
            if rest[-1][0] == "A" or rest[-1][0] == "Y":
                rest.pop()
            vs = list(dict.fromkeys(v for v, _ in self._read(rest, True, before, after)))
            known = [v for _, v, _, k in _readings("".join(c for c, _, _ in letters)) if v[-2:] == "aN" and k != "g"]
            if known and tan == "aN" and not any(m and m != "-i" for _, _, m in rest):
                return [(known[0], "")]
            return [(v + tan, "") for v in vs] + [(v, "") for v in vs if not after and tan != "aN"]
        return self._read(letters, any(ch in _MARK or ch == _SHADDA for ch in unicodedata.normalize("NFKC", word)), before, after)

    def _read(self, letters, marks: bool, before: str, after: str) -> list[tuple[str, str]]:
        s = "".join(c for c, _, _ in letters)
        small = s in _tables()[0]
        need = [k for k, (c, two, m) in enumerate(letters[:-1]) if c not in "AYp" and not (letters[k + 1][0] in "AY" or m and m != "-i")
                and not (c in "wy" and k and letters[k - 1][2]) and not (c == "l" and k and letters[k - 1][0] == "A")]
        if marks and not need and not (small and len(s) < 7 and "*" in s or s in ("Allh", "lkn", "'lh", "Alrhmn")):
            v = _marked(letters)
            m = letters[-1][2] if letters[-1][0] != "A" else None
            if m and m in "aiu" and not after:                      # the last vowel is mostly not said before a pause
                return [(v, ""), (v[:-1], m)]
            return [(v, "" if v[-1] in _V or m else _CASE)]
        ways = list(_readings(s))
        shift = {"v": 2.0 if before in _PREPOSITIONS else -0.6 if before in _VERBAL else 0.0 if before else -0.2, "n": 0.6 if before in _VERBAL else 0.0}
        if any(m for _, _, m in letters) or marks:
            fit = [_fits(v, letters) for _, v, _, _ in ways]
            ways = [(c + 4 * bad, new, e, k) for (c, _, e, k), (bad, new) in zip(ways, fit)]
        ways = sorted(((c + shift.get(k, 0.0), v, e) for c, v, e, k in ways), key=lambda t: t[0])
        return [(v, e) for c, v, e in ways if c < ways[0][0] + MARGIN][:3]

    def slots(self, word: str, before: str, after: str) -> list[list[Slot]]:
        return [_sounds(v, e, before, after) for v, e in self.readings(word, before, after) if v]

    def say(self, word: str, before: str = "", after: str = "") -> list[str]:
        show = lambda s: "".join(f"({x})" if "" in a else x for x, a in s)
        return [show(s) for s in self.slots(word, before, after)]

    @functools.lru_cache(maxsize=20000)
    def _slots(self, word: str, before: str, after: str):
        return self.slots(word, before, after)

    def _word(self, parts, shown, span, before, after, dropped):
        out = None
        for k, p in enumerate(parts):
            ways = self._slots(p, parts[k - 1] if k else before, parts[k + 1] if k + 1 < len(parts) else after)
            if not ways:
                return None
            w = word_from_ipa("".join(x for x, _ in ways[0]), shown, span, dotted=False, stress=False, dropped=dropped)
            if len(w.phones) != len(ways[0]):
                w.phones = [C.P(x, nucleus=C.is_nucleus_ipa(x)) for x, _ in ways[0]]
                w.syls = _syllables(w.phones, set(), False)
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


def build() -> Arabic:
    return Arabic()
