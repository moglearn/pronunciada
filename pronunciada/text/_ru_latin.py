"""Names, words and codes in Latin letters inside a Russian sentence, respelled in Russian letters.

iPhone is "айфон", USB "ю эс би", H5N1 "аш пять эн один". respelled() gives the Russian words, which ru.py then reads
as any other: from the list below, else from the sounds of the English word list, else letter by letter. A stressed
vowel is written with ' behind it. A small word that no list has stays unread.
"""
from __future__ import annotations

import functools
import re
import unicodedata

from . import _eu_common as C

NAMES = dict(p.split("=") for p in (
    "apple=эпл|google=гугл|iphone=айфо'н|ipad=айпа'д|ipod=а'йпод|imac=айма'к|macbook=макбу'к|mac=мак|android=андро'ид|youtube=юту'б|"
    "facebook=фейсбу'к|instagram=инстагра'м|whatsapp=вотса'п|telegram=телегра'м|twitter=тви'ттер|tiktok=тикто'к|netflix=нэтфли'кс|"
    "skype=скайп|zoom=зум|yahoo=яху'|ebay=ибэ'й|amazon=амазо'н|microsoft=майкросо'фт|windows=ви'ндоус|linux=ли'нукс|office=о'фис|"
    "excel=эксэ'ль|word=ворд|powerpoint=пауэрпо'йнт|adobe=адо'би|photoshop=фотошо'п|gmail=джимэ'йл|chrome=хром|firefox=файрфо'кс|"
    "opera=о'пера|safari=сафа'ри|yandex=я'ндекс|bluetooth=блюту'с|wifi=вай фай|wi-fi=вай фай|usb=ю эс би|online=онла'йн|offline=офла'йн|"
    "email=имэ'йл|e-mail=имэ'йл|x-ray=икс рэй|samsung=самсу'нг|sony=со'ни|playstation=плейстэ'йшн|xbox=иксбо'кс|nintendo=нинтэ'ндо|"
    "nokia=но'киа|huawei=хуавэ'й|xiaomi=сяо'ми|intel=интэ'л|nvidia=энви'диа|tesla=тэ'сла|toyota=тойо'та|honda=хо'нда|ford=форд|audi=а'уди|"
    "mercedes=мерсе'дес|volkswagen=фольксва'ген|volvo=во'льво|renault=рено'|peugeot=пежо'|ferrari=ферра'ри|porsche=по'рше|"
    "boeing=бо'инг|airbus=эйрба'с|nike=найк|adidas=адида'с|puma=пу'ма|ikea=ике'а|lego=ле'го|coca-cola=ко'ка ко'ла|pepsi=пе'пси|"
    "mcdonald's=макдо'налдс|mcdonalds=макдо'налдс|starbucks=ста'рбакс|disney=ди'сней|disneyland=диснейлэ'нд|virgin=вё'рджин|visa=ви'за|"
    "mastercard=мастэрка'рд|paypal=пэйпэ'л|bmw=бэ эм вэ|vw=фау вэ|mp=эм пэ|pdf=пэ дэ эф|vip=вип|gps=джи пи эс|sms=эс эм эс|"
    "new=нью|york=йорк|times=таймс|time=тайм|the=зэ|of=оф|and=энд|for=фор|in=ин|on=он|to=ту|a=э|la=ла|le=лё|los=лос|las=лас|"
    "san=сан|santa=са'нта|el=эль|del=дель|de=дэ|du=дю|von=фон|van=ван|st=сэнт|saint=сэнт|mr=ми'стер|dr=до'ктор|"
    "washington=вашингто'н|london=ло'ндон|paris=пари'ж|berlin=берли'н|california=калифо'рния|america=аме'рика|american=аме'рикэн|"
    "microsystems=майкроси'стемс|corporation=корпорэ'йшн|company=ко'мпани|co=ко|group=груп|science=са'йенс|nature=нэ'йче|"
    "news=ньюс|world=ворлд|music=мью'зик|live=лайв|show=шо'у|people=пипл|international=интернэ'шнл|university=юниве'рсити|"
    "united=юна'йтед|states=стэйтс|airlines=э'йрлайнс|air=эйр|star=стар|stars=старс|love=лав|home=хо'ум|house=ха'ус|game=гейм|games=геймс|"
    "covid=ко'вид|nasa=на'са|nato=на'то|unesco=юнэ'ско|unicef=юнисе'ф|fifa=фи'фа|uefa=уе'фа|opec=опе'к|sars=сарс|asus=асу'с|palm=палм|"
    "acta=а'кта|gif=гиф|jpeg=джейпе'г|ram=рам|sim=сим|pin=пин|ted=тэд|imax=айма'кс|com=ком|org=орг|net=нет|ru=ру|info=и'нфо|gov=гов|"
    "edu=э'ду|io=ай о|http=эйч ти ти пи|https=эйч ти ти пи эс|alpha=а'льфа|audition=оди'шн|sirena=сире'на|formosa=формо'за|metro=мэ'тро|"
    "electric=элэ'ктрик|leona=лео'на|patos=па'тос|onion=а'ньон|angkor=а'нгкор|pass=пасс|jeremiah=джереми'я|parenthood=пэ'рентхуд|"
    "cafe=кафе'|café=кафе'|cella=це'лла|anatolia=анато'лия|education=эдьюкэ'йшн|wiki=ви'ки|wikinews=ви'киньюс|wikipedia=википе'дия|"
    "springboks=спри'нгбокс|hokuriku=хоку'рику|ilha=и'лья|apollo=апо'лло|u-boat=у' бот|github=гитха'б|javascript=джаваскри'пт|beyoncé=бейонсэ'|harry=га'рри|potter=по'ттер"
).split("|"))
# the letters of a short form, the English way, as in "ай ти", "си эн эн"
SPELL = dict(zip("abcdefghijklmnopqrstuvwxyz",
                 "эй|би|си|ди|и|эф|джи|эйч|ай|джей|кей|эл|эм|эн|о'у|пи|кью|ар|эс|ти|ю|ви|да'блъю|экс|уай|зэд".replace("ъ", "").split("|")))
