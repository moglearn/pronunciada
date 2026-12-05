"""What each language's text front-end does with text that is not plain words (no speech model needed).

    python -m bench.robustness.text_matrix          # -> results/tables/robustness_text_matrix.json

Per language and case: "ok" (words came back), "empty" (no sounds: the scorer raises a clear ValueError),
"error" (any other exception: a defect), and for numbers whether the digits were read ("read") or dropped.
"""
import json
import warnings

warnings.simplefilter("ignore")
from pronunciada.text import get_g2p            # noqa: E402
from pronunciada.text.base import prepare_text  # noqa: E402

LANGS = ("en", "de", "es", "fr", "it", "pt", "ru", "ja", "ko", "zh")
BASE = {"en": "I have {} books", "de": "Ich habe {} Bücher", "es": "Tengo {} libros", "fr": "J'ai {} livres",
        "it": "Ho {} libri", "pt": "Tenho {} livros", "ru": "У меня {} книг", "ja": "本が{}冊あります",
        "ko": "책이 {} 권 있어요", "zh": "我有{}本书"}
CASES = {"integer": "7", "two digits": "42", "large": "1250", "decimal": "3.5", "decimal comma": "3,5", "thousands": "12,000",
         "year": "1999", "ordinal": "3rd", "percent": "50%", "currency $": "$5", "currency €": "5 €", "time": "3:45",
         "date": "12/05/2026", "phone": "555-0199", "range": "5-7", "fraction": "1/2", "negative": "-3", "roman": "XIV",
         "abbreviation": "Dr.", "acronym": "NASA", "initials": "U.S.A.", "email": "bob@example.com", "url": "https://example.com",
         "hashtag": "#hello", "emoji": "🙂", "latin word": "pizza", "english name": "Michael Johnson", "cyrillic": "Москва",
         "kanji": "東京", "hangul": "서울", "arabic": "سلام", "accented": "café", "apostrophe": "o'clock", "hyphenated": "well-known",
         "quotes": "“yes”", "ellipsis": "…", "units": "5 kg", "temperature": "20°C", "math": "2+2=4", "ampersand": "R&D",
         "slash": "and/or", "underscore": "snake_case", "html": "<b>x</b>", "long number": "12345678901234567890"}
out = {}
for lang in LANGS:
    g = get_g2p(lang)
    base = g(prepare_text(BASE[lang].format("X" if lang not in ("ja", "ko", "zh") else ""), lang))
    n0 = len(base.words)
    row = {}
    for name, ins in CASES.items():
        text = BASE[lang].format(ins)
        try:
            ref = g(prepare_text(text, lang))
            nw, nph = len(ref.words), len(ref.phones)
            row[name] = {"status": "ok" if nph else "empty", "words": nw, "sounds": nph,
                         "said": " ".join(w.text for w in ref.words)[:80]}
        except ValueError as e:
            row[name] = {"status": "refused", "msg": str(e)[:100]}
        except Exception as e:                          # noqa: BLE001
            row[name] = {"status": "error", "msg": f"{type(e).__name__}: {e}"[:120]}
    out[lang] = row
    bad = {k: v for k, v in row.items() if v["status"] in ("error",)}
    print(lang, "errors:", {k: v["msg"] for k, v in bad.items()} or "none", flush=True)
json.dump(out, open("results/tables/robustness_text_matrix.json", "w"), ensure_ascii=False, indent=1)
# digits: does the reference grow when a number is inserted, compared with the same sentence without it?
print("\ncase | per language: sounds with the item minus sounds of the bare sentence (0 or less = dropped)")
bare = {l: len(get_g2p(l)(prepare_text(BASE[l].format(""), l)).phones) for l in LANGS}
for name in CASES:
    print(f"{name:14s}", " ".join(f"{l}:{(out[l][name].get('sounds', 0) - bare[l]) if out[l][name]['status'] != 'error' else 'ERR':>4}" for l in LANGS))
