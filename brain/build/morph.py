# Builds the three "name pictures" (seahorse, almond, inner chamber) as grids that share topology with the real hippocampus / amygdala / thalamus.
import numpy as np, trimesh, sys
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d, map_coordinates, gaussian_filter
from scipy.sparse.csgraph import dijkstra
from strokes import load, greedy, graph
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
rs=np.random.default_rng(11)
TAU=2*np.pi
def tube(C,T,ref,ru,rv,NT):
    """grid (NU,NT,3) round centreline"""
    e1=nz(ref-(T@ref)[:,None]*T); e2=np.cross(T,e1); th=np.arange(NT)/NT*TAU
    return C[:,None]+e1[:,None]*(np.cos(th)[None,:,None]*ru[...,None])+e2[:,None]*(np.sin(th)[None,:,None]*rv[...,None]),e1,e2,th
def gridnorm(P,out):
    du=np.gradient(P,axis=0); dv=(np.roll(P,-1,1)-np.roll(P,1,1))/2; n=np.cross(dv,du); l=np.linalg.norm(n,axis=-1,keepdims=True)
    n=n/(l+1e-12); 
    for r in (0,-1): n[r]=nz(n[1 if r==0 else -2].mean(0))
    s=np.sign((n*(P-out)).sum(-1).mean()); return n*s
def gridtri(NU,NT,off=0,wrap=True):
    i,j=np.meshgrid(np.arange(NU-1),np.arange(NT if wrap else NT-1),indexing='ij'); k=(j+1)%NT
    a=i*NT+j;b=(i+1)*NT+j;c=i*NT+k;d=(i+1)*NT+k
    return np.stack([a,b,c,c,b,d],-1).reshape(-1,3)+off
def raygrid(mesh,O,D,far=9e9):
    sh=D.shape[:2]; o=np.broadcast_to(O,D.shape).reshape(-1,3); d=D.reshape(-1,3); R=np.zeros(len(o))
    loc,ir,_=mesh.ray.intersects_location(o,d,multiple_hits=True); t=np.linalg.norm(loc-o[ir],axis=1); t[t>far]=0; np.maximum.at(R,ir,t)
    R=R.reshape(sh); 
    for _ in range(200):
        bad=R<=0
        if not bad.any(): break
        Q=np.stack([np.roll(R,1,1),np.roll(R,-1,1),np.r_[R[1:],R[-1:]],np.r_[R[:1],R[:-1]]]); c=(Q>0).sum(0); R=np.where(bad&(c>0),Q.sum(0)/np.maximum(c,1),R)
    return R
# ---------- hippocampus centreline
def hippo(NU,NT):
    p,n,f,ao,_=load('hippocampus_L'); e,G=graph(p,f); w=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)
    from scipy.sparse import coo_matrix
    W=coo_matrix((w,(e[:,0],e[:,1])),G.shape).tocsr(); s=np.argmax(p[:,2]-.5*p[:,1]); g=dijkstra(W,indices=s); tail=np.argmax(g)
    b=np.linspace(0,g.max(),26); C=[p[s]]+[p[(g>=b[i])&(g<b[i+1])].mean(0) for i in range(2,24)]+[p[tail]]; C=np.array(C)
    for _ in range(4): C[1:-1]=.5*C[1:-1]+.25*(C[:-2]+C[2:])
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; L/=L[-1]; cs=CubicSpline(L,C)
    u=np.linspace(0,1,NU); ci=np.clip(u,.09,.95); O=cs(ci); T=nz(cs(ci,1)); O=gaussian_filter1d(O,6,axis=0,mode='nearest')
    ref=np.array([1.,0,0]); e1=nz(ref-(T@ref)[:,None]*T); e2=np.cross(T,e1); th=np.arange(NT)/NT*TAU
    tilt=np.where(u<.09,-(1-u/.09)*np.pi/2,np.where(u>.95,(u-.95)/.05*np.pi/2,0))*.985
    D=np.cos(tilt)[:,None,None]*(e1[:,None]*np.cos(th)[None,:,None]+e2[:,None]*np.sin(th)[None,:,None])+np.sin(tilt)[:,None,None]*T[:,None]
    R=raygrid(trimesh.Trimesh(p,f,process=False),O[:,None],D,2.2); R=gaussian_filter(R,(2.2,1.2),mode=('nearest','wrap'))
    P=O[:,None]+D*R[...,None]; print('hippo ray ok',P.min((0,1)),P.max((0,1)),p.min(0),p.max(0),'head',p[s],'tail',p[tail]); return P,gridnorm(P,O[:,None]),ao[cKDTree(p).query(P.reshape(-1,3))[1]].reshape(NU,NT)
