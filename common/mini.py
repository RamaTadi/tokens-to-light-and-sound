"""Building blocks for the handmade miniature: rounded blocks, turned (lathe) pieces, swept strips, yarn and stitches."""
import numpy as np
from film import rgb,prim,sph,cap,xf,rot,mat
I3=np.eye(3)
def unit(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def V(*a): return np.array(a,float)
def records(verts,nrm,col,em=.03,gloss=.15):
    P=np.zeros((len(verts),13),np.float32);P[:,0]=5;P[:,1:4]=verts;P[:,4:7]=nrm;P[:,8:11]=col;P[:,11]=em;P[:,12]=gloss;return P
# ---- a rounded block: 44 triangles, many at once ----
def _template():
    idx={};S=[];N=[]
    for sx in (-1,1):
        for sy in (-1,1):
            for sz in (-1,1):
                for k in range(3):
                    s=(sx,sy,sz);idx[s,k]=len(S);S.append(s);n=[0,0,0];n[k]=s[k];N.append(n)
    T=[]
    quad=lambda a,b,c,d:T.extend([a,b,c,a,c,d])
    def sg(k,v,i,a,j,b):
        s=[0,0,0];s[k]=v;s[i]=a;s[j]=b;return tuple(s)
    for k in range(3):
        i,j=(k+1)%3,(k+2)%3
        for v in (-1,1):quad(*[idx[sg(k,v,i,a,j,b),k] for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))])
        for a in (-1,1):          # bevel strips running along axis k
            for b in (-1,1):
                s0=sg(k,-1,i,a,j,b);s1=sg(k,1,i,a,j,b);quad(idx[s0,i],idx[s1,i],idx[s1,j],idx[s0,j])
    for s in {k[0] for k in idx}:T.extend([idx[s,0],idx[s,1],idx[s,2]])
    T=np.array(T);return np.array(S,float)[T],np.array(N,float)[T]
_S,_N=_template()
def blocks(C,S,col,r=.05,M=None,em=.03,gloss=.15):
    """rounded boxes: centres (n,3), sizes (n,3), colours (n,3), turns (n,3,3) or one (3,3)"""
    C=np.atleast_2d(C).astype(float);n=len(C);S=np.broadcast_to(np.atleast_2d(S),(n,3)).astype(float);col=np.broadcast_to(np.atleast_2d(col),(n,3))
    M=np.broadcast_to(I3 if M is None else M,(n,3,3));rr=np.minimum(r,S.min(1)*.45)[:,None,None]
    verts=_S[None]*(S[:,None,:]/2-rr)+_N[None]*rr
    verts=np.einsum('nij,nkj->nki',M,verts)+C[:,None];nr=np.einsum('nij,kj->nki',M,_N)
    m=verts.shape[1];return records(verts.reshape(-1,3),nr.reshape(-1,3),np.repeat(col,m,0),em,gloss)
# ---- grids ----
def grid(X,col,em=.03,gloss=.1,n=None,closed=False):
    """smooth sheet from (m,k,3) points; normals from the grid (pass n to give your own); closed wraps the second axis"""
    X=np.asarray(X,float)
    if closed: X=np.concatenate([X,X[:,:1]],1)
    if n is None:
        du=np.gradient(X,axis=1);dv=np.gradient(X,axis=0)
        if closed:
            du[:,0]=du[:,-1]=(X[:,1]-X[:,-2])/2
        n=unit(np.cross(du,dv))
    elif closed: n=np.concatenate([n,n[:,:1]],1)
    C=np.broadcast_to(col,X.shape) if np.ndim(col)<3 else (np.concatenate([col,col[:,:1]],1) if closed else col)
    f=lambda Q:np.stack([Q[:-1,:-1],Q[:-1,1:],Q[1:,1:],Q[:-1,:-1],Q[1:,1:],Q[1:,:-1]],2).reshape(-1,3)
    return records(f(X),f(np.broadcast_to(n,X.shape)),f(C),em,gloss)
