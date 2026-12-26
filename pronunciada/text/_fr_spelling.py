"""French spelling to sound by rule, for words that are not in the word list: names, feminines, rare words.
`say(word, known)` reads one lower-case word; `known(x)` tells whether x is in the word list."""
from __future__ import annotations

import re
from typing import Callable

V = "aeiouyàâäéèêëîïôöùûüÿœæ"
FRONT = "eiyéèêëîïœæ"                       # c and g are soft before these
N = f"(?![{V}hnm])"                         # an n or m that closes the syllable: a nasal vowel
MB = "(?=[bp]|(?<=om)t)"                    # an m is nasal before b and p only
SAID = f"(?=h?(?:[{V}](?<!e)|e(?!s?$)))"    # a vowel that is spoken: not a final e
CLUSTER = "(?<=[bcdfgptv][lr])"

# At each letter the first rule that fits; {x} are the classes above.
RULES = r"""
œi(?=l) œ
œu(?=fs$|x|d) ø
œu œ
œ(?=[rn]) œ
œ(?=[cdt]) e
œ|æ e
ée(?=s?$|[rm]) e
é e
^des(?=[bdfgjlmnrv]|ch) d e
è|ê ɛ
(?<=^j)ean(?=n) a
(?<=^j)ean(?=i) a n
(?<=^j)ean(?![{V}]) ɑ̃
eau|aulx o
au(?=l[td]) o
au o
aill|âill a j
ail(?=s?$) a j
ai[mn]{N} ɛ̃
ain(?=g$) ɛ̃
aî|ai ɛ
(?<=^p)ays e i z
ay(?=[aoïu]|enn) a j
ay(?=e.|é|è|i) ɛ j
ay ɛ
an{N} ɑ̃
am{MB} ɑ̃
(?<=d)am(?=n) a
à|â|ä|a a
emm(?=ent$) a m
^emm ɑ̃ m
^enn(?=[uo]) ɑ̃ n
^en(?=ivr|or[gn]) ɑ̃ n
^enh ɑ̃
euil+ œ j
eil+(?=[{V}s]|$) ɛ j
(?<=h)eim(?=s?$) ɛ m
(?<=st)ein(?=s?$) a j n
ei[mn]{N} ɛ̃
eî|ei ɛ
ey(?=[aâoôué]) ɛ j
ey ɛ
eû ø
eu(?=x|[tsf]?s?$|e|[szdtgcj][{V}rh]|r[aoiéè]|[aioé]) ø
eu œ
(?<=[iéyï])en(?=s?$) ɛ̃
(?<=vi)en(?=[ts]$) ɛ̃
(?<=^bi)en(?=[a-z]) ɛ̃
en(?=s?$|b[eu]rg|heim) ɛ n
en{N} ɑ̃
em{MB} ɑ̃
ee i
^e(?=[{V}]) e
^ex(?=h?[{V}]) ɛ g z
(?<=in)ex(?=h?[{V}]) ɛ g z
^e(?=[bcdfgjklmnpqrstvz]h?[{V}lr]) e
e(?=[aoé]) e
e(?=s?$) 
(?<=i)ed(?=s?$) e
(?<=i)er(?=s?$) e
(?<=[ie])ez$ e
(?<=^r)e(?=ss) ə
(?<=int)er(?=[{V}]) ɛ ʁ
(?<=[py]p)er(?=[{V}]) ɛ ʁ
(?<=yb)er(?=[{V}]) ɛ ʁ
e(?=ch[rlntm]) ɛ
e(?=(?:[bcdfgkptv][lr]|[cpt]h|qu|gn)[{V}]) ə
e(?=[bcdfgjklmnpqrstvxz][bcdfghjklmnpqrstvxz]) ɛ
e(?=x|[bcdfgjklmnpqrstvz](?:e?s?$)) ɛ
e(?=[bcdfgjklmnpqrstvz](?![{V}h])) ɛ
e ə
(?<=[ao])ë$ e
(?<=gu)ë$ 
ë ɛ
(?<![ao])in(?=gs?$) i
i[mn](?=n|m) i
in{N} ɛ̃
im{MB} ɛ̃
ïn{N} ɛ̃
^mc m a k
^ill i l
(?<=[vm])ill i l
(?<=st)ill(?=[{V}]) i l
ill(?=s?$|[iy]|[^{V}]) i l
(?<![{V}])ill(?=[{V}]) i j
(?<=[qg]u)ill i j
iy{SAID} i j
i(?=h?[iî]) i
{CLUSTER}ie(?=g[ef]|[bdt][aeir]) i
ie(?=g[ef]|[bdt][aeir]) i
{CLUSTER}i{SAID} i j
i{SAID} j
(?<=[{V}])ï{SAID} j
î|ï|i i
oill(?=[{V}]) w a j
oin(?=g$) w ɛ̃
oin{N} w ɛ̃
oy(?=a$|o[^n]|a[km]) ɔ j
oy{SAID} w a j
(?<=[gks])oe ø
oê|oî|oi|oy w a
ou(?=in(?:s?$|[tgdc])) w
ouill u j
ouil u j
{CLUSTER}ou u
ou{SAID} w
où|oû|ou u
(?<=alc)oo ɔ
(?<=c)oo(?=rd|p[eé]) ɔ ɔ
oo u
on{N} ɔ̃
om{MB} ɔ̃
ô o
o(?=[tdps]?s?$|s[{V}]) o
ö ø
o ɔ
(?<=[cg])ueill? œ j
uill ɥ i j
uy{SAID} ɥ i j
uin{N} ɥ ɛ̃
uî|ui|uy ɥ i
un{N} œ̃
um{MB} œ̃
um(?=s?$) ɔ m
{CLUSTER}u{SAID} y
u{SAID} ɥ
ù|û|ü|u y
yn{N} ɛ̃
ym{MB} ɛ̃
{CLUSTER}y{SAID} i j
y{SAID} j
ÿ|y i
bb b
b(?=vr) 
(?<=m)b(?=s?$) 
b(?=[st]) p
b b
ccqu|cqu k
cc(?=[{FRONT}]) k s
cch|cc|ck|cq(?!u) k
(?<=a)ch$ k
ch(?=[rlntm]) k
(?<=psy)ch k
(?<=^ar)ch(?=é[eoé]) k
(?<=^or)ch(?=[ei][sd]) k
^ch(?=or[aéidu]) k
ch ʃ
c(?=œu) k
c(?=[{FRONT}]) s
(?<=in)ct$ 
ç s
cz t ʃ
(?<=n)c(?=s?$) 
c k
dd d
(?<=[aeioy])d(?=s$|$)(?<!oid)(?<!aid) d
(?<=l)d(?=s?$)(?<!auld) d
(?<=[a-z][a-z]lan)d(?=s?$) d
d(?=s?$) 
dt t
d d
ff|f f
gg(?=ing|ie|y) g
gg(?=[{FRONT}]) g ʒ
gg g
ge(?=[aoôâ]) ʒ
^gn(?!o) g n
(?<=sta)gn g n
(?<=co)gn(?=i) g n
(?<=ma)gn(?=u) g n
(?<=^i)gn(?=[iéo]) g n
gn ɲ
guy(?=[aâoô]) g ɥ i j
gu(?=y) g
gu(?=ë) g
gu(?=[{FRONT}]) g
(?<=^)gua g w a
(?<=[oau])gua g w a
gu(?=[ao]) g
gh g
g(?=[{FRONT}]) ʒ
(?<=[ao]in)g$ 
(?<=in)g(?=s?$) ŋ
(?<=b[eu]r)g(?=s?$) g
(?<=[ao]n)g$ g
(?<=[nr])g(?=s?$) 
g g
(?<=^[bf])j j
j ʒ
kn k n
kh|kk|k k
(?<=au)l(?=[td]) 
ll|l l
mm|m m
(?<=in)n(?=gs?$) 
nn|n n
pph|ph f
pp p
(?<=[oe]m)p(?=t(?!ion)) 
(?<=ba)p(?=t[iê]) 
(?<=scul)p(?=t) 
(?<=m)p(?=s?$) 
(?<=ou)p(?=s?$) 
(?<=^tro)p$ 
p p
(?<=[éa])qua(?=t(?:eu|or|i)|r[ie]) k w a
qua(?=dr[aiu]) k w a
qu k
q k
rrh|rh|rr|r ʁ
sch(?=[{V}lnmrtw]|$) ʃ
sc(?=[{FRONT}]) s
(?<=dé)sh z
s(?=heim) s
sh ʃ
ss s
s(?=[ln]es?$) 
(?<=[{V}])s(?=h?[{V}]) z
(?<=tran)s(?=[{V}]) z
s s
(?<=au)lt 
(?<=^mon)t(?=[bcdfgjlmnpqsv]) 
(?<=^pon)t(?=[bcdfgjlmnpqsv]) 
tth|tt|th t
tch t ʃ
(?<=^[eé])t(?=ienn) t
(?<=[^sxnb])t(?=ien(?:ne)?s?$) s
(?<=[^sx])t(?=i(?:on|el|al|aux|eux|aire|ence)) s
(?<=[^lbr]a)t(?=ies?$) s
(?<=é)t(?=ies?$) s
(?<=[csfxp])t(?=s?$)(?<!mpt) t
(?<=l)t(?=s?$)(?<!ult) t
tz(?=$) t s
t(?=s?$) 
t t
v v
wh w
w w
^x g z
xc(?=[{FRONT}]) k s
(?<=[aeo]u)x$ 
(?<=[oae]i)x$ 
(?<=bru)x(?=ell) s
x k s
zz z
z z
h 
"""


