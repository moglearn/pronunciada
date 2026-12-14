"""Opening and speed curves, then the original bar plots for the three speakers."""
from identity import *
from timecode import *
from scipy.ndimage import gaussian_filter1d
import scipy.signal as sig

@lru_cache(8)
def data(i):
    if i<0:f,s,e='learner',.58,2.64
    else:_,f,s,e,_,_=voices[i]
    a,r=sf.read('assets/'+f+'.wav')
    a=a[round(s*r):round(e*r)]
    _,_,z=sig.stft(a,r,nperseg=1152,noverlap=1008)
    z=np.abs(z)
    def smooth(x,s):
        a=gaussian_filter1d(x,x.size*s)
        return a/(np.max(a)+1.e-10)
    energy=smooth(np.sqrt((z*z).sum(0)),.022)
    air=smooth(np.sqrt((z[42:]**2).sum(0)),.034)
    pitch=smooth(np.sqrt((z[1:10]**2).sum(0)),.051)
    return np.linspace(0,1,len(energy)),energy,air,pitch
def path(c,x,y,p):
    # Six positions per cycle suffice for cubic Hermite splines.
    pts=np.column_stack((x,y))
    v=(pts[2:]-pts[:-2])/6
    curve=sk.Path()
    curve.moveTo(float(x[1]),float(y[1]))
    for ax,ay,bx,by,cx,cy in np.hstack((pts[1:-2]+v[:-1],pts[2:-1]-v[1:],pts[2:-1])).tolist():
        curve.cubicTo(ax,ay,bx,by,cx,cy)
    c.drawPath(curve,p)
def silk(c,b,cx,y,w,h,amt=1,fast=False,col=cobalt,i=-1,op=1,blend=1):
    if min(amt,op)<.01:return
    nline=38 if fast else 32
    nstep=155 if fast else 117
    u=np.linspace(-1/nstep,1+1/nstep,nstep+3)
    v=np.linspace(-1,1,nline)[:,None]
    x0,energy,air,low=data(i)
    if i>=0 and blend<1:
        prev=data(i-1)
        energy,air,low=[mix(np.interp(x0,prev[0],l),r,blend) for l,r in zip(prev[1:],(energy,air,low))]
    grow=np.clip(amt*1.52-.50*u,0,1)
    wave=grow*grow*(3-2*grow)
    edge=np.maximum(np.sin(u*np.pi),0)**1.54
    time=b*1.53
    if fast:
        time=2+2.23*b+10.41*(1-(1-ramp(b,0,2.94))**1.85)
    tt=u+.081*v*np.sin(3.17*u+time*.31)+.083*np.sin(.64*time-.96)
    lift=np.interp(tt,x0,energy)
    bass=np.interp(tt,x0,low)
    breath=np.interp(tt,x0,air)
    d=2*np.pi*(u*2.07+.10*bass)-time+.87*v+.53*v*v
    tw=1.25*np.cos(4.17*u+time*.27)
    d+=.82*np.sin(u*7.7+time*.42)*v
    form=(.51+.52*lift+.24*breath)
    ripple=np.sin(d)*(.61-.13*v)+.125*np.sin(d*1.76-.98*v+time*.4)
    height=ripple*form+.34*v*(.96+bass)+.127*np.cos(12*u+tw+time*.2)*v
    px=cx+w*(u-.5+.04*edge*wave*v*np.cos(d-.41))
    py=y+h*edge*wave*height
    for j in range(nline):
        k=j/(nline-1)
        tint=cross(col,0x185eff,(.51+.41*m.cos(3.3*k+1))*(1 if i<1 else .12))
        p=stroke(tint,1.86 if fast else 1.55,(.38+.45*(.5+.5*m.cos(5.75*k)))*op,True)
        path(c,px[j],py[j],p)
def headline(c,b,feed=False):
    cx=540 if feed else 960
    start=ss(b,2.92,4.36)
    out=ss(b,7.78,8.45)
    silk(c,b-3,cx,403 if feed else 331,839 if feed else 929,130 if feed else 114,start*(1-out),op=1-out)
    def say(s,frags,y,size):
        ft=420
        _,w,p=typ(s,size,ft,-.048)
        for off,label in frags:
            x=cx-w/2+p[s.index(label)]
            q=expo(b,off,off+.57)
            text(c,label,x,y+size*.135*(1-q),size,black,q,ft,-.048,0)
    if feed:
        say('Add pronunciation',[(2.89,'Add'),(3.23,'pronunciation')],665,100)
        say('coaching to your',[(3.89,'coaching'),(4.37,'to your')],783,100)
        say('language app.',[(4.86,'language'),(5.18,'app.')],901,100)
    else:
        say('Add pronunciation coaching',[(2.89,'Add'),(3.23,'pronunciation'),(3.89,'coaching')],564,104)
        say('to your language app.',[(4.37,'to your'),(4.86,'language'),(5.18,'app.')],687,104)
