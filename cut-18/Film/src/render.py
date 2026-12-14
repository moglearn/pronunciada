"""The launch film. All graphic elements are drawn at output resolution."""
from draw import *
from timecode import *
from sonic import headline, time_comparison, listen
from identity import scoreboard, matchup
from random import Random
import subprocess,sys,time

ivory=0xf8f8f5
black=0x131416
gray=0x696968
mute=0xd9d9d6
cobalt=0x164bff
white=0xffffff
ash=0x1b1b1e
lemon=0x8dadff
txt=0xf8f8f4
def card(c,s,y=540,size=102,col=black,op=1):
    text(c,s,960,y,size,col,op,ft=420,ls=-.048)
def reveal(c,b,s,parts,y=540,size=101,col=black):
    _,w,pos=typ(s,size,420,-.048)
    for i,(start,part) in enumerate(parts):
        x=960-w/2+pos[s.index(part)]
        q=expo(b,start,start+.47)
        text(c,part,x,y+(1-q)*size*.12,size,col,q,420,-.048,0)

def lockup(c,b,y,w,col,cl=0):
    # The three tiles snap into the brand's original vector outline
    h=w*1140/6677;d=w*350/6677
    if b>=1.82:
        logo(c,960,y,w,col);return
    q=move(b,.55,1.72)
    x=mix(960,960-w/2+d,q)
    for i,(u,v) in enumerate(((-1,-1.5),(0,-.5),(-1,.5))):
        p=expo(b,i*.136-.04,i*.136+.43)
        s=(1.75-.75*q)*(1+.08*m.sin(p*m.pi))
        rect(c,x+(u+.5-.5*p)*d*s,y+(v+.5-.5*p)*d*s,d*p*s+.11,d*p*s+.11,cross(cobalt if not cl else lemon,col,ss(b,.54,1.37)),p)
    if q:
        crop(c,x+d*1.57,y-h*.57,w*q,h*1.31)
        drawim(c,logo_img(col,w),x-d-(1-q)*w*.895,y-h*.46,w,h,ss(q,0,.53))
        c.restore()
def opening(c,b):
    if b<3:
        lockup(c,b,540,542,black)
    elif b<8.47:headline(c,b)
    else:matchup(c,b)
def question(c,b):
    reveal(c,b,'Can you hear what’s missing?',[(26.88,'Can you'),(27.43,'hear'),(27.96,'what’s missing?')],536,99)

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

# An audio file opens directly into its waveform. The word and sound annotations
# are data from the local package, aligned to the recording in en.json.
from recording import draw_wave, spectrum, thumbnail
def sheet(c,b,feed=False):
    # Physical folded corner, a small shadow, the file name and its selection.
    wall(c)
    q=move(b,33.32,35.24)
    down=max(tap(b,33),tap(b,33.32))
    trans(c,960,mix(489,363 if feed else 436,q),mix(1.-.052*down,10.15,q),0,0)
    if b>33-0.04:rect(c,-151,-162,302,330,0x14181c,(1-q)*.29,20)
    if q<.94:
        p=sk.Path()
        p.moveTo(-107,-111);p.quadTo(-107,-138,-78,-138);p.lineTo(40,-138)
        p.quadTo(46,-138,50,-134);p.lineTo(103,-81);p.quadTo(107,-77,107,-69)
        p.lineTo(107,111);p.quadTo(107,138,80,138);p.lineTo(-80,138)
        p.quadTo(-107,138,-107,111);p.close()
        for blur,y,alpha in [(12,11,.29),(2,3,.19)]:
            if q<.6:
                shader=ink(0x182444,alpha)
                shader.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
                c.save();c.translate(0,y);c.drawPath(p,shader);c.restore()
        c.drawPath(p,ink(cross(white,ivory,q)))
        if q<.41:
            p=sk.Path()
            p.moveTo(45,-136);p.lineTo(45,-94);p.quadTo(45,-77,62,-77);p.lineTo(105,-77);p.close()
            c.drawPath(p,ink(0xd7d9e1))
            text(c,'WAV',0,97,24,0x8c8f98,1,580,.024)
    else:rect(c,-110,-110,220,220,ivory)
    if q<.53:draw_wave(c,0,0,155,45-32*q,thumbnail,cobalt,1-ss(q,.15,.53))
    if b<33.96:
        if b>32.96:rect(c,-98,178,196,57,0x1860d7,1,9)
        else:text(c,'float.wav',0,208,39,black,.44,500,-.028)
        text(c,'float.wav',0,205.5,39,white,1,500,-.028)
    c.restore()
    if q>0:
        if q<.95:rect(c,0,0,W,H,ivory,ss(q,.16,.77))
        draw_wave(c,960,mix(489,363 if feed else 436,q),mix(155,735 if feed else 1475,q),mix(15,94 if feed else 138,q),spectrum,cross(cobalt,0xc4c6c6,q),ss(q,.24,.68))
    x,y=glide(b,[(30.88,1563,833),(31.21,1486,761),(32.28,1083,574),(32.78,1011,521),(33.41,1011,521),(34.12,1173,698)])
    ptr(c,x,y,3.16*(1+q),down,1-ss(b,33.34,33.9))

