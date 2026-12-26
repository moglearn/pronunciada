"""Standard Turkish of Istanbul.

The spelling is close to the sounds. What needs rules: ğ (lengthens the vowel before it, or is a
glide), the short vowels that merge in quick speech, n before a lip or back consonant, h and r where
they weaken, d and b at the end of a word, the suffix after an apostrophe, the two letters i, and
the letters of foreign words.
"""
from __future__ import annotations

import re
import unicodedata

from ._id_text import address, early, fractions, scaled, times
from ._rules import RuleG2P, shouted
from .ipa import VOWELS

BACK, FRONT = "aıouâû", "eiöüî"
VOWEL = BACK + FRONT
ROUND = "ouöüû"
# the usual reading first, then what else natives say
SOUND = {
    "a": ("a", "ɑ"), "e": ("e", "æ", "ɛ"), "ı": ("ɯ", "ə", "ɨ"), "i": ("i",), "o": ("o", "ʊ"), "ö": ("ø", "œ"),
    "u": ("u",), "ü": ("y",), "â": ("a", "ɑ", "æ"), "î": ("i",), "û": ("u",),
    "b": ("b",), "c": ("d͡ʒ",), "ç": ("t͡ʃ",), "d": ("d",), "f": ("f",), "g": ("g",), "h": ("h",), "j": ("ʒ",),
    "k": ("k",), "l": ("l",), "m": ("m",), "n": ("n",), "p": ("p",), "r": ("ɾ", "r"), "s": ("s",), "ş": ("ʃ",),
    "t": ("t",), "v": ("v",), "y": ("j",), "z": ("z",),
}
FOREIGN = [("sch", "ş"), ("khr", "kr"), ("khl", "kl"), ("ck", "k"), ("qu", "kv"), ("tch", "ç"), ("ch", "ç"), ("x", "ks"), ("q", "k"),
           ("w", "v"), ("ä", "e"), ("á", "a"), ("à", "a"), ("ã", "a"), ("é", "e"), ("è", "e"), ("ê", "e"), ("ë", "e"),
           ("í", "i"), ("ì", "i"), ("ï", "i"), ("ó", "o"), ("ò", "o"), ("ô", "o"), ("õ", "o"), ("ú", "u"), ("ñ", "ny"),
           ("š", "ş"), ("ž", "j"), ("č", "ç"), ("ß", "s"), ("ø", "ö"), ("å", "o"), ("æ", "e"), ("ə", "e")]
LETTER = dict(zip("abcçdefgğhıijklmnoöprsştuüvyzqwx",
                  "a be ce çe de e fe ge yumuşak-ge he ı i je ke le me ne o ö pe re se şe te u ü ve ye ze kü ve iks".split()))
UNITS = {"km/h": "kilometre", "km/s": "kilometre", "m/s": "metre bölü saniye", "km²": "kilometrekare", "km2": "kilometrekare", "m²": "metrekare",
         "m2": "metrekare", "cm²": "santimetrekare", "cm2": "santimetrekare", "mm²": "milimetrekare", "mm2": "milimetrekare",
         "km³": "kilometreküp", "km3": "kilometreküp", "m³": "metreküp", "m3": "metreküp", "cm³": "santimetreküp",
         "cm3": "santimetreküp", "mm³": "milimetreküp", "mm3": "milimetreküp"}
ENGLISH = {"gps": "ci pi es", "cd": "si di", "dvd": "di vi di", "tv": "te ve", "pc": "pi si", "usb": "u es bi",
           "bbc": "bi bi si", "cnn": "si en en", "nba": "en bi ey", "fbi": "ef bi ay", "cia": "si ay ey", "it": "ay ti",
           "ip": "ay pi", "mri": "em ar ay", "ceo": "si i o", "abc": "ey bi si", "ucla": "yu si el ey", "usa": "yu es ey"}
