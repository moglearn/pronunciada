"""German compounds and derived words cut into parts of the word list: the cheapest cut whose parts can be trusted."""
from __future__ import annotations

import re

from . import _eu_common as C
from ._de_rules import read

V = "aeiouyäöü"
# three-letter words that make up compounds; any other three letters (der, gen, ken, ern) are chance
SHORT = frozenset("""abt akt alt amt arm art arzt ast axt bad bau bio bus box cup ehe eid eis elf erz fan fax fee fuß gas gel gut hof hut jod kap kot kur
lab lob los mut neu not ohr ort öko pop rad rat reh rock rot ruf ruh see sex tag tal tau tee tod ton tor tür typ uhr ufo vieh weg weh zoo zug dom amt
abs auf aus ein mit bei vor vom von zur zum hin her nah süd ost web zen öl drei acht elf maß tot zwo ski gast rum tat hub wie top gau end erb eck alb alp elb""".split()) - {"abs", "von", "vom", "zum"}
# first parts: letters -> sounds, stressed or not
PRE = {k: v.split() for k, v in {
    "ab": "a1 p", "an": "a1 n", "um": "ʊ1 m", "un": "ʊ1 n", "zu": "ts uː1", "öl": "øː1 l", "be": "b ə", "ge": "g ə", "er": "ɛɐ", "ver": "f ɛɐ",
    "zer": "ts ɛɐ", "ent": "ɛ n t", "miss": "m ɪ1 s", "ur": "uːɐ1", "re": "ʁ e", "ko": "k oː1", "neo": "n eː2 o", "anti": "a1 n t i", "ex": "ɛ1 k s",
    "euro": "ɔɪ1 ʁ o", "elektro": "e l ɛ1 k t ʁ o", "infra": "ɪ1 n f ʁ a", "multi": "m ʊ1 l t i", "mikro": "m iː1 k ʁ o", "inter": "ɪ1 n t ɐ",
    "geo": "g eː2 o", "agrar": "a g ʁ aː1 ʁ", "fernseh": "f ɛ1 ʁ n z eː2", "wohl": "v oː1 l",
    "kirch": "k ɪ1 ʁ ç", "mindest": "m ɪ1 n d ə s t", "mal": "m aː1 l", "piezo": "p iː1 ts o"}.items()}
BOUND = {"be", "ge", "er", "ver", "zer", "ent", "re"}          # not stressed themselves, and only before a stem
# endings: letters -> sounds
END = {k: v.split() for k, v in {
    "e": "ə", "en": "ə n", "n": "n", "er": "ɐ", "ers": "ɐ s", "ern": "ɐ n", "es": "ə s", "em": "ə m", "s": "s", "in": "ɪ n", "innen": "ɪ n ə n",
    "ung": "ʊ ŋ", "ungen": "ʊ ŋ ə n", "ig": "ɪ k", "ige": "ɪ g ə", "igen": "ɪ g ə n", "iger": "ɪ g ɐ", "iges": "ɪ g ə s", "igem": "ɪ g ə m",
    "isch": "ɪ ʃ", "ische": "ɪ ʃ ə", "ischen": "ɪ ʃ ə n", "ischer": "ɪ ʃ ɐ", "isches": "ɪ ʃ ə s", "ischem": "ɪ ʃ ə m",
    "igkeit": "ɪ k k aɪ2 t", "ungs": "ʊ ŋ s", "igkeiten": "ɪ k k aɪ2 t ə n", "erei": "ə ʁ aɪ2", "erin": "ə ʁ ɪ n", "erinnen": "ə ʁ ɪ n ə n",
    "lich": "l ɪ ç", "liche": "l ɪ ç ə", "lichen": "l ɪ ç ə n", "licher": "l ɪ ç ɐ", "liches": "l ɪ ç ə s", "lichem": "l ɪ ç ə m", "lichkeit": "l ɪ ç k aɪ2 t",
    "heit": "h aɪ2 t", "heiten": "h aɪ2 t ə n", "keit": "k aɪ2 t", "keiten": "k aɪ2 t ə n", "schaft": "ʃ a2 f t", "schaften": "ʃ a2 f t ə n",
    "chen": "ç ə n", "chens": "ç ə n s", "lein": "l aɪ n", "st": "s t", "ste": "s t ə", "sten": "s t ə n", "ster": "s t ɐ", "stes": "s t ə s",
    "te": "t ə", "ten": "t ə n", "ter": "t ɐ", "tes": "t ə s", "tem": "t ə m", "t": "t", "tum": "t uː2 m", "tums": "t uː2 m s",
    "bar": "b aːɐ2", "bare": "b aː2 ʁ ə", "baren": "b aː2 ʁ ə n", "barer": "b aː2 ʁ ɐ", "bares": "b aː2 ʁ ə s", "barkeit": "b aːɐ2 k aɪ2 t",
    "los": "l oː2 s", "lose": "l oː2 z ə", "losen": "l oː2 z ə n", "loser": "l oː2 z ɐ", "loses": "l oː2 z ə s", "losigkeit": "l oː2 z ɪ k k aɪ2 t",
    "sam": "z aː2 m", "same": "z aː2 m ə", "samen": "z aː2 m ə n", "samkeit": "z aː2 m k aɪ2 t"}.items()}
