"""Full settings: places with a floor, walls, a light that comes from somewhere, and things at the right size.
Each function returns (prims, light). Pass the light as the third part of the background: bg=(edge, centre, light)."""
import numpy as np
from functools import lru_cache
import shapes,people
from kit import *
from film import mat
V3=lambda *a:np.array(a,float)
def boxes(C,S,col,faces='all',em=.03,gloss=.15):
    """many upright boxes at once; faces: 'all' or a string of x X y Y z Z (lower case is the negative side)"""
    C,S=np.atleast_2d(C).astype(float),np.atleast_2d(S).astype(float);n=len(C);S=np.broadcast_to(S,C.shape);col=np.broadcast_to(col,C.shape);o=[]
    for ax,k in (('x',0),('y',1),('z',2)):
        for sg,nm in ((-1,ax),(1,ax.upper())):
            if faces!='all' and nm not in faces:continue
            i,j=(k+1)%3,(k+2)%3;q=np.zeros((6,3));q[:,k]=sg;q[:,i]=[-1,1,1,-1,1,-1];q[:,j]=[-1,-1,1,-1,1,1];P=np.zeros((n,6,13),np.float32);P[...,0]=5;P[...,1:4]=C[:,None]+q[None]*S[:,None]/2;P[...,4+k]=sg;P[...,8:11]=col[:,None];P[...,11]=em;P[...,12]=gloss;o.append(P.reshape(-1,13))
    return np.concatenate(o)
def panel(p0,du,dv,nu,nv,col,em=.03,gloss=.1):
    """flat rectangle from corner p0 along du and dv"""
    a,b=np.linspace(0,1,nu)[None,:,None],np.linspace(0,1,nv)[:,None,None];X=np.array(p0,float)+a*np.array(du,float)+b*np.array(dv,float);P=surf(X,col,em,gloss);n=np.cross(du,dv);P[:,4:7]=n/np.linalg.norm(n);return P
