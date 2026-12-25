"""Standard Romanian, read by rule (the pronunciation of news and schools, based on Bucharest).

The spelling gives the sounds; what it leaves open is which neighbouring vowels are one syllable (seară, real) and whether a
final i is a whole vowel (a vorbi, codri) or only softens the consonant before it (lupi, vorbești). Both are settled here by
position, by the word before (a, va, vor ... are followed by an infinitive) and by short lists of stems.
"""
from __future__ import annotations

import re
import unicodedata

from ._loan import adapted, english
from ._rules import RuleG2P

TS, CH, DJ = "t͡s", "t͡ʃ", "d͡ʒ"
VOW = "aăâeiîou"
_ASIDE = {"ş": "ș", "ţ": "ț", "â": "î", "ã": "ă", "ǎ": "ă"}
_FOREIGN = {"ö": "ø", "ü": "y", "ő": "ø", "ű": "y", "ø": "ø", "œ": "ø", "ä": "e", "æ": "e", "å": "o", "ñ": "ɲ", "ß": "s", "ł": "l", "đ": "d",
            "ı": "i", "č": CH, "ć": CH, "š": "ʃ", "ž": "ʒ", "ç": "s"}
_PLAIN = {"b": "b", "d": "d", "f": "f", "h": ("h", "x"), "j": "ʒ", "k": "k", "l": "l", "m": "m", "n": "n", "p": "p", "r": "r", "s": "s",
          "ș": "ʃ", "t": "t", "ț": TS, "v": "v", "w": "w", "z": "z", "a": "a", "ă": "ə", "e": "e", "i": "i", "î": ("ɨ", "ə"), "o": "o", "u": "u"}

# personal pronouns and forms of "a fi": the e is said [je]
_JE = {"e", "el", "ea", "ei", "ele", "eu", "este", "ești", "eram", "erai", "era", "erați", "erau"}
# before these a verb in -i stands in its full form
_AUX = {"a", "va", "vor", "voi", "vei", "vom", "veți", "ar", "aș", "ați", "putea"}
# small words and loans in which a final i after a consonant is a whole vowel
_FULL_I = {"și", "zi", "fi", "ști", "li", "ni", "mi", "ți", "vi", "ci", "schi", "taxi", "safari", "kiwi", "colibri", "bi", "tri", "di",
           "gri", "hippi", "delhi", "gandhi", "nazi", "wi", "fiji", "alibi", "mini", "midi", "tsunami", "sushi", "helsinki", "nagasaki",
           "hawaii", "israeli", "pakistani", "miami", "mississippi", "sentinelli", "bikini", "wiki", "maori", "nairobi", "anti", "semi",
           "multi"}
# ea, oa in two syllables: stems borrowed from the learned languages, and prefixes before a
_E_A = re.compile(r"^(ne|re|pre)a(?=[bcdfglmnprsșțtvz])(?!u$|m$|ta|și)|^(ne|re)al|^i?reali|^surreal|ideal|teatr|^crea(?=[tțrzm])|^(re|pro)crea|ocean|"
                  r"^asean|european|linear|nuclear|cereal|cruce?ad|boreal|^beat|laureat|areal|^israel|^leandr|delineat|^aleat|coreean|roșeaț|"
                  r"^realiz|^reacț|^reactiv|^reactor|^creatur|^mediteranean|^caraibean|^jean|^neapol|panaceal|^sean")
_EA_DOWN = re.compile(r"^(neam|neagr|neag|neat|reav|reaz|rea$|reaua|preaj|prea|crea[șn]g|creasc|creșt|creadă|creap)")
_O_A = re.compile(r"^coa(?=[lgcbuxd])(?!d[ăa]|c[eă]|j)|^coali|^coaut|croați|^boa$|^proact|^oaxac|^goa$|^autoap|^bioa|^microa|^samoa|aminoa")
_A_I = re.compile(r"^aici|străin|naiv|laic|mozaic|arhaic|haiti|ucrain|judaic|^main$|algebraic|egoist|prozaic|^sinai|maia|kuwait|bahrain|voin|"
                  r"coincid|heroin|cocain|stoic|^croit|protein|cofein|reint|preist|neint|neîn|deit|teis|deism|[ao]ism|^veni|^rein|^neim|"
                  # verbs in -ăi and -oi: trăit, îndoire
                  r"[ăo]i(t[ăe]?|t(ul|ului|ele|elor)|ți|re|rea|rii|rile|nd|m)$")
