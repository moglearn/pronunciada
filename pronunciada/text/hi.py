"""Hindi: Standard Hindi as read aloud in India (Delhi and the north), from Devanagari spelling.

A consonant letter carries the vowel ə unless a vowel sign or the halant follows; whether that ə is said is the main
question of reading Hindi. It is dropped at the end of a word and, going from right to left, between single
consonants that have a vowel on both sides (लड़का ləɽkaː, समझना səmədʒʰnaː). PARTS marks the prefixes, stems and
endings where the general rule goes wrong.
"""
from __future__ import annotations

import re
import unicodedata

from ._hi_latin import hindi, spelled
from ._id_text import address, early, fractions, nth, scaled, times
from ._loan import plain
from ._rules import RuleG2P
from .ipa import VOWELS

CONS = {
    "क": "k", "ख": "kʰ", "ग": "g", "घ": "gʰ", "ङ": "ŋ", "च": "tʃ", "छ": "tʃʰ", "ज": "dʒ", "झ": "dʒʰ", "ञ": "ɲ",
    "ट": "ʈ", "ठ": "ʈʰ", "ड": "ɖ", "ढ": "ɖʰ", "ण": "ɳ", "त": "t̪", "थ": "t̪ʰ", "द": "d̪", "ध": "d̪ʰ", "न": "n",
    "प": "p", "फ": "pʰ", "ब": "b", "भ": "bʰ", "म": "m", "य": "j", "र": "r", "ल": "l", "ळ": "l", "व": "ʋ",
    "श": "ʃ", "ष": "ʃ", "स": "s", "ह": "ɦ",
}
DOTTED = {"क": "q", "ख": "x", "ग": "ɣ", "ज": "z", "झ": "ʒ", "ड": "ɽ", "ढ": "ɽʰ", "फ": "f", "य": "j"}
VOWEL = {
    "अ": "ə", "आ": "aː", "इ": "ɪ", "ई": "iː", "उ": "ʊ", "ऊ": "uː", "ए": "eː", "ऐ": "ɛː", "ओ": "oː", "औ": "ɔː",
    "ऑ": "ɔː", "ऍ": "ɛː", "ऎ": "eː", "ऒ": "oː", "ॲ": "ɛː",
}
SIGN = {
    "ा": "aː", "ि": "ɪ", "ी": "iː", "ु": "ʊ", "ू": "uː", "े": "eː", "ै": "ɛː", "ो": "oː", "ौ": "ɔː",
    "ॉ": "ɔː", "ॅ": "ɛː", "ॆ": "eː", "ॊ": "oː",
}
HALANT, DOT, NASAL, MOON, BREATH, RI, RI_SIGN = "्", "़", "ं", "ँ", "ः", "ऋ", "ृ"
PLACE = {"k": "ŋ", "g": "ŋ", "q": "ŋ", "x": "ŋ", "ɣ": "ŋ", "ʈ": "ɳ", "ɖ": "ɳ", "p": "m", "b": "m", "f": "m", "m": "m", "ʋ": "m"}
LONG = "ː"