BOOKS=('7a4bd0','2f8f86','b0486a','3a62c8','c98a3a','8a3a3a','3f7a4a','d0b48a')
# ---------- a grand library ----------
@lru_cache(None)
def _hall():
    r=np.random.default_rng(11);o=[];wd=rgb('8a5430');st=rgb('d8c6a8')*.8;Y0,X0,Z1,Z0=-4.,7.5,16.,-38.;bay=6.;nb=9
    fl=panel((-X0,Y0,Z1),(2*X0,0,0),(0,0,Z0-Z1),9,60,rgb('b89a78')*.55,.02,1.42);o.append(mat(fl,'stone'))
    k=np.arange(-X0+.75,X0,1.5);zz=np.arange(Z0,Z1,1.5);o.append(boxes([(x,Y0+.004,z+.75) for x in k for z in zz],(.035,.004,1.5),rgb('6a5238')*.5,'Y',.02,1.2));o.append(boxes([(0,Y0+.004,z) for z in zz],(2*X0,.004,.035),rgb('6a5238')*.5,'Y',.02,1.2))
    W_=[];B=[];S_=[];K=[];G=[];GS=[]
    for sx in (-1,1):
        for b in range(nb):
            zc=Z1-bay*(b+.5);xw=sx*(X0-.05)
            W_.append(((xw,1.4,zc),(.3,10.8,bay)))                                        # back of the bay
            for lv in range(9):
                y=-3.55+lv*1.17+(.75 if lv>4 else 0);W_.append(((sx*(X0-.62),y,zc),(1.2,.1,bay-1.1)))
                if lv==8:continue
                z=zc-bay/2+.62
                while z<zc+bay/2-.8:
                    w=.13+.12*r.random();h=.72+.27*r.random();dp=.7+.2*r.random()
                    if r.random()<.055:z+=w*2.2;continue
                    B.append((sx*(X0-.2-dp/2),y+.05+h/2,z+w/2));S_.append((dp,h,w*.94));K.append(rgb(BOOKS[r.integers(8)])*(.45+.45*r.random()));G.append((sx*(X0-.2-dp-.004),y+.05+h*(.78 if r.random()<.6 else .3),z+w/2));GS.append((.01,.045,w*.62));z+=w
        for b in range(nb+1):
            z=Z1-bay*b;W_.append(((sx*(X0-.7),1.7,z),(1.45,11.4,.95)))
            y=np.linspace(Y0,6.6,3);o.append(mat(cap([sx*(X0-1.6),Y0+.5,z],[sx*(X0-1.6),6.7,z],.3,st,.03),'stone'));o.append(mat(boxes([(sx*(X0-1.6),Y0+.25,z),(sx*(X0-1.6),7.0,z)],[(1.0,.5,1.0),(.95,.45,.95)],st),'stone'))
        # gallery with a rail
        W_+=[((sx*(X0-1.15),2.72,Z1-bay*(b+.5)),(2.3,.22,bay)) for b in range(nb)];z=np.arange(Z0,Z1,.5);n=len(z);xr=sx*(X0-2.2);o.append(cap(np.stack([0*z+xr,0*z+2.8,z],1),np.stack([0*z+xr,0*z+3.65,z],1),.035,rgb('c89a4a')*.8,.05));o.append(cap(np.stack([0*z+xr,0*z+3.68,z],1),np.stack([0*z+xr,0*z+3.68,z+.5],1),.07,wd*1.2,.04))
    o.append(mat(boxes([a for a,_ in W_],[b for _,b in W_],wd*.62),'wood'));o.append(boxes(B,S_,K,'xXYz' 'Z',.05,.3));o.append(boxes(G,GS,GOLD,'xX',.35,.6))
    # upper walls: the right one is open at the windows, so the sun comes in
    a=np.linspace(0,np.pi,26)
    for sx in (-1,1):
        for b in range(nb):
            zc=Z1-bay*(b+.5);o.append(mat(boxes([(sx*X0,7.4,zc),(sx*X0,8.4,zc-2.35),(sx*X0,8.4,zc+2.35),(sx*X0,11.2,zc)],[(.5,.8,bay),(.5,4.8,1.3),(.5,4.8,1.3),(.5,.9,bay)],st*.8),'plaster'))
            for dz in (-.57,.57):o.append(cap([sx*(X0-.1),7.8,zc+dz],[sx*(X0-.1),10.8,zc+dz],.05,rgb('3a2a1c'),.02))
            for y in (8.8,9.8):o.append(cap([sx*(X0-.1),y,zc-1.7],[sx*(X0-.1),y,zc+1.7],.05,rgb('3a2a1c'),.02))
            q=panel((sx*(X0+.6),7.6,zc-1.8),(0,0,3.6),(0,3.6,0),2,2,rgb('ffe2b0'),.95 if sx>0 else .35,0);o.append(q)
    for b in range(nb+1):
        z=Z1-bay*b;o.append(mat(tube(np.stack([(X0-.2)*np.cos(a),9.2+4.6*np.sin(a),0*a+z],1),.27,st,.04),'stone'))
    zz=np.linspace(Z1,Z0,40);Q=np.stack(np.broadcast_arrays(((X0+.1)*np.cos(a))[None],(9.5+4.7*np.sin(a))[None],zz[:,None]),-1);c=surf(Q,rgb('28407a')*.8,.10,.1);nn=np.stack([-c[:,1],-(c[:,2]-9.5),0*c[:,1]],1);c[:,4:7]=nn/np.linalg.norm(nn,axis=1,keepdims=True);o.append(c)
    th=r.random(260)*2.7+.22;z=Z0+r.random(260)*(Z1-Z0);o.append(sph(np.stack([(X0-.12)*np.cos(th),9.5+4.45*np.sin(th),z],1),.045,GOLD,.95))
    # round window at the far end
    f=np.linspace(0,2*np.pi,60);o.append(mat(boxes([(0,5,Z0-.6)],[(2*X0,22,.4)],rgb('5a4a3a')),'plaster'));R_=np.linspace(0,4.6,6)[:,None]
    d=surf(np.stack(np.broadcast_arrays(R_*np.cos(f),3.4+R_*np.sin(f),Z0-.3),-1),rgb('9fc4ff')*.8,.8,0);o+=[d,tube(np.stack([4.7*np.cos(f),3.4+4.7*np.sin(f),0*f+Z0-.1],1),.3,rgb('c89a4a'),.12)]
    return np.concatenate(o)
