"""Common label space for scoring: TIMIT 61 phones and IPA (MFA or ZIPA spelling) -> folded ARPAbet classes."""
import re, unicodedata

SIL = {"h#", "pau", "epi", "sil", "sp", "spn", "", "<eps>"}
CLOS = {"bcl": "b", "dcl": "d", "gcl": "g", "pcl": "p", "tcl": "t", "kcl": "k"}
T61 = {"aa": "AA", "ao": "AA", "ae": "AE", "ah": "AH", "ax": "AH", "ax-h": "AH", "axr": "ER", "er": "ER", "aw": "AW",
       "ay": "AY", "eh": "EH", "ey": "EY", "ih": "IH", "ix": "IH", "iy": "IY", "ow": "OW", "oy": "OY", "uh": "UH",
       "uw": "UW", "ux": "UW", "b": "B", "d": "D", "g": "G", "p": "P", "t": "T", "k": "K", "dx": "DX", "nx": "N",
       "ch": "CH", "jh": "JH", "f": "F", "v": "V", "th": "TH", "dh": "DH", "s": "S", "z": "Z", "sh": "SH", "zh": "SH",
       "hh": "HH", "hv": "HH", "m": "M", "em": "M", "n": "N", "en": "N", "ng": "NG", "eng": "NG", "l": "L", "el": "L",
       "r": "R", "w": "W", "y": "Y", "q": None}
IPA = {"aj": "AY", "aɪ": "AY", "aw": "AW", "aʊ": "AW", "ej": "EY", "eɪ": "EY", "ow": "OW", "oʊ": "OW", "əw": "OW",
       "əʊ": "OW", "ɔj": "OY", "ɔɪ": "OY", "tʃ": "CH", "dʒ": "JH", "i": "IY", "ɪ": "IH", "e": "EY", "ɛ": "EH",
       "æ": "AE", "a": "AE", "ɑ": "AA", "ɒ": "AA", "ɔ": "AA", "o": "OW", "ʊ": "UH", "u": "UW", "ʉ": "UW", "ʌ": "AH",
       "ɐ": "AH", "ə": "AH", "ɚ": "ER", "ɝ": "ER", "ɜ": "ER", "əɹ": "ER", "ɜɹ": "ER", "m": "M", "ɱ": "M", "n": "N",
       "ɲ": "N", "ŋ": "NG", "l": "L", "ɫ": "L", "ʎ": "L", "ɹ": "R", "r": "R", "w": "W", "j": "Y", "h": "HH", "ç": "HH",
       "p": "P", "b": "B", "t": "T", "ʈ": "T", "d": "D", "ɖ": "D", "k": "K", "c": "K", "ɡ": "G", "g": "G", "ɟ": "G",
       "ɾ": "DX", "f": "F", "v": "V", "ʋ": "V", "θ": "TH", "ð": "DH", "s": "S", "z": "Z", "ʃ": "SH", "ʒ": "SH",
       "ʔ": None, "kp": "K", "ɡb": "G"}
VOW = {"AA", "AE", "AH", "ER", "AW", "AY", "EH", "EY", "IH", "IY", "OW", "OY", "UH", "UW"}
EQ = [{"T", "D", "DX"}, {"N", "DX"}]
STRIP = re.compile("[ʰʲʷː̩̪̃˞ˑ̯̥̬̊ˈˌ.]")

def ipa39(s):
    s = STRIP.sub("", unicodedata.normalize("NFD", s))
    s = unicodedata.normalize("NFC", s)
    if s in IPA: return IPA[s]
    if len(s) > 1 and s[0] in IPA: return IPA[s[0]]      # unknown cluster: its first sound
    return "?"

def timit_segments(phones):
    """[(start, end, label61)] -> [(start, end, class)] with closure + release joined and silence dropped."""
    out = []; i = 0
    while i < len(phones):
        a, e, l = phones[i]
        if l in SIL: i += 1; continue
        if l in CLOS:
            stop = CLOS[l]
            if i + 1 < len(phones) and phones[i + 1][2] in (stop, "ch" if stop == "t" else "", "jh" if stop == "d" else ""):
                out.append((a, phones[i + 1][1], T61[phones[i + 1][2]])); i += 2; continue
            out.append((a, e, T61[stop])); i += 1; continue
        c = T61.get(l, "?")
        if c is not None: out.append((a, e, c))
        i += 1
    return out

def compatible(a, b):
    if a == b: return 0.0
    if any(a in s and b in s for s in EQ): return 0.2
    if a in VOW and b in VOW: return 0.5
    return 1.0

def match(ref, hyp):
    """Edit-distance alignment of two class sequences; pairs (i, j) whose classes are equal, equivalent, or both vowels."""
    n, m = len(ref), len(hyp)
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1): D[i][0] = i
    for j in range(1, m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + 2 * compatible(ref[i - 1], hyp[j - 1]))
    pairs = []; i, j = n, m
    while i and j:
        c = compatible(ref[i - 1], hyp[j - 1])
        if abs(D[i][j] - (D[i - 1][j - 1] + 2 * c)) < 1e-9:
            if c < 1.0: pairs.append((i - 1, j - 1))
            i -= 1; j -= 1
        elif abs(D[i][j] - (D[i - 1][j] + 1)) < 1e-9: i -= 1
        else: j -= 1
    return pairs[::-1]

_V = set("aeiouyæøœɐɑɒɔəɛɜɞɤɨɪɯɵʉʊʌʏɚɝäãõẽ")
def coarse(s):
    """Language-neutral class for lining up two phone strings: every vowel (or syllabic sound) is V, a consonant is its bare symbol."""
    d = unicodedata.normalize("NFD", s)
    if "̩" in d: return "V"
    b = unicodedata.normalize("NFC", STRIP.sub("", d)).replace("g", "ɡ")
    if not b: return "?"
    if b[0] in _V: return "V"
    return b
