"""Standard Bulgarian (the eastern norm heard in broadcasting), read by rule.

As in uk.py, a word is first written in plain phonetic symbols with a space between; SOUND then gives
the symbols the speech model uses. Stress is not written and there is no dictionary of it, so the
reduced vowels of unstressed syllables (а and ъ as ɐ, о towards u) are given as further ways of every
vowel in a word of more than one syllable, and not in a word of one.
"""
from __future__ import annotations

import re

from .uk import SlavicG2P, foreign, sounds

CONSONANTS = {"б": "b", "в": "v", "г": "g", "д": "d", "ж": "ʒ", "з": "z", "й": "j", "к": "k", "л": "l", "м": "m", "н": "n",
              "п": "p", "р": "r", "с": "s", "т": "t", "ф": "f", "х": "x", "ц": "ts", "ч": "tʃ", "ш": "ʃ", "щ": "ʃ t"}
VOWELS = {"а": "a", "е": "ɛ", "и": "i", "о": "ɔ", "у": "u", "ъ": "ɤ", "ю": "u", "я": "a", "ѝ": "i", "ы": "i", "э": "ɛ", "ё": "ɔ"}
VOICELESS = {"b": "p", "d": "t", "g": "k", "v": "f", "z": "s", "ʒ": "ʃ", "dz": "ts", "dʒ": "tʃ"}
VOICED = {"f": "v", "p": "b", "t": "d", "k": "g", "s": "z", "ʃ": "ʒ", "ts": "dz", "tʃ": "dʒ"}
OBSTRUENTS = set(VOICELESS) | set(VOICED) | {"x"}
STRONG = {"a": "A", "ɤ": "Ɤ", "ɔ": "Ɔ", "ɛ": "Ɛ", "i": "I", "u": "U"}

# plain symbol -> the speech model's symbols, the usual one first (see uk.SOUND). A capital is the vowel
# of a word of one syllable, where nothing is reduced; "@" is the а of an ending said with ъ when stressed.
SOUND = {
    "a": "a ɑ ɐ ə", "ä": "a ɛ ɑ ɪ", "ɤ": "ɤ a o ɨ", "ɔ": "o u ɔ", "ɛ": "ɛ ɨ e", "i": "i ɨ ɪ", "ij": "i j ʲ", "u": "u ʊ o", "@": "a ɤ ɑ ɨ",
    "A": "a ɑ", "Ɤ": "ɤ a o ɨ", "Ɔ": "o ɔ", "Ɛ": "ɛ e ɨ", "I": "i ɪ", "U": "u ʊ",
    "ʃ": "ʃ ʂ", "ʒ": "ʒ ʐ", "tʃ": "tʃ ʈʂ tʂ", "dʒ": "dʒ ɖʐ dʐ", "x": "x h", "ɫ": "l w ɭ v", "l": "l ɭ lʲ", "lʲ": "lʲ ɭʲ ɭʲj l",
    "t i": "t ts tʲ", "d i": "d dz dʲ", "tʲ": "tʲ tsʲ ts tj", "dʲ": "dʲ dzʲ dz dj", "tsʲ": "ts tsʲ", "nʲ": "nʲ nj ɲ n", "rʲ": "rʲ r rj",
    **{c + "ʲ": f"{c}ʲ {c}j {c}" for c in "bpmvfkgxsz"},
}
SOUND = {k: v.split() for k, v in SOUND.items()}

RULES = [(re.compile(a), b) for a, b in (
    (r"\bs t (?=n |l |k |s )", "s "), (r"\bz d (?=n )", "z "),             # известно, щастлив, туристка; празник
    (r"\b[sz] ʃ ", "ʃ ʃ "), (r"\b[sz] ʒ ", "ʒ ʒ "), (r"\b[sz] tʃ ", "ʃ tʃ "), (r"\b[dt] (tsʲ?|tʃ) ", r"\1 \1 "),
    (r"([ai@]) t ʲ", r"\1 tʲ"),
)]
PREFIX = re.compile(r"^(?:не|най|по)?(?:по|на|пре|о)[дт](?=[зж])")         # подземен: д and з are two sounds
PREPOSITIONS = {"в", "във", "с", "със", "от", "без", "из", "през", "под", "над", "пред", "зад", "след", "сред", "според"}
UNSTRESSED = {"на", "за", "да", "не", "се", "си", "са", "от", "до", "по", "ще", "ли", "че", "го", "му", "ги", "му", "но", "със",
              "във", "бе", "е", "и", "а", "те", "ме", "ни", "ви", "им", "под", "над", "при", "без"}
