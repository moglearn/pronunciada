"""Standard Ukrainian, read by rule.

The rules write a word in plain phonetic symbols first (ʃ, tʃ, ɦ, ɪ, ʲ for a soft consonant), one per
sound with a space between, because assimilation is easiest to state there. SOUND then gives each of
them the symbols the speech model uses, the usual one first.

Voiced consonants stay voiced at the end of a word. Stress is not written in Ukrainian and does not
change the sounds much; the model, which hears unstressed о as a or u and е as ɨ or a, gets those too.

The Bulgarian and Croatian modules share what is not about Ukrainian here: `foreign` (names in Latin
letters, the English way) and SlavicG2P (ordinal and Roman numbers, abbreviations spelled out).
"""
from __future__ import annotations

import re
import unicodedata

from . import _count
from ._pl_counted import codes
from ._rules import RuleG2P, cyrillic, shouted
from ._uk_counted import counting

CONSONANTS = {"б": "b", "в": "v", "г": "ɦ", "ґ": "g", "д": "d", "ж": "ʒ", "з": "z", "й": "j", "к": "k", "л": "l", "м": "m",
              "н": "n", "п": "p", "р": "r", "с": "s", "т": "t", "ф": "f", "х": "x", "ц": "ts", "ч": "tʃ", "ш": "ʃ",
              "щ": "ʃtʃ"}
VOWELS = {"а": "a", "е": "ɛ", "є": "ɛ", "и": "ɪ", "і": "i", "ї": "i", "о": "ɔ", "у": "u", "ю": "u", "я": "a",
          "ы": "ɪ", "э": "ɛ", "ё": "ɔ"}
SOFTENED = {"t", "d", "s", "z", "ts", "dz", "n", "l", "r"}      # the consonants with a soft partner
VOICED = {"p": "b", "t": "d", "k": "g", "s": "z", "ʃ": "ʒ", "ts": "dz", "tʃ": "dʒ", "tʲ": "dʲ", "sʲ": "zʲ", "tsʲ": "dzʲ"}
VOICELESS = set("p t k s ʃ x ts tʃ f ʃtʃ tʲ sʲ tsʲ".split())
PLAIN_VOWELS = set("aäɛɪiɔuOE")

# plain symbol -> what the speech model writes for it, the usual one first; "-": may be missing. An entry
# "x y" is for x before y, where y is a plain symbol, V a vowel, T a voiceless consonant or # the end.
SOUND = {
    "a": "ɑ a", "ä": "ɑ a ɪ ɛ", "ɛ": "ɛ ɨ a ɑ", "ɪ": "ɨ ɛ", "i": "i ɪ ɛ", "ɔ": "o u ʌ a", "u": "u ʊ", "O": "o ɔ ʌ", "E": "ɛ e ɨ",
    "ʃ": "ʂ ʃ", "ʒ": "ʐ ʒ", "tʃ": "ʈʂ tʃ tʂ", "dʒ": "ɖʐ dʒ dʐ", "ʃtʃ": "ʂʈʂ ʂ ʂts", "ʃtʃo": "ʂʈʂ ʂ ʂts s",
    "ɦ": "ɣ ɦ", "l": "ɭ l", "lʲ": "ɭʲ lʲ ɭ", "lʲ ä": "ɭʲ ɭʲj lʲ ɭ",
    "tʲ": "tsʲ tʲ ts", "dʲ": "dzʲ dʲ dz", "dʲ nʲ": "d dzʲ dʲ dz", "tsʲ": "tsʲ ts", "dzʲ": "dzʲ dz ts",
    "sʲ": "sʲ s", "zʲ": "zʲ z", "nʲ": "nʲ n nʲj", "rʲ": "rʲ r",
    "z T": "z s", "dz T": "d dz ts", "w": "w v u", "w T": "w f v", "w #": "w v f",
}
SOUND = {k: v.split() for k, v in SOUND.items()}

# д + з and д + ж across the edge of a prefix are two sounds
PREFIX_DZ = re.compile(r"^(?:не|по|спів|пере)?(?:ві|пі|на|пере|сере)(д)(?=[зж])(?!дзвон|дзвін|джерел)")

