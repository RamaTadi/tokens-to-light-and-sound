"""Episode 6: Darwin's missing page (natural selection, and four tests of it written in DNA)."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','common'))
from kit import *
from creatures import *
import rooms,sets
from rooms import FL,block,base
from mini import torus,lathe,blocks,stitches,grid
NONE=np.zeros((0,13),np.float32);BRASS=rgb('c9973f');RD=rgb('ff4a5a');CORAL=rgb('ff6a5a');BIG=rgb('d9743a');SMALL=rgb('3f9fc8')
def hop(a,b,k,h=1.):return lerp(np.array(a,float),np.array(b,float),k)+v3(0,np.sin(np.clip(k,0,1)*np.pi)*h,0)
def paper(w,h,col='f3ead6'):return mat(blocks([(0,0,0)],[(w,h,.05)],rgb(col),.02),'paper')
def ink(x0,x1,y,z=.05,r=.035,col='6a5a50'):return cap([x0,y,z],[x1,y,z],r,rgb(col),.02)
# ---------- props ----------
@lru_cache(None)
def sieve():
    """turned wooden ring with a woven bottom, seen a little from above; radius 2"""
    o=[mat(lathe([(1.95,-.38),(2.12,-.36),(2.12,.36),(1.95,.38),(1.95,-.38)],rgb('b9793f'),(0,0,0),70,gloss=.6),'wood')]+[torus((0,y,0),2.14,.05,BRASS,M=rot('x',np.pi/2),n=70,k=8,gloss=.8) for y in (-.2,.2)]
    v=np.arange(-1.75,1.8,.35)
    for a in v:
        w=np.sqrt(max(.01,1.95**2-a*a));o+=[cap([a,-.3,-w],[a,-.3,w],.03,rgb('d8c49a'),.05),cap([-w,-.3,a],[w,-.3,a],.03,rgb('d8c49a'),.05)]
    return np.concatenate(o)
@lru_cache(None)
def _slot():
    """walnut and brass slot machine without its drums; about 4 wide, base at y=0"""
    w=rgb('6a3a24');o=[mat(blocks([(0,.35,0),(0,2.6,-.35),(0,4.7,-.2)],[(4.4,.7,2.4),(4.0,4.,1.5),(4.2,.5,1.9)],w,.14,gloss=.6),'wood'),mat(blocks([(0,3.0,.43)],[(3.5,1.9,.12)],BRASS,.08,gloss=.9),'paint'),mat(blocks([(0,1.35,.5)],[(2.6,.7,.12)],BRASS*.8,.06,gloss=.9),'paint'),mat(blocks([(0,.8,1.1)],[(2.6,.16,1.0)],BRASS,.05,gloss=.9),'paint')]
    o+=[mat(blocks([(x,3.0,.5)],[(.98,1.5,.06)],rgb('f3ead6'),.03),'paper') for x in (-1.1,0,1.1)]
    o+=[sph([x,4.72,.8],.13,rgb('ffd98a'),1.) for x in np.linspace(-1.7,1.7,7)];return np.concatenate(o)
def slot(pos,s,spin,win,pull):
    """spin: turns of the drums; win: 0..1 shows three stars"""
    o=[_slot()];C=('d8432f','3f8f8c','c98a2e','7a5ac0','4f9a4a')
    for i,x in enumerate((-1.1,0,1.1)):
        f=(spin*(1+.23*i))%1 if win<.5 else 0.
        for j in (-1,0,1):
            y=3.0+(j+f-.0)*.72
            if abs(y-3.0)>.62:continue
            k=(int(spin*(1+.23*i))+j+i*2)%5;sc=.27*(1-.35*abs(y-3.))
            if win>=.5 and j==0:a=np.arange(11)*np.pi/5+np.pi/2;q=np.stack([np.cos(a),np.sin(a)],1)*np.where(np.arange(11)%2,.13,.32)[:,None];o.append(cap(np.c_[q[:-1]+[x,3.0],np.full(10,.58)],np.c_[q[1:]+[x,3.0],np.full(10,.58)],.05,rgb('e8a020'),.4));o.append(sph([x,3.0,.58],.16,rgb('ffc83a'),.5))
            elif win<.5:o.append(sph([x,y,.56],sc,rgb(C[k]),.1))
    M=rot('x',1.1*pull);o+=[place(np.concatenate([cap([0,0,0],[0,1.9,0],.1,BRASS,.1),sph([0,2.05,0],.27,rgb('c8322f'),.15)]),(2.35,1.9,0),1,M),sph([2.2,1.9,0],.25,BRASS*.8,.08)]
    return place(np.concatenate(o),pos,s)
@lru_cache(None)
def _tube():
    a=np.linspace(0,2*np.pi,30);g=rgb('a8c4d8');o=[mat(lathe([(.02,0),(.3,.06),(.42,.25),(.42,1.5),(0,1.52)],rgb('e8c87a'),(0,0,-.05),28,gloss=.6),'paint')]
    for y in (1.5,2.3):o.append(torus((0,y,0),.44,.03,g,M=rot('x',np.pi/2),n=30,k=8,em=.2,gloss=.9))
    for x in (-.44,.44):o.append(cap([x,.3,0],[x,2.3,0],.022,g,.25))
    return np.concatenate(o)
def tubes(ns,y,z,k=1.,pos=None,s=1.):
    """row of ten tubes, the i-th with ns[i] surviving beads"""
    o=[];r=np.random.default_rng(4)
    for i,n in enumerate(ns):
        x=(i-4.5)*1.72;o.append(place(_tube(),(x,y,z),s))
        m=int(round(n*k));a=r.random((20,2));q=np.c_[x+(np.arange(20)%3-1)*.22+.04*(a[:,0]-.5),y+.22+(np.arange(20)//3)*.21+.03*a[:,1],z+.56-.08*abs(np.arange(20)%3-1)]
        if m:o.append(sph(q[:m],.115,CORAL,.35))
    return np.concatenate(o)
def balance_(pos,tilt,s=1.):
    """brass balance, beam 7 wide; tilt +1: right pan down. Returns (prims, left pan point, right pan point)."""
    a=-.2*tilt;o=[mat(lathe([(.02,0),(1.5,.03),(1.45,.2),(.5,.36),(.2,.6),(.14,2.4),(.22,2.6),(.13,2.8),(.13,4.4),(.26,4.55),(.0,4.7)],BRASS,(0,0,0),40,gloss=.9),'paint')];e=[v3(x*np.cos(a),4.4+x*np.sin(a),0) for x in (-3.5,3.5)]
    o+=[cap(e[0],e[1],.11,BRASS,.06),sph(e,.18,BRASS*1.1,.08),cap([0,4.4,.15],v3(.0,4.4,.15)+rot('z',a)@v3(0,-1.1,0),.04,rgb('8e2f2f'),.1)];pan=[]
    for q in e:
        p=q-v3(0,2.5,0);pan.append(p);o.append(mat(lathe([(0,.0),(1.0,.05),(1.3,.2),(1.34,.22),(1.28,.12),(.9,-.04),(0,-.06)],BRASS*1.05,p,44,gloss=.9),'paint'));o+=[cap(q,p+v3(1.28*np.cos(t),.2,1.28*np.sin(t)),.018,BRASS*.8,.1) for t in (.5,2.6,4.7)]
    return place(np.concatenate(o),pos,s),np.array(pos)+pan[0]*s,np.array(pos)+pan[1]*s
@lru_cache(None)
def shield():
    a=np.linspace(-1,1,30);w=lambda y:np.where(y>0,1.,np.sqrt(np.clip(1-y*y,0,1)));o=[]
    for sc,z,c in ((1.,0,'c9973f'),(.86,.07,'3f9a78')):
        y=np.linspace(-1.15,.9,24);W_=w(np.minimum(y,0)/1.16)*.85*sc;x=np.linspace(-1,1,16);X=np.stack(np.broadcast_arrays(x[None]*W_[:,None],y[:,None]*sc,z+.16*(1-x[None]**2)),-1);g=grid(X,rgb(c),.06,.4);g[:,4:7]*=np.sign(g[:,6:7]+1e-9);o.append(mat(g,'cloth'))
    return np.concatenate(o)
@lru_cache(None)
def jar(R=1.,h=2.6):
    g=rgb('b8d4e4');M=rot('x',np.pi/2);return np.concatenate([torus((0,y,0),R*q,.045,g,M=M,n=50,k=8,em=.2,gloss=.9) for y,q in ((.05,1.),(h*.86,1.),(h,.86),(h*.93,.9))]+[cap([R*np.cos(a),.05,R*np.sin(a)],[R*np.cos(a),h*.86,R*np.sin(a)],.018,g,.25) for a in np.linspace(0,2*np.pi,9)[:-1]])
# ---------- the tree: every living thing is a tip, all at the same distance from the root; an illustration, not a data figure ----------
TIPS=('bacterium','mushroom','flower','moth','fish','finch','mouse','monkey','human','ape')
JOIN=((8,9,.62),(7,'a',.47),(6,'b',.36),(5,'c',.29),(4,'d',.23),(3,'e',.165),(1,'f',.12),(2,'g',.085),(0,'h',.045))
def _nodes():
    ang={i:np.pi*(.93-.86*i/9) for i in range(10)};N={i:(ang[i],1.) for i in range(10)};E=[];last=None
    seq=[(8,9),(7,None),(6,None),(5,None),(4,None),(3,None),(1,None),(2,None),(0,None)]
    for (a,b),(_,_,r) in zip(seq,JOIN):
        b=last if b is None else b;k='abcdefghi'[len([q for q in N if isinstance(q,str)])];t=(N[a][0]+N[b][0])/2;t=t if last is None else lerp(N[b][0],N[a][0],.34);N[k]=(t,r);E+=[(k,a),(k,b)];last=k
    return N,E,last
_N,_E,_ROOT=_nodes()
def tpos(t,r,R=1.):return v3(np.cos(t)*r*7.6,np.sin(t)*r*5.4+.25*0,0)*R
def _branch(p,c):
    (t0,r0),(t1,r1)=_N[p],_N[c];f=np.linspace(0,1,16);t=lerp(t0,t1,np.clip(f*2.4,0,1)**.8);r=lerp(r0,r1,f);return np.stack([np.cos(t)*r*7.6,np.sin(t)*r*5.4,.12*np.sin(f*7+t1*5)],1)
PATHS=[(c,_N[p][1],_branch(p,c)) for p,c in _E]
@lru_cache(None)
def tree_wood():
    o=[]
    for c,r0,q in PATHS:
        w=np.linspace(.30-.2*r0,.10 if not isinstance(c,int) else .075,len(q));o.append(mat(cap(q[:-1],q[1:],(w[:-1]+w[1:])/2,rgb('9a6238'),.04),'knit'))
    p=tpos(*_N[_ROOT]);o.append(mat(cap([p,p+[0,-1.2,0]],[p+[0,-1.2,0],p+[0,-1.5,0]],.32,rgb('9a6238'),.04),'knit'));return np.concatenate(o)
@lru_cache(None)
def tip_icon(i):
    k=TIPS[i]
    if k=='bacterium':return np.concatenate([place(kit_cap('6fd08a'),(0,.2,0),.62,rot('z',.6)),tube(np.stack([np.linspace(-.5,-1.2,14),-.15+.13*np.sin(np.linspace(0,9,14)),0*np.linspace(0,1,14)],1),.04,rgb('6fd08a'),.1)])
    if k=='mushroom':return np.concatenate([mat(lathe([(0,-.5),(.22,-.5),(.2,.1),(.0,.1)],rgb('f0e2c8'),(0,0,0),24),'clay'),mat(lathe([(.0,.0),(.7,.05),(.72,.16),(.5,.5),(.0,.68)],rgb('c8432f'),(0,0,0),32),'clay'),sph([[.3,.42,.38],[-.25,.5,.35],[.05,.2,.66],[-.5,.22,.42],[.55,.2,.38]],.09,CREAM,.1)])
    if k=='flower':return place(kit_flower('9a5cf0'),(0,.2,0),.62)
    if k=='moth':return place(moth(False),(0,.1,0),.6)
    if k=='fish':return place(animal('fish'),(0,.1,0),.72)
    if k=='finch':return place(finch(.5),(0,-.75,0),.72)
    if k=='mouse':return place(animal('mouse'),(-.1,.1,0),.75)
    if k=='human':return person(0,'girl','ffd38a',.52,-.75,0,skin='brown',hair='black',style='curly',fit='tee',pose='rest')
    return place(primate(k),(0,-.72,0),.72)
import kit as _k
kit_cap=_k._cap;kit_flower=_k._flower;CREAM=rgb('f3ead6')
def tree(u,k=1.,lit=None,glowup=0.,icons=1.):
    """k grows the tree from the root; lit: set of tips to brighten; glowup 0..1 sends lamps to the tips"""
    if k>=1:o=[tree_wood()]
    else:
        o=[]
        for c,r0,q in PATHS:
            r=np.linspace(r0,_N[c][1],len(q));m=int((r<=k*1.02).sum())
            if m>1:o.append(mat(cap(q[:m-1],q[1:m],.13,rgb('9a6238'),.04),'knit'))
    for i in range(10):
        p=tpos(*_N[i]);out_=v3(np.cos(_N[i][0]),np.sin(_N[i][0]),0);a=ease((k-.9)/.1)*icons
        if a>0:o.append(place(tip_icon(i),p+out_*.95+v3(0,.05,.1),a))
        g=float(np.clip(glowup*10-i,0,1)) if lit is None else (1. if i in lit else .12)
        if g>0 and a>0:o+=[sph(p+[0,0,.12],.13,rgb('ffd98a'),1.4*g+.05),glow(p+[0,0,.3],.9,rgb('ffb050'),.5*g)]
    return np.concatenate(o) if o else NONE
def route(i):
    """points from tip i down to the fork it shares with the others"""
    o=[];c=i
    while True:
        e=[(p,q) for (p,cc),(_,_,q) in zip(_E,PATHS) if cc==c]
        if not e:return o
        o.append((e[0][0],e[0][1][::-1]));c=e[0][0]
def rod(L_,R,col,pinch,n=60,tips=True):
    """one chromosome lying along x from 0 to L_, with a waist at pinch (0..1) and gold end pieces"""
    x=np.linspace(0,1,n);r=R*(1-.42*np.exp(-((x-pinch)/.035)**2));q=np.stack([x*L_,.06*np.sin(x*9),0*x],1);c=np.where(((x*L_*1.6)%1<.5)[:,None],rgb(col),rgb(col)*.72)
    o=[mat(cap(q[:-1],q[1:],(r[:-1]+r[1:])/2,c[:-1],.08),'cloth')]
    if tips:o+=[mat(cap(q[a],q[b_],R*1.07,GOLD*.95,.25),'cloth') for a,b_ in ((0,2),(n-3,n-1))]
    return np.concatenate(o)
def flatdisc(c_,R_,col):
    a=np.linspace(0,2*np.pi,50);r=np.linspace(0,R_,6)[:,None];g=grid(np.stack([c_[0]+r*np.cos(a)[None],c_[1]+0*r*a[None]+.02*np.sin(3*a)[None]*r,c_[2]+r*np.sin(a)[None]],-1),np.asarray(col),.05,.8);g[:,4:7]*=np.sign(g[:,5:6]+1e-9);return g
# ---------- scenes ----------
# Idea: chance needs a chooser. Subject: a felt bear and a clay cactus while letters rain at random. Place: a papered study by day.
def s_open(u,d,t,c):
    P=[];ty=c('Typos happen');nb=c('Nobody plans');ye=c('Yet a polar');so=c('Something has');to=c('Today we meet');pg=c('And we find');a=K(u,ye-.2,1.);b=K(u,ye+1.3,1.);r=np.random.default_rng(5)
    P+=[rooms.stand(-5.2,-2.2,.4,2.0),rooms.stand(5.2,-2.2,.4,1.7)]
    if a>0:P.append(place(bear(),(-5.3,lerp(7,-2.2,a),.4),1.12))
    if b>0:P.append(place(cactus(),(5.2,lerp(7,-2.2,b),.4),.95))
    rain=A(u,ty-.4,.6,so)
    if rain>0:
        for i in range(26):
            v=.16+.10*r.random();ph=(u*v+r.random())%1;x=r.uniform(-9.4,9.4);z=r.uniform(-1.5,3.);y=lerp(8,FL-1.2,ph)
            P.append(place(base('ATCG'[i%4]),(x,y,z),.62*rain,rot('y',u*(.6+r.random())+i)@rot('x',u*.8+i)))
    if u>so-.2:
        k=K(u,so-.2,1.2);P.append(place(sieve(),(lerp(-15,0,k),.9,1.2),1.15,rot('x',.42)@rot('z',.07*np.sin(u*2.6))))
        for i in range(24):
            f=((u-so)*.42+i/24)%1;pas=i%6==0
            if u-so<.8 or (f<.5 and u-so<i/24*2):continue
            x=(((i*7)%12)/11-.5)*3.1;z=1.2+(((i*5)%9)/8-.5)*1.8;y=lerp(7.5,1.15,min(1,f*2)**1.5) if (f<.5 or not pas) else lerp(.9,FL+.3,(f-.5)*2)
            P.append(sph([x,y,z],.2,(CORAL if pas else rgb('d8cbb0')),.3 if pas else .06))
    if u>pg:k=K(u,pg,2.);P.append(place(np.concatenate([paper(2.3,3.),stitches(np.array([(-1,-1.35,.05),(1,-1.35,.05),(1,1.35,.05),(-1,1.35,.05),(-1,-1.35,.05)],float),rgb('c9604a'),.16,.12,.03)]),(lerp(9,2.7,k),lerp(6,-1.6,k),3.4),.72,rot('z',.5*(1-k)-.08)@rot('y',.5*np.sin(k*5))))
    lab=heads(u,c,('Here is a','a puzzle'),('Typos happen','typos happen by chance'),('Yet a polar','…yet life looks designed'),('How can chance','how can chance do that?'),('It cannot','it cannot, on its own',58,ROSE),('Something has','something has to choose',62,GLD),('Today we meet','DARWIN’S MISSING PAGE',92))+[L('Episode 6',210,to+.6,u,44,SOFT)]
    return rooms.frame(P,rooms.study(u,'day','6f9a94','3f5a5a'),[np.sin(u*.12)*.8,.6,lerp(19.5,18,min(1,u/d))],[0,.1,0],ap=2.1,lab=lab)
# Idea: no eureka, a muddle. Subject: a tray of finches with blank tags. Place: a ship's cabin; later a study in London.
def _tag(x,y,z,al=1.):return place(np.concatenate([paper(.62,.36),cap([-.28,.1,.0],[-.5,.5,-.1],.015,rgb('a08a6a'),.03)]),(x,y,z),al)
@lru_cache(None)
def _chart():
    o=[mat(blocks([(0,0,0)],[(11.4,6.4,.14)],rgb('7fb8c8')*.9,.05),'cloth'),mat(blocks([(0,s*3.25,.02) for s in (-1,1)],[(11.8,.28,.34)],rgb('8a5a36'),.06,gloss=.5),'wood')]
    for i,x in enumerate((-3.7,0,3.7)):
        a=np.linspace(0,2*np.pi,60);r=(1.25+.16*np.sin(3*a+i)+.1*np.sin(5*a+2*i))[None]*np.linspace(0,1,6)[:,None];X=np.stack([x+r*np.cos(a)[None],-.55+.8*r*np.sin(a)[None],.13+.12*(1-np.linspace(0,1,6)[:,None]**2)+0*r],-1);g=grid(X,rgb(('b9a35a','8fa85a','c08a5a')[i]),.05,.03);g[:,4:7]*=np.sign(g[:,6:7]+1e-9);o.append(mat(g,'cloth'))
    return np.concatenate(o)
def s_voyage(u,d,t,c):
    ob=c('On board');ea=c('You may have');no=c('He did not.');mx=c('He mixed');nl=c('He did not even');mk=c('The mockingbirds');lo=c('Back in London');va=c('These were');sp=c('Many were');so=c('So why');P=[];lab=[]
    if u<ob:
        P=[rooms.table(-6.4,6.4,-1.9,1.,'8a5a36',3.4),place(_chart(),(0,1.35,.8),.82,rot('x',-.12))];k=K(u,2.0,3.5);q=np.stack([np.linspace(-4.4,-.2,30),1.9+.5*np.sin(np.linspace(0,3.1,30))-np.linspace(0,.9,30),np.full(30,1.12)],1)[:max(2,int(30*k))];P.append(stitches(q,rgb('c8322f'),.2,.13,.035));e=[np.sin(u*.2)*.7,.6,18.]
        lab+=[T('Galápagos Islands',scr(0,2.75)[0],scr(0,3.0)[1],42,WHT,A(u,2.2))];room=rooms.cabin(u)
    elif u<mk:
        P=[rooms.table(-3.4,9.2,-1.7,1.,'8a5a36',3.4),person(-6.4,'man','ffd9a0',1.45,FL,1.,skin='fair',hair='brown',style='side',fit='jacket',pose='rest' if u<no else 'hold',turn=.3),mat(blocks([(3.,-1.62,1.)],[(11.2,.1,2.9)],rgb('5a3620'),.05,gloss=.4),'wood')]
        sh=K(u,mx,2.2);o_=[3,0,4,1,5,2];hz=.10
        for i in range(6):
            x=lerp(-1.8+i*1.95,-1.8+o_[i]*1.95,sh);z=1.0+1.0*np.sin(sh*np.pi)*(1 if o_[i]>i else -1)*.8;P.append(place(finch((.1,.95,.35,.7,0.,.5)[i],('4a3830','2e2624','7a5a3c','5a4634','8a6a48','3a2e2a')[i]),(x,-1.57,z),(.72,.92,.66,.84,.6,.78)[i]))
            if u>nl:P.append(_tag(x+.1,-1.95+.0,2.62,.9*K(u,nl+.2*i,.5)+.01))
        lab+=[L('Charles Darwin, 26',245,ob+1.2,u,42,GLD,scr(-6.4,0)[0],ea+1.5)];e=[lerp(-.6,1.0,(u-ob)/(mk-ob)),.7,18.];room=rooms.cabin(u)
        if u>nl:lab+=[T('which island? not written down',scr(3.0,0)[0],250,40,ROSE,A(u,nl+1.4))]
    elif u<lo or u>=so:
        z=u>=so;P=[place(_chart(),(0,.5,.4),1.32,rot('x',-.10)),mat(blocks([(0,-4.0,.6)],[(12,.5,1.6)],rgb('6a4028'),.06),'wood')];r=np.random.default_rng(3)
        for i,x in enumerate((-3.7,0,3.7)):
            a=K(u,(so if z else mk)+.5+.6*i,.8)
            if a>0:
                if not z:P.append(place(finch((.05,.2,.35)[i],('8a8478','a89a80','6a6258')[i]),(x*1.32,-.45+(1-a)*7,1.35),1.02))
                else:
                    for j in range(3):P.append(place(finch((.9,.0,.45)[i],('2e2624','8a6a48','5a4634')[i]),(x*1.32+(j-1)*1.15,-.45+(j%2)*.45+(1-a)*7,1.5-.35*(j%2)),.62))
        lab+=[T('mockingbirds, different on different islands',W/2,215,42,GLD,A(u,mk+1.8)) if not z else T('neighbouring islands, different birds',W/2,215,42,GLD,A(u,so+1.5))];e=[np.sin(u*.2)*.8,.7,19];room=rooms.cabin(u)
    else:
        P=[rooms.table(-3.2,9.6,-1.7,1.,'8a5a36',3.4),person(-6.2,'man','8fb8ff',1.45,FL,1.,skin='fair',hair='grey',style='side',fit='jacket',pose='hold' if u<va else 'point',turn=.3)];k=K(u,sp-.3,1.2);C=('c98a5a','6fa0a8','a8a05a','a87a9a')
        for i in range(4):
            x=-1.2+i*2.85;P.append(mat(blocks([(x,-1.6,1.),(x,-1.2,-.15),(x,-1.45,2.1),(x-1.25,-1.4,1.),(x+1.25,-1.4,1.)],[(2.5,.12,2.3),(2.6,1.,.12),(2.6,.45,.12),(.12,.6,2.3),(.12,.6,2.3)],lerp(rgb('9a7a5a'),rgb(C[i]),k),.04),'wood'))
            for j in range(2):P.append(place(finch((.95,.05,.55,.3)[i],('2e2624','8a6a48','5a4634','75604a')[i]),(x-.45+j*.75,-1.54,.7+j*.5),(.78,.56,.70,.62)[i]))
        lab+=[L('John Gould',235,lo+1.4,u,42,GLD,scr(-6.2,0)[0],so),T('separate species',scr(3.0,0)[0],250,46,MINT,A(u,sp+.3))];e=[np.sin(u*.15)*.6,.7,18.5];room=rooms.study(u,'night','6a7f8a','3a3a44',3.4)
    lab+=heads(u,c,('In September','September 1835'),('On board','the Beagle’s young naturalist'),('You may have','one look, and he understood?'),('He did not.','he did not',64,ROSE),('He mixed','he mixed the birds up'),('The mockingbirds','the mockingbirds puzzled him more',56),('Back in London','back in London, an expert looks'),('These were','not just varieties…'),('Many were','…many were separate species',58,GLD),('So why','why would islands have their own kinds?',56))
    return rooms.frame(P,room,e,[0,.1,0],ap=2.2,lab=lab)
# Idea: four plain facts, repeated. Subject: finches on an island, then a sieve. Light: open sun.
def s_idea(u,d,t,c):
    f1=c('No two');f2=c('Many differences');f3=c('More are');f4=c('So those');rp=c('Now repeat');hp=c('The helpful');nm=c('He called');th=c('Think of a');nb=c('Nobody shakes');bw=c('But what passes');P=[];lab=[];BK=(.0,.95,.35,.6,.15,.8,.45);CO=('8a6a48','3a2e2a','6a4a34','7a5a3c','5a4634','2e2624','75604a')
    if u<th:
        e=[np.sin(u*.12)*.8,.2,15.5];tg=[0,-1.7,0];room=rooms.isle(u)
        if u<f2:
            for i in range(7):k=K(u,.4+.18*i if u<f1 else 0,.7);P.append(place(finch(BK[i],CO[i]),((i-3)*2.75,FL+(1-k)*9,.6),(1.0,1.35,1.1,1.2,.95,1.3,1.12)[i]))
        elif u<f3:
            for i,(x,b) in enumerate(((-6.2,.0),(0.,.5),(6.2,1.))):
                j=(0,2,1)[i];P.append(place(finch(b,CO[j]),(x-1.1,FL,.3),1.25))
                for q in range(2):k=K(u,f2+.5+.2*i+.15*q,.6);P.append(place(finch(b,CO[j]),(x+1.1+q*1.1,FL,1.3-.5*q),.60*k+.01))
        elif u<rp:
            hl=K(u,f4+.5,2.2);r=np.random.default_rng(8);n=18
            for i in range(n):
                x=(i%9-4)*2.15+(i//9)*.6;z=(-.6,2.)[i//9];good=i in (1,5,7,12,15);k=K(u,f3+.05*i,.5);s=.8*k*(1-(0 if good else hl))
                if s>.02:P.append(place(finch(.9 if good else (.1+.05*(i%5)),'8a3a2a' if good else CO[i%7]),(x,FL,z),s))
                if good and hl>.8:
                    for q in range(2):P.append(place(finch(.9,'8a3a2a'),(x+.75+.5*q,FL,z+.7+.2*q),.42*K(u,f4+2.6+.1*i,.6)+.01))
            P+=[place(seed(True),(-3.5+i*1.1,FL,3.6+.25*(i%2)),1.) for i in range(7)]
        else:
            g=min(5,int((u-rp)/((nm+2-rp)/6)));r=np.random.default_rng(20)
            for i in range(20):
                good=i%10<(2,3,5,7,8,9)[g];P.append(place(finch(.9 if good else .15,'8a3a2a' if good else CO[i%7]),((i%10-4.5)*2.0+(i//10)*.7,FL,(-.8,1.8)[i//10]),.78))
            lab+=[T('generation  '+('1','10','100','1,000','2,000','5,000')[g],W/2,215,44,SOFT,A(u,rp+.3,.5,nm))]
    else:
        e=[np.sin(u*.12)*.6,1.6,17.5];tg=[0,.1,0];room=rooms.study(u,'day','8a7a5a','4a4a3a');sw=0 if u<nb+.3 else .0;P+=[rooms.table(-6,6,-2.6,.8,'8a5a36',3.8),place(sieve(),(0,1.2,.8),1.35,rot('x',.38)),mat(lathe([(.02,0),(1.2,.04),(2.0,.8),(2.1,.84),(1.9,.7),(1.1,.16),(0,.14)],rgb('d8c49a'),(0,-2.6,.8),50,gloss=.5),'clay')]
        P+=[cap([x,FL+1.3,.2],[x,1.2,.4],.1,rgb('8a5a36'),.04) for x in (-2.75,2.75)]
        r=np.random.default_rng(6);n=70
        for i in range(n):
            sm=i%3==0;t0=th+.2+i*.09;f=u-t0
            if f<0:continue
            a=r.random()*6.28;q=np.sqrt(r.random())*(1.9 if not sm else 1.3);x,z=q*np.cos(a),q*np.sin(a)*.95;y0=1.2-.35+.36*z+.2;fall=lerp(7.,y0,min(1,f/.7)**2)
            if sm and f>.9:fall=lerp(y0,-2.25+.2*r.random(),min(1,(f-.9)/.5)**2);x*=min(1,1);z=.8+z*.8
            else:z=.8+z
            P.append(sph([x*(.82 if sm and f>.9 else 1),fall,z],.13 if sm else .30,CORAL if sm else rgb('8fa0b8'),.2 if sm else .06))
    lab+=heads(u,c,('Over the next','four plain facts'),('One','1  no two are quite the same',58,GLD),('Two','2  many differences are passed on',58,GLD),('Three','3  more are born than can survive',58,GLD),('Four','4  helpful differences leave more young',56,GLD),('Now repeat','now repeat, for thousands of generations',54),('The helpful','the helpful differences pile up'),('He called','NATURAL SELECTION',88,GLD),('Think of a','think of a sieve'),('Nobody shakes','nobody shakes it on purpose'),('But what passes','but what passes through is not random',56,MINT))
    return rooms.frame(P,room,e,tg,ap=2.0,lab=lab)
# Idea: two people, one idea, and nobody asked Wallace. Subject: a letter, then two empty chairs.
@lru_cache(None)
def _sketch():
    a=np.linspace(0,2*np.pi,40);return np.concatenate([paper(2.6,3.2),cap(np.stack([.8*np.cos(a),.5+.28*np.sin(a),0*a+.05],1)[:-1],np.stack([.8*np.cos(a),.5+.28*np.sin(a),0*a+.05],1)[1:],.03,rgb('5a3a2a'),.02),sph([(-.4,.55,.06),(.1,.45,.06),(.45,.6,.06),(-.1,.62,.06)],.09,rgb('6f86a8'),.05),sph([(-.2,-.1,.06),(.2,-.35,.06),(0,-.7,.06)],.06,CORAL,.2)]+[ink(-.9,.9-.3*(i%2),1.3-.0*i if i==0 else -1.0-.2*i) for i in range(3)])
def envelope(q,s,M=I3):return place(np.concatenate([mat(blocks([(0,0,0)],[(2.,1.2,.08)],rgb('efe2c4'),.02),'paper'),cap([-.95,.55,.06],[0,-.05,.06],.02,rgb('a08a6a')),cap([.95,.55,.06],[0,-.05,.06],.02,rgb('a08a6a')),sph([0,-.05,.06],.14,rgb('a8232f'),.1)]),q,s,M)
def s_wallace(u,d,t,c):
    fo=c('For about');ju=c('In June');wa=c('Another naturalist');jl=c('That July');ne=c('Neither');na=c('Wallace had');ny=c('The next year');P=[];lab=[];e=[np.sin(u*.12)*.6,.5,18.5];tg=[0,.1,0]
    if u<ju or ju<=u<wa:
        P=[rooms.table(-2.4,8.4,-1.7,1.,'8a5a36',3.2),person(-5.6,'man','c9a86a',1.45,FL,1.,skin='fair',hair='brown',style='short',fit='jacket',pose='hold',turn=.3)];n=int(26*K(u,fo,5.));
        for i in range(n):P.append(place(paper(2.1,1.6,'efe2c4' if i%3 else 'd8c8a0'),(1.2+(i%2)*2.6+.08*np.sin(i*3),-1.52+(i//2)*.17,1.),1.,rot('x',-np.pi/2)@rot('z',.12*np.sin(i*2.1))@np.diag([1,1,3.])))
        if u>=ju:k=K(u,ju+1.4,2.4);P.append(envelope(hop((13,3.5,4),(6.6,-.95,1.8),k,.8),.95,rot('z',.15*np.sin(u*3)*(1-k))@rot('x',-.2)))
        else:lab+=[T('%d'%int(lerp(1838,1858,np.clip((u-fo)/(ju-fo-.4),0,1))),scr(6.8,0)[0],330,72,GLD,A(u,fo))]
        lab+=[L('Charles Darwin',235,.6,u,40,GLD,scr(-5.6,0)[0])];room=rooms.study(u,'grey','8a7a6a','4a3a34',3.2)
    elif u<jl:
        P=[person(-6.0,'man','9fe8c8',1.45,FL,1.,skin='light',hair='dark',style='curly',fit='shirt',pose='talk',turn=.3),rooms.table(-2.6,8.6,-2.3,1.,'8a5a36',3.0)];r=np.random.default_rng(2)
        for i in range(2):k=K(u,wa+1.4+1.2*i,.9);P.append(place(_sketch(),(.9+i*4.4,-.42+(1-k)*8,1.1),1.1,rot('x',-.15)))
        for x,y in ((-11,2),(-8.6,4.6),(10.4,3.2),(12,.4),(8.4,5.2)):
            for j in range(5):a=j*.5-1.;v=np.linspace(0,1,10);P.append(mat(cap(np.stack([x+np.sin(a+.4*v)*3.4*v,y-1.+2.6*v*np.cos(a)-1.4*v*v,0*v-2.5],1)[:-1],np.stack([x+np.sin(a+.4*v)*3.4*v,y-1.+2.6*v*np.cos(a)-1.4*v*v,0*v-2.5],1)[1:],(.34*np.sin(np.pi*np.clip(v*.9+.08,0,1)))[:-1],rgb('3f8f55')*(.8+.1*j),.04),'cloth'))
        lab+=[T('Alfred Russel Wallace',scr(-5.9,0)[0],225,38,GLD,A(u,wa+.5)),T('Wallace',scr(.9,0)[0],scr(0,1.75)[1],36,SOFT,A(u,wa+2)),T('Darwin',scr(5.3,0)[0],scr(0,1.75)[1],36,SOFT,A(u,wa+3))];room=rooms.garden(u,'day')
    elif u<ny:
        P=[rooms.table(-2.6,2.6,-1.5,1.6,'6a3a24',2.0),rooms.chair((-6.2,FL,1.),.5,1.5,'8a5a36'),rooms.chair((6.2,FL,1.),-.5,1.5,'8a5a36')]
        for s in (-1,1):k=K(u,jl+.5+.4*(s>0),.9);P.append(place(_sketch(),(s*1.35,-.05+(1-k)*7,1.7),.86,rot('x',-.2)))
        h=K(u,na,1.2);P+=[lamp((6.2,3.4,3.5),rgb('ffc070')*1.6*h,6.),lamp((-6.2,3.4,3.5),rgb('ffc070')*.8*(1-.6*h)*A(u,ne),6.)];e=[lerp(0,1.6,h),.5,lerp(18.5,17,h)];tg=[lerp(0,1.,h),.0,0]
        lab+=[T('Darwin’s chair',scr(-6.2,0)[0],900,36,SOFT,A(u,ne,.5,na)),T('Wallace’s chair',scr(6.2,0)[0],900,36,SOFT,A(u,ne+.3,.5,na))];room=rooms.study(u,'night','6a4a4a','3a2a2a')
    else:
        k=K(u,ny+.3,1.2);P=[rooms.table(-5,5,-1.9,1.,'8a5a36',3.2),place(closed_book('2f6b46',.8),(0,lerp(8,.55,k),1.2),1.75,rot('y',.32)),rooms.pendant(0,5.1,1.2,'c98a2e',1.1,1.1,10.)]
        lab+=[T('On the Origin of Species',W/2,240,54,WHT,A(u,ny+1.8)),T('1859',W/2,312,44,SOFT,A(u,ny+2.2))];room=rooms.study(u,'night','6a7a5a','3a3a2a')
    lab+=heads(u,c,('Then came','then came a long delay'),('For about','about 20 years of evidence'),('In June','June 1858: a letter arrives'),('Another naturalist','the same idea, on the other side of the world',52),('That July','both papers, read at one meeting'),('Neither','neither of them was there'),('Wallace had','Wallace had not even been asked',58,ROSE),('The next year','the book',62,GLD))
    return rooms.frame(P,room,e,tg,ap=2.2,lab=lab)
# Idea: paint blends, peas do not. Subject: a book with an empty page, two pots of paint, and pea flowers. Place: the walled garden.
def s_gap(u,d,t,c):
    ho=c('How are');la=c('The laws');pr=c('And that was');mp=c('Many people');mi=c('If so');pg=c('The missing');rm=c('Remember');wh=c('They stay');rd=c('Mendel read');df=c('As far');jn=c('Only in the');P=[];lab=[];e=[np.sin(u*.12)*.7,.6,18.5];tg=[0,.1,0]
    page=lambda s=1.:place(np.concatenate([paper(2.5,3.3,'fbf5e6'),stitches(np.array([(-1.05,-1.45,.05),(1.05,-1.45,.05),(1.05,1.45,.05),(-1.05,1.45,.05),(-1.05,-1.45,.05)],float),rgb('c9604a'),.18,.13,.035)]),(0,0,0),s)
    if u<pr or u>=jn:
        P=[rooms.table(-6.4,6.4,-2.0,1.,'8a5a36',3.4),place(open_book('2f6b46',2),(0,.35,1.2),1.32,rot('x',-.18))];k=K(u,.8,1.2) if u<pr else 1.;P.append(place(page(1.16),(1.98,.40,1.78),k+.001,rot('x',-.18)@rot('y',-.10)))
        if u>=jn:
            k=K(u,jn+.4,2.0);P.append(place(np.concatenate([place(kit_flower('9a5cf0'),(-.45,.55,.12),.42),place(kit_flower('f2efff'),(.45,-.35,.12),.42),tube(line3((-.45,.4,.08),(-.1,-1.2,.08),12),.04,rgb('4fb562')),tube(line3((.45,-.5,.08),(.1,-1.2,.08),12),.04,rgb('4fb562'))]),hop((9,5,4),(1.98,.42,1.9),k,.6),1.05,rot('x',-.18)));P.append(glow([1.98,.4,1.6],2.8,GOLD,.3*K(u,jn+2.2,1.)))
    elif u<pg:
        e=[np.sin(u*.12)*.7,4.4,16.5];tg=[0,-.5,0];P=[rooms.table(-7.6,7.6,-2.0,1.,'8a5a36',3.4)];k=K(u,mp+1.6,2.);m=K(u,mi,1.6);m2=K(u,mi+1.8,1.6);cl=[rgb('3f7fd8'),rgb('f0c23a')]
        pot_=lambda x,cc,s=1.:np.concatenate([mat(lathe([(.02,0),(1.1,.03),(1.3,1.4),(1.42,1.45),(1.4,1.6),(1.2,1.55),(1.18,1.3),(0,1.3)],rgb('e8dcc4'),(x,-2.0,1.2),44,gloss=.5),'clay'),flatdisc((x,-.52,1.2),1.24,cc),torus((x,-1.1,1.2),1.235,.13,cc,M=rot('x',np.pi/2),n=50,k=8,gloss=.7)]+[cap([x+1.36*np.sin(a),-.5,1.2+1.36*np.cos(a)],[x+1.24*np.sin(a),-.5-h,1.2+1.24*np.cos(a)],.1,cc,.05) for a,h in ((-.7,.5),(-.1,.8),(.45,.35),(.9,.6))])
        mix=lerp(cl[0],cl[1],.5)*[.75,.95,.6];P+=[pot_(-5,cl[0]),pot_(5,cl[1]),pot_(0,lerp(rgb('efe6d4'),mix,k))]
        for s in (-1,1):
            f=np.clip(((u-mp-1.2)*1.0)%1,0,1)
            if mp+1.2<u<mp+3.6:
                for j in range(5):g=np.clip(((u-mp-1.2)*.9+j*.2)%1,0,1);P.append(sph(hop((s*4.4,-.3,1.4),(s*.35,-.5,1.3),g,2.),.17,cl[0] if s<0 else cl[1],.15))
        if u>mi-.2:
            a=K(u,mi-.2,.8);col=lerp(lerp(CORAL,mix,.55*m),mix,.42*m2);P.append(sph([0,lerp(4,-.42,a),1.5],.36,col,.15*(1-m2)));lab+=[T('one useful new difference',W/2,430,40,ROSE,A(u,mi+.2,.5,mi+2.4)),T('gone',W/2,430,46,SOFT,A(u,mi+2.6))]
    elif u<rd:
        for i in range(8):h=5.0+.3*np.sin(i*2);P.append(rooms.potted((i-3.5)*2.35+.0,-1.6,h,'9a5cf0' if i%4!=2 else 'f2efff',.98,np.sin(u*1.1+i)*.035,1.1))
        for i in range(7):P.append(rooms.potted((i-3)*2.35,2.2,2.4,'9a5cf0' if i%4!=1 else 'f2efff',.78,np.sin(u*1.1+i+4)*.035,1.0))
    else:
        P=[rooms.table(-8.4,8.4,-2.0,1.,'8a5a36',3.4),place(open_book('2f6b46',2),(-4.4,-.1,1.2),.95,rot('x',-.2)@rot('y',.12)),envelope((4.6,-.75,1.6),1.5,rot('x',-.2))];lab+=[T('Mendel read Darwin',scr(-4.4,0)[0],290,42,MINT,A(u,rd+.4)),T('Darwin, it seems, never read Mendel',scr(4.4,0)[0],400,38,ROSE,A(u,df+1.))]
    lab+=heads(u,c,('But the book','the book had a hole in it'),('How are','how are differences passed on?'),('The laws','“…quite unknown”',62,GLD),('And that was','a real problem'),('Many people','do parents blend, like paint?'),('If so','then every new difference would vanish',56,ROSE),('The missing','the page was being written, in Brno',56,GLD),('Remember','remember Mendel’s peas'),('The units','the units behind them do not blend'),('They stay','they stay whole',64,MINT),('Mendel read','two books that almost met'),('Only in the','joined at last, in the 20th century',58,GLD))
    return rooms.frame(P,rooms.garden(u,'dawn' if u<pr or u>=pg else 'day'),e,tg,ap=2.1,lab=lab)
# Idea: the typo came first. Subject: a slot machine, then ten tubes of survivors with the same uneven pattern.
EVEN=(5,4,5,6,5,5,4,6,5,5);REAL=(0,1,0,0,18,0,2,0,0,14)
def s_slots(u,d,t,c):
    dg=c('Does danger');ow=c('Or was');ln=c('In nineteen forty');mo=c('Mostly, nothing');jk=c('Now and then');tg_=c('That gave');gr=c('He grew');iv=c('If the virus');nt=c('They did not');mf=c('Most had');fj=c('A few had');so=c('So in those');vd=c('The virus did');oc=c('It only');P=[];lab=[];e=[np.sin(u*.12)*.6,.6,18.5]
    if u<ln:
        P=[rooms.table(-8.2,8.2,-2.0,1.,'8a5a36',3.4)]
        for s,x,t0 in ((-1,-4.6,dg),(1,4.6,ow)):
            k=K(u,t0,.9)
            if k<=0:continue
            for j,l in enumerate('GAT'):P.append(place(base(l) if j!=1 or (u<t0+2.2 if s<0 else False) else block('C','ff8a7a','6a1018'),(x+(j-1)*1.35,-1.35+(1-k)*7,1.3),1.25))
            v=K(u,t0+1.2,1.) if s<0 else K(u,t0+2.0,1.);P.append(place(capsule((0,0,0),1.,rot('y',u*.4),1,.4),(x,lerp(8,2.2,v),1.),1.05*v+.01))
        lab+=[T('danger writes the typo?',scr(-4.6,0)[0],880,42,SOFT,A(u,dg+.8)),T('or it was already there?',scr(4.6,0)[0],880,42,SOFT,A(u,ow+.8))];room=rooms.night_lab(u)
    elif u<gr:
        j=u>jk+.8;sp=(u-ln)*2.2 if not j else 0.;pl=max(0,np.sin((u-ln)*1.7))**3;P=[rooms.table(-3.6,3.6,-2.3,.6,'6a3a24',3.2),slot((0,-2.3,.2),1.22,sp,1. if j else 0.,pl if not j else 0.)]
        P+=[person(-6.6,'man','8fb8ff',1.45,FL,1.,skin='fair',hair='dark',style='side',fit='jacket',pose='hold' if not u>tg_ else 'talk',turn=.35),person(6.8,'woman','ff9fc0',1.42,FL,.6,skin='brown',hair='black',style='bob',fit='dress',pose='clasp',turn=-.35)]
        if j:
            r=np.random.default_rng(2);f=u-jk-.8
            for i in range(34):
                g=np.clip(f*1.3-i*.035,0,1)
                if g>0:P.append(sph(hop((0,-.9,1.4),(r.uniform(-2.6,2.6),-2.1+.12*r.random(),2.0+r.random()*.5),g,.8),.17,rgb('f0b83a'),.25))
            P.append(lamp((0,1.5,3.5),rgb('ffc040')*2.,7.))
        P+=[lamp((x,4.6,1.),rgb(q)*.8,6.) for x,q in ((-7,'ff7a5a'),(0,'ffd070'),(7,'7ab8ff'))];x=np.linspace(-11,11,40);P.append(cap(np.stack([x,5.9-.9*np.cos(x*.55)**2,0*x-1.],1)[:-1],np.stack([x,5.9-.9*np.cos(x*.55)**2,0*x-1.],1)[1:],.03,rgb('3a2a24')));P+=[sph(np.stack([x[::3],5.7-.9*np.cos(x[::3]*.55)**2,0*x[::3]-1.],1),.17,rgb('ffd070'),1.2)]
        lab+=[L('Salvador Luria',235,ln+1.2,u,42,GLD,scr(-6.6,0)[0])];room=rooms.study(u,'night','7a4a5a','3a2a3a')
    else:
        a=iv<=u<nt+.2;P=[rooms.table(-9.6,9.6,-2.3,.8,'8a5a36',3.4),mat(blocks([(0,-1.45,.8)],[(18.2,.14,1.3)],rgb('6a3a24'),.05,gloss=.5),'wood'),mat(blocks([(0,-2.15,.8)],[(18.2,.2,1.6)],rgb('6a3a24'),.05,gloss=.5),'wood')]
        k=0. if u<iv else K(u,iv+.8,1.2)*(1-K(u,nt,.5)) if a else K(u,mf-.3 if u<fj else 0,1.);P.append(tubes(EVEN if a else REAL,-2.1,.95,k,s=1.18))
        if gr+2.4<u<iv:
            for i in range(10):q=K(u,gr+2.6+.1*i,1.);P.append(place(capsule((0,0,0),1.,rot('y',u+i),1,.4),hop(((i-4.5)*1.72,8,1.),((i-4.5)*1.72,-.4,1.),q,0),.34*(1-K(u,gr+4.+.1*i,.5))+.001))
        for i in (4,9):P.append(glow([(i-4.5)*1.72,-1.2,1.8],1.6,GOLD,.5*A(u,fj)))
        if u>so:
            for i in (4,9):x=scr((i-4.5)*1.72,0,1.)[0];lab+=[T('early typo',x-(40 if i==9 else 0),scr(0,1.5)[1],38,GLD,A(u,so+.8))]
        lab+=[T('what we would expect',W/2,215,42,SOFT,A(u,iv+.8,.5,nt)),T('what he saw',W/2,215,42,GLD,A(u,nt+.3,.5,so)),T('each coral bead: a surviving colony',W/2,890,38,SOFT,A(u,iv+1.6,.5,vd))];room=rooms.night_lab(u);e=[np.sin(u*.12)*.6,.9,18.5]
    lab+=heads(u,c,('So now we','testing Darwin with genetics'),('First test','TEST 1',84,GLD),('Does danger','does danger create the typo?'),('Or was','or was it already there?'),('In nineteen forty','1943: a party'),('Mostly, nothing','mostly, nothing'),('Now and then','now and then, a jackpot',62,GLD),('That gave','that gave him an idea'),('He grew','many tubes of bacteria, one deadly virus',54),('If the virus','if the virus causes the typo: all alike',54),('They did not','they were not alike',62,ROSE),('Most had','most: few, or none'),('A few had','a few: a jackpot',62,GLD),('So in those','the typo came before the virus',58,MINT),('The virus did','the virus did not write it'),('It only','it only chose',68,GLD))
    return rooms.frame(P,room,e,[0,.1,0],ap=2.1,lab=lab)
# Idea: same typo, opposite result. Subject: moths on one birch trunk. Place: beside a mill town. Move: none; the bark is the event, and each moth keeps its colour for life.
_TH=np.linspace(-1.25,1.25,46);_TY=np.linspace(-8,9,60)
@lru_cache(None)
def _barkgeo():
    r=np.random.default_rng(3);X=np.stack(np.broadcast_arrays(5.2*np.sin(_TH)[None],_TY[:,None],-4.4+5.2*np.cos(_TH)[None]+.06*np.sin(_TY*3.1)[:,None]*np.cos(_TH*9)[None]),-1);M_=[]
    for i in range(46):a=r.uniform(-1.1,1.1);y=r.uniform(-7,8);w=r.uniform(.04,.2);M_.append((a,y,w,r.uniform(.03,.1)))
    return X,M_,r.random(X.shape[:2])
def trunk(soot):
    X,M_,n=_barkgeo();lv=ease((soot*18-(9-X[...,1]))/3.)[...,None];pale=rgb('e9dfcb')*(.86+.16*n[...,None]);dark=rgb('2c2628')*(.8+.4*n[...,None]);o=[mat(grid(X,lerp(pale,dark,lv),.03,.05),'cloth')]
    A_=[];B=[];R=[];C=[]
    for a,y,w,q in M_:
        l=float(ease((soot*18-(9-y))/3.))
        for s in (0,):p=lambda b:v3(5.2*np.sin(b),y,-4.4+5.22*np.cos(b));A_.append(p(a-w));B.append(p(a+w));R.append(q);C.append(lerp(rgb('5a4a44'),rgb('120e10'),l))
    o.append(cap(np.array(A_),np.array(B),np.array(R),np.array(C),.02));return np.concatenate(o)
@lru_cache(None)
def _mill():
    o=[];r=np.random.default_rng(5)
    for x,h,z in ((-15.5,9,-17),(-11.6,11.5,-19),(12.2,10.5,-18),(16.2,8.5,-17)):o.append(mat(lathe([(.02,FL-1),(1.05,FL-1),(.72,FL-1+h),(.92,FL-1+h+.05),(.92,FL-.6+h),(.5,FL-.6+h),(.5,FL-1.2+h),(0,FL-1.2+h)],rgb('a85a44')*(.8+.2*r.random()),(x,0,z),30),'clay'))
    for x,w,h in ((-14,8,4.),(14.5,8.5,4.4),(-7,4,2.8),(7.6,3.6,3.)):
        o.append(mat(blocks([(x,FL-1+h/2,-15.4)],[(w,h,3.)],rgb('9a5a48'),.08),'clay'));o+=[blocks([(x-w/2+.8+i*1.2,FL-1+h*.6,-13.85)],[(.6,.9,.1)],rgb('ffd890')*.8,.03,em=.4) for i in range(int((w-.8)/1.2))]
    return np.concatenate(o)
SPOT=[(-3.0,2.6),(-.9,3.5),(1.7,2.9),(3.1,1.2),(-2.0,.7),(.4,1.1),(2.0,-.6),(-3.2,-1.3),(-.7,-1.2),(3.2,-2.2),(-1.9,-2.7),(.9,-2.6)]
def _onbark(x,y):a=np.arcsin(np.clip(x/5.2,-1,1));return v3(x,y,-4.4+5.2*np.cos(a)+.06),rot('y',a)
def s_moth(u,d,t,c):
    en=c('In England');fa=c('Then factories');bk=c('In eighteen forty');on=c('On dark bark');sn=c('Soon');sc=c('In twenty sixteen');jp=c('It was one');cx=c('It had landed');lb=c('Long before');pl=c('The bark turned');tb=c('Then birds');sx=c('A six-year');sm=c('Same typo');df=c('Different');op=c('Opposite');P=[];lab=[]
    s=K(u,fa+.3,4.)*(1-K(u,lb+.6,pl+1.4-lb));P+=[trunk(s),_mill(),mat(blocks([(0,8.,-34.)],[(150,64,.2)],lerp(rgb('a9d8e8')*.8,rgb('b8925a')*.62,s),.02,em=.35),'cloth'),mat(blocks([(0,FL-1.6,-12)],[(80,1.2,34)],lerp(rgb('7fae5a'),rgb('6a6a4a'),s)*.8,.05),'cloth')]
    if s>.02:
        for j,(x,h) in enumerate(((-15.5,8.6),(-11.6,11.1),(12.2,10.1),(16.2,8.1))):
            for i in range(6):f=(u*.10+i/6+j*.13)%1;P.append(mat(sph([x+f*4.+.4*np.sin(i*2),FL-.6+h+f*5,-17.5],(.5+1.5*f)*min(1,s*2)*min(1,(1-f)*4)+.001,rgb('4a4040')*(1.3+.4*f),.05),'cloth'))
    # slot: (dark?, arrives, leaves with a bird?)
    ev=[(0,-9,on+.8),(0,-9,on+3.4),(0,-9,None),(0,-9,sn+.5),(0,-9,on+2.0),(1,bk+.6,tb+.6),(1,sn+.2,None),(1,sn+.9,tb+1.8),(1,sn+1.5,tb+3.0),(1,on+4.4,None),(1,sn+2.0,tb+3.8),(1,sn+2.4,None)];back=[(0,tb+1.6+.5*i,None) for i in range(5)]
    slots=[(i,)+x for i,x in enumerate(ev)]+[(i,)+x for i,x in zip((0,1,3,4,5),back)];kill=set()
    ev2=ev[2];sg=lambda i:-1 if SPOT[i][0]<0 else 1
    for i,dk,a,b in slots:
        if u<a:continue
        q,M=_onbark(*SPOT[i]);k=K(u,a,1.3) if a>-1 else 1.;p=lerp(q+v3(sg(i)*9,3,5),q,k)+v3(0,.25*np.sin(u*14),0)*np.sin(k*np.pi)
        if b is not None:
            f=np.clip((u-b)/1.5,0,1)
            if f>=1:continue
            if f>0:
                bp=lerp(q+v3(-sg(i)*11,3.5,4.5),q+v3(0,.3,1.),f*2) if f<.5 else lerp(q+v3(0,.3,1.),q+v3(sg(i)*12,4.,4.5),f*2-1);P.append(bird_fly(bp,sg(i),u));p=p if f<.5 else bp+v3(sg(i)*1.1,-.1,.2)
            if f>.5:M=rot('z',u*3)
        P.append(place(moth(bool(dk)),p,.72*(1. if i%3 else .9),M@rot('z',.5*np.sin(i*2.3))@np.diag([1.,lerp(1.,.6,np.sin(k*np.pi)),1.])))
    h=A(u,sc+.6,.7,lb-.1)
    if h>0:
        q=v3(5.6,.4,4.2);y=(1-h)*9;q=q-v3(0,y,0);l=K(u,jp+.4,2.);P+=[mat(lathe([(2.75,-.04),(0,-.04)][::-1],rgb('3a5a78'),q+[0,0,-.4],64,rot('x',np.pi/2)),'cloth'),mat(torus(q+[0,0,-.3],2.8,.15,rgb('c98f4a'),n=80),'wood'),place(duplex(line3((-2.5,-.4,0),(2.5,-.4,0),60),.36,0,hl=[(.3,.72,GOLD,.45)]),q),place(helixH(1.15,0,.1,r=.38,spin=0,hl=[(0,1,CORAL,.9)]),q+lerp(v3(-1.4,1.9,.4),v3(.05,-.4,.1),l)+v3(0,np.sin(l*np.pi)*.6,0))]
        X,Y=scr(q[0],q[1],4.2,18.5,.2);lab+=[T('jumping piece',X,Y-205,36,(255,170,160),A(u,jp+.3,.5,lb-.2)),T('gene: cortex',X,Y+130,38,GLD,A(u,cx+.3,.5,lb-.2)),T('about 1819',X,Y+190,32,SOFT,A(u,cx+2.2,.5,lb-.2))]
    if u>sm:lab+=[box(W/2,300,900,210,(18,13,20,190),A(u,sm),24),T('same typo',W/2,245,48,WHT,A(u,sm+.1)),T('different world',W/2,300,48,SKY,A(u,df)),T('opposite result',W/2,355,48,GLD,A(u,op))]
    dy=.0+s;L_=dict(dir=(-.42,.5,.75),key=tuple(lerp(np.array([2.3,2.,1.5]),np.array([1.75,1.2,.75]),s)),fill=tuple(lerp(np.array([.34,.38,.46]),np.array([.26,.22,.24]),s)),shadow=1.,reach=18.,exposure=1.);P.append(rimlight((.65,.4,-.6),rgb('ffd9a0')*.7))
    lab+=heads(u,c,('Second test','TEST 2',84,GLD),('Can we find','can we find the actual typo?'),('In England','the peppered moth: pale, like bark'),('Then factories','then came soot'),('In eighteen forty','1848, Manchester: a black one'),('On dark bark','birds missed the black moths'),('Soon','soon, black took over',60),('In twenty sixteen','2016: the typo is found',60,GLD),('It was one','a jumping piece of DNA'),('It had landed','it landed around 1819, by estimate'),('Long before','the air was cleaned'),('The bark turned','the bark turned pale again'),('Then birds','now the black ones were easy to see'),('A six-year','a six-year test watched it happen'),('Same typo',''),y=90)
    return rooms.frame(P,(NONE,L_),[0,.2,18.5],[0,.2,0],ap=1.7,lab=lab)
def bird_fly(p,sg,u):
    w=.55*np.sin(u*16);o=[place(_flybody(),(0,0,0))]
    for s in (-1,1):
        x=np.linspace(0,1,10);f=np.linspace(-1,1,6);X=np.stack(np.broadcast_arrays(-.1+.42*f[:,None]*(1-.6*x[None])-.35*x[None]**2,.15+(w*x+.1*x*x)[None],s*(.2+1.7*x[None])),-1);o.append(mat(grid(X,rgb('4a5a78'),.04,.05),'cloth'))
    return place(np.concatenate(o),p,.95,rot('y',0 if sg>0 else np.pi)@rot('z',.15))
@lru_cache(None)
def _flybody():
    e,c_=shapes.ell,shapes.cone;q=rgb('5a6a8a');return np.concatenate([mat(shapes.mesh([(e((0,0,0),(.8,.36,.34)),q,.01),(e((.7,.18,0),(.32,.3,.28)),q*.9,.12),(c_((-.6,.02,0),(-1.35,.0,0),.2,.1),q*.7,.1),(e((.2,-.12,0),(.5,.28,.3)),rgb('d8a080'),.1),(c_((.95,.16,0),(1.2,.12,0),.09,.02),rgb('e0a040'),.03)],.035,.06,None,.12),'cloth'),sph([[.82,.27,s*.22] for s in (-1,1)],.055,_ink_,0.)])
_ink_=rgb('1a1420')
# Idea: the mix changes, never the bird. Subject: fifteen finches on dry ground. Place: a small island; the light hardens when the rain fails.
MED=[(i,(i%5-2)*2.55+(.6 if i//5==1 else 0),(-1.6,.9,3.2)[i//5],.92 if i in(0,2,3,6,8,10,13) else .12) for i in range(15)];LIVE=(4,8,11)
def s_finch(u,d,t,c):
    sm=c('On a small');rf=c('Around two');fs=c('Food ran');bs=c('A bigger');sa=c('So among');ff=c('About four');av=c('And the average');dn=c('Then the team');on=c('One gene');go=c('One goes');af=c('After the');nb=c('No bird');mx=c('The mix');ev=c('That is evolution');sp=c('The spellings');P=[];lab=[];dry=u>=rf+1.2;e=[np.sin(u*.1)*.7,.5,15.8];tg=[0,-1.7,0]
    if u<rf:
        dry=False;P+=[person(-7.2,'man','8fd0ff',1.4,FL,-2.4,skin='fair',hair='grey',style='side',fit='shirt',pose='hold',turn=.3),person(-4.6,'woman','ffd38a',1.36,FL,-2.,skin='fair',hair='grey',style='bob',fit='shirt',pose='hold',turn=.3)] if u>=sm else []
        for i,x,z,b in MED:
            if x>(-3 if u>=sm else -99):P.append(place(finch(b),(x+(2.4 if u>=sm else 0),FL,z),.86))
        lab+=[T('Peter and Rosemary Grant',rooms.px((-5.9,1.2,-2),e,tg)[0],rooms.px((-5.9,2.22,-2),e,tg)[1],36,GLD,A(u,sm+1.6)),T('40 years, bird by bird',rooms.px((4.2,0,1),e,tg)[0],190,42,SOFT,A(u,c('On a small')+4.))]
    elif u<dn or u>=nb:
        k=K(u,ff+.2,2.8) if u<nb else 1.;ch=K(u,mx+2.,1.4) if u>=nb else 0.
        for i,x,z,b in MED:
            sv=i in LIVE;s=.86*(1 if sv else 1-ease((k*1.5-.045*i)/.4))
            if s>.02:P.append(place(finch(b),(x,FL,z),s))
            if u>=nb and i==LIVE[0]:P.append(glow([x,FL+1.,z+.8],1.6,GOLD,.3*A(u,nb,.5,mx)))
            if ch>0 and sv:
                for j in range(4):P.append(place(finch(b),(x-1.6+j*.95,FL,z+1.0+.25*(j%2)),.44*ch))
        if u<dn:
            r=np.random.default_rng(3);fd=1-K(u,fs,2.4)
            for i in range(22):
                s=1 if i%3==0 else fd
                if s>.02:P.append(place(seed(i%3==0),(r.uniform(-7,7),FL,r.uniform(3.8,5.4)),1.1*s))
            if u>bs-.1:
                q=K(u,bs-.1,1.5)
                for x,z in ((7.0,3.0),(8.8,-1.6)):P.append(place(finch(1.,'241e20'),(lerp(15,x,q),FL,z),1.45,rot('y',np.pi)))
                lab+=[T('bigger species',1620,430,38,SOFT,A(u,bs+.8,.5,ff))]
        lab+=[T('about 1 in 5 survived',W/2,205,44,ROSE,A(u,ff+2.2,.5,dn)),T('each bird keeps its own beak for life',W/2,205,40,SOFT,A(u,nb+.6,.5,mx)),T('…and the chicks take after the survivors',W/2,205,40,MINT,A(u,mx+1.8,.5,ev))]
    else:
        e=[np.sin(u*.1)*.7,1.2,18.5];tg=[0,-.6,0];a=K(u,af+.4,2.2);nB,nS=int(round(lerp(9,4,a))),int(round(lerp(9,14,a)));P+=[rooms.table(-6.4,6.4,-2.2,1.,'8a5a36',3.2)]
        for s,n,cc,bk in ((-1,nB,BIG,1.),(1,nS,SMALL,0.)):
            x=s*2.6;P.append(place(jar(1.05,2.9),(x,-2.2,1.),1.));r=np.random.default_rng(3)
            for i in range(n):q=i%5;an=q*1.257+(i//5)*.6;P.append(sph([x+.55*np.cos(an),-1.9+(i//5)*.6,1.+.55*np.sin(an)],.32,cc,.12))
            g=K(u,go+(0 if s<0 else 1.),.8);P.append(place(finch(bk),(s*7.6,FL,1.2),1.25*g+.01,rot('y',np.pi if s>0 else 0)));lab+=[T('larger-beak spelling' if s<0 else 'smaller-beak spelling',scr(x,0)[0]+s*40,scr(0,1.35)[1],36,(255,185,140) if s<0 else SKY,A(u,on+1.+.5*(s>0)))]
        lab+=[T('after the drought',W/2,205,42,GLD,A(u,af+.3))]
    lab+=heads(u,c,('Third test','TEST 3',84,GLD),('Can we watch','can we watch it happen?'),('On a small','finches, measured year after year'),('Around two','around 2004, the rains failed',58,ROSE),('Food ran','food ran short'),('A bigger','large seeds: already taken'),('So among','big beaks starved more often'),('About four','about 4 in 5 died',60,ROSE),('And the average','the average beak became smaller',58,GLD),('Then the team','then they read the DNA'),('One gene','HMGA2: two main spellings',62,GLD),('One goes','one for larger beaks, one for smaller',54),('After the','the small-beak spelling: more common',54,MINT),('No bird','no bird had changed its beak'),('The mix','the mix of birds had changed',58,GLD),('That is evolution','EVOLUTION',92,GLD),('The spellings','spellings shift, over generations',58,MINT),y=90)
    return rooms.frame(P,rooms.isle(u,dry),e,tg,ap=1.9,lab=lab)
# Idea: one problem, two different typos. Subject: dark mice on two lava flows. Place: trays on a table, seen from above.
@lru_cache(None)
def _tray(lava,seed_=1):
    r=np.random.default_rng(seed_);c=rgb('2a2426') if lava else rgb('e8cf9a');o=[mat(blocks([(0,.1,0),(-3.1,.35,0),(3.1,.35,0),(0,.35,-2.1),(0,.35,2.1)],[(6.2,.2,4.2),(.22,.7,4.4),(.22,.7,4.4),(6.4,.7,.22),(6.4,.7,.22)],rgb('a0683a'),.05,gloss=.5),'wood')]
    x=np.linspace(-3,3,40);z=np.linspace(-2,2,28);h=.42+(.16 if lava else .05)*np.sin(x*2.3+seed_)[None]*np.cos(z*2.9)[:,None]+(.05 if lava else .02)*r.random((28,40));X=np.stack(np.broadcast_arrays(x[None],h,z[:,None]),-1);g=grid(X,c*(.8+.4*r.random((28,40,1))),.02,.12 if lava else .04);g[:,4:7]*=np.sign(g[:,5:6]+1e-9);o.append(mat(g,'stone' if lava else 'cloth'))
    n=60;q=np.c_[r.uniform(-2.8,2.8,n),np.full(n,.46),r.uniform(-1.8,1.8,n)];o.append(mat(sph(q,(.07+.16*r.random(n)) if lava else (.03+.06*r.random(n)),c*(.7+.6*r.random((n,1))),.03),'stone'));return np.concatenate(o)
def s_mouse(u,d,t,c):
    de=c('In the deserts');bu=c('But here');an=c('And there');on=c('On one lava');ot=c('On another');bt=c('But they do');th=c('Theirs');sm=c('The same problem');P=[];lab=[]
    PALE,DARK_='d8bf94','2e2624';mice=lambda x,z0,col,n=2:[place(animal('mouse',col),(x-1.2+1.9*i,1.0,z0+(-.55,.75)[i%2]),.92,rot('y',(-.35,.45,2.6)[i%3]+.05*np.sin(u*1.5+i))) for i in range(n)]
    k2=K(u,ot,1.4);e=[np.sin(u*.12)*.6,8.8,10.6];tg=[0,.1,.5];X=lambda x,z:rooms.px((x,.3,z),e,tg)
    if u<on:
        k=K(u,bu,1.6);x=lerp(0,-3.7,k);P+=[place(_tray(False),(x,0,-.3),1.)]+[place(m,(x,0,-.3)) for m in mice(0,0,PALE)]
        if k>0:P+=[place(_tray(True),(lerp(16,3.7,k),0,-.3),1.)];a=K(u,an,1.);P+=[place(m,(3.7,(1-a)*6,-.3)) for m in mice(0,0,DARK_)] if a>0 else []
        lab+=[T('pale rock',*X(x,2.6),42,GLD,A(u,de+1.4)),T('black lava',*X(3.7,2.6),42,SOFT,A(u,bu+1.4))]
    else:
        x0=lerp(0,-3.7,k2);P+=[place(_tray(True),(x0,0,-1.2),1.)]+[place(m,(x0,0,-1.2)) for m in mice(0,0,DARK_)]
        if k2>0:x1=lerp(17,3.7,k2);P+=[place(_tray(True,4),(x1,0,-1.2),1.)]+[place(m,(x1,0,-1.2)) for m in mice(0,0,DARK_)]
        for x,a,p_,t0 in ((x0,1.,.28,on+1.4),(3.7,A(u,bt),.72,th)):
            v=K(u,t0-.8,.8)*a
            if v>.01:
                P.append(place(duplex(line3((-2.4,0,0),(2.4,0,0),60),.36,0,hl=[(p_-.07,p_+.07,RD,.95*K(u,t0,.6)+.001)]),(x,.75,2.9),v));P.append(glow([x-2.4+4.8*p_,1.1,3.1],1.0,RD,.55*K(u,t0,.6)))
                if x>0:P.append(place(torus((-2.4+4.8*.28,0,.3),.5,.045,rgb('d8cbb0'),n=40,k=8),(x,.75,2.9),A(u,bt+.4)+.01))
        lab+=[T('changes in one gene',*X(x0,4.1),38,ROSE,A(u,on+1.6)),T('not here' if u<th else 'somewhere else',*X(3.7,4.1),38,SOFT if u<th else ROSE,A(u,bt+.6)),T('hundreds of kilometres apart',W/2,195,40,SOFT,A(u,ot+1.2,.5,sm))]
    lab+=heads(u,c,('Fourth test','TEST 4',84,GLD),('Can selection','can the same answer appear twice?'),('In the deserts','pale mice on pale rock'),('But here','then, black lava'),('And there','and there, the mice are dark'),('On one lava','one flow: changes in a single gene',56),('On another','another flow: just as dark'),('But they do','but not those changes',58,ROSE),('Theirs','theirs are elsewhere in the book'),('The same problem','one problem, two different typos',60,GLD),y=90)
    return rooms.frame(P,rooms.tabletop(u,'2f6f70'),e,tg,ap=1.7,lab=lab)
# Idea: good depends on where. Subject: a brass balance. Light: warm lamp; the moon behind.
def s_balance(u,d,t,c):
    tw=c('With two');on=c('With one');so=c('So where');no=c('Where there');ns=c('So no spelling');yo=c('You may');st=c('It does not');bf=c('It means');lab=[]
    k1=K(u,tw+.4,1.2);k2=K(u,on+.6,1.4);k3=K(u,no+.8,1.4);fl=K(u,bf+.6,1.2);tilt=-.9*k1+k2*1.5-k3*1.25+.03*np.sin(u*1.6)+(1.0*fl if u>bf else 0);bal,pl,pr=balance_((0,-1.9,.8),tilt,1.18);P=[rooms.table(-7.4,7.4,-1.9,.8,'8a5a36',3.4),bal,rooms.pendant(0,5.9,.8,'2f6f70',1.1,1.1,11.)]
    if k1>0:P.append(place(rbc((0,0,0),1. if k2<.5 else .25,1.,rot('x',-.5)),pl+v3(0,.75+(1-k1)*6,0),.92))
    sv=k2*(1-k3)+fl
    if sv>.02:P.append(place(shield(),pr+v3(0,1.25+(1-min(1,sv))*5,.1),.92))
    m=K(u,on+.2,1.6)*(1-K(u,no,1.4))
    if m>0:P.append(place(mosquito(),(lerp(13,6.6,m)+.15*np.sin(u*3),3.4+.2*np.sin(u*2.2),1.6),1.05,rot('y',np.pi)))
    lab+=[T('illness',scr(pl[0],0)[0],925,38,ROSE,A(u,tw+1.)),T('two copies' if u<on else 'one copy',W/2,205,46,GLD,A(u,tw+.4,.4,no)),T('safer from severe malaria',scr(pr[0],0)[0],925,38,MINT,A(u,on+1.4,.5,no+.6)),T('no malaria here: advantage gone',W/2,205,42,SOFT,A(u,no+.6,.5,ns))]
    if u>yo:lab+=[T('strongest',W/2-230,205,46,SOFT,A(u,st)),seg(W/2-360,215,W/2-100,195,(255,90,110,255),8,A(u,st+.7)),T('best fit, here and now',W/2+190,205,46,GLD,A(u,bf+.2))]
    lab+=heads(u,c,('And what about','and people?'),('Now the sickle','the sickle cell puzzle'),('With two','two copies: serious disease',58,ROSE),('With one','one copy: protection',58,MINT),('So where','where malaria is common, it is kept'),('Where there','elsewhere, only the harm remains'),('So no spelling','no spelling is good everywhere, for ever',54,GLD),('You may','“survival of the fittest”',62),y=90)
    return rooms.frame(P,rooms.study(u,'night','5f6f8a','3a3a4a'),[np.sin(u*.12)*.7,1.0,18.5],[0,.5,0],ap=2.1,lab=lab)
# Idea: some change is luck, and there is no ladder. Subject: a jar of beads and a small handful; then a ladder that turns into a yarn tree.
def s_luck(u,d,t,c):
    im=c('Imagine');sh=c('A small handful');gd=c('That is called');no=c('And evolution');ld=c('It is not a ladder');tr=c('It is a tree');lab=[]
    if u<no:
        P=[rooms.table(-7.4,7.4,-2.2,1.,'8a5a36',3.4)];r=np.random.default_rng(7);k=K(u,im+.6,2.);P.append(place(jar(1.9,3.9),(-3.6,-2.2,1.),1.))
        for i in range(110):a=i*2.39996;q=1.5*np.sqrt(((i%16)+.5)/16);P.append(sph([-3.6+q*np.cos(a),-1.9+(i//16)*.46,1.+q*np.sin(a)],.27,SMALL if i%2 else BIG,.1))
        P.append(place(jar(.95,2.2),(3.9,-2.2,1.),1.));B=(1,1,0,1,1,1,0,1)
        for i,b in enumerate(B):
            g=K(u,im+.8+.22*i,.9)
            if g>0:P.append(sph(hop((-3.6,1.3,1.4),(3.9+.42*np.cos(i*2.1),-1.9+(i//3)*.5,1.+.42*np.sin(i*2.1)),g,2.2),.27,SMALL if b else BIG,.1))
        n=K(u,gd+.4,2.2)
        if n>0:
            P.append(place(jar(.95,2.2),(6.4,-2.2,1.),n))
        lab+=[T('the big jar: half and half',scr(-3.6,0)[0],880,38,SOFT,A(u,im+.3)),T('the handful: mostly blue',scr(4.4,0)[0],880,38,SKY,A(u,sh+.4))]
        if n>0:
            for i in range(8):P.append(sph([6.4+.42*np.cos(i*2.1),-1.9+(i//3)*.5,1.+.42*np.sin(i*2.1)],.27*K(u,gd+1.+.12*i,.5)+.001,SMALL,.1))
        room=rooms.study(u,'day','8a9a8a','4a5a5a',0.);e=[np.sin(u*.12)*.6,1.1,18.5];tg=[0,.0,0]
    else:
        k=K(u,tr-.6,2.8);P=[];f=K(u,ld+1.4,1.2)
        if f<1:
            q=v3(0,0,0);o=[mat(cap([[s*1.2,-3.6,0]],[[s*.9,4.4,0]],.16,rgb('a0683a'),.04),'wood') for s in (-1,1)]+[mat(cap([[-1.15+.03*i,-3.0+i*.95,0]],[[1.15-.03*i,-3.0+i*.95,0]],.12,rgb('b9793f'),.04),'wood') for i in range(8)];P.append(place(np.concatenate(o),(0,-1.1-f*1.5,.5),.68,rot('z',f*1.5)@rot('x',-.1)))
            if u>ld-.2 and f<.5:P.append(person(0,'man','8fb8ff',.6*K(u,ld-.2,.6)+.01,1.75,.6))
        if k>0:P.append(place(tree(u,k,glowup=K(u,tr+1.8,2.6)),(0,-2.35,.6),1.0))
        lab+=[T('you are one tip among many',1500,790,42,SOFT,A(u,tr+3.4))];room=(NONE,None);e=[np.sin(u*.12)*.7,.4,19.5];tg=[0,.2,0]
    lab+=heads(u,c,('Now, a warning','a warning'),('Not every','not every change is chosen'),('Some spellings','some spread by pure luck'),('Imagine','a handful from a big jar'),('A small handful','a small handful can be lopsided',58,SKY),('That is called','GENETIC DRIFT',88,GLD),('And evolution','evolution has no plan'),('It is not a ladder','not a ladder, with us at the top',58,ROSE),('It is a tree','a tree, and every tip is alive today',56,MINT),y=90)
    if u<no:return rooms.frame(P,room,e,tg,ap=2.1,lab=lab)
    return out(np.concatenate([dust(t)]+P),e,tg,ap=1.3,lab=lab)
# Idea: a shared mistake means a shared parent. Subject: the yarn tree, now standing in the library hall; then two chromosomes that join tip to tip.
@lru_cache(None)
def _page(torn):
    r=np.random.default_rng(4);o=[paper(1.9,2.5)]
    for i in range(8):o.append(ink(-.7,.7-.35*r.random(),.95-i*.25,.05,.03))
    if torn:o+=[mat(sph([(.18,.12,.02),(.3,.05,.02),(.1,.0,.02),(.24,.2,.02)],[.17,.13,.12,.1],rgb('2a1a3a'),.02),'cloth'),sph([.5,-.18,.03],.06,rgb('2a1a3a'),.02)]
    return np.concatenate(o)
def s_family(u,d,t,c):
    al=c('All living');ge=c('Genetics can');pr=c('If a printer');mo=c('Most animals');we=c('We cannot');st=c('We still');ap=c('And in apes');si=c('The simplest');he=c('Here is another');ch=c('Chimpanzees');hv=c('We have twenty');wh=c('So where');lk=c('Look inside');im=c('In the middle');tw=c('Two chapters');nt=c('We did not');co=c('We are cousins');sh=c('We share');P=[];lab=[]
    if pr<=u<mo:
        P=[rooms.table(-8.6,8.6,-2.2,1.,'8a5a36',3.4),place(_page(True),(-6.2,-.75,1.3),1.12,rot('x',-.15))]
        for i in range(4):
            k=K(u,pr+1.4+.6*i,1.);P.append(place(_page(True),hop((-6.2,-.75,1.2),(-2.4+i*2.9,-.75,1.3-.01*i),k,1.6),1.12*(k>0)+.001,rot('x',-.15)))
        lab+=[T('the first copy with a blot',scr(-5.9,0)[0],880,38,SOFT,A(u,pr+.6)),T('every later copy has it too',scr(2.4,0)[0],880,38,ROSE,A(u,pr+3.))];room=rooms.study(u,'day','8a8a9a','4a4a5a');e=[np.sin(u*.12)*.6,.8,18.5];tg=[0,.0,0]
    elif he<=u<nt:
        P=[dust(t)];e=[np.sin(u*.1)*.5,.2,19];tg=[0,0,0]
        if u<lk:
            hum=K(u,hv,1.);
            for r_,(n,y,cl_,t0,nm) in enumerate(((24,1.9,'d98a4a',ch,'chimpanzees: 24 pairs'),(23,-1.7,'5a9fd8',hv,'us: 23 pairs'))):
                k=K(u,t0,1.6)
                for i in range(n):
                    if k*n>i:
                        h=.92-.026*i;x=(i-11.5)*.74
                        for s in (-1,1):P.append(mat(cap([x+s*.13,y-h,0],[x+s*.13,y+h,0],.105,rgb(cl_)*(1. if s<0 else .78),.08),'cloth'))
                lab.append(T(nm,W/2,scr(0,y-1.5)[1],42,(255,190,140) if r_==0 else SKY,A(u,t0)))
            if u>wh:P.append(glow([11.5*.74,-1.7,.3],1.0,GOLD,.6*A(u,wh)));lab.append(T('?',scr(11.5*.74,0)[0],scr(0,-1.7)[1],80,GLD,A(u,wh)))
        else:
            j=K(u,im,2.2);A1,A2=5.6,6.4;gap=lerp(1.6,0,j);x0=-(A1+A2)/2-gap/2;P+=[place(rod(A1,.52,'d98a4a',.80),(x0,.3,0)),place(rod(A2,.52,'c9a04a',.17),(x0+A1+gap,.3,0)),place(rod(A1+A2,.46,'5a9fd8',.373),(-(A1+A2)/2,-2.35,0),K(u,tw,1.)+.001)] ;P.append(glow([x0+A1+gap/2,.3,.8],1.5,GOLD,.6*j))
            lab+=[T('two chromosomes, as in chimpanzees',W/2,330,40,(255,200,150),A(u,lk+.4,.5,im+.4)),T('two end pieces, head to head',W/2,330,40,GLD,A(u,im+1.4)),T('our chromosome 2',W/2,scr(0,-3.4)[1],42,SKY,A(u,tw+.6))]
    else:
        lit=None;gl=1.;P=[]
        if u<ge:gl=K(u,al,3.)
        elif u>=ap or (we<=u):lit=(8,) if u<ap else (7,8,9)
        if u>=nt:lit=(8,9)
        if mo<=u<we:lit=(4,5,6)
        room,light=sets.library(u,False,False);room=room.copy();m_=room[:,0]!=6;room[m_,8:11]*=.42;P=[room,place(tree(u,1.,lit,gl),(0,-2.75,.2),1.0)]+[lamp((x,y,4.5),rgb('ffe0b0')*2.2,7.) for x,y in ((-6,.5),(-3,3.6),(3,3.6),(6.5,.5))];e=[np.sin(u*.12)*.9,.9,lerp(19.5,18.,min(1,u/d))];tg=[0,.55,0];off=v3(0,-2.75,.2)
        fk=_N['b'];p=tpos(*fk)+off
        if si-.2<u<he:
            k=K(u,si,2.4)
            for i in (7,8,9):
                r_=route(i);q=[]
                for nm_,pts in r_:
                    q.append(pts)
                    if nm_=='b':break
                q=np.concatenate(q);m=max(2,int(len(q)*k));P.append(tube(q[:m]+off+[0,0,.2],.09,CORAL,.8))
            P+=[sph(p+[0,0,.35],.3*K(u,si+2.2,.6)+.001,CORAL,1.),glow(p+[0,0,.6],1.6,CORAL,.7*K(u,si+2.2,.6))];X,Y=scr(p[0],p[1],.3,18.6,.8);lab+=[T('one old break',X-230,Y+50,40,ROSE,A(u,si+2.4))]
        if u>=co:
            q=tpos(*_N['a'])+off;k=K(u,sh,1.4);pa=[pts for n_,pts in (route(8)[0],route(9)[0])]
            for pts in pa:P.append(tube(pts[:max(2,int(16*k))]+off+[0,0,.2],.09,GOLD,.8))
            P+=[sph(q+[0,0,.35],.28*k+.001,GOLD,1.),glow(q+[0,0,.6],1.5,GOLD,.6*k)];X,Y=scr(q[0],q[1],.3,18.6,.8);lab+=[T('a shared ancestor, about 6 million years ago',W/2,205,42,GLD,A(u,sh+1.))]
        cd=[(mo,(4,5,6),True),(we,(8,),False),(ap,(7,9),False)] if mo<=u<he else []
        for t0,ii,ok in cd:
            for i in ii:
                if ok and u>ap:continue
                pp=tpos(*_N[i])+off;ot=v3(np.cos(_N[i][0]),np.sin(_N[i][0]),0);X,Y=scr(*(pp-ot*.75),18.6,.8);lab+=[T('vitamin C' if ok else 'broken recipe',X,Y+(0 if i!=8 else 0),26,MINT if ok else ROSE,A(u,t0+.4))]
    lab+=heads(u,c,('That was Darwin','Darwin’s other great claim'),('All living','all living things are relatives',60,GLD),('Genetics can','can genetics test that?'),('If a printer','copied mistakes give the game away'),('Most animals','most animals make their own vitamin C',56),('We cannot','we cannot'),('We still','we still have the recipe, broken'),('And in apes','apes and monkeys: much the same damage',54),('The simplest','one old break, copied ever since',58,ROSE),('Here is another','another shared clue'),('Chimpanzees','24 pairs, and 23'),('So where','where did one go?'),('Look inside','look inside our chromosome 2'),('In the middle','joined tip to tip, near the middle',58,GLD),('Two chapters','two chapters, bound into one',60,GLD),('We did not','we did not come from chimpanzees'),('We are cousins','we are cousins',66,MINT),y=90)
    if he<=u<nt:return out(np.concatenate(P),e,tg,ap=1.2,lab=lab)
    return rooms.frame(P,room if pr<=u<mo else (NONE,light),e,tg,ap=1.9,bloom=.2,lab=lab)
def s_recap(u,d,t,c):
    sc=c('In science');dd=c('Darwin did not');wr=c('When it was');fi=c('Instead');nw=c('Now a made-up');fw=c('A few bacteria');kl=c('The drug killed');bm=c('And beat means');ns=c('That is natural');ev=c('So every living');tr=c('To read them');hu=c('The human one');no=c('No person');wh=c('So who');nx=c('Next time');P=[dust(t)];lab=[]
    if u<sc:
        P.append(place(tree(u,1.,None,1.),(0,-2.9,0),.62));lab=glossary(u,[(c('Typos happen'),'typos','happen by chance'),(c('Selection chooses'),'selection','chooses, without a plan'),(c('Drift is'),'drift','is luck'),(c('And shared'),'shared typos','show who is related')],110,82)
        lab=[(q[0],(q[1][0]-(0),q[1][1]))+tuple(q[2:]) if q[0]!='#' else q for q in lab]
    elif u<nw:
        P=[rooms.table(-9,9,-2.0,1.,'8a5a36',3.4)];nm=('jackpot tubes','peppered moths','island finches','dark mice','shared breaks');X=[(i-2)*3.5 for i in range(5)]
        ic=(place(_tube(),(0,0,0),1.05),place(moth(True),(0,1.25,0),.85),place(finch(.1),(0,0,0),1.05),place(animal('mouse','2e2624'),(0,.75,0),1.0),place(_page(True),(0,1.2,0),.95))
        for i in range(5):k=K(u,sc+.3+.35*i,.8);P.append(place(ic[i],(X[i],-2.0+(1-k)*7,1.2),1.));lab+=[T(nm[i],scr(X[i],0,1.)[0],850,31,SOFT,A(u,sc+.6+.35*i)),T('✓',scr(X[i],0)[0],scr(0,2.0)[1],64,MINT,A(u,fi+.2*i)) if False else seg(scr(X[i],0)[0]-26,scr(0,1.9)[1],scr(X[i],0)[0]-6,scr(0,1.9)[1]+22,(150,235,200,255),9,A(u,fi+.2*i)),seg(scr(X[i],0)[0]-6,scr(0,1.9)[1]+22,scr(X[i],0)[0]+34,scr(0,1.9)[1]-26,(150,235,200,255),9,A(u,fi+.2*i))]
        lab+=heads(u,c,('In science','tests it could have failed'),('Darwin did not','he did not know about DNA'),('When it was','it could have proved him wrong'),('Instead','instead, it filled in his missing page',58,GLD));return rooms.frame(P,rooms.study(u,'day','6f9a94','3f5a5a'),[np.sin(u*.1)*.5,.8,18.5],[0,.1,0],ap=2.2,lab=lab)
    elif u<fw:lab=news(u,nw,'Superbugs learn to beat our best antibiotic',300)+decode(u,[(c('Learn is'),'“learn”','the wrong word: nobody learned')],540)
    elif u<ev:
        room=rooms.clinic(u,'day',True,4.2);P=[rooms.table(-6,6,-2.2,1.2,'8a5a36',3.8)];a=np.linspace(0,2*np.pi,60);M=rot('x',-.62);q0=v3(0,.35,1.3);R=2.6;o=[mat(lathe([(R,-.1),(0,-.1)][::-1],rgb('e8c98a'),(0,0,0),60,rot('x',np.pi/2),gloss=.4),'paint'),torus((0,0,.0),R+.05,.09,rgb('d8e8f0'),n=70,k=8,em=.2,gloss=.9)];r=np.random.default_rng(9);dk=K(u,kl+.4,2.);gr=K(u,bm+.2,2.6);n=34
        for i in range(n):
            an=i*2.39996;q=R*.86*np.sqrt((i+.5)/n);hot=i in(5,12,23);s=1. if hot else (1-dk)+gr;hc=hot or gr>0
            if s>.02:o.append(place(kit_cap('ff6a5a' if hc else '6fd08a'),(q*np.cos(an),q*np.sin(an),.12),.26*s,rot('z',i*1.3+.1*np.sin(u*2+i))))
        P.append(place(np.concatenate(o),q0,1.25,M));lab=heads(u,c,('A few bacteria','a few were already different',58,ROSE),('The drug killed','the drug killed the rest'),('And beat means','the survivors multiplied'),('That is natural','natural selection, in a hospital',60,GLD))
        return rooms.frame(P,room,[np.sin(u*.1)*.5,1.2,18],[0,.2,0],ap=2.2,lab=lab)
    else:
        room,light=sets.library(u,False,False);g=K(u,wh,2.4);P=[room,rooms.stand(0,-1.25,1.5,1.25,-4.),place(open_book(hl=(1,3,8)),(0,.35,1.6),.92,rot('x',-.1)),lamp((-4,3,6),rgb('ffc58a')*1.5,9.),lamp((4,3,6),rgb('ffc58a')*1.3,9.)]
        i=int((u-tr)*2.2)%22 if u>tr else 0;P.append(glow([(-1.85 if i<11 else .35)+((u*2.2)%1)*1.5,1.45-(i%11)*.21,2.4],.34,GOLD,1.*A(u,tr)))
        if g>0:P+=[mat(torus((lerp(12,3.6,g),1.5,4.),1.5,.2,BRASS,n=70,k=12,gloss=.9),'paint'),glow([lerp(12,3.6,g),1.5,3.9],2.2,rgb('9fe0ff'),.5*g),cap([lerp(12,3.6,g)+1.1,.4,4.],[lerp(12,3.6,g)+2.6,-1.6,4.],.2,BRASS*.8,.06)]
        lab=heads(u,c,('So every','the results of a very long experiment',56),('To read them','thousands of books, letter by letter'),('The human one','3,000,000,000 letters',66,GLD),('No person','no person could ever do that',58,ROSE),('So who','so who, or what, could?',62),('Next time','NEXT: THE NEW READER',80,LILAC));return rooms.frame(P,(NONE,light),[np.sin(u*.12)*.9,.7,17],[0,.3,0],ap=2.0,bloom=.2,lab=lab)
    return out(np.concatenate(P),[0,.2,19],ap=1.,lab=lab)
S=dict(open=s_open,voyage=s_voyage,idea=s_idea,wallace=s_wallace,gap=s_gap,slots=s_slots,moth=s_moth,finch=s_finch,mouse=s_mouse,balance=s_balance,luck=s_luck,family=s_family,recap=s_recap)
if __name__=='__main__':main(S)
