"""Score, effects, narration, subtitles. All events use final cut time in seconds."""
import numpy as np, soundfile as sf, scipy.signal as si
from scipy.ndimage import maximum_filter1d
import pyloudnorm as pyln
from pathlib import Path
S=48000
def clock(t):return np.arange(round(t*S),dtype=np.float64)/S
def hz(n):return 440*2**((n-69)/12)
pi=np.pi
def db(d):return 10**(d/20)
def hp(a,f,order=2):return si.sosfilt(si.butter(order,f,'highpass',fs=S,output='sos'),a,axis=0)
def lp(a,f,order=2):return si.sosfilt(si.butter(order,f,fs=S,output='sos'),a,axis=0)
def rms(x):return np.sqrt((x**2).mean())
def norm(x,v):return x*db(v)/rms(x)
def ramp(n):return np.clip(n,0.,1.)
def env(t,attack,fall):return ramp(t/attack)*ramp((t[-1]-t)/fall)
def osc(a):return np.sin(2*pi*a)
def noise(t):return rng.standard_normal(len(t))
def track():return np.zeros((S*60,2),np.float32)
def put(dst,at,x,level=0,pan=0):
    i=round(at*S);j=max(0,-i);i=max(i,0);dest=dst[i:i+len(x)-j]
    z=x[j:j+len(dest)]*db(level)
    if z.ndim==1:z=z[:,None]
    dest+=z*np.sqrt([1-pan,1+pan])
def reverb(x,decay=.9,predelay=.016,bass=270,treble=7000):
    t=clock(decay);out=track()
    for i in [0,1]:
        ir=lp(hp(noise(t),bass),treble)*np.exp(-5*t/decay)*ramp((t-predelay)/.025)
        ir=ir/np.sqrt(np.sum(ir**2))
        out[:,i]=si.oaconvolve(x[:,i],ir)[:len(x)]
    return out
rng=np.random.default_rng(101)
vo,efx,bed,beat,keys,room=map(lambda _:track(),range(6))
from timecode import *
from functools import lru_cache
import fluidsynth as fs
def peak(x,d=-1):return x/max(.000001,abs(x).max())*db(d)
def rr():return rng.uniform(-1,1)
def resample(x,f):return np.interp(np.arange(0,len(x)-1,f),np.arange(len(x)),x)
def at(dst,b,x,d=0,p=0):put(dst,b*BEAT,x,d,p)
def transient(x):return np.tanh(x*1.2)
def rev(x):return x[::-1]
# Load a dry kit. Resample individual hits, layer with synthesized drum bodies.
sf2=fs.Synth(gain=.91,samplerate=48000.)
sf2.set_reverb_level(0.);sf2.set_chorus_level(0.)
soundfont=sf2.sfload('/usr/share/sounds/sf2/TimGM6mb.sf2')
sf2.program_select(9,soundfont,128,0)
@lru_cache(64)
def sample(note):
    sf2.noteon(9,note,105)
    x=sf2.get_samples(S).astype('float32').reshape(-1,2).mean(axis=1)/32768
    sf2.noteoff(9,note)
    sf2.get_samples(S)
    begin=max(0,np.flatnonzero(abs(x)>np.max(abs(x))*.014)[0]-22)
    x=x[begin:]
    return peak(x*env(np.arange(len(x))/S,.00018,.06))
# Compact jazz drums with a round kick. The hat moves a little behind the beat.
def hit(b,n,l=-14,pan=0,rate=1,dur=.22,hpf=55):
    x=resample(sample(n),rate*(1+.023*rr()))[:round(dur*S)]
    t=np.arange(len(x))/S
    x=hp(x,hpf)*env(t,.0001,min(dur*.42,.1))
    at(beat,b,peak(x,-.8),l+rr()*1,pan)
def kick(b,l=0):
    t=clock(.31)
    x=osc(51.9*t+2.73*(1-np.exp(-37*t))+.21*(1-np.exp(-260*t)))*np.exp(-12.6*t)
    x=x*env(t,.00075,.03)
    x+=hp(sample(36)[:len(t)],112)*.65
    at(beat,b,peak(transient(x)),-7.6+l)
