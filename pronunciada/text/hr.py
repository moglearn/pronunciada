"""Standard Croatian (ijekavian), read by rule.

As in uk.py, a word is first written in plain phonetic symbols with a space between; SOUND then gives
the symbols the speech model uses. The spelling is close to the sounds: what it leaves out is the
voicing of a consonant before another (predsjednik with t s, od kuće with t), the glide of -io and the
r that makes a syllable. Vowel length and the tone accents are not written and not told apart here.
č and ć, dž and đ stay different sounds although many speakers make one of the two.
"""
from __future__ import annotations

import re

from ._bg_codes import codes
from ._loan import roman
from .uk import NAMES, ROMAN, SlavicG2P, foreign, sounds

LETTERS = {"a": "a", "b": "b", "c": "ts", "č": "tʃ", "ć": "tɕ", "d": "d", "đ": "dʑ", "e": "ɛ", "f": "f", "g": "g", "h": "x", "i": "i",
           "j": "j", "k": "k", "l": "l", "m": "m", "n": "n", "o": "ɔ", "p": "p", "r": "r", "s": "s", "š": "ʃ", "t": "t",
           "u": "u", "v": "v", "z": "z", "ž": "ʒ", "ö": "ɛ", "ä": "ɛ", "ü": "i", "ß": "s", "é": "ɛ", "á": "a", "ó": "ɔ", "í": "i", "ú": "u",
           "è": "ɛ", "ñ": "ɲ", "ç": "s", "ø": "ɛ", "å": "ɔ", "w": "v", "x": "k s", "y": "i", "q": "k"}
VOWEL = "aeiou"
VOICELESS = {"b": "p", "d": "t", "g": "k", "z": "s", "ʒ": "ʃ", "dʒ": "tʃ", "dʑ": "tɕ"}
PREPOSITIONS = {"s", "k", "od", "iz", "bez", "kroz", "uz", "niz", "pod", "nad", "pred", "ispod", "iznad", "ispred", "zbog", "kod"}
VOICED = {v: k for k, v in VOICELESS.items()}
OBSTRUENTS = set(VOICELESS) | set(VOICED) | {"f", "x", "ts"}

# plain symbol -> the speech model's symbols, the usual one first (see uk.SOUND). "ə" is the short vowel heard
# in front of the r that makes a syllable, "ij" the i of a long ije, "W" and "ʊ" the end of -ao and au.
SOUND = {
    "a": "a ɑ", "ɛ": "ɛ e ɨ", "i": "i ɪ ɨ", "ɔ": "ɔ o", "u": "u ʊ", "ə": "ə ɛ ɨ -", "ij": "i -", "W": "ɔ o w u", "ʊ": "u ʊ w", "J": "j -",
    "ʃ": "ʃ ʂ", "ʒ": "ʒ ʐ", "tʃ": "tʃ ʈʂ tʂ", "dʒ": "dʒ ɖʐ dʐ", "tɕ": "tɕ tʃ tʂ ʈʂ", "dʑ": "dʑ dʒ dʐ",
    "l": "l ɭ", "ʎ": "ʎ lʲ ɭʲ lj", "ɲ": "ɲ nʲ nj nnʲ", "ɲ i": "ɲ nʲ n", "ʎ i": "ʎ lʲ ɭʲ l", "x": "x h", "v": "v ʋ w", "ŋ": "ŋ n",
}
SOUND = {k: v.split() for k, v in SOUND.items()}

DIGRAPHS = {"lj": "ʎ", "nj": "ɲ", "dž": "dʒ"}
# letters that only look like a digraph: n + j after a prefix, d + ž
SPLIT = re.compile(r"^(?:in|izvan|kon(?=jug|junk))(?=j)|^(?:na|o|po|pre)d(?=ž)")
RULES = [(re.compile(a), b) for a, b in (
    (r"\bs (?=ʃ |tʃ |tɕ )", "ʃ "), (r"\bz (?=ʒ |dʒ |dʑ )", "ʒ "),
    (r"\bs (?=ʎ |ɲ )", "s/ʃ "), (r"\bz (?=ʎ |ɲ )", "z/ʒ "),                  # sljedeći: s, or š in quick speech
    (r"\bt (?=ts |tʃ |tɕ )", ""), (r"\bj j ", "j "),
    (r"\bn (?=k |g )", "ŋ "),
)]
FOREIGN = {"h": "x", "w": "v", "θ": "t", "ð": "d", "ɪ": "i"}
# spellings Croatian does not have: the word is a foreign name in its own spelling
NOT_CROATIAN = re.compile(r"[qwxyäöüßéñç]|ck|ph(?!i)|gh|oo|ee(?!.)|^th|th$|sh$|^sch|([bcfgklmnprstz])\1|[aeiou]ugh|tion|sco|ct|^cl|e?au$|^mc|ch")


