"""The form of a counted word in Polish, Czech, Slovak and Ukrainian: 1 kilometr, 2 kilometry, 5 kilometrów, 1,5 kilometra.

Units, signs and short forms are written out as for "many" (kilometrów); FORMS has the other three forms
of each: after one, after a few (2 to 4) and after a decimal number.
"""
from __future__ import annotations

import re

_TEXT = {
    "pl": "kilometrów kilometr kilometry kilometra;metrów metr metry metra;centymetrów centymetr centymetry centymetra;"
          "milimetrów milimetr milimetry milimetra;kilogramów kilogram kilogramy kilograma;gramów gram gramy grama;"
          "litrów litr litry litra;mililitrów mililitr mililitry mililitra;hektarów hektar hektary hektara;ton tona tony tony;"
          "sekund sekunda sekundy sekundy;minut minuta minuty minuty;godzin godzina godziny godziny;złotych złoty złote złotego;"
          "groszy grosz grosze grosza;tysięcy tysiąc tysiące tysiąca;milionów milion miliony miliona;miliardów miliard miliardy miliarda;"
          "dolarów dolar dolary dolara;funtów funt funty funta;jenów jen jeny jena;stopni stopień stopnie stopnia;watów wat waty wata;"
          "woltów wolt wolty wolta;megabajtów megabajt megabajty megabajta;gigabajtów gigabajt gigabajty gigabajta;"
          "kwadratowych kwadratowy kwadratowe kwadratowego;sześciennych sześcienny sześcienne sześciennego;procent procent procent procent",
    "cs": "kilometrů kilometr kilometry kilometru;metrů metr metry metru;centimetrů centimetr centimetry centimetru;"
          "milimetrů milimetr milimetry milimetru;kilogramů kilogram kilogramy kilogramu;gramů gram gramy gramu;litrů litr litry litru;"
          "mililitrů mililitr mililitry mililitru;hektarů hektar hektary hektaru;tun tuna tuny tuny;sekund sekunda sekundy sekundy;"
          "minut minuta minuty minuty;hodin hodina hodiny hodiny;korun koruna koruny koruny;tisíc tisíc tisíce tisíce;"
          "milionů milion miliony milionu;miliard miliarda miliardy miliardy;dolarů dolar dolary dolaru;eur euro eura eura;"
          "liber libra libry libry;jenů jen jeny jenu;stupňů stupeň stupně stupně;procent procento procenta procenta;wattů watt watty wattu;"
          "voltů volt volty voltu;megabajtů megabajt megabajty megabajtu;gigabajtů gigabajt gigabajty gigabajtu;"
          "čtverečních čtvereční čtvereční čtverečního;krychlových krychlový krychlové krychlového",
    "sk": "kilometrov kilometer kilometre kilometra;metrov meter metre metra;centimetrov centimeter centimetre centimetra;"
          "milimetrov milimeter milimetre milimetra;kilogramov kilogram kilogramy kilogramu;gramov gram gramy gramu;litrov liter litre litra;"
          "mililitrov mililiter mililitre mililitra;hektárov hektár hektáre hektára;ton tona tony tony;sekúnd sekunda sekundy sekundy;"
          "minút minúta minúty minúty;hodín hodina hodiny hodiny;korún koruna koruny koruny;tisíc tisíc tisíce tisíca;"
          "miliónov milión milióny milióna;miliárd miliarda miliardy miliardy;dolárov dolár doláre dolára;eur euro eurá eura;"
          "libier libra libry libry;jenov jen jeny jenu;stupňov stupeň stupne stupňa;percent percento percentá percenta;"
          "wattov watt watty wattu;voltov volt volty voltu;megabajtov megabajt megabajty megabajtu;gigabajtov gigabajt gigabajty gigabajtu;"
          "štvorcových štvorcový štvorcové štvorcového;kubických kubický kubické kubického",
    "uk": "кілометрів кілометр кілометри кілометра;метрів метр метри метра;сантиметрів сантиметр сантиметри сантиметра;"
          "міліметрів міліметр міліметри міліметра;кілограмів кілограм кілограми кілограма;грамів грам грами грама;літрів літр літри літра;"
          "мілілітрів мілілітр мілілітри мілілітра;міліграмів міліграм міліграми міліграма;гектарів гектар гектари гектара;"
          "тонн тонна тонни тонни;секунд секунда секунди секунди;хвилин хвилина хвилини хвилини;годин година години години;"
          "гривень гривня гривні гривні;тисяч тисяча тисячі тисячі;мільйонів мільйон мільйони мільйона;мільярдів мільярд мільярди мільярда;"
          "доларів долар долари долара;градусів градус градуси градуса;відсотків відсоток відсотки відсотка",
}
FORMS = {lang: {w[0]: w[1:] for w in map(str.split, text.split(";"))} for lang, text in _TEXT.items()}
BIG_FEW = ("cs", "sk")                  # 22 kilometrů, but Polish 22 kilometry and Ukrainian also 21 кілометр


def amount(digits: str, lang: str) -> int:
    """What a number asks of the word after it: 0 one, 1 a few, 2 a part, 3 many."""
    s = re.sub(r"[\s\u00a0\u202f]", "", digits)
    if re.search(r"[.,]\d{1,2}$|[.,]\d{4,}$|^0[.,]", s):
        return 2
    n = int(re.sub(r"\D", "", s) or 0)
    if n == 1 or lang == "uk" and n % 10 == 1 and n % 100 != 11:
        return 0
    if n in (2, 3, 4) or lang not in BIG_FEW and n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return 1
    return 3


def counted(words: list[str], how: int, lang: str) -> list[str]:
    """The words of a unit in the form the number before them asks for."""
    table = FORMS[lang]
    return words if how == 3 else [table[w][how] if w in table else w for w in words]


DOMAIN = re.compile(r"\b(?:[\w-]+\.)+(?:com|org|net|info|edu|gov|eu|io|cz|sk|pl|ua|uk|de)\b", re.I)


def codes(toks, text: str, names: dict[str, str], dot: str, www: str):
    """Letters said by their names: H5N1, F-16, X-ray, vitamin C, www; the dots of an address are read out."""
    sites = [m.span() for m in DOMAIN.finditer(text)]
    out = []
    for k, (t, (a, b), parts) in enumerate(toks):
        low = t.lower()
        if parts and t.isascii():
            if low == "www":
                parts = www.split()
            elif re.match(r"[B-DF-TV-Z]-[a-z]{2}", t):
                parts = names[low[0]].split() + [low[2:]]
            elif len(t) == 1 and t.isupper() and low in names and (
                    re.match(r"-?\d", text[b:b + 2]) or text[a - 1:a].isdigit()
                    or low not in "aiouvzsk" and text[a - 1:a] == " " and k and toks[k - 1][0][-1:].isalpha()):
                parts = names[low].split()
        if parts and text[a - 1:a] == "." and any(i < a < j for i, j in sites):
            parts = [dot] + (["kom"] if low == "com" else parts)
        out.append((t, (a, b), parts))
    return out
