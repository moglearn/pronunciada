"""Vietnamese: the southern (Saigon) pronunciation of careful reading first, the northern (Hanoi) sounds as accepted alternatives.

Every written syllable is read as opening consonant + (w) + vowel + closing sound. Tones are not part of the sounds:
tone() tells the tone of a syllable for whoever wants to score it.
"""
from __future__ import annotations

import re
import unicodedata

from ._rules import RuleG2P

TONES = {"": "ngang", "\u0300": "huyền", "\u0301": "sắc", "\u0309": "hỏi", "\u0303": "ngã", "\u0323": "nặng"}

OPEN = {
    "ngh": "ŋ", "ng": "ŋ", "nh": "ɲ", "gh": "ɣ", "gi": "z", "kh": "x", "ph": "f", "th": "tʰ", "tr": "t͡ɕ", "ch": "t͡ɕ", "qu": "kw",
    "b": "ɓ", "c": "k", "d": "z", "đ": "ɗ", "g": "ɣ", "h": "h", "k": "k", "l": "l", "m": "m", "n": "n", "p": "p", "r": "z", "s": "s",
    "t": "t", "v": "v", "x": "s",
}
SOUTH_OPEN = {"gi": "j", "d": "j", "r": "r", "s": "ʂ", "tr": "ʈ"}         # v stays v in careful southern reading
VOWEL = {
    "iê": "iə̯", "yê": "iə̯", "ia": "iə̯", "uô": "uə̯", "ua": "uə̯", "ươ": "ɯə̯", "ưa": "ɯə̯", "oo": "ɔ", "ôô": "o",
    "a": "aː", "ă": "a", "â": "ə", "e": "ɛ", "ê": "e", "i": "i", "y": "i", "o": "ɔ", "ô": "o", "ơ": "əː", "u": "u", "ư": "ɯ",
}
GLIDED = {"oa": "a", "oă": "ă", "oe": "e", "uê": "ê", "uy": "y", "uyê": "yê", "uya": "ia", "uâ": "â", "uơ": "ơ"}     # w + vowel
CLOSE = {"ch": "k̚", "nh": "ŋ", "ng": "ŋ", "c": "k̚", "m": "m", "n": "n", "p": "p̚", "t": "t̚"}
_OPENS = sorted(OPEN, key=len, reverse=True)
_VOWELS = "aăâeêioôơuưy"
_RIME = re.compile(rf"([{_VOWELS}]+?)([iyuo]?)(ch|nh|ng|[cmnpt]?)")

# letters by name, for abbreviations
LETTER = dict(zip("abcdefghijklmnopqrstuvwxyzđ", (
    "a bê xê dê e ép giê hát i gi ca lờ mờ nờ o pê quy rờ ét tê u vê vê ích y dét đê").split()))


def tone(syllable: str) -> str:
    """The tone of a written syllable: "ngang", "huyền", "sắc", "hỏi", "ngã" or "nặng". In a syllable closed by p, t, c
    or ch only sắc and nặng occur, and both are shorter there."""
    return next((TONES[c] for c in unicodedata.normalize("NFD", syllable) if c in TONES), "ngang")


def parts(syllable: str) -> tuple[str, bool, str, str, str] | None:
    """(opening letters, w-glide, vowel letters, closing i/u glide, closing letters) of a written syllable, None if it is not one."""
    s = unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", syllable) if c not in TONES))
    op = next((o for o in _OPENS if s.startswith(o)), "")
    rest = s[len(op):]
    if op == "gi" and (not rest or rest[0] not in _VOWELS or rest[0] == "ê"):       # gì, giếng: the i is part of the vowel
        rest = "i" + rest
    if op == "qu" and rest in ("ôc", "ô"):                                          # quốc
        op, rest = "c", "u" + rest
    for v in range(min(3, len(rest)), 0, -1):                                       # the longest vowel group that leaves a valid end
        head, tail = rest[:v], rest[v:]
        w = head in GLIDED
        vowel = GLIDED.get(head, head)
        if vowel not in VOWEL:
            continue
        if head == "ua" and tail and tail != "":
            w, vowel = True, "a"
        if tail in CLOSE or not tail:
            return op, w, vowel, "", tail
        if tail in ("i", "y", "u", "o"):
            return op, w, vowel, tail, ""
    return None


