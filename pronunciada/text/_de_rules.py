"""German spelling rules, for names and words no word list has: letters to sounds, vowel length, stress.
Sounds are in the word list's notation (ʁ, ɐ, ə, aɪ); the reader's `rewrite` runs on them."""
from __future__ import annotations

import re

VOWELS = "aeiouyäöü"
# (letters, sounds, what follows, what comes before); the first that fits is taken
CONS = [
    ("tzsch", "tʃ"), ("zsch", "tʃ"), ("tsch", "tʃ"), ("dsch", "dʒ"), ("tch", "tʃ", r"(?!en)"), ("sch", "ʃ"),
    ("chs", "k s", r"(?!t?$|tr|ch)"), ("chr", "k ʁ"), ("chl", "k l", "", r"^"), ("ch", "CH"), ("ckh", "k"), ("ck", "k"),
    ("cqu", "k v"), ("cc", "k"), ("c", "s", r"eau"), ("c", "ts", r"[eiyäö]"), ("c", "k"), ("ddh", "d"),
    ("gi", "dʒ", r"[aou]", r"^"), ("ggi", "dʒ", r"[ao]$"), ("gi", "dʒ", r"[ao]$"), ("dt", "t"), ("dh", "d"), ("ph", "f"), ("pf", "pf"),
    ("qu", "k v"), ("q", "k"), ("rrh", "ʁ"), ("rh", "ʁ", "", r"^"), ("th", "t"), ("tz", "ts"), ("zz", "ts"), ("ts", "ts"),
    ("st", "ʃ t", "", r"^"), ("sp", "ʃ p", "", r"^"), ("sh", "ʃ"), ("ss", "s"), ("ß", "s"), ("ngh", "ŋ"),
    ("ng", "ŋ g", r"[aouräöüy]"), ("ng", "ŋ"), ("nck", "ŋ k"), ("nk", "ŋ k"), ("nc", "ŋ k", r"[ao]"), ("nqu", "ŋ k v"), ("nx", "ŋ k s"), ("wsk", "f s k"), ("zh", "ʒ"),
    ("ti", "ts j", r"(on|en[tz]|är|ell?|al)"), ("xx", "k s"), ("x", "k s"), ("j", "j"), ("w", "v"), ("z", "ts"), ("gh", "g"), ("bh", "b"), ("kh", "k"),
]
DIPH = [("eau", "oː"), ("aeu", "ɔɪ"), ("äu", "ɔɪ"), ("eu", "ɔɪ"), ("ai", "aɪ"), ("ay", "aɪ"), ("ei", "aɪ"), ("ey", "aɪ"), ("au", "aʊ"),
        ("oi", "ɔɪ"), ("oy", "ɔɪ"), ("ou", "uː")]
LONG = {"a": "aː", "e": "eː", "i": "iː", "o": "oː", "u": "uː", "y": "yː", "ä": "ɛː", "ö": "øː", "ü": "yː"}
SHORT = {"a": "a", "e": "ɛ", "i": "ɪ", "o": "ɔ", "u": "ʊ", "y": "ʏ", "ä": "ɛ", "ö": "œ", "ü": "ʏ"}
TENSE = {"a": "a", "e": "e", "i": "i", "o": "o", "u": "u", "y": "y", "ä": "ɛ", "ö": "ø", "ü": "y"}      # open, not stressed
# word endings that carry the stress on their first vowel (>) or put it on the vowel before them (<)
ENDS = [(re.compile(p + "$"), k) for p, k in (
    (r"iek|al(e|en|er|es|em|s)?|[dt]ur(en)?", 0), (r"ier(en|t|te|ten|tes|ter|end|ung|ungen|bar)", 0), (r"ismus|ismen", 0), (r"ist(in|en|innen|isch\w*)?", 0), (r"ion(en|s)?", 0),
    (r"ionen|ionär\w*", 0), (r"ität(en|s)?", 1), (r"tät(en|s)?", 0), (r"ell(e|en|er|es)?", 0), (r"eur(e|en|s)?", 0), (r"an[tz](en|in|ien)?", 0),
    (r"en[tz](en|in|ien)?", 0), (r"iv(e|en|er|es)?", 0), (r"ös(e|en|er|es)?", 0), (r"ik", -1), (r"ika", -1), (r"isch(e|en|er|es|em)?", -1),
    (r"iker(n|s|in|innen)?", -1), (r"olog(e|en|in)?|graf|gramm(e|en)?", 0), (r"ologie|gra(f|ph)ie|metrie|onomie", 9),
    (r"or(en)", 0), (r"ei(en)?", 0), (r"iker", -1), (r"ett(e|en|a|o|i)", 0), (r"(a|i|o|u|e)n(a|o|i|e)", 0), (r"ow", 8), (r"in", 8),
    (r"(us|is|as|os|um|a|o|i|u|es|on|ien|ius|ium|ia|io)", 7))]
