"""Vietnamese: the southern (Saigon) pronunciation of careful reading first, the northern (Hanoi) sounds as accepted alternatives.

Every written syllable is read as opening consonant + (w) + vowel + closing sound. Tones are not part of the sounds:
tone() tells the tone of a syllable for whoever wants to score it.
"""
from __future__ import annotations

import re
import unicodedata

from ._loan import LoanG2P, adapted, roman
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
# and by their English names, which are as common in FBI, NBA, GMT
ENGLISH_LETTER = dict(zip("abcdefghijklmnopqrstuvwxyz", (
    "ây bi xi đi i ép gi ết ai giây cây eo em en âu pi kiu a ét ti iu vi vê ích quai dét").split()))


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
        if vowel == "a":                                        # anh, ách: a short a in the north and in the south
            v = "a"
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
    "ɓ": "=b", "ɗ": "=d", "p̚": "=p", "t̚": "=t", "k̚": "=k", "t͡ɕ": "=t͡ʃ =c =t͡j", "x": "=kʰ =k͡h", "ɣ": "=g", "tʰ": "=t͡h",
    "ʈ": "=t͡ʃ =t͡j", "ʂ": "=ʃ",
    "aː": "=a", "əː": "=ə =œ !a", "ə": "!a", "ɯ": "=ɨ =y", "ŋm": "=ŋ ~m", "kp": "=k ~p", "r": "=ʒ =ɾ",
    "dʒ": "=ʒ =z ~ʃ",
    "iə": "=i͡e ~i ~e", "uə": "=u͡o ~u ~o", "ɯə": "=y͡ə ~ɯ ~ø ~u ~o",
}
# The same for a vowel before a certain sound: ong, ông, oc, ôc end with a glide of the lips [awŋm, əwŋm]; an open high
# vowel glides as well [ij, ej, uw, ow].
BEFORE = {("ɔ", "ŋm"): "=a", ("ɔ", "kp"): "=a", ("o", "ŋm"): "=ə !a", ("o", "kp"): "=ə !a",
          ("i", ""): "=ij ~ej", ("e", ""): "=ej !aj", ("ɯə", "j"): "!i", ("j", ""): "=i", ("u", ""): "=uw", ("o", ""): "=ow"}
UNWRITTEN = ("tɕ", "kp", "ŋm")      # symbols it hardly writes: no use as a second form
WEIGHT = {"=": 0.0, "~": -1.5, "!": -3.0}


# Words beside numbers and signs
SAID = LoanG2P.AS_WORD                                          # NATO, UNESCO: said as words
_WAR = {"I": "nhất", "II": "hai", "III": "ba"}
_ORDER = frozenset("kỷ thứ hội quận chương phần kỳ tập đời khóa".split())       # a Roman number follows
_PER = frozenset("h giờ giây phút ngày năm tháng tuần người".split())
_DAY = frozenset("ngày mùng sáng trưa chiều tối đêm hôm".split())
_BIG = frozenset("nghìn ngàn triệu tỷ tỉ".split())
_YEAR = re.compile(r"1[1-9]\d\d|20\d\d")


def _value(digits: str) -> float:
    s = re.sub(r"[.\s](?=\d{3})", "", digits).replace(",", ".")
    return float(s) if re.fullmatch(r"\d+(\.\d+)?", s) else 0.0


