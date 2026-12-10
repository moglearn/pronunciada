"""Manifest of one split of FLEURS (CC BY 4.0) for one language: lower-cased transcription as the aligner's text."""
import json, os, sys
src, lang, split, out = sys.argv[1:5]                    # folder with manifest.jsonl and audio/
k = 0
with open(out, "w") as f:
    for l in open(os.path.join(src, "manifest.jsonl")):
        r = json.loads(l)
        if r["lang"] != lang or r["split"] != split: continue
        wav = os.path.join(src, "audio", r["audio"].split("/audio/", 1)[1])
        if not os.path.exists(wav): continue
        f.write(json.dumps({"id": r["id"], "wav": wav, "lang": lang, "split": split, "text": r["text"],
                            "fa_text": r["labels"]["transcription"].lower()}, ensure_ascii=False) + "\n"); k += 1
print(lang, split, k)
