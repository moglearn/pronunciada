"""Czech text front-end: standard Czech as spoken in Bohemia, read by rules alone.

A word is spelled into sounds, then voicing is settled from right to left (also against the next
word). Stress is always on the first syllable, changes no sound and is not marked. The glottal stop
before a vowel is free in Czech: it is not asked for, but a preposition may be voiceless before it.
"""
from __future__ import annotations

import re

from . import _eu_common as C
from ._cs_counted import FEMININE, Counting
from ._pl_counted import codes
from ._rules import RuleG2P, shouted

VOICE = {"p": "b", "t": "d", "ť": "ď", "k": "g", "f": "v", "s": "z", "š": "ž", "c": "dz", "č": "dž", "ch": "h", "Ř": "ř"}
MUTE = {b: a for a, b in VOICE.items()}
SURD, SONANT = frozenset(VOICE), frozenset(MUTE)
VOWEL = frozenset("aáeéěiíyýoóuúů")
FOREIGN = {"à": "a", "â": "a", "ã": "a", "ä": "e", "å": "o", "ą": "on", "æ": "e", "è": "e", "ê": "e", "ë": "e", "ę": "en", "î": "i", "ï": "i", "ı": "i", "ò": "o",
           "ô": "o", "õ": "o", "ö": "e", "ø": "e", "ő": "e", "ù": "u", "û": "u", "ü": "i", "ű": "i", "ç": "s", "ć": "ť", "ğ": "g", "ñ": "ň", "ń": "ň", "ł": "l",
           "ľ": "l", "ĺ": "l", "ŕ": "r", "ś": "š", "ş": "š", "ș": "š", "ß": "s", "ţ": "c", "ț": "c", "ź": "ž", "ż": "ž", "ð": "d", "þ": "t", "ă": "a"}

# d t n stay hard before i in borrowed words: politika, univerzita, aktivní, studie, technický
HARD_I = re.compile(
    r"[gxwqf]|^(?:ne)?(?:anti|multi|dis|dill|dilok|etih|dust|kurti|intih|mussol|dig|dikt|dim|din|dipl|dire|diri|diz|divi[zd]|tita|titu|tib|tip|tito|nige|nika|nikol|nikar|nit?ro|optim|opti|parti|arkti|antarkti|"
    r"kontin|konti|konstit|institu|instin|instit|identi|kredit|kondi|medi|tradi|rutin|platin|admini|komuni|muni|mini|mani|moni|ani[mt]|uni(?!k[^á])|spiri|poziti|negati|"
    r"matem|patin|martin|latin|kombin|domin|termin|semin|elimin|milion|bakt|legit|kapit|sanit|arti|esteti|indi|konstant|santorin|sereng|serpenti|ordin|koordin|kandid|exped|akadem|palestin|argentin|"
    r"skandin|sardin|vitam|erotik|edi[cst]|audi|radi|stadi|studi|kardin)"
    r"|[dtn]i[aáeéiíoóuú]|ti(?:k|c[kt]|v|z|sm|st)|di(?:k|c[kt]|sm|st)|(?:[oaeiy]|ch)ni(?:k(?:[aouy]|$)|ck|z|sm|st)|ni[zs](?:[aeou]|m|t)|[tdn]i(?:t[aěyou]|tami)$"
    r"|centi|stimul|(?:^|kon)venti|[uo]ltim|intim|estim|legitim|bulletin|destin|kontin|konstantin|trénin|investi[cg]|prestiž|titan|homini|(?:tech|kli|mecha|bota|et|elektro|chro)ni[ck]|"
    r"(?:poli|kri|^e|poe|gene|e(?:st|sk)?te|(?:te|gra)ma|is|tak|op|mys|gnos|skep)tic[eií]|(?:komo|iden|en|akti|kvali|kvanti|uni)[dtv]it$|pesti[ck]|upani")
SOFT_I = re.compile(r"^(?:ne)?(?:dív|divadl|diví|divo|div[ěnu]|divok|tich|tisíc|nic|nik[dt]|nij|nit)|tis[kí]|tišt|jedin|rodin|hodin|dědi|chodi|vodi|rodič|čtin|štin|děti|"
                    r"dětin|radi[tl]|čisti|pusti|nosti(?!c)|místi|stih|zniči|vnit|(?:pro|vy|v|za|do|ú)nik|(?<!m)unik(?!át)|nikd|nikoli|kniz|^nizo|"
                    r"mladist|(?:cham|přívě|dr|svě|sví)tiv")
