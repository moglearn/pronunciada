"""Thai: Standard (Bangkok) Thai as read aloud, from Thai spelling.

Thai puts no spaces between words. The text is divided by looking for the cheapest way to read it: every written
syllable that the spelling rules allow is a step, and so is every word of the module's own list (_th_words.py), which
holds common words that would be divided wrongly and, with ":", the way a word is said when its spelling hides it
(ตลาด:ตะหลาด). Tones are not part of the sounds: tones() tells the tone of every syllable for whoever wants to score it.
"""
from __future__ import annotations

import functools
import re
import unicodedata
from typing import NamedTuple

from ._rules import RuleG2P
from ._th_words import WORDS as _LIST

# consonant -> (sound that opens a syllable, sound that closes one, class: Mid, High or Low)
CONS: dict[str, tuple[str, str, str]] = {}
for _letters, _open, _close, _class in (
    ("ก", "k", "k̚", "M"), ("ขฃ", "kʰ", "k̚", "H"), ("คฅฆ", "kʰ", "k̚", "L"), ("ง", "ŋ", "ŋ", "L"), ("จ", "t͡ɕ", "t̚", "M"),
    ("ฉ", "t͡ɕʰ", "", "H"), ("ช", "t͡ɕʰ", "t̚", "L"), ("ฌ", "t͡ɕʰ", "", "L"), ("ซ", "s", "t̚", "L"), ("ศษส", "s", "t̚", "H"),
    ("ญ", "j", "n", "L"), ("ฎด", "d", "t̚", "M"), ("ฏต", "t", "t̚", "M"), ("ฐถ", "tʰ", "t̚", "H"), ("ฑฒทธ", "tʰ", "t̚", "L"),
    ("ณน", "n", "n", "L"), ("บ", "b", "p̚", "M"), ("ป", "p", "p̚", "M"), ("ผ", "pʰ", "", "H"), ("พภ", "pʰ", "p̚", "L"),
    ("ฝ", "f", "", "H"), ("ฟ", "f", "p̚", "L"), ("ม", "m", "m", "L"), ("ย", "j", "j", "L"), ("ร", "r", "n", "L"), ("ลฬ", "l", "n", "L"),
    ("ว", "w", "w", "L"), ("ห", "h", "", "H"), ("ฮ", "h", "", "L"), ("อ", "ʔ", "", "M"),
):
    for _l in _letters:
        CONS[_l] = (_open, _close, _class)

BEFORE, MARKS, SILENT = "เแโใไ", "ะัาำิีึืุู็", "์"
TONE_MARKS = {"่": 1, "้": 2, "๊": 3, "๋": 4}
CLUSTERS = {a + b for a in "กขคตปพ" for b in "รล"} | {a + "ว" for a in "กขค"} | {"ผล", "บร", "บล", "ดร", "ฟร", "ฟล", "ทร"}
CLUSTERS -= {"ตล"}
SONORANT = set("งญณนมยรลว")
COMMON_END = set("กดบนมงยว")


# letters struck out by ์: one, or a pair that goes together (จันทร์, ศาสตร์, ลักษณ์)
STRUCK = re.compile("(?:[ทตด]ร|ษณ|[ก-ฮ])[ิุ]?์")


class Syllable(NamedTuple):
    onset: str      # "kr"
    vowel: str      # "aː"
    end: str        # "k̚" or ""
    tone: str       # "mid", "low", "falling", "high" or "rising"

    @property
    def ipa(self) -> str:
        return self.onset + self.vowel + self.end


def _tone(cls: str, mark: int, vowel: str, end: str, strict_long: bool = False) -> str:
    dead = end[:1] in ("k", "t", "p") if end else "ː" not in vowel and "̯" not in vowel
    if mark == 1:
        return "falling" if cls == "L" else "low"
    if mark == 2:
        return "high" if cls == "L" else "falling"
    if mark:
        return "high" if mark == 3 else "rising"
    if dead:
        long = "ː" in vowel or "̯" in vowel
        return "low" if cls != "L" else "falling" if long else "high"
    return "rising" if cls == "H" else "mid"


