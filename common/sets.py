"""The handmade miniature: four small worlds of painted wood, clay, felt and yarn, photographed with a macro lens.
Each function returns (prims, light). Pass the light as the third part of the background: bg=(edge, centre, light)."""
import numpy as np
from functools import lru_cache
import shapes,people
from kit import *
from film import mat,lamp,rimlight,glow
from mini import *
C_=lambda h,k=1.:rgb(h)*k
V3=lambda *a:np.array(a,float)
BRASS=C_('d9a94e');CREAM=C_('efe2c4',.85);WALNUT=C_('6b3f28');HONEY=C_('b9793f')
BASES=(C_('e8685a'),C_('f2c14e'),C_('6fbf8b'),C_('5aa9d6'))
def bayM(p):
    """turn for a bay at angle p round the room (0 = straight ahead): x along the wall, z towards the middle"""
    return np.array([[np.cos(p),0,-np.sin(p)],[0,1,0],[np.sin(p),0,np.cos(p)]])
def polar(R,p,y):p=np.asarray(p,float);return np.stack([R*np.sin(p),np.broadcast_to(y,p.shape),-R*np.cos(p)],-1)
# ---------- 1. the library: a round miniature reading hall under a dome ----------
RW,FY=12.,-4.
def _lantern(o,p,s=1.,power=1.,reach=4.6,light=True):
    p=np.array(p,float);r=.2*s
    o.append(sph(p,r,C_('ffb65a'),1.45));o.append(lathe([(.02,-.36),(.2,-.32),(.24,-.24),(.1,-.23)],BRASS,p,14,I3*s,.1,.8) )
    o.append(lathe([(.26,.22),(.22,.3),(.07,.38),(.03,.46)],BRASS,p,14,I3*s,.1,.8))
    for a in range(4):
        d=np.array([np.cos(a*1.571+.6),0,np.sin(a*1.571+.6)])*.235*s;o.append(cap(p+d-[0,.25*s,0],p+d+[0,.25*s,0],.017*s,BRASS*.8,.08))
    o.append(glow(p,.6*s,C_('ff9a3c'),.16*power))
    if light:o.append(lamp(p,C_('ff9d45')*1.05*power,reach))
