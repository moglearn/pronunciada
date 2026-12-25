"""Numbers inside a Russian sentence: the form the words around them ask for.

в 1989 году is "тысяча девятьсот восемьдесят девятом", около 200 человек "двухсот", 21-летний "двадцатиодно-",
2 минуты "две", 3 % "три процента", XVII веку "семнадцатому". counting() adds these readings to the plan that ru.py
makes for a sentence. A stressed vowel is written with ' behind it here where the word list may not know the form.
"""
from __future__ import annotations

import re

from .numbers import num2words

DASH = "-–—‐‑"


def _s(x: str) -> str:
    return x.replace("'", "\u0301")


# ---- cardinals. Cases: n, g, d, a, i, p (prepositional)
_OBLIQUE = {k: dict(zip("gdip", _s(v).split())) for k, v in {
    2: "двух двум двумя' двух", 3: "трёх трём тремя' трёх", 4: "четырёх четырём четырьмя' четырёх",
    40: "сорока' сорока' сорока' сорока'", 90: "девяно'ста девяно'ста девяно'ста девяно'ста", 100: "ста ста ста ста",
    200: "двухсо'т двумста'м двумяста'ми двухста'х", 300: "трёхсот трёмстам тремяста'ми трёхстах",
    400: "четырёхсот четырёмстам четырьмяста'ми четырёхстах"}.items()}
for _n, _g, _i in ((5, "пяти'", "пятью'"), (6, "шести'", "шестью'"), (7, "семи'", "семью'"), (8, "восьми'", "восемью'"),
                   (9, "девяти'", "девятью'"), (10, "десяти'", "десятью'"), (20, "двадцати'", "двадцатью'"),
                   (30, "тридцати'", "тридцатью'")):
    _OBLIQUE[_n] = dict(zip("gdip", map(_s, (_g, _g, _i, _g))))
    if 5 <= _n < 10:
        a, b = _g.replace("'", ""), _i.replace("'", "")
        _OBLIQUE[_n * 100] = dict(zip("gdip", map(_s, (a + "со'т", a + "ста'м", b + "ста'ми", a + "ста'х"))))
        if _n < 9:
            _OBLIQUE[_n * 10] = dict(zip("gdip", map(_s, (_g + "десяти", _g + "десяти", _i + "десятью", _g + "десяти"))))
for _n, _w in enumerate("оди'ннадцат двена'дцат трина'дцат четы'рнадцат пятна'дцат шестна'дцат семна'дцат восемна'дцат "
                        "девятна'дцат".split(), 11):
    _OBLIQUE[_n] = dict(zip("gdip", map(_s, (_w + "и", _w + "и", _w + "ью", _w + "и"))))
_ONE = {"m": dict(zip("ngdaip", _s("один одного' одному' один одни'м одно'м").split())),
        "n": dict(zip("ngdaip", _s("одно' одного' одному' одно' одни'м одно'м").split())),
        "f": dict(zip("ngdaip", _s("одна одно'й одно'й одну' одно'й одно'й").split()))}
_THOUSAND = (dict(zip("ngdaip", "тысяча тысячи тысяче тысячу тысячей тысяче".split())),
             dict(zip("gdip", "тысяч тысячам тысячами тысячах".split())))
_BIG = "миллион миллиард триллион квадриллион".split()


