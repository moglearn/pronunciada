"""Six head-to-head matchups on a single flat page."""
from draw import *
from marks import draw_azure, vector
from timecode import *
from victory import products, WINS

ivory=0xf8f8f5
black=0x131416
gray=0x696968
cobalt=0x164bff
white=0xffffff
sky=0xd8e5ff
positive=WINS
level=sum(t for _,_,t in rivals)
n=positive+level

@lru_cache(1)
def azure_asset():
    a=vector('Microsoft_Azure.svg',900)
    grid_w=18
    px=cv2.resize(a,(grid_w,grid_w),interpolation=cv2.INTER_AREA).astype(float)
    pix=sorted([(px[j,i,3],i,j) for j in range(grid_w) for i in range(grid_w)],reverse=True)[:n]
    pixels=[]
    for alpha,i,j in pix:
        r,g,b=np.clip(np.rint(px[j,i,:3]*255/max(alpha,1)),0,255).astype(int)
        pixels.append((i+.5-grid_w/2,j+.5-grid_w/2,int((r<<16)|(g<<8)|b)))
    return grid_w,pixels

def rising_azure(c,b,x,y,l):
    if b<9.94:return
    wid,pixels=azure_asset()
    scale=l/wid
    clear=ss(b,10.63,11.16)
    if clear<1:
        for i,(cx,cy,k) in enumerate(pixels):
            t=10.03+(.54*cx+.46*cy+8)*.042+.077*m.sin(8.65*i)
            a=expo(b,t,t+.60)
            h=scale*(.87+.13*clear)*a
            rect(c,x+scale*cx-h/2,y+scale*cy-h/2+26*(1-a),h,h,k,a*(1-ss(clear,.05,1)))
    if clear>0:draw_azure(c,x,y,l*.89,ss(clear,0,1))

# The five product rows share one entry for both OpenPronounce models.
def matchup(c,b,mobile=False):
    q=move(b,9.37,10.99)
    show=1-ss(b,17.10,17.50)
    p=expo(b,8.39,9.16)
    settle=move(b,12.04,13.34)
    if mobile:
        x=540;y=582-375*q;ly=y+148
        ax,ay,vy,my=540,1037,553,1149
        zy=806-14*settle
    else:
        x=960-q*466;y=438-31*settle;ly=674-43*settle
        ax,ay,vy,my=1412,ly,ly,ly+114
        zy=407-28*settle
    mark(c,x,y,97 if mobile else 102,cobalt,show,ramp(b,8.41,9.24))
    text(c,'Our 52 MB model',x,ly+(1-p)*22,77,black,p*show,500,-.048)
    text(c,'vs.',540 if mobile else 953,vy,59,gray,ss(b,10.04,10.62)*show,420,-.043)
    if b<17.10:
        rising_azure(c,b,ax,zy,mix(377,333,settle))
    else:
        # Resolve the Azure mark into the same 163 cells used in the chart.
        t=ss(b,17.10,17.50)
        draw_azure(c,ax,zy,333*.89,1-t)
        for dx,dy,col in azure_asset()[1]:
            x0=ax+dx*pitch
            y0=zy+dy*pitch
            s=pitch*(1-.115*t)
            rect(c,x0-s/2,y0-s/2,s,s,col,t)
    text(c,'Microsoft Azure',ax,ay,77,black,ss(b,10.49,11.16)*show,500,-.048)
    # Three words of the offline line and one reply on the four plucked notes.
    title='Pronunciada runs offline'
    size=50
    _,w,positions=typ(title,size,420,-.035)
    for i,word in enumerate(title.split()):
        start=[12.80,13.07,13.33][i]
        a=expo(b,start,start+.53)
        text(c,word,x-w/2+positions[title.index(word)],(450 if mobile else my)+(1-a)*21,size,gray,a*show,420,-.035,0)
    a=expo(b,13.61,14.22)
    text(c,'and 4 more providers',ax,my+(1-a)*23,size,gray,a*show,420,-.035)


# The intro and chart use the same 163 pixels. Keep the order of the
# original result sheet, combining both OpenPronounce runs into one bar.
order=['Microsoft Azure','OpenPronounce','Chivox','TonePerfect','Lingolix']
benchmarks=sorted(products,key=lambda row:order.index(row[0]))
pitch=333/azure_asset()[0]

# The final score is built from the same 119 tiles as the chart.
digits={
'1':["..##",".###",".###","..##","..##","..##","..##","..##","..##"],
'9':[".####.","######","##..##","##..##","..####","....##","....##","##..##",".####."],
'–':[".....",".....",".....",".....","#####",".....",".....",".....","....."],
'0':[".####.","######","##..##","##..##","##..##","##..##","##..##","######",".####."]}
def layout():
    pts=[];xo=0
    for ch in '119–0':
        rows=digits[ch]
        for j,r in enumerate(rows):
            for i,v in enumerate(r):
                if v=='#':pts.append((xo+i,j))
        xo+=len(r)+1
    return [(960+(x-(xo-2)/2)*39,478+(y-4)*39) for x,y in pts]
goals=layout()
def chartlayout():
    rnd=Random(23);grid=[];other=[]
    for i,(s,w,h) in enumerate(benchmarks):
        for j in range(w+h):
            x=613+j*10.5;y=406+i*105
            (grid if j<w else other).append((x,y,i,j,rnd.random()))
    grid.sort(key=lambda p:p[0]*.65+.57*p[1]+p[4]*150)
    tg=sorted(goals,key=lambda p:p[0]*.65+.57*p[1]+rnd.random()*125)
    contenders=sorted([(g,tg[k]) for k,g in enumerate(grid)]+[(g,None) for g in other],key=lambda p:p[0][0]+p[0][1]*.72)
    cells=sorted(azure_asset()[1],key=lambda p:p[0]+p[1]*.72+rnd.uniform(-1.3,1.3))
    assert len(cells)==len(contenders)==n and len(grid)==len(goals)==WINS
    return [(g,q,cell) for (g,q),cell in zip(contenders,cells)]
