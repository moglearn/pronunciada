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
F=49
STEP=F*.6000
BODY=LEFT+14*STEP
SURF=0xfbfaf7
SILVER=0x6c7076
@lru_cache(1)
def desktop():
    a=fill()
    c=canvas(a)
    wall(c)
    return sk.Image.fromarray(a,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType,copy=True)
@lru_cache(2)
def pane(editing):
    pic=sk.PictureRecorder()
    c=pic.beginRecording(sk.Rect.MakeWH(W,H))
    window(c,X,Y,WW,HH,27,SURF)
    rect(c,X,Y,WW,78,0xecebe8)
    line(c,X,Y+78,X+WW,Y+78,0xd3d2cf,1,1.5)
    traffic(c,X+43,Y+39,1.8)
    text(c,'tutor.py' if editing else 'pipecat',960,Y+37,35,0x585856,1,500,-.025)
    c.restore()
    return pic.finishRecordingAsPicture()

@lru_cache(2)
def static_window(editing):
    a=fill()
    c=canvas(a)
    drawim(c,desktop())
    c.drawPicture(pane(editing))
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

# The editor and shell use the same window. The last edited field is a real
# insertion between the VAD and Tutor objects in the example's build_pipeline().
CODE_SIZE=46
CS=CODE_SIZE*.60
CODE_X=307
CODE_Y=[285+81*i for i in range(8)]
DARK_TEAL=0x007765
FADE=0x6b6e71
WORD=0x7054aa
GUTTER=0x989997
def glyphs(c,s,x,y,runs,sz=F):
    step=sz*.60
    for i,j,col in runs:
        tty(c,s[i:j],x+i*step,y,col,1,sz)

def editor(c,t):
    import re
    n=int(np.searchsorted(add_scorer,t,'right'))
    ct=prefix+insert+suffix
    slide=ss(t,select_at,select_at+.22)
    xi=CODE_X+len(prefix)*CS
    # Match the identifier where it is defined, configured, and inserted.
    hi=ss(t,add_scorer[-1]+.05,add_scorer[-1]+.37)*ss(t,9.72,9.27)
    focus=ss(t,5.40,5.76)*ss(t,9.8,9.54)
    rect(c,X+4,CODE_Y[-1]-39,WW-8,81,0xeceff4,.65*focus)
    for row,(s,y) in enumerate(zip(code[:-1]+[ct],CODE_Y)):
        mono(c,str(first_line+1+row),256,y,37,GUTTER if row!=7 else cross(GUTTER,bl,focus),.97,1,0)
        if s.startswith('#'):
            tty(c,s,CODE_X,y,FADE,1,CODE_SIZE)
            continue
        for g0 in re.finditer(r'\w+\.\d+|\w+|[^\w\s]',s):
            word=g0[0];offset=g0.start()
            xx=CODE_X+CS*offset
            if row==7 and offset>=len(prefix)+len(insert):
                xx-=CS*len(insert)*(1-slide)
            if row==7 and len(prefix)<=offset<len(prefix)+len(insert):
                # Keep the existing identifiers intact during insertion.
                count=min(len(word),max(0,n-(offset-len(prefix))))
                if count<len(word):
                    tty(c,word[count:],xx+CS*count,y,0x9a9faa,ss(t,select_at+.14,select_at+.26)*.67,CODE_SIZE)
                    if count:tty(c,word[:count],xx,y,bl,1,CODE_SIZE)
                    continue
            col=k
            if word in ['PronunciadaProcessor','Pipeline','set_reference']:col=bl
            elif word in ('True','1.0'):col=WORD
            elif word in ['(',')','[',']',',','=']:col=0x606267
            elif word=='scorer':
                rect(c,xx-4,y-31,CS*6+9,64,0xd5e2ff,hi,6)
                col=bl if row==7 else cross(k,bl,hi)
            elif word in ('pre_roll_secs','end_on_vad'):col=DARK_TEAL
            tty(c,word,xx,y,col,1,CODE_SIZE)
    if select_at<=t<9.55:
        caret(c,xi+n*CS-3,CODE_Y[7],t-select_at,t<add_scorer[-1]+.44)
    # One clickable control to open the local terminal.
    hover=ss(t,9.62,9.84)
    button=cross(0x565859,bl,hover)
    rect(c,1535,103,209,56,0xd7dce6,hover*.78,11)
    mono(c,'>_',1575,129,31,button,1,.5,-.07)
    text(c,'Terminal',1664,129,31,button,1,500,-.025)
    if t<6.2:
        xx,yy=glide(t,[(3.2,1466,912),(4.08,1517,647),(4.91,1519,645),(5.76,xi-2,853),(6.15,xi-2,853)])
        ptr(c,xx,yy,2.17,tap(t,select_at),ss(t,3.46,3.76)*ss(t,5.99,5.88),True)
    elif t>8.88:
        xx,yy=glide(t,[(8.94,xi+335,879),(9.18,xi+436,812),(9.90,1646,138),(10.3,1646,138)])
        ptr(c,xx,yy,1.63,tap(t,terminal_click),ss(t,8.99,9.20))