def _onsets(s: str, i: int):
    """(end, [consonant letters said], sound, class, leading syllable, cost) of every way to open a syllable at i."""
    a, b, c = s[i], s[i + 1:i + 2], s[i + 2:i + 3]
    snd, _, cls = CONS[a]
    yield i + 1, snd, cls, None, 0.0
    if b not in CONS or not b:
        return
    if a == "ห" and b in SONORANT:
        yield i + 2, CONS[b][0], "H", None, 0.0
        return
    if a == "อ" and b == "ย":
        yield i + 2, "j", "M", None, 0.0
        return
    if a + b in CLUSTERS:
        yield i + 2, snd + CONS[b][0], cls, None, 0.0           # ทร said s (ทราบ, ทราย) stands in the word list
    elif b == "ร" and a in "จสศซ":
        yield i + 2, snd, cls, None, 0.1
    if a in "หอฮ" and a != "อ":
        return
    # a consonant with its own short a before the syllable: ตลาด, สนุก, ขนม
    carried = cls if b in SONORANT and cls != "L" else CONS[b][2]
    lead = Syllable(snd, "a", "", _tone(cls, 0, "a", ""))
    price = 1.0 if b in SONORANT and cls != "L" or a == "ส" else 2.6 if a == "ง" else 1.9
    yield i + 2, CONS[b][0], carried, lead, price
    if c in CONS and b + c in CLUSTERS:
        yield i + 3, CONS[b][0] + CONS[c][0], CONS[b][2], lead, price + 0.2


def _mark(s: str, i: int) -> tuple[int, int]:
    return (TONE_MARKS[s[i]], i + 1) if i < len(s) and s[i] in TONE_MARKS else (0, i)


def _vowels(s: str, before: str, j: int):
    """(end, vowel, fixed end or None, needs an end, cost) of every vowel written around an opening that ends at j; with the tone mark."""
    n = len(s)
    at = lambda k: s[k] if k < n else ""
    m, k = _mark(s, j)
    free = lambda q: at(q) not in MARKS and at(q) not in TONE_MARKS or not at(q)    # a consonant here has no vowel sign of its own
    if before == "เ":
        if at(j) == "ี":
            m, k = _mark(s, j + 1)
            if at(k) == "ย":
                yield m, k + 1, "iə̯", None, False, 0.0
        elif at(j) == "ื":
            m, k = _mark(s, j + 1)
            if at(k) == "อ":
                yield m, k + 1, "ɯə̯", None, False, 0.0
        elif at(j) == "ิ":
            m, k = _mark(s, j + 1)
            yield m, k, "ɤː", None, True, 0.0
        elif at(j) == "็":
            yield 0, j + 1, "e", None, True, 0.0
        elif at(k) == "า":
            if at(k + 1) == "ะ":
                yield m, k + 2, "ɔ", "", False, 0.0
            else:
                yield m, k + 1, "a", "w", False, 0.0
        elif at(k) == "ะ":
            yield m, k + 1, "e", "", False, 0.0
        elif at(k) == "อ" and at(k + 1) == "ะ":
            yield m, k + 2, "ɤ", "", False, 0.0
        elif at(k) == "อ" and free(k + 1):
            yield m, k + 1, "ɤː", None, False, 0.0
        else:
            if at(k) == "ย" and free(k + 1):
                yield m, k + 1, "ɤː", "j", False, 0.0
            yield m, k, "eː", None, False, 0.0
    elif before == "แ":
        if at(j) == "็":
            yield 0, j + 1, "ɛ", None, True, 0.0
        elif at(k) == "ะ":
            yield m, k + 1, "ɛ", "", False, 0.0
        else:
            yield m, k, "ɛː", None, False, 0.0
    elif before == "โ":
        if at(k) == "ะ":
            yield m, k + 1, "o", "", False, 0.0
        else:
            yield m, k, "oː", None, False, 0.0
    elif before:
        yield m, k, "a", "j", False, 0.0
    else:
        c = at(j)
        if c == "ั":
            m, k = _mark(s, j + 1)
            if at(k) == "ว":
                if at(k + 1) == "ะ":
                    yield m, k + 2, "uə̯", "", False, 0.0
                yield m, k + 1, "uə̯", "", False, 0.0
            else:
                yield m, k, "a", None, True, 0.0
        elif c in "ิีึุู" and c:
            m, k = _mark(s, j + 1)
            yield m, k, {"ิ": "i", "ี": "iː", "ึ": "ɯ", "ุ": "u", "ู": "uː"}[c], None, False, 0.0
        elif c == "ื":
            m, k = _mark(s, j + 1)
            if at(k) == "อ":
                yield m, k + 1, "ɯː", "", False, 0.0
            yield m, k, "ɯː", None, True, 0.0
        elif c == "็":
            if at(j + 1) == "อ":
                yield 0, j + 2, "ɔ", None, True, 0.0
            yield 2, j + 1, "ɔ", "", False, 0.5
        elif at(k) == "ะ":
            yield m, k + 1, "a", "", False, 0.0
        elif at(k) == "า":
            yield m, k + 1, "aː", None, False, 0.0
        elif at(k) == "ำ":
            yield m, k + 1, "a", "m", False, 0.0
        elif at(k) in CONS and at(k):
            if s.startswith("รร", k):
                yield m, k + 2, "a", None, True, 0.0
                yield m, k + 2, "a", "n", False, 0.3
            if at(k) == "อ" and free(k + 1):
                yield m, k + 1, "ɔː", None, False, 0.0
            if at(k) == "ว" and free(k + 1):
                yield m, k + 1, "uə̯", None, True, 0.0
            if at(k) == "ร" and free(k + 1) and not m:
                yield m, k + 1, "ɔː", "n", False, 0.9
            if at(k) != "ร":
                yield m, k, "o", None, True, 0.6                # คน, ลม: o is not written
            yield m, k, "a", "", False, 2.2                     # a consonant alone, with a short a
        elif not m:
            yield m, k, "a", "", False, 2.2


