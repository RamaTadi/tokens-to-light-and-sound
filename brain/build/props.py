"""The name-pictures, sculpted as signed-distance shapes (+y up, +z towards the viewer, roughly 2 units tall) -> work/props/*.npz"""
import numpy as np, sys, os, trimesh, time
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
OUT='../work/props/'; os.makedirs(OUT,exist_ok=True)
RED=(.80,.24,.14);BLU=(.20,.33,.72);GRN=(.28,.52,.34);GLD=(.84,.60,.18);OCH=(.80,.60,.32);BRN=(.52,.33,.18);SKY=(.42,.62,.74);PNK=(.88,.58,.48);GRY=(.55,.54,.52);INK=(.16,.14,.17);CRM=(.95,.88,.72);VIO=(.47,.33,.60);TEA=(.22,.52,.50)
A=np.array; L=lambda v:np.sqrt((v*v).sum(-1)); TAU=2*np.pi
def sph(p,c,r): return L(p-A(c))-r
def ell(p,c,r): q=(p-A(c)); r=A(r,float); k0=L(q/r); return k0*(k0-1)/(L(q/r/r)+1e-9)
def box(p,c,h,r=.03): q=np.abs(p-A(c))-A(h)+r; return L(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def cap(p,a,b,r,r2=None):
    a,b=A(a,float),A(b,float); t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); rr=r if r2 is None else r+(r2-r)*t; return L(p-a-t[...,None]*(b-a))-rr
def path(p,P,r,closed=False):
    P=A(P,float); n=len(P); r=np.broadcast_to(r,(n,)) ; d=np.full(p.shape[:-1],9.)
    for i in range(n if closed else n-1): d=np.minimum(d,cap(p,P[i],P[(i+1)%n],r[i],r[(i+1)%n]))
    return d
def cyl(p,c,r,h,ax=1,rd=.03): q=p-A(c); o=[i for i in range(3) if i!=ax]; a=np.stack([np.hypot(q[...,o[0]],q[...,o[1]])-r+rd,np.abs(q[...,ax])-h+rd],-1); return L(np.maximum(a,0))+np.minimum(a.max(-1),0)-rd
def torus(p,c,R,r,ax=2,sq=1.): q=p-A(c); o=[i for i in range(3) if i!=ax]; return np.hypot(np.hypot(q[...,o[0]],q[...,o[1]])-R,q[...,ax]/sq)-r
def lathe(p,prof,c=(0,0,0)):
    q=p-A(c); Y=A([a for a,_ in prof]);R=A([b for _,b in prof]); r=np.hypot(q[...,0],q[...,2]); y=q[...,1]; d=(r-np.interp(y,Y,R)); return np.maximum(d*.75,np.maximum(Y[0]-y,y-Y[-1]))
def su(a,b,k=.1): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def rot(p,ang,ax=2):
    c,s=np.cos(ang),np.sin(ang); q=p.copy(); i,j=[(1,2),(2,0),(0,1)][ax]; q[...,i]=c*p[...,i]+s*p[...,j]; q[...,j]=-s*p[...,i]+c*p[...,j]; return q
def nz(p,f,s=0): x,y,z=[p[...,i]*f for i in range(3)]; return (np.sin(x*1.7+s+1.3*np.sin(y*1.1+s))+np.sin(y*1.9+s*2+1.2*np.sin(z*1.3))+np.sin(z*1.6+1.4*np.sin(x*1.2+s*3)))/3
mn=np.minimum; mx=np.maximum
def book(p):
    o=[]
    for s in(-1,1):
        q=p*A([s,1,1]); w=q[...,0]; top=.22*np.sin(np.clip(w/1.15,0,1)*np.pi)**.8-.1*w; q2=q.copy(); q2[...,1]-=top; pg=box(q2,(.6,-.02,0),(.58,.11,.78),.02)+.006*np.sin(q2[...,1]*90); cv=box(q2,(.62,-.16,0),(.64,.035,.86),.02); o+=[(pg,CRM),(cv,RED)]
    o.append((cap(p,(0,-.2,-.86),(0,-.2,.86),.09),RED)); o.append((box(rot(p,0),(.35,.13,.95),(.05,.01,.25),.01),GLD)); return o
