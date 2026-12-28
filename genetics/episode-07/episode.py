"""Episode 7: AI reads the book (sequencing, reference genome, AlphaFold, DNA language models, AI agents, testing)."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','common'))
from kit import *
from creatures import animal
import rooms,sets
from rooms import FL,BRASS,CREAM,HONEY,C_
from mini import torus,lathe,blocks
NONE=np.zeros((0,13),np.float32)
RD=rgb('ff4a5a');GRN=rgb('46d98c');TINTS=('8fb8ff','ffd38a','ff9fc0','9fe8c8','c9a8ff')
CONF=[rgb('1f5ae0'),rgb('5cc8f2'),rgb('ffd93b'),rgb('ff8438')]
HEXB={'A':(70,205,130),'T':(255,105,150),'C':(80,170,255),'G':(255,205,80)}
# ---------- props ----------
def conf(i,soft=(.36,.5)):
    n=260;f=np.linspace(0,1,n);d=np.minimum(np.abs(f-np.mean(soft))/((soft[1]-soft[0])/2),3);d=np.where(d<1,0,d-1);e=np.minimum(f,1-f)/.05;v=np.clip(np.minimum(d*1.5,e),0,1)
    return np.array([CONF[3 if a<.3 else 2 if a<.6 else 1 if a<.9 else 0] for a in v])
def _rbox(c,b,r):
    c=np.array(c,np.float32);b=np.array(b,np.float32)-r
    def f(p):q=np.abs(p-c)-b;return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
    return f,c-b-r,c+b+r
@lru_cache(None)
def _bot(col):
    """helper program drawn as a small rounded machine with a dark screen"""
    w=rgb('dfe6f7');q=rgb(col)
    return np.concatenate([shapes.mesh([(_rbox((0,.32,0),(.92,.68,.6),.34),w,.01),(shapes.cone((0,-.45,0),(0,-.75,0),.55,.36),q,.1),(shapes.cone((-1.0,.32,0),(1.0,.32,0),.26,.26),q,.03),(shapes.cone((0,.95,0),(0,1.3,0),.06,.05),w,.03)],.045,.07,None,.45),
        shapes.mesh([(_rbox((0,.32,.5),(.7,.46,.16),.14),rgb('0c1430'),.01)],.04,.1,None,.6),sph([0,1.38,0],.13,q,1.0)])
def _icon(role,u):
    """what each helper holds: a list, a protein, code, a magnifying glass"""
    if role=='leader':
        o=[slab((0,0,0),(1.0,1.3,.08),rgb('f2ead6'),em=.2),slab((0,.68,.05),(.42,.14,.1),rgb('8a93b8'))]
        for i in range(3):o+=[cap([-.12,.35-.35*i,.07],[.36,.35-.35*i,.07],.035,rgb('5a6488'),.1),sph([-.32,.35-.35*i,.07],.075,GRN,.7)]
        return np.concatenate(o)
    if role=='biologist':return ribbon(6,(0,0,0),.33,u*.6,rgb('5fe0b0'))
    if role=='programmer':
        o=[slab((0,0,0),(1.5,1.05,.08),rgb('0c1430'),em=.15,gloss=.4),slab((0,-.6,.3),(1.6,.07,.7),rgb('8a93b8'))]
        for i,(a,b) in enumerate(((-.6,.1),(-.4,.5),(-.4,.2),(-.6,-.1))):o.append(cap([a,.33-.22*i,.07],[b,.33-.22*i,.07],.04,(ICE,GRN,GOLD,ICE)[i],.8))
        return np.concatenate(o)
    a=np.linspace(0,2*np.pi,40);return np.concatenate([tube(np.stack([.48*np.cos(a),.48*np.sin(a)+.15,0*a],1),.085,GOLD,.3),memb([0,.15,0],.46,rgb('bfe6ff'),.3),cap([.36,-.23,0],[.75,-.72,0],.11,rgb('8a5a3a'),.1)])
def agent(pos,s=1.,col='7ad0ff',u=0.,role=None):
    """helper program: a rounded machine that hovers, with two lights for eyes and the tool of its role"""
    bl=.12 if np.sin(u*1.1+pos[0]*3)<.985 else .03;x=.08*np.sin(u*.8+pos[0]);o=[_bot(col)]+[cap([sx*.27+x,.32-bl,.68],[sx*.27+x,.32+bl,.68],.085,ICE,1.1) for sx in (-1,1)]
    if role:o.append(place(_icon(role,u),(1.35,-.35,.55),.8,rot('y',-.2)))
    return place(np.concatenate(o),np.array(pos,float)+[0,.09*np.sin(u*1.7+pos[0]),0],s,rot('y',.18*np.sin(u*.6+pos[0]))@rot('x',.06))
@lru_cache(None)
def _glass():
    a=np.linspace(0,2*np.pi,40);b=np.linspace(np.pi,2*np.pi,20);q=rgb('cfe6ff')
    side=np.concatenate([[[-.5,1.6,0]],np.stack([.5*np.cos(b),-1.1+.5*np.sin(b),0*b],1),[[.5,1.6,0]]])
    return np.concatenate([tube(side,.045,q,.35),tube(np.stack([.54*np.cos(a),1.6+.13*np.sin(a),.2*np.sin(a)],1),.06,q,.4)])
def test_tubes(pos,n,good,k,u,s=1.):
    """rack of test tubes, one designed protein in each; the good ones light up by k"""
    o=[slab((0,.55,-.35),(n*1.55+.4,.2,.5),rgb('8a5a3a')),slab((0,-1.75,-.2),(n*1.55+.4,.24,.9),rgb('7a4a2e'))]+[slab((sx*(n*1.55+.4)/2,-.6,-.3),(.2,2.6,.6),rgb('7a4a2e')) for sx in (-1,1)]
    for i in range(n):
        x=(i-(n-1)/2)*1.55;g=i in good;o+=[place(_glass(),(x,0,.2)),ribbon(6+i,(x,-.75,.1),.27,u*.5+i,lerp(rgb('8a93c8'),rgb('46d98c'),k) if g else rgb('8a93c8'))]
        if g:o.append(glow([x,-.75,.3],1.1,GRN,.7*k+.001))
    return place(np.concatenate(o),pos,s)
@lru_cache(None)
def _bust():
    """head and shoulders, centred"""
    P=person(0,'woman','ff9fc0',1.,-3.45,skin='tan',hair='dark',style='bob',detail=0);k=(P[:,2].reshape(-1,3).min(1)>-.75).repeat(3);return P[k]
def strip(s,x,y,al=1.,size=46,line=None,hot=()):
    """paper strip with letters; x is the centre of the first letter"""
    w=size*1.12;o=[box(x+(len(s)-1)*w/2,y,len(s)*w+16,size*1.5,(240,234,218,255),al,8,line,5)]
    return o+[T(l,x+i*w,y,size,(200,30,50) if i in hot else tuple(int(v*.62) for v in HEXB[l]),al,'ExtraBold',True) for i,l in enumerate(s)]
SEQ_='ATGGCTTTTGAAACTGCCATCAGG'
def screen(x,y,w,h,al=1.):return [box(x,y,w,h,(12,20,44,235),al,22,(110,150,235,255),4)]
def stood(x,kind,tint,s,fl=FL,z=0.,**o):return person(x,kind,tint,s,fl+.565*s+.02,z,**o)
def risers(n,h,dp,z0,w=26.):
    """wooden steps, so that a crowd can be seen row behind row"""
    return np.concatenate([mat(blocks([(0,FL+j*h/2,z0-j*dp)],[(w,j*h,dp)],HONEY*(.55+.07*j),.05,gloss=.4),'wood') for j in range(1,n)])
@lru_cache(None)
def _hourglass():
    w=HONEY*.8;o=[mat(lathe([(0,y-.1),(.8,y-.1),(.84,y),(.8,y+.1),(0,y+.1)],w,(0,0,0),36,gloss=.6),'wood') for y in (-1.5,1.5)]
    for k in range(3):a=k*2.1+.5;o.append(mat(cap([.68*np.cos(a),-1.45,.68*np.sin(a)],[.68*np.cos(a),1.45,.68*np.sin(a)],.055,w,.03),'wood'))
    return np.concatenate(o)
def hourglass(pos,u,f,s=1.,ang=0.):
    """f: share of the sand that has run through"""
    pr=[(.56,-1.38),(.6,-1.0),(.42,-.45),(.07,0),(.42,.45),(.6,1.0),(.56,1.38)];y=np.linspace(-1.38,1.38,30);r=np.interp(y,[q[1] for q in pr],[q[0] for q in pr]);o=[_hourglass()]
    for k in range(12):a=k*np.pi/6;o.append(cap(np.stack([r*np.cos(a),y,r*np.sin(a)],1)[:-1],np.stack([r*np.cos(a),y,r*np.sin(a)],1)[1:],.014,rgb('dff0ff'),.25))
    q=C_('e8b85a');yt=lerp(1.0,.06,f);yb=lerp(-1.36,-.5,f);R_=lambda v:np.interp(v,[z[1] for z in pr],[z[0] for z in pr])*.92
    ys=np.linspace(.03,yt,6);o.append(lathe([(R_(v),v) for v in ys]+[(.01,yt-.02)],q,(0,0,0),30,em=.12));yy=np.linspace(-1.37,yb,6);o.append(lathe([(R_(v)*(1-.55*(k/5)**3),v) for k,v in enumerate(yy)]+[(.01,yb+.12)],q,(0,0,0),30,em=.12))
    if 0<f<1:o.append(cap([0,.05,0],[0,yb,0],.025,q,.3))
    return place(np.concatenate(o),pos,s,rot('z',ang))
def lens(pos,s=1.,col=None,al=.4,soft=False):
    """brass reading lens; a soft one is dull and cloudy"""
    c=BRASS if col is None else col;o=[mat(torus((0,0,0),1.5,.17,c,n=70,k=12,gloss=.9),'paint'),cap([1.08,-1.08,0],[2.5,-2.5,0],.19,WD_,.05),glow([0,0,-.1],1.9,rgb('ffd9a0') if soft else rgb('9fe0ff'),al)]
    if soft:o.append(memb([0,0,0],1.42,rgb('f4e6d0'),.42,[[1,2,1]]))
    return place(np.concatenate(o),pos,s)
WD_=rgb('7a4a2e')
@lru_cache(None)
def _vials():
    """a wooden tray with exactly 92 small vials: 4 rows of 23"""
    o=[mat(blocks([(0,-.12,0)],[(11.6,.24,3.0)],HONEY*.8,.06,gloss=.5),'wood')];q=rgb('9fb4d8')
    for j in range(4):
        for i in range(23):x,z=(i-11)*.485,(j-1.5)*.68;o+=[cap([x,.05,z],[x,.62,z],.15,q,.06),sph([x,.8,z],.13,CREAM*.8,.05)]
    return np.concatenate(o)
VG_=((6,1),(16,2))
def vials(pos,k,s=1.,ang=.42):
    o=[_vials()]
    for i,j in VG_:x,z=(i-11)*.485,(j-1.5)*.68;o+=[cap([x,.05,z],[x,.64,z],.165,GRN,.15+.9*k),glow([x,.5,z+.2],.75,GRN,.75*k+.001)]
    return place(np.concatenate(o),pos,s,rot('x',ang))
# ---------- scenes ----------
def s_open(u,d,t,c):
    o=c('If you read one');pb=c('And that is one');fi=c('To find what');sb=c('So people built');td=c('Today we ask')
    room,light=sets.library(u,False,False);P=[room,lamp((-4,3,6),rgb('ffc58a')*1.5,9.),lamp((4,3,6),rgb('ffc58a')*1.3,9.),dust(t)];lab=[];g=K(u,sb,2.)
    P+=[rooms.stand(0,-1.25,1.5,1.25,-4.),place(open_book(hl=(1,3,8)),(0,.35,1.6),.92,rot('x',-.1))]
    k=(u*1.0)%1;row=int(u)%22
    if u<fi:P.append(glow([(-1.85 if row<11 else .35)+k*1.5,1.45-(row%11)*.21,2.4],.32,GOLD,1.2))
    if u<sb+.5:
        q=1-K(u,sb-.4,.8);P+=[rooms.stand(-4.6,-1.6,2.6,.9,-4.),hourglass((-4.6,-.2,2.6),u,(u/9.)%1,.9*q+.001),rooms.stand(4.6,-1.6,2.6,.9,-4.)]
        b=K(u,o+1.,5.5);h=lerp(1.5,.25,b);P+=[cap([4.6,-1.55,2.6],[4.6,-1.55+h,2.6],.24,CREAM,.1),sph([4.6,-1.4+h+.12,2.6],.12,rgb('ffd98a'),1.2),glow([4.6,-1.3+h+.1,2.7],.7+.05*np.sin(u*9),rgb('ffb84a'),.9),lamp((4.6,-.6+h,3.4),rgb('ffb060')*1.2,5.)]
        lab+=[T('%d years'%int(95*b),*rooms.px((4.6,-2.35,2.6),(np.sin(u*.12)*.9,.7,17),(0,.3,0)),52,GLD,A(u,o+.6,.5,sb-.3))]
    if fi<=u<sb+1.2:
        for m in range(10):
            a=A(u,fi+.18*m);x=(-1 if m%2 else 1)*(3.0+1.75*(m//2));y=1.9+.9*np.sin(m*1.9);P.append(place(open_book(('7a4bd0','2f8f86','b0486a','3a62c8','c98a3a')[m%5],m),(x,y+.12*np.sin(u+m),-1.5),.42*a*(1-K(u,sb+.2,.8))+.001,rot('y',-.35*np.sign(x))));P.append(glow([x,y,-2.2],1.2,GOLD,.18*a*(1-K(u,sb+.2,.8))))
    if g>0:
        k2=K(u,td+1.6,1.2);P.append(lens((lerp(12,-1.15 if u>td else 3.6,g) if u<td else lerp(3.6,-1.3,K(u,td,1.2)),1.0,4.),1.,None,.45));lab+=[T('can read',*rooms.px((-1.3,-1.3,4.),(np.sin(u*.12)*.9,.7,17),(0,.3,0)),46,MINT,A(u,td+1.2))]
        if k2>0:P.append(lens((lerp(12,3.0,k2),1.0,4.),1.,BRASS*.55,.3,True));lab+=[T('only guesses',*rooms.px((3.0,-1.3,4.),(np.sin(u*.12)*.9,.7,17),(0,.3,0)),46,ROSE,A(u,td+2.4))]
        lab+=[L('Episode 7',205,td+.6,u,44,SOFT)]
    lab+=heads(u,c,('Three billion','3,000,000,000 letters',66,GLD),('If you read','one letter a second, day and night',56),('And that is','and that is one book'),('To find what','thousands of books to compare'),('So people','a new kind of reader',60,MINT),('Today we ask','AI READS THE BOOK',96))
    return rooms.frame(P,(NONE,light),[np.sin(u*.12)*.9,.7,17],[0,.3,0],ap=2.0,bloom=.2,lab=lab)
def s_shred(u,d,t,c):
    P=[dust(t)];lab=[];sq=c('This is called seq');im=c('You might');mo=c('Most of them');tr=c('They take many');rd=c('The machine reads');ov=c('Then a computer');th=c('This one ends');so=c('So they belong');st=c('Strip by strip');asm=c('That is called ass')
    if u<tr:
        P.append(place(open_book(),(0,.0,0),2.1))
        if u>im and u<mo+.5:k=((u-im)*.5)%1;P.append(glow([-4.1+8.2*k,2.7-int((u-im)*.5)*.46,1.6],.45,GOLD,1.2))
        if u>mo:lab+=[seg(560,330,1360,760,(255,90,110,235),16,A(u,mo)),seg(560,760,1360,330,(255,90,110,235),16,A(u,mo))]
    elif u<ov:
        r=np.random.default_rng(2);k=K(u,tr+.6,1.5);g=K(u,tr+2.0,2.0)
        if g>0:
            for i in range(26):
                n=r.integers(5,8);s=''.join('ATCG'[r.integers(4)] for _ in range(n));x0,y0=190+(i%5)*340+r.integers(-20,20),240+(i//5)*105+r.integers(-10,10)
                rdg=np.exp(-(((u-rd)*1.1-i*.09)/.25)**2) if u>rd else 0
                if i<25:lab+=strip(s,x0,y0,g,32,(255,214,110,255) if rdg>.3 else None)
        lab+=[T('millions of strips, read at the same time',W/2,890,46,GLD,A(u,rd+.6))]
    else:
        O=((0,9),(6,9),(12,9),(15,9));y=(320,450,580,710);w=52*1.12;x0=W/2-(24-1)*w/2;r=np.random.default_rng(8);sc=((-60,40),(300,-30),(-320,30),(120,-20))
        for i,((a,n),yy) in enumerate(zip(O,y)):
            k=K(u,ov+.6+(1.0*i if i<2 else 0)+(st-ov if i>1 else 0),1.4);on=th<u and i<2;h=tuple(range(6,9)) if i==0 else tuple(range(0,3)) if i==1 else ()
            lab+=strip(SEQ_[a:a+n],x0+a*w+sc[i][0]*(1-k),yy+sc[i][1]*(1-k),A(u,ov+.2*i),52,(120,235,170,255) if on and u<st+1 else None,h if on and u<st+1 else ())
        if u>th:lab.append(box(x0+7*w,385,3*w+30,240,(120,235,170,46),A(u,th,.5,st+1),16,(120,235,170,255),5))
        if u>st:lab+=strip(SEQ_,x0,840,A(u,st+1.6),52,(255,214,110,255))
    H=(('First, the','from DNA to a computer'),('This is called seq','SEQUENCING',88,GLD),('You might','read from start to end?'),('Most of them','most machines cannot'),('So they use','so they use a trick'),('They take many','many copies, torn into strips'),('The machine reads','read every strip'),('Then a computer','look for overlaps'),('This one ends','same ending, same beginning'),('So they belong','so they belong together',58,MINT),('Strip by strip','piece by piece, the text returns'),('That is called ass','ASSEMBLY',88,GLD));lab+=heads(u,c,*H)
    if u<tr+2.0:
        m=1.-.45*K(u,tr+.2,1.2);P=[P[0],rooms.table(-8.6,8.6,-2.3,1.,None,3.)]
        if u<tr+.2:P.append(place(open_book(),(0,.25,1.),1.35,rot('x',-.12)))
        else:
            for b in range(3):k=K(u,tr+.2+.25*b,.7);P.append(place(open_book(('7a4bd0','2f8f86','b0486a')[b],b),((b-1)*5.2,-.55,1.),.95*k+.001,rot('x',-.12)))
        if im<u<mo+.5:k=((u-im)*.5)%1;P.append(glow([-2.7+5.4*k,1.95-int((u-im)*.5)*.3,2.2],.4,GOLD,1.2))
        return rooms.frame(P,rooms.night_lab(u),[np.sin(u*.1)*.5,.8,18.5],[0,.1,0],ap=2.2,lab=lab)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_reference(u,d,t,c):
    P=[dust(t)];lab=[];ev=c('Even then');lg=c('The last gaps');rf=c('The result is');nw=c('Now, when');bc=c('But be careful');np_=c('The reference is not');st=c('It was stitched');mp=c('It is a map');so=c('So different')
    if u<nw:
        k=.92*K(u,c('It ran'),4.0)+.08*K(u,lg,1.2);y=560
        lab+=[box(W/2,y,1500,120,(24,32,66,235),1,18,(110,140,220,255),3)]
        n=100
        gaps={7,8,21,34,35,49,63,64};r=np.random.default_rng(1)
        for i in range(n):
            if i/n<K(u,c('It ran'),4.0) and (i not in gaps or u>lg+.1*(i%8)):lab.append(box(210+(i+.5)*15,y,13,104,HEXB['ATCG'[r.integers(4)]]+(255,) if i not in gaps else (255,240,190,255),1,3))
            else:r.integers(4)
        lab+=[T('three billion letters, one by one',W/2,y,46,SOFT,A(u,.4,.5,c('It ran')-.1)),T('1990',230,y+110,46,SOFT,A(u,c('It ran'))),T('2003',W/2,y+110,46,SOFT,A(u,c('It ran')+2.6)),T('2022',1690,y+110,46,GLD,A(u,lg)),T('about $3 billion',W/2,y-120,50,GLD,A(u,c('It ran')+3.6,.5,ev-.3)),T('about 8% still missing',W/2,y-120,50,ROSE,A(u,ev,.5,lg)),T('complete',W/2,y-120,50,MINT,A(u,lg+.8))]
    elif u<st:
        r=np.random.default_rng(6);w=62;x0=W/2-11.5*w;hot=(5,13,18);seqs=[]
        lab+=[T('reference',210,330,40,SOFT,A(u,nw)),T('a person',210,560,40,PINK,A(u,nw+.6))]
        k=K(u,nw+.6,2.0)
        for i,l in enumerate(SEQ_):
            x=440+i*w*.95;lab+=[box(x,330,54,78,HEXB[l]+(255,),A(u,nw),8),T(l,x,330,42,(20,24,44),A(u,nw),'ExtraBold',True)]
            m={'A':'G','G':'A','C':'T','T':'C'}[l] if i in hot else l;yy=lerp(800,560,ease(np.clip(k*1.6-i*.02,0,1)));a=A(u,nw+.5);g=A(u,nw+3.0) if i in hot else 0
            lab+=[box(x,yy,54,78,HEXB[m]+(255,),a,8,(255,255,255,255) if g>.3 else None,6),T(m,x,yy,42,(20,24,44),a,'ExtraBold',True)]
            if g>0:lab.append(seg(x,382,x,508,(255,90,110,255),6,g,10))
        lab+=[T('differences light up',W/2,720,46,ROSE,A(u,nw+3.4,.5,bc)),T('not a perfect human',W/2,720,52,GLD,A(u,np_))]
    elif u<mp:
        P.append(risers(2,.8,2.2,.2,24.))
        for i in range(20):j=i//10;P.append(stood((i%10-4.5)*1.95+(j*.5-.25),('man','woman')[(i+j)%2],TINTS[(i*3+j)%5],.86,FL+.8*j,1.5-j*3.2+.0,v=i))
        k=K(u,st+.4,2.4);r=np.random.default_rng(3);x=250
        w_=[1000,60,60,40,40,30,30,25]+[12]*11+[7];tot=0
        for i,v in enumerate(w_):lab.append(box(250+tot+v/2,285,v-(6 if v>20 else 3),90,tuple(int(255*min(1,q**.625)) for q in rgb(TINTS[i%5]))+(255,),float(np.clip(k*20-i,0,1)),4 if v<20 else 8));tot+=v
        lab+=[T('about 20 volunteers, but mostly one',W/2,390,44,SOFT,A(u,st+1.4))]
    else:
        # a paper map: two routes from start to end, both pass the same places
        lab+=[box(W/2,535,1300,640,(236,222,188,255),1,14,(150,112,70,255),6),poly([(312,560),(420,520),(520,585),(640,560),(700,650),(840,690),(900,790),(860,853),(312,853)],(150,196,216,255),1)]
        for mx,my in ((760,330),(850,300),(935,345),(1390,700),(1475,735)):lab.append(poly([(mx-62,my+52),(mx,my-52),(mx+62,my+52)],(176,158,118,255),1,(140,118,80,255),4))
        for mx,my in ((1180,320),(1225,345),(1270,318)):lab.append(disc(mx,my,24,(128,170,112,255)))
        pts=np.array([(400,400),(620,470),(860,480),(1090,610),(1330,520),(1510,430)],float);tt=np.linspace(0,5,100);f=lambda q:np.stack([np.interp(tt,np.arange(6),q[:,0]),np.interp(tt,np.arange(6),q[:,1])],1)
        sm=lambda q:np.stack([np.convolve(np.pad(q[:,k],9,'edge'),np.ones(19)/19,'valid') for k in (0,1)],1);a_=sm(f(pts));b_=a_+np.stack([0*tt,16+0*tt],1)+np.stack([-30*np.exp(-((tt-3)/.5)**2),105*np.exp(-((tt-2.45)/.42)**2)-150*np.exp(-((tt-3.6)/.36)**2)],1)
        n=max(2,int(100*K(u,mp,2.0)));m=max(2,int(100*K(u,so,1.6)));lab+=[poly([tuple(q) for q in a_[:n]],None,1,(190,120,20,255),12,False),poly([tuple(q) for q in b_[:m]],None,A(u,so),(205,50,120,255),10,False)]
        lab+=[disc(a_[0][0],a_[0][1],17,(40,50,90,255)),disc(a_[-1][0],a_[-1][1],17,(40,50,90,255)),T('the reference',1410,605,40,(150,88,10),A(u,mp+1.6),'Bold',True),T('a person: different, not wrong',980,815,42,(175,30,95),A(u,so+1.2),'Bold',True)]
    lab+=heads(u,c,('The first human','the first human book'),('It ran','the first human book, 1990 to 2003',56),('Even then','nearly finished'),('The last gaps','the last gaps, filled in 2022'),('The result is','REFERENCE GENOME',84,GLD),('Now, when','lay the strips over the reference'),('But be careful','careful with that word'),('The reference is not','the reference is not a perfect human',56),('It was stitched','a patchwork of people'),('It is a map','a map, not a standard',62,GLD),('So different','different does not mean wrong',62,PINK))
    if st<=u<mp:return rooms.frame(P,rooms.study(u,'day','8f7a9a','4a3a5a'),[np.sin(u*.1)*.5,1.2,18.5],[0,.1,0],ap=2.,lab=lab)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_folding(u,d,t,c):
    P=[dust(t)];lab=[];rm=c('Remember, a recipe');sh=c('The shape does');so=c('So if you');bt=c('But a chain can');rl=c('A real one');fy=c('For about fifty');mt=c('In the meantime');sg=c('A single one')
    if u<bt:
        k=K(u,rm+2.2,2.6);P.append(beads(lerp(np.stack([np.linspace(-9,9,46),.5*np.sin(np.linspace(-9,9,46)*1.2),0*np.arange(46)],1),FOLDS[2]@rot('y',u*.4).T*2.3,k),lerp(1.0,2.0,k)))
        if u>so:
            for i,l in enumerate('ATGGCTTTT'):x=250;y=250+i*68;lab+=[box(x,y,60,60,HEXB[l]+(255,),A(u,so+.05*i),8),T(l,x,y,40,(20,24,44),A(u,so+.05*i),'ExtraBold',True)]
            lab+=[seg(330,520,560,520,(255,214,110,255),8,A(u,so+.6),0,26)]
    elif u<rl:
        for i in range(24):
            a=A(u,bt+.08*i,.4);x,y=((i%8)-3.5)*2.75,(1-(i//8))*2.75+.1;F=FOLDS[(i*3+int(u*1.5+i*.37))%8]
            if a>0:P.append(beads(F[:30]@rot('y',i+u*.5).T@rot('x',i*1.7).T*.62*a+[x,y,-.5],.62*a,[rgb('8a93c8'),rgb('b48cff'),rgb('6f86d6')]))
    elif u<mt:
        k=K(u,rl+.5,.9);w=(1-k)*.8;j=np.random.default_rng(int(u*12)).normal(0,.25*(1-k),(46,3));P.append(beads(lerp(np.stack([np.linspace(-8,8,46),.8*np.sin(np.linspace(-8,8,46)*1.4+u*3),0*np.arange(46)],1),FOLDS[2]@rot('y',u*.4).T*2.3,k)+j,lerp(1.0,2.0,k)));
        if k>.9:P.append(glow([0,0,-3],4.6,GOLD,.25))
        lab+=[T('letters  →  shape:  50 years of trying',W/2,890,48,SOFT,A(u,fy))]
    else:
        P=[person(-6.6,'woman','8fb8ff',1.42,FL,.6,skin='brown',hair='black',style='bun',fit='coat',pose='hold',turn=.25),person(6.6,'man','ffd38a',1.42,FL,.6,skin='light',hair='grey',style='beard',fit='coat',pose='point',turn=-.25),rooms.stand(0,-1.7,1.2,1.5)];k=K(u,sg,3.5);P+=[ribbon(2,(0,.55,1.2),1.6,u*.4),cap([0,-1.7,1.2],[0,-.6,1.2],.06,BRASS,.05)];lab+=[x for i in range(12) for x in (box(W/2-506+i*92,840,80,64,((240,232,214,255) if i<k*12 else (70,62,70,235)),A(u,sg-.2),8,(150,112,70,255),2),T(str(i+1),W/2-506+i*92,840,34,(60,40,30) if i<k*12 else (150,140,150),A(u,sg-.2),'ExtraBold',True))]+[T('months, or years, for one shape',W/2,215,42,GLD,A(u,sg))]
    lab+=heads(u,c,('Now a harder','a harder kind of reading'),('Remember, a recipe','recipe, chain, shape'),('The shape does','the shape does the work'),('So if you','from letters to shape?',62,GLD),('But a chain can','more folds than anyone could try'),('A real one','a real chain finds it in a moment',58,MINT),('For about fifty','THE FOLDING PROBLEM',78,GLD),('In the mean','measured by hand, one at a time'),('A single one','slow, careful work'))
    if u>=mt:return rooms.frame(P,rooms.night_lab(u),[np.sin(u*.1)*.5,.8,18.5],[0,.1,0],ap=2.2,lab=lab)
    return out(np.concatenate(P),[np.sin(u*.1)*.5,.2,19],ap=1.1,lab=lab)
def s_alphafold(u,d,t,c):
    P=[dust(t)];lab=[];al=c('It is called AlphaFold');ai=c('AI here does');me=c('It means a program');ex=c('The examples were');gs=c('It is shown');cm=c('It compares');ag=c('Then it does');en=c('In the end');dr=c('It draws');bl=c('Blue means');og=c('Orange means');hb=c('That is the honest');pr=c('A predicted')
    if u<gs:
        P.append(net((0,.2,0) if u<ex else (3.6,.2,0),u,1.2))
        if u>=ex:
            for i in range(9):a=A(u,ex+.15*i);P.append(ribbon(i,(-9.2+(i%3)*3.1,2.8-(i//3)*2.7,-.5),.62*a+.01,u*.4+i,rgb(('ffb03d','ff5fa8','38e08a','3ea6ff','d58cff')[i%5])))
            lab+=[T('shapes already measured',scr(-6.1,0)[0],880,42,SOFT,A(u,ex+.6))]
        lab+=[T('not a mind',W/2,890,50,ROSE,A(u,ai+.8,.5,me)),T('patterns, learned from examples',W/2,890,50,MINT,A(u,me+.4,.5,ex))]
    elif u<en:
        v=(u-gs)/3.2;rd=min(3,int((u-ag)/1.0)+2) if u>ag else 1;err=(1.0,.5,.2,.05)[rd if u>ag else 0] if u>cm else 1.0
        w=np.random.default_rng(3).normal(0,1,(7,3));x=np.linspace(0,6,260);W_=np.stack([np.interp(x,np.arange(7),w[:,k]) for k in range(3)],1);F=smooth(4);q=F@rot('y',.5+u*.2).T
        G=(F+W_*err*.6)@rot('y',.5+u*.2).T;s=1.35
        P+=[cap((G*s+[-5.4,.2,0])[:-1],(G*s+[-5.4,.2,0])[1:],.2,ICE,.3),cap((q*s+[5.4,.2,0])[:-1],(q*s+[5.4,.2,0])[1:],.2,rgb('ffb03d'),.25)]
        lab+=[T('its guess',scr(-5.4,0)[0],830,46,SKY,1),T('the real shape',scr(5.4,0)[0],830,46,GLD,A(u,cm)),seg(870,480,1050,480,(255,255,255,255),7,A(u,cm),0,24),seg(1050,520,870,520,(255,255,255,255),7,A(u,cm),0,24),T('compare, adjust',W/2,590,42,WHT,A(u,cm)),T('round %d'%(rd if u>ag else 1),W/2,660,40,SOFT,A(u,ag))]
    else:
        k=K(u,dr-.8,1.8);cl_=lerp(np.broadcast_to(rgb('8fa0d8'),(260,3)),conf(5),K(u,dr+1.2,1.4));P.append(ribbon(5,(-2.6*K(u,bl,1),.0,0),lerp(1.0,2.15,k),u*.35*k,cl_,k,.2))
        for i,(nm,cc,t0) in enumerate((('very confident',CONF[0],bl),('confident',CONF[1],bl+.3),('low',CONF[2],og-.3),('do not trust',CONF[3],og))):
            a=A(u,t0);rgbc=tuple(int(255*min(1,v**.625)) for v in cc);lab+=[box(1330,365+i*100,64,64,rgbc+(255,),a,10),T(nm,1560,365+i*100,46,WHT,a)]
    lab+=heads(u,c,('In twenty twenty','2020'),('It is called','ALPHAFOLD: artificial intelligence',68,GLD),('AI here does','what AI means here'),('It means a program','a program that learns from examples',56),('The examples','its examples'),('It is shown','shown a chain, it guesses'),('It compares','compare with the real answer, adjust',56),('Then it does','again, and again, and again'),('In the end','now, a chain nobody has measured'),('It draws','it draws a shape, coloured by confidence',54),('Blue means','blue: confident',62,SKY),('Orange means','orange: do not trust this part',60,(255,160,100)),('That is the honest','the bit headlines leave out'),('A predicted','a very good guess…',60,GLD),('It is not a photo','…not a photograph',60,GLD))
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_nobel(u,d,t,c):
    P=[dust(t,(1,.8,.5))];lab=[];on=c('One half');ot=c('The other half');he=c('He and his');rd=c('One reads');wr=c('The other starts');mo=c('More than two');bu=c('But remember');th=c('Thousands of')
    def medal(x,y,s):
        a=np.linspace(0,2*np.pi,60);r=np.linspace(0,1.7,8)[:,None];g=rgb('e8b33a');return place(np.concatenate([surf(np.stack(np.broadcast_arrays(r*np.cos(a),r*np.sin(a),.12-.05*r),-1),g,.12,.6),tube(np.stack([1.72*np.cos(a),1.72*np.sin(a),0*a],1),.14,rgb('ffe08a'),.3),tube(np.stack([1.25*np.cos(a),1.25*np.sin(a),0*a+.1],1),.04,rgb('ffe08a'),.4)]),(x,y,0),s,rot('y',.25*np.sin(u*.8)))
    NE=[np.sin(u*.1)*.5,.8,18.5]
    if u<rd:
        P+=[medal(0,1.05,1.),person(-8.2,'man','8fb8ff',1.42,FL,.4,skin='tan',hair='black',style='short',fit='jacket',pose='rest',turn=.15,detail=1),person(-4.9,'man','ffd38a',1.42,FL,.4,skin='light',hair='dark',style='side',fit='jacket',pose='clasp',turn=.2,detail=1),person(6.4,'man','9fe8c8',1.42,FL,.4,skin='fair',hair='grey',style='curly',fit='shirt',pose='talk',turn=-.2,detail=1)]
        X,Y=rooms.px((0,1.05,.2),NE,(0,.1,0));lab+=[T('2024',X,Y,66,(90,58,10),1,'ExtraBold',True),T('Demis Hassabis',scr(-8.2,0)[0],215,36,GLD,A(u,on+.3)),T('John Jumper',scr(-4.9,0)[0],262,36,GLD,A(u,on+.9)),T('predicting shapes',scr(-6.5,0)[0],880,42,SKY,A(u,on+1.6)),T('David Baker',scr(6.4,0)[0],215,36,GLD,A(u,ot+.3)),T('designing new proteins',scr(6.4,0)[0],880,42,MINT,A(u,ot+1.2))]
    elif u<mo:
        for y,t0,rev in ((2.2,rd,False),(-2.2,wr,True)):
            a=A(u,t0);yy=scr(0,y)[1]
            if a>0:P.append(ribbon(4 if not rev else 6,(5.2,y,0),.85*a,u*.5,ICE if not rev else rgb('5fe0b0')))
            for i,l in enumerate('ATGGCTTTT'):x=400+i*66;v=A(u,t0+(.1*i if not rev else 1.6+.1*i));lab+=[box(x,yy,58,72,HEXB[l]+(255,),v,8),T(l,x,yy,42,(20,24,44),v,'ExtraBold',True)]
            lab.append(seg(1010,yy,1190,yy,(255,214,110,255),8,A(u,t0+.9),0,28) if not rev else seg(1190,yy,1010,yy,(120,235,170,255),8,A(u,t0+.9),0,28))
        lab+=[T('recipe',scr(-5.3,0)[0],880,44,SOFT,1),T('shape',scr(5.2,0)[0],880,44,SOFT,1)]
    elif u<bu:
        for i in range(32):a=A(u,mo+.06*i);x,y=((i%8)-3.5)*2.7,(1.5-(i//8))*1.95+.15;P.append(ribbon(i,(x,y,-.5),.46*a+.005,u*.4+i,rgb(('ffb03d','ff5fa8','38e08a','3ea6ff','d58cff','4fd8e0')[i%6])))
    else:
        P.append(risers(4,1.0,1.7,-.2,26.))
        for j in range(4):
            for i in range(10):
                P.append(stood((i-4.5)*2.1+(j%2-.5)*.9,('man','woman')[(i+j)%2],TINTS[(i*2+j)%5],.74,FL+1.0*j,1.2-j*1.7-(.0 if j else .3),v=i+3*j,fit='coat' if (i+2*j)%3==0 else ('shirt','jumper')[i%2],pose=('hold','rest','clasp')[(i+j)%3],detail=2))
    lab+=heads(u,c,('In twenty twenty-four','Nobel Prize in Chemistry, shared',58,GLD),('One half','one half: predicting shapes'),('The other half','the other half: the opposite trick'),('He and his','new proteins, not found in nature'),('One reads','recipe to shape…',60,SKY),('The other starts','…and shape to recipe',60,MINT),('More than two','200 million predicted shapes, free to all',56,GLD),('But remember','whose examples did it learn from?'),('Thousands of','decades of work, one protein at a time',56,GLD))
    if u<rd or u>=bu:return rooms.frame(P,rooms.study(u,'night' if u<rd else 'day','7a4a5a' if u<rd else '6f8a9a','4a2a3a' if u<rd else '3a4a5a'),NE,[0,.1,0],ap=2.2,lab=lab)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_guess(u,d,t,c):
    P=[dust(t)];lab=[];rs=c('The cat sat');yg=c('You guessed');ch=c('Chat programs');hd=c('Hide a piece');gu=hd+1.6;dt=c('Do that billions');dn=c('Now do the same');hl=c('Hide a letter');tr=c('One of these');nb=c('Nobody taught');it=c('It learned')
    if u<ch:
        if u<rs-.4:P.append(net((0,.1,0),u,1.2,1-K(u,rs-1.0,.5)))
        w='THE CAT SAT ON THE'.split();x=230;a=A(u,rs-.5)
        for i,q in enumerate(w):b=len(q)*48+50;lab+=[box(x+b/2,450,b,110,(236,232,250,255),A(u,rs-.4+i*.22),12),T(q,x+b/2,450,62,(24,28,52),A(u,rs-.4+i*.22),'ExtraBold',True)];x+=b+18
        k=A(u,rs+1.3);lab+=[box(x+110,450,220,110,(60,46,120,255),k,12,(255,214,110,255),5),T('?' if u<yg+.5 else 'MAT',x+110,450,62,GLD,k,'ExtraBold',True)]
        for i,(q,p) in enumerate((('MAT',.62),('SOFA',.2),('BED',.12),('MOON',.01))):a=A(u,yg+.6+.2*i);lab+=[T(q,600,610+i*66,42,WHT,a),box(700+400*p,610+i*66,800*p,34,(255,214,110,255) if i==0 else (110,150,235,255),a,8)]
    elif u<tr:
        dna=u>=dn;P.append(net((5.2,.1,0),u,1.12,1,speed=1.4 if u<dt or dna else 3.0));w=('THE','OLD','DOG','RAN','OFF') if not dna else ('ATG','GCT','TTT','GAA','ACT')
        n0=hl if dna else hd;v=max(0,u-n0);cy=(v/3.0)%1 if u<dt or dna else (v*1.2)%1;hid=1+int(v/3.0)%4 if u<dt or dna else 1+int(v*1.2)%4;sh=cy>.55
        for i,q in enumerate(w):
            y=260+i*118;m=i==hid and u>n0;lab+=[box(420,y,330,92,(60,46,120,255) if m and not sh else (236,232,250,255),1,12,(255,214,110,255) if m else None,5)]
            if dna:
                for j,l in enumerate(q):h=m and j==1 and not sh;lab.append(T('?' if h else l,330+j*90,y,58,(255,214,110) if m and not sh else tuple(int(e*.62) for e in HEXB[l]),1,'ExtraBold',True))
            else:lab.append(T('?' if m and not sh else q,420,y,56,(255,214,110) if m and not sh else (24,28,52),1,'ExtraBold',True))
        lab+=[T(('hide','guess','check','adjust')[min(3,int(cy*4))],720,520,46,GLD,A(u,n0) if u<dt or dna else 0),T('billions of times',800,520,46,GLD,A(u,dt,.5,dn-.1))]
    else:
        r=np.random.default_rng(7);P.append(net((5.6,.1,0),u,1.1,1,speed=2.0))
        for i in range(24):q=(u*.22+i/24)%1;P.append(sph([lerp(-1.6,2.6,q),(2.3-1.55*(i%4))*(1-.6*q)+.12*np.sin(i*3+u),.4],.13,BASE['ATCG'[i%4]],.7))
        for j in range(4):
            for i in range(9):h=1.0+.28*r.random();P+=[slab((-8.6+i*.72,1.52-1.55*j+h/2,-.3),(.6,h,.9),rgb(('7a4bd0','2f8f86','b0486a','3a62c8','c98a3a')[r.integers(5)]),em=.05),slab((-8.6+i*.72,1.52-1.55*j+h*.7,.17),(.34,.06,.02),GOLD,em=.3)]
            P.append(slab((-5.7,1.44-1.55*j,-.3),(7.0,.14,1.2),rgb('7a4a2e')))
        P+=[slab((x,-.75,-.3),(.18,6.4,1.2),rgb('6a3e26')) for x in (-9.2,-2.2)]+[slab((-5.7,2.5,-.3),(7.2,.16,1.2),rgb('6a3e26'))]
        lab+=[T('9,000,000,000,000 letters',W/2,215,56,GLD,A(u,tr+.8)),T('128,000 living things',scr(-5.4,0)[0],880,44,SOFT,A(u,tr+3)),T('patterns, not explanations',scr(5.4,0)[0],880,44,MINT,A(u,it))]
    lab+=heads(u,c,('There is another','another kind of AI'),('Read this','read this sentence'),('You guessed','you guessed the next word'),('Chat programs','chat programs learn like this'),('Hide a piece','hide, guess, check, adjust',62,GLD),('Do that billions','it picks up the patterns of a language',56),('Now do the','now do the same with DNA',62,GLD),('Hide a letter','hide a letter, guess it'),('One of these','trained on more than 9 trillion letters',54),('Nobody taught','nobody taught it what a gene is'),('It learned','it learned which letters go together',56),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_species(u,d,t,c):
    P=[dust(t)];lab=[];tk=c('Take one');dl=c('Some places');sm=c('But some letters');bc=c('Because when');ev=c('Evolution');so=c('So a letter');mo=c('A model that');sh=c('Show it');sp=c('The surprise is')
    R=('ATGGCATTTGAAACT','ATGGCTTTCGAAACA','ATGGCCTTTGAGACT','ATGGCGTTCGAAACG');N=('human','mouse','chicken','fish');w=88;x0=430
    y0=lerp(270,240,1);same=[len({r[i] for r in R})==1 for i in range(15)];typo=u>sh
    for j,(s,nm) in enumerate(zip(R,N)):
        y=270+j*120;a=A(u,tk+.1+.3*j);lab.append(T(nm,282,y,46,SOFT,a))
        for i,l in enumerate(s):
            hot=same[i];f=1.;g=K(u,sm,1.0)
            if u>sm and not hot:f=1-.72*g
            tp=typo and j==0 and i==4;l2='T' if tp else l
            v=a*(1 if not(u>dl and u<sm and hot) else .35);lab+=[box(x0+i*w,y,76,96,HEXB[l2]+(255,),v*f,10,(255,255,255,255) if g>.5 and hot and not tp else (255,60,80,255) if tp else None,5 if not tp else 9),T(l2,x0+i*w,y,58,(20,24,44),v*f,'ExtraBold',True)]
    if u>bc and u<ev:
        lab+=[T('a typo here was not passed on',W/2,790,48,ROSE,A(u,bc+1))]
    if u>=mo:
        s=K(u,sh+1.2,.6);bar=.12+.8*s+.02*np.sin(u*6);lab+=[T('surprise',330,800,46,GLD,A(u,mo)),box(1020,800,1100,50,(30,38,76,255),A(u,mo),14,(110,140,220,255),3),box(470+550*bar,800,1100*bar,44,(255,90,110,255) if s>.5 else (110,190,255,255),A(u,mo),12)]
    lab+=[T('unchanged for hundreds of millions of years',W/2,790,48,MINT,A(u,sm+1.0,.5,bc)),T('never changes = probably important',W/2,790,50,GLD,A(u,so,.5,mo))]
    lab+=heads(u,c,('Why would','why would that be useful?'),('Take one','one recipe, four animals'),('Some places','some places differ'),('But some','some letters never change',60,MINT),('Because when','a typo there was usually fatal'),('Evolution','evolution has done the experiment',58,GLD),('So a letter','so those letters matter'),('A model that','a model picks up on this'),('Show it','show it a typo there: surprise',58,ROSE),('The surprise is','the surprise is the signal',62,GLD),y=90)
    if u<tk+.4:P.append(helixH(26,0,0,r=1.5*(1-K(u,tk-.3,.6))+.001,spin=u*.4))
    for j in range(4):
        a=A(u,tk+.1+.3*j)
        if a>0:X0=(118-W/2)/(scr(1,0)[0]-W/2);Y0=(H/2-270-j*120)/(scr(1,0)[0]-W/2);P.append(place(_bust(),(X0,Y0-.1,0),.62*a+.001,rot('y',.3)) if j==0 else place(animal(('mouse','chicken','fish')[j-1]),(X0,Y0,0),(.46,.47,.52)[j-1]*a+.001,rot('y',-.25)))
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_flags(u,d,t,c):
    P=[dust(t)];lab=[];so=c('It sorted');bf=c('Before that');th=c('That sounds');no=c('It is not');mk=c('The makers');lk=c('Likely is not');wr=c('A model can be');gp=c('Some groups');fl=c('A flag from');it=c('It tells a')
    if u<mk:
        n=20*50//5;k=K(u,so,2.5);cols=25;r=np.random.default_rng(5);v=r.random(200);w0=200
        for i in range(200):
            x=330+(i%25)*52;y=250+(i//25)*62;q=v[i];cc=(80,205,140) if q<.57 else (255,90,110) if q<.89 else (110,118,150);on=k*200>i;a=A(u,.4+.006*i,.3);lab.append(disc(x,y,20,(cc if on else (96,112,176))+(255,),a))
        lab+=[T('likely harmless 57%',480,800,42,MINT,A(u,so+.8)),T('likely harmful 32%',W/2,800,42,ROSE,A(u,so+1.4)),T('not sure 11%',1420,800,42,SOFT,A(u,so+2)),T('confirmed by people before: about 0.1%',W/2,880,44,GLD,A(u,bf+.6))]
    elif u<gp:
        P+=[person(-6.8,'woman','8fb8ff',1.42,FL,.6,skin='deep',hair='black',style='curls',fit='coat',pose='hold',turn=.3),person(6.8,'man','ffd38a',1.42,FL,.6,skin='fair',hair='brown',style='side',fit='jumper',pose='talk',turn=-.3)];lab+=screen(W/2,500,760,420)+[T('likely harmful',W/2,420,64,ROSE,1),T('87% sure',W/2,520,52,WHT,1),T('not a diagnosis',W/2,625,48,GLD,A(u,mk+1.2)),T('can be wrong',W/2,790,46,SOFT,A(u,wr))]
    elif u<fl:
        P.append(risers(4,1.0,1.7,-.2,26.))
        for i in range(40):
            j=i//10;x=((i%10)-4.5)*2.2+(j%2)*.5;m=(i*7)%10<3;p=stood(x,('man','woman')[(i+j)%2],TINTS[(i*3)%5],.70,FL+1.0*j,1.2-j*1.7,v=i)
            if m:p[:,8:11]=lerp(p[:,8:11],np.array([.62,.60,.56],np.float32),.94*K(u,gp+.6,1.5))
            P.append(p)
        lab+=[T('missing data makes a weaker guess',W/2,215,46,ROSE,A(u,gp+1.6))]
    else:
        P.append(helixH(25,-.3,0,r=1.5,spin=u*.3,hl=[(.48,.52,RD,.9)]));P.append(glow([0,-.3,1.8],1.5,RD,.7));k=K(u,fl+.3,.8)
        P+=[cap([0,1.2,1.2],[0,1.2+2.2*k,1.2],.07,rgb('e6ecff'),.3)];x=np.linspace(0,1.9,20);yy=np.linspace(-.5,.5,8);X,Y=np.meshgrid(x,yy);
        if k>.05:P.append(surf(np.stack([X,2.9*k+Y*k,1.2+.14*np.sin(X*3+u*5)*X],-1),RD,.35,.2))
        lab+=[T('look here first',W/2,850,54,GLD,A(u,it))]
    lab+=heads(u,c,('In twenty twenty-three','2023: another model, 71 million changes',54),('It sorted','89 percent sorted'),('Before that','people had confirmed one in a thousand',56),('That sounds','the end of the story?'),('It is not','it is not',64,ROSE),('The makers','not for diagnosis on its own'),('Likely is','likely is not certain',62,GLD),('A model can be','it learned from data people collected',56),('Some groups','some people are missing from the data',56),('A flag from','a flag is a hint',64,GLD),('It tells a','it tells a scientist where to look',58),y=90)
    if mk<=u<fl:return rooms.frame(P,rooms.clinic(u,'day',False,4.6) if u<gp else rooms.study(u,'day','8a9a7a','4a5a3a'),[np.sin(u*.1)*.5,.8,18.5],[0,.1,0],ap=2.2,lab=lab)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_agents(u,d,t,c):
    P=[dust(t)];lab=[];an=c('An agent is');gl=c('It is given');hu=c('There are huge');sr=c('An agent can search');st=c('In one project');dz=c('They designed');mk=c('Then people made');bn=c('But notice');pp=c('People did')
    if u<hu:
        P.append(agent((-5.8*K(u,gl-.6,1.0),-.2,0),2.3,u=u));S_=('goal','plan','use tools','check')
        for i,s in enumerate(S_):a=A(u,gl+.6*i+.2);lab+=tag(s,960+0,300+i*140,a,50,color=GLD if i==0 else WHT)+([seg(960,348+i*140,960,392+i*140,(120,150,230,255),6,a,0,18)] if i<3 else [])
        if u>gl+3:lab.append(poly([(1130,720),(1290,720),(1290,440),(1130,440)],None,A(u,gl+3),(120,150,230,255),5,False));lab.append(seg(1180,440,1125,440,(120,150,230,255),5,A(u,gl+3),0,18));lab.append(T('again, until done',1500,580,40,SOFT,A(u,gl+3)))
    elif u<st:
        for i in range(5):a=A(u,sr-1+.3*i);P.append(agent((-6.4+3.2*i+.7*np.sin(u*.7+i*2),.4+1.5*np.sin(u*.5+i*1.9),2.0),.72*a+.01,('5aa8ff','4fd08a','ff7ab0','a98aff','ffb03d')[i],u+i,role='critic'))
        lab+=[T('public libraries of DNA, proteins and studies',W/2,192,44,GLD,A(u,hu+.4))]
    elif u<mk:
        N=('leader','biologist','programmer','critic');k=K(u,dz,1.5)
        a_=np.linspace(0,2*np.pi,60);top=lambda y,r_:surf(np.stack(np.broadcast_arrays(np.linspace(0,r_,8)[:,None]*np.cos(a_)*2.0,0*a_+y,np.linspace(0,r_,8)[:,None]*np.sin(a_)*.62),-1),rgb('9a643c'),.06,.35)
        P.append(place(np.concatenate([top(0,3.3),tube(np.stack([6.6*np.cos(a_),0*a_-.08,2.05*np.sin(a_)],1),.13,rgb('7a4a2e'),.06),shapes.mesh([(shapes.cone((0,-.7,0),(0,-2.2,0),.5,.4),rgb('6a3e26'),.02),(shapes.ell((0,-2.35,0),(1.7,.2,.9)),rgb('6a3e26'),.2)],.08)]),(0,-1.3,1.2),1,rot('x',.3)))
        for i,(x,y) in enumerate(((-6.0,.75),(-2.2,1.35),(2.2,1.35),(6.0,.75))):a=A(u,st+.4+.3*i);P.append(agent((x,y,.3),1.0*a+.01,('ffb03d','4fd08a','5aa8ff','ff7ab0')[i],u+i,role=N[i]));lab.append(T(N[i],scr(x,0,.3)[0],scr(0,y+1.95,.3)[1],40,SOFT,a))
        P.append(place(capsule((0,0,0),.62*A(u,st+1.8)+.001,rot('y',u*.4),0),(-1.1*k,-.55,2.1)))
        lab.append(T('a virus',scr(0,0,2.1)[0],scr(0,-1.95,2.1)[1],38,(255,190,140),A(u,st+2.0,.5,dz)))
        if k>0:P.append(ribbon(6,(lerp(3.2,.75,k),-.5,2.3),.42*k+.001,u*.6,rgb('5fe0b0')));lab+=[T('a design for a small protein that might stick',W/2,880,46,MINT,A(u,dz+.8))]
    else:
        k=K(u,c('Then people made')+3.0,1.2);g=A(u,bn+.3);P=[person(-6.9,'woman','8fb8ff',1.42,FL,.6,skin='light',hair='red',style='bob',fit='jacket',pose='talk',turn=.3),person(6.9,'man','ffd38a',1.42,FL,.6,skin='brown',hair='black',style='short',fit='coat',pose='hold',turn=-.3),rooms.table(-5.2,5.2,-1.5,1.2,None,3.2),vials((0,-1.1,1.3),k,.86)]
        if g>0:P+=[lamp((x,2.6,4.),rgb('ffd9a0')*1.6*g,5.) for x in (-6.9,6.9)]
        lab+=[T('92 made in a real laboratory',W/2,235,44,SKY,A(u,mk+1.2,.5,mk+3.)),T('two of 92 looked promising',W/2,235,44,MINT,A(u,mk+3.4,.5,bn)),T('set the goal',scr(-6.9,0)[0],880,44,GLD,A(u,bn+.8)),T('did the test',scr(6.9,0)[0],880,44,GLD,A(u,bn+1.4))]
    lab+=heads(u,c,('The newest','AI AGENTS',92,GLD),('An agent is','not only answers'),('It is given','a goal, a plan, tools, checks'),('There are huge','huge public libraries'),('An agent can search','searching day and night'),('In one project','a team of agents, each with a role',56),('They designed','they designed small proteins'),('Then people','then people tested them',60,MINT),('But notice','who set the goal? who did the test?',56),('People did','people did',70,GLD))
    if hu<=u<mk:
        room,light=sets.library(u,False,False)
        return rooms.frame(P+[room,lamp((-5,3,7),rgb('ffc58a')*1.6,11.),lamp((5,3,7),rgb('ffc58a')*1.5,11.)],(NONE,light),[0,.2,19],[0,0,0],ap=1.6,bloom=.2,lab=lab)
    if u>=mk:return rooms.frame(P,rooms.night_lab(u),[np.sin(u*.1)*.5,.8,18.5],[0,.1,0],ap=2.0,lab=lab)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_funnel(u,d,t,c):
    P=[dust(t)];lab=[];im=c('Imagine a');tp=c('At the top');ce=c('Then tests on');mo=c('Most ideas');sf=c('Then more tests');tr=c('Then trials');ev=c('Even among');ys=c('From start');ai=c('AI can make');sk=c('It cannot skip');rt=c('In twenty twenty-five');er=c('The early');nx=c('The next step');bg=c('It was a bigger')
    if u<rt:
        wd=1+.32*K(u,ai,1.5);lv=((2.9,6.2*wd,'ideas',tp),(1.2,3.7,'cells in a dish',ce),(-.4,2.3,'safety, often in animals',sf),(-2.0,1.25,'trials with people',tr));k=A(u,im)
        for (y,w,nm,t0),(y2,w2) in zip(lv,[(l[0],l[1]) for l in lv[1:]]+[(-3.3,.7)]):
            on=u>t0
            for sx in (-1,1):P.append(tube(line3((sx*w-2.2,y,0),(sx*w2-2.2,y2,0),12),.13*k+.005,BRASS*1.15 if on else BRASS*.45,.25 if on else .04))
            a=np.linspace(0,2*np.pi,50);P.append(tube(np.stack([w*np.cos(a)-2.2,y+.16*np.sin(a),.6*np.sin(a)],1),.10*k+.005,BRASS*1.25 if on else BRASS*.5,.25 if on else .04));lab.append(T(nm,1590,scr(0,(y+y2)/2)[1],44 if len(nm)<20 else 38,WHT,A(u,t0)))
        r=np.random.default_rng(4)
        for i in range(70):
            if u<tp:break
            v=((u-tp)*.13+i/70)%1;stop=1.0 if i==33 else .74 if i%8==1 else .5 if i%3==0 else .28
            if u-tp<v/.13:continue
            if i==33:v=((u-tp)*.13+.1)%1
            y=lerp(3.4,-4.2,v);w=np.interp(-y,[-2.9,-1.2,.4,2.0,3.3],[6.2*wd,3.7,2.3,1.25,.7]);x=(r.random()*2-1)*w*.8;f=1 if v<stop else max(0,1-(v-stop)*9)
            if f>0:P.append(sph([x-2.2,y,.3*np.sin(i)],.15*f+.005,GOLD if stop==1 else lerp(ICE,RD,1-f),.6*f))
        lab+=[T('about 9 in 10 fail here',1590,scr(0,-2.65)[1]+64,40,ROSE,A(u,ev)),T('10 to 15 years',1590,scr(0,-2.65)[1]+124,48,GLD,A(u,ys))]
    else:
        P.append(risers(4,1.0,1.7,-.2,26.))
        for i in range(71):
            a=A(u,rt+1.5+.025*i,.4);j=i//18;P.append(stood((i%18-8.5)*1.06+(j%2-.5)*.5,('man','woman')[(i+j)%2],TINTS[(i*3)%5],.62*a+.005,FL+1.0*j,1.2-j*1.7,v=i,pose=('rest','clasp','hip')[i%3],detail=2)) if a>0 else None
        lab+=[T('71 people, one lung disease',W/2,866,44,SOFT,A(u,rt+2)),T('early result: promising',W/2,215,50,MINT,A(u,er,.5,nx)),T('next: a bigger test, not a cure',W/2,215,50,GLD,A(u,nx+.6))]
    lab+=heads(u,c,('So what happens','what happens to an AI’s idea?'),('Imagine a','imagine a funnel'),('At the top','thousands of ideas'),('Then tests on','tests on cells'),('Most ideas','most ideas stop here',58,ROSE),('Then more','tests for safety'),('Then trials','trials with people'),('Even among','even then, most fail',58,ROSE),('From start','from idea to medicine'),('AI can make','AI widens the top, and sorts it better',56,MINT),('It cannot skip','it cannot skip the rest',62,GLD),('In twenty twenty-five','2025: a drug designed with AI’s help',56),('The early','an early trial'),('The next step','what comes next?'),('It was a bigger','a finding is a lead, until tested',58,GLD))
    if u>=rt:return rooms.frame(P,rooms.study(u,'day','6f9a94','3f5a5a'),[np.sin(u*.1)*.5,.8,18.5],[0,.1,0],ap=2.0,lab=lab)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_recap(u,d,t,c):
    P=[dust(t)];lab=[];n=c('Now a made-up');b=c('Still, something');fi=c('Today, we can find');so=c('So the next');q=c('If we can find')
    if u<n:
        P.append(duplex(line3((9.6,-3.6,-1),(9.6,4.0,-1)),.8,u*.5))
        lab=glossary(u,[(c('Sequencing turns'),'sequencing','turns DNA into text'),(c('The reference is a'),'reference','a map to compare with'),(c('AI here means'),'AI, here','learning patterns from examples'),(c('A prediction is'),'prediction','a guess, with a confidence'),(c('And a finding'),'finding','a lead, until it is tested')],210,118)
    elif u<b:lab=news(u,n,'AI discovers cure for heart disease',270)+decode(u,[(c('AI usually'),'“AI”','a program that sorted a very long list'),(c('Discovers means'),'“discovers”','put something at the top of that list'),(c('And cure means'),'“cure”','the testing has not started yet')],510)
    else:
        k=K(u,fi,3.0);r=lerp(.45,1.5,k);P+=[helixH(27,-.8,0,r=r,spin=u*.3,hl=[(.485,.515,RD,.9*k)]),glow([0,-.8,r],1.0+.5*k,RD,.8*k)]
        if u>so-.5:P.append(pencil((.25,lerp(5,.95,K(u,so-.5,1.8))+.12*np.sin(u*2.5),1.7),.85,-1.0));P.append(glow([.25,1.1,1.9],.6,GOLD,.6*A(u,q)))
        lab+=[T('found',W/2,850,50,ROSE,A(u,fi+2.5))]
    lab+=heads(u,c,('Still, some','still, something has changed'),('Today, we can find','one typo among three billion letters',56),('So the next','the next question'),('If we can find','can we fix it?',84,GLD))
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
S=dict(open=s_open,shred=s_shred,reference=s_reference,folding=s_folding,alphafold=s_alphafold,nobel=s_nobel,guess=s_guess,species=s_species,flags=s_flags,agents=s_agents,funnel=s_funnel,recap=s_recap)
if __name__=='__main__':main(S)
