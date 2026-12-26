"""Readings of English words the word list does not have, made from words it has: British spellings, regular
endings, prefixes, compounds and place names. Phones are in the notation of the word list (a stress digit on the
stressed vowels only)."""
from __future__ import annotations

import re
from collections.abc import Callable, Iterator

from . import _eu_common as C

Reading = list[str]
Rule = Callable[[Reading], "Reading | None"]

# British spelling -> American, tried one after the other on a word that is not listed
_BRITISH = [(re.compile(a), b) for a, b in (
    (r"is(?=(?:e|ed|es|er|ers|ing|able|ation|ations|ational|ationally)$)", "iz"),       # organised
    (r"ys(?=(?:e|ed|es|er|ers|ing)$)", "yz"),                                            # analysed
    (r"our(?=(?:s|ed|er|ers|ing|ings|able|ably|ful|fully|less|ites?|ists?|y|ly|ations?|heads?)?$)", "or"),   # colourful
    (r"our(?=(?:ed)?(?:bearer|bearers|blind|blindness|hood|hoods|front|master|side)$)", "or"),
    (r"([tb])re(?=[sd]?$)", r"\1er"), (r"([tb])ring$", r"\1ering"), (r"chre(?=s?$)", "cher"),        # centred
    (r"ll(?=(?:ed|ing|ings|er|ers|or|ors|ous|ery|ation|ations)$)", "l"),                 # councillor
    (r"(?<=[iao])l(?=(?:s|ments?)?$)", "ll"), (r"(?<=[iu])l(?=ful(?:ly|ness)?$)", "ll"),        # enrolment, skilful
    (r"ogue(?=s?$)", "og"), (r"ence(?=(?:s|d|less)?$)", "ense"), (r"mme(?=s?$)", "m"),    # defence, programme
    (r"^aero(?=drom|plan)", "air"), (r"ae(?![lr])(?=[a-z]{3})", "e"), (r"oe(?=[dst][a-z]{2})", "e"), (r"actis(?=(?:e|ed|es|er|ers|ing)$)", "actic"),
    (r"grey", "gray"), (r"cheque", "check"), (r"tyre", "tire"), (r"kerb", "curb"), (r"gaol", "jail"), (r"plough", "plow"),
    (r"(?<=m)ou(?=l[dt])", "o"), (r"sceptic", "skeptic"), (r"storey", "story"), (r"pyjama", "pajama"), (r"jeweller", "jewel"),
    (r"(?<=[ai])geing$", "ging"), (r"dgement", "dgment"), (r"eable(?=s?$)", "able"), (r"oeuv", "euv"), (r"lusc(?=s?$)", "lusk"),
    (r"artefact", "artifact"), (r"^enquir", "inquir"), (r"yogh", "yog"), (r"draught", "draft"), (r"sulph", "sulf"),
    (r"xion(?=s?$)", "ction"), (r"cosy", "cozy"))]


def american(w: str) -> list[str]:
    """The American spellings a British one may stand for."""
    out = [w]
    for rx, to in _BRITISH:
        out += [y for x in list(out) if (y := rx.sub(to, x)) not in out]
    return out[1:]


def _ipa(p: str) -> str:
    return C.parse_phone(p)[0]


def _ends(b: Reading, tail: str) -> bool:
    t = tail.split()
    return len(b) > len(t) and [_ipa(p) for p in b[-len(t):]] == t


def _second(b: Reading) -> Reading:
    """The main stress becomes a second one: another part of the word has it."""
    return [p[:-1] + "2" if p[-1] == "1" else p for p in b]


_VOICELESS, _SIBILANT = ("p", "t", "k", "f", "θ"), ("s", "z", "ʃ", "ʒ", "tʃ", "dʒ")


def plural(b: Reading) -> Reading:
    return b + (["ɪ", "z"] if _ipa(b[-1]) in _SIBILANT else ["s"] if _ipa(b[-1]) in _VOICELESS else ["z"])


def _es(b: Reading) -> Reading | None:
    return plural(b) if _ipa(b[-1]) in (*_SIBILANT, "oʊ") else None


def _ed(b: Reading) -> Reading:
    last = _ipa(b[-1])
    return b + (["ɪ", "d"] if last in ("t", "d") else ["t"] if last in (*_VOICELESS, "s", "ʃ", "tʃ") else ["d"])


