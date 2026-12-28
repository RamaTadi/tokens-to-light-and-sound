"""Rooms shared by the episodes, in the same handmade miniature as sets.py. People stand on the floor at y=FL.
Each room returns (prims, light); pass the light as the third part of bg, or let `inside` build the frame."""
from sets import *
import sets
from mini import unit
from sets import _flask,_lantern
FL=-3.8
_sky=dict(day=('9fd0e8',.75,.55),dawn=('f0b98a',.7,.5),grey=('8fa0b4',.45,.3),night=('27406e',.45,.22))
def boards(y,col='7a4c2e',seed=1,x0=-19,x1=19,z0=-7.,z1=9.):
    r=np.random.default_rng(seed);W=[];S=[];K=[]
    for i in range(int((x1-x0)/.93)+1):
        z=z0-3*r.random()
        while z<z1:L=4+3*r.random();W.append((x0+i*.93,y-.12,z+L/2));S.append((.91,.22,L-.03));K.append(C_(col,.72+.35*r.random()));z+=L
    return mat(blocks(W,S,K,.03,gloss=.45),'wood')
def tiled(y,c1,c2,n=1.5,z0=-7.,z1=8.):
    r=np.random.default_rng(2);W=[];K=[]
    for i in range(-13,14):
        for j in range(int((z1-z0)/n)):W.append((i*n,y-.1,z0+(j+.5)*n));K.append((C_(c1) if (i+j)%2 else C_(c2))*(.9+.15*r.random()))
    return mat(blocks(W,[(n-.03,.2,n-.03)],K,.03,gloss=.55),'paint')
def wall(col,y,wains=None,z=-6.3,top=17.,rail='b9793f',stripe=0.):
    """papered wall, with painted boards below a rail when wains is given"""
    r=np.random.default_rng(3);x=np.arange(-20,20.1,1.0);o=[mat(blocks([(a,y+top/2,z) for a in x],[(1.0,top,.3)],[C_(col)*(1+(stripe if i%2 else -stripe)) for i in range(len(x))],.012),'paper')]
    if wains:
        x=np.arange(-19.6,19.7,.74);o.append(mat(blocks([(a,y+1.6,z+.22) for a in x],[(.7,3.2,.16)],C_(wains),.05,gloss=.5),'paint'));o.append(mat(blocks([(0,y+3.25,z+.32)],[(40,.18,.34)],C_(rail,.7),.05,gloss=.5),'wood'))
    o.append(mat(blocks([(0,y+.25,z+.32)],[(40,.5,.28)],C_(rail,.55),.05,gloss=.5),'wood'));return np.concatenate(o)
def window(x,y,w=4.4,h=5.,time='day',z=-6.,frame='efe2c4',frost=0.,u=0.):
    """window in the back wall; time: day, dawn, grey or night"""
    c=V3(x,y,z);k,b,g=_sky[time];o=[blocks([c+[0,0,.05]],[(w,h,.1)],C_(k,b),.02,em=.35+.5*(time=='day'))]
    if time!='night':
        a=np.linspace(-w/2,w/2,26)
        for q,(col,hh,ph) in enumerate((('7fb06a',.36,0.),('4c8a55',.24,2.1))):
            if time=='grey':col=('a9b6bd','8795a0')[q]
            top=h*(hh+.07*np.sin(a*1.7+ph));X=np.stack(np.broadcast_arrays(c[0]+a[None],c[1]-h/2+top[None]*np.linspace(0,1,4)[:,None],c[2]+.12+.03*q+0*a[None]),-1);o.append(grid(X,C_(col,.8),.12,.03))
    if time=='night':o+=[sph(c+[w*.24,h*.26,.1],.26,C_('f4ead0'),1.0)]+[sph(c+[a*w,b_*h,.12],.035,C_('ffffff'),.9) for a,b_ in ((-.3,.3),(-.12,.4),(.05,.18),(-.35,.08),(.36,.05))]
    if frost>0:
        r=np.random.default_rng(6);n=int(260*frost);a=r.random(n)*2*np.pi;e=np.abs(r.normal(0,.12,n));q=np.stack([np.clip(np.cos(a)*1.5,-1,1)*(w/2-.1-e*2),np.clip(np.sin(a)*1.5,-1,1)*(h/2-.1-e*2),0*a+.14],1);o.append(sph(c+q,.05+.09*r.random(n),C_('eef6ff'),.3))
    f=C_(frame,.6);o.append(mat(blocks([c+[0,h/2+.1,.2],c+[0,-h/2-.1,.24],c+[0,h*.1,.2],c+[-w/2-.05,0,.2],c+[w/2+.05,0,.2],c+[0,0,.2]],[(w+.4,.3,.36),(w+.7,.34,.6),(w,.14,.3),(.3,h+.3,.36),(.3,h+.3,.36),(.14,h,.3)],f,.05,gloss=.5),'paint'))
    o.append(glow(c+[0,0,.6],w*.8,C_(k),g*.35));return np.concatenate(o)
