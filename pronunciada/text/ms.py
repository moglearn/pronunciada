"""Standard Malay of Malaysia, as read aloud in Kuala Lumpur and the south of the peninsula.

Spelling and word building are those of Indonesian (id.py), whose lists of roots with a full e are used here
with the Malay differences. What is said differently: a at the end of a word is the weak vowel, r at the end
of a syllable is mostly silent, i and u open towards e and o in a closed last syllable, and final k is a
glottal stop. Careful reading keeps the a, the r and the k, so both are taken.
"""
from __future__ import annotations

import re

from .id import _LETTERS, _TWO, LOANS, ROOTS, Malayic, _table

# Roots that Indonesian does not have or says otherwise; é = full e, e = ə.
OWN = """
agénsi ajén akadémik akséptans aktréss analég anéka bagéj baktéria batéri bébél béca bécok bég bekalan belanjawan belon bép berék berudu berus béskal
béténg bétong béza bezakan bézanya brék bufét cecair cékak cekap celik cengkam cérék cergas cetak dedah dékad denai derhaka deria é édisyen éjén
éjénsi éka éla élaun élémén émél émpayar énérgi éngkar énjin énsiklopédia entiti épal épisod éropah esa ésak esok éstét férmentasi fésyen filem garéj
géduk gelék gélék gelongsor gelung generasi gerabak gergasi hébah helah hempedu hérét hérot hormén idéa ideal idéal iméj impérial jenama jenayah
jeneral jentera jeratan jerebu kabinét karéktor kecéwaan kék kelab kelakuan kelmarin keluli kelulut kém kemalangan kementerian kéméra kémpén kenderaan
képtén kerajaan kerana keretapi kerjaya kerusi kés kesihatan ketara khémah khémis koléj komén komplék konférénsi konsért konvénsyen lebuh lebuhraya
léga lembu leréng lérét lesén lét létéh lévél lewah manéjer matematik mégah mél mélor menteri méntol mercu mérék meréka meriah mérit méritokrasi
mérlin méskipun mestika mesyuarat méteor méter model modél modén nétwork pakéj parlimén peguam pelawat pelbagai peléléh peleséran pembezaan péndék
pendék pepejal perabot peranti peratus peremba perisian perlombaan perlumbaan permit persekutuan pesakit petisyen réaliti réka rékaan rékod rékoder
rélau remaja rénék rengsa renjat rénjatan rénjer rentas reput résam résépi reséptor résipi satelit sebarang séh sekiranya séksyen sélékoh selendang
selesa selesai selési sélok seluar semasa sémén sempadan semula senarai sengét sepatutnya serata séréndéng sésyen setém seterika setiap setiausaha
sistem sosék stém stéréotaip stésén suspék ték téksi téléfon téléh télévisyen tempatan témpoh temubual temuduga tén ténggék tengkujuh tentera térori
teruna toksén trék univérsiti vétéran wayarlés wéstern
"""


class Malay(Malayic):
    lang = "ms"
    decimal_comma = False
    TABLE = {**_table(ROOTS, LOANS), **_table(OWN)}
    SPELL = "e bi si di i ɛf d͡ʒi et͡ʃ a͡j d͡ʒe ke ɛl ɛm ɛn o pi kju ar ɛs ti ju vi dabəlju ɛks wa͡j zɛt"
    MONEY = {"rm": "ringgit", "us": "dolar"}
    COUNT = ("0 (kosong|sifar);1 satu;2 dua;3 tiga;4 empat;5 lima;6 enam;7 tujuh;8 lapan;9 sembilan;10 sepuluh;11 sebelas;12 dua belas;13 tiga belas;"
             "14 empat belas;15 lima belas;16 enam belas;17 tujuh belas;18 lapan belas;19 sembilan belas;20 < puluh;100 seratus;200 < ratus;"
             "1000 seribu;2000 < ribu;1000000 < juta;1000000000 < bilion")
    POINT = "perpuluhan"
    SIGN = {"%": "peratus", "°": "darjah", "°C": "darjah selsius", "°F": "darjah fahrenhait", "$": "dolar", "€": "euro", "£": "paun", "&": "dan", "+": "tambah", "=": "sama dengan"}
    UNIT = {"km": "kilometer", "m": "meter", "cm": "sentimeter", "mm": "milimeter", "kg": "kilogram", "g": "gram", "mg": "miligram", "l": "liter", "ml": "mililiter",
            "km2": "kilometer persegi", "ha": "hektar", "kaki": "kaki"}
    SHORT = {"dr": "doktor", "en": "encik", "pn": "puan", "sdn": "sendirian", "bhd": "berhad", "dll": "dan lain-lain", "dsb": "dan sebagainya", "spt": "seperti", "yg": "yang", "dgn": "dengan", "utk": "untuk", "no": "nombor", "prof": "profesor", "jln": "jalan"}
    WORDS = frozenset({"no", "en"})
    WHOLE = {"covid": ["kovid"]}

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
                elif c == "n" and nxt == "k":
                    x = "ŋ"
                out.append(x)
                i += 1
        return "".join(out)

    def spoken(self, ways: list[str]) -> list[str]:
        """The local way (weak final a, no r before a consonant, open last vowel) beside careful reading. The
        speech model writes e for the weak vowel as often as ə; it does not write ə for a full e."""
        out = [re.sub("(?<=[aeəoiu])r(?![aeəoiu])", "(r)", w.replace("ʔ", "(k)")) for w in ways[:2]]
        w = re.sub("a$", "ə", out[0])
        w = re.sub("i(?=[^aeəoiu]+$)", "e", re.sub("u(?=[^aeəoiu]+$)", "o", w))
        v = ways[0].replace("ə", "e").replace("x", "k")
        v = re.sub("a$", "e", v)
        v = re.sub("i(?=[auoeə])", "i͡j", re.sub("u(?=[aieə])", "u͡w", v)).replace("ai", "aj").replace("au", "aw")
        return out + [w, v]


def build() -> Malay:
    return Malay()