def _ends(s: str, k: int, need: bool):
    """(end, closing sound, cost), the letters struck out by ์ taken along."""
    n = len(s)

    def tail(q):
        while m := STRUCK.match(s, q):
            q = m.end()
        return q
    if not need:
        yield tail(k), "", 0.0
    k = tail(k)                                                 # ฟอร์ด, ฟิล์ม: a letter struck out before the closing one
    if k < n and s[k] in CONS and CONS[s[k]][1]:
        q = k + 1
        if q < n and (s[q] in MARKS or s[q] in TONE_MARKS or s[q] == SILENT):
            return
        price = 0.0 if s[k] in COMMON_END else 0.35
        yield tail(q), CONS[s[k]][1], price
        if s[k] in "กคตทพ" and s[q:q + 1] == "ร" and s[q + 1:q + 2] not in (*MARKS, *TONE_MARKS, SILENT) or \
                s[k:k + 2] in ("ทธ", "ตถ", "ดธ"):
            yield q + 1, CONS[s[k]][1], price + 0.9             # มิตร, จักร, พุทธ


def _syllables(s: str, i: int):
    """Every syllable that can be read at i: (end, [Syllable, ...], cost)."""
    n = len(s)
    before = s[i] if s[i] in BEFORE else ""
    j = i + bool(before)
    if j >= n or s[j] not in CONS:
        return
    for j2, snd, cls, lead, c1 in _onsets(s, j):
        for m, k, v, fixed, need, c2 in _vowels(s, before, j2):
            if before in ("ไ", "ใ") and before and s[k:k + 1] == "ย" and s[k + 1:k + 2] not in (*MARKS, *TONE_MARKS):
                k += 1
            ends = [(e, fixed, 0.0) for e, x, _ in _ends(s, k, False) if not x] if fixed is not None else _ends(s, k, need)
            if lead and v == "ɤː":                              # เจลิส, เดวอน: เจ-ลิส
                c2 += 1.2
            hidden = v == "o" and not before and k == j2
            for e, x, c3 in ends:
                if e < n and (s[e] in MARKS or s[e] in TONE_MARKS or s[e] == SILENT):
                    continue
                if hidden and s[k] not in COMMON_END:           # รส, บท are in the list
                    c3 += 0.6
                # เบล, เกล: rather a closing ล than a cluster with nothing after it
                if before and before in "เแโ" and e == j2 and snd[-1] in "rlw" and len(snd) > 1:
                    c3 += 0.5
                y = Syllable(snd, v, x, _tone(cls, m, v, x))
                yield e, [lead, y] if lead else [y], 1.6 + c1 + c2 + c3
    if s[i] in "สอชบ" and i + 1 < n and s[i + 1] in BEFORE:                  # สแกน, อเมริกา: loans write the consonant before the vowel sign
        yield i + 1, [Syllable(CONS[s[i]][0], "a", "", _tone(CONS[s[i]][2], 0, "a", ""))], 1.2 if s[i] in "สอ" else 2.2


@functools.lru_cache(maxsize=8192)
def _spelled(word: str) -> tuple[Syllable, ...]:
    """The syllables of one word read by the spelling rules alone."""
    return tuple(y for _, _, ys in _path(word, False) or () for y in ys)


_LEX = dict((w.partition(":")[0], w.partition(":")[2]) for w in _LIST.split())
_LONGEST = max(map(len, _LEX))
_HEADS = {w[:2] for w in _LEX}