WEAK = re.compile(r"(e|en|el|er|em|es|et|ern|eln|els|ers|ert|elt|est|end|ens|ends|elchen|erchen|erin|erinnen|ung|ungen|ig|ige|igen|iger|iges)$")


def _split(w: str):
    """Letters to pieces: [letters, sounds or None for a plain vowel]."""
    out, i, n = [], 0, len(w)
    while i < n:
        c = w[i]
        if c in VOWELS and not (c == "y" and i + 1 < n and w[i + 1] in "aeiou" and (i == 0 or w[i - 1] in VOWELS or w[i - 1] in "nl" and w[i + 1] in "aou")):
            for a, s in DIPH:
                if w.startswith(a, i):
                    if a == "eu" and re.match(r"eur(e|en|s)?$", w[i:]) and i > 2:
                        s = "øː"                           # Friseur
                    out.append(["V", a, s]); i += len(a); break
            else:
                two = w[i:i + 2]
                if two == "ie" and not re.match(r"ie(n|ns|r[aeio]|t[ti]|ll)", w[i:]):
                    k = 3 if w[i + 2:i + 3] == "h" and (i + 3 == n or w[i + 3] not in VOWELS) else 2
                    out.append(["V", w[i:i + k], "iː"]); i += k
                elif two in ("aa", "ee", "oo", "ae", "oe", "ue") and not (two[0] in "aou" and re.match(
                        r".e(s?$|l(a|e|s|o|la|le)?$|nos?$|na|rt[ao]|r[ao]$|[rz]$|st)", w[i:]) or two == "ue" and i and w[i - 1] in "qg"):
                    v = {"aa": "aː", "ee": "eː", "oo": "oː", "ae": "ɛ:", "oe": "ø:", "ue": "y:"}[two]
                    if ":" in v:
                        out.append(["v", {"ae": "ä", "oe": "ö", "ue": "ü"}[two], None])
                    else:
                        out.append(["V", two, v])
                    i += 2
                elif w[i + 1:i + 2] == "h" and (i + 2 == n or w[i + 2] not in VOWELS or c in "äöü" or w[i + 2] == "e"):
                    out.append(["V", two, LONG[c]]); i += 2       # Lehmann, Böhm: h only marks length
                else:
                    out.append(["v", c, None]); i += 1
            continue
        if c == "-":                         # keeps two vowels apart
            i += 1; continue
        if c == "y":
            out.append(["C", "y", "j"]); i += 1; continue
        if c == "t" and re.match(r"ti(us|um|a|en|ae)$", w[i:]) and i and w[i - 1] not in "stx":      # Horatius
            out.append(["C", "t", "ts"]); i += 1; continue
        for r in CONS:
            a, s = r[0], r[1]
            if w.startswith(a, i) and (len(r) < 3 or not r[2] or re.match(r[2], w[i + len(a):])) and (len(r) < 4 or i == 0):
                if s == "CH":
                    p = out[-1] if out else None
                    if p is None:
                        s = "ç" if re.match(r"ch(em|in|ir)", w) else "tʃ" if w[2:3] in ("e", "i") else "k"      # Chess, Chico
                    else:
                        s = "x" if p[0] in "vV" and p[1][-1:] in "aou" and p[1] not in ("eu", "äu") or p[1] in ("aa", "au", "oo") else "ç"
                out.append(["C", a, s]); i += len(a); break
        else:
            nx = w[i + 1:i + 2]
            k = 2 if nx == c else 1
            nx = w[i + k:i + k + 1]
            if c == "s":
                s = "z" if nx and nx in VOWELS and k == 1 and (not out or out[-1][0] in "vV" or out[-1][1][-1] in "lrnm") else "s"
            elif c == "v":
                s = "f" if not out and re.match(r"v(o|ie|at|et|ett)", w[i:]) or not nx else "v"
            elif c == "h":
                s = "h" if nx and nx in VOWELS else ""
            elif c == "r":
                s = "ʁ"
            else:
                s = c
            out.append(["C", c * k, s]); i += k
    return [p for p in out if p[0] in "vV" or p[2]]


def _stress(w: str, nuc: int, starts: list[int], glide: bool) -> int:
    """Which vowel is stressed. starts: where each vowel's letters begin; glide: the last one is au, ei, eu."""
    if nuc < 2 or nuc < 4 and re.search(r"ss?[eo]n$", w):       # Andersson, Rasmussen
        return 0
    for rx, k in ENDS:
        m = rx.search(w)
        if not m or m.start() < 2 and k != 7:
            continue
        first = next((j for j, s in enumerate(starts) if s >= m.start()), nuc - 1)
        if k == 7 and glide:                  # Wetterau
            break
        if k == 7:                            # Kolumbus, Medina: next to last, or before a last pair of vowels
            j = nuc - 2
            if j > 0 and starts[j + 1] - starts[j] == 1 and w[starts[j]] in "iu":
                j -= 1
            return max(j, 0)
        if k == 9:
            return nuc - 1
        if k == 8:
            return max(nuc - 2, 0)
        return min(max(first + k, 0), nuc - 1)
    return 0


