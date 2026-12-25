"""What capital letters say about a word: short forms said by their letters, and English names.

Shared by the Dutch, Swedish, Norwegian and Catalan readers. A reader gets its words in lower case, so
`marked` puts the reading into the word itself: "gps=" is said letter by letter ("tv=en" with an ending
after the letters), "george~" as in English, with the sounds of the borrowing language.
"""
from __future__ import annotations

import re

from ._loan import english
from .ipa import VOWELS

# Short forms said as a word although they have two or three letters, and longer ones said by their letters.
AS_WORD = frozenset("nasa nato navo otan onu unesco unicef covid sars aids opec opep isis isil rem pin sim ram rom eva fifa uefa sida pib".split())
BY_LETTER = frozenset("ucla usaf ehbo wned ieee".split())
_READABLE = re.compile("[^aeiouy]{0,2}[aeiouy]+([^aeiouy]{1,2}[aeiouy]+)*[^aeiouy]{0,2}")
_ROMAN = re.compile("(?=..)x{0,3}(ix|iv|v?i{0,3})")

# Names and words of names that are read as English when they have a capital. Not here: words that are also
# words of one of the four languages, unless they are mostly names.
ENGLISH = frozenset("""
aaron adams aidan alan alice allen allison amanda amy andrew andy angela anthony archer arthur ashley austin bailey baker barry becky ben beth betty beverly
blake bob bobby brad bradley brandon brian bruce bryan burke burton butler byron calvin cameron campbell carlson caroline carol carter casey catherine charles charlie chelsea cheryl chris
christine christopher chuck cindy clark clinton cody cole colin collins connor cooper craig crawford curtis cynthia dale daisy dave dawson dean deborah dennis derek
dick donald donna doris dorothy doug douglas dwight dylan eddie edward edwards elaine elliott emily ethan eugene evans fisher fletcher floyd ford foster frankie franklin frazier
gary gavin geoffrey george gerald gibson gilbert gordon graham greg gregory griffin hamilton harris harrison harry harvey hayes heather henry howard hudson hughes hunter
ian irving jack jackson jacob jake james jamie janet jason jeff jefferson jeffrey jennifer jenny jeremy jerry jesse jessica jill jim jimmy joan joe joel john johnny johnson johnston
jonathan jones joseph joshua joyce judy julie justin kate katherine kathy keith kelly ken kennedy kenneth kevin kim kimberly kyle larry lauren lawrence lee leonard leslie
lewis lincoln lisa lloyd logan lucas lucy luke lynn madison margaret marshall marvin mason matt matthew matthews michael michelle mike miller mitchell molly morgan morris
murphy murray nancy nathan neil nelson nicholas nicole nixon norman olivia oliver owen palmer pamela parker patrick peggy penny perry phil phillips
rachel ralph randy ray raymond rebecca reagan reed reid richard richards richardson rick roberts robertson robin robinson roger rogers ronald ross roy russell ryan sally samantha
sarah scott sean shane shannon sharon shawn shirley simpson simpsons smith spencer stacy stanley stephen stephens steve steven stevens stewart stuart sue taylor terry theodore
thompson thomson timothy tiffany todd tom tony tracy travis trevor tyler vanessa walker wallace walter warren washington watson wayne wendy wesley whitney william williams
wilson winston woods wright wyatt zachary
aberdeen albany albuquerque arkansas auckland baltimore belfast birmingham boston brighton bristol brooklyn buffalo cambridge cardiff charlotte chicago christchurch cincinnati cleveland
colorado connecticut dallas delaware denver detroit dublin edinburgh glasgow harlem harvard hollywood houston idaho illinois indianapolis iowa ireland kansas kentucky lancaster leeds
leicester liverpool louisiana louisville maine manchester maryland massachusetts melbourne memphis michigan milwaukee minneapolis minnesota mississippi missouri montana nashville nebraska newcastle
norfolk nottingham oakland oregon orlando oxford philadelphia phoenix pittsburgh portland princeton richmond rochester sheffield southampton springfield stanford sydney tennessee
trenton utah vancouver wales wellington westminster wisconsin wyoming yale york yorkshire zealand
academy affairs air airlines airport airways alliance american angeles army arts association athletic attorney avenue award awards bank basketball bay beach beauty best bird black blacks blue board book books
bowl bridge british broadway brother brothers building bureau business cape capital care castle center centre championship channel church city coast college commerce commission committee common commons community
company conference corporation council country county court creek cross crown dead department disorder district downtown dream drive duke eagle earth east eastern education empire energy enterprise
entertainment environmental ferry field fight fire first flight force forest foundation free freedom friday games garden gardens gate geological gold golden good grand great green ground group guard guardian guide
hall harbor harbour health heart heights high hill hills holiday home horse hospital house human hurricane independence industries institute international investigations island islands
jazz journal junior justice king kings lake lakes law league liberation liberty library life light line lines little living lodge long lord love magazine magistrates main management market master matter medal
medical medicine memorial middle mission monday moon morning motor mount mountain music national nations nature naval navy network new news night north northern ocean office olympic onion open our oversight palace
parenthood peace people pipeline place planned planet police post power premier press prevention prime prince princess project protection public queen race railway rainbow ranch range ranger rangers
reading real records red republic research reserve review ridge river road rock royal running school schools science sciences sea secret senate senior series service services seven shark shore show shuttle sir sister six smart
social society sound south southern space speedway sports square stadium standard stars state states station steel stock stone storm story street strike studio studios subcommittee summer sun sunday super survey sustainable
technology television temple theater theatre times tour tower town trade trail trans travel trial tribune trust truth union united university upper uptown valley village walk wall war ward water way week west western
white wide wild wildlife wind winter women wonder wood word works world writers yard yellow young youth
amber apple armstrong batchelor bishop boeing branson brooks bush cadillac chambers chase cheers churchill coleman commonwealth conway costello crowley curry disney drew duncan duxbury facebook fenton fox fred gates gore
granville griffith hancock hastings hawking headley hooke howe jobs jurassic kendall kenseth knight lockwood louis macbeth mandela marsh maslow mayer microsoft moore myers neighborhood obama oldsmobile
palin paxton pearl pepsi pierce porter powell presley reeves rice romney schneider shakespeare shepard sinatra snow stark sullivan swift thatcher truman trump tucker turner twain walton
warner webb weaver wembley whitehall wiley winfrey wolf woodward woody
""".split())