class VietnameseG2P(RuleG2P):
    lang = "vi"
    SHORT = {"đc": "được", "ko": "không", "tp": "thành phố", "ts": "tiến sĩ", "gs": "giáo sư", "pgs": "phó giáo sư", "ths": "thạc sĩ", "vn": "việt nam", "hcm": "hồ chí minh",
             "tphcm": "thành phố hồ chí minh", "tcn": "trước công nguyên", "scn": "sau công nguyên", "ubnd": "ủy ban nhân dân", "clb": "câu lạc bộ",
             "hlv": "huấn luyện viên", "đh": "đại học", "jr": "junior"}
    WORDS = frozenset(("ts",))
    UNIT = {"đ": "đồng"}
    SIGN = {"+": "cộng", "&": "và", "=": "bằng", "×": "nhân", "¥": "yên", "₫": "đồng", "@": "a còng"}

    def number(self, digits):
        if digits in ("²", "³"):                                # km²
            return ["vuông" if digits == "²" else "khối"]
        if not re.fullmatch(r"[0-9.,\s]+", digits):
            return None
        ws = super().number(digits)
        if ws and _YEAR.fullmatch(digits):                       # a year: also "một chín tám mốt", "hai không mười một"
            ws = [f"({w})" if w in ("nghìn", "trăm") or w == "không" and digits[2] == "0" else w for w in ws]
        if ws and re.search(r"\.\d{1,2}$", digits):
            ws = ["chấm" if w == self.POINT else w for w in ws]
        return [("bốn/tư" if x == "bốn" and y == "mươi" else IN_NUMBERS.get(x, x)) for x, y in zip(ws, ["", *ws])] if ws else ws

    def _tokens(self, text):
        toks = super()._tokens(text)
        out = []
        for k, (t, span, ps) in enumerate(toks):
            gap = lambda a, b: text[toks[a][1][1]:toks[b][1][0]] if 0 <= a and b < len(toks) else " "
            old, new = gap(k - 1, k), gap(k, k + 1)
            if t == "+" and k + 2 < len(toks) and toks[k + 2][0][0] == "°":      # +30°C
                continue
            low, then = t.lower(), toks[k + 1][0] if k + 1 < len(toks) else ""
            if ps and t.isdigit():
                was = toks[k - 1][0] if k else ""
                if new == ":" and re.fullmatch(r"[0-5]\d", then):               # 9:30; 4:41,30 is a time run
                    ps = ps + ["giờ"]
                elif new == ":" and re.fullmatch(r"[0-5]\d,\d+", then):
                    ps = ps + ["phút"]
                elif text[span[0]:span[1]].endswith(":00") and then.lower() != "giờ":
                    ps = ps + ["giờ"]
                if re.fullmatch(r"[\d.,]+", was):
                    a, b = _value(was), _value(t)
                    if re.fullmatch(r"\s?[-–—]\s?", old) and (a < b or "," in was):       # 35-40; 5-3 is a score
                        ps = ["đến"] + ps
                    elif old == "/" and b < 13 and (new == "/" or k > 1 and toks[k - 2][0].lower() in _DAY):
                        ps = ["tháng"] + ps                                     # ngày 5/7
                    elif old == "/" and gap(k - 2, k - 1) == "/":
                        ps = ["năm"] + ps
                    elif old == "/" and a < 1000:                               # 1/4
                        ps = ["phần" if a < b else "trên"] + [{"bốn": "tư"}.get(w, w) if len(ps) == 1 else w for w in ps]
            elif ps and old == "/" and low in _PER and k:                        # km/giờ
                ps = ["trên/một"] + ps
            elif ps and text[span[1] - 2:span[1]] == "/h":
                ps = ps[:-2] + ["trên/một", "giờ"]
            elif t in _WAR and k and toks[k - 1][0].lower() == "chiến":           # Thế chiến II
                ps = ["(thứ)", _WAR[t]]
            elif re.fullmatch("[IVX]+", t) and (len(t) > 1 or k and toks[k - 1][0].lower() in _ORDER) and roman(t):
                ps = self.number(str(roman(t)))
            elif ps == [low] and t.isalpha() and t.isupper() and 1 < len(t) < 6 and not (sounds(low) or low in WORDS or low in SAID):
                ps = [f"{LETTER.get(c, c)}/{ENGLISH_LETTER.get(c, c)}" for c in low]
            elif t == "W":
                ps = ["vê", "kép"]
            elif low == "x" and then[:1].isdigit() and k and toks[k - 1][0][-1:].isdigit():
                ps = ["nhân"]
            elif low == "v" and (new == "." and then.lower() == "v" or out and out[-1][0].lower() == "v" and old == "."):
                ps = ["vân"]                                                    # v.v.
            out.append((t, span, [q for p in ps for q in re.split("[-‐‑]", p) if q] if ps else ps))
        for k in range(1, len(out)):                            # $5 triệu: the money after the whole number
            w = out[k][0].lower()
            if w in _BIG and out[k - 1][2] and out[k][2]:
                for m in ("đô la", "ơ rô", "bảng", "yên"):
                    m = m.split()
                    if out[k - 1][2][-len(m):] == m and len(out[k - 1][2]) > len(m):
                        out[k - 1] = (*out[k - 1][:2], out[k - 1][2][:-len(m)])
                        out[k] = (*out[k][:2], out[k][2] + m)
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
            p.alts = sorted(((a, x) for a, x in p.alts if "̚" not in a and a not in UNWRITTEN), key=lambda t: -t[1])
        return w

    def say(self, word, before="", after=""):
        word = unicodedata.normalize("NFC", word)
        if word[0] == "(":                                      # a word that may be left out
            return [f"({x})" for x in self.say(word[1:-1])]
        if "/" in word:                                         # nghìn/ngàn, linh/lẻ: said either way
            a, b = word.split("/")
            return [sounds(a, True), sounds(b, True), sounds(a), sounds(b)]
        if len(word) == 1 and word in LETTER:
            word = LETTER[word].partition("-")[0]
        first = sounds(word)
        if not first:
            if word in WORDS:
                return WORDS[word]
            return list(dict.fromkeys(x for x in (foreign(word), english(word), foreign(word, True)) if x))
        return [sounds(word, True), first, sounds(word, True, True)]


# words of written-out numbers that differ between north and south
IN_NUMBERS = {"nghìn": "nghìn/ngàn", "linh": "linh/lẻ"}