FOREIGN = {"h": "x", "w": "u", "θ": "t", "ð": "d"}


def plain(word: str) -> str:
    """One word as plain symbols with a space after each: "сняг" -> "s nʲ a g "."""
    out, m = [], PREFIX.match(word)
    for i, c in enumerate(word):
        prev, nxt = word[i - 1:i], word[i + 1:i + 2]
        if c in VOWELS:
            if c in "юяё" or (c == "о" and prev == "ь"):
                if prev in CONSONANTS and prev not in "йжчшщ" or prev == "ь":
                    out[-1:] = [out[-1] + "ʲ"] if out else []
                elif prev != "й":
                    out.append("j")
            out.append(VOWELS[c])
        elif c in "зж" and prev == "д" and not (m and m.end() == i):
            out[-1] = "dz" if c == "з" else "dʒ"
        elif c in CONSONANTS:
            out += CONSONANTS[c].split()
    return " ".join(out) + " " if out else ""


def voiced(s: str, word: str, after: str) -> str:
    """Voicing: an obstruent follows the next one, and loses its voice at the end of a word. Before a word
    that starts with a voiced obstruent the end is said either way (предлагат безплатни), a preposition
    with voice."""
    p = s.split()
    start = "dʒ" if after[:2] in ("дж", "дз") else CONSONANTS.get(after[:1], "")
    near, both = start in VOICELESS and start != "v", ""
    state = word in PREPOSITIONS and near
    for k in range(len(p) - 1, -1, -1):
        x = p[k].rstrip("ʲ")
        soft = p[k][len(x):]
        if x not in OBSTRUENTS:
            state = None
            continue
        if state is not None:
            x = VOICED.get(x, x) if state else VOICELESS.get(x, x)
            p[k] = x + soft
            if k == len(p) - 1 and (near or word in PREPOSITIONS):
                other = VOICED.get(x) if not state else VOICELESS.get(x)
                both = f"{x}/{other}" if other else ""
        state = None if x == "v" else x in VOICELESS
    return " ".join(p[:-1] + [both or p[-1]]) + " " if p else ""


