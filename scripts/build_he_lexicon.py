"""Hebrew readings for pronunciada/text/he.py, from web text pointed by a published model.

Hebrew is written without most of its vowels. Here a large sample of ordinary text gets its vowel points from Dicta's
DictaBERT-large-char-menaked (CC BY 4.0), and the list keeps how each spelling was read, the most common reading first.

    python scripts/build_he_lexicon.py sentences fineweb.parquet work      # work/sentences.txt: sentences that show every common word a few times
    python scripts/build_he_lexicon.py point model work                    # work/pointed/*.txt; can be stopped and started again
    python scripts/build_he_lexicon.py list work
      -> pronunciada/data/lex/he.tsv.gz       spelling, tab, its readings with "|" between them
      -> pronunciada/data/lex/he_lts.tsv.gz   how a letter sounds between others, for words that are not listed

fineweb.parquet: huggingface.co/datasets/HuggingFaceFW/fineweb-2, data/heb_Hebr/train/005_00000.parquet (ODC-BY 1.0)
model:           huggingface.co/dicta-il/dictabert-large-char-menaked: model.safetensors, config.json and tokenizer.json
Needs pyarrow for the first step, torch and safetensors for the second. The first two take a few minutes and about
two hours on a laptop."""
import collections
import glob
import gzip
import json
import os
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pronunciada.text import he  # noqa: E402

LEX = ROOT / "pronunciada" / "data" / "lex"
WORDS = 300_000             # spellings looked for, by the number of texts they occur in
WORD = re.compile(r"[א-ת]+(?:['׳״\"][א-ת]+)*['׳]?")
MARK = "\u05b0-\u05bc\u05c1\u05c2\u05c7*"
POINTED = re.compile(rf"[א-ת][{MARK}]*(?:['׳״\"]?[א-ת][{MARK}]*)*['׳]?")


# --------------------------------------------------------------------------- sentences

