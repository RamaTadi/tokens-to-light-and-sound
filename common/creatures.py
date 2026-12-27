"""Felt and clay animals and plants shared by the episodes. Side views face +x; ask for s and M through place()."""
from kit import *
from mini import torus,lathe,blocks,grid,sweep,stitches,fuzz
_e,_c=shapes.ell,shapes.cone;_ink=rgb('1a1420')
@lru_cache(None)
def animal(kind,col=None):
    """mouse (any colour), chicken or fish, about two units long"""
    e,c=_e,_c;dk=_ink
    if kind=='mouse':
        q=rgb(col or 'b9a79a');pk=rgb('f0a8a8');a=np.linspace(0,1,24)
        return np.concatenate([mat(shapes.mesh([(e((-.2,-.1,0),(.85,.6,.55)),q,.01),(e((.75,.1,0),(.48,.4,.4)),q,.2),(c((1.0,.05,0),(1.28,.0,0),.2,.07),q,.1),(e((.5,.55,.22),(.27,.3,.08)),pk*(.6 if col and q.sum()<.4 else 1),.03),(e((.62,.5,-.22),(.27,.3,.08)),q,.03)]+[(c((x,-.5,.2),(x+.12,-.68,.25),.1,.08),pk,.05) for x in (-.6,.4)],.035,.07,None,.12),'cloth'),sph([.95,.2,.33],.065,dk,0),sph([.97,.23,.385],.02,WHITE,.6),sph([1.32,.0,0],.07,pk,.1),tube(np.stack([-1.0-.75*a,-.3+.35*np.sin(a*4),0*a],1),.05,pk,.08)])
    if kind=='chicken':
        q=rgb('f0e4d0');r_=rgb('e0483a');y=rgb('f0b040')
        return np.concatenate([shapes.mesh([(e((-.1,-.15,0),(.75,.58,.5)),q,.01),(c((.35,.1,0),(.55,.72,0),.34,.22),q,.2),(e((.58,.85,0),(.27,.27,.25)),q,.05),(c((-.6,.05,0),(-1.05,.6,0),.3,.12),q,.15),(e((-.15,-.12,.42),(.45,.32,.12)),q*.8,.03),(e((.5,1.14,0),(.12,.14,.06)),r_,.03),(e((.66,1.12,0),(.1,.12,.06)),r_,.03),(e((.78,.62,0),(.08,.15,.07)),r_,.03),(c((.8,.86,0),(1.05,.8,0),.1,.02),y,.02)],.035,.07,None,.12),sph([.68,.93,.21],.05,dk,0)]+[cap([x,-.65,.1],[x,-1.05,.1],.05,y,.08) for x in (-.2,.15)]+[cap([x,-1.05,.1],[x+.22,-1.08,.15],.045,y,.08) for x in (-.2,.15)])
    q=rgb('5fb0e8');fn=rgb('3a7ac8')
    return np.concatenate([shapes.mesh([(e((.15,0,0),(1.0,.5,.32)),q,.01),(c((-.75,0,0),(-1.25,.48,0),.12,.09),fn,.08),(c((-.75,0,0),(-1.25,-.48,0),.12,.09),fn,.08),(e((.1,.5,0),(.45,.22,.06)),fn,.05),(e((.2,-.08,.3),(.24,.13,.06)),fn,.03)],.035,.07,None,.4),sph([.78,.1,.24],.1,rgb('ffffff'),.2),sph([.81,.1,.32],.055,dk,0)])
@lru_cache(None)
def finch(beak=.5,col='6a4a34',chick=False):
    """ground finch standing at y=0, facing +x, about 2 long. beak 0 (slim) to 1 (deep). Each bird keeps its beak: never animate it."""
    q=rgb(col);lt=lerp(q,rgb('d8c0a0'),.45);y=rgb('4a3a34');bk=rgb('8a7a6a');b=.13+.17*beak
    P=[(_e((-.1,.95,0),(.68,.5,.46)),q,.01),(_e((.02,.82,.0),(.52,.42,.4)),lt,.12),(_e((.52,1.48,0),(.4,.38,.36)),q*.85,.16),(_c((-.6,1.05,0),(-1.35,1.18,0),.2,.12),q*.75,.12),(_c((.78,1.44,0),(1.05+.16*beak,1.40,0),b,.035),bk,.03)]
    o=[mat(shapes.mesh(P,.035,.06,None,.12),'cloth')]
    for s in (-1,1):o.append(mat(shapes.mesh([(_e((-.22,1.02,s*.42),(.56,.3,.1)),q*.68,.01),(_e((-.55,.98,s*.4),(.42,.17,.08)),q*.5,.05)],.035,.06,None,.12),'cloth'))
    o+=[sph([[.68,1.58,s*.29] for s in (-1,1)],.075,_ink,0.),sph([.71,1.61,.355],.024,WHITE,.7),cap([.78,1.42,.0],[1.0+.16*beak,1.39,0],.02,bk*.5,.0)]
    for x in (-.12,.16):o+=[cap([x,.5,.14],[x+.03,.03,.16],.035,y,.05)]+[cap([x+.03,.03,.16],[x+dx,.02,.16+dz],.028,y,.05) for dx,dz in ((.25,.0),(.2,.13),(.2,-.13),(-.12,0))]
    return np.concatenate(o)
