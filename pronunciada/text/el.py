"""Standard Modern Greek (Athens), read by rule.

The spelling gives the sounds almost without exception. Two things it leaves open: whether an unstressed ι between a consonant
and a vowel is a vowel (σχέδιο, αξία) or only softens the consonant (παιδιά, χρόνια), and whether μπ, ντ, γκ are said with a
nasal inside a word. The first is settled by stress, ending and word, with both ways given where speakers differ.
Final ν and ς take the voice and the place of the next word.
"""
from __future__ import annotations

import re
import unicodedata

from ._loan import adapted
from ._rules import RuleG2P

TS, DZ, CH, DJ = "t͡s", "d͡z", "t͡ʃ", "d͡ʒ"
_V = {"α": "a", "ε": "e", "η": "i", "ι": "i", "ο": "o", "υ": "i", "ω": "o"}
_PAIR = {"ου": "u", "αι": "e", "ει": "i", "οι": "i", "υι": "i"}
_VF = {"αυ": "a", "ευ": "e", "ηυ": "i"}
_C = {"β": "v", "γ": "ɣ", "δ": "ð", "ζ": "z", "θ": "θ", "κ": "k", "λ": "l", "μ": "m", "ν": "n", "π": "p", "ρ": "ɾ", "σ": "s", "τ": "t",
      "φ": "f", "χ": "x"}
_VOICED = set("βγδζλμνρ")
_FRONT = {"k": "c", "ɣ": "ʝ", "x": "ç", "g": "ɟ"}
_LATIN = {"a": "a", "b": "b", "c": "k", "d": "d", "e": "e", "f": "f", "g": "g", "h": "x", "i": "i", "j": DZ, "k": "k", "l": "l", "m": "m",
          "n": "n", "o": "o", "p": "p", "q": "k", "r": "ɾ", "s": "s", "t": "t", "u": "u", "v": "v", "w": "u", "x": "ks", "y": "i", "z": "z"}
_LATIN_NAMES = {"a": "ei", "b": "bi", "c": "si", "d": "di", "e": "i", "f": "ef", "g": "d͡zi", "h": "eit͡s", "i": "ai", "j": "d͡zei", "k": "cei",
                "l": "el", "m": "em", "n": "en", "o": "ou", "p": "pi", "q": "cu", "r": "aɾ", "s": "es", "t": "ti", "u": "ʝu", "v": "vi",
                "w": "dabliu", "x": "eks", "y": "uai", "z": "zed"}
_NAMES = {"α": "alfa", "β": "vita", "γ": "ɣama", "δ": "ðelta", "ε": "epsilon", "ζ": "zita", "η": "ita", "θ": "θita", "ι": "ʝota", "κ": "kapa",
          "λ": "lamða", "μ": "mi", "ν": "ni", "ξ": "ksi", "ο": "omikron", "π": "pi", "ρ": "ɾo", "σ": "siɣma", "τ": "taf", "υ": "ipsilon",
          "φ": "fi", "χ": "çi", "ψ": "psi", "ω": "omeɣa"}

# an unstressed ι before a vowel softens the consonant in these stems and endings ...
_SOFT = re.compile(
    r"^(για|γιατί|γιατι|γιορτ|γιαγι|γιατρ|γιο|γιος|γιοι|γειά|γεια|μια|πια|πιο|ποι|πιάν|πιέ|πιε|πιασ|πιατ|πιστ|δυο|δυό|νιωθ|νιώ|νιάτ|διάβασ|"
    r"διαβάζ|διαβάσ|διάβαζ|διακόσι|δουλει|καινούρι|καινούργι|χρόνια|χρονιά|χιόνι|χιονι|όποι|κάποι|τέτοι|ποιό$|τριάντ|αδειά|άδειασ|"
    r"βιάζ|βιασ|διώ|ζημιά|καμιά|μοιάζ|μοιρά|νοιάζ|παλι|πλάι|σπίτια|στοιχει|χωριά|χωριό|χωριού|φτιά|φτιαγ|φτια|ψωμι|ήλιο|έννοια|χαλιά|"
    r"χαμόγελ|δάχτυλ|ελιά|ελιέ|πιθανόν|εννιά|εννιακ|χίλια|χίλιε|χίλιο|χιλιάδ|αλήθεια|συνήθεια|συνήθει|κεφάλια|μάτια|πόδια|χέρια|λόγια|"
    r"τραγούδια|βράδια|παιδι|αγόρια|κορίτσια|ποτάμια|καλοκαίρια|τρία|κομμάτια|κύμια|κομμάτι)|"
    r"(ιά|ιάς|ιές|[αο]υλιών|ματιών|παιδιών|σπιτιών|χωριών|ποδιών|χεριών|ιού|ιούς|ιό|ειά|ειάς|ιάζ\w+|ιάσ\w+|άκια|άκι|ίτσια|άρια|ούρια|όνια|έλια|ίλια|ύλια|ώνια|ήνια|άδια|ύδια|ούδια|"
    r"άτια|ίτια|ήσια|ιέ[μστ]αι|ιούνται|ιόμα\w+|ιόταν|ιόντουσαν|άλια|όλια|ούλια|ένια|ένιο|ένιος|ένιου)$")