tiles=chartlayout()
def chart(c,b):
    leave=ss(b,19.52,20.47)
    if b<20.47:
        heading=ss(b,11.26,11.99)*(1-leave)
        text(c,'Who graded pronunciation most accurately?',206,161,67,black,heading,500,-.053,0)
        text(c,'163 tests on real learner speech',209,244,39,gray,heading,420,-.028,0)
        for x,col,label in [(1059,cobalt,'Pronunciada wins'),(1417,0xcacac8,'No clear winner')]:
            rect(c,x,232,23,23,col,heading)
            text(c,label,x+36,243,32,black,heading,420,-.028,0)
        for i,(s,w,h) in enumerate(benchmarks):
            a=11.42+i*.335;ay=406+i*105
            op=ss(b,a,a+.54)*(1-leave)
            text(c,s,210,ay,39,black,op,420,-.024,0)
            text(c,f'{w} of {w+h}',1711,ay,38,black,ss(b,12.93+i*.15,13.44+i*.15)*(1-leave),500,-.028,1)
        text(c,'pronunciada.dev/benchmarks',209,956,29,gray,ss(b,13.08,13.91)*(1-leave),420,-.022,0)
    for (x,y,i,j,v),to,cell in tiles:
        a=1;size=9.04
        clr=black
        if to==None:
            clr=0xcececc
            a*=1-ss(b,19.42+v*.33,20.6+v*.21)
            y+=60*(1-a)
        else:
            t=19.3+.53*v+.09*i+.005*j
            u=ss(b,t,t+1.68)
            z=u*(1-u)*4
            x=mix(x,to[0],u)+z*(v-.5)*185
            y=mix(y,to[1],u)-z*(146+70*m.cos((i+j)*1.42))
            size=mix(size,35.8,u)
            clr=cobalt
        if b<14.48:
            px=1412+pitch*cell[0]
            py=379+pitch*cell[1]
            t=11.0+v*.41+i*.074+j*.0045
            q=ss(b,t,t+1.84)
            x=mix(px,x,q)+m.sin(q*m.pi)*(2*v-1)*108
            y=mix(py,y,q)+m.sin(q*m.pi)*(130+100*m.sin(j*.64))
            clr=cross(cell[2],clr,ss(q,.16,.95));size=mix(pitch*.885,size,q)
        size*=a
        rect(c,x-size*.5,y-size*.5,size,size,clr,a)
    if b>21:
        text(c,'119 wins. Zero losses.',960,779,77,black,ss(b,21.27,21.97),500,-.051)
        text(c,'44 tests showed no significant difference.',960,876,43,gray,ss(b,21.87,22.45),420,-.027)

def grid(c,b):
    leave=1-ss(b,26.02,26.97)
    if b<26.98:
        a=ss(b,17.63,18.34)*leave
        for j,s in enumerate(['Who graded pronunciation','most accurately?']):
            text(c,s,87,150+88*j,78,black,a,500,-.049,0)
        text(c,'163 tests on real learner speech',90,334,44,gray,a,420,-.034,0)
        for x,col,label in [(90,cobalt,'Pronunciada wins'),(499,0xd1d1ce,'No clear winner')]:
            rect(c,x,419,25,25,col,a)
            text(c,label,x+37,430,36,black,a,420,-.021,0)
        for i,(s,w,h) in enumerate(benchmarks):
            a=ss(b,18.68+.34*i,19.6+.34*i)*leave
            text(c,s,90,548+i*138,46,black,a,420,-.029,0)
            text(c,f'{w} of {w+h}',986,548+i*138,43,black,a,500,-.028,1)
        text(c,'pronunciada.dev/benchmarks',90,1259,33,gray,ss(b,20.05,20.68)*leave,420,-.018,0)
    for (x,y,i,j,v),to,cell in tiles:
        x=95+j*10.52;y=608+i*138
        size=9.18
        start=17.52+i*.077+v*.43+j*.004
        a=1
        k=ss(b,start,start+2.21)
        px=540+pitch*cell[0]
        py=792+pitch*cell[1]
        x=mix(px,x,k)+m.sin(k*m.pi)*84*(v-.5)
        y=mix(py,y,k)+m.sin(k*m.pi)*124
        size=mix(pitch*.885,size,k)
        col=cross(cell[2],0xd1d1ce if not to else cobalt,ss(k,.21,.99))
        if to:
            start=25.8+.53*v+.09*i+.005*j
            q=ss(b,start,start+1.68);boom=4*q*(1-q)
            x=mix(x,540+(to[0]-980)*.878,q)+(v-.5)*151*boom
            y=mix(y,542+(to[1]-478)*.878,q)-(151+89*m.cos((i+j)*1.42))*boom
            size=mix(size,31.32,q)
        else:
            a=1-ss(b,25.92+v*.33,27.1+v*.21)
            y+=80*(1-a)
        rect(c,x-size/2,y-size/2,size,size,col,a)
    if b>27.5:
        text(c,'119 wins. Zero losses.',540,849,76,black,ss(b,27.77,28.47),500,-.051)
        text(c,'44 tests showed no significant difference.',540,950,42,gray,ss(b,28.37,28.95),420,-.027)

def scoreboard(c,b,mobile=False):
    if b<17.50:matchup(c,b,mobile)
    elif mobile:grid(c,b)
    else:chart(c,b-6.5)
