"""sherpa-onnx ForcedAligner (MFA GMM models) over a manifest -> jsonl of phone and word intervals."""
import json, sys, time
import sherpa_onnx, soundfile as sf
man, model_dir, out = sys.argv[1:4]
cfg = sherpa_onnx.ForcedAlignerConfig(); cfg.model_dir = model_dir; cfg.lexicon = model_dir + "/lexicon.txt"
al = sherpa_onnx.ForcedAligner(cfg)
tot = aud = 0.0; n = fail = 0
with open(out, "w") as f:
    for line in open(man):
        r = json.loads(line)
        audio, sr = sf.read(r["wav"], dtype="float32", always_2d=True)
        s = al.create_stream(); s.accept_waveform(sr, audio[:, 0])
        t = time.perf_counter()
        try:
            res = al.compute(s, r.get("fa_text") or r["text"])
            row = {"id": r["id"], "phones": [(i.start, i.end, i.text) for i in res.tiers[0].intervals],
                   "words": [(i.start, i.end, i.text) for i in res.tiers[1].intervals]}
        except Exception as e:  # noqa
            row = {"id": r["id"], "error": str(e)[:200]}; fail += 1
        tot += time.perf_counter() - t; aud += len(audio) / sr; n += 1
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
print(f"{n} utts, {fail} failed, {aud:.0f} s audio in {tot:.1f} s ({aud / tot:.0f}x real time)")
