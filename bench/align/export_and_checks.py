import json, sys, time, numpy as np, torch
import zalign, refine, feats
from refiner import *
from labels import *
from pronunciada.audio import load_audio
from pronunciada.acoustic import AcousticModel
# 1. ONNX export
for name in ("open", "hand"):
    m = refine.load(f"models/zipa_refiner_{name}.pt")
    x = torch.zeros(2, 65, 35); ids = torch.zeros(2, 3, dtype=torch.long)
    try:
        torch.onnx.export(m, (x, ids), f"models/zipa_refiner_{name}.onnx", input_names=["x", "ids"], output_names=["logits"],
                          dynamic_axes={"x": {0: "n"}, "ids": {0: "n"}, "logits": {0: "n"}}, opset_version=17, dynamo=False)
        import onnxruntime as ort, os
        s = ort.InferenceSession(f"models/zipa_refiner_{name}.onnx"); xr = np.random.randn(5, 65, 35).astype(np.float32); ir = np.random.randint(0, 127, (5, 3)); ir[:, 2] %= 2
        a = s.run(None, {"x": xr, "ids": ir.astype(np.int64)})[0]; b = m(torch.from_numpy(xr), torch.from_numpy(ir)).detach().numpy()
        print(name, "onnx", os.path.getsize(f"models/zipa_refiner_{name}.onnx"), "bytes; max diff", float(np.abs(a - b).max()), "params", sum(p.numel() for p in m.parameters()))
    except Exception as e: print("export failed", name, str(e)[:200])
# 2. speed on the English test half
rows = [json.loads(l) for l in open("timit.jsonl")]; rows = [r for r in rows if r["split"] == "test"]
am = AcousticModel(); wavs = [load_audio(r["wav"]) for r in rows]; am.posteriors(wavs[0])
t = time.perf_counter(); lps = [am.posteriors(w) for w in wavs]; tz = time.perf_counter() - t
t = time.perf_counter()
for r, w in zip(rows, wavs):
    z = dict(np.load(f"cache/timit_q4/{r['id']}.npz")); ph, _ = zalign.segment(z, json.loads(str(z["target"])), w, centre=0.035, shifts=(0,)); refine.refine("models/zipa_refiner_open.pt", z, ph, w, 1, (0,))
tr = time.perf_counter() - t; aud = sum(len(w) for w in wavs) / 16000
print(f"audio {aud:.0f} s; ZIPA pass {tz:.2f} s ({aud / tz:.0f}x real time); segmentation + refiner {tr:.2f} s; total {aud / (tz + tr):.0f}x real time")
# 3. hand-tuned vs open vs MFA on AISHELL-3 test speakers (no hand labels there: agreement with the MFA model only)
T = {json.loads(l)["id"]: json.loads(l) for l in open("out/aishell3_mfa.jsonl")}
rows = [json.loads(l) for l in open("aishell3.jsonl")]; rows = [r for r in rows if r["split"] == "test"]
for name in ("open", "hand"):
    d = []
    for r in rows:
        z = dict(np.load(f"cache/aishell3/{r['id']}.npz")); w = load_audio(r["wav"])
        ph, _ = zalign.segment(z, json.loads(str(z["target"])), w, centre=0.035, shifts=(0,)); ph = refine.refine(f"models/zipa_refiner_{name}.pt", z, ph, w, 1, (0,))
        tt = feats.teacher_times(ph, T[r["id"]]["phones"], coarse)
        for i, (a, e) in tt.items(): d += [ph[i][0] - a, ph[i][1] - e]
    d = np.abs(np.array(d)) * 1000; print(f"AISHELL-3 test speakers ({len(rows)} recordings), {name}: within 20 ms of the MFA model {np.mean(d <= 20) * 100:.1f} %, mean difference {d.mean():.1f} ms")
