"""Numbers inside a Ukrainian sentence: the form the words around them ask for.

від 8 до 100 is "від восьми до ста", 13-річний "тринадцятирічний", близько 9:30 "близько дев'ятої тридцять",
3 % "три відсотки", у 2015 або 2016 році "п'ятнадцятому або шістнадцятому". counting() changes the words of the
tokens that uk.py has read.
"""
from __future__ import annotations

import re

from ._pl_counted import FORMS, amount, counted

_ONES = "одного двох трьох чотирьох п'яти шести семи восьми дев'яти десяти одинадцяти дванадцяти тринадцяти чотирнадцяти " \
        "п'ятнадцяти шістнадцяти сімнадцяти вісімнадцяти дев'ятнадцяти"
OBLIQUE = dict(enumerate(_ONES.split(), 1)) \
    | dict(zip(range(20, 100, 10), "двадцяти тридцяти сорока п'ятдесяти шістдесяти сімдесяти вісімдесяти дев'яноста".split())) \
    | dict(zip(range(100, 1000, 100), "ста двохсот трьохсот чотирьохсот п'ятисот шестисот семисот восьмисот дев'ятисот".split()))
JOINED = {1: "одно", 2: "дво", 3: "три", 4: "чотири", 90: "дев'яносто", 100: "сто"}
COMPOUND = re.compile(r"^(?:річ(?:н|ч)|метров|кілометров|сантиметров|міліметров|місячн|градусн|хвилинн|секундн|годинн|денн|тижнев|відсотков|поверхов|мильн|разов|бальн)")
OF = frozenset("від до близько біля після протягом без з із зі для серед віці менше більше".split())
IN = frozenset("у в на при останніх перших".split())
TWO = re.compile(r"^(?:годин|хвилин|секунд|тонн|мил|унці|ос[оі]б|жінк|груп|команд|країн|частин|книг|доб|дитин|сторон|зірк|гривн|верс|миль|стад|фаз|секці|шайб|передач|кімнат)[иіїа]$")
PART = {2: "друга", 3: "третя", 4: "четверта", 5: "п'ята", 6: "шоста", 8: "восьма", 10: "десята"}
YEAR = {"року": "ого", "році": "ому", "рік": "ий", "роках": "их", "роки": "і", "років": "их"}
FIGURES = re.compile(r"\d[\d.,\s]*(?::00)?")
HOUR = re.compile(r"^(?:ранку|вечора|ночі|дня|години|годині)$")