# English only beside another English name: Island (Iceland) and Livingston Island; and names that keep the reading of the language.
BESIDE = frozenset("island arts national international land art grant long red park general day post forest west south earth".split())
LOCAL = frozenset("africa canada barcelona prague copenhagen qatar singapore amazon emma alpha mexico madrid roma herr delta nassar hokuriku prix sans frontiere mara garcia roberto india china".split())
SOUNDS = {"new": ("n", "j", "u"), "los": ("l", "ɔ", "s"), "la": ("l", "ɑ"), "san": ("s", "æ", "n")}


def by_letters(word: str) -> bool:
    """Whether a word in capitals is a short form said letter by letter: "FBI", "RSPCA", not "NASA", "COVID"."""
    low = word.lower()
    if not 1 < len(word) < 6 or low in AS_WORD or not word.isascii():
        return False
    return len(word) < 4 or low in BY_LETTER or not _READABLE.fullmatch(low)


def roman(word: str) -> int:
    """The value of a Roman numeral of two letters or more, up to 39 (0: not one)."""
    m = _ROMAN.fullmatch(word.lower()) if word.isupper() and word.isascii() else None
    v = [{"i": 1, "v": 5, "x": 10}[c] for c in word.lower()] if m else []
    return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))


def marked(tokens: list, text: str, own, endings: frozenset[str], function: frozenset[str]) -> list:
    """The tokens with the reading of short forms and English names marked. `own(word)`: the language has a
    reading of its own for it; `endings`: what may follow a short form ("tv-en"); `function`: little words
    that may stand in capitals to be stressed."""
    letters = [c for c in text if c.isalpha()]
    if letters and all(c.isupper() for c in letters) and len(letters) > 6:          # everything is in capitals
        return tokens
    cap = [ws == [t.lower()] and t[:1].isupper() for t, _, ws in tokens]
    eng = [False] * len(tokens)
    near = lambda a, b: 0 <= a and b < len(tokens) and cap[a] and cap[b] and text[tokens[a][1][1]:tokens[b][1][0]] in (" ", "-", " & ")     # noqa: E731
    for k, (t, (a, _), _) in enumerate(tokens):
        low = t.lower()
        if cap[k] and low in ENGLISH and not own(low) and not (t.isupper() and len(t) > 1):
            start = not a or bool(re.search(r"[.!?:\"“”«»„(]\s*$", text[:a]))
            eng[k] = (not start or near(k, k + 1)) and low not in BESIDE
    for order in (range(1, len(tokens)), range(len(tokens) - 2, -1, -1)):           # the rest of an English name
        for k in order:
            j = k - 1 if order.step > 0 else k + 1
            t = tokens[k][0]
            if eng[j] and not eng[k] and near(min(j, k), max(j, k)) and len(t) > 2 and not t.isupper() and t.isalpha() and t.lower() not in LOCAL \
                    and (t.lower() in BESIDE or not own(t.lower())) and english(t.lower()):
                eng[k] = True
    out = []
    for k, (t, span, ws) in enumerate(tokens):
        if eng[k] and english(t.lower()):
            ws = [t.lower() + "~"]
        elif ws == [t.lower()] and re.search("[A-Z]{2}", t):
            new, change = [], False
            for p in re.split("[-‐‑]", t):
                m = re.fullmatch("([A-Z]{2,5})['’]?([a-z]{0,3})", p)
                if m and by_letters(m[1]) and p.lower() not in function and (not m[2] or m[2] in endings):
                    new.append(m[1].lower() + "=" + m[2])
                    change = True
                elif new and p.lower() in endings and new[-1][-1] == "=":
                    new[-1] += p.lower()
                elif p:
                    new.append(p.lower())
            ws = new if change else ws
        out.append((t, span, ws))
    return out


