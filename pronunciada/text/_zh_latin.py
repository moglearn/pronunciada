"""Latin letters inside Mandarin text, said as Mandarin speakers say them: DNA [ti ən eɪ], iPhone [aɪ foʊn].

The letters have no agreed tones, so these syllables carry none. Foreign names are read by every speaker in their own
way and are left out, apart from a few brands that everybody says alike.
"""
from __future__ import annotations

import re

from ._cjk_common import Ph, Syl
from ._zh_ja_ko_latin import find
from .ipa import VOWELS

# syllables are divided by spaces, sounds by "-"; after "/" what is said as well
LETTERS = {k: v.replace("_", " ") for k, v in (x.split("=") for x in """
A=eɪ B=p-i C=s/ɕ-i/eɪ D=t-i E=i F=ɛ/aɪ-f/fu G=tɕ/dʒ-i H=eɪ-tɕʰ/tʃʰ/ʈʂʰ/tɕʰy I=aɪ J=tɕ/ʈʂ/dʒ-eɪ K=kʰ-eɪ L=ɛ/aɪ-l/loʊ/oʊ M=ɛ/aɪ-m/mu N=ə/ɛ-n
O=oʊ P=pʰ-i Q=kʰ-j-oʊ/u R=ɑ-ɻ/ɹ/0 S=ɛ/aɪ-s/sɯ T=tʰ-i U=y/j-oʊ/u V=w/v-eɪ/i W=t-a/ɑ/ʌ_p/b-u/ə_l-j-oʊ/u X=ɛ/aɪ-k/kʰ/kʰɤ-s/sɯ Y=w-aɪ Z=ts/dz/z-eɪ/i/ɛ
""".split())}
NAMES = {k: v.replace("_", " ") for k, v in (x.split("=") for x in """
iphone=aɪ_f-oʊ/ɤ/ə/ʊ-n/ŋ google=k-u/oʊ_k-oʊ/ɤ/ə/u-l/0 youtube=y/j-oʊ/u_tʰ-u-p/b/pu facebook=f-eɪ-s/sɯ_p/b-u/ʊ-k/kʰ/kʰɤ skype=s/sɯ-k-aɪ-p/pʰ/pu
ebay=i_p/b-eɪ twitter=tʰ-w-i_tʰ/t-ɤ/ə tiktok=tʰ-i-k/0_tʰ-ɔ/oʊ/ɑ-k/0 windows=w-ə/i-n_t-oʊ-s/sɯ/z wifi=w-aɪ_f-aɪ wi-fi=w-aɪ_f-aɪ email=i_m-eɪ/ɛ-l/ɻ/0
e-mail=i_m-eɪ/ɛ-l/ɻ/0 nasa=n-a_s-a covid=kʰ-oʊ_v/w-i-t/d/tɤ
""".split())}

# one letter alone is read where the words around it show what it is: A 地, X 光, 维生素 C, A4, 5G
_AFTER = re.compile("[\"'”’」』》]? ?(?:[型级組组班股座栋棟区區楼樓口轮輪队隊罩盘盤超歌恤光射环環地牌键鍵级級]|[-–]?\\d)")
_BEFORE = re.compile("(?:维生素|維生素|维他命|維他命|字母|[0-9])[\"'“‘「『《]?$|(?:维生素|維生素|维他命|維他命|字母) [\"'“‘「『《]?$")


def _syllables(word: str, sounds: str) -> list[Syl]:
    out = []
    for part in sounds.split(" "):
        phones = []
        for x in part.split("-"):
            first, *others = x.split("/")
            p = Ph(first, nucleus=first[0] in VOWELS and not any(q.nucleus for q in phones))
            for o in others:
                p.alt("" if o == "0" else o, -0.5)
            phones.append(p)
        out.append(Syl(text=word if not out else "", phones=phones))
    return out


def readings(text: str) -> list[tuple[int, int, list[Syl]]]:
    """(start, end, syllables) of the Latin words that are read."""
    out = []
    for x in find(text, NAMES):
        if x.kind == "name":
            out.append((x.start, x.end, _syllables(x.word, NAMES[x.word.lower()])))
        elif x.kind == "letters" and "&" not in x.word:
            if len(x.word) == 1 and not _AFTER.match(text, x.end) and not _BEFORE.search(text[:x.start]):
                continue
            out.append((x.start, x.end, [s for c in x.word if c != "-" for s in _syllables(c, LETTERS[c.upper()])]))
    return out