@lru_cache(None)
def moth(dark):
    """peppered moth at rest, wings spread, seen from above: lies in the xy plane, head up, about 3 wide"""
    q=rgb('231e22') if dark else rgb('e6ddcb');k=rgb('0e0b0e') if dark else rgb('4a413c');o=[];r=np.random.default_rng(5);v=np.linspace(0,1,26)
    for s in (-1,1):
        for top,bot,z in (((np.array([(0,.42),(.7,.55),(1.35,.42),(1.62,.18)])),np.array([(0,-.2),(.55,-.42),(1.12,-.45),(1.62,.10)]),.10),(np.array([(0,-.1),(.5,-.15),(.95,-.25),(1.12,-.5)]),np.array([(0,-.55),(.35,-.98),(.8,-1.02),(1.12,-.62)]),.05)):
            f=np.linspace(0,1,4);A=np.stack([np.interp(v,f,top[:,i]) for i in (0,1)],1);B=np.stack([np.interp(v,f,bot[:,i]) for i in (0,1)],1);w=np.linspace(0,1,12)[:,None,None];X=lerp(A[None],B[None],w);Z=z+.05*np.sin(np.pi*w[...,0])+.03*v[None];X=np.concatenate([X*[s,1],np.broadcast_to(Z[...,None],X.shape[:2]+(1,))],-1)
            n=X.shape[0]*X.shape[1];c_=np.broadcast_to(q,X.shape)*(.88+.2*r.random(X.shape[:2]+(1,)));g=grid(X,c_,.05,.05);g[:,4:7]*=np.sign(g[:,6:7]+1e-9);o.append(mat(g,'cloth'))
            i=r.integers(0,X.shape[0],60);j=r.integers(3,X.shape[1],60);o.append(sph(X[i,j]-[0,0,.012],.02+.028*r.random(60),k if not dark else k*1.0,.0))
            for h in (.35,.68):
                m=X[:, int(h*25)];o.append(cap(m[:-1]+[0,0,.015],m[1:]+[0,0,.015],.022,k,.0))
    o+=[mat(shapes.mesh([(_e((0,.28,.16),(.21,.26,.17)),q*.95,.01),(_e((0,-.2,.14),(.17,.55,.15)),q*.85,.08),(_e((0,.58,.15),(.14,.13,.12)),q*.8,.04)],.03,.05,None,.08),'cloth')]
    for s in (-1,1):o.append(tube(np.stack([s*(.08+.42*v),.66+.42*v**1.4,.15+0*v],1),.02,k,.02))
    return np.concatenate(o)
@lru_cache(None)
def bear():
    """felt polar bear standing at y=0, facing +x, about 4 long"""
    q=rgb('f2ead8');P=[(_e((-.2,1.65,0),(1.35,.85,.8)),q,.01),(_e((.75,1.85,0),(.75,.72,.68)),q,.3),(_c((1.0,2.1,0),(1.65,2.45,0),.5,.4),q,.25),(_e((1.75,2.5,0),(.46,.42,.42)),q,.15),(_c((1.95,2.42,0),(2.42,2.32,0),.27,.17),q,.08),(_e((-1.5,1.75,0),(.16,.16,.16)),q,.08)]
    for x,z in ((-1.0,.42),(-.85,-.42),(.75,.42),(.95,-.42)):P+=[(_c((x,1.3,z),(x+.03,.35,z),.42,.33),q*(.97 if z>0 else .88),.18),(_e((x+.12,.22,z),(.4,.23,.32)),q*(.97 if z>0 else .88),.08)]
    P+=[(_e((1.55,2.92,s*.28),(.14,.16,.08)),q*.95,.05) for s in (-1,1)]
    return np.concatenate([mat(shapes.mesh(P,.055,.08,None,.08),'cloth'),sph([[1.98,2.62,s*.33] for s in (-1,1)],.065,_ink,.0),sph([2.56,2.36,0],.1,_ink,.0),sph([2.0,2.645,.385],.02,WHITE,.6)])
