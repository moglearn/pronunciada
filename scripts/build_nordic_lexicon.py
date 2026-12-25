"""Norwegian and Swedish pronunciations for pronunciada/text/nb.py and sv.py, from the NST lexicons (Språkbanken, National Library of Norway, CC0).

    python scripts/build_nordic_lexicon.py nb no.leksikon.tar.gz      # nb.no/sprakbanken, resource sbr-23
    python scripts/build_nordic_lexicon.py sv sv.leksikon.tar.gz      # resource sbr-22
      -> pronunciada/data/lex/nb.tsv.gz, sv.tsv.gz: word, tab, its pronunciation

The transcriptions are SAMPA. Here they become the sounds the readers work in, without tone and stress. Only the words
that the rules read in another way are kept, so build the lists again after a change to the rules of nb.py or sv.py."""
import gzip
import re
import sys
import tarfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
LEX = ROOT / "pronunciada" / "data" / "lex"
PART = re.compile(r"E\*u0|[Ea]\*U|x\\|s'|\{\*I|9\*Y|A\*I|O\*Y|u0|[A-Za-z0-9{}@]`?|[:=]|.")
PLAIN = {"ʈ": "t", "ɖ": "d", "ɳ": "n", "ɭ": "l", "ʂ": "s"}
VOWEL = "ieɛæøœʉuʊoɔɑyʏə"
NB = dict(x.split() for x in """i i;I ɪ;e e;E ɛ;{ æ;2 ø;9 œ;} ʉ;u0 ʉ;u u;U ʊ;o o;O ɔ;A ɑ;y y;Y ʏ;@ ə;E*u0 æʉ;{*I æɪ;9*Y œʏ;A*I ɑɪ;O*Y ɔʏ
r ɾ;g ɡ;N ŋ;S ʃ;C ç;s` ʂ;t` ʈ;d` ɖ;n` ɳ;l` ɭ;: ː""".replace("\n", ";").split(";")) | {c: c for c in "bdfhjklmnpstv"}


def norwegian(x: str, w: str) -> str | None:
    """'""ju:r$%SElv' -> 'juːɾʃɛlv'; None: a sign that is not known."""
    syl, out = x.split("$"), ""
    main = next((k for k, s in enumerate(syl) if '"' in s), 0)
    for k, s in enumerate(syl):
        weak, p = s[:1] not in ('"', "%"), ""
        parts = PART.findall(re.sub('["%]', "", s))
        for i, u in enumerate(parts):
            last = i == len(parts) - 1
            if u == "=":                                             # a syllable without a vowel: gaten, "gA:$tn="
                p = p[:-1] + "ə" + p[-1:]
                continue
            if u not in NB:
                return None
            v = NB[u]
            if u == "@" and k < main:                                # before the stress e is a full vowel
                v = "e" if last else "ɛ"
            elif weak and last:
                v = {"ɪ": "i", "ʊ": "u", "ʏ": "y", "œ": "ø"}.get(v, v)
            p += v
        if p[:1] in VOWEL and p and out and out[-1] in VOWEL + "ː" or out[-1:] == "t" and p[:1] == "ʃ":
            out += "."
        out += p
    flat = lambda m: m[1] + PLAIN[m[2]]      # noqa: E731
    out = re.sub("([ʈɖɳɭʂ]ə)([ɳɭ])(?=$|ʂ|s$|ə$)", flat, out)
    out = re.sub(r"\.ə([ɳɭ])", lambda m: "ɾə" + PLAIN[m[1]], out)          # fjorden, dyrene: the r is heard before the ending
    if w.endswith("erens"):
        out = re.sub("[əɾ]ɳ[ʃʂs]$", "əɾəns", out)
    if re.search("ere[nl]$", w):                                       # sommeren
        out = re.sub("(?<=[^ɾəː])ə([ɳɭ])$", lambda m: "əɾə" + PLAIN[m[1]], out)
    out = re.sub("(ən|əl)ʂ$", r"\1s", out).replace("ʃl", "ʂl")
    out = re.sub("([lɾŋ])ɡt", r"\1kt", out)
    out = re.sub("ŋ(?=[tʃ])", "ŋk", out) if re.search("nkt|nksj", w) else out
    if not re.search("n[gk]", w):                                      # resonans, presentere: n, not the French ng
        out = out.replace("ŋs", "ns").replace("sɑŋt", "sɛnt")
    out = re.sub("əl(?=nə?$)", "ələ", out) if re.search("elene?$", w) else out
    out = re.sub("ət$", "ə(t)", out) if w.endswith("et") else re.sub("əs$", "əts", out) if w.endswith("ets") else out
    return re.sub("^ɑːv", "ɑː(v)", out) if re.match("av[^aeiouyæøå]", w) else out


SV = dict(x.split() for x in """i i;I ɪ;e ɛ;E ɛ;{ æ;2 ø;9 œ;} ʉ;u0 ɵ;u u;U ʊ;o o;O ɔ;A ɑ;a a;y y;Y ʏ;E*U ɛ͡ʊ;a*U a͡ʊ
g g;N ŋ;x\\ ɧ;s' ɕ;s` ʂ;t` ʈ;d` ɖ;n` ɳ;l` ɭ;: ː""".replace("\n", ";").split(";")) | {c: c for c in "bdfhjklmnprstv"}