def curtain(x,y,h,col,w=1.1,z=-5.7):
    a=np.linspace(0,1,40);yy=np.linspace(-h/2,h/2,10);X=np.stack(np.broadcast_arrays(x+(a[None]-.5)*w,y+yy[:,None],z+.16*np.sin(a*26)[None]),-1);return mat(grid(X,C_(col),.03,.05),'cloth')
def pendant(x,y,z,col='2f6f70',s=1.,power=1.,reach=9.,off=None):
    q=V3(x,y,z);o=[cap(q,q+[0,9,0],.03,C_('20160f'),.02),mat(lathe([(1.0,-.25),(.95,-.18),(.35,.28),(.16,.36),(.12,.6)],C_(col),q,36,I3*s,gloss=.7),'paint'),sph(q-[0,.12*s,0],.3*s,C_('ffd98a')*max(power,.12),1.7*power+.05)]
    if power>.02:o+=[glow(q-[0,.2,0],1.0*s,C_('ffb050'),.3*power),lamp(q-[0,1.,-1.6],C_('ffb466')*1.4*power,reach)]
    return np.concatenate(o)
def stand(x,top,z=0.,s=1.,fl=FL,col=None):
    """turned wooden stand whose plate is at height top"""
    c=HONEY*.8 if col is None else C_(col);return mat(lathe([(.02,fl),(.75*s,fl+.04),(.72*s,fl+.16),(.2*s,fl+.32),(.13*s,lerp(fl,top,.5)),(.17*s,top-.34),(.5*s,top-.16),(.95*s,top-.12),(.97*s,top-.02),(0,top)],c,(x,0,z),32,gloss=.6),'wood')
def table(x0,x1,y,z=0.,col=None,dp=1.9,fl=FL):
    c=HONEY*.9 if col is None else C_(col);o=[mat(blocks([((x0+x1)/2,y-.13,z)],[(x1-x0,.26,dp)],c,.08,gloss=.55),'wood')]
    for x in (x0+.35,x1-.35):
        for d in (-dp/2+.3,dp/2-.3):o.append(mat(lathe([(.1,fl),(.14,fl+.3),(.1,fl+.45),(.17,y-.6),(.17,y-.2)],c*.78,(x,0,z+d),16,gloss=.5),'wood'))
    return np.concatenate(o)
def chair(pos,yaw=0.,s=1.,col='a0683a',shawl=None):
    """wooden chair; shawl: colour of a folded cloth over the back"""
    k=C_(col);o=[mat(blocks([(0,1.55,0)],[(1.5,.16,1.4)],k,.06,gloss=.5),'wood')]
    for x in (-.62,.62):o+=[mat(lathe([(.07,0),(.1,.2),(.08,.8),(.1,1.5)],k*.85,(x,0,.55),14,gloss=.5),'wood'),mat(sweep([(x,0,-.6),(x,1.6,-.6),(x*.95,3.5,-.82)],.08,.08,k*.9,k=10,gloss=.5),'wood')]
    o+=[mat(blocks([(0,y,-.6-.115*(y-1.6))],[(1.2,.2,.08)],k,.04,gloss=.5),'wood') for y in (2.3,2.8,3.35)]
    if shawl:
        a=np.linspace(-.72,.72,30);b=np.array([(1.7,.12),(2.6,-.02),(3.3,-.1),(3.56,-.2),(3.5,-.42),(3.0,-.4),(2.2,-.3)]);X=np.stack(np.broadcast_arrays(a[None],b[:,0,None]+.04*np.sin(a*9)[None],-.45+b[:,1,None]*.9+.05*np.sin(a*14)[None]),-1);o.append(mat(grid(X,C_(shawl),.03,.04),'knit'))
        o.append(cap(X[0][::2],X[0][::2]-[0,.28,0],.03,C_(shawl)*1.2,.04))
    return place(np.concatenate(o),pos,s,rot('y',yaw))
def plant(pos,s=1.,col='4f8a55',pot='b5653f'):
    r=np.random.default_rng(4);o=[mat(lathe([(.02,0),(.42,.02),(.55,.75),(.62,.78),(.62,.95),(.5,.95),(.45,.85),(0,.85)],C_(pot),(0,0,0),28),'clay')]
    for i in range(16):
        a=i*2.4;h=.7+.9*r.random();e=V3(np.cos(a)*(.35+.4*r.random()),.9+h,np.sin(a)*(.35+.4*r.random()));p=np.stack([lerp(V3(0,.85,0),e,k)+V3(0,.25*np.sin(k*3.1),0) for k in np.linspace(0,1,8)]);o.append(mat(sweep(p,[.03,.06,.1,.14,.15,.12,.07,.02],.02,C_(col,.7+.5*r.random()),k=8,gloss=.2),'cloth'))
    return place(np.concatenate(o),pos,s)
