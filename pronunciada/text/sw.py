"""Standard Swahili, as read aloud in Kenya and Tanzania.

Every letter is said and every vowel is its own syllable: two in a row are two sounds, and two alike make one
long vowel. m before a consonant that is not b, and n before n or ch, are syllables of their own ("mtu", "nne");
that changes the beat, not the sounds. mb, nd, ng, nj, nz and nv begin a syllable together. b, d, g and j may be
drawn inwards, which the scoring does not ask for. dh, th, gh and kh come from Arabic: many speakers say them as
d or z, t or s, g, and h, so the plain stop or h is taken as well. j is a stop made at the hard palate for many
speakers, an affricate for others.
"""
from __future__ import annotations

import re

from ._id_text import adapt, address, fractions, letters, named, nth
from ._loan import LoanG2P

_SOUNDS = (("ng'", "ŋ"), ("ng’", "ŋ"), ("ng", "ŋg"), ("ny", "ɲ"), ("nk", "ŋk"), ("ch", "t͡ʃ"), ("sh", "ʃ"), ("dh", "ð"), ("th", "θ"), ("gh", "ɣ"), ("kh", "x"),
           ("a", "a"), ("e", "e"), ("i", "i"), ("o", "o"), ("u", "u"), ("b", "b"), ("c", "k"), ("d", "d"), ("f", "f"), ("g", "g"), ("h", "h"), ("j", "d͡ʒ"),
           ("k", "k"), ("l", "l"), ("m", "m"), ("n", "n"), ("p", "p"), ("q", "k"), ("r", "ɾ"), ("s", "s"), ("t", "t"), ("v", "v"), ("w", "w"), ("x", "ks"), ("y", "j"),
           ("z", "z"))
# words that end in a consonant or hold odd letters and are Swahili all the same
OWN = frozenset("""
maalum salaam salam takriban hususan rais bin binti kwamba inshallah alhamdulillah ramadhan ramadhani swalah insha allah islam wataalam utaalam mtaalam bismillah shaaban
""".split())


# arobaini and arubaini are both in the dictionaries
WAYS_OF = {"arobaini": ("arobaini", "arubaini"), "(na)": ("(na)",), "st": ("seint",), "chad": ("chad",), "george": ("joji",), "co": ("ko",), "youtube": ("yutub",)}