def _parts(n: int) -> list[int]:
    return [v for v in [n // 100 * 100] + ([n % 100] if n % 100 <= 20 else [n % 100 // 10 * 10, n % 10]) if v]


def _small(n: int, case: str, gender: str) -> list[str]:
    return [_ONE[gender][case] if v == 1 else _OBLIQUE[v][case] for v in _parts(n)]


def cardinal(n: int, case: str = "n", gender: str = "m") -> list[str]:
    """200, "g" -> двухсот; 1300 -> тысяча триста (without "одна"); 21, "n", "f" -> двадцать одна."""
    if case in "na" or n == 0 or n >= 10 ** 15:
        words = num2words(n, "ru").split()
        if 1000 <= n < 2000:
            words = words[1:]
        if case == "a":
            for k, w in enumerate(words):
                if w == "тысяча":
                    words[k] = "тысячу"
                    if k and words[k - 1] == "одна":
                        words[k - 1] = _ONE["f"]["a"]
        if words[-1] == "один":
            words[-1] = _ONE[gender][case]
        elif words[-1] == "два" and gender == "f":
            words[-1] = "две"
        return words
    out: list[str] = []
    groups, rest = [], n
    while rest:
        rest, low = divmod(rest, 1000)
        groups.append(low)
    for k in range(len(groups) - 1, -1, -1):
        c = groups[k]
        if not c:
            continue
        one = c % 10 == 1 and c % 100 != 11
        if k == 0:
            out += _small(c, case, gender)
        elif k == 1:
            out += ([] if c == 1 else _small(c, case, "f")) + [_THOUSAND[0 if one else 1][case]]
        else:
            ends = dict(zip("gdip", "а у ом е".split() if one else "ов ам ами ах".split()))
            out += _small(c, case, "m") + [_BIG[k - 2] + ends[case]]
    return out


# ---- ordinals
_STEM = {}
for _w in ("пе'рвый четвёртый пя'тый девя'тый деся'тый оди'ннадцатый двена'дцатый трина'дцатый четы'рнадцатый пятна'дцатый "
           "шестна'дцатый семна'дцатый восемна'дцатый девятна'дцатый двадца'тый тридца'тый пятидеся'тый шестидеся'тый "
           "семидеся'тый восьмидеся'тый девяно'стый со'тый двухсо'тый трёхсотый четырёхсотый пятисо'тый шестисо'тый "
           "семисо'тый восьмисо'тый девятисо'тый ты'сячный двухты'сячный трёхты'сячный").split():
    _STEM[_w.replace("'", "")] = _s(_w[:-2])
_END = {"ый": "ый", "ого": "о'го", "ому": "о'му", "ым": "ы'м", "ом": "о'м", "ая": "а'я", "ой": "о'й", "ую": "у'ю", "ое": "о'е",
        "ые": "ы'е", "ых": "ы'х", "ыми": "ы'ми"}
_THIRD = dict(zip(_END, _s("третий тре'тьего тре'тьему тре'тьим тре'тьем тре'тья тре'тьей тре'тью тре'тье тре'тьи тре'тьих "
                           "тре'тьими").split()))


def ordinal(n: int, end: str = "ый") -> list[str]:
    """2015, "ом" -> две тысячи пятнадцатом."""
    low = n % 1000
    if n > 1000 and low:
        return cardinal(n - low) + ordinal(low, end)
    *head, last = num2words(n, "ru", "ordinal").split()
    if last == "третий":
        last = _THIRD[end]
    elif end != "ый":
        last = _STEM[last] + end if last in _STEM else last[:-2] + (_s(_END[end]) if last.endswith("ой") else end)
    return head + [last]


def joined(n: int) -> list[str]:
    """The number inside a compound adjective: 21 -> двадцати одно(летний). _ marks a part without stress."""
    if n >= 1000:
        k, low = divmod(n, 1000)
        return ([] if k == 1 else joined(k)) + ["_тысяче"] + (joined(low) if low else [])
    own = {1: "_одно", 90: "_девяносто", 100: "_сто"}
    return [own.get(v) or (_OBLIQUE[v]["g"] if "ё" in _OBLIQUE[v]["g"] else "_" + _OBLIQUE[v]["g"].replace("\u0301", ""))
            for v in _parts(n)]


# ---- units: after 1, after 2 to 4 and a decimal, after 5; the plural of the other cases
def _noun(stem: str, kind: str = "m") -> tuple[str, dict[str, str]]:
    ends = {"m": " а ов ам ами ах", "f": "а ы  ам ами ах", "b": " а  ам ами ах", "l": "ь я ей ям ями ях"}[kind].split(" ")
    return ("f" if kind == "f" else "m"), {k: _s(stem + e) for k, e in zip("1 2 g d i p".split(), ends)}


UNITS = {k: _noun(*v.split()) for k, v in {
    "км": "километр", "м": "метр", "см": "сантиметр", "мм": "миллиметр", "кг": "килограмм", "г": "грамм", "мг": "миллиграмм",
    "л": "литр", "мл": "миллилитр", "т": "тонн f", "га": "гектар", "ч": "час", "мин": "минут f", "сек": "секунд f",
    "руб": "рубл l", "млн": "миллион", "млрд": "миллиард", "кбит": "килобит b", "мбит": "мегабит b", "гбит": "гигабит b", "кб": "килобайт b",
    "мб": "мегабайт b", "гб": "гигабайт b", "тб": "терабайт b", "квт": "киловатт b", "гц": "герц b", "мгц": "мегагерц b", "ггц": "гигагерц b",
    "ft": "фут", "lb": "фунт", "lbs": "фунт", "%": "процент", "°": "градус", "$": "доллар", "£": "фунт"}.items()}
UNITS["ч"][1].update(zip("2 g d i p".split(), _s("часа' часо'в часа'м часа'ми часа'х").split()))
UNITS["тыс"] = ("f", dict(zip("1 2 g d i p".split(), "тысяча тысячи тысяч тысячам тысячами тысячах".split())))
UNITS["mph"] = UNITS["mi"] = ("f", dict(zip("1 2 g d i p".split(), "миля мили миль милям милями милях".split())))
UNITS["€"] = ("m", dict.fromkeys("1 2 g d i p".split(), "евро"))
UNITS.update({lat: UNITS[cyr] for lat, cyr in (
    p.split("=") for p in "km=км m=м cm=см mm=мм kg=кг g=г mg=мг l=л ml=мл kb=кб mb=мб gb=гб tb=тб kw=квт hz=гц mhz=мгц ghz=ггц".split())})
SMALL = frozenset("м г л т ч m g l".split())        # 5G, 3 М are not metres and grams
SQUARE = {"²": "квадратн", "2": "квадратн", "³": "кубическ", "3": "кубическ"}
PER = {"ч": "в час", "час": "в час", "h": "в час", "с": "в секунду", "сек": "в секунду", "s": "в секунду", "мин": "в минуту"}


def _count_key(n: int, exact: bool, case: str) -> str:
    """Which form of the noun follows the number."""
    if case in "gdip":
        return "2" if case == "g" and (not exact or n % 10 == 1 and n % 100 != 11) else case
    if not exact:
        return "2"
    return "g" if 10 < n % 100 < 20 or not 0 < n % 10 < 5 else "1" if n % 10 == 1 else "2"


# ---- what the words around a number ask for
OF = frozenset("от до из без у для около более менее свыше порядка после больше меньше старше младше выше ниже дольше "
               "дороже дешевле тяжелее легче длиннее короче шире глубже быстрее раньше позже позднее кроме среди против".split())
OF_NOUN = frozenset("возрасте размере количестве течение протяжении расстоянии высоте".split())
FILLER = frozenset("примерно приблизительно почти всего ровно".split())
WITH = frozenset("с со между над перед".split())
MONTHS = frozenset("января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split())
MONTH = re.compile(r"(?:январ|феврал|март|апрел|июн|июл|август|сентябр|октябр|ноябр|декабр)[а-я]{0,2}$|ма[йяюе]$")
NOT_DATIVE = re.compile(r"(?:амм|^.?.?ам|^т?рам|храм|реклам|драм|панорам|пижам|хлам|пополам|экзам)$")
ADJECTIVE = re.compile(r".{2,}(?:ых|их|ые|ие|ыми|ими|ым|им|ая|яя|ое|ее|ый|ий|ой|ую|юю|ого|его|ому|ему)$")
GENITIVE_PLURAL = re.compile(r"(?:.{2,}[ое]в|.{3,}ей|лет|дней|минут|секунд|недель|человек|людей|миль|тонн|стран|книг|женщин|мужчин)$")
NOT_PLURAL = re.compile(r"(?:музей|лицей|хоккей|трофей|юбилей|новей|здоров|готов|остров|кров|любов|несколь.*)$")
FEMININE = re.compile(r"(?:.{3,}ость|дочь|мать|часть|ночь|жизнь|дверь|область|модель|степень|площадь|роль|треть|очередь)$")
COMPOUND = re.compile(
    r"(?:лет(?:н|и)|годич|(?:кило|санти|милли)?метров|месячн|градусн|минутн|секундн|часов[аоыу]|дневн|недельн|процентн|этажн|мильн|"
    r"кратн|разов[аоыу]|балльн|тонн[аоы]|местн|комнатн|значн|уровнев|страничн|футов[аоыу]|дюймов[аоыу]|литров[аоыу]|томн[аоы]|гектарн|"
    r"киловаттн|вольтов|рублёв|рублев|битн|полосн|дверн|зв[её]здочн|струнн|колёсн|колесн|миллиметров|килограммов|граммов[аоыу])")
# a singular noun behind a number: the number is an ordinal (в 9 классе, на 5 минуте)
PLACE = re.compile(r"(?:классе|месте|этаже|раунде|туре|сезоне|матче|курсе|веке|году|квартале|томе|столетии|тысячелетии)$")
PLACE_F = re.compile(r"(?:главе|серии|группе|минуте|строке|странице|палате|позиции|неделе)$")
KIND = re.compile(r"(?:типа|класса|разряда|сорта|уровня)$")
KIND_F = re.compile(r"(?:категории|степени|группы|стадии)$")
CENTURY = {"век": "ый", "века": "ого", "веку": "ому", "веком": "ым", "веке": "ом", "веках": "ом", "веков": "ого", "веками": "ым",
           "столетие": "ое", "столетия": "ого", "столетию": "ому", "столетием": "ым", "столетии": "ом",
           "тысячелетие": "ое", "тысячелетия": "ого", "тысячелетию": "ому", "тысячелетием": "ым", "тысячелетии": "ом"}
YEAR = {"год": "ый", "года": "ого", "году": "ом", "годом": "ым", "годах": "ом", "годов": "ого", "годы": "ый", "годами": "ым"}
AGREE = (("ая", "ая"), ("ую", "ую"), ("ого", "ого"), ("его", "ого"), ("ому", "ому"), ("ему", "ому"), ("ыми", "ыми"), ("ими", "ыми"),
         ("ые", "ые"), ("ие", "ые"), ("ых", "ых"), ("их", "ых"), ("ым", "ым"), ("им", "ым"), ("ое", "ое"), ("ее", "ое"), ("ый", "ый"),
         ("ий", "ый"), ("ой", "ой"), ("ом", "ом"), ("ем", "ом"))
NUMBERED = re.compile(r"(?:миров|международн|олимпийск|всемирн|зимн|летн|ежегодн|всеросс)")
CONGRESS = {"съезд": "ый", "съезда": "ого", "съезду": "ому", "съездом": "ым", "съезде": "ом", "конгресс": "ый", "конгресса": "ого",
            "конгрессе": "ом", "форум": "ый", "форума": "ого", "форуме": "ом"}
QUEEN = re.compile(r"(?:елизавет|екатерин|анн|мари|виктори|софи|изабелл|маргарит|беатрикс|клеопатр|берт|маргрет|юлиан)[а-я]{1,2}$")
CHAPTER = {"глава": "ая", "часть": "ая", "книга": "ая", "том": "ый", "раздел": "ый", "акт": "ый", "этап": "ый"}
WAY = frozenset("от к севернее южнее западнее восточнее ниже выше".split())

ROMAN = re.compile(r"(?=[XVI])X{0,3}(?:IX|IV|V?I{0,3})")
_LOOK = str.maketrans("ХІ", "XI")


def roman(t: str) -> int:
    t = t.translate(_LOOK)
    if not ROMAN.fullmatch(t):
        return 0
    v = [{"I": 1, "V": 5, "X": 10}[c] for c in t]
    return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))


class Sentence:
    """The tokens of one sentence with their neighbours; `say` collects index -> words."""

    def __init__(self, toks, text: str, plan: dict):
        self.toks, self.text, self.plan, self.say = toks, text, plan, {}
        self.low = [t.text.lower().rstrip(".") if t.kind == "word" else t.text for t in toks]
        self.value = [self._value(t) for t in toks]

    @staticmethod
    def _value(t) -> int | None:
        if t.kind == "num":
            d = re.sub(r"[\s\u00a0\u202f\u2009\u2007]", "", t.num or t.text)
            if re.fullmatch(r"[1-9]\d{0,2}(?:\.\d{3})+", d) or re.fullmatch(r"[1-9]\d{0,2}(?:,\d{3}){2,}", d):
                d = re.sub("[.,]", "", d)
            return int(d) if d.isdigit() else None
        return (roman(t.text.rstrip(".")) or None) if t.kind == "word" else None

    def gap(self, i: int) -> str:
        return self.text[self.toks[i].span[1]:self.toks[i + 1].span[0]] if 0 <= i < len(self.toks) - 1 else "\n"

    def isnum(self, i: int) -> bool:
        return 0 <= i < len(self.toks) and self.toks[i].kind == "num"

    def after(self, i: int) -> str:
        """The next word when nothing but a space is between."""
        return self.low[i + 1] if i + 1 < len(self.toks) and self.toks[i + 1].kind == "word" and self.gap(i) and not self.gap(i).strip() else ""

    def partner(self, i: int) -> tuple[int, str]:
        """The other number of "35-40 миль", "19 и 20 веках", "с 1977 по 1981 год" and what is between them."""
        if i + 1 < len(self.toks) and self.value[i + 1] and re.fullmatch(rf"\s?[{DASH}]\s?", self.gap(i)):
            return i + 1, "-"
        w = self.after(i)
        if w in ("и", "или", "по", "до") and i + 2 < len(self.toks) and self.value[i + 2] and not self.gap(i + 1).strip():
            return i + 2, w
        return -1, ""

    def nouns(self, i: int) -> tuple[str, str]:
        """(the word behind the number, the noun: the first word that is no adjective)."""
        j, first = i, self.after(i)
        w = first
        while w and ADJECTIVE.match(w) and j - i < 3:
            j += 1
            w = self.after(j)
        return first, w

    def led(self, i: int) -> str:
        """The word that governs the number: over "примерно" and over the first number of a pair."""
        k = i - 1
        while k >= 0:
            gap = self.gap(k)
            if self.value[k] and re.fullmatch(rf"\s?[{DASH}]\s?", gap):
                k -= 1
            elif gap.strip(" \u00a0№«\"("):
                return ""
            elif self.toks[k].kind == "sym" and self.low[k][-1] in "$€£":
                k -= 1
            elif self.low[k] in ("и", "или") and k and self.value[k - 1]:
                k -= 2
            elif self.low[k] in FILLER:
                k -= 1
            else:
                return self.low[k] if self.toks[k].kind == "word" else ""
        return ""

    def case(self, i: int, unit: bool = False) -> str:
        """The case of a cardinal; unit: an abbreviation follows, which shows no ending."""
        j, _ = self.partner(i)
        first, noun = ("", "") if unit else self.nouns(j if j > 0 else i)
        led, n = self.led(i), self.value[i]
        if len(noun) > 3 and re.search("[аяь]ми$", noun) or re.search("[ыи]ми$", first):
            return "i"
        if len(noun) > 3 and re.search("[ая]х$", noun) and n != 1:
            return "p"
        if len(noun) > 3 and re.search("[ая]м$", noun) and not NOT_DATIVE.search(noun) and n != 1:
            return "d"
        if led in OF or led in OF_NOUN:
            return "g"
        if led in ("к", "ко"):
            return "d"
        if led in ("с", "со"):
            until = self.partner(i)[1] in ("до", "по") or re.match(r"\s?\S{0,12}\s(?:до|по)\s\d", self.text[self.toks[i].span[1]:])
            if until or noun and GENITIVE_PLURAL.match(noun):
                return "g"
        if n and n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) and noun and not (1100 <= n <= 2100) \
                and GENITIVE_PLURAL.match(noun) and not NOT_PLURAL.search(noun):
            return "g"
        return "n"

    def gender(self, i: int, case: str) -> tuple[str, str]:
        """(case, gender) of a number that ends in 1 or 2, from the word behind it."""
        n = self.value[i]
        first, noun = self.nouns(i)
        if n is None or n % 100 in (11, 12) or n % 10 not in (1, 2) or 1100 <= n <= 2100 and len(self.toks[i].text) == 4:
            return case, "m"
        if n % 10 == 2:
            shown = noun or first
            return case, "f" if len(shown) > 3 and shown[-1] in "ыи" or re.search("[ыи]е$", first) else "m"
        for end, form in (("ая", "nf"), ("ую", "af"), ("ое", "nn"), ("ого", "gm"), ("ому", "dm"), ("ым", "im")):
            if first.endswith(end) and len(first) > 4:
                return form[0], form[1]
        if len(noun) < 3:
            return case, "m"
        led = self.led(i)
        if noun[-1] in "ая":
            return (case, "m") if case == "g" else (case, "f")
        if noun[-1] in "ую":
            return ("d", "m") if led in ("к", "ко", "по") else ("a", "f")
        if noun[-1] in "ыи" and (case == "g" or led in ("в", "на", "о")):
            return "g", "f"
        if noun[-1] in "ое":
            return ("p", "m") if noun[-1] == "е" and led in ("в", "на", "о", "при") else (case, "n")
        return case, "f" if FEMININE.match(noun) else "m"

    # ---- one number at a time
    def dated(self, i: int) -> str | None:
        """The ending of a day, a year or a century; None: not one."""
        t, n = self.toks[i], self.value[i]
        rom = t.kind == "word"
        j, sep = self.partner(i)
        k = j if j > 0 else i
        w, led = self.after(k), self.led(i)
        shown = self.text[self.toks[k].span[1]:]
        four = not rom and re.fullmatch(r"[12]\d{3}", t.text) is not None and n <= 2100
        pair = j > 0
        whole = {"с": "ого", "со": "ого", "от": "ого", "между": "ым"}.get(led)
        before = i > 0 and not self.gap(i - 1).strip() and self.low[i - 1] or ""
        if w in MONTHS and not rom and n < 32:
            if pair and sep in ("по", "до"):
                return whole or "ого"
            if led == "между":
                return "ым"
            return {"на": "ое", "за": "ое", "по": "ое", "к": "ому", "ко": "ому", "сегодня": "ое", "завтра": "ое", "это": "ое"}.get(led, "ого")
        if w in CENTURY and (rom or n < 30):
            if not rom and (w == "века" and n < 5 or w in ("веков", "столетия", "тысячелетия") and (n < 5 or not pair)):
                return None
            if pair and sep in ("по", "до"):
                return whole or CENTURY[w]
            return CENTURY[w]
        if w in ("в", "вв") and (rom or n < 30) and re.match(r"\s?вв?\.", shown):                         # XIX в.
            return {"в": "ом", "к": "ому"}.get(led, "ого" if led else "ый")
        if rom:
            return None
        written = re.match(r"\s?(?:г\.|гг\.?|г(?=[\s,)]))", shown)
        old = re.match(r"\s?(?:г\.?|год[ау]?)\s(?:до\s)?н(?:\.|аше)", shown)
        short = pair is False and re.fullmatch(r"\d\d", t.text) and i and self.value[i - 1] and re.fullmatch("[12]\\d{3}", self.toks[i - 1].text) \
            and self.gap(i - 1) in tuple(DASH)                                                    # 1995-96
        if written and (four or old or short):
            if pair and sep in ("по", "до") and whole:
                return whole
            if before in MONTHS or led in OF or led in ("с", "со"):
                return "ого"
            return {"в": "ом", "во": "ом", "к": "ому", "между": "ым"}.get(led, "ый" if not led or led in ("на", "за", "по") else "ого")
        if w in YEAR:
            if pair and sep in ("по", "до"):
                return whole if four else None
            if w == "году":
                return "ому" if led in ("к", "ко") else "ом"
            if four or old or short:
                return "ого" if w == "года" else YEAR[w] if pair or short or w in ("год", "годом") else None if w != "годами" else "ым"
            return None
        if four and not pair:
            if MONTH.match(before):                                                               # в марте 2015
                return "ого"
            if led in ("в", "во", "к", "с", "до", "после") and n >= 1100 and before == led \
                    and (not self.after(i) or self.after(i) in ("в", "на", "и", "с", "после", "из", "а", "но", "когда", "для")) \
                    and not re.match(rf"\s?[{DASH}/%°$€:]|\s\D?\d", self.text[t.span[1]:]):
                return {"в": "ом", "во": "ом", "к": "ому"}.get(led, "ого")
        return None

    def ended(self, i: int) -> list[str]:
        """3-м, 10-й, 1980-х, 34-мя: the ending is written."""
        t, n = self.toks[i], self.value[i]
        end = t.ordinal.lstrip(DASH)
        first, noun = self.nouns(i)
        led, few = self.led(i), n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14)
        if end in ("ти", "и") or end == "ми" and n % 10 in (7, 8) or end == "х" and few:
            if COMPOUND.match(first) and end != "ми":
                return joined(n)
            return cardinal(n, "g")
        if end in ("мя", "ью"):
            return cardinal(n, "i")
        if end in ("й", "ой", "ый", "ий", "ей"):
            fem = re.search("[ое]й$", first) or first == noun and len(noun) > 3 and noun[-1] in "ыие"
            if end == "ой" and not (n % 10 in (2, 6, 7, 8) and n % 100 not in (12, 16, 17, 18)) and n != 40:
                fem = True
            return ordinal(n, "ой" if fem else "ый")
        if end in ("е", "ое", "ее", "ые", "ие"):
            tens = n % 10 == 0 and (n >= 1000 or 20 <= n <= 90)
            many = end in ("ые", "ие") or end == "е" and (re.search("(?:[ыи]|[ыи]е)$", first) and len(first) > 2 or tens and first[-1:] not in ("о", "е"))
            return ordinal(n, "ые" if many else "ое")
        if end in ("м", "ом", "ем", "ым", "им"):
            by = end in ("ым", "им") or end == "м" and (led in WITH or led == "за" or re.search("(?:[ая]|[ыи])м$", first))
            return ordinal(n, "ым" if by else "ом")
        return ordinal(n, {"го": "ого", "ого": "ого", "его": "ого", "му": "ому", "ому": "ому", "ему": "ому", "я": "ая", "ая": "ая", "ья": "ая",
                           "ю": "ую", "ую": "ую", "х": "ых", "ых": "ых", "их": "ых", "ми": "ыми", "ыми": "ыми", "ими": "ыми"}.get(end, "ый"))

    def numeral(self, i: int, end: str) -> None:
        self.say[i] = ordinal(self.value[i], end)

    def roman_one(self, i: int) -> None:
        t, n = self.toks[i], self.value[i]
        end = self.dated(i)
        nxt = self.after(i)
        prev = self.toks[i - 1].text if i and self.toks[i - 1].kind == "word" and self.gap(i - 1) == " " else ""
        name = prev.lower()
        if end is None and nxt in CONGRESS:
            end = CONGRESS[nxt]
        if end is None and NUMBERED.match(nxt):
            end = next((e for a, e in AGREE if nxt.endswith(a)), None)
        if end is None and name in CHAPTER:
            end = CHAPTER[name]
        if end is None and prev[:1].isupper() and re.fullmatch("[А-ЯЁ][а-яё]+", prev) and (len(t.text) > 1 or nxt == "" or nxt[:1].islower()):
            if QUEEN.match(name):
                end = {"а": "ая", "я": "ая", "у": "ую", "ю": "ую"}.get(name[-1], "ой")
            else:
                end = "ого" if name[-1] in "ая" else "ому" if name[-1] in "ую" else "ым" if name.endswith(("ом", "ем")) else \
                    "ом" if name[-1] == "е" else None if name[-1] in "оыиэ" else "ый"
        if end:
            self.numeral(i, end)
        elif prev[:1].isupper() and prev.isascii():                                               # Apollo X
            self.say[i] = cardinal(n)

    def decimal(self, i: int, case: str, gender: str, gs: bool) -> list[str] | None:
        """1,5 часа: полтора; около 2,5: двух целых пяти десятых. None: as it is read by itself."""
        whole, _, part = re.sub(r"\s", "", self.toks[i].num).replace(".", ",").partition(",")
        if (whole, part) == ("1", "5") and (gs or case in "gdip"):
            return [_s("полу'тора")] if case in "gdip" else ["полторы" if gender == "f" else "полтора"]
        name = {1: "десятых", 2: "со'тых", 3: "ты'сячных"}.get(len(part))
        if case != "g" or not name or not whole.isdigit() or not int(part):
            return None
        w, p = int(whole), int(part)
        one = p % 10 == 1 and p % 100 != 11
        return (["ноля'".replace("'", "\u0301")] if not w else cardinal(w, "g", "f")) + ["целой" if w % 10 == 1 and w % 100 != 11 else "целых"] \
            + cardinal(p, "g", "f") + [_s(name if not one else name[:-2] + "ой")]

    def fraction(self, i: int) -> bool:
        """3/4: три четвёртых."""
        toks = self.toks
        if not (self.isnum(i + 1) and self.gap(i) == "/" and toks[i].text.isdigit() and toks[i + 1].text.isdigit()):
            return False
        a, b = self.value[i], self.value[i + 1]
        s, e = toks[i].span[0], toks[i + 1].span[1]
        if not a or not b or a >= b or b > 20 and b not in (25, 50, 100) or (a, b) == (9, 11) or self.text[s - 1:s] in ("/", "-", ":") \
                or re.match(r"[/\-:]?\d|/", self.text[e:]):
            return False
        whole = i > 0 and self.isnum(i - 1) and self.gap(i - 1) == " " and (self.value[i - 1] or 0) < 100
        words = cardinal(a, "n", "f")
        one = a % 10 == 1 and a != 11
        words += ["треть" if one else "трети"] if b == 3 and a < 3 else ordinal(b, "ая" if one else "ых")
        if whole:
            words = ["с", "половиной"] if (a, b) == (1, 2) else ["и"] + words
        toks[i].span, toks[i].text = (s, e), self.text[s:e]
        self.say[i], self.plan[i + 1] = words, ("drop", "")
        return True

    def unit(self, i: int) -> bool:
        """A unit or sign behind number i: the number and the unit agree. True when there was one."""
        k = i + 1
        if k >= len(self.toks) or self.gap(i).strip():
            return False
        t, n, exact = self.toks[k], self.value[i] or 0, self.value[i] is not None
        key, much = self.low[k], ""
        if t.kind == "word" and key in ("кв", "куб") and k + 1 < len(self.toks) and not self.gap(k).strip(" .\u00a0"):
            much, k = {"кв": "квадратн", "куб": "кубическ"}[key], k + 1
            t, key = self.toks[k], self.low[k]
        elif key[-1:] in "²³" and key:
            much, key = SQUARE[key[-1]], key[:-1]
        elif t.kind == "sym" and key[-1:] in "$€£" and self.isnum(k + 1) and self.gap(k) == "":     # 5 $10
            return False
        if key not in UNITS or t.kind == "num" or key in SMALL and not t.text.islower():
            return False
        after = self.after(k)
        if key in ("г", "g") and (re.fullmatch(r"[12]\d{3}", self.toks[i].text) or after in ("до", "н")) or key == "т" and after in ("е", "д", "п", "ч"):
            return False
        glued = self.isnum(k + 1) and self.gap(k) == "" and self.toks[k + 1].text in ("2", "3") and key in ("км", "м", "см", "мм", "km", "m", "cm", "mm")
        if glued:
            much, self.plan[k + 1] = SQUARE[self.toks[k + 1].text], ("drop", "")
            t.span, t.text = (t.span[0], t.span[1] + 1), self.text[t.span[0]:t.span[1] + 1]
        gender, form = UNITS[key]
        case = self.case(i, unit=True)
        if case == "n" and self.led(i) == "в" and (key in ("км", "м", "km", "m") and after in WAY or key == "%" and after == "случаев"):
            case = "p"
        words = cardinal(n, case, gender) if exact else self.decimal(i, case, gender, True)
        if words and i not in self.say and i not in self.plan:
            self.say[i] = words
        c = _count_key(n, exact, case)
        said = [form[c]]
        if much:
            soft = much.endswith("к")
            said.insert(0, much + {"1": "ий" if soft else "ый", "d": "им" if soft else "ым", "i": "ими" if soft else "ыми"}.get(c, "их" if soft else "ых"))
        if key in ("mph",):
            said += ["в", "час"]
        self.say[k] = said
        if much and k == i + 2:
            self.say[k - 1], self.say[k] = said[:1], said[1:]
        self.plan.pop(k, None)
        return True

    def until(self, i: int) -> bool:
        """до 18:30, с 9:00 до 18:00: the hour is in the genitive."""
        return self.led(i) in OF or self.led(i) in ("с", "со") and re.match(r":\d\d до \d", self.text[self.toks[i].span[1]:]) is not None

    def number(self, i: int) -> None:
        t, n = self.toks[i], self.value[i]
        a = t.span[0]
        said = self.plan.get(i)
        if said and said[0] in ("drop", "say"):
            return
        if t.ordinal and n is not None:
            self.say[i] = self.ended(i)
            return
        if self.fraction(i):
            return
        nxt = self.low[i + 1] if i + 1 < len(self.toks) else ""
        if self.gap(i) in tuple(DASH) and self.toks[i + 1].kind == "word" and COMPOUND.match(nxt):
            if n:
                self.say[i] = joined(n)
            elif re.fullmatch("1[.,]5", t.text):
                self.say[i] = [_s("полу'тора")]
            return
        if self.unit(i):
            return
        if said:                                                    # $100: the currency is said after the number
            if n is not None:
                case = self.case(i, unit=True)
                sign = next((s for s, (_, f) in UNITS.items() if s in "$€£" and f["g"] == said[1]), "")
                self.say[i] = cardinal(n, case) + ([UNITS[sign][1][_count_key(n, True, case)]] if sign else said[1].split())
                del self.plan[i]
            return
        if n is None:
            first, noun = self.nouns(i)
            case = self.case(i)
            words = self.decimal(i, case, "f" if noun[-1:] in ("ы", "и") else "m", len(noun) > 3 and noun[-1] in "аяыи")
            if words:
                self.say[i] = words
            return
        if n == 0 or re.match("0", t.text):
            if re.fullmatch("0[1-9]", t.text) and self.text[a - 1:a] == ":":
                self.say[i] = ["ноль"] + cardinal(n, "g" if self.until(i - 1) else "n")
            return
        clock = self.text[a - 1:a] in (":", "/") or re.match(r"[:/]\d", self.text[t.span[1]:])
        end = None if clock else self.dated(i)
        w, led = self.after(i), self.led(i)
        if end is None and not clock and n < 100:
            if led in ("в", "во", "на") and (PLACE.match(w) or PLACE_F.match(w)):
                end = "ой" if PLACE_F.match(w) else "ом"
            elif (KIND.match(w) or KIND_F.match(w)) and (n == 1 or n > 4 or re.match("диабет|ураган|инвалид|шторм", led)):
                end = "ого" if KIND.match(w) else "ой"
        if end:
            self.numeral(i, end)
            return
        case = "g" if clock and self.until(i - (self.text[a - 1:a] == ":")) else "n" if clock else self.case(i)
        case, gender = (case, "m") if clock else self.gender(i, case)
        if case == "n" and 1000 <= n < 2000 and led in ("в", "на", "за", "через") and w:
            case = "a"
        self.say[i] = cardinal(n, case, gender)