# and at the end of names and of borrowed words without endings
HARD_END = re.compile(r"(?:^audi|haiti|affiti|onfeti|engeti|(?:tor|art|ik|^m|sol|ell)ini|guarani|[aā]svati|rapati|etti|otti|anni)$")

# borrowed words and names, respelled the way a Czech reader says them; endings are added back
NAMES = dict(x.rsplit(" ", 1) for x in """
air ér;airlines érlajns;airways érvejs;albuquerque albukerke;all ól;alliance elajens;and end;angeles endželes;
apple epl;baby bejby;bay bej;beauty bjúty;black blek;blacks bleks;blake blejk;blues blús;boeing boing;bordeaux bordó;
avenger evendžr;mccord mekkord;nations nejšns;skyteam skajtým;whitehall vajthól;hooke huk;utah júta;walt volt;st sejnt;
award evórd;batchelor bečlr;bowyer bouer;cape kejp;casey kejsi;central sentrl;christchurch krajsčrč;falcone falkone;falconeho falkoneho;
greenwich grinyč;brainstorming brejnstormink;broadcasting brodkástynk;franca franka;branson brensn;bridge bridž;bright brajt;brisbane brizbejn;brother bradr;brown braun;
burger burgr;business byznys;cambridge kembridž;camille kamil;camp kemp;camping kempink;canada kanada;canyon kaňon;
capital kepitl;capitals kepitls;carolyn kerolajn;carter kártr;casablanca kasablanka;casting kástynk;center sentr;
chaco čako;champions čempiens;chandrayaan čandrajan;charles čárls;charlotte šarlot;chase čejs;cheeseburger čízburgr;
chicago čikágo;chicken čikin;chile čile;chopin šopén;chopina šopéna;choudhary čaudhary;chrome króm;cirque sirk;
city sity;clara klara;clare klér;claudia klaudya;colbert kolbér;college kolidž;colorado kolorádo;command komand;
community komjunyty;company kompany;cool kúl;cooper kúpr;copenhagen kopnhejgn;corcovado korkovado;
corporation korporejšn;costello kostelo;couchsurfing kaučsérfing;cowparade kauperejd;craigslist krejgslist;daily dejly;
dalhousie delhauzí;dallas dalas;david dejvid;days dejs;design dyzajn;deutsche dojče;disney dyzny;district distrikt;
dominicana dominykana;dream drím;dreamer drímr;drive drajv;e-mail ímejl;earthquake érskvejk;east íst;economic ekonomik;
economy ekonomy;education edžukejšn;einstein ajnštajn;electric elektrik;ellis elis;email ímejl;facebook fejsbuk;
fair fér;falls fóls;fallujah faludža;fe fé;feedback fídbek;fields fílds;fire fajr;flyer flajer;fonseca fonseka;
football fudbal;minecraft majnkraft;minecraftu majnkraftu;francisca fransiska;francisco fransisko;frequent fríkvent;freud frojd;game gejm;garcia garsia;
gates gejts;geological džiolodžikl;george džordž;georgia džordžia;glory glóry;google gúgl;gore gór;grand grend;
green grín;group grúp;gymnastics džimnestyks;hale hejl;hall hól;hamburger hamburgr;hampshire hempšr;harbor harbr;
harbour harbr;hardware hardvér;harry hery;hersh herš;hobby hoby;hollywood holivud;house hauz;houston hjústn;
howard hauard;image imidž;inc ink;independence indypendens;information informejšn;ipad ajped;iphone ajfoun;jack džek;
jackson džeksn;james džejms;jason džejsn;jazz džez;jean žán;jeans džíns;jeep džíp;jeff džef;jefferson džefrsn;
jerry džery;jiménez chimenes;jobs džobs;joe džou;john džon;johnson džonsn;joint džojnt;jorge chorche;jose chose;
journal džrnl;juan chuan;jury žiri;justin džastyn;know-how nouhau;lake lejk;league líg;leasing lízink;lee lí;
lemieux lemjé;lewis luis;line lajn;lines lajns;lionsgate lajonsgejt;live lajv;livingstone livinkston;louis luis;
macbeth makbet;machu maču;mail mejl;management menežment;manager menedžer;manchester menčestr;massachusetts mesečúsets;
mcmurdo mekmerdo;medical medykl;menu meny;miami majami;michael majkl;michigan mičigen;microsoft majkrosoft;
mission mišn;missouri mizúri;mitchell mičl;mystic mistyk;naked nejkyd;national nešnl;nature nejčr;netflix netfliks;
new ňú;news ňús;north nort;notebook noutbuk;office ofis;oldsmobile oldzmobil;oneworld vanvorld;online onlajn;open oupn;
outsourcing autsorsink;oxford oksford;parenthood perenthud;pching pchink;peter petr;peugeot pežo;phnom pnom;
picchu pikču;piccolo pikolo;pierre piér;pittsburgh picburk;planned plend;potter potr;power pauer;prague prág;
pryce prajs;purcell persel;quebec kvebek;queen kvín;ray rej;ranch ranč;reading rídynk;reagan regn;reed ríd;reid ríd;
renault renó;research risérč;reuters rojtrs;rock rok;roe rou;romney romny;route rút;running raning;ryan rajen;
saint sejnt;sandwich sendvič;schneider šnajdr;school skúl;schumacher šumachr;science sajens;scott skot;sea sí;
seattle siétl;service sérvis;services sérvisis;shakespeare šejkspír;shore šór;show šou;simon sajmn;simpson simpsn;
six siks;skype skajp;smartphone smártfoun;software softvér;soleil solej;sound saund;south saut;speedway spídvej;
stadium stejdyem;stanley stenly;states stejts;stearns sterns;stephen stývn;stephena stývna;steve stýv;steven stývn;
stewart stjuart;stewarta stjuarta;stone stoun;strategic stretýdžik;street strít;survey sérvej;sustainable sastejnebl;
sydney sidnej;tchaj-wan tajvan;team tým;teng tenk;texas teksas;the d;thomas tomas;times tajms;tokyo tokio;tour túr;
tours túrs;tracy trejsy;translate translejt;trashers trešrs;twin tvin;twitter tvitr;tyler tajlr;united junajtyd;
university junyversity;vancouver venkúvr;vasco vasko;versailles versaj;virgin virdžin;virginia virdžinia;wade vejd;
wales vejls;wall vól;washington vošinkton;web veb;weekend víkend;weise vajz;west vest;whisky visky;white vajt;who hú;
wi-fi vifi;william viljam;williams viljams;wilson vilson;windows vindous;women vimen;women's vimens;world vorld;
xinhua sinhua;yahoo jahú;york jork;young jang;youtube jůtůb;zhangjiakou džangďakou;zuckerberg cukrberk""".replace("\n", "").split(";"))
ENDINGS = ("ových", "ovými", "ovým", "ovi", "ova", "ovo", "ovy", "ové", "ů", "em", "ům", "ech", "a", "u", "y", "e", "s", "m")
MUTE_E = frozenset(("google", "apple", "iphone", "youtube", "steve"))