def bridge(p):
    x,y=p[...,0],p[...,1]; hump=.25*(1-(x/1.5)**2); d=box(np.stack([x,y-hump*.9,p[...,2]],-1),(0,0,0),(1.45,.42,.36),.03); pil=box(p,(0,-.35,0),(1.45,.55,.33),.03); b=mn(d,pil)
    for cx,r in((-.92,.33),(0,.46),(.92,.33)): b=mx(b,-mn(np.hypot(x-cx,y+.3)-r,box(p,(cx,-.75,0),(r,.45,2),.0)))
    for s in(-1,1): b=mn(b,box(np.stack([x,y-hump*.9,p[...,2]],-1),(0,.5,s*.31),(1.47,.1,.06),.02))
    return [(b,OCH),(box(p,(0,-.93,.0),(1.6,.06,.75),.04)+.02*np.sin(x*12+2*np.sin(p[...,2]*6)),SKY)]
def letter(p): 
    e=box(p,(0,0,0),(1.15,.78,.09),.04); x,y=np.abs(p[...,0]),p[...,1]; fl=mx(np.abs(y-(-.12+.78*x))-.03,np.abs(p[...,2]-.1)-.045); fl=mx(fl,np.maximum(x-1.12,y-.76)); return [(e,CRM),(fl,BRN),(cyl(p,(0,-.1,.12),.2,.07,2)+.02*np.cos(7*np.arctan2(p[...,1]+.1,p[...,0])),RED)]
def rope(p):
    d=np.full(p.shape[:-1],9.); x=p[...,0]
    for k in range(3): a=x*3.2+k*TAU/3; d=mn(d,(np.hypot(p[...,1]-.2*np.cos(a)-.1*np.cos(x*1.4),p[...,2]-.2*np.sin(a))-.2)*.8)
    d=mx(d,np.abs(x)-1.4); return [(d,GLD),(torus(p,(-1.2,.0,0),.37,.07,0),RED),(torus(p,(1.2,.0,0),.37,.07,0),RED)]
def bark(p):
    a=np.arctan2(p[...,2],p[...,0]); y=p[...,1]; r=np.hypot(p[...,0],p[...,2]); g=np.abs(np.sin(a*9+1.2*np.sin(y*3)+.7*np.sin(y*7+a*3)))**.6; t=mx(r-.62-.10*g-.05*np.sin(a*3),np.abs(y)-.95); w=mx(r-.6,np.abs(y)-1.02)+.012*np.sin(r*55)*(y>.9); return [(t,BRN),(w,OCH),(su(cap(p,(.5,.2,.1),(1.15,.7,.25),.16,.1),cap(p,(1.1,.66,.2),(1.3,1.0,.1),.08,.05),.1),BRN)]
def neuron(p):
    b=ell(p,(-.75,.3,0),(.33,.3,.28)); rs=np.random.default_rng(4)
    for k in range(7):
        a=.75+k*.72; d=A([np.cos(a),np.sin(a),.4*np.sin(k*2.1)]); s=A([-.75,.3,0]); m=s+d*.55; b=su(b,cap(p,s,m,.1,.05),.12)
        for j in(-1,1): e=m+A([np.cos(a+j*.5),np.sin(a+j*.5),.3*j])*.36; b=su(b,cap(p,m,e,.05,.022),.03); b=mn(b,cap(p,e,e+A([np.cos(a+j*1.1),np.sin(a+j*1.1),.2])*.18,.024,.016))
    P=[(-.55,.15,0),(-.1,-.12,.05),(.5,-.1,0),(1.05,-.35,0)]; ax=path(p,P,.045); b=su(b,ax,.06); o=[]; 
    for (u,v) in((0,.42),(.52,.98)):
        for i in range(1,3): a_,b_=A(P[i]),A(P[i+1]); o.append((cap(p,a_+(b_-a_)*(u+.06),a_+(b_-a_)*(v-.06),.1),CRM))
    for k in range(4): a=-1.5+k*.6; e=A(P[3])+A([np.cos(a),np.sin(a),0])*.36; b=mn(b,cap(p,P[3],e,.035,.025)); o.append((sph(p,e,.075),RED))
    return [(b,VIO),(sph(p,(-.75,.3,.22),.13),GLD)]+o
def wall(p):
    o=box(p,(0,0,0),(1.15,.86,.18),.02)+.02; B=np.full(p.shape[:-1],9.)
    for r in range(6):
        y=-.72+r*.285
        for c in range(-3,4): x=c*.52+(.26 if r%2 else 0); B=mn(B,mx(box(p,(x,y,.02),(.235,.118,.21),.035),np.abs(p[...,0])-1.17))
    return [(o,CRM),(B+.006*nz(p,14),RED)]