@lru_cache(None)
def _hall():
    r=np.random.default_rng(11);o=[];step=np.radians(15.5);bays=[step*(i+.5) for i in range(-8,8)]
    W=[];S=[];K=[];Ms=[]                                   # painted wooden pieces
    B=[];BS=[];BK=[];BM=[]                                 # cloth-bound books
    G=[];GS=[];GM=[]                                       # gold bands
    books=[C_(h) for h in ('1f6f72','8e2f3c','c98a2e','2c4a7c','4f7a52','6e3f6a','d8c49a','b5573a','23565e','a33b46')]
    def put(lst,p,q,size):return bayM(p)@np.array(q,float)
    def block(p,q,size,col,M=I3):
        B_=bayM(p);W.append(polar(RW-q[2],p,q[1])+B_[:,0]*q[0]);S.append(size);K.append(col);Ms.append(B_@M)
    bw=RW*step
    for p in bays:
        block(p,(0,1.2,-.15),(bw+.1,10.6,.2),WALNUT*.45)
        for y in (-3.86,-2.66,-1.46,-.26,.94,2.14,3.34,4.54,5.74):
            block(p,(0,y,.45),(bw-.34,.13,.95),WALNUT*(1.05+.15*r.random()))
            block(p,(0,y,.95),(bw-.36,.09,.05),BRASS*.55)
            if y in (.94,5.74):continue
            x=-bw/2+.27;B_=bayM(p)
            while x<bw/2-.3:
                w=.14+.13*r.random();h=.70+.3*r.random();dp=.55+.12*r.random();u=r.random()
                if u<.04:x+=.3;continue
                if u>.965 and x<bw/2-1.:          # a few books laid flat
                    hh=0
                    for k in range(int(2+r.random()*3)):
                        t=.13+.07*r.random();c=books[r.integers(10)]*.85;B.append(polar(RW-.5,p,y+.07+hh+t/2)+B_[:,0]*(x+.38));BS.append((.7-.05*k,t,.55));BK.append(c);BM.append(B_@rot('y',.3*r.random()-.15));hh+=t
                    x+=.82;continue
                lean=0.
                if u>.93:lean=.22*(1 if r.random()>.5 else -1);x+=.09
                c=books[r.integers(10)]*(.7+.4*r.random());q=polar(RW-.32-dp/2-.1*r.random(),p,y+.07+h/2)+B_[:,0]*(x+w/2);M=B_@rot('z',lean)
                B.append(q);BS.append((w*.92,h,dp));BK.append(c);BM.append(M)
                for yy in ((.34,.27) if r.random()<.5 else (.28,)) if r.random()<.8 else ():
                    G.append(q+M@np.array([0,yy*h,dp/2+.004]));GS.append((w*.74,.035,.012));GM.append(M)
                if r.random()<.45:G.append(q+M@np.array([0,-.12*h,dp/2+.004]));GS.append((w*.55,.17,.012));GM.append(M)
                x+=w+(.1 if lean else .005)
        # little arch over each bay
        a=np.linspace(0,np.pi,24);x=-(bw/2-.2)*np.cos(a);y=6.05+.85*np.sin(a);o.append(mat(sweep(np.stack([polar(RW-.75,p,yy)+bayM(p)[:,0]*xx for xx,yy in zip(x,y)]),.17,.17,CREAM*.8,up=bayM(p)[:,2],k=10,gloss=.3),'paint'))
    for i in range(-8,9):                                 # turned columns between the bays
        p=step*i;c=polar(RW-1.02,p,0)
        o.append(mat(lathe([(.36,FY),(.36,FY+.28),(.27,FY+.36),(.3,FY+.5),(.2,FY+.62),(.23,-1.2),(.18,1.45),(.3,1.55),(.3,1.7)],C_('2f6f70'),(c[0],0,c[2]),18,gloss=.55),'paint'))
        o.append(mat(lathe([(.26,1.9),(.2,2.05),(.19,3.6),(.14,5.55),(.24,5.7),(.2,5.85),(.33,5.95),(.33,6.15)],C_('2f6f70'),(c[0],0,c[2]),18,gloss=.55),'paint'))
        for y in (FY+.62,1.45,2.05,5.6):o.append(torus((c[0],y,c[2]),.24,.035,BRASS,rot('x',np.pi/2),24,8,gloss=.85))
    # the gallery: deck, brass rail, small balusters
    a=np.linspace(-step*8,step*8,260)
    o.append(mat(sweep(polar(RW-.8,a,1.8),.8,.1,HONEY*.6,up=(0,1,0),k=10,gloss=.3,caps=False),'wood'))
    o.append(sweep(polar(RW-1.62,a,1.8),.06,.13,BRASS*.7,up=(0,1,0),k=10,gloss=.85,caps=False))
    o.append(sweep(polar(RW-1.62,a,2.62),.055,.055,BRASS,up=(0,1,0),k=10,gloss=.9,caps=False))
    ab=np.arange(-step*8,step*8,step/5);o.append(cap(polar(RW-1.62,ab,1.9),polar(RW-1.62,ab,2.6),.026,BRASS*.85,.06));o.append(sph(polar(RW-1.62,ab,2.25),.055,BRASS,.06))
    a=np.linspace(-step*8,step*8,260)
    for y,rr,col in ((6.95,.3,WALNUT*1.2),(7.3,.14,BRASS*.7)):o.append(mat(sweep(polar(RW-.55,a,y),rr,rr,col,up=(0,1,0),k=10,gloss=.6,caps=False),'paint'))
    o.append(mat(blocks(W,S,K,.035,np.array(Ms),gloss=.32),'wood'));o.append(mat(blocks(B,BS,BK,.045,np.array(BM),em=.035,gloss=.22),'paper'));o.append(blocks(G,GS,BRASS*1.15,.004,np.array(GM),em=.16,gloss=.8))
    o.append(mat(lathe([(RW+.35,7.),(RW+.35,FY)],WALNUT*.35,n=96,a0=-np.pi/2-step*8.2,a1=-np.pi/2+step*8.2),'paper'))
    # the dome, open at the top, with gilded ribs and stars
    th=np.linspace(0,1.29,16);dr=lambda t:(RW+.35)*np.cos(t);dy=lambda t:7.+6.4*np.sin(t)
    o.append(mat(lathe([(dr(t),dy(t)) for t in th[::-1]],C_('1d2c5e'),n=96,gloss=.12),'paper'))
    for i in range(-11,12):
        p=step*i;P=np.stack([polar(dr(t)-.14,p,dy(t)) for t in th]);o.append(mat(sweep(P,.15,.15,CREAM*.7,up=bayM(p)[:,0],k=8,gloss=.3),'paint'))
        o.append(sweep(np.stack([polar(dr(t)-.3,p,dy(t)) for t in th]),.035,.035,BRASS,up=bayM(p)[:,0],k=6,em=.12,gloss=.9))
    for t in (.62,1.29):
        a=np.linspace(-np.pi,np.pi,140);o.append(sweep(polar(dr(t)-.25,a,dy(t)),.13,.13,BRASS*.8,up=(0,1,0),k=8,em=.1,gloss=.85,caps=False))
    t=.06+r.random(240)*1.1;p=r.random(240)*5.2-2.6;o.append(sph(polar(dr(t)-.1,p,dy(t)),.022+.055*r.random(240)**4,C_('ffd98a'),1.1))
    # inlaid floor of small wooden tiles in rings
    W=[];S=[];K=[];Ms=[]
    tones=[C_(h) for h in ('b97a45','8f5a34','a86c3c','c89058','7a4a2c')]
    rho=2.9;ring=0
    while rho<RW-.2:
        d=.62;n=int(2*np.pi*rho/.92)
        for i in range(n):
            p=(i+.5*(ring%2))*2*np.pi/n;W.append(polar(rho+d/2,p,FY-.06+.012*r.random()));S.append((2*np.pi*rho/n-.035,.12,d-.035));K.append(tones[(ring%2)*2+int(r.random()*2)]*(.9+.2*r.random()));Ms.append(bayM(p))
        rho+=d;ring+=1
        if ring in (3,9):
            a=np.linspace(-np.pi,np.pi,160);o.append(sweep(polar(rho+.07,a,FY),.08,.03,BRASS,up=(0,1,0),k=8,gloss=.8,caps=False));rho+=.16
    o.append(mat(blocks(W,S,K,.03,np.array(Ms),em=.02,gloss=.5),'wood'))
    o.append(lathe([(RW,FY-.3),(0,FY-.1)],C_('2a1a12'),n=64))
    # felt rug and the turned plinth of the helix
    rug=lathe([(3.05,FY),(2.95,FY+.09),(2.55,FY+.12),(0,FY+.12)],C_('8e2f3c',.85),n=72);o+=[mat(rug,'cloth'),torus((0,FY+.12,0),2.75,.05,C_('d9b36a'),rot('x',np.pi/2),96,8),torus((0,FY+.12,0),2.3,.03,C_('e8d9b4'),rot('x',np.pi/2),96,8)]
    o.append(mat(lathe([(1.95,FY+.1),(1.95,FY+.42),(1.82,FY+.5),(1.78,FY+.56),(1.6,FY+.6),(1.6,FY+.95),(1.72,FY+1.02),(1.66,FY+1.12),(1.4,FY+1.17),(0,FY+1.19)],WALNUT*1.25,n=64,gloss=.6),'paint'))
    for y,R in ((FY+.46,1.87),(FY+1.05,1.73)):o.append(torus((0,y,0),R,.05,BRASS,rot('x',np.pi/2),96,8,em=.1,gloss=.9))
    # lanterns: on the gallery columns, and two on the floor
    for i in (-6,-4,-2,2,4,6):_lantern(o,polar(RW-1.62,step*i,3.35),1.15,1.,3.8)
    for i in (-7,-5,-3,-1,1,3,5,7):
        _lantern(o,polar(RW-1.62,step*i,.75),1.0,.8,3.4,abs(i) in(1,3,5))
        o.append(cap(polar(RW-1.62,step*i,1.02),polar(RW-1.62,step*i,1.72),.014,BRASS*.6,.05))
    # a ladder against the shelves, a reading table with an open book and a candle, stacks of books
    p=-step*2.9;B_=bayM(p);foot=polar(RW-3.1,p,FY);top=polar(RW-1.7,p,1.9)
    for s in (-.5,.5):o.append(mat(sweep(np.linspace(foot,top+[0,.5,0],2)+B_[:,0]*s,.07,.07,HONEY,up=B_[:,2],k=8,gloss=.5),'wood'))
    for k in np.linspace(.08,.92,11):q=lerp(foot,top,k);o.append(cap(q-B_[:,0]*.5,q+B_[:,0]*.5,.045,HONEY*.9,.04))
    t=np.array([4.7,FY,4.6])
    o.append(mat(lathe([(.55,0),(.5,.1),(.14,.18),(.11,1.15),(.3,1.3),(1.15,1.32),(1.18,1.42),(1.1,1.47),(0,1.47)],HONEY*.8,t,40,gloss=.6),'wood'))
    bk=place(open_book('8e2f3c',3),(0,0,0),.33,rot('x',-np.pi/2+.12));o.append(place(bk,t+[-.15,1.55,.2],1,rot('y',-.35)))
    o.append(cap(t+[.72,1.5,-.45],t+[.72,1.92,-.45],.09,CREAM,.25));o.append(sph(t+[.72,2.09,-.45],.075,C_('ffd070'),2.5));o.append(glow(t+[.72,2.1,-.45],.55,C_('ffa040'),.6));o.append(lamp(t+[.72,2.25,-.3],C_('ffa04a')*1.3,3.6))
    for base,n in (((-6.6,FY,1.2),7),((6.8,FY,.4),5),((6.3,FY,4.6),3)):
        h=0
        for k in range(n):
            th_=.22+.12*r.random();c=books[r.integers(10)];M=rot('y',r.random()*.7-.35);q=np.array(base)+[.08*r.random(),h+th_/2,.08*r.random()]
            o.append(mat(blocks([q],[(1.25-.07*k,th_,.9)],c,.07,M),'paper'));o.append(blocks([q+M@np.array([.03,0,.02])],[(1.2-.07*k,th_-.09,.9)],CREAM,.02,M));o.append(blocks([q+M@np.array([-.35,0,.452])],[(.06,th_*.9,.012)],BRASS,.004,M,em=.1,gloss=.8));h+=th_
    # things close to the lens
    for s in (-1,1):
        q=(s*6.7,3.3,8.0);_lantern(o,q,1.15,.9,3.2);o.append(cap(np.add(q,[0,.8,0]),np.add(q,[0,4,0]),.04,BRASS*.6,.05))
    return np.concatenate(o)
