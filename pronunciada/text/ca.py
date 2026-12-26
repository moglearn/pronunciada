"""Central Catalan (Barcelona and the eastern part of Catalonia), read by rule.

Stress is worked out from the written accent and the ending; unstressed a and e are said [ə] and unstressed o is said [u].
Whether a stressed e or o without an accent mark is open or closed is not written: the endings and stems that settle it are
listed, and elsewhere both ways are given. Final consonants are devoiced, and voiced again by the next word.
"""
from __future__ import annotations

import re
import unicodedata

from . import _nl_names as names
from ._loan import english
from ._rules import RuleG2P

TS, DZ, CH, DJ = "t͡s", "d͡z", "t͡ʃ", "d͡ʒ"
_ACC = {"à": "a", "á": "a", "è": "ɛ", "é": "e", "ê": "e", "ë": "e", "í": "i", "î": "i", "ï": "i", "ò": "ɔ", "ó": "o", "ô": "o",
        "ö": "o", "ú": "u", "ü": "u", "û": "u", "ã": "a", "õ": "o", "â": "a", "ä": "a", "å": "o", "ø": "o", "æ": "e"}
_ACUTE = set("àáèéíòóú")
VOW = set("aeiou") | set(_ACC)
_EI = set("eièéíêëï")
_PLAIN = {"b": "b", "d": "d", "f": "f", "j": "ʒ", "k": "k", "l": "l", "m": "m", "n": "n", "p": "p", "t": "t", "v": ("v", "β", "b"), "ç": "s",
          "ñ": "ɲ", "ß": "s", "š": "ʃ", "č": CH, "ž": "ʒ", "ć": CH, "ł": "l", "đ": "d"}
_VOICED = {"p": "b", "t": "d", "k": "g", "s": "z", "ʃ": "ʒ", TS: DZ, CH: DJ, "f": "v"}
_UNVOICED = {"b": "p", "d": "t", "g": "k", "z": "s", "ʒ": CH, DZ: TS, DJ: CH, "v": "f"}
_WEAK = {"b": "β", "d": "ð", "g": "ɣ"}

# words without a stress of their own
_CLITIC = {"el", "la", "els", "les", "de", "del", "dels", "a", "al", "als", "per", "pel", "pels", "em", "et", "es", "ens", "us", "en", "na",
           "me", "te", "se", "ne", "lo", "los", "ho", "que", "i", "ni", "amb", "li", "hi"}
EXCEPT = {
    "amb": "əm(b)", "i": "i", "o": ["o", "ɔ"], "ho": "u", "hi": "i", "això": "əʃɔ", "allò": "əʎɔ", "aquest": ["əkɛt", "əket"], "aquests": ["əkɛts", "əkes"],
    "gairebé": "gajɾəbe", "dues": "duəs", "tots": "tot͡s", "molts": ["mols", "mɔls"], "molt": ["mol", "mɔl"], "vint": "bin", "cinc": "siŋ", "sis": "sis",
    "setmana": "səmanə", "setmanes": "səmanəs", "sang": "saŋ", "fang": "faŋ", "blanc": "blaŋ",
    "banc": "baŋ", "york": "jɔɾk", "new": "nju", "washington": "waʃiŋton", "john": "d͡ʒon", "jesus": "ʒəzus", "web": "wɛb", "hores": "ɔɾəs",
    "hora": "ɔɾə", "poder": "pudɛ", "altre": "altɾə", "john's": "d͡ʒons", "geòrgia": "ʒəɔɾʒiə", "internet": "intəɾnɛt", "microsoft": "mikɾosɔft", "whatsapp": "wat͡sap", "netflix": "nɛtfliks", "email": "imejl", "iphone": "ajfon", "facebook": "fejsbuk", "google": "gugəl",
    "ambdós": "əmdos", "los": "los", "h": "ak", "the": "də", "of": "of", "and": "ən", "hockey": "xɔkej", "online": "onlajn",
}
_NAMES = {"a": "a", "b": "be", "c": "se", "d": "de", "e": "e", "f": "efə", "g": "ʒe", "h": "ak", "i": "i", "j": "ʒɔtə", "k": "ka", "l": "elə",
          "m": "emə", "n": "enə", "o": "o", "p": "pe", "q": "ku", "r": "erə", "s": "esə", "t": "te", "u": "u", "v": "be", "w": "beðobblə",
          "x": "iks", "y": "iɣɾegə", "z": "zetə", "ç": "se"}
