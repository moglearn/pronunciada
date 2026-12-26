"""German text front-end.

Lexicon: ipa-dict de (MIT), stress from its ˈ/ˌ marks (monosyllabic content words: primary).
Other words, in this order: the table of names, English words by the English list (_de_loan),
compounds cut into listed words (_de_split), German spelling rules (_de_rules).
"""
from __future__ import annotations

import functools
import os
import re

from . import _de_loan as LOAN
from . import _de_rules as RULES
from . import _eu_common as C
from ._de_counted import counting
from ._de_split import Splitter
from ._eu_base import EuG2P

# Round 19 text handling (hyphen pieces, English readings of unknown words); 0 = round-18 front-end
TEXT_R19 = os.environ.get("PRONUNCIADA_DE_TEXT", "1") != "0" and os.environ.get("PRONUNCIADA_DE_R19", "1") != "0"
# Round 19 part 3: foreign-entry lexicon words (see German.loan_variants); "0" = off,
# "lts" / "lts_en" / "lts_en_nasal" = which readings are added
LOAN_DEFAULT = "lts_en"          # chosen on dev (results/round19_german.md section 9)
FOREIGN_SOUNDS = {"ʒ", "dʒ", "æ", "ɹ", "w", "θ", "ð", "ɜ", "ɜ˞", "ʌ"}

FUNC = {"der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem", "einer", "eines", "und",
        "oder", "aber", "in", "im", "an", "am", "auf", "aus", "bei", "mit", "nach", "von", "vom", "zu", "zum",
        "zur", "für", "um", "durch", "über", "unter", "vor", "ist", "sind", "war", "hat", "es", "er", "sie",
        "wir", "ihr", "ich", "du", "man", "sich", "nicht", "als", "wie", "dass", "ob", "wenn", "so", "auch",
        "noch", "schon", "nur", "doch", "ja", "mir", "mich", "dir", "dich", "ihm", "ihn", "uns", "euch"}
# weak forms (canonical stays the dictionary form)
WEAK = {
    "und": ["ʊ n", "n̩", "ʊ n t"], "ist": ["ɪ s"], "nicht": ["n ɪ ç", "n ɪ"], "ein": ["n̩", "aɪ n"],
    "eine": ["n ə", "aɪ n"], "einen": ["n̩", "aɪ n ə n"], "das": ["d a s", "s"], "es": ["ə s", "s"],
    "haben": ["h a m"], "sie": ["z ə"], "der": ["d ɐ", "d ɛ ɐ"], "den": ["d ə n", "n̩"], "dem": ["d ə m"],
}


# Function words: ZIPA's modal form on FLEURS de_de (canonical) + dictionary form (alt).
FUNC_PRON = {
    "mit": ("m iː t", ["m ɪ t"]), "um": ("uː m", ["ʊ m"]), "von": ("f oː n", ["f ɔ n"]),
    "vom": ("f oː m", ["f ɔ m"]), "dass": ("d ɑː s", ["d a s"]), "das": ("d a s", ["d ɑː s"]),
    "hat": ("h ɑː t", ["h a t"]), "es": ("eː s", ["ɛ s", "ə s"]), "des": ("d eː s", ["d ə s", "d ɛ s"]),
    "er": ("eːɐ", ["eː ʀ", "ə ʀ", "ɛ ʀ"]), "der": ("d eːɐ", ["d ə ʀ", "d eː ʀ", "d ɐ"]),
    "den": ("d ə n", ["d eː n"]), "und": ("ʊ n d", ["ʊ n t", "ʊ n"]), "in": ("ɪ n", ["iː n"]),
    "im": ("ɪ m", ["iː m"]), "an": ("a n", ["aː n"]), "für": ("f yːɐ", ["f yː ʀ", "f yː"]),
    "war": ("v aːɐ", ["v ɑː ʀ"]), "werden": ("v eː1 ʀ d ə n", ["v ə ʀ d ə n", "v eːɐ d n"]),
}