# Where a word divides: "|" drops the ə before it, "+" keeps it. "^" is the start of the word, "$" its end.
_L = "(?<=[क-ह़])"
PARTS = [(re.compile(a), b) for a, b in (
    (_L + "रण(?=$|ों$|ीय)", "+रण"), (_L + "पति(?=$|यों$)", "+पति"), (_L + "कर$", "|कर"), (_L + "ज(?=निक$)", "|ज"), ("(?<=.)जनक$", "|जनक"),
    (_L + "(गमन|तरीन|घर|भर|हीन|वेयर|स्वरूप)$", r"|\1"), (_L + "(वास(?=ी$|ियों$)|नगर|वर्ष|समूह|सभा|बर्ग|बारी$)", r"|\1"),
    ("^अस(?=फल|मर्थ|हज|हाय|हम|मान|ुर)", "अ+स"), ("^अचल", "अ+चल"), ("^अजन", "अ+जन"), ("^अपर(?=िव|िह|ंप)", "अ+पर"), ("^अपह", "अप+ह"),
    ("^उप(?=[क-ह])(?!ज)", "उप|"), ("^प्रगति", "प्र+ग+ति"), ("^जबकि$", "जब|कि"), ("^परमा(?=ण)", "पर|मा"),
    ("^सह(?=य|म|क|भ|प)", "सह|"), ("^जन(?=स|ग|म)(?!म$)", "जन|"), ("^(लोक|जल|सब)(?=[क-ह]्|त|व|य)", r"\1|"), ("^राजम", "राज|म"),
    ("^जानवर", "जान|वर"), ("^एक(?=म|त|र)", "एक|"), ("^गैर(?=.)", "गैर|"), ("^विशेषत", "विशेष|त"), ("^सरकार", "सर|कार"), ("^मनप", "मन|प"),
    ("^बल(?=पूर|वृ)", "बल|"), ("^सम(?=कक|तल|रू)", "सम|"), ("^अमरी", "अम|री"), ("^बहुम", "बहु|म"), ("^महाव", "महा|व"), ("^दरअ", "दर|अ"),
    ("(?<=.)वहन", "+वहन"), ("^अर्थ(?=व्य)", "अर्थ|"), ("^अनुभव(?=ह)", "अनुभव|"), ("^क्रमश", "क्रम+श"), ("माननी", "मान+नी"), ("एक्स(?=प)", "एक्स|"), ("ंग(?=स्ट|टन)", "ंग|"),
)]
# abbreviations written with the names of Latin letters: एमआरआई, यूएसए
SPELLED = re.compile("(?:डब्ल्यू|एक्स|क्यू|जेड|वाई|एच|एफ|एल|एम|एन|एस|आई|आर|बी|सी|डी|जी|जे|के|ओ|पी|टी|यू|वी|ए|ई){3,}")
_NAME = re.compile("डब्ल्यू|एक्स|क्यू|जेड|वाई|एच|एफ|एल|एम|एन|एस|आई|आर|बी|सी|डी|जी|जे|के|ओ|पी|टी|यू|वी|ए|ई")

# Stems borrowed with z, x, ɣ, q or f, which print often leaves without the dot. Found anywhere in a word.
BORROWED = """
हज़ार बाज़ार ज़रूर ज़मीन आवाज़ चीज़ मज़बूत रोज़ अंग्रेज़ गुज़र गुज़ार ज़िंद ज़िन्द ज़िला ज़िले ज़िलों मंज़ूर मंज़िल ज़ोर तेज़ नाराज़ अंदाज़ अन्दाज़
दरवाज़ ज़्यादा नज़र नज़दीक मज़ा मज़े कमज़ोर ज़िम्मे ज़हर इज़्ज़त काग़ज़ मज़दूर ताज़ा ताज़ी जहाज़ ग़ज़ल परहेज़ कब्ज़ मरीज़ मेज़ नमाज़ ज़माने ज़माना
साइज़ म्यूज़ि टेलीविज़न न्यूज़ सीज़न डिज़ाइन रिज़र्व प्रेज़ ज़ोन वीज़ा ब्राज़ील रिलीज़ सीरीज़ डीज़ल गैज़ेट ज़ाहिर ज़ख़्म ज़रिए ज़रिये ज़बर ज़बान
आज़ाद ज़ीरो विज़िट मैगज़ीन मुआवज़ा औज़ार ज़ब्त ज़िद वज़न ओज़ोन एरिज़ोना वेनेज़ुएला क्विज़ क्रूज़ रूज़वेल्ट ज़ेब्रा इज़ाफ़ा राज़ी जज़ीरा
ख़बर ख़त्म ख़ुद ख़ास ख़ून ख़तर ख़राब ख़र्च ख़ुश आख़िर तारीख़ ख़रीद ख़याल ख़्याल ख़ाली बुख़ार शख़्स सख़्त ग़लत ग़रीब ग़ायब ख़िलाफ़ ख़ूबसूरत क़ानून क़रीब क़दम तरीक़ा
""".split()
NATIVE_PH = re.compile("फिर|फल|फूल|फैल|फंस|फँस|फेंक|फेफड़|फट|फाड़|फोड़|फीक|फुट$|फसल")      # words that have the native pʰ
_soft = {b.replace(DOT, ""): b for b in BORROWED}
_stems = "|".join(sorted(_soft, key=len, reverse=True))
_SOFT = re.compile(f"^(?:{_stems})|(?<=[क-हा-ौंँ])(?:{'|'.join(b for b in _stems.split('|') if len(b) > 3)})")