def library(u,who=True):
    """long hall of books, sun through the right-hand windows, a turning double helix at the far end"""
    P=[_hall(),duplex(line3((0,-3.4,-32),(0,10.5,-32),80),1.55,-u*.5,em=.42),glow([0,3.2,-35],9,rgb('8fb8ff'),.55),glow([0,-3.6,-31],4.5,rgb('8fb8ff'),.3)]
    P.append(mat(boxes([(0,-3.75,-32)],[(4.6,.5,4.6)],rgb('d8c6a8')*.6),'stone'))
    r=np.random.default_rng(2);q=(r.random((170,3))-.5)*[12,13,34]+[0,2.6,-6];P.append(glow(q+np.stack([np.sin(u*.2+q[:,1]),.3*np.cos(u*.17+q[:,2]),0*q[:,0]],1),.055,rgb('ffe2a8'),.6))
    if who:P.append(person(-2.1,'woman','ff8f8f',.62,-3.66,3.2,skin='tan',hair='dark',style='long',fit='jumper',pose='rest',yaw=np.pi-.25,detail=0))
    return np.concatenate(P),dict(dir=(.62,.76,.14),key=(2.6,1.85,1.05),fill=(.24,.25,.38),shadow=1.,haze=.75,reach=23.,exposure=1.05)
# ---------- the inside of one living cell ----------
def _bend(p,k,a):return a*(shapes._noise(p,k)-.5)
def _cutaway(R,t,col,inner,k=1.1,a=.25,h=.09,open_=.15):
    """round shell with its front taken off; the cut edge shows the thickness"""
    def f(p):
        r=np.linalg.norm(p,axis=1)+_bend(p,k,a);cut=p[:,2]-R*open_-.35*np.sin(p[:,0]*1.1)-.3*np.sin(p[:,1]*1.4+1);return shapes.smin(np.abs(r-R)-t,cut*1.,.0001)*0+np.maximum(np.abs(r-R)-t,cut-.0)
    def paint(p,n,c):
        r=np.linalg.norm(p,axis=1);q=np.clip((R-r)/t*.5+.5,0,1);return col*(1-q[:,None])+inner*q[:,None]
    b=R+t+.3;return shapes.mesh([((f,np.full(3,-b),np.array([b,b,R*open_+.8])),col,.01)],h,.06,paint,.45)
