"""Smoothly blended solids (hand, people) turned into triangle meshes for the renderer."""
import numpy as np
from functools import lru_cache
from skimage.measure import marching_cubes
def rgb(h): return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])**1.6
v=lambda *a: np.array(a,np.float32)

def cone(a,b,r1,r2):
    a,b=v(*a),v(*b);ab=b-a
    def f(p):
        h=np.clip(((p-a)@ab)/(ab@ab),0,1)
        return np.linalg.norm(p-a-h[:,None]*ab,axis=1)-(r1+(r2-r1)*h)
    return f,np.minimum(a-r1,b-r2),np.maximum(a+r1,b+r2)
def ell(c,r):
    c,r=v(*c),v(*r)
    def f(p):
        q=(p-c)/r;k0=np.linalg.norm(q,axis=1);k1=np.linalg.norm(q/r,axis=1)
        return k0*(k0-1)/(k1+1e-9)
    return f,c-r,c+r

def hem(shape,y0):
    f,lo,hi=shape
    return (lambda p:np.maximum(f(p),y0-p[:,1])),lo,hi

def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)

def mesh(parts,h,em=.04,paint=None,gloss=.18,edge=None):
    """parts: list of (shape, colour, blend); edge: width over which neighbouring colours mix. Returns renderer records, three per triangle."""
    lo=np.min([s[1] for s,_,_ in parts],0)-4*h;hi=np.max([s[2] for s,_,_ in parts],0)+4*h
    ax=[np.arange(lo[i],hi[i]+h,h,dtype=np.float32) for i in range(3)]
    G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    def sdf(p):
        d=None
        for (f,_,_),_,k in parts:
            e=f(p);d=e if d is None else smin(d,e,max(k,1e-4))
        return d
    D=np.concatenate([sdf(G[i:i+200000]) for i in range(0,len(G),200000)]).reshape([len(a) for a in ax])
    verts,faces,_,_=marching_cubes(D,0.0,spacing=(h,h,h));verts=(verts+lo).astype(np.float32)
    e=h*.5
    nrm=np.stack([sdf(verts+v(*o)*e)-sdf(verts-v(*o)*e) for o in ((1,0,0),(0,1,0),(0,0,1))],1)
    nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)+1e-9
    ds=np.stack([s[0](verts) for s,_,_ in parts],1)
    w=np.exp(-np.maximum(ds-ds.min(1,keepdims=True),0)/(edge or h*.6));w/=w.sum(1,keepdims=True)
    col=w@np.array([c for _,c,_ in parts])
    if paint is not None: col=paint(verts,nrm,col)
    idx=faces.reshape(-1);P=np.zeros((len(idx),13),np.float32)
    P[:,0]=5;P[:,1:4]=verts[idx];P[:,4:7]=nrm[idx];P[:,8:11]=col[idx];P[:,11]=em;P[:,12]=gloss
    return P

def _noise(p,s):
    q=p*s;i=np.floor(q);f=q-i;f=f*f*(3-2*f)
    def hs(o):
        n=(i+o)@np.array([127.1,311.7,74.7]);return np.modf(np.abs(np.sin(n)*43758.5453))[0]
    out=0
    for c in range(8):
        o=np.array([c&1,(c>>1)&1,(c>>2)&1]);out=out+hs(o)*np.prod(np.where(o,f,1-f),axis=1)
    return out

# ---------- hand, back view ----------
@lru_cache(None)
def hand():
    skin,nail=rgb('dc9a78'),rgb('eeb3ad')
    parts=[(cone((.05,-6.6,0),(0,-3.0,0),1.22,1.0),skin,.01),
           (cone((-.45,-3.0,0),(-.95,-.15,0),.8,.52),skin,.7),(cone((0,-3.0,0),(-.3,0,0),.8,.52),skin,.7),
           (cone((.3,-3.0,0),(.4,-.05,0),.8,.5),skin,.7),(cone((.6,-3.0,0),(1.05,-.45,0),.75,.45),skin,.7)]
    fingers=[((-.95,-.15),(-.12,1.0),(1.15,.82,.68),.42),((-.3,0),(-.03,1.0),(1.35,.98,.74),.43),
             ((.4,-.05),(.07,1.0),(1.25,.92,.72),.41),((1.05,-.45),(.19,1.0),(.95,.68,.64),.35)]
    nails=[];creases=[]
    def digit(base,d,lens,r,blend):
        d=np.array(d)/np.hypot(*d);pt=np.array([base[0],base[1],0.])
        parts.append((ell(pt+[0,0,.16],(r*1.02,r*.95,r*.85)),skin,.3))
        for j,l in enumerate(lens):
            a=pt.copy();b=a+np.array([d[0]*l,d[1]*l,-.04*j]);r1=r*(1-.12*j);r2=r*(1-.12*(j+1))
            parts.append((cone(a,b,r1*.98,r2*.98),skin,blend if j==0 else .08))
            if j: parts.append((ell(a+[0,0,.02],(r1*.94,r1*.7,r1*.9)),skin,.25));creases.append((a.copy(),d,r1))
            pt=b
        c=pt-np.array([d[0],d[1],0])*r*.62+[0,0,r*.55]
        nails.append((c,d,r*.6,r*.82))
    for base,d,lens,r in fingers: digit(base,d,lens,r,.16)
    digit((-.85,-2.55),(-.68,.74),(1.55,1.05,.82),.56,.55)
    def paint(p,n,col):
        col=col*(.9+.2*_noise(p,3.1))[:,None]*(.95+.1*_noise(p,11))[:,None]
        for a,d,r in creases:
            q=p-a;along=q[:,0]*d[0]+q[:,1]*d[1];across=-q[:,0]*d[1]+q[:,1]*d[0]
            for off in (-.09,.07):
                line=np.exp(-((along-off-.25*across**2)/.022)**2)*(np.abs(across)<r*.75)*(n[:,2]>.4)
                col=col*(1-.3*line)[:,None]
        for c,d,rx,ry in nails:
            q=p-c;along=q[:,0]*d[0]+q[:,1]*d[1];across=-q[:,0]*d[1]+q[:,1]*d[0]
            e=np.sqrt((across/rx)**2+(along/ry)**2);m=np.clip((1.06-e)/.08,0,1)*(n[:,2]>.35)
            tone=np.where((along>ry*.62)[:,None],rgb('f6e3da'),nail)
            col=col*(1-m[:,None])+tone*m[:,None]
            col=col*(1-.28*np.exp(-((e-1.1)/.08)**2)*(n[:,2]>.35))[:,None]
        return col
    return mesh(parts,.055,.05,paint,.16)