_SPELL = {"adn", "tv", "ue", "eua", "usa", "fbi", "cia", "bbc", "gps", "dvd", "cd", "uk", "arn"}

# Stressed e and o without a written accent: first by word, then by what follows the vowel; both ways where nothing decides.
_E_CLOSED = frozenset("""ser haver fer més que dent dents gent mes entre centre centres sistema sistemes terme termes problema problemes
    tema temes neu tenen seva seves meva meves teva teves era eren eres des segle segles regne regnes fet fets tempesta tempestes esquema
    poema poemes disseny mateix mateixa mateixos mateixes tanmateix feu creu peu peus llei lleis rei reis cera església metge metges
    ells aquells aquell aquella aquelles ella elles ell nivell nivells vaixell vaixells castell castells membre peix peixos
    negre negres febre escena escenes segrest entendre verd verda llet bebe extrem extrema suprem""".split())
_E_OPEN = frozenset("""tres sense ple plens plena plenes dret drets sever treure veure creure jeure tens prendre aprendre dependre defensa trenta seixanta vens ve te poder potser voler saber cel gel mel fred
    set deu nen nens nena nenes seu seus teu teus meu meus vell vella vells velles pell bell bella novell novella cervell trens tren ple venen
    vendre pendre estendre atendre vençre conèixer merèixer plaer""".split())
_E_BOTH = frozenset("aquest aquesta aquests aquestes dimecres mercat menys almenys sembla semblen comença comencen".split())
_O_CLOSED = frozenset("""on no som son tot tots tota totes foto fotos fosca fosc sorra ampolla ampolles sota sobre persona persones zona zones forma formes jove joves estona segona
    segones segon font fonts fons onze pont ponts món munt por pors color colors flor flors boca doble dobles
    corre córrer rodona rodones escolta plom ronda ordre""".split())
_O_OPEN = frozenset("""com cor cors or hora hores fora dona dones bona bones home homes nom noms poble pobles prop groc gros grossa grossos foc focs
    joc jocs lloc llocs poc pocs poca poques cosa coses rosa obra obres roda roba escola escoles nord cop cops tothom tros pot poden cotxe cotxes
    so sons força forces negoci negocis nova nou nous noves volta voltes jo bosc boscos oposa aleshores nostre nostra nostres vostre vostra
    vostres dolç costa costes agost sort mort port ports història nota notes sol sols vol volen dona dones troba troben hom donen vora vores inclou col forta
    fort forts fortes estol poc original""".split())
_O_BOTH = frozenset("molt molts molta moltes dotze sobretot dos contra".split())
_E_TAIL = [(re.compile(p + "$"), v) for p, v in (
    (r"e(ris?|m|u|ss[iei].*|a|es|dis?|gis?|sos)", "ɛ"),
    (r"e(ix|ixen|ixes|ixi|ixin)", ("e", "ɛ")),
    (r"en[dt](s|a|e|es|en)?|ent[dr]?[er]?(e|es|a)?|em[bp][lr](e|es|a|en)|emps|e?m[ae]n?s?|er(s|a|es|en|i|in)?|eny[sa]?|esc|es|e[vk][ae]s?|egne?s?", "e"),
    (r"ell(s|a|es)?", ("e", "ɛ")),
    (r"e([lu]s?|rr.*|r[^aeiou].*|ct.*|pt.*|l[^l].*|cc.*|st.*|sp.*|sa|ses|[bcdgptu][aeos]*n?|ts?|cs?|n[ae]n?s?|nen|in.*|n[cç].*|ns.*|[bcdfgpt][lr].*|"
     r"xe.*)", "ɛ"),
)]
_O_TAIL = [(re.compile(p + "$"), v) for p, v in (
    (r"o(nis?|gu[ie].*)", "ɔ"),
    (r"o(rs?|ra|ren|res|sa|ses|s|sos|n|ns|n[^aeiou].*|m[bp].*|rn.*|rm.*|na|nes|ns.*|ix.*|gui.*|ny.*)", "o"),
    (r"o([lcpgtduv]s?|[lcpgtdv][aeio]s?n?|ques?|r[bcdgpqt].*|s[ct].*|u.*|[bcdgpt][lr].*|ss.*|rr.*|di.*|li.*|ri.*|l[^l].*|t[xj].*|ll.*|i.*|ct.*|b.*|gi.*)", "ɔ"),
)]
# final r: silent in infinitives and in most nouns and adjectives; said in these, said or not in the learned words in -or, -ar, -ir
_R_SAID = re.compile(r"^(per|mar|or|cor|pur|car|bar|dur|motor|futur|sector|error|amor|tresor|favor|autor|actor|doctor|director|clar|far|par|sud|"
                     r"rar|màster|làser|líder|segur|obscur|madur|vapor|.*[àèéíòóú].*r|cir|tour|professor|over|center|super|cur|xofer|altar|"
                     r"escriptor|assessor|humor|rumor|terror|horror|color|calor|valor|honor|exterior|interior|superior|inferior|anterior|"
                     r"posterior|major|menor|millor|pitjor|motor)$")