# frequent words said otherwise than they are spelled, respelled (the usual way first)
WORDS = {
    "srdce": ["srce"], "jestli": ["jesli", "jestli"], "pizza": ["pica"], "djibouti": ["džibuty"], "niue": ["nyue"], "haiti": ["haity"], "tahiti": ["tahity"],
    "acta": ["akta"], "unesco": ["unesko"], "tsunami": ["cunamy"], "u-boot": ["úbót"],
}
PARTS = ((re.compile(r"^dc(?=er)"), "c", False), (re.compile(r"(?<=sed)m(?=$|desát|ná|krát|kr)"), "um", True), (re.compile(r"(?<=^os)m(?=$|desát|ná|krát)"), "um", True),
         (re.compile(r"(?<=zvláš)t(?=n)"), "", True))

NAME_OF = {"a": "á", "b": "bé", "c": "cé", "č": "čé", "d": "dé", "e": "é", "f": "ef", "g": "gé", "h": "há", "i": "í", "j": "jé", "k": "ká", "l": "el", "m": "em",
           "n": "en", "o": "ó", "p": "pé", "q": "kvé", "r": "er", "ř": "eř", "s": "es", "š": "eš", "t": "té", "u": "ú", "v": "vé", "w": "dvojité vé",
           "x": "iks", "y": "ypsilon", "z": "zet", "ž": "žet"}
