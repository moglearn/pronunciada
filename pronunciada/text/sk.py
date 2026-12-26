"""Slovak text front-end: standard Slovak, read by rules alone.

d t n are soft before e i í and the diphthongs in native words and hard in borrowed ones, in jeden,
ten, teraz and in adjective endings. v closes a syllable as w. Voicing is settled from right to left;
a word also ends voiced before a vowel or m n l r j of the next word. Vowel length is as spelled
(the rhythmic law is in the spelling). Stress is on the first syllable and changes no sound.
"""
from __future__ import annotations

import re

from . import _eu_common as C
from ._cs_counted import FEMININE, Counting
from ._pl_counted import codes
from ._rules import RuleG2P, shouted
from .cs import DATE, FOREIGN, HARD_END, MUTE, NAMES, ROMAN, SOFT, SONANT, SURD, VOICE, agreeing, by_name, latin

VOWEL = frozenset("aáäeéiíyýoóôuú")

# d t n stay hard before i in borrowed words
HARD_I = re.compile(
    r"[gxwqf]|^(?:ne)?(?:anti|multi|dis|dikt|dim|din|dipl|dire|diri|diz|diví?z|diver|dia(?!bol|bl|ľ|m[ei])|die(?:ta|sel)|tita|titu|tib|tip|nika|nikol|nikar|nitr|optim|opti|parti|arkti|antarkti|"
    r"kontin|konti|konšti|inšti|identi|kredit|kondi|medic|medi[aá]|tradi|rutin|platin|admini|komuni|muni|mini(?!m?ú)|mani|moni|ani[mt]|uni|úni|spiri|poziti|negati|matem|patin|martin|"
    r"latin|kombin|domin|termin|semin|elimin|bakt|legit|kapit|sanit|arti|esteti|indi|konštant|santorin|sereng|ordin|koordin|kandid|exped|akadem|palestin|argentin|"
    r"škandin|sardin|vitam|tím(?!to)|erotik|edi[ct]|audi|kardin|etióp|destin|entit|inuit|haiti|tahiti|taxi)"
    r"|centi|ceremoni|koloni|kolóni|komod[ií]|homin|konštant|kontin|techn[ií]|klini[kc]|graffiti|etni[ck]|diagn|(?:médi|štúdi|rádi|pódi|stadi|štadi|téni|normandi|stimul|ventil|študij|organi|mister|satelit)|[óé]di[aeiu]|[óúá]ni[aeu]|rni[aeu]|[dt]í(?:ci|zi)|ní?ci[aeu]|[dtn]ív|[dtn]ii|ti(?:k(?!a[jť])|ck|v|z|sm|st)|di(?:k|ck|sm|st(?!v))|(?:[oaeiy]|ch|t)ni(?:k[aou]|ck)|ni(?:zá|zo|zu|zm|st)|"
    r"[tdn]it(?:a|y|u|ou|ami|ách)$")
HARD_LONG_I = re.compile(r"legitím|[dtn]íci[aeiuo]|[aeiou]n?k?tív|latín|[dt]íz[ln]|[^aeiou]tíl(?!ie)")                 # tradícia, aktívny, latínsky
SOFT_I = re.compile(r"tis[kíi]|^(?:ne)?(?:pre|za|v|pô)?(?:pro|vy|vz|za|do|ú|u|v)nik(?!á)|[aeuí]ni(?:e|a|u|am|ami|ach|í|ím)$|[dtn](?:iť|il[aoi]?|í|ím|ími|ích|iaci\w*)$|nikd|nikt|divad|div[oáýé]|stredis|č[tn]in|štin|(?:b|h|ch|st)ráni|hostí|chytiv|svietiv|starostl|chamtiv|citliv")
# ia ie iu are two syllables in borrowed words: história, Austrália, polícia; elsewhere one
LOAN_IA = re.compile(r"[áéíóúnkp]ci[aeu]|[oe]ci[aá]l|asoci|[áígóé]li[aeu]|[óéáú]ri[aeu]|[áíéóúnr]zi[aeu]|(?:mi|ku|fe|re|pa|n)si[aeu](?!c|t|h)|[gf]i[aeu]|"
                     r"[óéíá][bpm]i[aeu]|slávi|moldáv|[uao]mbi|[lcr]ient|variant|varia|stupíd|ium|triu|kiat|rialis")