WORDS = {"unesco": "u n ɛ s k ɔ ", "caro": "k a r ɔ ", "carro": "k a r ɔ ", "san": "s a n ", "los": "l ɔ s ", "acta": "a k t a ", "canada": "k a n a d a ",
         "cape": "k ɛ j p ", "com": "k ɔ m ", "john": "dʒ ɔ n ", "george": "dʒ ɔ r dʒ ", "saint": "s ɛ n t "}
CROATIAN = {"island"}                                                       # not the English word of the list of names


def plain(word: str) -> str:
    """One word as plain symbols with a space after each: "vrijeme" -> "v r ij j ɛ m ɛ "."""
    out, i, n = [], 0, len(word)
    cuts = {m.end() for m in SPLIT.finditer(word)}
    while i < n:
        c, nxt, prev = word[i], word[i + 1:i + 2], word[i - 1:i]
        if c + nxt in DIGRAPHS and i + 1 not in cuts:
            out.append(DIGRAPHS[c + nxt])
            i += 2
            continue
        if c == "r" and (not prev or prev not in VOWEL) and (nxt not in VOWEL or not nxt) and nxt != "j" and (prev or nxt):
            out += ["ə", "r"]
        elif c == "i" and nxt == "j" and word[i + 2:i + 3] == "e" and prev and prev not in VOWEL:
            out.append("ij")
        elif c in LETTERS:
            out += ["W"] if prev == "a" and c == "o" and not nxt else ["ʊ"] if prev == "a" and c == "u" else LETTERS[c].split()
            if c == "i" and nxt == "o":
                out.append("J")
        i += 1
    return " ".join(out) + " " if out else ""


def voiced(s: str, word: str, after: str) -> str:
    """An obstruent takes the voice of the next one. Across words a preposition does (od kuće with t), in
    other words the end may do so or not."""
    p = s.split()
    start = (plain(after[:3]).split() or [""])[0]
    state, both = None, ""
    if start in OBSTRUENTS and p and p[-1] in OBSTRUENTS:
        other = (VOICED if start in VOICELESS else VOICELESS).get(p[-1])
        if other:
            both = f"{other}/{p[-1]}" if word in PREPOSITIONS else f"{p[-1]}/{other}"
    for k in range(len(p) - 1, -1, -1):
        x = p[k]
        if x not in OBSTRUENTS:
            state = None
            continue
        if state is not None:
            p[k] = x = VOICED.get(x, x) if state else VOICELESS.get(x, x)
        state = x in VOICELESS
    return " ".join(p[:-1] + [both or p[-1]]) + " " if p else ""


def is_foreign(w: str) -> bool:
    return bool(NOT_CROATIAN.search(w))