SPELLED = {"fbi": "ef bí aj", "cia": "sí aj ej", "bbc": "bí bí sí", "cnn": "sí en en", "ip": "í pé", "hiv": "hif", "gps": "gé pé es", "dvd": "dé vé dé", "ok": "ou kej", "bmw": "bé em vé", "vw": "fau vé"}

ORD = {1: "prvn", 2: "druh", 3: "třet", 4: "čtvrt", 5: "pát", 6: "šest", 7: "sedm", 8: "osm", 9: "devát", 10: "desát", 11: "jedenáct", 12: "dvanáct",
       13: "třináct", 14: "čtrnáct", 15: "patnáct", 16: "šestnáct", 17: "sedmnáct", 18: "osmnáct", 19: "devatenáct", 20: "dvacát", 30: "třicát",
       40: "čtyřicát", 50: "padesát", 60: "šedesát", 70: "sedmdesát", 80: "osmdesát", 90: "devadesát", 100: "st"}

# prepositions: said as one with the next word
PROCLITIC = frozenset("v z s k od nad pod před přes bez ob".split())
LETTER = {"a": "a", "á": "á", "e": "e", "é": "é", "i": "i", "í": "í", "y": "i", "ý": "í", "o": "o", "ó": "ó", "u": "u", "ú": "ú", "ů": "ú", "w": "v", "q": "k"}
SOFT = {"d": "ď", "t": "ť", "n": "ň"}
SHOW = {"a": "a", "á": "aː", "e": "ɛ", "é": "ɛː", "i": "i", "í": "iː", "o": "o", "ó": "oː", "u": "u", "ú": "uː", "ou": "ow", "au": "aw", "eu": "ɛw",
        "ť": "c", "ď": "ɟ", "ň": "ɲ", "š": "ʃ", "ž": "ʒ", "c": "t͡s", "dz": "d͡z", "č": "t͡ʃ", "dž": "d͡ʒ", "ch": "x", "h": "ɦ", "ř": "r͡ʒ", "Ř": "r͡ʃ", "N": "ŋ",
        "J": "(j)"}


def spell(w: str) -> list[str]:
    """Letters -> sounds, named by Czech letters (ť ď ň soft, ch, ou), before voicing."""
    hard = bool(HARD_I.search(w)) and not SOFT_I.search(w)
    out: list[str] = []
    i, n = 0, len(w)
    while i < n:
        ch, two = w[i], w[i:i + 2]
        nx = w[i + 1:i + 2]
        if two in ("ch", "dz", "dž") and not (two != "ch" and re.match(r"^(?:ne)?(?:od|pod|nad|před)$", w[:i + 1])):
            out.append(two)
            i += 2
        elif two == "ou" and not (i in (1, 2, 4) and re.match(r"^(?:ne)?(?:po|do|samo)u(?:[čkžv]|s[meí])", w)):
            out.append("ou")
            i += 2
        elif two in ("au", "eu") and not re.match(r"^(?:ne|na|za|pře)u|.*(?:ne|na|za)u[mčžsk]", w[:i + 3]) and w[i + 2:] not in ("m", "s"):
            out.append(two)
            i += 2
        elif ch in SOFT and nx and (nx == "ě" or nx == "í" or nx == "i" and (not HARD_END.search(w) if i + 2 == n else not hard)):
            out.append(SOFT[ch])
            if nx == "ě":
                out.append("e")
                i += 2
            else:
                i += 1
        elif ch == "ě":
            out += (["ň"] if out and out[-1] == "m" else ["j"]) + ["e"]
            i += 1
        elif ch == "x":
            out += ["g", "z"] if i == 1 and w[0] == "e" and nx in VOWEL and nx else ["k", "s"]
            i += 1
        elif ch == "s" and re.match(r"sm(?:us|u|em|y|ů|ech)$", w[i:]) and out and out[-1] == "i":
            out.append("z")
            i += 1
        else:
            out.append(LETTER.get(ch, ch))
            if ch in "ií" and nx and nx in VOWEL:
                out.append("j")
            i += 1
    return out