def library(u,who=True,centre=True):
    """round reading hall under an open dome; the sun falls on a turning double helix in the middle (centre=False leaves the plinth free)"""
    P=[_hall()]+([] if not centre else [helix((0,FY+1.35,0),1.45,8.9,2.05,-u*.45,BASES,C_('f3dcae',.85),rr=.2,em=.30)])
    P+=[glow([0,.4,-.8],4.4,C_('6fb8ff'),.16),glow([0,3.8,-.8],3.4,C_('8fd0ff'),.10),lamp((0,-.4,2.3),C_('8fc8ff')*.8,6.5),lamp((0,3.8,2.2),C_('a8d4ff')*.6,6.5),lamp((0,-1.,-3.5),C_('7ab8ff')*1.1,10.)]
    r=np.random.default_rng(2);q=(r.random((150,3))-.5)*[8,13,10]+[0,2.4,1];P.append(glow(q+np.stack([np.sin(u*.2+q[:,1]),.3*np.cos(u*.17+q[:,2]),0*q[:,0]],1),.035,C_('ffe2a8'),.8))
    if who:
        base=np.array([-3.75,FY,2.5]);P.append(person(base[0],'girl','f0b436',.92,base[1]+.42,base[2],skin='olive',hair='dark',style='bob',fit='dress',pose='talk',yaw=np.pi-1.05,turn=0,detail=0))
        q=base+[-1.15,.45,.5];_lantern(P,q,.8,1.1,3.4);P.append(lamp(base+[.6,2.9,2.4],C_('ffca8a')*2.6,5.));P.append(lamp(base+[1.8,3.2,-.6],C_('ffe0b0')*2.6,4.4))
    P.append(rimlight((-.3,.5,-1.),C_('ffc27a')*.8))
    return np.concatenate(P),dict(dir=(-.13,1,.09),key=(2.7,2.1,1.35),fill=(.105,.11,.24),shadow=1.,haze=.11,reach=17.,exposure=1.0)
# ---------- 2. the cell: a felt bowl on a work table, everything inside modelled by hand ----------
TZ=-2.75
_IN=[(0,-2.2),(1.8,-2.17),(3.4,-2.0),(4.4,-1.68),(5.1,-1.15),(5.45,-.5),(5.56,.05)]
def zf(x,y):
    """height of the bowl's floor under a point"""
    r=np.hypot(x,y);return np.interp(r,*zip(*_IN))
UP=rot('x',np.pi/2)                                                   # turns the lathe's axis towards the camera
wobR=lambda a:1+.022*np.sin(a*5+1)+.014*np.sin(a*11+2)
def on(x,y,h=0.):return np.array([x,y,zf(x,y)+h])
def mito(o,c,an,L,R,cut,r):
    d=np.array([np.cos(an),np.sin(an),0]);n=np.array([-d[1],d[0],0]);c=on(c[0],c[1],0)
    if cut:
        a=np.linspace(0,2*np.pi,80);hl=L/2-R
        st=lambda rr:np.stack([c+d*(np.clip(np.cos(t)*4,-1,1)*hl+np.cos(t)*rr)+n*np.sin(t)*rr for t in a])
        floor=np.stack([c+d*t+[0,0,.12] for t in np.linspace(-hl,hl,12)]);o.append(mat(sweep(floor,R-.05,.2,C_('b5471f'),k=20),'clay'))
        wall=st(R-.02)+[0,0,.36];o.append(mat(sweep(wall,.14,.34,C_('e9772b'),k=14,gloss=.3,caps=False),'clay'))
        o.append(stitches(wall,CREAM*1.1,.11,.11,.022,(0,0,.34)))
        s=np.linspace(-1,1,140);tri=np.arcsin(np.sin(s*np.pi*3.3)*.985)/(np.pi/2)
        fold=np.stack([c+d*(x*(hl+R*.45))+n*(y*(R-.3))+[0,0,.45] for x,y in zip(s,tri*np.sqrt(np.clip(1-.55*s*s,0,1)))])
        o.append(mat(sweep(fold,.085,.16,C_('ffc98a'),k=10,gloss=.25),'clay'))
        ang=r.random(14)*6.28;o.append(sph([c+d*(np.cos(q)*hl*1.1)+n*np.sin(q)*(R*.55)+[0,0,.36] for q in ang],.04,C_('ffe2b0'),.2))
    else:
        path=np.stack([c+d*t+[0,0,R*.72] for t in np.linspace(-L/2+R,L/2-R,14)]);o.append(mat(sweep(path,R,R*.74,C_('e9772b'),k=22,gloss=.35),'clay'))
        top=path+[0,0,R*.74];o.append(stitches(top+np.sin(np.linspace(0,9,len(top)))[:,None]*n*R*.18,CREAM*1.1,.12,.1,.022,(0,0,.005)))
