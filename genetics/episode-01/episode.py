import os,sys,re,json,subprocess,time,numpy as np
from PIL import Image,ImageDraw
from film import *
from film import TL
import shapes,people,kit,sets
from mini import twist,lathe,torus,stitches
from functools import lru_cache
BLUE=BG;WARM=(rgb('1c1019'),rgb('6b4358'));DARK=(rgb('0b0e18'),rgb('303c5c'));ROOM=(rgb('1a120d'),rgb('6b5038'))
def A(u,t0,fade=.6,t1=1e9):return float(ease((u-t0)/fade)*(1-ease((u-t1)/fade)))
def L(text,y,t0,u,size=60,color=(255,255,255),x=W/2,t1=1e9):return (text,(x,y),size,color,A(u,t0,.6,t1-.6))
def proj(p,eye,tg,fov):
    f=tg-eye;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);up=np.cross(r,f);d=np.asarray(p)-eye;F=(H/2)/np.tan(np.radians(fov)/2)
    return (W/2+d@r*F/(d@f),H/2-d@up*F/(d@f))
def threadpts(n=900,turns=9):
    s=np.linspace(0,1,n);return np.stack([(s-.5)*26,np.sin(s*turns*6.283)*1.5+np.sin(s*23)*.8,np.cos(s*turns*6.283)*1.5+np.cos(s*31)*.6],1)
TH=threadpts();_w=walk(1,899,1.0,.09)[0];TB=_w/np.abs(_w).max()
def thread(k,col,r=.12,em=.10,grow=1.):
    """the thread of DNA as two-ply yarn; k packs it into a ball, grow lets it unroll"""
    P=lerp(TH,TB,k);P=P[:max(8,int(len(P)*grow))];r=r*(1-.45*k);return twist(P,r*.62,col*.8,col*.45+rgb('ffffff')*.45,r*5.2,thick=r*.66,em=em)
CELL1=np.concatenate([memb([0,0,0],5.4,rgb('ff9a8a'),.34,[[1,2,3]]),memb([1.0,.3,-.8],1.7,rgb('9a6bff'),.5,[[9,2,3]])])
# proteins: folded chains with jobs
def fold(seed,n=46,rad=1.0):
    r=np.random.default_rng(seed);v=np.zeros(3);d=r.standard_normal(3);o=[]
    for i in range(n):
        d=d*.55+r.standard_normal(3)*.8-v*.55/rad;v=v+d/np.linalg.norm(d)*.33;o.append(v)
    o=np.array(o);return o-o.mean(0)
FOLDS=[fold(i) for i in range(5)]
def protein(i,pos,ang,col,s=1.0):
    P=FOLDS[i]@rot('y',ang).T*s+pos;return np.concatenate([sph(P,.23*s,col,.2),cap(P[:-1],P[1:],.12*s,col*.7,.1)])
# ladder pieces
def ladder(seq,y_top=1.55,dx=1.15,letters=True,mul=None):
    o=[];n=len(seq);xs=(np.arange(n)-(n-1)/2)*dx
    for i,l in enumerate(seq):
        o.append(NT[l,1,0] if False else xf(NT[l,1,0],np.eye(3),(xs[i],y_top,0)));o.append(xf(NT[PAIR[l],0,0],np.eye(3),(xs[i],-y_top,0)))
    for yy in (y_top,-y_top):
        P=np.stack([xs,np.full(n,yy),np.zeros(n)],1);o.append(cap(P[:-1],P[1:],.14,BACK,.15))
    return o
def helixP(n,ang,tilt=0.,off=(0,0,0)):
    return xf(HX,rot('z',tilt)@rot('y',ang),off)
HX=dna(40);HXL=dna(20,True)
# ---------------- scenes ----------------
def s_open(u,d,t,c):
    k=ease((u-c[3])/3.0)*(1-ease((u-c[4])/2.5))
    P=thread(k,rgb('49b4e8'),grow=max(.02,ease(u/4)))
    parts=[dust(t),xf(P,rot('y',u*.12)),glow([0,0,0],3+3*k,rgb('ffb060'),.12*k)]
    hb=ease((u-c[5])/2.0)
    if hb>0:parts.append(xf(HX,rot('z',-1.15)@rot('y',u*.4),(0,lerp(-14,-.3,hb),-2)))
    lab=[L('about 2 metres of thread, from one cell',130,c[1],u,52,t1=c[3]),L('inside something far too small to see',130,c[3],u,52,t1=c[4]),
         L('THE BOOK INSIDE YOU',150,c[7],u,104),L('Episode 1',260,c[8],u,44,(170,200,255))]
    return out(np.concatenate(parts),[0,0,lerp(17,21,ease(u/d))],ap=2.4,bg=DARK,bloom=.3,lab=lab)
def s_cell(u,d,t,c):
    if u<c[2]:
        k=ease((u-c[1]*.5)/(c[2]-c[1]*.5));z=lerp(20,9.5,k);tg=[lerp(0,.1,k),lerp(-1.0,-1.6,k),0]
        return out(np.concatenate([shapes.hand(),dust(t)]),[tg[0]+1.2*(1-k),tg[1],z],tg,focus=z-.7,ap=1.6,bg=WARM,lab=[L('your hand',110,0,u,56,t1=c[2]-.6)])
    if u<c[3]:
        k=ease((u-c[2])/(c[3]-c[2]));z=lerp(22,11,k)
        return out(shapes.skin_patch(),[0,-z*.35,z],focus=np.hypot(z,z*.35),ap=2.2,bg=(*WARM,dict(exposure=.6)),fog=.01,lab=[L('skin, up close',110,c[2]+.1,u,56)])
    if u<c[7]:
        peel=ease((u-c[6]+.3)/2.2)
        v=(u-c[3])/(c[7]-c[3]);z=lerp(27,15,ease(v))
        parts=[shapes.dead_cells(peel)]
        if u>c[6]-.6:parts.append(CELLALL)
        parts.append(dust(t))
        return out(np.concatenate(parts),[1.2*np.sin(v*2),-z*.3,z],focus=z-2.6*(1-peel),ap=2.0,bg=(*WARM,dict(exposure=lerp(.6,1.,peel))),fog=.012,
                   lab=[L('cells',110,c[4],u,84,t1=c[5]),L('surface: flat dead cells, no nucleus',110,c[5],u,50,t1=c[6]),L('deeper: living cells',110,c[6]+.6,u,56)])
    if u<c[12]:
        v=(u-c[7])/(c[12]-c[7]);P,light=sets.cell_inside(u)
        z=lerp(19.4,17.8,ease(v));eye=[1.5*np.sin(v*1.5-.7),-4.6,z]
        return out(P,eye,[0,.05,0],fov=43,focus=np.linalg.norm(np.array(eye)-[0,0,-1.0]),ap=6.5,bg=(rgb('120a08'),rgb('2a1810'),light),bloom=.16,fog=0.,
                   lab=[L('one cell: a small, busy workshop',80,c[7],u,56),L('takes in supplies',300,c[8],u,40,x=270),L('makes things',540,c[9],u,40,x=1690),L('throws out rubbish',800,c[10],u,40,x=270),L('can often copy itself',800,c[11],u,40,x=1690)])
    z=np.exp(lerp(np.log(7),np.log(44),ease((u-c[12])/5)))
    return out(np.concatenate([CELLALL,dust(t)]),[0,-z*.16,z],focus=z,ap=2.2,bg=WARM,fog=.012,lab=[L('about 30,000,000,000,000 cells',110,c[13],u,70)])