def starB(name,NU,NT,axis,ref,ang=None,sg=-1):
    p,n,f,ao,_=load(name); c=p.mean(0); axis=nz(np.array(axis,float)); e1=nz(np.array(ref,float)-np.dot(ref,axis)*axis); e2=np.cross(sg*axis,e1); th=np.arange(NT)/NT*TAU
    a=np.linspace(.002,np.pi-.002,NU) if ang is None else ang
    D=np.cos(a)[:,None,None]*axis+np.sin(a)[:,None,None]*(e1*np.cos(th)[None,:,None]+e2*np.sin(th)[None,:,None])
    R=raygrid(trimesh.Trimesh(p,f,process=False),c[None,None],D); R=gaussian_filter(R,(1.5,1),mode=('nearest','wrap')); P=c+D*R[...,None]
    return P,gridnorm(P,c),ao[cKDTree(p).query(P.reshape(-1,3))[1]].reshape(NU,NT)
# ---------- A shapes, local frame: +y up, +z to the viewer, unit height-ish
def seahorse(NU,NT):
    K=np.array([(-2.62,7.72,.16,.15),(-2.2,7.78,.155,.14),(-1.65,7.88,.17,.16),(-1.15,8.0,.24,.24),(-.62,8.22,.50,.42),(-.05,8.28,.64,.5),(.42,7.92,.60,.47),(.62,7.3,.50,.42),(.52,6.6,.56,.47),(.25,5.9,.78,.6),(.02,5.15,.98,.72),(.05,4.4,1.0,.72),(.33,3.65,.76,.58),(.66,2.9,.52,.43),(.84,2.1,.41,.35),(.72,1.25,.33,.29),(.25,.6,.27,.24),(-.42,.42,.225,.2),(-.98,.8,.185,.17),(-1.08,1.38,.15,.14),(-.80,1.74,.12,.11),(-.26,1.55,.095,.09),(-.24,1.2,.07,.07),(-.47,1.08,.04,.04)])
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(K[:,:2],axis=0).T))]; L/=L[-1]; c=CubicSpline(L,K[:,:2]); r=PchipInterpolator(L,K[:,2:])
    u=np.linspace(0,1,NU); xy=c(u); t=c(u,1); C=np.c_[xy,0*u]; T=nz(np.c_[t,0*u]); rr=r(u)
    s=u*L.size*0+np.interp(u,L,np.r_[0,np.cumsum(np.hypot(*np.diff(K[:,:2],axis=0).T))])
    # bony rings from the neck down; finer toward the tail tip
    st=np.interp(.30,u,s); ring=np.clip((u-.30)/.05,0,1); ph=np.cumsum(np.r_[0,np.diff(s)]/np.interp(u,[0,.3,.6,1],[.36,.36,.30,.16])); saw=np.abs(((ph+.5)%1)-.5)*2; ridge=(1-saw)**2.2
    th=np.arange(NT)/NT*TAU; poly=np.abs(np.cos(3.5*th))**5
    amp=ring*np.interp(u,[.3,.5,.8,1],[.05,.075,.075,.03])
    mod=1+(amp*ridge)[:,None]*(.55+1.5*poly[None])-(amp*.35)[:,None]*(1-ridge[:,None])
    # cheek / brow bulge and mouth flare
    mod*=1+.10*np.exp(-((u-.155)/.02)**2)[:,None]*np.cos(th)[None]**2; mod*=(1+.35*np.exp(-((u-.0)/.008)**2))[:,None]
    cap=np.minimum(1,np.sqrt(np.clip(u/.008,0,1)))*np.sqrt(np.clip((1-u)/.012,0,1)); mod=mod*cap[:,None]
    P,e1,e2,_=tube(C,T,np.array([0,0,1.]),rr[:,1:]*mod,rr[:,:1]*mod,NT); n=gridnorm(P,C[:,None])
    ao=np.clip(.97-.42*(ring*(1-ridge))[:,None]*(1-.4*poly[None]),0,1)*np.ones_like(mod); return P,n,ao,(C,T,e1,e2,rr,u)