# and before e
HARD_E = re.compile(
    r"^(?:ne)?(?:de(?:mon|mok|mog|leg|term|fin|cem|kan|kl|kor|kr|pr[ei]|po[nrz]|tail|tekt|sig|bat|bak|but|cen|cib|št|str|vi|zert|ze|fe|riv)|te(?:l[eo][fvgkpn]|rén|rč|mp|le$|ch[nt]|ór|or|r[moíaá]|rap|rit|nis|nor|nden|mpl|mpo|mat|st|xt|nt[oa]|"
    r"n$|da$|raz|j|n[tž])|ne(?:rv|ur(?!ob|č|á)|ut|ol|ap|pál|on|ga|bras))|^(?:od|po)?vtedy|^doteraz|matem|minist|termál|tele(?:sk|o)|skener|kalder|orchid|^(?:ni|ne|ani|na|z)?jeden|žiaden|tamten|"
    r"inter|^ester|iden[tc]|uden[tc]|mode[lr]|vide[oaá]|feder|liter|mater(?!in|sk)|septem|kateg|protes|poten|konzist|hypot|antén|gener|ener[gv]|miner|kompone|benef|tunel|panel|magnet|plane[td]|"
    r"kabinet|syst|tenden|ment|akadem|epidem|altern|konkuren|abstin|sekret|konte|(?<!š)test|hotel|hostel|kartel|pastel|cintor|teror|orchest|met(?:er|re)|amatér|kritér|bakt|arter|charakt|"
    r"elekt|archite|estet|syntet|atlet|sezón|atent|dizert|kader|indexx?|konfer|rezer|kompet|koncen|strateg|mysté|antické|kade[rt]|rakete|etiket|interne|leader|oxid|juden|tenis|steroid|[dtn]en(?:t|c|z)|dest|betes|satel|delta|encefal|alexander|stereo|meteo|"
    r"proteín|vitam|kole[gk]|panteó|ateis|asten|kontajn|partner|trén|menež|manaž|onedr|energe|zapate|podneste|australop|valett|montez|montev|nintend|aleiska|johan|disne|wade|templ|genet|inde(?:x|p)")
SOFT_E = re.compile(r"teľ|^(?:ne)?(?:tešt|teste)|teči|teč")
ADJ = re.compile(r"[dtn]e(?:j|ho|mu|jto|jže)$")            # peknej, krásneho: adjective endings, hard
NOT_ADJ = frozenset("nej neho nemu menej najmenej nádej zlodej onedlho dej".split())

WORDS = {
    "srdce": ["srce"], "acta": ["akta"], "unesco": ["unesko"], "tsunami": ["cunamy"], "pizza": ["pica"], "niue": ["nyue"], "haiti": ["haity"], "tahiti": ["tahity"],
    "so": ["zo", "so"], "online": ["onlajn"], "dnes": ["dnes"], "business": ["biznys"], "džudista": ["džudysta"], "djibouti": ["džibuty"],
    "victoria": ["viktória"], "victorie": ["viktórie"], "championship": ["čempjonšip"], "smoothie": ["smusí"], "diego": ["dyego"],
}
PARTS = ((re.compile(r"^dc(?=ér)"), "c"), (re.compile(r"(?<=[dt])s(?=ať|iat)"), "s"), (re.compile(r"päťdes"), "päďes"), (re.compile(r"šesťdes"), "šeďes"),
         (re.compile(r"deväťdes"), "deväďes"), (re.compile(r"šesťsto"), "šesto"))