def settle(ps: list[str], lead: str, clitic: bool = False) -> list[str]:
    """Voicing from right to left; ř also follows a voiceless sound before it."""
    ps = list(ps)
    n = len(ps)
    for i in range(n - 1, -1, -1):
        p = ps[i]
        if p not in SURD and p not in SONANT:
            continue
        nx = ps[i + 1] if i + 1 < n else None
        if nx is None:
            if lead in SURD:
                p = MUTE.get(p, p)
            elif lead in SONANT and lead not in ("v", "ř"):
                p = VOICE.get(p, p)
            elif not clitic or not lead:
                p = MUTE.get(p, p)
        elif nx in SURD:
            p = MUTE.get(p, p)
        elif nx in SONANT and nx not in ("v", "ř"):
            p = VOICE.get(p, p)
        ps[i] = p
    for i in range(1, n):
        if ps[i] == "ř" and ps[i - 1] in SURD:
            ps[i] = "Ř"
    return ps


def write(ps: list[str]) -> str:
    out = []
    for i, p in enumerate(ps):
        nx = ps[i + 1] if i + 1 < len(ps) else ""
        if p == "n" and nx in ("k", "g"):
            p = "N"
        elif p == "n" and nx in ("ť", "ď"):
            p = "ň"
        q = SHOW.get(p, p)
        if p == nx and p not in VOWEL or p == "n" and nx == "ň" or p in ("t", "d", "ť", "ď") and nx in ("c", "dz", "č", "dž"):
            q = "(" + q + ")"                                                   # denně, odčinit: one long sound, or one
        elif p == "j" and not i and nx and nx not in VOWEL and nx not in SHOW_VOWEL:
            q = "(j)"                                                           # jsem, jméno
        elif p == "t" and nx in ("s", "c") and i and ps[i - 1] == "s":
            q = "(t)"                                                           # městský, šestnáct
        out.append(q)
    return "".join(out)


SHOW_VOWEL = frozenset(("a", "á", "e", "é", "i", "í", "o", "ó", "u", "ú", "ou", "au", "eu"))


def by_name(w: str, endings: tuple[str, ...] = ENDINGS) -> str | None:
    """A foreign name or borrowed word from NAMES, with or without an ending."""
    if w in NAMES:
        return NAMES[w]
    for e in endings:
        if w.endswith(e) and len(w) > len(e) + 3:
            stem = w[: -len(e)]
            if stem + "e" in MUTE_E:
                stem += "e"
            if stem in NAMES:
                return NAMES[stem] + e
    return None


# the letter groups of English and other names; od|had, polo|ostrov, vědec|tví and Němec|kem only look like them
DH = r"(?<!o)(?<!na)(?<!ná)(?<!ře)(?<!re)dh"
OO = r"(?<!z)(?!(?<=k)oo[pr])oo(?!(?:sob|st|t(?:ev|o[čv]|v)|bs|p[re]|rg|d[hets]|hl|č|b[jězr]|bed|kř))"
CK = r"ck(?=$|[bdfghilmnpstvwz]|e[rty])"
CT = r"(?<=[aei])ct(?![inív])"
SCH = r"^sch(?=m|w|nei|nit|rod|red|les|oss)|sch$"
LATIN = re.compile(rf"sh(?=[aeuo]\w|i|nu|$)|th|ph|kh|gh|{DH}|{CK}|{OO}|(?<!^n)(?<!^pr)(?<!^r)ee|[aeou]y|^y[aeou]|qu|^wh|tion|"
                   rf"^ca(?!r|f|p[aá]|nd|nc)|^co(?=[lmnorstvw])(?!si|ln)|^cu(?=[beors])|{SCH}|sc[aou]\w|(.)\1$|{CT}|^c[rl](?!o|iv|on)")
