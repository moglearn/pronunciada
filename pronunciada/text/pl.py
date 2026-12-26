"""Polish text front-end: standard Polish of Warsaw, read by rules alone.

A word is spelled into sounds, soft consonants first, then voicing is settled from right to left
(also against the next word), then ą and ę are written out by what follows them. The one-letter
prepositions w and z take their voice from the next word. Stress changes no sound and is not marked.

Symbols: cz sz ż dż are ʈʂ ʂ ʐ dʒ, and ś ź ć dź ń are ɕ ʑ tɕ dʑ ɲ. The speech model mostly writes the
soft ones sʲ zʲ tsʲ dzʲ nʲ: both are accepted. ʲ also marks soft lip and back sounds.
"""
from __future__ import annotations

import re

from . import _count
from . import _eu_common as C
from ._pl_counted import FORMS, amount, codes, counted
from ._rules import RuleG2P, shouted

VOICE = {"p": "b", "t": "d", "k": "g", "f": "v", "s": "z", "ʂ": "ʐ", "ɕ": "ʑ", "ts": "dz", "tʂ": "dʐ", "tɕ": "dʑ", "x": "x",
         "pʲ": "bʲ", "kʲ": "gʲ", "fʲ": "vʲ", "xʲ": "xʲ"}
MUTE = {b: a for a, b in VOICE.items()}
SURD, SONANT = frozenset(VOICE), frozenset(MUTE) - {"x", "xʲ"}
VOWEL = frozenset("aeiouyąęó")
SOFTENED = {"s": "ɕ", "z": "ʑ", "c": "tɕ", "n": "ɲ", "dz": "dʑ"}
LETTER = {"a": "a", "e": "ɛ", "o": "ɔ", "u": "u", "ó": "u", "y": "ɨ", "ą": "Ą", "ę": "Ę", "b": "b", "c": "ts", "ć": "tɕ",
          "d": "d", "f": "f", "g": "g", "h": "x", "j": "j", "k": "k", "l": "l", "ł": "w", "m": "m", "n": "n", "ń": "ɲ",
          "p": "p", "q": "k", "r": "r", "s": "s", "ś": "ɕ", "t": "t", "v": "v", "w": "v", "z": "z", "ź": "ʑ", "ż": "ʐ"}
GROUP = {"ch": "x", "cz": "tʂ", "dz": "dz", "dź": "dʑ", "dż": "dʐ", "sz": "ʂ"}
FOREIGN = {"á": "a", "à": "a", "â": "a", "ã": "an", "ä": "e", "å": "o", "æ": "e", "é": "e", "è": "e", "ê": "e", "ë": "e", "ě": "ie",
           "í": "i", "î": "i", "ï": "i", "ı": "y", "ò": "o", "ô": "o", "õ": "on", "ö": "e", "ø": "e", "ő": "e", "ú": "u", "ù": "u", "û": "u",
           "ü": "i", "ű": "i", "ý": "i", "ç": "s", "č": "cz", "ď": "dź", "ğ": "g", "ñ": "ń", "ň": "ń", "ř": "rz", "š": "sz", "ş": "sz",
           "ß": "s", "ť": "ć", "ž": "ż", "ð": "d", "þ": "t", "ľ": "l", "ț": "c", "ţ": "c", "ș": "sz", "ă": "a"}

# d + z, d + ż and r + z that belong to two parts of a word (prefix + root), written apart with "|"
APART = [(re.compile(p), r) for p, r in (
    (r"^((?:nie|bez|po|za)?(?:od|nad|pod|przed|ponad))(?=z(?!i)|ziem|zim|ż)", r"\1|"),
    (r"(mar)(?=z[nł])", r"\1|"), (r"(zamar)(?=za)", r"\1|"), (r"^((?:ob)?mier)(?=zi[łl]?$|zł)", r"\1|"), (r"^(tar)(?=zan)", r"\1|"),
    (r"^(z)(?=i(?:dent|nte|ndyw|nfor|zol|lustr|gnor|ron|mprow))", r"\1|"))]
# where i or u after a prefix keeps a syllable of its own
AU_APART = re.compile(r"^(?:nie)?(?:na|za|pra)u|muzeu|liceu|jubileu|mauzoleu|kolos?eu|petroleu|^nieu|^przeu|^poprzeu")

# n + i + vowel in borrowed words keeps a j: Japonia, linia
LOAN_NIA = re.compile(r"(?:pi|li|mi|gi|ma|[aeo]lba|[lrhc]o|po|do|to|ło|mo|ifor|ofo|ofi|hiszpa|arme|esto|bryta|germa|ruma|jorda|ukrai|kampa|kompa|"
                      r"da|ta|itua|estę|igra|tryto|cylia|bego|petu|[uy]|ste|fi|ge|nome)ni(?:a|ę|ą|om|ami|ach|o)$")
NATIVE_NIA = re.compile(r"(?:ani|eni|kuch|stud|suk|świąty|gospody|uczel|bogi|ani|dy|go|ko|do|pa|ło|sko|to)ni[aeoęą]")

