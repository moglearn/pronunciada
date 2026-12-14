"""Motion design for the recorded turn, drawn at 1920 x 1080."""
from draw import *
from cues import *
from fabric import silk


paper=0xf8f8f5
k=0x131416
grey=0x656768
bl=0x164bff
red=0xd63724
sub=0xcfd0ca
lite=0xe1e2df
dark=0x121315

@lru_cache(1)
def cat():
    pix=np.asarray(Image.open('assets/pipecat.png').convert('RGBA')).copy()
    mask=np.uint8(((255-pix[:,:,0].astype(float))*pix[:,:,3]/255).round())
    x,y,w,h=cv2.boundingRect(mask)
    mask=mask[y:y+h,x:x+w].astype(float)/255.
    img=np.zeros((h,w,4),np.uint8)
    for i,col in enumerate(rgb(k)):img[:,:,i]=np.rint(mask*col)
    img[:,:,3]=np.rint(mask*255.)
    return sk.Image.fromarray(img,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType,copy=True)

def brands(c,b,x,y,s=1,amp=1):
    if amp<.001:return
    trans(c,x,y,s,0,0)
    logo(c,-250,-1,560,k,amp,expo(b,0,1.31))
    a=expo(b,.76,1.36)
    z=18*a
    line(c,96-z,-z,96+z,z,k,a*amp,5,False)
    line(c,96-z,z,96+z,-z,k,a*amp,5,False)
    w=361
    h=w*cat().height()/cat().width()
    a=expo(b,.9,1.75)
    crop(c,164,-55,w*a,125)
    drawim(c,cat(),164-55*(1-a),-h*.46,w,h,a*amp)
    c.restore();c.restore()

def title(c,b):
    u=ss(b,5.2,6.)
    a=ss(b,.13,1.62)*(1-u)
    silk(c,b*.78,960,312,1024,102,a,op=a)
    brands(c,b,960,536-30*u,1.16,1-u)
    punch(c,'Pronunciation practice with a voice tutor',960,737-36*u,68,b,1.54,2.54,k,1-u,420,-.041)

black=k
white=0xffffff
@lru_cache(1)
def painting():
    return sk.Image.open('assets/Alpine.png').withDefaultMipmaps()
def wall(c):
    drawim(c,painting(),0,0,W,H)
def ptr(c,x,y,z=1,down=0,op=1,ibeam=False):
    if op<=0:return
    c.save();c.translate(x,y);s=(1-.13*down)*z;c.scale(s,s)
    if ibeam:
        for col,w in [(white,3),(0x141414,1.22)]:
            for v in [-8,8]:
                line(c,-3,v,3,v,col,op,w)
            line(c,0,-8,0,8,col,op,w)
    else:
        p=sk.Path();p.moveTo(0,0)
        for a,b in [(0,20),(5.02,15.26),(8.43,23.38),(12.12,21.76),(8.72,13.94),(15.72,13.65)]:p.lineTo(a,b)
        p.close()
        q=ink(black,.39*op);q.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,1.43))
        c.translate(0,2);c.drawPath(p,q);c.translate(0,-2)
        s=stroke(white,2.27,op);s.setStrokeJoin(sk.Paint.kRound_Join);c.drawPath(p,s)
        c.drawPath(p,ink(0x0c0d0c,op))
    c.restore()
def glide(b,keyframes):
    if b<keyframes[0][0]:return keyframes[0][1:]
    for n,f in zip(keyframes,keyframes[1:]):
        if b<=f[0]:
            u=ss(b,n[0],f[0])
            return [mix(a,z,u) for a,z in zip(n[1:],f[1:])]
    return keyframes[-1][1:]
def tap(b,t):
    return max(0,ss(b,t-.12,t)*ss(b,t+.17,t+.01))
def window(c,x,y,w,h,r,col):
    p=sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x,y,w,h),r,r)
    for blur,dy,op in [(29,17,.28),(5,2,.15)]:
        shade=ink(0x0c0b12,op)
        shade.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
        c.save();c.translate(0,dy);c.drawRRect(p,shade);c.restore()
    c.drawRRect(p,stroke(black,1,.44));c.drawRRect(p,ink(col))
    c.save();c.clipRRect(p,True)
def traffic(c,x,y,d=1):
    for i,fillcol in enumerate((0xff5f57,0xfebc2e,0x28c840)):
        spot(c,x+20*d*i,y,6.16*d,0x121212,.31)
        spot(c,x+20*d*i,y,5.7*d,fillcol)

# A single terminal, with the wallpaper and pointer from the approved launch edit.
X,Y,WW,HH=148,92,1624,896
LEFT=X+73
F=50
STEP=F*.6000
BODY=LEFT+11*STEP
SURF=0xfbfaf7
SILVER=0x6c7076
@lru_cache(1)
def desktop():
    a=fill()
    c=canvas(a)
    wall(c)
    return sk.Image.fromarray(a,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType,copy=True)
@lru_cache(1)
def pane():
    pic=sk.PictureRecorder()
    c=pic.beginRecording(sk.Rect.MakeWH(W,H))
    window(c,X,Y,WW,HH,27,SURF)
    rect(c,X,Y,WW,78,0xecebe8)
    line(c,X,Y+78,X+WW,Y+78,0xd3d2cf,1,1.5)
    traffic(c,X+43,Y+39,1.8)
    text(c,'pipecat',960,Y+37,35,0x585856,1,500,-.025)
    c.restore()
    return pic.finishRecordingAsPicture()

@lru_cache(1)
def static_window():
    a=fill()
    c=canvas(a)
    drawim(c,desktop())
    c.drawPicture(pane())
    return a
