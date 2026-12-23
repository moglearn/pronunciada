"""Filipino (standard Tagalog of Manila), as read aloud by educated speakers.

The spelling is close to the sounds, with these gaps. "ng" and "mga" are short forms of nang and manga. The
glottal stop is written only as a hyphen or an accent. It stands between two vowels and ends many words ("hindi",
"wala"), and is not asked for: the letters do not show it and the speech model does not hear it. In the last
syllable o and u, and e and i, are not kept apart. English words keep their spelling and are said the English way.
"""
from __future__ import annotations

import re

from ._loan import LoanG2P

# whole words: short forms and words whose usual sound is not what the letters say
WHOLE = {k: v.split(",") for k, v in (x.split("=") for x in """
ng=naŋ,nəŋ mga=maŋa,məŋa ay=a͡j,e at=at,a may=ma͡j,me kay=ka͡j,ke mayroon=ma͡jroon,meron mayroong=ma͡jrooŋ,meroŋ
iyon=ijon,jon iyan=ijan,jan iyong=ijoŋ,joŋ iyo=ijo,jo
""".split())}
# English words that the letters do not give away
ENGLISH = frozenset("""
airline airport apartment app apps armies assist audio band bandwidth beltway bike binder bird bison blade blog bloke bonus broadcast budget cruiser
desktop dinosaur display download drone edit email engine fountain frame gazebo goal grid hardware hello hiking homeostasis hominid hostel hybrid
imaging impulse interior internet kayaking laptop line live mainland media microwave midterm mile mobile model modem module mortgage mural network
news note online outbreak pilgrimage plum podcast polymorphic pound premium prime print printer pub radar rate ride roller royalties rugby sample
satellite scale server shuttle site skate slang sloth smartphone snowboard software solar spam sport stamp staple stop storyboarding style subtitle
superb switch tablet tarpaulin telecommute television time timeline title tool touring trailer train training transgender trunk update upload wave
website weekend wild wireless world writer
""".split())
# e at the end is said in these although English has the same letters
NATIVE = frozenset("""
base parte tanke korte tore klase bise sine dose tagine ate kape tape sige pare sale mesa ale base bote dote kote pase babae lalake kalye karate
pook umookupa nanonood manonood panonood manood noon doon roon loob poon totoo naroon ganoon mayroon
""".split())

_VOWEL = "aeiou"
_TWO = {"ts": "t͡ʃ", "sh": "ʃ"}
_ONE = {"a": "a", "e": "e", "i": "i", "o": "o", "u": "u", "b": "b", "k": "k", "d": "d", "g": "g", "h": "h", "l": "l", "m": "m", "n": "n", "p": "p", "r": "ɾ",
        "s": "s", "t": "t", "w": "w", "y": "j", "f": "f", "v": "v", "z": "s", "c": "k", "j": "d͡ʒ", "q": "k", "x": "ks", "'": "", "’": ""}

_UNITS = "sero isa dalawa tatlo apat lima anim pito walo siyam".split()
_TEENS = "sampu labing-isa labindalawa labintatlo labing-apat labinlima labing-anim labimpito labingwalo labinsiyam".split()
_TENS = "- sampu dalawampu tatlumpu apatnapu limampu animnapu pitumpu walumpu siyamnapu".split()


def _link(words: list[str]) -> list[str]:
    """The linker that joins a number to what it counts: "limang libo", "apat na libo"."""
    w = words[-1]
    if w[-1] in _VOWEL:
        return words[:-1] + [w + "ng"]
    return words[:-1] + [w + "g"] if w[-1] == "n" else words + ["na"]


