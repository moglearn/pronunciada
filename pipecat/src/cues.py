"""All pictures and sounds use the same captured Pipecat events."""
from pathlib import Path
import json
import numpy as np
import soundfile as sf

BEAT=60/112
FPS=60
LENGTH=32
take=json.loads(Path('capture/run.json').read_text())
def event(name):
    return next(e['t'] for e in take['events'] if e['event']==name)

start=19*BEAT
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

# These are the events recorded by tutor.py in a pseudo-terminal.
transcript={e['key']:e for e in json.loads(Path('capture/terminal.json').read_text())}
def when(key):
    return start+transcript[key]['t']
def line_text(key):
    return transcript[key]['text']
def label(key):
    return transcript[key]['label']
assert abs(when('cut')-start-cut)<.005 and abs(when('feedback')-start-respond)<.005
assert line_text('reference')==take['reference']+'.'
assert line_text('Score').split()==probs
intro_end=6*BEAT
close=LENGTH-4.50
open_prompt=3.93
launch=5.76
ask=6.41
enter=9.73
review=when('focus')-1.16
accept=when('focus')-.24
command='python tutor.py'
question='Review “float”? [y/N] '
def keys_for(s,t,d):
    # The same keystrokes drive the cursor, keyboard sounds and input events.
    dts=np.array([1+.29*np.sin(2.36*j)+.15*np.cos(j*.76)+.59*(c==' ') for j,c in enumerate(s)])
    return t+np.r_[0,np.cumsum(dts[:-1])]*d/dts[:-1].sum()
typing=keys_for(command,4.28,1.2)
entry=keys_for(take['reference'],6.82,2.57)