def _plus(tail: str) -> Rule:
    return lambda b: b + tail.split()


def _ize(tail: str) -> Rule:
    """italic, italicize"""
    return lambda b: (b[:-1] + ["s"] if b[-1] == "k" else b) + tail.split()


def _swap(old: str, new: str, stress: bool = False) -> Rule:
    """The stem's last sounds are replaced; with `stress` the ending takes the main stress."""
    n = len(old.split())
    return lambda b: (_second(b[:-n]) if stress else b[:-n]) + new.split() if _ends(b, old) else None


def _ate(tail: str) -> Rule:
    """aggregate, aggregator: the verb's vowel, also when the list has the noun."""
    return lambda b: b[:-2] + ["eɪ" + (b[-2][-1] if b[-2][-1] in "12" else "2"), "t"] + tail.split() \
        if any(_ends(b, x + " t") for x in ("eɪ", "ə", "ɪ")) else None


def _ly(b: Reading) -> Reading:
    return (b if _ipa(b[-1]) == "l" else b + ["l"]) + ["i"]


def _ically(b: Reading) -> Reading | None:
    b = b[:-2] if _ends(b, "k ə l") else b
    return b + ["l", "i"] if _ipa(b[-1]) == "k" else None


def _or(tail: str) -> Rule:
    return lambda b: b + tail.split() if _ipa(b[-1]) == "t" else None


_SAME, _VERB = ("",), ("", "e", "2")         # what the stem has instead of the ending; "2": a doubled consonant (or ck)
# ending -> stem endings, sounds, least letters of the stem
ENDINGS: dict[str, tuple[tuple[str, ...], Rule, int]] = {
    "s": (_SAME, plural, 3), "es": (("e", ""), _es, 3), "ies": (("y",), _plus("z"), 2), "ed": (_VERB, _ed, 3), "ied": (("y",), _plus("d"), 2),
    "ing": (_VERB, _plus("ɪ ŋ"), 3), "ings": (_VERB, _plus("ɪ ŋ z"), 3), "er": (_VERB, _plus("ə˞"), 3), "ers": (_VERB, _plus("ə˞ z"), 3),
    "est": (_VERB, _plus("ə s t"), 3), "ier": (("y",), _plus("ə˞"), 2), "iers": (("y",), _plus("ə˞ z"), 2), "iest": (("y",), _plus("ə s t"), 2),
    "ly": (_SAME, _ly, 3), "lly": (("ll",), _ly, 2), "ily": (("y",), _swap("i", "ə l i"), 3), "ically": (("ic", "ical"), _ically, 2),
    "ably": (("able",), _swap("b ə l", "b l i"), 3), "ibly": (("ible",), _swap("b ə l", "b l i"), 3),
    "ability": (("able",), _swap("ə b ə l", "ə b ɪ1 l ə t i", True), 3), "ibility": (("ible",), _swap("ə b ə l", "ə b ɪ1 l ə t i", True), 3),
    "ness": (_SAME, _plus("n ə s"), 3), "iness": (("y",), _plus("n ə s"), 2), "less": (_SAME, _plus("l ə s"), 3),
    "ful": (_SAME, _plus("f ə l"), 3), "fully": (_SAME, _plus("f ə l i"), 3), "ship": (_SAME, _plus("ʃ ɪ2 p"), 3), "ships": (_SAME, _plus("ʃ ɪ2 p s"), 3),
    "hood": (_SAME, _plus("h ʊ2 d"), 3), "like": (_SAME, _plus("l aɪ2 k"), 3), "dom": (_SAME, _plus("d ə m"), 4), "ish": (_VERB, _plus("ɪ ʃ"), 3),
    "ment": (_SAME, _plus("m ə n t"), 4), "ments": (_SAME, _plus("m ə n t s"), 4), "able": (_VERB, _plus("ə b ə l"), 3),
    "ism": (_SAME, _plus("ɪ2 z ə m"), 4), "ist": (_SAME, _plus("ɪ s t"), 4), "ists": (_SAME, _plus("ɪ s t s"), 4),
    "ward": (_SAME, _plus("w ə˞ d"), 3), "wards": (_SAME, _plus("w ə˞ d z"), 3), "ize": (_SAME, _ize("aɪ2 z"), 5), "ized": (_SAME, _ize("aɪ2 z d"), 5),
    "izes": (_SAME, _ize("aɪ2 z ɪ z"), 5), "izing": (_SAME, _ize("aɪ2 z ɪ ŋ"), 5), "ization": (("ize",), _swap("aɪ z", "ə z eɪ1 ʃ ə n", True), 3),
    "izations": (("ize",), _swap("aɪ z", "ə z eɪ1 ʃ ə n z", True), 3), "ator": (("ate",), _ate("ə˞"), 3), "ators": (("ate",), _ate("ə˞ z"), 3),
    "icism": (("ic",), _swap("k", "s ɪ2 z ə m"), 3), "icist": (("ic",), _swap("k", "s ɪ s t"), 3), "icists": (("ic",), _swap("k", "s ɪ s t s"), 3),
    "icity": (("ic",), _swap("ɪ k", "ɪ1 s ə t i", True), 3), "or": (_SAME, _or("ə˞"), 4), "ors": (_SAME, _or("ə˞ z"), 4),
}