# frequent words said otherwise than written, the usual way first
WORDS = {
    "यह": ("jɛ(ɦ)", "jeː", "jəɦ"), "वह": ("ʋə(ɦ)", "ʋoː"), "ये": "jeː", "वे": ("ʋeː", "ʋoː"), "में": "mẽː", "मे": "mẽː", "हैं": ("ɦɛ̃ː", "ɦɛː"),
    "है": "ɦɛː", "कि": ("kɪ", "kiː"), "और": ("ɔːr", "oːr"), "कुछ": ("kʊtʃʰ", "kʊtʃ"), "न": ("nə", "naː"), "व": ("ʋə", "ʋaː"), "पर": "pər",
    "नहीं": ("nəɦĩː", "nəĩː", "nɛɦĩː"), "बहुत": ("bəɦʊt̪", "bɔɦ(ɔ)t̪"), "छह": ("tʃʰɛː", "tʃʰəɦ"), "छः": ("tʃʰɛː", "tʃʰəɦ"), "छ": "tʃʰɛː",
    "एवं": "eːʋəm", "स्वयं": "sʋəjəm", "ॐ": "oːm", "श्री": "ʃriː", "सिंह": ("sɪŋɦ", "sɪŋgʰ"), "दुःख": "d̪ʊkʰ",
}
# letters of the alphabet as they are named in Hindi, for abbreviations in Latin letters
LETTER = dict(zip("abcdefghijklmnopqrstuvwxyz", (
    "eː biː siː ɖiː iː ɛf dʒiː eːtʃ aːiː dʒeː keː ɛl ɛm ɛn oː piː kjuː aːr ɛs ʈiː juː ʋiː ɖəbljuː ɛks ʋaːiː zɛɖ").split()))

UNITS = ("एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस "
         "छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस "
         "चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ "
         "बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी "
         "इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे "
         "निन्यानवे").split()


# How else the speech model writes a sound, beside the symbol used here. "=": the same sound in a broader or longer
# notation. "~": a neighbour it writes even for native speakers (it was taught broad transcriptions), or that many of them
# say: taken as a poor match, not as a wrong sound.
NOTATION = {
    "ə": "=a", "iː": "=ij", "ɪ": "=i", "ʊ": "=u", "eː": "=e", "oː": "=o", "ɛː": "=ɛ =æ =æː", "ɔː": "=ɔ ~oː", "ɛ": "=a =e", "ɦ": "=h", "ʋ": "=v =w", "z": "~d͡ʒ",
    "t̪ʰ": "=tʰ =t̪͡h", "kʰ": "=k͡h", "ʈʰ": "=tʰ =ʈ͡h", "t͡ʃʰ": "=t͡ʃ͡h", "pʰ": "=p͡h",
    "bʰ": "=b͡h ~b", "d̪ʰ": "=d̪͡h ~d̪ ~d", "gʰ": "=g͡h ~g", "d͡ʒʰ": "=d͡ʒ͡h ~d͡ʒ", "ɖʰ": "=d͡h ~ɖ", "ɽʰ": "=ɽ͡h ~ɽ ~ʈ", "ɽ": "~ʈ", "r": "=ɾ", "ɳ": "~n", "o\u0303ː": "~uː",
}
SAME, POOR = 0.0, -1.5


