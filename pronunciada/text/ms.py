"""Standard Malay of Malaysia, as read aloud in Kuala Lumpur and the south of the peninsula.

Spelling and word building are those of Indonesian (id.py), whose lists of roots with a full e are used here
with the Malay differences. What is said differently: a at the end of a word is the weak vowel, r at the end
of a syllable is mostly silent, i and u open towards e and o in a closed last syllable, final k is a
glottal stop, and b, d and g at the end lose their voice. Careful reading keeps the a, the r, the k
and the voice, so both are taken.
"""
from __future__ import annotations

import re

from .id import _LETTERS, _TWO, LOANS, ROOTS, Malayic, _table

# Roots that Indonesian does not have or says otherwise; é = full e, e = ə.
OWN = """
agénsi ajén akadémik akséptans aktréss analég anéka bagéj baktéria batéri bébél béca bécok bég bekalan belanjawan belon bép berék berudu berus béskal
béténg bétong béza bézakan bézanya brék bufét cecair cékak cekap celik cengkam cérék cergas cetak dedah dékad denai derhaka deria é édisyen éjén
éjénsi éka éla élaun élémén émél émpayar énérgi éngkar énjin énsiklopédia entiti épal épisod éropah esa ésak ésok éstét férmentasi fésyen filem garéj
géduk gelék gélék gelongsor gelung generasi gerabak gergasi hébah helah hempedu hérét hérot hormén idéa ideal idéal iméj imigrésén impérial jenama jenayah
jeneral jentera jeratan jerebu kabinét kaédah karéktor kecéwaan kék kelab kelakuan kelmarin keluli kelulut kém kemalangan kementerian kéméra kémpén kenderaan
képtén kerajaan kerana kerétapi kerjaya kerusi kés kesihatan ketara khémah khémis koléj komén komplék konférénsi konsért konvénsyen lebuh lebuhraya
léga lembu leréng lérét lesén lét létéh lévél lewah manéjer matematik mégah mél mélor menteri méntol mercu mérék meréka meriah mérit méritokrasi
mérlin meskipun méskipun mestika mesyuarat méteor méter model modél modén nétwork pakéj parlimén peguam pelawat pelbagai peléléh peleséran pembézaan péndék
pendék pénsél pepejal perabot peranti peratus peremba perisian perlombaan perlumbaan permit persekutuan pesakit petisyen réaliti réka rékaan rékod rékoder
réhat rélau remaja rénék rengsa renjat rénjatan rénjer rentas reput résam résépi reséptor résipi satelit sebarang séh sekiranya séksyen serangan sélékoh selendang
selésa selesai selési sélok seluar semasa sémén sempadan semula senarai sengét sepatutnya serata séréndéng sésyen setém seterika setiap setiausaha
sistem sosék stém stéréotaip stésén suspék ték téksi téléfon téléh télévisyen tempatan témpoh temubual temuduga tén tidakselésa ténggék tengkujuh tentera térori
teruna toksén trék univérsiti vétéran wayarlés wéstern
"""