@lru_cache(None)
def _cell():
    r=np.random.default_rng(5);o=[]
    # the table: walnut boards, and a few things of the trade at the edges
    ys=np.arange(-18,18.5,3.6);o.append(mat(blocks([(0,y,TZ-.3) for y in ys],(48,3.585,.6),[C_('3f251a',.95+.1*r.random()) for _ in ys],.015,gloss=.3),'wood'))
    # the wall of the cell: padded felt outside, soft pink felt inside, a rolled and stitched rim
    out_=[(3.2,TZ),(4.9,-2.35),(5.7,-1.7),(6.02,-.8),(5.98,-.05),(5.8,.2)]
    shell=lathe(out_,C_('c9503f'),n=200,M=UP,wob=wobR,gloss=.05);o.append(mat(shell,'cloth'))
    inner=lathe(_IN[::-1][:-1]+[(.01,-2.2)],np.array([C_('b9524a'),C_('d9776a'),C_('e8998a'),C_('eeaa98'),C_('f0b4a0'),C_('f0b6a2'),C_('f0b6a2')]),n=200,M=UP,wob=wobR,gloss=.04);o.append(mat(inner,'cloth'))
    a=np.linspace(0,2*np.pi,240);rim=torus((0,0,.1),5.72,.27,C_('dd6a52'),n=240,k=18,wob=wobR,gloss=.05);o.append(mat(rim,'cloth'))
    w=wobR(-a)
    for R,z,col in ((5.72,.375,CREAM*1.15),):o.append(stitches(np.stack([R*w*np.cos(a),R*w*np.sin(a),0*a+z],1),col,.2,.15,.033))
    o.append(stitches(np.stack([5.27*w*np.cos(a),5.27*w*np.sin(a),0*a-.72],1),CREAM*.8,.09,.13,.018))
    o+=[fuzz(rim,6500,.062,.0055,col_jit=.12,seed=3),fuzz(shell,2500,.07,.0055,col_jit=.12,seed=4)]
    # nucleus: a purple clay bowl, its pores, and the DNA as two-ply yarn
    N=np.array([-1.0,.45,0.]);z0=zf(*N[:2])
    o.append(mat(lathe([(1.55,z0-.05),(1.98,z0+.45),(2.08,-.95),(2.02,-.55)],C_('6f4bb8'),N*[1,1,0],120,UP,gloss=.3),'clay'))
    o.append(mat(lathe([(1.82,-.55),(1.74,-1.05),(1.4,-1.5),(.8,-1.68),(.01,-1.72)],C_('b59ade'),N*[1,1,0],120,UP,gloss=.08),'cloth'))
    o.append(mat(torus(N+[0,0,-.55],1.93,.17,C_('8a63d2'),n=140,k=16,gloss=.35),'clay'))
    a=np.linspace(0,2*np.pi,120);o.append(stitches(N+np.stack([1.93*np.cos(a),1.93*np.sin(a),0*a-.375],1),CREAM*1.1,.13,.11,.024))
    for i in range(20):
        q=(i+.25)/20*2*np.pi;nr=np.array([np.cos(q),np.sin(q),0]);M=np.stack([[-nr[1],nr[0],0],[0,0,1],nr],1)
        o.append(torus(N+nr*2.06+[0,0,-1.05-.22*(i%2)],.14,.045,C_('d9c4f5'),M,18,8,em=.08))
    cols=[(C_('e8558f'),C_('ffb0cc')),(C_('2fa8b8'),C_('a8e6ea')),(C_('f2b52e'),C_('ffe39a'))]
    for j in range(9):
        cen=N[:2]+.95*np.array([np.cos(j*2.4),np.sin(j*2.4)])*np.sqrt((j+.5)/9)*1.1;a=np.linspace(0,2*np.pi*(.75+.2*r.random()),70)+r.random()*6
        R=.34+.3*r.random();p=np.stack([cen[0]+R*np.cos(a)*(1+.3*np.sin(2.3*a+j)),cen[1]+R*np.sin(a)*(1+.25*np.cos(1.7*a)),-1.28+.2*np.sin(a*1.9+j)+.06*j],1)
        d=np.linalg.norm(p[:,:2]-N[:2],axis=1);p[:,:2]=N[:2]+(p[:,:2]-N[:2])*np.minimum(1,1.55/(d+1e-9))[:,None]
        o.append(mat(twist(p,.05,*cols[j%3],.36,thick=.05),'cloth'))
    nl=sph(N+[.45,-.35,-1.05],.42,C_('b0366e'),.08);o.append(mat(nl,'cloth'));d=fib(1500);o.append(cap(N+[.45,-.35,-1.05]+d*.4,N+[.45,-.35,-1.05]+d*(.45+.07*r.random((1500,1)))+(r.random((1500,3))-.5)*.12,.007,C_('d8609a'),.1))
    # folded sheets beside the nucleus, studded with ribosomes
    for i,(R,a0,a1) in enumerate(((2.42,1.55,4.65),(2.92,1.75,4.45),(3.42,2.05,4.2),(3.9,2.45,3.85))):
        t=np.linspace(a0,a1,110);q=R+.17*np.sin(t*7+i*1.7)+.07*np.sin(t*13+i);x=N[0]+q*np.cos(t);y=N[1]+q*np.sin(t)
        h=.56-.045*i;taper=np.clip(np.minimum(t-a0,a1-t)*4,.45,1);P=np.stack([x,y,zf(x,y)+h*taper],1)
        col=C_(('2f9db0','3aaec0','2b8fa6','46b7c4')[i]);sh=sweep(P,.14*taper,h*taper,col,k=18,gloss=.18);o.append(mat(sh,'clay'))
        o.append(stitches(P+np.stack([0*x,0*x,h*taper],1),C_('bfeef0'),.09,.11,.018,(0,0,.004)))
        k=np.arange(3,108,3);nr=unit(np.stack([np.cos(t[k]),np.sin(t[k]),0*t[k]],1))
        for side,zz in ((1,.62),(-1,.82),(1,.2),(-1,.3)):
            jj=k
            o.append(sph(P[jj]+nr*side*(.15*taper[jj])[:,None]+np.stack([0*t[jj],0*t[jj],h*taper[jj]*(zz*1.6-.55)+.03*r.random(len(jj))],1),.062,C_('ffe0b8'),.14))
    # the stack that packs and posts (Golgi)
    G=np.array([2.45,1.75,0.]);stack=unit(np.array([.62,.55,0]));side=np.array([stack[1],-stack[0],0])
    for i in range(5):
        t=np.linspace(-1,1,50);Lh=1.45-.16*abs(i-1.5);P=G+stack*((i-2)*.42)+side*(t*Lh)[:,None]+stack*((t*t)*.55)[:,None];P[:,2]=zf(P[:,0],P[:,1])+.34+.02*i
        o.append(mat(sweep(P,.13+.07*np.abs(t)**6,.3+.04*np.abs(t)**6,C_(('e0962a','eaa82e','f2b935','f6c648','f9d263')[i]),k=18,gloss=.3),'clay'))
        o.append(stitches(P,C_('fff0c4'),.1,.1,.019,(0,0,.31)))
    for k,(dx,dy_,s) in enumerate(((1.15,-.95,.2),(1.55,-.45,.15),(-.55,1.75,.17),(1.9,.75,.14),(1.1,1.55,.21),(.45,1.95,.13))):
        q=on(G[0]+dx,G[1]+dy_,s+.05);o.append(mat(sph(q,s,C_('f6c04a'),.14),'clay'))
    # power stations
    for c,an,L,R,cut in (((2.9,-1.75),.5,2.55,.72,True),((-3.55,-2.35),-.55,2.0,.58,True),((.45,-3.75),-.15,1.55,.4,False),((-3.55,2.75),.75,1.5,.39,False),((4.25,.0),1.45,1.4,.36,False),((.35,4.05),.12,1.45,.37,False)):mito(o,c,an,L,R,cut,r)
    # cables of waxed thread from one hub, and the hub
    H=np.array([1.15,-.85])
    for i in range(22):
        a=i*2.39996;e=np.array([5.15*np.cos(a),5.15*np.sin(a)]);t=np.linspace(0,1,40)[:,None];p=H+(e-H)*t+np.sin(t*np.pi)*np.array([np.sin(i),np.cos(i*2)])*.45
        P=np.c_[p,zf(p[:,0],p[:,1])+.09];o.append(mat(twist(P,.022,C_('7fd1b4'),C_('a8e8d0'),.3,thick=.026),'cloth'))
    for d in ((.28,.12,0),(-.1,.26,.1)):
        for k in range(8):
            q=k/8*6.283;e=unit(np.array([-d[1],d[0],0.]));f2=np.array([0,0,1.]);off=(e*np.cos(q)+f2*np.sin(q))*.14
            c=on(*H,.32);o.append(cap(c+off-np.array(d)*1.2+[0,0,d[2]],c+off+np.array(d)*1.2+[0,0,d[2]],.045,C_('e8f4d8'),.12))
    # balls of wool and glass marbles resting about, and many tiny beads: a crowded place
    for c,s in (((-2.45,-3.85),.36),((2.35,-3.55),.3),((-4.45,.15),.34),((3.55,3.0),.3),((-1.5,3.9),.22),((4.4,-2.2),.24)):
        q=on(*c,s*.8);o.append(sph(q,s,C_('8a56c0'),.06));o.append(mat(sph(q,s*1.001,C_('8a56c0'),.06),'cloth'));d=fib(int(s*2600));o.append(cap(q+d*s*.96,q+d*s*1.06+(r.random((len(d),3))-.5)*.14,.006,C_('b98ae6'),.1))
    n=900;rr=5.2*np.sqrt(r.random(n));a=r.random(n)*6.283;x,y=rr*np.cos(a),rr*np.sin(a);keep=np.hypot(x-N[0],y-N[1])>2.15
    x,y=x[keep],y[keep];s=.035+.04*r.random(len(x))**2;pal=np.array([C_(h) for h in ('e8b4a0','c98a9a','f4dcc0','b8a8d0','9fc8c0')])
    o.append(sph(np.stack([x,y,zf(x,y)+s],1),s,pal[r.integers(5,size=len(x))],.1))
    # bits of the trade on the table: a spool of thread, buttons, offcuts
    sp=(8.9,5.0,TZ);o.append(mat(lathe([(1.0,0),(1.0,.22),(.6,.3),(.6,1.3),(1.0,1.38),(1.0,1.6),(.22,1.62),(.2,1.3)],HONEY,sp,48,UP,gloss=.5),'wood'))
    for k in range(15):o.append(mat(torus(np.add(sp,(0,0,.36+k*.064)),.72,.045,C_('2f9db0',.8+.3*r.random()),n=48,k=8),'cloth'))
    for p,s,col in (((-6.9,-6.1),.5,'2f9db0'),((-8.4,6.0),.4,'f2b935'),((9.6,-4.6),.62,'e8558f'),((8.2,-6.0),.38,'7fd1b4'),((10.9,3.0),.3,'f2b935')):
        o.append(mat(lathe([(s*.8,0),(s,.08),(s,.2),(s*.86,.25),(s*.7,.16),(0,.14)],C_(col,.9),(p[0],p[1],TZ),40,UP,gloss=.6),'paint'))
        for d in (-1,1):o.append(sph((p[0]+d*s*.22,p[1],TZ+.15),s*.12,C_('2a1a12'),0))
    return np.concatenate(o)
