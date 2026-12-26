"""Italian text front-end.

Lexicon: WikiPron Italian (Wiktionary, CC BY-SA), stress added offline: written final accent,
else the syllable with ɛ/ɔ (only possible under stress), else a suffix model trained on those
words (~90 % on words of known stress). OOV: learned letter-context table + the same suffix model.
"""
from __future__ import annotations

import re

from . import _eu_common as C
from ._borrowed import adapted, flat_a, soft_ends
from ._es_fr_it_pt import CodeG2P
from ._eu_lts import LADDER, _key

# elided clitics (written with an apostrophe) -> phones
ELIDED = {
    "l": "l", "dell": "d e l l", "all": "a l l", "dall": "d a l l", "nell": "n e l l", "sull": "s u l l",
    "coll": "k o l l", "un": "u n", "quest": "k w e s t", "quell": "k w e l l", "c": "tʃ", "d": "d",
    "s": "s", "m": "m", "t": "t", "v": "v", "n": "n", "anch": "a n k", "cent": "tʃ e n t",
    "sant": "s a n t", "bell": "b ɛ l l", "tutt": "t u t t", "nessun": "n e s s u n", "buon": "b w ɔ n",
    "grand": "g r a n d", "senz": "s ɛ n ts", "com": "k o m", "dov": "d o v", "ch": "k", "gl": "ʎ",
    "qual": "k w a l", "po": "p ɔ1", "mo": "m ɔ1", "be": "b ɛ1", "di": "d i", "de": "d e",
}
FUNC = {"il", "lo", "la", "i", "gli", "le", "l'", "un", "uno", "una", "di", "a", "da", "in", "con", "su",
        "per", "tra", "fra", "e", "ed", "o", "od", "ma", "che", "se", "non", "mi", "ti", "si", "ci", "vi",
        "ne", "del", "al", "dal", "nel", "sul", "col", "dei", "ai", "dai", "nei", "sui", "coi", "degli",
        "agli", "dagli", "negli", "sugli", "ad"}
# words triggering raddoppiamento sintattico (plus every word with final stress)
RS_TRIGGER = {"a", "e", "è", "da", "che", "tra", "fra", "più", "già", "può", "ma", "o", "se", "so", "sto",
              "va", "fa", "fu", "qua", "là", "lì", "sì", "né", "chi", "tre", "re", "blu", "su", "come",
              "dove", "qualche", "sopra", "contra"}
OPEN = {"e": "ɛ", "o": "ɔ", "ɛ": "e", "ɔ": "o"}

# Stress (number of nuclei from the end: 0 final, 1 penult, 2 antepenult) for words without
# lexical evidence. Default penultimate; curated suffixes that are (almost) always antepenultimate.
ANTEPENULT_SUFFIXES = (
    "abile", "abili", "ibile", "ibili", "evole", "evoli", "esimo", "esima", "esimi", "esime",
    "issimo", "issima", "issimi", "issime", "errimo", "errima", "ologo", "ologa", "ologi", "ologhe",
    "ofono", "ofona", "ofoni", "ografo", "ografa", "ografi", "agine", "agini", "igine", "igini",
    "udine", "udini", "aggine", "aggini", "ico", "ica", "ici", "iche", "ichi", "ide", "idi",
    "ifero", "ifera", "ivoro", "ivora", "metro", "metri", "ssero", "ssimo", "rono", "ttero",
)
PENULT_EXCEPT = {"amico", "amica", "amici", "amiche", "antico", "antica", "antichi", "antiche", "fatica",
                 "fatiche", "formica", "formiche", "pudico", "mendico", "lombrico", "ombelico", "panico",
                 "chimico", "arrivederci", "dieci", "felice", "radice", "provincia", "provincie",
                 "nemico", "nemica", "nemici", "nemiche", "tedesco", "ventidue", "ventitré"}
ANTEPENULT_EXCEPT = {"panico", "chimico"}
# cercavano, vennero, potrebbero, trattandosi, ritiratosi: always the third from the end
ANTEPENULT_VERB = re.compile(r"[aei]vano$|(?:bb|cqu|dd|nn|pp|rr|ss|tt|[aeiou]s|[lnr]s)ero$|(?:[ae]ndo|[aiu]t[oaie])(?:si|gli)$|[ae]ndo(?:[lmtvc][oaie]|ne)$")
_PERSON_ONO = re.compile(r"(?:suon|tuon|perd|abband|ton|son|bu|cor|tr)ono$|[^aeiou]?ono$(?<=^.{4})")       # perdono, abbandono
ACUTE = dict(zip("áéíóúý", "aeioui"))                   # Spanish and Czech accents: María, González


