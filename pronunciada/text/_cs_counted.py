"""Numbers inside a Czech or Slovak sentence: the form the words around them ask for.

od 3 do 6 měsíců is "od tří do šesti", 2 asistence "dvě asistence", 30letý "třicetiletý", v 5. a 6. kole
"pátém a šestém", 4x4 "čtyři krát čtyři", př. n. l. "před naším letopočtem". The language gives the
tables; Counting changes the words of the tokens that _rules.py and the language have read.
"""
from __future__ import annotations

import re

from ._pl_counted import amount, counted

GEN, LOC, DAT, INS = 0, 1, 2, 3
JOIN = frozenset(("a", "až", "i", "nebo", "alebo", "či", "–", "-"))

OBLIQUE = {
    "cs": {2: "dvou dvou dvěma dvěma", 3: "tří třech třem třemi", 4: "čtyř čtyřech čtyřem čtyřmi", 9: "devíti", 10: "deseti"}
          | {n: w + "i" for n, w in zip((5, 6, 7, 8, *range(11, 20), *range(20, 100, 10)),
                                        "pět šest sedm osm jedenáct dvanáct třináct čtrnáct patnáct šestnáct sedmnáct osmnáct devatenáct "
                                        "dvacet třicet čtyřicet padesát šedesát sedmdesát osmdesát devadesát".split())},
    "sk": {2: "dvoch dvoch dvom dvoma", 3: "troch troch trom tromi", 4: "štyroch štyroch štyrom štyrmi"}
          | {n: f"{w}ich {w}ich {w}im {w}imi" for n, w in zip((*range(5, 21), *range(30, 100, 10)),
             "piat šiest siedm ôsm deviat desiat jedenást dvanást trinást štrnást pätnást šestnást sedemnást osemnást devätnást dvadsiat "
             "tridsiat štyridsiat päťdesiat šesťdesiat sedemdesiat osemdesiat deväťdesiat".split())},
}
CASE = {
    "cs": {GEN: "od do z ze bez u kolem okolo během věku výšky délky šířky hloubky rychlosti vzdálenosti", LOC: "v ve o na po při posledních prvních",
           DAT: "k ke díky kvůli proti", INS: "s se nad pod před mezi"},
    "sk": {GEN: "od do z zo bez u okolo počas veku výšky dĺžky šírky hĺbky rýchlosti vzdialenosti", LOC: "v vo o na po pri posledných prvých",
           DAT: "k ku vďaka kvôli proti", INS: "s so nad pod pred medzi"},
}
CASE = {lang: {w: c for c, ws in t.items() for w in ws.split()} for lang, t in CASE.items()}
ENDS = {"cs": {LOC: r"(?:ech|ách|ích)$", DAT: r"(?:ům|ím|ým|ám|em)$", INS: r"(?:y|i)$"},
        "sk": {LOC: r"(?:och|ách|iach)$", DAT: r"(?:om|ím|ým|ám|iam)$", INS: r"mi$"}}
# after 2: dvě asistence, but dva góly
TWO = {"cs": re.compile(r"^(?:(?:hodin|minut|vteřin|sekund|korun|tun|stop|osob|žen|brank|skupin|stran|libr|unc|řad|tříd|hvězd|kategori|rodin|dekád|sezón|třetin|vln|knih|sestr|dcer|úrovn)[yei]"
                        r"|míle|děti|části|věci|noci|\w{2,}(?:ence|ance|nice|kce|ice|ie|osti)|\w{3,}[^aeiouyáéíóúůý](?:ta|la|na|da|ra|sta|ka))$"),
       "sk": re.compile(r"^(?:(?:hodin|minút|sekund|korún|korun|ton|stop|osob|os[oô]b|žen|skupin|stran|libr|unc|tried|hviezd|rodin|dekád|sezón|tretin|vln|knih|sestr|dcér|úrovn)[yei]"
                        r"|míle|deti|časti|veci|noci|\w{2,}(?:encie|ancie|nice|kcie|ície|ie|osti)|\w{3,}[^aeiouyáéíóúý](?:tá|lá|ná|dá|rá|ká))$")}
