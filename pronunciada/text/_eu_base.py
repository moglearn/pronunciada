"""Common G2P driver for the European front-ends. A language module subclasses EuG2P and fills
in: lexicon name, onsets, number settings, letter names, symbol words, abbreviations, and the
hooks `rewrite` (ZIPA convention fixes on a word's phones), `oov` (rules / LTS) and
`connected` (cross-word optional processes)."""
from __future__ import annotations

import functools
import re
import unicodedata

from ..types import Reference
from . import _eu_common as C
from ._eu_lts import LTS, StressModel
from .base import G2P


def roman_value(s: str) -> int:
    """I to XXXIX as a number, 0 when the letters are not a well-formed Roman numeral."""
    m = re.fullmatch(r"(X{0,3})(IX|IV|V?I{0,3})", s)
    if not m or not s:
        return 0
    small = {"IX": 9, "IV": 4}.get(m.group(2))
    return 10 * len(m.group(1)) + (small if small is not None else 5 * m.group(2).count("V") + m.group(2).count("I"))


def primary_stress(pron: list[str]) -> int | None:
    """Index of the primary stress among a reading's vowels."""
    marks = [st for ipa, st in map(C.parse_phone, pron) if C.is_nucleus_ipa(ipa)]
    return marks.index(1) if 1 in marks else None

@functools.lru_cache(maxsize=1)
def _english():
    from .en import build
    return build()


FOREIGN = {"ł": "l", "ø": "o", "đ": "d", "ð": "d", "þ": "t", "ß": "ss", "æ": "e", "œ": "e", "ı": "i", "å": "o", "ə": "e"}