RULES = [(re.compile(a), b) for a, b in (
    # clusters that lose a sound
    (r"\bs t (?=n a d tsʲ|d ɛ sʲ)", "s "),                                  # шістнадцять, шістдесят
    (r"\bn t s t v", "n s t v"), (r"\bn t sʲ (?=k|tsʲ)", "nʲ sʲ "), (r"\bs t sʲ (?=k|tsʲ)", "sʲ "),
    # a hiss and a hush next to each other become one kind
    (r"\bʃ sʲ", "sʲ sʲ"), (r"\bʒ sʲ", "zʲ sʲ"), (r"\btʃ sʲ", "tsʲ sʲ"),
    (r"\bʃ tsʲ", "sʲ tsʲ"), (r"\bʒ tsʲ", "zʲ tsʲ"), (r"\btʃ tsʲ", "tsʲ tsʲ"),
    (r"\b[sz] ʃ(?!t)", "ʃ ʃ"), (r"\bz ʒ", "ʒ ʒ"), (r"\bs tʃ", "ʃtʃ"), (r"\bz tʃ", "ʒ tʃ"), (r"\bz dʒ", "ʒ dʒ"),
    # т and д before a hiss or a hush
    (r"\btʲ? sʲ a $", "tsʲ tsʲ a "), (r"\btʲ? (sʲ?)(?= )", r"t\1"), (r"\bt (tsʲ?)(?= )", r"\1 \1"), (r"\bt t?ʃ(?!t)", "tʃ tʃ"),
    (r"\bd (?=sʲ? |tsʲ? |z )", "dz "), (r"\bd (?=t?ʃ |ʒ )", "dʒ "),
)]
VOICING = re.compile(r"\b(p|tʲ?|k|sʲ?|ʃ|tsʲ?|tʃ) (?=(?:b|dʲ?|g|zʲ?|ʒ|dzʲ?|dʒ|ɦ) )")
SOFTENING = re.compile(r"\b(s|z|ts|dz|t|d|n) (?=(?:t|d|n|s|z|ts|dz)ʲ )|\b(s|z|ts|dz) (?=lʲ )")
# г before a voiceless consonant is х in these stems only
H_TO_X = re.compile(r"^((?:по|на|за|не|най|якнай|об|до|пере)*(?:ле|во|ді?о|ні|кі))г(?=[ктш])")

# words of one syllable that lean on the next or the last one
UNSTRESSED = set("до по про о об од не ні же би б це де то що щоб але та те се ще є чи хоч для без при".split())
WORDS = {"з": ("z ",), "із": ("i z ",), "й": ("j ", "i "), "у": ("u ", "w ")}

