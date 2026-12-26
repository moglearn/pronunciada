"""French text front-end (no word stress: RefSyllable.stress = None).

Lexicon: ipa-dict fr_FR (MIT), names in fr_names.tsv. Other words: spelling rules (_fr_spelling). Elided clitics (l' d' qu' ...)
are part of the following word. Liaison: obligatory contexts in the canonical form, optional ones
as a liaison consonant with a "" alternative; schwa elision as "" alternatives.
"""
from __future__ import annotations

import re

from . import _eu_common as C
from ._es_fr_it_pt import CodeG2P
from ._borrowed import adapted
from ._eu_base import roman_value
from ._fr_spelling import say

ELIDED = {"l": "l", "d": "d", "j": "ʒ", "m": "m", "t": "t", "s": "s", "n": "n", "c": "s", "ç": "s",
          "qu": "k", "jusqu": "ʒ y s k", "lorsqu": "l ɔ ʁ s k", "puisqu": "p ɥ i s k", "quoiqu": "k w a k",
          "presqu": "p ʁ ɛ s k", "quelqu": "k ɛ l k"}
# homographs / clitics. ZIPA's French labels follow the first reading of CharsiuG2P "fra"
# (FLEURS fr_fr: "est" heard [ɛst] 77 %, "un" [yn] 84 %); the natural forms are alternatives.
FUNC_PRON = {"est": "ɛ s t", "plus": "p l y", "tous": "t u", "fils": "f i s", "as": "a", "couvent": "k u v",
             "t": "t", "-t-": "t", "ce": "s ə", "que": "k ə", "de": "d ə", "le": "l ə", "je": "ʒ ə",
             "me": "m ə", "te": "t ə", "se": "s ə", "ne": "n ə", "un": "y n", "en": "ɑ̃", "dix": "d i s",
             "six": "s i s", "huit": "ɥ i t", "cent": "s ɑ̃", "vingt": "v ɛ̃", "neuf": "n œ f", "os": "ɔ s"}
LATENT = {"s": "z", "x": "z", "z": "z", "t": "t", "d": "t", "n": "n", "p": "p", "r": "ʁ"}
OBLIGATORY = {"les", "des", "ces", "mes", "tes", "ses", "nos", "vos", "leurs", "aux", "un", "aucun", "mon",
              "ton", "son", "quels", "quelles", "certains", "certaines", "plusieurs", "deux", "trois",
              "six", "dix", "nous", "vous", "ils", "elles", "on", "en", "dans", "chez", "sans", "sous",
              "très", "tout", "quand", "dont", "bien", "rien", "aucuns", "toutes", "tous", "grands",
              "petits", "grand", "petit", "gros", "premier", "dernier", "vingt", "cent", "c'est", "lesquels"}
OPTIONAL = {"est", "sont", "ont", "était", "étaient", "avait", "avaient", "sera", "seront", "pas", "plus",
            "mais", "toujours", "jamais", "après", "avant", "depuis", "assez", "trop", "beaucoup", "souvent",
            "peu", "font", "vont", "doit", "peut", "fait", "étant", "comment", "alors", "pendant", "devant"}
# no liaison before these: les haricots
H_ASPIRE = re.compile("""h(?:ach[eiu]|agard|aie|ain|aï[rs]|alag|all(?:s?$|e)|alo(?:s$|$)|alte(?:s$|$)|amac|amburg|ameau|ammam|ampe|amster|anch|and|angar|
anne|ant|app|arangu|aras|arc[eè]l|ard|arem|areng|argn|aricot|arnai|arp|asard|auss|aut|avre|ayon|eaume|enni|éraut|ériss|erni|éron|éros$|erse|eurt|ibou|
ideu|iérarch|ip-|ippie|iss|obby|och|ockey|olland|omard|ongr|ont|oquet|orde|ors|ott|oubl|oue|ouill|oul|oupp|ousse|oux|ublot|uche|uée|uer|uguenot|uit$|
uiti|ulott|une$|upp|url|urra|ussard|utte)|hâ|hêtr""".replace("\n", ""))
LETTER_PRON = {"#a": "a", "#bé": "b e", "#cé": "s e", "#dé": "d e", "#e": "ə", "#effe": "ɛ f", "#gé": "ʒ e",
               "#ache": "a ʃ", "#i": "i", "#ji": "ʒ i", "#ka": "k a", "#elle": "ɛ l", "#emme": "ɛ m", "#enne": "ɛ n",
               "#o": "o", "#pé": "p e", "#qu": "k y", "#erre": "ɛ ʁ", "#esse": "ɛ s", "#té": "t e", "#u": "y",
               "#vé": "v e", "#double": "d u b l", "#ixe": "i k s", "#grec": "g ʁ ɛ k", "#zède": "z ɛ d",
               "#plus": "p l y s"}
