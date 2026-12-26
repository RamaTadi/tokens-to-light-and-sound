"""Episode 5: superpowers and broken words (single-typo stories, viruses, cancer, DNA fingerprinting)."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','common'))
from kit import *
RD=rgb('ff4a5a');GRN=rgb('46d98c');BONE=rgb('efe6d2');TINTS=('8fb8ff','ffd38a','ff9fc0','9fe8c8','c9a8ff')
# ---------- props ----------
def pedal(pos,press=0.,col='46d98c',s=1.,ang=0.):
    """foot pedal on an arm; press 0..1 swings it down"""
    M=rot('x',-.25+.75*press)@rot('z',ang);o=[cap([0,2.3,-.6],[0,.35,-.05],.16,rgb('9aa6c8'),.1),slab((0,0,0),(1.7,1.25,.26),rgb('2a3050'),em=.04)]
    for i in range(4):o.append(cap([-.66,-.42+i*.28,.17],[.66,-.42+i*.28,.17],.075,rgb(col),.35))
    return place(np.concatenate(o),pos,s,M)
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
def strip(xs,y,al,w=200,col=(120,255,210),h=17):
    """bands of one person: list of positions 0..1 down a lane"""
    X,H_=y;return [box(X,H_[0]+(H_[1]-H_[0])*v,w,h,col+(235,),al,5) for v in xs]
def lane(x,y0,y1,bands,al,name='',col=(120,255,210),w=190,nc=SOFT,size=36):
    return [box(x,(y0+y1)/2,w+44,y1-y0+50,(10,16,34,235),al,14,(80,110,190,255),2)]+strip(bands,(x,(y0,y1)),al,w,col)+([T(name,x,y1+62,size,nc,al)] if name else [])
_r=np.random.default_rng(21);BAR=[np.sort(_r.choice(24,9,False))/23 for _ in range(12)]
def crowd(rows,cols,y0=-3.9,s=.62,dx=1.75,dy=1.5,k=1.,kinds=('man','woman'),lit=None):
    o=[]
    for r in range(rows):
        for i in range(cols):
            a=np.clip(k*rows*cols-(r*cols+i),0,1)
            if a>0:
                n=r*cols+i;p=person((i-(cols-1)/2+(r%2)*.35)*dx,kinds[(n*5+r)%len(kinds)],TINTS[(n*3)%5],s*(.35+.65*a),y0+r*dy,-r*1.6)
                if lit is not None and lit!=n:p[:,8:11]*=.45
                o.append(p)
    return np.concatenate(o)
# ---------- scenes ----------
def s_open(u,d,t,c):
    P=[dust(t)];lab=[];hr=c('Here is what');m=c('Radiation damages');rep=c('Most of those');die=c('Some die');no=c('No new power');wh=c('To change a whole');ra=c('And very rarely')
    if u<m:
        f=np.exp(-((u-1.6)/.5)**2);P.append(person(0,'man','ffd38a',1.4,-3.25))
        for i in range(9):
            y=3.9-i*.85;q=(u*1.6+i*.37)%1.6;x0=11-q*7;x=np.linspace(0,1.8,24);P.append(tube(np.stack([x0+x,y+.22*np.sin(x*8+u*6),0*x],1),.05,rgb('9affb0'),.9*(u<hr)))
        P+=[glow([0,.2,-1.5],5.0,rgb('7affa0'),.35*A(u,.6,.6,hr)),glow([0,0,1],7,rgb('c0ffd0'),.5*f)]
        if u<hr:lab+=[T('the comic-book version',W/2,900,42,SOFT,A(u,.5))]
    elif u<wh:
        r=np.random.default_rng(4)
        for i in range(15):
            x,y=((i%5)-2)*3.9,(1-(i//5))*2.85+.4;fate=2 if i in (3,11) else 0 if i in (6,) else 1;v=A(u,m+.05*i);h=K(u,m+.8+.12*i,.4);f=.15+.7*r.random();k1=K(u,rep+.1*i,.8)*(fate==1);k2=K(u,die,1.0)*(fate==2);q=v*(1-.55*k2)
            P.append(cell((x,y,-.6),1.26*q+.01,'6a6470' if k2>.5 else 'ff9a8a',False,i))
            P.append(place(helixH(1.9,0,0,r=.3,spin=i,hl=[(max(0,f-.07),f+.07,lerp(RD,GRN,k1),.9*h)],dim=1-.6*k2),(x,y,.3),q,rot('z',r.random()*3)))
        lab+=[T('red: damaged     green: repaired     grey: died',W/2,900,38,SOFT,A(u,rep))]
    else:
        g=K(u,c('To change a whole')+3.0,4.0);b=K(u,ra-1.2,1.4)
        if b<1:
            n=1+int(40*g**2);p=fib(60)[:n]*1.0
            if n==1:P+=[cell((0,.2,-.5),2.6,'ffb08a',False),place(helixH(3.4,0,0,r=.5,spin=u,hl=[(.44,.56,RD,.9)]),(0,.2,.5)),glow([0,.2,1.6],.9,RD,.8)]
            else:
                q=np.random.default_rng(2).normal(0,1,(n,3))*[1.4,1.4,.6]*min(1,.25+g);P+=[memb(x+[0,.2,0],.85*(1-b)+.01,rgb('ffb08a'),.4,[[1+i%7,2,3]]) for i,x in enumerate(q)]+[sph(q+[0,.2,.2],.16*(1-b)+.01,RD,.9)]
        if b>0:
            p=person(0,'woman','ff9fc0',1.3*b,-3.3);p[:,8:11]=lerp(p[:,8:11],RD,.55*(1-.6*K(u,ra+1,1)));P+=[p,glow([0,0,-2],4.6,GOLD,.35*b)]
        lab+=[T('the same typo in every cell',W/2,900,42,SOFT,A(u,wh+5))]
    lab+=heads(u,c,('In the comics','a flash… and a superhero?'),('Here is what','what really happens'),('Radiation damages','each cell damaged in a different place',56),('Most of those','most repair themselves'),('Some die','some die'),('No new power','no shared instruction, no new power',56,ROSE),('To change a whole','it must be there from the first cell',56),('And very rarely','SUPERPOWERS AND BROKEN WORDS',76,GLD))+[L('Episode 5',190,ra+.5,u,44,SOFT)]
    return out(np.concatenate(P),[np.sin(u*.12)*.8,.2,19],ap=1.2,lab=lab)
def s_muscle(u,d,t,c):
    P=[dust(t)];lab=[];br=c('Your muscles');it=c('It is a protein');bo=c('In this child');mo=c('His mother');su=c('It sounds');no=c('Notice something');nb=c('The typo did');kb=c('It broke')
    if u<br:
        for i in range(4):
            hot=i==1;p=person((i-1.5)*3.6,'man',TINTS[i],1.0,-2.9)
            if hot:P.append(glow([(i-1.5)*3.6,-.6,-1],2.4,GOLD,.5*A(u,1)))
            P.append(p)
        k=K(u,c('He was unusually'),1.4)
        for i in range(4):P.append(muscle(((i-1.5)*3.6,3.1,0),.42*k+.01,1.9 if i==1 else .95,rot('x',u*.4)))
        lab+=[T('about twice the muscle',scr(-1.8,0)[0],895,40,GLD,A(u,c('He was unusually')+1))]
    elif u<mo or u>=no:
        off=K(u,bo+2.6,1.6) if u<mo else 1.;th=round(1+.8*K(u,bo+3.6,3.0),1) if u<mo else 1.8
        P.append(muscle((-3.6,.3,0),1.15,th,rot('z',.08)@rot('x',.4*np.sin(u*.8))))
        P.append(pedal((5.2+off*.9,.3-off*2.2,0),1-off if u>it else .25,'ff5a6a',1.35,-off*.9))
        lab+=[T('muscle',scr(-3.6,0)[0],850,42,ROSE,1),T('myostatin: the brake' if off<.5 else 'no working brake',scr(5.6,0)[0],890,42,SOFT if off<.5 else ROSE,A(u,it))]
        if bo<u<mo:
            for i in range(2):lab+=[box(scr(5.4,0)[0],215+i*78,460,58,(240,232,214,255),A(u,bo+.3+i*.5),8)]+[T('copy %d: typo'%(i+1),scr(5.4,0)[0],215+i*78,34,(170,30,50),A(u,bo+.3+i*.5),'ExtraBold',True)]
    else:
        P+=[person(-4.2,'woman','ff9fc0',1.35,-3.1),person(4.2,'man','ffd38a',.9,-3.1)]
        for x,n in ((-4.2,1),(4.2,2)):
            for j in range(2):P.append(place(helixH(3.0,0,0,r=.24,spin=u+j,hl=[(.42,.58,RD,.9)] if j<n else None),(x+3.2,1.4-j*1.3,0)))
        lab+=[T('one changed copy',scr(-2.6,0)[0],895,42,PINK,A(u,mo)),T('two changed copies',scr(5.4,0)[0],895,42,GLD,A(u,mo+.4))]+[T('one child, not a rule',W/2,195,44,SOFT,A(u,c('But it was one')))]
    lab+=heads(u,c,('In two thousand','2004: a very strong small boy',58),('Your muscles','your muscles have a brake'),('It is a protein','MYOSTATIN',84,GLD),('In this child','both copies carried a typo'),('His mother','mother and child'),('It sounds','a superpower?'),('But it was one','unknown: what it means for the heart later',52,ROSE),('Notice something','notice something'),('The typo did','it did not add a power'),('It broke','it broke a brake',70,GLD))
    return out(np.concatenate(P),[np.sin(u*.1)*.6,.2,19],ap=1.1,lab=lab,bg=ROOM if u<br else BLUE)
@lru_cache(None)
def _lattice():
    r=np.random.default_rng(5);p=np.array([((i-2.5)*1.0+r.normal(0,.17),(j-2.5)*1.0+r.normal(0,.17),(k-1)*.9+r.normal(0,.12)) for i in range(6) for j in range(6) for k in range(3)]);A_=[];B=[]
    for i in range(len(p)):
        for j in range(i):
            if np.linalg.norm(p[i]-p[j])<1.22 and r.random()<.9:A_.append(p[i]);B.append(p[j])
    return p,np.array(A_),np.array(B)
def lattice(pos,r,M=I3):
    p,a,b=_lattice();q=BONE*.85;return place(np.concatenate([sph(p,r*1.25,q,.06),cap(a,b,r,q,.06)]),pos,1.,M)
def s_bones(u,d,t,c):
    P=[dust(t)];lab=[];fm=c('In one of them');cz=c('The cause is');hl=c('It helps to set');hi=c('In this version');wa=c('Several of them');rs=c('Researchers');sh=c('They show us')
    if u<fm or cz<=u<c('There is a price'):
        k=K(u,1.2,2.5) if u<fm else K(u,hi,2.5);M=rot('y',.35*np.sin(u*.35)+.3)
        P+=[lattice((-4.7,.1,0),.13,M),lattice((4.7,.1,0),.13+.17*k,M)]
        lab+=[T('usual bone',scr(-4.7,0)[0],870,42,SOFT,A(u,.4)),T('dense bone',scr(4.7,0)[0],870,42,GLD,A(u,.4))]
        if u>cz:lab+=[T('one changed letter in LRP5',W/2,190,44,ROSE,A(u,cz+.6))]
    elif u<cz:
        P.append(crowd(3,7,-3.9,.72,2.7,1.75,K(u,fm,2.6)));lab+=[T('21 relatives, aged 3 to 93',W/2,190,46,GLD,A(u,fm+.6))]
    elif u<rs:
        k=K(u,wa+.4,3.0);y0=1.6
        x=np.linspace(-13,13,70);z=np.linspace(-4,3,16);X,Z=np.meshgrid(x,z);Y=y0+.13*np.sin(X*1.3+u*2)+.1*np.sin(Z*2+u*1.5);f=surf(np.stack([X,Y,Z],-1),rgb('4fb8e8'),.3,.8)
        P+=[f,person(-3.6,'woman','8fb8ff',1.0,lerp(-1.4,-1.2,.5+.5*np.sin(u*1.4)),.6),person(3.6,'man','ffd38a',1.0,lerp(-1.4,-3.5,k),.6)]
        r=np.random.default_rng(3)
        for i in range(12):q=(u*.5+r.random())%1;P.append(memb([3.6+r.normal(0,.5),-3+q*4.4,.8],.09+.07*r.random(),rgb('bfe8ff'),.6))
        lab+=[T('most people float',scr(-3.6,0)[0],880,40,SOFT,A(u,wa)),T('very dense bones sink',scr(3.6,0)[0],905,40,GLD,A(u,wa))]
    else:
        for i in range(5):
            a=A(u,rs+.3*i);x=360+i*300;on=i==2 and u>sh;lab+=slider(x,520,330,.9 if on else .45+.1*np.sin(i*2),(255,214,110) if on else (110,160,240),a,('muscle','height','bone','blood','eyes')[i],40)
        P+=[person(-9.3,'woman','c9a8ff',.9,-3.2),person(9.3,'man','9fe8c8',.9,-3.2)]
        P.append(glow([scx(960),0,-1],2.4,GOLD,.5*A(u,sh)))
    lab+=heads(u,c,('Here is another','bones that almost never break'),('In one of them','one family, not one broken bone',58),('The cause is','one letter, one gene'),('It helps to set','LRP5 sets how much bone is built',56),('In this version','here the signal stays high',56,GLD),('There is a price','there is a price'),('Several of them','“sink like a stone”',62,GLD),('Researchers','a clue for treating weak bones',58,MINT),('That is why','why rare families matter'),('They show us','they show which switch does what',58,GLD))
    return out(np.concatenate(P),[np.sin(u*.1)*.5,.2,19],ap=1.0,lab=lab,bg=BLUE)
def scx(px,z=0.,dist=19.):return (px-W/2)/((H/2)/np.tan(np.radians(19))/(dist-z))
def s_sickle(u,d,t,c):
    P=[dust(t,(1,.5,.5))];lab=[];w=c('In one three-letter');b=c('One bead in');st=c('The new bead');rods=c('When oxygen');bend=c('The rods bend');bl=c('Those cells block');two=c('This is sickle');one=c('People with just');mal=c('And they are better');so=c('So where');sm=c('The same spelling')
    r=np.random.default_rng(8)
    if u<w:
        for i in range(16):
            x=((r.random()*26+u*1.6)%26)-13;P.append(rbc((x,r.uniform(-3.4,3.0),r.uniform(-4,1)),0,.95,rot('x',r.random()*3+u*.5)@rot('y',r.random()*3)))
        if u>c('Haemoglobin is'):lab+=[T('red blood cells, packed with haemoglobin',W/2,890,42,SOFT,A(u,c('Haemoglobin is')))]
    elif u<rods:
        k=K(u,w+1.4,.7)
        for i,l in enumerate('GAG'):
            l='T' if i==1 and k>.5 else l;hot=i==1;y=2.0;P+=[sph([(i-1)*1.5,y,0],.68*(1-.4*np.sin(np.pi*k)*hot),BASE[l]*.8,.2+.5*hot*(k>.5)),glyph([(i-1)*1.5,y,.8],.68,l)]
        if k>.5:P.append(glow([0,2.0,.5],1.8,RD,.6))
        x=np.arange(11)-5;q=np.stack([x*1.5,-1.6+.3*np.sin(x*1.1),0*x],1);kb=K(u,b+.4,.8);col=np.array([AMINO[(i*3)%10] for i in range(11)]);col[5]=lerp(rgb('38e08a'),RD,kb);a=A(u,b-.6)
        P+=[sph(q,.62*a+.01,col,.2),cap(q[:-1],q[1:],.16*a+.01,BACK,.1)]
        if u>st:v=fib(14);P+=[sph(q[5]+v*(.66+.05*np.sin(u*5)),.13,rgb('ffd0a0'),.6),glow(q[5]+[0,0,.8],1.5,RD,.7)]
        lab+=[T('one bead swapped',W/2,850,44,ROSE,A(u,b+.6))]
    elif u<bend:
        k=K(u,rods+1.0,3.0);g=np.array([(i,j) for i in range(12) for j in range(5)],float);tg=np.stack([(g[:,0]-5.5)*1.55,(g[:,1]-2)*1.56+.35,0*g[:,0]],1);sc=r.uniform([-10,-3.8,-3],[10,4,1.5],(60,3));w_=.35*np.sin(u*1.3+np.arange(60))[:,None]*(1-k)
        q=lerp(sc,tg,k)+w_;cols=np.where((np.arange(60)%2)[:,None]>0,rgb('e0404f'),rgb('c02c48'))
        P+=[sph(q,.74,cols,.12),sph(q+v3(.55,.15,.4),.2,rgb('ffb0a0'),.5)];lab+=[T('low oxygen: long, stiff rods',W/2,900,44,ROSE,A(u,rods+1.6))]
    elif u<two:
        k=K(u,bend+.3,2.2);v=K(u,bl,1.2)
        if v<.05:
            for i in range(3):P.append(rbc(((i-1)*5.6,0,0),k,1.9,rot('z',.4*i)@rot('x',-.5+.15*np.sin(u+i))))
        else:
            for sy in (-1,1):
                x=np.linspace(-13,13,70);z=np.linspace(-1.2,1.2,8);X,Z=np.meshgrid(x,z);Y=sy*(1.55+1.6*np.clip((np.abs(X)-3)/6,0,1)**1.5)+.1;P.append(surf(np.stack([X,Y+sy*.25*Z**2*0,Z],-1),rgb('b03a48'),.1,.3));P.append(tube(np.stack([x,sy*(1.55+1.6*np.clip((np.abs(x)-3)/6,0,1)**1.5)+.1,0*x+1.2],1),.22,rgb('e06a70'),.2))
            for i in range(7):P.append(rbc((-6.4+i*1.35+.1*np.sin(u*2+i),((i*7)%3-1)*.75+.1,.2+.2*(i%2)),1,.85,rot('z',i*1.9)@rot('x',-.4)))
            for i in range(4):P.append(rbc((-11.5+i*1.5,((i*5)%3-1)*1.5+.1,0),i%2,.85,rot('z',i*2.)@rot('x',-.4)))
    else:
        rows=((two+2.0,2,-6.2),(one,1,0),(one-.6,0,6.2));order=((-6.4,2,'two copies','sickle cell disease',two+1.5,ROSE),(0.,1,'one copy','usually well, safer from malaria',one,MINT),(6.4,0,'no copy','no protection',mal+1.0,SOFT))
        for x,n,a_,b_,t0,col in order:
            a=A(u,t0)
            if a>0:
                P.append(rbc((x,1.7,0),1 if n==2 else 0,1.25*a,rot('x',-.6+.15*np.sin(u))))
                for j in range(2):P.append(place(helixH(3.4,0,0,r=.24,spin=u+j,hl=[(.42,.58,RD,.9)] if j<n else None),(x,-.7-j*1.0,0),a))
            if n==1 and u>mal:P.append(glow([x,1.7,-3.2],2.6,GRN,.5*A(u,mal)))
            lab+=[T(a_,scr(x,0)[0],770,46,GLD,a),T(b_,scr(x,0)[0],832,34,col,a*(1 if n!=1 or u>mal else 0))]
        lab+=[T('usually well',scr(0,0)[0],832,34,MINT,A(u,one,.5,mal-.1))]
    lab+=heads(u,c,('Most typos','not all are gifts'),('This one','a typo that changed medicine'),('Haemoglobin is','HAEMOGLOBIN carries oxygen',66,GLD),('In one three','GAG becomes GTG',66),('One bead in','one bead is swapped'),('The new bead','the new bead is sticky',58,ROSE),('When oxygen','the proteins clump'),('The rods','round cells bend into sickles'),('Those cells block','they block small vessels: pain',58,ROSE),('This is sickle','SICKLE CELL DISEASE: two copies',62,GLD),('People with just','one copy: usually well'),('And they are','and protected against severe malaria',56,MINT),('So where','so it was passed on'),('The same spelling','the same spelling can help or harm',58,GLD),('It depends','how many copies, and where you live',56))
    return out(np.concatenate(P),[np.sin(u*.1)*.6,.2,19],ap=1.1,lab=lab,bg=RED)
def s_huntington(u,d,t,c):
    P=[dust(t)];lab=[];gene=c('In a gene called');cag=c('CAG, CAG');mo=c('Most people');mid=c('Between thirty');hi=c('With forty');th=c("This is Huntington");nw=c('Nancy Wexler');lk=c('Beside Lake');ft=c('They drew');ch=c('In nineteen eighty');g93=c('Ten years later');fam=c('It was those')
    if u<gene:
        k=K(u,c('They are a stutter'),1.0);w=['CAT','CAG','GAT'] if u<c('They are a stutter') else ['CAT']+['CAG']*(1+int(4*k))+['GAT'];lab+=tiles(w,520,80 if len(w)==3 else 58,A(u,.3),{(1,1):(255,150,150,255)} if len(w)==3 else {(i,j):(255,214,110,255) for i in range(1,len(w)-1) for j in range(3)})
    elif u<th:
        n=12+int(4*K(u,cag,1.5)) if u<mo else int(lerp(16,20,K(u,mo,1))) if u<mid else int(lerp(20,38,K(u,mid+.3,2.0))) if u<hi else int(lerp(38,46,K(u,hi+.2,1.8)))
        zone=(120,220,170) if n<36 else (255,190,90) if n<40 else (255,90,110);a=A(u,gene)
        for i in range(n):
            x=300+(i%12)*120;y=290+(i//12)*92;q=A(u,gene+i*.06);lab+=[box(x,y,108,74,zone+(255,),q,10),T('CAG',x,y,40,(20,24,44),q,'ExtraBold',True)]
        if u>mo:
            x0,x1=360,1560;f=lambda v:x0+(x1-x0)*v/60;a=A(u,mo)
            lab+=[box((f(0)+f(36))/2,760,f(36)-f(0)-4,46,(80,190,140,255),a,8),box((f(36)+f(40))/2,760,f(40)-f(36)-4,46,(255,180,80,255),a*A(u,mid),8),box((f(40)+f(60))/2,760,f(60)-f(40)-4,46,(240,80,100,255),a*A(u,hi),8),poly([(f(n)-16,700),(f(n)+16,700),(f(n),730)],(255,255,255,255),a),T(str(n),f(n),668,48,WHT,a),T('36',f(36),812,34,SOFT,a),T('40',f(40),812,34,SOFT,a),T('repeats',f(18),812,34,SOFT,a)]
    elif u<nw:
        P+=[person(0,'man','ffd38a',1.45,-3.7),glow([0,1.7,1.0],.75*(1+.1*np.sin(u*3)),RD,.9*A(u,c('It slowly')))]
        for j in range(2):P.append(place(helixH(4.4,0,0,r=.3,spin=u+j,hl=[(.35,.65,RD,.9)] if j==0 else None),(5.6,.9-j*1.7,0)))
        lab+=[T('one copy is enough',scr(5.6,0)[0],780,42,ROSE,A(u,c('It slowly')+1)),]
    elif u<ft:
        P.append(person(-5.4,'woman','ff9fc0',1.45,-3.7));lab+=[T('Nancy Wexler',scr(-5.4,0)[0],190,42,GLD,A(u,nw))]
        if u<lk:P.append(person(-1.6,'woman','c9a8ff',1.4*K(u,c('Her own mother'),1)+.01,-3.7,-1));lab+=[T('her mother',scr(-1.6,0,-1)[0],215,38,SOFT,A(u,c('Her own mother')+.4))]
        else:
            x=np.linspace(-3,13,60);z=np.linspace(-5,2,14);X,Z=np.meshgrid(x,z);e=((X-5.2)/6.0)**2+((Z+1.5)/3.6)**2;Y=-3.6+.07*np.sin(X*2+u*2)-3*(e>1);m=surf(np.stack([X,-3.6+.07*np.sin(X*2+u*2)+.05*np.sin(Z*3+u),Z],-1),rgb('3a8fc0'),.18,.7);q=m[:,1:4];P.append(m[((q[:,0]-5.2)/6.0)**2+((q[:,2]+1.5)/3.6)**2<1])
            for i in range(5):P.append(person(1.6+i*2.4,('woman','man')[i%2],TINTS[i],(1.05,1.2,.8,1.15,.9)[i],-3.45,-5.6))
            lab+=[T('Lake Maracaibo, Venezuela',scr(5.2,0)[0],250,44,SKY,A(u,lk)),T('from 1979, every year',scr(5.2,0)[0],310,40,SOFT,A(u,c('From nineteen')))]
    elif u<ch or u>=fam:
        r=np.random.default_rng(12);k=K(u,ft,3.5) if u<ch else 1.;y=[230,370,510,650,790];pr=[960.];rows=[(960.,True)]
        prev=[(960.,True,None)]
        for g in range(5):
            nx=[]
            n=(1,3,8,18,34)[g];xs=np.linspace(960-(n-1)/2*(1500/n),960+(n-1)/2*(1500/n),n) if n>1 else np.array([960.]);a=float(np.clip(k*5-g,0,1))
            for i,x in enumerate(xs):
                p=prev[int(i*len(prev)/n)] if g else None;hot=(p is None) or (p[1] and r.random()<.5);nx.append((x,hot,p))
                if p is not None:lab.append(seg(p[0],y[g-1]+16,x,y[g]-14,(120,150,220,190),3,a))
                lab.append(disc(x,y[g],(24,20,17,13,11)[g],((255,90,110) if hot else (120,170,235))+(255,),a))
            prev=nx
        lab+=[T('red: carries the long repeat',W/2,870,38,ROSE,A(u,ft+2,.5,ch) if u<ch else 1)]
    else:
        for i in range(23):
            hot=i==3;h=1.0-.028*i;x=(i-11)*.92+.45;P.append(chromatid((x,.3,0),('ffd25e' if hot else '6f86d6',)*6,-1,.92*(1+.3*hot*K(u,ch+1,.8)),I3,round(h,2)))
        P.append(glow([-8*.92,.3,-1],2.0,GOLD,.6*A(u,ch+1)));lab+=[T('4',scr(-8*.92,0)[0],800,52,GLD,A(u,ch+1)),T('1983: narrowed to chapter 4',W/2,220,50,WHT,A(u,ch+.4,.5,g93)),T('1993: the gene is found',W/2,220,50,GLD,A(u,g93))]
    lab+=heads(u,c,('Some typos','not every typo is a swap'),('They are a stutter','some are a stutter',62),('In a gene','the gene HUNTINGTIN',62),('Most people','most people: fewer than 36'),('Between thirty','36 to 39: it may come, or not',58,(255,200,120)),('With forty','40 or more: it almost always does',58,ROSE),('This is Hunt',"HUNTINGTON'S DISEASE",76,GLD),('Nancy Wexler',''),('They drew','more than 18,000 people, one family tree',54),('In nineteen eighty','the long search'),('It was those','made possible by those families',60,GLD))
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_virus(u,d,t,c):
    P=[dust(t)];lab=[];v=c('A virus is a tiny');nr=c('It has no reader');sl=c('But if it slips');rd=c('They read it');mr=c('More capsules');pg=c('A virus is a page');vx=c('And some vaccines');dl=c('They deliver')
    if u<v:
        P.append(place(open_book(),(0,-.1,0),2.1));k=K(u,c('Some are smuggled'),2.0);rows=[slab(((i%2)*.1-.05,1.0-i*.22,.04),(1.3-.25*(i%3),.06,.02),BASE['ATCG'[i%4]],em=.5) for i in range(10)];P.append(place(np.concatenate([slab((0,0,0),(1.9,2.6,.05),rgb('ffd9b8'),em=.12)]+rows),(lerp(11,2.6,k),.1,1.5+1.5*(1-k)),1.75*.8,rot('z',.5*(1-k)+.06)))
    elif u<sl:
        P.append(capsule((0,.25,0),2.7*K(u,v,1.0)+.01,rot('y',u*.35),1,.36));lab+=[T('a short recipe',scr(6.6,1.2)[0],scr(0,1.2)[1],44,MINT,A(u,v+1.4)),seg(scr(1.4,.6)[0],scr(0,.6)[1],scr(4.7,1.2)[0],scr(0,1.2)[1],(63,224,200,255),4,A(u,v+1.4)),T('no reader inside',W/2,900,44,ROSE,A(u,nr))]
    elif u<vx:
        P.append(cell((1.6,.1,-1.6),5.0,'ff9a8a',True,2,.34,nr=.26));k=K(u,sl+.2,2.0);p=lerp(v3(-10.5,1.5,0),v3(-3.7,.9,.2),k);P.append(capsule(p,1.05,rot('z',u*.3),1-K(u,sl+2,1.0),.45))
        k2=K(u,sl+2.2,1.6);x=np.linspace(-2.2,3.2,40);q=np.stack([x,.25*np.sin(x*2+u)-1.4,0*x+1.0],1)
        if k2>0:P.append(tube(lerp(np.full_like(q,0)+p,q,k2),.12,MRNA,.6))
        for i in range(3):
            if u>rd-.6:P.append(place(ribosome(),(-1.6+((i*1.7+(u-rd)*.7)%5.1),-1.35,1.0),.3*A(u,rd-.6)))
        n=int(np.clip((u-rd-1.0)*2.2,0,11));r=np.random.default_rng(6)
        for i in range(n):a=i*2.4;P.append(capsule((1.9+(1.4+1.9*r.random())*np.cos(a),.5+(1.0+1.5*r.random())*np.sin(a)*(1 if np.sin(a)>0 else .4),1.0+r.random()),.5*K(u,rd+1.0+i/2.2,.6)+.01,rot('y',u+i),1,.5))
    else:
        P.append(cell((3.0,.35,-1.6),4.1,'ff9a8a',True,2,.34,nr=.28));k=K(u,vx+.6,2.6);P+=[memb(lerp(v3(-10,.6,.5),v3(-1.2,-.6,.6),k),.8,rgb('ffe6a0'),.45,[[2,2,1]])];x=np.linspace(-.5,.5,30);P.append(tube(np.stack([x,.2*np.sin(x*14),0*x],1)+lerp(v3(-10,.6,.5),v3(-1.2,-.6,.6),k),.07,MRNA,.8))
        for i in range(6):a=i*1.05;q=K(u,dl+.8+i*.3,.6);P.append(sph([3.4+2.3*np.cos(a),.4+2.2*np.sin(a),1.2],.27*q+.01,rgb('ff6a4a'),.35))
        lab+=[T('only one harmless piece',scr(3.0,0)[0],875,42,GLD,A(u,dl+.8)),T('a short message',scr(-6.8,0)[0],700,42,MINT,A(u,vx+1))]
    lab+=heads(u,c,('Not every','not every wrong page is a typo'),('Some are smug','some are smuggled in',60),('A virus is a tiny','VIRUS: a capsule with a recipe',62,GLD),('It has no','it has no reader of its own'),('But if it slips','the cell cannot tell the difference',56),('They read it','so the cell reads it, and builds it',56),('More capsules','more capsules',64,ROSE),('A virus is a page','a page that borrows the reader',62,GLD),('And some vac','some vaccines use the same trick',58,MINT),('They deliver','to teach your defences its face',58))
    return out(np.concatenate(P),[np.sin(u*.12)*.6,.2,19],ap=1.2,lab=lab,bg=WARM)
def dish(pos,n,s=1.,seed=1,M=None):
    """laboratory dish seen from above at an angle, with n cells"""
    a=np.linspace(0,2*np.pi,60);r=np.random.default_rng(seed);k=np.arange(n);q=np.stack([np.cos(k*2.39996)*np.sqrt((k+.5)/max(n,1)),np.sin(k*2.39996)*np.sqrt((k+.5)/max(n,1)),0*k],1);R=2.35*min(1,.25+np.sqrt(n/90)*.8)
    o=[surf(np.stack(np.broadcast_arrays(np.linspace(0,2.8,8)[:,None]*np.cos(a),np.linspace(0,2.8,8)[:,None]*np.sin(a),0),-1),rgb('ff9fae')*.75,.12,.4),tube(np.stack([2.85*np.cos(a),2.85*np.sin(a),a*0+.25],1),.09,rgb('cfe6ff'),.35),tube(np.stack([2.85*np.cos(a),2.85*np.sin(a),a*0-.1],1),.07,rgb('9fc0e8'),.2)]
    if n:o+=[sph(q*R+[0,0,.14],.21,rgb('ffd9b0'),.25),sph(q*R+[0,0,.3],.09,rgb('9a5cff'),.5)]
    return place(np.concatenate(o),pos,s,rot('x',-.6) if M is None else M)
def s_lacks(u,d,t,c):
    P=[dust(t,(1,.8,.6))];lab=[];sm=c('A sample');us=c('Human cells');hs=c('Hers did');kp=c('They kept');nm=c('They were named');hp=c('They helped');no=c('But nobody');se=c('In twenty twenty');to=c('Today, asking');co=c('It is called consent');bh=c('Behind every')
    if u<hp or u>=bh:
        z=u>=bh;P.append(person(-5.6,'woman','ffb98a',1.5,-3.8));P.append(glow([-5.6,.4,-2],4.2,GOLD,.25+.35*A(u,bh)));lab+=[T('Henrietta Lacks',scr(-5.6,0)[0],190,44,GLD,A(u,.6))]
        if u>sm:
            n=90 if z else int(6*(1-K(u,us+1,1.4))) if u<hs else int(4+86*K(u,hs,kp+3-hs)**1.5);P.append(dish((3.6,-.1,0),n,1.25*K(u,sm,.8)+.01))
            lab+=[T('usually gone within days',scr(3.6,0)[0],872,42,SOFT,A(u,us,.5,hs)),T('still dividing',scr(3.6,0)[0],872,42,MINT,A(u,hs+.4,.5,nm)),T('HeLa',scr(3.6,0)[0],875,64,GLD,A(u,nm) if not z else 1)]
    elif u<no:
        k=K(u,hp,3.0)
        for i in range(15):
            q=float(np.clip(k*15-i,0,1))
            if q>0:P.append(dish(((i%5-2)*4.2,(1-i//5)*2.55+.2,0),40+i*3,.52*q,i))
        lab+=[T('polio vaccine, and laboratories all over the world',W/2,895,42,SOFT,A(u,hp+1))]
    elif u<se:
        P+=[person(-5.6,'woman','ffb98a',1.5,-3.8)];[P.append(person(2.0+i*2.3,('man','woman','woman')[i],TINTS[i],(1.1,1.2,1.0)[i],-3.0)) for i in range(3)];lab+=[T('Henrietta Lacks',scr(-5.6,0)[0],190,44,GLD,1),T('her family, for decades, did not know',scr(4.3,0)[0],880,40,SOFT,A(u,c('She died')+1))]
    else:
        a=A(u,to);y=510;lab+=[box(W/2,y,900,470,(240,232,214,255),1,12),T('AGREEMENT' if u<to else 'CONSENT FORM',W/2,350,54,(28,24,30),1,'ExtraBold',True)]+[box(W/2-60*(i%2),430+i*50,700-120*(i%2),12,(170,160,146,255),1,5) for i in range(4)]
        if u<to:lab+=[T('2023',W/2,665,64,(150,60,40),A(u,se+.4),'ExtraBold',True)]
        else:
            k=K(u,co,1.2);x=np.linspace(0,1,60)[:max(2,int(60*k))];lab+=[seg(720,690,1200,690,(120,110,100,255),4,1),poly([(740+420*v,676-34*np.sin(v*17)*(1-.5*v)) for v in x],None,A(u,co,.1),(40,60,160,255),7,False)]
    lab+=heads(u,c,('In nineteen fifty','1951, Baltimore'),('A sample','a sample of her cells was taken'),('Human cells','other cells died within days'),('Hers did','hers did not',64,MINT),('They were named','a cell line named after her'),('They helped','HeLa cells helped everywhere'),('But nobody','but nobody had asked her',64,ROSE),('She died','she died the same year'),('In twenty twenty','a settlement with her family'),('Today, asking','today, researchers must ask first'),('It is called consent','CONSENT',90,GLD),('Behind every','behind every sample, there is a person',56,GLD))
    return out(np.concatenate(P),[np.sin(u*.1)*.5,.2,19],ap=1.1,lab=lab,bg=ROOM)
def s_cancer(u,d,t,c):
    P=[dust(t,(1,.6,.6))];lab=[];car=c('Think of a car');ac=c('A cell has acc');br=c('And it has brakes');ja=c('A typo can jam');on=c('A gene stuck');cu=c('Another typo');ts=c('The gene that was');one=c('One typo is');sv=c('Usually it');dv=c('Then it divides');ca=c('That is cancer');li=c('Most of those');inh=c('Only about');ge=c('So a cancer');od=c('It is an ordinary')
    if u<car:
        n=min(60,int(1+2**(u*1.3)));q=fib(90)[:n];r=np.random.default_rng(1);p=np.array([[np.cos(i*2.4)*.62*np.sqrt(i),np.sin(i*2.4)*.55*np.sqrt(i),r.random()*.5] for i in range(n)]);P+=[cell(x,.72,'e86a6a',True,1+i%6) for i,x in enumerate(p)]
    elif u<one:
        j=K(u,ja+.6,.8);k=K(u,cu+.5,1.4);pr=.35+.35*np.sin(u*1.5)
        P+=[pedal((-4.8,-.4,0),lerp(max(0,pr)*A(u,ac),1,j),'46d98c',1.7),pedal((4.8,-.4-k*.9,0),(1-pr)*(1-k)*A(u,br),'ff5a6a',1.7,k*.9)]
        if j>0:P.append(glow([-4.8,-.4,.8],2.4,GRN,.6*j))
        if k<.5 and u>cu:P.append(scissors((4.8+1.6*(1-K(u,cu,.5)),3.1,.4),np.pi/2,.35*(1-k)))
        lab+=[T('accelerator genes',scr(-4.8,0)[0],845,46,MINT,A(u,ac)),T('“divide”',scr(-4.8,0)[0],898,38,SOFT,A(u,ac+.5,.5,on)),T('oncogene',scr(-4.8,0)[0],900,48,GLD,A(u,on+1)),T('brake genes',scr(4.8,0)[0],845,46,ROSE,A(u,br)),T('“stop”',scr(4.8,0)[0],898,38,SOFT,A(u,br+.5,.5,ts)),T('tumour suppressor',scr(4.8,0)[0],900,48,GLD,A(u,ts+1))]
    elif u<li:
        hits=int(np.clip((u-one-.6)/((dv-one)/5),0,5));k=np.clip((u-dv)/(ca-dv+1),0,1);n=1+int(70*k**2)
        r=np.random.default_rng(1);p=np.array([[np.cos(i*2.4)*.75*np.sqrt(i),np.sin(i*2.4)*.46*np.sqrt(i)-.25,-r.random()*.8] for i in range(n)]);s=lerp(2.9,.85,min(1,k*3))
        for i,x in enumerate(p):P.append(cell(x+[0,0,-.4],s,'e86a6a' if hits>3 else 'ff9a8a',True,1+i%6))
        if k<=0:
            P.append(place(helixH(4.6,0,0,r=.5,spin=u*.6,hl=[(.1+.18*i,.17+.18*i,RD,.9) for i in range(hits)]),(0,.1,1.6)))
            for i in range(5):lab.append(disc(760+i*100,880,24,(255,74,90,255) if i<hits else (60,70,110,255),1,(200,210,240,255)))
    else:
        for i in range(20):
            x,y=((i%10)-4.5)*1.9,(.9 if i<10 else -1.9);hot=i<2;a=A(u,li+.04*i);P.append(cell((x,y,0),.82*a+.01,'ffd25e' if hot and u>inh else '7f96e0',True,1+i%6,ncol='ff4a5a'))
        lab+=[T('about 1 or 2 in 20: a typo inherited',W/2,890,44,GLD,A(u,inh+.6,.5,ge)),T('an ordinary gene that got broken',W/2,890,48,GLD,A(u,od))]
    lab+=heads(u,c,('So why do','why do some cells never stop?'),('Think of a car','think of a car'),('A cell has acc','accelerators and brakes'),('A typo can jam','a typo jams the accelerator'),('A gene stuck','ONCOGENE',84,GLD),('Another typo','another cuts a brake'),('The gene that was','TUMOUR SUPPRESSOR, lost',72,GLD),('One typo is','one typo is rarely enough'),('Usually it','several, over years, in one cell'),('Then it divides','it divides, and does not stop',58,ROSE),('That is cancer','CANCER',92,ROSE),('Most of those','most typos happen during life'),('Only about','about 5 to 10 percent: mainly inherited',54),('So a cancer','“cancer gene” does not mean “gene for cancer”',52))
    return out(np.concatenate(P),[np.sin(u*.1)*.5,.2,19],ap=1.1,lab=lab,bg=RED)
def s_barcode(u,d,t,c):
    P=[dust(t)];lab=[];ph=c('In parts of');yo=c('You may have');ne=c('Your neighbour');jf=c('In September');saw=c('He saw that');so=c('Sort the pieces');fp=c('He called it');bo=c('The first real');yes=c('The stripes said')
    if u<ph:P+=[person((i-2)*4,('man','woman')[i%2],TINTS[i],1.2,-3.2) for i in range(5)]
    elif u<jf:
        for j,(n,y,nm,t0,cl_) in enumerate(((9,370,'you: 9 times',yo,(110,200,255)),(14,620,'your neighbour: 14 times',ne,(255,180,110)))):
            a0=ph if j==0 else ne
            for i in range(n):
                a=A(u,a0+.12*i);lab+=[box(270+i*106,y,98,84,cl_+(255,),a,10),T('CATG',270+i*106,y,30,(20,24,44),a,'ExtraBold',True)]
            lab+=[T(nm,270+53*(n-1),y+105,44,SOFT,A(u,t0))]
    elif u<bo:
        P.append(person(-8.0,'man','ffd38a',1.45,-3.8));lab+=[T('Alec Jeffreys',scr(-8.0,0)[0],200,42,GLD,A(u,jf+.6))]
        kid=np.sort(np.r_[BAR[0][::2],BAR[1][1::2]]);tt=((BAR[0],'mother',(255,150,195)),(BAR[1],'father',(140,205,255)),(BAR[2],'stranger',(200,205,220)))
        for i,(b,nm,cl_) in enumerate(tt):lab+=lane(760+i*300+(300 if i==2 else 0),250,760,b,A(u,jf+.8+i*.3),nm,cl_)
        a=A(u,saw+1.2);lab+=lane(1360,250,760,[],a,'child')+strip(BAR[0][::2],(1360,(250,760)),a,190,(255,150,195))+strip(BAR[1][1::2],(1360,(250,760)),a,190,(140,205,255))
        if u>so:lab+=[T('long',585,250,32,SOFT,A(u,so)),T('short',582,760,32,SOFT,A(u,so)),seg(585,285,585,725,(160,180,230,255),4,A(u,so),0,16)]
    else:
        k=A(u,bo);lab+=lane(720,250,760,BAR[4],k,'family',(255,214,110),230)+lane(1200,250,760,BAR[4][[0,2,3,5,6,8]],k,'the boy',(255,214,110),230);P+=[person(-9.2,'woman','ff9fc0',1.15,-3.4),person(9.2,'man','ffd38a',.8,-3.4)]
        for i,j in enumerate((0,2,3,5,6,8)):y=250+510*BAR[4][j];lab.append(seg(860,y,1060,y,(120,240,170,255),5,A(u,yes+.15*i-.6),12))
    lab+=heads(u,c,('Typos can also','typos can tell people apart'),('In parts of','a short phrase, repeated'),('You may','you: nine'),('Your neigh','your neighbour: fourteen'),('In September','September 1984, Leicester'),('He saw that','each different, but shared in families',56),('Sort the','sort by length: a kind of barcode',58),('He called it','DNA FINGERPRINTING',84,GLD),('The first real','the first case was not a crime'),('It was a boy','a boy, and a family to prove'),('The stripes said','the stripes said yes',64,MINT),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.1,lab=lab,bg=TEAL)
def s_enderby(u,d,t,c):
    P=[dust(t)];lab=[];tw=c('Near Leicester');cf=c('A local teen');wp=c('The police wanted');jc=c('Jeffreys comp');sa=c('The same person');nh=c('And it was not him');fr=c('The first person');th=c('So the police');nm=c('No one matched');ov=c('Then someone');cp=c('That man was');ma=c('His pattern');pt=c('A pattern can');fre=c('It can also');X=(520,960,1400)
    if u<jc:
        P.append(person(0,'man','8fb8ff',1.15*K(u,cf,1)+.01,-3.1))
        for i in range(2):lab+=[box(420+i*1080,470,330,230,(14,20,48,225),A(u,tw+.4+i*.8),16,(255,150,120,255),3),T('case %d'%(i+1),420+i*1080,440,54,WHT,A(u,tw+.4+i*.8)),T(('1983','1986')[i],420+i*1080,515,46,SOFT,A(u,tw+.4+i*.8))]
        lab+=[T('confessed to one',W/2,900,42,SOFT,A(u,cf+.8)),T('?',420,650,90,GLD,A(u,wp)),T('?',1500,650,90,GLD,A(u,wp))]
    elif u<th or u>=pt:
        g=BAR[6];a=A(u,jc);lab+=lane(X[0],250,740,g,a,'case 1',(255,170,130))+lane(X[1],250,740,g,A(u,jc+.4),'case 2',(255,170,130))+lane(X[2],250,740,BAR[7] if u<th else g,A(u,jc+.8),'the teenager' if u<th else 'match',(140,205,255) if u<th else (255,170,130))
        for v in g:lab.append(seg(X[0]+125,250+490*v,X[1]-125,250+490*v,(120,240,170,255),5,A(u,sa,.6),12))
        if u>=pt:
            for v in g:lab.append(seg(X[1]+125,250+490*v,X[2]-125,250+490*v,(120,240,170,255),5,1,12))
        elif u>nh:lab+=[seg(X[1]+150,430,X[2]-150,560,(255,90,110,255),14,A(u,nh)),seg(X[1]+150,560,X[2]-150,430,(255,90,110,255),14,A(u,nh)),T('innocent',X[2],880,46,MINT,A(u,fr))]
    else:
        if u<ma-.2:P.append(crowd(4,11,-4.0,.62,2.0,1.6,K(u,th,3.0),('man',),lit=16 if u>cp else None))
        if cp<u<ma-.2:P.append(glow([.7,-1.3,-2.4],1.7,GOLD,.6*A(u,cp)))
        if u>cp:
            a=A(u,ma-.2);lab+=lane(520,270,740,BAR[6],a,'crime scenes',(255,170,130),170)+lane(1400,270,740,BAR[6],a,'his sample',(255,170,130),170)+[seg(640,270+470*v,1280,270+470*v,(120,240,170,255),4,A(u,ma+.2),12) for v in BAR[6]]
        lab+=[T('no match',W/2,215,48,SOFT,A(u,nm,.5,ov)),T('January 1988: prison for life',W/2,205,46,SOFT,A(u,ma+1.5))]
    lab+=heads(u,c,('Then the police','then the police called'),('Near Leicester','two crimes, three years apart'),('A local teen','a teenager had confessed to one'),('The police wanted','did he do both?'),('Jeffreys comp','compare the patterns'),('The same person','the same person did both'),('And it was not','and it was not him',66,MINT),('The first person','the first to be cleared: an innocent',58,MINT),('So the police','thousands of men gave samples'),('Then someone','one sample was given in another name',54),('That man was','Colin Pitchfork'),('His pattern','his pattern matched',62,GLD),('A pattern can','it can point to a person…',60),('It can also','…and it can set one free',64,MINT),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.1,lab=lab,bg=DARK)
def s_courts(u,d,t,c):
    P=[dust(t)];lab=[];en=c('In November');fl=c('In the same');sn=c('Since then');tw=c('Today it');ch=c('And the answer');ma=c('A match says');do=c('It does not say');re=c('So remember');pe=c('But people')
    if u<sn:
        f=lambda t0:np.exp(-(((u-t0)-1.2)/.25)**2);P+=[gavel((-7.0,-.9,0),1.25*K(u,en,.8)+.01,f(en)),gavel((6.0,-.9,0),1.25*K(u,fl,.8)+.01,f(fl))]
        if u<en:lab+=[box(W/2,500,640,250,(14,20,48,225),A(u,.3,.6,en-.2),18,(255,214,110,255),3),T('January 1988',W/2,460,60,WHT,A(u,.3,.6,en-.2)),T('the first?' if u<c('It was not') else 'not quite the first',W/2,545,48,GLD,A(u,.3,.6,en-.2))]
        lab+=[box(W/2,330,420,190,(240,232,214,255),A(u,en),12),box(W/2,262,420,54,(200,60,60,255),A(u,en),10),T('NOVEMBER',W/2,262,38,WHT,A(u,en),'ExtraBold',True),T('1987',W/2,350,84,(28,24,30),A(u,en),'ExtraBold',True),T('England',scr(-6.8,0)[0],815,50,GLD,A(u,en+.6)),T('Florida',scr(6.0,0)[0],815,50,GLD,A(u,fl+.6))]
    elif u<ch:
        r=np.random.default_rng(3);k=K(u,tw,2.5)
        for i in range(23):
            h=round(1.0-.028*i,2);x=(i-11)*.92+.45;P.append(chromatid((x,.2,0),('6f86d6',)*6,-1,.92,I3,h))
            if i<20 and k*20>i:y=.2+(r.random()-.5)*2.2*h;P+=[sph([x-.38,y,.4],.2,GOLD,.9),glow([x-.38,y,.6],.5,GOLD,.6)]
        lab+=[T('about 20 places, chosen because they vary',W/2,850,44,GLD,A(u,tw+1))]
    elif u<re:
        b=BAR[8];lab+=lane(560,260,700,b,1,'sample',(120,255,210))+lane(1360,260,700,b,1,'person',(120,255,210))+[seg(690,260+440*v,1230,260+440*v,(120,240,170,190),4,A(u,ch),12) for v in b]+[box(W/2,480,430,120,(14,20,48,250),A(u,ma),16,(255,214,110,255),3),T('how unlikely?',W/2,480,50,GLD,A(u,ma)),T('how did it get there? DNA cannot say',W/2,870,46,ROSE,A(u,do))]
    else:
        P+=[person(-5.4,'woman','8fb8ff',1.3,-3.0),person(5.4,'man','ffd38a',1.3,-3.0),place(helixH(5.4,0,0,r=.6,spin=u*.6),(0,.4,0),1,rot('z',np.pi/2))];lab+=[T('handle it carefully',scr(-5.4,0)[0],880,42,SOFT,A(u,pe)),T('explain it honestly',scr(5.4,0)[0],880,42,SOFT,A(u,pe+.8))]
    lab+=heads(u,c,('You may hear','the first conviction with DNA?'),('It was not','not quite'),('In November','Robert Melias, England'),('In the same','…and Tommie Lee Andrews, Florida',58),('Since then','the method has changed'),('Today it','short repeats at about 20 places'),('And the answer','always a chance, not a certainty',58,GLD),('A match says','a match says how unlikely another fit is',52),('It does not say','it does not say how it got there',56),('So remember','DNA evidence is strong…',60,GLD),('But people','…in careful hands',60),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.1,lab=lab,bg=DARK if u<sn else BLUE)
def wall(n):
    o=[];r=np.random.default_rng(17)
    for i in range(-n,n+1):
        for j in range(-5,6):
            y=j*2.5;x=i*.62;h=1.7+.35*r.random();q=rgb(('7a4bd0','3a62c8','b0486a','2f8f86','c98a3a')[r.integers(5)])*(.3+.3*r.random());o.append(slab((x,y+h/2-1.0,0),(.54,h,1.2),q,em=.05));o.append(slab((x,y+h*.72-1.0,.62),(.3,.07,.02),GOLD,em=.3))
    for j in range(-5,6):o.append(slab((0,j*2.5-1.1,-.05),(n*1.26,.16,1.5),rgb('5a3a24'),em=.03))
    return np.concatenate(o)
_wall=lru_cache(None)(wall)
def s_recap(u,d,t,c):
    P=[dust(t)];lab=[];n=c('Now a made-up');b=c('But think about');by=c('One typo at');wb=c('The whole book has');pr=c('Printed out');no=c('No person');who=c('So who, or');nx=c('Next time');eye=[0,.2,19];tg=(0,0,0)
    if u<n:
        P.append(duplex(line3((10.3,-8,-2),(10.3,8,-2)),.9,u*.5))
        lab=glossary(u,[(c('A typo can break'),'a typo','breaks a brake, or jams an accelerator'),(c('The same typo'),'the same typo','can harm, or protect'),(c('A repeat is'),'a repeat','a stutter; its length can matter'),(c('A virus is'),'a virus','a page that borrows the reader'),(c('And repeats'),'repeats','tell one person from another')],210,118)
    elif u<b:lab=news(u,n,'Scientists find the superhero gene',270)+decode(u,[(c('Superhero usually'),'“superhero”','usually a brake that broke'),(c('Find often'),'“find”','one family, or even one person'),(c('And gene means'),'“the gene”','one spelling of a recipe we all have')],510)
    elif u<pr:
        P.append(place(open_book(),(0,-.1,0),2.15));P.append(place(slab((0,0,0),(1,1,.02),rgb('ffffff')),(0,-40,0)));k=(u*.45)%1;P+=[glow([-3.6+7.2*k,1.9-(int(u*.45)%6)*.85,1.7],.6,GOLD,1.0)]
        lab+=[T('3,000,000,000 letters',W/2,890,56,GLD,A(u,wb+.6))]
    else:
        k=K(u,pr,6.0);z=lerp(7,24,k);P.append(_wall(26));P.append(person(0,'woman','ffd38a',.62,-1.05-2.5*1,2.2));eye=[lerp(1.5,0,k),lerp(-1.4,.4,k),z];tg=(0,lerp(-1.6,0,k),0)
        if u>who:P.append(glow([0,0,3],9,rgb('7ad0ff'),.35*A(u,who)))
    lab+=heads(u,c,('But think about','how were these found?'),('One typo at','one typo at a time, by hand'),('The whole book has','one book'),('Printed out','shelf after shelf'),('No person','more than anyone could ever read',58,ROSE),('So who, or','so who, or what, could?',64,GLD),('Next time','NEXT: THE NEW READER',80,LILAC))
    return out(np.concatenate(P),eye,tg,ap=1.0,lab=lab,bg=ROOM if u>=pr else BLUE)
S=dict(open=s_open,muscle=s_muscle,bones=s_bones,sickle=s_sickle,huntington=s_huntington,virus=s_virus,lacks=s_lacks,cancer=s_cancer,barcode=s_barcode,enderby=s_enderby,courts=s_courts,recap=s_recap)
if __name__=='__main__':main(S)