# German words whose dictionary entry leads with an English or another wrong reading
LEX_FIX = {
    "kilometer": ["k i2 l o m eː1 t ɐ", "k i1 l o m eː2 t ɐ"],
    "kilometern": ["k i2 l o m eː1 t ɐ n", "k i1 l o m eː2 t ɐ n"],
    "kilometers": ["k i2 l o m eː1 t ɐ s", "k i1 l o m eː2 t ɐ s"],
    "tun": ["t uː1 n"], "daten": ["d aː1 t n̩"], "beamte": ["b ə ʔ a1 m t ə"], "beamten": ["b ə ʔ a1 m t n̩"], "sir": ["z øː1 ɐ", "s œː1 ɐ"],
    "fakt": ["f a1 k t"], "fakten": ["f a1 k t n̩"], "time": ["t aɪ1 m"], "unicef": ["uː1 n i ts ɛ f"],
    "email": ["iː1 m eː l"], "emails": ["iː1 m eː l s"], "e-mail": ["iː1 m eː l"], "e-mails": ["iː1 m eː l s"],
    "mails": ["m eː1 l s"], "fonds": ["f ɔ̃ː1"], "marien": ["m a ʁ iː1 ə n"], "jahr": ["j ɑː1 ʁ"], "jahrs": ["j ɑː1 ʁ s"],
    "flucht": ["f l ʊ1 x t"], "pest": ["p ɛ1 s t"], "mappen": ["m a1 p n̩"], "mappe": ["m a1 p ə"], "lust": ["l ʊ1 s t"], "posten": ["p ɔ1 s t n̩"], "kurt": ["k ʊ1 ʁ t"],
    "urteil": ["ʊ1 ʁ t aɪ2 l"], "herzog": ["h ɛ1 ʁ ts oː2 k"], "wolga": ["v ɔ1 l g a"], "brut": ["b ʁ uː1 t"], "brüche": ["b ʁ ʏ1 ç ə"],
    "bingen": ["b ɪ1 ŋ ə n"], "bing": ["b ɪ1 ŋ"], "abel": ["aː1 b l̩"], "heidi": ["h aɪ1 d i"], "beate": ["b e aː1 t ə"], "roma": ["ʁ oː1 m a"],
    "schema": ["ʃ eː1 m a"], "putten": ["p ʊ1 t n̩"], "iren": ["iː1 ʁ ə n"], "juno": ["j uː1 n o"], "anna": ["a1 n a"], "game": ["g ɛɪ1 m"],
    "frame": ["f ʁ ɛɪ1 m"], "groove": ["g ʁ uː1 f"], "like": ["l aɪ1 k"], "style": ["s t aɪ1 l"], "challenge": ["tʃ ɛ1 l ɪ n tʃ"],
    "jean": ["ʒ ɑ̃ː1", "dʒ iː1 n"], "stefan": ["ʃ t ɛ1 f a n"], "china": ["ç iː1 n a", "k iː1 n a"], "chile": ["ç iː1 l ə", "tʃ iː1 l ə"], "chili": ["tʃ iː1 l i"], "darum": ["d a ʁ ʊ1 m"],
    "jazz": ["dʒ ɛ1 s"], "sechs": ["z ɛ1 k s"], "orchester": ["ɔ ʁ k ɛ1 s t ɐ", "ɔ ʁ ç ɛ1 s t ɐ"],
}

# names and web words the word list lacks or spells out by letter: said much as in English
NAMES = {k: v.split("|") for k, v in {
    "youtube": "j uː1 t j uː p", "netflix": "n ɛ1 t f l ɪ k s", "whatsapp": "v ɔ1 t s ɛ p", "jerry": "dʒ ɛ1 ʀ i", "x-ray": "ɛ1 k s ʀ ɛɪ",
    "#new": "n j uː1", "york": "j ɔ1 ʀ k", "tiktok": "t ɪ1 k t ɔ k", "spotify": "s p ɔ1 t ɪ f aɪ", "linkedin": "l ɪ1 ŋ k t ɪ n",
    "paypal": "p ɛɪ1 p ɛ l", "ipad": "aɪ1 p ɛ t", "ipod": "aɪ1 p ɔ t", "macbook": "m ɛ1 k b ʊ k", "gmail": "dʒ iː1 m ɛɪ l", "wifi": "v aɪ1 f aɪ",
    "github": "g ɪ1 t h a p", "mp": "ɛ2 m p eː1",
    "#at": "ɛ1 t", "#1st": "f œ1 ʀ s t", "#2nd": "s ɛ1 k ə n t", "#3rd": "s œ1 ʀ t"}.items()}