CLITIC_SCHWA = {"le", "de", "ce", "je", "me", "te", "se", "ne", "que"}
VOWEL_LETTERS = set("aeiouyéèêëàâîïôûùœæ")


class French(CodeG2P):
    lang = "fr"
    native = "éèêëàâîïôöûùüÿœæç"
    foreign = {"š": "ch", "ş": "ch", "ș": "ch", "č": "tch", "ć": "tch", "ž": "j", "ñ": "gn", "ä": "è",
               "ø": "ö", "ú": "ou", "ū": "ou", "ő": "ö", "ű": "u", "ã": "an", "õ": "on"}
    lex_name = "fr"
    use_lts = False
    default_stress = None
    decimal_comma = True
    thousand_space = True
    ordinals = "er|re|ère|e|ème|es|èmes"
    num_lang = "fr"
    letters = {"a": "#a", "b": "#bé", "c": "#cé", "d": "#dé", "e": "#e", "f": "#effe", "g": "#gé", "h": "#ache",
               "i": "#i", "j": "#ji", "k": "#ka", "l": "#elle", "m": "#emme", "n": "#enne", "o": "#o", "p": "#pé",
               "q": "#qu", "r": "#erre", "s": "#esse", "t": "#té", "u": "#u", "v": "#vé", "w": "#double #vé",
               "x": "#ixe", "y": "#i #grec", "z": "#zède"}
    symbols = {"%": "pour cent", "&": "et", "$": "dollars", "€": "euros", "£": "livres", "+": "#plus", "=": "égale",
               "@": "arobase", "°": "degrés"}
    abbrev = {"m": "monsieur", "mme": "madame", "mlle": "mademoiselle", "dr": "docteur", "st": "saint",
              "ste": "sainte", "etc": "et cetera", "km": "kilomètres", "kg": "kilogrammes", "cm": "centimètres",
              "env": "environ", "av": "avenue", "bd": "boulevard", "n°": "numéro"}
    after_num = {"h": "heures"}
    units = {"km": "kilomètres", "kg": "kilogrammes", "cm": "centimètres", "mm": "millimètres", "m": "mètres",
             "g": "grammes", "l": "litres",
             "km²": "kilomètres carrés", "m²": "mètres carrés", "mph": "miles par heure"}
    cents = "{}"
    scales = frozenset({"mille", "million", "millions", "milliard", "milliards"})
    amount_of = "de"
    degrees = {"c": "celsius", "f": "fahrenheit"}
    own = {"covid": "k ɔ v i d", "sœurs": "s œ ʁ", "suffit": "s y f i", "suffisent": "s y f i z", "hongrie": "ɔ̃ g ʁ i",
           "hongrois": "ɔ̃ g ʁ w a", "hongroise": "ɔ̃ g ʁ w a z", "fasse": "f a s", "fasses": "f a s", "fassent": "f a s",
           "kong": "k ɔ̃ g", "messieurs": "m e s j ø", "eurent": "y ʁ", "jean": "ʒ ɑ̃", "ier": "p ʁ ə m j e", "xve": "k ɛ̃ z j ɛ m",
           "google": "g u g œ l", "iphone": "a j f ɔ n", "ipad": "a j p a d", "facebook": "f ɛ j s b u k", "whatsapp": "w a t s a p",
           "netflix": "n ɛ t f l i k s", "twitter": "t w i t œ ʁ", "linkedin": "l i n k ɛ d i n", "skype": "s k a j p",
           "bluetooth": "b l u t u s", "windows": "w i n d o z", "amazon": "a m a z ɔ n", "uber": "y b ɛ ʁ", "airbnb": "ɛ ʁ b i ɛ n b i",
           "gmail": "dʒ i m ɛ l", "new": "n j u", "email": "i m ɛ l", "e-mail": "i m ɛ l", "online": "ɔ n l a j n", "website": "w ɛ b s a j t",
           "selfie": "s ɛ l f i", "android": "ɑ̃ d ʁ ɔ i d", "tesla": "t ɛ s l a", "chatgpt": "tʃ a t ʒ e p e t e", "com": "k ɔ m", "org": "ɔ ʁ g",
           "x-ray": "i k s ʁ ɛ", "d-day": "d i d ɛ", "sim": "s i m", "led": "l ɛ d", "latam": "l a t a m", "versus": "v ɛ ʁ s y s",
           "megahertz": "m e g a ɛ ʁ t s", "gigahertz": "ʒ i g a ɛ ʁ t s"}
    # English sound -> French sound, and the spellings that mark an English word (French names must not match)
    loan = {"æ": "a", "ʌ": "œ", "ɪ": "i", "ʊ": "u", "ɑ": "ɔ", "ɔ": "ɔ", "oʊ": "o", "eɪ": "ɛ", "aɪ": "a j", "aʊ": "a w",
            "ɔɪ": "ɔ j", "ə˞": "œ ʁ", "ɜ˞": "œ ʁ", "ə": "ə", "ŋ": "ŋ", "θ": "s", "ð": "z", "ɹ": "ʁ", "l̴": "l", "h": "", "le": "œ", "s_z": "s"}
    loan_spelling = re.compile("^(?:wh|kn|wr|sh)|oo|ee|ck|ght|sh$|w|[^aeious]son$|[lxmpswgr]ton$|(?:ing|ham|ford|field|man)$")
    after_km = {"h": "heure"}
    times = "fois"
    regnal = ("premier", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze", "douze", "treize",
              "quatorze", "quinze", "seize", "dix-sept", "dix-huit", "dix-neuf", "vingt", "vingt et un", "vingt-deux",
              "vingt-trois")
    elided = tuple(ELIDED)
    spelled = frozenset(("EU", "US", "USA"))
    before_word = {("av", "j"): "avant", ("apr", "j"): "après"}
    minus, point, number, page, versus, per_second = "moins", "point", "numéro", "page", "versus", "par seconde"
    fractions = {2: ("un demi", "demis"), 3: ("un tiers", "tiers"), 4: ("un quart", "quarts"), 5: ("un cinquième", "cinquièmes"),
                 6: ("un sixième", "sixièmes"), 7: ("un septième", "septièmes"), 8: ("un huitième", "huitièmes"),
                 9: ("un neuvième", "neuvièmes"), 10: ("un dixième", "dixièmes")}
    half, and_half, of, link = ("un demi", "un demi"), ("et demi", "et demi"), "de", "et"
    of_forms = ("du", "des")
    day_words = frozenset(("le", "du", "au"))
    masculine = frozenset("litre verre kilo gramme mètre kilomètre tasse cuillère cuillerée livre pouce mile page journée finale bouteille".split())
    more_units = {"min": "minutes", "s": "secondes", "ml": "millilitres", "mL": "millilitres", "mg": "milligrammes", "W": "watts",
                  "kW": "kilowatts", "V": "volts", "Hz": "hertz", "MHz": "megahertz", "GHz": "gigahertz", "po": "pouces",
                  "cm²": "centimètres carrés", "mm²": "millimètres carrés", "m³": "mètres cubes", "cm³": "centimètres cubes",
                  "km³": "kilomètres cubes"}
    square, cube = "carrés", "cubes"
    dotted_degree = False
    compass = {"N": "nord", "S": "sud", "E": "est", "O": "ouest", "W": "ouest"}
    before_next = {("p", "ex"): ("par", "exemple")}

    def in_context(self, toks, text):
        out = super().in_context(toks, text)
        for i, t in enumerate(toks):
            prev = self.normalise_word(toks[i - 1].text.rstrip(".")) if i else ""
            if t.text == "J." and prev in ("av", "avant", "apr", "après") and i + 1 < len(toks) and toks[i + 1].text == "C.":
                out[i], out[i + 1] = ("say", "jésus"), ("say", "christ")
            elif t.kind == "num" and t.num == "1" and t.ordinal in ("re", "ère"):
                out[i] = ("say", "première")
            elif t.text == "2nd":
                out[i] = ("say", "second")
            elif t.text in ("nde", "de") and i and toks[i - 1].text == "2" and toks[i - 1].span[1] == t.span[0]:
                a, b = toks[i - 1].span[0], t.span[1]
                toks[i - 1] = C.Tok(text[a:b], (a, b), "num")
                out[i - 1], out[i] = ("say", "seconde"), ("drop", "")
        return out

    def nth(self, value):
        return " ".join(self.expand_token(C.Tok(f"{value}e", (0, 0), "num", "e", str(value)), []) or [])

    def _roman(self, toks, text, low, i, out):
        m = re.fullmatch("([IVX]+)(er|re|e|ème|es|èmes)", toks[i].text)           # au XVIIIe siècle
        n = roman_value(m[1]) if m else 0
        if not n:
            return super()._roman(toks, text, low, i, out)
        out[i] = ("say", "première" if m[2] == "re" else "premier" if n == 1 else self.nth(n))
        return True

    def expand_token(self, tok, warnings):
        items = super().expand_token(tok, warnings)
        if items and len(items) == 1 and "'" in items[0] and items[0] not in self.lex:
            head, _, tail = items[0].partition("'")
            if head in ELIDED and tail:
                return [head + "'", tail]
        return items

    def lookup(self, w):
        if w in LETTER_PRON:
            return [LETTER_PRON[w].split()]
        if w in FUNC_PRON:
            return [FUNC_PRON[w].split()]
        if w.endswith("'") and w[:-1] in ELIDED:
            return [ELIDED[w[:-1]].split()]
        prons = super().lookup(w)
        if not prons and "oe" in w:                 # soeur, coeur, oeil typed without the œ key
            prons = super().lookup(w.replace("oe", "œ"))
        if prons and w.endswith("iennent"):         # viennent: no nasal vowel before a spoken n
            prons = [p[:-2] + [p[-2].replace("ɛ̃", "ɛ"), "n"] if len(p) > 2 and p[-1] == "n" else p for p in prons]
        # Lexicon compounds ending in -un / 'un (vingt-et-un, trente-et-un, quelqu'un, ...)
        # bypass FUNC_PRON["un"] = "y n", while ZIPA still emits [y n] for the final "un" piece.
        if prons and w.endswith(("-un", "'un")):
            prons = [p[:-1] + ["y", "n"] if p and p[-1] in ("œ̃", "ɛ̃") else p for p in prons]
        return prons

    def borrowed(self, w):
        """Boston, Wood: an English word with French sounds (no stress)."""
        if not self.loan_spelling.search(w):
            return None
        ph = adapted(w, self.loan)
        ph = [p.rstrip("012") for p in ph or []]
        if w.endswith("er") and ph[-2:] == ["e", "ʁ"]:
            ph[-2] = "œ"
        return (ph[:-1] if ph[-2:] == ["ŋ", "g"] else ph) or None

    def lookup_compound(self, w):
        pieces = [p for p in re.split("[-']", w) if p]
        if len(pieces) > 1 and "'" not in w and all(self.lookup(p) for p in pieces):
            return self._joined(pieces)
        return None if w.endswith("'s") else super().lookup_compound(w)

    def oov(self, w):
        return self._joined([p for p in re.split("[-']", w.replace("c'h", "k")) if p])           # Plomarc'h

    def _joined(self, pieces):
        """The parts of a hyphenated word one after the other, with the liaisons that are always made."""
        out: list[str] = []
        for k, p in enumerate(pieces):
            if p in ELIDED and k + 1 < len(pieces):                       # Villeneuve-d'Ascq
                out += ELIDED[p].split()
                continue
            ph = ["s"] if p == "s" and k else self._piece(p)              # Edward's
            last = pieces[k - 1] if k else ""
            if ph and C.is_nucleus_ipa(ph[0]) and not H_ASPIRE.match(p):
                if p in ("il", "elle", "on", "ils", "elles") and last[-1:] in ("t", "d") or last == "saint":
                    out += ["t"] if out[-1:] != ["t"] else []            # disait-il, Saint-Aignan
                elif last == "en":
                    out.append("n")                                      # Saint-Germain-en-Auxois
                elif last in ("les", "aux", "des") or p in ("y", "en") and k + 1 == len(pieces) and last[-1:] in ("s", "z"):
                    out.append("z")                                      # allez-y
            out += ph
        return out

    def _piece(self, p):
        known = self.lookup(p) or (self.lookup(p[:-1]) if len(p) > 3 and re.search("[^aious]s$", p) else None)
        if known:
            return known[0]
        if len(p) < 5 and not re.search("[aeiouyà-öù-ÿœ]", p):                     # tv, rnb
            return [x for ch in p for name in self.letters.get(ch, "").split() for x in self.lookup(name)[0]]
        return self.borrowed(p) or say(p, self.lex.__contains__)

    def build_word(self, tok, items, warnings):
        w = super().build_word(tok, items, warnings)
        if not w.phones:
            return w
        ph = w.phones
        n = len(ph)
        if items == ["est"]:
            ph[1].add_alt("", C.P_COMMON)
            ph[2].add_alt("", C.P_COMMON)
        w.info["figure"] = tok.kind == "num"
        if tok.kind == "num" and "un" in items[:-1]:                     # 1,5 and 1 000 000: "un" as in the lone word
            at = 0
            for it in items[:-1]:
                if it == "un":
                    ph[at].add_alt("œ̃", C.P_COMMON)
                    ph[at].add_alt("ɛ̃", C.P_COMMON)
                    ph[at + 1].add_alt("", C.P_COMMON)
                at += sum(len(self._cache(x)[0][0]) for x in it.split() if self._cache(x)[0])
        last_it = items[-1] if items else ""
        if (last_it == "un" or last_it.endswith(("-un", "'un"))) \
                and n >= 2 and ph[-2].ipa == "y" and ph[-1].ipa == "n":
            ph[-2].add_alt("œ̃", C.P_COMMON)
            ph[-2].add_alt("ɛ̃", C.P_COMMON)
            ph[-1].add_alt("", C.P_COMMON)
        # final orthographic -e / -es after a pronounced consonant: optional final schwa
        if last_it.endswith(("e", "es")) and not last_it.endswith(("ée", "ées", "ie", "ies", "ue", "ues")) \
                and n > 1 and not ph[-1].nucleus:
            ph[-1].add_alt(ph[-1].ipa + "ə", C.P_MED)
            ph[-1].add_alt(ph[-1].ipa + "ɛ", C.P_MED)
        for k, p in enumerate(ph):
            if p.ipa == "ə":
                # schwa elision (le, de, que ...; samedi, petit)
                last = items[-1] if items else ""
                p.add_alt("", C.P_COMMON if (len(items) == 1 and last in CLITIC_SCHWA) else C.P_MED)
            if p.ipa == "ʁ":
                p.add_alt("ʀ", C.P_COMMON)
                if k == n - 1 and k > 0 and not ph[k - 1].nucleus:
                    p.add_alt("", C.P_MED)                 # final cluster -tre, -bre simplification
            if p.ipa == "l" and k == n - 1 and k > 0 and not ph[k - 1].nucleus:
                p.add_alt("", C.P_MED)                     # table, possible
            alt = {"œ̃": "ɛ̃", "e": "ɛ", "ɛ": "e", "o": "ɔ", "ɔ": "o", "ø": "œ", "œ": "ø", "a": "ɑ",
                   "ɑ": "a"}.get(p.ipa)
            if alt:
                p.add_alt(alt, C.P_COMMON)
        # latent final consonant for liaison (orthography vs pronunciation)
        last_item = items[-1] if items else ""
        latent = None
        if last_item and last_item[-1] in LATENT:
            cons = LATENT[last_item[-1]]
            last_ph = ph[-1].ipa
            if last_ph != cons and (ph[-1].nucleus or last_item[-1] in "sxz"):
                if not (last_item[-1] == "n" and "̃" not in last_ph):
                    if not (last_item[-1] == "r" and last_item not in ("premier", "dernier", "léger")):
                        latent = cons
        w.info["latent"] = latent
        w.info["last_item"] = last_item
        return w

    def connected(self, words):
        for i in range(len(words) - 1):
            w, nx = words[i], words[i + 1]
            latent = w.info.get("latent")
            if not latent or w.info.get("figure") and nx.info.get("figure"):         # 2:1 has no liaison
                continue
            first_item = (nx.info.get("items") or [""])[0]
            if not first_item or H_ASPIRE.match(first_item):
                continue
            f0 = nx.phones[0]
            starts_v = f0.nucleus or (f0.ipa in ("j", "w", "ɥ") and first_item[:1] in VOWEL_LETTERS) or (f0.ipa == "ɥ" and first_item[0] == "h")
            if not starts_v or first_item[:1] in ("y",) and f0.ipa == "j" and first_item != "y":
                continue
            word = w.info.get("last_item", "")
            if word in OBLIGATORY:
                prior = C.P_LOW          # obligatory: in the canonical form, dropping is rare
            elif word in OPTIONAL:
                prior = C.P_COMMON       # optional: consonant may or may not be pronounced
            else:
                continue
            last = w.phones[-1]
            p = C.P(latent, False)
            p.add_alt("", prior)
            w.phones.append(p)
            # the liaison consonant joins the last syllable of its word (enchaînement is free)
            a, b, st = w.syls[-1]
            w.syls[-1] = (a, b + 1, st)
            if latent == "n" and "̃" in last.ipa:
                last.add_alt(last.ipa.replace("̃", ""), C.P_MED)   # bon ami: denasalised


def build() -> French:
    return French()
