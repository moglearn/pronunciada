"""All pictures and sounds use the same captured Pipecat events."""
from pathlib import Path
import json
import numpy as np
import soundfile as sf

BEAT=60/112
FPS=60
LENGTH=40
take=json.loads(Path('capture/run.json').read_text())
def event(name):
    return next(e['t'] for e in take['events'] if e['event']==name)

start=30*BEAT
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
# Keep the original pipeline capture intact. Use the tutor's corrected
# pronunciation of "beautiful" from the runnable demo for the film.
def tutor_pickup():
    prompt, rate = clips['prompt-out']
    tutor, sr = sf.read('assets/tutor.wav')
    assert rate == sr == 24000
    interval = slice(round(1.540 * rate), round(2.050 * rate))
    prompt[interval] = tutor[interval]

tutor_pickup()

def portion(name,i=0,j=None):
    a,r=clips[name]
    return a[round(r*i):None if j is None else round(r*j)],r
# These are the events recorded by tutor.py in a pseudo-terminal.
transcript={e['key']:e for e in json.loads(Path('capture/terminal.json').read_text())}
def replay(key):
    e=transcript[key]
    a,r=clips[e['track']]
    assert 0 < e['start'] < e['end'] <= len(a)/r
    return e['track'],e['start'],e['end']
word_spoken=replay('compareTutor')
word_attempt=replay('compareLearner')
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
assert abs(when('finding') - start - result) < .01
assert min(sounds,key=lambda ph:ph['prob'])['ipa']=='l'
assert when('feedback')-when('finding')>1.5
assert line_text('focus').startswith(values[-1]+' / 1.00')
assert line_text('minimum').strip()=='lowest'

# Film the exact source that drives the real pipeline, including the comment lines.
from textwrap import dedent
source = Path('tutor.py').read_text().splitlines()
first_line = next(i+1 for i,s in enumerate(source) if s.startswith('def build_pipeline('))
last_line = source.index('    pipeline = Pipeline([vad, scorer, tutor, speaker])')
code = dedent('\n'.join(source[first_line:last_line+1])).splitlines()
prefix, insert, suffix = code[-1].partition('scorer, ')
assert prefix.endswith('vad, ') and suffix.startswith('tutor, ')
select_at=5.87
terminal_click=18.85*BEAT
open_prompt=19*BEAT
launch=22.23*BEAT
ask=launch+.46
enter=start-.58
review=when('focus')-1.58
accept=when('focus')-.29
command='python tutor.py'
question='Review “float”? [y/N] '
def keys_for(s,t,d):
    # The same keystrokes drive the cursor, keyboard sounds and input events.
    dts=np.array([1+.29*np.sin(2.36*j)+.15*np.cos(j*.76)+.59*(c==' ') for j,c in enumerate(s)])
    return t+np.r_[0,np.cumsum(dts[:-1])]*d/dts[:-1].sum()
add_scorer=keys_for(insert,6.20,.84)
typing=keys_for(command,open_prompt+.32,1.20)
entry=keys_for(take['reference'],ask+.31,2.55)
assert launch>typing[-1]+.15 and enter>entry[-1]+.14 and when('Score')+3.5 < close