def _count(n: int) -> list[str]:
    if n < 10:
        return [_UNITS[n]]
    if n < 20:
        return [_TEENS[n - 10]]
    if n < 100:
        return [_TENS[n // 10]] if n % 10 == 0 else [_TENS[n // 10] + "'t", _UNITS[n % 10]]
    for base, word in ((10 ** 9, "bilyon"), (10 ** 6, "milyon"), (1000, "libo"), (100, "daan")):
        if n >= base:
            k, rest = divmod(n, base)
            head = _link(_count(k)) + ["raan" if base == 100 and k in (4, 6, 9) else word]
            if not rest:
                return head
            return head + (["at"] if rest < 100 else []) + _count(rest)      # "isang daan at lima"
    return []


class Filipino(LoanG2P):
    lang = "fil"
    decimal_comma = False
    SOUND = {"ɛ": "e", "ʒ": "ʃ", "ɔ": "o", "r": "ɾ"}
    POINT = "punto"
    SIGN = {"%": "porsiyento", "°": "digri", "°C": "digri selsiyus", "°F": "digri parenhayt", "$": "dolyar", "€": "yuro", "£": "libra", "₱": "piso", "&": "at", "+": "at", "=": "ay"}
    UNIT = {"km": "kilometro", "m": "metro", "cm": "sentimetro", "mm": "milimetro", "kg": "kilo", "g": "gramo", "mg": "miligramo", "l": "litro", "ml": "mililitro",
            "km2": "kilometro kuwadrado", "ha": "ektarya", "mph": "milya bawat oras", "kph": "kilometro bawat oras", "ft": "piye"}
    SHORT = {"atbp": "at iba pa", "g": "ginoong", "gng": "ginang", "bb": "binibini", "dr": "doktor", "dra": "doktora", "hal": "halimbawa", "blg": "bilang", "p": "piso"}
    WORDS = frozenset({"g", "p", "hal", "dr"})
    MONEY = {"php": "piso", "us": "dolyar"}
    FOREIGN = re.compile(r"[cfjqvxz]|(bb|dd|ll|mm|nn|pp|rr|ss|tt|ee)|ck|[stpw]h|gh|[^aeiou]y$|oo[kmldt]|[aeou]y?[^aeiouyng]e$|[^aeiouynwr][bdgkptmnls]$|[lr][bdgkptmnls]$|nd$|nt$|nk$|ea[a-z]|ou[a-z]|^(?:wr|kn)")
    RESPELL = ((r"ck|qu(?=[ei])|q", "k"), (r"sch|sh", "sh"), (r"tch|ch", "ts"), (r"ph", "f"), (r"th(?!ala)", "t"), (r"c(?=[eiy])", "s"), (r"c", "k"), (r"ll(?=[aeiou])", "ly"),
               (r"([bdfglmnprst])\1", r"\1"), (r"j(?=[aeou])", "dy"), (r"ee", "i"), (r"ou", "u"), (r"x", "ks"), (r"z", "s"), (r"(?<=[^aeiou])y$", "i"))

    def known(self, word: str) -> bool:
        return word in WHOLE or word in NATIVE

    def number(self, digits: str) -> list[str] | None:
        whole, dot, rest = digits.replace(",", "").replace(" ", "").partition(".")
        if not whole.isdigit() or len(whole) > 12:
            return [_UNITS[int(d)] for d in digits if d.isdigit()]
        return _count(int(whole)) + (["punto"] + [_UNITS[int(d)] for d in rest if d.isdigit()] if dot else [])

    def _tokens(self, text: str):
        out = super()._tokens(text)
        for k in range(1, len(out)):                # "5 km", "5%": the number takes the linker
            t, span, parts = out[k - 1]
            if t[-1:].isdigit() and parts and (out[k][0] in self.UNIT or out[k][0] in self.SIGN and out[k][0] not in "&+="):
                out[k - 1] = (t, span, _link(parts))
        return out

    def money(self, out: list) -> list:
        out = super().money(out)
        return [(t, sp, _link(p[:-1]) + p[-1:] if p and len(p) > 1 and any(c.isdigit() for c in t) and p[-1] in ("dolyar", "yuro", "libra", "piso") else p) for t, sp, p in out]

    def say(self, word: str, before: str = "", after: str = "") -> str | list[str]:
        word = word.replace("ñ", "ny").replace("Ñ", "NY" if word.isupper() else "Ny")       # before accents are dropped
        low = word.lower()
        if low in WHOLE:
            return WHOLE[low]
        if "-" in word:                             # "nag-aaral", "i-download", "taga-Canada"
            parts = [self.say(p) for p in word.split("-") if p]
            parts = [[p] if isinstance(p, str) else p for p in parts]
            return ["".join(p[min(i, len(p) - 1)] for p in parts) for i in range(max(map(len, parts)))]
        m = re.fullmatch(r"(.{2,})['’](t|y|ng)", low)
        if m:
            rest = self.say(m.group(1))
            rest = [rest] if isinstance(rest, str) else rest
            return [r + {"t": "t", "y": "͡j", "ng": "ŋ"}[m.group(2)] for r in rest]
        if low in ENGLISH:
            word = word[:1].upper() + low[1:]
            r = super().say(word)
            return [r[1], r[0], *r[2:]] if len(r) > 1 and not self.FOREIGN.search(low) else r
        return super().say(word, before, after)

    def read(self, word: str, before: str, after: str) -> list[str]:
        out, i, n = [], 0, len(word)
        while i < n:
            c, two, nxt = word[i], word[i:i + 2], word[i + 1:i + 2]
            glide = i > 0 and word[i - 1] not in _VOWEL and word[i + 2:i + 3] in tuple(_VOWEL)       # "siya", "kuwento"
            if two == "ng":
                g = word[i + 2:i + 3] in ("l", "r") and not re.match(r"[pmn]ang", word) or word[i + 2:i + 3] == "g"
                out.append("ŋg" if g else "ŋ")
                i += 3 if word[i + 2:i + 3] == "g" else 2
                continue
            if two in _TWO:
                out.append(_TWO[two])
                i += 2
                continue
            if nxt == "y" and word[i + 2:i + 3] and word[i + 2] in _VOWEL and c in "dstn":
                out.append({"d": "d͡ʒ", "s": "ʃ", "t": "t͡ʃ", "n": "ɲ"}[c])
                i += 2
                continue
            if glide and two in ("iy", "uw"):
                out.append("(%s)" % c + _ONE[nxt])
                i += 2
                continue
            if c in _VOWEL and nxt and nxt in "yw" and word[i + 2:i + 3] not in tuple(_VOWEL):
                out.append(c + "͡" + _ONE[nxt])
                i += 2
                continue
            if c == "n" and nxt and nxt in "kg":
                out.append("ŋ")
            else:
                out.append(_ONE.get(c, ""))
            i += 1
        w = "".join(out)
        # the ways speakers vary
        v = re.sub("s(?=i?j)|ʃ", "s͡j", w)
        v = re.sub("i(?=[^aeiou]*$)", "e", re.sub("o(?=[^aeiou]*$)", "u", v))
        v = re.sub("^es(?=[ptk])", "is", v).replace("ɾ", "r")
        u = re.sub(r"s\(i\)j", "ʃ", re.sub(r"n\(i\)j", "ɲ", re.sub(r"d\(i\)j", "d͡ʒ", re.sub(r"t\(i\)j", "t͡ʃ", w))))
        u = re.sub("e(?=[^aeiou]*$)", "i", re.sub("u(?=[^aeiou]*$)", "o", u))
        return [w, v, u]


def build() -> Filipino:
    return Filipino()