def hourglass(p):
    g=lathe(p,[(-.8,.5),(-.5,.5),(-.2,.27),(0,.07),(.2,.27),(.5,.5),(.8,.5)]); s=lathe(p,[(-.78,.52),(-.55,.4),(-.3,.03)]); o=[(g,SKY),(cyl(p,(0,.9,0),.66,.09),BRN),(cyl(p,(0,-.9,0),.66,.09),BRN)]
    for k in range(3): a=k*TAU/3+.5; o.append((cap(p,(.56*np.cos(a),-.9,.56*np.sin(a)),(.56*np.cos(a),.9,.56*np.sin(a)),.055),BRN))
    return o+[(mx(g-.012,p[...,1]+.38),GLD),(mx(g-.012,np.abs(p[...,1]-.3)-.14),GLD)]
def eye(p):
    b=sph(p,(0,0,-.1),.82); i=mx(sph(p,(0,0,-.1),.85),np.hypot(p[...,0],p[...,1])-.42); pu=mx(sph(p,(0,0,-.1),.88),np.hypot(p[...,0],p[...,1])-.19); x=p[...,0]/1.15
    u=np.abs(p[...,1]-.62*np.cos(np.clip(x,-1,1)*1.45)+.02); up=L(np.stack([u,np.hypot(0,p[...,2]-.45+.55*x*x)],-1))-.1; dn=L(np.stack([p[...,1]+.56*np.cos(np.clip(x,-1,1)*1.45),p[...,2]-.45+.55*x*x],-1))-.085; m=np.abs(p[...,0])-1.1
    o=[(b,CRM),(i,BLU),(pu,INK),(mx(up,m),PNK),(mx(dn,m),PNK)]
    for k in range(7): a=-.75+k*.25; c=A([a*1.1,.62*np.cos(a*1.38)+.06,.5-.4*a*a]); o.append((cap(p,c,c+A([a*.35,.26,.14]),.035,.015),INK))
    return o
