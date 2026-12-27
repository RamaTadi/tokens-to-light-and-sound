"""Shared toolkit for the genetics episodes: labels, 2D overlays, 3D props, and the still/render commands.
A scene is a function (u, d, t, c): seconds into the scene, scene length, film time, and the cue times.
c('some words') gives the start time of the sentence that contains those words."""
import sys,os,time,subprocess,numpy as np
from functools import lru_cache
from PIL import Image,ImageDraw
from film import *
from film import TL
import film,shapes,people
BLUE=BG;WARM=(rgb('1c1019'),rgb('6b4358'));DARK=(rgb('0b0e18'),rgb('303c5c'));ROOM=(rgb('1a120d'),rgb('6b5038'));TEAL=(rgb('0c1a1a'),rgb('3a6c68'));RED=(rgb('17131a'),rgb('54505f'))
GOLD=rgb('ffd25e');MRNA=rgb('3fe0c8');SPOOLC=rgb('8c5bff');MACH=rgb('b48cff');RIBO=rgb('e0894a');MARK=rgb('ff5fd0')
AMINO=[rgb(h) for h in ('ff5fa8','ffb03d','38e08a','3ea6ff','9a6bff','ff7a4f','e6e06a','4fd8e0','d58cff','8fe05a')]
WHT=(255,255,255);SOFT=(185,205,250);GLD=(255,214,110);PINK=(255,150,195);SKY=(140,205,255);MINT=(150,235,200);ROSE=(255,135,145);LILAC=(205,180,255)
I3=np.eye(3);norm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
v3=lambda *a:np.array(a,float)
# ---------- cues, labels and flat overlays ----------
class Cues(list):
    def __init__(s,cues):super().__init__(q[0] for q in cues);s.txt=[q[2] for q in cues]
    def __call__(s,key,off=0.):
        hit=[a for a,x in zip(s,s.txt) if key in x]
        if len(hit)!=1:raise KeyError(f'{key!r} matches {len(hit)} sentences')
        return hit[0]+off
def A(u,t0,fade=.6,t1=1e9):return float(ease((u-t0)/fade)*(1-ease((u-t1)/fade)))
def K(u,t0,dur=1.):return float(ease((u-t0)/dur))
def L(text,y,t0,u,size=58,color=WHT,x=W/2,t1=1e9):return (text,(x,y),size,color,A(u,t0,.5,t1-.5))
def T(text,x,y,size,color=WHT,al=1.,weight='Bold',flat=False):return (text,(x,y),size,color,float(al),weight,flat)
def heads(u,c,*items,y=100,size=58,color=WHT,x=W/2):
    """One headline at a time. items: (cue words or time, text[, size[, colour]]); an empty text clears it."""
    ts=[c(i[0]) if isinstance(i[0],str) else i[0] for i in items]+[1e9]
    return [L(i[1],y,ts[j],u,i[2] if len(i)>2 else size,i[3] if len(i)>3 else color,x,ts[j+1]) for j,i in enumerate(items) if i[1]]
def _tile(x0,y0,x1,y1,fn):
    x0,y0,x1,y1=int(np.floor(x0)),int(np.floor(y0)),int(np.ceil(x1)),int(np.ceil(y1));w,h=max(1,x1-x0),max(1,y1-y0)
    im=Image.new('RGBA',(w*2,h*2),(0,0,0,0));fn(ImageDraw.Draw(im),lambda x,y:((x-x0)*2,(y-y0)*2))
    return im.resize((w,h),Image.BOX),((x0+x1)/2,(y0+y1)/2)