# ---------- skin surface and the flat dead cells on top of it ----------
def _sheet(w,hgt,step,spacing,seed,wob=1.):
    from scipy.spatial import cKDTree
    rng=np.random.default_rng(seed)
    gx,gy=np.meshgrid(np.arange(-w/2,w/2,spacing),np.arange(-hgt/2,hgt/2,spacing*.87));gx[::2]+=spacing/2
    pts=np.stack([gx.ravel(),gy.ravel()],1)+rng.normal(0,spacing*.17*(.5+.5*wob),(gx.size,2))
    x,y=np.meshgrid(np.arange(-w/2,w/2,step),np.arange(-hgt/2,hgt/2,step));xy=np.stack([x.ravel(),y.ravel()],1).astype(np.float32)
    warp=np.stack([_noise(np.c_[xy,xy[:,0]*0],2.3),_noise(np.c_[xy,xy[:,0]*0+5],2.3)],1)-.5
    d,i=cKDTree(pts).query(xy+warp*spacing*.2*wob,2)
    return xy,x.shape,d[:,1]-d[:,0],i[:,0],rng.random(len(pts)),pts

def _grid(xy,shape,z,col,gloss,em=.02):
    P3=np.c_[xy,z].astype(np.float32);g=z.reshape(shape);step=xy[1,0]-xy[0,0]
    dy,dx=np.gradient(g,step);n=np.stack([-dx,-dy,np.ones_like(g)],-1).reshape(-1,3);n/=np.linalg.norm(n,axis=1,keepdims=True)
    I=np.arange(z.size).reshape(shape);a,b,c,d=I[:-1,:-1],I[:-1,1:],I[1:,:-1],I[1:,1:]
    tri=np.concatenate([np.stack([a,b,d],-1).reshape(-1,3),np.stack([a,d,c],-1).reshape(-1,3)])
    R=np.zeros((len(z),13),np.float32);R[:,0]=5;R[:,1:4]=P3;R[:,4:7]=n;R[:,8:11]=col;R[:,11]=em;R[:,12]=gloss
    return R,tri

@lru_cache(None)
def skin_patch():
    xy,shape,edge,cell,shade,_=_sheet(42,30,.06,.85,3)
    p3=np.c_[xy,xy[:,0]*0]
    crease=np.exp(-(edge/.13)**2);fine=_noise(p3,7);broad=_noise(p3,.45)
    z=.07*np.minimum(edge,.6)-.11*crease+.035*fine+.35*broad
    col=rgb('e2a686')[None]*(.92+.14*broad+.07*_noise(p3,3))[:,None]*(1-.2*crease)[:,None]
    pore=(_noise(p3,4.3)>.78)&(edge>.3);col[pore]*=.84;z[pore]-=.05
    R,tri=_grid(xy,shape,z,col,.22)
    return R[tri.ravel()]

@lru_cache(None)
def _flakes():
    xy,shape,edge,cell,shade,pts=_sheet(34,22,.06,2.3,11,.35)
    p3=np.c_[xy,xy[:,0]*0]
    z=.3*(1-(1-np.clip(edge/.7,0,1))**2)+.04*_noise(p3,1.2)+.22*shade[cell]
    col=rgb('f3b897')[None]*(.9+.14*shade[cell]+.04*_noise(p3,3))[:,None]
    g=np.exp(-(edge/.16)**2)[:,None];col=col*(1-g)+rgb('b86a58')*g
    R,tri=_grid(xy,shape,z,col,.12,.07)
    c=cell[tri];keep=(c[:,0]==c[:,1])&(c[:,1]==c[:,2])
    tri=tri[keep];ids=cell[tri[:,0]]
    return R[tri.ravel()],np.repeat(ids,3),pts,shade

def dead_cells(peel=0.0,z0=2.6):
    """Flat cells with no nuclei. peel 0..1 lifts them apart to show the layer below."""
    R,ids,pts,shade=_flakes();R=R.copy();R[:,3]+=z0
    if peel>0:
        k=np.clip(peel*1.6-shade[ids]*.6,0,1);c=pts[ids]
        R[:,1:3]+=c*(k**2*1.7)[:,None];R[:,3]+=k**2*14
    if peel<=.02:  # skin colour behind the hairline gaps, until the cells lift apart
        q=np.array([[-17,-11,z0-.05],[17,-11,z0-.05],[17,11,z0-.05],[-17,-11,z0-.05],[17,11,z0-.05],[-17,11,z0-.05]]);B=np.zeros((6,13),np.float32);B[:,0]=5;B[:,1:4]=q;B[:,6]=1;B[:,8:11]=rgb('b86a58');B[:,11]=.05;R=np.concatenate([R,B])
    return R
