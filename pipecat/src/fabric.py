from draw import *
cobalt=0x164bff
from scipy.ndimage import gaussian_filter1d
import scipy.signal as sig

@lru_cache(8)
def data(i):
    f,s,e='learner',.58,2.64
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