NATIVE_SH = re.compile(r"^(?:ne)?s?sh(?:od|oř|ov|oz|on|or|r|án|ůr|ýb)")
GROUPS = tuple((re.compile(a), b) for a, b in (
    ("skool|school", "skúl"), (SCH, "š"), ("tch", "č"), ("sh", "š"), ("ph", "f"), ("ght", "jt"), ("gh", "g"), (CK, "k"), ("kh", "k"), (DH, "d"), ("th", "t"), (OO, "u"),
    ("(?<!^n)(?<!^pr)(?<!^r)ee", "í"), ("qu", "kv"), ("tion", "šn"), ("wh", "v"), ("(?<=[aeou])y|^y(?=[aeou])", "j"), (CT, "kt")))


def latin(w: str) -> str:
    """The letter groups of English and other names in Czech letters."""
    if LATIN.search(w) and not NATIVE_SH.search(w):
        w = re.sub(r"c(?=[aoulr]|t(?![inív])|$)", "k", w)
        for rx, by in GROUPS:
            w = rx.sub(by, w)
    return w


def respell(word: str) -> list[str]:
    """Words with a reading of their own and foreign names, in Czech spelling."""
    w = word.replace("’", "'").replace("ʼ", "'").replace("`", "'")
    if w in WORDS:
        return WORDS[w]
    named = by_name(w)
    if named:
        return [named]
    for rx, by, both in PARTS:
        if rx.search(w):
            v = rx.sub(by, w)
            return [v, w] if both else [v]
    if w.startswith("čtyř"):
        return [w, "š" + w[1:]]
    return [latin("".join(FOREIGN.get(c, c) for c in w).replace("'", "").replace("-", ""))]


def lead_of(word: str) -> str:
    """The first sound of the next word."""
    if not word:
        return ""
    s = settle(spell(respell(word)[0])[:5] + ["a"], "")
    return s[0]


MONTHS = frozenset("ledna února března dubna května června července srpna září října listopadu prosince".split())
ROMAN = {r: n for n, r in enumerate("I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI".split(), 1) if len(r) > 1}


DATE = re.compile(r"(\d{1,2})\.\s?(\d{1,2})\.(?!\d)")


def agreeing(toks, k: int) -> str:
    """The word an ordinal goes with: in "1. a 2. světové" the first number takes the ending of the last word."""
    j = k + 1
    while j < len(toks) and (toks[j][0].isdigit() or toks[j][0].lower() in ("a", "až", "i", "nebo", "alebo")):
        j += 1
    return toks[j][0].lower() if j < len(toks) else ""


TEN_AND = {1: "jedna", 2: "dvaa", 3: "třia", 4: "čtyřia", 5: "pěta", 6: "šesta", 7: "sedma", 8: "osma", 9: "devěta"}