LINK = {"ungs": 0.5, "s": 0.1, "es": 0.4, "n": 0.25, "en": 0.3, "er": 0.6, "e": 0.6}
VOICED = {"d": ("t", "d"), "b": ("p", "b"), "s": ("s", "z")}


def distance(a: list[str], b: list[str]) -> int:
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1]


def plain(ph: list[str]) -> list[str]:
    """Sounds without length, stress and the ways of writing r."""
    out = []
    for x in ph:
        s = C.parse_phone(x)[0]
        if s == "ʔ":
            continue
        tail = s.endswith("ɐ")
        s = s.replace("ː", "").replace("̩", "").rstrip("ɐ")
        out += [{"ɪ": "i", "ɛ": "e", "ɔ": "o", "ʊ": "u", "ʏ": "y", "œ": "ø", "ə": "e", "m": "n"}.get(s, s)] * bool(s) + ["ʁ"] * tail
    return [x for x in out if x != "e"]


def marked(ph: list[str], level: int) -> list[str]:
    """The part's main stress set to `level`; a one-syllable word gets the mark the list leaves out."""
    nuc = [i for i, x in enumerate(ph) if C.is_nucleus_ipa(C.parse_phone(x)[0])]
    out = [x[:-1] + str(level) if x[-1] == "1" else x for x in ph]
    if len(nuc) == 1 and out[nuc[0]][-1] not in "12":
        out[nuc[0]] += str(level)
    return out


