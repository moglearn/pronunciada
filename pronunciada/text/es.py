"""Latin American Spanish text front-end (seseo, yeísmo, no θ).

Pronunciation: orthographic rules (Spanish spelling is regular) + a small exception list.
Vocabulary check (for "oov:" warnings only): word list of ipa-dict es_MX (MIT).
Stress: orthographic rules (written accent, else penultimate for words ending in a vowel / n / s,
else final) - reliable for native words; monosyllabic function words get stress 0.
"""
from __future__ import annotations

import re

from . import _eu_common as C
from ._borrowed import adapted, as_spelled, soft_ends
from ._es_fr_it_pt import CodeG2P

_S_FIRST = re.compile("s(?:[bdfgklmnpqrtvz]|c(?![eiéí]))")
STRONG = set("aeoáéíóú")
VOW = set("aeiouáéíóúü")
ACC = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u"}
# capitals said as a word, not letter by letter
ACRONYMS = {"covid", "nasa", "fifa", "uefa", "opep", "onu", "otan", "unesco", "unicef", "ovni", "sida", "oea",
            "pin", "sim", "iva", "led", "latam", "vip", "rom"}
FUNC = {"el", "la", "lo", "los", "las", "un", "de", "del", "en", "y", "e", "o", "u", "a", "al", "que",
        "se", "su", "sus", "mi", "mis", "tu", "tus", "me", "te", "le", "les", "nos", "por", "con",
        "sin", "ni", "si", "pues", "tan"}
# words whose pronunciation departs from the spelling rules (phones space separated, digits=stress)
EXCEPT = {
    "méxico": "m e1 x i k o", "mexicano": "m e x i k a1 n o", "mexicana": "m e x i k a1 n a",
    "mexicanos": "m e x i k a1 n o s", "mexicanas": "m e x i k a1 n a s", "texas": "t e1 x a s",
    "oaxaca": "w a x a1 k a", "xalapa": "x a l a1 p a", "show": "tʃ o1 w", "web": "w e1 b",
    "wifi": "w a1 i f i", "jazz": "dʒ a1 s", "rock": "r o1 k", "hockey": "x o1 k i",
    "google": "g u1 g e l", "facebook": "f e1 i s b u k", "iphone": "a1 i f o n", "email": "i m e1 i l",
    "e-mail": "i m e1 i l", "online": "o n l a1 i n", "youtube": "j u t u1 b", "software": "s o1 f t w e ɾ",
    "wi-fi": "w a1 i f i", "new": "n j u1", "twitter": "t w i1 t e ɾ", "linkedin": "l i n k e1 d i n", "skype": "s k ai1 p",
    "bluetooth": "b l u t u1 t", "spotify": "s p o1 t i f ai", "uber": "u1 b e ɾ", "airbnb": "e ɾ b i e n b i1",
    "gmail": "j i m ei1 l", "zoom": "s u1 m", "ipad": "ai1 p a d", "website": "w e1 b s ai t", "smartphone": "s m a1 ɾ t f o n",
    "streaming": "s t ɾ i1 m i n", "selfie": "s e1 l f i", "laptop": "l a1 p t o p", "chatgpt": "tʃ a t x e p e t e1",
    "apple": "a1 p e l", "ok": "o k ei1", "x-ray": "e1 k i s rei", "k-pop": "k ei1 p o p", "t-shirt": "t i1 ʃ e ɾ t",
    "hertz": "e1 ɾ t s", "megahertz": "m e g a e1 ɾ t s", "gigahertz": "x i g a e1 ɾ t s",
}
# counted things, in the singular: 1 onza, 1/2 taza, 21 días
FEMININE = frozenset("""onza libra hora persona vez semana milla taza cucharada cucharadita pulgada tonelada página noche docena pinta copa
    yarda hectárea milésima botella mujer niña chica casa ciudad pregunta respuesta palabra vuelta manzana cebolla pizca porción ración
    tarde mañana parte clase calle escuela empresa muerte víctima temporada medalla isla""".split())