def lathe(profile,col,c=(0,0,0),n=40,M=I3,em=.03,gloss=.2,a0=0,a1=2*np.pi,wob=None):
    """turned piece about the y axis; profile: list of (radius, height) from bottom to top; wob(angle) scales the radius"""
    pr=np.array(profile,float);a=np.linspace(a0,a1,n);w=np.ones_like(a) if wob is None else wob(a)
    X=np.stack([pr[:,0,None]*(np.cos(a)*w)[None],np.broadcast_to(pr[:,1,None],(len(pr),n)),pr[:,0,None]*(np.sin(a)*w)[None]],-1)
    t=unit(np.gradient(pr,axis=0));nr=np.stack([t[:,1,None]*np.cos(a)[None],np.broadcast_to(-t[:,0,None],(len(pr),n)),t[:,1,None]*np.sin(a)[None]],-1)
    X=X@M.T+np.array(c,float);nr=nr@M.T
    if np.ndim(col)==2: col=np.broadcast_to(col[:,None],X.shape)
    return grid(X,col,em,gloss,unit(nr))
def torus(c,R,r,col,M=I3,n=64,k=10,a0=0,a1=2*np.pi,em=.03,gloss=.2,wob=None):
    """ring in the xy plane"""
    a=np.linspace(a0,a1,n);b=np.linspace(0,2*np.pi,k)[:,None];w=np.ones_like(a) if wob is None else wob(a)
    nr=np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)*np.ones_like(a)],-1)
    X=np.stack([R*w*np.cos(a),R*w*np.sin(a),0*a],-1)[None]+r*nr
    return grid(X@M.T+np.array(c,float),col,em,gloss,nr@M.T)
def sweep(path,rx,ry,col,up=(0,0,1),k=14,em=.03,gloss=.15,caps=True):
    """flat or round strip along a path with an oval cross-section: rx across, ry along `up`; rounded ends"""
    P=np.asarray(path,float);T=unit(np.gradient(P,axis=0));up=np.array(up,float)
    A=unit(np.cross(T,up));B=np.cross(A,T);n=len(P);rx=np.broadcast_to(rx,(n,)).astype(float);ry=np.broadcast_to(ry,(n,)).astype(float)
    if caps:
        th=np.linspace(np.pi/2,0,5)[:-1]
        def end(i,sg):
            r=min(rx[i],ry[i]);return [(P[i]+sg*T[i]*r*np.sin(t),rx[i]*max(np.cos(t),.02),ry[i]*max(np.cos(t),.02),A[i],B[i],T[i]*sg,t) for t in th]
        rows=end(0,-1)+[(P[i],rx[i],ry[i],A[i],B[i],T[i],0) for i in range(n)]+end(n-1,1)[::-1]
    else: rows=[(P[i],rx[i],ry[i],A[i],B[i],T[i],0) for i in range(n)]
    b=np.linspace(0,2*np.pi,k)
    X=np.array([p+np.outer(np.cos(b)*a_,A_)+np.outer(np.sin(b)*b_,B_) for p,a_,b_,A_,B_,_,_ in rows])
    N=np.array([unit(np.outer(np.cos(b)/a_,A_)+np.outer(np.sin(b)/b_,B_))*np.cos(t)+d*np.sin(t) for _,a_,b_,A_,B_,d,t in rows])
    c=col
    if np.ndim(col)==2: c=np.array(col)[:,None]*np.ones((1,k,1))
    return grid(X,c,em,gloss,unit(N))
def stitches(path,col,length=.16,gap=.12,r=.022,lift=(0,0,0),em=.05):
    """running stitch along a path"""
    P=np.asarray(path,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];q=np.arange(0,s[-1]-length,length+gap)
    at=lambda x:np.stack([np.interp(x,s,P[:,i]) for i in range(3)],1)+np.array(lift,float)
    return cap(at(q),at(q+length),r,col,em)