def _compile() -> list[tuple[re.Pattern, list[str]]]:
    out = []
    for line in RULES.strip("\n").split("\n"):
        left, _, right = line.partition(" ")
        for k, x in dict(V=V, FRONT=FRONT, N=N, MB=MB, SAID=SAID, CLUSTER=CLUSTER).items():
            left = left.replace("{%s}" % k, x)
        out.append((re.compile(left), right.split()))
    return out


_RULES = _compile()
# the s after these stays an s, and an i before a vowel stays a vowel
PREFIX = re.compile("^(anti(?=[s%s])|(?:auto|poly|mono|télé|micro|macro|radio|hydro|thermo|électro|pseudo|contre|ultra|infra|extra|néo|para)(?=s[%s]))" % (V, V))
_VOWELS = set("aeiouyɛɔøœəɑ") | {"ɛ̃", "ɔ̃", "ɑ̃", "œ̃"}


def _mute_ent(w: str, known: Callable[[str], bool]) -> bool:
    """ils parlent, but le parent: is the last -ent a silent verb ending?"""
    stem = w[:-3]
    if re.search("(?:[ao]i|ss|nn|èv|oiv|è[a-zç]{1,3}|(?<![aeo])ur|[in]r)ent$", w):
        return True
    if w.endswith("ment"):
        return known(stem + "er") or known(stem + "é")
    return any(known(stem + x) for x in ("er", "re", "é", "ez", "ons", "aient", "ait"))


