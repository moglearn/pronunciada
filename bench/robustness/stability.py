"""How far scores move when the same recording is made quieter, saved as 16-bit, offset or padded.

    python -m bench.robustness.stability en 30   # language, number of FLEURS validation recordings

Writes ~/.cache/pronunciada/edge/gain_<lang>.json. Results: results/robustness_2026-12.md.
"""
import sys,json,os,io,warnings; warnings.simplefilter("ignore")
import numpy as np, soundfile as sf, pronunciada
from bench.issue13.collect import load
from bench.pipeline.common import records
lang=sys.argv[1]; n=int(sys.argv[2])
recs=records("fleurs-validation",lang=lang); rng=np.random.default_rng(5)
recs=[recs[i] for i in sorted(rng.choice(len(recs),n,replace=False))]
sc=pronunciada.Scorer(lang,threads=3)
def pcm16(w):
    b=io.BytesIO(); sf.write(b,w,16000,format="WAV",subtype="PCM_16"); return b.getvalue()
conds={"gain 0.1 (-20 dB)":lambda w:w*0.1,"gain 0.3 (-10 dB)":lambda w:w*0.3,"gain to peak 0.99":lambda w:w/np.abs(w).max()*0.99,"16-bit WAV file":pcm16,
       "DC offset +0.05":lambda w:w+0.05,"0.5 s silence both ends":lambda w:np.concatenate([np.zeros(8000,np.float32),w,np.zeros(8000,np.float32)]),
       "0.5 s quiet noise both ends":lambda w:np.concatenate([(rng.standard_normal(8000)*1e-3).astype(np.float32),w,(rng.standard_normal(8000)*1e-3).astype(np.float32)])}
out={k:{"dsent":[],"dword":[],"flips":0,"words":0,"dtotal":[]} for k in conds}
for r in recs:
    w=load(r); b=sc.score(w,r["text"])
    for k,f in conds.items():
        x=sc.score(f(w),r["text"]); o=out[k]
        o["dsent"].append(x.prob-b.prob); o["dtotal"].append(x.scores["total"]-b.scores["total"])
        for a,c in zip(b.words,x.words):
            o["dword"].append(c.prob-a.prob); o["words"]+=1; o["flips"]+=(a.prob>=0.5)!=(c.prob>=0.5)
res={}
for k,o in out.items():
    res[k]={"clips":len(o["dsent"]),"sentence_prob_mean_abs_change":round(float(np.mean(np.abs(o["dsent"]))),4),"sentence_prob_max_abs_change":round(float(np.max(np.abs(o["dsent"]))),4),"sentence_prob_mean_change":round(float(np.mean(o["dsent"])),4),
            "total_score_mean_abs_change":round(float(np.mean(np.abs(o["dtotal"]))),4),"word_prob_mean_abs_change":round(float(np.mean(np.abs(o["dword"]))),4),"words":o["words"],"words_crossing_0.5":int(o["flips"])}
    print(lang,k,res[k],flush=True)
json.dump(res,open(os.path.expanduser(f"~/.cache/pronunciada/edge/gain_{lang}.json"),"w"),indent=1)