def said(word: str, sounds: dict[str, str]) -> str:
    """The English word in the sounds of the borrowing language. A weak vowel, and the open one of "lot" and
    "Marta", are said as they are written."""
    ps = SOUNDS.get(word) or english(word) or ()
    vowels = re.findall("[aeiou]+|(?<=[^aeiou])y", word.removesuffix("e") if len(word) > 3 else word)
    same = len(vowels) == sum(p[0] in VOWELS for p in ps)
    out, k = [], 0
    for p in ps:
        x = sounds.get(p, p)
        if p[0] in VOWELS:
            letter = vowels[k] if same else ""
            if p == "ɑ":
                x = sounds["a" if letter == "a" or not letter and "o" not in word else "o"]
            elif p == "ə" and len(letter) == 1:
                x = sounds.get("ə" + letter, x)
            elif p == "ɜ˞" and k and not re.search("[^i]erv|versi|merc", word):      # Cooper, Jefferson
                x = sounds["ə˞"]
            k += 1
        out.append(x)
    return "".join(out)


_NTH = {str(k + 2): w for k, w in enumerate("second nd|third rd|fourth th|fifth th|sixth th|seventh th|eighth th|ninth th|tenth th".split("|"))}


def rates(tokens: list, text: str, unit: dict[str, str], per: dict[str, str], times: str, parts: dict[str, str]) -> list:
    """"km/h", "Mbit/s" and "km2" with or without a number, "4x4" and "1/5". `unit`: units said so without a
    number too; `per`: what follows a stroke; `parts`: fractions."""
    out, skip = [], False
    for k, (t, (a, b), ws) in enumerate(tokens):
        if skip:
            skip = False
            continue
        low = t.lower()
        n, (c, d), _ = tokens[k + 1] if k + 1 < len(tokens) else ("", (0, 0), None)
        if k and text[a - 1:a] == "/" and tokens[k - 1][1][1] == a - 1 and tokens[k - 1][0].lower() in unit and low in per:
            ws = per[low].split()
        elif low in unit and ws == [low] and c == b and low + n in unit:            # 2 million km2
            ws, b, skip = unit[low + n].split(), d, True
        elif low in unit and ws == [low] and (len(low) > 1 and t != t.upper() or text[b:b + 1] == "/" and n.lower() in per):
            ws = unit[low + {"²": "2"}.get(text[b:b + 1], "")].split()
        elif t in _NTH and c == b and n.lower() == _NTH[t][-2:]:                      # 2nd
            ws, b, skip = [_NTH[t][:-2].strip() + "~"], d, True
        elif low in ("x", "×") and k and tokens[k - 1][0][-1:].isdigit() and n[:1].isdigit():
            ws = times.split()
        elif text[a:d] in parts and c == b + 1 and text[a - 1:a] != "/":
            ws, b, skip = parts[text[a:d]].split(), d, True
        out.append((t, (a, b), ws))
    return out