# k, g and l said at the front of the mouth before a, u: written with ^ where it is written at all
PALATAL = [("kâ", "kâ"), ("gâ", "gâ"), ("kû", "kû"), ("gû", "gû"),
           (r"\bkağıt|\bkağıd", "kâğıt"), (r"hikaye", "hikâye"), (r"mekan(?!ik|iz)", "mekân"), (r"imkan", "imkân"),
           (r"dükkan", "dükkân"), (r"rüzgar", "rüzgâr"), (r"tezgah", "tezgâh"), (r"bekar", "bekâr"), (r"inkar", "inkâr"),
           (r"\bkatip", "kâtip"), (r"\bkafir", "kâfir"), (r"\bkabus", "kâbus"), (r"\bkainat", "kâinat"),
           (r"\bkamil", "kâmil"), (r"eskar\b", "eskâr"), (r"günahkar", "günahkâr"), (r"fedakar", "fedakâr"),
           (r"sanatkar", "sanatkâr"), (r"yadigar", "yadigâr"), (r"dergah", "dergâh"), (r"güzergah", "güzergâh"),
           (r"ordugah", "ordugâh"), (r"ikametgah", "ikametgâh"), (r"mahkum", "mahkûm"), (r"sükunet", "sükûnet"),
           (r"sükut", "sükût"), (r"aşikar", "aşikâr"), (r"rekat", "rekât"), (r"zekat", "zekât"), (r"\bgavur", "gâvur"),
           (r"istihkam", "istihkâm"), (r"\bkar(?=lılık|lılığ)", "kâr")]
# spelling that says what the rules would miss
WORDS = {
    "ağabey": "abi", "ağabeyi": "abiyi", "ağabeyim": "abim",
    "unesco": "unesko", "unicef": "unisef", "opec": "opek", "acma": "akma", "new": "nü", "michael": "maykıl", "john": "con", "charles": "çarls", "james": "ceyms", "george": "corc", "paul": "pol",
    "peter": "pitır", "steve": "stiv", "joe": "co", "mike": "mayk", "facebook": "feysbuk", "google": "gugıl",
    "twitter": "tvitır", "youtube": "yutub", "online": "onlayn", "show": "şov", "apple": "epıl", "whatsapp": "vatsap", "jerry": "ceri", "x-ray": "iksrey", "microsoft": "maykrosoft",
    "iphone": "ayfon", "wifi": "vayfay", "mail": "meyl", "email": "imeyl", "the": "dı",
    "chicago": "şikago", "cambridge": "kembriç", "harvard": "harvırd", "hollywood": "holivud", "disney": "dizni",
    "shakespeare": "şekspir", "smith": "simit", "loire": "luar",
    "francisco": "fransisko", "casa": "kasa", "canada": "kanada", "cape": "keyp", "corporation": "korporeyşın",
    "cooper": "kuper", "curtis": "kurtis", "garcia": "garsia", "covid": "kovid", "science": "sayıns", "myspace": "mayspeys",
    "macron": "makron", "corona": "korona", "coca": "koka", "cola": "kola", "barcelona": "barselona", "descartes": "dekart",
    "mcdonald": "mekdanıld", "mcdonalds": "mekdanılds", "cappuccino": "kapuçino", "canon": "kanon", "jackson": "cekson",
    "jeff": "cef", "jamie": "ceymi", "johndroe": "condro", "bach": "bah", "chopin": "şopen", "washington": "vaşington",
    "california": "kaliforniya", "cristiano": "kristiyano", "columbia": "kolumbiya",
}
# c is [k] in foreign words: before a consonant, at the end, and in names that begin so
HARD_C = [(r"c(?=t|c[aouı]|q|h[rl])|^c(?=[lr])|(?<=i)c$|^c(?=orr|ost|om|ol|on[^t]|uba|ali|arl|arter|ast|ata)", "k"),
          (r"^c(?=ell|ent|ity)|(?<=[aeiou])c(?=erat)|cc(?=[ei])", "s")]


def lower(text: str) -> str:
    """Lower case the Turkish way: İ is i, I is ı (a foreign name begins with a plain I: Io, Inuit)."""
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"\bI(?=[NncodmbaeuCODMB]|ll|l\b|t(?!ı)|slam|sr)", "i", text)
    return text.replace("İ", "i").replace("I", "ı").lower().replace("i\u0307", "i")