def sphere_cap(c,r,NU,NT,sq=.6,ang=np.pi*.55):
    a=np.linspace(0.001,ang,NU);t=np.arange(NT)/NT*TAU; P=np.stack([np.sin(a)[:,None]*np.cos(t),np.sin(a)[:,None]*np.sin(t),(np.cos(a)*sq)[:,None]*np.ones(NT)],-1)*r+c; return P,a
def sheet(fn,NU,NV):
    u,v=np.meshgrid(np.linspace(0,1,NU),np.linspace(0,1,NV),indexing='ij'); P=fn(u,v); du=np.gradient(P,axis=0);dv=np.gradient(P,axis=1); n=nz(np.cross(du,dv)); n*=np.sign(n[...,2:].mean()); return P,n
def samp(G,u,t,wrap=True):
    """bilinear sample grid at fractional row u, col t"""
    c=np.stack([u.ravel(),t.ravel()]); G=np.concatenate([G,G[:,:1]],1) if wrap else G; NT=G.shape[1]-1; c[1]=c[1]%NT if wrap else c[1]
    return np.stack([map_coordinates(G[...,k],c,order=1,mode='nearest').reshape(u.shape) for k in range(G.shape[2])],-1)
class Obj:
    def __init__(s): s.v=[];s.f=[];s.n=0;s.st=[]
    def add(s,PA,nA,aA,PB,nB,aB,tri): 
        k=PA.reshape(-1,3).shape[0]; s.v.append([x.reshape(k,-1) for x in(PA,nA,aA[...,None],PB,nB,aB[...,None])]); s.f.append(tri+s.n); s.n+=k
    def stroke(s,PA,nA,aA,PB,nB,aB,pr,setid,kind): s.st.append((PA,nA,aA,PB,nB,aB,pr,setid,kind))
    def hatch(s,G,which,spac,L,cross,N,setid,kind,K=19,slant=0.,minrun=6,pole=0):
        PA,nA,aA,PB,nB,aB=G; NU,NT=PA.shape[:2]; P=PA if which=='A' else PB; n=nA if which=='A' else nB
        du=np.linalg.norm(np.gradient(P,axis=0),axis=-1); dt=np.linalg.norm(np.roll(P,-1,1)-P,axis=-1); ar=(du*dt).ravel(); c=rs.choice(ar.size,N,p=ar/ar.sum()); u0=c//NT+rs.random(N)-.5; t0=c%NT+rs.random(N)-.5
        x=np.linspace(-.5,.5,K)[None]; iu=np.clip(c//NT,1,NU-2); gu=gaussian_filter(du,2)[iu,c%NT]+1e-5; gt=gaussian_filter(dt,2)[iu,c%NT]+1e-5
        ct,sn=(0,1) if cross=='ring' else (1,0)
        if slant: a=np.arctan2(sn,ct)+slant; ct,sn=np.cos(a),np.sin(a)
        uu=np.clip(u0[:,None]+x*L*ct/gu[:,None],0,NU-1); tt=t0[:,None]+np.clip(x*L*sn/gt[:,None],-NT*.45,NT*.45)
        Q=samp(P,uu,tt);M=samp(n,uu,tt); a,b,l=greedy(Q.copy(),M.copy(),np.array(spac,float),minrun); pr=(l+rs.random(len(l)))/len(spac)
        for i in np.nonzero(a>=0)[0]:
            sl=slice(a[i],b[i])
            if which=='B' and pole and (uu[i,sl].min()<pole): continue
            U=uu[i,sl][None];T=tt[i,sl][None]
            s.stroke(*[samp(g if g.ndim==3 else g[...,None],U,T)[0] for g in G],pr[i],setid,kind)
    def save(s,name):
        V=[np.concatenate([v[i] for v in s.v]) for i in range(6)]; F=np.concatenate(s.f).astype(np.uint32); q=lambda x:np.clip(np.round(x*127),-127,127).astype(np.int8)
        d=np.zeros(len(V[0]),dtype=[('a','<f4',3),('b','<f4',3),('na','i1',4),('nb','i1',4)]); d['a']=V[0];d['b']=V[3];d['na']=q(np.c_[V[1],V[2]]);d['nb']=q(np.c_[V[4],V[5]])
        S=[];I=[];base=0
        for PA,nA,aA,PB,nB,aB,pr,se,k in s.st:
            m=len(PA); rv=rs.random()<.5; o=slice(None,None,-1) if rv and k!=3 else slice(None); PA,nA,aA,PB,nB,aB=[x[o] for x in(PA,nA,aA,PB,nB,aB)]
            e=np.zeros((m,2),dtype=[('a','<f4',3),('b','<f4',3),('na','i1',4),('nb','i1',4),('ta','i1',4),('tb','i1',4),('m','u1',4),('k','u1',4)])
            r=rs.random()
            for sd in (0,1):
                z=np.full(m,127*(2*sd-1),np.int8); e['a'][:,sd]=PA;e['b'][:,sd]=PB;e['na'][:,sd]=np.c_[q(nA),z];e['nb'][:,sd]=np.c_[q(nB),z]
                e['ta'][:,sd]=np.c_[q(nz(np.gradient(PA,axis=0))),np.full(m,k,np.int8)];e['tb'][:,sd]=np.c_[q(nz(np.gradient(PB,axis=0)+1e-9)),np.full(m,k,np.int8)]
                e['m'][:,sd]=(np.c_[np.linspace(0,1,m),np.full(m,pr),np.full(m,r),np.full(m,se)].clip(0,1)*255).round(); e['k'][:,sd]=(np.c_[np.ravel(aA),np.ravel(aB),np.zeros(m),np.zeros(m)].clip(0,1)*255).round()
            S.append(e.ravel()); j=base+2*np.arange(m-1); I.append(np.stack([j,j+1,j+2,j+2,j+1,j+3],1).ravel()); base+=2*m
        S=np.concatenate(S);I=np.concatenate(I).astype(np.uint32)
        with open(f'../work/ink/{name}.mor.bin','wb') as f: f.write(np.array([len(d),F.size,len(S),len(I)],np.uint32).tobytes()); [f.write(x.tobytes()) for x in(d,F,S,I)]
        print(name,'verts',len(d),'tris',len(F),'strokes',len(s.st),'sv',len(S), 'A',V[0].min(0).round(2),V[0].max(0).round(2))
def build_sea():
    NU,NT=420,84; PA,nA,aA,(C,T,e1,e2,rr,u)=seahorse(NU,NT); PB,nB,aB=hippo(NU,NT)
    # normalise A: centre, height 1
    c0=np.array([-.45,4.4,0]); H=8.8; A=lambda P:(P-c0)/H; PA=A(PA); G=(PA,nA,aA,PB,nB,aB); o=Obj(); o.add(*G,gridtri(NU,NT))
    o.hatch(G,'A',[.034,.018,.0095],.075,'ring',60000,0,0); o.hatch(G,'A',[.022,.0115],.055,'long',30000,0,1,slant=.35)
    o.hatch(G,'B',[.2,.105,.058],.75,'ring',50000,1,0,slant=.12); o.hatch(G,'B',[.14,.075],.55,'long',24000,1,1,slant=.3)
    near=lambda row:(PB[row],nB[row],aB[row])
    def app(P,n,ao,tri,row,strokes):
        b,nb,_=near(row); bc=b.mean(0); B=np.broadcast_to(bc,P.shape).copy(); k=P.reshape(-1,3).shape[0]; o.add(A(P),n,ao,B,n,np.ones(P.shape[:-1]),tri)
        for (Q,m,a,pr,kind) in strokes: o.stroke(A(Q),m,a,np.broadcast_to(bc,Q.shape)+1e-4*(Q-Q.mean(0)),m,np.ones(len(Q)),pr,0,kind)
    # eye on both sides
    for sg in(1,-1):
        c=np.array([-.30,8.36,sg*.40]); P,a=sphere_cap(np.zeros(3),.27,16,40,.55); P[...,2]*=sg; P=P+c; n=nz(P-c+np.array([0,0,sg*.05])); ao=np.where(a<np.pi*.16,.0,1.)[:,None]*np.ones(40); 
        hl=np.hypot(P[...,0]-c[0]+.05,P[...,1]-c[1]-.06)<.045; ao=np.where(hl,1.,ao)
        st=[]
        for rad,pr in((.17,0),(.27,0),(.36,.1)):
            t=np.linspace(0,TAU*.97,40)+rad*9; z=.27*.55*np.sqrt(max(0,1-(rad/.28)**2)) if rad<.28 else .03; Q=np.stack([np.cos(t)*rad,np.sin(t)*rad,np.full(40,z*sg)],-1)+c; st.append((Q,np.tile([0,0,sg*1.],(40,1)),np.full(40,.5),pr,3))
        app(P,n,ao,gridtri(16,40),60,st)
    # coronet: small crown of spines
    for k,(ang,l) in enumerate([(2.15,.50),(1.75,.72),(1.38,.80),(1.0,.62),(.62,.42)]):
        b=np.array([.02+.11*(k-1.5),8.72-.035*(k-1.2)**2,0]); d=np.array([np.cos(ang)*.9,np.sin(ang),0]); d=nz(d); w=np.cross(d,[0,0,1.]); v=np.linspace(0,1,14); t=np.arange(18)/18*TAU
        R=.13*(1-v)**.75+.012; P=b+d*(v*l-.05)[:,None,None]+(w[None,None]*np.cos(t)[None,:,None]+np.array([0,0,1.])*np.sin(t)[None,:,None])*R[:,None,None]; n=gridnorm(P,(b+d*(v*l)[:,None])[:,None])
        Q=b+d*np.linspace(.0,l,16)[:,None]+w*.03+np.array([0,0,.1])*(1-np.linspace(0,1,16))[:,None]; app(P,n,np.full(P.shape[:2],.85),gridtri(14,18),60,[(Q,np.tile([0,0,1.],(16,1)),np.full(16,.4),.1,3)])
    # dorsal fin (fan of rays on the back)
    a0,a1=int(.50*NU),int(.63*NU)
    def fin(uu,v): 
        i=(a0+(a1-a0)*uu); ix=i.ravel(); base=np.stack([np.interp(ix,np.arange(NU),C[:,k]) for k in range(3)],-1).reshape(*uu.shape,3); r=np.interp(ix,np.arange(NU),rr[:,0]).reshape(uu.shape)
        sd=np.stack([np.interp(ix,np.arange(NU),e2[:,k]) for k in range(3)],-1).reshape(*uu.shape,3); sgn=1 if e2[(a0+a1)//2,0]>0 else -1
        prof=np.sin(np.pi*np.clip(uu,0,1))**.55*(1+.07*np.cos(uu*TAU*9)); d=sd*sgn+np.array([0,.35,0])*(1-.9*uu)[...,None]; return base+sd*sgn*(r*.9)[...,None]+d*(v*prof*1.02)[...,None]+np.stack([0*v,0*v,.07*np.sin(uu*14)*v],-1)
    P,n=sheet(fin,60,16); st=[]
    for q in np.linspace(.04,.96,19): vv=np.linspace(0,1,14); Q=fin(np.full(14,q),vv); st.append((Q+[0,0,.02],np.tile([0,0,1.],(14,1)),np.full(14,.45),.05,3))
    app(P,n,np.full(P.shape[:2],1.),gridtri(60,16,wrap=False),230,st)
    # pectoral fin behind the cheek
    def pec(uu,v): a=-.75+1.5*uu; rad=.1+v*.62*(1+.05*np.cos(uu*TAU*6)); return np.stack([.62+np.cos(a)*rad,7.55+np.sin(a)*rad-.1,.42+.16*v],-1)
    P,n=sheet(pec,30,12); st=[(pec(np.full(12,q),np.linspace(0,1,12))+[0,0,.02],np.tile([0,0,1.],(12,1)),np.full(12,.45),.05,3) for q in np.linspace(.04,.96,9)]
    app(P,n,np.full(P.shape[:2],1.),gridtri(30,12,wrap=False),110,st)
    # mouth line, gill arc
    t=np.linspace(0,1,24); Q=np.stack([.12+.34*np.cos(-1.3+2.5*t),8.02+.42*np.sin(-1.3+2.5*t),.50-.05*np.abs(t-.5)],-1); g=[(Q+[dx,0,0],np.tile([0,0,1.],(24,1)),np.full(24,.5),.05,3) for dx in(0,.09)]
    app(PA[:2,:3]*0+np.array([0,7.,0]),nA[:2,:3],np.ones((2,3)),gridtri(2,3,wrap=False),90,g)
    o.save('hippocampus')
def build_alm():
    NU,NT=220,110; u=np.linspace(0,1,NU); th=np.arange(NT)/NT*TAU
    y=.5*np.cos(np.pi*u); s=np.sin(np.pi*u); w=s**np.interp(y,[-.5,0,.5],[.95,1.,1.42])*(.335-.07*y/.5*1.0); 
    g=sum(a*np.cos(k*th+p) for k,a,p in((9,.012,.3),(14,.012,1.9),(23,.010,4.1),(31,.006,2.2))); gr=g[None]*np.sin(np.pi*u)[:,None]**.6
    wob=gaussian_filter(rs.standard_normal((NU,NT)),(9,2),mode=('nearest','wrap')); wob*=.012/wob.std()
    m=1+gr*1.6+wob; dep=.60
    P=np.stack([np.sin(th)[None]*(w[:,None]*m),y[:,None]*np.ones(NT)+0*m,np.cos(th)[None]*(w[:,None]*m)*dep],-1); P[...,0]+=.05*(y/.5)[:,None]**2*np.sign(y)[:,None]
    n=gridnorm(P,np.stack([0*y,y,0*y],-1)[:,None]); ao=np.clip(.82+(m-1)*9,.15,1)
    PB,nB,aB=starB('amygdala_L',NU,NT,[0,-.45,.9],[1,0,0],sg=1); G=(P,n,ao,PB,nB,aB); o=Obj(); o.add(*G,gridtri(NU,NT))
    o.hatch(G,'A',[.05,.025,.0125],.16,'long',30000,0,0,minrun=5); o.hatch(G,'A',[.03,.016],.07,'ring',15000,0,1,slant=.3)
    o.hatch(G,'B',[.17,.09,.05],.65,'ring',20000,1,0); o.hatch(G,'B',[.11,.06],.4,'long',9000,1,1,slant=.3); o.save('amygdala')
def build_cham():
    NT=168; 
    # arch outline by arclength, half width 1, springing at y=.15, floor y=-1.15 ; phi=0 at crown going clockwise
    def arch(k,N=NT):
        w=.50*k; top=.16; fl=-.5+.13*(1-k)/.6*.62
        q=np.linspace(0,np.pi/2,60); R=[(w*np.sin(a),top+w*np.cos(a)*(1.0)) for a in q]+[(w,y) for y in np.linspace(top,fl,60)[1:]]+[(x,fl) for x in np.linspace(w,0,40)[1:]]
        R=np.array(R); pts=np.r_[R,np.c_[-R[::-1,0],R[::-1,1]][1:]]; 
        seg=np.array([0,59,118,157]); i=np.r_[np.linspace(0,59,N//2*59//157+1)[:-1]]; idx=np.linspace(0,len(pts)-1,N+1)[:-1]; return np.stack([np.interp(idx,np.arange(len(pts)),pts[:,k2]) for k2 in(0,1)],-1)
    # rows: (scale, z, ao)
    prof=[]
    def seg(a,b,n,ao): 
        for t in np.linspace(0.02,.98,n): prof.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,ao[0]+(ao[1]-ao[0])*t))
    seg((.0,-.62),(.30,-.62),12,(1,1)); seg((.30,-.62),(.32,-.36),16,(.45,.6)); seg((.32,-.36),(.44,-.36),8,(.55,.8)); seg((.44,-.36),(.46,-.20),12,(.35,.6)); seg((.46,-.20),(.60,-.20),8,(.7,.92)); seg((.60,-.20),(.62,-.04),12,(.45,.7)); seg((.62,-.04),(.68,-.01),5,(.8,.9)); seg((.68,-.01),(.70,.035),4,(.9,1)); seg((.70,.035),(.78,.035),5,(1,1)); seg((.78,.035),(.80,0),4,(.7,.8)); seg((.80,0),(1,0),10,(1,1)); seg((1,0),(1,-.80),18,(1,.8)); seg((1,-.80),(.0,-.80),14,(.5,.5))
    pr=np.array(prof); NU=len(pr); P=np.zeros((NU,NT,3)); 
    for i,(k,z,_) in enumerate(pr): a=arch(max(k,1e-3)) if k>.3 else np.array([0,-.05])+(arch(.30)-np.array([0,-.05]))*max(k/.3,1e-3); P[i,:,:2]=a; P[i,:,2]=z
    P[0,:,:2]=[0,-.05]
    du=np.zeros_like(P); 
    dz=np.gradient(pr[:,1]); dk=np.gradient(pr[:,0]); tv=(np.roll(P,-1,1)-np.roll(P,1,1))/2
    n=gridnorm(P,np.array([0,0,-.2])); flat=(np.abs(dz)<1e-4); n[flat&(np.arange(NU)<NU-14)]=[0,0,1.]; n[NU-14:]=[0,0,-1.]
    # wall normals: in-plane, pointing inward for recess
    for i in np.nonzero(~flat)[0]:
        q=nz(np.c_[tv[i,:,1],-tv[i,:,0],0*tv[i,:,0]]); out=np.sign((q[:,:2]*(P[i,:,:2]-[0,-.05])).sum(1).mean()); q*=out; inward=i<np.argmax(pr[:,0]>.685); q=-q if inward else q; n[i]=nz(q+np.array([0,0,.25]))
    ao=pr[:,2][:,None]*np.ones(NT)
    ang=np.cumsum(np.r_[0,np.hypot(np.diff(pr[:,0]),np.diff(pr[:,1])*.5)+.012]); ang=.004+(ang/ang[-1])*(np.pi-.008)
    pol=int(np.argmax(ang>.22)); PB,nB,aB=starB('thalamus_L',NU,NT,[1,0,0],[0,1,0],ang); G=(P,n,ao,PB,nB,aB); o=Obj(); o.add(*G,gridtri(NU,NT))
    # hatching: voussoirs radial on faces, jamb lines along arch on walls
    rows=lambda a,b:[i for i in range(NU) if a<=i<b]
    fl=[i for i in range(NU-14)]
    o.hatch(G,'A',[.046,.024,.0125],.13,'ring',26000,0,0,minrun=5); o.hatch(G,'A',[.05,.026,.014],.09,'long',26000,0,1,minrun=5)
    # key architectural lines drawn firmly
    for k in (.30,.32,.44,.46,.60,.62,.70,.78,.80,1.0):
        i=int(np.argmin(np.abs(pr[:-14,0]-k))); 
        for a,b in((-.02,.5),(.5,1.02)): T=np.linspace(a,b,70)[None]*NT; U=np.full_like(T,i); o.stroke(*[samp(x if x.ndim==3 else x[...,None],U,T)[0] for x in G],.0,0,3)
    i0=int(np.argmin(np.abs(pr[:-14,0]-.805))); i1=int(np.argmin(np.abs(pr[:-14,0]-.99)))
    for t in np.r_[np.linspace(-.25,.25,13)*1.47,.44,-.44]:
        U=np.linspace(i0,i1,8)[None]; T=np.full_like(U,(t%1)*NT); o.stroke(*[samp(x if x.ndim==3 else x[...,None],U,T)[0] for x in G],.0,0,3)
    o.hatch(G,'B',[.2,.105,.058],.75,'ring',24000,1,0,slant=.1,minrun=5,pole=pol); o.hatch(G,'B',[.14,.075],.5,'long',12000,1,1,slant=.3,minrun=5,pole=pol); o.save('thalamus')
if __name__=='__main__':
    for k in sys.argv[1:] or ['sea','alm','cham']: globals()['build_'+k]()