def sounds(syllable: str, south: bool = False, easy: bool = False) -> str:
    """IPA of one written syllable, "" when it is not a Vietnamese one. easy: the southern forms of easy speech."""
    p = parts(syllable)
    if p is None:
        return ""
    op, w, vowel, glide, close = p
    o = SOUTH_OPEN.get(op, OPEN.get(op, "")) if south else OPEN.get(op, "")
    if w and not o.endswith("w"):
        o += "w"
    v, c = VOWEL[vowel], CLOSE.get(close, "")
    if glide:
        if vowel == "a" and glide in "yu":                      # tay, sau: the short vowel
            v = "a"
        if not south and glide == "u" and vowel in ("ư", "ươ"):     # hưu, rượu
            v = {"ư": "i", "ươ": "iə̯"}[vowel]
        c = "j" if glide in "iy" else "w"
    elif close in ("nh", "ch"):
        if vowel == "a":
            v = "a" if south else "ɛ"
        if south:
            c = "n" if close == "nh" else "t̚"
    elif close in ("ng", "c") and vowel in ("o", "ô", "u"):     # the lips close as well
        c = {"ng": "ŋ͡m", "c": "k͡p"}[close]
    elif south and close in ("n", "t") and vowel not in ("i", "y", "ê") and (easy or vowel not in ("e", "o", "ơ")):
        c = {"n": "ŋ", "t": "k̚"}[close]
    if easy and w and vowel == "â" and op != "qu":              # luật
        o, v = o[:-1], "o"
    elif easy and close in ("nh", "ch") and v in ("i", "e"):    # lịch, hình, bệnh
        v = "ə"
    if easy and op in ("qu", "h") and w:                        # quân, hoa
        o = "w"
    return o + v + c


# How else the speech model writes a sound. "=": the same sound in a broader notation. "~": a neighbour it writes even for
# native speakers: taken as a poor match, not as a wrong sound.
NOTATION = {
    "ɓ": "=b", "ɗ": "=d", "p̚": "=p", "t̚": "=t", "k̚": "=k", "t͡ɕ": "=t͡ʃ =c =t͡j", "x": "=kʰ =k͡h", "ɣ": "=g", "tʰ": "=t͡h", "ʈ": "=t͡r =t͡ʃ", "ʂ": "=ʃ",
    "aː": "=a", "əː": "=ə =ɤ =œ !a", "ə": "=ɤ", "ɯ": "=ɨ =y", "ŋm": "=ŋ ~m", "kp": "=k ~p", "r": "=ɾ =ʐ =ʒ",
    "iə": "=i͡e =i͡a ~i ~e", "uə": "=u͡o =u͡a ~u ~o", "ɯə": "=ɨ͡ə =y͡ə ~ɯ ~ø !u !o",
}
# The same for a vowel before a certain sound: ong, ông, oc, ôc end with a glide of the lips [awŋm, əwŋm]; an open high
# vowel glides as well [ij, ej, uw, ow].
BEFORE = {("ɔ", "ŋm"): "=a =aw", ("ɔ", "kp"): "=a =aw", ("o", "ŋm"): "=ə =əw !a", ("o", "kp"): "=ə =əw !a",
          ("ə", "j"): "!a", ("ə", "w"): "!a", ("i", ""): "=ɪ =ij ~ej", ("e", ""): "=ej", ("u", ""): "=ʊ =uw", ("o", ""): "=ow"}
WEIGHT = {"=": 0.0, "~": -1.5, "!": -3.0}