NAME_OF = {"a": "á", "b": "bé", "c": "cé", "č": "čé", "d": "dé", "e": "é", "f": "ef", "g": "gé", "h": "há", "i": "í", "j": "jé", "k": "ká", "l": "el", "m": "em",
           "n": "en", "o": "ó", "p": "pé", "q": "kvé", "r": "er", "s": "es", "š": "eš", "t": "té", "u": "ú", "v": "vé", "w": "dvojité vé",
           "x": "iks", "y": "ypsilon", "z": "zet", "ž": "žet"}
SPELLED = {"fbi": "ef bí aj", "cia": "sí aj ej", "bbc": "bí bí sí", "cnn": "sí en en", "ip": "í pé", "hiv": "hif", "gps": "gé pé es", "dvd": "dé vé dé", "ok": "ou kej", "bmw": "bé em vé", "vw": "fau vé"}
ORD = {1: "prv", 2: "druh", 3: "tret", 4: "štvrt", 5: "piat", 6: "šiest", 7: "siedm", 8: "ôsm", 9: "deviat", 10: "desiat", 11: "jedenást", 12: "dvanást",
       13: "trinást", 14: "štrnást", 15: "pätnást", 16: "šestnást", 17: "sedemnást", 18: "osemnást", 19: "devätnást", 20: "dvadsiat", 30: "tridsiat",
       40: "štyridsiat", 50: "päťdesiat", 60: "šesťdesiat", 70: "sedemdesiat", 80: "osemdesiat", 90: "deväťdesiat", 100: "st"}

ENDINGS = ("ových", "ovými", "ovým", "ovej", "ovi", "ova", "ová", "ovo", "ove", "ov", "om", "och", "mi", "a", "u", "y", "e", "s", "m")

PROCLITIC = frozenset("v z s k od nad pod pred cez bez ob spod nado".split())
WITH_PRONOUN = frozenset("nimi ním ňou nami vami mnou tebou nej neho nich ním".split())     # s ním: the s stays voiceless
LETTER = {"y": "i", "ý": "í", "w": "v", "q": "k", "ä": "ä", "ľ": "ľ", "ĺ": "ĺ", "ŕ": "ŕ"}
SHOW = {"a": "a", "á": "aː", "ä": "ɛ", "e": "ɛ", "é": "ɛː", "i": "i", "í": "iː", "o": "o", "ó": "oː", "ô": "wo", "u": "u", "ú": "uː", "ou": "ow", "W": "w",
        "ia": "ja", "ie": "jɛ", "iu": "ju", "ť": "c", "ď": "ɟ", "ň": "ɲ", "ľ": "ʎ", "ĺ": "l", "ŕ": "r", "š": "ʃ", "ž": "ʒ", "c": "t͡s", "dz": "d͡z", "č": "t͡ʃ",
        "dž": "d͡ʒ", "ch": "x", "h": "ɦ", "N": "ŋ"}


# capitalised words with soft d t n of their own; other names keep them hard, but for the last vowel
NATIVE_NAME = re.compile(r"^(?:ne[mp]|sne|det[isv]|dedin|tich|nit|najv|národn|stred|pred|devín|hron|živ|bystr|žilin|trenč|turč)|ansk|ensk|iaci|(?:an|tel|iel|č)i(?:a|ch|mi)?$|ni[ae]$")


