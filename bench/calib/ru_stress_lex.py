"""Round 10 (Russian): offline stress lexicon for word forms the shipped stress lexicon lacks.

    python -m bench.calib.ru_stress_lex build      # writes pronunciada/data/lex/ru_stress_extra.tsv.gz
    python -m bench.calib.ru_stress_lex agree      # silero vs our lexicon on words both know
    python -m bench.calib.ru_stress_lex fix        # writes pronunciada/data/lex/ru_stress_fix.tsv.gz (#6, #23)
    python -m bench.calib.ru_stress_lex tatoeba --file rus_sentences.tsv.bz2 --part 0   # and 1, 2: more votes first

OFFLINE / BENCH ONLY: uses silero-stress (MIT, torch) to put stress marks (and restore ё) on the
sentences of FLEURS-ru train + validation and the Common Voice ru sentences of the cv-real
metadata on disk (dev / test / invalidated tsv). FLEURS-ru TEST text is not used.
Per word form missing from pronunciada/data/lex/ru.tsv.gz (and not an unstressed clitic, not a
one-vowel word, no ё in the prompt): votes over its occurrences in context for (stressed vowel
index, spelling with ё restored). Kept: the majority variant; a second variant is kept as a
homograph alternative when it has >= 25 % of the votes and >= 2 occurrences.
File format: word \\t idx[:respelling][|idx[:respelling]]  (respelling only when ё was restored).
The runtime (pronunciada/text/ru.py) only reads the file; torch is not needed.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

VOWELS = "аеёиоуыэюя"
WORD = re.compile(r"[а-яё+]+(?:-[а-яё+]+)*")
MIN_SHARE, MIN_COUNT = 0.25, 2
FIX_SHARE = 0.75
MIN_NEW = 3
BOTH_SHARE = 0.08          # a corrected word keeps its old reading beside the new one from this share of the votes
OTHER_SHARE = 0.15         # a word the lexicon has right gets its second reading from this share
# set by hand (issue 23, and hyphenated по-... words, whose votes stress the second part as if it stood alone)
BY_HAND = {"мучение": 1, "мучения": 1, "мучений": 1, "мучениях": 1, "оптовый": 1, "оптовая": 1, "оптовые": 1,
           "оптовых": 1, "совершеннолетие": 3, "совершеннолетия": 3, "село": 1, "змея": 1, "прибытие": 1,
           "прибытия": 1, "прибытии": 1, "трудолюбие": 2, "трудолюбия": 2, "полкило": 2, "подешеветь": 3,
           "писал": 1, "писали": 1, "потом": 1, "звонить": 1, "жара": 1, "по-моему": 1, "по-своему": 1, "по-твоему": 1,
           "по-нашему": 1, "по-вашему": 1}
# read by hand: the votes are wrong (names, облегчи́т, ло́ктем, пля́жу) or the other reading is as common
NOT_FIXED = {"витя", "смита", "стива", "стивы", "пляжу", "боба", "бобом", "ромул", "облегчит", "локтем", "эней",
             "чайку", "хана", "бриджтаун", "ложбан"}


def sentences() -> dict[str, list[str]]:
    from bench.data import load
    from bench.data.common import cache_root
    from bench.pipeline.common import records

    out = {"fleurs_train": [r["text"] for r in load("fleurs", "train", "ru")],
           "fleurs_validation": [r["text"] for r in records("fleurs-validation", lang="ru")]}
    cv = []
    d = cache_root() / "data" / "cv-real" / "meta" / "ru"
    csv.field_size_limit(1 << 20)
    for n in ("dev.tsv", "test.tsv", "invalidated.tsv"):
        p = d / n
        if p.exists():
            with p.open(encoding="utf-8") as f:
                cv += [row["sentence"] for row in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]
    out["common_voice"] = sorted(set(cv))
    return out


def _parse(acc_text: str, plain: str):
    """[(word as in plain, stressed vowel index or None, ё-respelling or None)] aligned by position."""
    a = WORD.findall(acc_text.lower())
    p = WORD.findall(plain.lower())
    if len(a) != len(p):
        return []
    out = []
    for wa, wp in zip(a, p):
        s = wa.replace("+", "")
        if s.replace("ё", "е") != wp.replace("ё", "е"):
            return []
        idx, nv = None, 0
        for k, ch in enumerate(wa):
            if ch == "+":
                if k + 1 < len(wa) and wa[k + 1] in VOWELS and (idx is None or "-" in wa):
                    idx = nv                     # hyphenated: the last part's stress is primary
            elif ch in VOWELS:
                nv += 1
        out.append((wp, idx, s if (s != wp and "ё" in s) else None))
    return out


def run_accentor(texts: list[str], batch: int = 64):
    from silero_stress import load_accentor

    acc = load_accentor()
    for t in texts:
        try:
            yield t, acc(t)
        except Exception:  # noqa: BLE001
            continue


def collect():
    from bench.calib.common import calib_cache

    cache = calib_cache() / "round8_ru" / "silero_votes.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    srcs = sentences()
    votes = defaultdict(Counter)
    n = 0
    for name, texts in srcs.items():
        for t, a in run_accentor(texts):
            for w, idx, resp in _parse(a, t):
                if idx is not None:
                    votes[w][f"{idx}:{resp or ''}"] += 1
            n += 1
    out = {"n_sentences": {k: len(v) for k, v in srcs.items()}, "votes": {w: dict(c) for w, c in votes.items()}}
    cache.write_text(json.dumps(out, ensure_ascii=False))
    return out


def tatoeba(path: str, part: int = 0, parts: int = 3, seconds: float = 75):
    """Votes over the Russian sentences of Tatoeba (CC BY 2.0, rus_sentences.tsv.bz2), one part of a seeded
    shuffle, for a fixed time; run the parts side by side. Read by collect_all()."""
    import bz2
    import random
    import time

    from bench.calib.common import calib_cache

    with bz2.open(path, "rt", encoding="utf-8") as f:
        texts = sorted({line.rstrip("\n").split("\t")[2] for line in f})
    random.Random(0).shuffle(texts)
    votes, t0 = defaultdict(Counter), time.time()
    for t, a in run_accentor(texts[part::parts]):
        for w, idx, resp in _parse(a, t):
            if idx is not None:
                votes[w][f"{idx}:{resp or ''}"] += 1
        if time.time() - t0 > seconds:
            break
    p = calib_cache() / "round8_ru" / f"tatoeba_votes.{part}.json"
    p.write_text(json.dumps({w: dict(c) for w, c in votes.items()}, ensure_ascii=False))


def collect_all() -> dict[str, Counter]:
    """Votes of the first corpora and of Tatoeba together."""
    from bench.calib.common import calib_cache

    votes = defaultdict(Counter)
    for w, c in collect()["votes"].items():
        votes[w].update(c)
    for p in sorted((calib_cache() / "round8_ru").glob("tatoeba_votes.*.json")):
        for w, c in json.loads(p.read_text(encoding="utf-8")).items():
            votes[w].update(c)
    return votes


def _by_index(c: dict[str, int]) -> Counter:
    out = Counter()
    for k, n in c.items():
        out[int(k.split(":")[0])] += n
    return out


def _stressed(phones: list[str]) -> int | None:
    from pronunciada.text import _eu_common as C

    nuc = [x for x in phones if C.is_nucleus_ipa(x.rstrip("1"))]
    return next((i for i, x in enumerate(nuc) if x.endswith("1")), None)


def _choose(c: dict[str, int]) -> list[str]:
    tot = sum(c.values())
    items = sorted(c.items(), key=lambda kv: -kv[1])
    keep = [items[0][0]]
    if len(items) > 1 and items[1][1] >= MIN_SHARE * tot and items[1][1] >= MIN_COUNT:
        keep.append(items[1][0])
    return keep


def agree():
    """Agreement of silero's majority stress with the shipped lexicon (digit stress entries,
    words with >= 2 vowels, not clitics), by type and by token."""
    from pronunciada.text import ru as R
    from pronunciada.text import get_g2p

    g = get_g2p("ru")
    V = collect()["votes"]
    t_ok = t_n = k_ok = k_n = 0
    for w, c in V.items():
        v = g.stress.get(w)
        if v is None or not v.isdigit() or w in R.CLITICS or sum(ch in VOWELS for ch in w) < 2:
            continue
        best = int(_choose(c)[0].split(":")[0])
        t_n += 1
        t_ok += best == int(v)
        for key, n in c.items():
            k_n += n
            k_ok += n * (int(key.split(":")[0]) == int(v))
    res = {"types": t_n, "type_agreement": t_ok / max(t_n, 1), "tokens": k_n, "token_agreement": k_ok / max(k_n, 1)}
    # stem-predicted stress (our fallback) vs silero, on words our lexicon lacks
    s_ok = s_n = 0
    for w, c in V.items():
        if w in g.stress or w in R.CLITICS or "ё" in w or sum(ch in VOWELS for ch in w) < 2:
            continue
        k = g._stem_stress(w, sum(ch in VOWELS for ch in w))
        if k is None:
            k = g.stress_model.predict(w, sum(ch in VOWELS for ch in w)) if g.stress_model else None
        if k is None:
            continue
        s_n += 1
        s_ok += k == int(_choose(c)[0].split(":")[0])
    res.update({"our_fallback_vs_silero_types": s_n, "our_fallback_agreement": s_ok / max(s_n, 1)})
    print(json.dumps(res, indent=1))
    return res


def build():
    """Word forms missing from the lexicon: those of the first corpora, and of Tatoeba the ones (>= MIN_NEW
    votes) that the runtime's own guess (shared stem or suffix model) stresses on another vowel."""
    from bench.pipeline.common import repo_root
    from pronunciada.text import get_g2p
    from pronunciada.text import ru as R

    g = get_g2p("ru")
    g.set_extra_stress(False)
    g.set_stress_fix(False)
    first, votes = collect()["votes"], collect_all()
    rows, homo = [f"{w}\t{i}" for w, i in BY_HAND.items() if w not in g.stress], 0
    for w, c in sorted(votes.items()):
        if w in BY_HAND or ("-" in w and w not in first):
            continue
        if w in g.stress or w in R.CLITICS or "ё" in w or sum(ch in VOWELS for ch in w) < 2:
            continue
        keep = _choose(c)
        if w not in first:
            if sum(c.values()) < MIN_NEW:
                continue
            guess = (g.lookup(w) or [g.oov(w)])[0]
            if keep == [f"{_stressed(guess)}:"]:
                continue
        homo += len(keep) > 1
        rows.append(w + "\t" + "|".join(k if not k.endswith(":") else k[:-1] for k in keep))
    p = repo_root() / "pronunciada" / "data" / "lex" / "ru_stress_extra.tsv.gz"
    _write(p, "# silero-stress 1.5 (MIT), applied offline in context to FLEURS-ru train+validation, Common Voice ru "
              "(cv-real metadata) and Tatoeba (CC BY 2.0) sentences; bench/calib/ru_stress_lex.py", rows)
    print(f"{len(rows)} word forms ({homo} with two stress variants), {p.stat().st_size / 1024:.0f} KB")


