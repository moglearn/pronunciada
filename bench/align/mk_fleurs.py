"""Manifest of FLEURS recordings (CC BY 4.0) of one language for the teacher aligner: lower-cased transcription as the text."""
import json, os, sys
src, lang, n, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]      # folder with manifest.jsonl and audio/
k = 0
with open(out, "w") as f:
    for l in open(os.path.join(src, "manifest.jsonl")):
        r = json.loads(l)
        if r["lang"] != lang or r["split"] != "train": continue
        wav = os.path.join(src, "audio", r["audio"].split("/audio/", 1)[1])
        if not os.path.exists(wav): continue
        f.write(json.dumps({"id": r["id"], "wav": wav, "lang": lang, "text": r["text"], "fa_text": r["labels"]["transcription"].lower()}, ensure_ascii=False) + "\n"); k += 1
        if k >= n: break
print(lang, k)