def conversation(c,t):
    tty(c,'$',LEFT,242,bl)
    typed(c,t,typing,command,LEFT+STEP*2,242,open_prompt,launch)
    if t<ask:return
    tty(c,'Sentence',LEFT,310,SILVER)
    typed(c,t,entry,take['reference'],BODY,310,ask,enter)
    if t<start:return
    textrow(c,t,'prompt',396)
    textrow(c,t,'reference',459)
    textrow(c,t,'trailing',522)
    if t<when('cut'):return
    x=BODY+STEP*len(line_text('trailing'))
    tty(c,'—',x,522)
    tty(c,line_text('cut')[1:],x+STEP,522,bl)
    tty(c,label('learner'),LEFT,604,bl)
    bars,recording=line_text('learner').split()
    portion_played=(2+(t-when('learner'))/.074)/len(bars)
    meter(c,bars,BODY,604,min(1,portion_played),bl,31)
    tty(c,recording,BODY+26.2*STEP,604,SILVER,ss(portion_played,.98,1.10),42)
    if t<when('waiting'):return
    tty(c,label('waiting'),LEFT,685,bl)
    if t<when('finding'):
        elapsed=t-when('waiting')
        # The model is already warm. A brief cursor works better than
        # flashing a loading message for less than a quarter of a second.
        for j in range(3):
            spot(c,BODY+(j*.53+.18)*STEP,686,4.25,bl,.7*ss(elapsed,.01+j*.028,.085+j*.028))
        return
    finding=line_text('finding')
    l=finding.index(' L ')+1
    glyphs(c,finding,BODY,685,[(0,l,k),(l,l+1,red),(l+1,len(finding),k)])
    textrow(c,t,'feedback',766)
    textrow(c,t,'tip',829)
    if t<review:return
    tty(c,question,LEFT,917)
    if t<accept:caret(c,LEFT+STEP*len(question),917,t-review)
    else:tty(c,'y',LEFT+STEP*len(question),917,bl)

def comparison(c,t):
    # The terminal clears after 'y' and plays the isolated word from each track.
    tty(c,label('focus'),LEFT,263,SILVER)
    info=line_text('focus')
    glyphs(c,info,BODY,263,[(0,4,red),(4,11,SILVER),(11,len(info),k)])
    for key,y,col,clip in [('compareTutor',403,k,word_spoken),('compareLearner',519,bl,word_attempt)]:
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
    low=int(np.argmin([float(v) for v in readings]))
    tty(c,'Sound',LEFT,672,SILVER)
    tty(c,'Score',LEFT,758,SILVER)
    emphasis=ss(t,when('Score')+.24,when('Score')+.51)
    for j,(ph,prob) in enumerate(zip(items,readings)):
        cx=BODY+(1.9+j*8.9)*STEP
        ink0=cross(k,red,emphasis) if j==low else k
        font='ipa' if 'ʊ' in ph else 460
        text(c,ph,cx,672,F,ink0,1,font,0,.5)
        mono(c,prob,cx,758,F,ink0,1,.5,0)
        if j==low:
            line(c,cx-STEP*1.8*emphasis,801,cx+STEP*1.8*emphasis,801,red,emphasis,3,True)
            mono(c,line_text('minimum').strip(),cx,850,39,red,ss(t,when('minimum')+.36,when('minimum')+.54),.5,0)
    if t>when('Score')+1.17:
        tty(c,'$',LEFT,911,bl)
        caret(c,LEFT+STEP*2,911,t-when('Score')-1.17)

def closing(c,b):
    p=expo(b,70.,71.1)
    logo(c,960,382,777,paper,1,p)
    punch(c,'Pronunciation scoring for Pipecat',960,598,69,b,70.91,72.03,paper,1,420,-.044)
    text(c,'Run the example',960,799,41,0xcdd0d9,ss(b,71.7,72.58),420,-.022)
    mono(c,'github.com/moglearn/pronunciada/tree/media/films/pipecat',960,868,42,0x9cb7ff,ss(b,72.,72.8),.5,-.036)

def frame(t):
    if t<intro_end:
        a=fill(paper)
        title(canvas(a),t/BEAT)
        return a
    if t>=close:
        a=fill(dark)
        closing(canvas(a),70+(t-close)/BEAT)
        return a
    editing=t<open_prompt
    enterwin=expo(t,intro_end,intro_end+.33)
    if enterwin==1:
        a=static_window(editing).copy();c=canvas(a)
    else:
        a=fill()
        c=canvas(a);drawim(c,desktop())
        trans(c,960,540+152*(1-enterwin),.87+.13*enterwin,960,540)
        c.drawPicture(pane(editing))
    if editing:editor(c,t)
    elif t<when('focus'):conversation(c,t)
    else:comparison(c,t)
    if open_prompt <= t < open_prompt+.3:
        v=ss(t,open_prompt,open_prompt+.28)
        ptr(c,1646-20*v,138+97*v,1.63,tap(t,terminal_click),1-v)
    if enterwin<1:c.restore()
    return a