class VietnameseG2P(RuleG2P):
    lang = "vi"
    SHORT = {"tp": "thành phố", "ts": "tiến sĩ", "gs": "giáo sư", "ths": "thạc sĩ", "vn": "việt nam", "tphcm": "thành phố hồ chí minh"}
    WORDS = frozenset(("ts",))
    UNIT = {"đ": "đồng"}

    def number(self, digits):
        if digits in ("²", "³"):                                # km²
            return ["vuông" if digits == "²" else "khối"]
        ws = super().number(digits) if re.fullmatch(r"[0-9.,\s]+", digits) else None
        return [IN_NUMBERS.get(x, x) for x in ws] if ws else ws

    def _tokens(self, text):
        out = []
        for t, span, ps in super()._tokens(text):
            if ps == [t.lower()] and t.isalpha() and t.isupper() and 1 < len(t) < 6 and (len(t) > 3 or not sounds(t.lower())) \
                    and not sounds(t.lower()):
                ps = [LETTER.get(c, c) for c in t.lower()]
            out.append((t, span, [q for p in ps for q in re.split("[-‐‑]", p) if q] if ps else ps))
        return out

    def _word(self, *args):
        w = super()._word(*args)
        phones = w.phones if w else []
        for p, q in zip(phones, [q.ipa for q in phones[1:]] + [""]):
            for x in BEFORE.get((p.ipa, q), "").split():
                p.add_alt(x[1:], WEIGHT[x[0]])
        for p in phones:
            for q in (p.ipa, *(a for a, _ in p.alts)):
                for x in NOTATION.get(q.replace("tɕ", "t͡ɕ"), "").split():
                    p.add_alt(x[1:].replace("͡", ""), WEIGHT[x[0]])
        return w

    def say(self, word, before="", after=""):
        word = unicodedata.normalize("NFC", word)
        if "/" in word:                                         # nghìn/ngàn, linh/lẻ: said either way
            a, b = word.split("/")
            return [sounds(a), sounds(b, True), sounds(b), sounds(a, True)]
        if len(word) == 1 and word in LETTER:
            word = LETTER[word].partition("-")[0]
        first = sounds(word)
        if not first:
            return WORDS.get(word) or [foreign(word), foreign(word, True)]
        return [sounds(word, True), first, sounds(word, True, True)]


# words of written-out numbers that differ between north and south
IN_NUMBERS = {"nghìn": "nghìn/ngàn", "linh": "linh/lẻ"}

# common words borrowed with their foreign spelling
WORDS = {
    "internet": "intəːnɛt̚", "video": "viɗeo", "email": "imɛw", "web": "wɛp̚", "website": "wɛp̚saj", "wifi": "wajfaj", "blog": "ɓlɔk̚",
    "taxi": "taksi", "olympic": "olimpik̚", "tour": "tuə̯", "game": "ɣem", "tv": "tivi", "radio": "raɗio", "facebook": "fejɓuk̚", "photon": "fotoŋ",
    "new": "niw", "york": "jɔk̚", "gas": "ɣa",
}
# Foreign words and names, letter by letter with the nearest Vietnamese sounds
FOREIGN = (("sch", "s"), ("sh", "s"), ("ch", "t͡ɕ"), ("th", "tʰ"), ("ph", "f"), ("ck", "k"), ("ee", "i"), ("oo", "u"), ("ou", "u"), ("ow", "aːw"),
           ("ai", "aːj"), ("ay", "aj"), ("au", "aw"), ("er$", "əː"), ("e$", ""), ("qu", "kw"), ("ng", "ŋ"), ("nh", "ɲ"), ("kh", "x"),
           ("ce", "se"), ("ci", "si"), ("cy", "si"), ("a", "aː"), ("b", "ɓ"), ("c", "k"), ("d", "ɗ"), ("e", "e"), ("f", "f"), ("g", "ɣ"),
           ("h", "h"), ("i", "i"), ("j", "z"), ("k", "k"), ("l", "l"), ("m", "m"), ("n", "n"), ("o", "o"), ("p", "p"), ("q", "k"), ("r", "r"),
           ("s", "s"), ("t", "t"), ("u", "u"), ("v", "v"), ("w", "w"), ("x", "s"), ("y", "i"), ("z", "z"), ("đ", "ɗ"))


def foreign(word: str, easy: bool = False) -> str:
    """easy: the closing r and s left out and l as in Vietnamese mouths: tours [tua], brazil [bazin]."""
    s = "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))
    s = re.sub(r"([b-df-hj-np-tv-z])\1", r"\1", s)
    if easy:
        s = re.sub(r"(?<=[aeiouy])l$", "n", re.sub(r"(?<=[aeiouy])r(?=[^aeiouy]|$)|(?<=[^aeiouy])s$", "", s))
    out, i = "", 0
    while i < len(s):
        for a, b in FOREIGN:
            if s.startswith(a.rstrip("$"), i) and ("$" not in a or i and i + len(a) - 1 == len(s)):
                out, i = out + b, i + len(a.rstrip("$"))
                break
        else:
            i += 1
    return out


def build() -> VietnameseG2P:
    return VietnameseG2P()