def _cord(pts):
    pts=np.array(pts,float);t=np.linspace(0,len(pts)-1,120);i=np.clip(t.astype(int),0,len(pts)-2);f=(t-i)[:,None];return pts[i]*(1-f)+pts[i+1]*f
@lru_cache(None)
def _waste(col):
    """a crumpled scrap of used wrapping"""
    def f(p):
        r=np.linalg.norm(p,axis=1);return (r-.8-1.1*(shapes._noise(p,2.6)-.5)-.12*(shapes._noise(p,5.5)-.5))*.6
    return mat(shapes.mesh([((f,np.full(3,-1.7),np.full(3,1.7)),C_(col),.01)],.11,.04,None,.05),'paper')
def cell_inside(u):
    """a felt cell with its front lifted off, on a work table"""
    o=[_cell()]
    H=np.array([1.15,-.85])
    for i in range(10):                                            # parcels carried along the cables
        k=(u*.06+(i*.618)%1)%1*.8+.12;a=i*2.39996;e=np.array([5.15*np.cos(a),5.15*np.sin(a)]);p=H+(e-H)*k+np.sin(k*np.pi)*np.array([np.sin(i),np.cos(i*2)])*.45
        q=on(*p,.31);col=C_(('e8558f','f2b935','ff8a5c')[i%3]);o.append(sph(q,.2,col,.1));o.append(torus(q,.2,.028,CREAM*1.1,rot('y',1.1)@rot('x',i),24,6))
        for s_ in (-.09,.09):o.append(sph(q+[s_,-.02,-.2],.07,C_('3a2a50'),.02))
    for sg,pts,kind in ((1,[(-10.6,2.9,TZ+.3),(-7.6,2.15,TZ+.35),(-5.75,1.75,.48),(-4.75,1.45,-.6),(-4.0,1.1,-1.25)],0),(-1,[(-3.9,-.95,-1.3),(-4.85,-1.7,-.7),(-5.6,-2.65,.46),(-7.3,-4.05,TZ+.4),(-10.9,-5.1,TZ+.3)],1)):
        P=_cord(pts);o.append(mat(twist(P,.028,C_('e8d2a0'),C_('b89a68'),.28,thick=.032),'cloth'));n=len(P)
        for i in range(6):
            k=(u*.07+i/6)%1;j=k*(n-1);a=int(j);q=lerp(P[a],P[min(a+1,n-1)],j-a)+[0,0,.06]
            fade=min(1,8*k,8*(1-k))
            if kind==0:o.append(sph(q,.23*fade+.01,C_('49b4e8'),.22));o.append(torus(q,.232*fade+.012,.022,BRASS,rot('y',1.2),24,6,gloss=.9))
            else:
                for m_,(dx,dy_,s) in enumerate(((0,0,.23),(.2,.12,.14),(-.19,-.09,.15))):o.append(place(_waste(('b7ab97','93897a','a8917c')[(m_+i)%3]),q+[dx*fade,dy_*fade,0],s*fade+.01,rot('z',i*2.+m_)@rot('x',i+m_*1.7)))
    o.append(rimlight((.7,.3,.45),C_('7fb0ff')*.55))
    return np.concatenate(o),dict(dir=(-.55,.50,.62),key=(2.35,1.9,1.38),fill=(.27,.26,.40),shadow=1.,haze=0.,reach=13.,exposure=1.04)
