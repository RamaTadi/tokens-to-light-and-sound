"""Episode 2: recipes and bookmarks (genes, packing, promoters, enhancers, epigenetics)."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','common'))
from kit import *
import kit,rooms,sets
from mini import torus,lathe,blocks,stitches
# ---------- props ----------
@lru_cache(None)
def eye_cell():
    q=rgb('6fb6e8');o=[(shapes.cone((0,-1.1,0),(0,.2,0),.42,.55),q,.01),(shapes.ell((0,-1.7,0),(.85,.95,.8)),q,.3),(shapes.cone((0,-2.4,0),(0,-3.6,0),.24,.16),q,.2),(shapes.ell((0,-3.8,0),(.55,.28,.45)),q,.2),(shapes.cone((0,.2,0),(0,.75,0),.3,.22),q,.15)]
    disc_=np.concatenate([shapes.mesh([(shapes.ell((0,1.0+i*.2,0),(.72,.075,.62)),rgb('9fd8ff')*(.8+.4*(i%2)),.01)],.05,.12,None,.3) for i in range(16)])
    return np.concatenate([shapes.mesh(o+[(shapes.ell((0,-1.7,.55),(.46,.5,.42)),rgb('8a5cf0'),.05),(shapes.ell((.08,-1.62,.93),(.13,.13,.1)),rgb('5a2fc0'),.03)],.05,.08,None,.35),disc_])
@lru_cache(None)
def liver_cell():
    r=np.random.default_rng(4);q=rgb('d9785a');a=np.arange(6)*np.pi/3+.2
    body=shapes.mesh([(shapes.ell((0,0,0),(2.0,1.85,1.0)),q,.01)]+[(shapes.ell((1.45*np.cos(x),1.35*np.sin(x),0),(.85,.8,.85)),q*(.92+.12*(i%2)),.35) for i,x in enumerate(a)]+[(shapes.ell((-.35,.15,.62),(.78,.74,.62)),rgb('8a5cf0'),.05),(shapes.ell((-.2,.25,1.12),(.2,.2,.16)),rgb('5a2fc0'),.03)],.06,.07,None,.35)
    t=np.array([(1.25,.75),(1.55,.1),(1.1,-.75),(.35,-1.35),(-.6,-1.3),(-1.45,-.75),(-1.65,.3),(-.95,1.3),(.3,1.4),(1.0,.0)]);return np.concatenate([body,sph(np.c_[t,1.02-.12*np.hypot(*t.T)],.2,rgb('ffcf8a'),.2)])
def window(pos,r=.62):return np.concatenate([glow(np.array(pos)+[0,0,.6],r*2.1,rgb('8855ff'),.5),place(open_book(),np.array(pos)+[0,0,1.6],r*.36)])
def gline(u,y=0,x0=-13,x1=13,wob=.25,n=90,z=0):
    x=np.linspace(x0,x1,n);return np.stack([x,y+np.sin(x*.55+u*.3)*wob,z+np.cos(x*.45)*wob],1)
def reader(pos,s=1.,al=.5):return np.concatenate([blob(pos,s,'b48cff',3),glow(np.array(pos),s*2.2,rgb('a060ff'),al*.5)])
TIGHT=np.array([(i%6-2.5,(i//6)%3-1,i//18-.5) for i in range(36)])*[.98,.98,.95]+np.random.default_rng(8).normal(0,.1,(36,3))
def loose(n,w,seed=3):
    r=np.random.default_rng(seed);x=np.linspace(-w/2,w/2,n);return np.stack([x,np.sin(x*1.3)*.75+r.normal(0,.12,n),np.cos(x*.9)*.6],1)
# ---------- scenes ----------
def s_open(u,d,t,c):
    a=K(u,c('Two cells.')-.5,1.5);k=K(u,c('Yet open'),2.2);m=K(u,c('Because no cell'),1.2);e=K(u,c('This is the story'),1.2)
    room,light=sets.library(u,False,False);P=[room]
    for s,mk in ((-1,eye_cell()),(1,liver_cell())):
        x=s*lerp(5.0,6.6,k);P.append(place(mk,(x,lerp(-6,.45,a),-1),.9*lerp(1,.78,k),rot('y',np.sin(u*.4)*.35)))
    for s,mk,key in ((-1,eyeball(),'One lives in your eye'),(1,liver(),'One lives in your liver')):
        q=K(u,c(key),.9)*(1-k)
        if q>0:P.append(place(mk,(s*(8.7 if s<0 else 8.6),2.2 if s<0 else 3.5,-1),(1.25 if s<0 else .68)*q,rot('y',-s*.35+.12*np.sin(u))))
    if k>0:
        for s in (-1,1):P.append(place(open_book(hl=((s>0),2+3*(s>0),5+3*(s>0)) if m>.5 else None),(s*2.1*k+s*6*(1-k),lerp(.3,.1,k),1.5+k),.6*k,rot('y',-s*.18)))
    lab=[L('eye cell',880,c('One lives in your eye'),u,46,SKY,lerp(540,440,k),c('This is')),L('liver cell',880,c('One lives in your liver'),u,46,(255,180,140),lerp(1380,1480,k),c('This is'))]
    lab+=heads(u,c,('The eye cell','catches light',54,SKY),('The liver cell','cleans your blood',54,(255,180,140)),('They look','nothing alike'),('Yet open','the very same book'),('So how can','one book, two very different cells?'),('Because no','each cell reads only the pages it needs'),('This is the story','RECIPES AND BOOKMARKS',96))
    lab+=[L('Episode 2',205,c('This is the story')+.6,u,44,SOFT)]
    for s in (-1,1):
        x=s*lerp(5.0,6.6,k);P.append(rooms.stand(x,(lerp(-6,.45,a)-4.0*.9*lerp(1,.78,k)) if s<0 else lerp(-6,.45,a)-2.35*.9*lerp(1,.78,k),-1.,1.1,-4.0))
        if k>.02:P.append(rooms.stand(s*2.1*k+s*6*(1-k),lerp(-3.9,-.98,k),1.3+k,.9,-4.0))
    P+=[lamp((-5,2.5,5),rgb('ffc58a')*1.5,8.),lamp((5,2.5,5),rgb('ffc58a')*1.5,8.)]
    return rooms.frame(P,(np.zeros((0,13),np.float32),light),[np.sin(u*.15)*1.2,.6,lerp(18.4,16.9,u/d)],[0,.35,0],ap=2.0,bloom=.2,lab=lab)
def s_gene(u,d,t,c):
    P=[dust(t)];g=K(u,c('This stretch'),1.2);k=K(u,c('It tells the cell'),2.5);far=K(u,c('Humans have'),2)
    if far<1:
        path=gline(u,1.6);P.append(duplex(path,.62,u*.5,hl=[(.33,.67,GOLD,.33*g)]))
        if g>0:P.append(glow([0,1.6,-.5],4.0,GOLD,.1*g))
        if k>0:
            n=46;ln=np.stack([(np.arange(n)-22.5)*.10,-2.0+np.sin(np.arange(n)*.5)*.12,np.full(n,1.)],1);f=K(u,c('It tells the cell')+2.4,2.8);sh=lambda i:FOLDS[i]*1.15
            hp=K(u,c('It tells the cell'),1.2);hc=np.array([0,-2.05-8*(1-hp),0]);P+=[mat(lathe([(2.55,-.04),(0,-.04)][::-1],rgb('d9a08a'),hc+[0,0,-1.2],64,rot('x',np.pi/2)),'cloth'),mat(torus(hc+[0,0,-1.1],2.6,.13,rgb('c98f4a'),n=80),'wood')]
            who=1 if u<c('One gene might')-.2 else 2;sw=K(u,c('Another, for'),1.2)
            q=lerp(ln,lerp(sh(who)@rot('y',u*.5).T,np.stack([np.linspace(-2.2,2.2,n),np.sin(np.arange(n)*.8+u)*.5,np.cos(np.arange(n)*.8+u)*.5],1),sw)+[0,-2.0,1],f);m=max(2,int(n*k));P.append(beads(q[:m],1.05))
            if c('One gene might')<u<c('Another, for'):P+=[sph([0,-2.0,2.6],.34,rgb('ff3030'),.8),glow([0,-2,2.6],1.3,rgb('ff5050'),.5)]
    else:
        for i in range(4):
            for j in range(9):P.append(place(closed_book(('7a4bd0','2f7fc4','c4507f','3a9a78','c48a2f')[(i*3+j)%5],.5),((j-4)*2.1,(i-1.5)*2.3-.35,-3),.62,rot('y',.45+.12*np.sin(u+i+j))))
    lab=heads(u,c,('Open one chapter','one passage, up close'),('This stretch','it works like a recipe',64,GLD),('It tells the cell','what it makes: very often, a protein',60,GLD),('A gene.','GENE  =  a recipe',84,GLD),('One gene might','the recipe for carrying oxygen'),('Another, for','the recipe for strong hair'),('Humans have','about 20,000 protein recipes',72),('Roughly the same','about as many as a mouse',64))
    return out(np.concatenate(P),[np.sin(u*.12)*1.5,.3,lerp(18,15.5,u/d)],ap=1.7,lab=lab)
_R=np.random.default_rng(21);SEA=np.stack([np.linspace(-90,120,900),np.sin(np.linspace(0,60,900))*1.7,np.cos(np.linspace(0,47,900))*1.5-2],1)
def s_islands(u,d,t,c):
    x=lerp(-42,12.5,min(1,u/c('Some of it is switches'))**.9)+.12*max(0,u-c('Some of it is switches'));z0=lerp(15,24,K(u,c('It is like flying'),4));P=[dust(t)]
    m=(SEA[:,0]>x-34)&(SEA[:,0]<x+34);path=SEA[m];g=[]
    L0=path[0,0];w=path[-1,0]-L0;isl=[-37,-14,1,24,43]
    P.append(duplex(path,.55,0,hl=[((p-1.1-L0)/w,(p+1.1-L0)/w,GOLD,.9) for p in isl],dim=.55,em=.05))
    for p in isl:
        q=SEA[np.argmin(abs(SEA[:,0]-p))];P.append(glow(q,3.2,GOLD,.5))
    for a,key in ((MACH,'Some of it is switches'),(rgb('4fd8e0'),'Some of it helps'),(rgb('ff8a5a'),'Some makes'),(rgb('8d96b8'),'A lot of it')):
        v=A(u,c(key),.5)
        if v>0:
            i=('Some of it is switches','Some of it helps','Some makes','A lot of it').index(key);xs=x+np.array([-7.6,-2.6,2.4,7.4])[i]+np.array([-.9,0,.9]);
            for xx in xs:
                q=SEA[np.argmin(abs(SEA[:,0]-xx))];P.append(glow(q+[0,0,.5],1.3,a,.75*v))
    v=c('Some of it is switches');end=c('And for much')
    lab=heads(u,c,('Here is one','a recipe',60,GLD),('Then nothing','…'),('It is like flying','lit islands in a dark ocean'),('The parts that','less than 2% spells out proteins',72,GLD),('So what is','and the other 98%?',64),('Some of it is switches',''),('And for much','much of it: job unknown, or none'),('It was once','once called “junk”',62),('That word','that word was too quick',62))
    for i,(k_,s,col) in enumerate((('Some of it is switches','switches',LILAC),('Some of it helps','structure',(120,225,235)),('Some makes','other useful molecules',(255,170,130)),('A lot of it','old, repeated text',(185,192,220)))):
        a=A(u,c(k_),.5,end-.5);lab+=tag(s,(400,790,1190,1620)[i],210,a,34,color=col)
    return out(np.concatenate(P),[x,2.2,z0],[x+1.5,0,-1],ap=2.0,bg=DARK,bloom=.3,fog=.02,lab=lab)
STR=(rgb('ff6fc0'),rgb('5fd0ff'))
def winding(pos,up,w,turn,seed=2):
    """one unbroken thread that spools rise to meet (up 0..1), that winds round each of them (w 0..1); turn 0..1 tips the spools at random"""
    r=np.random.default_rng(seed);C=[];O=[];o=[];f=np.linspace(0,1,14)[1:-1];a=np.linspace(0,1.7*2*np.pi,46)*w;x=np.linspace(-.26,.26,46);last=None
    for p in pos:
        M=rot('y',(r.random()*2-1)*turn)@rot('z',(r.random()-.5)*1.2*turn);q=lerp(np.array([p[0],-3.0,0]),p,up);o.append(place(kit._spool(),q,1.,M))
        coil=p+np.stack([x,np.cos(a)*.66,-np.sin(a)*.66],1)@M.T;coil=lerp(np.stack([p[0]+x,0*x,0*x],1),coil,up);th=np.pi/2*(1-w);side=np.repeat([M@v3(np.cos(th),np.sin(th),0)],46,0)
        if last is not None:
            g=np.sin(f*np.pi)[:,None];C.append(lerp(last[0],coil[0],f[:,None])+g*v3(0,.25,.1)*turn);n=lerp(lerp(last[1],side[0],f[:,None]),v3(0,1,0),g**.5);O.append(n/np.linalg.norm(n,axis=1)[:,None])
        C.append(coil);O.append(side);last=(coil[-1],side[-1])
    C=np.concatenate(C);O=np.concatenate(O);return np.concatenate(o+[tube(C+O*q,.055,col,.35) for q,col in zip((-.055,.055),STR)])
def s_spools(u,d,t,c):
    P=[dust(t)];wd=c('It is wound');thin=K(u,wd-1.3,1.2);up=K(u,wd-.1,1.2);w=K(u,wd+.6,2.0);z=K(u,c('Each one holds'),2.2);b=K(u,c('Thread plus'),2.5);j=np.arange(46)
    row=np.stack([(j-22)*2.35,np.sin(j*1.7)*.5,np.cos(j*1.7)*.4],1)
    if thin<1:
        path=gline(u,0)*[1,1-thin,1-thin];P.append(duplex(path,lerp(.42,.1,thin),u*.3,rails=[lerp(rgb('8fa6ea'),q,thin) for q in STR],em=lerp(.12,.35,thin)))
        P+=[place(kit._spool(),(q[0],lerp(9,-3.0,K(u,c('Remember the')+(k-18)*.12,1.4)),0)) for k,q in enumerate(row) if 14<k<30]
    else:
        r=np.random.default_rng(6);tg=np.stack([(j%8-3.5)*1.25,(j//8-2.4)*1.25,r.normal(0,.6,46)],1)+r.normal(0,.18,(46,3));tg[(j//8)%2==1,0]*=-1
        P.append(winding(lerp(row,tg,b),up,w,b))
    lab=heads(u,c,('Before a','first, reach the recipe'),('Remember the','spools'),('Those spools','HISTONES  =  the spools',72,LILAC),('Each one holds','not quite two turns each'),('Thread plus','CHROMATIN  =  thread + spools',72,LILAC),('It is simply','DNA in its packaging',60),('And packaging','packaging matters',60))
    zz=lerp(lerp(19,8.5,z),20,K(u,c('Then comes'),1.5));
    return out(np.concatenate(P),[np.sin(u*.2)*1.6,lerp(1.2,2,z),zz],ap=1.9,lab=lab)
def s_packing(u,d,t,c):
    P=[dust(t)];s1=A(u,c('And here'));go=K(u,c('Now send'),1.6);land=K(u,c('At the loose'),1.6);fail=c('At the tight')
    P.append(chromatin(TIGHT+[-5.6,.2,0],.92,5));lp=loose(5,8.2)+[5.6,.2,0]
    if s1>0:P.append(chromatin(lp+[(1-s1)*12,0,0],1.,4))
    wig=np.sin((u-fail)*7)*.25*np.exp(-max(0,u-fail-1.3)*.7) if u>fail+1.3 else 0
    if go>0:
        a=lerp(v3(5.6,8,2),v3(5.6,3.6,1.4),go);a=lerp(a,v3(lerp(2.6,8.0,max(0,(u-c('At the loose')-1.4)/9)%1 if land>=1 else 0),1.1,1.0),land);P.append(reader(a,.95))
        if land>=1:P.append(glow(a,2.6,GOLD,.35))
    if u>fail:
        k=K(u,fail,1.3);b=lerp(v3(-5.6,8,2),v3(-5.6+wig,2.75+abs(wig),1.6),k);P.append(reader(b,.95));
    shelf=A(u,c('But it is a book'),.6)
    if shelf>0:
        P=[]
        for i in range(13):P.append(place(closed_book(('7a4bd0','2f7fc4','c4507f','3a9a78','c48a2f')[i%5],.62),((i-6)*(.68)-4.7,-1.72+1.6*(1.06-.05*(i*7%5)),0),1.06-.05*(i*7%5),rot('y',np.pi/2)))
        o=K(u,c('So this is'),1.5)
        P+=[slab((-4.7,-1.85,0),(11,.25,3),rgb('7b5a3c')),slab((5.8,-1.85,0),(9,.25,3),rgb('7b5a3c'))]
        for i in range(4):P.append(place(closed_book(('2f7fc4','c4507f')[i%2],.62),((2.2,3.0,8.8,9.6)[i],0,0),1.05,rot('y',np.pi/2)))
        if o>0:P.append(place(open_book(hl=(1,3,7)),(5.9,.3,1.2),.95*lerp(.2,1,o),rot('x',-.15)))
    lab=[L('tight',860,.6,u,46,ROSE,500,c('The recipe is')),L('loose',860,c('And here'),u,46,MINT,1420,c('The recipe is'))]
    lab+=heads(u,c,('Here is a',''),('Now send','send in the reader'),('At the loose','loose: the reader slips in',58,MINT),('At the tight','tight: nowhere to land',58,ROSE),('The recipe is','the recipe is still there'),('But it is a book','a jammed shelf'),('So this is','choice 1: which shelves are loose',62,GLD))
    if shelf>0:P.append(lamp((0,3,5),rgb('ffc58a')*1.2,12.));return rooms.frame(P,rooms.study(u,'night'),[np.sin(u*.15)*1.4,1.2,18],[0,.6,0],ap=2.6,lab=lab)
    return out(np.concatenate(P),[np.sin(u*.15)*1.4,1.4,19],ap=1.5,lab=lab)
def s_promoter(u,d,t,c):
    P=[dust(t)];h=A(u,c('Just before most'));g=A(u,c('Say the shelf'));no=K(u,c('No heading'),.8)
    P.append(duplex(gline(u*.0,0),.62,0,hl=[(.30,.40,MARK,.7*h*(1-no)),(.42,.86,GOLD,.35*g)]))
    P.append(glow([-3.9,0,.2],2.4,MARK,.4*h*(1-no)))
    for i,(col,off) in enumerate((('ff8f5a',(-4.5,1.15,.6)),('5fc8a0',(-3.5,-1.1,.7)),('5aa8ff',(-3.1,1.2,.3)))):
        k=K(u,c('Helper proteins')+i*.5,1.3)*(1-no)
        if k>0:P.append(blob(lerp(v3(-9+i*5,7*(1 if i!=1 else -1),3),v3(*off),k),.6,col,10+i,n=6))
    k=K(u,c('They call'),1.8);run=max(0,(u-c('Then it sets'))/4.2);x=lerp(-3.4,5.2,min(1,run))
    if k>0:
        q=lerp(v3(4,8,4),v3(x,.1,1.0),k)+[0,no*8,0];P.append(reader(q,1.15))
        if x>-1.4 and no<=0:P.append(tube(np.stack([np.linspace(-1.6,x,40),-1.1-np.linspace(1.6,.2,40)+np.sin(np.linspace(0,9,40)+u)*.18,np.full(40,1.2)],1),.1,MRNA,.4))
    lab=heads(u,c,('Say the shelf','where does the reader begin?'),('Just before most','start here',64,PINK),('It is called','PROMOTER  =  the heading',76,PINK),('Think of it','it sits just above the recipe'),('Helper proteins','helpers recognise the heading'),('They call','they call the reader over'),('Then it sets','and it sets off'),('No heading','no heading, (almost) no reading',58,ROSE))
    lab+=[L('heading',780,c('Just before most'),u,42,PINK,560,c('No heading')),L('recipe',780,c('Say the shelf')+.5,u,42,GLD,1210)]
    return out(np.concatenate(P),[np.sin(u*.14)*1.2,.8,17.5],ap=1.6,lab=lab)
def s_enhancer(u,d,t,c):
    P=[dust(t)];n=160;f=np.linspace(0,1,n);b=K(u,c('The thread bends'),3.6);q0=K(u,c('In another cell'),1.5);b*=1-q0
    st=np.stack([lerp(-11,11,f),np.sin(f*9)*.5-1.2,np.cos(f*7)*.5],1)
    g=np.clip((f-.12)/.5,0,1);loop=st.copy();th=g*2*np.pi;loop[:,0]=np.where(f<.12,lerp(-11,-.4,f/.12),np.where(f>.62,lerp(.5,11,(f-.62)/.38),-.0-3.6*np.sin(th)*(1-.0*g)));loop[:,1]=np.where((f>=.12)&(f<=.62),-1.2+2.7*(1-np.cos(th)),-1.2);loop[:,2]=np.where((f>=.12)&(f<=.62),lerp(1.2,-.0,g),np.where(f<.12,1.2,0))
    path=lerp(st,loop,b);e=A(u,c('A sticky note'));h=1-.7*q0
    P.append(duplex(path,.42,0,hl=[(.09,.15,rgb('7cf05a'),.9*e*h),(.60,.66,MARK,.7),(.67,.9,GOLD,.2+.35*b)]))
    en=path[int(.12*n)];pr=path[int(.63*n)];ge=path[int(.78*n)]
    P+=[glow(en,2.0,rgb('7cf05a'),.5*e*h),glow(pr,1.6,MARK,.4),glow(ge,3.0,GOLD,.06+.2*b)]
    if e>0 and q0<.5:P.append(blob(en+[0,.75,.3],.55*e,'7cf05a',14,n=6))
    P.append(blob(pr+[0,.8,.4],.6,'b48cff',3))
    rate=lerp(.35,1.9,b)*(1-q0)
    for j in range(9):
        ph=((u*.22+j/9)%1);
        if j<9*min(1,rate/1.9)+.01:xq=np.linspace(-.75,.75,24)*np.sin(ph*np.pi)**.5;P.append(tube(np.stack([xq,.16*np.sin(xq*7+u*2+j),0*xq],1)@rot('z',.5*np.sin(j*1.7)).T+ge+v3(np.sin(j*2.4)*2.2,1.0+ph*5.2,1+np.cos(j)),.085,MRNA,.35))
    lab=heads(u,c,('But a heading','where to start, but not how much'),('For that','sticky notes',64,MINT),('A sticky note','“make plenty of this one”',60,MINT),('These notes','ENHANCER  =  a sticky note',76,MINT),('An enhancer can','it can sit very far away'),('The thread bends','the thread bends'),('It loops','the note touches the heading'),('The reader starts','more copies are sent out',60,GLD),('In another cell','another cell: note ignored, recipe quiet',54,ROSE))
    return out(np.concatenate(P),[np.sin(u*.12)*1.2,1.6,20],[0,.8,0],ap=1.5,lab=lab)
# Idea: every recipe has a dimmer, and each cell sets it differently. Subject: brass lamps whose light rises and falls.
# Place: a papered study by night. Light: only the four lamps and the moon. Move: slow push; then the three cells side by side under their own lamps.
def s_dimmer(u,d,t,c):
    lab=[];e=c('In the eye cell');l=c('In the liver cell');m=c('In a muscle cell');al=c('And some are');x0=c('Using a recipe')
    names=[('catch light',SKY,'5fa8d8'),('clean blood',(255,165,120),'d9784f'),('pull',PINK,'c9506f'),('eat and repair',MINT,'4f9a7a')]
    sets_=[(e,(.95,.04,.05,.7)),(l,(.03,.93,.05,.72)),(m,(.04,.06,.95,.7))];v=np.array([.25,.6,.45,.7])+.12*np.sin(u*1.7+np.arange(4)*2)*(1-K(u,e,.6))
    for t0,s in sets_:v=lerp(v,np.array(s),K(u,t0,1.1))
    room,light=rooms.study(u,'night','6a6f86','3b3f56');m_=room[:,0]==6;room[m_,8:11]*=.22;light=dict(light,key=(.75,.76,1.0),fill=(.17,.17,.28));P=[room]
    def cellx(k,x,y,s,ang):
        if k==0:return [place(eye_cell(),(x,y+.2,0),1.05*s,rot('y',ang))]
        if k==1:return [place(liver_cell(),(x,y,0),1.05*s,rot('y',np.sin(ang)*.4))]
        w=1+.07*np.sin(u*2.2);return [place(muscle_cell(),(x,y+(1-q)*1.5*s,0),.9*s,np.diag([w,1/w,1])) for q in range(3)]
    w=K(u,x0-.4,1.6)
    if w<1:
        k=0 if u<l else 1 if u<m else 2
        if u>=e-.2:P+=cellx(k,-7.2-14*w,.2,1.,u*.3)
        for i,(nm,col,sh) in enumerate(names):
            x=lerp(-5.4,-2.7,K(u,e-.8,1.2))+i*lerp(3.6,3.45,K(u,e-.8,1.2));y=2.0+9*w;a=float(v[i]);P.append(rooms.pendant(x,y,0,sh,1.25,1.7*a,2.0+6.*a));P.append(glow([x,y-1.4,0],3.0*a+.01,rgb('ffc27a'),.34*a));sx,sy=scr(x,-1.35,0,18.5,.4);lab.append(T(nm,sx,sy,42,col,(1-w)*A(u,.4)*(.5+.5*a)))
    if w>0:
        for j in range(3):
            x=(j-1)*7.2;P+=cellx(j,x,-1.0-8*(1-w),.62,u*.3)
            for i in range(4):
                a=sets_[j][1][i];P.append(rooms.pendant(x+(i-1.5)*1.45,2.35+8*(1-w),0,names[i][2],.62,1.6*a,1.2+3.6*a))
    P.append(lamp((0,2.5,7),rgb('8fa8ff')*.55,14.))
    lab+=heads(u,c,('Put it all','every recipe has a dimmer',60),('Not only on','not just on or off'),('In the eye cell','eye cell',64,SKY),('In the liver cell','liver cell',64,(255,180,140)),('In a muscle cell','muscle cell',64,PINK),('And some are','some are up in every cell',58,MINT),('Using a recipe','GENE EXPRESSION  =  using a recipe',68,GLD),('And it can be','strong, or weak',64),('Same book.','same book, different settings',62,MINT))
    return rooms.frame(P,(np.zeros((0,13),np.float32),light),[np.sin(u*.12)*.8,.4,18.5],[0,.4,0],ap=1.8,bloom=.24,lab=lab)
def s_marks(u,d,t,c):
    P=[dust(t)];n=5;pos=np.stack([(np.arange(n)-2)*3.5,np.sin(np.arange(n)*1.9)*.55,np.cos(np.arange(n)*1.4)*.4],1);div=c('When the cell');lab=[]
    if u<div:
        P.append(chromatin(pos,1.35,3));k1=c('A cell can clip');k2=c('It can also clip');clr=c('Notice what')
        for i in range(n-1):
            m=lerp(pos[i],pos[i+1],.5)+[0,.55,.35]
            for j in (-1,0,1):
                a=K(u,k1+.3*i+.12*(j+1),.8)
                if a>0:p=m+[j*.42,.42+(1-a)*5,.2];P+=[cap(p,p-[0,.34*a,0],.05,WHITE),sph(p,.17,MARK,.8),glow(p,.6,MARK,.35)]
        for i,q in enumerate(pos):
            for j in range(3):
                a=K(u,k2+.25*i+.15*j,.8);g=(j-1)*.75-1.57;w=q+v3(np.cos(g)*1.5,np.sin(g)*1.5+.1*np.sin(u*2+i+j),.7);st=q+v3(np.cos(g)*.6,np.sin(g)*.6,.5)
                P.append(tube(np.stack([np.linspace(st[k],w[k],10)+np.sin(np.linspace(0,5,10)+j)*.07 for k in range(3)],1),.06,rgb('c0a4ff'),.2))
                if a>0:P+=[slab(w+[0,-(1-a)*5,0],(.34,.34,.16),rgb('7cf05a'),rot('z',u*.4+j),.5)]
        if u>clr:
            for j,l in enumerate('ATGCCGTAAG'):P.append(glyph([(j-4.5)*1.35,-3.2,1.2],.52*A(u,clr+.08*j,.4),l,BASE[l]*1.6))
        eye=[np.sin(u*.18)*1.5,.7,16.5]
    else:
        k=K(u,div+.6,3);e=K(u,c('This layer'),1)
        for s in (-1,1):
            x=s*4.2*k;P.append(cell((x,.3,0),3.5,'ff9a6a',False,3));q=np.stack([(np.arange(4)-1.5)*1.25,np.sin(np.arange(4)*1.9)*.5,np.zeros(4)],1)+[x,.3,0]
            if k>.12 or s>0:
                P.append(chromatin(q,.72,3))
                for i in range(4):
                    a=1 if s<0 else (K(u,div+2.6+i*.3,.6) if i!=2 else 0)
                    if a>0:P+=[sph(q[i]+[.6,.75,.4],.15*a,MARK,.8),glow(q[i]+[.6,.75,.4],.5,MARK,.35*a),slab(q[i]+[0,-.95,.4],(.24*a,.24*a,.12),rgb('7cf05a'),em=.5)]
        eye=[np.sin(u*.18)*1,.5,17.5]
    lab+=heads(u,c,('How does a cell','how does a cell remember?'),('Partly, with','with bookmarks',64),('A cell can clip','small chemical tags on the DNA'),('A common one','METHYL GROUP',72,PINK),('Near a heading','often means: leave this page closed',56,PINK),('It can also','tags on the spools: “keep this shelf open”',54,MINT),('Notice what','what has changed?'),('The letters','not the letters',68),('When the cell','many tags are copied too'),('This layer','EPIGENETICS',88,GLD),('So, notes','notes on top of the text',64,GLD))
    return out(np.concatenate(P),eye,ap=1.6,lab=lab)
# schematic outline of the Netherlands (illustration, not survey data)
NL=np.array([(51.37,3.37),(51.42,3.53),(51.45,3.46),(51.55,3.43),(51.60,3.52),(51.61,3.68),(51.68,3.67),(51.74,3.74),(51.74,3.93),(51.82,3.85),(51.85,4.00),(51.90,4.02),(51.98,4.10),(52.11,4.26),(52.25,4.42),(52.37,4.52),(52.46,4.56),(52.62,4.61),(52.80,4.66),(52.96,4.73),(52.94,4.92),(52.95,5.06),(53.07,5.33),(53.17,5.41),(53.25,5.52),(53.32,5.75),(53.40,5.95),(53.41,6.20),(53.42,6.50),(53.46,6.75),(53.44,6.87),(53.33,6.95),(53.24,7.07),(53.24,7.20),(53.00,7.21),(52.83,7.06),(52.65,7.05),(52.64,6.75),(52.55,6.70),(52.47,6.72),(52.43,6.95),(52.37,7.06),(52.24,7.06),(52.23,6.90),(52.11,6.73),(52.04,6.83),(51.96,6.80),(51.90,6.70),(51.90,6.40),(51.84,6.32),(51.86,6.15),(51.76,5.97),(51.70,6.04),(51.56,6.10),(51.50,6.21),(51.36,6.22),(51.24,6.07),(51.17,6.10),(51.05,5.95),(50.98,6.02),(50.92,6.04),(50.85,6.06),(50.75,6.02),(50.76,5.70),(50.80,5.65),(50.96,5.74),(51.15,5.82),(51.18,5.65),(51.26,5.50),(51.28,5.24),(51.41,5.08),(51.43,4.93),(51.50,4.85),(51.43,4.76),(51.49,4.65),(51.43,4.53),(51.47,4.40),(51.36,4.37),(51.36,4.23),(51.24,4.18),(51.28,3.95),(51.21,3.86),(51.25,3.55)])
IJ=np.array([(52.93,5.08),(53.05,5.33),(52.95,5.41),(52.87,5.38),(52.84,5.57),(52.84,5.70),(52.72,5.72),(52.60,5.78),(52.52,5.83),(52.40,5.68),(52.33,5.45),(52.31,5.22),(52.35,5.08),(52.43,5.05),(52.52,5.07),(52.64,5.07),(52.69,5.27),(52.76,5.24),(52.77,5.10)])
ISLES=[np.array(q) for q in ([(53.00,4.74),(53.05,4.72),(53.18,4.86),(53.13,4.90),(53.02,4.82)],[(53.23,4.88),(53.28,4.98),(53.31,5.08),(53.27,5.03)],[(53.36,5.17),(53.42,5.32),(53.44,5.55),(53.39,5.42)],[(53.43,5.62),(53.47,5.78),(53.46,5.95),(53.43,5.80)],[(53.47,6.10),(53.50,6.22),(53.50,6.33),(53.47,6.22)])]
WEST=np.array([(51.82,3.85),(51.85,4.00),(51.90,4.02),(51.98,4.10),(52.11,4.26),(52.25,4.42),(52.37,4.52),(52.46,4.56),(52.62,4.61),(52.80,4.66),(52.96,4.73),(52.94,4.92),(52.93,5.05),(52.77,5.10),(52.76,5.24),(52.69,5.27),(52.64,5.07),(52.52,5.07),(52.43,5.05),(52.35,5.08),(52.31,5.22),(52.22,5.35),(52.08,5.45),(51.96,5.35),(51.92,5.02),(51.82,4.90),(51.72,4.65),(51.70,4.30)])
def geo(p,cx=620,cy=515,s=232):p=np.atleast_2d(p);return np.stack([cx+(p[:,1]-5.3)*s*.62,cy-(p[:,0]-52.1)*s],1)
def s_famine(u,d,t,c):
    bit=c('Then the winter')
    P=[glow(np.random.default_rng(3).random((160,3))*[26,20,6]-[13,10+0,2]-[0,(u*.7)%1.,0],.09,WHITE,.7)];lab=[];r=c('Official rations');w=c('Some women');y=c('About sixty');a=A(u,.4,.8,bit-.3);yr=u>=y;room=None
    if u>=bit:room=rooms.kitchen_room(u,'day' if yr else 'grey');P=[]
    if a>0:
        bl=A(u,c('In the western'),.8)*a
        lab+=[poly(geo(NL),(58,72,116,235),a,(150,175,235,255),3),poly(geo(WEST),(226,96,96,225),bl,(255,170,160,255),3),poly(geo(IJ),(24,36,70,255),a,(150,175,235,255),3)]+[poly(geo(q),(58,72,116,235),a,(150,175,235,255),2) for q in ISLES]+[T('North Sea',330,330,34,(140,165,225),a),T('Belgium',470,868,30,(140,165,225),a),T('Germany',985,640,30,(140,165,225),a),T('Amsterdam',690,452,26,WHT,a),disc(*geo((52.37,4.90))[0],7,(255,255,255,255),a),T('the west',335,505,36,ROSE,bl)]
    if bit<=u<w:
        a=A(u,bit,.6,w-.3);P+=[rooms.table(1.2,9.2,-1.3,1.2,'8a5a36',2.2),mat(lathe([(.02,0),(.3,.02),(.62,.42),(.66,.44),(.6,.4),(.0,.14)],rgb('efe2c4')*.9,(3.2,-1.3,1.4),36,I3*1.25,gloss=.6),'paint'),rooms.chair((5.6,-3.8,-.3),np.pi*0,1.05)]
        P+=[cap([8.2,-1.3,1.2],[8.2,-.55,1.2],.13,rgb('efe2c4'),.2),sph([8.2,-.33,1.2],.09,rgb('ffd070'),2.4),glow([8.2,-.3,1.2],.8,rgb('ffa040'),.6),lamp([8.2,.1,1.8],rgb('ffa04a')*1.8,7.)]
        k=np.clip((u-r)/3.4,0,1)
        for i in range(12):
            on=i>=int(round(8*k));x,yy=1240+(i%4)*150,360+(i//4)*150;fa=a*A(u,bit+.6,.8);x=330+(i%6)*150;yy=250+(i//6)*145
            lab+=[box(x,yy,120,116,(196,170,122,255) if on else (52,54,74,255),fa,10,(110,88,56,255) if on else (80,84,110,255)),T('ration',x,yy-18,26,(60,42,24) if on else (105,110,140),fa,flat=True),T('1 day',x,yy+20,24,(60,42,24) if on else (105,110,140),fa,flat=True)]
        lab+=[T('under 1,000 calories a day',705,520,46,ROSE,a*A(u,r+.5))]
    if u>=w:
        k=K(u,y,1.4);z=lerp(-1.5,0,k)
        if u<y:
            P+=[person(-3.8,'woman','8fb8ff',1.4,-3.8,1.,skin='fair',hair='brown',style='bun',fit='dress',build='expecting',pose='clasp'),person(0,'woman','ff9fc0',1.4,-3.8,1.,skin='light',hair='blond',style='bob',fit='dress',build='expecting',pose='hip'),person(3.8,'woman','ffd38a',1.4,-3.8,1.,skin='fair',hair='dark',style='long',fit='dress',build='expecting',pose='rest')]
            b=c('And because');lab+=[box(960,200,1280,70,(30,38,76,255),A(u,b),12)]+[box(960+(-.18+.18)*1280,200,300,70,(214,92,92,255),A(u,b),12),T('famine',960,200,36,WHT,A(u,b)),T('1944',420,200,40,SOFT,A(u,b)),T('1945',1500,200,40,SOFT,A(u,b))]
        else:
            P+=[person(-7.6,'woman','ff9f8a',1.4,-3.8,1.,skin='fair',hair='grey',style='bun',fit='jumper',pose='rest'),person(-3.6,'woman','8fd0ff',1.4,-3.8,1.,skin='fair',hair='grey',style='bob',fit='shirt',pose='clasp')];s=c('At one gene');o=c('Other studies')
            lab+=[T('conceived in the famine',285,265,32,ROSE,A(u,y+.4,.5)),T('her sister: not exposed',735,265,32,SKY,A(u,y+.9,.5))]
            lab.append(box(1395,470,860,680,(16,22,38,215),A(u,s+.1,.5,o-.4),24))
            for i,(nm,v,col) in enumerate((('exposed',.488,(255,150,130)),('sibling',.515,(140,205,255)))):
                x=1230+i*330;aa=A(u,s+.3+i*.4,.6,o-.4);h=v*820*K(u,s+.3+i*.4,1.4);lab+=[box(x,740-h/2,170,h,col+(255,),aa,10),T(nm,x,785,36,col,aa),T(('48.8%','51.5%')[i],x,740-h-34,38,WHT,aa)]
            lab+=[T('chemical tag at one growth gene (IGF2), on average',1395,205,34,SOFT,A(u,s+.3,.5,o-.4))]
            for i,(k_,s_) in enumerate(((0,'on average, more obesity'),(1.6,'on average, more heart disease'))):lab+=tag(s_,1380,430+i*130,A(u,o+2+k_),44)
    lab+=heads(u,c,('Can life','can life itself leave marks?',64),('It was late','winter 1944–45',66),('It is remembered','the HUNGER WINTER',76),('Some women','some women were pregnant',56),('And because','a short, sharply dated famine',50),('About sixty','about 60 years on',62),('At one gene','a small difference: about 5% less',56,GLD),('Other studies','exposed early in the womb',56))
    if room:return rooms.frame(P,room,[.3*np.sin(u*.2),.4,18.5],[0,.2,0],ap=2.0,lab=lab)
    return out(np.concatenate(P),[0,.2,18.5],ap=1.2,bg=(rgb('161a24'),rgb('56627a')),lab=lab)
def s_caution(u,d,t,c):
    P=[dust(t)];lab=[];w=c('When eggs');a=1-K(u,w,.7);dt=c('So draw')
    a2=max(a,A(u,dt));y=500
    pr=A(u,c('It did not look'))
    for x,s,col in ((430,'hunger before birth',ROSE),(960,'different tags',PINK),(1490,'later illness',GLD)):lab+=[box(x,y,420,150,(20,26,58,235),a2,24,col+(255,),4),T(s,x,y,37,col,a2)]
    for x in (665,1195):lab.append(seg(x-12,y,x+72,y,(235,240,255,255),7,a2,dash=0 if x<900 else 12,head=26))
    lab.append(T('?',1225,430,64,GLD,a2*max(pr,.0)))
    b=c('A hungry');g=c('The differences are')
    for i,s in enumerate(('cold','fear','infection')):lab+=tag(s,660+i*300,740,A(u,b+.7+i*.6,.5,g-.3),40)
    e=A(u,g,.5,w-.4)
    if e>0:
        xs=np.linspace(-3,3,80)
        for m,col in ((-.18,(255,140,130)),(.18,(140,205,255))):
            p=np.stack([960+(xs+m)*120,880-150*np.exp(-(xs)**2/1.6)],1);lab.append(poly(p,None,e,col+(255,),5,False))
        lab+=[T('two groups, mostly overlapping',960,660,34,SOFT,e)]
    if w+.6<=u<dt-.1:
        k=K(u,w+1.5,2.6);nx=17
        P.append(helixH(17,0,-30*K(u,dt-.8,.7),r=.7*(1-.98*K(u,dt-.8,.7)),spin=u*.4))
        for i in range(nx):
            x=(i-8)*.95;go=np.clip(k*1.25-i/nx*.4,0,1);stay=i in(6,) and u<dt-.8;q=v3(x,1.25+(0 if stay else go*9),.6);al=1 if stay else 1-go
            if al>0:P+=[sph(q,.2*max(al,.01),MARK,.8),glow(q,.7,MARK,.4*al)]
        P.append(memb([lerp(-13,13,K(u,w+1.2,3.4)),.6,.4],1.9,rgb('9fe8ff'),.6,[[3,3,3]]))
    lab+=heads(u,c,('Stop there','careful',72,GLD),('The study found','a link: famine and tag',60),('It did not look','it did not look at illness',60),('So nobody','nobody showed that the tag made anyone ill',52,ROSE),('A hungry','other things came with that winter'),('The differences are','averages, not destinies',62),('And it does not','it does not show you rewrite your children',52),('When eggs','most tags are wiped each generation'),('In people','how much slips through? still open',58),('So draw','a dotted line, not a solid arrow',62,GLD))
    return out(np.concatenate(P),[0,.3,18],ap=1.4,lab=lab)
def s_recap(u,d,t,c):
    P=[dust(t)];lab=[];n=c('Now a made-up');v=c('But we have')
    if u<n:
        P.append(duplex(line3((9.4,-3.6,-1),(9.4,4.0,-1)),.85,u*.5))
        lab=glossary(u,[(c('A gene is'),'gene','a recipe'),(c('Histones are'),'histones','the spools'),(c('Histones are')+1.8,'chromatin','thread + spools, packaged'),(c('A promoter'),'promoter','the heading: start here'),(c('An enhancer is'),'enhancer','a sticky note: make more'),(c('Gene expression'),'gene expression','using a recipe, a little or a lot'),(c('Epigenetics is'),'epigenetics','bookmarks on top of the text')],170,100)
    elif u<v:
        lab=news(u,n,'Stress switches off a gene in mice',270)+decode(u,[(c('Switches off means'),'switches off','the recipe is used less'),(c('The letters did'),'the letters','not changed'),(c('And in mice'),'in mice','this was not tested in people')],510)
    else:
        k=K(u,c('The kitchen'),2);q=c('So how does')
        P+=[place(nucleus(),(lerp(0,-5.2,k),0,0),1.75,rot('y',u*.06))]
        P.append(place(open_book(hl=(1,3,8)),(lerp(0,-5.2,k),0,3.9),.5))
        if k>0:P+=[kitchen_at((5.6+(1-k)*9,.35,0),1.12,u,rot('y',-.22))]
        lab=[L('the kitchen',845,c('The kitchen')+.6,u,44,GLD,1440),*tag('the library',lerp(960,530,k),870,A(u,c('The master book')),36,color=LILAC)]+heads(u,c,('But we have',''),('The master book','the master book never leaves',60),('The kitchen','proteins are made outside',60),('So how does','how does a recipe get out?',68),('Next time','NEXT: THE READER AT WORK',76,LILAC))
    return out(np.concatenate(P),[0,.2,17.5],ap=1.4,lab=lab)
S=dict(open=s_open,gene=s_gene,islands=s_islands,spools=s_spools,packing=s_packing,promoter=s_promoter,enhancer=s_enhancer,dimmer=s_dimmer,marks=s_marks,famine=s_famine,caution=s_caution,recap=s_recap)
if __name__=='__main__':main(S)
