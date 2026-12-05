"""Pick real single-word Common Voice 22.0 clips (CC0): <= CAP per word, <= 1 per speaker per word.
Speaker-hash split dev / test is fixed here, before any scoring. `part` train/dev/test are validated clips;
`other` clips have not been voted on."""
import collections, hashlib, json, random, sys, tarfile, urllib.request
from pathlib import Path
R = "https://huggingface.co/datasets/fsicoli/common_voice_22_0/resolve/ae911de250fe9375d08e2daa2105b671d659d446/audio"
CAP = 40
SKIP = ("nan", "firefox", "hey", "hei", "undefined", "comment", "kettle-drums")
for spec in sys.argv[1:]:
    lang, part, shard = spec.split(":"); shard = int(shard)
    rows = [r for r in json.load(open(f"{lang}_{part}.json")) if r["_i"] // 40000 == shard]
    random.Random(20261205).shuffle(rows)
    seen, per, pick = set(), collections.Counter(), []
    for r in rows:
        w = r["sentence"].strip(" .!?,。！？，¿¡")
        if w.lower() in SKIP or len(w) < 2 and lang not in ("ja",) or (r["client_id"], w) in seen or per[w] >= CAP: continue
        seen.add((r["client_id"], w)); per[w] += 1
        split = "dev" if int(hashlib.sha1(r["client_id"].encode()).hexdigest(), 16) % 2 == 0 else "test"
        pick.append(dict(file=r["path"], text=w, lang=lang, part=part, speaker=r["client_id"][:12], split=split,
                         accents=r.get("accents"), age=r.get("age"), gender=r.get("gender"), up=r.get("up_votes"), down=r.get("down_votes")))
    want = {p["file"]: p for p in pick}
    d = Path("mp3") / lang; d.mkdir(parents=True, exist_ok=True); got = 0
    try:
        with urllib.request.urlopen(f"{R}/{lang}/{part}/{lang}_{part}_{shard}.tar") as resp:
            with tarfile.open(fileobj=resp, mode="r|*") as tf:
                for m in tf:
                    n = Path(m.name).name
                    if n in want and m.isfile():
                        (d / n).write_bytes(tf.extractfile(m).read()); got += 1
                        if got == len(want): break
    except Exception as e:
        print(spec, "ERR", e, flush=True)
    kept = [p for p in pick if (d / p["file"]).exists()]
    with open(f"manifest_{lang}.jsonl", "a") as f:
        f.write("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in kept))
    print(spec, "picked", len(pick), "got", got, "words", len({p['text'] for p in kept}), flush=True)