# ---- names in Latin letters. Neutral symbols: h, w, θ and ð are fitted to the language by its own table.
NAMES = dict(p.split("=") for p in (
    "the=ð ɛ|of=ɔ v|and=ɛ n d|new=n j u|york=j ɔ r k|one=v a n|two=t u|you=j u|your=j ɔ r|my=m a j|to=t u|do=d u|"
    "apple=ɛ p l|google=g u g l|iphone=a j f ɔ n|ipad=a j p ɛ d|ipod=a j p ɔ d|ebay=i b ɛ j|wi=v a j|fi=f a j|wifi=v a j f a j|"
    "youtube=j u t u b|facebook=f ɛ j s b u k|microsoft=m a j k r ɔ s ɔ f t|amazon=a m a z ɔ n|skype=s k a j p|"
    "windows=w i n d ɔ w s|linux=l i n u k s|online=ɔ n l a j n|office=ɔ f i s|live=l a j v|love=l a v|life=l a j f|"
    "united=j u n a j t i d|states=s t ɛ j t s|science=s a j ɛ n s|nature=n ɛ j tʃ ɛ r|university=j u n i v ɛ r s i t i|"
    "journal=dʒ ɔ r n a l|group=g r u p|virgin=v ɛ r dʒ i n|beauty=b j u t i|air=ɛ r|house=h a u s|white=v a j t|"
    "black=b l ɛ k|times=t a j m z|time=t a j m|island=a j l ɛ n d|street=s t r i t|saint=s ɛ j n t|michael=m a j k l|"
    "george=dʒ ɔ r dʒ|charles=tʃ a r l z|james=dʒ ɛ j m z|william=v i l j a m|washington=v ɔ ʃ i n g t ɔ n|"
    "deutsche=d ɔ j tʃ ɛ|berliner=b ɛ r l i n ɛ r|audi=a u d i|le=l ɛ|la=l a|de=d ɛ|du=d j u|cirque=s i r k|soleil=s ɔ l ɛ j|"
    "guardian=g a r d i a n|service=s ɛ r v i s|music=m j u z i k|movie=m u v i|euro=ɛ v r ɔ|covid=k ɔ v i d|"
    "influenza=i n f l u ɛ n z a|people=p i p l|world=v ɔ r l d|star=s t a r|show=ʃ ɔ w|news=n j u z|reading=r i d i n g"
).split("|"))
CONTINENTAL = dict(zip("abcdefghijklmnopqrstuvwxyz", "a b k d ɛ f g h i dʒ k l m n ɔ p k r s t u v v ks i z".split()))
_C = "[bcdfghjklmnpqrstvwxz]"
ENGLISH = [(re.compile(a), b.split()) for a, b in (
    ("tion$", "ʃ ɛ n"), ("sch", "ʃ"), ("tch", "tʃ"), ("sh", "ʃ"), ("ch(?=[rl])", "k"), ("ch", "tʃ"), ("ph", "f"), ("th", "θ"),
    ("(?<=[aeiou])gh(?=t|$)", ""), ("^kn", "n"), ("^wr", "r"), ("wh", "w"), ("ck", "k"), ("qu", "k v"), ("dg(?=e)", "dʒ"),
    ("cc(?=[ei])", "k s"), ("([bcdfgklmnprstvz])(?=\\1)", ""), ("c(?=[eiy])", "s"), ("c", "k"), ("^x", "z"), ("x", "k s"),
    ("j", "dʒ"), ("g(?=e$|y$)", "dʒ"), ("y(?=[aeou])", "j"),
    ("igh", "a j"), ("eigh", "ɛ j"), (f"a(?={_C}e$)", "ɛ j"), (f"i(?={_C}e$)", "a j"), (f"o(?={_C}e$)", "ɔ w"),
    (f"u(?={_C}e$)", "j u"), (f"(?<={_C})e$", ""), ("ee|ea", "i"), ("oo|ou", "u"), ("ai|ay|ey", "ɛ j"), ("oa", "ɔ"), ("au|aw", "ɔ"),
    ("ow", "ɔ w"), ("oi|oy", "ɔ j"), ("ew", "j u"), ("ie", "i"), ("y$", "i"), ("y", "i"), (f"^a(?={_C}{{2}})", "ɛ"),
    (f"^u(?={_C}{{2}})", "a"), ("a", "a"), ("e", "ɛ"), ("i", "i"), ("o", "ɔ"), ("u", "u"), ("h", "h"), ("([bdfgklmnprstvwz])", "\\1"),
)]
# the names of the letters, for abbreviations that are spelled out
LATIN_LETTERS = dict(zip("abcdefghijklmnopqrstuvwxyz", (
    "ɛ j|b i|s i|d i|i|ɛ f|dʒ i|ɛ j tʃ|a j|dʒ ɛ j|k ɛ j|ɛ l|ɛ m|ɛ n|ɔ u|p i|k j u|a r|ɛ s|t i|j u|v i|d a b l j u|ɛ k s|v a j|z ɛ t").split("|")))


def foreign(word: str) -> list[str]:
    """A name in Latin letters: the English reading, then letter by letter."""
    w = "".join(c for c in unicodedata.normalize("NFD", word.lower().replace("ß", "ss")) if "a" <= c <= "z")
    if not w:
        return []
    plain_reading = " ".join(CONTINENTAL[c] for c in w).replace("ks", "k s") + " "
    for end in ("", "'s", "s"):
        stem = word.lower().replace("’", "'")
        if stem.endswith(end) and stem[:len(stem) - len(end)] in NAMES:
            return [NAMES[stem[:len(stem) - len(end)]] + (" s " if end else " ")]
    if len(w) == 1 or not re.search("[aeiouy]", w):
        return [" ".join(LATIN_LETTERS[c] for c in w) + " "]
    out, i = [], 0
    while i < len(w):
        for rx, to in ENGLISH:
            m = rx.match(w, i)
            if m:
                out += [m[1]] if to == ["\\1"] else to
                i = m.end()
                break
        else:
            i += 1
    return [" ".join(out) + " ", plain_reading]