PREFIXES = {k: v.split() for k, v in {
    "un": "ʌ2 n", "re": "ɹ i2", "non": "n ɑ2 n", "mis": "m ɪ2 s", "dis": "d ɪ2 s", "pre": "p ɹ i2", "sub": "s ʌ2 b", "super": "s u2 p ə˞",
    "inter": "ɪ2 n t ə˞", "over": "oʊ2 v ə˞", "under": "ʌ2 n d ə˞", "out": "aʊ2 t", "anti": "æ2 n t i", "counter": "k aʊ2 n t ə˞",
    "semi": "s ɛ2 m i", "multi": "m ʌ2 l t i", "micro": "m aɪ2 k ɹ oʊ", "macro": "m æ2 k ɹ oʊ", "photo": "f oʊ2 t oʊ", "hydro": "h aɪ2 d ɹ oʊ",
    "electro": "ɪ l ɛ2 k t ɹ oʊ", "bio": "b aɪ2 oʊ", "geo": "dʒ i2 ə", "meta": "m ɛ2 t ə", "neo": "n i2 oʊ", "paleo": "p eɪ2 l i oʊ",
    "ultra": "ʌ2 l t ɹ ə", "auto": "ɔ2 t oʊ", "pseudo": "s u2 d oʊ", "infra": "ɪ2 n f ɹ ə", "intra": "ɪ2 n t ɹ ə", "extra": "ɛ2 k s t ɹ ə",
    "hyper": "h aɪ2 p ə˞", "tele": "t ɛ2 l ə", "euro": "j u2 ɹ oʊ", "afro": "æ2 f ɹ oʊ", "astro": "æ2 s t ɹ oʊ", "cyber": "s aɪ2 b ə˞",
    "psycho": "s aɪ2 k oʊ", "socio": "s oʊ2 s i oʊ", "thermo": "θ ɜ˞2 m oʊ", "mini": "m ɪ2 n i", "mega": "m ɛ2 g ə", "nano": "n æ2 n oʊ",
    "trans": "t ɹ æ2 n z", "mid": "m ɪ2 d", "post": "p oʊ2 s t", "de": "d i2", "co": "k oʊ2", "ethno": "ɛ2 θ n oʊ", "fore": "f ɔ2 ɹ",
    "poly": "p ɑ2 l i", "mono": "m ɑ2 n ə", "proto": "p ɹ oʊ2 t oʊ", "turbo": "t ɜ˞2 b oʊ"}.items()}
_SHORT = {"re": 5, "un": 5, "co": 6, "mid": 5, "mis": 5}            # needs a longer word behind it
_VERB_LIKE = re.compile("(?:ate|ize|ise|if[yi]|ed|ing|ion|er)s?$")        # de- only before these: names in De-
SECOND = {"ham": "h æ2 m", "land": "l æ2 n d", "men": "m ɛ2 n", "shire": "ʃ aɪ2 ɹ"}