TAILS = """dorf dorfer dorff burg burger berg berger bergen stein steiner heim heimer hausen hausener haus hof hofen hofer bach bacher feld felder felde
mann manns wald walde walder stadt städter städt kirchen kirch kirche brück brücken bruck brunn bronn born furt see thal tal rode roda hagen hain
weiler wiler weil münde münster leben meier mayer maier meyer müller rath reuth reuther rieth ried moos moor horst holz
holt hardt hart helm hild brecht brand land lander länder ländisch gau aue auer werth werder wig winkel egg eck ecker acker stetten stätt stätter
bichl bühl büttel loh lohe wies wiese wiesen platz platte wil förmig förmige förmigen förmiger gebung bewegung verfahren verhalten straße strasse graben hütte hütten hammer mühle mühlen mühl bauer baum busch berga""".split()
TAIL = re.compile(r"(.{3,}?)(" + "|".join(sorted(set(TAILS), key=len, reverse=True)) + r")(s?)$")

# spellings of other languages, written the German way
RESPELL = [(r"(?<=[a-zäöü])(an|ar|rk|tsch|enk)ow$", r"\1off"), (r"(?<=...)ow$", "oo"), (r"(?<=[lnrstv])ey$", "i"), (r"iques?$", "iek"), (r"(?<=[bcdfgklmnprst])ä(us|um)$", r"ä-\1"),
           (r"(?<=...)eum$", "e-um"), (r"(eaux|ault)$", "eau")]
PRE = {k: v.split() for k, v in {
    "ab": "a1 p", "an": "a1 n", "auf": "aʊ1 f", "aus": "aʊ1 s", "ein": "aɪ1 n", "mit": "m ɪ1 t", "nach": "n aː1 x", "vor": "f oːɐ1", "zu": "ts uː1",
    "um": "ʊ1 m", "durch": "d ʊ1 ʁ ç", "un": "ʊ1 n", "ver": "f ɛɐ", "zer": "ts ɛɐ", "ent": "ɛ n t", "er": "ɛɐ", "be": "b ə", "ge": "g ə"}.items()}
SEP = re.compile(r"(ab|an|auf|aus|ein|mit|nach|vor|zu|um|durch|un)((?:ge|be|ver|zer|ent).{2,}(?:e?t(?:e[mnrs]?)?|en|ung|ungen))$")
BOUND = re.compile(r"(ver|zer|ent|be|ge)((?![aeiouyäöü]?$)(?:[bdfghjklmnprstvwzß]|qu)[bcdfghklmnprstwz]*[aeiouäöü].*(?:[^aeiou]t(?:e[mnrs]?)?|[^s]en|end|ung|ungen|el[nt]|er[nt]|lich(?:e[mnrs]?)?|bar(?:e[mnrs]?)?))$")
NAME = re.compile(r"^(?:be[hr][^aeiou]|ver[aeiou]|ge[lrnhmo][^aeiou]|be[ns][^aeiou]|bett|gess|ent[aeiou]|.*(?:ingen|hausen|hagen|stetten|ert|hard|mund|bert)$)")


def read(w: str) -> list[str]:
    """Sounds of one lower-case word: a name's second half (Wilmers-dorf) is read by itself."""
    m = SEP.match(w)
    if m:                                    # ab-ge-treppt, vor-ver-legt
        return PRE[m[1]] + [x[:-1] + "2" if x[-1] == "1" else x for x in read(m[2])]
    m = BOUND.match(w)
    if m and not NAME.search(w):             # verschlickt, gestrichelt: the stress is on the stem
        return PRE[m[1]] + read(m[2])
    m = TAIL.match(w)
    if m and re.search(r"[aeiouyäöü]", m[1]):
        a, b = read(m[1]), (read if BOUND.match(m[2]) else _word)(m[2] + m[3])
        return a + [x[:-1] + "2" if x[-1] == "1" else x for x in b]
    return _word(w)


