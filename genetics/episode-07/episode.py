"""Episode 7: editing the book (CRISPR, gene therapy, trials, ethics, screening, reading the news)."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','common'))
from kit import *
import sets
RD=rgb('ff4a5a');GRN=rgb('46d98c');TINTS=('8fb8ff','ffd38a','ff9fc0','9fe8c8','c9a8ff')
HEXB={'A':(70,205,130),'T':(255,105,150),'C':(80,170,255),'G':(255,205,80)}
SEQ7='GATTCCATGGCATTGCAAGTC'
# ---------- props ----------
W1=dict(skin='light',hair='dark',style='curls',fit='jacket',pose='talk',turn=.25)
W2=dict(skin='fair',hair='blond',style='bob',fit='jacket',pose='clasp',turn=-.25)
ME=dict(skin='tan',hair='dark',style='long',fit='jumper')
VG=dict(skin='brown',hair='black',style='long',fit='dress')
def ladder(seq,y=0.,dx=1.12,gap=0.,at=None,hide=(),lit=(),litc=GRN,x0=0.,split=0.,bad=None):
    """flat two-strand text; at: cut position, gap: how far the halves move apart, split: opens the strands"""
    n=len(seq);x=(np.arange(n)-(n-1)/2)*dx+x0
    if at is not None:x=x+np.where(np.arange(n)<at,-gap/2,gap/2)
    o=[]
    for sy,s in ((1,seq),(-1,''.join(PAIR[l] for l in seq))):
        yy=y+sy*(.52+split*.5);yr=y+sy*(1.25+split*.5)
        for i,l in enumerate(s):
            if (i,sy) in hide or i in hide:continue
            col=BASE[l]*.8;e=.2
            if i in lit:e=.75
            if bad==i:col=RD;e=.8
            o+=[sph([x[i],yy,0],.46,col,e),glyph([x[i],yy,.55],.42,l),cap([x[i],yy+sy*.4,0],[x[i],yr,0],.1,BACK,.1)]
        for a,b in ([(0,n)] if at is None else [(0,at),(at,n)]):
            q=[x[i] for i in range(a,b) if not ((i,sy) in hide or i in hide)]
            if len(q)>1:o.append(cap([q[0]-.35,yr,0],[q[-1]+.35,yr,0],.15,rgb('8fa6ea'),.15))
    return np.concatenate(o)
def lx(i,n=len(SEQ7),dx=1.12):return (i-(n-1)/2)*dx
@lru_cache(None)
def _cas():
    """scissors protein: a large upper and a small lower lobe joined on the left, a groove for the DNA between them, two cutting teeth"""
    a=rgb('c0508c');b=rgb('8a5ad0')
    def bumpy(shape,k=.2):f,lo,hi=shape;return (lambda p:f(p)-k*(shapes._noise(p,1.15)-.5)-.4*k*(shapes._noise(p+7,2.6)-.5)),lo-.2,hi+.2
    o=[(bumpy(shapes.ell((.2,2.0,0),(3.7,1.55,1.25))),a,.02),(bumpy(shapes.ell((-1.6,2.5,.1),(2.0,1.5,1.2))),a*1.12,.3),(bumpy(shapes.ell((.1,-3.0,0),(3.3,1.35,1.15))),b,.02),(bumpy(shapes.ell((-3.5,-.6,-.1),(1.15,2.5,1.0))),a*.5+b*.5,.7)]
    m=shapes.mesh(o,.085,.05,None,.3,.3);t=[cap([x,y,.95],[x,y+d,.95],.17,GOLD,.35) for x,y,d in ((1.3,.75,-.55),(1.3,-1.85,.55))]
    return np.concatenate([m]+t)
def cas9(pos,s=1.,guide=''):
    """molecular scissors: a two-lobed protein that holds a guide strip above the DNA"""
    pos=np.array(pos,float);o=[place(_cas(),pos+[0,0,-1.9 if guide else 0],s)]
    if guide:
        n=len(guide);x=(np.arange(n)-(n-1)/2)*1.12;o.append(tube(np.stack([x+pos[0],0*x+pos[1]+.7,0*x+pos[2]],1),.14,MRNA,.5))
        for a,l in zip(x,guide):o+=[sph([a+pos[0],pos[1],pos[2]],.44,BASE[l]*.8,.35),glyph([a+pos[0],pos[1],pos[2]+.55],.4,l)]
    return np.concatenate(o)
@lru_cache(None)
def _cot():
    """painted wooden cot seen from above: firm flat mattress and fitted sheet (nothing loose by the head)"""
    from mini import blocks,lathe,torus,stitches,sweep
    paint_=rgb('e9ddc4')*.82;wd=rgb('b9793f');o=[]
    def q(p_,n_,c_):
        u=(p_[:,0]+p_[:,1])*2.6;v=(p_[:,0]-p_[:,1])*2.6;line=np.minimum(np.abs(u-np.round(u)),np.abs(v-np.round(v)));return c_*(1-.10*np.clip((.06-line)/.04,0,1))[:,None]
    def pad(p_):
        q_=np.abs(p_-np.array([.2,0,-.66],np.float32))-np.array([2.72,1.58,.03],np.float32);u=(p_[:,0]+p_[:,1])*2.6;v=(p_[:,0]-p_[:,1])*2.6
        puff=.02*(np.abs(np.sin(np.pi*u)*np.sin(np.pi*v))**.4);return np.linalg.norm(np.maximum(q_,0),axis=1)+np.minimum(q_.max(1),0)-.17-puff*(p_[:,2]>-.66)
    m=shapes.mesh([((pad,np.array([-2.8,-1.9,-.95]),np.array([3.2,1.9,-.4])),rgb('f6eedc')*.86,.01)],.03,.03,q,.03);m[:,11]=30+.03;o.append(m)
    o.append(mat(blocks([(.2,0,-.98)],[(6.0,3.75,.34)],wd*.8,.1,gloss=.5),'wood'))
    R=[(-2.82,-1.86),(3.22,-1.86),(3.22,1.86),(-2.82,1.86)]
    for i in range(4):
        a_,b_=np.array(R[i]),np.array(R[(i+1)%4]);top=.62
        rail=np.linspace([*a_,top],[*b_,top],30);o.append(mat(sweep(rail,.13,.10,wd,k=16,gloss=.6),'wood'))
        o.append(mat(sweep(np.linspace([*a_,-.82],[*b_,-.82],30),.12,.12,paint_,k=12,gloss=.5),'paint'))
        n=10 if i%2==0 else 6
        for k in range(1,n):
            x=lerp(a_,b_,k/n);o.append(mat(lathe([(.05,-.82),(.058,-.5),(.05,-.38),(.085,-.2),(.085,-.12),(.05,.04),(.042,.3),(.058,.54),(.06,.62)],paint_,(x[0],x[1],0),14,rot('x',np.pi/2),gloss=.6),'paint'))
        o.append(mat(lathe([(.15,-1.15),(.15,.6),(.19,.66),(.19,.72),(.11,.77),(.08,.82),(.17,.92),(.19,1.0),(.14,1.09),(.01,1.13)],wd,(a_[0],a_[1],0),24,rot('x',np.pi/2),gloss=.65),'wood'))
    return np.concatenate(o)
def cot_flat(breath=0.):
    B=people.baby().copy();x=B[:,1];z=B[:,3];B[:,3]=z+.035*breath*np.exp(-((x-.35)/.7)**2)*(z>.1);return np.concatenate([_cot(),B])
def drip(x,y=-3.6,h=7.):
    """hospital stand with a bag of clear liquid; returns the prims, the bag hangs to the right"""
    b=rgb('b9c4d8')*.7
    return np.concatenate([cap([x,y,0],[x,y+h,0],.09,b,.1),cap([x-.8,y,.3],[x+.8,y,-.3],.09,b,.1),cap([x-.8,y,-.3],[x+.8,y,.3],.09,b,.1),cap([x,y+h,0],[x+.9,y+h,0],.08,b,.1),cap([x+.9,y+h,0],[x+.9,y+h-.35,0],.04,b,.1),place(_bag(),(x+.9,y+h-1.15,0))])
@lru_cache(None)
def _bag():
    f=lambda p:(lambda e:np.linalg.norm(np.maximum(e,0),axis=1)+np.minimum(e.max(1),0)-.18)(np.abs(p)-np.array([.42,.62,.04],np.float32))
    return np.concatenate([shapes.mesh([((f,np.array([-.7,-.9,-.3]),np.array([.7,.9,.3])),rgb('a8dcf4'),.01)],.04,.22,lambda p,n,c:np.where((p[:,1]>.35)[:,None],rgb('e6f4fc'),c),.6),slab((0,.05,.24),(.6,.5,.02),rgb('ffffff')*.85,em=.1),cap([0,-.78,0],[0,-1.05,0],.07,rgb('e6f4fc'),.2)])
@lru_cache(None)
def heart():
    q=rgb('e0405a');return shapes.mesh([(shapes.ell((-.42,.35,0),(.62,.6,.42)),q,.01),(shapes.ell((.42,.35,0),(.62,.6,.42)),q,.05),(shapes.cone((0,.1,0),(0,-.85,0),.62,.08),q,.25)],.04,.08,None,.5)
@lru_cache(None)
def lectern():
    w=rgb('8a5a3a');a=np.linspace(0,1,14);return np.concatenate([slab((0,-1.7,0),(1.9,3.2,1.1),w),slab((0,-1.7,.56),(1.4,2.5,.04),w*1.25),slab((0,.05,.1),(2.4,.18,1.5),w*1.2,rot('x',.25)),slab((0,-3.35,0),(2.3,.2,1.5),w*.8),tube(np.stack([.5+0*a,.1+.75*a,.1-.35*a**2],1),.045,rgb('b9c4d8'),.1),sph([.5,.9,-.25],.15,rgb('20263c'),.05)])
@lru_cache(None)
def factory():
    q=rgb('7a86a8');o=[slab((0,-.35,0),(2.0,.9,.9),q),slab((-.55,.5,0),(.34,1.2,.34),q*.8),slab((.05,.4,0),(.34,1.0,.34),q*.8)]+[slab((-.7+.47*i,-.3,.46),(.26,.3,.02),GOLD,em=.6) for i in range(4)]
    return np.concatenate(o)
def smoke(pos,u,s=1.):
    o=[]
    for x0,y0 in ((-.55,1.15),(.05,.95)):
        for i in range(5):q=(u*.35+i/5)%1;o.append(sph([x0+.7*q+.08*np.sin(i*2+u),y0+.62*q,0],.12+.2*q*(1-q)*2,rgb('8a90a0')*.7,.12))
    return place(np.concatenate(o),pos,s)
@lru_cache(None)
def die():
    f=lambda p:(lambda e:np.linalg.norm(np.maximum(e,0),axis=1)+np.minimum(e.max(1),0)-.14)(np.abs(p)-.46);dk=rgb('1a2038')
    return np.concatenate([shapes.mesh([((f,np.full(3,-.7),np.full(3,.7)),rgb('f4f0e6'),.01)],.04,.08,None,.3),sph([0,0,.59],.13,dk,0)]+[sph([.59,y,z],.1,dk,0) for y in (-.25,.25) for z in (-.25,.25)]+[sph([x,.59,-x],.1,dk,0) for x in (-.25,0,.25)])
def lipo(pos,s=.5,load=True):
    x=np.linspace(-.5,.5,30);o=[memb([0,0,0],1.0,rgb('ffe6a0'),.45,[[2,2,1]])]
    if load:o.append(tube(np.stack([x,.22*np.sin(x*14),0*x],1),.08,MRNA,.8))
    return place(np.concatenate(o),pos,s)
def chair(pos,s=1.):
    """empty hospital chair"""
    c=rgb('4a8f9c')*.8;m=rgb('b9c4d8')*.7;o=[slab((0,0,0),(2.2,.32,2.0),c),slab((0,1.5,-.95),(2.2,2.8,.3),c,rot('x',-.12)),slab((0,2.6,-1.0),(1.5,.6,.36),rgb('e8eef8')*.7,rot('x',-.12))]
    for sx in (-1,1):
        o+=[slab((sx*1.2,.75,.05),(.22,.18,1.9),m),cap([sx*1.2,.7,.85],[sx*1.2,-1.7,.85],.08,m,.05),cap([sx*1.2,.7,-.85],[sx*1.2,-1.7,-.85],.08,m,.05)]
    return place(np.concatenate(o),pos,s,rot('y',-.45))
def embryo(pos,n=8,s=1.,edit=0.,u=0.):
    q=fib(n)*.82 if n>1 else np.zeros((1,3));o=[]
    for i,p in enumerate(q@rot('y',u*.3).T):o+=[memb(p,.8 if n>1 else 1.4,rgb('ffc6a0'),.45,[[1+i,2,3]]),sph(p,.2,lerp(rgb('9a6bff'),RD,edit),.4+.5*edit)]
    return place(np.concatenate(o),pos,s)
def toggle(x,y,on,al=1.):return [box(x,y,190,96,(70,210,140,255) if on else (90,98,130,255),al,48),disc(x+(47 if on else -47),y,38,(255,255,255,255),al)]
def news7(u,t0,n,text,q,t1):
    a=A(u,t0,.6,t1);lines=wrap(text,46);o=[box(W/2,300,1500,190,(240,232,214,255),a,10),T('HEADLINE %d  ·  MADE-UP EXAMPLE'%n,W/2,238,28,(150,60,40),a,flat=True)]+[T(l,W/2,320+j*70,60,(28,24,30),a,'ExtraBold',True) for j,l in enumerate(lines)]
    for i,(tt,s) in enumerate(q):v=A(u,tt)*a;o+=[box(W/2,500+i*110,1000,88,(14,20,48,225),v,18,(255,214,110,255),3),T(s,W/2,500+i*110,46,GLD,v)]
    return o
# ---------- scenes ----------
def s_open(u,d,t,c):
    P=[dust(t)];lab=[];so=c('Somewhere inside');nw=c('And now, for');td=c('Today we ask');la=c('This is the last');by=c('And by the end')
    if u<nw:P.append(place(open_book(),(0,-.1,0),2.1));P.append(glow([2.75,.92,1.7],.55*(1+.15*np.sin(u*5)),RD,1.6*A(u,so+.4)))
    else:
        P+=[ladder(SEQ7,-.6,bad=10)];k=K(u,nw+1,2.2);P.append(pencil((.25,lerp(6,1.15,k)+.1*np.sin(u*2.4),1.3),.8,-1.0));P.append(glow([0,-.1,1.0],1.2,RD,.6))
        lab+=[L('Episode 7',205,td+.6,u,44,SOFT,W/2,la)]
    lab+=heads(u,c,('You have a','3,000,000,000 letters'),('Somewhere','one of them is wrong',60,ROSE),('And now','a tool that can go to that exact spot',56,MINT),('Today we ask','EDITING THE BOOK',100),('This is the last','the last chapter of our story'),('And by the end','soon you will read the news on your own',56,GLD))
    return out(np.concatenate(P),[np.sin(u*.12)*.5,.2,19],ap=1.1,lab=lab)
def s_find(u,d,t,c):
    P=[dust(t)];lab=[];ba=c('It was found');vi=c('When a virus');bk=c('If the virus');tw=c('In twenty twelve');cr=c('It is called CRISPR');gu=c('One is a guide');ot=c('The other is');sl=c('The guide slides');fi=c('Find, like');ct=c('Then the scissors');nb=c('In twenty twenty, the')
    G='CAUGGCA'
    if u<tw:
        P.append(place(_capm(),(1.6,.0,-1),3.8*A(u,.2,1.0)+.01,rot('z',.05*np.sin(u))));x=np.linspace(-1.8,5.0,60);P.append(duplex(np.stack([x,-1.0+.3*np.sin(x*1.5),0*x+1.9],1),.3,u*.3,hl=[(.42,.58,GOLD,.9*K(u,vi+3.0,.8))]))
        k=K(u,vi+.4,1.8);a=1-K(u,bk-.3,.8);P.append(capsule(lerp(v3(-14.5,3.4,1.5),v3(-5.1,2.4,1.5),k),1.0*a+.01,rot('z',u*.4),1-K(u,vi+2.2,.8)));
        q=K(u,vi+2.2,1.4)
        if 0<q<1:P.append(tube(line3(lerp(v3(-4.4,1.9,2.4),v3(1.2,-1.0,2.4),q)-v3(.7,0,0),lerp(v3(-4.4,1.9,2.4),v3(1.2,-1.0,2.4),q)+v3(.7,0,0),8),.12,GOLD,.9))
        if u>bk:
            k=K(u,bk+.2,1.4);z=K(u,bk+2.4,.9)
            for sx in (-1,1):P.append(tube(line3(v3(lerp(-11,-3.0,k)+sx*1.0+sx*z*1.0-0*1,1.0+z*sx*.35,2.6),v3(lerp(-11,-3.0,k)+sx*.05+sx*z*1.0,1.0+z*sx*.25,2.6),10),.16,MRNA,.8))
            P.append(scissors((lerp(-8,-3.0,k),1.9 if z<.2 else 2.2,2.7),np.pi,.4*(1-z)+.05,.9))
        lab+=[T('a saved snippet of the virus',scr(1.6,0)[0],895,42,GLD,A(u,vi+3.2)),T('bacterium',scr(6.4,0)[0],250,42,SOFT,A(u,ba))]
    elif u<gu-.3:
        P+=[person(-5.8,'woman','ffb98a',1.35,-2.8,**W1),person(5.8,'woman','8fb8ff',1.35,-2.8,**W2),cas9((0,.6,0),.8*K(u,tw+1,1)+.01)]
        lab+=[T('Emmanuelle Charpentier',scr(-5.8,0)[0],870,42,GLD,A(u,tw+.8)),T('Jennifer Doudna',scr(5.8,0)[0],870,42,GLD,A(u,tw+1.6))]
    elif u<nb:
        i0=8;k=K(u,sl+.2,3.2);xg=lerp(-8.6,lx(i0),ease(k)) if u>sl else -8.6;s=K(u,ct+.3,.5);g=1.5*K(u,ct+.8,1.0);on=k>.97
        P.append(ladder(SEQ7,-1.6,lit=range(5,12) if on else (),at=9,gap=g,split=.0))
        if u<sl:
            P.append(cas9((0,.35,.2),1.0,G));lab+=[T('guide: letters you choose',330,330,42,MINT,A(u,gu+.4)),T('Cas9: the scissors',1580,330,42,(255,190,130),A(u,ot+.4))]
        else:P.append(cas9((xg,.35,.2),1.0,G))
        if on:P.append(glow([lx(i0),-1.1,.9],3.0,GRN,.25))
        if u>ct:P.append(scissors((lx(8.5),1.1-s*.6,1.8),np.pi,.42*(1-s)+.04,1.0))
        if u>fi:lab+=[box(W/2,890,900,74,(240,244,255,255),A(u,fi,.4,ct),37),T('find:  CATGGCA',W/2,890,44,(40,50,90),A(u,fi+.2,.4,ct),'Bold',True)]
    else:
        a=np.linspace(0,2*np.pi,60);r=np.linspace(0,1.7,8)[:,None];g=rgb('e8b33a');P+=[person(-5.8,'woman','ffb98a',1.35,-2.8,**W1),person(5.8,'woman','8fb8ff',1.35,-2.8,**W2),place(np.concatenate([surf(np.stack(np.broadcast_arrays(r*np.cos(a),r*np.sin(a),.1),-1),g,.12,.6),tube(np.stack([1.72*np.cos(a),1.72*np.sin(a),0*a],1),.14,rgb('ffe08a'),.3)]),(0,.6,0),1.3,rot('y',.25*np.sin(u)))]
        X,Y=scr(0,.6);lab+=[T('2020',X,Y,80,(90,58,10),1,'ExtraBold',True),T('Emmanuelle Charpentier',scr(-5.8,0)[0],870,42,GLD,1),T('Jennifer Doudna',scr(5.8,0)[0],870,42,GLD,1)]
    lab+=heads(u,c,('The tool was','not invented from nothing'),('It was found','it was found in bacteria'),('When a virus','a snippet, like a photo of a burglar',56),('If the virus','recognised, and cut up',60,MINT),('In twenty twelve','2012: from defence to tool'),('It is called CRISPR','CRISPR',96,GLD),('One is a','1. a guide'),('The other is','2. molecular scissors'),('The guide slides','slide, until the words match'),('Find, like','FIND',84,GLD),('Then the scissors','…and CUT',84,ROSE),('In twenty twenty, the','a shared Nobel Prize',60,GLD),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab,bg=WARM if u<tw else BLUE)
@lru_cache(None)
def _capm():
    return memb([0,0,0],1.0,rgb('6fd08a'),.42,[[3,2,1]])*1.
def s_mend(u,d,t,c):
    P=[dust(t)];lab=[];ce=c('A cell hates');gl=c('If it simply');br=c('That usually');sm=c('Sometimes, that');pt=c('To put in new');hd=c('That is harder');nt=c('And there are newer');on=c('One of them can');np_=c('None of them');ge=c('Sometimes the guide');of=c('That is called an off')
    if u<pt:
        k=K(u,gl+.4,1.8);P.append(ladder(SEQ7,0,at=10,gap=lerp(2.6+.15*np.sin(u*3),-2.24,k),hide=(9,10) if u>gl+.3 else ()));
        for sx in (-1,1):P.append(blob((sx*lerp(4.5,1.5,K(u,ce+.3,1.5)),2.6+.2*np.sin(u*2+sx),.6),.85*K(u,ce+.1,.8)+.01,'46c0b0',2+sx,rot('z',u*.4*sx)))
        lab+=[T('two letters lost',W/2,800,48,ROSE,A(u,gl+2.0)),T('recipe broken',W/2,870,48,SOFT,A(u,br+.4,.5,sm)),T('handy, when you want a recipe switched off',W/2,870,46,GLD,A(u,sm+.4))]
    elif u<nt:
        k=K(u,pt+1.0,2.4);h=tuple(i for i in (7,8,9,10,11,12) if i-7>=k*6);P.append(ladder(SEQ7,1.6,at=10,gap=0,hide=h,lit=range(7,13),litc=GRN))
        s=SEQ7[5:15];x=[(i-9.5)*1.12 for i in range(5,15)];P+=[sph([[a,-2.2,0]],.46,BASE[l]*.8,.5) for a,l in zip(x,s)]+[glyph([a,-2.2,.55],.42,l) for a,l in zip(x,s)]+[cap([x[0]-.4,-2.95,0],[x[-1]+.4,-2.95,0],.15,GRN,.5)]
        lab+=[T('a correct version to copy from',scr(0,0)[0],865,46,MINT,A(u,pt+.6)),T('harder, and it does not always work',W/2,205,44,SOFT,A(u,hd))]
    elif u<np_:
        k=K(u,on+1.8,.8);s=SEQ7[:10]+('A' if k<.5 else 'G')+SEQ7[11:];P.append(ladder(s,-1.2,bad=10 if k<.5 else None,lit=(10,) if k>.5 else ()));P.append(pencil((.15,lerp(9,1.0,K(u,on,1.4))+.12*np.sin(u*9)*(0<k<1),1.2),.8,-1.0));P.append(glow([0,-.7,.9],1.2,RD if k<.5 else GRN,.6))
        lab+=[T('one letter, no full cut',W/2,850,48,MINT,A(u,on+1))]
    else:
        g='CATGGCA';b='CATGACA';w=100
        for j,(s,y,nm,t0,cc) in enumerate(((g,330,'guide',np_+.2,(63,224,200)),(g,520,'right place',ge-.4,(120,235,170)),(b,710,'almost right',ge+1.2,(255,90,110)))):
            a=A(u,t0);lab.append(T(nm,420,y,46,cc,a))
            for i,l in enumerate(s):m=j==2 and i==4;lab+=[box(690+i*w,y,86,104,HEXB[l]+(255,),a,10,(255,60,80,255) if m else None,9),T(l,690+i*w,y,60,(20,24,44),a,'ExtraBold',True)]
        lab+=[T('match',1510,520,46,MINT,A(u,ge)),T('mistake',1530,710,46,ROSE,A(u,ge+1.8))]
    lab+=heads(u,c,('But the cut','the cut is only half of it'),('A cell hates','the cell rushes to repair it'),('If it simply','glued back, with letters lost'),('That usually','that usually breaks the recipe'),('Sometimes, that','sometimes, that is the plan'),('To put in','to write new text, give it a copy',58,MINT),('And there are newer','newer tools'),('One of them can','a pencil with an eraser',62,GLD),('None of them','none is perfect'),('Sometimes the guide','a place that looks almost right'),('That is called an off','OFF-TARGET EDIT',84,ROSE),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_delivery(u,d,t,c):
    P=[dust(t)];lab=[];ho=c('How do you');fr=c('The first is');tk=c('Take cells out');se=c('The second is');pk=c('Pack the tool');ha=c('That is much');ol=c('There is also');cy=c('It carries in');ad=c('Adding a page')
    if u<fr:P+=[person(-1.6,'man','ffd38a',1.4,-3.4,skin='olive',hair='dark',style='beard',fit='shirt',pose='rest',turn=.3),place(cas9((0,.5,0),1),(6.2,.4,0),.44),lipo((6.2,.4,.8),2.6,False)];lab+=[T('?',scr(2.2,0)[0],scr(0,.4)[1],120,GLD,A(u,ho))]
    elif u<se:
        P+=[person(-6.6,'man','ffd38a',1.35,-3.3,skin='olive',hair='dark',style='beard',fit='shirt',pose='rest',turn=.2),dish((4.6,-.3,0),24,1.05,3)];k=(u-tk)/2.6
        for i in range(8):
            q=(k*1-i*.06);q=q-np.floor(q) if q>0 else -1
            if q<0:continue
            back=((k-i*.06)%2)>1;p0,p1=v3(-6.0,.6,1),v3(4.6,-.3,1);p=lerp(p1,p0,q) if back else lerp(p0,p1,q);p=p+[0,(2.4 if not back else -2.2)*np.sin(np.pi*q),0];P.append(sph(p,.24,GRN if back else rgb('ffd9b0'),.6))
        a=np.linspace(.15,np.pi-.15,40);lab+=[T('out',scr(-1.0,0)[0],scr(0,3.2)[1],42,SOFT,A(u,tk)),T('edited, checked',scr(4.6,0)[0],820,42,MINT,A(u,tk+2)),T('back in',scr(-1.0,0)[0],scr(0,-2.9)[1],42,MINT,A(u,tk+2.8))]
    elif u<ol:
        P+=[person(4.4,'woman','ff9fc0',1.45,-3.5,skin='deep',hair='black',style='bun',fit='tee',pose='rest',turn=-.2),drip(-8.8,-3.7,6.9)]
        for i in range(9):q=((u-pk)*.28-i*.11)%1 if u>pk else 0;P.append(lipo((lerp(-7.9,4.4,q),.7+.55*np.cos(q*9)*(1-q)+.08*np.sin(u*2+i),.9),.58*min(1,(1-q)*8,q*7)+.005)) if u>pk else None
        P.append(glow([4.4,.8,1.2],1.2,GRN,.6*A(u,pk+3)))
        lab+=[T('hard to aim, hard to undo',scr(-2.4,0)[0],760,46,ROSE,A(u,ha))]
    else:
        P.append(place(open_book(),(0,.3,0),1.95));P.append(glow([-2.5,.87,1.6],.8,RD,1.0*A(u,ol)));k=K(u,cy+.5,2.2);rows=[slab(((i%2)*.1-.05,1.0-i*.22,.04),(1.3-.25*(i%3),.06,.02),BASE['ATCG'[i%4]],em=.5) for i in range(10)]
        P.append(place(np.concatenate([slab((0,0,0),(1.9,2.6,.05),rgb('d8ffe6'),em=.15)]+rows),(lerp(15,2.6,k),.3,1.5+1.3*(1-k)),1.5,rot('z',.5*(1-k)+.05)));lab+=[T('broken recipe: left where it is',scr(-4.6,0)[0],868,40,ROSE,A(u,cy+2)),T('a working copy',scr(3.2,0)[0],868,40,MINT,A(u,cy+1.6))]
    lab+=heads(u,c,('Now the hard','now the hard part'),('How do you','how do you reach the right cells?'),('There are two','two ways'),('The first is','OUTSIDE THE BODY',80,GLD),('The second is','INSIDE THE BODY',80,GLD),('There is also','an older idea: GENE THERAPY',64,GLD),('It does not have','it does not have to edit anything'),('It carries in','it carries in a working copy'),('Adding a page','adding a page, not fixing one',62,MINT),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.1,lab=lab)
def s_victoria(u,d,t,c):
    P=[dust(t,(1,.6,.6))];lab=[];vg=c('Victoria Gray');tn=c('In twenty nineteen');su=c('And here is');nf=c('The treatment does not');bf=c('Before you were');sb=c('Soon after');ct=c('The treatment cuts');co=c('So the baby');ap=c('It was approved');tr=c('In the trial');nt=c('But it is not');ch=c('First comes');wk=c('It means weeks')
    if u<su:
        r=np.random.default_rng(5)
        for i in range(11):P.append(rbc((-10+i*2+r.normal(0,.3),r.uniform(-3,3),-2.5),i%2*1.,.9,rot('z',i*1.3+u*.1)@rot('x',-.5)))
        if u>vg:P+=[person(0,'woman','c9a8ff',1.5,-3.8,pose='clasp',**VG),glow([0,0,-3],4,GOLD,.25)];lab+=[T('Victoria Gray',W/2,195,48,GLD,A(u,vg+.3,.5,tn-.1)),T('Victoria Gray, 2019',W/2,195,48,GLD,A(u,tn+.4))]
    elif u<ap:
        on1=not(sb+.9<u<co+.4);rows=((-1,'baby recipe',on1,370),(1,'adult recipe, with the typo',u>sb+.9,650))
        for k_,nm,on,y in rows:
            a=A(u,su+.3 if k_>0 else bf);lab+=[T(nm,560,y,48,(255,214,150) if k_<0 else ROSE,a)]+toggle(1010,y,on,a)
        k=K(u,co+1.0,2.0)
        if u<bf:P.append(ladder(SEQ7[6:15],.0,bad=4));lab=[T('the typo stays',W/2,820,50,ROSE,A(u,nf+.6))]
        else:
            for i in range(3):P.append(rbc((6.6+(i-1)*1.6,(i%2)*1.7-.6,0),1-k if u>sb+1 else 0,1.0,rot('z',i*1.2)@rot('x',-.5+.1*np.sin(u+i))))
            if u>ct:P.append(scissors((lerp(8,2.0,K(u,ct,1.0)),2.0,1.0),np.pi/2,.4*(1-K(u,ct+1.0,.5))+.04,.9));
            lab+=[T('the off switch is cut',1010,475,40,MINT,A(u,ct+1.4))]
    elif u<nt:
        for i in range(31):
            x=430+(i%11)*106+(53 if i//11==2 else 0)*0;y=380+(i//11)*130;ok=i<29;lab.append(disc(x,y,42,((90,215,150) if ok else (110,118,150))+(255,),A(u,tr+.05*i),(230,240,255,255),3))
        lab+=[T('29 of 31: at least a year without a severe crisis',W/2,790,46,MINT,A(u,tr+2)),T('Casgevy, approved in 2023',W/2,520,60,GLD,A(u,ap+.4,.5,tr-.1))]
    else:
        for i,(s,t0) in enumerate((('strong chemotherapy first',ch),('weeks in hospital',wk),('very expensive',wk+1.6))):lab+=tag(s,1230,360+i*160,A(u,t0),50,color=(ROSE,GLD,GLD)[i])
        P+=[person(-5.0,'woman','c9a8ff',1.45,-3.5,pose='rest',turn=.2,**VG),drip(-9.2,-3.7,7.2)];q=np.linspace(0,1,26);P.append(tube(np.stack([-8.3+2.35*q,1.3-1.55*q-1.5*np.sin(np.pi*q),.25*q],1),.05,rgb('bfe8ff'),.4))
    lab+=heads(u,c,('Remember sickle','remember sickle cell disease?'),('In twenty nineteen',''),('And here is','here is the surprise'),('The treatment does not','it does not fix the typo',62,ROSE),('Before you were','before birth: a different recipe'),('Soon after','then a switch turns it off'),('The treatment cuts','the treatment cuts that switch',58,MINT),('So the baby','the baby version does the job',58,MINT),('It was approved',''),('In the trial','the trial'),('But it is not','not a simple injection'),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.1,lab=lab,bg=RED if u<su else BLUE)
def s_baby(u,d,t,c):
    P=[dust(t)];lab=[];bb=c('A baby in');tm=c('A team built');sd=c('They sent');yr=c('A year later');dc=c('His doctors');cu=c('They do not');one=c('It was one child');bu=c('But it showed')
    if u<tm:
        room,light=sets.nursery(cot_flat(np.sin(u*2.2)),u);k=ease(u/tm)
        lab=heads(u,c,('In twenty twenty-five','another first'),('A baby in','a rare typo lets poison build up'),y=90)+[T('Philadelphia, 2025',W/2,175,42,GLD,A(u,bb+.4))]
        el=np.radians(lerp(57,59,k));D=lerp(10.6,9.3,k);tg=np.array([lerp(-.1,-.4,k),-.95,lerp(-.3,-.45,k)]);eye=tg+D*np.array([lerp(.10,0,k),np.sin(el),np.cos(el)])
        return out(room,eye,tg,fov=31,focus=D-.55,ap=4.2,bg=(rgb('1a120c'),rgb('6a4a34'),light),bloom=.12,fog=.006,lab=lab)
    elif u<sd:
        k=K(u,tm+3.4,.8);s=SEQ7[:10]+('A' if k<.5 else 'G')+SEQ7[11:];P.append(ladder(s,.6,bad=10 if k<.5 else None,lit=(10,) if k>.5 else ()));P.append(pencil((.15,lerp(6,2.7,K(u,tm+1.6,1.4)),1.2),.55,-1.2))
        for i in range(6):a=A(u,tm+.5*i);lab+=[box(560+i*160,800,130,100,(240,232,214,255),a,12),T(str(i+1),560+i*160,800,54,(28,24,30),a,'ExtraBold',True)]
        lab+=[T('months',W/2,890,40,SOFT,A(u,tm))]
    elif u<yr:
        P.append(place(liver(),(4.2,-.1,0),1.75,rot('y',.12*np.sin(u*.6))));
        for i in range(9):q=((u-sd)*.3-i*.11);q=q%1 if q>0 else 0;P.append(lipo((lerp(-8.6,3.0+.5*np.sin(i),q),1.1*np.sin(i*2.1)*(1-.6*q),1.7),.62*min(1,(1-q)*7,q*6)+.005))
        P.append(glow([3.8,-.1,2.0],2.4,GRN,.4*A(u,sd+3)));lab+=[T('liver',scr(4.2,0)[0],820,46,SOFT,1),T('tiny fat capsules',scr(-6.2,0)[0],820,42,GLD,1)]
    else:
        k=np.clip((u-yr)/4.5,0,1);x=lerp(-6.4,.6,k);pw=f'walk{int(u*8.5)%8}' if k<1 else 'rest'
        P+=[floor(-3.55,col='5a3c28'),person(x,'toddler','8fd0ff',.62,-3.18,.6,skin='light',hair='brown',pose=pw,yaw=1.0*(1-K(u,yr+4.2,.8)),turn=-.3 if k<1 else 0),person(4.0,'woman','ff9fc0',1.35,-2.72,skin='light',hair='brown',style='long',fit='dress',pose='clasp',turn=-.35,yaw=-.35),person(7.2,'man','ffd38a',1.35,-2.72,skin='fair',hair='dark',style='short',fit='jumper',pose='rest',turn=-.4,yaw=-.3)];lab+=[T('watched for years to come',W/2,895,44,SOFT,A(u,dc+1.2,.5,one)),T('one child, one letter',W/2,895,48,GLD,A(u,one))]
    lab+=heads(u,c,('In twenty twenty-five','another first'),('A baby in','a rare typo lets poison build up'),('A team built','an editor for his exact letter',58,GLD),('They sent','sent to his liver, in capsules'),('A year later','a year later: walking, and talking',58,MINT),('His doctors','his doctors are careful'),('They do not','they do not call it a cure',58,ROSE),('It was one','a beginning'),('But it showed','a tool made for a single person',60,GLD),y=90)
    return out(np.concatenate(P),[np.sin(u*.1)*.4,.2,19],ap=1.1,lab=lab,bg=ROOM if u<tm or u>=yr else BLUE)
def s_jesse(u,d,t,c):
    P=[dust(t,(.7,.8,1))];lab=[];ny=c('In nineteen ninety');il=c('His illness');bd=c('His body');inv=c('Investigators');ea=c('Earlier warning');wh=c('The whole field');ru=c('Rules were');ev=c('Every careful');of=c('Often, that')
    if u<inv:
        P+=[chair((3.6,-1.0,0),1.35)]
        if u<bd:P+=[person(-3.6,'man','8fb8ff',1.4,-3.5,skin='light',hair='brown',style='side',fit='tee',pose='rest',turn=.2)];lab+=[T('Jesse Gelsinger',scr(-3.6,0)[0],195,46,GLD,A(u,ny+.6)),T('1999',scr(3.6,0)[0],240,64,SOFT,A(u,ny))]
        else:
            f=.5+.5*np.sin(u*3);k=A(u,bd,.8,bd+5.5)
            for i in range(9):a=i*.7+u*.15;P.append(capsule((-4.4+2.9*np.cos(a),.3+2.4*np.sin(a),0),.5*k+.005,rot('z',u*.3+i),1,.45))
            P.append(glow([-4.4,.3,-1.5],4.2,RD,.45*f*k));P.append(glow([3.6,.6,-4.5],3.6,GOLD,.22*A(u,bd+4)))
    elif u<ru:
        lab+=screen(W/2,520,1180,560,1)
        for i,(s,t0) in enumerate((('rules had been broken',inv+1.2),('warning signs not properly reported',ea),('he had not been told',ea+2.4))):a=A(u,t0);lab+=[seg(480,390+i*130,520,430+i*130,(255,90,110,255),9,a),seg(520,390+i*130,480,430+i*130,(255,90,110,255),9,a),T(s,1010,410+i*130,48,WHT,a)]
    else:
        for i in range(6):k=K(u,ru+.35*i,.8);hh=.3+i*.82;P.append(slab((-6.5+i*2.6,-3.7+hh/2,0),(2.6,hh,2.4),lerp(rgb('1c2548'),rgb('3a4c94'),k),em=.04+.06*k));P.append(slab((-6.5+i*2.6,-3.7+hh+.05,0),(2.62,.12,2.6),lerp(rgb('2a3560'),rgb('8fa6ea'),k),em=.05+.2*k))
        k=K(u,ev,4.0);x=lerp(-6.7,6.4,k);g=(x+6.5)/2.6;st=float(np.clip(np.floor(g+.5)+ease((g+.5-np.floor(g+.5)-.8)/.2),0,5));P.append(person(x,'woman','ffd38a',.9,-2.72+st*.82,.2,skin='tan',hair='brown',style='tail',fit='jumper',pose=f'walk{int(x*2.6)%8}' if 0<k<1 else 'hip',detail=1,yaw=1.1*(1-K(u,ev+3.4,.6))));P.append(glow([6.4,2.9,-3],3.0,GOLD,.4*A(u,of)))
    lab+=heads(u,c,('It has not','it has not always gone well'),('His illness','his illness was mostly under control'),('He volunteered','he volunteered, to help others',58,GLD),('His body','his body reacted violently',58,ROSE),('Investigators','what investigators found'),('The whole','the whole field slowed for years'),('Rules were','stricter rules'),('Every careful','every careful step has a reason'),('Often, that','often, that reason is a person',60,GLD),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.1,lab=lab,bg=DARK if u<ru else BLUE)
def screen(x,y,w,h,al=1.):return [box(x,y,w,h,(12,20,44,235),al,22,(110,150,235,255),4)]
def s_germline(u,d,t,c):
    P=[dust(t)];lab=[];ev=c('Everything so far');en=c('Those edits');em=c('But if you edit');tw=c('In twenty eighteen');gi=c('Twin girls');nk=c('Nobody knew');ot=c('There were other');ag=c('And the girls');sc=c('Scientists around');dc=c('In December');qq=c('The question is');al_=c('It is also')
    if u<ev:P.append(tube(line3((-13,-1.8,0),(13,-1.8,0)),.12,RD,.9));P.append(person(-5,'man','8fb8ff',1.0,-1.1,skin='brown',hair='black',style='short',fit='shirt',pose='rest',turn=.4));lab+=[T('a line',W/2,770,54,ROSE,A(u,.8))]
    elif u<em:
        g=person(0,'man','ffd38a',1.35,-2.9,skin='brown',hair='black',style='short',fit='shirt',pose='rest');P+=[g,glow([0,-.2,1.5],1.2,GRN,.7*A(u,ev))]
        lab+=[T('ends here',W/2,870,48,MINT,A(u,en))]
    elif u<tw:
        k=u-em;P.append(embryo((-7.2,.2,0),8,1.15,K(u,em+.8,.8),u));lab+=[T('embryo',scr(-7.2,0)[0],790,42,SOFT,1)]
        for g,(x,n) in enumerate(((-2.2,1),(2.0,2),(6.6,4))):
            for i in range(n):
                a=A(u,em+1.8+g*1.1);y=(i-(n-1)/2)*(-(3.9 if n==2 else 1.95))+.35;s=(1.1,.72,.37)[g];P+=[person(x,('woman','man')[i%2],TINTS[i],s*a+.01,y-1.95*s-.1,v=g+i,detail=(0,1,2)[g]),glow([x,y,.6],.8*s+.1,RD,.75*a),sph([x,y+.05*s,.62*s],(.1*s+.03)*a+.001,RD,1.0*a)]
        lab+=[T('every cell, every generation after',scr(2.4,0)[0],895,44,ROSE,A(u,em+3.5))]
    elif u<sc:
        if u<gi:
            x_=[(1.0,-1.6),(8.2,-1.6),(8.2,3.0),(1.0,3.0)];P+=[person(-4.9,'man','8fb8ff',1.4,-3.3,0,skin='light',hair='black',style='side',fit='shirt',pose='talk',turn=.25),place(lectern(),(-4.6,-.4,1.6),.95),slab((4.6,.7,-1.2),(7.4,4.8,.1),rgb('142048'),em=.2)]+[cap([*x_[i],-1.1],[*x_[(i+1)%4],-1.1],.09,rgb('8fa6ea'),.4) for i in range(4)]+[embryo((4.6,.7,.2),8,1.05,1,u)]
            lab+=[T('He Jiankui, 2018',scr(-4.9,0)[0],200,46,GLD,A(u,tw+1)),T('an edited embryo',scr(4.6,0)[0],795,42,SOFT,A(u,tw+1.6))]
        else:
            P+=[person(-7.5,'girl','ff9fc0',1.25,-2.7,skin='light',hair='black',style='long',fit='dress',pose='rest',yaw=np.pi),person(-5.3,'girl','ffd38a',1.25,-2.7,skin='light',hair='black',style='long',fit='dress',pose='rest',yaw=np.pi)];lab+=[T('twin girls',scr(-6.4,0)[0],830,42,PINK,1)]
            for i,(s,t0) in enumerate((('safe? nobody knew',nk),('other ways to protect them',ot),('they could not agree to it',ag))):lab+=tag(s,1230,340+i*160,A(u,t0),50,color=ROSE)
    elif u<qq:
        P.append(gavel((-.4,-.2,0),1.7,np.exp(-(((u-dc)-1.0)/.25)**2) if u>dc else 0));lab+=[T('December 2019: three years in prison',W/2,880,48,GLD,A(u,dc+.6))]
    else:
        for i in range(9):P.append(person((i-4)*2.2,('man','woman','girl','man','woman','man','boy','woman','man')[i],TINTS[i%5],1.0,-3.6 if i not in (2,6) else -3.72,v=i))
        P.append(embryo((0,2.4,0),8,.7,.5,u))
    lab+=heads(u,c,('There is one line','one line most will not cross'),('Everything so far','until now: the cells of one person'),('Those edits','those edits end with that person'),('But if you','edit an embryo…'),('In twenty eighteen','announced to the world'),('Twin girls','born from edited embryos'),('Nobody knew','what was wrong?'),('Scientists around','condemned around the world',60,ROSE),('In December','a court decides'),('The question is','“can we?” is not the only question'),('It is also','WHO GETS TO SAY YES?',84,GLD),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.1,lab=lab)
def s_shelves(u,d,t,c):
    P=[dust(t)];lab=[];T0=(c('On the first'),c('On the second'),c('On the third'));no=c('No edit');ask=c('So when someone');pc=c('Picture three');r=np.random.default_rng(6)
    if u<pc:P+=[net((-4.4,.2,0),u,.95),pencil((5.0,-2.6,0),1.1,-.35)]
    cur=0 if u<T0[1] else 1 if u<T0[2] else 2
    if u>=pc:
        for j,y in enumerate((1.3,-1.4,-4.1)):
            a=A(u,pc+.3*j);on=(u>=T0[0] and cur==j) or u>=ask or u<T0[0];f=1. if on else .35;n0=len(P);wd=rgb('8a5a38');P.append(slab((-4.6,y-.12,0),(10.6,.2,1.9),wd,em=.05))
            if j==0:
                for i in range(7):
                    if i in (2,5):continue
                    P.append(place(closed_book(('2f8f86','3a62c8','7a4bd0','b0486a','2f8f86','c98a3a','3a62c8')[i]),(-9.0+i*1.46,y+.95,0),.56*a+.001,rot('y',.35)));P.append(sph([-8.98+i*1.46,y+.72,.42],.11,RD,1.1*a))
            elif j==1:
                P.append(place(heart(),(-8.7,y+1.0,.1),.92*a+.001))
                for i in range(18):
                    x=-7.1+i*.42;v=.25+.5*r.random()+.12*np.sin(u*1.3+i*1.7);P+=[cap([x,y+.2,0],[x,y+.2+1.55*a,0],.045,rgb('6a7ab0'),.15),sph([x,y+.2+1.55*v*a,.05],.15,GOLD,.45)]
            else:
                P+=[place(factory(),(-8.4,y+.85,-.1),.78*a+.001),smoke((-8.4,y+.85,-.1),u,.78*a+.001),capsule((-5.6,y+.98,.1),.62*a+.001,rot('y',u*.4),1),place(food('fish'),(-3.0,y+.75,.2),.62*a+.001,rot('y',-.2)),place(die(),(-.7,y+.78,.2),1.0*a+.001,rot('x',.35)@rot('y',-.5))]
            for q in P[n0:]:q[:,8:11]*=f;q[:,11]*=f
        P+=[slab((x,-.42,0),(.22,7.75,1.9),rgb('7a4e30'),em=.05) for x in (-9.95,.75)]+[slab((-4.6,3.5,0),(10.9,.2,1.9),rgb('7a4e30'),em=.05)]
        txt=(('one gene, one typo','real hope, some treatments'),('hundreds of small nudges','heart disease, diabetes'),('the world around us','infections, smoke, food, luck'))
        for j,(a_,b_) in enumerate(txt):y=(325,548,765)[j];v=A(u,T0[j]);lab+=[T(a_,1420,y,48,(MINT,GLD,(255,170,140))[j],v),T(b_,1420,y+62,40,SOFT,A(u,T0[j]+1.5))]
    lab+=heads(u,c,('So, can AI','can AI and editing cure everything?'),('Picture three','picture three shelves'),('On the first','first shelf: one typo',60,MINT),('Here, the hope','here, the hope is real'),('On the second','second shelf: many genes',60,GLD),('There is no single','no single letter to fix'),('AI can help','AI can point to new targets'),('On the third','third shelf: the world',60,(255,170,140)),('No edit','no edit replaces clean air or a doctor',56),('So when someone','ask: WHICH SHELF?',76,GLD),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_safety(u,d,t,c):
    P=[dust(t)];lab=[];so=c('Software comp');nr=c('It is not required');tf=c('In twenty twenty-five');dg=c('They asked');wh=c('The whole study');nd=c('Nothing dang');sl=c('Some disguises');rp=c('So before they');bt=c('It is much');fl=c('A filter like')
    pat=K(u,rp+2,1.5);xg=1.0;h=3.1
    for i in range(12):P.append(cap([xg,-h+i*.56,-1.6+.0*i],[xg,-h+i*.56,1.6],.05,ICE,.4))
    a=np.linspace(0,1,2);P+=[slab((xg,3.3,0),(.35,.35,3.6),rgb('3a4a88')),slab((xg,-3.3,0),(.35,.35,3.6),rgb('3a4a88'))]
    for z in (-1.7,1.7):P.append(slab((xg,0,z),(.3,6.6,.25),rgb('3a4a88')))
    P.append(glow([xg,0,0],3.2,GRN if pat>.5 else ICE,.18+.2*pat));P.append(slab((0,-3.75,0),(27,.25,3.0),rgb('26305c'),em=.05))
    n=9;v=(u*.09);study=u>=tf
    for i in range(n):
        q=(v+i/n)%1;x=lerp(-12.5,12.5,q);k=int(v+i/n)*7+i;bad=k%3==0;dis=bad and study;slip=dis and (k%2==0 if pat<.5 else k%9==0)
        if bad and not slip and x>xg-1.1:
            f=np.clip((x-xg+1.1)/2.2,0,1);x=xg-1.1-.6*f;y=-1.9+2.6*f
            if f>=1:continue
        else:y=-1.9
        col=RD if bad and not(dis and x<xg-1.4 and u<sl) else rgb('6fa8ff');tone=lerp(col,rgb('c9a8ff'),.55) if dis else col
        P.append(memb([x,y,0],1.0,rgb('dfe8ff'),.18,[[1,2,1]]));P.append(ribbon(k%8,(x,y,0),.45,u*.5+i,tone,1,.24,.4))
    lab+=[T('orders for DNA',320,250,44,SOFT,A(u,.5)),T('screen',scr(xg,0)[0],215,48,GRN8 if pat>.5 else SKY,A(u,so)),T('made',1640,250,44,SOFT,A(u,.8)),T('computer study only: nothing was made',W/2,890,46,GLD,A(u,wh,.4,sl-.4)),T('some slipped through',W/2,890,46,ROSE,A(u,sl,.5,rp)),T('repaired before publishing',W/2,890,46,MINT,A(u,rp+1.5,.5,bt)),T('better, not perfect',W/2,890,46,GLD,A(u,bt))]
    lab+=heads(u,c,('A tool that','a tool that can write can be misused',56),('That is why','DNA SCREENING',84,GLD),('Software comp','compare each order with a danger list',56),('It is not required','not required everywhere'),('In twenty twenty-five','2025: a test of the screen'),('They asked','could AI disguise a dangerous protein?',56),('The whole study','all of it on computers'),('Nothing dang','nothing dangerous was made'),('Some disguises','some got past the screen',58,ROSE),('So before they','then they helped to repair it',58,MINT),('It is much','much better, still not perfect'),('A filter like','a filter is never finished',60,GLD),y=90)
    return out(np.concatenate(P),[-3.4,1.6,19.5],ap=1.0,lab=lab,bg=TEAL)
GRN8=(120,235,170)
def s_decoder(u,d,t,c):
    P=[dust(t)];n1=c('Number one');n2=c('Number two');n3=c('Number three');q=c('Three questions');a1=c('Ask how many people');a2=c('Ask how many genes');a3=c('Ask, in whom')
    lab=news7(u,n1+.3,1,'Gene editing wipes out blood disease',((a1,'how many people?'),(a1+1.4,'for how long?'),(a1+2.6,'does it fix the typo, or work around it?')),n2-.4)+news7(u,n2+.3,2,'AI finds gene for loneliness',((a2,'how many genes?'),(a2+1.3,'how small is each nudge?'),(a2+2.6,'who was in the data?')),n3-.4)+news7(u,n3+.3,3,'Scientists switch off ageing gene',((a3,'in whom?'),(a3+1.8,'often: mice, or cells in a dish')),q-.4)
    if u<n1+.8:P.append(place(open_book(),(0,-.3,0),1.9*(1-K(u,n1-.3,.6))+.001))
    if u>q:
        for i,(s,t0,k_) in enumerate((('in whom?',q+.5,0),('how many?',q+1.2,1),('how big is the effect?',q+1.9,2))):
            a=A(u,t0);x=(380,960,1540)[i];lab+=[box(x,520,500,430,(60,80,150,46),a,24,(255,214,110,255),4),T(s,x,680,44,GLD,a)]
            X=(x-W/2)/82.5
            if i==0:P.append(person(X,'woman','ffd38a',.62*a+.01,-.9,.5,skin='tan',hair='dark',style='bob',fit='jumper',pose='wave',detail=1))
            if i==1:
                for j in range(5):P.append(person(X+(j-2)*.95,('man','woman')[j%2],TINTS[j],.5*a+.01,-.7,.5,v=j+1))
            if i==2:lab+=[box(x-90,560,80,60*a,(110,150,235,255),a,8),box(x+90,500,80,180*a,(120,235,170,255),a,8)]
    lab+=heads(u,c,('Now it is','now it is your turn',64,GLD),('Here are three','three made-up headlines'),('Number one',''),('Three questions','three questions go a long way',62,GLD),y=100)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_recap(u,d,t,c):
    P=[dust(t)];lab=[];K_=[c(x) for x in ('One letter','Three letters make','The words make','Bookmarks decide','A reader turns','The book is copied','Most changes','Some hurt','Now we have','But a book','The same letters','Almost every','You will never','But the next time')];i=sum(u>=k for k in K_)-1;w=u-K_[max(i,0)];g=ease(w/.8);eye=[0,.2,19]
    if i<=0:P+=[sph([0,.2,0],1.6*A(u,.3,1.2)+.01,BASE['A']*.8,.3),glyph([0,.2,1.8],1.5*A(u,.3,1.2)+.01,'A'),glow([0,.2,-2],4,GOLD,.25)]
    elif i==1:P+=[x for j,l in enumerate('ATG') for x in (sph([(j-1)*3.0,.2,0],1.3*(g if j else 1),BASE[l]*.8,.3),glyph([(j-1)*3.0,.2,1.45],1.2*(g if j else 1)+.01,l))]
    elif i==2:P.append(place(open_book('7a4bd0',0,(1,3,7)),(0,-.1,0),2.1*(.7+.3*g)))
    elif i==3:x=np.linspace(-8,8,9);P.append(chromatin(np.stack([x,.6*np.sin(x*.8),0*x],1),1.0,3,.1*np.sin(u),col1=rgb('ff6fc0')));P+=[glow([x[j],.6*np.sin(x[j]*.8)+1.0,.6],.6,MARK,.9*g) for j in (2,3,6)]
    elif i==4:
        x=np.linspace(-13,13,80);P+=[tube(np.stack([x,.1*np.sin(x)-1.05,0*x+.2],1),.14,MRNA,.6),place(ribosome(),(-4.0+w*.5,-.9,0),.95)];n=min(46,int(6+w*9));k=K(u,K_[4]+3.0,1.5);L_=np.stack([np.linspace(1.0,1.0+.33*n,n),2.2+.4*np.sin(np.arange(n)*.4),0*np.arange(n)],1);P.append(beads(lerp(L_,FOLDS[2][:n]*1.5+[5.4,2.0,0],k),1.0+.3*k))
    elif i<=7:
        s=K(u,K_[5]+.6,2.2);P+=[cell((sx*lerp(.01,4.4,s),.2,-1),lerp(4.0,3.5,s),'ff9a8a',True,3+sx) for sx in ((-1,1) if s>.02 else (1,))];P.append(place(helixH(3.4,0,0,r=.4,spin=u,hl=[(.44,.56,RD if i==7 and int(w/1.4)%2==0 else GRN if i==7 else rgb('ffffff'),.9)]),(lerp(0,4.4,s),.2,1.2)))
    elif i==8:k=K(u,K_[8]+1.8,1.5);P+=[net((-4.6,.2,0),u,.95),ladder(SEQ7[6:13],-.6,x0=5.6,dx=1.05,bad=3 if w<3.6 else None,lit=(3,)),pencil((5.75,lerp(6,1.15,k),1.2),.6,-1.0)]
    elif i<=10:
        P+=[place(closed_book(),(-4.8 if i==9 else 0,-.1,0),1.5,rot('y',.35+.1*np.sin(u))),person(4.8,'woman','ffd38a',1.45,-3.7,**ME,pose='clasp')] if i==9 else [person(-5.2,'woman','ffd38a',1.45,-3.7,pose='talk',turn=.2,**ME),person(5.2,'woman','9fe8c8',1.45,-3.7,skin='tan',hair='dark',style='tail',fit='coat',pose='hold',turn=-.2),place(closed_book(),(-1.6,.3,0),.8,rot('y',.3)),place(closed_book(),(1.6,.3,0),.8,rot('y',-.3)),glow([-5.2,0,-3],3.6,GOLD,.35),glow([5.2,0,-3],3.6,rgb('46a8d9'),.35)]
        if i==10:lab+=[T('same letters',W/2,790,46,SOFT,1)]
    else:
        k=K(u,K_[11],K_[13]-K_[11]+3);z=lerp(8.5,24,k);r=np.random.default_rng(3);p=person(0,'woman','ffd38a',1.45,-3.7,pose='rest',**ME);q=p[(p[:,0]==5)];j=r.choice(len(q),260,False);P+=[p,sph(q[j,1:4]+q[j,4:7]*.05,.05+.02*np.sin(u*3+np.arange(260))[:,None][:,0].mean(),GOLD,1.0),glow([0,-.4,-3],4.2,GOLD,.3)]
        for m in range(14):x=(m-6.5)*2.3;a=K(u,K_[12]+.1*abs(m-6.5),1.5);P.append(person(x+(1.1 if x>0 else -1.1),('man','woman')[m%2],TINTS[m%5],1.3*a+.01,-3.7,-3.5,v=m,detail=1))
        eye=[0,lerp(.8,.2,k),z]
    lab+=heads(u,c,('Let us go','back to where we started'),('One letter.','one letter',62),('Three letters make','three letters: a word',62),('The words make','words make a recipe',62),('Bookmarks decide','bookmarks decide which are read'),('A reader turns','a reader, beads, a shape'),('The book is copied','copied, and sometimes changed'),('Most changes','most changes do nothing'),('Some hurt','some hurt, a few help'),('Now we have','machines that read, tools that write',58),('But a book','a book is not a life',64,GLD),('The same letters','a different world, a different story',58,GLD),('Almost every','the book is in almost every cell',58,GLD),('You will never','you will never read it all'),('But the next time','…but you can read the news',66,MINT))
    return out(np.concatenate(P),eye,ap=1.0,lab=lab,bg=BLUE)
S=dict(open=s_open,find=s_find,mend=s_mend,delivery=s_delivery,victoria=s_victoria,baby=s_baby,jesse=s_jesse,germline=s_germline,shelves=s_shelves,safety=s_safety,decoder=s_decoder,recap=s_recap)
if __name__=='__main__':main(S)
