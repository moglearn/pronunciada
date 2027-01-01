"""Odd inputs through the whole scorer: every case must end in a finite result or a clear error.

    python -m bench.robustness.inputs            # English; prints one JSON line per case

Cases: audio types and shapes, sample rates, NaN / infinity, file formats as bytes, garbage and
truncated files, missing paths; prompt texts (empty, punctuation, emoji, numbers, wrong script,
invisible characters, markup, very long, non-text values); strictness values; language codes; four
threads on one Scorer. Writes ~/.cache/pronunciada/edge/en.json.
"""
import io
import json
import os
import traceback
import warnings

import numpy as np
import soundfile as sf

warnings.simplefilter("ignore")
import pronunciada
from bench.issue13.collect import load
from bench.pipeline.common import records
SR=16000
out=[]
def run(name, fn):
    try:
        r=fn()
        d={"case":name,"ok":True}
        if hasattr(r,"prob"):
            d.update(prob=round(float(r.prob),3) if r.prob is not None else None, n_words=len(r.words), warnings=r.warnings,
                     issues=(r.audio or {}).get("issues"), total=(r.scores or {}).get("total"),
                     finite=bool(np.all([np.isfinite(w.prob) for w in r.words]) and np.isfinite(r.prob)))
        else: d["value"]=str(r)[:120]
    except Exception as e:
        tb=traceback.extract_tb(e.__traceback__)[-1]
        d={"case":name,"ok":False,"exc":type(e).__name__,"msg":str(e)[:200],"where":f"{os.path.basename(tb.filename)}:{tb.lineno}"}
    out.append(d); print(json.dumps(d,ensure_ascii=False),flush=True)

rec=records("fleurs-validation",lang="en")[3]; wav=load(rec); text=rec["text"]
sc=pronunciada.Scorer("en",threads=2)
run("baseline", lambda: sc.score(wav,text))
# ---- audio shapes and types
run("int16 array", lambda: sc.score((wav*32767).astype(np.int16),text))
run("float64 array", lambda: sc.score(wav.astype(np.float64),text))
run("stereo (n,2)", lambda: sc.score(np.stack([wav,wav],1),text))
run("stereo (2,n)", lambda: sc.score(np.stack([wav,wav],0),text))
run("tuple 48k", lambda: sc.score((np.interp(np.arange(0,len(wav),1/3),np.arange(len(wav)),wav).astype(np.float32),48000),text))
run("tuple 8k", lambda: sc.score((wav[::2].copy(),8000),text))
run("tuple 44.1k int16", lambda: sc.score(((np.interp(np.arange(0,len(wav),16000/44100),np.arange(len(wav)),wav)*32767).astype(np.int16),44100),text))
run("python list", lambda: sc.score(wav.tolist(),text))
run("empty array", lambda: sc.score(np.zeros(0,np.float32),text))
run("1 sample", lambda: sc.score(np.zeros(1,np.float32),text))
run("50 ms", lambda: sc.score(wav[:800],text))
run("NaN samples", lambda: sc.score(np.where(np.arange(len(wav))%1000==0,np.nan,wav).astype(np.float32),text))
run("inf samples", lambda: sc.score(np.where(np.arange(len(wav))%1000==0,np.inf,wav).astype(np.float32),text))
run("out of range x100", lambda: sc.score(wav*100,text))
run("DC offset 0.5", lambda: sc.score(wav+0.5,text))
run("very quiet x0.001", lambda: sc.score(wav*0.001,text))
run("60 s audio", lambda: sc.score(np.tile(wav,int(60*SR/len(wav))+1)[:60*SR],text))
b=io.BytesIO(); sf.write(b,wav,SR,format="WAV"); wb=b.getvalue()
run("wav bytes", lambda: sc.score(wb,text))
b=io.BytesIO(); sf.write(b,wav,SR,format="FLAC"); run("flac bytes", lambda: sc.score(b.getvalue(),text))
b=io.BytesIO(); sf.write(b,wav,SR,format="OGG",subtype="VORBIS"); run("ogg bytes", lambda: sc.score(b.getvalue(),text))
try:
    b=io.BytesIO(); sf.write(b,wav,SR,format="MP3"); run("mp3 bytes", lambda: sc.score(b.getvalue(),text))