def stress_from_end(word: str, n_nuclei: int) -> int:
    if n_nuclei <= 1:
        return 0
    if word[-1:] in "àèéìòóù":
        return 0
    if word in ANTEPENULT_EXCEPT and n_nuclei >= 3:
        return 2
    if word in PENULT_EXCEPT:
        return 1
    if n_nuclei >= 3 and (ANTEPENULT_VERB.search(word) or word.endswith("ono") and not _PERSON_ONO.search(word)):
        return 2
    if n_nuclei >= 3:
        for suf in ANTEPENULT_SUFFIXES:
            if word.endswith(suf):
                before = word[-len(suf) - 1: -len(suf)]
                if suf.startswith("ic") and (not before or before in "aeiouc"):
                    continue          # -aico, -eico (laico), -cico are not reliable
                return 2
    return 1


FUNC_PRON = {
    "la": "l a", "lo": "l o", "le": "l e", "il": "i l", "i": "i", "gli": "ʎ i", "un": "u n", "uno": "u1 n o",
    "di": "d i", "da": "d a", "in": "i n", "con": "k o n", "su": "s u", "per": "p e r", "tra": "t r a",
    "fra": "f r a", "e": "ɛ", "o": "o", "ma": "m a", "che": "k e", "se": "s e", "non": "n o n",
    "mi": "m i", "ti": "t i", "si": "s i", "ci": "tʃ i", "vi": "v i", "ne": "n e", "ed": "e d",
    "ad": "a d", "è": "ɛ1",
}
for _p, _q in (("d", "d e"), ("a", "a"), ("da", "d a"), ("n", "n e"), ("s", "s u")):
    _b = {"d": "de", "a": "a", "da": "da", "n": "ne", "s": "su"}[_p]
    _ph = {"d": "d e", "a": "a", "da": "d a", "n": "n e", "s": "s u"}[_p]
    FUNC_PRON.update({_b + "l": _ph + " l", _b + "lla": _ph + " l1 l a".replace("l1", "l"),
                      _b + "llo": _ph + " l l o", _b + "lle": _ph + " l l e", _b + "i": _ph + " i",
                      _b + "gli": _ph + " ʎ i", _b + "ll'": _ph + " l l"})
FUNC_PRON.update({"col": "k o l", "coi": "k o i", "sull'": "s u l l", "nell'": "n e l l"})
# ZIPA hears the articulated prepositions de- / ne- with open ɛ (FLEURS it_it)
for _k in [k for k in FUNC_PRON if k[:2] in ("de", "ne") and k not in ("di",)]:
    FUNC_PRON[_k] = FUNC_PRON[_k].replace(" e", " ɛ", 1)
# stress on the first vowel of the two-syllable articulated prepositions (della, dello ...)
for _k, _v in list(FUNC_PRON.items()):
    _t = _v.split()
    _nuc = [i for i, x in enumerate(_t) if x[0] in "aeiouɛɔ"]
    if len(_nuc) == 2 and _k not in ("uno",):
        _t[_nuc[0]] += "1"
        FUNC_PRON[_k] = " ".join(_t)