def frame(P,room,eye,tg=(0,0,0),fov=38,ap=1.8,bloom=.18,fog=0.,lab=(),focus=None,bg=None):
    """a finished shot inside a room; every label gets a soft dark plate, so that it can be read against a wall"""
    q=[]
    for l in lab:
        if l[0]!='#' and l[4]>.01 and not (len(l)>6 and l[6]):im=timg(l[0],l[2],l[3],*l[5:]);q.append(box(*l[1],im.width+16,l[2]*1.42,(18,13,20,165),l[4],l[2]*.36))
        q.append(l)
    lab=q
    c=bg or (rgb('0d0a0c'),rgb('3a2a22'));return out(np.concatenate(list(P)+[room[0]]),eye,tg,fov,focus,ap,(c[0],c[1],room[1]),bloom,fog,lab)
_dir=(-.45,.72,.60)
# ---------- kitchen ----------
@lru_cache(None)
def _kitchen(winter):
    o=[tiled(FL,'d8c49a','6f8f8a'),wall('d9c7a0' if not winter else '9aa0a4',FL,'4f8f8c' if not winter else '4a6470')]
    s=2.25;k=kitchen().copy();o.append(place(k,(-3.2,FL+3.02*s,-4.4),s))
    r=np.random.default_rng(5)
    # dresser with plates on the right
    c=V3(8.8,FL,-5.0);w=C_('b9793f',.8);o.append(mat(blocks([c+[0,1.3,0]],[(5.2,2.6,1.7)],w,.08,gloss=.5),'wood'));o.append(mat(blocks([c+[a,1.3,.87] for a in (-1.7,0,1.7)],[(1.55,2.1,.08)],w*1.15,.05,gloss=.5),'wood'));o.append(sph([c+[a+.55,1.4,.97] for a in (-1.7,0,1.7)],.08,BRASS,.08))
    o.append(mat(blocks([c+[0,5.0,-.55]],[(5.2,4.6,.12)],w*.6,.04),'wood'))
    for y in (3.9,5.5,7.1):
        o.append(mat(blocks([c+[0,y,-.2]],[(5.2,.14,.9)],w,.04,gloss=.5),'wood'))
        if y<7:
            for i in range(4):
                q=c+[-1.85+i*1.24,y+.62,-.3];o.append(mat(place(lathe([(0,0),(.3,.02),(.52,.1),(.54,.13),(.3,.08),(0,.07)],C_(('efe2c4','7fb0a6','efe2c4','d98a6a')[(i+int(y))%4],.95),(0,0,0),32,gloss=.7),(0,0,0),1.,I3),'paint'));o[-1]=place(o[-1],q,1.,rot('x',1.35))
    return np.concatenate(o)
def kitchen_room(u,time='day',x=4.2,fire=1.):
    """tiled kitchen with stove and dresser; time as for window()"""
    w=time in('grey','night');P=[_kitchen(w),window(x,1.4,3.6,4.4,time,frost=.9 if time=='grey' else 0)]
    if not w:P+=[curtain(x-2.0,1.4,5.2,'e0745a'),curtain(x+2.0,1.4,5.2,'e0745a'),steam((-3.2+.68*2.25,FL+3.5*2.25,-4.2),u,2.)]
    P+=[lamp((-5,3.6,2),C_('ffc58a')*(1.1 if not w else .25),12.),lamp((6,3.,3),C_('ffc58a')*(.9 if not w else .2),12.),rimlight((.6,.45,-.6),C_('ffd0a0')*.6)]
    L=dict(dir=(.35,.72,.62),key=(2.1,1.72,1.28),fill=(.30,.29,.36),exposure=.8) if not w else dict(dir=(.4,.7,.6),key=(.62,.74,1.0),fill=(.13,.16,.25))
    return np.concatenate(P),{**dict(shadow=.95,reach=17.,exposure=1.),**L}
