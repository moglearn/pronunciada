"""Write the model saved by head2.py (test --win ext --level 1 --iters 400 --leaves 31 --save 1) to
pronunciada/data/prosody/tone_zh_isolated.{npz,json} for pronunciada.prosody.isolated (numpy only).

    python -m bench.prosody.issue16.export_head2"""
import json
import os
import pickle

import numpy as np

from bench.prosody.issue16.head2 import CACHE
from pronunciada import prosody as PR


def main():
    h = pickle.load(open(os.path.join(CACHE, "head_ext_1.pkl"), "rb"))
    m = h["model"]
    feat, thr, left, right, leaf, val, roots, cls = [], [], [], [], [], [], [], []
    off = 0
    for it in m._predictors:
        for k, t in enumerate(it):
            nd = t.nodes
            roots.append(off)
            cls.append(k)
            feat.append(nd["feature_idx"].astype(np.int16))
            thr.append(nd["num_threshold"].astype(np.float64))
            left.append((nd["left"] + off).astype(np.int32))
            right.append((nd["right"] + off).astype(np.int32))
            leaf.append(nd["is_leaf"].astype(bool))
            val.append(nd["value"].astype(np.float64))
            off += len(nd)
    np.savez_compressed(PR.DATA / "tone_zh_isolated.npz", feature=np.concatenate(feat),
                        threshold=np.concatenate(thr), left=np.concatenate(left), right=np.concatenate(right),
                        leaf=np.concatenate(leaf), value=np.concatenate(val).astype(np.float32),
                        roots=np.array(roots, np.int32), cls=np.array(cls, np.int8),
                        baseline=m._baseline_prediction.reshape(-1).astype(np.float64))
    meta = {"kind": "isolated-syllable tone head (issues 12 and 16)", "version": 2, "tones": [1, 2, 3, 4],
            "logit_shift": round(float(h["shift"]), 3), "n_features": int(m.n_features_in_),
            "window": "voiced_end", "level": True,
            "trained_on": "AISHELL-3 train speakers, last syllable cut out (Apache-2.0); Common Voice 22.0 zh-CN "
                          "one-character clips, dev-half speakers (CC0)",
            "model": f"sklearn HistGradientBoostingClassifier, {h['iters']} iterations, {h['leaves']} leaves, "
                     "learning rate 0.05, l2 1.0, tones balanced",
            "notes": "results/issue12_single_syllable_tone.md, results/issue16_tone2_window.md"}
    json.dump(meta, open(PR.DATA / "tone_zh_isolated.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(meta)


if __name__ == "__main__":
    main()
