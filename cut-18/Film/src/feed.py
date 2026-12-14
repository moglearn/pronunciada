"""4:5 layout for the LinkedIn feed. Shares the 16:9 score and shot timings."""
from render import *
def center(c,fn,b,z=1,y=675):
    trans(c,540,y,z,960,540)
    fn(c,b)
    c.restore()
def linewords(c,b,s,parts,y,sz,col=black):
    c.save();c.translate(-420,0)
    reveal(c,b,s,parts,y,sz,col)
    c.restore()
def speech(c,b):
    if b>=47.21:
        word_replay(c,b,True)
        return
    cx,cy,sz,ls=word_target(True)
    q=move(b,45.36,47.21)
    elapsed=(b-en_take)*BEAT
    progress=ramp((elapsed-.58)/2.06)
    fade=1-ss(q,.21,.82)
    if q<1:
        draw_wave(c,540,451-720*q,926+462*q,118+122*q,spectrum,0xc4c6c6,1-ss(q,.05,.29),progress)
        x=540+(progress-.5)*926
        line(c,x,303,x,599,cobalt,gate(b,41.21,45.47,.19)*fade,2.5)
    idx=0
    for j,s in enumerate(['It was a beautiful','day for a float']):
        _,w,p=typ(s,106,420,-.041)
        offset=0
        anchor=540+w/2-width('float',106,420,-.041)/2+1.5*9
        for pos,word in enumerate(s.split()):
            start=540-w/2+p[offset]+width(word,106,420,-.041)/2+(pos-1.5)*9
            offset+=len(word)+1
            y=704+j*199
            if idx==7:
                xf=start;yf=y
            elif q<1:
                wx=mix(anchor,540,q)+(start-anchor)*(1+177*q/106)
                wy=mix(903,cy,q)+(y-903)*(1+177*q/106)
                col=word_color(idx,elapsed)
                text(c,word,wx,wy,106+177*q,col,fade*ss(b,41.1+idx*.017,41.54+idx*.017),420,-.041)
                word_score(c,idx,elapsed,wx,wy,106+177*q,fade*(1-ss(q,.012,.26)))
            idx+=1
    word_score(c,7,elapsed,mix(xf,cx,q),mix(yf,cy,q),mix(106,sz,q),1-ss(q,.06,.38))
    text(c,'float',mix(xf,cx,q),mix(yf,cy,q),mix(106,sz,q),word_color(7,elapsed),ss(b,41.24,41.68),420,ls)

def frame(t):
    b=t/BEAT
    a=np.empty((1350,1080,4),np.uint8)
    a.view('u4')[:]=int.from_bytes(bytes([*rgb(ivory if b<85 else black),255]),'little')
    c=canvas(a)
    if b<3:center(c,opening,b,1.15)
    elif b<8.47:headline(c,b,True)
    elif b<17.10:matchup(c,b,True)
    elif b<33:scoreboard(c,b,True)
    elif b<37:
        linewords(c,b,'Can you hear',[(32.88,'Can you'),(33.43,'hear')],612,110)
        linewords(c,b,'what’s missing?',[(33.96,'what’s missing?')],745,110)
    elif b<41.24:
        trans(c,540,675,1.26,960,540)
        sheet(c,b-6,True);c.restore()
    elif b<55:speech(c,b)
    elif b<59.37:
        linewords(c,b,'All on a',[(54.85,'All'),(55.33,'on a')],610,126)
        linewords(c,b,'phone CPU.',[(55.93,'phone CPU.')],759,126)
    elif b<63.89:
        n=b+2.63
        z=2.08+ss(n,62.13,65.58)*.205
        trans(c,540,0,z,1470,0)
        wall(c);menu(c,n);c.restore()
    elif b<67:center(c,offline,b,.924)
    elif b<74.02:time_comparison(c,b,True)
    elif b<80.02:listen(c,b,True)
    elif b<85:center(c,polyglot,b,1.014)
    elif b<89.33:center(c,adoption,b,.864)
    elif b<95.88:
        # Narrower daily bars, with the number left at full type size.
        crop(c,0,0,1080,534);center(c,adoption,b,.713,580);c.restore()
        crop(c,0,534,1080,800);center(c,adoption,b,1.03,680);c.restore()
    else:ending(c,b,True)
    return a