def snare(b,l=0):
    hit(b+.008,38,-10.1+l,-.13,.94,.248,125)
    hit(b+.003,37,-13.9+l,.105,.92,.113,500)
    t=clock(.19);u=lp(hp(noise(t),1040),6600)
    x=(.51*u*np.exp(-23*t)+.75*osc(184*t+.6*(1-np.exp(-82*t)))*np.exp(-32*t))*env(t,.00042,.02)
    at(beat,b+.0025,peak(x),-11.8+l)
def shaker(b,l,pan=.4):
    t=clock(.093)
    texture=lp(hp(noise(t),6300),13700)
    x=texture*np.exp(-42*t)*ramp(t/(.008+rr()*.002))*env(t,.001,.019)
    at(beat,b,peak(x),l,pan)
def drums(st,num,intensity):
    for i in range(num):
        b=st+i;d=intensity
        if i%4 in (0,2):kick(b,d-1.2*(i%4==2))
        if i%8 in (1,6):kick(b+.527,d-2.4)
        if i%8==3:kick(b+.759,d-5)
        if i%2==1:snare(b,d)
        if i%4 in (0,2):
            hit(b+.782,38,d-23,.12,.86,.085,200)
        if i%8 in (3,5):
            hit(b+.278,37,d-21,-.26,1.1,.12,400)
        if i%4==3:hit(b+.54,46,d-20,.24,.87,.24,850)
        else:hit(b+.528,42,d-19,.2,1.04,.12,1400)
        hit(b-.002,42,d-16.5,.27,1.02,.11,1200)
        if d>-4:
            for j in range(4):
                shaker(b+.25*j+[.0,.022,.019,.017][j]+.006*rr(),d+[-26,-30,-22,-27][j]+1.2*rr(),-.41)
        if i%4==2:hit(b+.28,63,d-21,-.48,.98,.146,200)
        if i%4==3:hit(b+.53,64,d-18,-.3,1.02,.23,145)
