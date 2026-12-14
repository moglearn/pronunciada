from film import *
from pathlib import Path
Path('build').mkdir(exist_ok=True)
def make(ts,name,n=3,w=508):
    h=round(w*9/16)
    grid=Image.new('RGB',(n*(w+2),m.ceil(len(ts)/n)*(h+2)),(184,184,184))
    for i,t in enumerate(ts):
        img=Image.fromarray(frame(t)).convert('RGB')
        grid.paste(img.resize((w,h),Image.Resampling.LANCZOS),(i%n*(w+2),i//n*(h+2)))
    grid.save('build/'+name+'.jpg',quality=92)
make([1.82,4.87,9.5,12.4,14.83,16.29,20.71,23.85,25.75,27.35,29.85,31.94], 'overview', n=3, w=468)
make([9.5,20.8,25.2], 'terminal', n=1, w=960)