_A_U = re.compile(r"^aur|^auz|^aud|^taur|scaun|^cau?t|(res|ins)taur|centaur|tezaur|^laur|balaur|plaur|dinozaur|adăug|^căut|^cătaut|^faun|"
                  r"^lăut|^băut|^văzut|flaut|^adaug|gaur|găur|fraud|faună|daun|dăun|păun|lăun|năunt|răut|ăuș|inaugur|"
                  # noun and article: râul, platouri
                  r"[aăîo]u(l|lui|ri|rile|rilor)$")
_GLIDE_IE = re.compile(r"[pbfmv]i[ae](?!$|i$|i[lr]|bil)")
# spellings that mark an English word or name; its sounds are taken from the English word list
_ENGLISH = re.compile(r"[wy]|ke[ds]?$|[nrl]ks?$|sh|th|ph|ee|oo|ck|ght|tion$")
_AS_SAID = {"æ": "e", "ʌ": "a", "ɜ˞": "ər", "ə˞": "ər"}
_SPELL = {"usb", "tva", "ue", "cia", "fbi", "adn", "arn", "gps", "bbc", "tv", "cd", "dvd", "pc", "cna", "usa", "uk", "ioc", "aol", "ct", "rmn",
          "irm", "nhk", "nsa", "epa", "fia", "usgs", "urss"}
_NOT_NOUN = {"este", "care", "unde", "despre", "spre", "foarte", "peste", "aproape", "mare", "face"}
_FEMININE_I = {"luni", "săptămâni", "ori", "țări", "părți", "cărți", "nopți", "seri", "dimineți", "femei", "familii", "muchii", "serii", "limbi",
               "școli", "victorii", "versiuni", "secțiuni", "regiuni", "națiuni", "misiuni", "uncii"}
_NAMES = {"a": "a", "b": "be", "c": "t͡ʃe", "d": "de", "e": "e", "f": "ef", "g": "d͡ʒe", "h": "haʃ", "i": "i", "j": "ʒe", "k": "ka", "l": "el",
          "m": "em", "n": "en", "o": "o", "p": "pe", "q": "kju", "r": "er", "s": "es", "t": "te", "u": "u", "v": "ve", "w": "dubluve",
          "x": "iks", "y": "igrek", "z": "zet", "ț": "t͡sə", "ș": "ʃə", "ă": "ə", "î": "ɨ"}

EXCEPT = {
    # the second t͡ʃ of 15 and 50 is dropped by nearly everybody
    "sunt": ["sunt", "sɨnt"], "cincizeci": "t͡ʃin(t͡ʃ)zet͡ʃ(i)", "cincisprezece": "t͡ʃin(t͡ʃ)sprezet͡ʃe",
    "două": "dow(ə)", "h": ["peorə", "laorə"], "george": "d͡ʒord͡ʒe",
    "câțiva": "kɨt͡s(i)va", "vreo": "vreo", "new": "nju", "york": "jork", "washington": "waʃiŋton", "john": "d͡ʒon", "the": "ðə",
    "hawaii": "hawaj(i)", "delhi": "deli", "paraguay": "paragwaj", "uruguay": "urugwaj", "rwanda": "ruanda", "utah": "juta",
    "charlotte": "ʃarlot", "yahoo": "jahu", "supermarket": "supermarket",
    "euro": ["euro", "ewro"], "site": "sajt", "online": "onlajn", "weekend": "wikend", "show": "ʃow", "computer": "kompjuter",
}


def _letters(word: str) -> str:
    out = []
    for ch in unicodedata.normalize("NFC", word):
        ch = _ASIDE.get(ch, ch)
        if ch not in _PLAIN and ch not in _FOREIGN and ch not in "cgqxy-":
            ch = "".join(c for c in unicodedata.normalize("NFD", ch) if not unicodedata.combining(c))
        out.append(ch)
    return "".join(out)