def sentences(parquet: str, work: Path) -> None:
    import pyarrow.parquet as pq

    f = pq.ParquetFile(parquet)
    groups = range(f.metadata.num_row_groups)
    texts = lambda g: f.read_row_group(g, columns=["text"])["text"].to_pylist()
    count = collections.Counter()
    for g in groups:
        for x in texts(g):
            count.update(set(WORD.findall(x)))
    rank = {w: i for i, (w, _) in enumerate(count.most_common(WORDS))}
    need = [10 if i < 60_000 else 7 if i < 150_000 else 5 for i in range(len(rank))]
    seen, out = set(), []
    for g in groups:
        for x in texts(g):
            if re.search("[\u05b0-\u05bc]", x):
                continue
            taken = 0
            for s in re.split(r"(?<=[.!?:;])\s+|\n+", x):
                if not 25 < len(s) < 260 or taken > 40:
                    continue
                ranks = {rank[w] for w in WORD.findall(s) if w in rank}
                want = [r for r in ranks if need[r] > 0]
                if len(ranks) < 4 or not want or sum(c.isascii() and c.isalpha() for c in s) > 0.2 * len(s):
                    continue
                if len(want) * 18 < len(s):                         # only the words around a rare one
                    rare = [r for r in want if r > 30_000 and need[r] > (0 if g > 200 else 2)]
                    if not rare:
                        continue
                    parts, r = s.split(), max(rare)
                    k = next((i for i, p in enumerate(parts) if any(rank.get(w) == r for w in WORD.findall(p))), None)
                    if k is None:
                        continue
                    s = " ".join(parts[max(0, k - 5): k + 6])
                    want = [r for r in {rank[w] for w in WORD.findall(s) if w in rank} if need[r] > 0]
                if s in seen:
                    continue
                seen.add(s)
                taken += 1
                for r in want:
                    need[r] -= 1
                out.append(" ".join(s.split()))
    random.Random(1).shuffle(out)
    work.mkdir(parents=True, exist_ok=True)
    (work / "sentences.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(len(out), "sentences,", sum(map(len, out)), "letters")


# --------------------------------------------------------------------------- points

class Pointer:
    """The published model in plain torch: a BERT over characters with two linear heads, one for the vowel points and one for the dot of ש."""

    def __init__(self, model: Path):
        import torch
        from safetensors import safe_open

        self.torch = torch
        self.classes = json.loads((model / "config.json").read_text(encoding="utf-8"))["nikud_classes"]
        self.ids = json.loads((model / "tokenizer.json").read_text(encoding="utf-8"))["model"]["vocab"]
        self.device = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
        kind = torch.float32 if self.device == "cpu" else torch.float16
        with safe_open(model / "model.safetensors", "pt") as f:
            self.w = {k: f.get_tensor(k).to(self.device, kind) for k in f.keys()}

    def __call__(self, texts: list[str]) -> list[str]:
        torch, w = self.torch, self.w
        F = torch.nn.functional
        n, b = max(map(len, texts)) + 2, len(texts)
        ids, mask = torch.full((b, n), 3), torch.zeros(b, n, dtype=torch.bool)
        for i, s in enumerate(texts):
            x = [1] + [self.ids.get(c.lower(), 0) for c in s] + [2]
            ids[i, : len(x)], mask[i, : len(x)] = torch.tensor(x), True
        linear = lambda x, k: F.linear(x, w[k + ".weight"], w[k + ".bias"])
        norm = lambda x, k: F.layer_norm(x, x.shape[-1:], w[k + ".weight"], w[k + ".bias"], 1e-12)
        with torch.inference_mode():
            ids, mask, e = ids.to(self.device), mask.to(self.device)[:, None, None, :], "bert.embeddings."
            x = norm(w[e + "word_embeddings.weight"][ids] + w[e + "position_embeddings.weight"][:n] + w[e + "token_type_embeddings.weight"][0], e + "LayerNorm")
            for k in range(24):
                p = f"bert.encoder.layer.{k}."
                q, key, v = (linear(x, f"{p}attention.self.{z}").view(b, n, 16, 64).transpose(1, 2) for z in ("query", "key", "value"))
                y = F.scaled_dot_product_attention(q, key, v, attn_mask=mask).transpose(1, 2).reshape(b, n, 1024)
                x = norm(x + linear(y, p + "attention.output.dense"), p + "attention.output.LayerNorm")
                x = norm(x + linear(F.gelu(linear(x, p + "intermediate.dense")), p + "output.dense"), p + "output.LayerNorm")
            vowel, dot = (linear(x, f"menaked.{z}_cls").argmax(-1).cpu().tolist() for z in ("nikud", "shin"))
        return ["".join(self._letter(c, vowel[i][j], dot[i][j]) for j, c in enumerate(s, 1)) for i, s in enumerate(texts)]

    def _letter(self, c: str, vowel: int, dot: int) -> str:
        if not "א" <= c <= "ת":
            return c
        c += ("\u05c1", "\u05c2")[dot] if c == "ש" else ""
        return c + (("*" if c in "אוי" else "") if self.classes[vowel] == "<MAT_LECT>" else self.classes[vowel])


def point(model: str, work: Path, piece: int = 8192, room: int = 8000) -> None:
    lines = (work / "sentences.txt").read_text(encoding="utf-8").splitlines()
    (work / "pointed").mkdir(exist_ok=True)
    read = Pointer(Path(model))
    for k in range(0, len(lines), piece):
        f = work / "pointed" / f"{k // piece:04}.txt"
        if f.exists():
            continue
        part, out, i = sorted(lines[k: k + piece], key=len), [], 0
        while i < len(part):
            j = i + 1
            while j < len(part) and (len(part[j]) + 2) * (j - i + 1) < room:
                j += 1
            out += read(part[i:j])
            i = j
        f.with_suffix(".part").write_text("\n".join(out) + "\n", encoding="utf-8")
        os.replace(f.with_suffix(".part"), f)
        print(f.name, "of", len(lines) // piece, flush=True)


# --------------------------------------------------------------------------- list

# words whose first ב or כ belongs to them although the rest is a common word too
WHOLE = frozenset("""בלי כבר כמו כלי כדי כדאי כדאית כלל כללי כלום כלב כלפי בני בנות בריאות כמות כתב ברית בתי כביש כבישים כתום כתומים כפוף כפופים כרוב כריס ברלין ברזילי
כפר כפרים כתם כתמים כתר כתרים כרמים כלולים כלור כרום כליאה כליון כפייה כפויה כבולה ברוקס בריקים ברונזה ברנר ברנרד בסיסי בסיס בלוג בלוגים בלוף בלונד בלוק בלייב
בליטות כנען בלימה בנה בניה בנייה ברוך כנסת כניסה""".split())
SHARE = 0.2                 # a second reading is kept when it is at least this common


class Readings:
    def __init__(self, counts: dict[str, collections.Counter]):
        self.counts, self.cells, self.alone = counts, {}, collections.Counter()
        for forms in counts.values():
            for m, k in forms.items():
                x = self.cells[m] = he._cells(m)
                starts = he._starts(x)
                for i in starts:                                    # how often a pointed word occurs without be-, ke- before it
                    if not any(x[j][0] in "bk" and x[j][1] == he._SHVA for j in starts if j < i):
                        self.alone[self._key(x[i:])] += k

    @staticmethod
    def _key(cells) -> tuple:
        return tuple((c, p, dot and i > 0 and c in "bkp", sin) for i, (c, p, dot, sin, *_) in enumerate(cells))

    def small(self, m: str, w: str, k: int):
        """Whether a ב or כ is the small word: the rest is a word of its own that is not much rarer."""
        x = self.cells[m]

        def is_small(i: int) -> bool:
            if w[i:] in WHOLE:
                return False
            share, letter = self.alone[self._key(x[i + 1:])] / k, x[i + 1][0]
            if share < 0.02:                                        # never alone: briut, klavim; but bemisgarto
                return letter == "m" or not share and len(x) - i > 6 and letter not in "rln"
            return share >= 0.1 or x[i][0] == "b" and letter not in "rln"
        return is_small

    def read(self, m: str, w: str, k: int) -> list[str]:
        v = he.from_points(m, self.small(m, w, k))
        x, out = self.cells[m], [v]
        i = he._starts(x)[-1]
        # bitkufa, limdina: many say be-, le- and then the word as it is alone
        if i + 2 < len(x) and x[i][0] in "bkl" and x[i][1] == he._HIRIQ and x[i + 1][1] == he._SHVA and self.alone[self._key(x[i + 1:])] >= 0.1 * k:
            j = v.find((x[i][0].translate(he._SOFT) if i else x[i][0]) + "i")
            if j >= 0:
                a, c, b = v[: j + 1], v[j + 2: j + 3], v[j + 3:]
                if x[i + 1][0] in "bkp":
                    out.append(a + "e" + x[i + 1][0] + b)
                elif x[i + 1][0] in "mnlryw":
                    out.append(a + "e" + c + "e" + b)
                else:
                    out = [a + "I" + c + b]
        return out

    def listed(self, w: str) -> list[str]:
        total, seen, more = 0, collections.Counter(), {}
        for m, k in self.counts[w].items():
            if self.cells[m] and he.has_points(m):
                first, *other = self.read(m, w, k)
                total += k
                seen[first] += k
                more[first] = other
        keep = [v for i, (v, k) in enumerate(seen.most_common(3)) if i == 0 or k > 1 and k >= SHARE * total]
        return [x for x in dict.fromkeys(keep + [x for v in keep for x in more[v]]) if x]


def contexts(items: list[tuple[str, list[str]]], least: int = 3) -> dict[str, str]:
    """Letter contexts -> the sounds of a letter. A context is kept only where it says something else than the shorter ones."""
    seen = [collections.defaultdict(collections.Counter) for _ in range(he.CONTEXTS)]
    for w, sounds in items:
        for i, x in enumerate(sounds):
            for t, key in zip(seen, he.context(w, i, "".join(sounds[:i]))):
                t[key][x] += 1
    shorter = {}
    for w, sounds in items:
        for i in range(len(sounds)):
            keys = he.context(w, i, "".join(sounds[:i]))
            for k, key in enumerate(keys):
                shorter.setdefault(key, keys[k + 1:])
    out: dict[str, str] = {}
    for k in range(he.CONTEXTS - 1, -1, -1):
        for key, c in sorted(seen[k].items()):
            x, n = max(c.items(), key=lambda t: (t[1], t[0]))
            total = sum(c.values())
            if k < he.CONTEXTS - 1 and (total < least or n < 0.5 * total or x == next((out[s] for s in shorter[key] if s in out), None)):
                continue
            out[key] = x
    return out


def write(name: str, rows) -> None:
    with open(LEX / name, "wb") as fb, gzip.GzipFile(fileobj=fb, mode="wb", compresslevel=9, mtime=0) as f:
        f.write("".join(f"{a}\t{b}\n" for a, b in sorted(rows)).encode("utf-8"))
    print(name, round((LEX / name).stat().st_size / 1e6, 2), "MB")


def make_list(work: Path) -> None:
    counts: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for f in sorted(glob.glob(str(work / "pointed" / "*.txt"))):
        for line in open(f, encoding="utf-8"):
            for m in POINTED.findall(line):
                m = m.replace("״", '"').replace("׳", "'")
                counts[re.sub(f"[{MARK}]", "", m)][m] += 1
    r = Readings(counts)
    rows = [(w, "|".join(v)) for w in counts if len(w) > 1 and '"' not in w and (v := r.listed(w))]
    print(len(rows), "words,", sum("|" in v for _, v in rows), "with several readings")
    write("he.tsv.gz", rows)
    items = []
    for w, _ in rows:
        m, k = max(counts[w].items(), key=lambda t: (t[1], t[0]))
        if len(w) > 2 and r.cells[m] and he.has_points(m):
            sounds = [""] * len(w.replace("'", ""))
            for x, p in zip(r.cells[m], he.pieces(r.cells[m], r.small(m, w, k))):
                sounds[x[5]] = p.translate(str.maketrans("BKP", "bkp"))
            items.append((w.replace("'", ""), sounds))
    write("he_lts.tsv.gz", contexts(items).items())


if __name__ == "__main__":
    step, *args = sys.argv[1:]
    if step == "sentences":
        sentences(args[0], Path(args[1]))
    elif step == "point":
        point(args[0], Path(args[1]))
    else:
        make_list(Path(args[0]))