@lru_cache(None)
def cactus(s=1.):
    """clay cactus with ribs and spines, standing at y=0, about 4 high"""
    o=[];r=np.random.default_rng(3);g=rgb('4f8f58')
    def col(path,R):
        path=np.array(path,float);n=len(path);o.append(mat(sweep(path,np.array([R]*(n-2)+[R*.8,R*.3]),np.array([R]*(n-2)+[R*.8,R*.3]),g,k=26),'clay'))
        d=np.gradient(path,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];a_=np.array([0,0,1.]);b=np.cross(d,a_);b/=np.linalg.norm(b,axis=1)[:,None];c_=np.cross(b,d)
        for j in range(10):
            t=j/10*2*np.pi+.3;nn=np.cos(t)*b+np.sin(t)*c_;Q=path[:-2]+nn[:-2]*R;o.append(mat(cap(Q[:-1],Q[1:],R*.13,g*1.18,.03),'clay'))
            p=np.repeat(Q[1::2],3,0);m=np.repeat(nn[1:-2:2],3,0)+r.normal(0,.4,p.shape);o.append(cap(p,p+m*.17,.013,rgb('f4e6c0'),.1))
    v=np.linspace(0,1,22);z=0*v;col(np.stack([.03*np.sin(v*5),.05+3.7*v,z],1),.52)
    h=np.linspace(0,1,16);col(np.stack([-1.15*np.sin(np.minimum(h*2.2,1)*np.pi/2),1.5+.0*h+np.maximum(h-.35,0)*2.1,0*h],1),.3);col(np.stack([1.1*np.sin(np.minimum(h*2.2,1)*np.pi/2),1.05+np.maximum(h-.35,0)*2.3,0*h],1),.28)
    o.append(place(_flower('ff7a9a'),(.03,3.95,.15),.3,rot('x',-.7)));return np.concatenate(o)
from kit import _flower
@lru_cache(None)
def mosquito():
    """clay mosquito, side view facing +x, about 2.6 long"""
    q=rgb('4a3c44');o=[mat(shapes.mesh([(_e((0,0,0),(.34,.3,.26)),q,.01),(_e((.42,-.06,0),(.19,.18,.17)),q*.9,.05),(_c((-.2,-.05,0),(-1.15,-.5,0),.17,.08),q*1.2,.1)],.03,.05,None,.25),'clay'),cap([.55,-.12,0],[1.1,-.55,0],.03,q*.8,.05),sph([.5,.0,.14],.06,rgb('b0483a'),.1)]
    for i in range(6):x=-.3+.1*i;o.append(cap([-.35-.13*i,-.12-.062*i,.13],[-.37-.13*i,-.21-.062*i,.12],.028,rgb('e8d8c0'),.05))
    for s in (-1,1):
        for i,(dx,kx) in enumerate(((.5,.35),(.05,.0),(-.5,-.4))):k=v3(kx*1.2,.42,s*.55);f=v3(dx*2.0,-1.0,s*.75);o+=[cap([0+.1*i-.1,-.15,s*.12],k,.028,q,.03),cap(k,f,.022,q,.03)]
        x=np.linspace(0,1,14);y=np.linspace(-1,1,7);X,Y=np.meshgrid(x,y);w=.2*np.sin(np.pi*np.clip(X*.95+.04,0,1))**.7;g=grid(np.stack([-.05-1.35*X,.25+.45*X,s*(.12+.42*X)+Y*w],-1),rgb('c8dcea'),.2,.4);o.append(mat(g,'paper'))
    return np.concatenate(o)
@lru_cache(None)
def primate(kind):
    """head and shoulders: ape (dark, no tail) or monkey (lighter, with a tail), about 2 high, base at y=0"""
    ap=kind=='ape';q=rgb('3a2c28') if ap else rgb('a9794a');f=rgb('b98a6a') if ap else rgb('ecc9a0')
    P=[(_e((0,.45,0),(.72,.62,.5)),q,.01),(_e((0,1.35,0),(.55,.56,.5)),q,.15),(_e((0,1.32,.3),(.4,.38,.26)),f,.05),(_e((0,1.14,.45),(.3,.23,.24)),f*1.05,.08),(_e((0,1.55,.42),(.38,.09,.14)),f*.85 if ap else f,.06)]+[(_e((s*.6,1.4,.0),(.19,.23,.09)),f,.04) for s in (-1,1)]
    o=[mat(shapes.mesh(P,.035,.06,None,.1),'cloth'),sph([[s*.16,1.42,.53] for s in (-1,1)],.065,_ink,0.),sph([[s*.16+.02,1.445,.585] for s in (-1,1)],.02,WHITE,.6),cap([-.13,1.06,.665],[.13,1.06,.665],.018,_ink,.0)]
    if not ap:a=np.linspace(0,1,24);o.append(tube(np.stack([.5+.75*np.sin(a*2.6),.2+1.5*a,-.3+0*a],1),.08,q,.03))
    return np.concatenate(o)
@lru_cache(None)
def seed(big):
    r=.24 if big else .11;return mat(shapes.mesh([(_e((0,r*.7,0),(r*1.25,r*.8,r)),rgb('b98a4a') if big else rgb('e8cf8a'),.01)],.03,.05,None,.2),'clay')
