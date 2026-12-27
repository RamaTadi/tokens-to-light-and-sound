import json,sys,subprocess,os,re,numpy as np
from PIL import Image,ImageDraw,ImageFont
TL=json.load(open('timeline.json'));W,H=1920,1080;rng=np.random.default_rng(5)
F=lambda s,w='Bold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
def rgb(h):return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])**1.6
BASE={'A':rgb('35e07f'),'T':rgb('ff5a72'),'C':rgb('3ea6ff'),'G':rgb('ffc23d')};PAIR=dict(A='T',T='A',C='G',G='C');GL='ATCGU?';BASE['U']=rgb('d07bff')
BACK=rgb('a9bcf0');PHOS=rgb('ff9b52');WHITE=rgb('e8eeff')
clamp=lambda x:np.clip(x,0,1)
def ease(x):x=np.clip(x,0,1);return x*x*x*(x*(x*6-15)+10)
lerp=lambda a,b,t:a+(b-a)*t
def prim(t,a,r,c,em=0,al=1,b=None):
    a=np.atleast_2d(a);n=len(a);o=np.zeros((n,13),np.float32);o[:,0]=t;o[:,1:4]=a;o[:,4:7]=a if b is None else b;o[:,7]=r;o[:,8:11]=c;o[:,11]=em;o[:,12]=al;return o
sph=lambda a,r,c,em=0:prim(0,a,r,c,em)
cap=lambda a,b,r,c,em=0:prim(1,a,r,c,em,1,np.atleast_2d(b))
def memb(a,r,c,al,seed=None):
    a=np.atleast_2d(a);return prim(2,a,r,c,0,al,rng.random(a.shape)*40 if seed is None else seed)