class CzechG2P(Counting, RuleG2P):
    lang = "cs"
    TWO_F = "dvě"
    LEADS = frozenset(("od", "do", "z"))
    # one sound that the speech model writes in several ways
    ALSO = {"a": "ɑ", "i": "ɪ ɨ", "o": "ɔ", "aː": "a ɑ", "ɛː": "ɛ ɛj", "iː": "i ij ɨ", "oː": "o ɔ", "uː": "u", "ɦ": "h ɣ", "rʒ": "r", "rʃ": "r",
            "c": "tʲ", "ɟ": "dʲ", "ɲ": "nʲ", "ʃ": "ʂ", "ʒ": "ʐ", "tʃ": "ʈʂ tʂ", "dʒ": "ɖʐ"}
    COUNT = ("0 nula;1 (jedna|jeden|jedno);2 (dva|dvě|dvou);3 (tři|tří);4 (čtyři|čtyř);5 (pět|pěti);6 (šest|šesti);7 (sedm|sedmi);8 (osm|osmi);9 (devět|devíti);"
             "10 (deset|deseti);11 jedenáct;12 dvanáct;13 třináct;14 čtrnáct;15 patnáct;16 šestnáct;17 sedmnáct;18 osmnáct;19 devatenáct;20 (dvacet|dvaceti);"
             "30 (třicet|třiceti);40 (čtyřicet|čtyřiceti);50 (padesát|padesáti);60 (šedesát|šedesáti);70 (sedmdesát|sedmdesáti);80 (osmdesát|osmdesáti);"
             "90 (devadesát|devadesáti);100 (sto|sta);200 (dvě stě|dvou set);300 < sta;500 < set;1000 (tisíc|tisíce);2000 < tisíce;5000 < tisíc;"
             "1000000 (milion|jeden milion);2000000 < miliony;5000000 < milionů;1000000000 (miliarda|jedna miliarda);2000000000 < miliardy;5000000000 < miliard")
    SHORT = {"např": "například", "tzv": "takzvaný", "tj": "to jest", "atd": "a tak dále", "apod": "a podobně", "resp": "respektive", "př": "před", "dr": "doktor", "mj": "mimo jiné",
             "ing": "inženýr", "mgr": "magistr", "prof": "profesor", "sv": "svatý", "ul": "ulice", "tis": "tisíc", "mld": "miliard", "str": "strana",
             "č": "číslo", "hod": "hodin", "min": "minut", "tel": "telefon", "tzn": "to znamená", "cca": "cirka", "kč": "korun", "jr": "junior", "vs": "versus", "max": "maximálně"}
    WORDS = frozenset(("př", "mil", "tis", "hod", "min", "max", "tel", "str", "sv", "ul", "ing", "resp"))
    UNIT = {"l": "litrů", "ha": "hektarů", "t": "tun", "s": "sekund", "min": "minut", "ml": "mililitrů", "m2": "metrů čtverečních", "Kč": "korun", "tis": "tisíc",
            "mld": "miliard", "W": "wattů", "V": "voltů", "MB": "megabajtů", "GB": "gigabajtů", "hod": "hodin"}
    SIGN = {"£": "liber", "¥": "jenů", "&": "a", "+": "plus", "=": "rovná se", "×": "krát"}

    def _tokens(self, text):
        toks, out, month = super()._tokens(text), [], -1
        shout = shouted(text)
        for k, (t, span, parts) in enumerate(toks):
            nxt = toks[k + 1] if k + 1 < len(toks) else None
            low = t.lower()
            date = DATE.match(text, span[0]) if t.isdigit() and not (k and toks[k - 1][0].isdigit() and text[span[0] - 2:span[0]].strip() == ".") else None
            if date and k + 1 < len(toks) and toks[k + 1][0] == date[2]:                    # 24. 8.
                parts, month = self.ordinal(int(t), "srpna", ""), k + 1
            elif k == month:
                parts = self.ordinal(int(t), "", "")
            elif parts and t.isdigit() and len(t) < 5 and nxt and re.match(r"\.\s*(?:[^\W\d_A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]|[-–]\s?\d+\.)", text[span[1]:]):
                parts = self.ordinal(int(t), agreeing(toks, k), self._led(toks, k, text)) or parts
            elif low == "mil" and k and toks[k - 1][0][0].isdigit() and re.match(r"\.\s*(?:[a-zčřžš]|[A-Z]{3}|Kč|$|[€$£])", text[span[1]:]):
                parts = ["milionů"]
            elif t in ROMAN and k and toks[k - 1][0][:1].isupper():                # Karel IV., Alžběty II.
                back = toks[k - 1][0]
                parts = self.ordinal(ROMAN[t], "světové" if back[-1] in "yě" else "a" if back[-1] == "a" else "", "")
            elif t == "h" and k and text[toks[k - 1][1][1]:span[0]] == "/":
                parts = ["za", "hodinu"]
            elif parts and t.isupper() and low in SPELLED:
                parts = SPELLED[low].split()
            elif parts and t.isupper() and not shout and 1 < len(t) < 6 and t.isalpha() and low not in self.SHORT and (len(t) < 4 or not re.search("[AEIOUYÁÉÍ]", t)):
                parts = [p for c in low for p in NAME_OF.get(c, c).split()]
            out.append((t, span, parts))
        return codes(self._counting(out, text), text, NAME_OF, "tečka", "vé vé vé")

    def _joined(self, n):
        """30 -> třiceti(letý), 24 -> čtyřiadvaceti(hodinový), 100 -> sto(metrový)."""
        if n in (1, 100, 1000):
            return {1: "jedno", 100: "sto", 1000: "tisíci"}[n]
        if n > 100:
            return None
        ten = self._oblique(n if n < 20 else n // 10 * 10, 0)[0]
        return TEN_AND[n % 10] + ten if n > 20 and n % 10 else ten

    def _clock(self, t, before, full):
        """po 11:00 is "po jedenácté", but v 11:00 "v jedenáct"."""
        return self.ordinal(int(t), "hodině", "po") if before in ("po", "od", "do", "před", "okolo", "kolem") and t != "0" else None

    def number(self, digits: str) -> list[str] | None:
        """Years by the hundred (1965: devatenáct set ...); 3,5 is tři a půl."""
        if re.fullmatch("1[1-9][0-9][0-9]", digits):
            return [super().number(digits[:2])[0] + "set"] + (super().number(digits[2:]) if digits[2:] != "00" else [])
        m = re.fullmatch(r"(\d+)[.,](\d+)", digits)
        if m and m[2] == "5" and int(m[1]):
            return super().number(m[1]) + ["a", "půl"]
        return super().number(digits)

    def ordinal(self, n: int, after: str, before: str) -> list[str] | None:
        """18, "století" -> osmnáctého; the last two figures take the ending."""
        head, tail = (n // 100 * 100, n % 100) if n % 100 else (0, n)
        out = (self.number(str(head)) or []) if head else []
        many = after in ("letech", "let", "léta", "letům")
        for v in ([tail] if tail in ORD else [tail // 10 * 10, tail % 10]):
            if v not in ORD:
                return None
            soft = v in (1, 3)
            if many:
                e = "á" if after == "léta" else "ích" if soft else "ých"
            elif after.endswith(("ová", "ové", "ový", "ovou", "ovém", "ového", "ská", "ské", "ský", "skou", "ského")):      # 2. světové války
                e = re.search(r"(?:á|é|ý|ou|ém|ého)$", after)[0]
                e = {"ém": "ím", "ého": "ího"}.get(e, "í") if soft else e
            elif after in MONTHS:                                   # na 9. srpna
                e = "ího" if soft else "ého"
            elif FEMININE["cs"].match(after):                       # po 11. hodině, 2. liga, v 1. třídě
                e = "í" if soft else "ou" if after.endswith(("u", "ou")) else "á" if after[-1] == "a" else "é"
            elif after in ("místo", "kolo", "výročí", "patro"):
                e = "í" if soft else "é"
            elif re.search(r"(?:[íe]m)$", after):                   # jeho 60. gólem, mezi 10. a 11. stoletím
                e = "ím" if soft else "ým"
            elif before in ("k", "ke") and after[-1:] in "iu":      # k 1. červenci
                e = "ímu" if soft else "ému"
            elif before in ("v", "ve", "na", "po", "o"):
                e = "ím" if soft else "ém"
            elif after.endswith(("a", "u", "e", "í", "ě")):
                e = "ího" if soft else "ého"
            else:
                e = "í" if soft else "ý"
            out.append(ORD[v] + e)
        return out

    def _word(self, parts, shown, span, before, after, dropped):
        w = super()._word(parts, shown, span, before, after, dropped)
        for p in w.phones if w else ():
            for a in self.ALSO.get(p.ipa, "").split():
                p.add_alt(a, C.P_COMMON)
        return w

    def say(self, word, before="", after=""):
        ways, lead = [], lead_of(after)
        clitic = word in PROCLITIC
        # devatenáct set is said in one: devatenácet
        for w in ([re.sub("([ds])mn", r"\1umn", word[:-4]) + "et", word] if word.endswith("náctset") else respell(word)):
            ps = spell(w)
            ways.append(write(settle(ps, lead, clitic)))
            if ps[-1] in SURD or ps[-1] in SONANT:
                if clitic and lead and lead not in SURD and lead not in SONANT:
                    ways.append(write(settle(ps, "")))          # a glottal stop follows: z okna said s okna
                elif lead in SONANT and not clitic:
                    ways.append(write(settle(ps, "")))          # a short stop before the next word
            if "s" in ps and "h" in ps and re.match(r"^(?:ne)?sh", w):
                ways.append(ways[0].replace("zɦ", "sx"))        # shoda with z h or with s ch
        return list(dict.fromkeys(ways))


def build() -> CzechG2P:
    return CzechG2P()