def time_comparison(c,b,feed=False):
    cx=540 if feed else 960
    u=1-(1-ramp(b,67.24,69.81))**2.25
    val=round(1+u*64)
    q=ss(b,73.19,74.01)
    w0,w1=(965,1076*.831) if feed else (1560,1076)
    moving=ss(b,66.92,67.69)
    y=mix(380 if feed else 270,506 if feed else 400,q)
    silk(c,b-67,cx,y,mix(w0,w1,q),124 if feed else 117,moving*(1-q),fast=True,op=1-ss(q,.5,.94))
    if q>.47:
        voice_bars(c,0,0,feed,ss(q,.47,1))
    fade=1-ss(b,73.13,73.65)
    text(c,str(val)+'×',cx,691 if feed else 563,258,black,fade*ss(b,67,67.46),500,-.07)
    text(c,'faster than real time',cx,928 if feed else 767,84,black,fade*ss(b,67.5,68.12),420,-.048)
    text(c,'51 ms median per sentence on an Apple M3 Pro',cx,1103 if feed else 937,40,gray,fade*ss(b,68.41,68.95),420,-.025)

@lru_cache(4)
def fragment(i):
    b,f,s,e,label,lang=voices[i]
    a,sr=sf.read('assets/'+f+'.wav')
    a=a[round(s*sr):round(e*sr)]
    sig=np.array([np.sqrt(np.mean(part**2)) for part in np.array_split(a,97)])
    return (sig/sig.max())**.9
def voice_bars(c,i,u,feed=False,show=1):
    # The 97 RMS windows are cut from the very same samples used in the mix.
    # Restore the original black, cobalt and vermilion reading heads.
    cx,cy,z=(540,506,.831) if feed else (960,400,1.)
    col=[cobalt,black,0xe34f28][i]
    a=fragment(i)
    for j,v in enumerate(a):
        p=(j+.5)/len(a)
        h=(2+v*148+35*v*m.exp(-((p-u)*17)**2))*z*show
        x=cx+(p-.5)*1076*z
        rect(c,x-3.92*z,cy-h,7.84*z,h*2,cross(0xcecdc9,col,ss(u,p-.08,p+.02)),show)

def readings():
    clips=json.loads(Path('assets/clip_scores.json').read_text())['clips']
    out=[]
    for t,f,s,e,label,lang in voices:
        clip=clips[f]
        assert (s,e,label)==(clip['start'],clip['end'],clip['output']['text'])
        words=clip['output']['words']
        assert [w['text'] for w in words]==label.split()
        out.append([(w['text'],w['prob'],w['start'],w['end']) for w in words])
    return out

words_by_take=readings()
def listen(c,b,feed=False):
    i=0 if b<76.02 else 1 if b<78.02 else 2
    t,f,s,e,label,lang=voices[i]
    elapsed=(b-t)*BEAT
    cx,cy=(540,799) if feed else (960,685)
    voice_bars(c,i,ramp(elapsed/(e-s)),feed)
    size=(99 if feed else 115) if not i else (108 if feed else 112)
    face='cjk' if i else 420
    pre=expo(b,t-.07,t+.27)
    # The word boundary used for scoring Japanese isn't a printed space.
    phrase=label.replace(' ','') if f=='ja' else label
    _,total,pos=typ(phrase,size,face,-.043)
    text(c,phrase,cx,cy+9*(1-pre),size,black,pre,face,-.043)
    offset=0
    for word,prob,start,end in words_by_take[i]:
        j=phrase.index(word,offset)
        offset=j+len(word)
        x=cx-total*.5+pos[j]+width(word,size,face,-.043)*.5
        u=expo(elapsed,start+.012,start+.158)
        mono(c,f'{prob:.2f}',x,cy+114+9*(1-u),54 if feed else 56,cobalt,u,ls=-.048)
    text(c,lang,cx,255 if feed else 146,48,gray,pre,420,-.025)
