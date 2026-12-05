"""Time to score a recording of a given length (run under /usr/bin/time -l for peak memory).

    python -m bench.robustness.length 60
"""
import sys,time,warnings; warnings.simplefilter("ignore")
import numpy as np, pronunciada
from bench.issue13.collect import load
from bench.pipeline.common import records
rec=records("fleurs-validation",lang="en")[3]; wav=load(rec); secs=float(sys.argv[1])
x=np.tile(wav,int(secs*16000/len(wav))+1)[:int(secs*16000)]
text=" ".join([rec["text"]]*max(1,int(round(secs*16000/len(wav)))))[:9900]
sc=pronunciada.Scorer("en",threads=2); sc.score(wav,rec["text"])
t=time.time(); r=sc.score(x,text); print(secs,"s audio:", round(time.time()-t,1),"s to score, words",len(r.words),"prob",round(r.prob,3),r.audio["issues"],[w[:50] for w in r.warnings if not w.startswith("oov")])
