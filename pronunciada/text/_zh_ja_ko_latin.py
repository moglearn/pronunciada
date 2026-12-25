"""Latin letters inside Chinese, Japanese and Korean text: which are read, and how they divide.

find() looks at each stretch of Latin words ("PBS", "Google", "Henry Louis Gates") and says for every word whether it
is a known name, a code read letter by letter, or neither. A stretch with a word that is neither is left out whole, and
so is a gloss in brackets after the native word, 阿里斯托芬（Aristophanes）: some readers say it and some do not.
"""
from __future__ import annotations

import re
from typing import NamedTuple

_L = "A-Za-z\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u024f\uff21-\uff3a\uff41-\uff5a"
_WORD = re.compile(f"[{_L}]+(?:['’&＆.-][{_L}]+)*")
_RUN = re.compile(f"{_WORD.pattern}(?: {_WORD.pattern})*")
_GLOSS = re.compile(f"[(（]([^()（）]*[{_L}][^()（）]*)[)）]")
_WIDE = {c: c - 0xFEE0 for r in (range(0xFF21, 0xFF3B), range(0xFF41, 0xFF5B)) for c in r} | {0xFF06: "&", 0x2019: "'"}

# read letter by letter although they could be read as words, or are not written in capitals
_SPELLED = frozenset("USAF UCLA IAEA OECD AIIB WNED mRNA tRNA http https Http Https www html css url pdf usb dvd sms gps".split())
# short words of English in capitals, and codes that some read as a word
_NOT_SPELLED = frozenset("""THE AND FOR YOU NOT ARE BUT ALL CAN HER WAS ONE OUR OUT DAY GET HAS HIM HIS HOW MAN NEW NOW OLD SEE TWO WAY BOY DID ITS LET PUT
SAY SHE TOO USE BIG RED TOP HOT BOX CAR CAT DOG SUN SEA WAR WIN YES FUN ART MAX AIR END FLY JOY KEY LOW OFF OWN PAY RUN SIX TEN TRY WHY BAD BED BUY
EAT FAR GOD ICE JOB LAW MOM DAD SAD SKY BAR PUB BUS CUP NO GO MY WE IS IN ON OF TO AT BY UP OR SO IF DO HE ME BE AN AS OH HI
JAS LAN SIM RAM ROM PIN REM JAL SAP UNO EVA GIF AIM BIM CAD CAM""".split())


class Latin(NamedTuple):
    start: int
    end: int
    word: str        # as written, in plain letters
    kind: str        # "name", "letters" or "" (left out)


def _spelled(w: str) -> bool:
    if w in _SPELLED or len(w) == 1 and w.isascii():
        return True
    if not w.isascii() or not w.isupper() or w in _NOT_SPELLED:
        return False
    return len(w) < 4 or not re.search("[AEIOUY]", w) or bool(re.search("[^AEIOUY]{3}", w))


def _kind(w: str, names) -> str:
    if w.lower() in names:
        return "name"
    if w == "AT&T":
        return "letters"
    parts = re.split("[-&]", w)
    if all(map(_spelled, parts)) and ("&" not in w or max(map(len, parts)) < 3):
        return "letters"
    return ""


def find(text: str, names) -> list[Latin]:
    """The Latin words of a text in order; names: the names that are known, in small letters."""
    gloss = []
    for m in _GLOSS.finditer(text):
        before = text[:m.start()].rstrip(" \u3000\"'”’」』》")[-1:]
        if before.isalpha() and not re.match(f"[{_L}]", before) and not re.search(
                "\\d", m[1]) and not re.search("[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7a3]", m[1]):
            gloss.append(m.span())
    out: list[Latin] = []
    for run in _RUN.finditer(text):
        ws = [(run.start() + m.start(), run.start() + m.end(), m[0].translate(_WIDE)) for m in _WORD.finditer(run[0])]
        left_out = any(a <= run.start() < b for a, b in gloss)
        if not left_out and len(ws) > 1 and run[0].translate(_WIDE).lower() in names:        # New York
            out.append(Latin(*run.span(), run[0].translate(_WIDE), "name"))
            continue
        kinds = [_kind(w, names) for _, _, w in ws]
        if len(ws[0][2]) == 1 and ws[0][2].islower() and re.search(r"\d ?$", text[:run.start()]):       # 802.11n, 5 h
            kinds[0] = ""
        elif len(run[0]) == 1 and run[0].islower() and text[run.end():run.end() + 1] == ".":           # p. 5
            kinds[0] = ""
        beside = text[max(0, run.start() - 1):run.start()] + text[run.end():run.end() + 1]
        if left_out or "" in kinds or re.search("[/／@_]", beside):
            kinds = [""] * len(ws)
        out += [Latin(a, b, w, k) for (a, b, w), k in zip(ws, kinds)]
    return out


# --------------------------------------------------------------------------- numbers with signs

NUM = r"\d+(?:,\d{3})*(?:\.\d+)?"
GROUPED = re.compile(r"(?<![\d.,])(?:\d{1,3}(?: \d{3})* 000|\d{1,3}(?:\.\d{3}){2,})(?![\d.,]?\d)")          # 10 000, 1.000.000
_FRACTION = re.compile(r"(?<![\d/／.,:：-])(\d{1,2})[/／](\d{1,4})(?![\d/／]|[.,]\d|\s?[月日号號])")
RATIO = re.compile(r"(?<![\d:：./-])(\d{1,3}) ?[:：] ?(\d{1,3})(?![\d:：/-]|[.,]\d)")
# a minus sign: nothing but a space, a bracket or a sign before it, or a word if degrees or per cent follow
MINUS = re.compile(r"(?:(?<![^\s(（「“\"=＝:：,，、。])|(?<=[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7a3])(?=.[\d.]+ ?[°℃%％度도]))[-−–]("
                   + NUM + r")(?! ?[-–~～] ?\d)")
LESS = re.compile(r"(?<=\d) ?([-−–]) ?(?=\d+ ?[=＝])")                       # 10-5=5
PLUS = re.compile(r"(?<=[\dA-Z]) ?([+＋]) ?(?=\d)")
EQUALS = re.compile(r"(?<=\d) ?([=＝]) ?(?=[-−\d])")
TIMES = re.compile(r"(?<=\d) ?([x×✕]) ?(?=\d)")
RANGE = re.compile(r"(?<![\d.,/:–~～〜-])(" + NUM + r") ?([-–~～〜]) ?(" + NUM + r")(?![\d/:–~～〜-]|[.,]\d)")
MONEY = re.compile(r"(?<![A-Za-z$])(?:US)?([$＄€£¥￥₩]) ?(" + NUM + r")(?![\d.,]*\d)")
MONEY_AFTER = re.compile(r"(?<=\d) ?([$＄€£¥￥₩])(?![\d$])")
_PARTS = frozenset((2, 3, 4, 5, 6, 7, 8, 9, 10, 16, 32, 100, 1000))


def fractions(text: str):
    """The fractions of a text: 3/4, but not 9/11 or 24/7, which are something else."""
    return [m for m in _FRACTION.finditer(text) if 0 < int(m[1]) < int(m[2]) and int(m[2]) in _PARTS]


def is_range(m: re.Match) -> bool:
    """120-160, and not 7-2 (a score), 26-00 or 2-3 (often said without a word between)."""
    a, b = (float(m[k].replace(",", "")) for k in (1, 3))
    return b - a > 1 and not any(len(m[k]) > 1 and m[k][0] == "0" and "." not in m[k] for k in (1, 3))