# ... and stays a vowel in these (learned words)
_FULL = re.compile(
    r"^(δια(?!β[άα][ζσ]|κόσι)|διά(?!β)|διε|διέ|διο|διό|βιο|βιό|βιώ|δημι|δικτυ|μειω|πλειο|επιδι|ποιοτ|ποιότ|χιλιετ|βία|βια(?!ζ|σ)|κύρι|αξι|επτα|τριώ|πρωτο\w+ιού|ευρωπαϊκ|ιδι|σχέδι|στάδι|ραδι|μέσι|άρι|εκατομμύρι|"
    r"δισεκ|κτίρι|αύρι|κυρι|δημόσι|πλούσι|τελει|νότι|βόρει|αέρι|γενι|σημει|κράτ|όρια|όριο|ορί|οριακ|σοσι|στρατι|τμήμ|αρι|περιο|περιό|"
    r"περιέ|περιε|περια|ημι|αντι|αρχι|επιο|τρια|τριο|ηλιακ|ηλιο|δι[αά]μ|ιστορι|ασι|αυστραλι|γερμανι|παρουσι|ουσι|βασιλι|αιώνια|κατάλλ|τουριστ|"
    r"εμπόρι|λεωφορ|νησιώ|νοσηλ|μύρια)|\w+ποι(ού|ώ|ή|εί|ήθ|ησ|όν)|\w*γένει|"
    r"(τερα|τερες|τερος|ιακ\w+|ιακώς|ιότητ\w+|ιότερ\w+|ίων|τρια|τριας|τριες|εια|ειας|ειες|ειων|ειο|ειου|ειοι|ειος|ειους|ρια|ριο|ριος|ριες|ριου|"
    r"ριοι|ριους|ριων|ιωτικ\w+|ιο|ιος|ιου|ιοι|ιους|σιο|σιος|σιου|σιοι|σιων|σιες|σιους|διο|διου|λιο|λιου|νιο|νιου|νιος|τιο|τιου|θιο|κιο|λια|ξιο|ξιος|ξια|ξιες|τιος|τια|"
    r"τιων|ντιο|ντιων)$")
# words the rules get wrong
EXCEPT = {
    "μια": ["mɲa", "mia"], "για": "ʝa", "δύο": "ðio", "δυο": ["ðʝo", "ðio"], "ποιος": ["pjos", "pços"], "ποια": ["pja", "pça"], "ποιο": ["pjo", "pço"], "ποιοι": ["pji", "pçi"],
    "ποιες": ["pjes", "pçes"], "ποιους": ["pjus", "pçus"], "ποιον": ["pjon", "pçon"], "ποιου": ["pju", "pçu"], "γιατί": "ʝati", "πια": ["pja", "pça"], "πιο": ["pjo", "pço"], "ήλιος": "iʎos",
    "ήλιο": "iʎo", "ήλιου": "iʎu", "χίλια": "çiʎa", "άδεια": ["aðia", "aðʝa"], "έλεγχος": "eleŋxos", "τρένο": "tɾeno", "κι": "ci",
    "σόου": "sou", "μάιο": "maio", "μαΐου": "maiu", "καν": "kan",
}


def _letters(word: str) -> list[tuple[str, bool, bool]]:
    """(letter, accent, diaeresis)"""
    out: list[tuple[str, bool, bool]] = []
    for ch in unicodedata.normalize("NFD", word):
        if unicodedata.combining(ch):
            if out:
                x, a, d = out[-1]
                out[-1] = (x, a or ch != "\u0308", d or ch == "\u0308")
        else:
            out.append(("σ" if ch == "ς" else "β" if ch == "ϐ" else ch, False, False))
    return [t for t in out if t[0] not in "'’·-"]