# ---------- 3. a newborn asleep: a doll's-house room in morning light ----------
def _star(c,r,col,M=I3):
    a=np.linspace(0,2*np.pi,121);rr=r*(.72+.28*np.cos(a*5));path=np.stack([rr*np.sin(a)*.62,rr*np.cos(a)*.62,0*a],1)@M.T+c
    o=[mat(sweep(path,r*.36,r*.22,col,up=M[:,2],k=10,gloss=.04,caps=False),'cloth'),mat(sph(c,r*.45,col,.05),'cloth')]
    return o
@lru_cache(None)
def _nursery():
    o=[];r=np.random.default_rng(3);Y=-3.6
    # floor boards, a braided felt rug, a painted wall with its skirting
    W=[];S=[];K=[]
    for i in range(30):
        x=-14+i*.95;z=-12+r.random()*4
        while z<9:
            L=4+r.random()*4;W.append((x,Y-.12,z+L/2));S.append((.93,.22,L-.03));K.append(C_('9a6238',.75+.4*r.random()));z+=L
    o.append(mat(blocks(W,S,K,.035,gloss=.4),'wood'))
    a=np.linspace(0,2*np.pi,200)
    cols=['b9a284','a8604a','b9a284','b9a284','3f7478','b9a284','a87e3a','b9a284']
    for i in range(18):
        R=.3+i*.34;o.append(mat(sweep(np.stack([.3+R*1.25*np.cos(a),0*a+Y+.04,.2+R*np.sin(a)],1),.175,.07,C_(cols[i%8],.72),up=(0,1,0),k=8,gloss=.03,caps=False),'cloth'))
    o.append(mat(blocks([(0,2,-8.3)],[(30,11.5,.4)],C_('7fb0a6',.75),.05),'paper'));o.append(mat(blocks([(0,Y+.35,-8.0)],[(30,.7,.2)],CREAM,.08,gloss=.5),'paint'))
    # chest of drawers with a felt bear, books and a lamp
    c=np.array([5.4,Y,-4.7])
    o.append(mat(blocks([c+[0,1.2,0]],[(3.4,2.3,1.5)],C_('e3d3b0',.8),.14,gloss=.5),'paint'))
    for y in (.65,1.7):
        o.append(mat(blocks([c+[0,y,.77]],[(2.9,.85,.1)],C_('cf8f6a',.85),.05,gloss=.5),'paint'))
        for d in (-.75,.75):o.append(sph(c+[d,y,.9],.11,BRASS,.06))
    b=C_('b0743f');e,k=shapes.ell,shapes.cone
    bear=shapes.mesh([(e((0,.55,0),(.52,.58,.45)),b,.01),(e((0,1.42,.04),(.48,.43,.41)),b,.06),(e((0,1.3,.4),(.21,.17,.15)),C_('eed3a6'),.03)]+[(e((q*.37,1.79,0),(.17,.17,.1)),b,.04) for q in (-1,1)]+[(k((q*.43,.86,.05),(q*.62,.36,.3),.18,.16),b,.05) for q in (-1,1)]+[(k((q*.28,.14,.2),(q*.42,.14,.75),.22,.21),b,.05) for q in (-1,1)],.045,.05,None,.03)
    bear=np.concatenate([mat(bear,'cloth'),fuzz(bear,2600,.05,.006,seed=9),sph([(q*.17,1.52,.4) for q in (-1,1)],.055,C_('140c0a'),0),sph([0,1.37,.56],.065,C_('2a1a14'),0),torus((0,1.02,.02),.36,.07,C_('8e2f3c'),rot('x',np.pi/2),40,8)])
    o.append(place(bear,c+[-.7,2.3,.1],1.0,rot('y',-.3)))
    for i,(h,col) in enumerate(((1.0,'8e2f3c'),(1.2,'2c4a7c'),(.9,'1f6f72'),(1.1,'c98a2e'))):o.append(mat(blocks([c+[.45+i*.29,2.35+h/2,0]],[(.25,h,.85)],C_(col),.05),'paper'))
    # blocks with the four letters of the code, and a ball, on the floor
    for i,(x,z,col,an) in enumerate(((-4.9,2.4,'5fa3a8',.4),(-4.2,3.3,'d9784f',-.3),(-5.3,3.6,'d9a94e',.9))):
        o.append(mat(blocks([(x,Y+.45,z)],[(.82,.82,.82)],C_(col,.85),.14,rot('y',an),gloss=.5),'paint'))
    q=np.array([5.3,Y+.55,1.9]);o.append(mat(sph(q,.55,C_('c9503f'),.04),'cloth'));o.append(torus(q,.552,.035,CREAM,rot('x',1.1),60,6));o.append(torus(q,.552,.035,CREAM,rot('y',1.2),60,6))
    # a second bear sits on the floor beyond the cot
    o.append(place(bear,(-5.2,Y,-4.5),1.15,rot('y',.55)))
    return np.concatenate(o)