def spell(w: str, name: bool = False) -> list[str]:
    """Letters -> sounds, named by Slovak letters, before voicing."""
    hard_i = bool(HARD_I.search(w)) and not SOFT_I.search(w)
    hard_e = bool(HARD_E.search(w)) and not SOFT_E.search(w)
    if name and not NATIVE_NAME.search(w):
        hard_i = hard_e = True
    loan = bool(LOAN_IA.search(w)) or hard_i and not re.search(r"ie[bmkn]$|riaf|[čšž]i", w)
    out: list[str] = []
    i, n = 0, len(w)
    while i < n:
        ch, two = w[i], w[i:i + 2]
        nx = w[i + 1:i + 2]
        if two in ("ch", "dz", "dž") and not (two != "ch" and re.match(r"^(?:ne)?(?:od|pod|nad|pred)$", w[:i + 1])):
            out.append(two)
            i += 2
            continue
        if two in ("ia", "ie", "iu", "ii", "io", "ió", "iá", "ié", "ií", "iú") and i:
            if two in ("ia", "ie", "iu") and not loan:
                out.append(two)
            else:
                out += ["i", "j", LETTER.get(nx, nx)]
            i += 2
            continue
        if two == "ou" and not re.match(r"^(?:ne)?(?:po|do|samo)u[čkhsžvp]", w):
            out.append("ou")
            i += 2
            continue
        if ch in SOFT and nx in ("i", "í", "e"):
            final = i + 2 == n
            if nx == "e":
                soft = not (hard_e and not final) and not (ADJ.match(w[i:]) and w not in NOT_ADJ and i + 2 < n)
            else:
                soft = nx == "í" and not HARD_LONG_I.search(w) or nx != "í" and (final and w not in NAMES and not HARD_END.search(w) or not hard_i and not (final and HARD_END.search(w)))
            out.append(SOFT[ch] if soft else ch)
        elif ch == "x":
            out += ["g", "z"] if i == 1 and w[0] == "e" and nx and nx in VOWEL else ["k", "s"]
        elif ch in "vw" and i and (not nx or w[i - 1] in VOWEL and nx not in VOWEL and nx not in "rlĺŕ"):
            out.append("W")
        elif ch == "u" and i and w[i - 1] in "ae" and nx and not re.match(r"^(?:ne|na|za|po)u", w):
            out.append("W")
        else:
            out.append(LETTER.get(ch, ch))
        i += 1
    return out


def settle(ps: list[str], lead: str, clitic: bool = False, joined: bool = True) -> list[str]:
    ps = list(ps)
    n = len(ps)
    for i in range(n - 1, -1, -1):
        p = ps[i]
        if p not in SURD and p not in SONANT:
            continue
        nx = ps[i + 1] if i + 1 < n else None
        if nx is None:
            if lead and joined and lead not in SURD:
                p = VOICE.get(p, p)
            else:
                p = MUTE.get(p, p)
        elif nx in SURD:
            p = MUTE.get(p, p)
        elif nx in SONANT and nx != "v":
            p = VOICE.get(p, p)
        ps[i] = p
    return ps


def write(ps: list[str]) -> str:
    out = []
    for i, p in enumerate(ps):
        nx = ps[i + 1] if i + 1 < len(ps) else ""
        back = ps[i - 1] if i else ""
        if p == "n" and nx in ("k", "g"):
            p = "N"
        elif p == "n" and nx in ("ť", "ď"):
            p = "ň"
        q = SHOW.get(p, p)
        if p == nx and p not in VOWEL or p == "n" and nx == "ň" or p in ("t", "d", "ť", "ď") and nx in ("c", "dz", "č", "dž", "s", "ť", "ď") and p + nx not in ("tť",):
            q = "(" + q + ")"
            if nx == "s" != p:                                          # ľudský, dvadsať: t and s make c
                q = "t͡"
        elif p in ("t", "ť") and back == "s" and nx in ("n", "ň", "s", "l"):
            q = "(" + q + ")"                                           # miestny, šťastný
        elif p in ("ia", "ie", "iu") and back in ("ť", "ď", "ň", "ľ", "š", "ž", "č", "dž"):
            q = "(j)" + q[1:]
        out.append(q)
    return "".join(out)


NATIVE_CK = re.compile(r"(?:[ieoarn]|ar)ck(?:e|ej|eho|emu|y|ym|ych|a|u|o|om|ou)$")          # vidiecke, logickej: c and k, not k


def respell(word: str) -> list[str]:
    w = word.replace("’", "'").replace("ʼ", "'").replace("`", "'")
    if w in WORDS:
        return WORDS[w]
    named = by_name(w, ENDINGS)
    if named:
        return [named]
    for rx, by in PARTS:
        w = rx.sub(by, w)
    if NATIVE_CK.search(w):
        return [w]
    return [latin("".join(c if c in "äľĺŕô" else FOREIGN.get(c, c) for c in w).replace("'", "").replace("-", ""))]