MASCULINE = frozenset("""litro kilo día año mes minuto segundo dólar euro vaso gramo metro kilómetro centímetro milímetro kilogramo
    mililitro miligramo galón punto gol siglo paso país hombre niño libro partido problema programa sistema mapa tema planeta idioma
    acre pie peso centavo pepino limón plátano diente huevo paquete""".split())
_NOT_COUNTED = frozenset("las ellas mas tras unas apenas mientras gracias los unos ellos menos pues nos".split())


def _letters_to_segments(w: str):
    """-> list of (kind, value): kind 'C' consonant phone, 'V' vowel letter."""
    out = []
    i, n = 0, len(w)
    nxt = lambda k: w[k] if k < n else ""  # noqa: E731
    while i < n:
        c = w[i]
        c2 = w[i:i + 2]
        if c in VOW:
            if c == "u" and i > 0 and w[i - 1] in "qg" and nxt(i + 1) in ("e", "i", "é", "í"):
                i += 1          # silent u in que/qui/gue/gui
                continue
            out.append(("V", "u" if c == "ü" else c))
            i += 1
            continue
        if c == "y":
            # vowel when final after a vowel / standalone / before a consonant
            if (i == n - 1) or (nxt(i + 1) and nxt(i + 1) not in VOW):
                out.append(("V", "i"))
            else:
                out.append(("C", "j"))
            i += 1
            continue
        if c2 == "ph" and n > 2:                                  # Sophia, Philips
            out.append(("C", "f")); i += 2; continue
        if c2 == "sh" and w[:i] not in ("de", "tra"):   # Shakira, Kobayashi; not deshojar, trashumante
            out.append(("C", "ʃ")); i += 2; continue
        if c2 == "sc" and nxt(i + 2) == "h" and w[:i] != "de":     # Schubert; not deschavetar
            out.append(("C", "s")); i += 3; continue
        if c2 == "ch" and nxt(i + 2) in ("r", "l"):     # Christian, Chloe
            out.append(("C", "k")); i += 2; continue
        if c2 == "ch":
            out.append(("C", "tʃ")); i += 2; continue
        if c2 == "ll":
            out.append(("C", "ʎ")); i += 2; continue
        if c2 == "rr":
            out.append(("C", "r")); i += 2; continue
        if c2 == "qu":
            out.append(("C", "k")); i += 1; continue  # u handled as silent above
        if c == "c":
            out.append(("C", "s" if nxt(i + 1) in ("e", "i", "é", "í") else "k")); i += 1; continue
        if c == "g":
            out.append(("C", "x" if nxt(i + 1) in ("e", "i", "é", "í") else "g")); i += 1; continue
        if c == "h":
            i += 1; continue
        if c == "x" and i == 0:                         # xilófono, Xavier
            out.append(("C", "s")); i += 1; continue
        if c == "x":
            out.append(("C", "k")); out.append(("C", "s")); i += 1; continue
        if c == "r":
            initial = i == 0 or (out and out[-1][0] == "C" and out[-1][1] in ("n", "l", "s"))
            out.append(("C", "r" if initial else "ɾ")); i += 1; continue
        m = {"b": "b", "v": "b", "d": "d", "f": "f", "j": "x", "k": "k", "l": "l", "m": "m", "n": "n",
             "ñ": "ɲ", "p": "p", "q": "k", "s": "s", "t": "t", "w": "w", "z": "s"}.get(c)
        if m:
            if out and out[-1] == ("C", m) and m not in ("n", "l"):   # doubled letters in loans
                i += 1
                continue
            out.append(("C", m))
        i += 1
    return out