@lru_cache(None)
def _hoop():
    """an embroidery hoop with pink felt: the cell as a stage for its proteins"""
    a=np.linspace(0,2*np.pi,200);wob=lambda q:1+.018*np.sin(q*5+1);o=[mat(lathe([(5.5,-1.),(.01,-1.05)],rgb('c98478')*.8,n=120,M=rot('x',np.pi/2)),'cloth')]
    for R_,r_,z,cc in ((5.55,.2,-.85,'c98f5a'),(5.95,.17,-.95,'a86c3c')):o.append(mat(torus((0,0,z),R_,r_,rgb(cc),n=180,k=14,gloss=.6),'wood'))
    o.append(stitches(np.stack([5.1*np.cos(a),5.1*np.sin(a),0*a-.98],1),rgb('ffe9cc')*.9,.18,.14,.028));o.append(mat(lathe([(1.35,-1.02),(1.3,-.93),(.01,-.9)],rgb('9a7cc8')*.8,(1.3,.1,0),60,rot('x',np.pi/2)),'cloth'))
    o.append(stitches(np.stack([1.3+1.2*np.cos(a),.1+1.2*np.sin(a),0*a-.88],1),rgb('ffe9cc'),.13,.1,.022));return np.concatenate(o)
def s_protein(u,d,t,c):
    cols=[rgb(x) for x in ('ff5fa8','3ea6ff','38e08a','ffb03d','9a6bff')]
    parts=[dust(t),_hoop()]
    hi=[c[6],c[7],c[8]]
    pos=[(-3.6,1.2,0),(3.4,1.4,0),(-1.6,-1.8,1),(2.6,-1.6,.5),(0,.9,-1)]
    focus_i=0 if c[6]<=u<c[7] else 1 if c[7]<=u<c[8] else 2 if c[8]<=u<c[9] else None
    for i,p in enumerate(pos):
        bob=np.array([np.sin(t*.7+i*2)*.35,np.cos(t*.9+i)*.3,0]);s=1.0
        if focus_i is not None:s=1.45 if focus_i==i else .7
        fk=ease((u-c[4])/(1.6)) if i==4 else 1
        if i==4 and c[4]<=u<c[6]:
            line=np.stack([(np.arange(46)-22.5)*.17,np.sin(np.arange(46)*.5)*.2,np.zeros(46)],1);P=lerp(line,FOLDS[4]*1.5,ease((u-c[4]-.8)/3))+[0,.6,2]
            parts+=[sph(P,.2,cols[4],.3),cap(P[:-1],P[1:],.1,cols[4]*.7,.2)];continue
        q=np.array(p)+bob;parts.append(protein(i,q,t*.5+i,cols[i],s*1.15))
        if i==0 and focus_i==0:parts+= [sph(q+[0,0,1.4],.45,rgb('ff3030'),.8),glow(q+[0,0,1.4],1.6,rgb('ff5050'),.5)]
        if i==1 and focus_i==1:
            g=ease((u-c[7]-1)/1.2);parts+=[sph(q+[-.3-g,1.4,1],.38,rgb('ffe08a'),.5),sph(q+[.3+g,1.4,1],.38,rgb('ffe08a'),.5)]
    if focus_i==2:
        a=np.linspace(0,20,120)
        for ph in (0,2.1,4.2):
            P=np.stack([(a/20-.5)*13,np.sin(a+ph+t*2)*.55-1.75,np.cos(a+ph+t*2)*.55+2],1);parts.append(sph(P,.24,rgb('38e08a'),.3))
    lab=[L('who does the work?',110,c[1],u,62,t1=c[3]),L('proteins',110,c[3],u,88,t1=c[6]),L('carries oxygen',110,c[6],u,58,t1=c[7]),L('helps digest food',110,c[7],u,58,t1=c[8]),
         L('builds hair, powers muscle',110,c[8],u,58,t1=c[9]),L('how does a cell know how to build them?',110,c[10],u,56,t1=c[11]),L('it needs instructions',110,c[11],u,72)]
    return out(np.concatenate(parts),[np.sin(u*.08-1)*3,.5,lerp(16,13,ease(u/d))],ap=2.2,bg=WARM,lab=lab)