phrase=' '.join(w['text'] for w in english)
_,tw,places=typ(phrase,86,420,-.04)
runs=[]
for i,wd in enumerate(english):
    st=wd['text']
    j=sum(len(w['text'])+1 for w in english[:i])
    cx=960-tw/2+places[j]+width(st,86,420,-.04)/2+(i-3.5)*7.5
    runs.append((st,cx,wd['prob'],wd['start']))
# Original desktop interaction.
def wifi(c,x,y,size,col,off):
    c.save();c.translate(x,y);c.scale(size/30,size/30)
    for r in [20,14,8]:
        c.drawArc(sk.Rect.MakeXYWH(-r,10-r,2*r,2*r),-134,88,False,stroke(col,3.3,1 if not off else .63,False))
    spot(c,0,10,2.25,col)
    if off:
        line(c,-12,-11,11,11,0xff9a76,1,6,True)
        line(c,-12,-11,11,11,col,1,2.75,True)
    c.restore()
def menu(c,b):
    q=ss(b,65.29,65.65)
    off=b>65.45
    if b<66.91:
        # menu bar
        rect(c,0,0,1920,48,0xffb098,.64)
        text(c,'Terminal',69,24,20,black,1,580,-.03,0)
        text(c,'Shell     Edit     View     Window     Help',183,24,19,black,1,420,-.019,0)
        c.drawRoundRect(sk.Rect.MakeXYWH(1392,16,31,16),4,4,stroke(black,1.6,.82))
        rect(c,1394,18,22,12,black,.93,2);rect(c,1425,21,2.1,6,black,.76,1.2)
        rect(c,1444,4,54,40,black,gate(b,62.74,66.7,.16)*.15,7)
        wifi(c,1471,24,25.5,black,off)
        c.drawCircle(1523,22,7.75,stroke(black,2.14))
        line(c,1528,28,1534,34,black,1,2.45,True)
        for i in (0,1):
            rect(c,1560,14+i*11,21,8,black,.95,4)
            spot(c,1564.8+i*11.5,18+i*11,2.71,0xff986e)
        text(c,'9:41 AM',1610,24,19,black,1,500,-.006,0)
    if 62.74<=b<66.68:
        a=expo(b,62.74,63.07)*(1-ss(b,66.32,66.68))
        trans(c,1471,54,.72+.28*a)
        h=mix(191,118,q)
        window(c,1259,53,420,h,20,0xffefe5)
        rect(c,1259,53,420,h,0xff9660,.07)
        text(c,'Wi-Fi',1280,86,22,black,1,580,-.018,0)
        rect(c,1602,71,55,30,cross(0x1876ff,0xb6aeaa,q),1,16)
        spot(c,1642-q*25,87.3,13.6,0x403938,.21)
        spot(c,1642-q*25,86,13.05,white)
        line(c,1280,115,1658,115,black,.19,1)
        if q<.36:
            text(c,'Known Networks',1280,140,17,gray,1-q/.36,580,-.024,0)
            spot(c,1301,170,16,cobalt,1-q/.36)
            if q<.16:wifi(c,1301,170,19,white,False)
            text(c,'Studio',1331,170,19,black,1-q/.36,500,-.021,0)
        line(c,1280,194,1658,194,black,.16*(1-q),1)
        text(c,'Wi-Fi Settings…',1280,53+h-26,19,black,1,420,-.016,0)
        c.restore();c.restore()
    x,y=glide(b,[(61.82,1305,163),(62.59,1469,24),(63.11,1469,24),(63.81,1540,114),(64.84,1634,88),(65.6,1634,88),(66.99,1410,372)])
    ptr(c,x,y,1.26,max(tap(b,62.74),tap(b,65.3)),1-ss(b,66.18,66.94))