def sounds(w: str, full_i: bool = False) -> list:
    """The sounds of a word; a tuple holds a sound's usual form and the other ways it is said."""
    n, out, i = len(w), [], 0
    at = lambda k: w[k] if 0 <= k < n else ""
    vowel = lambda k: at(k) != "" and at(k) in VOW
    while i < n:
        c, d = w[i], at(i + 1)
        if c in VOW:
            i = _vowel(w, i, out, at, vowel, full_i)
            continue
        soft = d in ("e", "i") and d != ""
        if c in "cg":
            hard, sf = ("k", CH) if c == "c" else ("g", DJ)
            if c == "c" and d == "h" and at(i + 2) == "k":      # Ovechkin
                out.append(CH)
                i += 2
                continue
            if d == "h" and at(i + 2) in ("e", "i", ""):
                out.append(hard)
                i += 2
                continue
            if c == "c" and d in ("h", "k"):
                out.append("k" if d == "k" or i else CH)
                i += 2
                continue
            if soft:
                out.append(sf)
                e = at(i + 2)
                if d == "e" and e == "a" and not re.match(r"ocean|^ocean", w[max(0, i - 1):]):
                    i += 2
                    continue
                if d == "i" and e in ("o", "u") and e and not re.search(r"^(ne|re|con|a)?(soci|asoci|negoci|speci|preci|opțio|regi|religi|legi|leg)", w[:i + 2]):
                    if e == "u" and re.fullmatch(r"(l|lui|lor|ri|rile|rilor)?", w[i + 3:]):
                        out.append(("", "i"))
                    i += 2
                    continue
                i += 1
                continue
            if d == c:                                  # accident, but bacchus, soccer
                if at(i + 2) not in ("e", "i") or c == "g":
                    i += 1
                    continue
            out.append(hard)
        elif c == "x":
            out += ["g", "z"] if re.search(r"(^|[^aiou]|ne|co|in|pre)e$", w[:i]) and i <= 4 and vowel(i + 1) and w[:i][-2:-1] not in ("s", "t", "l", "m") \
                else ["k", "s"]
        elif c == "q":
            out.append("k")
            if d == "u":
                out += ["w"] if at(i + 2) in ("a", "o") else []
                i += 2
                continue
        elif c == "y":
            out.append("j" if vowel(i + 1) or (i and vowel(i - 1)) else "i")
        elif c + d in ("sh", "th", "ph", "kh", "dh", "bh"):
            out.append({"s": "ʃ", "p": "f"}.get(c, c))
            i += 2
            continue
        elif c in _FOREIGN:
            out.append(_FOREIGN[c])
        elif c == d and not (c == "n" and i == 1):
            pass
        elif c in _PLAIN:
            out.append(_PLAIN[c])
        i += 1
    return out


def _vowel(w, i, out, at, vowel, full_i) -> int:
    c, d, n = w[i], at(i + 1), len(w)
    after_v, first = vowel(i - 1), i == 0
    if c == "e":
        if w[i:] == "eea":
            out += ["e", "j", "a"]
            return i + 3
        if d == "a" and (_EA_DOWN.search(w) or not any(m.start() <= i < m.end() + 1 for m in _E_A.finditer(w))):
            out += ["j" if after_v else "e", "a"]
            return _tail(w, i + 2, out, at, vowel)
        out.append(_PLAIN[c])
        return _tail(w, i + 1, out, at, vowel)
    if c == "o" and d == "a" and not _O_A.search(w):
        out += [("w", "ɔ"), "a"]
        return _tail(w, i + 2, out, at, vowel)
    if c == "u" and vowel(i + 1) and after_v and at(i - 1) != "u":
        out.append("w")
        return i + 1
    if c == "i":
        if i == n - 1:
            if after_v:
                if out[-1:] == ["j"]:
                    out.append("(i)")                       # ideii, văii
                else:
                    out.append("j" if at(i - 1) != "i" else ("j", ""))
            elif full_i or first or re.search(r"[bcdfghkmpstvzșț][lr]i$", w):
                out.append("i")
            elif out:
                out.append("(i)")                           # whispered: lupi, mulți, aici
            return i + 1
        if d in VOW and (first or after_v and at(i - 1) != "i"):
            out.append("j")
            return i + 1
        if d in VOW and d != "i":
            out.append("j" if _GLIDE_IE.match(w, i - 1) or w[i - 2:i] in ("ch", "gh") else ("i", "j"))
            return i + 1
    out.append(_PLAIN[c])
    return _tail(w, i + 1, out, at, vowel) if c != "i" else i + 1


