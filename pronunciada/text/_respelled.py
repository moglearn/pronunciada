"""Words of the rule-read languages that do not follow the spelling, mostly loan words and names.

"word=reading", or "word=reading|reading" for the usual ones, the first most common. A reading is the word
respelled in the language's own spelling, or its sounds (IPA) after a "/". Entries were checked against
native recordings where some were at hand; the others are the standard pronunciation.
"""
from __future__ import annotations

_TEXT = {
    "bg": "д-р=доктор г-н=господин г-жа=госпожа",
    "cs": "george=džordž|džordš",
    "el": "επτά=επτά|εφτά δεκαεπτά=δεκαεπτά|δεκαεφτά οκτώ=οκτώ|οχτώ δεκαοκτώ=δεκαοκτώ|δεκαοχτώ εννέα=εννέα|εννιά "
          "δεκαεννέα=δεκαεννέα|δεκαεννιά κκε=κουκουέ φπα=φιπιά",
    "fi": "bach=bah whatsapp=vatsap coach=koutsh team=tiim weekend=viikend charlotte=šarlot christian=kristian",
    "hr": "covid=kovid e-mail=imejl|email",
    "hu": "show=só kazinczy=kazinci móricz=móric croissant=kroászon e-mail=ímél rákóczi=rákóci madách=madács "
          "manager=menedzser whatsapp=vacep széchenyi=szécsényi batthyány=battyányi youtube=jútúb eötvös=ötvös "
          "york=jork vörösmarty=vörösmarti weöres=vörös",
    "id": "qur'an=kuran al-qur'an=alkuran jum'at=jumat prabowo=/prabowo jokowi=/d͡ʒokowi soeharto=suharto "
          "soekarno=sukarno cabe=/t͡ʃabe sate=/sate",
    "nb": "fjortende=fjurtende sekstende=seistende syttende=søttende bach=/bɑk jeans=/dʒiːns munch=/mʊŋk google=/ɡuːɡəl chat=/tʃæt team=/tiːm champagne=/ʃɑmpɑnj "
          "museet=/mʉseːə morgenen=/mɔrɡənən|/mɔːrənən",
    "sk": "clown=/klawn spaghetti=/spaɡɛti coach=/kowt͡ʃ website=/vɛpsajt manager=/mɛnɛd͡ʒɛr",
}
RESPELLED = {lang: dict(p.split("=", 1) for p in text.split()) for lang, text in _TEXT.items()}
_ENDED = {lang: sorted((w for w in RESPELLED[lang] if len(w) > 5), key=len, reverse=True) for lang in ("fi", "hu")}


def respelled(lang: str, word: str) -> list[str]:
    """The readings of `word` (lower case), [] when it is read by rule. Finnish and Hungarian words keep their
    endings: Rákóczival is read like "rákócival"."""
    table = RESPELLED.get(lang)
    if not table:
        return []
    got = table.get(word)
    if got is None and lang in _ENDED:
        w = next((w for w in _ENDED[lang] if word.startswith(w) and len(word) - len(w) < 6), None)
        got = w and "|".join(v + word[len(w):] for v in table[w].split("|"))
    return got.split("|") if got else []