def build_fix():
    """Issues #6 and #23: stress corrections to the shipped lexicon from the same in-context votes. For a word
    form of >= 2 vowels (not a clitic, no ё in the spelling) with >= MIN_NEW votes: when at least FIX_SHARE of
    them put the stress on one vowel and that is not the lexicon's, the lexicon is overruled, for written-out
    entries too (the word is then read by rule). Words with two readings in use (слова́ / сло́ва) get both, and
    no stress is demanded of them (_eu_base.build_word). Spelling is left as it is (no ё restored): on native
    speech (FLEURS-ru test / validation, Common Voice ru) that made scores worse, and so did correcting on a
    weak majority (< FIX_SHARE). Writes pronunciada/data/lex/ru_stress_fix.tsv.gz (word \\t index)."""
    from bench.pipeline.common import repo_root
    from pronunciada.text import get_g2p
    from pronunciada.text import ru as R

    g = get_g2p("ru")
    first, rows = collect()["votes"], [f"{w}\t{i}" for w, i in BY_HAND.items() if w in g.stress]
    for w, c in sorted(collect_all().items()):
        v = g.stress.get(w)
        nv = sum(ch in VOWELS for ch in w)
        if v is None or w in BY_HAND or "-" in w or w in R.CLITICS or w in R.EXC_WORD or "ё" in w or nv < 2 or w in NOT_FIXED:
            continue
        if sum(c.values()) < MIN_NEW and not (w in first and v.isdigit()):
            continue
        if v.isdigit():
            have = int(v)
        else:
            ph = v.split()
            have = _stressed(ph)
            if sum(R.C.is_nucleus_ipa(x.rstrip("1")) for x in ph) != nv:
                continue
        by_idx = _by_index(c)
        idx, n = by_idx.most_common(1)[0]
        old = _by_index(first.get(w, {})) if v.isdigit() else None
        was = old.most_common(1)[0] if old else None        # corrected in 1.1: kept while still the majority
        if idx != have and (n >= FIX_SHARE * sum(by_idx.values())
                            or was and was[0] == idx and was[1] >= FIX_SHARE * sum(old.values())):
            # both readings exist (сте́ны / стены́, бо́льшая / больша́я): either is accepted
            both = have is not None and by_idx[have] >= max(2, BOTH_SHARE * sum(by_idx.values()))
            rows.append(f"{w}\t{idx}|{have}" if both else f"{w}\t{idx}")
        elif v.isdigit():
            other = [(m, k) for k, m in by_idx.items() if k != have]
            if other and max(other)[0] >= max(2, OTHER_SHARE * sum(by_idx.values())):
                rows.append(f"{w}\t{have}|{max(other)[1]}")
    p = repo_root() / "pronunciada" / "data" / "lex" / "ru_stress_fix.tsv.gz"
    _write(p, "# stress corrections to ru.tsv.gz: silero-stress 1.5 (MIT) in context on FLEURS-ru train+validation, "
              f"Common Voice ru (cv-real metadata) and Tatoeba (CC BY 2.0) sentences, majority >= {FIX_SHARE}; "
              "bench/calib/ru_stress_lex.py fix (issues #6, #23)", rows)
    print(f"{len(rows)} corrected word forms, {p.stat().st_size / 1024:.0f} KB")


def _write(p: Path, header: str, rows: list[str]) -> None:
    with p.open("wb") as fb, gzip.GzipFile(filename="", mode="wb", compresslevel=9, fileobj=fb, mtime=0) as f:
        f.write((header + "\n" + "\n".join(rows) + "\n").encode())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["build", "agree", "fix", "tatoeba"])
    ap.add_argument("--file", help="tatoeba: rus_sentences.tsv.bz2")
    ap.add_argument("--part", type=int, default=0)
    a = ap.parse_args()
    if a.step == "tatoeba":
        return tatoeba(a.file, a.part)
    {"build": build, "agree": agree, "fix": build_fix}[a.step]()


if __name__ == "__main__":
    main()
