"""Prepare artwork at each final screen size using the original vector masters."""
from pathlib import Path
from draw import *

def vector(file,s=1152,brand=None):
    xml=Path('assets/'+file).read_text()
    if brand is not None:
        xml=xml.replace('#000000','#%06x'%brand)
    art=sk.SVGDOM.MakeFromStream(sk.MemoryStream(xml.encode(),True))
    h=round(s*1140/6677) if brand is not None else s
    art.setContainerSize(sk.Size.Make(s,h))
    z=s/150 if file=='Microsoft_Azure.svg' else 1.
    a=np.zeros((h,s,4),np.uint8)
    c=canvas(a);c.scale(z,z);art.render(c)
    return a
def image(a):
    return sk.Image.fromarray(a,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)

@lru_cache(1)
def original_azure():
    a=vector('Microsoft_Azure.svg')
    x,y,w,h=cv2.boundingRect(a[:,:,3])
    return a[y:y+h,x:x+w].copy()

@lru_cache(112)
def prepared(width):
    a=original_azure()
    h=max(1,round(width*a.shape[0]/a.shape[1]))
    # Area filtering retains true contour coverage even at small logo sizes.
    p=cv2.resize(a,(width,h),interpolation=cv2.INTER_AREA)
    p=cv2.addWeighted(p,1.18,cv2.GaussianBlur(p,(3,3),.76),-.18,0)
    p[:,:,:3]=np.minimum(p[:,:,:3],p[:,:,3:])
    return image(p)
def draw_azure(c,x,y,side,op=1):
    if op<=.001 or side<1:return
    w=round(side*1.03)
    im=prepared(w)
    px,py=x-w*.5,y-im.height()*.5
    if x%1==0 and y%1==0:px,py=round(px),round(py)
    drawim(c,im,px,py,w,im.height(),op)
