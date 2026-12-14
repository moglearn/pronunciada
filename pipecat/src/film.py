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

def codetext(c,parts,x,y,b,t,d=1,size=43,opacity=1,center=False):
    phrase=''.join(s for s,col in parts)
    w=width(phrase,size,460,-.029)
    if center:x-=w/2
    _,_,pos=typ(phrase,size,460,-.029)
    n=round(ss(b,t,t+d)*len(phrase))
    st=0
    for s,col in parts:
        visible=s[:max(0,n-st)]
        if visible:mono(c,visible,x+pos[st],y,size,col,opacity,0,-.029)
        st+=len(s)
    if t<=b<t+d+.39:
        rect(c,x+pos[n]+3,y-size*.49,3,size*1.12,bl,opacity*ss(b,t+d+.39,t+d+.12))

def flow(c,b):
    # The blue marker tracks the four named processors in the demonstration.
    a=1-ss(b,12.35,12.93)

    out=ss(b,19.13,20)
    et=ss(b,12.17,13.)
    if a>0:
        punch(c,"Place the scorer after voice detection.",960,247-37*et,83,b,5.88,6.86,k,a,500,-.049)
        codetext(c,[('scorer',bl),(' = PronunciadaProcessor(',k)],960,765-40*et,b,7.42,.87,45,a,True)
        codetext(c,[('lang',grey),('="en", ',k),('end_on_vad',grey),('=True, ',k),('pre_roll_secs',grey),('=1.0)',k)],960,850-40*et,b,8.37,1.24,43,a,True)
    cells=[('vad',303),('scorer',714),('tutor',1114),('speaker',1560)]
    link_a=gate(b,6.72,12.92,.67)
    if link_a>0:
        for j,((s,x),(s2,x2)) in enumerate(zip(cells,cells[1:])):
            lo=x+width(s,60,460,-.038)/2+50
            hi=x2-width(s2,60,460,-.038)/2-50
            p=expo(b,6.57+j*.20,7.44+j*.20)
            dest=lo+(hi-lo)*p
            line(c,lo,528,dest,528,0xb9bcbf,link_a,2.9)
            for sign in [-1,1]:
                line(c,dest-13,528+sign*10,dest,528,0xb9bcbf,link_a,3.1)
            t=ramp(b,8.2+j*.85,9.03+j*.85)
            if 0<t<1:
                x=mix(lo,hi,t);g=gate(t,0,1,.24)
                for n,u in enumerate([10,21,36,18,8]):
                    rect(c,x+(n-2)*8-2.45,528-g*u/2,4.9,g*u,bl,link_a,2.3)
    for j,(s,x) in enumerate(cells):
        if j==1:continue
        u=expo(b,6.36+.19*j,7.12+.19*j)
        mono(c,s,x,528+35*(1-u)-50*et,60,k,u*a,.5,-.038)
    # The same scorer name moves to the method call.
    u=expo(b,6.47,7.32)
    if et<1:mark(c,714,415,59,bl,a,u)
    line1='scorer.set_reference('
    pos=960-width('    '+chr(34)+take['reference']+chr(34),53,460,-.029)/2
    sig=mix(60,53,et)
    mono(c,'scorer',mix(714-width('scorer',60,460,-.038)/2,pos,et),528+36*(1-u)+et*(-81+42*out),sig,bl,u*(1-out),0,mix(-.038,-.029,et))
    if b<12.42:return
    punch(c,'Set the sentence for this turn.',960,247-34*out,86,b,12.73,13.56,k,1-out,500,-.049)
    codetext(c,[('.set_reference(',k)],pos+typ(line1,53,460,-.029)[2][6],447+42*out,b,13.12,.78,53,1-out)
    codetext(c,[('"'+take['reference']+'"',bl)],pos+typ('    a',53,460,-.029)[2][4],561+42*out,b,14.08,1.87,53,1-out)
    codetext(c,[(')',k)],pos,675+42*out,b,15.93,.12,53,1-out)

def envelope(x,n):
    levels=np.array([np.sqrt(np.mean(seg**2)) for seg in np.array_split(x,n)])
    return np.minimum((levels/max(1e-8,np.percentile(levels,98)))**.68,1.1)

def waveform(c,a,cx,cy,w,h,col,progress=1,amp=1,pending=None,baseline=0,rounded=True):
    tick=w/len(a)
    x=cx-.5*w+.5*tick
    for j,level in enumerate(a):
        now=ss(progress*len(a),j-.38,j+.56)
        if pending is None and now<.001:break
        height=max(h*level,baseline)
        if height<.76:continue
        color=col if pending is None else cross(pending,col,now)
        op=amp*(now if pending is None else 1)
        line(c,x+j*tick,cy-height,x+j*tick,cy+height,color,op,tick*.59,rounded)

