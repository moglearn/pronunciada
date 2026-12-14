"""The file icon and the learner recording, downsampled into rounded bars."""
from draw import *

cobalt=0x164bff
def wave(n):
    a,sr=sf.read('assets/learner.wav')
    a=a[round(.58*sr):round(2.64*sr)]
    amp=np.array([np.sqrt(np.mean(x*x)) for x in np.array_split(a,n)])
    return (amp/amp.max())**.70
spectrum=wave(184)
thumbnail=wave(30)
def draw_wave(c,x,y,w,h,signal,col,op=1,cursor=None,show=1):
    tick=w/len(signal)
    for j,v in enumerate(signal):
        pos=(j+.5)/len(signal)
        fac=ss(show,pos-.12,pos+.03) if show<1 else 1
        height=(h*v+tick*.23)*fac
        k=col if cursor is None else cross(col,cobalt,ss(cursor,pos-.008,pos))
        if height>.03:line(c,x-w*.5+(j+.5)*tick,y-height,x-w*.5+(j+.5)*tick,y+height,k,op,tick*.63,True)