@lru_cache(None)
def _cell():
    r=np.random.default_rng(5);o=[mat(_cutaway(5.6,.17,rgb('e8705f'),rgb('ffb09a'),.8,.5,.11),'tissue')]
    # nucleus and the folded sheets around it
    N=V3(-.9,.35,-.6);nu=_cutaway(1.75,.1,rgb('7a4be0'),rgb('b79aff'),1.4,.12,.055,.12);o.append(mat(place(nu,N),'tissue'))
    for j,w in enumerate(walk(14,46,1.35,.2)):o.append(place(cap(w[:-1],w[1:],.075,rgb(('ff6fc0','5fd0ff','ffd166')[j%3])*.9,.3),N))
    o.append(place(sph([.35,-.3,.1],.48,rgb('c04a9a'),.2),N))
    for i in range(4):
        R=2.25+.36*i
        def f(p,R=R,i=i):
            a=np.arctan2(p[:,1],p[:,0]);q=np.linalg.norm(p,axis=1)+.16*np.sin(a*7+i*1.3+p[:,2]*2)+.1*np.sin(a*13+p[:,2]*3);gap=np.cos(a-(2.5+.12*i))-(.28+.1*i+.12*np.sin(p[:,2]*3));return np.maximum(np.maximum(np.abs(q-R)-.075,-gap*1.2),np.abs(p[:,2]+.1)-(1.15-.1*i))*.8
        q=shapes.mesh([((f,V3(-R-.4,-R-.4,-1.4),V3(R+.4,R+.4,1.3)),rgb('4aa8e0')*(1-.06*i),.01)],.055,.08,None,.4);q=place(q,N);o.append(q)
        v=q[r.integers(0,len(q),190)];o.append(sph(v[:,1:4]+v[:,4:7]*.05,.06,rgb('ffe0b0'),.12))
    # golgi: a stack of curved plates with buds
    G=V3(2.35,1.75,.1)
    for i in range(5):
        def f(p,i=i):q=p-V3(0,(i-2)*.27+.0,0);e=q[:,0]**2*.14;return np.maximum(np.abs(q[:,1]+e-.1)-.075,np.hypot(q[:,0]/(1.45-.12*abs(i-2)),q[:,2]/.85)-1)*.7
        o.append(place(shapes.mesh([((f,V3(-1.8,-1.4,-1.1),V3(1.8,1.2,1.1)),rgb('ffc24a')*(1-.05*i),.01)],.05,.08,None,.45),G,1,rot('z',-.75)))
    a=r.random(16)*6.28;o.append(sph(G+np.stack([1.7*np.cos(a),1.35*np.sin(a),.4*r.random(16)-.1],1),.11+.05*r.random((16)),rgb('ffd98a'),.12))
    # power stations, one cut open, and a skeleton of thin cables
    for (x,y,z),s,an,c in (((3.0,-1.7,.35),.62,.5,True),((.7,-3.3,.1),.5,-.3,False),((-3.6,-2.2,-.1),.55,1.0,True),((-3.9,2.3,-.3),.45,-.7,False),((3.9,.1,-.3),.42,1.4,False),((.6,3.9,-.2),.45,.2,False)):o.append(mito((x,y,z),s,rot('z',an)@rot('x',-.2),c))
    for i in range(26):
        a=i*2.39996;e=V3(5.2*np.cos(a),5.2*np.sin(a),-.9-.6*r.random());b=V3(1.0,-1.1,-.9);t=np.linspace(0,1,24)[:,None];q=lerp(b,e,t)+np.sin(t*np.pi)*V3(np.sin(i)*.5,np.cos(i*2)*.5,-.3);q=q*np.minimum(1,5.35/np.linalg.norm(q,axis=1))[:,None];o.append(tube(q,.035,rgb('8fe0c0')*.8,.1))
    o.append(cap([.8,-1.25,-.7],[1.2,-.95,-.7],.17,rgb('8fe0c0'),.12));o.append(cap([.95,-.9,-.6],[1.05,-1.3,-.6],.17,rgb('8fe0c0'),.12))
    for c,s,q in (((-2.4,-3.5,.3),.42,'8a5ad0'),((2.2,-3.6,.0),.36,'8a5ad0'),((-4.4,.2,.2),.38,'8a5ad0'),((3.6,2.9,-.2),.33,'8a5ad0')):o.append(mat(sph(c,s,rgb(q),.08),'tissue'))
    d=fib(900)*(3.0+2.3*r.random((900,1))**.6);d=d[d[:,2]<.6];o.append(sph(d,.03+.03*r.random(len(d)),rgb('ffd0b8'),.12));return np.concatenate(o)
def cell_inside(u):
    """one cell with its front lifted off: library in the middle, workshops, power stations, packets on the move"""
    o=[_cell()]
    for i in range(9):                                             # packets carried along the cables
        k=(u*.09+i/9)%1;a=i*2.39996*3;e=V3(5.0*np.cos(a),5.0*np.sin(a),-.6);p=lerp(V3(1.0,-1.1,-.2),e,k)+np.sin(k*np.pi)*V3(np.sin(i)*.5,np.cos(i*2)*.5,.3);o.append(sph(p,.15,rgb('ff9fd0'),.25))
    for sg,y in ((1,2.2),(-1,-2.6)):                                # supplies in on the upper left, rubbish out on the lower left
        for i in range(5):
            k=(u*.13+i/5)%1;x=lerp(-8.2,-4.2,k) if sg>0 else lerp(-4.2,-8.2,k);o.append(sph([x,y+.25*np.sin(i*2+u),.9],.17*min(1,6*k,6*(1-k))+.002,rgb('7fe0ff') if sg>0 else rgb('9a8a70'),.3 if sg>0 else .05))
    return np.concatenate(o),dict(dir=(.45,.62,.75),key=(1.5,1.32,1.12),fill=(.30,.22,.42),shadow=.95,haze=0.,reach=8.5,exposure=1.08)