# entries the word list has wrong, and capitals said as a word
OWN = {
    "covid": "k ɔ1 v i d", "nasa": "n a1 z a", "unicef": "u1 n i tʃ e f",
    "famiglia": "f a m i1 ʎ ʎ a", "famiglie": "f a m i1 ʎ ʎ e", "miliardo": "m i l j a1 r d o", "miliardi": "m i l j a1 r d i",
    "edificio": "e d i f i1 tʃ o", "edifici": "e d i f i1 tʃ i", "sindaco": "s i1 n d a k o", "sindaci": "s i1 n d a tʃ i",
    "sfuggì": "s f u d dʒ i1", "iniziò": "i n i ts j ɔ1", "iniziava": "i n i ts j a1 v a", "iniziavano": "i n i ts j a1 v a n o",
    "inizierà": "i n i ts j e r a1", "cambiò": "k a m b j ɔ1", "inviò": "i n v i ɔ1", "avviò": "a v v i ɔ1",
    "ampliò": "a m p l i ɔ1", "rocce": "r ɔ1 t tʃ e", "azienda": "a dz j ɛ1 n d a", "aziende": "a dz j ɛ1 n d e",
    # names and web words said as in English
    "youtube": "j u t u1 b", "iphone": "a1 j f o n", "facebook": "f e1 j s b u k", "whatsapp": "w a t s a1 p", "skype": "s k a1 j p",
    "zoom": "dz u1 m", "wi-fi": "w a1 j f a j", "spotify": "s p o1 t i f a j", "airbnb": "ɛ r b i ɛ n b i1", "gmail": "dʒ i m e1 j l",
    "email": "i m e1 j l", "e-mail": "i m e1 j l", "new": "n j u1", "online": "o n l a1 j n", "website": "w ɛ1 b s a j t",
    "streaming": "s t r i1 m i n g", "chatgpt": "tʃ a t dʒ i p i t i1", "ok": "o k ɛ1 j", "dj": "d i dʒ ɛ1 j", "fbi": "ɛ f f e b i a1 j",
    "x-ray": "i k s r e1 j", "k-pop": "k e j p ɔ1 p", "t-shirt": "t i ʃ ɛ1 r t", "d-day": "d i d e1 j",
    "sim": "s i1 m", "pin": "p i1 n", "vip": "v i1 p", "latam": "l a1 t a m", "rom": "r ɔ1 m", "chilowatt": "k i1 l o v a t", "versus": "v ɛ1 r s u s",
    "megahertz": "m e g a ɛ1 r ts", "gigahertz": "dʒ i g a ɛ1 r ts",
}
FEMININE = frozenset("""ora libbra persona volta settimana tazza cucchiaiata pagina notte dozzina pinta oncia tonnellata bottiglia donna giornata
    mela cipolla città partita parola domanda finale iarda""".split())
MASCULINE = frozenset("""litro chilo giorno anno mese minuto secondo euro bicchiere grammo metro chilometro centimetro millimetro chilogrammo
    millilitro milligrammo gallone punto gol secolo passo paese uomo bambino libro cucchiaio cucchiaino pollice miglio limone pezzo""".split())


