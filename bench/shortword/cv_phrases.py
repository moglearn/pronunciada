"""Short phrases (2-4 words; ja / zh: 3-7 characters) from the Common Voice 22.0 test split (validated, CC0):
<= 200 per language, one per speaker, drawn with Random(20261205); speaker-hash split dev / test."""
import csv, hashlib, io, json, random, sys, tarfile, urllib.request
from pathlib import Path
csv.field_size_limit(10**9)
B = "https://huggingface.co/datasets/fsicoli/common_voice_22_0/resolve/ae911de250fe9375d08e2daa2105b671d659d446"
for lang in sys.argv[1].split(","):
    with urllib.request.urlopen(f"{B}/transcript/{lang}/test.tsv") as resp:
        rows = list(csv.DictReader(io.TextIOWrapper(resp, encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE))
    cand = []
    for i, r in enumerate(rows):
        s = (r.get("sentence") or "").strip()
        core = s.strip(" .!?,。！？，¿¡、")
        ok = 3 <= len(core) <= 7 and " " not in core if lang in ("ja", "zh-CN") else 2 <= len(core.split()) <= 4 and len(core) <= 28
        if ok and i < 40000 and not any(ch.isdigit() for ch in core):
            cand.append(r)
    random.Random(20261205).shuffle(cand)
    seen, pick = set(), []
    for r in cand:
        if r["client_id"] in seen or len(pick) >= 200: continue
        seen.add(r["client_id"])
        split = "dev" if int(hashlib.sha1(r["client_id"].encode()).hexdigest(), 16) % 2 == 0 else "test"
        pick.append(dict(file=r["path"], text=r["sentence"].strip(), lang=lang, part="test", speaker=r["client_id"][:12], split=split,
                         accents=r.get("accents"), age=r.get("age"), gender=r.get("gender")))
    want = {p["file"] for p in pick}
    d = Path("mp3") / lang; d.mkdir(parents=True, exist_ok=True); got = 0
    try:
        with urllib.request.urlopen(f"{B}/audio/{lang}/test/{lang}_test_0.tar") as resp:
            with tarfile.open(fileobj=resp, mode="r|*") as tf:
                for m in tf:
                    n = Path(m.name).name
                    if n in want and m.isfile():
                        (d / n).write_bytes(tf.extractfile(m).read()); got += 1
                        if got == len(want): break
    except Exception as e:
        print(lang, "ERR", e, flush=True)
    kept = [p for p in pick if (d / p["file"]).exists()]
    Path(f"phrases_{lang}.jsonl").write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in kept))
    print(lang, "candidates", len(cand), "kept", len(kept), [p["text"] for p in kept[:4]], flush=True)