def counting(toks, text: str, plan: dict) -> None:
    """Changes `plan` (index -> what to say) for the numbers, Roman numbers and units of a sentence."""
    if not any(t.kind == "num" for t in toks) and not re.search(r"\b[IVXІХ]+\b", text):
        return
    s = Sentence(toks, text, plan)
    for i, t in enumerate(toks):
        if t.kind == "num":
            s.number(i)
        elif s.value[i] and (s.dated(i) if re.search("[ІХ]", t.text) else plan.get(i, ("say", ""))[1] == ""):
            s.roman_one(i)
        elif t.kind == "word" and re.fullmatch(rf"[XVI]+[{DASH}][XVI]+", t.text) and s.after(i) in CENTURY:             # XVII-XVIII веков
            two = [roman(x) for x in re.split(f"[{DASH}]", t.text)]
            if all(two):
                s.say[i] = [w for n in two for w in ordinal(n, CENTURY[s.after(i)])]
        elif t.kind == "word" and i and i not in s.say and s.gap(i - 1) == "/" and s.low[i] in PER and (
                s.low[i - 1] in UNITS or re.match("мил[ьия]|узл|(?:кило)?метр", s.low[i - 1])):
            s.say[i] = PER[s.low[i]].split()
        elif t.kind == "word" and i and s.low[i] in ("г", "гг", "в", "вв") and s.value[i - 1] and i - 1 in s.say and not s.gap(i - 1).strip():
            end = s.say[i - 1][-1].replace("\u0301", "")
            pair = i > 1 and s.value[i - 2] or i > 2 and s.value[i - 3]
            many = s.low[i] in ("гг", "вв") and pair
            form = "ом" if re.search("ь?[ое]м$", end) else "ого" if end.endswith(("ого", "его")) else "ому" if end.endswith(("ому", "ему")) else \
                "ым" if end.endswith(("ым", "им")) else "ый" if end.endswith(("ый", "ой", "ий")) else ""
            words = ({"ом": "годах", "ого": "годов", "ому": "годам", "ым": "годами", "ый": "годы"} if many else
                     {"ом": "году", "ого": "года", "ому": "году", "ым": "годом", "ый": "год"}) if s.low[i][0] == "г" else \
                ({"ом": "веках", "ого": "веков", "ому": "векам", "ым": "веками", "ый": "века"} if many else
                 {"ом": "веке", "ого": "века", "ому": "веку", "ым": "веком", "ый": "век"})
            if form and (s.low[i][0] == "г" or t.text.endswith(".") or text[t.span[1]:t.span[1] + 1] == "."):
                s.say[i] = [words[form]]
    for i, t in enumerate(toks):                                    # № 11, -5 °C
        a = t.span[0]
        if t.kind != "num" or plan.get(i, ("",))[0] == "drop":
            continue
        no = re.search(r"№\s?$", text[:a])
        minus = re.search(r"(?:^|[\s(])[-–−]$", text[:a]) and (text[a - 1] == "−" or re.match(r"\s?°|\sградус", text[t.span[1]:]))
        if (no or minus) and i in s.say:
            s.say[i] = (["номер"] if no else ["минус"]) + s.say[i]
            start = no.start() if no else a - 1
            t.span, t.text = (start, t.span[1]), text[start:t.span[1]]
    for i, words in s.say.items():
        plan[i] = ("say", " ".join(words))