def _units(L) -> list[tuple[str, str, bool, bool]]:
    """("V", sound, stressed, is an i) or ("C", letter, False, False)"""
    out, i = [], 0
    while i < len(L):
        x, acc, dia = L[i]
        if x not in _V:
            out.append(("C", x, False, False))
            i += 1
            continue
        y = L[i + 1] if i + 1 < len(L) else ("", False, False)
        pair = x + y[0] if not acc and not y[2] else ""
        if pair in _PAIR:
            out.append(("V", _PAIR[pair], y[1], _PAIR[pair] == "i"))
            i += 2
        elif pair in _VF:
            out += [("V", _VF[pair], y[1], False), ("C", "υ", False, False)]
            i += 2
        else:
            out.append(("V", _V[x], acc, _V[x] == "i"))
            i += 1
    return out


def soft(word: str) -> int:
    """How an unstressed ι before a vowel is said: 1 softens the consonant, 0 a vowel, 2 either (the soft way first)."""
    if _SOFT.search(word):
        return 1
    return 0 if _FULL.search(word) else 2


def sounds(word: str) -> list:
    """The sounds of a word said alone; a tuple holds a sound's usual form and the other ways it is said."""
    U = _units(_letters(word))
    n, out, i, how = len(U), [], 0, soft(word)
    kind = lambda k: U[k][0] if 0 <= k < n else ""
    val = lambda k: U[k][1] if 0 <= k < n else ""
    con = lambda k: val(k) if kind(k) == "C" else ""
    while i < n:
        what, x, acc, _ = U[i]
        if what == "V":
            if x == "i" and not acc and i and kind(i - 1) == "V" and not (i > 1 and val(i - 1) == "i") and U[i - 1][2]:
                out.append(("i", "j"))                      # τσάι, ρολόι
            else:
                out.append(x)
            i += 1
            continue
        y, size = con(i + 1), 1
        if x == "υ":
            if y not in ("φ", "β") or not y:                 # εύφορος, Εύβοια: said once
                out.append("v" if kind(i + 1) == "V" or y and y in _VOICED else "f")
            i += 1
            continue
        if y == x and x != "γ":
            i += 1
            continue
        start, pair = i == 0 or con(i - 1) != "" and con(i - 1) not in ("υ",), x + y
        voiced = x in _VOICED
        if pair == "μπ" and con(i + 2) in ("τ", "σ") and con(i + 2):
            s, size, voiced = ["m", "p"], 2, False
        elif pair in ("μπ", "ντ"):
            a, b = ("m", "b") if x == "μ" else ("n", "d")
            if x == "ν" and con(i + 2) in ("σ", "ζ") and con(i + 2):
                s, size, voiced = ["n", DZ], 3, True        # βιντσι, τζαντζα
            else:
                s, size, voiced = [b] if start else [(a, ""), b], 2, True
        elif pair in ("γκ", "γγ"):
            if pair == "γγ" and con(i + 2) == "ρ" or pair == "γκ" and con(i + 2) in ("τ", "σ") and con(i + 2):
                s, size, voiced = ["ŋ", "ɣ" if pair == "γγ" else "k"], 2, pair == "γγ"
            else:
                s, size, voiced = ["g"] if start else [("ŋ", ""), "g"], 2, True
        elif x == "γ" and y in ("χ", "ξ") and y:
            s, size, voiced = ["ŋ"] + (["x"] if y == "χ" else ["k", "s"]), 2, False
        elif pair == "τσ":
            s, size = [TS], 2
        elif pair == "τζ":
            s, size, voiced = [DZ], 2, True
        elif x == "σ":
            s = ["z"] if y in _VOICED and y and y != "λ" else ["s"]
        elif x == "ξ":
            s = ["k", "s"]
        elif x == "ψ":
            s = ["p", "s"]
        elif x == "κ" and y in ("β", "γ", "δ") and y:
            s = [("k", "ɣ")]
        elif x == "ν" and y in ("μ", "β", "φ") and y:
            s = ["m" if y == "μ" else "n"]
        elif x in _C:
            s = [_C[x]]
        else:
            s = []
        j = i + size
        if s and kind(j) == "V":
            _, vowel, stressed, is_i = U[j]
            if vowel in ("e", "i") and s[-1] in _FRONT:
                s[-1] = _FRONT[s[-1]]
            if is_i and not stressed and kind(j + 1) == "V" and val(j + 1) != "i" and how != 0 \
                    and not (con(j - 1) == "ρ" and con(j - 2) and size == 1):
                vow = "" if how == 1 else "i"
                j += 1
                last = s[-1]
                if last in ("c", "ʝ", "ç", "ɟ"):
                    s += [] if how == 1 else [("", vow)]
                elif last in ("l", "n"):
                    s[-1] = {"l": "ʎ", "n": "ɲ"}[last] if how == 1 else ({"l": "ʎ", "n": "ɲ"}[last], last + vow)
                elif last == "m":
                    s.append("ɲ" if how == 1 else ("ɲ", vow))
                else:
                    g = ("ʝ",) if voiced else ("j", "ç")
                    s.append(g if how == 1 else g + (vow,))
        out += s
        i = j
    return out