def island(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; r=np.hypot(x,z); sea=mx(np.abs(y+.72+.02*np.sin(r*16))-.07,r-1.25); land=ell(p,(0,-.7,0),(.85,.36,.7))+.02*nz(p,6); gr=mx(ell(p,(-.15,-.62,-.05),(.6,.44,.5))+.03*nz(p,8),-(y+.52)); tr=path(p,[(.1,-.4,0),(.16,0,0),(.3,.35,0),(.5,.62,0)],A([.085,.07,.06,.05])); o=[(sea,SKY),(land,OCH),(gr,GRN),(tr,BRN)]
    for k in range(7):
        a=k*TAU/7+.3; P=[A([.5,.64,0])+A([np.cos(a)*t*.62,.28*np.sin(t*2.6)-.22*t*t,np.sin(a)*t*.62]) for t in np.linspace(0,1,6)]; o.append((path(p,P,A([.03,.07,.085,.075,.05,.015])),GRN))
    return o
def hand(p):
    q=p; d=box(q,(0,-.35,0),(.38,.42,.13),.12)
    for x,y,l,a in((-.3,.05,.55,-.14),(-.1,.1,.72,-.04),(.1,.1,.68,.05),(.3,.02,.5,.17)): d=su(d,cap(q,(x,y-.1,0),(x+np.sin(a)*l,y+np.cos(a)*l,.03),.108,.085),.05)
    d=su(d,cap(q,(-.3,-.5,.05),(-.68,-.12,.12),.14,.1),.09); d=su(d,cap(q,(0,-.7,0),(0,-1.0,0),.24,.24),.12); return [(d,PNK),(box(q,(0,-1.0,0),(.33,.16,.22),.06),BLU)]
def horn(p):
    Y=A([(-1.1,.07),(-.6,.09),(-.1,.13),(.35,.22),(.7,.38),(.95,.62)]); x=p[...,0]; r=np.hypot(p[...,1],p[...,2]); R=np.interp(x,Y[:,0],Y[:,1]); d=mx(np.abs(r-R)*.8-.035,np.abs(x+.08)-1.05); o=[(d,GLD),(torus(p,(.97,0,0),.62,.05,0),GLD),(torus(p,(-1.12,0,0),.09,.05,0),BRN),(path(p,[(-.5,-.08,0),(-.45,-.38,0),(0,-.42,0),(.05,-.14,0)],.04),BRN)]
    for k in(-1,0,1): o.append((cap(p,(1.15,.36*k,0),(1.42,.52*k,0),.03),RED))
    return o
def mask(p):
    f=ell(p,(0,0,-.15),(.68,.92,.5)); f=mx(f,-ell(p,(0,0,-.35),(.62,.86,.5)))
    for s in(-1,1): f=mx(f,-ell(p,(s*.27,.2,.3),(.15,.085,.4)))
    f=mx(f,-mx(np.abs(p[...,1]+.5-1.5*p[...,0]**2)-.05,np.abs(p[...,0])-.3)); n=su(ell(p,(0,-.06,.36),(.09,.24,.13)),sph(p,(0,-.19,.42),.1),.06); f=su(f,n,.06); o=[(f,CRM)]
    for s in(-1,1): o+=[(path(p,[(s*.12,.38,.34),(s*.27,.46,.31),(s*.42,.4,.22)],.035),BRN),(cap(p,(s*.66,.1,-.1),(s*.95,.35,-.3),.03),RED),(ell(p,(s*.34,-.12,.26),(.11,.09,.06)),PNK)]
    return o
def pawn(p): return [(lathe(p,[(-.95,.52),(-.8,.54),(-.72,.44),(-.64,.46),(-.55,.34),(-.2,.2),(.15,.15),(.2,.32),(.26,.33),(.3,.14),(.34,.14)]),OCH),(sph(p,(0,.58,0),.3),OCH)]
def scales(p):
    o=[(lathe(p,[(-.95,.45),(-.88,.46),(-.8,.2),(-.74,.07),(.75,.05),(.8,.05)]),GLD),(sph(p,(0,.84,0),.1),GLD)]; q=rot(p-A([0,.68,0]),-.16); o.append((cap(q,(-.92,0,0),(.92,0,0),.045),GLD))
    for s in(-1,1):
        e=A([s*.92*np.cos(.16),.68-s*.92*np.sin(.16)*-1*-1,0]); pl=e-A([0,.75,0]); 
        for k in range(3): a=k*TAU/3+.4; o.append((cap(p,e,pl+A([.34*np.cos(a),0,.34*np.sin(a)]),.032),BRN))
        o.append((mx(np.abs(sph(p,pl+A([0,.22,0]),.42))-.03,p[...,1]-pl[1]-.02),GLD)); o.append((sph(p,pl+A([0,.02,0]),.19),RED) if s>0 else (box(p,pl+A([0,.02,0]),(.17,.14,.14),.04),CRM))
    return o
def iron(p): q=rot(p,-.5); return [(lathe(q,[(-1.25,.12),(-.3,.12),(.9,.07),(1.3,.015)]),GRY)]
def belt(p):
    t=np.arctan2(p[...,2]*1.5,p[...,0]); r=np.hypot(p[...,0],p[...,2]*1.5); d=L(np.stack([mx(np.abs(r-.95)-.05,0),mx(np.abs(p[...,1])-.17,0)],-1))*.75-.025; o=[(d,BRN)]; f=mx(box(p,(0,0,.66),(.25,.27,.06),.05),-box(p,(0,0,.66),(.15,.17,.3),.02)); o+=[(f,GLD),(cap(p,(-.03,0,.72),(.22,0,.73),.03),GLD)]
    for k in range(5): a=.6+k*.17; o.append((sph(p,(1.0*np.cos(a),0,.68*np.sin(a)),.04),GLD))
    return o
def bell(p): return [(mx(np.abs(lathe(p,[(-.75,.78),(-.66,.74),(-.5,.58),(-.1,.45),(.3,.38),(.5,.26),(.6,.1),(.62,.02)]))-.03,-p[...,1]-.78),GLD),(torus(p,(0,.74,0),.13,.045,2),BRN),(sph(p,(.05,-.78,0),.16),BRN),(torus(p,(0,-.5,0),.6,.025,1),RED)]
def moon(p): r=np.hypot(p[...,0],p[...,1]); c=mx(r-.9,.80-np.hypot(p[...,0]-.42,p[...,1]-.22)); return [(np.sqrt(mx(c+.1,0)**2+mx(np.abs(p[...,2])-.06,0)**2)+mn(mx(c+.1,np.abs(p[...,2])-.06),0)-.1,GLD)]+[(mn(mn(cap(p,A(c)-A([r,0,0]),A(c)+A([r,0,0]),.035),cap(p,A(c)-A([0,r,0]),A(c)+A([0,r,0]),.035)),sph(p,c,.07)),GLD) for c,r in(((.55,.42,0),.18),((.95,-.1,0),.13),((.4,-.25,0),.11))]
def thermometer(p): q=rot(p,-.25); g=mn(cap(q,(0,-.6,0),(0,.9,0),.15),sph(q,(0,-.75,0),.28)); o=[(g,CRM),(mn(cap(q,(0,-.7,.1),(0,.25,.1),.075),sph(q,(0,-.75,.06),.25)),RED)]; return o+[(cap(q,(.14,y,.06),(.26 if k%2 else .32,y,.06),.018),BRN) for k,y in enumerate(np.linspace(-.3,.8,9))]
def crown(p):
    a=np.arctan2(p[...,2],p[...,0]); r=np.hypot(p[...,0],p[...,2]); h=.05+.55*np.abs(((a/TAU*6)%1)-.5)*2; d=mx(np.abs(r-.72-.12*p[...,1])-.045,mx(p[...,1]-h,-p[...,1]-.5))*.7; o=[(d,GLD),(torus(p,(0,-.45,0),.69,.07,1),GLD)]
    for k in range(6): t=(k+0)*TAU/6; o.append((sph(p,(.8*np.cos(t),.66,.8*np.sin(t)),.085),RED)); t+=TAU/12; o.append((sph(p,(.74*np.cos(t),-.2,.74*np.sin(t)),.08),BLU))
    return o
def pinecone(p):
    d=ell(p,(0,0,0),(.5,.8,.5)); o=[]; n=90
    for i in range(n): y=1-2*(i+.5)/n; r=np.sqrt(1-y*y); a=i*2.39996; c=A([.5*r*np.cos(a),.8*y,.5*r*np.sin(a)]); nn=A([np.cos(a)*r,-.55,np.sin(a)*r]); d=mn(d,cap(p,c*.9,c+nn*.13,.11,.06))
    return [(d,BRN),(cap(p,(0,.75,0),(.05,1.05,0),.07),GRN)]
def compass(p):
    o=[(cyl(p,(0,-.08,0),.9,.13,2,.05),GLD),(cyl(p,(0,-.08,.1),.78,.05,2,.01),CRM),(torus(p,(0,1.0,-.05),.14,.045,2),GLD),(sph(p,(0,-.08,.22),.07),GLD)]; q=rot(p-A([0,-.08,0]),-.5)
    for s,c in((1,RED),(-1,INK)): y=q[...,1]*s; o.append((mx(np.abs(q[...,0])-.13*(1-y/.62),mx(-y,np.abs(q[...,2]-.2)-.03))*.8,c))
    return o+[(box(rot(p-A([0,-.08,0]),k*TAU/8),(0,.7,.16),(.018,.05 if k%2 else .08,.02),.005),BRN) for k in range(8)]
def coil(n=90): t=np.linspace(0,1,n); a=t*TAU*1.9+2.2; r=.35+.6*t; return a,r,t
def snake(p):
    t=np.linspace(0,1,70); x=-1.35+2.5*t; y=-.5+.42*np.sin(t*TAU*1.45+.6)*(1-.15*t); z=.1*np.cos(t*9); P=np.stack([x,y,z],-1).tolist(); r=np.interp(t,[0,.25,.7,1],[.02,.1,.14,.11]); P+= [(1.28,-.1,.12),(1.3,.18,.22)]; r=np.r_[r,.1,.1]; b=path(p,P,r); h=ell(p,(1.18,.32,.3),(.24,.14,.19)); o=[(su(b,h,.08),GRN)]
    for i in range(6,68,7): o.append((ell(p,A(P[i])+A([0,r[i]*.75,.05]),(.1,.05,.08)),OCH))
    return o+[(sph(p,(1.06,.38,.45),.045),INK),(path(p,[(.97,.3,.4),(.78,.27,.48),(.66,.34,.52)],.016),RED),(path(p,[(.78,.27,.48),(.66,.2,.52)],.016),RED)]
def stick(p): return [(path(p,[(-1.3,-.35,0),(-.7,-.1,.05),(-.1,-.22,0),(.55,.08,0),(1.25,.12,0)],A([.1,.13,.12,.1,.07]))+.02*nz(p,11),BRN),(cap(p,(-.1,-.2,0),(.2,.4,.1),.07,.03),BRN),(cap(p,(.6,.08,0),(.85,-.3,.1),.05,.025),BRN),(ell(p,(.32,.5,.1),(.17,.08,.03)),GRN),(ell(p,(.1,.55,.1),(.07,.16,.03)),GRN)]
def tadpole(p):
    x=p[...,0]; t=np.linspace(0,1,14); P=[(-.35+1.75*a,.16*np.sin(a*5.4),.0) for a in t]; tl=path(p,P,np.interp(t,[0,.3,1],[.26,.13,.02])); y0=.16*np.sin(np.clip((x+.35)/1.75,0,1)*5.4); fin=mx(np.abs(p[...,2])-.03,np.abs(p[...,1]-y0)-.27*np.sin(np.pi*np.clip((x+.1)/1.45,0,1))**.7)*.8; fin=mx(fin,-(x+.1)); b=ell(p,(-.75,0,0),(.55,.43,.4)); o=[(su(b,tl,.15),TEA),(fin,SKY)]
    for s in(-1,1): o+=[(sph(p,(-1.05,.16,s*.27),.1),CRM),(sph(p,(-1.12,.18,s*.33),.055),INK)]
    return o+[(path(p,[(-1.26,-.1,.1),(-1.2,-.16,.2),(-1.05,-.17,.3)],.02),INK)]
def walnut(p): x,y,z=p[...,0],p[...,1],p[...,2]; w=np.abs(np.sin(6*x+2.2*np.sin(5*y+2*z)))*.5+np.abs(np.sin(7*y+2.5*np.sin(6*z+3*x)))*.5; d=ell(p,(0,0,0),(.68,.85,.68))-.065*w+.03; return [(d,OCH),(mx(ell(p,(0,0,0),(.76,.95,.76)),np.abs(x-.02*np.sin(y*9))-.05),BRN)]
def column(p):
    a=np.arctan2(p[...,2],p[...,0]); r=np.hypot(p[...,0],p[...,2]); s=mx(r-.42+.055*np.abs(np.sin(a*9)),np.abs(p[...,1])-.78); return [(s,CRM),(box(p,(0,-.9,0),(.62,.1,.62),.03),OCH),(box(p,(0,.92,0),(.62,.09,.62),.03),OCH),(torus(p,(0,-.76,0),.43,.07,1),OCH),(torus(p,(0,.78,0),.43,.07,1),OCH)]
def globe(p):
    q=rot(p-A([0,.2,0]),.4); g=sph(q,(0,0,0),.68); n=nz(q,3.3,1.)-.18; lnd=mx(sph(q,(0,0,0),.705),-n*.3); ring=mx(torus(q,(0,0,0),.82,.045,2),-q[...,0]-.25); return [(g,CRM),(lnd,(.86,.78,.62)),(ring,GLD),(cap(q,(0,.66,0),(0,.86,0),.045),GLD),(cap(q,(0,-.66,0),(0,-.86,0),.045),GLD),(lathe(p,[(-1.0,.48),(-.93,.48),(-.86,.2),(-.78,.07),(-.6,.06)]),BRN)]
def inkwell(p): return [(mx(lathe(p,[(-.8,.66),(-.7,.7),(-.1,.62),(.1,.3),(.34,.27),(.36,.38),(.46,.38),(.48,.3)]),-cyl(p,(0,.4,0),.2,.2)),INK),(path(p,[(.02,.1,0),(.25,.7,0),(.55,1.25,-.1)],A([.02,.035,.03])),CRM),(mx(ell(rot(p-A([.48,1.0,-.05]),-.42),(0,0,0),(.19,.55,.03)),-box(rot(p-A([.48,1.0,-.05]),-.42),(0.2,-.2,0),(.12,.02,.1),0)),CRM),(ell(p,(-.75,-.78,.25),(.28,.03,.2)),INK)]
def tower(p):
    q=rot(p+A([.12,.0,0]),-.17); o=[(cyl(q,(0,-.05,0),.36,.85),CRM),(cyl(q,(0,.93,0),.27,.14),CRM),(box(p,(0,-.98,0),(1.0,.07,.7),.04),GRN)]
    for k in range(6): y=-.72+k*.29; o.append((cyl(q,(0,y,0),.44,.035),OCH)); o+=[(cap(q,(.42*np.cos(a),y,.42*np.sin(a)),(.42*np.cos(a),y+.27,.42*np.sin(a)),.03),OCH) for a in np.arange(12)*TAU/12]
    return o
def rein(p):
    t=np.linspace(0,1,40); P=A([(np.sin(a*TAU)*.62*(1-.25*np.cos(a*TAU)),.1+.75*np.cos(a*TAU),.25*np.sin(a*TAU*2)) for a in t]); d=np.full(p.shape[:-1],9.)
    for i in range(39): a_,b_=P[i],P[i+1]; k=np.clip(((p-a_)@(b_-a_))/((b_-a_)@(b_-a_)),0,1); q=p-a_-k[...,None]*(b_-a_); n=A([*(b_-a_)[:2][::-1]*A([1,-1]),0]); n/=L(n); u=q@n; w=q-u[...,None]*n; tg=(b_-a_)/L(b_-a_); d=mn(d,L(np.stack([mx(np.abs(u)-.015,0),mx(np.abs(q[...,2])-.11,0),q@tg],-1))-.03)
    return [(d,BRN),(torus(p,(-.62,.05,0),.2,.05,0),GLD),(torus(p,(.62,.05,0),.2,.05,0),GLD),(cap(p,(-.62,-.72,0),(.62,-.72,0),.055),GRY),(torus(p,(-.72,-.72,0),.15,.045,2),GRY),(torus(p,(.72,-.72,0),.15,.045,2),GRY)]
def phone(p): q=rot(p,-.12); o=[(box(q,(0,0,0),(.48,.92,.07),.07),INK),(box(q,(0,.02,.05),(.42,.82,.035),.03),SKY),(box(q,(0,.35,.09),(.34,.14,.02),.02),CRM),(sph(q,(.45,.9,.05),.15),RED)]; return o+[(path(p,[(s*(.75+k*.2),-.3-k*.1,0),(s*(.85+k*.2),0,0),(s*(.75+k*.2),.3+k*.1,0)],.03),BRN) for s in(-1,1) for k in(0,1)]
def hills(p):
    o=[]; g=np.full(p.shape[:-1],9.)
    for x,z,h in((-.5,-.35,.72),(.5,-.35,.72),(-.48,.42,.52),(.48,.42,.52)): g=su(g,ell(p,(x,-.5,z),(.46,h,.4)),.08)
    g=mx(g,-p[...,1]-.55); o.append((g+.012*nz(p,9),GRN)); o.append((box(p,(0,-.58,0),(1.15,.08,.95),.05),OCH)); return o+[(cap(p,(-.5,.15,-.3),(-.5,.55,-.3),.025),BRN),(box(p,(-.36,.47,-.3),(.13,.08,.015),.01),RED)]
def pipe(p): d=mx(np.abs(np.hypot(p[...,0],p[...,2])-.3)-.07,np.abs(p[...,1])-.9); return [(mx(d,-mx(-p[...,2]+.0,np.abs(p[...,1])-.45)),BRN),(torus(p,(0,.6,0),.36,.07,1),BRN),(torus(p,(0,-.6,0),.36,.07,1),BRN),(mx(np.hypot(p[...,0]+.03*np.sin(p[...,1]*9),p[...,2])-.2,np.abs(p[...,1])-.88),SKY),(mx(mx(np.abs(np.hypot(p[...,0],p[...,2])-.62)-.16,np.abs(p[...,1])-.42)+.02*nz(p,10),-p[...,2]*1+.12*0) if 0 else mx(mx(np.abs(np.hypot(p[...,0],p[...,2])-.6)-.17,np.abs(p[...,1])-.42),p[...,2]-.15)+.02*nz(p,10),GRY)]
def bone(p): q=rot(p,-.6); d=cap(q,(0,-.7,0),(0,.7,0),.17); 
def bone(p):
    q=rot(p,-.7); d=cap(q,(0,-.65,0),(0,.65,0),.17)
    for y in(-.78,.78):
        for s in(-1,1): d=su(d,sph(q,(s*.19,y,0),.23),.1)
    cut=mx(-q[...,2]+.02,np.abs(q[...,1])-.42); return [(mx(d,-mx(cut,np.abs(q[...,0])-.13)),CRM),(mx(np.hypot(q[...,0],q[...,2])-.115,np.abs(q[...,1])-.45)+.015*nz(p,16),RED)]
def net(p):
    d=np.full(p.shape[:-1],9.); f=lambda u,v:A([-1+2*u,.75-1.5*v-.18*np.sin(np.pi*u)*(.4+v),.25*np.sin(np.pi*u)*np.sin(np.pi*v)])
    N=7
    for i in range(N+1):
        for j in range(N):
            a=i/N; d=mn(d,cap(p,f(a,j/N),f(a,(j+1)/N),.025)); d=mn(d,cap(p,f(j/N,a),f((j+1)/N,a),.025))
    for i in range(1,N):
        for j in range(1,N): d=mn(d,sph(p,f(i/N,j/N),.05))
    return [(d,BRN),(mn(cap(p,(-1.12,.82,0),(1.12,.82,0),.05),mn(sph(p,(-1.15,.82,0),.09),sph(p,(1.15,.82,0),.09))),OCH)]
def drop(p): y=p[...,1]; r=np.hypot(p[...,0],p[...,2]); return [(lathe(p,[(-.8,.02),(-.76,.22),(-.62,.43),(-.38,.56),(-.15,.56),(.1,.45),(.4,.26),(.7,.1),(.95,.01)]),BLU)]
def seam(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; w=.03*np.sin(y*5+x*3); o=[]
    for s,c in((-1,BLU),(1,SKY)): q=p*A([s,1,1]); b=box(np.stack([q[...,0],y,z-w+.1*np.exp(-(q[...,0]/.1)**2)*0],-1),(.56,0,0),(.55,.85,.07),.06); o.append((b,c))
    for k in range(7): yy=-.7+k*.233; o.append((cap(p,(-.17,yy-.05,.1),(.17,yy+.05,.1),.035),GLD))
    return o+[(path(p,[(.17,.75,.1),(.45,.95,.15),(.75,.8,.15)],.02),GLD)]
def metronome(p):
    y=p[...,1]; t=np.clip((y+.9)/1.75,0,1); h=.62-.38*t; b=mx(mx(np.abs(p[...,0])-h,np.abs(p[...,2])-h*.8)*.93,np.abs(y+.02)-.88)-.02; f=mx(mx(np.abs(p[...,0])-h*.68,np.abs(p[...,2]-h*.8)-.03),np.abs(y+.02)-.66); q=p; return [(b,BRN),(f,CRM),(box(p,(0,-.95,0),(.72,.07,.6),.03),BRN),(cap(p,(0,-.62,.62),(.5,.95,.42),.03),GRY),(box(rot(p-A([.3,.33,.5]),.0),(0,0,0),(.12,.1,.05),.02),GLD)]
def almond_(p): pass
ALL=[k for k in('book bridge letter rope bark neuron wall hourglass eye island hand horn mask pawn scales iron belt bell moon thermometer crown pinecone compass snake stick tadpole walnut column globe inkwell tower rein phone hills pipe bone net drop seam metronome').split()]
EXT=dict(default=((-1.35,1.35),(-1.15,1.15),(-1.05,1.05)),bridge=((-1.7,1.7),(-1.1,1.0),(-.9,.9)),snake=((-1.5,1.55),(-1.1,.75),(-.5,.75)),stick=((-1.5,1.5),(-.7,.9),(-.5,.5)),horn=((-1.3,1.6),(-.85,.85),(-.8,.8)),tadpole=((-1.45,1.55),(-.6,.6),(-.6,.6)),neuron=((-1.75,1.6),(-1.0,1.35),(-.7,.7)),iron=((-1.0,1.0),(-1.5,1.5),(-.3,.3)),inkwell=((-1.15,1.0),(-.95,1.75),(-.8,.8)),rope=((-1.5,1.5),(-.65,.65),(-.6,.6)),seam=((-1.3,1.3),(-1.0,1.1),(-.3,.4)))
def build(n,step=.021):
    f=globals()[n]; ex=EXT.get(n,EXT['default']); g=[np.arange(a-.06,b+.06,step,dtype=np.float32) for a,b in ex]; X=np.stack(np.meshgrid(*g,indexing='ij'),-1)
    parts=f(X); D=np.stack([d for d,_ in parts],-1).astype(np.float32); d=D.min(-1); v,fc,_,_=marching_cubes(gaussian_filter(d,.6),0.); v=v*step+A([a[0] for a in g]); t=trimesh.Trimesh(v,fc); cs=t.split(only_watertight=False); t=trimesh.util.concatenate([c for c in cs if len(c.faces)>60]); trimesh.smoothing.filter_taubin(t,iterations=4)
    if t.volume<0: t.invert()
    v=np.asarray(t.vertices); dv=np.stack([d for d,_ in f(v)],-1); C=A([c for _,c in parts])[dv.argmin(-1)]
    import trimesh.ray.ray_pyembree as R
    I=R.RayMeshIntersector(t); N=np.asarray(t.vertex_normals); V=v+N*.01; r=np.random.default_rng(0); hit=np.zeros(len(V))
    for _ in range(64): w=r.normal(size=V.shape); w/=L(w)[:,None]; w+=N*1.001; w/=L(w)[:,None]; loc,ri,_=I.intersects_location(V,w,multiple_hits=False); hit[ri]+=np.clip(1-L(loc-V[ri])/.9,0,1)**.5
    c=(v.min(0)+v.max(0))/2; h=(v.max(0)-v.min(0)); np.savez(OUT+n+'.npz',p=((v-c)*3).astype(np.float32),n=N.astype(np.float32),f=np.asarray(t.faces),ao=(1-hit/64).astype(np.float32),c=C.astype(np.float32),size=h*3); print(n,len(v),h.round(2),flush=True)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(int(os.environ.get('J',2))) as P: P.map(build,sys.argv[1:] or ALL,chunksize=1)
