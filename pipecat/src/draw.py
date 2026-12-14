"""Shared typography, native product marks, palettes and drawing primitives."""
import numpy as np,skia as sk, math as m,cv2,os
import soundfile as sf
from functools import lru_cache
from PIL import Image
cv2.setNumThreads(1)
W,H=1920,1080
MID=(960,540)
chalk=0xf4f7fc; dim=0x9daabd; paper=0xf4f5f6; coal=0x080b11; night=0x05080d
blue=0x195ff6; glow=0x81d3ff; ice=0xB6EAFF;warm=0xff935e
def ramp(t,a=0,b=1):return min(1,max(0,(t-a)/(b-a)))
def ss(t,a=0,b=1):
    x=ramp(t,a,b);return x*x*(3-2*x)
def expo(t,a=0,b=1):return 1-(1-ramp(t,a,b))**4
def ei(t,a=0,b=1):return ramp(t,a,b)**4
def move(t,a,b):
    x=ramp(t,a,b);return (x*x*x)/(x*x*x+(1-x)**3)
def gate(t,a,b,l=.25):return ss(t,a,a+l)*ss(t,b,b-l)
def mix(a,b,x):return a+(b-a)*x
def cross(a,b,x):
    if x<=0:return a
    if x>=1:return b
    return sum((round(mix((a>>i)&255,(b>>i)&255,x))<<i) for i in (0,8,16))
def argb(col,op):return int(col)|(int(ramp(op)*255)<<24)
def ink(col,op=1):return sk.Paint(Color=argb(col,op),AntiAlias=True)
def rgb(c):return [(c>>16)&255,(c>>8)&255,c&255]
def fill(c=night):
    f=np.empty((H,W,4),np.uint8);f.view('u4')[:]=int.from_bytes(bytes([*rgb(c),255]),'little');return f
def canvas(a):
    h,w=a.shape[:2]
    return sk.Canvas(a,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
def rect(c,x,y,w,h,color,op=1,r=0):
    if op<=.001 or w<=.01 or h<=.01:return
    if r:c.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h),r,r,ink(color,op))
    else:c.drawRect(sk.Rect.MakeXYWH(x,y,w,h),ink(color,op))
def spot(c,x,y,d,color,op=1):
    if op<=.001 or d<.01:return
    c.drawCircle(x,y,d,ink(color,op))
def stroke(color,w,op=1,cap=True):
    q=ink(color,op);q.setStyle(sk.Paint.kStroke_Style);q.setStrokeWidth(w)
    if cap:q.setStrokeCap(sk.Paint.kRound_Cap)
    return q
def line(c,x,y,u,v,col,op=1,w=1.5,cap=False):
    if op>0:c.drawLine(x,y,u,v,stroke(col,w,op,cap))
def grad(c,at,to,colors,stops=None,rect=None):
    p=sk.Paint(Shader=sk.GradientShader.MakeLinear([at,to],[argb(*a) if type(a)==tuple else argb(a,1) for a in colors],positions=stops))
    if rect is None:c.drawPaint(p)
    else:c.drawRect(sk.Rect.MakeXYWH(*rect),p)
def flare(c,x,y,w,h,col,op=1):
    if op<.001 or h<=0 or w<=0:return
    c.save();c.translate(x,y);c.scale(w/128,h/128)
    p=sk.Paint(Shader=sk.GradientShader.MakeRadial((0,0),128,[argb(col,op*v) for v in [1,.78,.37,.102,0]],[0,.18,.44,.72,1]))
    c.drawRect(sk.Rect.MakeXYWH(-128,-128,256,256),p)
    c.restore()
def drawim(c,a,x=0,y=0,w=None,h=None,op=1):
    if type(a)==np.ndarray:a=sk.Image.fromarray(a,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType,copy=False)
    if w==None:w=a.width()
    if h==None:h=w*a.height()/a.width()
    p=sk.Paint(AntiAlias=True);p.setAlphaf(ramp(op))
    c.drawImageRect(a,sk.Rect.MakeXYWH(x,y,w,h),sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kLinear),paint=p)