FOREIGN = {"h": "ɦ", "w": "w", "θ": "s", "ð": "z"}
LETTERS = dict(zip("абвгґдеєжзиіїйклмнопрстуфхцчшщюя",
                   "а бе ве ге ґе де е є же зе и і ї йот ка ел ем ен о пе ер ес те у еф ха це че ша ща ю я".split()))


def plain(word: str) -> str:
    """One word as plain symbols with a space after each: "сніг" -> "s nʲ i ɦ "."""
    w = H_TO_X.sub(r"\1х", word)
    m = PREFIX_DZ.match(w)
    cut = m.start(1) if m else -1
    out, i, n = [], 0, len(w)
    while i < n:
        c, nxt = w[i], w[i + 1:i + 2]
        if c in VOWELS:
            if c in "єїюяё" and (i == 0 or w[i - 1] not in CONSONANTS):
                out.append("j")
            elif c in "єіюяё" and out:
                if out[-1] in SOFTENED:
                    out[-1] += "ʲ"
                elif c != "і" and out[-1] not in ("ʃ", "ʒ", "tʃ", "dʒ", "ʃtʃ", "j"):
                    out.append("j")
            out.append(VOWELS[c])
        elif c in CONSONANTS:
            if c == "д" and nxt and nxt in "зж" and i != cut:
                out.append("dz" if nxt == "з" else "dʒ")
                i += 1
            else:
                out.append(CONSONANTS[c])
        elif c == "ь" and out and out[-1] in SOFTENED:
            out[-1] += "ʲ"
        i += 1
    return " ".join(out) + " " if out else ""


def assimilated(s: str) -> str:
    for rx, to in RULES:
        s = rx.sub(to, s)
    s = VOICING.sub(lambda m: VOICED[m[1]] + " ", s)
    for _ in range(2):
        s = SOFTENING.sub(lambda m: (m[1] or m[2]) + "ʲ ", s)
    s = re.sub(r"\bv (?![aɛɪiɔuj])", "w ", s)            # в is a consonant only before a vowel, elsewhere a glide
    s = re.sub(r"^ʃtʃ (?=ɔ )", "ʃtʃo ", s)                 # що, щоб, щодо: often said in haste
    return re.sub(r"(?<=[ʲj] )a ", "ä ", s)              # я, which the model hears as ɪ where it is not stressed


AFFRICATE = re.compile("(?<=[tdʈɖʂʃ])(?=[szʂʐʃʒɕʑʈt])")


def sounds(plain_symbols: str, table: dict[str, list[str]]) -> list[str]:
    """Plain symbols -> up to four strings in the model's symbols; string k takes every sound's k-th way.

    "s/z" is a sound said either way."""
    p = plain_symbols.split() + ["#"]
    rows = []
    for x, y in zip(p, p[1:]):
        kind = "V" if y in PLAIN_VOWELS else "T" if y in VOICELESS else ""
        ways = [table.get(f"{v} {y}") or table.get(f"{v} {kind}") or table.get(v) or [v] for v in x.split("/")]
        rows.append(ways[0] if len(ways) == 1 else [w[k] for k in range(4) for w in ways if k < len(w)][:4])
    n = max(map(len, rows), default=0)
    return ["".join(AFFRICATE.sub("͡", r[k] if k < len(r) else r[0]).replace("-", "") for r in rows) for k in range(n)]


ROMAN = re.compile("(?=[XVI]{2,}$|[XV]$)X{0,3}(IX|IV|V?I{0,3})$")


CYRILLIC_ROMAN = str.maketrans("ІХ", "IX")