_box={}
def box(x,y,w,h,fill=(14,20,48,205),al=1.,r=20,line=None,lw=3):
    """rounded panel centred on x,y"""
    w,h=max(2,int(w)),max(2,int(h));key=(w,h,fill,r,line,lw)
    if key not in _box:
        if len(_box)>400:_box.clear()
        _box[key]=_tile(0,0,w,h,lambda d,q:d.rounded_rectangle([0,0,w*2-1,h*2-1],min(r,w//2,h//2)*2,fill=fill,outline=line,width=lw*2 if line else 0))[0]
    return ('#',_box[key],(x,y),float(al))
def poly(pts,fill=None,al=1.,line=None,lw=4,closed=True):
    p=np.asarray(pts,float);m=lw+2
    def fn(d,q):
        z=[q(*a) for a in p]
        if fill:d.polygon(z,fill=fill)
        if line:d.line(z+([z[0],z[1]] if closed else []),fill=line,width=lw*2,joint='curve')
    im,c=_tile(p[:,0].min()-m,p[:,1].min()-m,p[:,0].max()+m,p[:,1].max()+m,fn);return ('#',im,c,float(al))
def seg(x0,y0,x1,y1,col=(255,255,255,255),lw=4,al=1.,dash=0,head=0):
    a,b=np.array([x0,y0],float),np.array([x1,y1],float);n=np.linalg.norm(b-a)+1e-6;dr=(b-a)/n;m=lw+head+3
    def fn(d,q):
        e=b-dr*head*.8
        if dash:
            for s in np.arange(0,n-head*.8,dash*2):d.line([q(*(a+dr*s)),q(*(a+dr*min(s+dash,n-head*.8)))],fill=col,width=lw*2)
        else:d.line([q(*a),q(*e)],fill=col,width=lw*2)
        if head:
            w=np.array([-dr[1],dr[0]])*head*.55;d.polygon([q(*b),q(*(b-dr*head+w)),q(*(b-dr*head-w))],fill=col)
    im,c=_tile(min(x0,x1)-m,min(y0,y1)-m,max(x0,x1)+m,max(y0,y1)+m,fn);return ('#',im,c,float(al))
def disc(x,y,r,fill,al=1.,line=None,lw=3):
    return ('#',*_tile(x-r-lw,y-r-lw,x+r+lw,y+r+lw,lambda d,q:d.ellipse([q(x-r,y-r),q(x+r,y+r)],fill=fill,outline=line,width=lw*2)),float(al))
def slider(x,y,h,v,col,al=1.,name=None,size=30):
    """vertical dimmer, v from 0 to 1"""
    k=y+h/2-v*h;o=[box(x,y,14,h,(40,50,92,255),al,7),box(x,(k+y+h/2)/2,14,max(4,y+h/2-k),col+(255,),al,7),box(x,k,58,28,(236,240,255,255),al,10,col+(255,),4)]
    return o+([T(name,x,y+h/2+42,size,SOFT,al)] if name else [])
def tag(text,x,y,al=1.,size=34,fill=(14,20,48,215),color=WHT,line=(120,150,230,255)):
    w=F(size,'Bold').getlength(text)+54;return [box(x,y,w,size*1.75,fill,al,int(size*.6),line,2),T(text,x,y,size,color,al)]
def news(u,t0,text,y=300,w=1500,t1=1e9):
    """made-up headline on newsprint"""
    a=A(u,t0,.6,t1);y=y+(1-a)*40;lines=wrap(text,46);h=120+len(lines)*78
    o=[box(W/2,y,w,h,(240,232,214,255),a,10),T('HEADLINE DECODER  ·  MADE-UP EXAMPLE',W/2,y-h/2+38,28,(150,60,40),a,flat=True)]
    return o+[T(l,W/2,y-h/2+108+j*78,60,(28,24,30),a,'ExtraBold',True) for j,l in enumerate(lines)]
def decode(u,rows,y=530,dy=104):
    """rows: (time, term, plain meaning)"""
    o=[]
    for i,(t0,a_,b_) in enumerate(rows):
        a=A(u,t0);yy=y+i*dy;o+=[box(W/2,yy,1500,dy-16,(14,20,48,225),a,18,(90,120,210,255),2),T(a_,530,yy,40,GLD,a),T('=',870,yy,40,SOFT,a),T(b_,1290,yy,38,WHT,a)]
    return o
def glossary(u,rows,y=130,dy=84):
    """rows: (time, term, meaning)"""
    o=[]
    for i,(t0,a_,b_) in enumerate(rows):o+=[T(a_,470,y+i*dy,44,SKY,A(u,t0)),T(b_,1190,y+i*dy,38,WHT,A(u,t0+.3))]
    return o
def balanced(s,n=78):
    """caption lines of similar length"""
    k=len(wrap(s,n))
    while n>20 and len(wrap(s,n-1))==k:n-=1
    return wrap(s,n)
def wrap(s,n):
    o=['']
    for x in s.split():
        if len(o[-1])+len(x)+1>n and o[-1]:o.append(x)
        else:o[-1]=(o[-1]+' '+x).strip()
    return o
# ---------- 3D props ----------
_CUBE=np.array([[-1,-1,1],[1,-1,1],[1,1,1],[-1,-1,1],[1,1,1],[-1,1,1]],float)/2
_CR=[I3,rot('y',np.pi/2),rot('y',np.pi),rot('y',-np.pi/2),rot('x',np.pi/2),rot('x',-np.pi/2)]
def slab(c,size,col,M=I3,em=.03,gloss=.15):
    """solid box"""
    P=np.zeros((36,13),np.float32);s=np.array(size,float)
    for i,R in enumerate(_CR):P[i*6:i*6+6,1:4]=(_CUBE@R.T*s)@M.T+c;P[i*6:i*6+6,4:7]=R[:,2]@M.T
    P[:,0]=5;P[:,8:11]=col;P[:,11]=em;P[:,12]=gloss;return P
def surf(X,col,em=.03,gloss=.1):
    """smooth sheet from an (m,n,3) grid of points; normals face +z"""
    du=np.gradient(X,axis=1);dv=np.gradient(X,axis=0);n=norm(np.cross(du,dv));n*=np.where(n[...,2:]<0,-1,1)
    f=lambda Q:np.concatenate([np.stack([Q[:-1,:-1],Q[:-1,1:],Q[1:,1:]],2).reshape(-1,Q.shape[-1]),np.stack([Q[:-1,:-1],Q[1:,1:],Q[1:,:-1]],2).reshape(-1,Q.shape[-1])])
    V_=f(X);P=np.zeros((len(V_),13),np.float32);P[:,0]=5;P[:,1:4]=V_;P[:,4:7]=f(n);P[:,8:11]=f(np.broadcast_to(col,X.shape)) if np.ndim(col)>1 else col;P[:,11]=em;P[:,12]=gloss;return P
_pz=lambda x:.42*np.sin(np.clip(x/2.3,0,1)*np.pi)**.8*(1-.45*np.clip(x/2.3,0,1))
@lru_cache(None)
def open_book(cover='7a4bd0',seed=0,hl=None,rows=13):
    """open book facing the camera, about 5 wide and 3.4 tall; ink is written in the four base colours.
    hl=(page 0/1, first row, last row) glows as a highlighted passage"""
    r=np.random.default_rng(seed);o=[];x=np.linspace(0,2.3,26);y=np.linspace(-1.6,1.6,4)
    for s in (-1,1):
        o.append(slab((s*1.22,0,-.12),(2.46,3.44,.1),rgb(cover)))
        for k in range(4):
            g=np.stack(np.broadcast_arrays(s*x[None]*(1+.008*k),y[:,None],(_pz(x)*(1-.13*k)-.0*k)[None]),-1);o.append(surf(g,rgb('f3ead6')*(1-.07*k),.06,.05))
        for i in range(rows):
            yy=1.32-i*2.64/(rows-1);p=.28;on=hl and hl[0]==(s>0) and hl[1]<=i<=hl[2]
            while p<2.02:
                w=.07+r.random()*.13;q=min(p+w,2.05);col=BASE['ATCG'[r.integers(4)]]
                if on or not hl:o.append(cap([s*p,yy,_pz(p)+.035],[s*q,yy,_pz(q)+.035],.03 if on or not hl else .02,col*(1.2 if on else .75),.8 if on else .1))
                else:o.append(cap([s*p,yy,_pz(p)+.03],[s*q,yy,_pz(q)+.03],.022,rgb('8d8798'),.02))
                p=q+.1
    return np.concatenate(o)
@lru_cache(None)
def closed_book(cover='7a4bd0',thick=.7):
    o=[slab((0,0,thick/2),(2.3,3.2,.09),rgb(cover)),slab((0,0,-thick/2),(2.3,3.2,.09),rgb(cover)),slab((-1.12,0,0),(.1,3.2,thick+.09),rgb(cover)*.85),slab((.02,0,0),(2.16,3.04,thick-.06),rgb('efe4cc'),em=.05),
       slab((0,.75,thick/2+.05),(1.5,.09,.02),GOLD,em=.4),slab((0,.5,thick/2+.05),(1.1,.06,.02),GOLD,em=.4)]
    return np.concatenate(o)
def place(P,off=(0,0,0),s=1.,M=I3):
    """scale (including thickness), turn, move"""
    P=P.copy();P[:,1:4]*=s;m=(P[:,0]==1);P[m,4:7]*=s;P[P[:,0]<5,7]*=s;return xf(P,M,np.array(off,float))
def frames(P):
    """parallel-transport frames along a path"""
    T_=norm(np.gradient(P,axis=0));n=np.cross(T_[0],[0,1,.03]);n=n/np.linalg.norm(n);N=np.zeros_like(P)
    for i in range(len(P)):n=n-T_[i]*(n@T_[i]);n=n/np.linalg.norm(n);N[i]=n
    return T_,N,np.cross(T_,N)
def resample(P,ds):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=max(8,int(s[-1]/ds));q=np.linspace(0,s[-1],n);return np.stack([np.interp(q,s,P[:,i]) for i in range(3)],1),q
def duplex(P,r=.5,spin=0.,hl=None,em=.12,rails=(rgb('8fa6ea'),rgb('8fa6ea')),dim=1.,pitch=None):
    """right-handed double helix along any path. hl: list of (from, to, colour, glow) with positions 0..1 along the given points"""
    pitch=pitch or r*3.6;P0=np.asarray(P,float);P,s=resample(P0,pitch/14);_,N,B=frames(P);a=s/pitch*2*np.pi+spin;o=[]
    f=np.interp(s,np.r_[0,np.cumsum(np.linalg.norm(np.diff(P0,axis=0),axis=1))],np.linspace(0,1,len(P0)))
    R=[P+r*(np.cos(a+q)[:,None]*N+np.sin(a+q)[:,None]*B) for q in (0,2.5)]
    def tint(col,ff):
        col=np.broadcast_to(col,(len(ff),3))*dim;e=np.full(len(ff),em)
        for x0,x1,c_,g in hl or ():
            m=((ff>=x0)&(ff<=x1))*1.;col=lerp(col,np.broadcast_to(c_,col.shape),m[:,None]*.75*min(1,g*3));e=e+m*g
        return col,e
    for Q,c_ in zip(R,rails):
        col,e=tint(c_,f[:-1]);q=cap(Q[:-1],Q[1:],r*.17,col);q[:,11]=e;o.append(q)
    k=np.arange(0,len(P)-.5,1.4).astype(int);sq=[SEQ[i%len(SEQ)] for i in range(len(k))];mid=(R[0][k]+R[1][k])/2
    for Q,nm in ((R[0],sq),(R[1],[PAIR[l] for l in sq])):
        col,e=tint(np.array([BASE[l] for l in nm]),f[k]);q=cap(Q[k],mid,r*.13,col);q[:,11]=e+.1;o.append(q)
    return np.concatenate(o)
def tube(P,r,col,em=.2):P=np.asarray(P,float);return cap(P[:-1],P[1:],r,col,em)
def line3(a,b,n=40):return lerp(np.array(a,float),np.array(b,float),np.linspace(0,1,n)[:,None])
def helixH(length,y=0,z=0,**k):return duplex(line3((-length/2,y,z),(length/2,y,z),60),**k)
@lru_cache(None)
def _blob(seed,col,n,h):
    r=np.random.default_rng(seed);d=fib(n)[r.permutation(n)]*[.62,.5,.45];q=rgb(col)
    return shapes.mesh([(shapes.ell((0,0,0),(.75,.62,.6)),q,.01)]+[(shapes.ell(p,(.3+.18*r.random(),.28+.16*r.random(),.3)),q*(.8+.4*r.random()),.22) for p in d],h,.06,None,.35)
def blob(pos,s=1.,col='b48cff',seed=1,M=I3,n=9):
    """soft molecular machine, smooth surface, about 1 unit in radius"""
    return place(_blob(seed,col,n,.055),pos,s,M)
@lru_cache(None)
def _spool():
    q=rgb('8c5bff');return shapes.mesh([(shapes.ell((.13*sx,.27*np.cos(a),.27*np.sin(a)),(.2,.27,.27)),q*(.85+.3*(i%2)),.12) for sx in (-1,1) for i,a in enumerate(np.arange(4)*np.pi/2+.4*sx)],.05,.08,None,.25)
def spool(c,M=I3,s=1.,wrap_=1.,col1=rgb('ff6fc0'),col2=rgb('5fd0ff')):
    """histone spool with DNA wound 1.7 turns around it, axis along x"""
    n=46;a=np.linspace(0,1.7*2*np.pi*max(wrap_,.02),n);x=np.linspace(-.26,.26,n);o=[_spool()]
    for ph,cl_ in ((-.055,col1),(.055,col2)):o.append(tube(np.stack([x+ph,np.cos(a)*.66,-np.sin(a)*.66],1),.055,cl_,.35))
    return place(np.concatenate(o),c,s,M)
def chromatin(pos,s=1.,seed=0,spin=0.,**k):
    """beads on a string through the given centres"""
    r=np.random.default_rng(seed);o=[];pos=np.asarray(pos,float);ends=[]
    for i,c in enumerate(pos):
        M=rot('y',r.random()*2-1+spin)@rot('z',(r.random()-.5)*1.2);o.append(spool(c,M,s,**k));a=1.7*2*np.pi
        ends.append((c+M@v3(-.26,.66,0)*s,c+M@v3(.26,np.cos(a)*.66,-np.sin(a)*.66)*s))
    for i in range(len(pos)-1):
        a,b=ends[i][1],ends[i+1][0];f=np.linspace(0,1,14)[:,None];q=lerp(a,b,f)+np.sin(f*np.pi)*v3(0,.25,.1)*s
        o+=[tube(q,.055*s,rgb('ff6fc0'),.35),tube(q+v3(.0,.1,.04)*s,.055*s,rgb('5fd0ff'),.35)]
    return np.concatenate(o)
FOLDS=[]
def _fold(seed,n=46):
    r=np.random.default_rng(seed);v=np.zeros(3);d=r.standard_normal(3);o=[]
    for i in range(n):d=d*.55+r.standard_normal(3)*.8-v*.55;v=v+d/np.linalg.norm(d)*.33;o.append(v)
    o=np.array(o);return o-o.mean(0)
FOLDS=[_fold(i) for i in range(8)]
def beads(P,s=1.,cols=None,em=.2,r=.23):
    n=len(P);c=np.array([(cols or AMINO)[(j*7)%len(cols or AMINO)] for j in range(n)]);return np.concatenate([sph(P,r*s,c,em),cap(P[:-1],P[1:],r*.5*s,BACK,.08)])
def protein(i,pos,ang=0.,col=None,s=1.,em=.2):
    P=FOLDS[i%8]@rot('y',ang).T*s+pos
    return beads(P,s,em=em) if col is None else np.concatenate([sph(P,.23*s,col,em),cap(P[:-1],P[1:],.12*s,col*.7,.1)])
def cell(pos,r=3.,col='ff9a8a',nuc=True,seed=1,al=.36,ncol='9a6bff',nr=.36):
    pos=np.array(pos,float);o=[memb(pos,r,rgb(col),al,[[seed,2,3]])]
    if nuc:o.append(memb(pos+v3(.05,.03,-.1)*r,r*nr,rgb(ncol),.5,[[seed+8,2,3]]))
    return np.concatenate(o)
def mrna(P,r=.13,em=.35,letters=None,size=.3,lift=.42,col=MRNA):
    """single strand; letters are drawn above the evenly spaced points"""
    P=np.asarray(P,float);o=[tube(P,r,col,em)]
    if letters:
        q,_=resample(P,.02);k=np.linspace(0,len(q)-1,len(letters)).astype(int)
        for i,l in zip(k,letters):
            if l!=' ':o+=[cap(q[i],q[i]+[0,lift*.8,0],r*.8,BASE[l],.3),sph(q[i]+[0,lift,0],size*.82,BASE[l]*.75,.2),glyph(q[i]+[0,lift,size*.9],size,l)]
    return np.concatenate(o)
ELDER=dict(hair='grey')
def person(x,kind,tint,s=1.45,y=-3.8,z=0.,**o):
    """y is a little above the soles; at y=-3.8, the floor of every room, the soles stand on the floor and the head stays where it was"""
    if abs(y+3.8)<1e-6:s=s*.88;y=-3.8+.565*s+.02
    return people.person((x,y,z),kind,tint,s,**o)
def floor(y,w=30.,dp=9.,col='26305c',z=-1.):return slab((0,y-.12,z),(w,.24,dp),rgb(col),em=.04,gloss=.05)
def scr(x,y,z=0.,dist=19.,ty=0.,fov=38):
    """screen position of a point for a camera on the z axis"""
    k=(H/2)/np.tan(np.radians(fov)/2)/(dist-z);return W/2+x*k,H/2-(y-ty)*k
def scissors(pos,ang=0.,opening=.35,s=1.):
    o=[]
    for q in (-1,1):
        M=rot('z',q*opening);a=np.linspace(0,2*np.pi,22);ringp=np.stack([np.cos(a)*.34+q*.22,np.sin(a)*.42-1.35,a*0],1)@M.T
        o+=[tube(ringp,.09,rgb('ff7a5c'),.25),cap(M@v3(0,-.95,0),M@v3(0,.1,0),.1,rgb('ff7a5c'),.2),cap(M@v3(0,.1,0),M@v3(q*.05,1.5,0),.085,rgb('d9e2f2'),.25)]
    return place(np.concatenate(o),pos,s,rot('z',ang))
@lru_cache(None)
def nucleus():
    """the library on its own: envelope, pores and thread, about 2 units in radius"""
    m=(np.linalg.norm(NUC[:,1:4],axis=1)<2.3)&(NUC[:,7]<3)&(NUC[:,7]>.034);return NUC[m]
@lru_cache(None)
def _clover(gap,stem,col):
    """cloverleaf: one folded strand with paired stems, two side loops and a wide lower loop for the three letters"""
    loop=lambda cx,cy,r,a0,a1,n=14:[(cx+r*np.cos(a),cy+r*np.sin(a)) for a in np.linspace(a0,a1,n)]
    w=.17;L_=[(-w,stem),(-w,.62),(-.3,.5),(-.62,.5)]+loop(-1.02,.32,.36,.55,2*np.pi-.55)+[(-.62,.14),(-.3,.14),(-w,.0),(-w,-.45),(-gap*.95,-.72),(-gap*1.08,-.95),(-gap,-1.06),(-gap*.5,-1.08)]
    P=np.array(L_+[(-x,y) for x,y in L_[::-1]]);P[-1,1]-=.28;P,_=resample(np.c_[P,0*P[:,0]],.04);g=np.hanning(9);g/=g.sum();P=np.stack([np.convolve(np.pad(P[:,k],4,'edge'),g,'valid') for k in range(3)],1);c_=rgb(col);o=[tube(P,.115,c_,.14)]
    for y in np.arange(.75,stem-.3,.24):o.append(cap([-w,y,0],[w,y,0],.06,c_*.6,.1))
    for y in (-.12,-.34):o.append(cap([-w,y,0],[w,y,0],.06,c_*.6,.1))
    for sx in (-1,1):
        for x in (.36,.54):o.append(cap([sx*x,.14,0],[sx*x,.5,0],.06,c_*.6,.1))
    return np.concatenate(o)
def trna(pos,code,bead=None,s=1.,col='f2b96a',gap=.62,stem=1.35):
    """adaptor: three letters below, a bead on top"""
    o=[_clover(gap,stem,col)]
    if bead is not None:o.append(sph([-.17,stem+.4,0],.42,bead,.25))
    P=np.concatenate(o)
    for i,l in enumerate(code):P=np.concatenate([P,sph([(i-1)*gap,-1.3,0],.28,BASE[l]*.75,.2),glyph([(i-1)*gap,-1.3,.32],.3,l)])
    return place(P,pos,s)
CODE=dict(zip([a+b+c for a in 'UCAG' for b in 'UCAG' for c in 'UCAG'],'FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG'))
RP=dict(A='U',U='A',C='G',G='C')
@lru_cache(None)
def ribosome():
    """two halves that clasp the message: a large one with a hollow where the adaptors sit, and a small one below"""
    q=rgb('d8604a');z=rgb('e8a83e');r=np.random.default_rng(5);big=[(shapes.ell((0,1.55,0),(2.45,2.0,1.3)),q,.01),(shapes.ell((-1.75,2.75,0),(.7,.75,.7)),q*1.1,.3),(shapes.ell((.1,3.55,0),(.75,.55,.7)),q*1.05,.3),(shapes.ell((2.0,2.75,.1),(.5,.95,.5)),q*1.15,.3),(shapes.ell((2.45,3.55,.1),(.36,.4,.36)),q*1.15,.2)]
    small=[(shapes.ell((0,-1.55,0),(2.35,.85,1.15)),z,.01),(shapes.ell((-2.1,-1.25,.0),(.75,.62,.8)),z,.3),(shapes.ell((1.9,-1.75,0),(.8,.6,.8)),z,.3)]
    for i in range(18):
        a=i/18*2*np.pi;big.append((shapes.ell((2.15*np.cos(a),1.6+1.7*np.sin(a),.25*np.sin(3*a)),(.55,.5,.75)),q*(.82+.36*r.random()),.2))
    for i in range(8):small.append((shapes.ell((-2.0+i*.57,-1.95+.15*np.sin(i*1.7),.35),(.45,.42,.65)),z*(.85+.3*r.random()),.2))
    d=lambda p:np.linalg.norm((p-np.array([0,.55,1.35]))/np.array([1.72,1.62,1.15]),axis=1)
    def carve(p,n,col):k=np.clip((1.12-d(p))/.12,0,1)[:,None];return (col*(1-k)+rgb('6a2430')*k)*(.9+.2*shapes._noise(p,3.5))[:,None]
    f0=big[0][0];hollow=shapes.ell((0,.55,1.35),(1.72,1.62,1.15));M=shapes.mesh([((lambda p,fs=[b[0][0] for b in big],ks=[b[2] for b in big]:np.maximum(_blend(p,fs,ks),-hollow[0](p)),np.min([b[0][1] for b in big],0),np.max([b[0][2] for b in big],0)),q,.01)],.07,.06,carve,.25)
    return np.concatenate([M,shapes.mesh(small,.07,.06,None,.25)])
def _blend(p,fs,ks):
    d=None
    for f,k in zip(fs,ks):e=f(p);d=e if d is None else shapes.smin(d,e,k)
    return d
@lru_cache(None)
def pocket(gap=.95,col='5aa8ff'):
    """rounded protein with a pocket opening upwards; gap is the half-angle of the mouth"""
    a=np.linspace(np.pi/2+gap,np.pi*2.5-gap,11);q=rgb(col);r=np.random.default_rng(2)
    return shapes.mesh([(shapes.ell((1.75*np.cos(x),1.75*np.sin(x),.15*np.sin(5*x)),r.uniform(.68,.98,3)),q*(.8+.4*r.random()),.3) for x in a]+[(shapes.ell((2.35*np.cos(x),2.35*np.sin(x),.3*np.cos(3*x)),r.uniform(.5,.8,3)),q*(.8+.4*r.random()),.3) for x in a[1:-1:2]],.07,.06,None,.3)
@lru_cache(None)
def _chromatid(cols,side,h):
    n=len(cols);y=np.linspace(-1.6,1.6,n+1)*h;bend=lambda q:side*(.215+.42*(abs(q)/1.6/h)**1.6*h)
    return shapes.mesh([(shapes.cone((bend(y[i]),y[i],0),(bend(y[i+1]),y[i+1],0),.3-.07*(abs(y[i])<.25),.3-.07*(abs(y[i+1])<.25)),rgb(cols[i]),.09) for i in range(n)],.05,.08,None,.25)
def chromatid(pos,cols,side=1,s=1.,M=I3,h=1.):
    """one copy of a chapter, cols listed from bottom to top"""
    return place(_chromatid(tuple(cols),side,h),pos,s,M)
def xchrom(pos,cols,s=1.,M=I3,h=1.,cols2=None):
    """a copied chapter: two chromatids still joined"""
    return np.concatenate([chromatid(pos,cols,-1,s,M,h),chromatid(pos,cols2 or cols,1,s,M,h)])
def tiles(words,y,size=64,al=1.,cols=None,x=W/2,gap=34,fill=(232,236,250,255),ink=(24,28,52)):
    """words of separate letter tiles; cols maps (word, letter) to a tile colour"""
    w=size*1.05;tot=sum(len(q) for q in words)*w+(len(words)-1)*gap;px=x-tot/2+w/2;o=[]
    for i,q in enumerate(words):
        for j,l in enumerate(q):o+=[box(px,y,size*.96,size*1.25,(cols or {}).get((i,j),fill),al,10),T(l,px,y,int(size*.8),ink,al,'ExtraBold',True)];px+=w
        px+=gap
    return o
@lru_cache(None)
def _flower(col):
    q=rgb(col);a=np.arange(5)*2*np.pi/5+np.pi/2
    return np.concatenate([shapes.mesh([(shapes.ell((.62*np.cos(x),.62*np.sin(x),.08*np.sin(2*x)),(.44,.44,.13)),q*(.88+.24*(i%2)),.06) for i,x in enumerate(a)],.05,.12,None,.15),sph([0,0,.12],.2,rgb('ffe27a'),.4)])
def flower(pos,col='9a5cf0',s=1.,stem=2.2,sway=0.):
    """pea-garden flower on a stem"""
    p=np.array(pos,float);y=np.linspace(0,-stem,12);q=np.stack([np.sin(y*1.3)*.12,y,np.full(12,-.1)],1);g=rgb('4fb562');o=[_flower(col),tube(q,.06,g,.1)]
    if stem>1:o.append(_leaves())
    return place(np.concatenate(o),p,s,rot('z',sway))
@lru_cache(None)
def _leaves():
    return shapes.mesh([(shapes.ell((.42,-1.35,0),(.42,.2,.06)),rgb('4fb562'),.01),(shapes.ell((-.4,-1.75,0),(.4,.2,.06)),rgb('4fb562'),.02)],.045,.06,None,.1)
@lru_cache(None)
def _cap(col):
    return shapes.mesh([(shapes.cone((-.9,0,0),(.9,0,0),.62,.62),rgb(col),.01)],.06,.08,None,.3)
@lru_cache(None)
def _shell():
    """half of a power station, cut lengthways"""
    def half(f,lo,hi):return (lambda p:np.maximum(f(p),p[:,2]-.05)),lo,hi
    def hollow(a,b):return (lambda p:np.maximum(a[0](p),-b[0](p))),a[1],a[2]
    c=lambda r:shapes.cone((-1.05,0,0),(1.05,0,0),r,r)
    return shapes.mesh([(half(*hollow(c(1.2),c(1.02))),rgb('e8692a'),.01)],.05,.1,None,.25)
@lru_cache(None)
def _muscle(thick):
    """a whole muscle: fibres running lengthways, thickest in the middle, a pale tendon at each end"""
    q=rgb('d23a48');w=.62*thick+.12;tn=rgb('efe2d0')
    def paint(p,n,col):
        a=np.arctan2(p[:,2],p[:,1]+.001);red=np.clip((2.45-np.abs(p[:,0]))/.35,0,1);g=np.sin(a*11+1.2*np.sin(p[:,0]*.9))
        c=q*(.86+.2*g+.12*shapes._noise(p*[.6,3,3],2.))[:,None];return tn*(1-red)[:,None]*(.9+.12*np.sin(a*9))[:,None]+c*red[:,None]
    f0,lo,hi=shapes.ell((0,0,0),(2.75,w*1.18,w))
    f=lambda p:f0(p)+.022*np.sin(np.arctan2(p[:,2],p[:,1]+.001)*11+1.2*np.sin(p[:,0]*.9))*np.clip(1-np.abs(p[:,0])/2.6,0,1)
    return shapes.mesh([((f,lo,hi),q,.01),(shapes.ell((.35,w*.45,.05),(1.5,w*.75,w*.8)),q,.25)]+[(shapes.cone((sx*2.2,0,0),(sx*3.5,0,0),.27,.17),tn,.35) for sx in (-1,1)],.05,.06,paint,.4)
def muscle(pos,s=1.,thick=1.,M=I3):return place(_muscle(round(thick,1)),pos,s,M)
def mito(pos,s=1.,M=I3,cut=False):
    """power station; cut opens it to show the folds and the ring booklet"""
    if not cut:return place(_cap('ff7a2f'),pos,s,M)
    a=np.linspace(0,2*np.pi,60);o=[_shell()]
    z=np.linspace(-1.75,1.75,120);o.append(tube(np.stack([z,.72*np.sin(z*8)*np.sqrt(np.clip(1-(z/2.1)**2,0,1)),np.full(120,.2)],1),.1,rgb('ff9a5a'),.12))
    o.append(duplex(np.stack([.8*np.cos(a),.5*np.sin(a),np.full(60,.62)],1),.1,0,hl=[(0,1,GOLD,.5)]));return place(np.concatenate(o),pos,s,M)
ICE=rgb('7ad0ff');NL=(5,7,7,4)
@lru_cache(None)
def _rbc():
    f=lambda p:np.maximum((np.abs(p[:,2])-np.sqrt(np.clip(1-p[:,0]**2-p[:,1]**2,0,1))*(.13+.55*(p[:,0]**2+p[:,1]**2)))*.7,(np.hypot(p[:,0],p[:,1])-1)*.7)
    return shapes.mesh([((f,np.array([-1.1,-1.1,-.6]),np.array([1.1,1.1,.6])),rgb('e0303f'),.01)],.05,.1,None,.35)
def rbc(pos,k=0.,s=1.,M=I3):
    """red blood cell; k bends it from round (0) to sickle (1)"""
    P=_rbc().copy();x=P[:,1].copy();P[:,2]=P[:,2]*(1-.6*k)-.55*k*x*x*1.5+.4*k;P[:,1]=x*(1+.5*k);n=P[:,4:7].copy();b=1-.6*k;a=1+.5*k
    P[:,4]=(n[:,0]+n[:,1]/b*1.65*k*x)/a;P[:,5]=n[:,1]/b;P[:,4:7]=norm(P[:,4:7]);return place(P,pos,s,M)
def capsule(pos,s=1.,M=I3,load=1.,al=.45):
    """virus: a studded shell with a short recipe inside"""
    d=fib(26);a=np.linspace(0,1,60);r=.55*np.sin(np.pi*a)**.6;q=np.stack([r*np.cos(a*19),1.05*(a-.5),r*np.sin(a*19)],1)
    o=[memb([0,0,0],1.0,rgb('ffb84a'),al,[[7,1,2]]),cap(d*.98,d*1.24,.07,rgb('ff8a3a'),.2),sph(d*1.28,.14,rgb('ff6a4a'),.3)]
    if load>0:o.append(tube(q*load,.075,MRNA,.6))
    return place(np.concatenate(o),pos,s,M)
def gavel(pos,s=1.,swing=0.):
    q=rgb('8a5230');M=rot('z',.55-.5*swing);o=[place(shapes_gavel(),(0,.6,0),1,M),slab((-1.2,-1.35,0),(2.6,.35,1.6),q*.8,em=.03,gloss=.3)];return place(np.concatenate(o),pos,s)
@lru_cache(None)
def shapes_gavel():
    q=rgb('8a5230');return shapes.mesh([(shapes.cone((-1.2,-.85,0),(-1.2,.85,0),.55,.55),q,.02),(shapes.cone((-1.2,-.5,0),(-1.2,.5,0),.62,.62),q*1.3,.06),(shapes.cone((-1.0,0,0),(2.3,0,0),.16,.22),q*1.1,.05)],.06,.05,None,.35)
def dish(pos,n,s=1.,seed=1,M=None):
    """laboratory dish seen from above at an angle, with n cells"""
    a=np.linspace(0,2*np.pi,60);r=np.random.default_rng(seed);k=np.arange(n);q=np.stack([np.cos(k*2.39996)*np.sqrt((k+.5)/max(n,1)),np.sin(k*2.39996)*np.sqrt((k+.5)/max(n,1)),0*k],1);R=2.35*min(1,.25+np.sqrt(n/90)*.8)
    o=[surf(np.stack(np.broadcast_arrays(np.linspace(0,2.8,8)[:,None]*np.cos(a),np.linspace(0,2.8,8)[:,None]*np.sin(a),0),-1),rgb('ff9fae')*.75,.12,.4),tube(np.stack([2.85*np.cos(a),2.85*np.sin(a),a*0+.25],1),.09,rgb('cfe6ff'),.35),tube(np.stack([2.85*np.cos(a),2.85*np.sin(a),a*0-.1],1),.07,rgb('9fc0e8'),.2)]
    if n:o+=[sph(q*R+[0,0,.14],.21,rgb('ffd9b0'),.25),sph(q*R+[0,0,.3],.09,rgb('9a5cff'),.5)]
    return place(np.concatenate(o),pos,s,rot('x',-.6) if M is None else M)
@lru_cache(None)
def smooth(i,n=260):
    """protein backbone as a smooth path"""
    F=FOLDS[i%8];x=np.linspace(0,len(F)-1,n);q=np.stack([np.interp(x,np.arange(len(F)),F[:,k]) for k in range(3)],1);w=np.hanning(15);w/=w.sum()
    return np.stack([np.convolve(np.pad(q[:,k],7,'edge'),w,'valid') for k in range(3)],1)
def ribbon(i,pos,s=1.,ang=0.,cols=None,k=1.,r=.19,em=.22):
    """folded chain as a smooth tube; k=0 is the straight chain; cols: one colour or one per point"""
    F=smooth(i);n=len(F);x=np.linspace(-6.5,6.5,n);L_=np.stack([x/s,.35*np.sin(x*1.6),.2*np.cos(x*1.6)],1);q=lerp(L_,F@rot('y',ang).T,k)*s+np.array(pos,float);c_=cols if cols is not None else rgb('b48cff')
    return cap(q[:-1],q[1:],r*s,np.broadcast_to(c_,(n,3))[:-1],em)
def net(pos,u,s=1.,al=1.,out=None,speed=1.):
    """learning program: layers of dots joined by lines, with activity running through"""
    pos=np.array(pos,float);r=np.random.default_rng(5);X=[[v3((i-1.5)*1.9,(j-(n-1)/2)*.95,0) for j in range(n)] for i,n in enumerate(NL)];o=[]
    ph=(u*speed)%2.2
    for i,l in enumerate(X):
        lit=np.exp(-((ph-i*.45)/.28)**2)
        for j,p in enumerate(l):
            v=lit*(.35+.65*(np.sin(j*2.7+int(u*speed/2.2)*3+i)>-.2));o.append(sph(pos+p*s,.24*s*al+.005,lerp(rgb('4a62b8'),ICE,v),.15+.9*v))
        if i<len(X)-1:
            A_=np.repeat(np.array(l),len(X[i+1]),0);B=np.tile(np.array(X[i+1]),(len(l),1));w=r.random(len(A_));o.append(cap(pos+A_*s,pos+B*s,.012*s+.022*s*w,lerp(rgb('33447a'),rgb('6fb4ff'),w[:,None]*lit),.12+.5*lit))
    return np.concatenate(o)
def shelves(z=0.,n=24):
    return place(_shelf(n),(0,0,z))
@lru_cache(None)
def _shelf(n):
    r=np.random.default_rng(4);o=[]
    for j in range(-3,2):
        for i in range(-n,n+1):
            h=1.6+.4*r.random();q=rgb(('7a4bd0','3a62c8','b0486a','2f8f86','c98a3a')[r.integers(5)])*(.3+.3*r.random());o.append(slab((i*.62,j*2.5+h/2,0),(.54,h,1.2),q,em=.05));o.append(slab((i*.62,j*2.5+h*.72,.62),(.3,.06,.02),GOLD,em=.2))
        o.append(slab((0,j*2.5-.1,0),(n*1.3,.16,1.5),rgb('5a3a24'),em=.03))
    return np.concatenate(o)
def pencil(pos,s=1.,ang=0.):
    return place(np.concatenate([cap([0,.9,0],[0,4.6,0],.3,rgb('ffb53a'),.12),cap([0,4.7,0],[0,4.9,0],.31,rgb('c9d2e8'),.2),cap([0,5.1,0],[0,5.4,0],.3,rgb('ff7a90'),.15)]+[cap([0,.75-.15*i,0],[0,.65-.15*i,0],.26-.05*i,rgb('f0d0a0') if i<4 else rgb('2a2a3a'),.1) for i in range(5)]),pos,s,rot('z',ang))
@lru_cache(None)
def kitchen():
    """small kitchen seen from the front, about 5.4 wide: tiled wall, shelf of jars, cupboards, sink, stove with a steaming pot"""
    w=rgb('e9d9bd')*.75;wd=rgb('b5794a')*.85;st=rgb('c9d2e0')*.8;c=rgb('4f8f8c')*.8;o=[slab((0,.6,-1.1),(5.6,5.2,.12),w*.55)]
    for i in range(9):
        for j in range(4):o.append(slab((-2.44+i*.61,-.35+j*.42,-1.02),(.57,.38,.05),rgb('f3ead8')*(.62+.06*((i*3+j*5)%4)),gloss=.4))
    o+=[slab((0,-.78,-.1),(5.6,.18,2.0),wd,gloss=.3),slab((0,-1.85,-.15),(5.4,2.0,1.75),c*.8),slab((0,-2.92,-.2),(5.2,.2,1.6),c*.3)]
    for x in (-2.02,-.68,2.02):o+=[slab((x,-1.82,.74),(1.24,1.76,.06),c*1.15,gloss=.25),cap([x+.42,-1.35,.82],[x+.42,-1.75,.82],.045,st,.1)]
    o+=[slab((.68,-1.82,.75),(1.28,1.8,.08),st*.55,gloss=.5),slab((.68,-1.95,.81),(.98,.98,.04),rgb('ff9a3d')*.6,em=.45),slab((.68,-1.18,.82),(1.1,.09,.08),st)]
    o+=[sph([[.68+(k-1.5)*.26,-.98,.86] for k in range(4)],.065,rgb('2a2d3a'),.1),slab((.68,-.67,0),(1.3,.05,1.5),rgb('20232e'),gloss=.6)]
    pot=shapes.mesh([(shapes.hem(shapes.cone((.68,-.3,0),(.68,.2,0),.46,.47),-.62),rgb('d8483f'),.01),(shapes.ell((.68,.2,0),(.5,.1,.5)),st,.01),(shapes.ell((.68,.34,0),(.09,.08,.09)),rgb('2a2d3a'),.01)],.035,.06,None,.4)
    o+=[pot,cap([.12,.02,0],[1.24,.02,0],.055,rgb('2a2d3a'),.05)]
    o+=[slab((-1.35,-.68,.1),(1.5,.05,1.1),st,gloss=.6),slab((-1.35,-.655,.1),(1.25,.03,.85),st*.3),tube([[-1.35,-.6,-.6],[-1.35,.05,-.6],[-1.35,.2,-.45],[-1.35,.2,-.15],[-1.35,.05,-.05]],.06,st,.12)]
    o+=[slab((0,1.5,-.7),(5.0,.13,.75),wd)]
    for k,(x,q) in enumerate(zip((-2.1,-1.5,-.9,-.2,.5,1.2,1.9),('ffb03d','ff5fa8','38e08a','3ea6ff','9a6bff','ffd25e','ff7a4f'))):h=(.7,.55,.8,.6,.75,.5,.7)[k];o+=[cap([x,1.75,-.7],[x,1.55+h-.18,-.7],.2,rgb(q)*.8,.12),slab((x,1.62+h,-.7),(.32,.12,.32),wd*1.2)]
    return np.concatenate(o)
def steam(pos,u,s=1.):
    """puffs rising from the pot"""
    p=np.array(pos,float);return np.concatenate([glow(p+v3(.18*np.sin(q*7+i),q*1.6,.2)*s,(.18+.4*q)*s,rgb('dfe8ff'),.3*np.sin(np.pi*q)) for i in range(5) for q in [(u*.35+i/5)%1]])
def kitchen_at(pos,s,u,M=I3):return np.concatenate([place(kitchen(),pos,s,M),steam(np.array(pos)+M@v3(.68,.5,.1)*s,u,s)])
@lru_cache(None)
def food(kind):
    """fish, egg or beans, about 2.6 wide"""
    if kind=='fish':
        b=rgb('5fa8d8')
        def paint(p,n,col):
            k=np.clip(.5-p[:,1]*3,0,1)[:,None];col=col*(1-k)+rgb('e8eef5')*.85*k;sc=(np.sin(p[:,0]*22+np.sin(p[:,1]*22)*1.6)>.55)*(p[:,0]<.55)*(p[:,0]>-.95);return col*(1-.18*sc)[:,None]*(1-.35*np.exp(-((p[:,0]-.62-.5*p[:,1]**2)/.03)**2))[:,None]
        m=shapes.mesh([(shapes.ell((0,0,0),(1.25,.58,.32)),b,.01),(shapes.ell((-1.45,.3,0),(.38,.2,.07)),b*.9,.12),(shapes.ell((-1.45,-.3,0),(.38,.2,.07)),b*.9,.12),(shapes.ell((-.1,.6,0),(.5,.2,.06)),b*.9,.1),(shapes.ell((.1,-.5,.12),(.25,.16,.06)),b*.9,.08)],.035,.07,paint,.6)
        return np.concatenate([m,sph([.85,.14,.24],.1,WHITE,.3),sph([.88,.14,.32],.055,v3(.01,.01,.02),.0)])
    if kind=='egg':
        return np.concatenate([shapes.mesh([(shapes.ell((0,0,0),(1.2,.95,.14)),rgb('fbf7ee')*.95,.01),(shapes.ell((.75,.35,0),(.55,.5,.12)),rgb('fbf7ee')*.95,.2),(shapes.ell((-.7,-.4,0),(.6,.45,.12)),rgb('fbf7ee')*.95,.2)],.035,.12,None,.35),shapes.mesh([(shapes.ell((.05,.02,.12),(.45,.45,.3)),rgb('ffb01f'),.01)],.035,.2,None,.7)])
    o=[]
    for x,y,a in ((-.75,.25,.4),(.1,.5,-.5),(.8,.05,.9),(-.3,-.45,-.2),(.55,-.6,.3)):o.append(place(shapes.mesh([(shapes.cone((-.24,0,0),(0,.12,0),.25,.27),rgb('a83a34'),.01),(shapes.cone((0,.12,0),(.26,0,0),.27,.25),rgb('a83a34'),.1),(shapes.ell((0,-.14,.12),(.1,.05,.1)),rgb('f0d8c0'),.03)],.03,.07,None,.7),(x,y,0),1.15,rot('z',a)))
    return np.concatenate(o)
@lru_cache(None)
def bone():
    """long bone, upright, about 5 tall"""
    q=rgb('efe6d2');return shapes.mesh([(shapes.cone((0,-1.9,0),(0,1.9,0),.5,.5),q,.02)]+[(shapes.ell((sx*.45,sy*2.15,0),(.72,.66,.65)),q,.28) for sx in (-1,1) for sy in (-1,1)],.08,.06,None,.2)
@lru_cache(None)
def brain():
    """brain from the side, folded surface, about 3 wide"""
    q=rgb('e8a0a0')
    def fold(p):return np.sin(5.2*p[:,0]+2.6*np.sin(3.1*p[:,1]+1.3*p[:,2])+1.7*np.sin(2.3*p[:,2]))*np.cos(1.1*p[:,1]*3+1.9*np.sin(2.2*p[:,0]))
    def paint(p,n,col):k=np.clip((-.25-fold(p))/.5,0,1)*(p[:,1]>-.75);return col*(1-.5*k)[:,None]
    f0,lo,hi=shapes.ell((0,.1,0),(1.6,1.15,1.05));f=lambda p:f0(p)-.055*np.tanh(2.5*fold(p))
    return shapes.mesh([((f,lo-.1,hi+.1),q,.01),(shapes.ell((.55,-.55,0),(.85,.45,.75)),q*.96,.12),(shapes.ell((-1.0,-.85,0),(.62,.42,.6)),q*.82,.05),(shapes.cone((-.35,-.7,0),(-.5,-1.75,0),.3,.2),q*.9,.1)],.045,.07,paint,.35)
@lru_cache(None)
def _phone():
    q=rgb('a8232f');w=rgb('f0ead8');a=np.arange(10)*.52+.6
    b=shapes.mesh([(shapes.cone((-1.0,-.75,0),(1.0,-.75,0),.62,.62),q,.01),(shapes.cone((-.7,-.1,-.15),(.7,-.1,-.15),.5,.5),q,.5),(shapes.cone((-.75,.4,-.15),(-.75,.62,-.15),.16,.2),q,.1),(shapes.cone((.75,.4,-.15),(.75,.62,-.15),.16,.2),q,.1)],.05,.06,None,.6)
    return np.concatenate([b,cap([0,-.42,.42],[0,-.4,.52],.56,w*.9,.1),sph(np.stack([.38*np.cos(a),-.38+.38*np.sin(a),0*a+1.02],1),.085,rgb('2a2430'),.0),sph([0,-.38,1.03],.13,q,.1)])
@lru_cache(None)
def _handset():
    q=rgb('a8232f');return shapes.mesh([(shapes.cone((-1.25,0,0),(1.25,0,0),.2,.2),q,.01),(shapes.ell((-1.35,-.2,0),(.42,.36,.42)),q,.18),(shapes.ell((1.35,-.2,0),(.42,.36,.42)),q,.18)],.05,.06,None,.6)
def telephone(pos,u,s=1.):
    """desk telephone; the handset jumps while it rings"""
    r=(np.sin(u*2.2)>-.2);j=.06*np.sin(u*55)*r;o=[place(_phone(),(0,0,0)),place(_handset(),(j,1.0+.1*r*abs(np.sin(u*27)),-.1),1.,rot('z',.03*np.sin(u*48)*r))]
    for k in (1,2,3):
        for sx in (-1,1):a=np.linspace(-.5,.5,12);o.append(tube(np.stack([sx*(1.6+.45*k)*np.cos(a)+sx*.25,.9+(1.2+.35*k)*np.sin(a),0*a],1),.045,GOLD,.9*r*(.5+.5*np.sin(u*9-k))+.02))
    return place(np.concatenate(o),pos,s)
@lru_cache(None)
def liver():
    """organ with a large and a small lobe, a notch between them, and the gall bladder below"""
    q=rgb('a8402f')
    def paint(p,n,col):return col*(1-.25*np.exp(-((p[:,0]-.42-.12*p[:,1])/.05)**2)*(n[:,2]>0)*(p[:,1]<.75))[:,None]*(.94+.12*shapes._noise(p,3))[:,None]*(1-.3*np.clip(-n[:,1],0,1))[:,None]
    return shapes.mesh([(shapes.ell((-.75,.1,0),(1.35,1.0,.62)),q,.01),(shapes.ell((-1.15,-.4,0),(.85,.8,.5)),q,.3),(shapes.ell((.85,.42,0),(1.15,.55,.42)),q*1.12,.16),(shapes.ell((1.65,.6,0),(.55,.3,.28)),q*1.12,.2),(shapes.ell((-.25,-.85,.25),(.2,.36,.2)),rgb('7fae4a'),.05)],.045,.08,paint,.45)
@lru_cache(None)
def eyeball():
    """eye turned a little to one side, 1 unit in radius"""
    def paint(p,n,col):
        d=np.arccos(np.clip(n@v3(0,0,1),-1,1));q=np.arctan2(n[:,1],n[:,0]);ir=rgb('3f8fc4')*(.75+.35*np.sin(q*26)*.5+.25*(d>.3))[:,None]
        k=np.clip((.52-d)/.04,0,1)[:,None];col=col*(1-k)+ir*k;k=np.clip((.2-d)/.03,0,1)[:,None];col=col*(1-k)+.005*k;k=np.exp(-((d-.53)/.05)**2)[:,None]*.6;return col*(1-k)+rgb('1d3a5a')*k
    return np.concatenate([shapes.mesh([(shapes.ell((0,0,0),(1,1,1)),rgb('f6f1ee')*.9,.01)],.045,.08,paint,.7),sph([.28,.32,.9],.09,WHITE,1.0),cap([0,0,-.9],[-.1,-.1,-1.7],.24,rgb('e8a08a'),.05)])
@lru_cache(None)
def muscle_cell():
    """long striped fibre with several nuclei"""
    q=rgb('e0506a')
    def paint(p,n,col):return col*(.78+.32*(np.sin(p[:,0]*13)>0))[:,None]
    f=shapes.mesh([(shapes.cone((-2.6,0,0),(2.6,0,0),.62,.62),q,.01),(shapes.cone((-3.1,0,0),(3.1,0,0),.34,.34),q*.9,.3)],.045,.07,paint,.3)
    return np.concatenate([f]+[place(shapes.mesh([(shapes.ell((0,0,0),(.32,.17,.16)),rgb('8a5cf0'),.01)],.04,.15,None,.4),(x,y,z)) for x,y,z in ((-1.7,.3,.5),(-.1,-.2,.58),(1.5,.25,.52))])
# ---------- drawing a frame ----------
_txt={}
def timg(text,size,color,weight='Bold',flat=False,limit=1780):
    key=(text,size,color,weight,flat)
    if key not in _txt:
        s=size
        while F(s,weight).getlength(text)>limit:s-=1
        if len(_txt)>600:_txt.clear()
        f=F(s,weight);l,_,r,_=f.getbbox(text,anchor='ls');w=int(r-l)+24;h=int(s*1.45);im=Image.new('RGBA',(w,h),(0,0,0,0))
        ImageDraw.Draw(im).text((w/2,h*.72),text,font=f,fill=color+(255,),anchor='ms',stroke_width=0 if flat else max(2,s//18),stroke_fill=(0,0,0,170));_txt[key]=im
    return _txt[key]
def capt(img,s,al=1.):
    lines=balanced(s)
    for j,l in enumerate(lines):paste(img,textimg(l,44,WHT,True),W/2,1022-(len(lines)-1-j)*66,al)
def at(t):
    i=next((j for j,s in enumerate(TL) if t<s['start']+s['dur']),len(TL)-1);return TL[i],t-TL[i]['start']
def draw(S,proc,t):
    sc,u=at(t);d=sc['dur'];P,eye,tg,fov,focus,ap,bg,bloom,fog,lab=S[sc['name']](u,d,t,Cues(sc['cues']))
    hd=header(eye,tg,fov,focus,ap,bg,bloom,fog,len(P))
    proc.stdin.write(hd.tobytes()+np.ascontiguousarray(P,np.float32).tobytes());proc.stdin.flush()
    img=Image.frombuffer('RGB',(W,H),proc.stdout.read(W*H*3)).convert('RGBA')
    for q in lab:
        if q[0]=='#':
            if q[3]>.01:_clip(img,q[1],*q[2],q[3])
        elif q[4]>.01:_clip(img,timg(q[0],q[2],q[3],*q[5:]),*q[1],float(q[4]))
    for t0,dur,s in sc['cues']:
        if t0<=u<t0+dur+.25:capt(img,s)
    f=max(0,min(1,max(1-u/.4,1-(d-u)/.4)));img=img.convert('RGB')
    if f>0:img=Image.blend(img,Image.new('RGB',(W,H),(2,3,10)),float(f))
    return img
def _clip(img,im,cx,cy,al):
    x,y=int(cx-im.width/2),int(cy-im.height/2);x0,y0=max(0,-x),max(0,-y);x1,y1=min(im.width,W-x),min(im.height,H-y)
    if x1<=x0 or y1<=y0:return
    if (x0,y0,x1,y1)!=(0,0,im.width,im.height):im=im.crop((x0,y0,x1,y1));x+=x0;y+=y0
    if al<1:im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:int(v*al)))
    img.alpha_composite(im,(x,y))
CHUNK=300
def chunks():
    o=[];only=os.environ.get('SCENES','').split()
    for s in TL:
        if only and s['name'] not in only:continue
        n=round(s['dur']*30)
        for j,a in enumerate(range(0,n,CHUNK)):o.append((f"seg_{s['name']}_{j:02d}.mp4",s['start'],a,min(n,a+CHUNK)))
    return o
def check(S,only=()):
    """text that collides, leaves the frame, or runs into the captions"""
    bad=0
    for s in TL:
        if only and s['name'] not in only:continue
        seen=set();c=Cues(s['cues'])
        for u in np.arange(.5,s['dur']-.4,.5):
            sent=next((q[2] for q in s['cues'] if q[0]<=u<q[0]+q[1]+.25),None);b=[]
            for q in S[s['name']](u,s['dur'],s['start']+u,c)[-1]:
                if q[0]=='#' or q[4]<.25:continue
                im=timg(q[0],q[2],q[3],*q[5:]);x,y=q[1];w,h=im.width/2-10,q[2]*im.height/(q[2]*1.45)*.42;b.append((x-w,y-h,x+w,y+h,q[0]))
            if sent:
                ln=balanced(sent);m=max(F(44,'SemiBold').getlength(l) for l in ln)/2+24;b.append((W/2-m,1022-(len(ln)-1)*66-34,W/2+m,1056,'[caption]'))
            for i,p in enumerate(b):
                if p[4]!='[caption]' and (p[0]<12 or p[1]<8 or p[2]>W-12 or p[3]>H-8):seen.add((p[4],'outside the frame'))
                for q in b[i+1:]:
                    if p[0]<q[2] and q[0]<p[2] and p[1]<q[3] and q[1]<p[3]:seen.add((p[4],q[4]))
        for a in sorted(seen):print('TEXT',s['name'],'|',a[0],'|',a[1]);bad+=1
    print('text check:',bad,'problems');return bad
def main(S):
    miss=[s['name'] for s in TL if s['name'] not in S];assert not miss,f'no scene function for {miss}'
    mode=sys.argv[1];arg=sys.argv[2:]
    if mode=='check':sys.exit(check(S,arg)>0)
    proc=start()
    if mode=='stills':
        os.makedirs('st',exist_ok=True)
        for s in TL:
            if arg and s['name'] not in arg:continue
            for j,q in enumerate(s['cues']):draw(S,proc,s['start']+min(q[0]+q[1]*.9,s['dur']-.5)).resize((640,360)).save(f"st/{s['name']}_{j:02d}.jpg")
            print(s['name'],flush=True)
    else:
        wk,nw=int(arg[0]),int(arg[1])
        for idx,(f,st,a,b) in enumerate(chunks()):
            if idx%nw!=wk or os.path.exists(f):continue
            t1=time.time()
            ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-framerate','30','-i','-','-c:v','libx264','-crf','21','-preset','veryfast','-pix_fmt','yuv420p','-threads','1','tmp_'+f],stdin=subprocess.PIPE)
            for k in range(a,b):ff.stdin.write(draw(S,proc,st+k/30).tobytes())
            ff.stdin.close()
            if ff.wait()==0:os.rename('tmp_'+f,f);print('done',f,round(time.time()-t1),flush=True)