# second parts of place names and compounds that are not said like the word they look like
PLACE = {k: v.split() for k, v in {
    "man": "m ə n", "men": "m ɪ n", "shire": "ʃ ə˞", "ford": "f ə˞ d", "bury": "b ɛ2 ɹ i", "borough": "b ə˞ oʊ", "brough": "b ɹ ə",
    "burgh": "b ə˞ g", "burg": "b ə˞ g", "mouth": "m ə θ", "worth": "w ə˞ θ", "wick": "w ɪ k", "wich": "w ɪ tʃ", "ville": "v ɪ2 l", "ham": "ə m",
    "bourne": "b ɔ2 ɹ n", "chester": "tʃ ɛ2 s t ə˞", "caster": "k æ2 s t ə˞", "leigh": "l i", "land": "l ə n d", "minster": "m ɪ2 n s t ə˞",
    "sham": "ʃ ə m", "tham": "θ ə m", "ton": "t ə n", "ington": "ɪ ŋ t ə n", "woman": "w ʊ2 m ə n", "women": "w ɪ2 m ɪ n", "son": "s ə n",
    "type": "t aɪ2 p", "types": "t aɪ2 p s", "bow": "b oʊ2", "wind": "w ɪ2 n d"}.items()}
# second parts said like the word, with the second stress; a word of the list in front is enough
HEADS = frozenset("""
way ways side sides house houses works work book books ball balls line lines path paths bridge field fields town towns wood woods water
stone stones back board boards boat boats bird birds box boxes breaker breakers card cards case cases course courses craft day days door doors
down eye eyes faces fall falls farm fighter fighters fire fish flies fly foot game games gate gates ground grounds guard guards gun guns hair
hall head heads hill hills hold holder holders hole holes horse horses keeper keepers kill land lands light lights list lists lord lords lock locks
maker makers making mark marks mate mates master masters men mill mines name names nut nuts over paper papers park piece pieces place places
plane planes plant plate plates play player players point points pool port ports post posts pot pots power print proof rail rider riders 
road roads room rooms root roots rope school schools scape scapes screen screens sets sheet sheets ship ships shop shops shore shot shots
show shows sport sports sight site sites skin slide slot slots snake song songs space spot spots stand stands star stars start stick sticks stock stop store stores
storm stream street strike string structure suit tail tails tank teacher teachers time times tool tools top tops track tracks trap traps tree trees
 types up wall walls wash wear weed weeds weight wheel wheels window wing wings winner winners wire wise woman women word words worm
worms worthy yard yards base bases band bands bed beds bell belt blood bone bones brain break brick burn cap caps cast castle chain chair change
child church clip clock cloth clothes coast coat code codes count cow craftsman crest crop crops cross crow cup cut cycle dance data dog dogs
drive driver drop dust earth ends engine farmer father feather feed file files film finder flight floor flow flower flowers food force
forces form forms frame front gear girl glass gold grass hand hands heart high hood hook hopper hound hounds hunter jack jump 
kit knife lake lamp law leader leaf leg level life lift lit load loader long lose mail mainland market meat metal moon mother motor mount mouse
neck needle nest nose note owner pack pad page part parts pass pick pipe pit plan pole pond race racing rack rain range
 ridge river rock rocks roll roof run runner runners running sail salt sand saw scale scorer scoring seat seed shed shell shelf shield shift shoe
shoes shoot shooter shooting singer sink sitter skate sleeve smith smoke snow sock soil sole spear speed spell spin spring staff stage stain stairs
steam steel stem step stern stitch stool stroke style sun surfing swimming table tale taker taking talk taught teller tip toe tooth tower trade train
turn turns valley wagon walk walker ware warming wave waves wax west whale wide wife willow worker workers world worm worn wright writer writers
yard year years bearing building carrying cutting eating finding going guide guides haired keeping killing playing reading riding selling sharing spotting storming tracking trading
walking watching winning working writing bound built cast covered grown handed headed hearted led legged like looking made minded owned paced ranked running
scale shaped shirt shirts sized tailed throated wing winged
""".split())


def _spelled(w: str, b: Reading) -> bool:
    """A listed short word that is read letter by letter (mit): not a part of another word."""
    return len(w) < 5 and len(b) > len(w) + 1


def _late(b: Reading) -> int:
    """Where the main stress is, from the end: of record / record the verb is the one stressed later."""
    return next((i for i, p in enumerate(reversed(b)) if p[-1] == "1"), 99)