def _word(w: str) -> list[str]:
    """Sounds of one lower-case word, stress digit on the stressed vowel."""
    w = re.sub(r"[^a-zäöüß]", "", w)
    for rx, to in RESPELL:
        w = re.sub(rx, to, w)
    ps = _split(w)
    v = [i for i, p in enumerate(ps) if p[0] in "vV"]
    if not v:
        return []
    pos, at = [], 0
    for p in ps:
        pos.append(at); at += len(p[1])
    flat = "".join(p[1] for p in ps)
    st = v[_stress(flat, len(v), [pos[i] for i in v], ps[v[-1]][0] == "V" and ps[v[-1]][2][0] in "aɔ")]
    out: list[str] = []
    for i, p in enumerate(ps):
        if p[0] == "C":
            s = p[2].split()
            end = i + 1 == len(ps) or all(q[0] == "C" and q[1] in ("s", "t", "st") for q in ps[i + 1:])
            nx = ps[i + 1][1][0] if i + 1 < len(ps) and ps[i + 1][0] == "C" else ""
            if end or i and p[1] in ("b", "d", "g") and nx and nx not in ("lr" if p[1] != "g" else "lrn") + p[1]:      # final b, d, g, z, v are voiceless
                s = [{"b": "p", "d": "t", "g": "k", "z": "s", "v": "f"}.get(x, x) if p[1] != "w" else "" if x == "v" and ps[i - 1][1] != "a" else "f" for x in s]
                if p[1] == "g" and ps[i - 1][1] == "i" and ps[i - 1][0] == "v":
                    s = ["k"]
            out += [x for x in s if x]
            continue
        if p[0] == "V":
            out.append(p[2] + ("1" if i == st else ""))
            continue
        c = p[1]
        j = i + 1
        while j < len(ps) and ps[j][0] == "C":
            j += 1
        after, last = ps[i + 1:j], j == len(ps)
        letters = "".join(q[1] for q in after)
        # one consonant (or stop + l, r) before a vowel leaves the syllable open
        single = len(after) == 1 and len(after[0][1]) == 1 and after[0][1] != "x" or letters in ("ph", "th", "ß")
        opened = not after or not last and (single or re.fullmatch(r"[bdgkptf][lr]|th?r|qu|chr|ph[lr]", letters) is not None)
        if c == "e" and i != st and i > 0 and last and WEAK.search(flat[pos[i]:]) and re.match(r"(e|en|el|er|em|es|et|ern|eln|els|ers|ert|elt|est|end|ens)$", flat[pos[i]:]):
            if letters[:1] == "r":
                out.append("ɐ"); after[0][2] = ""
            else:
                out.append("ə")
        elif c == "e" and i != st and not last and i > v[0] and re.fullmatch(r"[lnr]", letters) and i > st:
            out.append("ə")                                  # Wagener, Edelmann
        elif c == "e" and i != st and i > st and re.match(r"(r|l|n)(mann|berg|burg|stein|feld|bach|dorf|heim|hof|haus|hausen|thal|wald|see|t?s)", flat[pos[i] + 1:]):
            if letters[:1] == "r":
                out.append("ɐ"); after[0][2] = ""
            else:
                out.append("ə")
        elif c == "e" and i > st and i > v[0] and re.match(r"e[lnr](ph|sch|[bfhklmpvw])[^aeiou]{0,2}[aeiouäöü]", flat[pos[i]:]):
            if letters[:1] == "r":                           # Doppel-, Trocken-, Winter-
                out.append("ɐ"); after[0][2] = ""
            else:
                out.append("ə")
        elif c == "y" and last and not after:
            out.append("i" + ("1" if i == st else ""))
        elif i == st:
            closed_long = last and single and (len(v) == 1 and letters in ("b", "d", "g", "l", "r", "s", "h")
                                               or re.search(r"(io(?=ns?$)|i(?=vs?$)|ö(?=s$)|u(?=rs?$)|a(?=ls?$)|i(?=ls?$)|ä(?=rs?$)|ä(?=ts?$))", flat[pos[i] - (c == "o"):]) is not None)
            out.append((LONG if opened or closed_long else SHORT)[c] + "1")
        elif c == "i" and re.match(r"i(ge[mnrs]?|ker[ns]?|kerin(nen)?|sche[mnrs]?)$", flat[pos[i]:]):
            out.append("ɪ")
        elif opened and last:                                # final vowel
            out.append(TENSE[c])
        else:
            out.append((TENSE if opened else SHORT)[c])
    # a long vowel and r at the end of a syllable are one sound, as in the word list; so is a last -ar, -or
    for i in range(len(out) - 2, -1, -1):
        if out[i + 1] == "ʁ" and (i + 2 == len(out) or not re.match("[aeiouyɛɔɪʊøœʏəɐ]", out[i + 2])):
            a, st = out[i].rstrip("12"), out[i][len(out[i].rstrip("12")):]
            if i + 2 == len(out) and a in ("a", "ɔ"):
                a = {"a": "aː", "ɔ": "oː"}[a]
            if a.endswith("ː"):
                out[i:i + 2] = [a + "ɐ" + st]
    return out