# ---------- clinic ----------
@lru_cache(None)
def _clinic(cot):
    o=[tiled(FL,'cfd8d0','9fb8b2'),wall('b9cfc4',FL,'5f8f92',rail='d9c7a0')]
    if cot:
        c=V3(-7.2,FL,-2.9);fr=C_('e6dcc4',.9)
        for x in (-3.,3.):
            for z in (-1.35,1.35):o.append(mat(lathe([(.1,0),(.13,.2),(.1,.4),(.12,2.9 if x<0 else 2.3),(.17,3.0 if x<0 else 2.4),(.02,3.15 if x<0 else 2.55)],fr,c+[x,0,z],14,gloss=.6),'paint'))
            for h in np.linspace(1.1,2.8 if x<0 else 2.2,4):o.append(cap(c+[x,h,-1.35],c+[x,h,1.35],.055,fr,.04))
        o.append(mat(blocks([c+[0,1.35,0]],[(6.,.75,2.7)],C_('f3ead8',.9),.2),'cloth'));o.append(mat(blocks([c+[-2.1,1.9,0]],[(1.5,.55,2.0)],C_('fbf5e8',.95),.24),'cloth'))
        x=np.linspace(-1.1,3.05,40);z=np.linspace(-1.5,1.62,24);X=np.stack(np.broadcast_arrays(x[None],1.82+.06*np.sin(x*3)[None]*np.cos(z*2)[:,None]-np.clip(z-1.35,0,1)[:,None]*3.5,z[:,None]),-1)+c
        r=np.random.default_rng(2);pal=[C_(h) for h in ('c9604a','e0b04a','3f8f8c','efe2c4','7a5a8a')];col=np.array([[pal[int(a//.83+20)%5 if (int(b//.62)+int(a//.83+20))%2 else (int(a//.83+20)+2)%5] for a in x] for b in z]);o.append(mat(grid(X,col,.03,.03),'knit'))
    # bedside cabinet with a jug and a lamp
    c=V3(-2.7,FL,-3.9);o.append(mat(blocks([c+[0,1.25,0]],[(1.7,2.5,1.4)],C_('e6dcc4',.85),.1,gloss=.5),'paint'));o.append(mat(blocks([c+[0,.8,.72],c+[0,1.8,.72]],[(1.35,.8,.08)],C_('8fb8b0',.9),.05,gloss=.5),'paint'));o.append(sph([c+[0,.8,.82],c+[0,1.8,.82]],.08,BRASS,.08))
    o+=_flask(c+[.35,2.5,.1],.75,C_('8fc4d8'),2)
    return np.concatenate(o)
def clinic(u,time='day',bed=True,x=3.2,light=1.):
    """quiet hospital room with a bed, a cabinet and a window; light dims the bedside lamp"""
    n=time=='night';P=[_clinic(bed),window(x,1.7,4.8,5.2,time),curtain(x-2.75,1.6,6.2,'e9dcc0'),curtain(x+2.75,1.6,6.2,'e9dcc0'),pendant(-2.7,2.7,-3.6,'c98a5a',.6,light if n else light*.6,6.),lamp((-6,3.4,2.5),C_('ffd0a0')*(.9 if not n else .22*light),11.),lamp((7,3.4,3),C_('ffd8b0')*(.9 if not n else .10),11.),rimlight((.5,.45,-.6),(C_('ffe0b8') if not n else C_('8fb0ff'))*.6)]
    L=dict(key=(2.1,1.8,1.42),fill=(.32,.33,.40)) if not n else dict(key=(.50,.58,.95),fill=(.10,.12,.24))
    if time=='grey':L=dict(key=(1.2,1.25,1.35),fill=(.24,.26,.34))
    return np.concatenate(P),dict(L,dir=(.42,.70,.60),shadow=.95,reach=17.,exposure=1.)
# ---------- garden ----------
@lru_cache(None)
def _garden():
    r=np.random.default_rng(9);o=[]
    x=np.linspace(-24,24,70);z=np.linspace(-9,9,30);X=np.stack(np.broadcast_arrays(x[None],FL-.02+.05*np.sin(x*1.7)[None]*np.cos(z*1.3)[:,None],z[:,None]),-1);col=np.array([[C_('6f9a4e',.62+.25*np.sin(a*.9+b)*.5) for a in x] for b in z]);g=grid(X,col,.03,.03);g[:,4:7]*=np.sign(g[:,5:6]+1e-9);g=mat(g,'cloth');o.append(g);o.append(fuzz(g,7000,.30,.018,.5,3))
    # gravel path across the front half
    p=r.random((900,2))*[40,2.6]-[20,.2];o.append(mat(sph(np.c_[p[:,0],np.full(900,FL+.02),p[:,1]+.0],.07+.09*r.random(900),C_('cdb892')*(.6+.5*r.random((900,1))),.02),'stone'))
    # brick wall and coping
    W=[];S=[];K=[]
    for j in range(11):
        for i in range(-17,18):W.append((i*1.22+.61*(j%2),FL+.24+j*.48,-6.4));S.append((1.18,.44,.5));K.append(C_('b0654a')*(.6+.45*r.random()))
    o.append(blocks(W,S,C_('c9b79a',.5)*np.ones((len(W),1)),.02));o[-1][:,1:4]-=[0,0,.14];o.append(mat(blocks(W,S,K,.06),'clay'));o.append(mat(blocks([(i*2.4,FL+5.5,-6.4) for i in range(-9,10)],[(2.36,.3,.9)],C_('d8c8a8',.75),.08),'stone'))
    # trellis with leaves, and round felt bushes
    for q in (-10.5,10.5):
        for a in np.linspace(-1.8,1.8,6):o.append(cap((q+a,FL,-5.9),(q+a,FL+4.9,-5.9),.05,HONEY*.9,.04))
        for b in np.linspace(.6,4.7,6):o.append(cap((q-1.9,FL+b,-5.85),(q+1.9,FL+b,-5.85),.045,HONEY*.9,.04))
        n=240;a=r.random((n,3))*[4.2,5.2,.5]+[q-2.1,FL+.1,-5.8];o.append(mat(sph(a,.12+.13*r.random(n),C_('5f9a55')*(.55+.6*r.random((n,1))),.04),'cloth'))
    for a,b,s in ((-14.5,-4.6,1.9),(-6.4,-5.0,1.25),(6.2,-5.0,1.35),(14.4,-4.4,2.1)):
        n=int(150*s);d=unit(r.standard_normal((n,3)));d[:,1]=abs(d[:,1]);o.append(mat(sph(V3(a,FL+.3,b)+d*s*[1,.95,.7],.22+.2*r.random(n),C_('4c8550')*(.6+.55*r.random((n,1))),.04),'cloth'))
    return np.concatenate(o)
def garden(u,time='day',sun=True):
    """walled garden with a gravel path; the sky is a painted cloth"""
    k={'day':('a9d4e8',.8),'dawn':('f3c08c',.8),'dusk':('b98aa8',.45)}[time];P=[_garden(),mat(blocks([(0,8.,-30.)],[(140,60,.2)],C_(k[0],k[1]),.02,em=.35),'cloth')]
    r=np.random.default_rng(3)
    for i,(x,y,s) in enumerate(((-9,5.4,1.),(1.5,6.6,.8),(10,5.2,1.1))):
        q=V3(((x+u*.12+16)%32)-16,y,-11.);
        for a,b,c_ in ((0,0,1.),(1.1,-.15,.75),(-1.1,-.2,.7),(.4,.45,.7)):P.append(mat(sph(q+[a*s,b*s,0],c_*s,C_('fbf4e6',.95),.25),'cloth'))
    P+=[rimlight((.65,.4,-.6),C_('ffe0a0')*.8)]
    L={'day':dict(key=(2.35,2.0,1.45),fill=(.34,.38,.46)),'dawn':dict(key=(2.5,1.75,1.05),fill=(.30,.28,.42)),'dusk':dict(key=(1.35,.95,.95),fill=(.20,.19,.36))}[time]
    return np.concatenate(P),dict(L,dir=(-.55,.62 if time=='day' else .45,.62),shadow=1.,reach=20.,exposure=1.)
# ---------- laboratory by night, moved so that people stand at FL ----------
def night_lab(u,power=1.,dim=1.):
    P,L=sets.lab(u);P=place(P,(0,FL-LAB_Y,0));m=P[:,0]==6;P[m,8:11]*=power;return P,dict(L,key=tuple(q*dim for q in L['key']),fill=tuple(q*(.4+.6*dim) for q in L['fill']))
# ---------- ship's cabin ----------
@lru_cache(None)
def _cabin():
    r=np.random.default_rng(7);o=[boards(FL,'6b4028',4)]
    for j in range(16):o.append(mat(blocks([(x*6.+3*(j%2),FL+.4+j*.82,-6.2+.05*(j-6)*abs(j-6)*.12) for x in range(-4,5)],[(5.97,.79,.3)],C_('7d4f30')*(.75+.35*r.random((9,1))),.04,gloss=.45),'wood'))
    for x in (-13,-4.6,4.6,13):o.append(mat(sweep([(x,FL,-5.7),(x,5.,-5.6),(x*.97,8.6,-4.4),(x*.9,10.2,0)],.3,.24,C_('5a3620'),k=10,gloss=.5),'wood'))
    o.append(mat(blocks([(0,8.6,z) for z in (-3.6,-.4)],[(34,.6,.55)],C_('5a3620'),.08,gloss=.5),'wood'))
    for x in (-8.8,8.8):
        for R,c,q in ((1.75,BRASS,.17),(1.45,BRASS*.7,.09)):o.append(torus((x,2.2,-5.75),R,q,c,n=72,k=12,em=.06,gloss=.9))
        a=np.arange(8)*np.pi/4;o.append(sph(np.stack([x+1.75*np.cos(a),2.2+1.75*np.sin(a),0*a-5.55],1),.09,BRASS*1.1,.08))
    # shelf of rolled charts and jars
    o.append(mat(blocks([(0,3.1,-5.4)],[(7.6,.16,1.1)],HONEY*.7,.04,gloss=.5),'wood'));o.append(mat(blocks([(0,3.65,-4.9)],[(7.6,.1,.1)],HONEY*.7,.03,gloss=.5),'wood'))
    for i in range(6):o.append(mat(cap((-3.3+i*.02,3.42+.36*(i%2),-5.6+.2*(i%3)),(-.9,3.42+.36*(i%2),-5.6+.2*(i%3)),.17,CREAM*(.75+.2*r.random()),.03),'paper'))
    for i,q in enumerate(('3f8f8c','c98a2e','8e2f3c')):o+=_flask(V3(.6+i*1.1,3.18,-5.4),1.0,C_(q),(1,2,1)[i])
    return np.concatenate(o)
def cabin(u,night=False):
    """cabin of a wooden ship: portholes with the sea outside and a swinging lantern"""
    P=[_cabin()]
    for x in (-8.8,8.8):
        h=.35*np.sin(u*.7);a=np.linspace(0,2*np.pi,48);R=1.42
        P.append(blocks([(x,2.2,-6.0)],[(3.1,3.1,.05)],C_('a9d4e8' if not night else '2c4470',.8),.01,em=.5))
        xs=np.linspace(-R,R,30);yy=np.linspace(0,1,8);top=h+.09*np.sin(xs*4+u*1.6);X=np.stack(np.broadcast_arrays(x+xs[None],2.2-1.5+(top+1.5)[None]*yy[:,None],-5.9+0*xs[None]),-1);P.append(grid(X,C_('2f7f98' if not night else '1b3550'),.25,.3))
    sw=.10*np.sin(u*.7);q=V3(-.2+np.sin(sw)*3.2,8.1-np.cos(sw)*2.6,.2);P.append(cap((-.2,8.2,.2),q+[0,.45,0],.03,BRASS*.6,.05));_lantern(P,q,1.5,1.6,11.)
    P+=[lamp((-8.4,2.4,-3.5),C_('a9d4ff')*.9,7.),lamp((8.4,2.4,-3.5),C_('a9d4ff')*.9,7.),lamp((-5,2.6,4),C_('ffb066')*.9,11.),lamp((6,2.6,4),C_('ffb066')*.8,11.),rimlight((.6,.4,-.6),C_('9fd0ff')*.7)]
    return np.concatenate(P),dict(dir=(-.40,.74,.60),key=(1.7,1.25,.82),fill=(.17,.18,.28),shadow=.95,reach=17.,exposure=1.)
# ---------- study: a papered room for letters and books ----------
@lru_cache(None)
def _study(col,wains):
    r=np.random.default_rng(8);o=[boards(FL,'8a5a36',6),wall(col,FL,wains,stripe=.06)]
    for x0 in (-13.5,9.2):
        o.append(mat(blocks([(x0+2.2,FL+3.9,-5.6)],[(4.8,7.8,.9)],WALNUT*.55,.05),'wood'))
        for j in range(5):
            y=FL+.25+j*1.5;o.append(mat(blocks([(x0+2.2,y,-5.3)],[(4.6,.14,1.2)],WALNUT*1.1,.04,gloss=.5),'wood'));a=x0+.05
            while a<x0+4.1 and j<5:
                w=.2+.16*r.random();h=.85+.4*r.random();o.append(mat(blocks([(a+w/2,y+.07+h/2,-5.2)],[(w*.94,h,.8)],C_(('8e2f3c','2c4a7c','1f6f72','c98a2e','6e3f6a','d8c49a')[r.integers(6)],.55+.4*r.random()),.05),'paper'));a+=w+.01
    return np.concatenate(o)
def study(u,time='day',col='a9785a',wains='5a3a34',x=0.):
    n=time=='night';P=[_study(col,wains),window(x,1.8,4.6,5.2,time),curtain(x-2.7,1.7,6.2,'7a3a44'),curtain(x+2.7,1.7,6.2,'7a3a44'),lamp((-6,3.4,3),C_('ffc58a')*1.0,12.),lamp((6,3.4,3),C_('ffc58a')*.9,12.),rimlight((.6,.45,-.6),C_('ffd0a0')*.6)]
    return np.concatenate(P),dict(dir=(-.42,.72,.60),key=(2.0,1.6,1.15) if not n else (1.1,.95,.9),fill=(.26,.25,.34),shadow=.95,reach=17.,exposure=1.)
# ---------- tabletop: a wooden table seen from above, for objects about 1 to 6 units wide ----------
@lru_cache(None)
def _top(cloth):
    r=np.random.default_rng(3);W=[(-20+i*2.2,-.3,0) for i in range(19)];o=[mat(blocks(W,[(2.17,.5,26.)],C_('7a4c2e')*(.8+.35*r.random((19,1))),.05,gloss=.5),'wood')]
    if cloth:
        x=np.linspace(-8.2,8.2,60);z=np.linspace(-4.4,4.6,34);X=np.stack(np.broadcast_arrays(x[None],.02+.03*np.sin(x*2.1)[None]*np.sin(z*1.7)[:,None],z[:,None]),-1);g=grid(X,C_(cloth),.03,.03);g[:,4:7]*=np.sign(g[:,5:6]+1e-9);o.append(mat(g,'knit'))
        e=[(x[0]+.25,.08,z[0]+.25),(x[-1]-.25,.08,z[0]+.25),(x[-1]-.25,.08,z[-1]-.25),(x[0]+.25,.08,z[-1]-.25),(x[0]+.25,.08,z[0]+.25)];o.append(stitches(np.concatenate([np.linspace(e[i],e[i+1],30) for i in range(4)]),CREAM,.24,.16,.035))
    return np.concatenate(o)
def tabletop(u,cloth='2f6f70',cool=0.):
    """returns (prims, light): the table top is the plane y=0, use a camera that looks down at it"""
    k=lerp(np.array([2.2,1.75,1.25]),np.array([1.0,1.1,1.45]),cool);return np.concatenate([_top(cloth),lamp((-7,5,4),C_('ffb466')*(1.1-.8*cool),14.),lamp((7,5,-4),C_('ffb466')*(.8-.6*cool),14.),rimlight((.6,.4,-.6),C_('ffd0a0')*.6)]),dict(dir=(-.5,.78,.38),key=tuple(k),fill=(.24,.24,.34),shadow=1.,reach=15.,exposure=1.)
# ---------- small shared pieces ----------
@lru_cache(None)
def letter(ch,col,n=26):
    """a letter two units high, sewn from short rods (any character of the caption font)"""
    from PIL import Image,ImageDraw
    import film
    f=film.F(n*4,'ExtraBold');w=int(f.getlength(ch))+8;im=Image.new('L',(w,n*5),0);ImageDraw.Draw(im).text((4,0),ch,fill=255,font=f);im=im.crop(im.getbbox());a=np.asarray(im.resize((max(3,round(im.width*n/im.height)),n),Image.LANCZOS))>120
    A=[];B=[];h,w=a.shape;q=2./h
    for j in range(h):
        i=0
        while i<w:
            if a[j,i]:
                k=i
                while k+1<w and a[j,k+1]:k+=1
                A.append(((i+.7-w/2)*q,(h/2-j-.5)*q,0));B.append(((k+.3-w/2)*q,(h/2-j-.5)*q,0));i=k
            i+=1
    return cap(np.array(A),np.array(B),q*.95,C_(col),.04)
def rug(x0,x1,z=0.,dp=4.,fl=FL,col='8a4a5a'):
    """felt rug, so that people on the plain cloth have something to stand on"""
    a=np.linspace(0,2*np.pi,90);c=V3((x0+x1)/2,fl,z);r=np.sqrt(np.linspace(0,1,7));e=np.sign(np.cos(a))*abs(np.cos(a))**.5;f=np.sign(np.sin(a))*abs(np.sin(a))**.5
    X=np.stack(np.broadcast_arrays(c[0]+r[:,None]*e*(x1-x0)/2,fl-.03-.0*r[:,None]*e,z+r[:,None]*f*dp/2),-1);g=grid(X,C_(col),.05,.03);g[:,4:7]*=np.sign(g[:,5:6]+1e-9)
    return np.concatenate([mat(g,'knit'),stitches(np.stack([c[0]+.92*e*(x1-x0)/2,0*e+fl+.02,z+.88*f*dp/2],1),CREAM,.24,.16,.03)])
def pot(x,z=0.,s=1.,fl=FL,col='b5653f'):
    return mat(lathe([(.02,0),(.42,.02),(.55,.75),(.64,.78),(.64,.96),(.5,.96),(.45,.85),(0,.85)],C_(col),(x,fl,z),28,I3*s),'clay')
def potted(x,z,h,col,s=1.,sway=0.,ps=1.,fl=FL):
    """pea flower whose stem grows out of a clay pot; h is the height of the bloom above the floor"""
    return np.concatenate([pot(x,z,ps,fl),flower((x,fl+h,z),col,s,(h-.8*ps)/s,sway)])
@lru_cache(None)
def block(l,col='e8d3a6',ink='4a2412'):
    """wooden letter block, one unit wide"""
    return np.concatenate([mat(blocks([(0,0,0)],[(.94,.94,.6)],C_(col,.95),.09,gloss=.5),'wood'),mat(blocks([(0,0,.29)],[(.78,.78,.06)],C_(col,1.12),.05),'paint'),place(letter(l,ink),(0,0,.36),.33)])
BLOCK=dict(A=('9fd8b0','0e3c20'),T=('f0a0a0','6a1018'),G=('f0d080','5a3a08'),C=('a0c4f0','122c62'))
def base(l):
    """the block of one DNA letter, in that letter's colour"""
    return block(l,*BLOCK[l])
# ---------- island: dry volcanic ground beside the sea ----------
@lru_cache(None)
def _isle(dry):
    r=np.random.default_rng(12);o=[];x=np.linspace(-26,26,80);z=np.linspace(-13,9,40);h=lambda a,b:FL-.03+.06*np.sin(a*1.3)*np.cos(b*1.1)-np.clip(-8.5-b,0,9)*.35
    X=np.stack(np.broadcast_arrays(x[None],h(x[None],z[:,None]),z[:,None]),-1);c1,c2=(C_('c8a068'),C_('a87a4a')) if dry else (C_('a8a45e'),C_('8a8a4a'));k=(.5+.5*np.sin(X[...,0]*.9+1.7*np.sin(X[...,2]*.8)))[...,None];g=grid(X,lerp(c1,c2,k)*(.9+.12*r.random(X.shape[:2]+(1,))),.03,.03);g[:,4:7]*=np.sign(g[:,5:6]+1e-9);o.append(mat(g,'clay' if dry else 'cloth'))
    for a,b,s in ((-13,-5,2.2),(-11,-6.4,1.5),(12.6,-5.4,2.4),(10.4,-6.6,1.4),(-4,-7.4,1.),(5.4,-7.6,1.2),(-9.6,3.2,.7),(9.8,3.6,.8)):
        d=fib(9)*[1,.6,.8]*s*.42;o.append(mat(shapes.mesh([(shapes.ell(tuple(q),(s*.62,s*.5,s*.55)),C_('5a4a48')*(.8+.3*r.random()),.12*s) for q in d],.11*max(.6,s*.5),.1,None,.1),'stone'));o[-1]=place(o[-1],(a,FL+.25*s,b))
    n=300;q=r.random((n,2))*[40,11]-[20,5];o.append(mat(sph(np.c_[q[:,0],np.full(n,FL+.02),q[:,1]],.04+.08*r.random(n),C_('7a5a4a')*(.6+.6*r.random((n,1))),.03),'stone'))
    if not dry:
        n=260;q=r.random((n,2))*[40,9]-[20,6];a=np.c_[q[:,0],np.full(n,FL),q[:,1]];o.append(mat(cap(a,a+np.c_[r.normal(0,.12,n),.25+.35*r.random(n),r.normal(0,.1,n)],.035,C_('7f9a4a')*(.7+.5*r.random((n,1))),.04),'cloth'))
    else:
        for i in range(26):
            a=V3(r.uniform(-15,15),FL+.05,r.uniform(-4,5));q=[a]
            for j in range(5):q.append(q[-1]+V3(r.uniform(-.5,.9),0,r.uniform(-.35,.35)))
            o.append(cap(np.array(q[:-1]),np.array(q[1:]),.03,C_('5a3a28'),.0))
    return np.concatenate(o)
def isle(u,dry=False):
    """open island ground with rocks, the sea and another island behind; dry: cracked and brown"""
    sky='f0c890' if dry else 'a9d8e8';P=[_isle(dry),mat(blocks([(0,8.,-34.)],[(150,64,.2)],C_(sky,.8),.02,em=.35),'cloth')]
    x=np.linspace(-46,46,120);z=np.linspace(-32,-10,16);X=np.stack(np.broadcast_arrays(x[None],FL-1.0+.10*np.sin(x*1.4+u*1.1)[None]+.07*np.sin(z*2.2+u)[:,None],z[:,None]),-1);P.append(grid(X,C_('2f8a9f' if not dry else '3f7f8a',.75),.12,.5))
    for a,s in ((-17,5.5),(13,8.)):
        v=np.linspace(-1,1,30);X=np.stack(np.broadcast_arrays(a+v[None]*s*1.5,FL-1.+(np.exp(-(v*1.9)**2)*s*.52)[None]*np.linspace(0,1,6)[:,None],-30.+0*v[None]),-1);P.append(mat(grid(X,C_('6f7f7a' if not dry else '9a7a5a',.8),.15,.02),'cloth'))
    P+=[rimlight((.65,.45,-.6),C_('ffe0a0')*.8)];L=dict(key=(2.35,2.0,1.5),fill=(.34,.37,.44)) if not dry else dict(key=(2.7,2.05,1.25),fill=(.34,.28,.28))
    return np.concatenate(P),dict(L,dir=(-.5,.68,.6),shadow=1.,reach=20.,exposure=.95)
def px(p,eye,tg=(0,0,0),fov=38):
    """where the point p lands on the 1920 x 1080 picture for this camera"""
    e=np.asarray(eye,float);f=unit(np.asarray(tg,float)-e);r=unit(np.cross(f,[0,1,0]));w=np.cross(r,f);d=np.asarray(p,float)-e;k=540/np.tan(np.radians(fov/2))/(d@f);return 960+(d@r)*k,540-(d@w)*k
