"""Capture for one-syllable Mandarin clips (issue 16): the shipped result, the sequence tone model's
probabilities at each register offset for several syllable windows (as aligned; end moved to the end
of the voiced stretch; end and nucleus end moved), and the whole pitch track.

    python -m bench.prosody.issue16.capture3 manifest.jsonl out.pkl [n_shards shard]

A manifest record has "path" and either "text" (characters) or "pinyin" (scored through
pronunciada.reading.zh.reference_from_pinyin, sandhi off)."""
import dataclasses
import json
import pickle
import sys

import numpy as np

import pronunciada
from pronunciada import prosody as PR
from pronunciada.prosody import features as F
from pronunciada.prosody import isolated as ISO


def voiced_end(tr, ws, we):
    v = np.asarray(tr.voiced, bool) & (np.asarray(tr.f0) > 0)
    rs = [r for r in ISO._runs(v) if r[1] > ws - 5 and r[0] < we + 5]
    return (rs[0][0], rs[-1][1]) if rs else None


def main():
    man, outp = sys.argv[1:3]
    recs = [json.loads(x) for x in open(man, encoding="utf-8") if x.strip()]
    if len(sys.argv) > 4:
        n, k = int(sys.argv[3]), int(sys.argv[4])
        recs = recs[k::n]
    cap = {}
    orig = PR.ProsodyScorer.score

    def spy(self, wav, ref, evidence, track=None, embeddings=None):
        cap["x"] = (wav, ref, evidence, track, embeddings)
        return orig(self, wav, ref, evidence, track=track, embeddings=embeddings)

    PR.ProsodyScorer.score = spy
    sc = pronunciada.Scorer("zh")
    ps = sc.prosody
    out = []
    for i, r in enumerate(recs):
        cap.clear()
        try:
            if "pinyin" in r:
                from pronunciada.reading.zh import reference_from_pinyin

                text = reference_from_pinyin(r["pinyin"], text=r["pinyin"], sandhi=False)
            else:
                text = r["text"]
            res = sc.score(r["path"], text)
        except Exception as e:  # noqa: BLE001
            out.append(dict(rec=r, err=str(e)))
            continue
        syl = [s for w in res.words for s in w.syllables]
        d = dict(rec=r, n_syl=len(syl), sounds=[w.sounds_prob for w in res.words], prob=res.prob,
                 warnings=list(res.warnings or []), audio=dict(res.audio or {}),
                 shipped=[dict(exp=s.tone_expected, heard=s.tone_heard, tp=s.tone_prob, prob=s.prob) for s in syl])
        x = cap.get("x")
        if x is not None and len(syl) == 1 and x[1].syllables[0].tone is not None:
            wav, ref, ev, tr, emb = x
            if tr is None:
                tr = PR._track(np.asarray(wav, dtype=np.float32))
            spans = PR._phone_spans(ev)
            base = F.frame_features(tr)
            w0 = F.syllable_windows(ref, spans, len(base))[0]
            ve = voiced_end(tr, w0.start, w0.end)
            variants = {"def": w0}
            if ve is not None:
                b = int(min(len(base), max(w0.end, ve[1])))
                variants["ext"] = dataclasses.replace(w0, end=b)
                variants["extn"] = dataclasses.replace(w0, end=b, nuc_end=b)
            P = {}
            for name, w in variants.items():
                zf = ps.zemb_frames(ref, spans, [w], emb, len(base)) if ps.inputs.get("zemb") else None
                Ps = []
                for f in PR.isolated_variants(base):
                    ff = ps.extend_features(f, wav) if ps.inputs else f
                    if zf is not None:
                        ff = np.concatenate([ff, zf], 1)
                    Ps.append(ps._tone_probs(ff, [w], ref, [0])[0])
                P[name] = np.array(Ps, np.float32)
            d.update(P=P, win={k: (w.start, w.end, w.nuc_start, w.nuc_end) for k, w in variants.items()},
                     f0=np.asarray(tr.f0, np.float32), voiced=np.asarray(tr.voiced, bool),
                     voicing=np.asarray(tr.voicing, np.float32), energy=np.asarray(tr.energy_db, np.float32),
                     exp=ref.syllables[0].tone, alts=list(ref.syllables[0].tone_alts))
        out.append(d)
        if (i + 1) % 500 == 0:
            print(i + 1, flush=True)
    pickle.dump(out, open(outp, "wb"))
    print("done", len(out), flush=True)


if __name__ == "__main__":
    main()