def nursery(cot,u):
    """cot: the baby's cot, built lying on its back with the face to +z"""
    s=1.4;off=V3(0,-1.0,0);M=rot('y',-.72)@rot('x',-np.pi/2);o=[_nursery(),place(cot,off,s,M)]
    Y=rot('y',-.72)
    for x,y in ((-2.82,-1.86),(3.22,-1.86),(3.22,1.86),(-2.82,1.86)):
        q=off+M@V3(x,y,-1.1)*s;o.append(mat(lathe([(.14,-3.6),(.2,-3.45),(.15,-3.2),(.19,q[1]-.6),(.21,q[1])],C_('b9793f'),(q[0],0,q[2]),20,gloss=.6),'wood'))
    # a mobile of felt shapes on a wooden arm from the far corner post, turning slowly
    post=off+M@V3(3.22,1.86,1.1)*s;hub=V3(3.1,.25,-1.25)
    P=_cord([post,post+[0,.9,0],hub+[.45,.5,-.2],hub+[0,.3,0]]);o.append(mat(sweep(P,.07,.07,C_('c98f5a'),up=(0,0,1),k=10,gloss=.6),'wood'))
    o+=[sph(hub,.13,BRASS,.08),cap(hub,hub+V3(0,.3,0),.02,CREAM,.08)]
    for i in range(4):
        a=u*.22+i*np.pi/2-2.0;e=hub+V3(.8*np.cos(a),0,.8*np.sin(a));o.append(cap(hub,e,.028,C_('c98f5a'),.04));h=(.45,.68,.55,.8)[i];b=e-V3(0,h,0);o.append(cap(e,b,.008,CREAM,.08))
        if i==0:o+=_star(b-V3(0,.22,0),.34,C_('f2b935'),rot('x',-.9))
        elif i==1:
            d=b-V3(0,.25,0)
            for dx,dy_,rr in ((0,0,.22),(.21,-.05,.16),(-.21,-.06,.15),(.05,.11,.15)):o.append(mat(sph(d+[dx,dy_,0],rr,C_('f4ede0',.95),.08),'cloth'))
        elif i==2:o.append(helix(b-V3(0,1.0,0),.16,1.0,1.35,u*.5,BASES,C_('f3dcae',.85),pairs_per_turn=10,rr=.035,em=.2))
        else:o+=_star(b-V3(0,.2,0),.27,C_('e8707a'),rot('x',-.9))
    # morning sun through a window that stays out of the picture: its two glazing bars throw soft stripes
    L=unit(np.array([-.55,.68,-.42]));a1=unit(np.cross(L,[0,0,1.]));a2=np.cross(L,a1)
    for c,d in ((V3(1.6,-1.2,.8),a2),(V3(1.0,-1.4,.6),a1)):
        m=c+L*9;o.append(cap(m-d*6,m+d*6,.11,C_('f4ede0'),.05))
    r=np.random.default_rng(4);q=(r.random((110,3))-.5)*[9,4,6]+[-1,.6,-.6];q=q[np.linalg.norm(q[:,[0,2]]-[-1.3,-.9],axis=1)>1.9];o.append(glow(q+.2*np.sin(u*.3+q),.014,C_('fff0cc'),.6))
    o.append(rimlight((.75,.5,-.45),C_('ffb068')*.75))
    return np.concatenate(o),dict(dir=(-.55,.68,-.42),key=(2.45,1.85,1.28),fill=(.30,.28,.40),shadow=.95,haze=.05,reach=10.,exposure=.93)
# ---------- 4. a 1950s laboratory, seen from the front: people stand on the floor at y=LAB_Y ----------
LAB_Y=-3.55
def _flask(p,s,col,kind=0):
    """round flask, tall bottle or beaker, half full"""
    g=C_('cfe0dc',.8)
    if kind==0:return [lathe([(.02,0),(.3,.04),(.42,.3),(.34,.55),(.13,.75),(.11,1.1),(.16,1.14)],g,p,22,I3*s,.06,.9),lathe([(.02,.02),(.3,.05),(.435,.28),(.425,.36),(.0,.37)],col,p,22,I3*s,.16,.6)]
    if kind==1:return [lathe([(.02,0),(.27,.02),(.28,.8),(.1,1.),(.1,1.2),(.15,1.24),(0,1.26)],col*.7,p,20,I3*s,.05,.85),mat(lathe([(.286,.25),(.286,.62)],CREAM,p,20,I3*s),'paper')]
    return [lathe([(.02,0),(.3,.02),(.32,.8),(.36,.84)],g,p,22,I3*s,.05,.9),lathe([(0,.02),(.31,.04),(.325,.42),(0,.43)],col,p,22,I3*s,.16,.6)]