def _notation(ipa: str) -> list[tuple[str, float]]:
    """Other ways to write one sound of the module, with their weight (log)."""
    ipa = ipa.replace("tʃ", "t͡ʃ").replace("dʒ", "d͡ʒ")
    out = [(x[1:], SAME if x[0] == "=" else POOR) for x in NOTATION.get(ipa, "").split()]
    if "\u0303" in ipa:                                         # nasal vowels: as vowel + n, or without the nasal
        plain = ipa.replace("\u0303", "")
        forms = {plain: 0, plain.replace(LONG, ""): 0, **{x[1:]: 0 for x in NOTATION.get(plain, "").split() if x[0] == "="}}
        out += [(f + "n", SAME) for f in forms] + [(f, POOR) for f in forms]
    elif ipa[-2:] == "ːʰ":                                      # a long aspirated one: अच्छा
        c = ipa[:-2]
        out += [(c + c + "ʰ", SAME), (c + c, SAME), (c + "ʰ", POOR)]
    elif ipa[-1] == LONG and ipa[0] not in VOWELS:              # long consonants: written twice, or once
        out += [(ipa[:-1] * 2, SAME), (ipa[:-1], POOR)]
    return [(a.replace("͡", ""), w) for a, w in out]


def _segments(word: str) -> list[list] | None:
    """The word as [sound, kind]: "c" consonant, "v" vowel, "a" carried ə, "n" anusvara, "m" nasal vowel mark, "|" or "+"."""
    out: list[list] = []
    for ch in word:
        if ch in CONS:
            out += [[CONS[ch], "c", ch], ["ə", "a"]]
        elif ch in VOWEL:
            out.append([VOWEL[ch], "v"])
        elif ch == RI:
            out += [["r", "c"], ["ɪ", "v"]]
        elif ch in SIGN or ch == RI_SIGN:
            if out and out[-1][1] == "a":
                out.pop()
            out += [["r", "c"], ["ɪ", "v"]] if ch == RI_SIGN else [[SIGN[ch], "v"]]
        elif ch == HALANT:
            if out and out[-1][1] == "a":
                out.pop()
        elif ch == DOT:
            if len(out) > 1 and len(out[-2]) > 2:
                out[-2][0] = DOTTED.get(out[-2][2], out[-2][0])
        elif ch == NASAL:
            out.append(["", "n"])
        elif ch == MOON:
            out.append(["", "m"])
        elif ch == BREATH:
            out.append(["ɦ", "c", ch])
        elif ch in "|+":
            out.append([ch, ch])
        elif ch in "\u200c\u200d'’ऽ॰":
            continue
        else:
            return None
    return out


def _drop(s: list[list]) -> list[list]:
    """The segments without the carried ə's that are not said; "o" marks one that may be."""
    out: list[list] = []
    parts, cur = [], []
    for x in s:                                                 # each part of a compound on its own
        if x[1] in "|+":
            parts.append((cur, x[1]))
            cur = []
        else:
            cur.append(x)
    parts.append((cur, "|"))
    for k, (p, end) in enumerate(parts):
        nuclei = sum(x[1] in "va" for x in p)
        last = k == len(parts) - 1
        if p and p[-1][1] == "a" and end == "|" and (nuclei > 1 or not last or k):
            c = [x for x in p[-3:-1]]
            if last and len(c) == 2 and c[0][1] == c[1][1] == "c" and c[0][0] != c[1][0] \
                    and (c[1][0] in "jʋ" or c[1][0] in "rlnmɳ" and c[0][0] not in "rlnmɳŋ"):
                p[-1][1] = "o"
            elif last and len(p) > 2 and c[-1][0] == "j" and c[0][0] == "iː":
                p[-1][1] = "o"
            else:
                p.pop()
        vowel = lambda i: 0 <= i < len(p) and p[i][1] in "va"
        cons = lambda i: 0 <= i < len(p) and p[i][1] == "c"

        def open_(i):                                           # is the ə at i between V C _ C V ?
            before = vowel(i - 2) or (i > 2 and vowel(i - 3) and (p[i - 2][1] == "m" or p[i - 2][1] == "n" and LONG in p[i - 3][0]))
            return p[i][1] == "a" and before and cons(i - 1) and cons(i + 1) and vowel(i + 2)
        i = len(p) - 1
        while i > 1:
            if open_(i):
                tail = "".join(x[0] for x in p[i + 1:])
                short = last and i + 3 == len(p) and p[i + 2][0] in "ɪʊ"        # सहमति, प्रगति: the ə before a short end stays
                both = open_(i - 2) and last and p[i + 2][0] in ("iː", "oː") and i + 3 >= len(p) - 1 and tail not in ("niː", "t̪iː")
                if both:                                        # जानवरों, जनवरी: the stem is read as it is without the ending
                    del p[i - 2]
                    i -= 1
                elif p[i - 1][0] == "j":                        # सहायता, नियमों: said or not
                    p[i][1] = "o"
                elif not short:
                    del p[i]
            i -= 1
        out += p
    return out