@lru_cache(36)
def face(font):
    if font=='inter':return sk.Typeface.MakeFromFile('assets/Inter.ttf')
    if font=='medium':return sk.Typeface.MakeFromFile('assets/InterMedium.ttf')
    if font=='ipa':return sk.Typeface.MakeFromFile('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    if font=='cjk':return sk.Typeface.MakeFromFile('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
    return sk.Typeface.MakeFromFile('assets/Geist'+('Mono' if font in (460,530) else '')+str(font)+'.ttf')
@lru_cache(2048)
def shaped(txt,sz,ft,ls):
    fo=sk.Font(face(ft),sz);fo.setSubpixel(True);fo.setLinearMetrics(True);fo.setHinting(sk.FontHinting.kNone)
    fo.setEdging(sk.Font.Edging.kAntiAlias)
    g=fo.textToGlyphs(txt)
    adv=fo.getWidths(g)
    pos=np.r_[0,np.cumsum(adv)]+np.arange(len(adv)+1)*ls*sz
    if ft==460 and 295 in g:
        # The included Geist Mono has a curved l (ss03) that differs
        # visibly from 1, even at phone size. The advance stays the same.
        run=sk.TextBlobBuilder()
        run.allocRunPosH(fo,[430 if glyph==295 else glyph for glyph in g],pos[:-1],0)
        blob=run.make()
    else:
        blob=sk.TextBlob.MakeFromPosText(txt,[(x,0) for x in pos[:-1]],fo)
    return blob,pos[-1]-ls*sz,pos
def typ(txt,size,ft=420,ls=None):
    if ls==None:ls=.045 if ft in [460,530] else (-.055 if size>=90 else -.027)
    return shaped(txt,round(size,3),ft,ls)
def width(txt,size,ft=420,ls=None):return typ(txt,size,ft,ls)[1]
def text(c,txt,x,y,size,col=chalk,op=1,ft=420,ls=None,al=.5):
    if not txt or op<=0:return
    blob,w,_=typ(txt,size,ft,ls)
    c.drawTextBlob(blob,x-al*w,y+size*(.353 if ft!='cjk' else .38),ink(col,op))
def mono(c,txt,x,y,size=28,col=dim,op=1,al=.5,ls=.07):text(c,txt,x,y,size,col,op,460,ls,al)
def punch(c,txt,x,y,size,t,start,end,col=chalk,op=1,ft=500,ls=None,al=.5,dy=1,stagger=.43):
    if t<start:return
    if t>=end:return text(c,txt,x,y,size,col,op,ft,ls,al)
    b,w,p=typ(txt,size,ft,ls)
    u=ramp(t,start,end)
    c.save()
    c.clipRect(sk.Rect.MakeXYWH(x-w*al-size*.36,y-size*.65,w+size*.72,1.32*size))
    for i,k in enumerate(txt):
        a=(u-stagger*i/len(txt))/(1-stagger)
        text(c,k,x-w*al+p[i],y+dy*size*(1-expo(a)),size,col,op*ss(a,0,.56),ft,0,0)
    c.restore()
def trans(c,x,y,s,x2=None,y2=None,rot=0):
    c.save();c.translate(x,y);c.scale(s,s)
    if rot:c.rotate(rot)
    c.translate(-x if x2 is None else -x2,-y if y2 is None else -y2)
def mark(c,x,y,h,col=chalk,op=1,p=1):
    s=h/3
    for i,(u,v) in enumerate(((-1.,-1.5),(0,-.5),(-1,.5))):
        q=expo(p,.13*i,.70+.13*i)
        rect(c,x+s*(u+.5-.5*q),y+s*(v+.5-.5*q),s*q+.05,s*q+.05,col,op*q)
@lru_cache(8)
def logo_img(col,w):
    from marks import vector,image
    # Downsample the original paths to the target size in premultiplied color.
    w=round(w)
    v=vector('logo-light.svg',w*4,col)
    return image(cv2.resize(v,(w,round(w*1140/6677)),interpolation=cv2.INTER_AREA))
def logo(c,x,y,w,col=chalk,op=1,pr=1):
    if pr<=.001 or op<=0:return
    a=logo_img(col,w);h=w*a.height()/a.width();left=x-w*.5
    if pr>.999:drawim(c,a,round(left),round(y-h*.46),w,h,op);return
    mark(c,left+.0524*w,y,h*.921,col,op,ramp(pr,0,.42))
    c.save();q=expo(pr,.16,1.)
    c.clipRect(sk.Rect.MakeXYWH(left+w*.134,y-h*.53,w*.88*q,h*1.28))
    drawim(c,a,left-(1-q)*w*.41,y-h*.46,w,h,op*ss(q,0,.84))
    c.restore()
def crop(c,x,y,w,h):c.save();c.clipRect(sk.Rect.MakeXYWH(x,y,w,h))