@lru_cache(None)
def _lab():
    r=np.random.default_rng(12);o=[];Y=LAB_Y;W=[];S=[];K=[]
    for i in range(40):                                    # floor boards running towards the camera
        z=-6+r.random()*3-3;x=-18+i*.93
        while z<9:L=4+3*r.random();W.append((x,Y-.12,z+L/2));S.append((.91,.22,L-.03));K.append(C_('7a4c2e',.7+.35*r.random()));z+=L
    o.append(mat(blocks(W,S,K,.03,gloss=.45),'wood'))
    o.append(mat(blocks([(x*3.,4.,-6.3) for x in range(-7,8)],[(2.99,17.,.3)],C_('4d6664',.72),.03),'paper'))
    x=np.arange(-18.5,18.6,.74);o.append(mat(blocks([(a,-1.95,-6.05) for a in x],[(.7,3.1,.16)],C_('31504f',.8),.05,gloss=.5),'paint'))
    o.append(mat(blocks([(0,-.32,-5.95),(0,Y+.25,-5.95)],[(38,.2,.36),(38,.5,.3)],[C_('b9793f',.6),C_('5a3a24')],.05,gloss=.5),'wood'))
    # window on the left: evening outside, a sill with a plant
    c=V3(-12.2,1.15,-6.);o.append(blocks([c],[(4.4,5.,.1)],C_('4a6a9c',.35),.02,em=.2));fr=[(0,2.6,4.9,.3),(0,-2.6,5.3,.34),(0,.5,4.6,.16)]
    o.append(mat(blocks([c+[a,b,.2] for a,b,_,_ in fr]+[c+[a,0,.2] for a in (-2.35,0,2.35)],[(w,h,.34) for _,_,w,h in fr]+[(.3,5.4,.34),(.16,5.,.3),(.3,5.4,.34)],CREAM*.5,.05,gloss=.5),'paint'))
    # a long bench at the back with glassware, books, a balance and a lamp
    o.append(mat(blocks([(4.4,-1.42,-4.6)],[(17.,.2,1.9)],HONEY*.75,.06,gloss=.55),'wood'))
    o.append(mat(blocks([(a,-2.5,-4.7) for a in np.arange(-3.,12.5,2.1)],[(2.0,1.95,1.5)],C_('5c3a26'),.06,gloss=.4),'wood'));o.append(sph([(a+d,-2.2,-3.93) for a in np.arange(-3.,12.5,2.1) for d in (-.3,.3)],.07,BRASS,.08))
    pal=[C_(h) for h in ('e0962a','3aaec0','c9503f','6fbf8b','8a63d2','d9a94e')]
    for i,a in enumerate((-3.4,-2.7,-1.9,-1.2,.0,.7,8.6,9.4,10.1,10.9)):o+=_flask((a,-1.32,-4.5+.4*r.random()),.95+.35*r.random(),pal[i%6],i%3)
    # shelf of books and jars on the wall, low enough to leave the title free
    o.append(mat(blocks([(-3.2,1.55,-5.6)],[(7.4,.16,.95)],HONEY*.6,.04,gloss=.4),'wood'));a=-6.6
    while a<.2:
        w=.2+.16*r.random();h=.8+.45*r.random();q=[(a+w/2,1.63+h/2,-5.6)];o.append(mat(blocks(q,[(w*.94,h,.68)],pal[r.integers(6)]*(.45+.25*r.random()),.05,gloss=.2),'paper'));o.append(blocks([(a+w/2,1.63+h*.75,-5.25)],[(w*.7,.05,.012)],BRASS,.004,em=.1,gloss=.8));a+=w+(.9 if r.random()<.1 else .01)
    # an enamel lamp on a long cord, at the edge so that it never sits behind a title
    for a in (12.4,):
        q=V3(a,3.9,-3.6);o+=[cap(q,q+[0,8,0],.03,C_('20160f'),.02),mat(lathe([(1.0,-.25),(.95,-.18),(.35,.28),(.16,.36),(.12,.6)],C_('2f6f70'),q,36,gloss=.7),'paint'),sph(q-[0,.12,0],.3,C_('ffd98a'),1.7),glow(q-[0,.2,0],1.0,C_('ffb050'),.3),lamp(q-[0,1.,-2.2],C_('ffb466')*1.4,9.)]
    return np.concatenate(o)
def lab(u):
    """a laboratory in the evening; returns (prims, light)"""
    return np.concatenate([_lab(),lamp((-6,4.8,-.5),C_('ffb466')*1.2,10.),lamp((-3,3.6,5.),C_('ffc58a')*1.1,13.),lamp((7.,3.,5.),C_('ffc58a')*.8,11.),rimlight((-.7,.5,-.6),C_('9fc4ff')*.7)]),dict(dir=(-.42,.72,.62),key=(1.75,1.38,1.0),fill=(.22,.25,.36),shadow=.95,reach=17.,exposure=1.)
def bench(x0,x1,y,z=0.):
    """a stout wooden table standing on the laboratory floor, top at height y"""
    o=[mat(blocks([((x0+x1)/2,y-.13,z)],[(x1-x0,.26,1.9)],HONEY*.9,.08,gloss=.55),'wood')]
    for x in (x0+.35,x1-.35):
        for d in (-.65,.65):o.append(mat(lathe([(.1,LAB_Y),(.14,LAB_Y+.3),(.1,LAB_Y+.45),(.17,y-.6),(.17,y-.2)],HONEY*.7,(x,0,z+d),16,gloss=.5),'wood'))
    return np.concatenate(o)
def easel(x,y,r,z=-.4):
    """legs and ledge that carry a round plate of radius r"""
    b=y-r;o=[mat(sweep([(x+s*r*.35,y+r*.9,z-.45),(x+s*r*.8,LAB_Y+.05,z+.1)],.11,.11,HONEY*.8,up=(0,0,1),k=8,gloss=.5),'wood') for s in (-1,1)]
    return np.concatenate(o+[mat(sweep([(x,y+r*.8,z-.5),(x,LAB_Y+.05,z-2.2)],.1,.1,HONEY*.6,k=8),'wood'),mat(blocks([(x,max(b-.12,LAB_Y+.3),z+.05)],[(r*1.5,.2,.5)],HONEY,.06,gloss=.5),'wood')])