def swedish(x: str, w: str) -> str | None:
    """'je$ne$"rA:l' -> 'jEnErɑːl'; E and U are the weak vowels of sv.py. None: a sign that is not known."""
    out = ""
    for s in x.split("$"):
        weak, p = s[:1] not in ('"', "%"), ""
        parts = PART.findall(re.sub('["%]', "", s))
        for i, u in enumerate(parts):
            if u not in SV:
                return None
            long = parts[i + 1:i + 2] == [":"]
            if weak and u == "}" and long:                           # only a stressed u is long: kultur
                p += "ɵ"
                parts[i + 1] = ""
            else:
                p += "e" if u == "e" and long else {"e": "E", "U": "U"}.get(u, SV[u]) if weak and not long else SV[u]
        if p[:1] in SV_VOWEL and p and out and out[-1] in SV_VOWEL + "ː":
            out += "."
        out += p
    out = re.sub(f"([aɛɔ])j(?![{SV_VOWEL}])", r"\1͡j", out)
    out = re.sub("ɛ(ː?)(?=[rʈɖɳɭʂ])", r"æ\1", re.sub("øː(?=[rʈɖɳɭʂ])", "œː", out)) if "r" in w else out
    out = out if re.search("r[td]", w) else out.replace("ʈʂ", "tɕ")
    out = re.sub("^eːr(?=[^aɛæeiɪoɔuʊyʏøœɵʉɑE])", "ær", out) if w.startswith("er") else out
    out = re.sub("r(?=[ʈɖɳɭʂ])", "", out).replace("ɪnɵstr", "ɪndɵstr")
    out = re.sub("dɑːg(?=$|s$|En|ar)", "dɑː(g)", re.sub("ɪgheːt", "ɪ(g)heːt", out))      # consonants that are often left out
    out = re.sub("ɧœn(s?)$", r"ɧøːn\1", out) if re.search("sjöns?$", w) else out
    out = out.replace("ɖʂ", "ɖs").replace("lɪktviːs", "lɪ(k)tviːs")
    return re.sub("ɪkt$", "ɪ(k)t", out) if w.endswith("igt") else re.sub("ɪg$", "ɪ(g)", out) if w.endswith("ig") else out


SV_VOWEL = "aɛæeiɪoɔuʊyʏøœɵʉɑEU"
CONVERT = {"nb": norwegian, "sv": swedish}
SAME = {"nb": str.maketrans("ʊɪʏʂʃəɛæœ", "uiysseeeø"), "sv": str.maketrans("ʊUɪʏʂʃEæø", "ɔɔiyɧɧɛɛœ", ".()͡")}
HAND = {      # words that the readers have by hand, all their forms: kept as they are there
    "nb": "ferdig(e|es|het.*)?$|følg|nylig|tjue|utilgjeng|størrelse|design(e|er|et|en|s)?$|nordiske?$|handling|sykkel|(etter|for)?middag|torsdag|nødvendig|utvid|halvøy|akkurat|døds|camping|gambl|pakistans?$|tvers",
    "sv": "generell|signif|industri|show|anger$|driver$|registr|.*hormon|(grill|efter|för)?middag|ungefär|.*konferens",
}


def same(lang: str, x: str) -> str:
    """A reading without the differences that the readers allow or that are only spelling."""
    x = re.sub("n(?=[kgɡ])", "ŋ", re.sub(r"(.)\|.", r"\1", x))
    if lang == "nb":
        x = re.sub(r"\(t\)$|[.()]", "", x).replace("eː", "Eː").replace("æː", "Æː")
    else:
        x = re.sub("œː(?=[rʂʈɖɳɭ])", "œ", x)                           # för-
    return x.translate(SAME[lang])


def listed(lang: str, src: str) -> dict[str, list[str]]:
    """The words of the lexicon with their readings, words of the basic list first."""
    lex, basic = defaultdict(list), set()
    with tarfile.open(src) as t:
        for line in t.extractfile(max((m for m in t if m.isfile()), key=lambda m: m.size)):
            r = line.decode("latin-1").split(";")
            w = r[0].lower()
            if len(r) < 24 or re.search("[A-ZÅÄÖÆØ]{2}", r[0]) or not re.fullmatch("[a-zæøåéäö]+", w) or r[9] not in ("", "0"):
                continue
            if "LEX" in r[5]:
                basic.add(w)
            if len(w) < 4 and r[1].startswith("PM"):
                continue
            for x in (r[11], r[15], r[19], r[23]):
                v = x and "_" not in x and CONVERT[lang](x, w)
                if v and v not in lex[w]:
                    lex[w].append(v)
    return {w: lex[w] for w in sorted(lex, key=lambda w: (w not in basic, len(w), w))}


def main(lang: str, src: str) -> None:
    from importlib import import_module
    front = import_module("pronunciada.text." + lang)
    words, reader, kept = listed(lang, src), front.build(), {}
    reader._lex = kept
    hand = front.AS if lang == "sv" else {**front.WORDS, **front._TAIL}
    for w, ways in words.items():
        if w in hand or re.match(HAND[lang], w) or not re.search("[aeiouyæøåäö]", w):
            continue
        if not {same(lang, x) for x in reader.plain(w)} & {same(lang, x) for x in ways}:
            kept[w] = ways[0]
            if lang == "nb":
                reader._read.cache_clear()
        if len(kept) == MOST:
            break
    out = LEX / f"{lang}.tsv.gz"
    with open(out, "wb") as fb, gzip.GzipFile(fileobj=fb, mode="wb", compresslevel=9, mtime=0) as f:
        f.write("".join(f"{w}\t{v}\n" for w, v in sorted(kept.items())).encode("utf-8"))
    print(len(words), "words,", len(kept), "kept,", round(out.stat().st_size / 1e6, 2), "MB")


MOST = 200_000              # words kept: the basic list first, then the inflected forms from the shortest

if __name__ == "__main__":
    main(*sys.argv[1:])