# borrowed words and names, respelled the way a Polish reader says them; endings are added back
NAMES = dict(x.split() for x in """
air er;airbus erbus;airlines erlajns;airways erłejs;alex aleks;alliance alajans;and end;angeles andżeles;apple epyl;
avenger awendżer;baby bejbi;backstroma bekstroma;bacon bejkon;baker bejker;beatles bityls;beauty bjuti;bill bil;
black blek;blacks bleks;blake blejk;blues blus;bluetooth blutuf;boeing boing;bordeaux bordo;bowyer bojer;
brainstorming brejnstormink;brevis brewis;brian brajan;brisbane brizbejn;brother brader;brown brałn;brunch brancz;
bryan brajan;bush busz;business biznes;california kalifornia;cambridge kembrydż;camille kamil;canada kanada;
capitals kapitals;carolyn karolajn;carter karter;casey kejsi;casting kastink;champions czempions;charles czarls;
charlotte szarlot;chase czejs;chatham czatam;cheeseburger czisburger;chicago szikago;chicken cziken;chile czile;
chips czips;chipsy czipsy;chopin szopen;chopina szopena;chrome chrom;city sity;clara klara;clinton klinton;college koledż;
colorado kolorado;cook kuk;cool kul;cooper kuper;craigslist krejgslist;cream krim;cup kap;daily dejli;dallas dalas;
danielle daniel;david dejwid;design dizajn;deutsche dojcze;diego djego;disney disnej;dreamer drimer;drive drajw;
e-book ibuk;e-mail imejl;edwards edłards;einstein ajnsztajn;electoral elektoral;electric elektrik;email imejl;
extreme ekstrim;facebook fejsbuk;falcone falkone;feedback fidbek;fitness fitnes;gate gejt;flyer flajer;francisco francisko;
frequent frikłent;freud frojd;game gejm;garcia garsija;gates gejts;george dżordż;georgia dżordżia;glasgow glazgoł;
gmail dżimejl;google gugyl;gordon gordon;gore gor;gosling gosling;green grin;greene grin;hale hejl;hampshire hempszyr;
hancock henkok;happening hepenink;hardware hardłer;harry hary;harvard harward;hobby hobi;hollywood holiłud;house hałs;
houston hjuston;howard hałard;howe hał;hsieh szie;ice ajs;instagram instagram;iphone ajfon;island ajland;jack dżek;
jackson dżekson;james dżejms;jazz dżez;jean żan;jeans dżins;jeep dżip;jeff dżef;jeffersona dżefersona;jennifer dżenifer;
jerry dżery;jimenez himenes;jobs dżobs;jochemsen johemsen;joe dżo;john dżon;johnson dżonson;jorge horhe;jose hose;
journal dżurnal;jr dżunior;juan huan;ketchup keczup;king king;lady lejdi;lake lejk;league lig;leasing lizink;lee li;
lewis luis;liberation liberejszyn;line lajn;lines lajns;linkedin linktin;live lajf;livingstone liwinkston;louis lui;
lunch lancz;macbeth makbet;machu maczu;mail mejl;management menedżment;manager menedżer;manchester menczester;
massachusetts masaczusets;mccord makkord;mcmurdo makmurdo;miami majami;michael majkel;michelle miszel;michigan miszigan;
microsoft majkrosoft;mike majk;mission miszyn;missouri mizuri;moore mur;murray marej;myspace majspejs;mystic mistik;naked nejkid;
nations nejszyns;nature nejczer;netflix netfliks;new nju;news njus;nicholas nikolas;nicklasa niklasa;north nort;
oakland okland;office ofis;oiapoque ojapok;oneworld łanłorld;onion onion;online onlajn;open ołpen;outsourcing ałtsorsink;
ovechkin owieczkin;oyapock ojapok;peeling pilink;pennsylvania pensylwania;peter piter;peugeot peżo;phnom pnom;
picchu pikczu;pierre pier;pittsburg picburg;podcast podkast;pittsburgh picburg;potter poter;power pałer;price prajs;prix pri;pryce prajs;
puerto płerto;quebec kebek;queen kłin;raymond rejmond;ray rej;reagan regan;reed rid;reid rid;renault reno;research riserdż;
reuters rojters;rock rok;roe roł;romney romnej;roy roj;running ranink;ryan rajan;saarinen sarinen;saint sejnt;
schumacher szumacher;science sajens;scooter skuter;scotland skotland;scott skot;sean szon;seattle sijatl;service serwis;
sexy seksi;shakespeare szekspir;shannessy szanesy;shark szark;show szoł;simon sajmon;simpson simpson;site sajt;
skype skajp;slam slem;smartfon smartfon;smartphone smartfon;smith smit;smoothie smufi;software softłer;soleil solej;sound saund;
spotify spotifaj;stanley stenlej;stardust stardast;stephen stiwen;steve stiw;steven stiwen;stewart stjuart;stone ston;
street strit;são sao;team tim;texas teksas;the de;thomas tomas;tiktok tiktok;times tajms;tokyo tokio;tracey trejsi;
trump tramp;tweet tłit;twin tłin;twitter tłiter;tyler tajler;united junajtid;university juniwersity;valley walej;
vancouver wankuwer;versailles wersal;virginia wirdżinia;wade łejd;wales łejls;walker łoker;wall łol;war łor;
washington łoszynkton;watson łotson;webster łebster;weekend łikend;wembley łemblej;west łest;western łestern;
whatsapp łotsap;whiskey łiski;whisky łiski;white łajt;whitehall łajthol;wi łi;wi-fi łifi;wikinews łikinjus;will łil;
william łiljam;williams łiljams;wilson łilson;windows łindows;winfrey łinfrej;wise łajz;world łorld;wright rajt;
yahoo jahu;yard jard;york jork;young jang;youtube jutub;albuquerque albukerke;capuzzo kapuco;casas kasas;chaco czako;cuerden kłerden;colbert kolbert;
curtis kertis;dominicana dominikana;fonesca foneska;greely grili;guinness gines;inc ink;joseon dżoson;lemieux lemie;
piccolo pikolo;skyteam skajtim;st sejnt;tours turs;xinhua sinhua;xiaoping siaoping;cadwalder kadwalder;corp korp;zachary zakary;zmapp zetmap;zoom zum;zuckerberg zakerberg""".split(";"))
ENDINGS = ("'owie", "'ego", "'emu", "'owi", "'ach", "'ami", "'em", "'om", "'ów", "'a", "'u", "'y", "'e", "'i", "'s",
           "owi", "ami", "ach", "em", "om", "ów", "ie", "a", "u", "y", "e", "i", "s")
