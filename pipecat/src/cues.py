"""All pictures and sounds use the same captured Pipecat events."""
from pathlib import Path
import json
import numpy as np
import soundfile as sf

BEAT=60/112
FPS=60
LENGTH=42
take=json.loads(Path('capture/run.json').read_text())
def event(name):
    return next(e['t'] for e in take['events'] if e['event']==name)

start=20.22*BEAT
speech=event('input')
cut=event('InterruptionFrame')
end=event('VADUserStoppedSpeakingFrame')
result=event('PronunciationResultFrame')
respond=event('reply')
assert cut<end<result<=respond
assert take['results']==1 and take['input_sha256']==take['forwarded_sha256']
words=take['result']['words']
last=words[-1]
sounds=last['phones']
assert min(words,key=lambda x:x['prob']) is last and min(sounds,key=lambda x:x['prob'])['ipa']=='l'
values=[format(w['prob'],'.2f') for w in words]
probs=[format(p['prob'],'.2f') for p in sounds]
sentence=format(take['result']['prob'],'.2f')
clips={name:sf.read('capture/'+name+'.wav') for name in ('prompt-out','learner-in','reply-out')}
def portion(name,i=0,j=None):
    a,r=clips[name]
    return a[round(r*i):None if j is None else round(r*j)],r
word_spoken=('prompt-out',2.535,2.986)
word_attempt=('learner-in',last['start']-.022,last['end']+.121)