# A score is read directly from the aligned full recording. Reveal each
# probability at the onset of its word, just as in the language examples.
word_scores=[f"{w['prob']:.2f}" for w in english]
def word_score(c,idx,elapsed,x,y,fs,fade):
    start=english[idx]['start']
    if fade<=0 or elapsed<start:return
    u=expo(elapsed+.006,start,start+.105)
    color=0xdb432d if idx==7 else cobalt
    mono(c,word_scores[idx],x,y+fs*(.936+.054*(1-u)),fs*.395,color,fade*u,ls=-.048)

def word_color(i,elapsed):
    start=english[i]['start']
    return cross(0xbdbeba,black,ss(elapsed,start-.024,start+.022))

# One letter is foregrounded, then slides behind its baseline as the
# recording passes its expected position. The empty slot stays in frame.
def word_target(feed):
    return (540,465,283,-.041) if feed else (960,400,279.5,-.04)

def word_replay(c,b,feed=False):
    cx,cy,fs,tracking=word_target(feed)
    label=english[-1]['text']
    _,w,positions=typ(label,fs,420,tracking)
    light=ss(b,focus_letter-.115,focus_letter+.11)
    cut=ss(b,drop_letter-.20,drop_letter+.15)
    gap=ss(b,drop_letter-.16,drop_letter+.23)
    floor=cy+fs*.353
    left=cx-w/2
    for i,ch in enumerate(label):
        x=left+positions[i]
        if i==1:
            if cut<1:
                crop(c,x-4,cy-fs*.62,fs*.36,fs*.973)
                text(c,ch,x,cy+.731*fs*cut,fs,cross(black,cobalt,light),1,420,0,0)
                c.restore()
            if gap>0:
                length=fs*.36*gap
                rect(c,x+fs*.139-length/2,floor-fs*.021,length,fs*.044,cobalt,ss(gap,0,.51))
        else:
            text(c,ch,x+(-1 if i==0 else 1)*gap*fs*.081,cy,fs,black,1,420,0,0)
    # Finish listening before answering the question. No further motion in
    # the word itself, so the eye can stay on the same missing consonant.
    name=expo(b,answer-.016,answer+.42)
    text(c,'One missing L.',cx,(806 if feed else 699)+(1-name)*13,86 if feed else 76,black,name,500,-.044)
    read=expo(b,credit_beat-.024,credit_beat+.48)
    text(c,'Pronunciada catches it.',cx,(929 if feed else 801)+(1-read)*11,
         62,gray,read,420,-.038)

def spoken(c,b):
    if b>=47.21:
        word_replay(c,b)
        return
    cx,cy,sz,ls=word_target(False)
    elapsed=(b-en_take)*BEAT
    cursor=ramp((elapsed-.58)/2.06)
    q=move(b,45.36,47.21)
    wy=436
    ty=655
    if q<1:
        zoom=mix(1,sz/86,q)
        trans(c,mix(runs[-1][1],cx,q),mix(ty,cy,q),zoom,runs[-1][1],ty)
        fade=1-ss(q,.21,.80)
        draw_wave(c,960,wy,1475,138,spectrum,0xc4c6c6,fade,cursor)
        x=960+(cursor-.5)*1475
        a=gate(b,41.21,45.47,.19)*fade
        line(c,x,wy-169,x,wy+169,cobalt,a,2.7)
        for i,(word,wx,val,sec) in enumerate(runs[:-1]):
            col=word_color(i,elapsed)
            text(c,word,wx,ty,86,col,fade*ss(b,41.1+i*.018,41.54+i*.018),420,-.04)
            word_score(c,i,elapsed,wx,ty,86,fade*(1-ss(q,.012,.26)))
        c.restore()
    word_score(c,7,elapsed,mix(runs[-1][1],cx,q),mix(ty,cy,q),mix(86,sz,q),1-ss(q,.06,.38))
    text(c,'float',mix(runs[-1][1],cx,q),mix(ty,cy,q),mix(86,sz,q),word_color(7,elapsed),ss(b,41.24,41.68),420,ls)

