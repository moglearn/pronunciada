"""Stream Common Voice 22.0 transcript tables and keep the rows whose sentence is one word."""
import csv, io, json, sys, urllib.request, collections
csv.field_size_limit(10**9)
H = "https://huggingface.co/datasets/fsicoli/common_voice_22_0/resolve/ae911de250fe9375d08e2daa2105b671d659d446/transcript"
for lang in sys.argv[1].split(","):
    for part in ("train", "dev", "test"):
        out, cnt, n = [], collections.Counter(), 0
        try:
            with urllib.request.urlopen(f"{H}/{lang}/{part}.tsv") as resp:
                rd = csv.DictReader(io.TextIOWrapper(resp, encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)
                for i, r in enumerate(rd):
                    n += 1
                    s = (r.get("sentence") or "").strip(" .!?,。！？，¿¡")
                    if s and " " not in s and len(s) <= 14 and (lang not in ("ja", "zh-CN", "ko") or len(s) <= 3):
                        r["_i"] = i; out.append(r); cnt[s.lower()] += 1
        except Exception as e:
            print(lang, part, "ERR", e, flush=True); continue
        json.dump(out, open(f"{lang}_{part}.json", "w"), ensure_ascii=False)
        print(lang, part, "rows", n, "single", len(out), "speakers", len({r["client_id"] for r in out}), cnt.most_common(18), flush=True)
