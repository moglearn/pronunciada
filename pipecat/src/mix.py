"""Short arrangement of the launch theme. Keep the recorded exchange in real time."""
from cues import *
from sounds import *
from scipy.signal import resample_poly

# The logo and the four pipeline positions.
for begin in [0.07,70.14]:
    for j,n in enumerate([74,81,88]):
        glass(begin+.136*j,n,-20-j*1.6,-.34+.34*j,.57)
        flick(begin+.136*j,-21-j*.85,-.19+.19*j,1+j*.2)
    whoosh(begin+.42,.51,-28)
    pluck(begin+1.02,38,1.4,-14)
    comp(begin+1.02,D,1.84,-26,.21)
for i in range(3,6):
    hit(i,42,-20,.21,1,.1,1100)
    if i%2==0:hit(i+.51,37,-22,-.21,.982,.157)
groove(6,3,-1)
drums(6,12,-5.6)
for j in range(4):bubble(6.41+.19*j,(293,440,587,659)[j],-24,-.45+.30*j)
for j in range(3):flick(8.82+.85*j,-22,-.4+.40*j,1.2-.16*j)
whoosh(12.04,.51,-25)
def write_line(b,d,n):
    for j in range(n):
        u=np.linspace(0,1,200)
        x=np.interp((j+.54)/n,u*u*(3-2*u),u)
        flick(b+d*x,-28+rr()*2,-.22+.44*x,.82+.23*rr())
for args in [(7.42,.87,12),(8.37,1.24,16),(13.12,.78,10),(14.08,1.87,20),(60.89,1.08,13)]:write_line(*args)
click(15.99,-6)
comp(18,[53,57,60,64],1.22,-22)
pluck(18,38,1.05,-16)
tape(19.22,.38,1430,-31,.15,True)
# Deliberate silence behind the speaker, learner and returned tutor prompt.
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
# Resume under the score, leave space for the two words.
for j,f in enumerate([62,69,76]):glass(40.02+.136*j,f,-21,-.3+j*.3)
groove(40,2,-1.7)
drums(40,8,-5.9)
for i in range(8):
    flick(41.37+.27*i,-23.7,-.47+.135*i,1-.025*i)
bubble(45.06,470,-22,.22)
comp(48.04,G,1.35,-23)
plink=48.79
whoosh(plink,.54,-25,True)
lay_voice(word_spoken,51.14*BEAT,-16.8,-.10)
lay_voice(word_attempt,53.16*BEAT,-16.4,.1)
for j,n in enumerate([62,65,69,76]):
    glass(54.25+.165*j,n,-22-j*.9,-.30+.2*j)
flick(55.10,-20,.04,.71)
comp(55.14,Bb,1.72,-23)
pluck(55.14,34,1.45,-16)
comp(57.77,A,.97,-26)
pluck(57.77,33,1.12,-16)
tape(59,.53,2600,-29,.25,True)
groove(60,2,-1.8)
drums(60,8,-5.1)
for j in range(4):flick(62.07+.59*j,-23,-.2+j*.13,1.2-.1*j)
bubble(64.66,588,-25)
glass(66.02,76,-24,.15)
comp(68,Bb,1.18,-24)
pluck(68,34,1.04,-15.4)
pluck(69.24,33,.55,-16.1)
glass(72.36,81,-22,.20,.73)
comp(73.6,[53,60,64,67,74],2.87,-23)
pluck(73.6,38,2.65,-16)
music=keys+bed*.87+beat*.83+reverb(keys,.79)*.19
tm=clock(LENGTH)
muscle=np.interp(tm/BEAT,[0,18.6,20.,39.3,40.,49.55,50.65,54.16,54.30,75.7,78.1],[1,1,0,0,1,1,0,0,1,1,0])
back=(music+efx)*muscle[:,None]
out=hp((back+vo)*env(tm,.005,.42)[:,None],27)
meter=pyln.Meter(S)
for _ in range(3):
    out*=db(-15.5-meter.integrated_loudness(out))
    env1=maximum_filter1d(np.abs(out).max(axis=1),int(S*.022))
    env2=si.sosfiltfilt(si.butter(2,48,fs=S,output='sos'),env1)
    out=out/np.maximum(1.,env2/.78)[:,None]
print('LUFS',meter.integrated_loudness(out),'sample peak',abs(out).max())
assert len(out)==S*LENGTH
assert np.max(abs(back[round(start*S):round((start+10.14)*S)]))==0
sf.write('build/mix.wav',out,S,subtype='PCM_24')