# common words borrowed with their foreign spelling
WORDS = {
    "internet": "intəːnɛt̚", "video": "viɗeo", "email": "imɛw", "web": "wɛp̚", "website": "wɛp̚saj", "wifi": "wajfaj", "blog": "ɓlɔk̚",
    "taxi": "taksi", "olympic": "olimpik̚", "tour": "tuə̯", "game": "ɣem", "tv": "tivi", "radio": "raɗio", "facebook": "fejɓuk̚", "photon": "fotoŋ",
    "iphone": "ajfoŋ", "youtube": "jutup̚", "google": "ɣuɣo", "netflix": "nɛt̚flik̚", "whatsapp": "wɔt̚sɛp̚",
    "gas": "ɣa", "covid": "kovit̚", "opec": "opɛk̚",
}
# Foreign words and names, letter by letter with the nearest Vietnamese sounds. A syllable ends in a stop without release, in
# m, n, ŋ or a vowel: r, and d or s after a consonant, are often left out there.
_CODA = "(?=$|[^aeiouy])"
_STOP = "(?=$|[^aeiouylrhw])"
_SHUT = "(?=[^aeiouyh](?:$|[^aeiouyhlr]))"
FOREIGN = tuple((re.compile(a), b) for a, b in (
    ("sch|sh", "ʂ"), ("tch", "t͡ɕ"), ("ch(?=[lr])", "k"), ("ch", "t͡ɕ"), ("th" + _STOP, "t̚"), ("th", "tʰ"), ("ph", "f"), ("ck", "k̚"),
    ("kh", "x"), ("gh" + _CODA, ""), ("gh", "ɣ"), ("nh", "ɲ"), ("ng(?=[ei])", "nd͡ʒ"), ("ng(?=[aoulr])", "ŋ(ɣ)"), ("ng", "ŋ"),
    ("ee", "i"), ("oo|ou", "u"), ("ow(?=n)", "aːw"), ("ai", "aːj"), ("ay", "aj"), ("e[iy]", "ej"), ("au", "aw"), ("oy", "ɔj"),
    ("er$", "əː(r)"), ("(?<=[aeiouy][^aeiouy])e$|(?<=[aeiouy][^aeiouy]{2})e$", "(e)"), ("(?<=[aeiouy])h" + _CODA, ""),
    ("c(?=[eiy])", "s"), ("qu", "kw"), ("^x", "s"), ("x", "(k̚)s"), ("(?<=[lnr])d" + _CODA, "(ɗ)"), ("(?<=[^aeiouy])s$", "(s)"),
    ("r" + _CODA, "(r)"), ("l(?=[^aeiouy])", "(l)"), ("v$", "p̚"), ("g(?=[ei])", "d͡ʒ"), ("[bp]" + _STOP, "p̚"), ("b", "ɓ"),
    ("[dt]" + _STOP, "t̚"), ("d", "ɗ"), ("[cgkq]" + _STOP, "k̚"), ("g", "ɣ"), ("[cq]", "k"),
    ("e" + _SHUT, "ɛ"), ("o" + _SHUT, "ɔ"), ("y(?=[aeiou])", "j"), ("y", "i"), ("a", "aː"), ("j", "d͡ʒ"), ("đ", "ɗ")))
# English sounds in Vietnamese mouths, where the English word list has the word
ENGLISH = {"b": "ɓ", "d": "ɗ", "g": "ɣ", "a": "aː", "ʃ": "ʂ", "ʒ": "d͡ʒ", "ʰ": ""}
_ENDS = tuple((re.compile(a + "(?=$|[^aeiouəɛɔɯː͡ʰlrwj])"), b) for a, b in (
    ("(?<=[lnr])ɗ", "(ɗ)"), ("l(?!$)", "(l)"), ("[ɓp]", "p̚"), ("[ɗt]", "t̚"), ("[ɣk]", "k̚"), ("r", "(r)")))


def foreign(word: str, easy: bool = False) -> str:
    """easy: a closing l as n, n after a and o as ŋ, z as s: brazil [bazin], vatican [vatikaŋ]."""
    s = "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))
    s = re.sub(r"([b-df-hj-np-tv-z])\1", r"\1", s)
    if easy:
        s = re.sub("z$", "s", re.sub(r"(?<=[ao])n$", "ng", re.sub(r"(?<=[aeiouy])l$", "n", s)))
    out, i = "", 0
    while i < len(s):
        for a, b in FOREIGN:
            m = a.match(s, i)
            if m:
                out, i = out + b, m.end()
                break
        else:
            out, i = out + s[i], i + 1
    return out


def english(word: str) -> str:
    """The English word as a Vietnamese speaker says it, "" when the English word list does not have it."""
    s = adapted(word, ENGLISH) or ""
    for a, b in (("t͡ʃ", "t͡ɕ"), ("a͡j", "aːj"), ("a͡w", "aːw"), ("o͡j", "ɔj")):
        s = s.replace(a, b)
    for a, b in _ENDS:
        s = a.sub(b, s)
    return s


def build() -> VietnameseG2P:
    return VietnameseG2P()