FINAL_E = True
LETTER_PRON = {"#aa": "ɑː1", "#ee": "eː1", "#ii": "iː1", "#oo": "oː1", "#uu": "uː1", "#be": "b eː1", "#ce": "ts eː1", "#de": "d eː1", "#ef": "ɛ1 f", "#ge": "g eː1", "#ha": "h ɑː1",
               "#jot": "j ɔ1 t", "#ka": "k ɑː1", "#el": "ɛ1 l", "#em": "ɛ1 m", "#en": "ɛ1 n", "#pe": "p eː1",
               "#ku": "k uː1", "#er": "ɛ1 ʀ", "#es": "ɛ1 s", "#te": "t eː1", "#vau": "f au1", "#we": "v eː1",
               "#ix": "ɪ1 k s", "#zet": "ts ɛ1 t", "#ä": "ɛː1", "#ö": "øː1", "#ü": "yː1"}


class German(EuG2P):
    lang = "de"
    native = "äöüß"
    foreign = {"š": "sch", "ş": "sch", "ș": "sch", "č": "tsch", "ć": "tsch", "ž": "sch", "ř": "rsch", "ñ": "nj", "ç": "ss",
               "ø": "ö", "ő": "ö", "ű": "ü", "œ": "ö", "æ": "ä", "è": "ä", "ê": "ä"}
    lex_name = "de"
    decimal_comma = True
    thousand_space = True
    ordinals = ""
    num_lang = "de"
    split_min_len = 7
    split_min_piece = 3
    split_primary = "first"      # German compounds: primary stress on the first element
    split_links = ("s", "es", "n", "en", "e")
    link_phones = {"s": ["s"], "es": ["ə", "s"], "n": ["n"], "en": ["ə", "n"], "e": ["ə"]}
    letters = {"a": "#aa", "b": "#be", "c": "#ce", "d": "#de", "e": "#ee", "f": "#ef", "g": "#ge", "h": "#ha", "i": "#ii",
               "j": "#jot", "k": "#ka", "l": "#el", "m": "#em", "n": "#en", "o": "#oo", "p": "#pe", "q": "#ku", "r": "#er",
               "s": "#es", "t": "#te", "u": "#uu", "v": "#vau", "w": "#we", "x": "#ix", "y": "#ypsilon", "z": "#zet",
               "ä": "#ä", "ö": "#ö", "ü": "#ü"}
    symbols = {"%": "prozent", "&": "und", "$": "dollar", "€": "euro", "£": "pfund", "+": "plus", "=": "gleich",
               "@": "#at", "°": "grad", "§": "paragraf"}
    abbrev = {"z.b": "zum beispiel", "d.h": "das heißt", "u.a": "unter anderem", "usw": "und so weiter",
              "bzw": "beziehungsweise", "ca": "circa", "dr": "doktor", "nr": "nummer", "km": "kilometer",
              "kg": "kilogramm", "cm": "zentimeter", "mio": "millionen", "mrd": "milliarden", "st": "sankt",
              "prof": "professor", "hr": "herr", "fr": "frau", "evtl": "eventuell", "ggf": "gegebenenfalls",
              "chr": "christus", "jh": "jahrhundert", "inkl": "inklusive", "vgl": "vergleiche", "tel": "telefon",
              "bspw": "beispielsweise", "geb": "geboren", "gebr": "gebrüder", "jr": "junior", "sr": "senior", "mr": "mister", "mrs": "missis",
              "etc": "et cetera", "kgl": "königlich", "ehem": "ehemals", "resp": "respektive", "bzgl": "bezüglich", "ltd": "limited", "hl": "heilige"}
    after_num = {"h": "uhr"}
    units = {"km": "kilometer", "kg": "kilogramm", "cm": "zentimeter", "mm": "millimeter", "m": "meter",
             "g": "gramm", "l": "liter",
             "km²": "quadratkilometer", "m²": "quadratmeter", "cm²": "quadratzentimeter", "mg": "milligramm", "ml": "milliliter",
             "ha": "hektar", "t": "tonnen", "gb": "gigabyte", "mb": "megabyte", "tb": "terabyte", "kwh": "kilowattstunden", "ghz": "gigahertz",
             "mhz": "megahertz", "std": "stunden", "min": "minuten", "s": "sekunden", "sek": "sekunden"}
    one = {"1": "ein"}
    cents = "{}"
    scales = frozenset({"tausend", "million", "millionen", "milliarde", "milliarden"})
    degrees = {"c": "celsius", "f": "fahrenheit"}
    after_km = {"h": "h"}            # native readers of FLEURS say the letter
    before_word = {("v", "chr"): "vor", ("n", "chr"): "nach"}
    times = "mal"
    _count = ("eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn")
    roman = dict.fromkeys(("kapitel", "typ", "phase", "teil", "band", "klasse", "stufe"), _count)
    regnal = tuple("der " + x for x in (
        "erste", "zweite", "dritte", "vierte", "fünfte", "sechste", "siebte", "achte", "neunte", "zehnte", "elfte", "zwölfte",
        "dreizehnte", "vierzehnte", "fünfzehnte", "sechzehnte", "siebzehnte", "achtzehnte"))
    # a day or century with a full stop is an ordinal: am 3. Oktober, das 19. Jahrhundert
    after_ordinal = frozenset({"januar", "februar", "märz", "april", "mai", "juni", "juli", "august", "september", "oktober",
                               "november", "dezember", "jahrhundert", "jh", "jh.", "jahrhunderts", "weltkrieg", "geburtstag", "platz"})
    optional_words = {"ein": "hundert tausend"}

    def in_context(self, toks, text):
        out = super().in_context(toks, text)
        for i in range(len(toks) - 1):
            t, nxt = toks[i], toks[i + 1]
            if t.kind == "num" and t.text.isdigit() and int(t.text) < 100 and nxt.text.lower() in self.after_ordinal \
                    and re.fullmatch(rf"\.[{C.GAP}]*", text[t.span[1]:nxt.span[0]]):
                said = C.number_words(C.Tok(t.text, t.span, "num", "."), "de", True, [])
                if said:
                    bare = i > 0 and toks[i - 1].text.lower() in ("der", "das", "die")
                    out[i] = ("say", said[0] + ("" if bare else "n"))
        for i in range(len(toks) - 1):
            if toks[i].text == "New" and toks[i + 1].text.startswith("York"):
                out[i] = ("say", "#new")
        counting(toks, text, out)
        return out

    def rewrite(self, phones, word):
        if phones[-2:] == ["ŋ", "ŋ"]:                # Einrichtungen: a syllabic ŋ written without its mark
            phones = list(phones[:-1]) + ["ə", "n"]
        """ZIPA conventions on FLEURS de_de: syllabic n̩/m̩/l̩ written ən/əm/əl (69 %), r as ʀ,
        vocalic ɐ after a vowel / in -er mostly as ʀ / əʀ, tense vowels written long even when
        unstressed (poːliːtsaɪ)."""
        out: list[str] = []
        for t in phones:
            ipa, st = C.parse_phone(t)
            sd = "" if st is None else str(st)
            if ipa in ("n̩", "m̩", "l̩", "ŋ̩"):              # ŋ̩ (Darstellungen, einzigen): the same -en
                out += ["ə" + sd, "n" if ipa[0] == "ŋ" else ipa[0]]
                continue
            if ipa in ("ʁ", "r"):
                out.append("ʀ")
                continue
            if ipa == "ɐ":
                out += ["ə" + sd, "ʀ"]
                continue
            if ipa == "aːɐ" and out and out[-1] == "j":      # Jahr: natives' r is heard apart
                out += ["ɑː" + sd, "ʀ"]
                continue
            if len(ipa) > 1 and ipa.endswith("ɐ") and ipa[0] in "aeiouyøɛɪʊɔʏœ":
                if "ː" in ipa:                       # long vowel + ɐ stays (deːɐ, vaːɐ)
                    out.append(ipa.replace("aː", "aː") + sd)
                else:
                    out += [ipa[:-1] + sd, "ʀ"]
                continue
            if ipa in ("i", "e", "o", "u", "y", "ø"):
                ipa = ipa + "ː"
            ipa = {"aɪ": "ai", "aʊ": "au", "aː": "ɑː"}.get(ipa, ipa)
            out.append(ipa + sd)
        # word-final schwa (-e): ZIPA writes eː (49 %) more often than ə (37 %)
        if FINAL_E and out and out[-1] == "ə" and len(out) > 2 and word[-1:] == "e":
            out[-1] = "eː"
        return out

    def lookup(self, w):
        if w in LETTER_PRON:
            return [LETTER_PRON[w].split()]
        if w in NAMES:
            return [x.split() for x in NAMES[w]]
        if w in LEX_FIX:
            return [x.split() for x in LEX_FIX[w]]
        if w in FUNC_PRON:
            return [FUNC_PRON[w][0].split()]
        r = super().lookup(w)
        if r and w[:2] == "um" and r[0][0][0] == "u" and w[2:3] in "bgz":        # umgebaut, listed with a long u
            r = [["ʊ" + r[0][0][1:]] + r[0][1:]]
        if r is None and len(w) == 1 and w in self.letters:
            r = super().lookup(self.letters[w])
        return r

    def lookup_compound(self, w):
        if w.endswith("'s"):                        # geht's, King's: the sound s, not the letter's name
            r = self.lookup(w[:-2])
            if r:
                return r[0] + ["s"]
        return super().lookup_compound(w)

    def _pron_uncached(self, norm):
        # round 19: a hyphenated word whose pieces are not all in the lexicon is read piece by
        # piece (each piece: lexicon, compound split or letter rules) instead of sending the
        # whole string, hyphen included, through the letter rules ("kivu-see" -> kivu + see)
        if TEXT_R19 and "-" in norm and norm not in NAMES and self.lookup_compound(norm) is None:
            parts = [p for p in norm.split("-") if p]
            if len(parts) > 1:
                out, oov = [], False
                for p in parts:
                    prons, o, _ = self._cache(p)
                    if not prons:
                        break
                    out.extend(prons[0])
                    oov |= o
                else:
                    return (tuple(out),), oov, "pieces"
        if norm not in self._number_words and self.lookup(norm) is None and self.respell(norm) == norm and self.lookup_compound(norm) is None:
            how, prons = self.unknown(norm)
            if prons:
                return tuple(tuple(self.rewrite(p, norm)) for p in prons), how in ("rules", "english"), how
        return super()._pron_uncached(norm)

    def unknown(self, w):
        """A word the list does not have: another spelling of one it has, English by its letters, a compound, else read by rule."""
        for a, b in (("ss", "ß"), ("ß", "ss"), ("ae", "ä"), ("oe", "ö"), ("ue", "ü")):       # heisst, muß, Fuehrer
            for v in {w.replace(a, b), w.replace(a, b, 1)} - {w} if a in w else ():
                r = self.lookup(v)
                if r:
                    return "respelled", r
        if LOAN.is_english(w):
            en = self._english()
            prons, oov, how = en._cache(en.normalise_word(w))
            if prons and not oov and how == "lex":
                return "english", LOAN.said(prons[0], w)
        cut = self.splitter.split(w)
        if cut:
            return "split", [cut[1]]
        return "rules", [self.oov(w)]

    @functools.cached_property
    def splitter(self):
        return Splitter(self.lex, {**{k: v for k, v in self.names.items() if len(k) > 4}, **{k: "\t".join(v) for k, v in LEX_FIX.items()}})

    def oov(self, w):
        said = RULES.read(w)
        if not said:                         # no vowel in it (PH, MHD): letter by letter
            for c in w:
                r = self.lookup(self.letters.get(c, c))
                said += [x.rstrip("12") for x in r[0]] if r else []
            for i in range(len(said) - 1, -1, -1):
                if C.is_nucleus_ipa(said[i]):
                    said[i] += "1"
                    break
        return said

    def _english(self):
        if self._en is None:
            from .en import build as _en_build

            self._en = _en_build()
        return self._en

    _en = None

    def english_variant(self, tok_text, items):
        """Round 19: English reading of a word the German lexicon does not know (letter rules,
        compound split of unknown pieces, hyphen pieces), when the English lexicon has it:
        names and English loans are common in German prompts and are said the English way."""
        if not TEXT_R19 or len(items) != 1:
            return None
        hows = [self._cache(p)[2] for p in [items[0]]]
        if items[0] not in NAMES and items[0] not in self.names and not any(h in ("rules", "split", "pieces", "english") for h in hows):
            return None
        en = self._english()
        norm = en.normalise_word(tok_text.strip(".,;:!?\"'„“”»«()"))
        pieces = [p for p in norm.split("-") if p]
        out = []
        for p in pieces:
            prons, oov, how = en._cache(p)
            if not prons or oov or how != "lex":
                return None
            out.extend(C.parse_phone(x)[0] for x in prons[0])
        return out or None

    def loan_variants(self, tok_text, items, w):
        """Round 19 (option, PRONUNCIADA_DE_LOAN): a lexicon word whose German entry is a foreign
        reading (it uses sounds German words do not have: nasal vowels, ʒ, dʒ, æ, ɹ, w, θ, ð) also
        accepts the German letter-rule reading, its English reading when the English lexicon has
        it, and nasal vowels said as vowel + ŋ (the usual German nativisation)."""
        mode = os.environ.get("PRONUNCIADA_DE_LOAN", LOAN_DEFAULT)
        if not TEXT_R19 or mode == "0" or len(items) != 1:
            return []
        canon = [p.ipa for p in w.phones]
        if not any("̃" in x or x in FOREIGN_SOUNDS for x in canon):
            return []
        if self._cache(items[0])[2] != "lex":
            return []
        out = []
        if self.lts is not None:
            ph = [x for x in self.oov(items[0]) if x and C.is_valid(C.parse_phone(x)[0])]
            if ph:
                out.append([C.parse_phone(x)[0] for x in self.rewrite(self.fix_stress(ph, items[0]), items[0])])
        if "en" in mode:
            en = self._english()
            prons, oov, how = en._cache(en.normalise_word(tok_text.strip(".,;:!?\"'„“”»«()")))
            if prons and not oov and how == "lex":
                out.append([C.parse_phone(x)[0] for x in prons[0]])
        if "nasal" in mode:
            for p in w.phones:
                if "̃" in p.ipa:
                    p.add_alt(p.ipa.replace("̃", "").replace("ː", "") + "ŋ", C.P_MED)
        return out

    def build_word(self, tok, items, warnings):
        w = super().build_word(tok, items, warnings)
        if not w.phones:
            return w
        ev = self.english_variant(tok.text, items)
        if ev:
            C.add_word_variant(w, ev, C.P_MED)
        for lv in self.loan_variants(tok.text, items, w):
            C.add_word_variant(w, lv, C.P_MED)
        single = len(items) == 1
        if single and items[0] in FUNC:
            if len(w.syls) == 1:
                w.syls = [(a, b, 0) for a, b, _ in w.syls]
        elif w.syls and not any(st == 1 for _, _, st in w.syls):
            # ipa-dict leaves monosyllables unmarked; compounds of unmarked pieces: first syllable
            a, b, _ = w.syls[0]
            w.syls[0] = (a, b, 1)
        if single and items[0] in WEAK:
            for alt in WEAK[items[0]]:
                C.add_word_variant(w, alt.split(), C.P_MED)
        if single and items[0] in FUNC_PRON:
            for alt in FUNC_PRON[items[0]][1]:
                C.add_word_variant(w, alt.split(), C.P_COMMON)
        ph = w.phones
        n = len(ph)
        lip_n = single and re.search(r"[bpfvw]en", items[0]) is not None and re.search(r"[bpfvw]em", items[0]) is None
        for k, p in enumerate(ph):
            nxt = ph[k + 1] if k + 1 < n else None
            # -en / -em / -el: schwa + sonorant ~ syllabic sonorant
            if p.ipa == "ə" and nxt is not None and nxt.ipa in ("n", "m", "l") and (k + 2 == n or not ph[k + 2].nucleus):
                p.add_alt("", C.P_COMMON)
            # haben as haːbm̩: written -en, so n is as good
            if p.ipa == "m" and k > 1 and ph[k - 1].ipa == "ə" and ph[k - 2].ipa in ("b", "p", "pf", "f", "v", "m") and lip_n:
                p.add_alt("n", C.P_COMMON)
            # r: uvular trill / fricative / tap; vocalised (ɐ) or lost after a vowel
            if p.ipa == "ʀ":
                for a in ("ʁ", "ɾ", "r"):
                    p.add_alt(a, C.P_COMMON)
                if k > 0 and ph[k - 1].nucleus and (nxt is None or not nxt.nucleus):
                    p.add_alt("ɐ", C.P_COMMON)
                    p.add_alt("", C.P_COMMON)
                    if ph[k - 1].ipa == "ə":
                        ph[k - 1].add_alt("ɐ", C.P_COMMON)
            if p.nucleus and p.ipa.endswith("ː") and p.ipa[0] in "ieouyø" and not any(
                    a <= k < b and st == 1 for a, b, st in w.syls):
                p.add_alt(p.ipa[:-1], C.P_COMMON)      # unstressed tense vowels: short
            if p.ipa == "z":
                p.add_alt("s", C.P_COMMON)              # southern voiceless s
            alt = {"ai": "aɪ", "au": "aʊ", "ɑː": "aː", "ç": "x"}.get(p.ipa)
            if alt:
                p.add_alt(alt, C.P_COMMON)
            if p.ipa == "eː" and k == n - 1 and p.nucleus and w.syls[-1][2] == 0:
                p.add_alt("ə", C.P_COMMON)
            if p.nucleus and p.ipa.endswith("ɐ") and len(p.ipa) > 1:
                p.add_alt(p.ipa[:-1] + "ʀ", C.P_COMMON)
                p.add_alt(p.ipa[:-1], C.P_MED)
            if p.ipa in ("t", "d") and k == n - 1 and k > 0 and ph[k - 1].ipa in ("n", "l", "ʀ"):
                p.add_alt("d" if p.ipa == "t" else "t", C.P_COMMON)
            if p.ipa == "ʃ" and k + 1 < n and ph[k + 1].ipa in ("t", "p") and (k == 0 or not ph[k - 1].nucleus):
                p.add_alt("s", C.P_MED)
        # optional glottal stop before a word-initial vowel
        if ph[0].nucleus:
            ph[0].add_alt("ʔ" + ph[0].ipa, C.P_MED)
        return w

    def connected(self, words):
        for i in range(len(words) - 1):
            w, nx = words[i], words[i + 1]
            # word-final t after a consonant before a consonant ("ist das", "nicht so") may drop
            last = w.phones[-1]
            if last.ipa == "t" and len(w.phones) > 1 and not w.phones[-2].nucleus and not nx.phones[0].nucleus:
                last.add_alt("", C.P_MED)


def build() -> German:
    return German()
