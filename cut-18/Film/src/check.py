from draw import *
import sys,time
from math import ceil
def shots(fn,ts,fname='grid',nx=3,w=576):
    h=w*9//16
    im=Image.new('RGB',(nx*w,ceil(len(ts)/nx)*h))
    start=time.time()
    for i,t in enumerate(ts):
        f=fn(float(t))
        if f is None:continue
        a=Image.fromarray(f)
        if w==W:a.convert('RGB').save('build/'+str(t)+'.jpg',quality=95)
        im.paste(a.resize((w,h),Image.Resampling.LANCZOS),(i%nx*w,i//nx*h))
    im.save('build/'+fname+'.jpg',quality=94)
    print('Elapsed',round(time.time()-start,3))
if __name__=='__main__':
    if len(sys.argv)>1:
        from render import frame
        shots(frame,sys.argv[1:])