# ---------- a child's room in the morning ----------
@lru_cache(None)
def _nursery():
    wd=rgb('b87a48');o=[];r=np.random.default_rng(3);Y=-3.6;ZB=-6.;XR=8.6
    o.append(boxes([(0,Y-.16,0)],[(26,.2,16)],wd*.12))
    for i in range(24):o.append(mat(boxes([(-11.5+i*.95+.47,Y-.1,0)],[(.935,.2,16)],wd*(.42+.16*r.random()),'Y',.03,1.10),'wood'))
    w=rgb('8fc7c0')*.72;x0,x1,y0,y1=-6.6,-2.6,-.5,4.6                  # window opening in the back wall
    o.append(mat(boxes([((-13+x0)/2,3,ZB),((x1+13)/2,3,ZB),((x0+x1)/2,(Y+y0)/2,ZB),((x0+x1)/2,(y1+10)/2,ZB)],[(x0+13,13.2,.4),(13-x1,13.2,.4),(x1-x0,y0-Y,.4),(x1-x0,10-y1,.4)],w),'plaster'))
    o.append(mat(boxes([(11.6,3,1.5),(-11.6,3,1.5)],[(.4,13.2,15.4)]*2,w),'plaster'));o.append(boxes([(11.35,Y+.35,1.5),(-11.35,Y+.35,1.5)],[(.16,.7,15)]*2,rgb('f4f1ea')*.9))
    wh=rgb('f4f1ea')*.9;o.append(boxes([(0,Y+.35,ZB+.28)],[(26,.7,.16)],wh));o.append(boxes([((x0+x1)/2,y0-.1,ZB+.3),((x0+x1)/2,y1+.12,ZB+.25),(x0-.12,(y0+y1)/2,ZB+.25),(x1+.12,(y0+y1)/2,ZB+.25),((x0+x1)/2,(y0+y1)/2,ZB),((x0+x1)/2,2.7,ZB)],[(4.7,.2,.7),(4.5,.25,.3),(.25,5.2,.3),(.25,5.2,.3),(.12,5.1,.12),(4,.12,.12)],wh))
    sky=panel((-12,-3,ZB-5),(16,0,0),(0,12,0),2,12,rgb('ffffff'),.9,0);sky[:,8:11]=lerp(rgb('ffe6c0'),rgb('8fc4ff'),np.clip((sky[:,2:3]+1)/7,0,1));o.append(sky)
    t=np.linspace(0,1,60)
    for s_,xc in ((-1,x0-.55),(1,x1+.55)):                          # curtains
        x=xc+(t-.5)*1.7;yy=np.linspace(5.2,Y+.5,24)[:,None];X=np.stack(np.broadcast_arrays(x[None],yy,ZB+.75+.17*np.sin(t*34)[None]+.04*np.sin(yy*2)),-1);o.append(mat(surf(X,rgb('f2c879')*.75,.05,.05),'cloth'))
    o.append(cap([x0-1.6,5.3,ZB+.75],[x1+1.6,5.3,ZB+.75],.09,rgb('8a5a34'),.04))
    a=np.linspace(0,2*np.pi,90);R_=np.linspace(0,1,40)[:,None];C=np.broadcast_to(rgb('f0dcc0')*.8,(40,90,3)).copy();C[14:19]=rgb('e08a7a')*.8;C[28:33]=rgb('6fa8c8')*.8;rug=surf(np.stack(np.broadcast_arrays(1.2+5.0*R_*np.cos(a),Y+.05-.03*R_**8,.7+3.6*R_*np.sin(a)),-1),C,.03,.03);rug[:,4:7]=(0,1,0);o.append(mat(rug,'cloth'))
    # chest with books and a bear, framed picture of a helix
    c=rgb('e8e2d4')*.8;o.append(mat(boxes([(6.3,Y+1.3,ZB+1.1)],[(4.0,2.5,1.5)],c),'wood'));o.append(boxes([(6.3,Y+.75,ZB+1.88),(6.3,Y+1.75,ZB+1.88)],[(3.6,.85,.06)]*2,c*1.1));o.append(sph([(6.3+d,Y+y,ZB+1.97) for d in (-.8,.8) for y in (.75,1.75)],.09,GOLD*.8,.1))
    for i,(h,q) in enumerate(((1.0,'b0486a'),(1.2,'3a62c8'),(.9,'2f8f86'),(1.1,'c98a3a'))):o.append(slab((7.1+i*.27,Y+2.56+h/2,ZB+1.1),(.23,h,.8),rgb(q)*.8))
    o+=[slab((3.1,3.7,ZB+.27),(2.3,2.9,.12),rgb('8a5a34')),slab((3.1,3.7,ZB+.34),(1.95,2.55,.04),wh),duplex(line3((3.1,2.7,ZB+.46),(3.1,4.7,ZB+.46),30),.33,0)]
    b=rgb('b98252');bk=rgb('1a1210');e,k=shapes.ell,shapes.cone
    bear=np.concatenate([shapes.mesh([(e((0,.55,0),(.52,.58,.45)),b,.01),(e((0,1.38,.04),(.46,.42,.4)),b,.06),(e((0,1.27,.4),(.2,.16,.14)),rgb('e6c79c'),.04)]+[(e((s*.36,1.74,0),(.16,.16,.09)),b,.04) for s in (-1,1)]+[(k((s*.45,.85,.05),(s*.62,.35,.3),.17,.15),b,.06) for s in (-1,1)]+[(k((s*.28,.12,.2),(s*.4,.12,.75),.21,.2),b,.06) for s in (-1,1)],.035,.05,None,.05),sph([(s*.17,1.46,.4) for s in (-1,1)],.045,bk),sph([0,1.33,.54],.06,bk)])
    o.append(mat(place(bear,(5.3,Y+2.55,ZB+1.2),.95,rot('y',-.25)),'cloth'))
    # building blocks with the four letters
    for i,(x,z,q,an) in enumerate(((-3.6,2.6,'46cd82',.4),(-2.7,3.4,'ff6996',-.3),(5.7,3.0,'50aaff',.7))):o.append(mat(slab((x,Y+.42,z),(.8,.8,.8),rgb(q)*.8,rot('y',an),gloss=.3),'wood'))
    return np.concatenate(o)