# after a long syllable the adjective ending -é is written e
LONG_NE = re.compile(r"(?:[áéíóúýôĺŕ]|i[aeu])[^aáäeéiíoóôuúyý]*[dtn]e$")
HARD_OF = {b: a for a, b in SOFT.items()}


TAILS = re.compile(r"[-‐‑]?t?(ych|ej|ou|eho|emu|om|ym)\b")
MONTHS = frozenset("januára februára marca apríla mája júna júla augusta septembra októbra novembra decembra".split())


def lead_of(word: str) -> str:
    if not word:
        return ""
    return settle(spell(respell(word)[0])[:5] + ["a"], "")[0]


JOINED = {1: "jedno", 2: "dvoj", 3: "troj", 4: "štvor"}


class SlovakG2P(Counting, RuleG2P):
    lang = "sk"
    TWO_F = "dve"
    LEADS = frozenset(("od", "do", "z", "zo"))
    ALSO = {"a": "ɑ", "i": "ɪ ɨ", "o": "ɔ", "aː": "a ɑ", "ɛː": "ɛ ɛj", "iː": "i ij ɨ", "oː": "o ɔ", "uː": "u", "ɦ": "h ɣ",
            "c": "tʲ tsʲ", "ɟ": "dʲ dzʲ", "ɲ": "nʲ", "ʃ": "ʂ", "ʒ": "ʐ", "tʃ": "ʈʂ tʂ", "dʒ": "ɖʐ", "ʎ": "lʲ l", "j": "i", "w": "u v"}
    COUNT = ("0 nula;1 (jeden|jedna|jedno);2 (dva|dve|dvoch);3 (tri|troch);4 (štyri|štyroch);5 (päť|piatich);6 (šesť|šiestich);7 (sedem|siedmich);8 (osem|ôsmich);"
             "9 (deväť|deviatich);10 (desať|desiatich);11 jedenásť;12 dvanásť;13 trinásť;14 štrnásť;15 pätnásť;16 šestnásť;17 sedemnásť;18 osemnásť;19 devätnásť;"
             "20 dvadsať;30 tridsať;40 štyridsať;50 päťdesiat;60 šesťdesiat;70 sedemdesiat;80 osemdesiat;90 deväťdesiat;100 sto;200 dve sto;300 < sto;"
             "1000 tisíc;2000 dve tisíc;3000 < tisíc;1000000 (milión|jeden milión);2000000 < milióny;5000000 < miliónov;1000000000 (miliarda|jedna miliarda);"
             "2000000000 < miliardy;5000000000 < miliárd")
    POINT = "celá"
    SIGN = {"%": "percent", "°": "stupňov", "°C": "stupňov celzija", "°F": "stupňov fahrenheita", "$": "dolárov", "€": "eur", "£": "libier", "¥": "jenov", "&": "a", "+": "plus",
            "=": "rovná sa", "×": "krát"}
    UNIT = {"km": "kilometrov", "m": "metrov", "cm": "centimetrov", "mm": "milimetrov", "kg": "kilogramov", "g": "gramov", "l": "litrov", "ml": "mililitrov", "ha": "hektárov", "t": "ton",
            "s": "sekúnd", "h": "hodín", "hod": "hodín", "min": "minút", "km2": "kilometrov štvorcových", "m2": "metrov štvorcových", "Kč": "korún", "tis": "tisíc", "mil": "miliónov",
            "mld": "miliárd", "W": "wattov", "V": "voltov", "MB": "megabajtov", "GB": "gigabajtov"}
    SHORT = {"napr": "napríklad", "tzv": "takzvaný", "tj": "to jest", "t.j": "to jest", "atď": "a tak ďalej", "resp": "respektíve", "dr": "doktor", "mudr": "doktor", "ing": "inžinier", "mgr": "magister",
             "prof": "profesor", "sv": "svätý", "ul": "ulica", "tis": "tisíc", "mil": "miliónov", "mld": "miliárd", "str": "strana", "č": "číslo", "hod": "hodín", "min": "minút", "tel": "telefón",
             "cca": "cirka", "jr": "junior", "max": "maximálne", "pod": "podobne", "kč": "korún", "vs": "versus", "st": "storočia"}
    WORDS = frozenset(("mil", "tis", "hod", "min", "max", "tel", "str", "sv", "ul", "ing", "resp", "pod", "st"))

    def _tokens(self, text):
        toks, out, month = super()._tokens(text), [], -1
        shout = shouted(text)
        for k, (t, span, parts) in enumerate(toks):
            nxt = toks[k + 1] if k + 1 < len(toks) else None
            low = t.lower()
            tail = text[span[1]: span[1] + 12]
            date = DATE.match(text, span[0]) if t.isdigit() and not (k and toks[k - 1][0].isdigit() and text[span[0] - 2:span[0]].strip() == ".") else None
            if date and k + 1 < len(toks) and toks[k + 1][0] == date[2]:                    # 24. 8.
                parts, month = self.ordinal(int(t), "augusta", ""), k + 1
            elif k == month:
                parts = self.ordinal(int(t), "", "")
            elif parts and t.isdigit() and len(t) < 5 and nxt and re.match(r"\.\s*(?:[^\W\d_A-ZÁČĎÉÍĽŇÓŠŤÚÝŽ]|[-–]\s?\d+\.)", text[span[1]:]):
                parts = self.ordinal(int(t), agreeing(toks, k), self._led(toks, k, text)) or parts
            elif t.isdigit() and nxt and TAILS.match(tail):                             # 50-tych, 5-tou
                parts = self.ordinal(int(t), TAILS.match(tail)[1], "-") or parts
            elif k and TAILS.match(text[toks[k - 1][1][1]: span[1] + 1]) and toks[k - 1][0].isdigit():
                parts = []
            elif low == "st" and not (k and toks[k - 1][0].isdigit()):
                parts = ["sejnt"] if t == "St" else [low]
            elif t in ROMAN and k and toks[k - 1][0][:1].isupper():                 # Karol IV., Alžbety II.
                back = toks[k - 1][0]
                parts = self.ordinal(ROMAN[t], "svetovej" if back[-1] in "yei" else "a" if back[-1] == "a" else "", "")
            elif t == "h" and k and text[toks[k - 1][1][1]:span[0]] == "/":
                parts = ["za", "hodinu"]
            elif low == "pod" and not (k and toks[k - 1][0].lower() == "a" and text[span[1]:span[1] + 1] == "."):
                parts = [low]
            elif parts == [low] and t[0].isupper() and not t.isupper() and re.search(r"[^\s.!?:„“\"(–]\s*$", text[:span[0]]):
                parts = [t[0] + low[1:]]                                # a name inside the sentence
            elif parts and t.isupper() and low in SPELLED:
                parts = SPELLED[low].split()
            elif parts and t.isupper() and not shout and 1 < len(t) < 6 and t.isalpha() and low not in self.SHORT and (len(t) < 4 or not re.search("[AEIOUYÁÉÍ]", t)):
                parts = [p for c in low for p in NAME_OF.get(c, c).split()]
            if parts != []:
                out.append((t, span, parts))
        return codes(self._counting(out, text), text, NAME_OF, "bodka", "vé vé vé")

    def _joined(self, n):
        """4 -> štvor(mesačný), 100 -> sto(metrový), 24 -> dvadsaťštyri(hodinový)."""
        return JOINED.get(n) or "".join(self.number(str(n)) or ())

    def _oblique(self, n, case):
        """v 30 krajinách is "v tridsiatich", but 32 and 340 stay as they are."""
        return super()._oblique(n, case) if n <= 20 or n < 100 and n % 10 == 0 else None

    def _clock(self, t, before, full):
        """po 11:00 is "po jedenástej", but o 8:46 "o osem štyridsaťšesť"."""
        return self.ordinal(int(t), "hodine", "o") if full and before in ("o", "po", "od", "do", "pred", "okolo") and t != "0" else None

    def number(self, digits):
        """1,5 is jeden a pol."""
        m = re.fullmatch(r"(\d+)[.,]5", digits)
        return super().number(m[1]) + ["a", "pol"] if m and int(m[1]) else super().number(digits)

    def ordinal(self, n: int, after: str, before: str) -> list[str] | None:
        """18, "storočia" -> osemnásteho; the last two figures take the ending."""
        head, tail = (n // 100 * 100, n % 100) if n % 100 else (0, n)
        out = (self.number(str(head)) or []) if head else []
        for v in ([tail] if tail in ORD else [tail // 10 * 10, tail % 10]):
            if v not in ORD:
                return None
            long = v in (1, 2, 4, 100)
            if before == "-":                                                    # the ending is written: 50-tych
                e = after
            elif after in ("rokoch", "rokov", "roky"):
                e = ("é" if long else "e") if after == "roky" else "ých" if long else "ych"
            elif re.search(r"(?:[oý]v|sk|n|š|č)(?:ej|á|ou)$", after):               # 2. svetovej vojny
                e = re.search(r"(?:ej|á|ou)$", after)[0]
                e = e if long or e != "á" else "ia" if v == 3 else "a"
            elif after in MONTHS:                                                # na 9. augusta
                e = "ého" if long else "ieho" if v == 3 else "eho"
            elif FEMININE["sk"].match(after):                                    # 4. kategórie, o 11. hodine
                e = ("ou" if after.endswith("ou") else ("ú" if long else "iu" if v == 3 else "u") if after[-1] == "u" else
                     ("á" if long else "ia" if v == 3 else "a") if after[-1] == "a" else "ej")
            elif re.search(r"(?:ím|om)$", after) and before not in ("v", "vo", "o", "po", "na", "pri"):      # jeho 60. gólom
                e = "ým" if long else "ím" if v == 3 else "ym"
            elif after.endswith(("ie", "o")) and before not in ("v", "vo", "o", "po"):
                e = "é" if long else "ie" if v == 3 else "e"
            elif before in ("v", "vo", "na", "po", "o"):
                e = "om"
            elif after.endswith(("a", "u")):
                e = "ého" if long else "ieho" if v == 3 else "eho"
            else:
                e = "ý" if long else "í" if v == 3 else "y"
            out.append(ORD[v] + e)
        return out

    def _word(self, parts, shown, span, before, after, dropped):
        w = super()._word(parts, shown, span, before, after, dropped)
        for p in w.phones if w else ():
            for a in self.ALSO.get(p.ipa, "").split():
                p.add_alt(a, C.P_COMMON)
        if w and w.phones[-1].ipa == "ɟ" and shown[-1:] in "ťŤ":      # formovať: often voiceless before a voiced sound
            for a in ("c", "tʲ", "tsʲ"):
                w.phones[-1].add_alt(a, C.P_COMMON)
        return w

    def say(self, word, before="", after=""):
        name, word, after = word[:1].isupper(), word.lower(), after.lower()
        ways, lead = [], lead_of(after)
        clitic = word in PROCLITIC
        joined = not (word == "s" and after in WITH_PRONOUN or word in ("es", "ef", "eš"))
        for w in respell(word):
            ps = spell(w, name)
            ways.append(write(settle(ps, lead, clitic, joined)))
            if LONG_NE.search(w) and ps[-2] in HARD_OF:         # krásne: soft as an adverb, hard as an adjective
                ways.append(write(ps[:-2] + [HARD_OF[ps[-2]], ps[-1]]))
            if (ps[-1] in SURD or ps[-1] in SONANT) and lead and lead not in SURD:
                ways.append(write(settle(ps, "")))              # a short stop before the next word
        return list(dict.fromkeys(ways))


def build() -> SlovakG2P:
    return SlovakG2P()