_R_MAY = re.compile(r"^(color|calor|valor|honor|clar|segur|dur|.*erior|major|menor|millor|pitjor|madur|professor|escriptor|assessor|.*[ts]or|.*ular|.*itar)$")


_RS_SAID = re.compile(r"^(.*vers|.*curs|vers|dimars|mars|fers|pers|fars|cors|mars)$")      # the r belongs to the stem


# nouns in -ament have one stress; adverbs keep that of the adjective too (clarament)
_NOUN_MENT = re.compile("(allotj|desenvolup|(re)?comport|entren|comand|pens|(de|a)part|(ac)?amp|c(on)?amp|desnon|tract|funcion|enverin|ajorn|estavell|llanç|enfoc|començ|vess|emplaç|(re)?assent|est|alleuj|bomb|avort|pag|ensenya?|"
                        "(sobre)?escalf|abon|process|finanç|ajunt|enregistr|esfondr|aparc|abandon|desplaç|enterr|fil|(sub)?ministr|desembarc|equip|parl|test|medic|orn|temper|agrup|arm|aïll|allarg|apropi?|assessor|augment|"
                        "casa?|fon|firm|jur|lig|sagr|repart|nomen|llig|acab|aliment|tanc|plantej|trasll?ad|tranc|trenc|raon|sent)ament$")


def _letters(word: str) -> str:
    out = []
    for ch in unicodedata.normalize("NFC", word).replace("’", "'").replace("‧", "·").replace("•", "·").replace(".", "·"):
        if not ch.isascii() and ch not in _ACC and ch not in _PLAIN and ch != "·":
            ch = "".join(c for c in unicodedata.normalize("NFD", ch) if not unicodedata.combining(c))
        out.append(ch)
    return "".join(out)


def _nuclei(w: str) -> tuple[list[int], set[int]]:
    """(places of the syllable vowels, places of i and u said as glides)"""
    nuc, glide, n = [], set(), len(w)
    v = lambda k: 0 <= k < n and w[k] in VOW
    k = 0
    while k < n:
        c = w[k]
        if c in VOW:
            if c in "uü" and k and w[k - 1] in "qg" and v(k + 1):
                glide.add(k)                                # qu, gu: silent or [w]
            elif c in "iu" and v(k - 1) and k - 1 not in glide and not (c == "i" and w[k + 1:] in ("sme", "sta", "stes", "smes", "nt", "r", "r-se")
                                                                  or c == "i" and w[k - 1] == "u" and w[k + 1:k + 2] == "r"):
                glide.add(k)                                # after a vowel: ai, ou, noia, cauen
            elif c in "iu" and k + 1 < n and v(k + 1) and (k == 0 or w[:k] == "h") and w[k + 1] not in "iu":
                glide.add(k)                                # iogurt, hiena
            else:
                nuc.append(k)
        k += 1
    return nuc, glide


def _stressed(w: str, nuc: list[int]) -> int:
    for k in nuc:
        if w[k] in _ACUTE:
            return k
    if len(nuc) < 2:
        return nuc[0] if nuc else -1
    last = nuc[-1]
    tail = w[last:]
    if tail in ("a", "e", "i", "o", "u", "as", "es", "is", "os", "us", "en", "in", "ï", "ïs"):
        return nuc[-2]
    return last


def _open(w: str, k: int) -> tuple | str:
    """Quality of a stressed e or o with no accent mark."""
    if w[k] == "e":
        both, closed, opened, both_words, table = ("e", "ɛ"), _E_CLOSED, _E_OPEN, _E_BOTH, _E_TAIL
    else:
        both, closed, opened, both_words, table = ("o", "ɔ"), _O_CLOSED, _O_OPEN, _O_BOTH, _O_TAIL
    if w in both_words:
        return both
    if w in closed or w in opened:
        return both[w not in closed]
    for pat, v in table:
        if pat.fullmatch(w[k:]):
            return v
    return both