def nursery(cot,u):
    """cot: the baby's cot, built lying on its back with the face to +z"""
    s=1.32;o=[_nursery(),place(cot,(1.2,-1.0,.9),s,rot('y',-.42)@rot('x',-np.pi/2))];M=rot('y',-.42)
    for x,y in ((-2.75,-1.85),(3.15,-1.85),(3.15,1.85),(-2.75,1.85)):q=V3(1.2,-1.0,.9)+M@V3(x,0,-y)*s;o.append(cap(q-[0,1.2,0],[q[0],-3.45,q[2]],.16*s,rgb('c98f5a')*.85,.05))
    # a mobile that turns slowly above the cot
    c=V3(-3.3,4.1,-.6);a0=u*.35;o+=[cap(c,c+[0,6,0],.03,rgb('e8e2d4'),.05),sph(c,.14,GOLD,.1)]
    for i in range(5):
        a=a0+i*2*np.pi/5;e=c+V3(1.7*np.cos(a),0,1.7*np.sin(a));h=1.0+.25*np.sin(i*2);b=e-[0,h,0];o+=[cap(c,e,.045,rgb('c98f5a'),.04),cap(e,b,.018,rgb('e8e2d4'),.05)]
        if i%2==0:o.append(duplex(line3(b,b-[0,1.0,0],16),.2,u*.6+i,em=.1))
        else:o.append(sph(b-[0,.25,0],.27,(rgb('ffd25e'),rgb('ff9fc0'))[i//2%2],.08))
    r=np.random.default_rng(4);q=(r.random((90,3))-.5)*[12,8,8]+[-1,1,-1];o.append(glow(q+.2*np.sin(u*.3+q),.03,rgb('fff0cc'),.55))
    return np.concatenate(o),dict(dir=(-.40,.40,-.70),key=(3.2,2.3,1.4),fill=(.40,.38,.44),shadow=1.,haze=.2,reach=19.,exposure=.98)