def _tail(w, i, out, at, vowel) -> int:
    """After a vowel: a following i or u that closes the syllable becomes its glide."""
    c, n = at(i), len(w)
    if not c or c not in "iu" or vowel(i + 1) and at(i + 1) != "i":
        return i
    if c == "i":
        if _A_I.search(w) or at(i - 1) == "u" and i < n - 1 and not re.match(r"(ne)?uit|cuib|puiș|.*uim", w):
            return i
        out.append("j")
        return i + 1
    if _A_U.search(w) or at(i - 1) in "eu" and i < n - 1 and not re.match(r"eu(ro|r|t)", w[i - 1:]):
        return i
    out.append("w")
    return i + 1


def ways(sound: list, most: int = 4) -> list[str]:
    s = [x if isinstance(x, tuple) else (x,) for x in sound]
    k = min(most, max((len(x) for x in s), default=0))
    return list(dict.fromkeys("".join(x[min(j, len(x) - 1)] for x in s) for j in range(k)))


class Romanian(RuleG2P):
    lang = "ro"
    SIGN = {"°C": "grade celsius", "°F": "grade fahrenheit", "£": "lire", "+": "plus", "=": "egal", "&": "și"}
    UNIT = {"km2": "kilometri pătrați", "m2": "metri pătrați", "g": "grame", "l": "litri", "min": "minute", "s": "secunde", "ha": "hectare",
            "mph": "mile pe oră", "Hz": "herți", "kHz": "kiloherți", "MHz": "megaherți", "GHz": "gigaherți", "W": "vați", "kW": "kilovați",
            "MW": "megavați", "V": "volți"}
    SHORT = {"dvs": "dumneavoastră", "dv": "dumneavoastră", "str": "strada", "sf": "sfântul", "dnul": "domnul", "prof": "profesor", "ing": "inginer",
             "dlui": "domnului", "dnei": "doamnei", "d-l": "domnul", "d-na": "doamna", "d-lui": "domnului", "d-nei": "doamnei", "km": "kilometri",
             "kg": "kilograme", "cm": "centimetri", "mm": "milimetri"}

    PARTS = {"1/2": "o jumătate", "1/3": "o treime", "2/3": "două treimi", "1/4": "un sfert", "3/4": "trei sferturi"}

    def ordinal(self, n: int, feminine: bool = False) -> list[str]:
        """al doilea, al nouăsprezecelea, a doua, a zecea"""
        ws = self.number(str(n))
        w, end = ws[-1], "a" if feminine else "lea"
        if feminine:
            w = {"unu": "una", "doi": "doua", "două": "doua", "trei": "treia", "patru": "patra", "cinci": "cincea", "șase": "șasea",
                 "șapte": "șaptea", "opt": "opta", "nouă": "noua", "zece": "zecea", "sută": "suta", "mie": "mia"}.get(w) or re.sub("i$", "", w) + ("ea" if w.endswith("zeci") else end)
        else:
            w = w + ("u" if w.endswith("opt") else "") + end
        return ws[:-1] + [w]

    def _tokens(self, text):
        """Roman numerals (secolul al XIX-lea, Carol al II-lea, secolul XX) and 19-lea, 2-a; the gender of 2; 11:00."""
        out, toks = [], super()._tokens(text)
        for k, (t, span, words) in enumerate(toks):
            if t == "00" and k and re.search(r"(?<!\d)([01]?\d|2[0-4]):$", text[:span[0]]):
                continue                                        # ora 11:00 is "unsprezece"
            if words and t[0].isdigit() and words[-1] in ("doi", "doisprezece") and not re.fullmatch(r"1\d{3}|20\d\d", t):
                near = [x[0].lower() for x in toks[k + 1:k + 3]]
                noun = near[1] if near[:1] == ["de"] and len(near) > 1 else near[0] if near else ""
                if k and toks[k - 1][0].lower() in ("ora", "orele", "orei") or feminine(noun):
                    words = words[:-1] + ["două" if words[-1] == "doi" else "douăsprezece"]
            stem, _, end = t.partition("-")
            v = roman(stem.lower()) if stem.isupper() else 0
            if v and end in ("lea", "a"):
                words = self.ordinal(v, end == "a")
            elif v and not end and (len(t) > 1 and t.lower() not in ("xi", "vi") or k and toks[k - 1][0].lower() in ("secolul", "carol", "capitolul")):
                words = self.number(str(v)) if v > 1 else ["întâi"]
            elif t in ("lea", "a") and out and out[-1][0].isdigit() and text[span[0] - 1:span[0]] == "-":
                words = self.ordinal(int(out[-1][0]), t == "a")
                span = (out[-1][1][0], span[1])
                out.pop()
                t = text[span[0]:span[1]]
            out.append((t, span, words))
        return out

    def say(self, word: str, before: str = "", after: str = "") -> str | list[str]:
        w = _letters(word)
        if word in EXCEPT and (word != "h" or before == "kilometri"):
            r = EXCEPT[word]
            if word == "sunt" and after and after[0] not in VOW + "î":
                r = [x[:-1] + "(t)" for x in r]             # sunt făcute: the t is hardly there before a consonant
            elif word == "cincizeci" and after == "și":
                r = r.replace("t͡ʃ(i)", "(t͡ʃ)")
            return r
        if word == "nouă" and (before == "și" or after in ("sute", "mii", "milioane", "miliarde")):
            return "now(ə)"
        if w.endswith("zeci") and after == "și":
            return ways(sounds(w)[:-2] + ["(t͡ʃ)"])         # douăzeci și: t͡ʃ and ʃ become one
        if w in _SPELL or len(w) > 1 and not any(c in VOW or c == "y" or c in _FOREIGN for c in w):
            return "".join(_NAMES.get(c, "") for c in w)
        if len(w) == 1 and w not in VOW:
            return _NAMES.get(w, "")
        if _ENGLISH.search(w) and not re.search(r"^kilo|ia$|stan(ul|ului|e[zn]\w*)?$", w):
            e = adapted(w, _AS_SAID)
            if e:
                # the e of the language is one; the vowel of "bank" is also read as it is written
                return [e.replace("ɛ", "e")] + [e.replace("ɛ", "a")] * ("æ" in english(w))
        parts = [p for p in w.split("-") if p]
        if len(parts) > 1:
            # a short pronoun leans on the word beside it and is read as one with it (mi-a, dându-l, i-au)
            j = []
            for p in parts:
                if j and (len(p) <= 3 or len(j[-1]) <= 3) and not (len(p) > 3 and len(j[-1]) == 3):
                    j[-1] += p
                else:
                    j.append(p)
            parts = j
        out = []
        for k, p in enumerate(parts):
            full = p in _FULL_I or p.endswith("i") and len(p) > 2 and k == 0 and before in _AUX
            s = sounds(p, full)
            if p in _JE:
                s = ["j", "a"] if p == "ea" else ["(j)"] + s
            out += s
        return ways(_joined(out, w, before, after))


