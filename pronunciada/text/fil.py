"""Filipino (standard Tagalog of Manila), as read aloud by educated speakers.

The spelling is close to the sounds, with these gaps. "ng" and "mga" are short forms of nang and manga. The
glottal stop is written only as a hyphen or an accent. It stands between two vowels and ends many words ("hindi",
"wala"), and is not asked for: the letters do not show it and the speech model does not hear it. In the last
syllable o and u, and e and i, are not kept apart. English words keep their spelling and are said the English way.
A number written in digits is read in Filipino or in English: years, percentages, decimals and measures mostly in
English, things that are counted mostly in Filipino. The day of the month is also said in Spanish ("a-otso").
"""
from __future__ import annotations

import re

from ._id_text import address, fractions, letters, named, scaled
from ._loan import LoanG2P, english

# whole words: short forms and words whose usual sound is not what the letters say
WHOLE = {k: v.split(",") for k, v in (x.split("=") for x in """
ng=naŋ,nəŋ mga=maŋa,məŋa ay=a͡j,e at=at,a may=ma͡j,me kay=ka͡j,ke mayroon=ma͡jroon,meron mayroong=ma͡jrooŋ,meroŋ
iyon=ijon,jon iyan=ijan,jan iyong=ijoŋ,joŋ iyo=ijo,jo kaysa=ka͡jsa,kesa mobile=moba͡jl,mobil,mobel ebay=ibe͡j,iba͡j st=se͡jnt co=ko com=kom google=gugel new=nju mr=misteɾ mrs=misis jr=dʒunjoɾ
""".split())}
# English words that the letters do not give away
ENGLISH = frozenset("""
airline airport apartment app apps armies assist audio band bandwidth beltway bike binder bird bison blade blog bloke bonus broadcast budget cruiser
desktop dinosaur display download drone edit email engine fountain frame gazebo goal grid hardware hello hiking homeostasis hominid hostel hybrid
imaging impulse interior internet kayaking laptop line live mainland media microwave midterm mile mobile model modem module mortgage mural network
news note online outbreak pilgrimage plum podcast polymorphic pound premium prime print printer pub radar rate ride roller royalties rugby sample
satellite scale server shuttle site skate slang sloth smartphone snowboard software solar spam sport stamp staple stop storyboarding style subtitle
subprime superb switch tablet tarpaulin telecommute television time timeline title tool touring trailer train training transgender trunk update upload wave
website weekend wild wireless world writer
""".split())
# e at the end is said in these although English has the same letters
NATIVE = frozenset("""
base parte tanke korte tore klase bise sine dose tagine ate kape tape sige pare sale mesa ale base bote dote kote pase babae lalake kalye karate
pook umookupa nanonood manonood panonood manood noon doon roon loob poon totoo naroon ganoon mayroon
""".split())

# the English numbers, the Spanish days of the month and the English units in Filipino sounds
_EN = dict(zip([*range(20), *range(20, 100, 10)], """siɾo wan tu tɾi foɾ fa͡jv siks seven e͡jt na͡jn ten ileven twelv teɾtin foɾtin fiftin sikstin seventin
e͡jtin na͡jntin twenti teɾti foɾti fifti siksti seventi e͡jti na͡jnti""".split()))
_ES = "- uno dos tɾes kwatɾo siŋko sa͡js sjete otso nwebe djes onse dose tɾese katoɾse kinse disisa͡js disisjete disiotso disinwebe bejnte".split()
_EN_UNIT = {"%": "peɾsent", "km": "kilomiteɾ", "m": "miteɾ", "cm": "sentimiteɾ", "mm": "milimiteɾ", "kg": "kilo", "mph": "ma͡jls peɾ awaɾ",
            "kph": "kilomiteɾs peɾ awaɾ", "ft": "fit"}
_MONTH = frozenset("enero pebrero marso abril mayo hunyo hulyo agosto setyembre septyembre oktubre nobyembre disyembre".split())