def _path(s: str, words: bool) -> list[tuple[int, int, tuple[Syllable, ...]]] | None:
    """The cheapest division of a run of Thai letters: (start, end, syllables) of every word, or syllable outside the list."""
    n = len(s)
    best: list = [None] * (n + 1)
    best[0] = (0.0, 0, None)
    for i in range(n):
        if best[i] is None:
            continue
        cost = best[i][0]

        def put(e, ys, c):
            if best[e] is None or cost + c < best[e][0] - 1e-9:
                best[e] = (cost + c, i, ys)
        if s[i] in CONS or s[i] in BEFORE:
            for e, ys, c in _syllables(s, i):
                put(e, tuple(ys), c)
            if words and s[i:i + 2] in _HEADS:
                for e in range(min(n, i + _LONGEST), i, -1):
                    w = s[i:e]
                    if w in _LEX and (e == n or s[e] not in MARKS and s[e] not in TONE_MARKS and s[e] != SILENT):
                        ys = _spelled(_LEX[w] or w)
                        if ys:
                            put(e, ys, 0.6 + 0.35 * len(ys))
        if best[i + 1] is None:                                 # a stray sign is stepped over
            put(i + 1, (), 6.0)
    out, e = [], n
    while e:
        c, i, ys = best[e]
        if ys:
            out.append((i, e, ys))
        e = i
    return out[::-1]


def divide(text: str) -> list[tuple[int, int, tuple[Syllable, ...]]]:
    """Words of a run of Thai letters as (start, end, syllables)."""
    return _path(text, True)


def tones(text: str) -> list[tuple[str, str]]:
    """(IPA, tone) of every syllable of a Thai text: "mid", "low", "falling", "high" or "rising"."""
    return [(y.ipa, y.tone) for run in re.findall("[ก-ฮเ-ไะ-ฺ็-์]+", text.replace("เเ", "แ").replace("ํา", "ำ")) for _, _, ys in divide(run) for y in ys]


# letters by name, for abbreviations and names in Latin letters
LETTER = dict(zip("abcdefghijklmnopqrstuvwxyz", (
    "เอ บี ซี ดี อี เอฟ จี เอช ไอ เจ เค แอล เอ็ม เอ็น โอ พี คิว อาร์ เอส ที ยู วี ดับเบิลยู เอ็กซ์ วาย แซด").split()))
LATIN = (("sh", "t͡ɕʰ"), ("ch", "t͡ɕʰ"), ("th", "t"), ("ph", "f"), ("ck", "k"), ("ee", "iː"), ("oo", "uː"), ("ou", "aw"), ("ai", "eː"),
         ("ay", "eː"), ("er", "ɤː"), ("qu", "kʰw"), ("a", "aː"), ("b", "b"), ("c", "k"), ("d", "d"), ("e", "e"), ("f", "f"), ("g", "k"),
         ("h", "h"), ("i", "i"), ("j", "t͡ɕ"), ("k", "k"), ("l", "l"), ("m", "m"), ("n", "n"), ("o", "ɔː"), ("p", "p"), ("q", "k"), ("r", "r"),
         ("s", "s"), ("t", "t"), ("u", "a"), ("v", "w"), ("w", "w"), ("x", "k̚s"), ("y", "iː"), ("z", "s"))


# How else the speech model writes a sound. "=": the same sound in a broader notation. "~": a neighbour it writes even for
# native speakers, above all short vowels for long ones: taken as a poor match, not as a wrong sound.
NOTATION = {
    "k̚": "=k", "t̚": "=t", "p̚": "=p", "t͡ɕʰ": "=t͡ʃʰ =ʃ =ɕ", "t͡ɕ": "=t͡ʃ =t͡s", "kʰ": "=k͡h =k͡x =x", "tʰ": "=t͡h", "pʰ": "=p͡h", "r": "=ɾ",
    "aː": "~a", "iː": "~i", "uː": "~u", "eː": "~e", "oː": "~o", "ɛː": "~ɛ", "ɔː": "~ɔ", "ɯː": "=ɨː =yː ~ɯ ~ɨ ~y", "ɯ": "=ɨ =y",
    "ɤː": "=əː =ə =œ =ø ~ɤ", "ɤ": "=ə =œ", "iə": "=i͡a =i͡ɛ =ijə =ija =ijɛ =ijo", "uə": "=u͡a =u͡o =uwə =uwa =wa =wo ~o",
    "ɯə": "=ɯ͡a =ɨ͡ə =y͡a =y͡ə =ija =uja =ujə =yjə ~ə ~œ",
}
WEIGHT = {"=": 0.0, "~": -1.5}


