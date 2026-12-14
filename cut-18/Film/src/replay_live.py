"""Check live confirmations with a checkout containing pronunciada.live."""
import json
from pathlib import Path
import soundfile as sf
import sys

def generate():
    from pronunciada import Scorer
    from pronunciada.live import LiveScorer
    model=Scorer("en")
    x,sr=sf.read("assets/learner.wav",dtype='float32')
    s,e=.56,2.696
    x=x[round(s*sr):round(e*sr)]
    sentence="It was a beautiful day for a float"
    session=LiveScorer(model,sentence,sample_rate=sr,interval=.06,budget=0)
    times=[None for _ in sentence.split()]
    frames=int(sr*.02)
    for i in range(0,len(x),frames):
        f=x[i:i+frames]
        state=session.feed(f)
        for j,w in enumerate(state.words):
            if w.correct and times[j] is None:times[j]=round(s+(len(f)+i)/sr,4)
    result=session.finish()
    return dict(words=sentence.split(),confirmed=times,final=[round(w.prob,4) for w in result.words],start=s,end=e,interval=.06)

if __name__=='__main__':
    cues=generate()
    print(json.dumps(cues))
    file=Path('assets/live.json')
    if '--write' in sys.argv:
        file.write_text(json.dumps(cues,indent=2)+'\n')
    else:assert json.loads(file.read_text())==cues