class Splitter:
    def __init__(self, lex, fixes):
        self.lex, self.fixes, self.memo = lex, fixes, {}

    def part(self, p: str):
        """(cost, sounds) of a whole word of the list, dearer the less its sounds fit its letters."""
        if p in self.memo:
            return self.memo[p]
        self.memo[p] = r = self._part(p)
        return r

    def _part(self, p: str):
        if len(p) < 3 or len(p) == 3 and p not in SHORT or p in PRE:
            return None
        known = self.fixes.get(p) if len(p) > 3 else None
        raw = known or self.lex.get(p)
        if raw is None and "ss" in p and len(p) > 4:
            raw = self.lex.get(p.replace("ss", "ß"))          # strasse, grosser
        if raw is None:
            return None
        rule = plain(read(p))
        groups = len(re.findall(r"[aeiouyäöü]+", p)) + len(re.findall(r"[iuey][aeou]", p))
        found = None
        for ph in C.split_prons(raw)[:1 if known else 9]:
            own = plain(ph)
            if not ph or sum(C.is_nucleus_ipa(C.parse_phone(x)[0]) for x in ph) > groups:       # abs: letters spelled out
                continue
            off = 0.0 if known else distance(own, rule) / max(len(own), len(rule), 1)
            if not known and (re.search(r"[^aeiou]er$", p) and len(p) > 4 and C.parse_phone(ph[-1])[0] == "eːɐ"
                              or p.endswith("en") and len(p) > 4 and ph[-2:] == ["ɛ", "n"]):
                off += 0.5                    # Walder as valdeːɐ: a guess that is in the list
            if off <= 0.9 and (found is None or off < found[0] - 0.01):
                found = off, ph
        if found is None:
            return None
        off, ph = found
        return 1 + 2.0 * max(0.0, off - 0.15) + (0.3 if len(p) == 3 else 0.12 if len(p) == 4 else 0.0) + 0.3 / len(p), ph

    def split(self, w: str, banned: str = ""):
        """(cost, sounds) of the best cut of w, or None."""
        n = len(w)
        best: list = [None] * (n + 1)          # cost, sounds parts [(kind, letters, sounds)]
        best[0] = (0.0, [])

        def put(k, cost, parts):
            if best[k] is None or cost < best[k][0] - 1e-9:
                best[k] = (cost, parts)

        for i in range(n):
            if best[i] is None:
                continue
            cost, parts = best[i]
            after = parts[-1][0] if parts else ""
            for k in range(i + 2, min(i + 8, n - 2)):
                p = w[i:k]
                if p in PRE and after != "bound":
                    put(k, cost + (0.9 if p in ("be", "ge", "re") and w[k] in V else 0.7), parts + [("bound" if p in BOUND else "word", p, PRE[p])])
            for j in range(i + 3, n + 1):
                p = w[i:j]
                if p == banned or w.startswith("ch", j) and p[-1] == "s" or w[j - 1:j + 1] in ("ch", "ck", "qu"):
                    continue
                r = self.part(p)
                if r is None:
                    continue
                c, now = cost + r[0], parts + [("word", p, r[1])]
                if p[-1] == "s" and w[j:j + 1] in ("t", "p") and p[:-1] in self.lex:       # Rohr-stück, not Rohrs-tück
                    c += 0.6
                put(j, c, now)
                if j < n:
                    for link, lc in LINK.items():
                        k = j + len(link)
                        if k < n - 2 and w.startswith(link, j) and not (link == "n" and p[-1] not in "e") and not (link == "s" and p[-1] in "sßzx"):
                            put(k, c + lc + (0.6 if link == "s" and w[k] in "tp" else 0), now + [("link", link, END[link])])
                    if n - j <= 9 and len(p) > 3 and w[j:] in END:
                        e = w[j:]
                        if e in ("n", "s", "t", "st") and p[-1] in "sßzx" or e == "n" and p[-1] not in "elr" or e[0] in V and p[-1] == "e":
                            continue
                        put(n, c + (0.35 if len(e) < 3 else 0.5) + (0.5 if e in ("t", "st", "te", "ten", "ter", "tes", "tem") else 0), now + [("end", e, END[e])])
                    if p[-1] == "e" and w[j:] == "r" and len(p) > 3:       # Halle, Haller
                        put(n, c + 0.4, now[:-1] + [("word", p[:-1], r[1][:-1]), ("end", "er", END["er"])])
        if best[n] is None or best[n][1] and best[n][1][-1][0] == "bound" or len(best[n][1]) < 2:
            return None
        return best[n][0], self.join(best[n][1])

    @staticmethod
    def join(parts) -> list[str]:
        out: list[str] = []
        main, before = 1, ""                  # before: the letters of the part in front
        for kind, letters, ph in parts:
            ph = list(ph)
            if kind in ("end", "link"):
                last = C.parse_phone(out[-1])
                opens = letters[0] in V
                if letters == "s" and out[-1] == "t":
                    out[-1:], ph = ["ts"], []
                elif opens:
                    prev = before
                    if out[-1] == "ɐ":
                        out[-1:] = ["ə", "ʁ"]
                    elif last[0].endswith("ɐ"):
                        out[-1:] = [last[0][:-1] + ("" if last[1] is None else str(last[1])), "ʁ"]
                    elif prev[-1] in VOICED and out[-1] == VOICED[prev[-1]][0] and prev[-2:] not in ("ss", "ps", "ks", "ts"):
                        out[-1] = VOICED[prev[-1]][1]
                    elif prev[-1] == "g" and out[-1] in ("k", "ç"):
                        out[-1] = "g"
                out += ph
            elif kind == "bound":
                out += ph
            else:
                out += marked(ph, main)
                main = 2
            before = letters
        return out
