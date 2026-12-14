from film import *
from pathlib import Path
Path('build').mkdir(exist_ok=True)
def make(ts,name,n=3,w=508):
    h=round(w*9/16)
    grid=Image.new('RGB',(n*(w+2),m.ceil(len(ts)/n)*(h+2)),(184,184,184))
    for i,t in enumerate(ts):
        img=Image.fromarray(frame(t*BEAT)).convert('RGB')
        grid.paste(img.resize((w,h),Image.Resampling.LANCZOS),(i%n*(w+2),i//n*(h+2)))
    grid.save('build/'+name+'.jpg',quality=92)
make([3.4,10.75,17.4,23.5,28.4,31.85,36.1,44,46.6,52.9,56,66.8,74,49.4,12.9],'overview')
