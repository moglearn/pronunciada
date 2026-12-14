"""Type in time with the terminal. Leave the exchange and the replays dry."""
from cues import *
from sounds import *
from scipy.signal import resample_poly

def keystroke(t,weight=1.,pitch=1.,space=0):
    """A small tactile key, with a lower return for the space bar."""
    f=rr()
    q=clock(.078)
    x=lp(hp(noise(q),235),5500)*np.exp(-q*151)
    x+=.28*osc(q*1157*pitch)*np.exp(-q*128)+.46*osc(q*560*pitch)*np.exp(-q*93)
    x+=.37*osc(q*(258+f*16)*pitch)*np.exp(-q*102)
    put(efx,t,peak(x*env(q,.00029,.018)),-24+rr()*2+weight+space,-.2+.4*rr())
    flick((t+.044+.006*rr())/BEAT,-32+.35*weight,-.09*rr(),pitch*.71)
def keyline(times,phrase):
    for t,ch in zip(times,phrase):
        keystroke(t,0,(.62 if ch==' ' else .94)+rr()*.16,1.3 if ch==' ' else 0)
def enter_key(t):
    keystroke(t,4.2,.53)
    flick((t+.049)/BEAT,-22,.06,.75)
    flick((t+.096)/BEAT,-27,.11,1.15)

groove(6,6,-2.7)
drums(6,23,-8.4)
whoosh(6.00,.36,-31)
click(select_at/BEAT,-5.5)
keyline(add_scorer,insert)
glass((add_scorer[-1]+.115)/BEAT,76,-26,-.06)
glass((add_scorer[-1]+.229)/BEAT,81,-30,.10)
click(terminal_click/BEAT,-4.95)
keyline(typing,command)
enter_key(launch)
keyline(entry,take['reference'])
enter_key(enter)
comp(28.91,[53,57,60,64],.70,-23)
pluck(28.95,38,.66,-17)
keystroke(accept,1.7,.96)
enter_key(when('focus')-.025)
# The first note comes after the last audible speech in the recorded exchange.
bubble((review+.051)/BEAT,659,-25)
for j,f in enumerate([62,69,76]):
    glass(when('Score')/BEAT+.040+.143*j,f,-23,-.35+.35*j)
b=when('Score')/BEAT
comp(b+.04,Bb,2.2,-22)
pluck(b+.02,34,1.67,-17)
comp(b+2.67,A,1.4,-23)
pluck(b+2.73,33,1.12,-17)
hit(b+3.43,42,-23,.24,1,.14,1000)
flick(b+4.14,-25,.15,.83)
comp(b+5,[53,57,60,64],1.75,-29,.14)
pluck(b+5,38,1.55,-21)
tape(close/BEAT-1,.48,2300,-29,.25,True)

def lay_voice(clip,t,dbfs,pan=0):
    x,r=portion(*clip)
    x=resample_poly(x,S,r)
    x=hp(x,72.)
    x=x*env(clock(len(x)/S),.001,.006)
    voiced=x[abs(x)>.006]
    x=x*db(dbfs)/rms(voiced)
    put(vo,t,x,0,pan)
for name,t,lev,pan in [('prompt-out',0,-17.0,-.06),('learner-in',speech,-15.85,.06),('reply-out',respond,-17.,-.06)]:
    lay_voice((name,),start+t,lev,pan)
lay_voice(word_spoken,when('compareTutor'),-16.8,-.10)
lay_voice(word_attempt,when('compareLearner'),-16.4,.1)
music=keys+bed*.87+beat*.83+reverb(keys,.79)*.19
tm=clock(LENGTH)
faders=np.interp(tm,[intro_end,intro_end+.025,start-.21,start-.05,review+.005,review+.042,when('focus')+.42,
                    when('compareTutor')-.045,when('Score'),when('Score')+.02,close-.15,close],
                    [0,1,1,0,0,1,1,0,0,1,1,0])
back=(music+efx)*faders[:,None]
# One quiet felt tap on the result, in the silence between the two voices.
result_tap=track()
t=clock(.25)
tone=osc(t*587.33)*np.exp(-18*t)+.42*osc(t*881)*np.exp(-14*t)
put(result_tap,when('finding'),tone*env(t,.005,.035),-27)
out=hp(back+result_tap+vo,27)
meter=pyln.Meter(S)
begin=round(intro_end*S)
finish=round(close*S)
mid=out[begin:finish]
for _ in range(3):
    mid*=db(-15.9-meter.integrated_loudness(mid))
    env1=maximum_filter1d(np.abs(mid).max(axis=1),int(S*.022))
    env2=si.sosfiltfilt(si.butter(2,48,fs=S,output='sos'),env1)
    mid/=np.maximum(1.,env2/.78)[:,None]
# Original mixed title cues, with a 9 ms de-click at each join.
out[:begin]=sf.read('assets/intro.flac')[0][:begin]
out[finish:]=sf.read('assets/outro.flac')[0]
out[begin-432:begin]*=np.linspace(1,0,432)[:,None]
out[finish:finish+432]*=np.linspace(0,1,432)[:,None]
print('LUFS',meter.integrated_loudness(out),'peak',abs(out).max())
assert len(out)==S*LENGTH
assert np.max(abs(back[round(start*S):round((start+respond+2.67)*S)]))==0
sf.write('build/mix.wav',out,S,subtype='PCM_24')