class SlavicG2P(RuleG2P):
    """Ordinal numbers, Roman numbers and abbreviations that are spelled out."""
    LETTERS: dict[str, str] = {}            # letter -> its name
    AS_WORD: frozenset[str] = frozenset()   # abbreviations of two or three letters that are read as words
    ORDINAL: dict[str, str] = {}            # last word of a cardinal -> stem of the ordinal
    ENDING: dict[str, str] = {}             # what is written after the hyphen ("15-ти") -> ending
    FOLLOWING: tuple[tuple[str, str, int], ...] = ()    # (pattern of the next word, ending, smallest number)
    CENTURY = ""                            # pattern of the word "century", which a Roman number goes before
    KING = ""                               # ending of a Roman number elsewhere (Людовик XIV)
    ORDINAL_DOT = False                     # "15." is an ordinal
    AGREE: tuple[tuple[str, str], ...] = ()  # corrections of a number in words (pattern, by)
    AGREE_NEXT: tuple[tuple[str, str], ...] = ()    # the same with the next word after it (два милиона, две хиляди)
    PER: dict[str, str] = {}                # a unit after "/" -> words
    UNIT_HYPHEN = False
    SPACED: frozenset[str] = frozenset()    # endings that are also taken after a hyphen with spaces around it ("16 - ти")

    def counted(self, n: int, ending: str) -> list[str] | None:
        """The words of "3-х" or "5-ти": a cardinal whose ending is written after the hyphen. None: an ordinal."""
        return None

    def agree(self, words: list[str]) -> list[str]:
        t = " ".join(words)
        for rx, by in self.AGREE:
            t = re.sub(rx, by, t)
        return t.split()

    def number(self, digits: str) -> list[str] | None:
        w = super().number(digits)
        return self.agree(w) if w else w

    def ordinal(self, n: int, ending: str) -> list[str]:
        words = self.agree(_count.count(n, self.lang)[0].split())
        stem = self.ORDINAL.get(words[-1])
        return words[:-1] + [self.inflect(stem, ending)] if stem else words

    def inflect(self, stem: str, ending: str) -> str:
        return stem + ending

    def spelled(self, t: str) -> list[str] | None:
        """"США" -> the names of its letters; None when it is read as a word (НАТО)."""
        w = t.lower()
        if w in self.AS_WORD or len(w) > 5 or (len(w) > 3 and not re.search("[^аеиіоуюяєїaeiou]{3}|^[^аеиіоуюяєїaeiou]+$", w)):
            return None
        return [self.LETTERS.get(c, c) for c in w]

    def _tokens(self, text: str):
        items, out, k = super()._tokens(text), [], 0
        while k < len(items):
            t, (a, b), parts = items[k]
            nxt = items[k + 1] if k + 1 < len(items) else ("", (len(text), 0), None)
            gap, follow = text[b:nxt[1][0]], (nxt[2] or [""])[0]
            roman = ROMAN.match(t) if t[:1] in "XVI" else None
            head, dash, tail = t.partition("-")
            if parts and t.isdigit() and len(t) < 7 or roman:
                n = sum({"X": 10, "V": 5, "I": 1}[c] for c in t) - 2 * ("IX" in t or "IV" in t) if roman else int(t)
                end = None
                if (gap in ("-", "–", "‑") or gap.strip() in ("-", "–", "‑") and nxt[0] in self.SPACED) and nxt[0].lower() in self.ENDING:
                    counted = self.counted(n, nxt[0].lower())
                    end, b, k = self.ENDING[nxt[0].lower()], nxt[1][1], k + 1
                    if counted:
                        out.append((text[a:b], (a, b), counted))
                        k += 1
                        continue
                elif not self.ORDINAL_DOT or gap.startswith("."):
                    end = next((e for rx, e, least in self.FOLLOWING if n >= least and re.match(rx, follow)), None)
                if roman and not re.match(self.CENTURY, follow):
                    end = self.KING if len(t) > 1 else None
                if end is not None:
                    parts = self.ordinal(n, end)
                else:
                    line = " ".join(parts)
                    for rx, by in self.AGREE_NEXT:
                        line = re.sub(rx, by, line + " " + follow).removesuffix(" " + follow)
                    parts = line.split()
            elif parts and len(head) > 1 and head.isalpha() and head.isupper() and not text.isupper() and (not dash or tail.islower()):
                sp = self.spelled(head)
                parts = sp + ([tail] if tail else []) if sp else parts
            elif text[a - 1:a] == "/" and t in self.PER:
                parts = self.PER[t].split()
            out.append((text[a:b], (a, b), parts))
            k += 1
        return out