RBC=None
def s_nucleus(u,d,t,c):
    global RBC
    if c[4]<=u<c[8]:
        if RBC is None:
            r=np.random.default_rng(3);RBC=np.concatenate([kit.rbc((r.random(3)-.5)*[24,14,11],0.,.92,rot('x',r.random()*3)@rot('z',r.random()*3)) for i in range(70)])
        v=u-c[4]
        return out(np.concatenate([xf(RBC,rot('y',v*.04),(v*.12,0,0)),dust(t)]),[0,0,lerp(17,14,v/(c[8]-c[4]))],ap=2.4,bg=(rgb('1c1822'),rgb('6a6478')),
                   lab=[L('red blood cells: no nucleus',110,c[5],u,62,t1=c[6]),L('counted one by one, most of your cells are these',110,c[6],u,50)])
    if c[1]-.3<=u<c[3]:
        v=ease((u-c[1]+.3)/(c[3]-c[1]+.3));P,light=sets.library(u);eye=[lerp(1.3,.5,v),lerp(.3,.7,v),lerp(19.2,17.4,v)];tg=[0,lerp(1.25,1.45,v),0]
        return out(P,eye,tg,fov=42,focus=eye[2]-1.3,ap=2.6,bg=(rgb('05040a'),rgb('140f1e'),light),bloom=.13,fog=.004,
                   lab=[L('the nucleus is the library',90,c[1],u,64,(255,240,214),t1=c[2]),L('the master books stay inside',90,c[2],u,58,(255,240,214),t1=c[3])])
    P,light=sets.cell_inside(u);N=np.array([-1.0,.45,-1.]);wide=(np.array([.6,-4.4,18.6]),np.array([0,.05,0]))
    if u>=c[8]:v=ease((u-c[8])/(d-c[8]));k=lerp(.45,1,v)          # closer and closer to the purple bowl
    elif u>=c[3]-.01:k=lerp(.12,0,ease((u-c[3])/(c[4]-c[3])))
    else:k=.72*ease((u-.4)/(c[1]-.6))
    eye=lerp(wide[0],N+[.25,-1.9,5.6],k);tg=lerp(wide[1],N+[0,-.1,0],k)
    return out(P,eye,tg,fov=43,focus=np.linalg.norm(eye-N)-.1,ap=lerp(6.,2.6,k),bg=(rgb('120a08'),rgb('2a1810'),light),bloom=.16,fog=0.,
               lab=[L('the nucleus',110,c[0]+1.5,u,76,(255,240,214),t1=c[1]-.3),L('building happens outside',80,c[3],u,54,t1=c[4]),L("let's go in",110,c[8]+.4,u,60)])