def latin(w: str) -> str:
    """A word in Latin letters, letter by letter."""
    for a, b in (("sch", "ʃ"), ("sh", "ʃ"), ("ch", CH), ("th", "θ"), ("ph", "f"), ("ck", "k"), ("oo", "u"), ("ee", "i"), ("ce", "se"), ("ci", "si")):
        w = w.replace(a, b)
    return "".join(_LATIN.get(c, c if c in "ʃθ͡tʃ" else "") for c in unicodedata.normalize("NFD", w))


# What the speech model writes for a Greek sound. It was taught one symbol for κ, γκ and χ whatever vowel follows, and it hears
# δ and γ as d and g most of the time, so those two cannot be told from ντ and γκ here; θ it often takes for f.
# Greek has one e and one o, one τσ and one τζ: the open vowels and the hushed sounds are the same sound here.
_HEARD = {"c": ("k",), "ɟ": ("g",), "ç": ("x",), "ɾ": ("r",), "ʝ": ("j", "g", "ʝ"), "ɣ": ("g", "ɣ"), "ð": ("d", "ð"), "θ": ("θ", "f"),
          "ʎ": ("ʎ", "l͡j"), "ɲ": ("ɲ", "n͡j"), TS: (TS, CH), DZ: (DZ, DJ), "e": ("e", "ɛ"), "o": ("o", "ɔ")}


def _heard(x) -> tuple:
    return tuple(dict.fromkeys(b for a in (x if isinstance(x, tuple) else (x,)) for b in _HEARD.get(a, (a,))))


def ways(sound: list, most: int = 4) -> list[str]:
    s = [_heard(x) for x in sound]
    k = min(most, max((len(x) for x in s), default=0))
    return list(dict.fromkeys("".join(x[min(j, len(x) - 1)] for x in s) for j in range(k)))


# small words whose final ν is said as one with the next word
_NU = {"τον", "την", "των", "στον", "στην", "έναν", "μιαν", "δεν", "μην", "αν", "σαν", "όταν", "πριν", "εάν", "τόσον", "όσον", "έν", "εν", "συν"}


_ORD = {1: "πρώτ", 2: "δεύτερ", 3: "τρίτ", 4: "τέταρτ", 5: "πέμπτ", 6: "έκτ", 7: "έβδομ", 8: "όγδο", 9: "ένατ", 10: "δέκατ", 11: "ενδέκατ",
        12: "δωδέκατ", 20: "εικοστ", 30: "τριακοστ", 40: "τεσσαρακοστ", 50: "πεντηκοστ", 60: "εξηκοστ", 70: "εβδομηκοστ", 80: "ογδοηκοστ",
        90: "ενενηκοστ", 100: "εκατοστ"}
_ENDS = {"ος", "ου", "ο", "οι", "ους", "ων", "η", "ης", "ην", "ες", "α"}