def rules(w: str) -> list[str]:
    seg = _letters_to_segments(w)
    # group vowels into nuclei
    groups: list[list[int]] = []      # indices into seg of vowels in each nucleus group
    prev_v = False
    for k, (kind, v) in enumerate(seg):
        if kind != "V":
            prev_v = False
            continue
        if prev_v:
            g = groups[-1]
            last = seg[g[-1]][1]
            if (last in STRONG and v in STRONG) or len(g) >= 3:
                groups.append([k])
            else:
                g.append(k)
        else:
            groups.append([k])
        prev_v = True
    if not groups:
        return [v for _, v in seg]
    # nucleus of each group
    nuc_of = {}
    for gi, g in enumerate(groups):
        strong = [k for k in g if seg[k][1] in STRONG]
        nuc_of[gi] = strong[0] if strong else g[-1]
    # stress
    acc = [gi for gi, g in enumerate(groups) if any(seg[k][1] in ACC for k in g)]
    if acc:
        sg = acc[-1]
    elif len(groups) == 1:
        sg = 0
    elif w[-1] == "y" and seg[-2][0] == "C":         # Kathy, Rony: not a Spanish ending, read like -i
        sg = len(groups) - 2
    else:
        last = w[-1]
        sg = len(groups) - 2 if (last in VOW or last in "ns") else len(groups) - 1
    out: list[str] = []
    gidx = {k: gi for gi, g in enumerate(groups) for k in g}
    k = 0
    while k < len(seg):
        kind, v = seg[k]
        if kind == "C":
            out.append(v)
            k += 1
            continue
        gi = gidx[k]
        g = groups[gi]
        pend = ""
        nk = nuc_of[gi]
        st = "1" if gi == sg else ""
        for kk in g:
            vv = ACC.get(seg[kk][1], seg[kk][1])
            if kk < nk:
                if vv == "i" and out and not C.is_nucleus_ipa(out[-1].rstrip("1")) and kk == g[0] \
                        and k > 0:
                    pend = "i"      # rising diphthong after a consonant: one phone "ie", "ia" ...
                    continue
                out.append("j" if vv == "i" else "w")
            elif kk == nk:
                out.append(pend + vv + st)
                pend = ""
            else:  # falling diphthong: glide glued to the nucleus phone
                out[-1] = out[-1].rstrip("1") + vv + st if st else out[-1] + vv
        k = g[-1] + 1
    return out


VOICED_STOP_WEAK = {"b": "β", "d": "ð", "g": "ɣ"}