class EuG2P(G2P):
    lang = ""
    lex_name = ""
    use_lts = True
    decimal_comma = True
    thousand_space = True
    ordinals = ""
    num_lang = ""
    letters: dict[str, str] = {}       # letter -> spelled word(s) for acronyms
    symbols: dict[str, str] = {}       # symbol -> word(s)
    abbrev: dict[str, str] = {}        # lower-case abbreviation (no dot) -> expansion
    abbrev_num: frozenset[str] = frozenset()    # also ordinary words: short for something only before a number ("no. 5")
    abbrev_caps: frozenset[str] = frozenset()   # also ordinary words: short for something only in capitals (it "USA")
    after_num: dict[str, str] = {}     # unit letters read as a word after a number: fr "8 h" -> heures
    after_km: dict[str, str] = {}      # the h of km/h
    before_word: dict[tuple[str, str], str] = {}   # (abbreviation, next token) -> words: de "v. Chr." -> vor
    degrees: dict[str, str] = {}       # the letter after a degree sign
    times = ""                         # x or × between two numbers
    units: dict[str, str] = {}         # short units read in full after a number: "100 m"
    one: dict[str, str] = {}           # after 1: the word for 1 ("1": "un") and the singular of the unit
    cents = ""                         # what follows the currency in 5.50: "and {} cents"
    amount_of = ""                     # between a scale and the currency: 5 millones de dólares
    own: dict[str, str] = {}           # entries that go before the word list (its notation), and capitals said as a word
    roman: dict[str, tuple[str, ...]] = {}      # word next to a Roman numeral ("secolo") -> its readings from 1 up
    regnal: tuple[str, ...] = ()       # a Roman numeral after a name, from 1 up: Luis XIV
    regnal_single = "IV"               # one-letter numerals read that way (en: none, "Bill I think", "Malcolm X")
    optional_words: dict[str, str] = {}         # number words that may be left out: de "einhundert", hundert
    scales: frozenset[str] = frozenset()        # words that belong to the amount: "$2 million"
    onsets: frozenset = frozenset()
    default_stress: int | None = 0     # None for French
    stress_name = ""                   # suffix stress model file (without .tsv.gz)

    def __init__(self) -> None:
        self.lex, meta = C.load_lexicon(f"{self.lex_name}.tsv.gz") if self.lex_name else ({}, {})
        if not self.onsets and "onsets" in meta:
            self.onsets = C.parse_onsets(meta["onsets"])
        path = C.lex_path(f"{self.lang}_names.tsv")          # names and loanwords, before the word list
        self.names = {} if not path.exists() else dict(
            x.split("\t", 1) for x in path.read_text(encoding="utf-8").splitlines() if x and x[0] != "#")
        self.lts = None
        if self.use_lts and self.lex_name:
            with C.lex_path(f"{self.lex_name}_lts.tsv.gz").open("rb") as f:
                self.lts = LTS.load(f)
        self.stress_model = None
        if self.stress_name:
            with C.lex_path(f"{self.stress_name}.tsv.gz").open("rb") as f:
                self.stress_model = StressModel.load(f)
        # onsets come from the lexicon notation; add their ZIPA-convention rewrites
        extra = set()
        for o in self.onsets:
            r = tuple(C.parse_phone(x)[0] for x in self.rewrite(list(o), ""))
            if len(r) == len(o):
                extra.add(r)
        self.onsets = frozenset(self.onsets) | extra
        self.rx = C.make_token_re(self.thousand_space, self.ordinals)
        self._abbr_dot = frozenset(self.abbrev)
        self._number_words: set[str] = set()
        self._cache = functools.lru_cache(maxsize=50000)(self._pron_uncached)

    # ----------------------------------------------------------------- hooks
    def normalise_word(self, w: str) -> str:
        return unicodedata.normalize("NFC", C.fold_apos(w)).lower()

    def lookup(self, w: str) -> list[list[str]] | None:
        raw = self.own.get(w) or self.names.get(w) or self.lex.get(w)
        return C.split_prons(raw) if raw is not None else None

    loan: dict[str, str] = {}    # English sound -> sound(s) here, for English words the word list does not have
    loan_spelling: re.Pattern | None = None      # letters that mark a word as English

    def borrowed(self, w: str) -> list[str] | None:
        """An English word (Broadway, school) said with the sounds of this language, with stress digits, or None."""
        return None

    def oov(self, w: str) -> list[str]:
        return self.lts.predict(w) if self.lts else []

    native: str = ""             # accented letters the spelling rules know; "" reads every word as written
    foreign: dict[str, str] = {}  # letters of other languages, as this one would spell the sound

    def respell(self, w: str) -> str:
        """Yōko, Łódź, Björk: a letter the rules do not know becomes the nearest one, where it used to be dropped."""
        if not self.native or w.isascii():
            return w
        out = ""
        for ch in w:
            if ch.isascii() or ch in self.native or not unicodedata.name(ch, "").startswith("LATIN"):
                out += ch
            else:
                plain = "".join(c for c in unicodedata.normalize("NFD", ch) if not unicodedata.combining(c))
                out += self.foreign.get(ch) or FOREIGN.get(ch) or FOREIGN.get(plain, plain)
        return out

    def rewrite(self, phones: list[str], word: str) -> list[str]:
        """ZIPA-convention fixes on one word (phones carry stress digits)."""
        return phones

    def fix_stress(self, phones: list[str], word: str = "") -> list[str]:
        """Exactly one primary stress per word for rule/LTS output. With a suffix stress model
        (it, ru, pt) the model decides; otherwise keep the first predicted primary."""
        nuc = [i for i, p in enumerate(phones) if C.is_nucleus_ipa(C.parse_phone(p)[0])]
        if not nuc or self.default_stress is None:
            return phones
        if self.stress_model is not None:
            out = [C.parse_phone(p)[0] for p in phones]
            k = self.stress_model.predict(word, len(nuc))
            out[nuc[k]] += "1"
            return out
        prim = [i for i in nuc if phones[i].endswith("1")]
        out = list(phones)
        if not prim:
            i = nuc[0]
            out[i] = C.parse_phone(out[i])[0] + "1"
        for i in prim[1:]:
            out[i] = C.parse_phone(out[i])[0] + "2"
        return out

    def connected(self, words: list[C.W]) -> None:
        """Cross-word optional processes: add alts in place."""

    def word_alts(self, w: C.W, prons: list[list[str]]) -> None:
        """Homographs and second dictionary readings: as per-phone alts, also when one is longer."""
        if len(prons) > 1:
            a = [C.parse_phone(x)[0] for x in prons[1]]
            if len(a) == len(w.phones):
                for p, x in zip(w.phones, a):
                    if x != p.ipa and C.is_valid(x):
                        p.add_alt(x, C.P_MED)
            else:
                C.add_word_variant(w, a, C.P_MED)

    # ----------------------------------------------------------------- core
    def _pron_uncached(self, norm: str) -> tuple[tuple[tuple[str, ...], ...], bool, str]:
        """normalised word -> (prons (each a tuple of phone tokens), oov flag, how)."""
        prons = self.lookup(norm)
        if prons:
            return tuple(tuple(self.rewrite(p, norm)) for p in prons), False, "lex"
        plain = self.respell(norm)
        if plain != norm:
            return self._pron_uncached(plain)
        prons = self.lookup_compound(norm)
        if prons:
            return (tuple(self.rewrite(prons, norm)),), False, "compound"
        prons = self.lookup_inflected(norm)
        if prons:
            return (tuple(self.rewrite(prons, norm)),), False, "inflected"
        if len(norm) >= self.split_min_len or norm in self._number_words:
            prons = self.split_compound(norm)
            if prons:
                return (tuple(self.rewrite(prons, norm)),), False, "split"
        ph = self.borrowed(norm)
        if ph:
            return (tuple(self.rewrite(ph, norm)),), True, "english"
        ph = self.oov(norm)
        ph = [p for p in ph if p and C.is_valid(C.parse_phone(p)[0])]
        if not ph:
            return (), True, "none"
        return (tuple(self.rewrite(self.fix_stress(ph, norm), norm)),), True, "rules"

    def lookup_compound(self, w: str) -> list[str] | None:
        """Hyphenated / apostrophe pieces, all in the lexicon."""
        for sep in ("-", "'"):
            if sep in w:
                parts = [p for p in w.split(sep) if p]
                out: list[str] = []
                for p in parts:
                    r = self.lookup(p)
                    if not r:
                        return None
                    out.extend(r[0])
                return out
        return None

    # inflection fallback: word differs from a lexicon word only in its final vowel (it, pt ...)
    inflect_finals: tuple[str, ...] = ()
    split_min_len = 99           # DP compound splitting for OOV words at least this long (de)
    split_min_piece = 3
    split_links: tuple[str, ...] = ()

    def lookup_inflected(self, w: str) -> list[str] | None:
        for old, news in self.inflect_finals:
            if w.endswith(old) and len(w) > len(old) + 2:
                stem = w[: len(w) - len(old)]
                for new in news:
                    r = self.lookup(stem + new)
                    if r:
                        ph = list(r[0])
                        newp, oldp = self.inflect_phones.get(new), self.inflect_phones.get(old)
                        if newp is None or oldp is None:
                            continue
                        # c and g change sound before e and i: nemico, nemici
                        swap = self.soft_cg and stem[-1:] in ("c", "g") and (new[0] in "ei") != (old[0] in "ei")
                        n = len(newp)
                        tail = [C.parse_phone(x)[0] for x in ph[len(ph) - n:]] if n else []
                        if tail != newp:
                            continue
                        stem_ph = ph[: len(ph) - n]
                        if swap:
                            stem_ph = self.soften(stem, stem_ph, old[0] in "ei")
                            if stem_ph is None:
                                continue
                        if not any(C.is_nucleus_ipa(C.parse_phone(x)[0]) and x[-1] == "1" for x in stem_ph):
                            continue            # stress was on the replaced ending: unsafe
                        return stem_ph + list(oldp)
        return None

    inflect_phones: dict[str, list[str]] = {}
    soft_cg = False              # it: c, g and sc are soft before e and i, hard before a, o, u and h

    @staticmethod
    def soften(stem: str, ph: list[str], soft: bool) -> list[str] | None:
        """The stem's sounds with its last c / g / sc soft or hard (None: the sounds do not fit the letters)."""
        ipa = [C.parse_phone(x)[0] for x in ph]
        pairs = [(["s", "k"], ["ʃ"])] if stem.endswith("sc") else [(["k"], ["tʃ"])] if stem.endswith("c") else [(["g"], ["dʒ"])]
        for hard, sweet in pairs:
            a, b = (hard, sweet) if soft else (sweet, hard)
            if ipa[-len(a):] == a:
                return ph[:-len(a)] + b
        return None

    def split_compound(self, w: str) -> list[str] | None:
        """Min-pieces DP segmentation into lexicon words (optionally with linking letters);
        the last piece keeps primary stress, earlier pieces get secondary."""
        n = len(w)
        best: list = [None] * (n + 1)
        best[0] = (0, [])
        for i in range(n):
            if best[i] is None:
                continue
            for j in range(i + self.split_min_piece, n + 1):
                piece = w[i:j]
                if piece in self.lex:
                    cand = (best[i][0] + 1, best[i][1] + [piece])
                    if best[j] is None or cand[0] < best[j][0]:
                        best[j] = cand
                    for link in self.split_links:
                        k = j + len(link)
                        if k < n and w[j:k] == link:
                            cand2 = (best[i][0] + 1.1, best[i][1] + [piece, link])
                            if best[k] is None or cand2[0] < best[k][0]:
                                best[k] = cand2
        if best[n] is None or len(best[n][1]) < 2:
            return None
        out: list[str] = []
        pieces = best[n][1]
        for pi, piece in enumerate(pieces):
            if piece in self.split_links:
                out.extend(self.link_phones[piece])
                continue
            ph = self.lookup(piece)[0]
            if self.split_primary == "first":
                keep = all(pp in self.split_links for pp in pieces[:pi])
            else:
                keep = all(pp in self.split_links for pp in pieces[pi + 1:])
            for x in ph:
                ipa, st = C.parse_phone(x)
                if st == 1 and not keep:
                    st = 2
                out.append(ipa + ("" if st is None else str(st)))
        return out

    link_phones: dict[str, list[str]] = {}
    split_primary = "last"       # which compound piece keeps the primary stress

    def expand_token(self, tok: C.Tok, warnings: list[str]) -> list[str] | None:
        """Token -> list of normalised lexical items (None = drop)."""
        if tok.kind == "num":
            ws = C.number_words(tok, self.num_lang or self.lang, self.decimal_comma, warnings)
            if ws:
                ws = [self.normalise_word(x) for x in ws]
                self._number_words.update(x for x in ws if x not in self.lex)
            return ws
        if tok.kind == "sym":
            s = self.symbols.get(tok.text) or self.symbols.get(tok.text[-1])       # US$ like $
            return s.split() if s else None
        t = tok.text
        low = self.normalise_word(t.rstrip("."))
        if low in self.abbrev and (t.endswith(".") or low not in self.lex):
            return self.abbrev[low].split()
        if C.is_acronym(t) and (("." in t) or self.lookup(low) is None) and self.letters:
            return [self.letters.get(ch.lower(), ch.lower()) for ch in t.replace(".", "")]
        return [low.rstrip(".")]

    def build_word(self, tok: C.Tok, items: list[str], warnings: list[str]) -> C.W:
        phones_all: list[str] = []
        prons_first: list[list[str]] = []
        oov_any = False
        for it in items:
            for sub in it.split():
                prons, oov, _ = self._cache(sub)
                if not prons:
                    warnings.append(f"no_pron:{sub}")
                    continue
                if oov:
                    oov_any = True
                    warnings.append(f"oov:{sub}")
                phones_all.extend(prons[0])
                prons_first.append([list(p) for p in prons])
        w = C.word_from_prons(tok.text, tok.span, phones_all, self.onsets, default_stress=self.default_stress) \
            if phones_all else C.W(tok.text, tok.span)
        if tok.kind == "num" and self.optional_words:
            self._optional(w, items)
        w.norm = " ".join(items)
        w.oov = oov_any
        if len(prons_first) == 1 and len({primary_stress(p) for p in prons_first[0]} - {None}) > 1:
            w.info["free_stress"] = True                # a REcord, to reCORD: the text does not say which
        w.info["items"] = items
        if len(prons_first) == 1 and phones_all:
            self.word_alts(w, prons_first[0])
        return w

    def _optional(self, w: C.W, items: list[str]) -> None:
        """The sounds of a number word that is often left out may be missing."""
        for word, after in self.optional_words.items():      # written as one word: "einhundert"
            if items[0].startswith(tuple(word + x for x in after.split())):
                for p in w.phones[:len(self._cache(word)[0][0])]:
                    p.add_alt("", C.P_COMMON)
        at = 0
        for i, it in enumerate(items):
            n = sum(len(self._cache(s)[0][0]) for s in it.split() if self._cache(s)[0])
            if it in self.optional_words and i + 1 < len(items) and items[i + 1] in self.optional_words[it].split():
                for p in w.phones[at:at + n]:
                    p.add_alt("", C.P_COMMON)
            at += n

    def in_context(self, toks: list[C.Tok], text: str) -> dict[int, tuple[str, str]]:
        """Tokens whose reading depends on their neighbours: index -> (what to do, words)."""
        out: dict[int, tuple[str, str]] = {}
        low = [self.normalise_word(t.text.rstrip(".")) if t.kind == "word" else t.text for t in toks]
        num = [t.kind == "num" for t in toks]
        for i, t in enumerate(toks):
            nxt = low[i + 1] if i + 1 < len(toks) else ""
            near = i > 0 and not text[toks[i - 1].span[1]:t.span[0]].strip(C.GAP)
            if t.kind == "sym":
                if t.text[-1] in "$€£" and self.expand_token(t, []):
                    self._money(toks, text, low, num, i, near, out)
                elif t.text == "°" and nxt in self.degrees and t.span[1] == toks[i + 1].span[0]:      # 30 °C
                    out[i + 1] = ("say", self.degrees[nxt])
                elif t.text == "×" and self.times and 0 < i < len(toks) - 1 and num[i - 1] and num[i + 1]:
                    out[i] = ("say", self.times)
                continue
            if num[i] and t.text == "00" and i > 0 and num[i - 1] and text[toks[i - 1].span[1]:t.span[0]] == ":":
                out[i] = ("drop", "")                        # 11:00 is said without the zeros
            if t.kind != "word" or i in out:
                continue
            w = low[i]
            if (self.roman or self.regnal) and t.text.isupper() and not set(t.text) - set("IVX"):
                for k in (i - 1, i + 1):             # siglo XVIII, XV secolo, World War II
                    said = self.roman.get(low[k]) if 0 <= k < len(toks) else None
                    n = roman_value(t.text) if said else 0
                    if 0 < n <= len(said or ()):
                        out[i] = ("say", said[n - 1])
                        break
                if i not in out and self.regnal and i > 0 and text[toks[i - 1].span[1]:t.span[0]] == " ":
                    name, n = toks[i - 1].text, roman_value(t.text)         # Luis XIV, Elizabeth II
                    if name[:1].isupper() and name[1:].islower() and 0 < n <= len(self.regnal) \
                            and (len(t.text) > 1 or t.text in self.regnal_single):
                        out[i] = ("say", self.regnal[n - 1])
                if i in out:
                    continue
            if t.text.endswith(".") and f"{w}.{nxt}" in self.abbrev and len(w) == len(nxt) == 1 and toks[i + 1].text.endswith("."):
                out[i], out[i + 1] = ("say", self.abbrev[f"{w}.{nxt}"]), ("drop", "")      # "a. C." like "a.C."
            elif (w, nxt) in self.before_word:
                out[i] = ("say", self.before_word[w, nxt])
            elif w == "x" and self.times and near and num[i - 1] and nxt and num[i + 1]:
                out[i] = ("say", self.times)
            elif w in self.after_km and i > 0 and low[i - 1] in ("km", "км") and text[toks[i - 1].span[1]:t.span[0]] == "/":
                out[i] = ("say", self.after_km[w])
            elif w in self.after_num and near and num[i - 1]:
                out[i] = ("say", self.after_num[w])
            elif w in self.units and near and num[i - 1] and (w not in ("g", "m") or t.text.islower()):    # not 5G, 5 M
                unit = self.units[w]
                if nxt == "2" and t.span[1] == toks[i + 1].span[0] and w + "²" in self.units:         # km2
                    unit, out[i + 1] = self.units[w + "²"], ("drop", "")
                if toks[i - 1].text == "1" and self.one:
                    out[i - 1] = ("say", self.one.get("1", "1"))
                    unit = " ".join(self.one.get(x, x) for x in unit.split())
                out[i] = ("say", unit)
            elif w in self.abbrev_num and not (t.text.endswith(".") and nxt and num[i + 1]):
                out[i] = ("word", "")
            elif w in self.abbrev_caps:
                out[i] = ("say", self.abbrev[w]) if t.text.rstrip(".").isupper() else ("word", "")
        return out

    def _money(self, toks: list[C.Tok], text: str, low: list[str], num: list[bool], i: int, near: bool,
               out: dict[int, tuple[str, str]]) -> None:
        """A currency sign is said after the amount wherever it is written: $5, $2 million, 5.50 €."""
        name = " ".join(self.expand_token(toks[i], []) or [])
        first = i + 1 < len(toks) and num[i + 1] and not text[toks[i].span[1]:toks[i + 1].span[0]].strip(C.GAP)
        if near and num[i - 1]:
            k = i - 1
        elif first:
            k = i + 1
        elif low[i - 1] in self.scales and i > 0:              # 5 millions $
            out[i] = ("say", self._after_scale(low[i - 1], name))
            return
        else:
            return
        j = k
        while k > i and j + 1 < len(toks) and low[j + 1] in self.scales:
            j += 1
        m = re.fullmatch(r"(\d+)[.,](\d\d)", toks[k].text) if self.cents and j == k else None
        amount = self.expand_token(C.Tok(m.group(1), toks[k].span, "num"), []) if m else None
        whole = m.group(1) if m else toks[k].text
        if j == k and whole == "1" and self.one:
            amount, name = [self.one.get("1", "1")], " ".join(self.one.get(x, x) for x in name.split())
        if amount:
            c = self.expand_token(C.Tok(str(int(m.group(2))), toks[k].span, "num"), []) if m and int(m.group(2)) else None
            out[k] = ("say", " ".join(amount + [name] + ([self.cents.format(" ".join(c))] if c else [])))
            out[i] = ("drop", "")
        elif k > i:
            out[i], out[j] = ("drop", ""), ("add", self._after_scale(low[j], name) if j > k else name)

    def _after_scale(self, scale: str, name: str) -> str:
        """5 millones de dólares, but 5 mil dólares."""
        return name if scale in ("mil", "mille", "mila") else f"{self.amount_of} {name}".strip()

    def words(self, text: str, warnings: list[str]) -> list[C.W]:
        out: list[C.W] = []
        seen = bytearray(len(text))
        toks = C.tokenize(text, self.rx, self._abbr_dot)
        plan = self.in_context(toks, text)
        for k, tok in enumerate(toks):
            a, b = tok.span
            seen[a:b] = b"\x01" * (b - a)
            how = plan.get(k)
            if how is not None and how[0] == "drop":
                continue
            if how is not None and how[0] == "word":     # not an abbreviation here: the full stop ends the sentence
                t = tok.text.rstrip(".")
                tok = C.Tok(t, (a, a + len(t)), "word")
                items = [self.normalise_word(t)]
            elif how is not None and how[0] == "say":
                items = [self.normalise_word(x) for x in how[1].split()]
            else:
                items = self.expand_token(tok, warnings)
                if items and how is not None:            # "add": said after this token
                    items = items + [self.normalise_word(x) for x in how[1].split()]
            if not items:
                if tok.kind != "sym":
                    warnings.append(f"skipped:{tok.text}")
                continue
            n_warn = len(warnings)
            w = self.build_word(tok, items, warnings)
            if w.phones:
                out.append(w)
            elif len(warnings) == n_warn and tok.kind != "sym":
                warnings.append(f"skipped:{tok.text}")      # a word no sounds could be found for
        # letters the tokenizer never matched (another script: "NASA" in a Russian sentence) are not scored;
        # say so, as the Japanese / Korean / Mandarin front-ends do
        i, n = 0, len(text)
        while i < n:
            if not seen[i] and text[i].isalpha():
                j = i
                while j < n and not seen[j] and text[j].isalpha():
                    j += 1
                warnings.append(f"skipped:{text[i:j]}")
                i = j
            else:
                i += 1
        return out

    def __call__(self, text: str) -> Reference:
        warnings: list[str] = []
        ws = self.words(text, warnings)
        self.connected(ws)
        return C.assemble(self.lang, text, ws, warnings)