def _sounds(s: list[list]) -> str:
    out: list[str] = []
    n = len(s)
    for i, x in enumerate(s):
        kind, ipa = x[1], x[0]
        nxt = s[i + 1] if i + 1 < n else ["", ""]
        if kind == "n":                                         # the dot above: a nasal made where the next sound is made
            long = i > 0 and LONG in s[i - 1][0]
            if not nxt[0]:
                out.append("" if long else "m")
            elif long:
                out.append("" if nxt[0][0] in "sʃɦjrlʋzf" or nxt[1] != "c" else "(" + PLACE.get(nxt[0][0], "n") + ")")
            else:
                out.append("ŋ" if nxt[0] == "ɦ" else PLACE.get(nxt[0][0], "n"))
        elif kind == "m":
            continue
        elif kind in "vao":
            v = ipa
            if kind == "o":
                v = "(ə)"
            nasal = nxt[1] == "m" or (nxt[1] == "n" and LONG in v)
            if v == "ə" and nxt[0] == "ɦ" and nxt[-1] != BREATH:    # कहना, शहर, महल: ə before h is ɛ
                after = s[i + 2] if i + 2 < n else ["", ""]
                if after[1] in ("", "c", "a"):
                    v = "ɛ"
            elif v == "ə" and i > 1 and s[i - 1][0] == "ɦ" and s[i - 2][0] == "ə" and s[i - 2][1] == "a" and nxt[1] in ("c", "n"):
                v = "ɛ"
            if v in "ɪʊ" and i == n - 1:
                v = {"ɪ": "iː", "ʊ": "uː"}[v]
            out.append(v[0] + "̃" + v[1:] if nasal and v[0] != "(" else v)
            if nxt[1] == "v" and v[0] in "ɪi":                  # लिए, चाहिए: a glide between the vowels
                out.append("j" if nxt[0][0] in "eoa" else "(j)")
            elif nxt[1] == "v" and nxt[0][0] in "ei" and v[0] in "əae":
                out.append("(j)")
        else:
            if ipa == "dʒ" and nxt[0] == "ɲ":                   # ज्ञ
                out.append("g")
            elif ipa == "ɲ" and i and s[i - 1][0] == "dʒ":
                out.append("j")
            elif ipa == "ɲ":
                out.append("n")
            elif nxt[1] == "c" and nxt[0] == ipa:               # one long consonant
                out.append(ipa + "ː")
            elif nxt[1] == "c" and nxt[0] == ipa + "ʰ":
                out.append(ipa + "ːʰ")
            elif i and s[i - 1][1] == "c" and s[i - 1][0] == ipa.rstrip("ʰ"):
                continue
            else:
                out.append(ipa)
    return "".join(out)


