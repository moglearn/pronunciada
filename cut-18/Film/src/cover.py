"""Print frames with the type and spacing of the final edit."""
from identity import *
from sonic import silk
from pathlib import Path

out=Path('../Premiere')
out.mkdir(parents=True,exist_ok=True)
def make(feed,signature):
    w,h,cx=(1080,1350,540) if feed else (1920,1080,960)
    a=np.empty((h,w,4),np.uint8)
    a[:]=[*rgb(ivory),255]
    c=canvas(a)
    if signature:
        silk(c,2.655,cx,455 if feed else 332,958 if feed else 1306,136 if feed else 138)
        logo(c,cx,768 if feed else 607,765 if feed else 841,black)
        if feed:
            for j,s in enumerate(['Add pronunciation coaching','to your language app.']):
                text(c,s,cx,950+j*74,64,black,1,420,-.044)
        else:text(c,'Add pronunciation coaching to your language app.',cx,812,63,black,1,420,-.045)
    else:
        scoreboard(c,32,feed)
    name='Pronunciada'+('-LinkedIn' if feed else '')+('-cover-brand' if signature else '-cover')+'.png'
    img=Image.fromarray(a).convert('RGB')
    img.save(out/name,optimize=True)
    img.resize((324,405) if feed else (640,360),Image.Resampling.LANCZOS).save('build/'+name)
if __name__=='__main__':
    for feed in [False,True]:
        for signature in [False,True]:make(feed,signature)