class UkrainianG2P(SlavicG2P):
    lang = "uk"
    UNIT = {"км": "кілометрів", "м": "метрів", "см": "сантиметрів", "мм": "міліметрів", "кг": "кілограмів", "г": "грамів",
            "л": "літрів", "т": "тонн", "га": "гектарів", "год": "годин", "хв": "хвилин", "с": "секунд", "ст": "століття",
            "мг": "міліграмів", "мл": "мілілітрів"}
    PER = {"год": "на годину", "с": "на секунду", "хв": "на хвилину"}
    AGREE = ((r"\bдва (тисяч)", r"дві \1"), (r"\bодин тисяч(і|а)?\b", "одна тисяча"), (r"(?<!\S)(дві|три|чотири) тисяч\b", r"\1 тисячі"),
             (r"^тисяча мільйони$", "мільярд"), (r"(?<!\bдва)(?<!\bтри)(?<!чотири) мільйони\b", " мільйонів"))
    SHORT = {"р": "року", "рр": "років", "ст": "століття", "т": "так", "д": "далі", "п": "подібне", "зв": "званий",
             "н": "нашої", "е": "ери", "тис": "тисяч", "млн": "мільйонів", "млрд": "мільярдів", "грн": "гривень",
             "вул": "вулиця", "ім": "імені", "напр": "наприклад", "див": "дивись", "проф": "професор", "св": "святий",
             "кв": "квадратних", "ін": "інші", "обл": "область", "км": "кілометрів", "год": "годину"}
    WORDS = frozenset(SHORT) - {"рр", "тис", "млн", "млрд", "грн", "км", "год"}
    LETTERS = LETTERS
    CENTURY, KING = "столітт|століть", "ий"
    AS_WORD = frozenset({"нато", "снід", "віл", "зіл", "неп", "дот"})
    ORDINAL = dict(p.split("=") for p in (
        "один=перш два=друг дві=друг три=трет чотири=четверт п'ять=п'ят шість=шост сім=сьом вісім=восьм дев'ять=дев'ят "
        "десять=десят одинадцять=одинадцят дванадцять=дванадцят тринадцять=тринадцят чотирнадцять=чотирнадцят "
        "п'ятнадцять=п'ятнадцят шістнадцять=шістнадцят сімнадцять=сімнадцят вісімнадцять=вісімнадцят "
        "дев'ятнадцять=дев'ятнадцят двадцять=двадцят тридцять=тридцят сорок=сороков п'ятдесят=п'ятдесят "
        "шістдесят=шістдесят сімдесят=сімдесят вісімдесят=вісімдесят дев'яносто=дев'яност сто=сот п'ятсот=п'ятисот "
        "шістсот=шестисот сімсот=семисот вісімсот=восьмисот дев'ятсот=дев'ятисот тисяча=тисячн тисячі=тисячн").split())
    ENDING = {"й": "ий", "ий": "ий", "го": "ого", "ого": "ого", "му": "ому", "ому": "ому", "ті": "і", "і": "і", "х": "их", "их": "их",
              "ї": "ої", "ої": "ої", "а": "а", "та": "а", "у": "у", "ту": "у", "е": "е", "те": "е", "м": "им", "им": "им", "ми": "ими",
              "ша": "а", "ше": "е", "га": "а", "ге": "е", "ма": "а", "ме": "е", "я": "а", "є": "е", "ти": "ий"}
    SIGN = {"₴": "гривень", "+": "плюс", "=": "дорівнює", "&": "і", "×": "на"}

    def number(self, digits: str) -> list[str] | None:
        """3,980 is a thousand here too: three figures after the comma are hardly ever a part."""
        if re.fullmatch(r"1[.,]5", digits):
            return ["півтора"]
        return super().number(digits.replace(",", "") if re.fullmatch(r"[1-9]\d{0,2},\d{3}", digits) else digits)

    def _tokens(self, text: str):
        """The shared reading, then queens, spelled abbreviations and the forms of numbers."""
        text = cyrillic(text, "iaoyIAOY")
        shown = re.sub(r"\b[ІХVXI]{2,}\b", lambda m: m[0].translate(CYRILLIC_ROMAN), text)        # ІІ in Cyrillic letters
        out, shout = [], shouted(shown)
        for k, (t, span, parts) in enumerate(super()._tokens(shown)):
            queen = out and ROMAN.match(t) and re.search(r"(?:ет|ин|рі|ті)(а|и|і|я|ї)$", out[-1][0])       # Єлизавети II
            if queen and t in self.ROMANS and parts and parts[-1].endswith(("ий", "ій")):
                parts = self.ordinal(self.ROMANS[t], "а" if queen[1] in "ая" else "ій" if queen[1] == "і" else "ої")
            elif parts and re.fullmatch("[A-Z]{2,4}", t) and not (shout or ROMAN.match(t) or t.lower() in self.AS_NAME):         # USB
                parts = ["бе", "ем", "ве"] if t == "BMW" else list(t.lower())
            out.append((t, span, parts))
        return codes(counting(out, shown, self), shown, {c: c for c in LATIN_LETTERS}, "крапка", "ве ве ве")

    ROMANS = {r: n for n, r in enumerate("I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI".split(), 1)}
    SPACED = frozenset("ти го ого му ому х их й ий ої ма ме ша ше".split())
    AS_NAME = frozenset("nato nasa opec aids ram".split())

    def counted(self, n: int, ending: str) -> list[str] | None:
        """3-х: трьох, 54-х: п'ятдесяти чотирьох, 5-ти: п'яти (but 90-х: дев'яностих)."""
        tens = dict(zip(range(20, 100, 10), "двадцяти тридцяти сорока п'ятдесяти шістдесяти сімдесяти вісімдесяти дев'яноста".split()))
        ones = dict(enumerate("одного двох трьох чотирьох п'яти шести семи восьми дев'яти десяти одинадцяти дванадцяти тринадцяти "
                              "чотирнадцяти п'ятнадцяти шістнадцяти сімнадцяти вісімнадцяти дев'ятнадцяти".split(), 1))
        if n > 99 or n < 2 or not (ending == "ти" or ending == "х" and n % 10 in (2, 3, 4) and n not in (12, 13, 14)):
            return None
        return [ones[n]] if n in ones else [tens[n - n % 10]] + ([ones[n % 10]] if n % 10 else [])

    FOLLOWING = (("року$", "ого", 32), ("році$", "ому", 1), ("рік$", "ий", 100), ("столітті$", "ому", 1),
                 ("століття$", "ого", 1),
                 ("(січ|трав|лип|серп|верес|жовт|груд)ня$|(лютого|березня|квітня|червня|листопада)$", "ого", 1))

    def inflect(self, stem: str, ending: str) -> str:
        if stem == "трет":                                      # the one soft ordinal: третій, третього
            ending = {"ий": "ій", "ого": "ього", "ому": "ьому", "ої": "ьої", "а": "я", "у": "ю", "е": "є", "их": "іх",
                      "им": "ім", "ими": "іми"}.get(ending, ending)
        return stem + ending

    def ordinal(self, n: int, ending: str) -> list[str]:
        return ["двотисячн" + ending] if n == 2000 else super().ordinal(n, ending)

    def say(self, word: str, before: str = "", after: str = "") -> list[str]:
        w = re.sub("[’ʼ`´‘]", "'", word.replace("\u0301", ""))
        if w in WORDS:
            s = list(WORDS[w])
        elif re.search("[a-z]", w):
            s = [" ".join(FOREIGN.get(p, p) for p in x.split()) + " " for x in foreign(w)]
        else:
            t = assimilated("".join(plain(p) for p in re.split("[-‐‑]", w)))
            if w not in UNSTRESSED and sum(c in VOWELS for c in w) == 1:
                t = t.replace("ɔ ", "O ").replace("ɛ ", "E ")
            s = [t]
        return [x for y in s for x in sounds(y, SOUND)]


def build() -> UkrainianG2P:
    return UkrainianG2P()