def _parts(n: int) -> list[int]:
    return [v for v in ([n // 100 * 100] + ([n % 100] if n % 100 < 20 else [n % 100 // 10 * 10, n % 10])) if v]


def oblique(n: int) -> list[str]:
    """The genitive, which the locative shares: 53 -> п'ятдесяти трьох."""
    k, low = divmod(n, 1000)
    return (["тисячі"] if k == 1 else oblique(k) + ["тисяч"] if k else []) + [OBLIQUE[v] for v in _parts(low)]


def instrumental(n: int) -> list[str] | None:
    """34 -> тридцятьма чотирма; only for numbers that end in 2, 3 or 4."""
    last = {2: "двома", 3: "трьома", 4: "чотирма"}.get(n % 10)
    if n > 99 or not last or 11 < n < 15:
        return None
    ten = OBLIQUE.get(n // 10 * 10, "")
    return ([ten[:-1] + "ьма" if ten.endswith("ти") else ten] if ten else []) + [last]


def joined(n: int) -> str:
    """The number inside a compound: 13 -> тринадцяти(річний), 4 -> чотири(місячний)."""
    return "".join(JOINED.get(v, OBLIQUE[v]) for v in _parts(n))


def counting(toks, text: str, g):
    """The tokens with their numbers in the form the sentence asks for; g reads the numbers."""
    out, skip = [], 0
    for k, (t, (a, b), parts) in enumerate(toks):
        if skip:
            skip -= 1
            continue
        nxt = toks[k + 1] if k + 1 < len(toks) else None
        after, before = nxt[0].lower() if nxt else "", out[-1][0].lower() if out else ""
        tail, then = text[b:b + 12], toks[k + 2][0].lower() if k + 2 < len(toks) else ""
        plain = parts and FIGURES.fullmatch(t) and parts == g.number(t.partition(":")[0])
        n = int(re.sub(r"\D", "", t.partition(":")[0])) if plain else 0
        if plain and t.isdigit() and n < 1000 and nxt and re.fullmatch("[-–‑]", text[b:nxt[1][0]]) and COMPOUND.match(after):
            out.append((text[a:nxt[1][1]], (a, nxt[1][1]), [joined(int(t)) + after]))
            skip = 1
            continue
        if plain and t.isdigit() and nxt and re.match(r"/(?:[2-68]|10)(?![\d.,/])", tail) and text[a - 1:a] != "/" and nxt[0].isdigit() \
                and 0 < n < int(nxt[0]):                                                                    # 1/5, 3/4
            part = PART[int(nxt[0])]
            part = part if n == 1 else part[:-1] + ("іх" if part == "третя" else "их")
            out.append((text[a:nxt[1][1]], (a, nxt[1][1]), {1: ["одна"], 2: ["дві"]}.get(n, parts) + [part]))
            skip = 1
            continue
        if plain:
            clock = re.match(r":[0-5]\d(?![\d:,])", tail) or re.search(r"[:.]00$", text[a:b])
            led = before
            if len(out) > 1 and re.fullmatch(r"(?:або|і|та|й|чи|[-–])", before) and out[-2][0][0].isdecimal() and len(out) > 2:
                led = out[-3][0].lower()
            years = re.match(r"\s?(?:або|і|й|та|чи|по|до|[-–])?\s?\d{4}(?:-\w+)?\s(року|році|рік|роках|роки|років)\b", text[b:b + 24]) if re.fullmatch(r"1[1-9]\d\d|20[0-4]\d", t) else None
            time = re.fullmatch(r"([01]?\d|2[0-3])\.([0-5]\d)", t)
            if time and before in ("о", "об", "після", "близько", "до", "від", "з") and HOUR.match(after):             # о 9.30 ранку
                parts = g.ordinal(int(time[1]), "ій" if before in ("о", "об") else "ої") + (g.number(time[2]) if time[2] != "00" else [])
            elif re.fullmatch(r"0[1-9]", t) and text[a - 1:a] == ":":
                parts = ["нуль"] + parts
            elif (clock or HOUR.match(after)) and n in range(1, 25) and text[a - 1:a] != ":" \
                    and before in ("о", "об", "після", "близько", "до", "від", "з", "опівдні"):
                parts = g.ordinal(n, "ій" if before in ("о", "об") else "ої")
            elif years:
                parts = g.ordinal(n, "ого" if led in ("з", "від", "після", "до") else YEAR[years[1]])
            elif re.fullmatch(r"1[1-9]\d\d|20[0-4]\d", t) and after in ("роках", "роки") and n % 10 == 0:
                parts = g.ordinal(n, YEAR[after])
            elif after == "категорії" and re.match("ураган|шторм|бур", before):
                parts = g.ordinal(n, "ої")
            elif re.search(r"[.,]\d", t) and not re.search(r"\d{3}$", t) or text[a - 1:a] in (":", "/") or clock or re.fullmatch(r"1[1-9]\d\d|20[0-3]\d", t) or not 1 < n < 1000000:
                pass
            elif led in ("з", "із", "зі", "між", "над", "під", "перед") and after.endswith("ми"):
                parts = instrumental(n) or parts
            elif led in OF or led in IN and re.search(r"(?:ах|ях)$", then if re.search("[иі]х$", after) else after):
                parts = oblique(n)
            elif parts[-1] == "два" and n % 10 == 2 and (TWO.match(after) or after in ("год", "хв", "с", "т", "млрд") and n == 2):
                parts = parts[:-1] + ["дві"]
        elif parts and out and out[-1][0][0].isdecimal() and parts != [t.lower()] and parts[0] in FORMS["uk"] and FIGURES.fullmatch(out[-1][0]) and out[-1][2] == g.number(out[-1][0].partition(":")[0]):
            parts = counted(parts, amount(out[-1][0], "uk"), "uk")
        elif t.lower() == "т" and after == "п":
            parts = ["тому"]
        if parts and text[:a].rstrip()[-1:] == "№":
            parts = ["номер"] + parts
        out.append((t, (a, b), parts))
    return out
