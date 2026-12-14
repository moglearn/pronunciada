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
make([1.92,4.73,7.72,9.99,11.83,14.45,18.63,20.60,22.57,24.41,26.84,27.69,29.47,30.98,35.25,39.55],'overview',n=4,w=426)
make([7.80,27.69,35.2,39.6],'terminal',n=1,w=900)