def sounds(w: str, clitic: bool = False) -> list:
    """The sounds of a word said alone; a tuple holds a sound's usual form and the other ways it is said."""
    nuc, glide = _nuclei(w)
    main = -1 if clitic else _stressed(w, nuc)
    second = -1
    if w.endswith("ment") and len(nuc) > 2 and w[-5:-4] in ("a", "l", "r", "t") and not clitic and not _NOUN_MENT.match(w):
        stem = w[:-4]
        sn = [k for k in nuc if k < len(stem)]
        second = _stressed(stem, sn)
        if any(w[k] in _ACUTE for k in sn):
            main = nuc[-1]
    n, out, i = len(w), [], 0
    at = lambda k: w[k] if 0 <= k < n else ""
    v = lambda k: 0 <= k < n and w[k] in VOW
    while i < n:
        c, d = w[i], at(i + 1)
        step = 1
        if c in VOW:
            if i in glide:
                if c in "uü" and i and w[i - 1] in "qg":
                    if at(i + 1) not in _EI or c == "ü":
                        out.append("w")
                elif c == "i" and d == "x" or c == "i" and d == "g" and i + 2 >= n - 1 and at(i + 2) in ("", "s"):
                    pass                                    # caixa, vaig
                else:
                    out.append("w" if c in "uü" else "j")
            else:
                q = _ACC.get(c, c)
                if i in (main, second):
                    out.append(_open(w, i) if c in "eo" else q)
                elif c in _ACUTE:
                    out.append(q)
                elif q in ("a", "e", "ɛ"):
                    out.append("ə" if not (c == "e" and at(i + 1) in ("a", "à")) else ("e", "ə"))
                elif q in ("o", "ɔ"):
                    out.append("u")
                elif c == "i" and d == "g" and i + 2 == n and n > 2:
                    out.append(q)
                else:
                    out.append(q)
        elif c == "c":
            if d == "h":
                out.append("k" if not v(i + 2) else CH)
                step = 2
            elif d in ("c",) and at(i + 2) in _EI and at(i + 2):
                out.append("k")
            elif d in ("c", "q", "k"):
                pass
            else:
                out.append("s" if d in _EI and d else "k")
        elif c == "q":
            out.append("k")
        elif c == "g":
            if d == "h":
                out.append("g")
                step = 2
            elif d in _EI and d:
                out.append("ʒ")
            elif i == n - 1 and at(i - 1) == "i" and n > 2:
                out.append(CH)
            elif d == "s" and at(i - 1) == "i" and i == n - 2:
                out += [CH]
                step = 2
            elif d != "g":
                out.append("g")
        elif c == "t" and d in ("x", "j", "g", "z", "s", "l", "m", "n"):
            if d == "x":
                out.append(CH)
                step = 2
            elif d == "j" or d == "g" and at(i + 2) in _EI and at(i + 2):
                out.append(DJ)
                step = 2
            elif d == "z":
                out.append((DZ, "z"))
                step = 2
            elif d == "s" and not v(i + 2):
                out.append(TS)
                step = 2
            elif w[i:i + 3] == "tll":
                out.append("ʎ")
                step = 3
            elif d in "lm" and i > 1:
                out.append(("t", ""))
            else:
                out.append("t")
        elif c == "l":
            if d == "l":
                out.append("ʎ")
                step = 2
            elif w[i:i + 3] in ("l·l", "l-l", "l'l"):
                out.append("l")
                step = 3
            else:
                out.append("l")
        elif c == "n" and d != "n":
            if d == "y":
                out.append("ɲ")
                step = 2
            else:
                out.append("n")
        elif c == "r":
            if d == "r":
                out.append("r")
                step = 2
            else:
                out.append("r" if i == 0 or at(i - 1) in ("n", "l", "s") else "ɾ")
        elif c == "s":
            if d == "s":
                out.append("s")
                step = 2
            elif d == "h" and not re.match(r"(al|d|b.n)[ei]sh", w):
                out.append("ʃ")                             # show; but aleshores
                step = 2
            elif d == "c" and at(i + 2) in _EI and at(i + 2):
                out.append("s")
                step = 2
            else:
                out.append("z" if v(i - 1) and (v(i + 1) or d == "h" and v(i + 2)) else "s")
        elif c == "x":
            if i == 0 or at(i - 1) == "i" and (i - 1 in glide or w[i - 3:i] in ("gui", "qui")) or at(i - 1) in "nrlm" and i < n - 1:
                out.append("ʃ")
            elif i == n - 1 and at(i - 1) == "n":
                out[-1:] = ["ŋ", "k", "s"]                  # esfinx
            elif i == 1 and w[0] in "eè" and (v(2) or at(2) == "h"):
                out += ["g", "z"]
            else:
                out += [("k", "") if d and not v(i + 1) else "k", "s"]
        elif c == "z":
            out.append("z")
            step = 2 if d == "z" else 1
        elif c == "y":
            out.append("j" if v(i + 1) or v(i - 1) else "i")
        elif c == "w":
            out.append("w")
        elif c == "p" and d == "h":
            out.append("f")
            step = 2
        elif c in "h'·-":
            pass
        elif c == d:
            if c in "mn":
                out.append((c, ""))
        elif c == "p" and i == 0 and d in ("s", "n", "t") and d:
            out.append("(p)")                               # psicologia, pneumònia
        elif c in _PLAIN:
            out.append(_PLAIN[c])
        i += step
    return out