def _silent_s(w: str, known: Callable[[str], bool]) -> bool:
    """perdus, conquis, but Marcus, Memphis, Carlos."""
    stem = w[:-1]
    if w[-2] in "iu" and w[-3:-2] in "aeou":
        return True
    if w[-2] not in "aiouïè":
        return True
    return w[-2] not in "ïè" and (w.endswith(("clus", "çus")) or known(stem) or known(w + "e") or known(stem + "e") or known(stem + "t"))


def say(w: str, known: Callable[[str], bool]) -> list[str]:
    tail: list[str] = []
    w = PREFIX.sub(r"\1'", w)
    if len(w) > 3 and w.endswith("ent") and _mute_ent(w, known):
        w = w[:-2]
    elif len(w) > 3 and w.endswith("es"):
        w = w[:-1]
    elif len(w) > 2 and w[-1] == "s" and w[-2] not in "se":
        tail = [] if _silent_s(w, known) else ["s"]
        w = w[:-1]
    if len(w) > 3 and w.endswith("er") and (w[-3] in "gy" or re.search("(?:ch|[qg]u|onn|[lntrm]is)er$", w) or known(w[:-2] + "é") or known(w[:-2] + "ez")):
        w = w[:-2] + "é"
    foreign = re.search("[kw]|[^aeou][aio]$", w) and w[:2] != "re"
    out: list[str] = []
    i = 0
    while i < len(w):
        for rx, ph in _RULES:
            m = rx.match(w, i)
            if m and m.end() > i:
                out += ["e"] if foreign and ph == ["ə"] and m.group() == "e" else ph
                i = m.end()
                break
        else:
            i += 1
    if tail and out[-1:] == ["o"]:
        out[-1] = "ɔ"
    if not _VOWELS & set(out) and "e" in w:          # de, re-
        out.append("ə")
    return out + tail