def ordinal(n: int, end: str) -> list[str]:
    """19, "ος" -> δέκατος ένατος"""
    out = []
    for v in (n // 100 * 100, n % 100) if n in range(101, 200) else (n,):
        for p in ([v] if v in _ORD else [v // 10 * 10, v % 10]):
            if p not in _ORD:
                return []
            e = {"ος": "ός", "ου": "ού", "ο": "ό", "οι": "οί", "ους": "ούς", "ων": "ών", "η": "ή", "ης": "ής", "ην": "ήν", "ες": "ές", "α": "ά"}[end] \
                if _ORD[p].endswith("στ") else end
            out.append(_ORD[p] + e)
    return out


class Greek(RuleG2P):
    lang = "el"
    SIGN = {"°C": "βαθμοί κελσίου", "°F": "βαθμοί φαρενάιτ", "£": "λίρες", "+": "συν", "=": "ίσον", "&": "και"}
    UNIT = {"g": "γραμμάρια", "l": "λίτρα", "min": "λεπτά", "s": "δευτερόλεπτα", "χλμ": "χιλιόμετρα", "μ": "μέτρα", "εκ": "εκατοστά",
            "χιλ": "χιλιοστά", "κ": "κιλά", "γρ": "γραμμάρια", "ω": "ώρα", "mph": "μίλια την ώρα", "τ": "τετραγωνικά"}
    SHORT = {"δρ": "δόκτωρ", "αρ": "αριθμός", "τηλ": "τηλέφωνο", "δηλ": "δηλαδή", "κλπ": "και λοιπά", "κτλ": "και τα λοιπά", "βλ": "βλέπε",
             "σελ": "σελίδα"}
    DOTTED = {("π", "χ"): "παραδείγματος χάρη", ("μ", "χ"): "μετά χριστόν", ("κ", "λπ"): "και λοιπά", ("κ", "ά"): "και άλλα",
              ("κ", "α"): "και άλλα", ("μ", "μ"): "μετά μεσημβρίαν", ("π", "μ"): "προ μεσημβρίας", ("η", "π", "α"): "ηπα"}

    def _tokens(self, text):
        out, toks = [], super()._tokens(text)
        k = 0
        while k < len(toks):
            for size in (3, 2):
                key = tuple(t[0].lower() for t in toks[k:k + size])
                if key in self.DOTTED and all(text[t[1][1]:t[1][1] + 1] == "." for t in toks[k:k + size - 1]):
                    a, b = toks[k][1][0], toks[k + len(key) - 1][1][1]
                    words = "προ χριστού" if key == ("π", "χ") and k and toks[k - 1][0][:1].isdigit() else self.DOTTED[key]
                    out.append((text[a:b], (a, b), words.split()))
                    k += size
                    break
            else:
                t, span, words = toks[k]
                end = t.lower().strip("'’")
                if end in _ENDS and out and out[-1][0].isdigit() and span[0] == out[-1][1][1] and len(out[-1][0]) < 4:
                    n = ordinal(int(out[-1][0]), end)               # 19ος, 5η
                    if n:
                        words, span = n, (out[-1][1][0], span[1])
                        t = text[span[0]:span[1]]
                        out.pop()
                elif end in ("α", "β", "γ") and k + 1 < len(toks) and toks[k + 1][0].lower().startswith("παγκ"):
                    after = toks[k + 1][0].lower()                  # Β' Παγκόσμιος, Β' Παγκοσμίου
                    words = [_ORD["αβγ".index(end) + 1] + ("ου" if after.endswith("ου") else "ος" if after.endswith("ος") else "ο")]
                out.append((t, span, words))
                k += 1
        return out

    def say(self, word: str, before: str = "", after: str = "") -> str | list[str]:
        w = word.strip("'’")
        if w[:1].isascii():
            if len(w) == 1 or not any(c in "aeiouy" for c in w):
                return "".join(_LATIN_NAMES.get(c, "") for c in w)
            e = adapted(w, {"æ": "a", "ʌ": "a", "ə": "e", "h": "x", "ɜ˞": "er", "ə˞": "er"})
            return ways(_split(e.replace("ː", ""))) if e else latin(w)
        L = _letters(w)
        if len(L) == 1 and L[0][0] not in _V and word == w:
            return _NAMES.get(L[0][0], "")
        if len(L) > 1 and not any(x in _V for x, _, _ in L):
            return "".join(_NAMES.get(x, "") for x, _, _ in L)
        e = EXCEPT.get(w)
        if e and not isinstance(e, str):
            return ways([tuple(z) if len(set(z)) > 1 else z[0] for z in zip(*map(_split, e))]) if len({len(_split(x)) for x in e}) == 1 else \
                [w for x in e for w in ways(_split(x))[:2]]
        s = _split(e) if e else [x for p in w.split("-") if p for x in sounds(p)]
        a = _letters(after[:3]) if after else []
        a0 = a[0][0] if a else ""
        a1 = a[1][0] if len(a) > 1 else ""
        if s and w[-1] in "ςσ" and s[-1] == "s" and a0 in _VOICED - {"λ"} | {"μ", "ν"} and a0:
            s[-1] = ("z", "s")
        elif s and w[-1] in "ςσ" and s[-1] == "s" and (a0 + a1 in ("μπ", "ντ", "γκ")):
            s[-1] = ("z", "s")
        elif s and w[-1] == "ν" and s[-1] == "n":
            if a0 and a0 in "πψμβ":
                s[-1] = ("m", "n")
            elif a0 and a0 in "κξ" or a0 + a1 == "γκ":
                s[-1] = ("ŋ", "n")
        # π τ κ after a small word in ν: voiced in running speech
        b = before.strip("'’")
        if b in _NU and L and s:
            f = s[0][0] if isinstance(s[0], tuple) else s[0]
            v = {"p": "b", "t": "d", "k": "g", "c": "ɟ", TS: DZ}.get(f)
            if v and L[0][0] in "πτκψξ" and isinstance(s[0], str):
                s[0] = (f, v)
        return ways(s)


def _split(ipa: str) -> list[str]:
    return re.findall(r"\(.\)|.͡.|.", ipa)


def build() -> Greek:
    return Greek()