def _first(x):
    return x[0] if isinstance(x, tuple) else x


def _is_vowel(x) -> bool:
    return bool(x) and _first(x)[:1] in tuple("aeiouəɛɔ")


_NASAL, _VCD = ("m", "n", "ɲ", "ŋ"), {"b", "d", "g", "v", "z", "ʒ", DZ, DJ, "m", "n", "ɲ", "l", "ʎ", "r", "ɾ"}


def _begins(after: str) -> str:
    """How the next word begins: "V", "D" (voiced consonant), "T" (voiceless) or "" at a pause."""
    if not after:
        return ""
    a = after.lstrip("h")
    c = a[:1]
    if c in VOW:
        return "V"
    return "D" if c in "bdgjlmnrvwz" else "T"


_VERB_ER = re.compile("(?:[èé]ixer|córrer|vèncer|témer|prémer|gémer|t[òó]rcer|[èéàí]nyer|^ésser)$")


def ending(s: list, w: str, nxt: str, clitic: bool) -> list:
    """Final consonants: lost after another consonant, devoiced, and voiced again by what follows."""
    if not s or _is_vowel(s[-1]):
        return s
    # a final r
    if w.endswith("r") and not clitic and len(w) > 2 and s[-1] == "ɾ":
        if _VERB_ER.search(w):                          # conèixer, córrer, vèncer: verbs lose the r, càncer and líder keep it
            return s[:-1] + ["(ɾ)"]
        if not _R_SAID.match(w):
            return s[:-1] + ["(ɾ)"]
        if _R_MAY.match(w):
            return s[:-1] + [("ɾ", "")]
        return s
    if w.endswith("rs") and not clitic and len(w) > 3 and not _RS_SAID.match(w) and (not _R_SAID.match(w[:-1]) or _R_MAY.match(w[:-1])) and len(s) > 1 and s[-2] == "ɾ":
        s = s[:-2] + [("ɾ", ""), s[-1]] if _R_MAY.match(w[:-1]) else s[:-2] + [s[-1]]
    f = _UNVOICED.get(_first(s[-1]), s[-1])
    s = s[:-1] + [f]
    # nt, nd, lt, ld, mp, mb, nk: the stop is lost, but may come back before a vowel
    if len(s) > 1 and (s[-2], f) in (("n", "t"), ("l", "t"), ("m", "p"), ("n", "k")):
        kept = [(f, "")] if nxt == "V" and f == "t" and w[-1] == "t" else []
        s = s[:-2] + ["ŋ" if f == "k" else s[-2]] + (kept if kept else [])
        return s
    if len(s) > 2 and f == "s" and (s[-3], _first(s[-2])) in (("n", "t"), ("l", "t"), ("n", "d"), ("l", "d"), ("m", "p"), ("n", "k"), ("n", "g")):
        s = s[:-2] + ["s"]
    if len(s) > 1 and f == TS and s[-2] in ("n", "l"):
        s = s[:-1] + ["s"]
    f = s[-1]
    if f in _VOICED and (nxt == "D" or nxt == "V" and f in ("s", "ʃ", TS, CH)):
        s = s[:-1] + [(f, _VOICED[f])]
    return s