class Derived:
    """Readings made from listed words. `listed` returns the readings of a word of the list, or None."""

    def __init__(self, listed: Callable[[str], "list[Reading] | None"]) -> None:
        self.listed = listed

    def __call__(self, w: str, depth: int = 0) -> list[Reading] | None:
        if len(w) < 5 or not w.isalpha():
            return None
        for make in (self.ending, self.compound, self.prefix):
            out: list[Reading] = []
            for r in make(w, depth):
                if r and r not in out:
                    out.append(r)
            if out:
                return out[:2]
        return None

    def known(self, w: str, depth: int) -> list[Reading] | None:
        return self.listed(w) or (self(w, depth + 1) if depth < 2 else None)

    def ending(self, w: str, depth: int) -> Iterator[Reading | None]:
        for known in (self.listed, lambda x: self.known(x, depth)):          # geographer + s, not geograph + ers
            out = [r for r in self._ending(w, known) if r]
            if out:
                yield from out
                return

    def _ending(self, w: str, known: Callable[[str], "list[Reading] | None"]) -> Iterator[Reading | None]:
        for n in range(min(9, len(w) - 2), 0, -1):
            rule = ENDINGS.get(w[-n:])
            stem = w[:-n]
            if rule is None or len(stem) < rule[2] or n == 1 and stem[-1] in "sui" or n < 4 and not re.search("[aeiouy]", stem):
                continue
            to = rule[0]
            if to == _VERB and re.search(r"(?:[^aeiou][aeiouy][^aeiouwxy]|[cgsvzu]|[^aeiourlw]l)$", stem):
                to = ("e", "", "2") if stem[-1] != stem[-2] else ("", "2", "e")          # doping is from dope
            for x in to:
                base = stem[:-1] if x == "2" else stem + x
                if x == "2" and (stem[-1] in "aeiou" or stem[-1] != stem[-2] and not stem.endswith("ick")):
                    continue
                found = known(base)
                if not found or x == "" and stem[-1] == "e" and w[-n] == "e" or _spelled(base, found[0]):
                    continue
                if to is not _SAME and len(found) > 1:
                    found = sorted(found, key=lambda b: (_ends(b, "ə t") or _ends(b, "ɪ t"), _late(b)))
                drop = base.endswith("le") and w[-n] in "iey" and w[-n:] not in ("ed", "es")       # purple, purplish
                out = [rule[1](b[:-2] + b[-1:] if drop and _ends(b, "ə l") else list(b)) for b in found[:2]]
                if any(out):
                    yield from out
                    return

    def compound(self, w: str, depth: int) -> Iterator[Reading | None]:
        for i in range(3, len(w) - 1):                     # the longest second part first: hot-spots, not hots-pots
            a, b = w[:i], w[i:]
            tail = PLACE.get(b)
            if tail is None and (b not in HEADS or not self.listed(b)):
                continue
            if a == "inter":
                continue
            first = self.known(a, depth) if len(a) > 5 and a[-1] != "s" else self.listed(a)
            if not first or tail and len(a) < 4 and len(b) < 4 or len(a) < 4 and a[-1] == b[0]:
                continue
            if _spelled(a, first[0]) or b in PLACE and a[-1] == b[0] != "s":
                continue
            head, tail = list(first[0]), tail or _second(self.listed(b)[0])
            if b in PLACE and head[-1] == "z" and a[-1] == "s" and _ipa(tail[0]) in (*_VOICELESS, "s"):
                head[-1] = "s"                         # Kingston
            if _ipa(head[-1]) == _ipa(tail[0]):                                # roommate has one m
                head.pop()
            yield head + tail
            if b in SECOND:
                yield head + SECOND[b].split()
            return

    def prefix(self, w: str, depth: int) -> Iterator[Reading | None]:
        for n in range(8, 1, -1):
            ph = PREFIXES.get(w[:n])
            if ph and len(w) - n >= _SHORT.get(w[:n], 4) + (w[:3] == "ree") and (w[:n] != "mid" or w[n] != "d") and (w[:n] != "de" or _VERB_LIKE.search(w)):
                rest = self.known(w[n:], depth)
                if rest:
                    if w[:n] == "trans" and _ipa(rest[0][0]) in (*_VOICELESS, "s", "ʃ", "tʃ"):
                        ph = ph[:-1] + ["s"]
                    yield from (ph + list(b) for b in rest[:2])
                    return