# a letter by itself or in a code
LETTER = dict(zip("abcdefghijklmnopqrstuvwxyz",
                  "а'|бэ|цэ|дэ|е|эф|джи|аш|ай|джей|ка|эль|эм|эн|о'|пэ|ку|эр|эс|тэ|у'|вэ|дабл ю|икс|и'грек|зет".split("|")))
# Latin letters typed for the Russian ones that look the same
LOOKS = dict(zip("aceopxykmtbhABCEHKMOPTXY", "асеорхукмтвнАВСЕНКМОРТХУ"))

_SOUND = {"i": "и", "iː": "и", "ɪ": "и", "ɔ": "о", "u": "у", "uː": "у", "ʊ": "у", "aɪ": "ай", "aʊ": "ау", "ɔɪ": "ой", "tʃ": "ч", "dʒ": "дж", "ʃ": "ш",
          "ʒ": "ж", "θ": "т", "ð": "з", "ŋ": "нг", "j": "й", "w": "в", "ɹ": "р", "l": "л", "l̴": "л", "h": "х", "b": "б", "d": "д", "f": "ф",
          "g": "г", "k": "к", "m": "м", "n": "н", "p": "п", "s": "с", "t": "т", "v": "в", "z": "з"}
_PAIRS = (("tsch", "ч"), ("sch", "ш"), ("tch", "ч"), ("sh", "ш"), ("ch", "ч"), ("zh", "ж"), ("kh", "х"), ("th", "т"), ("ph", "ф"), ("ck", "к"),
          ("qu", "кв"), ("ts", "ц"), ("tz", "ц"), ("lla", "лья"), ("llo", "льо"), ("ou", "у"), ("oo", "у"), ("ee", "и"), ("ya", "я"), ("yu", "ю"), ("ia", "ия"), ("ll", "лл"), ("ñ", "нь"))
_ONE = dict(zip("abdefghijklmnopqrstuvwxz", "а б д е ф г х и дж к л м н о п к р с т у в в кс з".split()))
_BACK = {"a": "а", "e": "е", "i": "и", "o": "о", "u": "а", "y": "и"}


@functools.lru_cache(maxsize=1)
def _en():
    from .en import build
    return build()


