# Engraver: traces evenly spaced, curvature-aligned pen strokes over the real meshes. Output data/<part>.stk.bin
import numpy as np, json, sys, time
from numba import njit
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
import os
K='../work/parts/'; OUT='../work/ink/'; os.makedirs(OUT,exist_ok=True)
M=json.load(open(K+'meta.json')) if os.path.exists(K+'meta.json') else None
def load(n):
    if n.startswith('prop:'):
        z=np.load(f'../work/props/{n[5:]}.npz'); return z['p'].astype(float),z['n'].astype(float),z['f'].astype(int),z['ao'].astype(float),z
    b=open(K+n+'.bin','rb').read(); L=M['parts'][n]['layout']; o={k:np.frombuffer(b,np.uint32 if k=='index' else np.float32,c,a).copy() for k,(a,c) in L.items() if k!='masks'}
    p=o['position'].reshape(-1,3); r=o['normal'].reshape(-1,3); r=r/(np.linalg.norm(r,axis=1,keepdims=True)+1e-9)
    return p.astype(float),r.astype(float),o['index'].reshape(-1,3).astype(int),o['ao'].astype(float),o
def graph(p,f):
    e=np.unique(np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1),axis=0); e=np.r_[e,e[:,::-1]]
    G=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(p),)*2).tocsr(); return e,G
nz_=lambda v:v/np.linalg.norm(v)
def frames(p,n,f,pre=3,it=26,glob=.55):
    e,G=graph(p,f); deg=np.maximum(np.asarray(G.sum(1)).ravel(),1)
    avg=lambda X:(X+np.stack([G@X[:,i] for i in range(X.shape[1])],1))/(deg[:,None]+1)
    ps=p.copy(); ns=n.copy()
    for _ in range(pre): ps=avg(ps); ns=avg(ns)
    ns/=np.linalg.norm(ns,axis=1,keepdims=True)+1e-9
    i,j=e.T; d=ps[j]-ps[i]; L2=(d*d).sum(1)+1e-12; k=2*(ns[i]*d).sum(1)/L2
    t=d-(d*ns[i]).sum(1,keepdims=True)*ns[i]; t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9
    T=np.zeros((len(p),3,3)); np.add.at(T,i,k[:,None,None]*t[:,:,None]*t[:,None,:]/deg[i][:,None,None])
    a=np.cross(ns,np.where(np.abs(ns[:,:1])<.8,[[1.,0,0]],[[0,1.,0]])); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(ns,a)
    def eig(T):
        A=np.einsum('ni,nij,nj->n',a,T,a);B=np.einsum('ni,nij,nj->n',b,T,b);C=np.einsum('ni,nij,nj->n',a,T,b)
        th=.5*np.arctan2(2*C,A-B); r=np.hypot((A-B)/2,C); m=(A+B)/2
        d1=np.cos(th)[:,None]*a+np.sin(th)[:,None]*b; return m+r,m-r,d1,np.cross(ns,d1)
    k1,k2,d1,d2=eig(T)
    flip=np.abs(k2)>np.abs(k1); dm=np.where(flip[:,None],d2,d1); w=np.abs(np.abs(k1)-np.abs(k2))
    g=np.cross(ns,nz_(np.array([.35,.25,1.]))); g-=0; gl=np.linalg.norm(g,axis=1,keepdims=True); g=g/(gl+1e-9); w=np.minimum(w,np.quantile(w,.9)); ep=glob*np.median(w)*gl.ravel()**2
    D=(w[:,None,None]*dm[:,:,None]*dm[:,None,:]+ep[:,None,None]*g[:,:,None]*g[:,None,:]).reshape(-1,9)
    for _ in range(it): D=avg(D)
    _,_,across,along=eig(D.reshape(-1,3,3)); mean=(k1+k2)/2
    return ns,across,along,mean
def trace(p,n,dirv,tree,seed,sn,L,h,rs):
    """march both ways along dirv; returns (N,K,3) pts, normals"""
    def q(x,nn):
        d,j=tree.query(x,k=5); w=1/(d+.02)**2; w=w*((n[j]*nn[:,None]).sum(2)>.15); w+=1e-9; w/=w.sum(1,keepdims=True)
        m=(n[j]*w[...,None]).sum(1); m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-9
        dd=dirv[j]; s=np.sign((dd*dd[:,:1]).sum(2,keepdims=True)); v=(dd*s*w[...,None]).sum(1)
        c=(p[j]*w[...,None]).sum(1); x=x-((x-c)*m).sum(1,keepdims=True)*m; v-=(v*m).sum(1,keepdims=True)*m; v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-9
        return x,m,v
    x0,n0,v0=q(seed,sn); out=[];
    half=int(round(L/h/2))
    for sg in (-1,1):
        x,nn,v=x0,n0,v0*sg; P=[];
        for _ in range(half):
            y,m,w=q(x+v*h,nn); w*=np.sign((w*v).sum(1,keepdims=True)+1e-12)
            turn=(w*v).sum(1)<.5; w[turn]=v[turn]; x,nn,v=y,m,w; P.append((x,nn))
        out.append(P)
    A=out[0][::-1]+[(x0,n0)]+out[1]
    return np.stack([a[0] for a in A],1),np.stack([a[1] for a in A],1)