class Turkish(RuleG2P):
    lang = "tr"
    SIGN = {"%": "yüzde", "+": "artı", "=": "eşittir", "¥": "yen", "&": "ve"}
    SCALE = frozenset("bin milyon milyar trilyon bilyon".split())
    UNIT = {"TL": "lira", "l": "litre", "lt": "litre", "ml": "mililitre", "mg": "miligram",
            "sn": "saniye", "dk": "dakika", "sa": "saat", "GB": "gigabayt", "MB": "megabayt", "Hz": "hertz",
            "GHz": "gigahertz", "MHz": "megahertz", "mph": "mil"}
    SHORT = {"prof": "profesör", "vs": "vesaire", "örn": "örneğin", "bkz": "bakınız", "yy": "yüzyıl", "no": "numara",
             "hz": "hazreti", "doç": "doçent", "av": "avukat", "sn": "sayın", "st": "sent", "mr": "mister", "mrs": "misis", "jr": "cunyır",
             "vb": "ve benzeri", "vd": "ve diğerleri"}
    WORDS = frozenset(("no", "av", "hz"))

    # ------------------------------------------------------------------ text
    def number(self, digits: str) -> list[str] | None:
        if re.fullmatch(r"([01]?\d|2[0-4])\.[0-5]\d", digits):          # 11.30 is a time
            h, m = digits.split(".")
            return super().number(h) + (super().number(m) if m != "00" else [])
        if re.fullmatch(r"\d+\.\d\d?", digits):                        # 802.11, 2.5: with the point of other countries
            h, m = digits.split(".")
            return super().number(h) + ["nokta"] + ["sıfır"] * (len(m) - len(m.lstrip("0"))) + (super().number(m) if m.strip("0") else [])
        return super().number(digits)

    def _tokens(self, text):
        # units with a sign or a digit in them stand apart from the number and the words
        units = [(m.group(2), m.span(2), UNITS[m.group(2)]) for m in re.finditer(r"(\d ?)(km/[hs]|m/s|[kcm]?m[²2³3])(?!\w)", text)]
        # before and after Christ
        units += [(m.group(), m.span(), "milattan " + ("önce" if "Ö" in m.group() else "sonra"))
                  for m in re.finditer(r"(?<!\w)M(?:Ö|\. ?Ö\.|S(?= ?\d)|\. ?S\.)(?!\w)", text)]
        for t, (a, b), _ in units:
            text = text[:a] + " " * (b - a) + text[b:]
        out, shout = [], shouted(text)
        for t, span, parts in super()._tokens(text):
            raw, rest = text[slice(*span)], text[span[1]:]
            if raw[0].isalpha() and out and re.fullmatch("[iıuü]?nc[iıuü]", raw) and text[span[0] - 1] in "'’" \
                    and out[-1][1][1] == span[0] - 1 and out[-1][2] and out[-1][0][:1].isdigit():
                _, (a, _), n = out.pop()                                # 5'inci
                span, parts = (a, span[1]), n[:-1] + [ordinal(n[-1])]
                t = text[slice(*span)]
            elif raw.lower() in ("st", "nd", "rd", "th") and out and out[-1][0].isdigit() and out[-1][1][1] == span[0]:
                _, (a, _), n = out.pop()                                # 2nd
                span, parts = (a, span[1]), n[:-1] + [ordinal(n[-1])]
                t = text[slice(*span)]
            elif raw[0].isalpha() and parts == [t.lower()]:
                unit, _, end = re.sub("[’`´ʼ]", "'", raw).partition("'")
                if end and unit in self.UNIT and out and out[-1][0][-1:].isdigit():
                    parts = self.UNIT[unit].split() + [end]             # 360 km'lik
                else:
                    parts = self.spelled(raw, rest, shout)
            elif raw[0].isdigit() and parts and re.match(r"\. +([a-zçğıöşü]|(Dünya|Yüzyıl|Ordu|Cadde|Sokak)\b)", rest):
                parts = parts[:-1] + [ordinal(parts[-1])]               # 19. yüzyıl
            if out and raw == "%" and out[-1][0][0].isdigit() and not rest[:1].isdigit():
                t, (a, _), n = out.pop()                                # 50 % is said like %50
                span, parts = (a, span[1]), parts + (n or [])
                t = text[slice(*span)]
            out.append((t, span, parts))
        out = fractions(early(out, text, ["sıfır"]), text, lambda n, m: [*self.number(str(n)), "bölü", *self.number(str(m))])
        out = scaled(times(address(out, text, ["nokta"], "ve"), ["çarpı"]), self.SCALE, frozenset(v for c, v in self.SIGN.items() if c in "$€£¥₺"))
        return sorted(out + [(t, s, said.split()) for t, s, said in units], key=lambda z: z[1])

    def spelled(self, raw: str, rest: str = "", shout: bool = False) -> list[str]:
        """The words a written word is read as: letters of an abbreviation, then its suffix."""
        head, _, tail = re.sub("[’`´ʼ]", "'", raw).partition("'")
        bits = re.split("[-‐‑]", raw)
        if raw.lower() in WORDS:
            return [raw.lower()]
        if len(bits) > 1 and any(b.isupper() for b in bits) and not shout:
            return [p for b in bits if b for p in self.spelled(b, "", shout)]           # XDR-TB
        low = lower(head)
        if head.isupper() and len(head) > 1 and head.isascii() and not shout:
            low = low.replace("ı", "i")                                 # COVID, FIFA: only a word with Turkish letters has ı
        names = None
        if head.isupper() and len(head) > 1 and not shout and not re.fullmatch("[IVX]+", head):
            if low in ENGLISH:
                names = ENGLISH[low].split()
            elif len(head) <= 3 and not re.fullmatch(f"[^{VOWEL}]?[{VOWEL}][^{VOWEL}][{VOWEL}]?", low) \
                    or not re.search(f"[{VOWEL}]", low) \
                    or re.search(f"^(?!st|sp|sk)[^{VOWEL}]{{3}}|[^{VOWEL}]{{4}}|[^{VOWEL}]{{3}}$", low) or low in ("ab", "abd", "ak", "it"):
                names = [p for c in low for p in LETTER.get(c, c).split("-")]
            else:
                return [low + ("'" + tail if tail else "")]
        elif (len(head) == 1 or len(head) == 2 and head[0] == head[1]) and head.isalpha() and not re.search(f"[{VOWEL}]", low) and low not in WORDS:
            names = [p for c in low for p in LETTER.get(c, c).split("-")]                # H, rr
        elif re.fullmatch("I{1,3}|IV|VI{0,3}|IX|XI{0,3}|XIV|XVI{0,3}|XIX|XXI?", head) and (len(head) > 1 or rest.startswith(". Dünya")):
            n = sum(-v if v < w else v for v, w in zip(*(lambda d: (d, d[1:] + [0]))([dict(I=1, V=5, X=10)[c] for c in head])))
            names = super().number(str(n))
            names = names[:-1] + [ordinal(names[-1])]
        if names:
            return names + [lower(tail)] if tail else names
        return [p for p in re.split("[-‐‑·]", lower(raw)) if p.strip("'’")]

    # ------------------------------------------------------------------ sounds
    def say(self, word: str, before: str = "", after: str = "") -> list[str]:
        head, *tail = re.split("['’ʼ`´‘ʻ·״׳\u200c\u200d]", word)
        if tail and tail[0][:1] in tuple(VOWEL) and head[-1:] in _SOFT and head[-2:-1] in tuple(VOWEL) and head not in _KEEPS and len(re.findall(f"[{VOWEL}]", head)) > 1:
            # Zonguldak'a: written with k, said Zonguldağa; both ways are heard
            plain, soft = (self.say(h + "".join(tail)) for h in (WORDS.get(head, head), head[:-1] + _SOFT[head[-1]]))
            return list(dict.fromkeys(x for p in zip(soft, plain) for x in p))[:4]
        w = WORDS.get(head, head) + "".join(tail)
        for a, b in HARD_C if head not in WORDS else ():
            w = re.sub(a, b, w)
        w = re.sub("^sh|sh$|(?<=[ai])sh(?=[bdkmnrt])", "ş", re.sub("^ph|(?<=so)ph", "f", w))      # but şüphe, hapishane
        for a, b in FOREIGN:
            w = w.replace(a, b)
        w = re.sub(f"(?<![{VOWEL}])y(?![{VOWEL}])", "i", w)             # Mystic
        for a, b in PALATAL:
            w = re.sub(a, b, w)
        if w == "dört" and after and after[0] in VOWEL and len(after) < 6:
            w = "dörd"
        return ways(self.sounds(w, after))

    def sounds(self, w: str, after: str) -> list:
        out, n, i = [], len(w), 0
        while i < n:
            c, p, x = w[i], w[i - 1] if i else "", w[i + 1] if i + 1 < n else ""
            i += 1
            if c == "ğ":
                if not p or p not in VOWEL:
                    continue
                if x and x in VOWEL:
                    if x == p or p + x in ("aâ", "âa"):
                        if p in "eiîü":                 # a weak glide stays: düğün, iğin, eğe
                            out.append(("(j)",))
                        else:                           # one long vowel
                            out[-1] = long(out[-1])
                            i += 1
                    elif p in "ei":
                        out.append(("(j)",))
                    elif p + x in ("aı", "ou"):         # ağır, doğu: often one long vowel
                        out[-1] = out[-1][:2] + tuple(v + "ː" for v in out[-1][:2])
                        out.append(tuple(f"({v})" for v in SOUND[x]))
                        i += 1
                elif p == "e":                          # eğlence
                    out.append(("j", "ː"))
                elif p == "i" and x:                    # iğne
                    out[-1] = ("iː", "i͡j", "i")
                else:
                    out[-1] = long(out[-1])
                continue
            s = SOUND.get(c)
            if s is None:
                if c.isalpha():
                    out.append((c,))
                continue
            if c == "n" and x in ("k", "g"):
                s = ("ŋ", "n")
            elif c == "n" and x in ("b", "p") and x:
                s = ("m", "n")
            elif c == "n" and not x and after[:1] in ("b", "p", "m", "k", "g") and after:
                s = ("n", "m" if after[0] in "bpm" else "ŋ")
            elif c == "l" and p and p in "nm":       # onlar is often [onnaɾ]
                s = ("l", "n")
            elif c == "l" and p == "k":             # let go at the side of the tongue, close to [t]
                s = ("l", "t͡l", "t")
            elif c == "h" and p and (not x or x not in VOWEL or p in VOWEL):
                s = ("(h)",)
            elif c == "r" and not x:
                s = ("(ɾ)", "r", "ʃ") if w.endswith("yor") or w == "bir" else ("ɾ", "r", "ʃ")
            elif c == "k" and x in ("â", "û") and x:
                s = ("c", "k͡j", "k")
            elif c == "g" and x in ("â", "û") and x:
                s = ("ɟ", "g͡j", "g")
            elif c == "v" and (p and p in ROUND or x and x in ROUND):
                s = ("v", "w", "β")
            elif c == "b" and not x and p not in VOWEL + "b":
                s = ("b", "p")
            elif c == "d" and not x:
                s = ("d", "t")
            out.append(s)
        return out