timeline=10.30
x0,x1=403,1745
def tx(t):return x0+(x1-x0)*t/timeline
@lru_cache(None)
def track(roles):
    n=183
    v=np.zeros(round(timeline*48000))
    for role,t in roles:
        sample,r=clips[role]
        p=round(t*48000)
        u=np.repeat(sample,48000//r)
        v[p:p+len(u)]=u
    return envelope(v,n)

def recording(c,b):
    t=b*BEAT-start
    enter=expo(b,19.35,20.48)
    release=ss(b,39.35,40.23)
    amp=enter*(1-release)
    if amp==0:return
    cursor=tx(ramp(t,0,timeline)*timeline)
    q=0 if t<cut else 1 if t<end else 2 if t<result else 3
    headline=['The tutor reads the sentence.','The learner cuts in.','Pronunciada scores the turn.','The tutor gives feedback.'][q]
    fr=['BotStartedSpeakingFrame','InterruptionFrame','VADUserStoppedSpeakingFrame','PronunciationResultFrame'][q]
    change=[-.24,cut,end,result][q]
    prev=expo(t,change,change+.21)
    text(c,headline,165,173+27*(1-prev),76,k,amp*prev,500,-.046,0)
    clock=min(timeline,max(0,t))
    mono(c,f'{clock:05.2f} s',1745,178,41,grey,amp,1,-.029)
    line(c,165,273,1745,273,sub,amp,1.8)
    for row,(role,ssig,y,color) in enumerate([
        ('Tutor',(('prompt-out',0),('reply-out',respond)),409,k),
        ('Learner',(('learner-in',speech),),636,bl)]):
        text(c,role,165,y,49,color,amp,500,-.045,0)
        line(c,x0,y,x1,y,0xc7c9c9,amp,2)
        waveform(c,track(ssig),.5*(x0+x1),y,x1-x0,80,color,clock/timeline,amp)
    if t>cut:
        # Leave a fixed marker at the instant the processor passed the interruption.
        p=ss(t,cut,cut+.13)
        x=tx(cut)
        for yy in range(314,737,13):
            line(c,x,yy,x,yy+6,red,amp*p*.85,2)
        spot(c,x,314,5,red,p*amp)
    if t>=0:
        line(c,cursor,311,cursor,737,bl if q==1 else k,amp*.54*ss(clock,timeline,timeline-.25),2.25)
    line(c,165,780,1745,780,sub,amp,1.8)
    mono(c,fr,165,898,39,bl,amp*prev,0,-.032)
    prompt='“Repeat after me.”' if t<1.12 else '“It was a beautiful day for a float.”' if t<3.29 else '“Whenever you…”'
    tip='“Try float again.”' if t<respond+1.10 else '“Keep the L, like in fly.”'
    text(c,[prompt,'Tutor audio stopped','On-device scoring',tip][q],1745,898,42,k if q in (0,3) else grey,amp*prev,420,-.035,1)

@lru_cache(None)
def recorded():
    v,r=portion('learner-in',.58,2.64)
    return envelope(v,182)
def resultview(c,b):
    a=expo(b,40.12,40.97);p=move(b,48.65,50.39)
    if a==0:return
    # Scores are derived from the returned frame, never from a manually set list.
    meta=1-ss(b,48.46,49.5)
    punch(c,'One score for each word.',960,185,85,b,40.12,40.97,k,meta,500,-.049)
    label='Sentence score'
    w=width(label,46,420,-.037)
    text(c,label,960-68,292,46,grey,a*meta,420,-.037)
    mono(c,sentence,960+w*.5+7,292,44,bl,a*meta,0,-.025)
    wv=recorded()
    f=ss(b,40.1,41.41)
    waveform(c,wv,960,529,1618,119*f,bl,ss(b,41.,43.4),meta*a,pending=sub,baseline=2*f)
    labels=[word['text'] for word in words]
    sz=85
    widths=np.array([width(w,sz,420,-.044) for w in labels])
    spans=np.maximum(widths,85)
    gap=(1610-sum(spans))/7
    cx=155+np.cumsum(spans)-spans*.5+np.arange(8)*gap
    for j,(item,z) in enumerate(zip(words,cx)):
        vis=expo(b,40.24+j*.088,40.95+j*.088)
        low=j==len(labels)-1
        hilite=ss(b,45,45.48)
        opacity=1 if low else (1-.6*hilite)*ss(b,49.38,48.55)
        x=mix(z,960,p) if low else z-65*p
        y=771+23*(1-vis)-p*481
        text(c,item['text'],x,y,mix(sz,197,p),k,vis*opacity,420,-.044)
        strength=expo(b,41.36+j*.27,41.89+j*.27)
        mono(c,values[j],x,y+103+22*(1-strength),42,red if low else bl,
             strength*opacity*(1-ss(p,.08,.39)),.5,-.035)

def closeup(c,b):
    p=ss(b,50.18,50.92)
    exit=ss(b,59.39,60.12)
    a=1-exit
    if b>=50.39:
        term=last['text']; size=197
        f=ss(b,54.96,55.45)
        blob,w,pos=typ(term,size,420,-.044)
        x=960-w/2
        for j,sym in enumerate(term):
            color=cross(k,red,f) if j==1 else k
            text(c,sym,x+pos[j],290-18*exit,size,color,a,420,0,0)
    if p<=0:return
    # A/B excerpts from the same run. The two voices stay on screen during comparison.
    for j,(title,excerpt,b0,ink0) in enumerate([('Tutor',word_spoken,51.14,k),('Learner',word_attempt,53.16,bl)]):
        x=620+680*j
        sound,r=portion(*excerpt)
        wave=envelope(sound,56)
        play=(b-b0)*BEAT/(len(sound)/r)
        act=gate(play,-.17,1.44,.28)
        waveform(c,wave,x,536,406,58+13*act,ink0,play,p*a,0xcfd1d1,1.9)
        text(c,title,x,654,43,ink0,p*a,500,-.03)
    for j,phone in enumerate(sounds):
        x=585+j*250
        amp=expo(b,54.25+.145*j,54.96+.145*j)*a
        yy=798+23*(1-amp)
        f=ss(b,54.96,55.45)
        color=cross(k,red,f) if j==1 else k
        text(c,'/'+phone['ipa']+'/',x,yy,55,color,amp,'ipa',-.018)
        mono(c,probs[j],x,yy+85,43,color if j==1 else grey,amp,.5,-.02)
    punch(c,'The L scored lowest.',960,101,54,b,55.10,55.93,k,a,500,-.039)

def logview(c,b):
    p=ss(b,69.56,70.13)
    punch(c,'The audio passes through unchanged.',157,179-30*p,84,b,60.,60.95,paper,1-p,500,-.045,0)
    a=gate(b,60.58,70.13,.64)
    line(c,159,297,1751,297,0x434548,a,2)
    color=0x8eafff
    codetext(c,[('$ ',color),('python demo.py',paper)],161,400,b,60.89,1.08,46,1-p)
    items=[('InterruptionFrame',cut),('BotStoppedSpeakingFrame',event('BotStoppedSpeakingFrame')),
           ('VADUserStoppedSpeakingFrame',end),('PronunciationResultFrame',result)]
    for j,(name,t) in enumerate(items):
        y=520+j*86
        q=expo(b,62.07+.59*j,62.58+.59*j)*(1-p)
        mono(c,f'{t:05.2f} s',161,y+14*(1-q),41,0x989da7,q,0,-.023)
        mono(c,name,427,y+14*(1-q),43,color if j==3 else paper,q,0,-.026)
    body=f'{take["input_frames"]} input frames passed through unchanged. {take["results"]} result.'
    codetext(c,[(body,color)],161,917,b,64.42,1.53,42,1-p)

def closing(c,b):
    p=expo(b,70.,71.1)
    logo(c,960,382,777,paper,1,p)
    punch(c,'Pronunciation scoring for Pipecat',960,598,69,b,70.91,72.03,paper,1,420,-.044)
    mono(c,'github.com/moglearn/pronunciada',960,828,41,0x9cb7ff,ss(b,71.7,72.58),.5,-.036)
    mono(c,'integrations/pipecat-pronunciada',960,896,38,0xcdd0d9,ss(b,72.,72.8),.5,-.036)

def frame(t):
    b=t/BEAT
    a=fill(paper if b<60 else dark)
    c=canvas(a)
    if b<6:title(c,b)
    if 5.87<b<20:flow(c,b)
    if 19.35<b<40.25:recording(c,b)
    if 39.76<b<50.39:resultview(c,b)
    if 50.18<b<60:closeup(c,b)
    if 60<=b<70.14:logview(c,b)
    if b>=70:closing(c,b)
    return a