FEMININE = {"cs": r"^(?:kategori|tříd|liz|lig|minut|hodin|sez[oó]n|etap|kapitol|edic|rund|příčk|příčc|pozic|generac|skupin)",
            "sk": r"^(?:kategóri|tried|liz|lig|minút|hodin|sezón|etap|kapitol|edíci|rund|priečk|pozíci|generáci|skupin)"}
FEMININE = {k: re.compile(v) for k, v in FEMININE.items()}
JOINED = {"cs": re.compile(r"^(?:let[ýáéíoaěi]|hodin(?:ov|n)|metrov|kilometrov|centimetrov|milimetrov|minutov|sekundov|denn|měsíčn|týdenn|procentn|stupňov|člen|patrov|míl|bodov|násobn|krát)"),
          "sk": re.compile(r"^(?:ročn|hodinov|metrov|kilometrov|centimetrov|milimetrov|minútov|sekundov|denn|dňov|mesačn|týždenn|percentn|stupňov|člen|poschodov|míľ|bodov|násob|krát)")}
PART = {"cs": {2: "polovina", 3: "třetina", 4: "čtvrtina", 5: "pětina", 6: "šestina", 8: "osmina", 10: "desetina"},
        "sk": {2: "polovica", 3: "tretina", 4: "štvrtina", 5: "pätina", 6: "šestina", 8: "osmina", 10: "desatina"}}
ERA = {"cs": ("před", "naším", "letopočtem"), "sk": ("pred", "naším", "letopočtom")}
MONEY = {"USD": "dolarů dolárov", "EUR": "eur eur", "GBP": "liber libier", "CZK": "korun korún"}