class HindiG2P(RuleG2P):
    lang = "hi"
    decimal_comma = False
    COUNT = "0 शून्य;" + "".join(f"={k} {w};" for k, w in enumerate(UNITS, 1)) + \
        "1 एक;100 (एक सौ|सौ);200 < सौ;1000 (एक हज़ार|हज़ार);2000 < हज़ार;100000 < लाख;10000000 < करोड़;1000000000 < अरब"
    POINT = "पॉइंट"
    SIGN = {"%": "प्रतिशत", "°": "डिग्री", "°C": "डिग्री सेल्सियस", "°F": "डिग्री फ़ारेनहाइट", "$": "डॉलर", "€": "यूरो", "£": "पाउंड",
            "₹": "रुपये", "¥": "येन", "&": "और", "+": "प्लस", "=": "बराबर"}
    UNIT = {"km": "किलोमीटर", "किमी": "किलोमीटर", "m": "मीटर", "मी": "मीटर", "cm": "सेंटीमीटर", "सेमी": "सेंटीमीटर", "mm": "मिलीमीटर",
            "मिमी": "मिलीमीटर", "kg": "किलोग्राम", "किग्रा": "किलोग्राम", "g": "ग्राम", "ग्रा": "ग्राम", "l": "लीटर", "ली": "लीटर", "h": "घंटे",
            "km2": "वर्ग किलोमीटर", "m2": "वर्ग मीटर", "mph": "मील प्रति घंटा", "GHz": "गीगाहर्ट्ज़", "MHz": "मेगाहर्ट्ज़"}
    SCALE = frozenset("हज़ार हजार लाख मिलियन करोड़ बिलियन अरब ट्रिलियन खरब million billion trillion".split())
    SHORT = {"डॉ": "डॉक्टर", "डा": "डॉक्टर", "किमी": "किलोमीटर", "किग्रा": "किलोग्राम", "सेमी": "सेंटीमीटर", "मिमी": "मिलीमीटर",
             "रु": "रुपये", "रू": "रुपये", "प्रो": "प्रोफ़ेसर", "पं": "पंडित"}
    WORDS = frozenset(("रु", "रू", "पं"))

    def number(self, digits):
        if re.search("[^0-9०-९.,\\s]", digits):                 # ², ①
            return None
        s = re.sub(r"^(\d+),(\d\d?)$", r"\1.\2", digits).replace(",", "")         # 1,5 is one and a half
        if s == "100":                                          # a hundred alone is सौ, not एक सौ
            return ["सौ"]
        whole, dot, rest = s.partition(".")
        if dot and rest.isdigit():                              # digit by digit after the point
            return super().number(whole) + [self.POINT] + [w for d in rest for w in super(HindiG2P, self).number(d)]
        if len(s) == 4 and s.isdigit() and 1100 <= int(s) <= 1999 and (digits == s or not int(s) % 100):    # a year; 1,500
            return super().number(str(int(s) // 100)) + ["सौ"] + (super().number(str(int(s) % 100)) if int(s) % 100 else [])
        return super().number(s)

    def part(self, n: int, m: int) -> list[str]:
        """1/2 is आधा, 3/4 तीन चौथाई, 2/5 दो बटा पाँच."""
        if m == 2:
            return ["आधा"]
        return self.number(str(n)) + ({3: ["तिहाई"], 4: ["चौथाई"]}.get(m) or ["बटा", *self.number(str(m))])

    def _tokens(self, text):
        keep, k = [], 0                                         # 1,00,000 and कि.मी. without their inner marks
        for m in re.finditer(r"(?<=\d),(?=\d\d(,\d\d)*,\d{3}(?!\d))|(?<=\d),(?=\d{3}(?!\d))|(?<=कि)\.(?=मी|ग्रा)|(?<=से)\.(?=मी)|(?<=मि)\.(?=मी)", text):
            keep += range(k, m.start())
            k = m.end()
        keep += range(k, len(text))
        out = []
        for t, (a, b), parts in super()._tokens("".join(text[i] for i in keep)):
            a, b = keep[a], keep[b - 1] + 1
            t = text[a:b]
            if t == "C" and out and out[-1][0] == "°":          # "30 ° C"
                parts = ["सेल्सियस"]
            elif parts == [t.lower()] and "a" <= parts[0][0] <= "ɏ":        # a name in Latin letters, or GPS letter by letter
                bits = re.findall("[a-zà-ɏ\u0300-\u036f]+(?:['’]s(?![a-z]))?", t, re.I)
                parts = [q for w in bits for q in (["\0" + c for c in re.sub("['’]", "", plain(w.lower()))] if spelled(w) or len(w) == 1 else ["\1" + hindi(w)])]
            out.append((t, (a, b), [q for p in parts for q in ([p] if p[0] in "\0\1" else re.split("[-‐‑]", p)) if q] if parts else parts))
        for k in range(len(out) - 2, 0, -1):                    # 8:30 बजे is साढ़े आठ, half past eight
            (h, r, a), (t, s, _) = out[k - 1], out[k]
            if t == "30" and re.fullmatch(r"0?[1-9]|1[0-2]", h) and text[r[1]:s[0]] == ":" and out[k + 1][0] == "बजे":
                out[k - 1:k + 1] = [(text[r[0]:s[1]], (r[0], s[1]), {1: ["डेढ़"], 2: ["ढाई"]}.get(int(h), ["साढ़े", *a]))]
            elif h in ("1.5", "2.5") and re.match("घंट|घण्ट|साल|महीन|दिन", t):          # one and a half hours
                out[k - 1] = (h, r, ["डेढ़" if h == "1.5" else "ढाई"])
        out = fractions(early(out, text, ["बजकर"], ["मिनट"], "बजे"), text, self.part)
        out = address(nth(out, text, lambda w: "\1" + hindi(w)), text, ["डॉट"])
        return scaled(times(out, ["गुणा"]), self.SCALE, frozenset(self.SIGN[c] for c in "$€£¥₹"))

    def say(self, word, before="", after=""):
        ways = self.ways(word)
        return [w.replace("tʃ", "t͡ʃ").replace("dʒ", "d͡ʒ") for w in ([ways] if isinstance(ways, str) else ways)]

    def ways(self, word):
        if word[0] == "\0":
            return LETTER.get(word[1], "")
        if word[0] == "\1":
            return word[1:]
        if word in LETTER:
            return LETTER[word]
        word = unicodedata.normalize("NFKC", word).replace("ऩ", "न").replace("ऱ", "र").replace("ऴ", "ळ")
        if word in WORDS:
            return WORDS[word]
        if word[0] < "ऀ":
            return hindi(word)
        spelled = _SOFT.sub(lambda m: _soft[m.group()], word)
        if not NATIVE_PH.search(spelled):
            spelled = re.sub("फ(?!़)", "फ़", spelled)
        if SPELLED.fullmatch(spelled):
            spelled = "|".join(_NAME.findall(spelled))
        for rx, by in PARTS:
            spelled = rx.sub(by, spelled)
        s = _segments(spelled)
        if not s:
            return ""
        first = _sounds(_drop(s))
        return [first, *self.others(first, word)]

    def _word(self, *args):
        w = super()._word(*args)
        for p in w.phones if w else ():
            for a, weight in [x for q in (p.ipa, *(a for a, _ in p.alts)) if q for x in _notation(q)]:
                p.add_alt(a, weight)
        return w

    @staticmethod
    def others(ipa: str, word: str) -> list[str]:
        """The same word as other good speakers say it."""
        out = []
        plain = ipa.replace("z", "dʒ").replace("x", "kʰ").replace("ɣ", "g").replace("q", "k")
        if DOT not in word or plain != ipa:
            out.append(plain.replace("f", "pʰ"))
        if "pʰ" in ipa:
            out.append(ipa.replace("pʰ", "f"))
        easy = re.sub("əɦʊ", "oɦo", re.sub("əj$", "ɛː", ipa))   # पहुँच, समय
        out.append(re.sub(r"(?<=[ʊoːe])(\(j\))?iː$", "j", easy))   # हुई, कोई
        out[-1] = out[-1].replace("st̪ʰ", "st̪")                 # स्थान: hardly any breath after s
        return [x for x in dict.fromkeys(out) if x != ipa]


def build() -> HindiG2P:
    return HindiG2P()
