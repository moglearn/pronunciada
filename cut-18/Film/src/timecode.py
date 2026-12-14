"""Timeline in beats, with shared visual and musical events."""
from pathlib import Path
from random import Random
import json
BEAT=60/112
EN="It was a beautiful day for a float."

en_take=40.14
# The soundtrack and both picture layouts share the same editorial cues.
focus_letter=47.30
replay=48.06
replay_in,replay_out=2.071,2.611
answer=50.16
credit_beat=51.02
english=json.loads(Path("assets/en.json").read_text())['words']
# Centre the disappearance on the model's expected /l/ position.
expected_l=next(p for p in english[-1]['phones'] if p['ipa']=='l')
drop_letter=replay+((expected_l['start']+expected_l['end'])/2-replay_in)/BEAT
trials=json.loads(Path('assets/accuracy.json').read_text())
results=[c for contestant in trials for c in contestant['tests']]
rivals=[(g['name'],sum(r['p']<.05 and r['difference']>0 for r in g['tests']),sum(r['p']>=.05 for r in g['tests'])) for g in trials]
ahead=sum(t['difference']>0 for t in results)
losses=sum(t['p']<.05 and t['difference']<0 for t in results)
assert losses==0 and ahead==153 and len(results)==163
live=json.loads(Path('assets/live.json').read_text())
assert live['words']==[w['text'] for w in english]
daily=json.loads(Path('assets/downloads.json').read_text())
voices=[
    # onset in beats, source, first and last seconds, words, language
    (74.02,'es',.66,1.498,'Los luchadores','Spanish'),
    # Expose the two Japanese words to the scorer without altering the audio.
    (76.02,'ja',1.567,2.323,'その ため','Japanese'),
    (78.02,'ko',.589,1.461,'하지만 여전히','Korean'),
]