glow=lambda a,r,c,al:prim(3,a,r,c,0,al)
glyph=lambda a,r,ch,c=(1,1,1),al=1:prim(4,a,r,np.array(c),GL.index(ch),al)
def rot(axis,a):
    c,s=np.cos(a),np.sin(a)
    M={'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[axis];return np.array(M)
def xf(P,M,off=(0,0,0)):
    P=P.copy();P[:,1:4]=P[:,1:4]@M.T+off
    cs=(P[:,0]==1);P[cs,4:7]=P[cs,4:7]@M.T+off
    ms=(P[:,0]==5)
    if ms.any():
        n=P[ms,4:7]@M.T;P[ms,4:7]=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
    return P
# ---------- dust ----------
DUST=(rng.random((420,3))-.5)*[46,28,44]
def dust(t,c=(1.,.80,.52)):
    p=DUST+np.stack([np.sin(t*.13+DUST[:,1]),np.cos(t*.11+DUST[:,0])*.8+0*t,np.sin(t*.07+DUST[:,2])],1)
    return glow(p,.05,np.array(c),.4)
# ---------- molecular DNA ----------
SEQ='ATGCCGTAAGCTTGACGGATCCAGTATG'
def ring(center,u,v,rad,n,phase=0):
    a=np.arange(n)/n*2*np.pi+phase;return center+rad*(np.outer(np.cos(a),u)+np.outer(np.sin(a),v))
def nucleotide(P,inner,up,letter):
    """atoms of one nucleotide: backbone point P, unit vector toward partner, helix axis"""
    t=np.cross(up,inner);out=[sph(P,.25,PHOS,.12)]
    out.append(sph(ring(P,t,up,.3,3,.5),.13,rgb('ff4f4f')))
    su=ring(P+inner*.48,inner,t,.23,5);out.append(sph(su,.15,BACK));out.append(cap(su,np.roll(su,-1,0),.07,BACK))
    col=BASE[letter];c1=P+inner*1.0;r1=ring(c1,inner,t,.25,6);out+=[sph(r1,.155,col,.22),cap(r1,np.roll(r1,-1,0),.085,col,.2)]
    if letter in 'AG':
        r2=ring(c1+inner*.36,inner,t,.21,5);out+=[sph(r2,.15,col,.22),cap(r2,np.roll(r2,-1,0),.085,col,.2)]
    out.append(cap(P,P+inner*.8,.08,BACK));return np.concatenate(out)
def dna(n,labels=False,R=2.0,rise=.62,tw=.57):
    out=[];bb=[[],[]]
    for i in range(n):
        y=(i-(n-1)/2)*rise;a=i*tw;k=SEQ[i%len(SEQ)]
        A=np.array([np.cos(a)*R,y,-np.sin(a)*R]);B=np.array([np.cos(a+2.65)*R,y,-np.sin(a+2.65)*R])
        d=B-A;L=np.linalg.norm(d);d/=L
        out+=[nucleotide(A,d,np.array([0,1.,0]),k),nucleotide(B,-d,np.array([0,1.,0]),PAIR[k])]
        nb=2 if k in 'AT' else 3;side=np.cross([0,1.,0],d)
        for j in range(nb):
            o=side*(j-(nb-1)/2)*.17;dots=np.array([lerp(A,B,f)+o for f in (.455,.5,.545)]);out.append(sph(dots,.045,WHITE,.9))
        bb[0].append(A);bb[1].append(B)
        if labels:
            for P,dd,l in ((A,d,k),(B,-d,PAIR[k])):
                p=P+dd*1.05;toward=np.array([p[0],0,p[2]]);out.append(glyph(p,.3,l))
    for s in bb:
        s=np.array(s);out.append(cap(s[:-1],s[1:],.13,BACK,.05))
    return np.concatenate(out)
HOOK=dna(40);LAD=dna(22,True)
# ---------- cells ----------
cells=[]
for row in range(-10,11):
    for q in range(-14,15):
        p=np.array([(q+(row&1)*.5)*1.75,row*1.52,0])+(rng.random(3)-.5)*[.25,.25,.9]
        if row==0 and q==0:p=np.zeros(3)
        cells.append(p)
cells=np.array(cells);n=len(cells);CM=memb(cells,.9+rng.random(n)*.12,rgb('ff8f86'),.62)
nu=cells+(rng.random((n,3))-.5)*.4;CN=sph(nu,.25,rgb('8c5bff'),.35)
org=np.repeat(cells,7,0)+(rng.random((n*7,3))-.5)*1.0;CO=sph(org,.07,rgb('ffb35c'),.25)
CELLALL=np.concatenate([CM,CN,CO])
def fib(n):
    i=np.arange(n)+.5;phi=np.arccos(1-2*i/n);th=i*2.39996;return np.stack([np.sin(phi)*np.cos(th),np.cos(phi),np.sin(phi)*np.sin(th)],1)
def walk(n,steps,rad,step):
    out=[]
    for j in range(n):
        v=(rng.random(3)-.5)*rad;d=rng.standard_normal(3);pts=[v]
        for i in range(steps):
            d=d*.8+rng.standard_normal(3)*.45;v=v+d/np.linalg.norm(d)*step
            if np.linalg.norm(v)>rad:d=-v;v=v*rad/np.linalg.norm(v)
            pts.append(v)
        out.append(np.array(pts))
    return out
# nucleus scene
nuc=[memb([0,0,0],5.6,rgb('ff9a8a'),.30,[[1,2,3]]),memb([0,0,0],2.05,rgb('9a6bff'),.55,[[9,2,3]])]
pores=fib(70)*2.06
for p in pores:
    nn=p/np.linalg.norm(p);u=np.cross(nn,[0,1,.01]);u/=np.linalg.norm(u);v=np.cross(nn,u);nuc.append(sph(ring(p,u,v,.11,7),.045,rgb('d7c2ff'),.35))
for j,w in enumerate(walk(16,34,1.6,.24)):nuc.append(cap(w[:-1],w[1:],.06,rgb(['ff6fc0','5fd0ff','ffd166'][j%3]),.55))
for i in range(22):
    d=rng.standard_normal(3);d/=np.linalg.norm(d);c=d*(2.9+rng.random()*1.9);a=rng.standard_normal(3);a/=np.linalg.norm(a)
    nuc.append(cap(c-a*.3,c+a*.3,.25,rgb('ff7a2f'),.15));z=c+np.outer(np.linspace(-.25,.25,5),a);nuc.append(sph(z+a*0+(rng.random((5,3))-.5)*.3,.11,rgb('ffc27a'),.3))
for j,w in enumerate(walk(5,24,4.9,.3)):
    m=np.linalg.norm(w,axis=1)>2.5;nuc.append(sph(w[m],.085,rgb('6fe0d0'),.2))
nuc.append(sph(fib(420)*(2.4+rng.random((420,1))*3.0),.033,rgb('ffd9c0'),.3))
NUC=np.concatenate(nuc)
# chromosomes: fibrous X
def chromosome(color,h,n=300):
    out=[]
    for sx in (-1,1):
        t=rng.random(n)*2-1;ang=rng.random(n)*6.283
        waist=.45+.55*np.minimum(1,np.abs(t)*2.4);rad=.17*waist*np.sqrt(np.clip(1-np.abs(t)**6,0,1))+.02
        cx=sx*(.07+.3*np.abs(t)**1.3);P=np.stack([cx+np.cos(ang)*rad,t*h*.72,np.sin(ang)*rad],1)+(rng.random((n,3))-.5)*.05
        out.append(sph(P,.068,color*(.8+.4*rng.random((n,1))),.14))
    return np.concatenate(out)
CH=[]
for p in range(23):
    row=0 if p<8 else (1 if p<16 else 2);cnt=[8,8,7][row];i=p-[0,8,16][row]
    x=(i-(cnt-1)/2)*2.05;y=[2.5,-.05,-2.35][row];h=1.35-p*.033
    for par in (0,1):
        CH.append((chromosome(rgb('3ea6ff') if par else rgb('ff5fa8'),h,230),(rng.random(3)-.5)*[18,10,12],np.array([x+(.4 if par else -.4),y,0]),rng.random()))
# unwinding: beads on a string
def chroma():
    N=26;pos=np.array([[(i-(N-1)/2)*1.25,np.sin(i*1.9)*.75,np.cos(i*1.9)*.75] for i in range(N)])
    z=walk(1,N-1,1.7,.75)[0]*[1,1.5,1]
    return pos,z
NS,NZ=chroma()
# pairing molecules (flat, facing camera)
def basemol(letter,side):
    x=np.array([side*1.0,0,0.]);y=np.array([0,1.,0]);col=BASE[letter];out=[]
    def rg(c,rad,n,ph):
        r=ring(c,x,y,rad,n,ph);return [sph(r,.27,col,.2),cap(r,np.roll(r,-1,0),.14,col,.18)]
    if letter in 'AG':
        out+=rg(x*-.75,.62,6,0);out+=rg(x*-1.72,.5,5,0);tail=x*-2.2
    else:
        out+=rg(x*-.75,.62,6,0);tail=x*-1.37
    end=tail-x*.9;out+=[cap(tail,end,.12,BACK),sph(end,.3,BACK),sph(end-x*.55,.42,PHOS,.15),glyph(x*(-1.2 if letter in'AG' else -.75)+[0,0,.75],.55,letter)]
    return np.concatenate(out)
PM={l:basemol(l,1 if l in'AC' else -1) for l in 'ATCG'}
def nt_simple(letter,flip,new):
    """flat nucleotide for the copying scene: backbone at y=0, base points up (flip=False)"""
    s=-1 if flip else 1;col=BASE[letter]
    out=[sph([0,0,0],.27,WHITE if new else PHOS,.5 if new else .15),cap([0,0,0],[0,s*.45,0],.11,BACK)]
    r=ring(np.array([0,s*.8,0]),np.array([1.,0,0]),np.array([0,1.,0]),.29,6,np.pi/2);out+=[sph(r,.17,col,.25),cap(r,np.roll(r,-1,0),.1,col,.2)]
    if letter in 'AG':
        r=ring(np.array([0,s*1.17,0]),np.array([1.,0,0]),np.array([0,1.,0]),.21,5,np.pi/2);out+=[sph(r,.15,col,.25),cap(r,np.roll(r,-1,0),.09,col,.2)]
    out.append(glyph([0,s*.82,.55],.3,letter));return np.concatenate(out)
STREAM=np.stack([rng.random(2600)*2-1,rng.random(2600),rng.random(2600)],1);STL=rng.integers(0,4,2600)
# ---------- scenes: return (prims, eye, target, fov, focus, aperture, bgEdge, bgCentre, bloom, fog, labels) ----------
# felt cloths behind the plain shots: (edge, centre)
BG=(rgb('0e1a26'),rgb('3d6378'))
LIGHT=dict(dir=(-.45,.7,.62),key=(2.1,1.72,1.3),fill=(.30,.30,.42),shadow=.8,haze=0.,reach=13.,exposure=1.06)
def header(eye,tg,fov,focus,ap,bg,bloom,fog,n):
    """camera, background and light for the renderer; bg may carry a third item, a dict that changes LIGHT"""
    l={**LIGHT,**(bg[2] if len(bg)>2 else {})};return np.array([*eye,*tg,fov,focus,ap,*bg[0],*bg[1],bloom,fog,n,*l['dir'],*l['key'],*l['fill'],l['shadow'],l['haze'],l['reach'],l['exposure']],np.float32)
def mat(P,name):
    """give the shapes in P a surface pattern: wood, cloth, plaster, tissue, stone, clay, knit, skin, paint or paper (it stays fixed to the set, so use it on things that stand still)"""
    P=P.copy();k=np.isin(P[:,0],(0,1,5));P[k,11]=P[k,11]%10+10*(1+('wood','cloth','plaster','tissue','stone','clay','knit','skin','paint','paper').index(name));return P
def out(P,eye,tg=(0,0,0),fov=38,focus=None,ap=2.2,bg=BG,bloom=.16,fog=.03,lab=()):
    eye=np.array(eye,float);tg=np.array(tg,float)
    if len(bg)==2:P=np.concatenate([P,prim(8,(0,0,0),0,(0,0,0)),rimlight((.6,.45,-.6),rgb('ffc890')*.7)])   # no place of its own: hang it before the felt cloth
    return P,eye,tg,fov,np.linalg.norm(eye-tg) if focus is None else focus,ap,bg,bloom,fog,lab
def s_hook(u,d,t):
    k=ease(u/d);M=rot('z',-1.12)@rot('y',u*.42);P=xf(HOOK,M,(0,-.6,0))
    return out(np.concatenate([P,dust(t),glow([0,0,-6],11,rgb('3355ff'),.35)]),[lerp(-5,1,k),lerp(1.5,.3,k),lerp(13.5,19,k)],ap=3.0,
        lab=[('THE CODE INSIDE YOU',(W/2,120),92,(255,255,255),ease((u-.8)/1.2))])
def s_cells(u,d,t):
    k=ease(u/d);z=np.exp(lerp(np.log(46),np.log(4.6),k));bob=CELLALL
    return out(np.concatenate([bob,dust(t)]),[z*.12*np.sin(k*3),-z*.14,z],focus=z,ap=2.4,bg=(rgb('0a0614'),rgb('3a1c4a')),fog=.015,
        lab=[('about 30 trillion cells',(W/2,110),66,(255,255,255),ease((u-1.2)/.8)*(1-ease((u-d+1.4)/.6)))])
def s_nucleus(u,d,t):
    k=ease((u-1.2)/(d-1.2));r=lerp(19,7.0,k);a=.5-u*.11
    P=xf(NUC,rot('y',u*.12))
    return out(np.concatenate([P,dust(t),glow([0,0,0],3.6,rgb('8855ff'),.22)]),[r*np.sin(a),r*.18,r*np.cos(a)],focus=r-1.2,ap=2.6,bg=(rgb('10040c'),rgb('3d1a3a')),
        lab=[('nucleus: the library',(W/2,110),66,(225,208,255),ease((u-1.4)/.7))])
def s_chrom(u,d,t):
    parts=[dust(t)]
    for i,(g,fr,to,dl) in enumerate(CH):
        k=ease((u-.3-dl*1.4)/2.6);M=rot('y',(1-k)*5*dl+np.sin(u*.9+dl*9)*.35*k)@rot('x',(1-k)*4)@rot('z',(1-k)*3*dl)
        parts.append(xf(g,M,lerp(fr,to,k)))
    a=ease((u-3.2)/.8)
    return out(np.concatenate(parts),[np.sin(u*.25-1)*2.2,0,lerp(21,18.6,ease(u/d))],fov=38,ap=1.6,
        lab=[('from mum: 23',(560,75),52,(255,135,190),a),('from dad: 23',(1360,75),52,(115,190,255),a),('shown tightly packed, as when a cell divides',(W/2,925),30,(170,185,220),a)])
def s_unwind(u,d,t):
    parts=[dust(t)];pos=np.array([lerp(NZ[i],NS[i],ease((u-.6-i*.05)/2.4)) for i in range(len(NS))])
    for i,c in enumerate(pos):
        nxt=pos[min(i+1,len(pos)-1)]
        parts.append(sph(c,.42,rgb('8c5bff'),.15));parts.append(sph(c+fib(14)*.36,.19,rgb('a47cff'),.12))
        a=np.linspace(0,1.7*2*np.pi,58)+i;x=np.linspace(-.3,.3,58)
        for ph,colr in ((0,rgb('ff6fc0')),(1,rgb('5fd0ff'))):
            W_=np.stack([x+ph*.13,np.cos(a)*.66,np.sin(a)*.66],1)+c;parts.append(cap(W_[:-1],W_[1:],.055,colr,.35))
        if i<len(pos)-1:
            for ph,colr,o in ((0,rgb('ff6fc0'),0),(1,rgb('5fd0ff'),.13)):
                parts.append(cap(c+[.3+o,np.cos(1.7*2*np.pi+i)*.66,np.sin(1.7*2*np.pi+i)*.66],nxt+[-.3+o,np.cos(i+1)*.66,np.sin(i+1)*.66],.055,colr,.35))
    k=ease((u-2.4)/(d-2.4));eye=[lerp(0,-3.5,k),lerp(1.5,1.1,k),lerp(19,8,k)]
    return out(np.concatenate(parts),eye,[lerp(0,-.5,k),0,0],ap=3.0,
        lab=[('DNA',(W/2,130),120,(255,255,255),ease((u-3)/1)),('wound around protein spools',(W/2,235),38,(190,175,255),ease((u-3.6)/1))])
def s_ladder(u,d,t):
    k=ease(u/d);y=lerp(2.4,-2.4,k);M=rot('y',u*.38);P=xf(LAD,M)
    g=P[:,0]==4;p=P[g,1:4];P[g,1:4]=p+(p*[1,0,1])/np.maximum(np.linalg.norm(p*[1,0,1],axis=1)[:,None],.1)*.0+[0,0,.75]
    return out(np.concatenate([P,dust(t)]),[0,y+1.2,lerp(17,11.5,k)],[0,y,0],focus=lerp(16,10.3,k),ap=3.4)
def s_pair(u,d,t):
    parts=[dust(t)];lab=[]
    for i,(a,b,y,nb) in enumerate((('A','T',1.75,2),('C','G',-1.75,3))):
        t0=1.0+i*1.9;k=ease((u-t0)/1.3);gap=lerp(3.6,.55,k);bob=np.sin(t*2+i)*.06*(1-k)
        parts+=[xf(PM[a],np.eye(3),(-gap+.0,y+bob,0)),xf(PM[b],np.eye(3),(gap,y-bob,0))]
        if k>.75:
            al=(k-.75)*4
            for j in range(nb):
                yy=y+(j-(nb-1)/2)*.36;xs=np.linspace(-.42,.42,5)*al
                parts.append(sph(np.stack([xs,np.full(5,yy),np.zeros(5)],1),.075,WHITE,1.2))
        parts.append(glow([0,y,.5],2.4,WHITE,max(0,1-abs(u-t0-1.3)*2)*.5))
        lab.append((f'{a} + {b}:  {nb} bonds',(960,225 if i==0 else 868),40,(210,225,255),ease((u-t0-1.2)/.6)))
    return out(np.concatenate(parts),[np.sin(u*.45-1.5)*3,.8,lerp(17,15,ease(u/d))],ap=2.0,lab=lab)
CS='ATGCCGTAAGCT'
NT={(l,f,n):nt_simple(l,f,n) for l in 'ATCG' for f in (0,1) for n in (0,1)}
def s_copy(u,d,t):
    parts=[dust(t)];tops=[];bots=[];nt_=[];nb_=[];front=0
    for i,l in enumerate(CS):
        x=(i-5.5)*1.02;o=ease((u-1-i*.16)/1.0);g=lerp(1.45,3.55,o);k=ease((u-2.5-i*.2)/.9);front=max(front,x*(o>.5)+-6*(o<=.5))
        parts+=[xf(NT[l,0,0],np.eye(3),(x,-g,0)) if False else xf(NT[l,1,0],np.eye(3),(x,g,0)),xf(NT[PAIR[l],0,0],np.eye(3),(x,-g,0))]
        tops.append([x,g,0]);bots.append([x,-g,0])
        if k>0:
            for nl,fl,y,dr,store in ((PAIR[l],0,g-2.9,-1,nt_),(l,1,-g+2.9,1,nb_)):
                off=np.array([(1-k)*4,(1-k)*dr*1.0,(1-k)*5]);p=np.array([x,y,0])+off
                parts.append(xf(NT[nl,fl,1],rot('z',(1-k)*3),p))
                if k>.95:store.append([x,y,0])
    for s,c in ((tops,BACK),(bots,BACK),(nt_,WHITE),(nb_,WHITE)):
        if len(s)>1:s=np.array(s);parts.append(cap(s[:-1],s[1:],.13,c,.15))
    if 1<u<4.2:
        fx=lerp(-6.2,6.4,(u-1)/3.2);parts.append(memb([fx,0,-.3],1.7,rgb('c58bff'),.5,[[3,3,3]]));parts.append(glow([fx,0,0],2.6,rgb('a060ff'),.3))
    return out(np.concatenate(parts),[np.sin(u*.3-1)*2.5,1,19],ap=1.8,
        lab=[('old half + new half = two identical copies',(W/2,70),46,(215,228,255),ease((u-4.3)/.8))])
def s_text(u,d,t):
    k=u/d;z0=lerp(8,-26,ease(k)*.6+k*.4)
    th=STREAM[:,0]*np.pi;rad=6+STREAM[:,1]*3;z=-STREAM[:,2]*75+10
    P=np.stack([np.cos(th)*rad,np.sin(th)*rad,z],1)
    parts=[dust(t),glow([0,0,z0-30],13,rgb('3a63ff'),.6)]
    for i,l in enumerate('ATCG'):
        m=STL==i;parts.append(prim(4,P[m],.42,BASE[l]*1.5,i,.95))
    v=round(3.1e9*ease(u/4)/1e7)*1e7
    return out(np.concatenate(parts),[0,0,z0],[0,0,z0-10],fov=62,focus=11,ap=2.0,bloom=.34,fog=.05,
        lab=[(f'{int(v):,} letters',(W/2,500),96,(255,255,255),1)])
def s_next(u,d,t):
    n=110;k=ease((u-.3)/(d-1));i=np.arange(n);f=i/n
    line=np.stack([(f-.5)*19,np.sin(i*.45)*.4,np.zeros(n)],1)
    helx=np.stack([np.cos(i*1.0)*(1.3+np.sin(i*.13))+np.sin(i*.075)*2.2,(f-.5)*4.6+np.sin(i*.33)*.9,np.sin(i*1.0)*(1.3+np.cos(i*.11))],1)@rot('y',u*.55).T
    P=lerp(line,helx,k);cols=np.array([rgb(c) for c in ('ff5fa8','ffb03d','38e08a','3ea6ff','9a6bff')])
    c=np.array([cols[(j*7)%5] for j in range(n)])
    parts=[sph(P,.27,c,.18),cap(P[:-1],P[1:],.11,BACK,.05),dust(t),glow([0,0,0],5,rgb('6655ff'),.3*k)]
    side=P+np.stack([np.sin(i*2.1),np.cos(i*1.7),np.sin(i*1.3)],1)*.42;parts.append(sph(side,.15,c*.8,.15))
    return out(np.concatenate(parts),[0,.6,lerp(19,13,ease(u/d))],ap=2.4,lab=[('letters → proteins → you',(W/2,110),60,(255,255,255),ease((u-1.5)/1))])
S=dict(hook=s_hook,cells=s_cells,nucleus=s_nucleus,chrom=s_chrom,unwind=s_unwind,ladder=s_ladder,pair=s_pair,copy=s_copy,text=s_text,next=s_next)
# ---------- renderer + overlay ----------
atlas=Image.new('L',(128*len(GL),128),0);ad=ImageDraw.Draw(atlas)
for i,l in enumerate(GL):ad.text((i*128+64,64),l,font=F(104,'ExtraBold'),fill=255,anchor='mm')
def start():
    p=subprocess.Popen(['./rend'],stdin=subprocess.PIPE,stdout=subprocess.PIPE);p.stdin.write(np.array(atlas.size,np.int32).tobytes()+atlas.tobytes());return p
cache={}
def textimg(text,size,color,box=False,weight='Bold'):
    key=(text,size,color,box)
    if key not in cache:
        f=F(size,'SemiBold' if box else weight);l,t,r,b=f.getbbox(text,anchor='ls');w=r-l+48;h=int(size*1.45)
        im=Image.new('RGBA',(w,h),(0,0,0,165 if box else 0));dr=ImageDraw.Draw(im)
        dr.text((w/2,h*.72),text,font=f,fill=color+(255,),anchor='ms',stroke_width=0 if box else max(2,size//18),stroke_fill=(0,0,0,170))
        cache[key]=im
    return cache[key]
def paste(img,im,cx,cy,al):
    if al<=.01:return
    if al<1:im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:int(v*al)))
    img.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
def frame(proc,t):
    i=next((j for j,s in enumerate(TL) if t<s['start']+s['dur']),len(TL)-1);sc=TL[i];u=t-sc['start'];d=sc['dur']
    P,eye,tg,fov,focus,ap,bg,bloom,fog,lab=S[sc['name']](u,d,t)
    hd=header(eye,tg,fov,focus,ap,bg,bloom,fog,len(P))
    proc.stdin.write(hd.tobytes()+np.ascontiguousarray(P,np.float32).tobytes());proc.stdin.flush()
    buf=proc.stdout.read(W*H*3);img=Image.frombuffer('RGB',(W,H),buf).convert('RGBA')
    for text,(x,y),size,color,al in lab:paste(img,textimg(text,size,color),x,y,float(al))
    parts=[p.strip() for p in re.findall(r'[^.?!:]+[.?!:]?',sc['text']) if p.strip()];tot=sum(map(len,parts));a=sc['vs']
    for p in parts:
        dd=sc['vd']*len(p)/tot
        if a<=u<a+dd+.05:paste(img,textimg(p,46,(255,255,255),True),W/2,1012,1)
        a+=dd
    f=clamp(max(1-u/.4,1-(d-u)/.4))
    img=img.convert('RGB')
    if f>0:img=Image.blend(img,Image.new('RGB',(W,H),(2,3,10)),float(f))
    return img
if __name__=='__main__':
    mode=sys.argv[1];proc=start()
    if mode=='stills':
        import time;os.makedirs('st',exist_ok=True)
        for j,s in enumerate(TL):
            if len(sys.argv)>2 and s['name'] not in sys.argv[2:]:continue
            t0=time.time();frame(proc,s['start']+s['dur']*.75).save(f'st/{j}.jpg',quality=90);print(s['name'],round(time.time()-t0,2),flush=True)
    else:
        for s in TL:
            if s['name'] not in sys.argv[2:]:continue
            f=f"seg_{s['name']}.mp4"
            if os.path.exists(f):continue
            ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-framerate','30','-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','tmp_'+f],stdin=subprocess.PIPE)
            for k in range(round(s['dur']*30)):ff.stdin.write(frame(proc,s['start']+k/30).tobytes())
            ff.stdin.close()
            if ff.wait()==0:os.rename('tmp_'+f,f);print('done',s['name'],flush=True)

def lamp(pos,col,r):
    """a small warm light that reaches about r units (no shadows)"""
    return prim(6,pos,r,col)
def rimlight(d,col):
    """direction and colour of the edge light"""
    return prim(7,d,0,col)