MUTE_E = frozenset(("google", "apple", "iphone", "youtube", "blake", "smartphone"))

# frequent words said otherwise than they are spelled, respelled (the usual way first)
WORDS = {
    "jabłko": ["japko"], "jabłka": ["japka"], "wszystko": ["fszystko", "szystko"], "wziąć": ["wziąć", "wziąść"],
    "bóg": ["buk", "buh"], "unesco": ["unesko"], "nato": ["nato"],
    "tsunami": ["cunami"], "pizza": ["pica"], "pizzy": ["picy"], "pizzę": ["picę"], "mozzarella": ["mocarela"], "jury": ["żiri"], "jacuzzi": ["dżakuzi", "jakuzi"], "menu": ["meni", "menu"],
    "acta": ["akta"], "cappuccino": ["kapuczino"], "covid": ["kowid", "kowit"], "bonjour": ["bążur"], "quiz": ["kłis"], "whisky": ["łiski"], "blues": ["blus"],
}

# numerals whose ć is lost or merged before the next part: sześćdziesiąt, pięćset
NUMERAL = (("sześćdz", "szeźdz"), ("pięćdz", "pieńdz"), ("dziewięćdz", "dziewieńdz"), ("sześćs", "szejs", "sześs"), ("pięćs", "pieńc", "pieńćs"),
           ("dziewięćs", "dziewieńc", "dziewieńćs"), ("piętna", "pietna"), ("dziewiętna", "dziewietna"))

NAME_OF = {"a": "a", "b": "be", "c": "ce", "d": "de", "e": "e", "f": "ef", "g": "gie", "h": "ha", "i": "i", "j": "jot", "k": "ka", "l": "el", "ł": "eł",
           "m": "em", "n": "en", "o": "o", "p": "pe", "q": "ku", "r": "er", "s": "es", "t": "te", "u": "u", "v": "fał", "w": "wu", "x": "iks",
           "y": "igrek", "z": "zet", "ś": "eś", "ż": "żet", "ź": "ziet", "ć": "cie", "ó": "u"}
SPELLED = {"gps": "dżi pi es", "usa": "u es a", "dna": "de en a", "suv": "suf", "dvd": "di wi di", "pbs": "pi bi es", "fbi": "ef bi aj", "cia": "si aj ej",
           "qvc": "kju wi si", "utc": "u te ce",
           "usgs": "u es gie es", "ucla": "u ce el a", "usaf": "u es a ef", "nba": "en bi ej", "bbc": "bi bi si", "cnn": "si en en", "aol": "a o el", "ufo": "ufo", "hiv": "hif", "ip": "aj pi", "vip": "wip", "tv": "te fał",
           "ms": "em es", "pc": "pe ce", "ue": "u e", "eu": "e u", "ai": "ej aj", "rem": "rem"}

ORD_UNIT = {1: "pierwsz", 2: "drug", 3: "trzec", 4: "czwart", 5: "piąt", 6: "szóst", 7: "siódm", 8: "ósm", 9: "dziewiąt", 10: "dziesiąt",
            11: "jedenast", 12: "dwunast", 13: "trzynast", 14: "czternast", 15: "piętnast", 16: "szesnast", 17: "siedemnast",
            18: "osiemnast", 19: "dziewiętnast", 20: "dwudziest", 30: "trzydziest", 40: "czterdziest", 50: "pięćdziesiąt",
            60: "sześćdziesiąt", 70: "siedemdziesiąt", 80: "osiemdziesiąt", 90: "dziewięćdziesiąt", 100: "setn", 200: "dwusetn", 300: "trzysetn",
            400: "czterysetn", 500: "pięćsetn", 600: "sześćsetn", 700: "siedemsetn", 800: "osiemsetn", 900: "dziewięćsetn", 1000: "tysięczn", 2000: "dwutysięczn"}
# numbers after a preposition or a noun of measure (od 10 do 15, z wynikiem 76): one form for the genitive and the locative
OBLIQUE = {1: "jednego", 2: "dwóch", 3: "trzech", 4: "czterech", 5: "pięciu", 6: "sześciu", 7: "siedmiu", 8: "ośmiu", 9: "dziewięciu", 10: "dziesięciu",
           20: "dwudziestu", 30: "trzydziestu", 40: "czterdziestu", 50: "pięćdziesięciu", 60: "sześćdziesięciu", 70: "siedemdziesięciu",
           80: "osiemdziesięciu", 90: "dziewięćdziesięciu", 100: "stu", 200: "dwustu", 300: "trzystu", 400: "czterystu", 500: "pięciuset",
           600: "sześciuset", 700: "siedmiuset", 800: "ośmiuset", 900: "dziewięciuset"} | {n: ORD_UNIT[n] + "u" for n in range(11, 20)}
TAKES_OBLIQUE = frozenset("""z ze od do dla przy bez około ok poniżej powyżej spośród wśród ostatnich pierwszych tych poziomie wynikiem wysokości
                          szerokości długości głębokości odległości powierzchni prędkości wadze temperaturze liczbie ciągu przeciągu okolicach""".split())