def linked(s: list, before_vowel: bool) -> list:
    """Inside the word: assimilation of consonants to the next one, and weak b d g."""
    out = []
    for k, x in enumerate(s):
        nxt = _first(s[k + 1]) if k + 1 < len(s) else ""
        prev = _first(out[-1]) if out else ""
        if x == "s" and prev == "ɲ":
            x = ("s", "ʃ")                                  # anys
        if isinstance(x, str) and nxt:
            if nxt in _VCD and x in ("p", "t", "k", "s") and nxt in ("b", "d", "g", "v", "z", "ʒ", DJ, "m", "n", "l", "ɾ", "r", "ʎ") \
                    and (x == "s" or nxt in ("b", "d", "g", "v", "z", "ʒ", DJ) or x == "t" and nxt == "m"):
                x = _VOICED[x]
            elif x in ("b", "d", "g", "z") and nxt[0] in "ptkfsʃ" and nxt != "ʃ":
                x = _UNVOICED[x]
            if x == "n" and nxt in ("b", "p", "m", "v"):
                x = "m"
            elif x == "n" and nxt == "f":
                x = ("n", "m")
            elif x == "ɾ" and not _is_vowel(nxt) and nxt not in ("j", "w"):
                x = ("ɾ", "r")                              # before a consonant tap and trill are one
            elif x == "n" and nxt in ("k", "g"):
                x = "ŋ"
            elif x == "n" and nxt in ("ʒ", "ʃ", CH, DJ, "ʎ"):
                x = ("n", "ɲ")
        if x in _WEAK and (prev and prev not in _NASAL and not (prev == "l" and x == "d") or not prev and before_vowel) \
                and (nxt and (_is_vowel(nxt) or nxt in ("ɾ", "l", "j", "w", "r"))):
            x = (_WEAK[x], x)
        out.append(x)
    return out


def ways(sound: list, most: int = 4) -> list[str]:
    s = [x if isinstance(x, tuple) else (x,) for x in sound]
    k = min(most, max((len(x) for x in s), default=0))
    return list(dict.fromkeys("".join(x[min(j, len(x) - 1)] for x in s) for j in range(k)))


# spellings that mark an English word or name; its sounds are taken from the English word list
_FOREIGN = re.compile(r"[kwy](?<!ny)|sh|th|ph|ee|oo|ck|ght|tion$")
_KNOWN = frozenset("pakistan alaska kenya kuwait kurdistan kosovo afganistan tokyo kyoto osaka karate katrina kandahar pradesh kerala karabakh botswana lufthansa irkutsk soyuz kiryat tobruk phnom hitoshi whatsapp".split())       # but these are read as Catalan
# English sounds in the mouth of a Catalan speaker.
_ENGLISH = {"ɹ": "ɾ", "l̴": "l", "æ": "a", "ɜ˞": "ɛɾ", "ə˞": "əɾ", "eɪ": "ej", "oʊ": "ow", "aɪ": "aj", "aʊ": "aw", "ɔɪ": "ɔj", "tʃ": CH, "dʒ": DJ, "ɪ": "i", "ʊ": "u", "θ": "t", "ð": "d",
            "a": "a", "o": "ɔ", "əa": "ə", "əo": "o", "əi": "i", "əu": "a", "ʌ": "a"}
_LETTERS_AFTER = frozenset("s".split())
_AS_WORD = frozenset("coi mor pib onu otan opep".split())
_UNITS = {"km": "quilòmetres", "km2": "quilòmetres quadrats", "m2": "metres quadrats", "kg": "quilos", "cm": "centímetres", "mm": "mil·límetres", "m": "metres", "quilòmetres": "quilòmetres", "milles": "milles",
          "mbit": "megabits", "mb": "megabytes", "mi": "milles", "l": "litres"}
_PER = {"h": "per hora", "hora": "per hora", "s": "per segon", "seg": "per segon", "min": "per minut"}
# plural nouns in -es that are masculine; the others in -es, -cions and -tats are feminine
_MASCULINE = re.compile("""(.*(?:metres|litres|grames|emes|omes|bres|gles|cles|bles|ples|istes|centres|dies|mestres)|pares|homes|joves|altres|diferents|mapes|cotxes|viatges|passatgers|"""
                        """missatges|personatges|pobles|obrers|cables|tipus|graus|gols|noms|trens|punts|anys|arbres|exemples|idiomes|dies|poetes|atletes|planetes|cometes|ponts|segles|ordres|xiclets|monjos|km|metges|ous|peixos|cossos|grossos|pisos|casos|països|congressos|vasos|discos)$""")
_FEMININE = re.compile(".*(?:es|cions|sions|tats|tuds|mans|naus|flors)$")
_LAST = {"u": "un", "un": "un", "una": "un", "dos": "dos", "dues": "dos", "cinc": "cinqu", "nou": "nov", "deu": "des"}
_ORDINAL = "primer segon tercer quart cinquè sisè setè vuitè novè desè".split()
_ROMAN_AFTER = {"segle", "segles", "capítol", "jaume", "lluís", "felip", "carles", "enric", "alfons", "ferran", "joan", "pius", "benet", "pau", "pere",
                "guerra", "ramon", "elisabet", "isabel", "jordi", "eduard"}