def _english(n: int, year: bool = False) -> str:
    """1981 -> "na͡jntin e͡jti wan"."""
    if n < 20 or n < 100 and n % 10 == 0:
        return _EN[n]
    if n < 100:
        return _EN[n // 10 * 10] + _EN[n % 10]
    if year and 1100 <= n < 2000 and n % 100:
        return _english(n // 100) + ("o" if n % 100 < 10 else "") + _english(n % 100)
    for base, word in ((10 ** 9, "biljon"), (10 ** 6, "miljon"), (1000, "ta͡wsan(d)"), (100, "handɾed")):
        if n >= base:
            return _english(n // base) + word + (_english(n % base) if n % base else "")
    return ""


def _spanish(n: int) -> str:
    """The minutes of the hour: 46 -> kuwarenta'y sais."""
    if n < 21:
        return _ES[n]
    ten = {2: "bejnti", 3: "tɾejnta", 4: "kwaɾenta", 5: "siŋkwenta"}[n // 10]
    return ten + ("" if n % 10 == 0 else ("" if n < 30 else "j") + _ES[n % 10])


def _ordinal(n: int) -> str:
    """19 -> "na͡jntint", as in 19th."""
    last = n % 10 if n > 20 else n
    odd = {1: "feɾst", 2: "sekond", 3: "teɾd", 5: "fift", 9: "na͡jnt", 12: "twelft"}
    if last in odd:
        return (_EN[n - last] if n > 20 else "") + odd[last]
    return _english(n)[:-1] + "iet" if n > 19 and last == 0 else _english(n) + "t"


_VOWEL = "aeiou"
_TWO = {"ts": "C", "sh": "ʃ"}      # C, D and T: sounds that speakers join or keep apart, see read()
_ONE = {"a": "a", "e": "e", "i": "i", "o": "o", "u": "u", "b": "b", "k": "k", "d": "d", "g": "g", "h": "h", "l": "l", "m": "m", "n": "n", "p": "p", "r": "ɾ",
        "s": "s", "t": "t", "w": "w", "y": "j", "f": "f", "v": "v", "z": "z", "c": "k", "j": "d͡ʒ", "q": "k", "x": "ks", "'": "", "’": ""}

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
    SIGN = {"%": "porsiyento", "°": "digri", "°C": "digri selsiyus", "°F": "digri parenhayt", "$": "dolyar", "€": "yuro", "£": "libra", "¥": "yen", "₱": "piso", "&": "at", "+": "at", "=": "ay"}
    UNIT = {"km": "kilometro", "m": "metro", "cm": "sentimetro", "mm": "milimetro", "kg": "kilo", "g": "gramo", "mg": "miligramo", "l": "litro", "ml": "mililitro",
            "km2": "kilometro kuwadrado", "ha": "ektarya", "mph": "milya bawat oras", "kph": "kilometro bawat oras", "ft": "piye", "mi": "milya"}
    SCALE = frozenset("daan libo milyon bilyon trilyon million billion trillion".split())
    SHORT = {"atbp": "at iba pa", "g": "ginoong", "gng": "ginang", "bb": "binibini", "dr": "doktor", "dra": "doktora", "hal": "halimbawa", "blg": "bilang", "p": "piso"}
    WORDS = frozenset({"g", "p", "hal", "dr"})
    MONEY = {"php": "piso", "us": "dolyar", "usd": "dolyar", "aud": "dolyar"}
    WAYS = 6
    FOREIGN = re.compile(r"[cfjqvxz]|(bb|dd|ll|mm|nn|pp|rr|ss|tt|ee)|ck|[stpw]h|gh|[^aeiou]y$|oo[kmldt]|[aeou]y?[^aeiouyng]e$|[^aeiouynwr][bdgkptmnls]$|[lr][bdgkptmnls]$|nd$|nt$|nk$|ea[a-z]|ou[a-z]|^(?:wr|kn)")
    RESPELL = ((r"ck|qu(?=[ei])|q", "k"), (r"sch|sh", "sh"), (r"tch|ch", "ts"), (r"ph", "f"), (r"th(?!ala)", "t"), (r"c(?=[eiy])", "s"), (r"c", "k"), (r"ll(?=[aeiou])", "ly"),
               (r"([bdfglmnprst])\1", r"\1"), (r"j(?=[aeou])", "dy"), (r"ee", "i"), (r"ou", "u"), (r"x", "ks"), (r"(?<=[^aeiou])y$", "i"))

    def known(self, word: str) -> bool:
        return word in WHOLE or word in NATIVE

    def number(self, digits: str) -> list[str] | None:
        if re.fullmatch(r"\d+\.00", digits):                    # a full hour: "12.00"
            digits = digits[:-3]
        if re.fullmatch(r"\d{1,3}(\.\d{3}){2,}", digits):         # 1.000.000, the other sign
            digits = digits.replace(".", "")
        digits = re.sub(r"^(\d+),(\d\d?)$", r"\1.\2", digits)               # 1,5
        whole, dot, rest = digits.replace(",", "").replace(" ", "").partition(".")
        if not whole.isdigit() or len(whole) > 12:
            return [_UNITS[int(d)] for d in digits if d.isdigit()]
        return _count(int(whole)) + (["punto"] + [_UNITS[int(d)] for d in rest if d.isdigit()] if dot else [])

    def _tokens(self, text: str):
        out = fractions(self.clock(super()._tokens(text), text), text, self.part)
        out = address(letters(out, text, named(), self.SOUND), text, ["\0dot"], "\0dabolju")
        for k, (t, span, parts) in enumerate(out):
            if t == "I" and k and out[k - 1][0] == "Pandaigdig":           # Digmaang Pandaigdig I
                out[k] = (t, span, ["isa"])
        for k in range(1, len(out)):                # "5 km", "5%": the number takes the linker
            t, span, parts = out[k - 1]
            if t[-1:].isdigit() and parts and (out[k][0] in self.UNIT or out[k][0] in self.SIGN and out[k][0] not in "&+="):
                out[k - 1] = (t, span, _link(parts))
        return [self.both(out, k) for k in range(len(out))]

    @staticmethod
    def part(n: int, m: int) -> list[str]:
        """1/2 is kalahati, 3/4 tatlong kapat, 2/3 dalawang katlo."""
        if m == 2:
            return ["kalahati"]
        return [*_link(_count(n)), {3: "katlo", 4: "kapat"}.get(m) or "ka" + _count(m)[0]]

    @staticmethod
    def clock(out: list, text: str) -> list:
        """The hour after "alas" is Spanish: alas-10 "alas-diyes", alas 8:46 "alas-otso kuwarenta'y sais". "ika-2" is ikalawa,
        "19th" and "a.m." are English."""
        new, k = [], 0
        while k < len(out):
            t, span, parts = out[k]
            low, prev = t.lower(), new[-1] if new else ("", (0, 0), None)
            gap = text[prev[1][1]:span[0]]
            near = prev[0].lower().rstrip("-")
            digit = t.isdigit() and len(t) < 3
            if digit and near in ("alas", "ala") and gap in (" ", "-") and 0 < int(t) < 13:
                parts = ["/" + _ES[int(t)]]
                m = re.match(r":([0-5]\d)(?!\d)", text[span[1]:])
                new.append((t, span, ["\0" + _ES[int(t)]]))
                if m and k + 1 < len(out) and out[k + 1][0] == m[1]:
                    k += 1
                    if int(m[1]):
                        new.append((m[1], out[k][1], ["\0" + _spanish(int(m[1]))]))
                k += 1
                continue
            if digit and near == "ika" and gap in ("", "-") and 0 < int(t) < 4:
                new[-1] = (text[prev[1][0]:span[1]], (prev[1][0], span[1]), ["ika" + {1: "isa", 2: "lawa", 3: "tlo"}[int(t)]])
                k += 1
                continue
            if low in ("st", "nd", "rd", "th") and prev[0].isdigit() and not gap and len(prev[0]) < 3:
                new[-1] = (prev[0] + t, (prev[1][0], span[1]), ["\0" + _ordinal(int(prev[0]))])
                k += 1
                continue
            if low in ("a", "p") and k + 1 < len(out) and out[k + 1][0].lower() == "m" and text[span[1]:out[k + 1][1][0]] == "." and prev[0][-1:].isdigit():
                k += 1
                new.append((text[span[0]:out[k][1][1]], (span[0], out[k][1][1]), ["\0" + ("e͡jem" if low == "a" else "piem")]))
                k += 1
                continue
            new.append((t, span, parts))
            k += 1
        return new

    def both(self, out: list, k: int):
        """The token with its number as one word that holds every way to say it: "=limang daan=/fa͡jvhandɾed"."""
        t, span, parts = out[k]
        after = out[k + 1][0] if k + 1 < len(out) else ""
        if parts and t == "km" and " ".join(parts) == self.UNIT["kph"]:             # 80 km/h
            return t, span, ["=/" + _EN_UNIT["kph"].replace(" ", "") + "=" + self.UNIT["kph"]]
        if parts and t in _EN_UNIT and " ".join(parts) == self.UNIT.get(t, self.SIGN.get(t)) and k and out[k - 1][0][-1:].isdigit():
            return t, span, ["=/" + _EN_UNIT[t].replace(" ", "") + "=" + " ".join(parts)]
        m = re.fullmatch(r"(\d{1,3}(?:,\d{3})+|\d{1,9})(?:\.(\d+))?", t)
        if not parts or not m or len(parts) > 1 and parts[-1] in self.SIGN.values():
            return out[k]
        n, rest = int(m.group(1).replace(",", "")), m.group(2) or ""
        rest = "" if rest == "00" else rest
        if n >= 10 ** 6:                                        # too long to be one word
            return out[k]
        year = 1100 <= n < 2100 and "," not in t and not rest
        en = _english(n, year) + ("po͡jnt" + "".join(_EN[int(d)] for d in rest) if rest else "")
        ways = ["/" + en, " ".join(parts)]
        date = k and out[k - 1][0].lower() in _MONTH and 0 < n < 21
        if date:
            ways.append("/" + _ES[n])
        if not (year or rest or date or after in _EN_UNIT):
            ways.reverse()
        return t, span, ["=" + "=".join(ways)]

    def digits(self, ways: list[str]) -> list[str]:
        """Every way to say a number, the usual sounds of each first; "/" marks one given in sounds."""
        out = []
        for way in ways:
            if way[0] == "/":
                out.append([way[1:]])
                continue
            said = [r if isinstance(r, list) else [r] for r in map(self.say, way.split())]
            out.append(["".join(r[min(i, len(r) - 1)] for r in said) for i in range(max(map(len, said)))])
        return [w[0] for w in out] + [x for w in out for x in w[1:]]

    def money(self, out: list) -> list:
        coins = frozenset(("dolyar", "yuro", "libra", "piso", "yen"))
        out = scaled(super().money(out), self.SCALE, coins, _link)
        return [(t, sp, _link(p[:-1]) + p[-1:] if p and len(p) > 1 and any(c.isdigit() for c in t) and p[-1] in coins else p) for t, sp, p in out]

    def say(self, word: str, before: str = "", after: str = "") -> str | list[str]:
        if word[:1] == "\0":                                   # given in sounds
            return word[1:]
        word = word.replace("ñ", "ny").replace("Ñ", "NY" if word.isupper() else "Ny")       # before accents are dropped
        low = word.lower()
        if low[:1] == "=":
            return self.digits(low[1:].split("="))
        if low in ("ang", "ng", "nang") and after[:1] in ("m", "b", "p"):     # "ang bata" runs together as "am bata"
            w = WHOLE.get(low, ["aŋ" if low == "ang" else "naŋ"])
            return [*w, w[0][:-1] + "m", *([w[0][:-1]] if after == "mga" else [])]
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
            r = [r[1], r[0], *r[2:]] if len(r) > 1 and not self.FOREIGN.search(low) else r
        else:
            r = super().say(word, before, after)
        # the open vowel of "John" and "laptop" is an a for many
        if len(r) > 1 and "ɑ" in (english(low) or ()) and "o" in low and (word[:1].isupper() or self.FOREIGN.search(low)):
            r = [*r[:2], re.sub("o(?=[^aeiou]+$)", "a", r[0]), *r[2:]]
        return r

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
                out.append({"d": "D", "s": "ʃ", "t": "T", "n": "ɲ"}[c])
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
        made = "".join(out)
        w = made.translate({ord("z"): "s", ord("C"): "t͡ʃ", ord("D"): "d͡ʒ", ord("T"): "t͡ʃ"})
        # the ways speakers vary; z keeps its sound in names, "petsa" and "medyo" are also said letter by letter
        v = made.translate({ord("C"): "t͡s", ord("D"): "d͡j", ord("T"): "t͡j"})
        v = re.sub("s(?=i?j)|ʃ", "s͡j", v)
        v = re.sub("i(?=[^aeiou]*$)", "e", re.sub("o(?=[^aeiou]*$)", "u", v))
        v = re.sub("^es(?=[ptk])", "is", v).replace("ɾ", "r")
        u = re.sub(r"s\(i\)j", "ʃ", re.sub(r"n\(i\)j", "ɲ", re.sub(r"d\(i\)j", "d͡ʒ", re.sub(r"t\(i\)j", "t͡ʃ", w))))
        u = re.sub("e(?=[^aeiou]*$)", "i", re.sub("u(?=[^aeiou]*$)", "o", u))
        return [w, v, u]


def build() -> Filipino:
    return Filipino()