class Spanish(CodeG2P):
    lang = "es"
    native = "áéíóúüñ"
    foreign = {"š": "s", "ş": "s", "ș": "s", "č": "ch", "ć": "ch", "ç": "s", "ž": "y", "ř": "r"}
    loan = {"æ": "a", "ʌ": "a", "ɪ": "i", "ʊ": "u", "ɑ": "o", "ɔ": "o", "ɛ": "e", "ə": "e", "eɪ": "ei", "oʊ": "o", "ow": "ou",
            "aɪ": "ai", "aʊ": "au", "ɔɪ": "oi", "ə˞": "e ɾ", "ɜ˞": "e ɾ", "θ": "t", "ð": "d", "ŋ": "n", "ɹ": "ɾ", "l̴": "l",
            "h": "x", "v": "b", "z": "s", "ʒ": "ʃ", "dʒ": "j", "le": "e"}
    # letters and endings Spanish does not have
    loan_spelling = re.compile(r"^[a-z]+$(?<=[bcfgkmptvwh])|^(?=[a-z]+$).*(?:w|sh|th|ph|ck|gh|([bdfgjkmpstvz])\1|nn|oo|ee|[^aeiou]y$|ey$"
                               r"|[^aeiou]s$|ea[a-z]$|ll$)")
    lex_name = ""          # pronunciation by rules; word list only for OOV detection
    use_lts = False
    thousand_space = True
    ordinals = "º|ª|°|o|a|er|ra|do|da|to|ta|vo|va|no|na|mo|ma"
    num_lang = "es"
    letters = {"a": "a", "b": "be", "c": "ce", "d": "de", "e": "e", "f": "efe", "g": "ge", "h": "hache",
               "i": "i", "j": "jota", "k": "ka", "l": "ele", "m": "eme", "n": "ene", "ñ": "eñe", "o": "o",
               "p": "pe", "q": "cu", "r": "erre", "s": "ese", "t": "te", "u": "u", "v": "uve",
               "w": "doble uve", "x": "equis", "y": "ye", "z": "zeta"}
    symbols = {"%": "por ciento", "&": "y", "$": "dólares", "€": "euros", "£": "libras", "+": "más", "=": "igual",
               "@": "arroba", "°": "grados"}
    abbrev = {"sr": "señor", "sra": "señora", "srta": "señorita", "dr": "doctor", "dra": "doctora",
              "ee.uu": "estados unidos", "ee.uu.": "estados unidos", "eeuu": "estados unidos", "etc": "etcétera", "km": "kilómetros",
              "kg": "kilogramos", "cm": "centímetros", "pág": "página", "núm": "número", "aprox": "aproximadamente",
              "ud": "usted", "uds": "ustedes", "av": "avenida", "sta": "santa",
              "a.c": "antes de cristo", "d.c": "después de cristo"}
    after_num = {"h": "horas"}
    units = {"km": "kilómetros", "kg": "kilogramos", "cm": "centímetros", "mm": "milímetros", "m": "metros",
             "g": "gramos", "l": "litros",
             "km²": "kilómetros cuadrados", "m²": "metros cuadrados", "mph": "millas por hora"}
    one = {"1": "un", "kilómetros": "kilómetro", "kilogramos": "kilogramo", "centímetros": "centímetro",
           "milímetros": "milímetro", "metros": "metro", "gramos": "gramo", "litros": "litro", "cuadrados": "cuadrado", "dólares": "dólar", "euros": "euro"}
    cents = "con {}"
    scales = frozenset({"mil", "millón", "millones", "billón", "billones"})
    amount_of = "de"
    degrees = {"c": "celsius", "f": "fahrenheit"}
    after_km = {"h": "por hora"}
    times = "por"
    _century = (
        "primero", "segundo", "tercero", "cuarto", "quinto", "sexto", "séptimo", "octavo", "noveno",
        "décimo", "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho",
        "diecinueve", "veinte", "veintiuno", "veintidós", "veintitrés",
    )
    roman = {"siglo": _century}
    regnal = _century
    own = EXCEPT
    plural_letter = "s"
    minus, point, number, page, versus, per_second = "menos", "punto", "número", "página", "versus", "por segundo"
    fractions = {2: ("un medio", "medios"), 3: ("un tercio", "tercios"), 4: ("un cuarto", "cuartos"), 5: ("un quinto", "quintos"),
                 6: ("un sexto", "sextos"), 7: ("un séptimo", "séptimos"), 8: ("un octavo", "octavos"), 9: ("un noveno", "novenos"),
                 10: ("un décimo", "décimos")}
    half, and_half, of, link = ("medio", "media"), ("y medio", "y media"), "de", "y"
    of_forms = ("del",)
    day_words = frozenset(("el", "del", "al", "día"))
    masculine, feminine = MASCULINE, FEMININE
    more_units = {"min": "minutos", "s": "segundos", "seg": "segundos", "ml": "mililitros", "mL": "mililitros", "mg": "miligramos",
                  "W": "vatios", "kW": "kilovatios", "V": "voltios", "Hz": "hertz", "MHz": "megahertz", "GHz": "gigahertz",
                  "cm²": "centímetros cuadrados", "mm²": "milímetros cuadrados", "m³": "metros cúbicos", "cm³": "centímetros cúbicos",
                  "km³": "kilómetros cúbicos"}
    singular = {"minutos": "minuto", "segundos": "segundo", "mililitros": "mililitro", "miligramos": "miligramo", "vatios": "vatio",
                "kilovatios": "kilovatio", "voltios": "voltio", "cúbicos": "cúbico", "grados": "grado", "libras": "libra",
                "millas": "milla", "horas": "hora"}
    square, cube = "cuadrados", "cúbicos"
    compass = {"N": "norte", "S": "sur", "E": "este", "O": "oeste", "W": "oeste"}
    century, century_links = ("siglo", "siglos"), frozenset(("y", "e", "o", "u", "al", "a", "el", "del"))
    before_next = {("p", "ej"): ("por", "ejemplo")}
    dotted = ("er", "ra", "ro", "do", "da")
    hour_words = frozenset(("la", "las"))
    onsets = frozenset(
        [tuple(x.split()) for x in ("p ɾ", "p l", "b ɾ", "b l", "t ɾ", "d ɾ", "k ɾ", "k l", "g ɾ", "g l",
                                     "f ɾ", "f l", "t l", "p r", "b r", "t r", "d r", "k r", "g r", "f r")]
        + [(c, "w") for c in "pbtdkgfsxmnlrɾʎɲjʝ"] + [("tʃ", "w")]
        + [(a, b, "w") for a, b in (("p", "r"), ("b", "r"), ("t", "r"), ("d", "r"), ("k", "r"), ("g", "r"),
                                    ("f", "r"), ("k", "l"), ("g", "l"), ("f", "l"), ("p", "l"), ("b", "l"))])

    def __init__(self):
        super().__init__()
        # sorted word list (pronunciada/text/_eu_build.py build_es), kept as one bytes object
        self.words_known = C.SortedWords(C.read_gz("es_words.txt.gz"))

    def lookup(self, w):
        if w in EXCEPT:
            return [EXCEPT[w].split()]
        if w in self.names:
            return C.split_prons(self.names[w])
        if w in ACRONYMS:
            return [rules(w)]
        if w in self.words_known or len(w) == 1:
            return [rules(w)]
        return None

    def borrowed(self, w):
        said = adapted(w, self.loan) if self.loan_spelling.search(w) else None
        if said and said[0] == "ɾ":                     # Robert: a trill, as in every word that starts with r
            said[0] = "r"
        return said

    def oov(self, w):
        return rules(w)

    def in_context(self, toks, text):
        out = super().in_context(toks, text)
        for i in range(len(toks) - 1):
            if toks[i].text.rstrip(".") == "EE" and toks[i + 1].text.rstrip(".") == "UU":           # EE. UU.
                out[i], out[i + 1] = ("say", "estados"), ("say", "unidos")
        return out

    def rewrite(self, phones, word):
        """ZIPA convention on FLEURS es_419: the tap is written r (86 %) and the trill ɾ (71 %)."""
        if _S_FIRST.match(word) and phones[0] == "s" and len(phones) > 2 and not C.is_nucleus_ipa(C.parse_phone(phones[1])[0]):       # Scott, Stanley: said with an e before it
            phones = ["e", *phones]
        return [{"ɾ": "r", "r": "ɾ"}.get(p, p) for p in phones]

    def fix_stress(self, phones, word=""):
        return phones

    def agree(self, words, noun, unit, thousands=False):
        if "coma" in words or "punto" in words or not words:
            return words
        one = noun in FEMININE or noun in MASCULINE
        single = noun[:-2] if noun[:-2] in FEMININE or noun[:-2] in MASCULINE else noun[:-1] if noun.endswith("s") else noun
        fem = noun not in _NOT_COUNTED and single not in MASCULINE and (single in FEMININE or noun == "veces" or len(noun) > 3 and noun.endswith(
            ("as", "ciones", "siones", "dades")))
        masc = noun not in _NOT_COUNTED and not fem and (single in MASCULINE or unit or len(noun) > 3 and noun.endswith(("os", "ores")))
        if words == ["uno"] and not (one or unit):
            return words
        out = list(words)
        if fem:
            out = [re.sub("(cient|quinient)os$", r"\1as", x) for x in out]
        if thousands:
            out[-1] = {"veintiuno": "veintiún", "uno": "un"}.get(out[-1], out[-1])
        elif fem:
            out[-1] = re.sub("uno$", "una", out[-1])
        elif masc:
            out[-1] = {"veintiuno": "veintiún", "uno": "un"}.get(out[-1], out[-1])
        return out

    def hour(self, words):
        return words[:-1] + [re.sub("uno$", "una", words[-1])]

    def build_word(self, tok, items, warnings):
        w = super().build_word(tok, items, warnings)
        soft_ends(w)
        if len(items) == 1:
            as_spelled(self, w, items[0], self.rewrite(rules(items[0]), items[0]))
        if len(items) == 1 and _S_FIRST.match(items[0]) and w.phones and w.phones[0].ipa == "e":
            w.phones[0].add_alt("", C.P_COMMON)
        if "uve" in items and self.normalise_word(tok.text) != "uve":        # v is "uve" or "ve", w "doble uve" or "doble ve"
            at = 0
            for it in items:
                if it == "uve":
                    w.phones[at].add_alt("", C.P_COMMON)
                at += len(self._cache(it)[0][0])
        if len(items) == 1 and items[0][:2] in ("ps", "pt", "gn", "mn") and len(w.phones) > 2:
            w.phones[0].add_alt("", C.P_COMMON)                                                     # psicología, sicología
        if len(items) == 1 and len(w.syls) == 1 and items[0] in FUNC:
            w.syls = [(a, b, 0) for a, b, _ in w.syls]
        return w

    def connected(self, words):
        flat = [(wi, k, p) for wi, w in enumerate(words) for k, p in enumerate(w.phones)]
        from ..r20 import enabled

        if enabled("es_glide", "es"):
            # round 20 (on by default, pronunciada.r20.DEFAULTS; PRONUNCIADA_R20_ES_GLIDE=0 switches it off): the
            # recogniser writes the glides of rising diphthongs as vowels (muy, cuando: w ~ u); a post-consonantal
            # j likewise (j ~ i)
            for j, (wi, k, p) in enumerate(flat):
                prev = flat[j - 1][2] if j > 0 else None
                if p.ipa == "w":
                    p.add_alt("u", C.P_COMMON)
                elif p.ipa == "j" and prev is not None and not prev.nucleus:
                    p.add_alt("i", C.P_COMMON)
        for j, (wi, k, p) in enumerate(flat):
            prev = flat[j - 1][2] if j > 0 else None
            nxt = flat[j + 1][2] if j + 1 < len(flat) else None
            # b d g -> β ð ɣ after a vowel or a continuant (not after a nasal; d also not after l)
            if p.ipa in VOICED_STOP_WEAK and prev is not None and not (
                    prev.ipa in ("m", "n", "ɲ", "ŋ") or (p.ipa == "d" and prev.ipa == "l")):
                p.add_alt(VOICED_STOP_WEAK[p.ipa], C.P_COMMON)
            # word-final d (verdad, ciudad) may be weak or dropped
            if p.ipa == "d" and k == len(words[wi].phones) - 1:
                p.add_alt("", C.P_MED)
            # syllable-final s: aspiration / loss (Caribbean-type accents), low prior
            if p.ipa == "s" and (nxt is None or not nxt.nucleus):
                p.add_alt("h", C.P_RARE)
                p.add_alt("", C.P_RARE)
            if p.ipa == "x":
                p.add_alt("h", C.P_LOW)
            if p.ipa in ("j", "ʎ") and nxt is not None and nxt.nucleus and (
                    prev is None or prev.nucleus or k == 0):
                # yeísmo: ll and y are the same sound; ZIPA writes ll mostly as ʎ, y as j
                for a in ("j", "ʎ", "ʝ", "ʒ", "ʃ", "dʒ"):
                    p.add_alt(a, C.P_COMMON if a in ("j", "ʎ") else C.P_LOW)
            if p.ipa[0] == "e" and p.nucleus:                    # ZIPA: e ~ ɛ (55/40 everywhere)
                p.add_alt("ɛ" + p.ipa[1:], C.P_COMMON)
            if len(p.ipa) == 2 and p.ipa[0] == "i" and p.nucleus:  # rising diphthong ie ~ je
                p.add_alt("j" + p.ipa[1], C.P_COMMON)
                if p.ipa[1] == "e":
                    p.add_alt("jɛ", C.P_COMMON); p.add_alt("iɛ", C.P_COMMON)
        # synalepha / vowel merging across words
        for wi in range(len(words) - 1):
            a, b = words[wi].phones[-1], words[wi + 1].phones[0]
            if a.nucleus and b.nucleus:
                a.add_alt("", C.P_COMMON if a.ipa[0] == b.ipa[0] else C.P_MED)
                if a.ipa in ("e", "o") or a.ipa in ("i", "u"):
                    a.add_alt({"e": "j", "i": "j", "o": "w", "u": "w"}[a.ipa], C.P_LOW)


def build() -> Spanish:
    return Spanish()