class Catalan(RuleG2P):
    lang = "ca"
    SIGN = {"°C": "graus celsius", "°F": "graus fahrenheit", "£": "lliures", "+": "més", "=": "igual", "&": "i", "¥": "iens"}
    UNIT = {"mm": "mil·límetres", "g": "grams", "l": "litres", "min": "minuts", "s": "segons", "mph": "milles per hora", "mi": "milles", "mi2": "milles quadrades", "mm2": "mil·límetres quadrats", "USD": "dòlars"}
    SHORT = {"núm": "número", "pàg": "pàgina", "av": "avinguda", "st": "sant", "sta": "santa", "dra": "doctora", "aprox": "aproximadament",
             "etc": "etcètera"}

    def _tokens(self, text):
        """Roman numerals: ordinals up to ten (Felip II, segle V), plain numbers above (segle XIX)."""
        out = super()._tokens(text)
        for k in range(len(out) - 1, 0, -1):                    # 1r, 2n, 7a, 37è, 190a: ordinals
            t, span, said = out[k - 1]
            end = out[k][0]
            if t.isdigit() and int(t) and said and out[k][1][0] == span[1] and end in ("r", "n", "t", "è", "é", "a"):
                n = int(t) - 1
                if n < 10:
                    said = ["primera segona tercera quarta cinquena sisena setena vuitena novena desena".split()[n] if end == "a" else _ORDINAL[n]]
                else:
                    said = said[:-1] + [_LAST.get(said[-1], re.sub("[ae]$", "", said[-1])) + ("ena" if end == "a" else "è")]
                out[k - 1:k + 1] = [(text[span[0]:out[k][1][1]], (span[0], out[k][1][1]), said)]
        for k in range(len(out) - 1, -1, -1):                   # 500 aC, a.C.: abans de Crist
            m = re.compile(r"([ad])\.? ?C(?![\w'’])\.?").match(text, out[k][1][0])
            if m and k and out[k - 1][0][-1:].isdigit():
                n = sum(1 for x in out[k:] if x[1][0] < m.end())
                out[k:k + n] = [(m[0], m.span(), ["abans" if m[1] == "a" else "després", "de", "crist"])]
        for k in range(1, len(out)):
            t, (a, b), _ = out[k]
            if t == "ha" and out[k - 1][0][-1:].isdigit() and re.match(r"\s*([.;:)]|de\b|$)", text[b:]) and text[out[k - 1][1][1]:a].isspace():
                out[k] = (t, (a, b), ["hectàrees"])
        out = [(t, x, self._feminine(ws, out[k + 1][2] if k + 1 < len(out) and text[x[1]:out[k + 1][1][0]].isspace() else None, out[k - 1][0].lower() if k else "")
                if t[-1:].isdigit() and ws else ws) for k, (t, x, ws) in enumerate(out)]
        for k, (t, span, words) in enumerate(out):
            v = roman(t.lower()) if words and t.isupper() else 0
            if v and (len(t) > 1 and t.lower() not in ("xi", "vi") or k and out[k - 1][0].lower() in _ROMAN_AFTER):
                woman = k and out[k - 1][0].lower() in ("isabel", "elisabet", "elisabeth", "elizabeth", "caterina", "margarida")
                out[k] = (t, span, [("segona" if v == 2 else "primera") if woman and v < 3 else _ORDINAL[v - 1]] if v <= 10 else self.number(str(v)))
        out = names.rates(out, text, _UNITS, _PER, "per", {"1/2": "mig", "1/3": "un terç", "1/4": "un quart", "1/5": "un cinquè", "2/3": "dos terços", "3/4": "tres quarts"})
        out = names.marked(out, text, lambda w: w in EXCEPT or w in _KNOWN, _LETTERS_AFTER, _AS_WORD)
        for k, (t, (a, b), _) in enumerate(out):                 # A4, H5N1, vitamina A, segle X: the name of the letter
            if len(t) == 1 and "A" <= t <= "Z" and (re.match(r"[-‐‑]?\d", text[b:]) or text[a - 1:a].isdigit() and not text[b:b + 1].isalpha()
                                                      or re.search(r"\w $", text[:a]) and re.match(r"[ .,;:)]|$", text[b:]) and out[k][2] == [t.lower()]):
                out[k] = (t, (a, b), [t.lower() + "="])
        return out

    @staticmethod
    def _feminine(ws: list[str], after: list[str] | None, before: str) -> list[str]:
        """dues hores, dues-centes persones, dues mil dones; la una, les dues."""
        noun = after[0] if after else ""
        if before in ("la", "les") and (not noun or not noun.endswith("s")) and len(ws) < 4 \
                or len(noun) > 3 and _FEMININE.fullmatch(noun) and not _MASCULINE.fullmatch(noun) and not (set(ws) & {"milió", "milions"}):
            return [{"un": "una", "u": "una", "dos": "dues", "cents": "centes"}.get(w, w) for w in ws]
        return ws

    def say(self, word: str, before: str = "", after: str = "") -> str | list[str]:
        before = before[:-1] if before[-1:] == "~" else "a" if before[-1:] == "=" else before
        if word[-1:] == "~":                                    # an English name
            return re.sub("^ɾ", "r", names.said(word[:-1], _ENGLISH))
        if "=" in word:                                         # letters: "gps="
            a, _, e = word.partition("=")
            return ".".join(_NAMES[c] for c in a) + e
        if word == "e-mail" or word == "e-mails":
            word = word.replace("-", "")
        w = _letters(word)
        if w == "h" and before == "quilòmetres":
            return "pəɾɔɾə"
        if w in _SPELL or len(w) > 1 and not any(c in VOW or c == "y" for c in w):
            return "".join(_NAMES.get(c, "") for c in w)
        if _FOREIGN.search(w) and not w.startswith("kilo"):
            if w not in _KNOWN and english(w):
                return re.sub("^ɾ", "r", names.said(w, _ENGLISH))
        nxt = _begins(after)
        if len(w) == 1 and w not in VOW:
            return w if w in "ldsmnt" and nxt == "V" else _NAMES.get(w, "")
        prev_open = bool(before) and (before[-1] in VOW or before[-1] in "slr")
        parts, out = [p for p in re.split(r"-", w.replace("l-l", "l·l")) if p], []
        # l'home, d'una, s'ha; and anar-se'n, dóna'm
        m = re.match(r"(l|d|s|m|t|n|qu|j|o|c)'(.+)", parts[0])
        if m:
            out += {"qu": ["k"], "j": ["ʒ"], "o": ["o"], "c": ["s"]}.get(m[1]) or [m[1]]
            parts[0] = m[2]
        for k, p in enumerate(parts):
            last = k == len(parts) - 1
            tail = re.search(r"'(n|m|ls?|ns|s|t)$", p)
            p, extra = (p[:tail.start()], tail[1]) if tail else (p, "")
            follow = nxt if last else _begins(parts[k + 1])
            if p == "vint" and (parts[k + 1] == "i" if not last else after == "i"):
                s = ["b", "i", "n", "t"]                            # vint-i-cinc: the t is said
            elif p in EXCEPT:
                e = EXCEPT[p]
                if len(parts) == 1 and not out and not extra and isinstance(e, list):
                    return e
                e = _split(e if isinstance(e, str) else e[0])
                s = ending(e, p + "~", follow, True) if e and p not in ("h",) else e
            else:
                clitic = p in _CLITIC or k > 0 and len(p) <= 3 and p not in ("lo", "los", "un", "tot")
                s = sounds(p, clitic)
                if k == 0 and len(parts) > 1 and p.endswith("r") and len(parts[1]) <= 3:
                    pass                                    # anar-se: the r is said
                else:
                    s = ending(s, p, "V" if extra else follow, clitic)
            out += s + list(extra)
        if not out:
            return ""
        out = linked(out, prev_open)
        if isinstance(out[-1], str) and out[-1] == "n" and after[:1] in ("p", "b", "m", "v") and after:
            out[-1] = ("m", "n")
        elif out[-1] == "n" and re.match(r"[qk]|[cg](?![eièéí])", after):
            out[-1] = ("ŋ", "n")
        return ways(out)


def roman(w: str) -> int:
    """The value of a Roman numeral up to 39 (0: not one)."""
    m = re.fullmatch(r"(x{0,3})(ix|iv|v?i{0,3})", w)
    return 10 * len(m[1]) + {"ix": 9, "iv": 4}.get(m[2], 5 * ("v" in m[2]) + m[2].count("i")) if m else 0


def _split(ipa: str) -> list[str]:
    return re.findall(r"\(.\)|.͡.|.", ipa)


def build() -> Catalan:
    return Catalan()
