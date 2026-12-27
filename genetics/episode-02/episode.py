"""Episode 2: recipes and bookmarks (genes, packing, promoters, enhancers, epigenetics)."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','common'))
from kit import *
import kit
# ---------- props ----------
@lru_cache(None)
def eye_cell():
    q=rgb('6fb6e8');o=[(shapes.cone((0,-1.1,0),(0,.2,0),.42,.55),q,.01),(shapes.ell((0,-1.7,0),(.85,.95,.8)),q,.3),(shapes.cone((0,-2.4,0),(0,-3.6,0),.24,.16),q,.2),(shapes.ell((0,-3.8,0),(.55,.28,.45)),q,.2),(shapes.cone((0,.2,0),(0,.75,0),.3,.22),q,.15)]
    disc_=np.concatenate([shapes.mesh([(shapes.ell((0,1.0+i*.2,0),(.72,.075,.62)),rgb('9fd8ff')*(.8+.4*(i%2)),.01)],.05,.12,None,.3) for i in range(16)])
    return np.concatenate([shapes.mesh(o,.06,.06,None,.25),disc_])
@lru_cache(None)
def liver_cell():
    r=np.random.default_rng(4);q=rgb('d9785a')
    body=shapes.mesh([(shapes.ell((0,0,0),(2.1,1.9,1.2)),q,.01)]+[(shapes.ell((1.35*np.cos(a),1.25*np.sin(a),0),(.95,.9,1.0)),q*(.9+.2*r.random()),.3) for a in np.arange(6)*np.pi/3],.08,.05,None,.25)
    a=r.random((26,2))*[6.28,1];p=np.stack([np.cos(a[:,0])*(.8+a[:,1]),np.sin(a[:,0])*(.8+a[:,1]),np.full(26,1.0)],1);return np.concatenate([body,sph(p,.17,rgb('ffc27a'),.3)])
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
    P=[dust(t)]
    for s,mk in ((-1,eye_cell()),(1,liver_cell())):
        x=s*lerp(5.0,6.6,k);P.append(place(mk,(x,lerp(-6,.45,a),-1),.9*lerp(1,.78,k),rot('y',np.sin(u*.4)*.35)))
    if k>0:
        for s in (-1,1):P.append(place(open_book(hl=((s>0),2+3*(s>0),5+3*(s>0)) if m>.5 else None),(s*2.1*k+s*6*(1-k),lerp(.3,.1,k),1.5+k),.6*k,rot('y',-s*.18)))
    lab=[L('eye cell',880,c('One lives in your eye'),u,46,SKY,lerp(540,440,k),c('This is')),L('liver cell',880,c('One lives in your liver'),u,46,(255,180,140),lerp(1380,1480,k),c('This is'))]
    lab+=heads(u,c,('The eye cell','catches light',54,SKY),('The liver cell','cleans your blood',54,(255,180,140)),('They look','nothing alike'),('Yet open','the very same book'),('So how can','one book, two very different cells?'),('Because no','each cell reads only the pages it needs'),('This is the story','RECIPES AND BOOKMARKS',96))
    lab+=[L('Episode 2',205,c('This is the story')+.6,u,44,SOFT)]
    return out(np.concatenate(P),[np.sin(u*.15)*1.2,.4,lerp(18,16.5,u/d)],ap=1.6,bg=DARK,bloom=.22,lab=lab)
def s_gene(u,d,t,c):
    P=[dust(t)];g=K(u,c('This stretch'),1.2);k=K(u,c('It tells the cell'),2.5);far=K(u,c('Humans have'),2)
    if far<1:
        path=gline(u,1.6);P.append(duplex(path,.62,u*.5,hl=[(.33,.67,GOLD,.33*g)]))
        if g>0:P.append(glow([0,1.6,-.5],4.0,GOLD,.1*g))
        if k>0:
            n=46;ln=np.stack([(np.arange(n)-22.5)*.19,-.4+np.sin(np.arange(n)*.5)*.12,np.full(n,1.)],1);f=K(u,c('It tells the cell')+2.4,2.8);sh=lambda i:FOLDS[i]*1.15
            who=1 if u<c('One gene might')-.2 else 2;sw=K(u,c('Another, for'),1.2)
            q=lerp(ln,lerp(sh(who)@rot('y',u*.5).T,np.stack([np.linspace(-5,5,n),np.sin(np.arange(n)*.8+u)*.5,np.cos(np.arange(n)*.8+u)*.5],1),sw)+[0,-2.0,1],f);m=max(2,int(n*k));P.append(beads(q[:m],1.05))
            if c('One gene might')<u<c('Another, for'):P+=[sph([0,-2.0,2.6],.34,rgb('ff3030'),.8),glow([0,-2,2.6],1.3,rgb('ff5050'),.5)]
    else:
        for i in range(4):
            for j in range(9):P.append(place(closed_book(('7a4bd0','2f7fc4','c4507f','3a9a78','c48a2f')[(i*3+j)%5],.5),((j-4)*2.1,(i-1.5)*2.3-.35,-3),.62,rot('y',.45+.12*np.sin(u+i+j))))
    lab=heads(u,c,('Open one chapter','one passage, up close'),('This stretch','it works like a recipe',64,GLD),('It tells the cell','a recipe for a protein',64,GLD),('A gene.','GENE  =  a recipe',84,GLD),('One gene might','the recipe for carrying oxygen'),('Another, for','the recipe for strong hair'),('Humans have','about 20,000 protein recipes',72),('Roughly the same','about as many as a mouse',64))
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
        P=[dust(t)]
        for i in range(13):P.append(place(closed_book(('7a4bd0','2f7fc4','c4507f','3a9a78','c48a2f')[i%5],.62),((i-6)*(.68)-4.7,0,0),1.05,rot('y',np.pi/2)))
        o=K(u,c('So this is'),1.5)
        P+=[slab((-4.7,-1.85,0),(11,.25,3),rgb('7b5a3c')),slab((5.8,-1.85,0),(9,.25,3),rgb('7b5a3c'))]
        for i in range(4):P.append(place(closed_book(('2f7fc4','c4507f')[i%2],.62),((2.2,3.0,8.8,9.6)[i],0,0),1.05,rot('y',np.pi/2)))
        if o>0:P.append(place(open_book(hl=(1,3,7)),(5.9,.3,1.2),.95*lerp(.2,1,o),rot('x',-.15)))
    lab=[L('tight',860,.6,u,46,ROSE,500,c('The recipe is')),L('loose',860,c('And here'),u,46,MINT,1420,c('The recipe is'))]
    lab+=heads(u,c,('Here is a',''),('Now send','send in the reader'),('At the loose','loose: the reader slips in',58,MINT),('At the tight','tight: nowhere to land',58,ROSE),('The recipe is','the recipe is still there'),('But it is a book','a jammed shelf'),('So this is','choice 1: which shelves are loose',62,GLD))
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
        if j<9*min(1,rate/1.9)+.01:P.append(protein(j%5,ge+v3(np.sin(j*2.4)*2.2,1.0+ph*5.2,1+np.cos(j)),u+j,AMINO[2],.34*np.sin(ph*np.pi)**.5+.01))
    lab=heads(u,c,('But a heading','where to start, but not how much'),('For that','sticky notes',64,MINT),('A sticky note','“make plenty of this one”',60,MINT),('These notes','ENHANCER  =  a sticky note',76,MINT),('An enhancer can','it can sit very far away'),('The thread bends','the thread bends'),('It loops','the note touches the heading'),('The reader starts','more gets made',64,GLD),('In another cell','another cell: note ignored, recipe quiet',54,ROSE))
    return out(np.concatenate(P),[np.sin(u*.12)*1.2,1.6,20],[0,.8,0],ap=1.5,lab=lab)
def s_dimmer(u,d,t,c):
    P=[dust(t)];lab=[];e=c('In the eye cell');l=c('In the liver cell');m=c('In a muscle cell');al=c('And some are');x0=c('Using a recipe')
    names=[('catch light',(120,205,255)),('clean blood',(255,165,120)),('pull',(255,120,150)),('eat and repair',(150,235,200))]
    sets=[(e,(.95,.04,.05,.7)),(l,(.03,.93,.05,.72)),(m,(.04,.06,.95,.7))];v=np.array([.25,.6,.45,.7])+.12*np.sin(u*1.7+np.arange(4)*2)*(1-K(u,e,.6))
    for t0,s in sets:v=lerp(v,np.array(s),K(u,t0,1.1))
    b=1-K(u,x0,.6)
    if e<=u<l:P.append(place(eye_cell(),(-7.3,.6,0),1.05,rot('y',u*.3)))
    if l<=u<m:P.append(place(liver_cell(),(-7.3,.4,0),1.1,rot('y',np.sin(u*.4)*.4)))
    if m<=u<al+.2 or al<=u<x0:
        w=.22*np.sin(u*2.2);
        for j in range(7):P.append(tube(line3((-7.3-2.6+w,1.6-j*.45,np.sin(j*1.3)*.5),(-7.3+2.6-w,1.6-j*.45,np.sin(j*1.3)*.5),30),.24+.03*w,rgb('e0506a')*(.8+.1*(j%3)),.12))
    if u<x0+.6:
        px=960 if u<e-.2 else 1230
        lab.append(box(px,520,1120,620,(12,16,40,215),b,28,(90,120,210,255)))
        for i,(nm,col) in enumerate(names):lab+=slider(px-405+i*270,480,380,float(v[i]),col,b,nm,30)
    else:
        for j,(mk,x,cl_) in enumerate(((eye_cell(),-6,0),(liver_cell(),0,1),(None,6,2))):
            if mk is not None:P.append(place(mk,(x,.95,0),.6,rot('y',np.sin(u*.4)*.4)))
            else:
                for i in range(6):P.append(tube(line3((x-1.7,2.0-i*.42,0),(x+1.7,2.0-i*.42,0),20),.22,rgb('e0506a')*(.8+.1*(i%3)),.12))
            vs=sets[j][1]
            for i in range(4):
                xx=960+x*78+(i-1.5)*58;lab+=[box(xx,790,40,120,(30,38,76,255),1,8),box(xx,790+60-60*vs[i],40,max(6,120*vs[i]),names[i][1]+(255,),1,8)]
    lab+=heads(u,c,('Put it all','every recipe has a dimmer',60),('Not only on','not just on or off'),('In the eye cell','eye cell',64,SKY),('In the liver cell','liver cell',64,(255,180,140)),('In a muscle cell','muscle cell',64,PINK),('And some are','some are up in every cell',58,MINT),('Using a recipe','expressing a gene  =  using the recipe',60),('How strongly','GENE EXPRESSION  =  how strongly',70,GLD))
    lab+=[L('same book, different settings',190,c('Same book.'),u,50,MINT)]
    return out(np.concatenate(P),[np.sin(u*.12)*.8,.4,18],ap=1.4,lab=lab)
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
NL=np.array([(51.37,3.37),(51.6,3.45),(51.85,3.95),(52.1,4.25),(52.45,4.55),(52.95,4.73),(52.9,5.05),(52.65,5.15),(52.4,5.05),(52.35,5.35),(52.5,5.75),(52.75,5.7),(52.88,5.4),(53.2,5.42),(53.4,6.1),(53.45,6.85),(53.2,7.2),(52.85,7.05),(52.6,6.75),(52.4,7.0),(52.1,6.75),(51.95,6.7),(51.85,6.1),(51.5,6.2),(51.2,6.07),(50.95,6.05),(50.77,5.9),(50.78,5.68),(51.15,5.75),(51.28,5.25),(51.45,5.0),(51.45,4.65),(51.4,4.3),(51.25,3.8)])
def geo(p,cx=600,cy=520,s=225):p=np.atleast_2d(p);return np.stack([cx+(p[:,1]-5.3)*s*.62,cy-(p[:,0]-52.1)*s],1)
def s_famine(u,d,t,c):
    P=[glow(np.random.default_rng(3).random((160,3))*[26,20,6]-[13,10+0,2]-[0,(u*.7)%1.,0],.09,WHITE,.7)];lab=[];r=c('Official rations');w=c('Some women');y=c('About sixty');a=A(u,.4,.8,w-.4)
    if a>0:
        west=np.array([(51.85,3.95),(52.1,4.25),(52.45,4.55),(52.95,4.73),(52.9,5.05),(52.65,5.15),(52.4,5.05),(52.1,5.1),(51.85,4.9)]);bl=A(u,c('In the western'),.8)*a
        lab+=[poly(geo(NL),(58,72,116,235),a,(150,175,235,255),3),poly(geo(west),(226,96,96,215),bl,(255,170,160,255),3),T('western Netherlands',600,890,38,ROSE,bl)]
        k=np.clip((u-r)/3.4,0,1)
        for i in range(12):
            on=i>=int(round(8*k));x,yy=1240+(i%4)*150,360+(i//4)*150;fa=a*A(u,c('In the western')+.6,.8)
            lab+=[box(x,yy,120,116,(196,170,122,255) if on else (52,54,74,255),fa,10,(110,88,56,255) if on else (80,84,110,255)),T('ration',x,yy-18,26,(60,42,24) if on else (105,110,140),fa,flat=True),T('1 day',x,yy+20,24,(60,42,24) if on else (105,110,140),fa,flat=True)]
        lab+=[T('under 1,000 calories a day',1465,830,46,ROSE,a*A(u,r+.5))]
    if u>=w:
        k=K(u,y,1.4);z=lerp(-1.5,0,k)
        if u<y:
            P+=[person(-3.6,'woman','8fb8ff',1.4,-3.4),person(0,'woman','ff9fc0',1.4,-3.4),person(3.6,'woman','ffd38a',1.4,-3.4)]
            b=c('And because');lab+=[box(960,200,1280,70,(30,38,76,255),A(u,b),12)]+[box(960+(-.18+.18)*1280,200,300,70,(214,92,92,255),A(u,b),12),T('famine',960,200,36,WHT,A(u,b)),T('1944',420,200,40,SOFT,A(u,b)),T('1945',1500,200,40,SOFT,A(u,b))]
        else:
            P+=[person(-7.6,'man','ff9f8a',1.4,-3.4),person(-3.6,'woman','8fd0ff',1.4,-3.4)];s=c('At one gene');o=c('Other studies')
            lab+=[T('conceived in the famine',340,225,32,ROSE,A(u,y+.4,.5)),T('not exposed',664,225,32,SKY,A(u,y+.9,.5))]
            for i,(nm,v,col) in enumerate((('exposed',.488,(255,150,130)),('sibling',.515,(140,205,255)))):
                x=1230+i*330;aa=A(u,s+.3+i*.4,.6,o-.4);h=v*820*K(u,s+.3+i*.4,1.4);lab+=[box(x,740-h/2,170,h,col+(255,),aa,10),T(nm,x,785,36,col,aa),T(('48.8%','51.5%')[i],x,740-h-34,38,WHT,aa)]
            lab+=[T('chemical tag at one growth gene (IGF2), on average',1395,205,34,SOFT,A(u,s+.3,.5,o-.4))]
            for i,(k_,s_) in enumerate(((0,'on average, more obesity'),(1.6,'on average, more heart disease'))):lab+=tag(s_,1380,430+i*130,A(u,o+2+k_),44)
    lab+=heads(u,c,('Can life','can life itself leave marks?',64),('It was late','winter 1944–45',66),('It is remembered','the HUNGER WINTER',76),('Some women','some women were pregnant',56),('And because','a short, sharply dated famine',50),('About sixty','about 60 years on',62),('At one gene','a small difference: about 5% less',56,GLD),('Other studies','exposed early in the womb',56))
    return out(np.concatenate(P),[0,.2,18.5],ap=1.2,bg=(rgb('070a12'),rgb('26324a')),lab=lab)
def s_caution(u,d,t,c):
    P=[dust(t)];lab=[];w=c('When eggs');a=1-K(u,w,.7);dt=c('So draw')
    a2=max(a,A(u,dt));y=500
    pr=A(u,c('It did not prove'))
    for x,s,col in ((430,'hunger before birth',ROSE),(960,'different tags',PINK),(1490,'later illness',GLD)):lab+=[box(x,y,420,150,(20,26,58,235),a2,24,col+(255,),4),T(s,x,y,37,col,a2)]
    for x in (665,1195):lab.append(seg(x-12,y,x+72,y,(235,240,255,255),7,a2,dash=0 if pr<.5 else 12,head=26))
    b=c('A hungry');g=c('The differences are')
    for i,s in enumerate(('cold','fear','infection')):lab+=tag(s,660+i*300,740,A(u,b+.7+i*.6,.5,g-.3),40)
    e=A(u,g,.5,w-.4)
    if e>0:
        xs=np.linspace(-3,3,80)
        for m,col in ((-.18,(255,140,130)),(.18,(140,205,255))):
            p=np.stack([960+(xs+m)*120,880-150*np.exp(-(xs)**2/1.6)],1);lab.append(poly(p,None,e,col+(255,),5,False))
        lab+=[T('two groups, mostly overlapping',960,660,34,SOFT,e)]
    if w<=u<dt+.4:
        k=K(u,w+1.5,2.6);nx=17
        P.append(helixH(17,0,0,r=.7,spin=u*.4))
        for i in range(nx):
            x=(i-8)*.95;go=np.clip(k*1.25-i/nx*.4,0,1);stay=i in(6,);q=v3(x,1.25+(0 if stay else go*9),.6);al=1 if stay else 1-go
            if al>0:P+=[sph(q,.2*max(al,.01),MARK,.8),glow(q,.7,MARK,.4*al)]
        P.append(memb([lerp(-13,13,K(u,w+1.2,3.4)),.6,.4],1.9,rgb('9fe8ff'),.6,[[3,3,3]]))
    lab+=heads(u,c,('Stop there','careful',72,GLD),('The study found','a link…',64),('It did not prove','…is not proof of the cause',60,ROSE),('A hungry','other things came with that winter'),('The differences are','averages, not destinies',62),('And it does not','it does not show you rewrite your children',52),('When eggs','most tags are wiped each generation'),('In people','how much slips through? still open',58),('So draw','a dotted line, not a solid arrow',62,GLD))
    return out(np.concatenate(P),[0,.3,18],ap=1.4,lab=lab)
def s_recap(u,d,t,c):
    P=[dust(t)];lab=[];n=c('Now a made-up');v=c('But we have')
    if u<n:
        P.append(duplex(line3((10.3,-8,-2),(10.3,8,-2)),.9,u*.5))
        lab=glossary(u,[(c('A gene is'),'gene','a recipe'),(c('Histones are'),'histones','the spools'),(c('Histones are')+1.8,'chromatin','thread + spools, packaged'),(c('A promoter'),'promoter','the heading: start here'),(c('An enhancer is'),'enhancer','a sticky note: make more'),(c('Gene expression'),'gene expression','how strongly a recipe is used'),(c('Epigenetics is'),'epigenetics','bookmarks on top of the text')],170,100)
    elif u<v:
        lab=news(u,n,'Stress switches off a gene in mice',270)+decode(u,[(c('Switches off means'),'switches off','the recipe is used less'),(c('The letters did'),'the letters','not changed'),(c('And in mice'),'in mice','not shown in people yet')],510)
    else:
        k=K(u,c('The kitchen'),2);q=c('So how does')
        P+=[place(nucleus(),(lerp(0,-5.2,k),0,0),1.75,rot('y',u*.06))]
        P.append(place(open_book(hl=(1,3,8)),(lerp(0,-5.2,k),0,3.9),.5))
        if k>0:P+=[place(np.concatenate([slab((0,-.9,0),(4.6,.3,2),rgb('caa27a')),slab((0,-1.9,0),(4.2,1.7,1.7),rgb('6b7fae')),slab((-1.1,-.45,.2),(.9,.6,.9),rgb('d7dce8'),gloss=.5),slab((1.2,-.62,.2),(1.3,.25,.9),rgb('9fd8a0'))]),(6.2+(1-k)*8,.6,0),1.15,rot('y',-.3))]
        lab=[L('the kitchen',830,c('The kitchen')+.6,u,44,GLD,1470),*tag('the library',lerp(960,530,k),870,A(u,c('The master book')),36,color=LILAC)]+heads(u,c,('But we have',''),('The master book','the master book never leaves',60),('The kitchen','proteins are made outside',60),('So how does','how does a recipe get out?',68),('Next time','NEXT: THE READER',76,LILAC))
    return out(np.concatenate(P),[0,.2,17.5],ap=1.4,lab=lab)
S=dict(open=s_open,gene=s_gene,islands=s_islands,spools=s_spools,packing=s_packing,promoter=s_promoter,enhancer=s_enhancer,dimmer=s_dimmer,marks=s_marks,famine=s_famine,caution=s_caution,recap=s_recap)
if __name__=='__main__':main(S)
