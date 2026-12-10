"""One recording and its text -> a Praat TextGrid with a phones tier and a words tier (ZIPA + the refiner).
usage: align_textgrid.py <wav> <text> <lang> <out.TextGrid> [refiner.pt]"""
import sys, numpy as np
import zalign, refine
from pronunciada.acoustic import AcousticModel
from pronunciada.audio import load_audio
from pronunciada.core import phones_for
wav_path, text, lang, out = sys.argv[1:5]; model = sys.argv[5] if len(sys.argv) > 5 else "models/zipa_refiner_multi.pt"
wav = load_audio(wav_path); dur = len(wav) / 16000; tgt = phones_for(text, lang)
z = {"lp0": AcousticModel(precision="q4").posteriors(wav).astype(np.float32)}
ph, words = zalign.segment(z, tgt, wav, centre=0.035, shifts=(0,)); ph = refine.refine(model, z, ph, wav, 1, (0,))
def tier(name, items):
    rows = []; t = 0.0
    for a, b, s in items:
        a = max(a, t); b = min(max(b, a), dur)
        if a > t + 1e-4: rows.append((t, a, ""))
        rows.append((a, b, s)); t = b
    if t < dur - 1e-4: rows.append((t, dur, ""))
    s = f'    item [{{}}]:\n        class = "IntervalTier"\n        name = "{name}"\n        xmin = 0\n        xmax = {dur:.4f}\n        intervals: size = {len(rows)}\n'
    for i, (a, b, x) in enumerate(rows, 1):
        s += f'        intervals [{i}]:\n            xmin = {a:.4f}\n            xmax = {b:.4f}\n            text = "{x}"\n'
    return s, len([r for r in rows if r[2]])
p, n_p = tier("phones", [(x[0], x[1], x[2]) for x in ph if x]); w, n_w = tier("words", [x for x in zalign.words_of(ph, words) if x])
with open(out, "w", encoding="utf-8") as f:
    f.write(f'File type = "ooTextFile"\nObject class = "TextGrid"\n\nxmin = 0\nxmax = {dur:.4f}\ntiers? <exists>\nsize = 2\nitem []:\n' + p.replace("{}", "1") + w.replace("{}", "2"))
print(out, f"{dur:.2f} s, phones: {n_p}, words: {n_w}")