class Swahili(LoanG2P):
    lang = "sw"
    decimal_comma = False
    POINT = "nukta"
    SIGN = {"%": "asilimia", "°": "digrii", "°C": "digrii selsiasi", "°F": "digrii farenhaiti", "$": "dola", "€": "yuro", "£": "pauni", "¥": "yeni", "&": "na", "+": "jumlisha", "=": "sawa na"}
    UNIT = {"km": "kilomita", "m": "mita", "cm": "sentimita", "mm": "milimita", "kg": "kilo", "g": "gramu", "mg": "miligramu", "l": "lita", "ml": "mililita",
            "km2": "kilomita za mraba", "ha": "hekta", "mph": "maili kwa saa", "ft": "futi"}
    SHORT = {"bw": "bwana", "bi": "bibi", "dkt": "daktari", "dr": "daktari", "prof": "profesa", "mh": "mheshimiwa", "dk": "daktari", "dak": "daktari", "nk": "na kadhalika", "tsh": "shilingi", "ksh": "shilingi"}
    WORDS = frozenset({"bi", "dr", "mh"})
    SOUND = {"r": "ɾ", "ɛ": "e", "ɔ": "o", "ʒ": "ʃ", "ə": "a"}
    FOREIGN = re.compile(r"[xq]|c(?!h)|([bcdfgklprstvz])\1|ph|ck|wh|oo[kmdnt]$|ee[kdmnptl]$|ea[mdkr]$|[^aeiou]$|[^aeioun]y[^aeiou]|^y[^aeiou]|[^aeiou]e$(?<=[bcgkst][lr]e)|[^aeiou]{5}")
    RESPELL = ((r"ck|q(?!u)|qu(?=[ei])", "k"), (r"qu", "kw"), (r"tch", "ch"), (r"sch", "sh"), (r"ph", "f"), (r"c(?=[eiy])", "s"), (r"c(?!h)", "k"), (r"x", "ks"),
               (r"([bdfgklprstvz])\1", r"\1"), (r"ee", "i"), (r"oo(?=[kmdnt]$)", "u"), (r"wh", "w"), (r"(?<=[^aeiou])y(?=$|[^aeiouw])", "i"))

    def known(self, word: str) -> bool:
        return word in OWN or word in WAYS_OF

    def number(self, digits: str) -> list[str] | None:
        """Only the last "na" of a number is always said: "elfu moja (na) mia tisa (na) tisini na nane". Before
        a round ten at the end it is free too: "mia mbili (na) hamsini". 100,000 is "laki moja"."""
        whole = digits.replace(",", "")
        if whole.isdigit() and 10 ** 5 <= int(whole) < 10 ** 6 and int(whole) % 10 ** 5 == 0:
            return ["laki", *super().number(str(int(whole) // 10 ** 5))]
        out = " ".join(super().number(digits) or ()).split()
        big = {"kumi", "ishirini", "thelathini", "arobaini", "hamsini", "sitini", "sabini", "themanini", "tisini", "mia"}
        return ["(na)" if w == "na" and out[k + 1] in big else w for k, w in enumerate(out)]

    def part(self, n: int, m: int) -> list[str]:
        """1/2 is nusu, 3/4 robo tatu, 2/3 theluthi mbili, 2/5 mbili juu ya tano."""
        many = [] if n == 1 and m == 4 else self.number(str(n))
        return ["nusu"] if m == 2 else [{3: "theluthi", 4: "robo"}[m], *many] if m < 5 else [*many, "juu", "ya", *self.number(str(m))]

    def _tokens(self, text: str):
        """What is counted comes first: "5 km" is kilomita tano, "25%" asilimia ishirini na tano."""
        out = []
        shown = text
        text = re.sub(r"\bn\.\s?k\.", lambda m: "nk".ljust(len(m.group())), text)          # "n.k.", the same length
        text = re.sub(r"(?<=\d) ?K[Mmg]\b", lambda m: m.group().lower(), text)              # 160 Km/h
        for t, span, parts in fractions(nth(super()._tokens(text), text, adapt(self.SOUND)), text, self.part):
            last = out[-1] if out else None
            if re.fullmatch("I{1,3}|IV|VI{0,3}", t) and last and last[0].lower() in ("wa", "ya", "vya", "cha", "la", "za", "dunia"):
                parts = {"moja": ["kwanza"], "mbili": ["pili"], "i": ["kwanza"]}.get(parts[-1] if parts else "", parts)     # Elizabeth wa II
            if last and last[2] and last[0][-1:].isdigit() and parts and (t in self.UNIT or t in self.SIGN and t not in "&+=") and text[last[1][1]:span[0]].strip() == "":
                k = len(parts) - 2 if parts[-2:] == ["kwa", "saa"] else len(parts)      # "kilomita tisini kwa saa"
                out[-1] = (last[0], (last[1][0], span[1]), parts[:k] + last[2] + parts[k:])
            else:
                if parts and len(parts) > 1 and any(c.isdigit() for c in t) and parts[-1] in ("dola", "yuro", "pauni"):
                    parts = parts[-1:] + parts[:-1]
                out.append((shown[slice(*span)] if t[:1] == "k" else t, span, parts))
        return address(letters(out, text, named(), self.SOUND), text, ["nukta"], "\0dabalju")

    def say(self, word: str, before: str = "", after: str = "") -> str | list[str]:
        if word[:1] == "\0":                                   # a letter, given in sounds
            return word[1:]
        return super().say(word, before, after)

    def read(self, word: str, before: str, after: str) -> list[str]:
        parts = [p for p in word.split("-") if p]
        if len(parts) > 1:
            parts = [self.read(p, "", "") for p in parts]
            return ["".join(p[min(i, len(p) - 1)] for p in parts) for i in range(max(map(len, parts)))]
        if word in WAYS_OF:
            return [x for w in WAYS_OF[word] for x in self.sounds(w)][:4]
        return self.sounds(word)

    def sounds(self, word: str) -> list[str]:
        if word == "(na)":
            return ["(n)(a)"]
        out, i = [], 0
        while i < len(word):
            for a, b in _SOUNDS:
                if word.startswith(a, i):
                    out.append(b)
                    i += len(a)
                    break
            else:
                i += 1
        w = re.sub(r"([mn])\1", r"\1(\1)", "".join(out))        # "mmoja", "nne": one long sound
        v = w.translate({ord("ð"): "d", ord("θ"): "t", ord("ɣ"): "g", ord("x"): "h", ord("ɾ"): "r"})
        v = re.sub("i(?=[aeou])", "i͡j", re.sub("u(?=[aeio])", "u͡w", v))      # a light glide between unlike vowels
        v = v.replace("d͡ʒ", "ɟ")
        if word in OWN and word[-2:] in ("am", "um"):           # "wataalam" is also written wataalamu
            v += "u"
        z = w.replace("ð", "z").replace("θ", "s")
        return [w, v] + ([z] if z != w else [])


def build() -> Swahili:
    return Swahili()