def s_dna(u,d,t,c):
    if u<c[4]:
        k=1-ease((u-.5)/4);P=thread(k*.8,rgb('49b4e8'),.17)
        return out(np.concatenate([xf(P,rot('y',u*.1)),dust(t)]),[0,0,18],ap=2.4,bg=DARK,bloom=.3,lab=[L('DNA',140,c[1],u,130),L('a molecule: atoms joined together',140+120,c[2],u,44,(190,210,255))])
    seq='ATGCAGTC';n=len(seq);xs=(np.arange(n)-(n-1)/2)*1.5;parts=[dust(t)];y=1.0
    rail=np.stack([np.linspace(-7,7,29),np.full(29,y),np.zeros(29)],1)
    hl_rail=A(u,c[5],.5,c[8]);hl_ink=A(u,c[8],.5,c[11])
    parts+=[cap(rail[:-1],rail[1:],.14,BACK,.15+.8*hl_rail),sph(rail[::2],.3,PHOS,.15+.8*hl_rail),sph(rail[1::2],.24,WHITE,.1+.6*hl_rail)]
    for i,l in enumerate(seq):
        ap=ease((u-c[4]-i*.12)/.8)
        g=xf(NT[l,1,0],np.eye(3)*1.35,(xs[i],y-(1-ap)*-4,0));g=g[g[:,0]!=4].copy();g[:,7]*=1.35
        g[:,11]+=.7*hl_ink
        if c[11]<=u:
            want='ATCG'.index(l);st=c[11]+1.0+want*.55
            if st<u<st+.9:g[:,11]+=.9
        parts+=[g,glyph([xs[i],y-1.15,.8],.42,l)]
    if c[11]<u<c[13]:
        for j,l in enumerate('ATCG'):
            a=A(u,c[11]+1+j*.55,.4)
            if a>0:parts.append(glyph([(j-1.5)*2.4,-3.0,1],1.0*a,l,BASE[l]*1.6))
    lab=[L('paper: the sugar–phosphate rail',150,c[6],u,52,(255,190,130),t1=c[8]),L('ink: the bases',150,c[8],u,60,(160,255,200),t1=c[10]),L('four letters',150,c[10],u,64,t1=c[13]),L('the letters of the book',150,c[13],u,58,t1=c[14]),
         L('computers manage with just two:  0 1 1 0 1 0 0 1',150,c[14],u,50,t1=c[15]),L('what matters is the ORDER',150,c[15],u,64)]
    if c[15]<=u:
        for j in range(40):
            xx=((j*.55-u*1.2)%22)-11;parts.append(glyph([xx,-3.0,0],.34,'ATCG'[(j*7+j//5)%4],BASE['ATCG'[(j*7+j//5)%4]]*1.3))
    return out(np.concatenate(parts),[np.sin(u*.12)*2,0,lerp(17,15,ease((u-c[4])/(d-c[4])))],ap=2.0,lab=lab)
def s_pair(u,d,t,c):
    parts=[dust(t)];lab=[]
    if u<c[8]:
        for i,(a,b,yy,nb) in enumerate((('A','T',1.75,2),('C','G',-1.75,3))):
            t0=c[2] if i==0 else c[3];k=ease((u-t0+.4)/1.4);gap=lerp(3.8,.55,k)
            parts+=[xf(PM[a],np.eye(3),(-gap,yy,0)),xf(PM[b],np.eye(3),(gap,yy,0))]
            if k>.75:
                for j in range(nb):parts.append(sph(np.stack([np.linspace(-.42,.42,5)*(k-.75)*4,np.full(5,yy+(j-(nb-1)/2)*.36),np.zeros(5)],1),.075,WHITE,1.2))
            lab.append(L(f'{a} + {b}',int(540-yy*172)-(95 if i==0 else -95),t0+1,u,40,(210,225,255)))
        if u>=c[7]-.2:
            v=u-c[7];push=ease(v/1.0)
            parts.append(xf(PM['G'],np.eye(3),(lerp(9,4.6,push)+np.sin(v*22)*.12*max(0,1.6-v),1.75,1.5)));lab.append(L('wrong partner: it does not sit properly',200,c[7],u,44,(255,140,150),t1=c[8]))
        lab.append(L('base pairing',80,c[1],u,64,t1=c[7]))
        eye=[np.sin(u*.2-1)*2,.6,16]
    elif u<c[12]:
        seq='ACGGTACA';n=len(seq);xs=(np.arange(n)-(n-1)/2)*1.45;y=1.55
        for i,l in enumerate(seq):
            parts.append(xf(NT[l,1,0],np.eye(3),(xs[i],y,0)))
            k=ease((u-c[11]-.8-i*.4)/.7) if u>=c[10] else 1.0
            if k>0:parts.append(xf(NT[PAIR[l],0,0],np.eye(3),(xs[i],-y-(1-k)*4,0)))
        for yy,kk in ((y,1),(-y,0 if c[10]<=u<c[11]+3.5 else 1)):
            if kk:
                P=np.stack([xs,np.full(n,yy),np.zeros(n)],1);parts.append(cap(P[:-1],P[1:],.14,BACK,.2))
        lab=[L('two strands, joined letter to letter',80,c[8],u,54,t1=c[9]),L('held gently, like the teeth of a zip',80,c[9],u,54,t1=c[10]),L('know one side, and you know the other',80,c[10],u,58)]
        eye=[np.sin(u*.15)*2.5,.6,15]
    else:
        v=u-c[12];cnt=min(12,int(v*1.6))
        for j,(l,xx) in enumerate(zip('ATCG',(-5,-2.2,2.2,5))):
            for i in range(cnt if j<2 else max(0,min(9,int(v*1.6)-2))):
                y=-3+i*.55;parts.append(sph([[xx-.28,y,0],[xx,y,0],[xx+.28,y,0]],.25,BASE[l],.25))
            parts.append(glyph([xx,-4,.5],.6,l,BASE[l]*1.6))
        lab=[L('Erwin Chargaff’s clue',90,c[12],u,60),L('amount of A = amount of T',190,c[13]+.5,u,44,(150,235,200),x=560),L('amount of C = amount of G',190,c[13]+2.5,u,44,(150,200,255),x=1360),L('but why?',300,c[14],u,56)]
        eye=[0,0,17]
    return out(np.concatenate(parts),eye,ap=1.8,lab=lab)
@lru_cache(None)
def _film():
    """flat sheet of film with an illustrated X-shaped diffraction pattern, radius 3.3"""
    r=np.linspace(0,3.3,150)[:,None];a=np.linspace(0,2*np.pi,420)[None];x=r*np.cos(a);y=r*np.sin(a);dark=.5*np.exp(-(r/.55)**2)+0*x
    for sx in (-1,1):
        for sy in (-1,1):
            for j in (1,2,3,5):
                px,py=sx*j*.40,sy*j*.47;dark=np.maximum(dark,(1.05-.09*j)*np.exp(-((x-px)/(.17+.03*j))**2-((y-py)/.105)**2))
    for sy in (-1,1):dark=np.maximum(dark,.95*np.exp(-((np.hypot(x,y)-2.86)/.16)**2-((np.arctan2(sy*y,x)-np.pi/2)/.3)**2))
    q=rgb('efe2c2')*.95;col=q*(1-dark.clip(0,1))[...,None]+rgb('1c1512')*dark.clip(0,1)[...,None]
    return kit.surf(np.stack([x,y,0*x],-1),col,.22,.03),dark
def film_plate(cx,cy,prog=1.,s=1.,z=-.4):
    """the pattern appears from the middle outwards"""
    P=_film()[0].copy();d=np.hypot(P[:,1],P[:,2]);k=np.clip((prog*4.6-d)/1.2,0,1)[:,None];P[:,8:11]=rgb('efe2c2')*.95*(1-k)+P[:,8:11]*k;P=kit.place(P,(cx,cy,z),s)
    a=np.arange(72)/72*6.283;rim=np.stack([np.cos(a)*3.38*s+cx,np.sin(a)*3.38*s+cy,a*0+z],1);return np.concatenate([P,cap(rim,np.roll(rim,-1,0),.11*s,rgb('b98a4e'),.12)])
WHO=dict(franklin=dict(skin='fair',hair='dark',style='bob'),gosling=dict(skin='light',hair='brown',style='side',fit='jumper'),watson=dict(skin='fair',hair='brown',style='curly',fit='shirt'),crick=dict(skin='light',hair='red',style='side',fit='jacket'),wilkins=dict(skin='fair',hair='black',style='short',fit='jacket'))
def who(name,x,tint,pose='rest',s=1.45,z=0.,**o):return people.person((x,-3.55*s/1.45,z),'woman' if name=='franklin' else 'man',tint,s,pose=pose,**{**WHO[name],**o})
def s_race(u,d,t,c):
    parts=[dust(t)];lab=[];FR='ff8fc0';GO='7fc4ff';bg=ROOM
    if c[2]<=u<c[16]:P_,light=sets.lab(u);parts=[P_];bg=(rgb('0c0806'),rgb('2a1d14'),light)      # everything about people happens in the laboratory
    if u<c[2]:
        parts.append(xf(HX,rot('z',.3)@rot('y',u*.3),(0,0,-3)));lab=[L('early 1950s: what shape is DNA?',110,.3,u,64)]
    elif u<c[5]:
        parts+=[who('franklin',-7,FR,'point',fit='coat',turn=.3),sph([-3.5,-.8,0],.55,rgb('cfd6e6'),.2),cap([-4.6,-.8,0],[-3.9,-.8,0],.3,rgb('8890a0')),cap([.2,-1.7,0],[.2,.9,0],.05,rgb('6fd8ff'),.8),cap([-.35,.95,0],[.75,.95,0],.06,rgb('d9a94e')*.8),cap([.75,.95,0],[.75,-1.9,0],.06,rgb('d9a94e')*.8)]
        for j in range(14):
            f=(u*.6+j/14)%1;parts.append(sph([-3+f*3.2,-.8,0],.09,rgb('fff2a0'),1.4))
            ph=j*.45;parts.append(sph([.2+f*5.2,-.8+np.sin(ph*2)*f*2.6,0],.08,rgb('fff2a0'),1.4))
        parts+=[film_plate(6.6,-.4,(u-c[3])/5,.66),sets.easel(6.6,-.4,2.25),sets.bench(-5.2,3.4,-1.95),cap([-3.9,-1.95,0],[-3.9,-1.2,0],.12,rgb('8890a0')),cap([.2,-1.95,0],[.2,-1.6,0],.16,rgb('d9a94e')*.8)]
        lab=[L('Rosalind Franklin',120,c[2],u,52,(255,170,200),x=420),L('X-rays',505,c[3],u,40,x=800),L('DNA fibre',820,c[3],u,40,x=960),L('scatter pattern',800,c[3]+2,u,40,x=1520)]
    elif u<c[10]:
        parts+=[film_plate(3.2,-.05,ease((u-c[5]-1)/6)),sets.easel(3.2,-.05,3.4),who('franklin',-8.0,FR,'rest',fit='coat',turn=.3),who('gosling',-4.4,'c8b4ff','talk',turn=.3)]
        lab=[L('1952',80,c[5],u,70),L('Franklin',250,c[5]+.5,u,40,(255,170,200),x=300),L('Raymond Gosling',250,c[5]+1.5,u,40,(210,190,255),x=600),L('“Photo 51”  (illustration)',150,c[6],u,46,x=1224),L('an X like this points to a helix',880,c[8],u,44,x=1224)]
    elif u<c[13]:
        col=u>=c[12];kf=ease((u-c[12])/1.5)
        for j in range(3):
            a=np.linspace(0,11,90)+j*2.094+u*.5;P=np.stack([np.cos(a)*1.7+1,(a-u*.5-j*2.094)/11*7.2-3.1,-np.sin(a)*1.7],1)
            if col:P=P+np.stack([np.sin(np.arange(90)*.7+j*3)*kf*2.5,a*0,a*0],1);P[:,1]=np.maximum(P[:,1]-kf**2*(7+np.sin(np.arange(90)*2.1)*3),np.minimum(P[:,1],-3.0))
            parts.append(sph(P,.24,rgb(['ff5a72','ffc23d','3ea6ff'][j]),.25))
        parts.append(mat(lathe([(2.3,-3.55),(2.3,-3.35),(2.1,-3.28),(0,-3.26)],rgb('b9793f'),(1,0,0),48,gloss=.6),'wood'))
        parts+=[who('watson',-7.4,GO,'talk',turn=.25),who('crick',-4.2,'8fe0c0','clasp',turn=.2)]
        lab=[L('James Watson',240,c[10],u,40,(160,210,255),x=350),L('Francis Crick',185,c[10]+1,u,40,(150,235,200),x=620),L('late 1951: a three-strand model',90,c[11],u,56),L('wrong',200,c[12],u,70,(255,120,130))]
    elif u<c[16]:
        parts+=[film_plate(5.6,-.05,1),sets.easel(5.6,-.05,3.4),who('franklin',-8.6,FR,'rest',fit='coat',turn=-.35)]
        g=ease((u-c[13]-1.5)/3);parts+=[who('wilkins',-3.4,'ffd38a','talk',turn=.3),who('watson',-.3,GO,'hip',turn=.35)]
        parts.append(glow([lerp(-2.2,2.8,g),.3,1],1.0,rgb('fff0c0'),.9 if g<1 else .2))
        lab=[L('early 1953',80,c[13],u,70),L('Franklin was not told',250,c[14]-2,u,40,(255,150,190),x=265),L('Wilkins',250,c[13]+1,u,40,(255,215,140),x=680),L('Watson',250,c[13]+2,u,40,(160,210,255),x=935),
             L('+ a report with some of her measurements',150,c[14],u,40,x=1400)]
    elif u<c[18]:
        for i,l in enumerate('ACTG'):
            flip=ease((u-c[18]+3.5)/1.2);parts.append(xf(PM[l],rot('y',(1-flip)*1.1)@rot('z',(1-flip)*.5),((-6.9,-2.1,2.1,6.9)[i],np.sin(t+i)*.2,0)))
        lab=[L('more clues',80,c[16],u,62),L('Chargaff’s matching amounts',300,c[16],u,48,x=520),L('corrected base shapes',300,c[18]-3.5,u,48,x=1400)]
    else:
        k=ease((u-c[18]-.4)/2.0)
        for i,(a,b,nb) in enumerate((('A','T',2),('C','G',3))):
            yy=1.6-3.2*i;gap=lerp(4,.55,k);parts+=[xf(PM[a],np.eye(3),(-gap,yy,0)),xf(PM[b],np.eye(3),(gap,yy,0))]
            if k>.8:
                for j in range(nb):parts.append(sph(np.stack([np.linspace(-.42,.42,5),np.full(5,yy+(j-(nb-1)/2)*.36),np.zeros(5)],1),.075,WHITE,1.2))
        parts.append(glow([0,0,0],7,rgb('fff0c0'),.35*A(u,c[19],.3)*(1-A(u,c[19]+1,.8))))
        lab=[L('A fits T,  C fits G',90,c[18],u,64),L('the ladder works',190,c[19],u,64)]
    return out(np.concatenate(parts),[np.sin(u*.07)*1.4,.3,19],ap=1.6,bg=bg,lab=lab,fog=.004)
def s_helix(u,d,t,c):
    parts=[dust(t)];lab=[]
    if u<c[2]:
        k=ease((u-c[1]+.2)/2.0);n=20
        for i in range(n):
            l=SEQ[i];y=(i-(n-1)/2)*.62;a=i*.57*k
            for s,let,ph in ((1,l,0),(-1,PAIR[l],2.65)):
                P=np.array([np.cos(a+ph*k+(0 if s==1 else np.pi*(1-k)))*2,y,-np.sin(a+ph*k+(0 if s==1 else np.pi*(1-k)))*2])
                parts+=[sph(P,.3,PHOS,.15),cap(P,P*[.05,1,.05],.17,BASE[let],.25)]
        eye=[0,0,19]
    elif u<c[6]:
        v=(u-c[2])/(c[6]-c[2]);y=lerp(-7,6,v);parts.append(xf(HX,rot('y',u*.3)));eye=[np.sin(u*.25)*7.5,y+1.5,np.cos(u*.25)*7.5]
        return out(np.concatenate(parts),eye,[0,y,0],focus=6.5,ap=3.4,lab=[L('the double helix',100,c[2],u,80,t1=c[3]),L('two strands, winding around each other',100,c[3],u,50,t1=c[4]),L('rails outside',100,c[4],u,60,t1=c[5]),L('letters inside, paired all the way',100,c[5],u,54)])
    else:
        parts.append(xf(HX,rot('y',u*.3),(-4.2,0,0)));eye=[0,0,22]
        cards=[('25 April 1953',200,c[6],c[8],78),('Watson and Crick publish the model',310,c[6]+.6,c[8],44),('papers from Wilkins’s group, and Franklin and Gosling',390,c[7],c[8],34),('in the same journal issue',440,c[7]+.6,c[8],36),
               ('1962 Nobel Prize',200,c[8],1e9,72),('Watson · Crick · Wilkins',310,c[8]+1,1e9,48),('Rosalind Franklin  1920–1958',520,c[9],1e9,52),('her work is now recognised as central',600,c[10],1e9,40),('the shape hints at how to copy itself',800,c[11]+1,1e9,44)]
        lab=[L(a,y,t0,u,s,x=1300,t1=t1) for a,y,t0,t1,s in cards]
    return out(np.concatenate(parts),eye,ap=2.0,lab=lab)
def s_copy(u,d,t,c):
    parts=[dust(t)];lab=[]
    if u<c[2]:
        parts.append(xf(HX,rot('z',1.5708)@rot('y',0) if False else rot('z',-1.3)@rot('y',u*.5)))
        return out(np.concatenate(parts),[0,0,20],ap=2.4,lab=[L('before dividing, a cell copies the book',110,.3,u,58)])
    seq='ATGCCGTAAGCT';n=len(seq);xs=(np.arange(n)-5.5)*1.02;tops=[];bots=[];nt_=[];nb_=[]
    bad=8;bad2=2
    for i,l in enumerate(seq):
        x=xs[i];o=ease((u-c[3]-i*.33)/1.0);g=lerp(1.45,3.55,o);k=ease((u-c[5]-1-i*.62)/.9)
        parts+=[xf(NT[l,1,0],np.eye(3),(x,g,0)),xf(NT[PAIR[l],0,0],np.eye(3),(x,-g,0))];tops.append([x,g,0]);bots.append([x,-g,0])
        if k>0:
            for nl,fl,y,dr,store in ((PAIR[l],0,g-2.9,-1,nt_),(l,1,-g+2.9,1,nb_)):
                shown=nl;red=0
                if dr==-1 and i==bad:
                    if u<c[12]+2.2:shown='G' if nl!='G' else 'A';red=A(u,c[12]+.3,.3)
                if dr==1 and i==bad2 and u>=c[5]:
                    shown='G' if nl!='G' else 'C';red=.55*A(u,c[13]+1,.5)
                off=np.array([(1-k)*4,(1-k)*dr*1.0,(1-k)*5]);p=np.array([x,y,0])+off
                parts.append(xf(NT[shown,fl,1],rot('z',(1-k)*3),p))
                if red>0:parts.append(glow(p+[0,.8*(1 if fl==0 else -1),1],1.0,rgb('ff2030'),min(1,red*1.3)))
                if k>.95:store.append([x,y,0])
    for s,col in ((tops,BACK),(bots,BACK),(nt_,WHITE),(nb_,WHITE)):
        if len(s)>1:s=np.array(s);parts.append(cap(s[:-1],s[1:],.13,col,.15))
    if c[3]<=u<c[5]+9:
        fx=lerp(-6.5,6.5,(u-c[3])/(c[5]+9-c[3]));parts+=[memb([fx,0,-.3],1.6,rgb('c58bff'),.45,[[3,3,3]]),glow([fx,0,0],2.6,rgb('a060ff'),.3)]
    lab=[L('unzip',80,c[3],u,64,t1=c[4]),L('each strand is a guide',80,c[4],u,56,t1=c[5]),L('A brings T,  C brings G',80,c[5],u,56,t1=c[7]),L('one old strand (orange) + one new (white)',80,c[8],u,48,t1=c[9]),L('replication',80,c[9],u,84,t1=c[11]),
         L('extraordinarily careful: errors are checked',80,c[11],u,52,t1=c[12]),L('a wrong letter is caught and fixed',80,c[12],u,54,t1=c[13]),L('once in a while, one slips through',80,c[13],u,54,(255,150,150))]
    return out(np.concatenate(parts),[np.sin(u*.12-1)*2.5,.6,19],ap=1.8,lab=lab)
MB=np.array([248,242,198,190,182,171,159,145,138,134,135,133,114,107,102,90,83,80,59,64,47,51,156]);MUM=('f06fb4','d9579c');DAD=('5cb8f5','3f97da')
def chrom(p,par,pos,s=1.,M=np.eye(3)):
    """chapter p (0 to 22) as a copied chromosome, drawn to relative length; the father's 23rd is a Y"""
    mb=57 if (p==22 and par) else MB[p];h=round(.2+.8*mb/248,2);n=max(3,int(9*h));return kit.xchrom(pos,tuple((DAD if par else MUM)[k%2] for k in range(n)),s,M,h)
def crowd(pars,r,s,u,n=23):
    """a loose handful of chromosomes inside a ball"""
    d=fib(n*len(pars))*r*np.array([1,1,.5]);d=d*(.45+.55*((np.arange(len(d))*7%5)/4))[:,None]
    return np.concatenate([chrom((i//len(pars))%23,pars[i%len(pars)],q,s,rot('z',i*2.4+.1*np.sin(u+i))) for i,q in enumerate(d)])
SPOOL=lathe([(.01,-.46),(.70,-.45),(.74,-.40),(.70,-.35),(.56,-.31),(.55,0),(.56,.31),(.70,.35),(.74,.40),(.70,.45),(.01,.46)],rgb('9a7cd0'),n=26,M=rot('z',np.pi/2),gloss=.5)
def s_chrom(u,d,t,c):
    parts=[dust(t)];lab=[]
    if u<c[7]:
        N=len(NS);k=ease((u-c[1])/5);straight=np.stack([(np.arange(N)-(N-1)/2)*1.25,np.sin(np.arange(N)*.45)*.8,np.zeros(N)],1)
        if u<c[2]+.5:
            P=thread(.0,rgb('49b4e8'),.14);parts.append(xf(P,rot('y',u*.1)))
        else:
            wrap=ease((u-c[2]-.5)/2.5);comp=ease((u-c[3])/2.6);cut=ease((u-c[4]-.3)/2.0);I=np.arange(N);g=I*3//N      # loops first, then three separate lengths
            loops=np.stack([(I-(N-1)/2)*.36+(g-1)*3.3*cut,2.0*np.sin(I*.93),1.5*np.cos(I*.93)],1);pos=lerp(straight,loops,comp)
            for i,cc in enumerate(pos):
                parts.append(xf(SPOOL,rot('z',.12*np.sin(i*2.)),cc))
                aa=np.linspace(0,1.7*2*np.pi*wrap+.01,50);xx=np.linspace(-.3,.3,50)
                for ph,colr in ((0,rgb('ff6fc0')),(1,rgb('5fd0ff'))):
                    Wp=np.stack([xx+ph*.13,np.cos(aa)*.66,np.sin(aa)*.66],1)+cc;parts.append(cap(Wp[:-1],Wp[1:],.06,colr,.35))
                if i<N-1 and (cut<.02 or g[i]==g[i+1]):parts.append(cap(cc+[.3,.66,0],pos[i+1]+[-.3,.66,0],.06,rgb('5fd0ff'),.35))
        lab=[L('2 metres of thread. No knots?',110,.3,u,58,t1=c[1]),L('wind it',110,c[1],u,72,t1=c[2]+.8),L('around protein spools',110,c[2]+.7,u,60,t1=c[3]),L('spools fold into loops',110,c[3],u,60,t1=c[4]),L('separate lengths, each packed: a chromosome',110,c[6],u,52)]
        eye=[0,1,lerp(20,16,ease(u/c[7]))]
    elif u<c[11]:
        for p in range(23):
            row=0 if p<8 else (1 if p<16 else 2);cnt=[8,8,7][row];i=p-[0,8,16][row]
            k=ease((u-c[7]-p*.06)/1.6);to=np.array([(i-(cnt-1)/2)*2.05,[2.5,-.05,-2.35][row],0])
            parts.append(chrom(p,0 if p==22 else p%2,lerp(np.array([0,12.,0]),to,k),.72,rot('y',np.sin(u*.8+p)*.4)))
        lab=[L('human chromosomes: 23 chapters',75,c[8],u,52),L('some long, some short',925,c[9],u,40,(180,200,240))]
        eye=[np.sin(u*.2)*2,0,19]
    else:
        k=ease((u-c[12])/1.5);fk=ease((u-c[13])/3)
        if fk<1:q=1.85*(1-fk)+.001;cl=tuple(DAD[i%2] for i in range(9));parts+=[kit.chromatid((0,-.05,0),cl,-1,q),kit.chromatid((lerp(2.6,0,k),-.05,0),cl,1,q)]
        if u>=c[13]:parts+=[memb([0,-.3,0],4.1*fk+.01,rgb('9a6bff'),.3,[[4,4,4]])]+[kit.tube(w*fk*.8+[0,-.3,0],.075,rgb(DAD[j%2] if j%3 else MUM[0]),.35) for j,w in enumerate(LOOSE)]
        lab=[L('the famous X shape',100,c[11],u,62,t1=c[12]),L('just copied, squeezed tight, still joined',100,c[12],u,52,t1=c[13]),L('most of the time: spread out loosely',100,c[13],u,56)]
        eye=[np.sin(u*.3)*2,0,17]
    return out(np.concatenate(parts),eye,ap=2.0,lab=lab)
def _loose():
    o=[]
    for w in walk(6,90,5.0,.35):
        g=np.hanning(13);g/=g.sum();q=np.stack([np.convolve(np.pad(w[:,k],6,'edge'),g,'valid') for k in range(3)],1);r=np.linalg.norm(q,axis=1,keepdims=True);o.append(q/np.maximum(1,r/4.6)**1.0)
    return o
LOOSE=_loose()
def shelf(u,par,y,k):
    return [chrom(p,par,((p-11)*1.14,y+(1-k)*(6 if y>0 else -6),0),.5,rot('y',.25*np.sin(u*.7+p))) for p in range(23)]
def s_genome(u,d,t,c):
    parts=[dust(t)];lab=[]
    if u<c[14]:
        k1=ease((u-c[4])/1.8);k2=ease((u-c[5])/1.8);merge=ease((u-c[11]+.0)/1.0)*0
        parts+=(shelf(u,0,2.1,k1) if u>=c[4] else [])+(shelf(u,1,-1.9,k2) if u>=c[5] else [])
        if u<c[3]:parts+=[memb([0,0,0],4.3,rgb('9a6bff'),.32,[[4,4,4]]),crowd((0,1),3.7,.42,u)]
        elif u<c[4]:
            q=1-ease((u-c[4]+.5)/.5);a=np.linspace(0,1,60);tl=np.stack([7.3+a*6,.35*np.sin(a*11-u*7)*a**.5,0*a],1)
            parts+=[memb([-4.6,0,0],3.7*q+.01,rgb('ffb0c8'),.34,[[2,3,1]]),crowd((0,),2.7*q+.01,.42*q+.01,u),memb([5.6,0,0],1.9*q+.01,rgb('7fc4ff'),.36,[[5,1,2]]),crowd((1,),1.3*q+.01,.2*q+.005,u),kit.tube(tl,.13*q+.005,rgb('7fc4ff'),.3)];parts[-4]=xf(parts[-4],np.eye(3),(-4.6,0,0));parts[-2]=xf(parts[-2],np.eye(3),(5.6,0,0))
        if c[9]<=u<c[11]:
            r=np.random.default_rng(2)
            for p in r.choice(22,8,False):
                for y in (2.1,-1.9):
                    if y<0:parts.append(glow([(p-11)*1.14,y+.3,1],.5,rgb('fff0a0'),.4+.3*np.sin(u*4+p)))
        if c[11]<=u<c[14]:
            for y in (2.1,-1.9):parts.append(glow([11*1.14,y,-1],1.6,rgb('fff0a0'),.35))
        lab=[L('two sets of chapters, not one',80,c[2],u,58,t1=c[4]),L('23 from your mother’s egg',80,c[4],u,48,(255,140,190)),L('23 from your father’s sperm',960-20,c[5],u,48,(120,190,255),t1=c[14]),
             L('46 chromosomes',540,c[6],u,64,t1=c[7]),L('two editions of the same book',540,c[7],u,56,t1=c[9]),L('here and there, a different spelling',540,c[9],u,52,t1=c[11]),L('the 23rd pair: sex chromosomes (XX or XY)',540,c[11],u,48,x=900),L('X',540-3.95*68,c[11]+.6,u,48,(255,214,110),x=960+12.54*68),L('Y',540+3.3*68,c[11]+1.2,u,48,(255,214,110),x=960+12.54*68)]
        eye=[np.sin(u*.1)*1.5,0,23]
    else:
        k=ease((u-c[14])/2)
        for p in range(23):
            row=0 if p<8 else (1 if p<16 else 2);cnt=[8,8,7][row];q=p-[0,8,16][row];X=(q-(cnt-1)/2)*2.35;Y=[2.3,-.35,-2.7][row]
            for par in (0,1):kk=ease((u-c[14]-p*.05)/1.4);parts.append(chrom(p,par,lerp(np.array([X*2.2,Y*2.6,-6]),np.array([X+(par-.5)*1.12,Y,0]),kk),.52,rot('y',.3*np.sin(u*.8+p+par))))
        lab=[L('your GENOME: the complete text',100,c[15],u,70,t1=c[16]+1.6),L('one edition ≈ 3,000,000,000 letters',100,c[16]+1.5,u,62,t1=c[17]),L('two editions ≈ 6,000,000,000 per cell',100,c[17],u,62,t1=c[18]),L('plus a small booklet outside the library (episode 4)',100,c[18],u,48)]
        eye=[0,0,17]
        if u>=c[18]:
            a=np.linspace(0,6.283,70);P=np.stack([np.cos(a)*.55+8.6,np.sin(a)*.55-2.9,a*0+1],1);parts.append(cap(P[:-1],P[1:],.1,rgb('ffb03d'),.7))
    return out(np.concatenate(parts),eye,ap=1.2,lab=lab)
CARDS=[('cell','a tiny living workshop'),('proteins','machines and materials'),('nucleus','the library'),('DNA','paper and ink, one long molecule'),('bases','letters: A T C G  (A–T, C–G)'),('double helix','the twisted ladder'),('replication','copying it'),('chromosome','one chapter'),('genome','the whole book')]
def s_recap(u,d,t,c):
    parts=[dust(t)];lab=[]
    if u<c[11]:
        times=[c[1],c[2],c[3],c[4],c[5],c[7],c[8],c[9],c[10]]
        for i,((a,b),t0) in enumerate(zip(CARDS,times)):
            y=130+i*92;lab+=[L(a,y,t0,u,46,(150,220,255),x=480),L(b,y,t0+.4,u,40,x=1180)]
        parts.append(xf(HX,rot('y',u*.35),(12.5,0,-7)))
        eye=[0,0,19]
    elif u<c[20]:
        parts.append(xf(HX,rot('z',-1.55)@rot('y',u*.3)*.26,(0,-4.05,-2)));parts[-1][:,7]*=.26
        lab=[L('headline decoder  (made-up example)',150,c[11],u,40,(255,210,120)),L('“Scientists read the genome of a rare frog”',300,c[13],u,62),
             L('genome = the whole book',480,c[15],u,50,(150,220,255),x=620),L('read = find the order of letters',480,c[16],u,50,(150,235,200),x=1360),L('reading is not the same as understanding',640,c[17],u,52),L('that gap is where AI comes in',740,c[19],u,52,(200,180,255))]
        eye=[0,0,19]
    else:
        for side,x,col in ((-1,-4.6,rgb('6fc8ff')),(1,4.6,rgb('ff9a70'))):
            parts+=[xf(memb([0,0,0],2.9,col,.4,[[side+3,2,1]]),np.eye(3),(x,.2,0)),xf(HX[:],rot('y',u*.4)*.22,(x,.2,0))]
            parts[-1][:,7]*=.22
        lab=[L('eye cell',900,c[21],u,48,(150,210,255),x=520),L('liver cell',900,c[21],u,48,(255,180,140),x=1400),L('the very same book',540,c[23],u,44,t1=c[24]),L('so why is your eye not a liver?',100,c[24],u,64,t1=c[25]),L('it depends which pages get read',100,c[25],u,58,t1=c[26]),L('NEXT: recipes and bookmarks',100,c[26],u,68,(200,180,255))]
        eye=[0,0,lerp(17,15,ease((u-c[20])/(d-c[20])))]
    return out(np.concatenate(parts),eye,ap=1.6,lab=lab)
S=dict(open=s_open,cell=s_cell,protein=s_protein,nucleus=s_nucleus,dna=s_dna,pair=s_pair,race=s_race,helix=s_helix,copy=s_copy,chrom=s_chrom,genome=s_genome,recap=s_recap)
def wraplines(s,n=78):
    w=s.split();o=['']
    for x in w:
        if len(o[-1])+len(x)+1>n and o[-1]:o.append(x)
        else:o[-1]=(o[-1]+' '+x).strip()
    return o
def frame(proc,t):
    i=next((j for j,s in enumerate(TL) if t<s['start']+s['dur']),len(TL)-1);sc=TL[i];u=t-sc['start'];d=sc['dur'];c=[q[0] for q in sc['cues']]
    P,eye,tg,fov,focus,ap,bg,bloom,fog,lab=S[sc['name']](u,d,t,c)
    hd=header(eye,tg,fov,focus,ap,bg,bloom,fog,len(P))
    proc.stdin.write(hd.tobytes()+np.ascontiguousarray(P,np.float32).tobytes());proc.stdin.flush()
    img=Image.frombuffer('RGB',(W,H),proc.stdout.read(W*H*3)).convert('RGBA')
    for text,(x,y),size,color,al in lab:
        if al>.01:paste(img,textimg(text,size,color),x,y,float(al))
    for t0,dur,s in sc['cues']:
        if t0<=u<t0+dur+.25:
            lines=wraplines(s)
            for j,l in enumerate(lines):paste(img,textimg(l,44,(255,255,255),True),W/2,1022-(len(lines)-1-j)*66,1)
    f=max(0,min(1,max(1-u/.4,1-(d-u)/.4)));img=img.convert('RGB')
    if f>0:img=Image.blend(img,Image.new('RGB',(W,H),(2,3,10)),float(f))
    return img
CHUNK=300
def chunks():
    o=[];only=os.environ.get('SCENES','').split()
    for s in TL:
        if only and s['name'] not in only:continue
        n=round(s['dur']*30)
        for j,a in enumerate(range(0,n,CHUNK)):o.append((f"seg_{s['name']}_{j:02d}.mp4",s['start'],a,min(n,a+CHUNK)))
    return o
if __name__=='__main__':
    mode=sys.argv[1];proc=start()
    if mode=='stills':
        os.makedirs('st',exist_ok=True)
        for s in TL:
            if len(sys.argv)>2 and s['name'] not in sys.argv[2:]:continue
            c=[q[0] for q in s['cues']];t0=time.time()
            for j,q in enumerate(c):
                frame(proc,s['start']+min(q+s['cues'][j][1]*.9,s['dur']-.5)).resize((384,216)).save(f"st/{s['name']}_{j:02d}.jpg")
            print(s['name'],round((time.time()-t0)/len(c),2),flush=True)
    else:
        wk,nw=int(sys.argv[2]),int(sys.argv[3])
        for idx,(f,st,a,b) in enumerate(chunks()):
            if idx%nw!=wk or os.path.exists(f):continue
            t1=time.time()
            ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-framerate','30','-i','-','-c:v','libx264','-crf','21','-preset','veryfast','-pix_fmt','yuv420p','-threads','1','tmp_'+f],stdin=subprocess.PIPE)
            for k in range(a,b):ff.stdin.write(frame(proc,st+k/30).tobytes())
            ff.stdin.close()
            if ff.wait()==0:os.rename('tmp_'+f,f);print('done',f,round(time.time()-t1),flush=True)