@njit(cache=True)
def greedy(P,N,spac,minrun,H=1<<20,cap=4000000):
    n,k,_=P.shape; a=np.full(n,-1,np.int32);b=np.zeros(n,np.int32);lv=np.zeros(n,np.int32)
    cs=spac[0]; head=np.full(H,-1,np.int32); nxt=np.full(cap,-1,np.int32); qi=np.zeros(cap,np.int32); qj=np.zeros(cap,np.int32); nq=0
    cs=spac[len(spac)-1]*2
    def h(x,y,z): return ((x*73856093)^(y*19349663)^(z*83492791))&(H-1)
    for l in range(len(spac)):
        D=spac[l]; R=int(np.ceil(D/cs)); D2=D*D
        for i in range(n):
            if a[i]>=0: continue
            bs=0;bl=0;cst=0;cl=0
            for j in range(k):
                x,y,z=P[i,j]; cx=int(np.floor(x/cs));cy=int(np.floor(y/cs));cz=int(np.floor(z/cs)); free=True
                for ix in range(cx-R,cx+R+1):
                    for iy in range(cy-R,cy+R+1):
                        for iz in range(cz-R,cz+R+1):
                            q=head[h(ix,iy,iz)]
                            while q>=0:
                                u=qi[q];v=qj[q]
                                if (P[u,v,0]-x)**2+(P[u,v,1]-y)**2+(P[u,v,2]-z)**2<D2 and N[u,v,0]*N[i,j,0]+N[u,v,1]*N[i,j,1]+N[u,v,2]*N[i,j,2]>.4: free=False;break
                                q=nxt[q]
                            if not free:break
                        if not free:break
                    if not free:break
                if free:
                    if cl==0: cst=j
                    cl+=1
                    if cl>bl: bl=cl;bs=cst
                else: cl=0
            if bl>=minrun:
                a[i]=bs;b[i]=bs+bl;lv[i]=l
                for j in range(bs,bs+bl):
                    if nq>=cap: return a,b,lv
                    x,y,z=P[i,j]; c=h(int(np.floor(x/cs)),int(np.floor(y/cs)),int(np.floor(z/cs)))
                    qi[nq]=i;qj[nq]=j;nxt[nq]=head[c];head[c]=nq;nq+=1
    return a,b,lv
def seeds(p,n,f,N,rs,mask=None):
    A=np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1)
    if mask is not None: A=A*mask[f].mean(1)
    t=rs.choice(len(f),N,p=A/A.sum()); r=rs.random((N,2)); s=np.sqrt(r[:,:1]); w=np.c_[1-s,s*(1-r[:,1:]),s*r[:,1:]]
    return (p[f[t]]*w[...,None]).sum(1),(n[f[t]]*w[...,None]).sum(1)
def area(p,f): return .5*np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1).sum()
def pack(name,sets,aoQ,rs):
    """sets: list of (P,N,a,b,prio,kind)"""
    V=[];I=[];base=0;ns=0
    for P,N,a,b,pr,kind in sets:
        for i in np.nonzero(a>=0)[0]:
            p=P[i,a[i]:b[i]];n=N[i,a[i]:b[i]];m=len(p)
            if rs.random()<.5: p=p[::-1];n=n[::-1]
            V.append((p,n,np.full(m,pr[i]),np.full(m,rs.random()),np.linspace(0,1,m),np.full(m,kind),np.gradient(p,axis=0)));ns+=1
            j=base+2*np.arange(m-1); I.append(np.stack([j,j+1,j+2,j+2,j+1,j+3],1).ravel()); base+=2*m
    p,n,pr,r,s,k,t=[np.concatenate([v[i] for v in V]) for i in range(7)]
    t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; ao=aoQ(p); q=lambda x:np.clip(np.round(x*127),-127,127).astype(np.int8)
    d=np.zeros(len(p)*2,dtype=[('p','<f4',3),('n','i1',4),('t','i1',4),('m','u1',4)])
    for sd in (0,1):
        d['p'][sd::2]=p; d['n'][sd::2]=np.c_[q(n),np.full(len(p),127*(2*sd-1),np.int8)]; d['t'][sd::2]=np.c_[q(t),k.astype(np.int8)]
        d['m'][sd::2]=(np.c_[s,pr,r,ao].clip(0,1)*255).round().astype(np.uint8)
    ix=np.concatenate(I).astype(np.uint32)
    with open(OUT+name.replace('prop:','prop_')+'.stk.bin','wb') as fo: fo.write(np.array([len(d),len(ix)],np.uint32).tobytes()); fo.write(d.tobytes()); fo.write(ix.tobytes())
    print(name,'strokes',ns,'verts',len(d),flush=True)
