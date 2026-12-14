"""Shared Cut 18 instruments and effects. All events use final cut time in seconds."""
from cues import LENGTH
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
def track():return np.zeros((S*LENGTH,2),np.float32)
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
from cues import BEAT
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