def offline(c,b):
    if b<59.37:
        reveal(c,b,'All on a phone CPU.',[(54.85,'All'),(55.33,'on a'),(55.93,'phone CPU.')],532,110)
    elif b<63.89:
        n=b+2.63
        cx,cy,z=glide(n,[(62,1445,112,3.68),(63,1468,119,3.84),(65.9,1472,117,4.11),
             (66.54,1469,122,4.02)])
        cy=max(cy,540/z)
        trans(c,960,540,z,cx,cy);wall(c);menu(c,n);c.restore()
    else:
        reveal(c,b,'Completely offline.',[(63.79,'Completely'),(64.54,'offline.')],536,108)

def polyglot(c,b):
    reveal(c,b,'10 languages.',[(79.98,'10'),(80.42,'languages.')],470,112)
    reveal(c,b,'One 52 MB model.',[(81.07,'One'),(81.55,'52 MB'),(82.02,'model.')],605,112)
def adoption(c,b):
    if b<89.33:
        reveal(c,b,'And it’s open source.',[(84.9,'And it’s'),(85.59,'open'),(86.15,'source.')],531,112,txt)
        return
    if b<95.88:
        # Exact daily totals, 17 Nov to 12 Dec 2026, PyPI Stats with mirrors.
        series=np.cumsum([v['downloads'] for v in daily])
        u=ss(b,89.33,91.86)
        for i,row in enumerate(daily):
            p=expo(b,89.33+.068*i,90.16+.068*i)
            h=223*p*row['downloads']/max(z['downloads'] for z in daily)
            rect(c,960+51*(i-12.5)-19,397-h,38,h,0xeff0e9)
        k=int(25*u)
        val=int(series[k]+(series[min(25,k+1)]-series[k])*(25*u-k))
        label=(f'{val:,}' if val<11000 else '11,000+')
        text(c,label,960,566,185,txt,ss(b,89.36,89.85),500,-.065)
        text(c,"PyPI downloads",960,746,80,txt,ss(b,89.92,90.41),420,-.044)
        text(c,"in under a month",960,844,61,0xbdbdb9,ss(b,90.56,91.12),420,-.043)
        return
    ending(c,b)

def ending(c,b,feed=False):
    cx=540 if feed else 960
    cy=675 if feed else 540
    names=['Moglearn','Nihongo Go Academy','Phonimo']
    cues=[96.52,97.23,98.08]
    y0=1033 if feed else 907
    y1=cy-131
    y2=cy-77
    collapse=ss(b,102.26,103.53)
    join=move(b,105.52,106.45)
    if b<102.94:
        end=1-ss(b,102.16,102.83)
        text(c,'Already live in 3 apps',cx,cy-281,65,0xbfbfbd,ss(b,95.86,96.57)*end,420,-.042)
        for i,(name,t) in enumerate(zip(names,cues)):
            p=expo(b,t,t+.78)
            text(c,name,cx,cy-69+i*140+(1-p)*44,94 if feed else 108,txt,p*end,500,-.05)
    if 102.94<=b<105.99:
        q=expo(b,102.94,103.69)
        text(c,'Add it to yours.',cx,cy+45+24*(1-q),108,txt,q*(1-ss(b,105.47,105.96)),420,-.048)
    if b<106.47:
        for i,(u,v) in enumerate([(-.5,-1),(.5,0),(-.5,1)]):
            t=cues[i]+.095
            a=expo(b,t,t+.51)
            progress=ss(b,102.26+i*.064,103.36+i*.064)
            side=a*mix(mix(26,34,progress),71.3,join)
            px=cx+mix(43*(i-1),side*u,progress)
            py=mix(mix(y0+15*(1-a),y1,progress),y2,join)+v*side*progress
            rect(c,px-side/2,py-side/2,side,side,lemon,a)
        return
    if feed:trans(c,cx,cy,1,960,540)
    lockup(c,.52+(b-106.47)*1.05,463,777,txt,1)
    text(c,'by moglearn_',960,637,50,0xcbcbc8,ss(b,107.16,107.88),460,-.041)
    text(c,'github.com/moglearn/pronunciada',960,910,49,txt,ss(b,107.64,108.38),420,-.021)
    if feed:c.restore()

def frame(t):
    b=t/BEAT
    a=fill(ivory if b<85 else black);c=canvas(a)
    if b<17.10:opening(c,b)
    elif b<33:scoreboard(c,b)
    elif b<37:question(c,b-6)
    elif b<41.24:sheet(c,b-6)
    elif b<55:spoken(c,b)
    elif b<67:offline(c,b)
    elif b<74.02:time_comparison(c,b)
    elif b<80.02:listen(c,b)
    elif b<85:polyglot(c,b)
    else:adoption(c,b)
    return a