def _joined(out: list, w: str, before: str, after: str) -> list:
    """What connected speech does at the two ends of a word."""
    first, more = after[:1], len(out) > 1
    soft = first == "c" and after[1:2] in ("e", "i", "h")
    if before and before[-1] in "aăeiou" and out[0] == ("ɨ", "ə"):
        out[0] = ("(ɨ)", "(ə)")                             # că în, să înceapă: also written că-n, să-nceapă
    if out[-1] == "ə" and more and first == "a":
        out[-1] = "(ə)"                                     # că a, să aibă: c-a, s-aibă
    if len(out) > 2 and out[-1] in ("t", "d", "p") and out[-2] in ("n", "s", "m") and first and first not in VOW:
        out[-1] = f"({out[-1]})"                            # când merge, este prezent la, timp de
    if more and out[-1] in ("a", "u", "t", "d", "k", "l", "m", "n", "r", "s") and first == w[-1] and not soft:
        out[-1] = f"({out[-1]})"                            # fost tradus, la aceste: one sound for two
    if first in ("p", "b", "m") and w in ("în", "din", "prin", "un"):
        out[-1] = ("n", "m")
    return out


def feminine(noun: str) -> bool:
    """A plural that is counted with două: all in -uri, nearly all in -e, some in -i."""
    return bool(re.search(r"uri$|[^i]e$|[țz]ii$", noun)) and len(noun) > 2 and noun not in _NOT_NOUN or noun in _FEMININE_I


def roman(w: str) -> int:
    """The value of a Roman numeral up to 39 (0: not one)."""
    m = re.fullmatch(r"(x{0,3})(ix|iv|v?i{0,3})", w)
    return 10 * len(m[1]) + {"ix": 9, "iv": 4}.get(m[2], 5 * ("v" in m[2]) + m[2].count("i")) if m else 0


def build() -> Romanian:
    return Romanian()