def twist(path,r,col1,col2,pitch,spin=0.,thick=None,em=.06):
    """two-ply yarn twisted the same way as DNA (right-handed)"""
    P=np.asarray(path,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=int(s[-1]/(pitch/10))+2;q=np.linspace(0,s[-1],n)
    P=np.stack([np.interp(q,s,P[:,i]) for i in range(3)],1);T=unit(np.gradient(P,axis=0))
    N=np.zeros_like(P);v=unit(np.cross(T[0],[.3,.5,.8]))
    for i in range(n):v=unit(v-T[i]*(v@T[i]));N[i]=v
    B=np.cross(T,N);a=q/pitch*2*np.pi+spin;o=[]
    for ph,c in ((0,col1),(np.pi,col2)):
        Q=P+r*(np.cos(a+ph)[:,None]*N+np.sin(a+ph)[:,None]*B);o.append(cap(Q[:-1],Q[1:],thick or r*.95,c,em))
    return np.concatenate(o)
def helix(c,R,h,turns,spin,cols,rail,pairs_per_turn=10,rr=.24,em=.3):
    """right-handed double helix standing on the y axis, built like a bead-and-dowel model"""
    c=np.array(c,float);n=int(turns*40);t=np.linspace(0,turns*2*np.pi,n)+spin;y=np.linspace(0,h,n)
    pt=lambda a,y_:c+np.stack([R*np.sin(a),y_,R*np.cos(a)],-1)
    o=[]
    for ph in (0,2.5):
        P=pt(t+ph,y);o.append(cap(P[:-1],P[1:],rr,rail,em*.45))
        a_=np.linspace(0,1,n*4);Q=pt(np.interp(a_,np.linspace(0,1,n),t)+ph,a_*h);T=unit(np.gradient(Q,axis=0));N=unit(np.cross(T,[0,1.,0]));B=np.cross(T,N);w=a_*turns*13*2*np.pi
        Q=Q+(N*np.cos(w)[:,None]+B*np.sin(w)[:,None])*rr*1.02;o.append(cap(Q[:-1],Q[1:],rr*.11,rgb('c8953c'),.2))
    m=int(turns*pairs_per_turn);PAIR=((0,1),(2,3),(1,0),(3,2));rng=np.random.default_rng(8)
    for i in range(m):
        k=(i+.5)/m;a=k*turns*2*np.pi+spin;y_=k*h;A=pt(a,y_);B=pt(a+2.5,y_);M=(A+B)/2;x,z=PAIR[rng.integers(4)]
        o+=[cap(A+(M-A)*.1,M+(A-M)*.06,rr*.62,cols[x],em),cap(B+(M-B)*.1,M+(B-M)*.06,rr*.62,cols[z],em)]
        o+=[sph(A,rr*1.28,rail*1.05,em*.45),sph(B,rr*1.28,rail*1.05,em*.45)]
    return np.concatenate(o)
def fuzz(P,n,length,r,col_jit=.25,seed=1,em=.05):
    """short fibres standing on a mesh, so that felt and wool have a soft outline"""
    rng=np.random.default_rng(seed);T=P[P[:,0]==5].reshape(-1,3,13)
    a=np.linalg.norm(np.cross(T[:,1,1:4]-T[:,0,1:4],T[:,2,1:4]-T[:,0,1:4]),axis=1);i=rng.choice(len(T),n,p=a/a.sum())
    w=rng.dirichlet((1,1,1),n)[:,:,None];v=(T[i,:,1:4]*w).sum(1);nr=unit((T[i,:,4:7]*w).sum(1));c=(T[i,:,8:11]*w).sum(1)*(1+col_jit*(rng.random((n,1))-.3))
    d=unit(nr*.6+rng.standard_normal((n,3))*.7);d*=np.where((d*nr).sum(1,keepdims=True)<0,-1,1)
    out=cap(v,v+d*length*(.5+rng.random((n,1))),r,(1,1,1),em);out[:,8:11]=c;return out