# numbers inside a compound adjective: 64-letni, 360-kilometrowy, XVII-wieczny
JOINED = {1: "jedno", 2: "dwu", 3: "trzy", 4: "cztero", 100: "stu", 200: "dwustu", 300: "trzystu", 400: "czterystu", 500: "pięćset", 600: "sześćset",
          700: "siedemset", 800: "osiemset", 900: "dziewięćset", 1000: "tysiąc"} \
    | {n: w[:-1] + "o" for n, w in OBLIQUE.items() if 4 < n < 100}
FEMININE = frozenset("""osoby godziny minuty sekundy doby noce dekady mile stopy uncje tony kobiety dziewczyny strony grupy drużyny bramki asysty książki
                     części rzeczy próby rundy sztuki kopie wersje stacje litery szkoły wyspy firmy partie sesje kategorie linie
                     h t s min sek godz""".split())
HALF_FEMININE = FEMININE | frozenset("mili uncji".split())                 # 1,5 godziny: półtorej
PERSONS = re.compile(r"^(?:ludzi|mężczyzn|członków|uczestników|zawodników|robotników|przeciwników|pracowników|mieszkańców|strażaków|widzów|więźniów|świadków|turystów|"
                     r"gości|chłopców|uczniów|\w+(?:kanów|jczyków|jantów|udentów|cjentów|ydentów|owców|żerów|ierzy|karzy))$")
MONTHS = frozenset("stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia".split())
OF_ORDINAL = MONTHS | frozenset("roku r wieku w stulecia".split())
ROMAN = {"i": 1, "v": 5, "x": 10}
LOCATIVE = frozenset("w we na po o przy".split())
FEMININE_LOCATIVE = re.compile(r"(?:rundzie|minucie|godzinie|połowie|kolejce|lidze|części|dekadzie|klasie|kategorii|edycji|serii|pozycji|dywizji|rocznicy)$")

# prepositions: said as one with the next word, so their last sound keeps its voice before a vowel or m n l r j ł
PROCLITIC = frozenset("w z od nad pod przed przez bez ob spod znad sprzed poprzez".split())


def _roman(s: str) -> int:
    v = [ROMAN[c] for c in s]
    return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))