class BulgarianG2P(SlavicG2P):
    lang = "bg"
    COUNT = ("0 нула;1 (едно|един|една);2 (две|два);3 три;4 четири;5 пет;6 шест;7 седем;8 осем;9 девет;10 десет;"
             "11 единадесет;12 дванадесет;13 тринадесет;14 четиринадесет;15 петнадесет;16 шестнадесет;17 седемнадесет;"
             "18 осемнадесет;19 деветнадесет;20 двадесет;30 тридесет;40 четиридесет;50 петдесет;60 шестдесет;70 седемдесет;"
             "80 осемдесет;90 деветдесет;100 сто;200 двеста;300 триста;400 < стотин;1000 хиляда;2000 < хиляди;"
             "1000000 един милион;2000000 < милиона;1000000000 един милиард;2000000000 < милиарда")
    POINT = "цяло и"
    AGREE = ((r"(четири|пет|шест|седем|осем|девет) стотин", r"\1стотин"), (r"\bедно хиляди", "една хиляди"),
             (r"\bедно мили", "един мили"), (r"\bдве мили", "два мили"))
    SIGN = {"%": "процента", "°": "градуса", "°C": "градуса целзий", "°F": "градуса фаренхайт", "$": "долара", "€": "евро",
            "£": "паунда", "&": "и", "+": "плюс", "=": "равно"}
    UNIT = {"км": "километра", "м": "метра", "см": "сантиметра", "мм": "милиметра", "кг": "килограма", "г": "грама", "л": "литра",
            "т": "тона", "ха": "хектара", "ч": "часа", "мин": "минути", "сек": "секунди", "мг": "милиграма", "мл": "милилитра",
            "лв": "лева", "km": "километра", "m": "метра", "cm": "сантиметра", "mm": "милиметра", "kg": "килограма"}
    SHORT = {"г": "година", "гг": "години", "ч": "часа", "в": "век", "т": "така", "нар": "наречен", "др": "други", "напр": "например",
             "пр": "преди", "хр": "христа", "н": "нашата", "е": "ера", "хил": "хиляди", "млн": "милиона", "млрд": "милиарда",
             "лв": "лева", "ул": "улица", "бул": "булевард", "гр": "град", "св": "свети", "проф": "професор", "инж": "инженер",
             "км": "километра", "кв": "квадратни", "стр": "страница", "бр": "броя"}
    WORDS = frozenset(SHORT) - {"гг", "млн", "млрд", "лв", "км"}
    PER = {"ч": "в час", "с": "в секунда", "мин": "в минута"}
    AGREE_NEXT = ((r"\bдве (?=\w+[ая]\b)", "два "), (r"\bедно (?=\w+[ая]\b)", "една "), (r"\bедно (?=\w+[бвгджзйклмнпрстфхцчш]\b)", "един "))
    LETTERS = dict(zip("абвгдежзийклмнопрстуфхцчшщъьюя",
                       "а бъ въ гъ дъ е жъ зъ и й къ лъ мъ нъ о пъ ръ съ тъ у фъ хъ цъ чъ шъ щъ ъ ь ю я".split()))
    AS_WORD = frozenset({"сащ", "нато", "наса", "бан", "оон", "бас"})
    ORDINAL = dict(p.split("=") for p in (
        "едно=първ две=втор три=трет четири=четвърт пет=пет шест=шест седем=седм осем=осм девет=девет десет=десет "
        "сто=стот хиляда=хиляд хиляди=хиляд").split()) | {
            x + "десет": x + "десет" for x in "двa двa три четири пет шест седем осем девет".replace("a", "а").split()} | {
            x + "надесет": x + "надесет" for x in "еди два три четири пет шест седем осем девет".split()}
    ENDING = {"ти": "и", "ви": "и", "ри": "и", "ми": "и", "и": "и", "та": "а", "ва": "а", "ра": "а", "ма": "а", "а": "а", "то": "о",
              "во": "о", "ро": "о", "мо": "о", "о": "о", "те": "ите", "ия": "ия", "ият": "ият", "ата": "ата", "ото": "ото"}
    CENTURY, KING = "век", "и"
    FOLLOWING = (("година(та)?$", "а", 100), ("грама$", "а", 1000), ("век", "и", 1),
                 ("(януари|февруари|март|април|май|юни|юли|август|(септем|октом|ноем|декем)ври)$", "и", 1))

    def agree(self, words: list[str]) -> list[str]:
        """"и" goes before the last word of each part: сто двадесет и пет хиляди и десет."""
        out, start, big = [], 0, ("хиляда", "хиляди", "милион", "милиона", "милиард", "милиарда", "цяло")
        w = super().agree(words)
        for x in w:
            if x in big and len(out) - start > 1:
                out.insert(-1, "и")
            out.append(x)
            if x in big:
                start = len(out)
        tail = len(out) - start
        if tail > 1 or tail == 1 and start and out[start - 1] != "цяло":
            out.insert(-1, "и")
        return " ".join(out).replace("цяло и и", "цяло и").split()

    def _tokens(self, text: str):
        out = super()._tokens(text)
        for k, (t, (a, b), parts) in enumerate(out):            # г is a year with a dot or after a big number, else a gram
            if parts == ["грама"] and k and (text[b:b + 1] == "." or len(out[k - 1][0]) == 4):
                out[k] = (t, (a, b), ["година"])
        return out

    def inflect(self, stem: str, ending: str) -> str:
        return stem + ("н" if stem in ("стот", "хиляд") else "") + ending

    def say(self, word: str, before: str = "", after: str = "") -> list[str]:
        w = word.replace("\u0301", "").replace("\u0300", "")
        if re.search("[a-z]", w):
            s = [" ".join(FOREIGN.get(p, p) for p in x.split()) + " " for x in foreign(w)]
        else:
            t = "".join(plain(p) for p in re.split("[-‐‑]", w))
            for rx, to in RULES:
                t = rx.sub(to, t)
            t = voiced(t, w, after)
            if sum(c in VOWELS for c in w) == 1 and w not in UNSTRESSED:
                t = " ".join(STRONG.get(p, p) for p in t.split())
            elif w[-1:] in "ая" or w.endswith(("ат", "ят")):
                t = re.sub(r"a (t )?$", r"@ \1", t)
            t = re.sub(r"\bl (?![ɛiƐI])", "ɫ ", t)              # hard л, for many speakers a w
            t = re.sub(r"(?<=[ʲj] )a ", "ä ", re.sub(r"(?<=[aɛɔuɤ] )i (?!j)", "ij ", t))
            s = [t]
        return [x for y in s for x in sounds(y, SOUND)]


def build() -> BulgarianG2P:
    return BulgarianG2P()