def oblique(n: int, case: int, lang: str) -> list[str] | None:
    """The words of a counted number in the genitive, locative, dative or instrumental."""
    table = OBLIQUE[lang]
    out = []
    if n >= 1000:
        k, n = divmod(n, 1000)
        if k > 1:
            head = oblique(k, case, lang)
            if head is None:
                return None
            out += head
        out.append("tisíc" if lang == "sk" else "tisíci" if case == INS else "tisíce" if k == 1 and case == GEN else "tisíc")
    if n >= 100:
        if case != GEN and n >= 200:
            return None
        h = n // 100
        out += ["sto"] if h == 1 else [table[h].split()[0], "set" if lang == "cs" else "sto"]
        n %= 100
    for v in ([n] if n in table or n < 20 else [n // 10 * 10, n % 10]) if n else []:
        if v == 1:
            out.append("jedna" if lang == "cs" else "jeden")
        elif v:
            w = table[v].split()
            out.append(w[case] if len(w) > 1 else w[0])
    return out


class Counting:
    """What Czech and Slovak share when a number stands in a sentence."""

    def _led(self, toks, k: int, text: str) -> str:
        """The word that governs the number: the one before it, over "5. a 6." and "10 až 15"."""
        j = k - 1
        while j > 0 and (toks[j][0].lower() in JOIN and toks[j - 1][0][0].isdigit() or toks[j][0].isdigit() and toks[j - 1][0].lower() in self.LEADS):
            j -= 1
        return toks[j][0].lower() if j >= 0 else ""

    def _joined(self, n: int) -> str | None:
        raise NotImplementedError

    def _clock(self, t: str, before: str, full: bool) -> list[str] | None:
        raise NotImplementedError

    def _case(self, t: str, before: str, after: str, then: str) -> list[str] | None:
        s = re.sub(r"\D", "", t)
        n = int(s)
        case = CASE[self.lang].get(before)
        if case is None or re.search(r"[.,]\d{1,2}$", t) or re.fullmatch(r"1[1-9]\d\d|20[0-3]\d", t) or not 1 < n < 1000000 \
                or n > 1000 and n % 1000:
            return None
        if case == LOC and re.search("[ýíy]ch$", after):              # ve 30 afrických zemích, but na 14 různých zón
            after = then if re.search(ENDS[self.lang][case], then) else after
        if case != GEN and not re.search(ENDS[self.lang][case], after):
            return None
        return self._oblique(n, case)

    def _oblique(self, n: int, case: int) -> list[str] | None:
        return oblique(n, case, self.lang)

    def _counting(self, toks, text: str):
        """The tokens with their numbers in the form the sentence asks for."""
        lang, second = self.lang, 0 if self.lang == "cs" else 1
        out, skip = [], 0
        for k, (t, span, parts) in enumerate(toks):
            if skip:
                skip -= 1
                continue
            a, b = span
            nxt = toks[k + 1] if k + 1 < len(toks) else None
            low, after = t.lower(), nxt[0].lower() if nxt else ""
            tail = text[b:b + 12]
            digits = t[0].isdecimal()
            near = digits and nxt and re.fullmatch(r"[-–‑]?", text[b:nxt[1][0]])
            last = out[-1] if out else None
            if digits and t.isdigit() and near and JOINED[lang].match(after):                              # 30letý
                w = parts and after != "krát" and self._joined(int(t))
                if w:
                    out.append((t + nxt[0], (a, nxt[1][1]), [w + after]))
                    skip = 1
                    continue
            elif digits and re.match(r"/(?:[2-68]|10)(?![\d.,:/])", tail) and t.isdigit() and text[a - 1:a] != "/" and nxt[0].isdigit() \
                    and 0 < int(t) < int(nxt[0]):                                                           # 1/5, 3/4
                part = PART[lang][int(nxt[0])]
                part = part if t == "1" else part[:-1] + ("i" if part.endswith("ca") else "y") if int(t) < 5 else part[:-1]
                out.append((text[a:nxt[1][1]], (a, nxt[1][1]), {"1": ["jedna"], "2": [self.TWO_F]}.get(t, parts) + [part]))
                skip = 1
                continue
            elif digits and text[a] in "$€£¥" and parts and len(parts) > 1:                                  # $2
                parts = parts[:-1] + counted(parts[-1:], amount(t, lang), lang)
            elif digits and t.isdigit() and parts and (":" in text[a:b] or re.match(r":\d\d(?!\d|,|:)", tail)) and int(t) < 25 and text[a - 1:a] != ":":
                parts = self._clock(str(int(t)), self._led(toks, k, text), ":" in text[a:b]) or parts
            elif digits and re.fullmatch(r"0[1-9]", t) and text[a - 1:a] == ":":                            # 22:08
                parts = ["nula"] + parts
            elif digits and parts and not re.match(r"\.\s*[^\W\d_A-Z]", tail) and not re.match(r"\.\s?\d", tail) and text[a - 1:a] not in (".", ":", "/") \
                    and not re.search(r"\d{4}\s?[-–/]$", text[:a]):
                led = self._led(toks, k, text)
                own = self._case(t, led, after, toks[k + 2][0].lower() if k + 2 < len(toks) else "")
                if own:
                    parts = own
                elif t == "2" and nxt and (TWO[lang].match(after) or nxt[0] in ("%", "€", "h", "s", "min", "t", "Kč") or after == "mld" or after.startswith("miliard")):
                    parts = [self.TWO_F]
            elif low in ("x", "×") and last and last[0][0].isdecimal() and nxt and nxt[0][0].isdecimal():
                parts = ["krát"]
            elif re.match(r"p(?:ř|red)?(?:\.\s?|\s)n\.\s?l", text[a:a + 10]) and k + 2 < len(toks):
                out += [(toks[k + i][0], toks[k + i][1], [ERA[lang][i]]) for i in range(3)]
                skip = 2
                continue
            elif t in MONEY and last and last[0][0].isdecimal():
                parts = [MONEY[t].split()[second]]
            elif low in ("s", "sek") and text[a - 1:a] == "/" and last:
                parts = ["za", "sekundu"]
            elif t == "Mbit":
                parts = ["megabitů" if lang == "cs" else "megabitov"]
            elif t == "h" and last and last[0][0].isdecimal():
                parts = ["hodin" if lang == "cs" else "hodín"]
            elif parts and last and last[0][0].isdecimal() and not digits and parts != [low] and k:
                plain = toks[k - 1][2]
                if last[2] == plain or last[2] == [self.TWO_F]:                                             # not after "do 2 km"
                    parts = counted(parts, amount(last[0], lang), lang)
            out.append((t, span, parts))
        return out