except Exception as e: print("mp3 write n/a",e)
run("garbage bytes", lambda: sc.score(b"not audio at all"*50,text))
run("truncated wav bytes", lambda: sc.score(wb[:len(wb)//3],text))
run("header-only wav", lambda: sc.score(wb[:44],text))
run("missing path", lambda: sc.score("/nonexistent/file.wav",text))
run("pathlib path dir", lambda: sc.score(os.path.expanduser("~"),text))
run("None audio", lambda: sc.score(None,text))
# ---- text
for name,t in [("empty",""),("spaces","   "),("punct only","?!..."),("emoji only","🙂🙂"),("digits","1234"),("number mix","I have 2 cats and 31 books."),
               ("year/price/time","In 1999 it cost $5.50 at 3:45 pm."),("ordinal/percent","The 3rd one is 50% off."),("email/url","Write to bob@example.com or see https://example.com/a?b=1"),
               ("emoji mix","Hello 🙂 world"),("curly quotes","It’s “fine” — really…"),("NFD accents","café résumé"),("hyphens/slashes","state-of-the-art and/or well-known"),
               ("all caps","HELLO WORLD"),("abbrev","Dr. Smith vs. Mr. Jones at NASA, U.S.A."),("newline/tabs","Hello\n\tworld\r\nagain"),("zero width","Hel​lo wor­ld"),
               ("wrong script zh","你好世界"),("wrong script ru","Привет мир"),("mixed script","I like 寿司 and кофе"),("single letter","a"),("single consonant","s"),("html","<b>Hello</b> world"),
               ("very long", " ".join(["hello world this is a long sentence"]*200)),("unknown word","Florpington zxqv brrrmph"),("apostrophes","rock 'n' roll, 'tis the y'all'd've"),
               ("non-str int",12345),("non-str None",None),("bytes",b"hello world"),("list",["hello","world"])]:
    run("text: "+name, lambda t=t: sc.score(wav,t))
run("strictness -1", lambda: sc.score(wav,text,strictness=-1))
run("strictness 2", lambda: sc.score(wav,text,strictness=2))
run("strictness nan", lambda: sc.score(wav,text,strictness=float("nan")))
run("strictness str", lambda: sc.score(wav,text,strictness="0.5"))
from pronunciada.findings import coaching as _coaching
from bench.sound_feedback.feedback import sound_feedback as _sound_feedback
r=sc.score(wav,text)
run("to_json roundtrip", lambda: len(json.loads(r.to_json())["words"]))
run("coaching", lambda: len(_coaching(r)))
run("sound_feedback", lambda: str(_sound_feedback(r))[:60])
run("rescore", lambda: sc.rescore(r,0.9))
run("bad lang", lambda: pronunciada.Scorer("xx"))
run("lang en-US", lambda: pronunciada.Scorer("en-US"))
run("lang EN", lambda: pronunciada.Scorer("EN"))
run("lang zh-CN", lambda: pronunciada.Scorer("zh-CN"))
run("score() fn", lambda: pronunciada.score(wav,text,"en"))
import threading
errs=[]
def worker():
    try:
        for _ in range(4):
            x=sc.score(wav,text)
            if abs(x.prob-r.prob)>1e-6: errs.append(("diff",x.prob,r.prob))
    except Exception as e: errs.append(repr(e)[:200])
ts=[threading.Thread(target=worker) for _ in range(4)]; [t.start() for t in ts]; [t.join() for t in ts]
print(json.dumps({"case":"4 threads same scorer","ok":not errs,"errs":errs[:3]}))
out.append({"case":"4 threads same scorer","ok":not errs,"errs":errs[:3]})
json.dump(out,open(os.path.expanduser("~/.cache/pronunciada/edge/en.json"),"w"),ensure_ascii=False,indent=1)