class Italian(CodeG2P):
    lang = "it"
    native = "àèéìíîòóùúüöøčšłćžş"
    foreign = {"ä": "e", "ç": "s", "ñ": "gn", "ș": "š", "ő": "ö", "ű": "ü"}
    loan = {"æ": "ɛ", "ʌ": "a", "ɪ": "i", "ʊ": "u", "ɑ": "o", "ɔ": "o", "ə": "e", "eɪ": "e j", "oʊ": "o", "ow": "o w", "aɪ": "a j",
            "aʊ": "a w", "ɔɪ": "o j", "ə˞": "e r", "ɜ˞": "e r", "θ": "t", "ð": "d", "ŋ": "n", "ɹ": "r", "l̴": "l", "h": "", "ʒ": "dʒ",
            "s_z": "s", "le": "o"}
    # letters Italian does not use, and words that end in a consonant
    loan_spelling = re.compile(r"^[a-z]+$(?<=[bcdfghjklmnpqrstvwxyz])|^(?=[a-z]+$).*(?:[jkwxy]|sh|th|ph|oo|ee|ght)")
    measured_mid = False           # round 16: see the open / close mid vowels in build_word
    lex_name = "it"
    decimal_comma = True
    thousand_space = True
    ordinals = "º|ª|°"
    num_lang = "it"
    letters = {"a": "a", "b": "bi", "c": "ci", "d": "di", "e": "e", "f": "effe", "g": "gi", "h": "acca",
               "i": "i", "j": "i lunga", "k": "cappa", "l": "elle", "m": "emme", "n": "enne", "o": "o",
               "p": "pi", "q": "cu", "r": "erre", "s": "esse", "t": "ti", "u": "u", "v": "vu",
               "w": "doppia vu", "x": "ics", "y": "ipsilon", "z": "zeta"}
    symbols = {"%": "per cento", "&": "e", "$": "dollari", "€": "euro", "£": "sterline", "+": "più", "=": "uguale",
               "@": "chiocciola", "°": "gradi"}
    abbrev = {"sig": "signor", "sigg": "signori", "sig.ra": "signora", "dott": "dottor", "prof": "professor",
              "ecc": "eccetera", "etc": "eccetera", "km": "chilometri", "kg": "chilogrammi", "cm": "centimetri",
              "n": "numero", "pag": "pagina", "st": "san", "s": "san", "usa": "u esse a",
              "a.c": "avanti cristo", "d.c": "dopo cristo"}
    abbrev_num = frozenset({"n"})
    abbrev_caps = frozenset({"usa"})
    units = {"km": "chilometri", "kg": "chilogrammi", "cm": "centimetri", "mm": "millimetri", "m": "metri",
             "g": "grammi", "l": "litri",
             "km²": "chilometri quadrati", "m²": "metri quadrati", "mph": "miglia all'ora"}
    one = {"1": "un", "chilometri": "chilometro", "chilogrammi": "chilogrammo", "centimetri": "centimetro",
           "millimetri": "millimetro", "metri": "metro", "grammi": "grammo", "litri": "litro", "quadrati": "quadrato", "dollari": "dollaro"}
    cents = "e {}"
    scales = frozenset({"mila", "milione", "milioni", "miliardo", "miliardi"})
    amount_of = "di"
    degrees = {"c": "celsius", "f": "fahrenheit"}
    own = OWN
    after_km = {"h": "all'ora"}
    times = "per"
    _century = (
        "primo", "secondo", "terzo", "quarto", "quinto", "sesto", "settimo", "ottavo", "nono", "decimo",
        "undicesimo", "dodicesimo", "tredicesimo", "quattordicesimo", "quindicesimo", "sedicesimo",
        "diciassettesimo", "diciottesimo", "diciannovesimo", "ventesimo", "ventunesimo",
        "ventiduesimo", "ventitreesimo",
    )
    roman = {"secolo": _century, "tipo": ("uno", "due", "tre", "quattro", "cinque")}
    regnal = _century
    elided = tuple(ELIDED)
    www = "vu vu vu"
    minus, point, number, page, versus, per_second = "meno", "punto", "numero", "pagina", "versus", "al secondo"
    fractions = {2: ("un mezzo", "mezzi"), 3: ("un terzo", "terzi"), 4: ("un quarto", "quarti"), 5: ("un quinto", "quinti"),
                 6: ("un sesto", "sesti"), 7: ("un settimo", "settimi"), 8: ("un ottavo", "ottavi"), 9: ("un nono", "noni"),
                 10: ("un decimo", "decimi")}
    half, and_half, of, link = ("mezzo", "mezza"), ("e mezzo", "e mezza"), "di", "e"
    of_forms = ("del", "della", "dei", "delle", "dello", "degli")
    day_words = frozenset(("il", "del", "al", "dal", "nel"))
    masculine, feminine = MASCULINE, FEMININE
    more_units = {"min": "minuti", "s": "secondi", "sec": "secondi", "ml": "millilitri", "mL": "millilitri", "mg": "milligrammi",
                  "W": "watt", "kW": "chilowatt", "V": "volt", "Hz": "hertz", "MHz": "megahertz", "GHz": "gigahertz",
                  "cm²": "centimetri quadrati", "mm²": "millimetri quadrati", "m³": "metri cubi", "cm³": "centimetri cubi",
                  "km³": "chilometri cubi"}
    singular = {"minuti": "minuto", "secondi": "secondo", "millilitri": "millilitro", "milligrammi": "milligrammo", "cubi": "cubo",
                "gradi": "grado", "sterline": "sterlina", "miglia": "miglio"}
    square, cube = "quadrati", "cubi"
    compass = {"N": "nord", "S": "sud", "E": "est", "O": "ovest", "W": "ovest"}
    century, century_links = ("secolo", "secoli"), frozenset(("e", "ed", "o", "al", "il", "del", "dal", "l"))
    before_next = {("p", "es"): ("per", "esempio"), ("ad", "es"): ("ad", "esempio")}
    hour_words = frozenset(("alle", "dalle", "le"))

    def agree(self, words, noun, unit, thousands=False):
        if words == ["uno"] and not thousands:
            return ["una"] if noun in FEMININE or noun == "sterlina" else ["un"] if unit or noun in MASCULINE else words
        return words

    def hour(self, words):
        return ["una"] if words == ["uno"] else words

    def expand_token(self, tok, warnings):
        items = super().expand_token(tok, warnings)
        if items and len(items) == 1 and "'" in items[0] and items[0] not in self.lex:
            head, _, tail = items[0].partition("'")
            return [head + "'"] + ([tail] if tail else [])
        return items

    inflect_finals = (("i", ("o", "e", "a")), ("e", ("a", "o")), ("a", ("o", "e")), ("o", ("a", "e")),
                      ("he", ("a",)), ("hi", ("o",)))
    soft_cg = True
    inflect_phones = {"a": ["a"], "o": ["o"], "e": ["e"], "i": ["i"], "he": ["e"], "hi": ["i"]}

    def fix_stress(self, phones, word=""):
        if any(p[-1] == "1" for p in phones) and set(word) & set(ACUTE):
            return phones                        # the accent has set it
        out = [C.parse_phone(p)[0] for p in phones]
        nuc = [i for i, p in enumerate(out) if C.is_nucleus_ipa(p)]
        if nuc and word.endswith("ano") and len(nuc) > 2 and (word[:-2] + "re" in self.lex or word[:-3] + "iare" in self.lex):
            out[nuc[-3]] += "1"                  # trovano from trovare
        elif nuc:
            out[nuc[len(nuc) - 1 - min(len(nuc) - 1, stress_from_end(word, len(nuc)))]] += "1"
        return out

    def rewrite(self, phones, word):
        """ZIPA conventions on FLEURS it_it: ʎ ɲ ʃ (always long between vowels) are written
        single, geminate affricates as one affricate."""
        out = []
        for t in phones:
            ipa, st = C.parse_phone(t)
            if ipa == "ɔ":                       # ZIPA writes o for 62 % of open ɔ
                t = "o" + ("" if st is None else str(st))
            if out and ipa in ("ʎ", "ɲ", "ʃ") and C.parse_phone(out[-1])[0] == ipa:
                continue
            if out and ipa in ("ts", "dz", "tʃ", "dʒ") and C.parse_phone(out[-1])[0] == ipa[0]:
                out.pop()
            out.append(t)
        return out

    def lookup(self, w):
        if w[-1:] in ("í", "ú", "á", "ó") and w not in self.names:       # cosí, piú typed with the other accent
            w = w[:-1] + dict(zip("íúáó", "ìùàò"))[w[-1]]
        if w in FUNC_PRON:
            return [FUNC_PRON[w].split()]
        if w == "usa":                               # the verb; the country goes through `abbrev`
            return ["u1 z a".split()]
        if w.endswith("'") and len(w) > 1:
            head = w[:-1]
            if head in ELIDED:
                return [ELIDED[head].split()]
            for v in ("", "o", "a", "e", "i"):      # elided form of a known word: drop final vowel
                r = super().lookup(head + v)
                if r:
                    ph = [C.parse_phone(x)[0] for x in r[0]]
                    if v and C.is_nucleus_ipa(ph[-1]):
                        ph = ph[:-1]
                    if any(C.is_nucleus_ipa(x) for x in ph):
                        return [ph]
            return None
        return super().lookup(w)

    def borrowed(self, w):
        if not self.loan_spelling.search(w) or w[-1] in "lmnr" and any(w + v in self.lex for v in "eoi"):       # signor, minor, final
            return None
        return self.as_loan(w, self.loan)

    def as_loan(self, w, loan):
        return adapted(w, loan, double=True)

    def oov(self, w):
        if w.endswith("ò") and len(w) > 4:          # negoziò from negozio: the stress moves to the ending
            for v in "oa":
                r = super().lookup(w[:-1] + v)
                if r:
                    ph = [C.parse_phone(x)[0] for x in r[0]]
                    if C.is_nucleus_ipa(ph[-1]):
                        return [{"ɔ": "o", "ɛ": "e"}.get(x, x) for x in ph[:-1]] + ["o1"]
        k = next((i for i, ch in enumerate(w) if ch in ACUTE), -1)
        if k < 0:
            return self.letter_sounds(w)
        plain = "".join(ACUTE.get(ch, ch) for ch in w)
        if w[k] in "íú" and plain[k + 1:k + 2] in tuple("aeo"):      # María: the i is a vowel of its own
            a, b = self.letter_sounds(plain[:k + 1]), self.letter_sounds(plain[k + 1:])
        else:
            a, b = self.letter_sounds(plain), []
            before = len(self.letter_sounds(plain[:k + 1]))
            a, b = a[:before], a[before:]
        a, b = ([C.parse_phone(p)[0] for p in x] for x in (a, b))
        i = next((i for i in range(len(a) - 1, -1, -1) if C.is_nucleus_ipa(a[i])), -1)
        if i >= 0:
            a[i] += "1"
        return a + b

    def letter_sounds(self, w):
        """The learned table, letter by letter, with the letters it gets wrong set right."""
        padded = "^" + w + "$"
        out = [next((v for v in (self.lts.table.get(_key(padded, i, k, m)) for k, m in reversed(LADDER)) if v is not None), "")
               for i in range(1, len(padded) - 1)]
        for m in re.finditer("z+", w):                       # always an affricate
            i, j = m.span()
            if not {"ts", "dz"} & set("_".join(out[i:j + 1]).split("_")):
                out[i:j] = [""] * (j - i - 1) + ["ts" if i else "dz"]
        for m in re.finditer("sc(?=[eiìèé])", w):            # uscì like uscire
            if out[m.start()] == "s" and out[m.start() + 1] == "tʃ":
                out[m.start()], out[m.start() + 1] = "", "ʃ"
        if len(w) > 2 and w[-1] in "jy" and w[-2] in "aeiou" and not out[-1]:       # Nikolaj, Sergej
            out[-1] = "j"
        return [p for x in out if x for p in x.split("_")]

    def build_word(self, tok, items, warnings):
        w = super().build_word(tok, items, warnings)
        if not w.phones:
            return w
        if len(items) == 1 and items[0] in FUNC and len(w.syls) == 1:
            w.syls = [(a, b, 0) for a, b, _ in w.syls]
        soft_ends(w)
        if len(items) == 1:
            flat_a(self, w, items[0])
        ph = w.phones
        stressed = set()
        for a, b, st in w.syls:
            if st == 1:
                stressed.update(range(a, b))
        for k, p in enumerate(ph):
            # open/closed e o vary regionally in stressed syllables
            # Round 16 (MEASURED_MID): natives use the partner for stressed e 26 %, ɛ 32-40 %,
            # unstressed e 4 %, stressed o 13 % (bench/calib/alt_audit.py, FLEURS validation);
            # alternatives under 15 % (the round-8 bar) are dropped.
            if p.nucleus and p.ipa[0] in OPEN and (k in stressed or p.ipa[0] in "eɛ"):
                if not (self.measured_mid and ((p.ipa[0] == "e" and k not in stressed) or p.ipa[0] == "o")):
                    p.add_alt(OPEN[p.ipa[0]] + p.ipa[1:], C.P_COMMON if k in stressed else C.P_MED)
            # intervocalic s voicing varies (north z, centre-south s)
            if p.ipa in ("s", "z") and 0 < k < len(ph) - 1 and ph[k - 1].nucleus and ph[k + 1].nucleus:
                p.add_alt("z" if p.ipa == "s" else "s", C.P_COMMON)
            # z: ts ~ dz
            if p.ipa in ("ts", "dz"):
                p.add_alt("dz" if p.ipa == "ts" else "ts", C.P_MED)
            # geminates may be realised short in fast speech
            if k + 1 < len(ph) and not p.nucleus and ph[k + 1].ipa == p.ipa:
                p.add_alt("", C.P_LOW)
        w.info["final_stress"] = bool(w.syls) and w.syls[-1][2] == 1 and len(w.syls) > 1
        return w

    def connected(self, words):
        for i in range(len(words) - 1):
            w, nx = words[i], words[i + 1]
            items = w.info.get("items", [])
            first = nx.phones[0]
            # raddoppiamento sintattico: optional lengthening of the next word's initial consonant
            if (items and items[-1] in RS_TRIGGER or w.info.get("final_stress")) and not first.nucleus \
                    and len(nx.phones) > 1 and (nx.phones[1].nucleus or nx.phones[1].ipa in ("r", "l", "j", "w")) \
                    and first.ipa not in ("j", "w", "ʎ", "ɲ", "ʃ"):
                first.add_alt(first.ipa[0] + first.ipa, C.P_MED)
            # vowel sandhi: final unstressed vowel before a vowel may be elided
            last = w.phones[-1]
            if last.nucleus and first.nucleus and w.syls[-1][2] != 1:
                last.add_alt("", C.P_MED)


def build() -> Italian:
    return Italian()