def tty(c,s,x,y,col=k,a=1,size=F):
    mono(c,s,x,y,size,col,a,0,0)
def caret(c,x,y,t,pressed=False):
    opacity=1 if pressed or (t%1)<.58 else .07
    rect(c,x+1,y-25,5.5,55,bl,opacity)
def typed(c,t,times,message,x,y,t0,until):
    if t<t0:return
    n=int(np.searchsorted(times,t,'right'))
    tty(c,message[:n],x,y)
    if t<until:
        caret(c,x+STEP*n,y,t-t0,0<n<=len(message) and t-times[n-1]<.25)
def meter(c,s,x,y,progress,col,h=28,step=STEP):
    # Smooth the vertical block glyphs from this exact terminal line for video.
    for i,ch in enumerate(s):
        a=ss(progress*len(s),i-.12,i+.62)
        if a<=0:break
        hh=h*(1+ord(ch)-0x2581)/8
        line(c,x+(i+.5)*step,y-hh,x+(i+.5)*step,y+hh,col,a,step*.54,True)

def textrow(c,t,key,y,col=k):
    if t<when(key):return
    if label(key):tty(c,label(key),LEFT,y,SILVER)
    tty(c,line_text(key),BODY,y,col)

def conversation(c,t):
    tty(c,'$',LEFT,249,bl)
    typed(c,t,typing,command,LEFT+STEP*2,249,open_prompt,launch)
    if t<ask:return
    tty(c,'Sentence',LEFT,324,SILVER)
    typed(c,t,entry,take['reference'],BODY,324,ask,enter)
    if t<start:return
    textrow(c,t,'prompt',433)
    textrow(c,t,'reference',502)
    textrow(c,t,'trailing',571)
    if t<when('cut'):return
    x=BODY+STEP*len(line_text('trailing'))
    tty(c,'—',x,571)
    tty(c,line_text('cut')[1:],x+STEP,571,bl)
    tty(c,label('learner'),LEFT,663,bl)
    s=line_text('learner')
    meter(c,s,BODY,663, min(1,(4+(t-when('learner'))/.059)/len(s)),bl,32)
    if when('waiting')<=t<when('feedback'):
        tty(c,line_text('waiting'),BODY,754,SILVER)
    textrow(c,t,'feedback',754)
    textrow(c,t,'tip',823)
    if t<review:return
    tty(c,question,LEFT,917)
    if t<accept:caret(c,LEFT+STEP*len(question),917,t-review)
    else:tty(c,'y',LEFT+STEP*len(question),917,bl)

def comparison(c,t):
    # The terminal clears after 'y'. The display now contains just this word.
    x=BODY
    tty(c,label('focus'),LEFT,261,SILVER)
    tty(c,'float',x,261)
    tty(c,values[-1],x+8*STEP,261,bl)
    for key,y,col,clip in [('compareTutor',405,k,word_spoken),('compareLearner',521,bl,word_attempt)]:
        elapsed=t-when(key)
        if elapsed<0:continue
        track=line_text(key)
        tty(c,label(key),LEFT,y,col)
        tty(c,track[0]+' '+track[2:5],BODY,y,k)
        if key=='compareLearner':tty(c,'_',BODY+STEP,y,red)
        if key=='compareTutor':tty(c,'l',BODY+STEP,y,bl)
        meter(c,track[8:],BODY+8*STEP,y,ramp(elapsed,0,clip[2]-clip[1]),col,35,36)
    if t<when('Sound'):return
    items=line_text('Sound').split()
    readings=line_text('Score').split()
    tty(c,'Sound',LEFT,688,SILVER)
    tty(c,'Score',LEFT,776,SILVER)
    for j,(ph,prob) in enumerate(zip(items,readings)):
        cx=BODY+(1.7+j*9.12)*STEP
        ink0=red if j==1 else k
        font='ipa' if 'ʊ' in ph else 460
        text(c,ph,cx,688,F,ink0,1,font,0,.5)
        mono(c,prob,cx,776,F,ink0,1,.5,0)
    if t>when('Score')+.32:
        tty(c,'$',LEFT,915,bl)
        caret(c,LEFT+STEP*2,915,t-when('Score')-.32)
def closing(c,b):
    p=expo(b,70.,71.1)
    logo(c,960,382,777,paper,1,p)
    punch(c,'Pronunciation scoring for Pipecat',960,598,69,b,70.91,72.03,paper,1,420,-.044)
    mono(c,'github.com/moglearn/pronunciada',960,828,41,0x9cb7ff,ss(b,71.7,72.58),.5,-.036)
    mono(c,'integrations/pipecat-pronunciada',960,896,38,0xcdd0d9,ss(b,72.,72.8),.5,-.036)

def frame(t):
    if t<intro_end:
        a=fill(paper)
        title(canvas(a),t/BEAT)
        return a
    if t>=close:
        a=fill(dark)
        closing(canvas(a),70+(t-close)/BEAT)
        return a
    enterwin=expo(t,intro_end,intro_end+.33)
    if enterwin==1:
        a=static_window().copy();c=canvas(a)
    else:
        a=fill()
        c=canvas(a);drawim(c,desktop())
        trans(c,960,540+152*(1-enterwin),.87+.13*enterwin,960,540)
        c.drawPicture(pane())
        c.restore()
    if t<when('focus'):conversation(c,t)
    else:comparison(c,t)
    if t<4.53:
        xx,yy=glide(t,[(3.21,1021,786),(3.86,358,270),(3.95,358,270),(4.51,581,546)])
        ptr(c,xx,yy,1.44,tap(t,3.92),ss(t,4.50,4.12))
    return a