CFG={'cortex_L':dict(d=.072,glob=2.2,L=1.7),'cortex_R':dict(d=.072,glob=2.2,L=1.7),'cerebellum':dict(d=.085,prim='along'),'brainstem':dict(d=.075,prim='ring',L=1.1),'callosum':dict(d=.075)}
PC={'snake':dict(prim='across'),'moon':dict(d=.085),'bell':dict(d=.085)}
def run(name):
    t0=time.time(); rs=np.random.default_rng(7); p,n,f,ao,z=load(name); A=area(p,f); prop=name.startswith('prop:')
    if prop: c=dict(d=.08,L=.9); c.update(PC.get(name[5:],{}))
    else: c=CFG.get(name) or (dict(d=.07) if A>9 else dict(d=.055,L=.6) if A>3.2 else dict(d=.036,L=.35,h=.03))
    ns,ac,al,mean=frames(p,n,f,pre=1 if prop else 3,it=10 if prop else 26,glob=c.get('glob',.55)); tree=cKDTree(p); d=c['d']; prim=c.get('prim','across')
    if prim=='ring': v=np.cross(ns,[0,1.,.25]); v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-9
    else: v=al if prim=='along' else ac
    other=al if prim!='along' else ac
    aoQ=lambda x:ao[tree.query(x)[1]]; sets=[]; h=c.get('h',.055)
    N=int(A/(d*.16)*max(1,.07/d))+50; s,sn=seeds(p,ns,f,N,rs); P,Nn=trace(p,ns,v,tree,s,sn,c.get('L',1.35),h,rs)
    a,b,l=greedy(P,Nn,np.array([3.4*d,1.75*d,d]),6 if A<9 or prop else 9); sets.append((P,Nn,a,b,(l+rs.random(len(l)))/3,0))
    mix=.58*other+.81*v; mix/=np.linalg.norm(mix,axis=1,keepdims=True)+1e-9
    N=int(A/(d*.25)*max(1,.07/d))+50; s,sn=seeds(p,ns,f,N,rs); P,Nn=trace(p,ns,mix,tree,s,sn,min(.9,c.get('L',.9)),h,rs)
    a,b,l=greedy(P,Nn,np.array([2.2*d,1.15*d]),5 if A<9 or prop else 8); sets.append((P,Nn,a,b,(l+rs.random(len(l)))/2,1))
    if name.startswith('cortex') or name=='cerebellum':
        mk=((ao<np.quantile(ao,.3))&(mean>0)).astype(float); N=int(A*mk.mean()/.02); s,sn=seeds(p,ns,f,N,rs,mk); P,Nn=trace(p,ns,al,tree,s,sn,2.2,h,rs)
        a,b,l=greedy(P,Nn,np.array([.3,.16]),8); sets.append((P,Nn,a,b,(l+rs.random(len(l)))/2,2))
    pack(name,sets,aoQ,rs)
    if prop: # mesh beside it: position f32x3, normal i8x4 (w=ao), colour u8x4
        q=np.zeros(len(p),dtype=[('p','<f4',3),('n','i1',4),('c','u1',4)]); q['p']=p; q['n']=np.round(np.c_[n,ao]*127).clip(-127,127); q['c'][:,:3]=np.round(z['c']*255); q['c'][:,3]=255
        with open(OUT+'prop_'+name[5:]+'.msh.bin','wb') as o: o.write(np.array([len(p),f.size],np.uint32).tobytes()); o.write(q.tobytes()); o.write(f.astype(np.uint32).tobytes())
if __name__=='__main__':
    from multiprocessing import Pool
    import glob
    L=sys.argv[1:] or ['cortex_L','cortex_R','cerebellum','brainstem']+[n for n in M['parts'] if n not in('cortex_L','cortex_R','cerebellum','brainstem')]+['prop:'+os.path.basename(x)[:-4] for x in sorted(glob.glob('../work/props/*.npz'))]
    with Pool(int(os.environ.get('J',2))) as P: P.map(run,L,chunksize=1)