class CroatianG2P(SlavicG2P):
    lang = "hr"
    COUNT = ("0 nula;1 (jedan|jedna|jedno);2 (dva|dvije);3 tri;4 četiri;5 pet;6 šest;7 sedam;8 osam;9 devet;10 deset;"
             "11 jedanaest;12 dvanaest;13 trinaest;14 četrnaest;15 petnaest;16 šesnaest;17 sedamnaest;18 osamnaest;"
             "19 devetnaest;20 dvadeset;30 trideset;40 četrdeset;50 pedeset;60 šezdeset;70 sedamdeset;80 osamdeset;"
             "90 devedeset;100 sto;200 dvjesto;300 tristo;400 četiristo;500 petsto;600 šesto;700 sedamsto;800 osamsto;"
             "900 devetsto;1000 tisuću;2000 < tisuća;1000000 milijun;2000000 < milijuna;1000000000 milijarda;"
             "2000000000 < milijardi")
    POINT = "zarez"
    AGREE = ((r"\bdva tisuća", "dvije tisuće"), (r"(?<!\S)(tri|četiri) tisuća", r"\1 tisuće"), (r"\bjedan tisuća", "jedna tisuća"),
             (r"\bdva milijardi", "dvije milijarde"))
    SIGN = {"%": "posto", "°": "stupnjeva", "°C": "stupnjeva celzija", "°F": "stupnjeva fahrenheita", "$": "dolara", "€": "eura",
            "£": "funti", "¥": "jena", "&": "i", "+": "plus", "=": "jednako"}
    UNIT = {"km": "kilometara", "m": "metara", "cm": "centimetara", "mm": "milimetara", "kg": "kilograma", "g": "grama",
            "l": "litara", "t": "tona", "ha": "hektara", "h": "sati", "min": "minuta", "s": "sekundi", "km2": "kvadratnih kilometara",
            "m2": "kvadratnih metara", "kn": "kuna", "mil": "milijuna", "mlrd": "milijardi", "mg": "miligrama", "ml": "mililitara"}
    SHORT = {"tj": "to jest", "npr": "na primjer", "itd": "i tako dalje", "dr": "doktor", "sv": "sveti", "st": "stoljeća", "g": "godine",
             "god": "godine", "br": "broj", "tzv": "takozvani", "sl": "slično", "prof": "profesor", "ing": "inženjer", "str": "stranica",
             "tis": "tisuća", "mil": "milijuna", "mlrd": "milijardi", "ul": "ulica", "km": "kilometara", "gđa": "gospođa",
             "usp": "usporedi", "kn": "kuna"}
    WORDS = frozenset(SHORT) - {"npr", "itd", "tzv", "mlrd", "km", "gđa", "tj"}
    PER = {"h": "na sat", "s": "u sekundi", "min": "u minuti"}
    AGREE_NEXT = ((r"\bdva (?=\w*[aei]je\b|\w+[^aei]e\b)", "dvije "), (r"\bjedan (?=\w+a\b)", "jedna "), (r"^jedan (?=\w+u\b)", "jednu "))
    LETTERS = dict(zip("abcčćdđefghijklmnopqrsštuvwxyzž", (
        "a be ce če će de đe e ef ge ha i je ka el em en o pe ku er es eš te u ve dvostruko-ve iks ipsilon ze že").split()))
    AS_WORD = frozenset({"rem", "sida", "nato", "nasa", "hiv", "acta", "hina", "ina", "zet", "had", "unesco", "unicef", "fifa", "uefa", "opec"})
    ORDINAL = dict(p.split("=") for p in (
        "jedan=prv dva=drug tri=treć četiri=četvrt pet=pet šest=šest sedam=sedm osam=osm devet=devet deset=deset "
        "jedanaest=jedanaest dvanaest=dvanaest trinaest=trinaest četrnaest=četrnaest petnaest=petnaest šesnaest=šesnaest "
        "sedamnaest=sedamnaest osamnaest=osamnaest devetnaest=devetnaest dvadeset=dvadeset trideset=trideset "
        "četrdeset=četrdeset pedeset=pedeset šezdeset=šezdeset sedamdeset=sedamdeset osamdeset=osamdeset "
        "devedeset=devedeset sto=stot dvjesto=dvjestot četiristo=četiristot tristo=tristot petsto=petstot šesto=šestot sedamsto=sedamstot osamsto=osamstot "
        "devetsto=devetstot tisuću=tisućit tisuće=tisućit tisuća=tisućit").split())
    ENDING = {"ih": "ih", "im": "im", "tih": "ih", "tim": "im", "te": "e", "ti": "i", "og": "og", "om": "om", "a": "a", "e": "e", "i": "i"}
    ORDINAL_DOT = True
    CENTURY, KING = "stolje|vijek", "i"
    FOLLOWING = (("(siječnj|veljač|ožujk|travnj|svibnj|lipnj|srpnj|kolovoz|rujn|listopad|studen|prosin)", "og", 1),
                 (r"stoljeću$|vijeku$|mjestu$", "om", 1), (r"stoljeća$|vijeka$|kolovoza$", "og", 1), (r"stoljeće$|mjesto$", "o", 1),
                 (r"\w*", "e", 1000), (r"\w*(e|i)$", "e", 1), (r"\w*u$", "u", 1), (r"\w*a$", "a", 1), (r"\w", "i", 1))

    def inflect(self, stem: str, ending: str) -> str:
        return stem + {"og": "eg", "om": "em", "o": "e"}.get(ending, ending) if stem == "treć" else stem + ending

    def number(self, digits: str) -> list[str] | None:
        w = super().number(digits)
        return ["točka" if x == "zarez" else x for x in w] if w and "." in digits else w      # 802.11

    # the ending of an ordinal before a word that is not a month, a century or a year
    AS_NEXT = ((r"\w+(?<!n)[oe]g$", "og"), (r"\w+[oe]m$", "om"), (r"\w+oj$", "oj"), (r"\w+ih$", "ih"), (r"\w+im$", "im"), (r"\w+[aiu]$|\w+(?<!n)e$", ""))
    # the numbers as the first half of a word: dvadesetjednogodišnji
    LINKED = {"jedan": "jedno", "dva": "dvo", "tri": "tro", "četiri": "četvero", "sedam": "sedmo", "osam": "osmo", "sto": "sto", "tisuću": "tisućo"}
    LINKING = re.compile(r"(godišnj|minutn|sekundn|satn|dnevn|tjedn|mjesečn|stoljetn|\w*metarsk|stupanjsk|postotn|članu?n|katn|strank|satnic)\w*$")
    QUEEN = re.compile(r"(elizabet|katarin|marij|margaret|kristin|an|viktorij)(a|e|i|u|om)$")
    ERA = [(re.compile(a), b.split()) for a, b in ((r"p\. ?n\. ?e\b", "prije nove ere"), (r"n\. ?e\b", "nove ere"), (r"pr\. ?Kr\b", "prije krista"),
                                                   (r"po(?:sl)?\. ?Kr\b", "poslije krista"))]

    def _tokens(self, text: str):
        items, out, k = super()._tokens(text), [], 0
        while k < len(items):
            t, (a, b), parts = items[k]
            nxt = items[k + 1] if k + 1 < len(items) else ("", (len(text), len(text)), None)
            gap, follow = text[b:nxt[1][0]], text[slice(*nxt[1])]
            before = out[-1][0].lower() if out else ""
            era = next(((m, w) for rx, w in self.ERA if (m := rx.match(text, a))), None) if t in ("p", "n", "pr", "po", "posl") else None
            if era:
                m, words = era
                while k < len(items) and items[k][1][0] < m.end():
                    k += 1
                out.append((m[0], m.span(), words))
                continue
            if t == "g" and out and before.isdigit() and re.match(r"\. *$" if len(before) < 4 else r"\.? *$", text[out[-1][1][1]:a]):
                parts = ["godine"]                                              # 323. g. pr. Kr.
                if text[out[-1][1][1]:a].startswith("."):
                    out[-1] = (*out[-1][:2], self.ordinal(int(before), "e"))
            elif t == "St" and follow[:1].isupper():
                parts = ["sent"]
            elif t.isdigit() and parts and gap in ("-", "‑", "–") and self.LINKING.match(follow):
                words = self.number(t)
                last = self.LINKED.get(words[-1], words[-1] + "o")
                out.append((text[a:nxt[1][1]], (a, nxt[1][1]), ["".join(words[:-1]) + last + follow]))
                k += 2
                continue
            elif (t == "I" or ROMAN.fullmatch(t)) and gap.startswith(".") and gap.strip(". \"") == "" and re.match("[a-zčćđšž]", follow) \
                    and (len(t) > 1 or re.match(r"svjetsk", follow)) and not re.match(self.CENTURY, follow):
                n = roman(t)
                end = next((e if e else follow[-1] for rx, e in self.AS_NEXT if re.match(rx, follow)), "i") if len(follow) > 3 else "i"
                parts = self.ordinal(n, end)
            elif ROMAN.fullmatch(t) and len(t) > 1 and (m := self.QUEEN.match(before)):
                parts = self.ordinal(roman(t), {"a": "a", "e": "e", "i": "oj", "u": "u", "om": "om"}[m[2]])
            out.append((t, (a, b), parts))
            k += 1
        for i in range(len(out) - 2):                                           # 10. do 11. stoljeća, I. i II. svjetskom
            (t, (a, b), parts), (join, _, _), (u, (_, d), then) = out[i:i + 3]
            if re.fullmatch(r"\d{1,2}|[XVI]+", t) and re.fullmatch(r"\d{1,2}|[XVI]+", u) and join in ("i", "ili", "do", "te") \
                    and text[b:b + 1] == "." == text[d:d + 1] and parts and then:
                end = next((e for e in ("og", "eg", "om", "em", "oj", "ih", "im", "a", "e", "i", "o", "u") if then[-1].endswith(e)), "")
                end = {"eg": "og", "em": "om"}.get(end, end)
                if end:
                    out[i] = (t, (a, b), self.ordinal(int(t) if t.isdigit() else roman(t), end))
        for i in range(1, len(out)):                                            # 1 kilometar, 3 kilometra, 5 kilometara
            t, span, parts = out[i]
            n = out[i - 1][0]
            if parts and n.isdigit() and t.lower() != parts[0] and n[-1] in "1234" and n[-2:-1] != "1":
                form = 0 if n[-1] == "1" else 1
                words = [self.COUNTED[p][form] if p in self.COUNTED else p for p in parts]
                if words[0] in ("litra", "litre", "tona", "tone", "funta", "funte", "minuta", "minute", "sekunda", "sekunde", "milja", "milje"):
                    said = out[i - 1][2]
                    out[i - 1] = (*out[i - 1][:2], said[:-1] + [{"jedan": "jedna", "dva": "dvije"}.get(said[-1], said[-1])])
                elif words != parts and form == 0:
                    out[i - 1] = (*out[i - 1][:2], out[i - 1][2][:-1] + ["jedan"])
                out[i] = (t, span, words)
        return codes(out, text, self.LETTERS | {"w": "ve"}, small="sk", said=self.SAID, dot="točka", fraction=self.fraction,
                     ordinal=lambda n: self.ordinal(n, "i"), lone=True)

    SAID = {"usb": "u es be", "x-ray": "eks rej"}
    # a unit after 1 and after 2, 3, 4
    COUNTED = {"kilometara": ("kilometar", "kilometra"), "metara": ("metar", "metra"), "centimetara": ("centimetar", "centimetra"),
               "milimetara": ("milimetar", "milimetra"), "kilograma": ("kilogram", "kilograma"), "grama": ("gram", "grama"),
               "litara": ("litra", "litre"), "tona": ("tona", "tone"), "hektara": ("hektar", "hektara"), "sati": ("sat", "sata"),
               "minuta": ("minuta", "minute"), "sekundi": ("sekunda", "sekunde"), "stupnjeva": ("stupanj", "stupnja"),
               "dolara": ("dolar", "dolara"), "eura": ("euro", "eura"), "funti": ("funta", "funte"), "kvadratnih": ("kvadratni", "kvadratna")}

    @staticmethod
    def fraction(n: int, d: int, whole: bool) -> str | None:
        stem = {2: "polovin", 3: "trećin", 4: "četvrtin", 5: "petin", 6: "šestin", 7: "sedmin", 8: "osmin", 9: "devetin", 10: "desetin"}.get(d)
        if not stem or n > 9:
            return None
        if whole and d == 2:
            return "i pol"
        count = (0, "jedna", "dvije", "tri", "četiri", "pet", "šest", "sedam", "osam", "devet")
        return ("i " if whole else "") + f"{count[n]} {stem}{'a' if n == 1 or n > 4 else 'e'}"

    def say(self, word: str, before: str = "", after: str = "") -> list[str]:
        w = word.replace("’", "'")
        s = []
        for part in re.split("[-‐‑']", w):
            part = re.sub("yj(?=a$|u$|em$)", "y", part)
            m = re.match(r"(.{3,}?)(a|u|om|ov\w{0,3}|em|e|i|ima)$", part)
            if len(part) > 1 and not re.search("[aeiour]", part):
                part = "".join(self.LETTERS.get(c, c) for c in part)            # http
            if part in WORDS:
                x = [WORDS[part]]
            elif part in NAMES and is_foreign(part) or is_foreign(part) and not (m and is_foreign(m[1]) or m and m[1] in NAMES):
                x = foreign(part)
            elif is_foreign(part) or m and part not in NAMES and m[1] in NAMES and len(m[1]) > 3 and m[1] not in CROATIAN:
                x = [y + plain(m[2]) for y in foreign(m[1])]
            else:
                x = [plain(part)]
            x = [" ".join(FOREIGN.get(p, p) for p in y.split()) + " " for y in x]
            s = [a + b for a in s for b in x][:2] if s else x
        out = []
        for t in s:
            t = voiced(t, w, after)
            for rx, to in RULES:
                t = rx.sub(to, t)
            out += sounds(t, SOUND)
        return out


def build() -> CroatianG2P:
    return CroatianG2P()