class Malay(Malayic):
    lang = "ms"
    WAYS = 6
    decimal_comma = False
    TABLE = {**_table(ROOTS, LOANS), **_table(OWN)}
    SPELL = "e bi si di i ɛf d͡ʒi et͡ʃ a͡j d͡ʒe ke ɛl ɛm ɛn o pi kju ar ɛs ti ju vi dabəlju ɛks wa͡j zɛt"
    MONEY = {"rm": "ringgit", "myr": "ringgit", "us": "dolar", "usd": "dolar", "aud": "dolar"}
    COUNT = ("0 (kosong|sifar);1 satu;2 dua;3 tiga;4 empat;5 lima;6 enam;7 tujuh;8 lapan;9 sembilan;10 sepuluh;11 sebelas;12 dua belas;13 tiga belas;"
             "14 empat belas;15 lima belas;16 enam belas;17 tujuh belas;18 lapan belas;19 sembilan belas;20 < puluh;100 seratus;200 < ratus;"
             "1000 seribu;2000 < ribu;1000000 < juta;1000000000 < bilion")
    POINT = "perpuluhan"
    SIGN = {"%": "peratus", "°": "darjah", "°C": "darjah selsius", "°F": "darjah fahrenhait", "$": "dolar", "€": "euro", "£": "paun", "¥": "yen", "&": "dan", "+": "tambah", "=": "sama dengan"}
    UNIT = {"km": "kilometer", "m": "meter", "cm": "sentimeter", "mm": "milimeter", "kg": "kilogram", "g": "gram", "mg": "miligram", "l": "liter", "ml": "mililiter",
            "km2": "kilometer persegi", "ha": "hektar", "kaki": "kaki"}
    SHORT = {"dr": "doktor", "en": "encik", "pn": "puan", "sdn": "sendirian", "bhd": "berhad", "dll": "dan lain-lain", "dsb": "dan sebagainya", "spt": "seperti", "yg": "yang", "dgn": "dengan", "utk": "untuk", "no": "nombor", "prof": "profesor", "jln": "jalan"}
    WORDS = frozenset({"no", "en"})
    WHOLE = {"covid": ["kovid"], "krew": ["kru"], "saiz": ["sa͡jz", "sa͡js"], "fahrenhait": ["farənha͡jt", "ferənha͡jt"],
             # the b of the number nine and the au of walaupun are mostly lost in running speech
             "sembilan": ["səm(b)ilan", "sem(b)ilan"], "walaupun": ["wala͡wpun", "walapon", "walopon"],
             "spesies": ["spesi(ə)s", "spesies"], "ebay": ["ibe͡j", "iba͡j"],
             "air": ["ai(r)", "aje(r)", "ajə(r)"]}
    NOT_OWN = re.compile(r"bb|dd|ff|ll|mm|pp|rr|ss|tt|zz|ck|[psw]h|x")

    def known(self, word: str) -> bool:
        """A name such as "Caribbean" only looks like a root with a suffix."""
        return super().known(word) and (word in self.TABLE or word in self.WHOLE or not self.NOT_OWN.search(word))

    def number(self, digits: str) -> list[str] | None:
        if re.fullmatch(r"\d+\.00", digits):                    # a full hour: "12.00"
            digits = digits[:-3]
        if re.fullmatch(r"[1-9]\d?\.000", digits):                # 9.000, as Indonesian writes nine thousand
            digits = digits.replace(".", "")
        return super().number(digits)

    def _tokens(self, text: str):
        """1945 is seribu sembilan ratus empat puluh lima or, as a year, sembilan belas empat puluh lima."""
        out = super()._tokens(text)
        for k, (t, span, parts) in enumerate(out):
            if parts and re.fullmatch(r"1[1-9]\d\d", t) and t[2:] != "00":
                rest = self.number(t[2:]) if t[2] != "0" else ["kosong", *self.number(t[3])]
                year = " ".join(self.number(t[:2]) + rest).split()
                out[k] = (t, span, [" ".join(parts) + "|" + " ".join(year)])
            elif parts and t[-1:].isdigit() and 1 < len(parts) < 10:
                out[k] = (t, span, [" ".join(parts)])
        return out

    def say(self, word: str, before: str = "", after: str = "") -> str | list[str]:
        if " " not in word:
            return super().say(word, before, after)
        out = []                                                # a number: its words run together
        for one in word.split("|"):
            ways = [r if isinstance(r, list) else [r] for r in (self.say(w) for w in one.split())]
            out.append(["".join(w[min(i, len(w) - 1)] for w in ways).replace("puluh", "pulu(h)").replace("puloh", "pulo(h)")
                        for i in range(max(map(len, ways)))])
        return [w[0] for w in out] + [x for w in out for x in w[1:]]

    def letters(self, w: str, a: str = "", z: str = "") -> str:
        out, i, n = [], 0, len(w)
        end = n - len(z)
        while i < n:
            c, two, nxt = w[i], w[i:i + 2], w[i + 1:i + 2]
            if two in _TWO:
                out.append(_TWO[two])
                i += 2
            elif two in ("ai", "au", "oi", "éi") and i > 0 and (i + 2 in (n, end) or w[i + 2:] in ("pun", "nya", "lah", "kah", "kan")):
                out.append({"ai": "a͡j", "au": "a͡w", "oi": "o͡j", "éi": "e͡j"}[two])
                i += 2
            else:
                x = "v" if c == "v" else _LETTERS.get(c, "")
                if c == "k" and (i + 1 in (n, end) or nxt and nxt in "mnk"):
                    x = "ʔ"
                elif c in "bdg" and (i + 1 == n or nxt in tuple("kpst")):
                    x = c + "˺"
                elif c == "n" and nxt == "k":
                    x = "ŋ"
                elif c == "d" and nxt == "m":                   # "khidmat": the d is held, not heard
                    x = "(d)"
                out.append(x)
                i += 1
        return "".join(out)

    def spoken(self, ways: list[str]) -> list[str]:
        """The local way (weak final a, no r before a consonant, open last vowel, voiceless final b, d, g; kh as h
        or k, final au as o, n as m before p) beside careful reading. The speech model writes e for the weak vowel
        as often as ə; it does not write ə for a full e."""
        loud, ways = ways, [w.replace("˺", "") for w in ways]
        out = [re.sub("(?<=[aeəoiu])r(?![aeəoiu])", "(r)", w.replace("ʔ", "(k)")) for w in ways[:2]]
        w = out[0]
        if "˺" in loud[0]:
            w = re.sub("([bdg])˺", lambda m: {"b": "p", "d": "t", "g": "k"}[m.group(1)], loud[0])
            w = re.sub("(?<=[aeəoiu])r(?![aeəoiu])", "(r)", w.replace("ʔ", "(k)"))
        w = re.sub("n(?=[pb])", "m", re.sub("a$", "ə", w)).replace("x", "h")
        w = re.sub("i(?=[^aeəoiu]+$)", "e", re.sub("u(?=[^aeəoiu]+$)", "o", w))
        v = ways[0].replace("ə", "e").replace("x", "k")
        v = re.sub("a͡w$", "o", re.sub("a$", "e", v))
        v = re.sub("i(?=[auoeə])", "i͡j", re.sub("u(?=[aieə])", "u͡w", v)).replace("ai", "aj").replace("au", "aw")
        return out + [w, v]


def build() -> Malay:
    return Malay()