_KEEPS = frozenset("ırak nato".split())
_SOFT = {"k": "ğ", "ç": "c", "t": "d", "p": "b"}


def long(sound: tuple) -> tuple:
    return tuple(v + "ː" for v in sound[:2]) + sound[:2]


def ordinal(word: str) -> str:
    """"on" -> "onuncu" """
    word = {"dört": "dörd"}.get(word, word)
    v = next(c for c in reversed(word) if c in VOWEL)
    h = {"a": "ı", "ı": "ı", "e": "i", "i": "i", "o": "u", "u": "u", "ö": "ü", "ü": "ü"}[v]
    return word + ("" if word[-1] in VOWEL else h) + "nc" + h


def ways(sounds: list) -> list[str]:
    """The k-th choice of every sound, for k = 0, 1, ... A syllable starts at a vowel or the one consonant before it."""
    out = []
    first = [x[0].strip("(")[:1] in VOWELS for x in sounds]
    for k in range(max(map(len, sounds), default=0)):
        s = ""
        for i, x in enumerate(sounds):
            if any(first[:i]) and (first[i] and first[i - 1] or not first[i] and i + 1 < len(sounds) and first[i + 1]):
                s += "."
            s += x[k] if k < len(x) else x[0]
        out.append(s)
    return out


def build() -> Turkish:
    return Turkish()