def _from_english(word: str) -> str | None:
    """Stardust -> ста'рдаст, from the sounds of the English word list; a weak vowel follows its letter."""
    if len(word) < 2:
        return None
    prons, oov, how = _en()._cache(word)
    if not prons or oov or how != "lex":
        return None
    ps = [C.parse_phone(x) for x in prons[0]]
    letters = re.findall("[aeiouy]+", re.sub("e$", "", word) if word[-2:-1] not in "aeiou" else word)
    nuclei = [k for k, (p, _) in enumerate(ps) if C.is_nucleus_ipa(p)]
    same = len(letters) == len(nuclei)
    out = ""
    for k, (p, st) in enumerate(ps):
        nxt = ps[k + 1][0] if k + 1 < len(ps) else ""
        if not C.is_nucleus_ipa(p):
            if p == "j" and nxt[:1] in ("u", "ʊ"):
                continue
            out += "н" if p == "ŋ" and nxt in ("k", "g") else _SOUND.get(p, "")
            continue
        own = letters[nuclei.index(k)] if same else ""
        hard = out[-1:] in tuple("тдрнсз")
        if p in ("u", "uː", "ʊ") and k and ps[k - 1][0] == "j":
            x = "ю"
        elif p == "ɑ":
            x = "о" if own == "o" or not own and "o" in word and "a" not in word else "а"
        elif p in ("ə", "ʌ"):
            x = "а" if st or k == len(ps) - 1 and word[-1] == "a" else _BACK.get(own[:1], "е")
        elif p in ("ɛ", "æ"):
            x = "э" if hard or not out or p == "æ" else "е"
        elif p == "eɪ":
            x = "эй" if hard or not out else "ей"
        elif p == "oʊ":
            x = "о" if k == len(ps) - 1 or not st else "оу"
        elif p in ("ɜ˞", "ə˞"):
            x = "ё" if st and out else {"a": "а", "o": "о"}.get(own[:1], "е") if not st else "э"
            x += "" if nxt == "ɹ" else "р"
        else:
            x = _SOUND.get(p, "")
        out += x[:1] + ("'" if st == 1 and x[:1] != "ё" else "") + x[1:]
    return re.sub("ш[аеио]н(с?)$", r"шн\1", out)                                                 # Station


def _by_letters(word: str) -> str:
    """A name no list has, read as in most languages of Europe; its stress comes from the stress model."""
    s = word.lower().replace("ñ", "\0")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).replace("\0", "ñ")
    s = s.translate(str.maketrans({"ł": "l", "ø": "o", "ß": "s", "ı": "i", "đ": "d"}))
    out, i = "", 0
    while i < len(s):
        pair = next(((a, b) for a, b in _PAIRS if s.startswith(a, i)), None)
        c, nxt = s[i], s[i + 1:i + 2]
        if s[i:] == "h" and s[i - 1:i] in tuple("aeiou"):                                         # Fallujah
            break
        if pair:
            out, i = out + pair[1], i + len(pair[0])
            continue
        if c == "c":
            out += "с" if nxt and nxt in "eiy" else "к"
        elif c == "y":
            out += "й" if nxt and nxt in "aeiou" or out[-1:] in tuple("аеоу") else "и"
        elif c == "e" and not out:
            out += "э"
        else:
            out += _ONE.get(c, "")
        i += 1
    return out


def _spelled(word: str, table: dict[str, str]) -> str:
    return " ".join(table[c] for c in word.lower() if c in table)


def russian_letters(word: str) -> str | None:
    """Meжду with a Latin M or e: the word in Russian letters; None when a letter has no double."""
    if not re.search("[а-яё]", word, re.I) or not all(c in LOOKS for c in re.findall("[A-Za-z]", word)):
        return None
    return "".join(LOOKS.get(c, c) for c in word)


@functools.lru_cache(maxsize=4096)
def respelled(word: str, code: bool = False) -> str | None:
    """The word in Russian letters (several words for a short form), None when it is better left unread.
    code: a figure stands beside it (H5N1, F-16)."""
    w = unicodedata.normalize("NFC", word).replace("’", "'").rstrip(".")
    low = w.lower()
    if len(w) == 1:
        return LETTER.get(low) if w.isupper() or code else None
    if low in NAMES:
        return NAMES[low]
    if low.endswith("'s"):
        x = respelled(w[:-2])
        return x + "с" if x else None
    if "'" in low:
        return respelled(w.replace("'", ""))
    if "." in w:
        return _spelled(w, SPELL) if re.fullmatch(r"(?:\w\.)+\w", w) else None
    if w.isupper() and len(w) < 6:
        known = _from_english(low) if len(w) > 3 else None
        return known or _spelled(low, SPELL)
    parts = re.findall("[A-Z](?=[A-Z][a-z])|[A-Z]+(?![a-zà-ɏ])|[A-Z]?[^A-Z]+", w)                    # MySpace, ZMapp
    if len(parts) > 1 and not re.match("Ma?c[A-Z]", w):
        said = [LETTER[p.lower()] if len(p) == 1 and p.lower() in LETTER else respelled(p[0].upper() + p[1:]) for p in parts]
        return " ".join(said) if all(said) else None
    known = _from_english(low)
    if known:
        return known
    if low.endswith("s") and len(low) > 4:
        one = NAMES.get(low[:-1]) or _from_english(low[:-1])
        if one:
            return one + "с"
    for k in range(len(low) - 4, 3, -1):                                                         # Couchsurfing
        a, b = _from_english(low[:k]), _from_english(low[k:])
        if a and b:
            return a + " " + b
    if not re.search("[aeiouyà-ɏ]", low):
        return _spelled(low, SPELL) if w[:1].isupper() else None
    return _by_letters(w) if w[:1].isupper() else None