def _split(n: int) -> list[int]:
    """468 -> 400, 60, 8"""
    return [v for v in ([n // 100 * 100] + ([n % 100] if n % 100 < 20 else [n % 100 // 10 * 10, n % 10])) if v]


def _oblique(n: int) -> list[str]:
    if n >= 1000000:
        return []
    k, low = n // 1000, n % 1000
    form = lambda m: [OBLIQUE[v] if v > 1 or m == 1 == n else "jeden" for v in _split(m)]
    return (["tysiąca"] if k == 1 else form(k) + ["tysięcy"] if k else []) + form(low)


def _joined(n: int) -> str:
    return JOINED[n] if n in JOINED else "".join(JOINED[v] for v in _split(n))


def spell(word: str) -> list[str]:
    """Letters -> sounds, before voicing; Ą and Ę stand for the nasal vowels, "|" for a seam."""
    for rx, by in APART:
        word = rx.sub(by, word)
    loan = bool(LOAN_NIA.search(word)) and not NATIVE_NIA.search(word)
    keep_u = AU_APART.search(word)
    out: list[str] = []
    i, n = 0, len(word)
    while i < n:
        ch, two = word[i], word[i:i + 2]
        if ch == "|":
            i += 1
            continue
        k, s = 1, LETTER.get(ch)
        if two == "rz":
            k, s = 2, "ʂ" if out and out[-1] in SURD else "ʐ"
        elif two in GROUP:
            k, s = 2, GROUP[two]
        elif ch == "x":
            out.append("k")
            s = "s"
        elif ch == "i":
            s = "i"
            if out and word[i - 1] in VOWEL and i + 1 < n and word[i + 1] in VOWEL:
                s = "j"
        elif ch == "u" and i and word[i - 1] in "ae" and not keep_u:
            s = "w"
        if s is None:
            i += 1
            continue
        nxt = word[i + k: i + k + 1]
        if nxt == "i" and ch not in VOWEL and ch != "j":
            after = word[i + k + 1: i + k + 2]
            soft = SOFTENED.get(two if two == "dz" else ch if k == 1 else "")
            if soft:
                out.append(soft)
                if after and after in VOWEL:
                    if (ch == "n" and (loan and after != "i" or after == "i")) or (ch != "n" and after == "i"):
                        out.append("J")
                    i += k + (after != "i")
                    i += after == "i" and 1
                    continue
                i += k
                continue
            if after and after in VOWEL:
                if s in ("t", "d", "r", "l", "ts", "tʂ", "ʂ", "ʐ", "dʐ"):
                    out += [s, "j"]
                else:
                    out.append(s + "ʲ")
                i += k + 1
                continue
            if s in ("k", "g", "x", "p", "b", "f", "v", "m"):
                out.append(s + "ʲ")
                i += k
                continue
        out.append(s)
        i += k
    return out


def _lead(word: str) -> str:
    """The first sound of the next word."""
    if not word:
        return ""
    s = settle(spell(respell(word)[0])[:5] + ["a"], "")
    return s[0] if s else ""


HARD_OF = {"s": "ɕ", "z": "ʑ", "n": "ɲ"}
SOFT = frozenset(("ɕ", "ʑ", "tɕ", "dʑ"))


def settle(ps: list[str], lead: str, proclitic: bool = False) -> list[str]:
    """Voicing from right to left, soft and hard neighbours, doubled hissing sounds."""
    ps = list(ps)
    if len(ps) > 1 and ps[-1] == "w" and ps[-2] in SURD | SONANT:       # mógł, poszedł: the ł is hardly there
        return settle(ps[:-1], lead) + ["w"]
    n = len(ps)
    for i in range(n - 1, -1, -1):
        p = ps[i]
        if p not in SURD and p not in SONANT:
            continue
        nx = ps[i + 1] if i + 1 < n else None
        if nx is None:
            if lead in SURD:
                p = MUTE.get(p, p)
            elif lead in SONANT:
                p = VOICE.get(p, p)
            elif not proclitic or not lead:
                p = MUTE.get(p, p)
        elif nx in SURD:
            p = MUTE.get(p, p)
        elif nx in SONANT and nx not in ("v", "vʲ"):
            p = VOICE.get(p, p)
        ps[i] = p
    for i in range(1, n):                                       # kw, trz: the voice of the first one wins
        if ps[i] in ("v", "vʲ") and ps[i - 1] in SURD:
            ps[i] = MUTE[ps[i]]
    for i in range(n - 2, -1, -1):
        a, b = ps[i], ps[i + 1]
        if a in HARD_OF and (b in SOFT or a == "n" and b == "ɲ"):
            ps[i] = HARD_OF[a]
    return ps


def respell(word: str) -> list[str]:
    """Words with a reading of their own and foreign names, in Polish spelling."""
    w = word.replace("’", "'").replace("ʼ", "'").replace("`", "'")
    if w in WORDS:
        return WORDS[w]
    if w in NAMES:
        return [NAMES[w]]
    for e in ENDINGS:
        if w.endswith(e) and len(w) > len(e) + 2:
            stem = w[: -len(e)]
            if stem + "e" in MUTE_E:
                stem += "e"
            if stem in NAMES and (e[0] == "'" or len(stem) > 3):
                tail = e.lstrip("'")
                return [NAMES[stem] + ("i" if tail[0] == "e" and NAMES[stem][-1] in "kg" else "") + tail]
    w = re.sub(r"(?<=[^aeiou])[yi]'e", "ie", "".join(FOREIGN.get(c, c) for c in w)).replace("'", "")
    for a, *by in NUMERAL:
        if w.startswith(a):
            return [b + w[len(a):] for b in by]
    w = re.sub(r"(?<=[aeou])y|^y(?=[aeou])", "j", w)
    w = re.sub(r"gu(?=[ie])", "g", w)                           # Guinness
    w = re.sub(r"(?<![jś])sc(?=[ou]|a(?!l))|cc(?=[aou])", lambda m: "sk" if m[0] == "sc" else "k", w)       # overscan, but miejsca, scalić
    w = re.sub(r"(?<=[aeiou])ct(?!w)", "kt", w)                 # Erectus, but rolnictwo
    if w.endswith("ah"):                                        # Utah, Savannah: the h is often silent
        return [w, w[:-1]]
    doubled = re.search(r"([bdfglmprst])\1", w) and not re.match(r"(?:nie|po)?(?:od|nad|pod|przed)d|roz+", w)
    if doubled and re.match(r"c[aourl]", w) \
            or re.search(r"[qxv]|sh|th|ph|kh|dh|bh|(?<![kz])oo[dkmnltprs]|^sch[nmwu]|ee[^dl]|ck(?![iaoąu])|gh|^wh", w):
        w = foreign(w)
    return [w]


def foreign(w: str) -> str:
    """The letter groups of English and other names."""
    w = re.sub(r"cc(?=[eiy])", "kc", w)
    for a, b in (("sch", "sz"), ("tch", "cz"), ("sh", "sz"), ("ph", "f"), ("tion", "szyn"), ("ght", "jt"), ("gh", "g"), ("th", "t"), ("kh", "k"), ("dh", "d"), ("bh", "b"), ("zh", "ż"), ("ck", "k"), ("oo", "u"),
                 ("ee", "i"), ("quee", "kłi"), ("que", "k") if w.endswith("que") else ("qu", "kw"), ("qu", "kw"), ("q", "k"), ("v", "w")):
        w = w.replace(a, b)
    w = re.sub(r"c(?=[aoulrt]|$)", "k", w)
    return re.sub(r"(?<=[^aeiouyrcsd])y$", "i", re.sub(r"^wh", "ł", w))


NASAL = {"p": "m", "b": "m", "pʲ": "m", "bʲ": "m", "t": "n", "d": "n", "ts": "n", "dz": "n", "tʂ": "n", "dʐ": "n",
         "tɕ": "ɲ", "dʑ": "ɲ", "k": "ŋ", "g": "ŋ", "kʲ": "ŋ", "gʲ": "ŋ"}
SHOW = {"tʂ": "ʈ͡ʂ", "dʐ": "d͡ʒ", "tɕ": "t͡ɕ", "dʑ": "d͡ʑ", "ts": "t͡s", "dz": "d͡z", "J": "(j)"}


SOFT_LIP_BACK = frozenset(("pʲ", "bʲ", "fʲ", "vʲ", "mʲ", "kʲ", "gʲ", "xʲ"))       # always soft before i: not marked there


def write(ps: list[str]) -> str:
    out = []
    for i, p in enumerate(ps):
        nx = ps[i + 1] if i + 1 < len(ps) else ""
        if p in "ĄĘ":
            v = "ɔ" if p == "Ą" else "ɛ"
            if nx in NASAL:
                out += [v, NASAL[nx]]
            elif nx in ("w", "l"):
                out.append(v)
            elif not nx:
                out += [v, "w"] if p == "Ą" else [v]
            else:
                out += [v, "ɲ" if nx in ("ɕ", "ʑ") else "n"]
            continue
        if p == "n" and nx in ("k", "g", "kʲ", "gʲ"):
            p = "ŋ"
        q = SHOW.get(p, p)
        if nx == "i":
            q = "(j)" if p == "j" else p[0] if p in SOFT_LIP_BACK else q
        if p not in "aɛiɔuɨ" and nx in (p, p + "ʲ") or p in ("t", "d") and nx in ("ts", "dz", "tʂ", "dʐ", "tɕ", "dʑ") \
                or p == "w" and not nx and i and (ps[i - 1] in SURD or ps[i - 1] in SONANT):
            q = "(" + q + ")"
        out.append(q)
    return "".join(out)


class PolishG2P(RuleG2P):
    lang = "pl"
    # one sound that the speech model writes in several ways
    ALSO = {"a": "ɑ", "ɔ": "o", "ŋ": "n", "ʈʂ": "tʂ tʃ", "ʂ": "ʃ", "ʐ": "ʒ", "dʒ": "ɖʐ dʐ",
            "ɕ": "sʲ", "ʑ": "zʲ", "tɕ": "tsʲ", "dʑ": "dzʲ", "ɲ": "nʲ"}
    SHORT = {"tzn": "to znaczy", "tzw": "tak zwany", "itp": "i tym podobne", "godz": "godzina", "ok": "około", "ds": "do spraw", "r": "roku",
             "w": "wieku", "tys": "tysięcy", "mln": "milionów", "mld": "miliardów", "ul": "ulica", "św": "święty", "prof": "profesor", "inż": "inżynier",
             "mgr": "magister", "l": "lat", "im": "imienia", "al": "aleja", "ang": "angielski", "łac": "łaciński", "wg": "według", "jr": "junior", "m": "między", "in": "innymi",
             "min": "minut", "sek": "sekund", "tel": "telefon", "zł": "złotych", "gr": "groszy", "str": "strona", "zob": "zobacz", "por": "porównaj", "ww": "wyżej wymieniony", "tj": "to jest"}
    WORDS = frozenset(("ok", "w", "r", "m", "l", "in", "im", "al", "min", "por", "str", "ang", "tel", "gr", "ds"))
    UNIT = {"g": "gramów", "l": "litrów", "ha": "hektarów", "t": "ton", "s": "sekund", "min": "minut", "zł": "złotych", "gr": "groszy", "ml": "mililitrów",
            "mm2": "milimetrów kwadratowych", "cm2": "centymetrów kwadratowych", "m3": "metrów sześciennych", "cm3": "centymetrów sześciennych",
            "h": "godzin", "godz": "godzin", "sek": "sekund", "mph": "mil na godzinę", "Mb": "megabitów", "tys": "tysięcy", "mln": "milionów", "mld": "miliardów", "W": "watów", "V": "woltów", "MB": "megabajtów", "GB": "gigabajtów"}
    SIGN = {"£": "funtów", "¥": "jenów", "&": "i", "+": "plus", "=": "równa się", "°C": "stopni celsjusza", "°F": "stopni fahrenheita"}

    COUNT = _count.COUNT["pl"] + ";1000000000 miliard;2000000000 < miliardy;5000000000 < miliardów"
    HOURS = False                   # _figure

    def number(self, digits: str) -> list[str] | None:
        """22 500: dwadzieścia dwa tysiące pięćset; 2,5: dwa i pół."""
        m = re.fullmatch(r"(\d{1,3}),5", digits)
        if m and int(m[1]) > 1:
            return self.number(m[1]) + ["i", "pół"]
        w = super().number(digits)
        return re.sub(r"\b(dwa|trzy|cztery) (tysi|mili)(?:ęcy|(on|ard)ów)\b", lambda m: f"{m[1]} {m[2]}" + (m[3] + "y" if m[3] else "ące"), " ".join(w)).split() if w else w

    def _tokens(self, text):
        toks = super()._tokens(text)
        shout = shouted(text)
        out = []
        for k, (t, span, parts) in enumerate(toks):
            after = toks[k + 1][0].lower() if k + 1 < len(toks) else ""
            back, behind = (toks[k - 1][0], text[toks[k - 1][1][1]:span[0]]) if k else ("", "")
            ahead = text[span[1]:toks[k + 1][1][0]] if k + 1 < len(toks) else ""
            said = out[-1][2] or [] if out else []
            nominal = re.sub(r"\D", "", t) if t[:1].isdigit() else str(_roman(t.lower())) if re.fullmatch(r"X{0,3}(?:I[VX]|VI{0,3}|I{2,3}|X)|X{1,3}I{0,3}|I", t) else ""
            if len(t) == 1 and t in "IVX" and not (after in OF_ORDINAL and ahead == " " and not (after == "w" and text[toks[k + 1][1][1]:][:1] != ".") or after.startswith("wojn") or t != "I" and back[:1].isupper() and behind == " "):
                nominal = ""                                    # a letter, or "i" at the start
            if nominal and (t[0] in "IVX" or (len(nominal) < 5 and nominal == t and after in OF_ORDINAL and not (after == "w" and text[toks[k + 1][1][1]:][:1] != "."))):
                parts = self.ordinal(int(nominal), "a" if after == "wojna" else "ej" if after in ("wojny", "wojnie") else "ą" if after == "wojną"
                                     else "ym" if after in ("roku", "r", "wieku", "w") and k and toks[k - 1][0].lower() in ("w", "we", "po")
                                     else "ego" if after in OF_ORDINAL else "y") or parts
            elif t in ("h", "godz", "s", "sek") and behind == "/":
                parts = ["na", "godzinę" if t[0] in "hg" else "sekundę"]
            elif parts and back[:1].isdecimal() and (t in self.UNIT or t in self.SIGN or t in self.SHORT) and parts[0] in FORMS["pl"]:
                how = amount(back, "pl")                        # after "od 2" and the like the word is as for many
                parts = counted(parts, 2 if said == ["jednego"] else 3 if how < 2 and said[-1:] and said[-1] in OBLIQUE.values() else how, "pl")
            elif t in ("w", "W", "r", "l") and parts != [t.lower()] and not (back[:1].isdecimal() or t != "l" and back.isupper() and t.islower()):
                parts = [t.lower()]                             # George W. Bush
            elif t.lower() == "św" and after:
                parts = ["świętej" if after[-1] in "yi" else "świętego" if after[-1] == "a" and after not in ("anna", "barbara", "maria", "teresa", "katarzyna", "jadwiga")
                         else "święta" if after[-1] == "a" else "święty"]
            elif t == "godz" and k and toks[k - 1][0].lower() in ("o", "po"):
                parts = ["godzinie"]
            elif parts and t in ("1,5", "1.5"):
                parts = ["półtorej" if after in HALF_FEMININE else "półtora"]
            elif parts and t.isdigit() and ahead == "/" and after.isdigit() and int(t) < int(after) < 11 and behind != "/":     # 1/5
                parts = {1: ["jedna"], 2: ["dwie"]}.get(int(t), parts)
            elif parts and t.isdigit() and behind == "/" and back.isdigit() and int(back) < int(t) < 11 and ahead != "/":
                parts = self.ordinal(int(t), "a" if back == "1" else "e" if back in "234" else "ych")
            elif parts and t.isdigit() and int(t) < 1000 and re.match(r"\.(?:,| [^\W\d_A-ZĆŁŚŹŻ]| \d+\. [a-z])", text[span[1]:]) and back.lower() not in ("lata", "latach", "lat"):
                parts = self.ordinal(int(t), self._ending(toks, k)) or parts
            elif parts and text[span[0]].isdecimal() and re.fullmatch(r"\d+|\d{1,3}(?:[ .\u00a0\u202f]\d{3})+", t):
                parts = self._figure(text, toks, k)
                if not parts:
                    continue
            elif re.fullmatch(r"[XVI]+-wieczn\w+", t):
                parts = [_joined(_roman(t.partition("-")[0].lower())) + t.partition("-")[2]]
            elif parts and t.lower() in SPELLED and t.isupper():
                parts = SPELLED[t.lower()].split()
            elif parts and t.isupper() and not shout and 1 < len(t) < 6 and t.isalpha() and t.lower() not in self.SHORT and (len(t) < 4 or not re.search("[AEIOUY]", t)):
                parts = [NAME_OF.get(c, c) for c in t.lower()]
            elif parts and t in ("e", "n") and [x[0] for x in toks[k - (t == "n") - (2 if t == "e" else 0):][:3]] == ["p", "n", "e"]:
                parts = ["naszą"] if t == "n" else ["erą"]
            elif t == "p" and [x[0] for x in toks[k:k + 3]] == ["p", "n", "e"]:
                parts = ["przed"]
            out.append((t, span, parts))
        return codes(out, text, NAME_OF, "kropka", "wu wu wu")

    def _ending(self, toks, k) -> str:
        """The ending of an ordinal written with a dot (1. i 3. pułku), from the noun after it and the preposition before."""
        i, j = k - 1, k + 1
        while j < len(toks) and (toks[j][0].isdigit() or toks[j][0] in ("i", "oraz", "lub", "a")):
            j += 1
        while i >= 0 and (toks[i][0].isdigit() or toks[i][0] in ("i", "oraz", "lub", "a")):
            i -= 1
        noun, prep = toks[j][0].lower() if j < len(toks) else "", toks[i][0].lower() if i >= 0 else ""
        if prep in ("miejscu", "numerem"):
            return "ym"
        for tail, end in (("ej", "ej"), ("ego", "ego"), ("ym", "ym"), ("im", "ym"), ("em", "ym"), ("ych", "ych"), ("ich", "ych"), ("ą", "ą"), ("ę", "ą")):
            if noun.endswith(tail):
                return end
        if prep in LOCATIVE and noun[-1:] in ("e", "u", "i", "y") and not (prep in ("na", "po", "o") and noun.endswith("miejsce")):
            return "ej" if FEMININE_LOCATIVE.search(noun) else "ym"
        if noun[-1:] in ("y", "i"):
            return "ej"
        if noun[-1:] == "u" or noun[-1:] == "a" and prep in TAKES_OBLIQUE:
            return "ego"
        return {"a": "a", "e": "e", "o": "e"}.get(noun[-1:], "y")

    def _figure(self, text, toks, k) -> list[str] | None:
        """A number in figures, in the form its place in the sentence asks for (None: not said, the 00 of 10:00)."""
        t, (a, b), parts = toks[k]
        n = int(re.sub(r"\D", "", t))
        before = toks[k - 1][0].lower() if k else ""
        after = toks[k + 1][0].lower() if k + 1 < len(toks) else ""
        clock = lambda i, j: re.fullmatch(r"([01]?\d|2[0-4]):[0-5]\d", text[i:j]) and text[j:j + 1] != ":"
        if k + 1 < len(toks) and clock(a, toks[k + 1][1][1]) and before not in ("wynikiem", "stosunku") \
                or after in ("rano", "wieczorem") and n < 13:
            end = "ej" if before in ("o", "od", "do", "po", "przed", "około", "ok", "godz", "godzinie", "godziny") else "a"
            return self.ordinal(n, end) if n else parts
        if k and clock(toks[k - 1][1][0], b):
            return None if n == 0 else ["zero"] + parts if t[0] == "0" else parts
        if text[b:b + 1] == "-" and text[b + 1:b + 2].islower() and 0 < n < 1001 \
                and len(after) > 3 and not re.match(r"s?t(?:ego|emu|ych|ymi)$|[cm]iu", after):
            return [_joined(n)]
        if before in ("lata", "latach", "lat") and text[b:b + 1] == "." and n in ORD_UNIT and 9 < n < 100:
            return [ORD_UNIT[n] + ("e" if before == "lata" else "ych")]
        if before == "roku" and 1000 < n < 2100:
            return self.ordinal(n, "ym" if k > 1 and toks[k - 2][0].lower() in ("w", "we") else "ego") or parts
        if n < 1000 and PERSONS.search(after):                  # dwustu Amerykanów, osiemdziesięciu policjantów
            return _oblique(n)
        if before == "wynikiem" and text[b:b + 2].strip()[:1] == "%":
            return parts
        few = n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14)
        of = after.endswith("ów")
        if before in ("z", "ze") and n in (2, 3, 4) and after.endswith("mi"):
            return [{2: "dwoma", 3: "trzema", 4: "czterema"}[n]]
        year = 1099 < n < 2100 and not of
        if n and (before == "wieku" and after in ("lat", "miesięcy", "tygodni")
                  or before in TAKES_OBLIQUE and text[b:b + 1] != ":" and not year or few and of
                  or before in ("w", "we", "po", "o") and after.endswith(("ach", "ech", "ych"))):
            return _oblique(n) or parts
        if n % 10 == 2 and few and after in FEMININE:
            return parts[:-1] + ["dwie"]
        if n == 1 and after[-1:] in ("ę", "a"):
            return ["jedną" if after[-1] == "ę" else "jedna"]
        return parts

    def ordinal(self, n: int, end: str) -> list[str] | None:
        """1976, "ego" -> tysiąc dziewięćset siedemdziesiątego szóstego: the last two figures take the ending."""
        if not 0 < n < 10000:
            return None
        if n > 1000 and n % 100 == 0 and n % 1000:              # 1500
            return self.number(str(n - n % 1000)) + self.ordinal(n % 1000, end)
        head, tail = (n // 100 * 100, n % 100) if n % 100 else (0, n)
        out = (self.number(str(head)) or []) if head else []
        if n >= 2000 and head == 2000:
            out = ["dwa", "tysiące"]
        for v in ([tail] if tail in ORD_UNIT else [tail // 10 * 10, tail % 10]):
            if v not in ORD_UNIT:
                return self.number(str(n))
            s = ORD_UNIT[v]
            soft = s[-1] == "c" or s[-1] == "g" and end[0] in "ey"      # trzeci, drugi
            out.append(s + ("i" if soft else "") + (end[1:] if soft and end[0] == "y" else end))
        return out

    def _word(self, parts, shown, span, before, after, dropped):
        w = super()._word(parts, shown, span, before, after, dropped)
        for p in w.phones if w else ():
            for a in self.ALSO.get(p.ipa, "").split():
                p.add_alt(a, 0.0)                               # the same sound: no less likely than the first symbol
        said, ps = "".join(parts), w.phones if w else []
        for p, nx in zip(ps, ps[1:]):
            if p.ipa == "ɲ" and nx.ipa in ("tɕ", "dʑ"):         # część, pięć: n and ɲ are one sound here
                p.add_alt("n", C.P_COMMON)
            elif p.ipa == "ɲ" and nx.ipa in ("s", "ʂ", "z", "ʐ", "ɕ", "ʑ"):     # państwo: a nasal glide
                p.add_alt("j", C.P_COMMON)
            elif nx.ipa in ("f", "fʲ") and (p.ipa in SURD or p.ipa == "ʈʂ"):    # kwiat, twój: v in the west and south
                nx.add_alt(VOICE[nx.ipa], C.P_COMMON)
            elif p.ipa == "f" and nx.ipa == "ʂ" and "pierwsz" in said:          # the f is mostly dropped
                p.add_alt("", C.P_COMMON)
            elif p.ipa == "ʑ" and nx.ipa == "dʑ" and "sześćdz" in said:         # szejdziesiąt
                p.add_alt("j", C.P_COMMON)
        return w

    def say(self, word, before="", after=""):
        if len(word) == 1 and word not in "wz" and word not in VOWEL and word in NAME_OF:
            word = NAME_OF[word]
        ways = []
        lead = _lead(after)
        clitic = word in PROCLITIC
        for w in respell(word):
            ps = spell(w)
            if not ps:
                continue
            ways.append(write(settle(ps, lead, clitic)))
            if ps[-1] in SURD | SONANT and lead in SONANT and not clitic:
                ways.insert(-1, write(settle(ps, "", False)))   # read aloud, words mostly keep their own ending
            elif clitic and lead in SURD:
                ways.append(write(ps))                          # w and z on their own, in careful reading
                if ps == ["z"] and lead in ("ɕ", "ʂ", "tɕ", "tʂ"):
                    ways.append("ɕ" if "ɕ" in lead else "ʂ")
            elif ps[-1] == "Ą":
                ways.append(ways[-1][:-1] + "m")                # the nasal glide closed to m, in easy speech
        if word.endswith("izm"):
            ways.append(ways[0][:-2] + "sm")
        return list(dict.fromkeys(ways))


def build() -> PolishG2P:
    return PolishG2P()