def filltom(b,count=4,level=-14):
    for i in range(count):
        n=[50,48,45,43,41][min(4,i*5//count)]
        hit(b+i*.25+.006*rr(),n,level+(2 if i%2==0 else -1),-.49+.92*i/count,.985,.41)
def pluck(b,n,d=.6,l=-12):
    t=clock(d*BEAT+.057)
    f=hz(n)
    ph=t*f+.053*(1-np.exp(-89*t))+.00093*np.sin(t*29)
    x=osc(ph)
    x+=.38*osc(ph*2+.008)*np.exp(-5.7*t)+.21*osc(ph*3+.058)*np.exp(-5*t)
    x+=.12*osc(ph*4+.11)*np.exp(-17*t)+.051*osc(ph*5)*np.exp(-9*t)
    x+=.061*lp(noise(t),1690)*np.exp(-53*t)
    attack=.0033 if n<=40 else .0018
    x=np.tanh(x*1.3)*np.exp(-t*3.1)*env(t,attack,min(.12,d*BEAT/2))
    at(bed,b,peak(lp(x,740))*.96,l+rr()*.58,-.017)
def comp(b,notes,d=1,l=-24,tone=.4,spread=.32):
    for i,n in enumerate(notes):
        t=clock(d*BEAT+.1);f=hz(n)*(1+rr()*.00045)
        ph=t*f
        z=tone*(.8+.45*rr())*np.exp(-7*t)
        x=osc(ph+z*.22*osc(2*ph+.057))+.115*osc(2*ph+.07)*np.exp(-4*t)
        x+=.108*osc(ph*1.001-.13)
        x=x*env(t,.004,min(.26,d*.18))*np.exp(-1.96*t)
        at(keys,b+i*.010,peak(x),l+rr()*.34,(2*(i/max(len(notes)-1,1))-1)*spread)
def glass(b,n,l=-18,pan=0,d=.39):
    t=clock(d)
    f=hz(n);x=osc(f*t)*np.exp(-6.8*t)+.25*osc(f*2.004*t)*np.exp(-13*t)+.12*osc(f*4.135*t)*np.exp(-37*t)
    x+=.18*lp(noise(t),4120)*np.exp(-105*t)
    at(keys,b,peak(x*env(t,.0011,.06)),l,pan)
# D dorian, a minor ninth figure and a turnaround in A.
D=[53,60,64,69];G=[53,59,64,69];Bb=[53,57,60,62];A=[55,58,61,64]
def groove(st,nbar,l=0):
    bass=[
        [(0,38,.71),(.77,45,.28),(1.54,48,.38),(2.01,50,.745),(3.29,41,.24),(3.54,42,.46)],
        [(0,43,.57),(.77,38,.24),(1.52,35,.775),(2.77,43,.31),(3.52,45,.39)],
        [(0,34,1.21),(1.53,41,.42),(2.02,46,.58),(2.82,41,.3),(3.55,40,.33)],
        [(0,33,.84),(1.04,40,.3),(1.545,45,.48),(2.56,43,.53),(3.26,40,.21),(3.54,37,.36)]]
    for j in range(nbar):
        b=st+j*4
        for k,n,d in bass[j%4]:
            pluck(b+k,n,d,-12.9+l-(1.32 if d<.4 else 0))
        ns=[D,G,Bb,A][j%4]
        comp(b+.53,ns,.47,-26.35+l,.23)
        comp(b+2.755,ns[1:]+[ns[0]+12],.44 if j%2==0 else .819,-27.6+l,.27)
def tape(b,d,freq,l=-27,p=.08,reverse=False):
    t=clock(d)
    x=lp(hp(noise(t),230),freq)
    x*=np.exp(-4*t/d)*env(t,.005,.09)
    if reverse:x=rev(x)
    at(efx,b,peak(x),l,p)
def flick(b,l=-23,p=0,rate=1):
    t=clock(.081)
    x=.46*osc(1235*t*rate)*np.exp(-182*t)+.38*osc(688*rate*t)*np.exp(-108*t)
    x+=.44*lp(hp(noise(t),1430),7400)*np.exp(-152*t)
    x+=.31*osc(334*t*rate)*np.exp(-111*t)
    at(efx,b,peak(x*env(t,.00026,.02)),l,p)
def click(b,l=0):
    flick(b-.018,-12+l,-.14,.61)
    flick(b+.035,-18+l,.04,1.48)
    flick(b+.091,-19+l,.17,.9)
def bubble(b,pitch,dbv,p=0):
    t=clock(.14);f=pitch
    x=osc(f*t+f*.007*(1-np.exp(-127*t)))*np.exp(-39*t)*env(t,.00063,.018)
    at(efx,b,peak(x),dbv,p)
def whoosh(b,d,l=-21,descending=False):
    t=clock(d);u=t/d;shape=np.exp(-7*abs(u-.57))
    src=noise(t)
    g=u if not descending else 1-u
    wave=(lp(hp(src,117),630)*.85+g**4*lp(hp(src,1775),5750)*.37+g*lp(hp(src,556),2180)*.29)
    x=wave*shape*env(t,.042,.071)
    at(efx,b,peak(x),l,-.34)
    at(efx,b+.024,peak(x),l-1,.43)
def tumble(b,dur,num):
    for i in range(num):
        u=(i+.41+rr()*.4)/num
        t=clock(.091)
        f=hz(49+(.6*u+.4*rng.random())*28)
        x=(osc(f*t)*.69+lp(noise(t),4100)*.45)*np.exp(-(71+rr()*21)*t)*env(t,.0007,.022)
        at(efx,b+dur*u,peak(x),-36+2*rr()+8.5*np.sin(pi*u)**.8,rr()*.75)

# 1. Opening signature and challenger
for st in (0.04,106.14):
    for j,n in enumerate([74,81,88]):
        glass(st+.136*j,n,-20-j*1.57,-.34+.34*j,.54)
        flick(st+.136*j,-21-j*.85,-.19+.19*j,1+j*.2)
    whoosh(st+.49,.53,-26)
    pluck(st+1.02,38,1.4,-14)
    comp(st+1.02,D,1.64,-26,.21)
for i in range(3,9):
    hit(i,42,-18,.21,1,.1,1100)
    if i%2==0:hit(i+.51,37,-20.1,-.21,.982,.157)
for i,b in enumerate([3,3.28,3.87,4.39,5.18,8.46,9.03,9.55,10.22,10.84,14.52,14.92,15.29]):
    flick(b,-22.4+rr(),.22*rr(),1+.3*rr())
for k in range(9,17):
    shaker(k+.02,-23,.35);shaker(k+.54,-25,.31)
    hit(k,42,-18,.27,.95,.12,1200)
    if k%2==0:hit(k+.02,37,-13,-.28,1.06,.1)
for b,n,d in [(5.12,50,.63),(6.54,48,.44),(7,45,.57),(8.48,38,.8),(10,45,.5),(10.82,34,1.52),(12.49,41,.433),(13.28,46,.27),(14.5,33,1.31),(16,37,.43)]:
    pluck(b,n,d,-13.7)
for b in (8.49,10.83,14.51):kick(b,-1.2)
comp(5.12,D,.91,-26);comp(10.84,Bb,1.79,-25);comp(14.51,A,1.09,-25)
filltom(16.51,4,-16)
tape(16.3,.68,5400,-23,-.22,True)
# 2. An accelerating count, followed by the significant results.
drums(17.5,8,-1.1);groove(17.5,2,-.47)
for i in range(5):
    z=20.14+.26*i+.038*i*i;flick(z,-21.2+i*.32,-.38+i*.13,.8+i*.075)
    bubble(z+.026,hz([62,65,69,72,76][i]),-23.5,-.32+i*.11)
tumble(20.05,1.81,33)
hit(17.5,49,-19,-.27,1,.81,670)
filltom(25.57,6,-14)
tumble(25.27,.88,18)
whoosh(26.48,.63,-22)
tape(26.62,.58,4900,-23,.21,True)
for i,n in enumerate([50,53,57,60,64,69]):glass(26.2+i*.247,n,-22.8+i*.33,.63*(2*(i/5)-1))
kick(27.99,.66);hit(28,49,-18.75,.36,.83,.68,690)
comp(28,[50,57,64,65,72],3.76,-20.9,.19,.59)
pluck(28,38,2.1,-11);snare(28.48,-1.37)
for i in range(4):
    hit(29+i,51,-24,-.19,.955,.39,1270)
    if i!=3:shaker(29.52+i,-22,.1)
for b,n,d in [(29.54,41,.47),(30.05,43,.34),(30.76,45,1.08),(32.27,40,.42)]:pluck(b,n,d,-13)
kick(30.76,-1.52);hit(31.5,37,-15,-.24,1.13)
state=rng.bit_generator.state
flick(17.11,-19,-.09,.87)
flick(17.31,-22,.03,.96)
flick(17.54,-22,.22,1.12)
flick(28.85,-23,-.1,1.1)
rng.bit_generator.state=state
# 3. Listening room
flick(33,-17,.18);flick(33.48,-19,-.1,.89);flick(34.1,-20,.19,1.26)
comp(33,[53,59,64,69],3.4,-24,.1,.74)
hit(35.52,44,-19,.32,1.1)
tape(36.06,.48,2800,-25,-.21,True)
comp(37,[52,57,60,67],2.63,-27,.1,.74);pluck(37,36,1.64,-15)
click(39);click(39.32,-2.6)
whoosh(39.56,.632,-17)
bubble(40.93,587,-22)
whoosh(45.37,.75,-22,True)
# One short wooden tick marks the highlighted letter. The replay is dry
# and its tail has just over half a second of air before the chord.
flick(focus_letter,-22.2,-.10,.88)
flick(focus_letter,-27,-.06,.56)
# 4. Discovery and offline
glass(answer,81,-17,-.25,.82);glass(answer+.22,88,-21,.31,.83)
comp(answer+.01,D,2.,-22,.35,.68);pluck(answer+.01,38,1.93,-13.4)
for i in range(4):
    hit(51+i,42,-17.51,.2,1.08,.09,1100)
    hit(51.52+i,44,-21,.35,1.04,.13,1100)
    if not i%2:hit(51.02+i,37,-19,-.29,1.03,.12,390)
filltom(54.31,3,-18)
groove(55,2,-.66);drums(55,8,-.7)
click(60.11,-1.3);click(62.67,1.2)
bubble(62.74,177,-13.5)
tape(62.46,.18,890,-18)
hit(64,37,-20,.18,1.08);flick(64.56,-22,.28,.85)
for i in range(19):
    u=i/18
    flick(65.22+1.72*(1-(1-u)**1.57),-28+9*u,-.39+.74*u,.51+.69*u)
tape(65.65,.715,3800,-19,.14,True)
# 5. Speed burst and international voices
drums(67,7,.5);groove(67,2,.15)
hit(67,49,-17,.13,.93,.912,740)
for i in range(65):
    u=1-(1-i/65)**(1/2.25)
    flick(67.24+2.6*u,-35+7*u,-.33+.66*u,.51+.56*u)
glass(69.8,81,-19,.34,.6)
whoosh(73.12,.46,-24)
for i in range(3):
    b=74+i*2
    pluck(b,[34,33,36][i],1.47,-16.5)
    hit(b,42,-24,.26,1,.13,1600)
    hit(b+1.68,37,-22,-.26,1.1,.09,500)
# 6. Final chorus
drums(80,16,.0);groove(80,4,-.52)
for b,n in [(80,69),(80.51,72),(81.54,76),(82.28,74),(84.5,69),(85,71),(86.31,76),(86.55,79),(88,74),(89.53,72),(90.34,69),(91,65),(91.82,69),(92,67),(93.28,64),(93.54,61),(94.52,64)]:
    glass(b,n,-23.12,.31*rr(),.276)
tumble(89.54,2.29,45)
tape(95.28,.39,6102,-26,-.12,True)
drums(96,6,-.86);groove(96,1,.04)
for j,b in enumerate([96.54,97.26,98.13]):
    bubble(b-.03,hz([62,69,76][j]),-19,-.45+.45*j)
    flick(b,-21,-.4+.4*j,.75+.3*j)
comp(100,G,.46,-23);pluck(100,43,.72,-13)
pluck(101.57,45,.47,-13)
filltom(102,4,-14)
click(103,-5.5)
comp(103.45,[55,58,61,64,69],1.43,-25)
hit(104.53,44,-17,-.4,1.07,.26,965)
comp(107.16,[50,57,64,69,78],3.93,-24,.23,.52)
glass(107.61,74,-19,-.13,1.13)
hit(107.19,51,-26,.3,1,1,700)

# From the small mark through Azure to the individual metrics.
whoosh(9.48,.62,-23,True)
tumble(10.15,1.06,50)
bubble(11,146.83,-14.9,.21)
whoosh(16.42,.76,-27)
glass(21.93,81,-21,.19,.35)
tape(19.215,.42,5200,-26,-.41,True)
# One note each for Pronunciada, runs, offline and the other four products.
for i,note in enumerate([58,62,65,69]):
    b=[12.80,13.07,13.33,13.61][i]
    flick(b,-23-i*.5,-.35+.24*i,.83+.16*i)
    glass(b+.01,note+12,-26.5,-.29+.2*i,.161)
# Give the score a single downbeat. Pull the room back before the zero lands.
t=clock(1.6)
thump=osc(49.1*t+.5*np.sin(2*np.pi*t*.73)+.991*(1-np.exp(-85*t)))
thump+=.37*osc(98*t+.363*(1-np.exp(-53*t)))
thump+=.154*lp(noise(t),3200)*np.exp(-42*t)
thump=np.tanh(1.33*thump)*np.exp(-4.12*t)*env(t,.009,.2)
at(efx,28.007,peak(thump),-14.6)
for j in range(4):
    bt=[25.38,25.59,25.87,26.29][j]
    flick(bt,-21.9+j*.36,.38-j*.12,.89+j*.225)
    bubble(bt+.001,hz([62,65,69,74][j]),-24.4+j*.36,.29-j*.13)
for i,note in enumerate([62,69,76]):
    glass(28.012+.069*i,note,-19.51-i*.39,-.54+.54*i,.91)
t=clock(.884)
noise_hit=lp(hp(noise(t),380),4380)*env(t,.006,.16)*np.exp(-9*t)
at(efx,28,peak(noise_hit),-21.55,.02)
# The same small mechanical sound marks each word change.
for j,stamp in enumerate((74.0,76.0,78.0)):
    flick(stamp,-27.4+j*.15,-.22+.20*j,.78+.22*j)
# Three pieces of the mark, landing on the last drum fill.
for j in range(3):
    flick(103.24+j*.071,-23.3+j*.7,-.24+.24*j,1.22-.18*j)


# Dialogue, including one dry repeat of the target word.
def say(f,start,end,b,l=-16.3):
    x,sr=sf.read('assets/'+f+'.wav'); assert sr==S
    x=x[round(start*S):round(end*S)]
    x=hp(x,119 if f in ('ko','ja') else 82,3)
    if f=='learner':
        # Control the final sibilant without losing the consonant.
        hi=hp(x,4900)
        x=x-.51*hi+.095*hp(x,1900)
    if f=='ja':x=hp(x,138,2)
    x=x*env(np.arange(len(x))/S,.012,.034)
    vol=si.sosfiltfilt(si.butter(1,12,fs=S,output="sos"),abs(x))
    x=x/(1+vol/rms(x)*1.2)**.56
    x=norm(x,l)
    at(vo,b,x)
say('learner',.56,2.696,en_take+.56/BEAT,-16.15)
say('learner',replay_in,replay_out,replay,-16.01)
for b,f,s,e,label,lang in voices:say(f,s,e,b,-16.12)
# Sum, transitions, stereo ambience and dynamics
keys+=reverb(keys,1.49,.019,bass=395,treble=6200)*.46
efx+=reverb(efx,.695,.011,bass=560,treble=6300)*.154
bed+=reverb(bed,.53,bass=253,treble=2230)*.104
beat+=reverb(beat,.66,.006,bass=836,treble=8000)*.154
vo+=reverb(vo,.43,.012,360,4800)*.038
music=keys*.93+beat*.83+bed*.94
time=clock(60.)
auto=np.interp(time/BEAT,[0,2,5,8.51,16,17.54,23,28,32.7,34,41.4,46,50,54.95,58,62.786,62.91,64.8,66,67,71,73.58,74,79.6,80,88,95,102.99,103.1,105.83,106.11,109,112],[1.06,1.1,1.16,.99,1,.89,.89,1.04,.95,1,.28,.28,1.04,1.06,.92,.97,0,.6,1,.99,.91,.77,.6,.63,1,.95,1,1.01,.85,.06,1.02,1.07,0])
duck=np.interp(time/BEAT,[0,27.54,27.75,27.94,27.987,28.15,28.54,112],[1,1,.12,.09,1,1,1,1])
music*=(auto*duck)[:,None]
efx*=duck[:,None]
fx=efx*1.09
for name,X in [('Score',music),('Effects',fx),('Voice',vo)]:
 sf.write('build/'+name+'.wav',X,S,subtype='PCM_24')
meter=pyln.Meter(S)
print('Stems',*[round(meter.integrated_loudness(x),2) for x in (vo,music,fx)])
out=hp(vo*.72+music+fx,23,2)*env(time,.005,.34)[:,None]
for k in range(2):
 out*=db(-15.0-meter.integrated_loudness(out))
 env1=maximum_filter1d(np.abs(out).max(axis=1),int(S*.024))
 env2=si.sosfiltfilt(si.butter(1,54,fs=S,output='sos'),env1)
 out=out/np.maximum(1.,env2/.803)[:,None]
assert np.isfinite(out).all()
print("Master",meter.integrated_loudness(out),'peak',abs(out).max())
sf.write('build/master.wav',out,S,subtype='PCM_24')