class ThaiG2P(RuleG2P):
    lang = "th"

    def _word(self, *args):
        w = super()._word(*args)
        for p in w.phones if w else ():
            for q in (p.ipa, *(a for a, _ in p.alts)):
                for x in NOTATION.get(q.replace("tɕ", "t͡ɕ"), "").split():
                    p.add_alt(x[1:].replace("͡", ""), WEIGHT[x[0]])
        return w

    decimal_comma = False
    SHORT = {"กม": "กิโลเมตร", "ซม": "เซนติเมตร", "มม": "มิลลิเมตร", "กก": "กิโลกรัม"}
    DOTTED = {"ค.ศ.": "คริสต์ศักราช", "พ.ศ.": "พุทธศักราช", "ดร.": "ด็อกเตอร์", "น.": "นาฬิกา", "ก.ม.": "กิโลเมตร", "กม.": "กิโลเมตร", "ซม.": "เซนติเมตร",
              "ม.": "เมตร", "กก.": "กิโลกรัม", "ก.": "กรัม", "ชม.": "ชั่วโมง", "ตร.": "ตาราง", "นพ.": "นายแพทย์", "ส.ส.": "สอสอ", "รร.": "โรงเรียน", "จ.": "จังหวัด",
              "อ.": "อำเภอ", "ต.": "ตำบล", "ถ.": "ถนน", "พ.ร.บ.": "พระราชบัญญัติ", "กทม.": "กรุงเทพมหานคร",
              **{a: b for a, b in zip("ม.ค. ก.พ. มี.ค. เม.ย. พ.ค. มิ.ย. ก.ค. ส.ค. ก.ย. ต.ค. พ.ย. ธ.ค.".split(),
                                      "มกราคม กุมภาพันธ์ มีนาคม เมษายน พฤษภาคม มิถุนายน กรกฎาคม สิงหาคม กันยายน ตุลาคม พฤศจิกายน ธันวาคม".split())}}
    _dotted = re.compile("|".join(re.escape(a) for a in sorted(DOTTED, key=len, reverse=True) if a.count(".") > 1) + "|(?<![ก-๛.])(?:" +
                         "|".join(re.escape(a) for a in sorted(DOTTED, key=len, reverse=True) if a.count(".") == 1) + ")")

    def number(self, digits):
        return super().number(digits) if re.fullmatch(r"[0-9๐-๙.,\s]+", digits) else None

    def _tokens(self, text):
        out, at = [], 0
        for m in self._dotted.finditer(text):                   # ค.ศ., 5 กม.
            out += self._plain(text, at, m.start())
            out.append((m.group(), m.span(), [self.DOTTED[m.group()]]))
            at = m.end()
        return out + self._plain(text, at, len(text))

    def _plain(self, text, start, stop):
        out = []
        # the text around is kept, so that places in it stay the same
        for t, (a, b), parts in super()._tokens(" " * start + text[start:stop]) if start < stop else ():
            if parts is None or not ("ก" <= t[0] <= "๛") or t in self.SHORT or parts != [t.lower()]:
                if t.isascii() and t.isalpha() and t.isupper() and len(t) < 6:
                    parts = [LETTER[c] for c in t.lower()]
                out.append((t, (a, b), parts))
                continue
            for m in re.finditer("ๆ|[^ๆฯ]+", t):
                if m.group() == "ๆ":                            # the word before is said twice
                    if out and out[-1][2]:
                        out.append(("ๆ", (a + m.start(), a + m.end()), out[-1][2]))
                    continue
                run, at = [], []
                for k, c in enumerate(m.group()):               # แ typed as two เ, ำ as two signs
                    if c == "เ" and run and run[-1] == "เ":
                        run[-1] = "แ"
                    elif c == "า" and run and run[-1] == "ํ":
                        run[-1] = "ำ"
                    else:
                        run.append(c)
                        at.append(a + m.start() + k)
                at.append(a + m.end())
                for i, e, ys in divide("".join(run)):
                    out.append((text[at[i]:at[e]], (at[i], at[e]), ["\0" + "|".join(y.ipa for y in ys)]))
        return out

    def say(self, word, before="", after=""):
        if word[0] == "\0":
            ys = word[1:].split("|")
        elif "ก" <= word[0] <= "๛":
            ys = [y.ipa for _, _, w in divide(word) for y in w]
        else:
            out, i = "", 0
            word = re.sub("[^a-z']", "", unicodedata.normalize("NFD", word))
            while i < len(word):
                a, b = next(((a, b) for a, b in LATIN if word.startswith(a, i)), (word[i], ""))
                out, i = out + b, i + len(a)
            return out
        return self.ways(ys)

    @staticmethod
    def ways(ys: list[str]) -> list[str]:
        first = "".join(ys).replace("ʔ", "(ʔ)")
        other = re.sub("(?<=[kptʰ])[rl]", "", first)            # clusters lose their r or l in easy speech
        return [first, first.replace("r", "l"), other]


def build() -> ThaiG2P:
    return ThaiG2P()
