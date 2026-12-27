"""Episode 4: typos and family (mutations, repair, cell division, inheritance, jumping genes)."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','common'))
from kit import *
import rooms,sets
from mini import torus,lathe,blocks,stitches
AA='FLSYCWPHQRIMTNKVADEG*';MUM='ff5fa8';DAD='3ea6ff';VIO='9a5cf0';WHI='f2efff'
# ---------- props ----------
@lru_cache(None)
def hen():
    q=rgb('c4522e');o=[(shapes.ell((0,0,0),(.95,.72,.62)),q,.01),(shapes.ell((.72,.62,0),(.38,.5,.34)),q,.28),(shapes.ell((-1.0,.42,0),(.42,.6,.2)),rgb('7a2f22'),.25),(shapes.ell((.82,1.12,0),(.1,.2,.06)),rgb('e0403a'),.06),(shapes.ell((.62,1.12,0),(.1,.17,.06)),rgb('e0403a'),.06),(shapes.ell((.98,.55,0),(.08,.16,.07)),rgb('e0403a'),.05),(shapes.cone((1.05,.78,0),(1.32,.7,0),.1,.02),rgb('e8a83a'),.02),(shapes.ell((-.12,.05,.55),(.55,.36,.14)),q*.75,.08)]
    P=[mat(shapes.mesh(o,.045,.07,None,.2),'cloth'),sph([(.86,.82,.29)],.06,rgb('1a1210'),.0)]
    for x in (-.1,.25):P.append(cap([[x,-.65,0],[x,-1.05,0],[x,-1.05,0]],[[x,-1.05,0],[x+.22,-1.08,.12],[x+.22,-1.08,-.12]],.05,rgb('e8a83a'),.05))
    return np.concatenate(P)
def pen_(pos,s=1.,M=I3):return place(np.concatenate([mat(lathe([(.02,-1.7),(.1,-1.35),(.17,-1.2),(.17,1.1),(.14,1.15),(.14,1.35),(0,1.4)],rgb('c8322f'),(0,0,0),28,gloss=.8),'paint'),torus((0,-1.18,0),.17,.035,rgb('d8b45a'),M=rot('x',np.pi/2),n=30,k=8),cap([.2,.4,0],[.2,1.2,0],.035,rgb('d8b45a'),.1)]),pos,s,M)
# Idea: change one letter and dinner changes; lose one and everything shifts. Subject: letter blocks on the kitchen table, with a felt hen.
def s_open(u,d,t,c):
    k1=c('Now change one');k2=c('Now remove');nn=c('Everything after');k3=c('Your recipes');k4=c('Today we ask');lab=[];P=[rooms.table(-10.6,10.6,-1.95,1.2,'8a5a36',4.4)]
    s='THEFATCATATETHEREDHEN';gone=K(u,k2+1.0,1.2);sl=K(u,nn-.2,1.6);X=lambda i:(i-10)*.80+(i//3-3)*.36
    if u<k3+.2:
        out_=K(u,k3-.5,.7)
        for i,l in enumerate(s):
            x,y,M=X(i),-1.42,rot('y',.05*np.sin(i*2.1));dr=ease((u-.2-i*.05)/.7);y+=(1-dr)*7
            if i==18:
                a=K(u,k1+.6,1.);b=rooms.block('P' if a>.5 else 'H',*(('f0a090','7a1a14') if a>.5 else ()));M=rot('y',np.pi*2*a)
            else:b=rooms.block(l)
            if i==2:x-=0;y-=gone*7*gone;M=rot('x',gone*3);z=1.2+gone*4.2
            else:z=1.2
            if i>2:x=lerp(x,X(i-1),sl)
            if i!=2 or gone<1:P.append(place(b,(x,y+out_*0,z),.80,M))
        h=K(u,k1+1.2,.8);k=K(u,1.0,.9)
        if u<k2-.1:P+=[place(hen(),(7.0-.0,.35+(1-k)*7,-.2),1.15*(1-h)+.001,rot('y',-.35))]+([pen_((7.0,.3,-.2),1.15*h,rot('z',-.5))] if h>0 else [])
        if k2<u:lab.append(L('nonsense',760,nn,u,60,ROSE,W/2,k3-.1))
    else:
        g=K(u,k3+.2,1.2);q='ATGGCTTTTGAAACT'
        for i,l in enumerate(q):
            x=(i-7)*1.05+(i//3-2)*.55;P.append(place(rooms.block(l,*{'A':('9fd8b0','14502c'),'T':('f0a0a0','7a1a24'),'G':('f0d080','6a4a10'),'C':('a0c4f0','1a3a7a')}[l]),(x,-1.36+(1-g)*7,1.2),.98))
    lab+=heads(u,c,('Take a sentence','words of three letters'),('Now change one','change one letter'),('Still a sentence','dinner has changed',62,GLD),('Now remove','remove one letter, keep reading in threes',54),('Your recipes','your recipes are read in threes too',58),('So a typo','nothing… or everything',60),('Today we ask','TYPOS AND FAMILY',100))+[L('Episode 4',215,k4+.6,u,44,SOFT)]
    return rooms.frame(P,rooms.kitchen_room(u),[np.sin(u*.12)*.8,1.3,18.5],[0,.2,0],ap=2.4,lab=lab)
def codons(s,y,u=0,hot=None,dx=1.02,gap=.6,shift=0,hotc='ff4a5a',names=True):
    """DNA words with the bead each one names; hot: index of a changed letter"""
    o=[];n=len(s)//3+(len(s)%3>0);cen=[]
    for i,l in enumerate(s):
        w=i//3;x=(i-(len(s)-1)/2)*dx+(w-(n-1)/2)*gap;o+=[sph([x,y,0],.46,BASE[l]*.8,.2),glyph([x,y,.55],.46,l)]
        if i%3==1:cen.append(x)
        if i==hot:o.append(glow([x,y,.3],1.2,rgb(hotc),.8))
    dead=False
    for w in range(len(s)//3):
        aa=CODE[s[w*3:w*3+3].replace('T','U')];p=v3(cen[w],y+2.0,0)
        if dead:continue
        if aa=='*':o+=[slab(p,(.95,.95,.4),rgb('ff3a4a'),rot('z',np.pi/4),.4)];dead=True
        else:
            q=AMINO[AA.index(aa)%10]*(1 if AA.index(aa)<10 else .7);o+=[sph(p,.62,q,.25),sph(p+fib(5)[AA.index(aa)%5]*.6,.2,q*.6+.25,.2)]
            if w and cen:o.append(cap([cen[w-1],y+2,0],p,.13,BACK,.1))
    return np.concatenate(o)
def s_typos(u,d,t,c):
    P=[dust(t)];lab=[];o_='ATGGCTTTTGAAACTCCT';sw=c('Some swap one');sil=c('And remember, several');bad=c('But a swap can');dl=c('Then there are');fs=c('Lose one letter');end=c('So most mutations')
    if u<c('Many land')or u>=sil and u<end:
        if u<sw:s,h=o_,None
        elif u<c('Many land'):s,h=(o_ if u<sw+1 else 'ATGGCCTTTGAAACTCCT'),5
        elif u<bad:s,h='ATGGCCTTTGAAACTCCT',5
        elif u<bad+2.6:s,h='ATGGCTTTTGTAACTCCT',10
        elif u<dl:s,h='ATGGCTTTTTAAACTCCT',9
        elif u<fs+1.0:s,h=o_,(4 if u>fs else None)
        else:s,h='ATGGTTTTGAAACTCCT',None
        P.append(codons(s,-1.2,u,h))
        if sil<=u<bad:lab+=[T('GCT and GCC: the same bead',W/2,790,44,MINT,A(u,sil+.4))]
        if bad<=u<dl:lab+=[T('a different bead' if u<bad+2.6 else 'STOP, far too early',W/2,790,46,ROSE,A(u,bad+.3 if u<bad+2.6 else bad+2.6))]
        if fs+1<=u<end:lab+=[T('every word after the gap is different',W/2,790,44,ROSE,A(u,fs+1.2))]
    elif u<sil:
        P.append(duplex(gline(u,0),.55,0,hl=[(.72,.86,GOLD,.4)]));P.append(glow([-5.5,0,.6],1.1,rgb('ff4a5a'),.9));lab+=[T('typo',scr(-5.5,0)[0],690,42,ROSE),T('recipe',scr(7.6,0)[0],690,42,GLD)]
    else:
        for i in range(90):
            x,y=((i%15)-7)*1.35,(2-(i//15))*1.0+.9;k=K(u,end+i*.02,.5);bd=i in(17,52,71,38);gd=i==64;cc=rgb('5ff09a') if gd and u>c('And once') else rgb('ff4a5a') if bd and u>c('Some do harm') else rgb('6f7fae');P.append(sph([x,y,0],.36*k+.01,cc,.2 if cc[0]==rgb('6f7fae')[0] else .8))
    if u>=end:lab+=tag('no real effect',560,880,A(u,end+1.2),36,color=(170,185,240))+tag('harm',960,880,A(u,c('Some do harm')),36,color=ROSE)+tag('help',1290,880,A(u,c('And once')),36,color=MINT)
    lab+=heads(u,c,('A change in the','a change in the letters'),('A mutation','MUTATION',90,GLD),('In films','in films: monsters'),('In biology','in biology: a change in the text'),('Some swap','one letter swapped'),('Often, that','often: nothing you would notice'),('Many land','many land far from any recipe'),('And remember, several','same meaning, different spelling'),('But a swap can','or the wrong bead, or a stop'),('Then there are','letters lost, letters added'),('Lose one letter','lose one, and every word shifts'),('That is called','FRAMESHIFT',84,ROSE),('So most mut','most: harmless, or nearly so'),('Some do harm','some do harm',62,ROSE),('And once','once in a while, one helps',62,MINT))
    return out(np.concatenate(P),[np.sin(u*.12)*1.0,.2,19],ap=1.3,lab=lab)
def gline(u,y=0,x0=-13,x1=13,wob=.25,n=90,z=0):
    x=np.linspace(x0,x1,n);return np.stack([x,y+np.sin(x*.55+u*.3)*wob,z+np.cos(x*.45)*wob],1)
def s_variants(u,d,t,c):
    P=[dust(t)];lab=[];df=c('Then, about once');far=c('Across the whole');r=np.random.default_rng(12);S_=r.integers(0,4,400)
    if u<far:
        sp=u*1.1;i0=int(sp/1.05)
        stop=(df+1.2)*1.1;sp=min(sp,stop) if u>df else sp;i0=int(sp/1.05);di=int(stop/1.05)+11
        for j in range(26):
            i=i0+j;x=j*1.05-(sp%1.05)-12.6;l='ATCG'[S_[i%400]];l2=l
            if i==di:l2='G' if l!='G' else 'A'
            for y,q in ((1.3,l),(-1.3,l2)):
                P+=[sph([x,y,0],.45,BASE[q]*.8,.2),glyph([x,y,.55],.45,q)]
            if i==di:
                a=A(u,df+.6);P+=[glow([x,1.3,.3],1.3,GOLD,.8*a),glow([x,-1.3,.3],1.3,GOLD,.8*a)]
            else:P.append(cap([x,.75,0],[x,-.75,0],.05,rgb('8fb8ff'),.25))
        lab+=[T('yours',150,scr(0,1.3)[1]-90,42,SKY,A(u,.8)),T('a stranger’s',190,scr(0,-1.3)[1]+95,42,PINK,A(u,.8))]
    else:
        for k,y in enumerate((2.6,.6,-1.4,-3.2)):
            P.append(duplex(gline(u*.6+k,y,-14,14),.34,0,dim=.8))
            for i in range(9):
                x=((i*3.1+k*1.3+r.random()*1.4-u*.25)%27)-13.5;P.append(glow([x,y+np.sin(x*.55+(u*.6+k)*.3)*.25,.4],.55,GOLD if (i+k)%9 else rgb('ff6a7a'),.7));P.append(sph([x,y+np.sin(x*.55+(u*.6+k)*.3)*.25,.35],.17,GOLD if (i+k)%9 else rgb('ff6a7a'),.7))
    lab+=heads(u,c,('Now lay two','two copies, side by side'),('Line after','line after line, they match'),('Then, about once','a difference, about 1 in 1,000 letters',58,GLD),('A spelling','VARIANT  =  a different spelling',72,GLD),('When it is','SNP  =  a common one-letter difference',62,GLD),('Across the whole','4 to 5 million in each person',66),('Most have','most have no effect on health',60,MINT),('So if a headline','“scientists found a variant”',60),('Picture a','not broken, just spelled differently',58),('Everyone is','everyone is full of them',62,MINT))
    return out(np.concatenate(P),[0,.2,19],ap=1.2,lab=lab)
NT5={(l,f):nt_simple(l,f,0) for l in 'ATCG' for f in (0,1)}
def s_repair(u,d,t,c):
    P=[dust(t)];lab=[];SQ='GCATTGCCGTAAGC';n=len(SQ);xs=(np.arange(n)-(n-1)/2)*1.25;bad=(6,7);rp=c('Repair machines');cut=c('They find the');fill=c('Then they use');dn=c('Nearly all');hurt=K(u,c('Sunlight damages'),1.0)
    mx=lerp(-14,xs[6]+.6,K(u,rp,3.2));
    if u>dn:mx=lerp(mx,24,K(u,dn+.5,3.5))
    top=[];bot=[];gone=K(u,cut+1.0,1.4);new=[K(u,fill+1.4+i*.9,1.0) for i in range(2)]
    for i,l in enumerate(SQ):
        P.append(xf(NT5[PAIR[l],0],I3,(xs[i],-1.45,0)));bot.append([xs[i],-1.45,0])
        if i in bad:
            j=i-bad[0];q=xf(NT5[l,1],rot('z',(.45 if j else -.45)*hurt),(xs[i]+(-.1 if j else .1)*hurt,1.45+.35*hurt,.0));q=q.copy()
            if hurt>.1 and gone<1:q[q[:,0]<4,8:11]=lerp(q[q[:,0]<4,8:11],np.array(rgb('5a2630')),.75*hurt)
            if gone<1:
                P.append(xf(q,I3,(0,gone*6,gone*3)));P.append(glow([xs[i],1.2+gone*6,.6+gone*3],1.2,rgb('ff4a3a'),.6*hurt*(1-gone)))
            k=new[j]
            if k>0:P.append(xf(NT5[l,1],rot('z',(1-k)*2),(xs[i]+(1-k)*2,1.45+(1-k)*4,(1-k)*4)));P.append(glow([xs[i],1.0,.6],1.1,rgb('5ff09a'),.7*k*(1-K(u,dn,1.5))))
            top.append([xs[i],1.45+.35*hurt*(1-gone),0] if (gone<.05 or k>.9) else None)
        else:P.append(xf(NT5[l,1],I3,(xs[i],1.45,0)));top.append([xs[i],1.45,0])
    for a,b in zip(top[:-1],top[1:]):
        if a and b:P.append(cap(a,b,.14,BACK,.2))
    P.append(tube(np.array(bot),.14,BACK,.2))
    if rp-.2<u:P.append(place(_clamp(),(mx,0,0),1,rot('z',.02*np.sin(u*3))))
    if hurt>0 and u<c('So why are'):
        s=A(u,c('Sunlight damages'),.6,c('Even ordinary'));P.append(glow([-8.5,5.0,-2],3.4,rgb('ffd25e'),.9*s))
        for j in range(5):
            f=(u*.9+j/5)%1;p=lerp(v3(-8,4.6,-1),v3(xs[6],1.6,.3),f);P.append(glow(p,.35,rgb('fff0a0'),s))
        m=A(u,c('So does smoke'),.5,c('Even ordinary'));r=np.random.default_rng(4)
        for j in range(14):P.append(glow(v3(8.8-((u*.8+j*.5)%6),3.6+np.sin(j*2+u)*.8,-1),1.1,rgb('8a90a8'),.28*m))
    lab+=heads(u,c,('Typos do not','damage happens all the time'),('Sunlight','sunlight'),('So does smoke','smoke'),('Even ordinary','thousands of times a day, in every cell',54,ROSE),('So why','so why are we not a mess?'),('Because your','menders',72,MINT),('Repair machines','feeling for bumps'),('They find','find it, cut it out'),('Then they use','copy the opposite strand',58,MINT),('Nearly all','nearly all of it is mended',60,MINT),('The few','the few that slip through: typos',56,GLD))
    return out(np.concatenate(P),[np.sin(u*.12)*1.2,.5,19],ap=1.3,lab=lab)
@lru_cache(None)
def _clamp():
    """repair machine: two jaws, above and below the ladder, joined behind it"""
    q=rgb('3fbf98');r=np.random.default_rng(21);o=[(shapes.ell((0,3.05,-.2),(1.9,.85,1.1)),q,.01),(shapes.ell((0,-3.0,-.2),(1.8,.8,1.1)),q*.9,.01),(shapes.ell((0,0,-2.2),(1.5,3.2,.75)),q*.8,.7)]
    o+=[(shapes.ell((x,sy*(3.35+.2*r.random()),.2),(.6,.5,.7)),q*(.85+.35*r.random()),.3) for sy in (-1,1) for x in (-1.25,0,1.25)]+[(shapes.ell((sx*1.0,2.35,.45),(.3,.5,.3)),q*1.25,.2) for sx in (-1,1)]
    return shapes.mesh(o,.075,.07,None,.35)
PAIRS=[((MUM,)*4,1.0),((DAD,)*4,1.0),((MUM,)*3,.72),((DAD,)*3,.72)]
def s_mitosis(u,d,t,c):
    P=[dust(t)];lab=[];cp=c('The copies stay');ln=c('Then the cell lines');pl=c('Fine cables');pc=c('The cell pinches');two=c('Now there are')
    k=K(u,c('First, the cell')+.5,1.5);al=K(u,ln,2.0);ap=K(u,pl+.6,3.2);sp=K(u,pc,2.6);x=lerp(0,3.0,sp)
    if sp<=0:
        P.append(cell((0,.1,-1.0),lerp(4.2,4.7,ap),'ff9a8a',False));nu=1-K(u,ln-.9,1.2)
        if nu>0:P.append(memb([0,0,.3],2.75,rgb('9a6bff'),.34*nu,[[2,1,3]]))
    else:P+=[cell((sx*lerp(1.0,4.6,sp),.1,-1.0),lerp(4.3,3.6,sp),'ff9a8a',False,3+sx) for sx in (-1,1)]
    r=np.random.default_rng(3);st=np.array([(-1.15,.95,.3),(1.0,.75,.2),(-.8,-1.05,.4),(1.15,-1.0,.3)])
    for i,(cl_,h) in enumerate(PAIRS):
        y=(1.5-i)*1.5+.1;p=lerp(st[i],v3(0,y,.4),al);M=rot('z',lerp(i*.9+.2*np.sin(u+i),0,al))
        for sx in (-1,1):
            off=v3(sx*lerp(0,2.4,ap)+sx*lerp(0,2.2,sp),0,0);q=p+off
            if ap>0:q=q+v3(sx*.5*((i%2)-.5)*sp,(-(y-.1)*.3)*ap*(1-sp),0)
            if k<=0 and sx>0:continue
            P.append(chromatid(q+(v3((1-k)*.5,0,0) if sx>0 else 0),cl_,sx,.62,M,h))
            if ap>0 and sp<.4 or (al>.9 and sp<=0):P.append(tube(line3(v3(sx*4.2,.1,.0),q+v3(sx*.25,0,0),10),.035,rgb('bfe8d8'),.35*(1-sp)))
    if al>.9 and sp<.4:P+=[sph([sx*4.2,.1,0],.22,rgb('bfe8d8'),.6) for sx in (-1,1)]
    lab+=heads(u,c,('When you grow','growing, healing: cells divide'),('First, the cell','copy all 46 chapters'),('The copies stay','copies stay joined'),('That is the famous','the famous X shape',62,GLD),('Then the cell','line up along the middle'),('Fine cables','cables pull the copies apart'),('The cell pinches','the cell pinches in two'),('Now there','two cells, each with the full set'),('This is called','MITOSIS',90,GLD),('Think of it','careful photocopying',62),('In principle','nothing shuffled, nothing lost',60,MINT))
    if u<two:lab+=[T('only 4 of the 46 shown',1600,560,40,SOFT,A(u,c('First, the cell')+.6,.5,two))]
    return out(np.concatenate(P),[np.sin(u*.15)*1.0,.3,18.5],ap=1.2,lab=lab,bg=WARM)
def s_meiosis(u,d,t,c):
    P=[dust(t)];lab=[];one=c('So they carry');ld=c('The edition from');sw=c('Whole passages');sp=c('So the cell now splits');fr=c('That makes four');nt=c('No two are')
    M4,D4=(MUM,)*6,(DAD,)*6;m2=(MUM,)*4+(DAD,)*2;d2=(DAD,)*4+(MUM,)*2
    if u<ld:
        k=K(u,one,1.4);P.append(cell((0,.3,-1),4.1,'ffb08a',False))
        for i,(cl_,x) in enumerate(((M4,-1.7),(D4,1.7))):
            P.append(chromatid((x*(1-.6*k)+(0 if i==0 else 15*k),0,.4),cl_,(-1,1)[i],1.15,rot('y',np.sin(u*.7+i)*.3)))
        lab+=[T('body cell: two editions' if u<one else 'egg or sperm: one of each chapter',W/2,893,42,SOFT,A(u,c('If each carried')))]
    else:
        k=K(u,ld+.3,2);x=K(u,sw,2.6);s1=K(u,sp+.3,2.2);s2=K(u,sp+3.4,1.8);swp=x>=.5
        cols=((((DAD,)*2+(MUM,)*4) if swp else M4,m2 if swp else M4),(d2 if swp else D4,((MUM,)*2+(DAD,)*4) if swp else D4))
        cs=lerp(1.0,.62,s1)
        for i,sx in enumerate((-1,1)):
            cx=sx*lerp(lerp(4.2,1.05,k),5.4,s1)
            if s1<=0 and i==0:P.append(cell((0,0,-1.5),5.2,'ffb08a',False))
            if s1>0 and s2<=0:P.append(cell((sx*lerp(1.5,5.4,s1),0,-1.2),lerp(4.4,3.2,s1),'ffb08a',False,3+i))
            for j,sy in enumerate((-1,1)):
                w=np.sin(x*np.pi)*.9*(1 if (i==0 and j==1) or (i==1 and j==0) else 0)
                p=v3(cx+sy*lerp(0,2.6,s2),0,.4+w);
                if s2>0:
                    eg=K(u,c('For an egg'),1.2)*(1-K(u,c('This is called meiosis'),1.));kp=(i,j)==(0,1);sz=lerp(1,1.12 if kp else .38,eg);P.append(cell((p[0],0,-1),2.25*sz,'ffb08a',False,5+i+j))
                q=v3(0,0,0) if s2<=0 else v3(-sy*.35*s2,0,0);P.append(chromatid(p+q*(sz if s2>0 else 1),cols[i][j],sy,cs*1.1*(sz if s2>0 else 1),rot('y',np.sin(u*.5)*.2)))
        if 0<x<1:P.append(glow([0,1.3,1.2],2.2,GOLD,.7*np.sin(x*np.pi)))
        lab+=[T('from your mother',lerp(620,520,s1),880,40,PINK,A(u,ld+.5,.5,sw)),T('from your father',lerp(1300,1400,s1),880,40,SKY,A(u,ld+.5,.5,sw))]
    lab+=heads(u,c,('But eggs','eggs and sperm are different'),('If each carried','two editions each? the child would have four',52,ROSE),('So they carry','one copy of each chapter'),('And on the way','first, something wonderful'),('The edition from','they lie side by side…'),('Whole passages','…and swap passages',62,GLD),('This is called recom','RECOMBINATION',86,GLD),('Each chapter was','each chapter was copied beforehand'),('So the cell now','split at random, then split again'),('That makes four','four single sets, four new mixtures',60,MINT),('For sperm','sperm: all four can be used',60,SKY),('For an egg','an egg: only one is kept',60,PINK),('This is called meiosis','MEIOSIS',90,GLD),('No two are','no two are likely ever the same',58),('That is why','why you differ from your siblings',58,MINT))
    return out(np.concatenate(P),[np.sin(u*.12)*.8,.3,18.8],ap=1.2,lab=lab,bg=WARM)
def patchlit(P,f,col,em=.9,k=.85):
    q=P.copy();m=f(q);q[m,8:11]=lerp(q[m,8:11],np.array(col,float),k);q[m,11]=em;return q
def s_germline(u,d,t,c):
    P=[dust(t)];lab=[];sk=c('Say it happens');gm=c('Now say it');ch=c('Then it can be');sx=c('On average');RD=rgb('ff4a5a')
    a=1-K(u,sx,.8)
    if u<sx:
        P=[]
        g1=person(-7.4,'woman','8fb8ff',1.35,-3.8,skin='olive',hair='dark',style='long',fit='dress',pose='rest',turn=.2);g2=person(3.4,'woman','ffd38a',1.35,-3.8,skin='brown',hair='black',style='curls',fit='jumper',pose='rest',turn=.2)
        s=K(u,sk+.6,.8);rr=.12+.2*K(u,c('When that cell'),3)
        if s>0:p=v3(-7.4-.36*1.35,-3.8+2.6*1.35,.25);g1=patchlit(g1,lambda q:np.linalg.norm(q[:,1:4]-p,axis=1)<rr*1.35+.1,RD);P.append(glow(p+[0,0,.5],.35+rr*2,RD,.7))
        P+=[g1,person(-3.9,'boy','9fe8c8',.85,-3.8,skin='olive',hair='dark',style='side',fit='tee',pose='rest',turn=-.2)]
        P.append(g2)
        kid=person(7.0,'girl','ffd38a',.85,-3.8,skin='brown',hair='black',style='curls',fit='dress',pose='rest',turn=-.2)
        if u>gm:
            e=v3(5.35,.6,.5);v=A(u,gm+.6);P+=[memb(e,.85*v+.01,rgb('ffc6a0'),.6,[[1,2,3]]),sph(e,.18*v+.01,RD,1.0),glow(e,1.0,RD,.7*v)]
        if u>ch:k=K(u,ch+.6,1.6);kid=patchlit(kid,lambda q:q[:,2]<-3.8+4.2*k,RD,.25,.45);P.append(glow([7.0,-1.9,-.5],2.6,RD,.35*k))
        P.append(kid)
        lab+=[T('SOMATIC: stays with you',scr(-5.8,0)[0],235,44,SKY,A(u,c('That is called a som'))),T('GERMLINE: can be passed on',scr(5.0,0)[0],235,44,GLD,A(u,c('That is called a germ'))),T('parent',scr(-7.4,0)[0],925,32,SOFT,A(u,sk)),T('child',scr(-3.9,0)[0],925,32,SOFT,A(u,sk)),T('parent',scr(3.4,0)[0],925,32,SOFT,A(u,gm)),T('child',scr(7.0,0)[0],925,32,SOFT,A(u,gm))]
    else:
        P.append(place(open_book(),(0,-.1,0),2.25));r=np.random.default_rng(9);n=int(60*K(u,sx+.3,3.5))
        for i in range(n):
            s=1 if i%2 else -1;P.append(glow([s*(.8+r.random()*3.6),(r.random()-.5)*5.6-.1,1.6],.2,RD,1.6))
    lab+=heads(u,c,('So where a','where a typo happens matters'),('Say it happens','a typo in one skin cell'),('But it stays','it stays in that patch'),('Now say it','a typo in an egg or a sperm'),('Then it can','every cell of the child carries it',58,ROSE),('On average','about 60 new typos in each of us',64,GLD),('They are part','part of being alive',62,MINT))
    if u<sx:return rooms.frame(P,rooms.study(u,'day','b98a6a','3f5f5a',0.),[np.sin(u*.1)*.6,.2,19],[0,-.1,0],ap=2.4,lab=lab)
    return out(np.concatenate(P),[np.sin(u*.1)*.6,.2,19],ap=1.2,lab=lab)
# Idea: white vanishes, then comes back whole. Subject: pea plants in clay pots. Place: a walled garden. Light: low sun; dusk at the end, when he is gone.
def s_mendel(u,d,t,c):
    P=[];lab=[];X=c('He took plants');f1=c('Every one of');f2=c('And in the grand');ct=c('He counted');hid=c('It was hidden');pub=c('He published');sw=lambda i:np.sin(u*1.1+i)*.035
    if u<X:
        P.append(person(-5.6,'man','ffd9a0',1.45,-3.8,1.,skin='fair',hair='brown',style='short',fit='habit',pose='talk',turn=.25))
        for i in range(7):P.append(rooms.potted(-2.4+i*1.75,-2.2,4.6+.25*np.sin(i*3),VIO if i%3 else WHI,.72,sw(i)))
        for i in range(6):P.append(rooms.potted(-1.5+i*1.75,1.2,2.7+.2*np.sin(i*2),VIO if (i+1)%3 else WHI,.72,sw(i+9)))
        lab+=[L('Gregor Mendel',250,c('In the eighteen'),u,44,GLD,scr(-5.6,0)[0])]
    elif u<f2:
        P+=[rooms.potted(-3.6,-1.2,5.5,VIO,1.05,sw(1),1.5),rooms.potted(3.6,-1.2,5.5,WHI,1.05,sw(2),1.5)];cr=c('He crossed them');k=K(u,cr-.3,1.6);a=A(u,cr-.4,.4,f1-.1)
        if a>0:q=lerp(v3(-3.4,1.9,.3),v3(3.3,1.9,.3),k)+v3(0,np.sin(k*np.pi)*1.3,0);P+=[cap(q,q+v3(.5,1.7,.3),.07*a,rgb('a0683a'),.05),sph([q+v3(0,-.05,0),q+v3(.12,.1,.05),q+v3(-.08,.1,0)],.17*a,rgb('ffe27a'),.4),glow(q,.7,GOLD,.5*a)]
        for i in range(7):
            k=K(u,f1+i*.14,.8)
            if k>0:P.append(rooms.potted((i-3)*2.2,2.6,2.0*k+.8*(1-k),VIO,.72*k+.01,sw(i),.95*k+.01))
        lab+=[T('children',150,scr(0,-1.9,2.6)[1],38,SOFT,A(u,f1))]
    elif u<pub:
        for i in range(16):
            k=K(u,f2+.2+i*.06,.7);w=i in(2,5,11,12);b=i//8==0;P.append(rooms.potted((i%8-3.5)*(2.5 if b else 2.1),-2. if b else 2.4,(5.6 if b else 2.35)*k+.9*(1-k),WHI if w else VIO,(.95 if b else .78)*k+.01,sw(i),1.05*k+.01))
            hh=A(u,hid,.8)
            if hh>0 and not w and i in(0,3,6,9,14):P.append(sph(v3((i%8-3.5)*(2.5 if b else 2.1),FL_+(5.6 if b else 2.35)-.05,(-2. if b else 2.4)+.42),.15*hh,rgb(WHI),.7))
        lab+=[T('705 violet',620,865,54,(200,165,255),A(u,ct,.5,c('So the white'))),T('224 white',1290,865,54,WHT,A(u,ct+1.6,.5,c('So the white')))]
    else:
        P+=[rooms.table(-3.4,3.4,-1.5,1.,'8a5a36',2.6),place(closed_book('5a3a22'),(0,-1.18,1.1),1.35,rot('x',-np.pi/2)@rot('z',.1)),rooms.chair((-5.2,-3.8,.4),.6,1.05)]
        for i in range(6):P.append(rooms.potted((-9.4,-7.6,5.2,6.9,8.6,3.6)[i],(-2.,.6,-1.6,.8,-1.5,-2.6)[i],(4.6,3.2,4.7,3.3,4.6,5.0)[i],VIO if i%4 else WHI,.85,sw(i),1.1))
    lab+=heads(u,c,('Long before','rules, found in a garden'),('In the eighteen','Brno, 1850s'),('He took','violet  and  white'),('Every one of','children: all violet'),('The white had','the white had vanished'),('Then he let','then let those breed together'),('And in the grand','grandchildren: white came back',58,GLD),('About three','about 3 to 1',72,GLD),('So the white','never lost, never blended'),('It was hidden','it was hidden',66),('Traits are','traits pass on in separate units',58,MINT),('He published','1866: hardly anyone noticed'),('His work was','rediscovered in 1900',62,GLD))
    return rooms.frame(P,rooms.garden(u,'dawn' if u<pub else 'dusk'),[np.sin(u*.1)*.9,.7,19],[0,.1,0],ap=1.9,lab=lab)
FL_=-3.8
def s_alleles(u,d,t,c):
    P=[dust(t)];lab=[];al=c('Two versions');hm=c('If your two');ht=c('If they differ');dm=c('In Mendel');rc=c('White only');gt=c('The two versions you');pt=c('What we can');sm=c('Same violet')
    cols=[(-6.2,('V','V'),VIO),(0,('V','w'),VIO),(6.2,('w','w'),WHI)];tm=(hm-.4,ht,rc)
    if u<hm-.4:
        g=A(u,al)
        for i,(s,cv) in enumerate(((-1,'c4407f'),(1,'2f7fc4'))):
            P.append(place(open_book(cv,0,hl=(1,4,7)),(s*4.6,-.2,0),1.35,rot('y',-s*.2)));P.append(glow([s*4.6+1.7,-.4,1.2],1.5,GOLD,.5*g))
        lab+=[T('from your mother',scr(-4.6,0)[0],845,40,PINK),T('from your father',scr(4.6,0)[0],845,40,SKY)]
    else:
        for i,(x,g,f) in enumerate(cols):
            a=A(u,(hm-.4,ht,hm+.4)[i]);X_=scr(x,0)[0];gl=A(u,gt,.5,pt);pl=A(u,pt,.5);sh=A(u,sm)
            fk=K(u,(hm-.4,ht,hm+.4)[i],1.0)
            if fk>0:P.append(flower((x,1.75,0),f,1.55*fk,1.75,np.sin(u*1.1+i)*.05))
            if pl>0:P.append(glow([x,1.75,-.6],2.2,GOLD,.35*pl))
            for j,l in enumerate(g):lab+=[box(X_+(j-.5)*150,735,132,132,(118,72,204,255) if l=='V' else (236,232,250,255),a,18,(255,214,110,255) if gl>.3 or (sh>.3 and i<2) else (90,110,190,255),7 if gl>.3 or (sh>.3 and i<2) else 3),T('violet' if l=='V' else 'white',X_+(j-.5)*150,735,34,WHT if l=='V' else (50,40,80),a,'Bold',True)]
            lab+=[T(('homozygous','heterozygous','homozygous')[i],X_,845,38,SOFT,a)]
    lab+=heads(u,c,('Now we can','in the language of books'),('You have two','two editions of nearly every recipe',56),('Two versions','ALLELES  =  versions of one recipe',68,GLD),('If your two','matching: HOMOZYGOUS',66,GLD),('If they differ','different: HETEROZYGOUS',66,GLD),('In Mendel','one violet copy is enough'),('So violet','violet is DOMINANT',68,(200,160,255)),('White only','white needs both copies'),('That is called rec','white is RECESSIVE',68),('The two versions you','GENOTYPE  =  the versions you carry',62,GLD),('What we can','PHENOTYPE  =  what we can see',62,GLD),('Same violet','same look, different genotypes',60,MINT))
    return out(np.concatenate(P),[np.sin(u*.12)*.5,.2,19],ap=1.1,lab=lab)
# Idea: height is thousands of tiny nudges. Subject: beads that push a marker on a measuring post. Place: the same garden by day.
@lru_cache(None)
def _post():
    o=[mat(blocks([(0,2.9,0)],[(.9,5.8,.22)],rgb('e8d3a6'),.05),'wood'),mat(blocks([(0,.12,0)],[(1.6,.24,1.0)],rgb('8a5a36'),.05),'wood')]
    return np.concatenate(o+[mat(blocks([(-.22 if i%5 else -.12,.6+i*.2,.13)],[(.3 if i%5 else .5,.035,.03)],rgb('5a3420'),.01),'paint') for i in range(26)])
def s_many(u,d,t,c):
    P=[];lab=[];ht=c('Take height');st=c('One huge study');rg=c('Add them all');fd=c('Then add food');hl=c('So when a headline');TI=('8fb8ff','ffd38a','ff9fc0')
    if u<ht:
        for i in range(8):P.append(rooms.potted((i-3.5)*2.5,-2.2,5.2,VIO if i%4 else WHI,.95,np.sin(u+i)*.035,1.05))
        P+=[person(-1.7,'woman','ff9fc0',1.4,-3.8,1.4,v=2),person(1.7,'man','8fd0ff',1.4,-3.8,1.4,v=5)]
    elif u<st:
        for i in range(6):
            k=K(u,ht-.4,1.6);P.append(person((i-2.5)*2.9-(1-k)*13,('man','woman')[i%2],TI[i%3],1.12+.09*i,-3.8,1.,v=i,detail=1))
    elif u<rg:
        r=np.random.default_rng(6);n=170;land=st+.5+np.arange(n)*(rg-st-1.5)/n;sg=r.choice([-1,1],n);v=0.
        for i in range(n):
            f=np.clip((u-land[i]+.9)/.9,0,1);side=sg[i]
            if f<=0:continue
            v+=side*.10*ease((u-land[i]+.05)/.25);x=side*(3.9+1.5*np.sqrt(r.random()))*1.0;z=1.2+(r.random()-.5)*1.7;h=lerp(7.5,FL_+.25+.55*min(1,i/n)*r.random(),f*f);P.append(sph([x,h,z],.26,rgb('ffc04a') if side>0 else rgb('6fa8f0'),.2))
        P+=[place(_post(),(1.5,-3.8,-.4),1.25),mat(blocks([(1.5,-3.8+1.25*(4.30+.35*np.sin(v*1.3)),0.)],[(1.7,.16,.3)],rgb('d8432f'),.04),'paint'),person(-.7,'woman','9fe8c8',1.50+.09*np.sin(v*1.3),-3.8,0.,v=3,detail=0)]
        lab+=[T('nudges up',scr(4.7,0)[0],250,38,(255,205,120),A(u,c('Each one'))),T('nudges down',scr(-4.7,0)[0],250,38,SKY,A(u,c('Each one')))]
    elif u<hl:
        xs=np.linspace(-3,3,19);k=K(u,rg,1.6);sp=1+.25*K(u,fd,2)
        for i,x in enumerate(xs[1::3]):P.append(person(x*3.0,('man','woman')[i%2],TI[i%3],1.2+.085*x,-3.8,1.3,v=i,detail=1))
        hh=5.6*np.exp(-xs*xs/(2.0*sp*sp))*k+.05;P.append(mat(blocks([(x*3.3,-3.8+h/2,-3.6) for x,h in zip(xs,hh)],[(1.0,h,.7) for h in hh],rgb('5f8fd0'),.05),'paint'))
        for i,s in enumerate(('food','illness','childhood')):lab+=tag(s,(1240,1460,1710)[i],205,A(u,fd+.4+i*.5),36,color=MINT)
        lab+=[T('short',170,800,36,SOFT,k),T('tall',1750,800,36,SOFT,k)]
    else:
        n=c('There is almost')
        for i,s in enumerate(('“the gene for intelligence”','“the gene for happiness”')):
            a=A(u,hl+1.0+i*1.6);y=380+i*220;lab+=[box(W/2,y,1150,150,(240,232,214,255),a,10),T(s,W/2,y,60,(28,24,30),a,'ExtraBold',True),seg(440,y+40,1480,y-40,(230,60,70,255),12,A(u,n))]
    lab+=heads(u,c,('But people','people are not peas'),('Take height','take height'),('It is not set','not one gene'),('One huge','over 12,000 spots that nudge height',58,GLD),('Each one','each by a tiny amount'),('Add them all','add them up: a smooth range'),('Then add food','then add the rest of life'),('Traits like','POLYGENIC  =  many genes',72,GLD),('So when a','headlines to be suspicious of',58,ROSE),('There is almost','almost never just one',64,ROSE),y=90)
    return rooms.frame(P,rooms.garden(u,'day'),[.3*np.sin(u*.2),.7,19],[0,.1,0],ap=2.0,lab=lab)
def s_booklet(u,d,t,c):
    P=[dust(t)];lab=[];pw=c('Your cells have');bk=c('And they keep');eg=c('When egg');ln=c('And hers')
    if u<bk:
        z=lerp(1,1.25,K(u,pw,4));P.append(cell((0,-.1,-1.5),4.7,'ff9a8a',True,al=.36));r=np.random.default_rng(8)
        for i in range(16):
            a=i*2.39996;rr=2.2+1.4*r.random();P.append(mito((np.cos(a)*rr,np.sin(a)*rr,.4+r.random()*.6),.42+.05*np.sin(u*2+i),rot('z',a*1.7+.1*np.sin(u+i))));P.append(glow([np.cos(a)*rr,np.sin(a)*rr,1.0],.9,rgb('ffb05a'),.4*A(u,c('They turn'))))
        eye=[np.sin(u*.2)*1,.3,lerp(18.5,16.5,K(u,pw,4))]
    elif u<eg:
        k=K(u,bk,1.5);P.append(mito((0,-.1,0),2.2*lerp(.5,1,k),rot('y',np.sin(u*.4)*.25),True));eye=[0,.3,16]
        lab+=[T('37 genes, in a ring',W/2,880,48,GLD,A(u,c('It is a small ring')))]
    elif u<ln:
        k=K(u,eg+.5,2.2);P+=[memb([-1.5,.1,-.5],3.6,rgb('ffc6a0'),.5,[[2,3,4]]),memb([-1.5,0,-.3],1.1,rgb(MUM),.55,[[5,3,4]])];r=np.random.default_rng(3)
        for i in range(22):a=i*2.39996;rr=1.6+1.4*r.random();P.append(mito((-1.5+np.cos(a)*rr,np.sin(a)*rr,.4),.28,rot('z',a*2)))
        h=lerp(v3(10,1.6,.6),v3(2.3,.3,.6),k);x=np.linspace(0,4.2,40);P+=[place(shapes.mesh([(shapes.ell((0,0,0),(.55,.36,.34)),rgb('9fd0ff'),.01)],.05,.1,None,.3),h),tube(np.stack([h[0]+.45+x,h[1]+np.sin(x*2.4-u*9)*.28*x/4,np.full(40,h[2])],1),.06,rgb('9fd0ff'),.2)]
        lab+=[T('egg: brings the power stations',scr(-1.5,0)[0],885,40,PINK,A(u,c('When egg')+1)),T('sperm',min(1780,scr(h[0]+1,0)[0]),scr(0,h[1]+1.3)[1],40,SKY,A(u,eg+.3))];eye=[0,.2,18.5]
    else:
        for i in range(6):
            k=K(u,ln-.3+i*.55,.8)
            if k>0:P.append(person(7.0-i*2.75,'woman',('ff9fc0','ffd38a','8fb8ff','9fe8c8','c9a8ff','ffb98a')[i],1.3*lerp(.7,1,k),-3.8,1.-i*.55,skin='light',hair=('brown','dark','grey','brown','grey','dark')[i],style=('long','bob','bun','tail','bun','long')[i],fit=('jumper','shirt','dress','dress','dress','dress')[i],pose=('talk','rest','clasp','hip','clasp','rest')[i],turn=(-.25,.2,.2,-.1,.25,.2)[i]));P.append(glow([7.0-i*2.75,-.85,1.6-i*.55],.7,GOLD,.9*k))
        P.append(tube(line3((7.0,-.85,1.9),(7.0-5*2.75,-.85,-.85),40)[:max(2,int(40*K(u,ln,3.2)))],.05,GOLD,.9));lab+=[T('you',scr(7,0)[0],215,40,GLD,A(u,ln)),T('mother',scr(4.0,0)[0],240,36,SOFT,A(u,ln+.7)),T('her mother…',scr(1.1,0)[0],265,36,SOFT,A(u,ln+1.4))];eye=[0,.2,18.5]
    lab+=heads(u,c,('Remember the','the small extra booklet'),('Your cells','MITOCHONDRIA  =  power stations',66,GLD),('They turn','food into usable energy'),('And they keep','a tiny book of their own'),('When egg','whose booklet does a baby get?'),('So this booklet','almost always, your mother’s',62,PINK),('And hers','and hers from her mother'),('It is a thread','a thread through the women of your family',52,MINT))
    if u>=ln:return rooms.frame(P,rooms.study(u,'day','8a6a7a','4a3a5a'),eye,ap=2.2,lab=lab)
    return out(np.concatenate(P),eye,ap=1.3,lab=lab,bg=WARM)
@lru_cache(None)
def cob(speck):
    """maize cob: rounded kernels in rows, some speckled"""
    r=np.random.default_rng(14);o=[];K_=[]
    for i in range(17):
        x=(i-8)*.5;R=1.15*np.sqrt(max(.05,1-(abs(x)/4.7)**3))
        for j in range(13):
            a=j/13*2*np.pi+(i%2)*.24;K_.append((x,R*np.cos(a),R*np.sin(a)))
    K_=np.array(K_);c_=np.where(r.random(len(K_))[:,None]<.22,rgb('7a2f6a'),rgb('f0c25a'))*(.85+.3*r.random((len(K_),1)))
    o.append(sph(K_,.3,c_,.12))
    if speck:
        m=c_[:,2]<rgb('7a2f6a')[2]*.9;q=np.repeat(K_[m],6,0);n=q*[0,1,1];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-6;d=n+r.normal(0,.55,n.shape);d/=np.linalg.norm(d,axis=1,keepdims=True);o.append(sph(q+d*.25,.085,rgb('7a1f5a'),.1))
    return np.concatenate(o)
def s_jumping(u,d,t,c):
    P=[];lab=[];jp=c('Pieces of DNA');yr=c('For years');fo=c('Then others');nb=c('In nineteen eighty');hf=c('Today we know')
    if u<jp:
        k=K(u,c('She looked'),1.8);P+=[rooms.stand(2.6,-1.25,-.2,1.6),person(-6.6,'woman','ffd9a0',1.45,-3.8,1.,skin='fair',hair='dark',style='bob',fit='coat',pose='talk',turn=.3),place(cob(True),(2.6,.55,.2),lerp(.8,1.15,k),rot('z',.12)@rot('x',u*.35))]
        lab+=[L('Barbara McClintock',220,c('In the nineteen forties'),u,42,GLD,scr(-6.4,0)[0])]
    elif u<yr:
        v=u-jp;ph=(v%3.4)/3.4;spots=(.18,.49,.85,.3);i=int(v/3.4)%4;a,b=spots[i],spots[(i+1)%4];path=gline(0,-1.0,-13,13,.2);k=ease((ph-.35)/.45);xa,xb=lerp(-13,13,a),lerp(-13,13,b)
        off=k>.98 or k<.02;x=xa if k<.02 else xb;gn=(.38,.6);gx=lerp(-13,13,.49);on=not(off and abs(x-gx)<3.0)
        P.append(duplex(path,.6,0,hl=[(gn[0],gn[1],GOLD if on else rgb('5a607a'),.5 if on else .34)]));
        q=lerp(v3(xa,-1,0),v3(xb,-1,0),k)+v3(0,np.sin(k*np.pi)*3.6,1.0*np.sin(k*np.pi));P.append(xf(helixH(3.0,0,.1,r=.64,spin=u,hl=[(0,1,MARK,.9)]),rot('z',np.sin(k*np.pi*2)*.5),q));P.append(glow(q,2.0,MARK,.35))
        lab+=[T('gene on' if on else 'gene off',scr(gx,0)[0],780,46,GLD if on else SOFT,1)]
    elif u<nb:
        P.append(place(cob(True),(-6.4,-.05,0),.5,rot('z',.12)@rot('x',u*.3)))
        P+=[rooms.stand(x,-1.0,0,1.25) for x in (-6.4,-1.4,3.2)]
        k1,k2,k3=(K(u,fo+x,.8) for x in (.8,1.7,2.6))
        if k1>0:
            for i in range(5):P.append(place(_cap_('6fd08a'),(-2.2+(i%3)*.95,.75-(i//2)*.75,0),.5*k1,rot('z',i*1.1+u*.2)))
        if k2>0:P.append(fly((3.2,.35,0),.85*k2,u))
        if k3>0:P.append(person(7.4,'man','8fb8ff',1.35*k3+.01,-3.8,detail=0))
        for x,s,k in ((-6.4,'maize',1),(-1.0,'bacteria',k1),(3.2,'flies',k2),(7.4,'us',k3)):lab.append(T(s,scr(x,0)[0],870,42,SOFT,k))
    elif u<hf:
        P+=[person(-4.4,'woman','ffd9a0',1.45,-3.8,1.,skin='fair',hair='grey',style='bob',fit='shirt',pose='clasp',turn=.2)];a=np.linspace(0,2*np.pi,50);k=K(u,nb,1.2);P+=[cap([3.8,.0,-.12],[3.8,.0,.12],1.9*k+.01,rgb('e8b33a'),.15),tube(np.stack([3.8+1.75*np.cos(a),1.75*np.sin(a),np.full(50,1.5)],1),.09,rgb('ffe08a'),.4)]
        X,Y=scr(3.8,0,1.6);lab+=[T('1983',X,Y,96,(86,56,10),k,'ExtraBold',True),T('Nobel Prize, unshared',X,790,44,GLD,k),T('Barbara McClintock',scr(-4.4,0)[0],200,42,GLD,1)]
    else:
        k=K(u,hf+.6,2.0);n=22;br=A(u,c('Almost all of them'))
        for r_ in range(5):
            y=2.3-r_*1.35;h=[]
            for j in range(6):
                x0=((j*.166+r_*.071)%1);h.append((x0,x0+.078,MARK if not (br>.5 and not(r_==2 and j==3)) else rgb('8a7a98'),.6*k*(1-.35*br if not(r_==2 and j==3) else 1)))
            P.append(duplex(gline(u*.5+r_,y,-12,12),.36,0,hl=h,dim=.85))
    lab+=heads(u,c,('One more','one more surprise'),('Some paragraphs','some paragraphs can move',62),('In the nineteen forties','the 1940s: maize'),('She looked','odd speckles, over many generations'),('Her conclusion','a startling conclusion'),('Pieces of DNA','JUMPING GENES',88,(255,150,225)),('For years','an idea few knew what to do with'),('Then others','…then found nearly everywhere'),('In nineteen eighty',''),('Today we know','nearly half of your DNA',68,(255,150,225)),('Almost all of them','almost all: old, broken copies'))
    e=[np.sin(u*.1)*.7,.4,19]
    if u<jp or yr<=u<nb:return rooms.frame(P,rooms.garden(u,'dawn'),e,ap=2.0,lab=lab)
    if nb<=u<hf:return rooms.frame(P,rooms.study(u,'day','7a5a4a','4a3a5a'),e,ap=2.2,lab=lab)
    return out(np.concatenate(P+[dust(t)]),e,ap=1.2,lab=lab)
def _cap_(col):
    import kit;return kit._cap(col)
@lru_cache(None)
def _flybody():
    q=rgb('8a6a4a');return shapes.mesh([(shapes.ell((0,.75,0),(.32,.3,.3)),rgb('b04a3a'),.02),(shapes.ell((0,.2,0),(.42,.45,.4)),q,.12),(shapes.ell((0,-.65,0),(.42,.72,.4)),q*.8,.12)]+[(shapes.cone((sx*.25,.2-.25*j,0),(sx*1.0,.45-.55*j,.1),.05,.03),q*.6,.03) for sx in (-1,1) for j in range(3)],.045,.06,None,.25)
def fly(pos,s,u):
    o=[_flybody()];x=np.linspace(0,1,12);y=np.linspace(-1,1,9)
    for sx in (-1,1):
        X,Y=np.meshgrid(x,y);w=.36*np.sin(np.pi*np.clip(X*.95+.03,0,1))**.7;Z=np.full_like(X,.32)+.04*np.sin(u*30)*X;o.append(surf(np.stack([sx*(.12+X*1.15+.0*Y)-sx*.0,.15-X*1.0+Y*w,Z],-1),rgb('cfe2f5'),.25,.4))
    return place(np.concatenate(o),pos,s)
def s_recap(u,d,t,c):
    P=[dust(t)];lab=[];n=c('Now a made-up');v=c('But there are a few')
    if u<n:
        P.append(duplex(line3((9.4,-3.6,-1),(9.4,4.0,-1)),.85,u*.5))
        lab=glossary(u,[(c('A mutation is'),'mutation','a change in the text'),(c('A variant is'),'variant','a different spelling'),(c('Mitosis is'),'mitosis','careful copying'),(c('Meiosis is'),'meiosis','shuffling, for eggs and sperm'),(c('Alleles are'),'alleles','versions of the same recipe'),(c('Polygenic means'),'polygenic','many genes, each a small say')],190,112)
    elif u<v:lab=news(u,n,'Scientists discover the gene for being late',270)+decode(u,[(c('The gene for should'),'“the gene for…”','an alarm bell'),(c('More likely'),'more likely','a variant, slightly more common'),(c('And your alarm'),'other causes','your alarm clock matters more')],510)
    else:
        ms=c('A child with');bn=c('Bones that');q=c('So could')
        if u<ms+.3:P+=[duplex(line3((-13,0,0),(13,0,0)),1.5,u*.5,hl=[(.485,.515,rgb('ff4a5a'),.9*A(u,v+1))]),glow([0,0,1.5],1.6,rgb('ff4a5a'),.8*A(u,v+1,.6,ms))]
        k=A(u,ms);w=.18*np.sin(u*2)
        if k>0:
            P.append(muscle((-5.7,.1,0),1.0*k,1.5,rot('z',.45)@rot('x',w)))
        k=A(u,bn)
        if k>0:P.append(place(bone(),(5,-.1,0),1.05*k,rot('z',.5)))
        if u>q:P+=[rooms.rug(-2.6,2.6,.5,3.4,-3.72),person(0,'man','ffe08a',1.5,-3.7,.5),glow([0,0,-3],4.5,GOLD,.22*A(u,q))]
        lab=[T('enormous muscles',scr(-5.7,0)[0],845,42,ROSE,A(u,ms)),T('hard-to-break bones',scr(5,0)[0],845,42,SOFT,A(u,bn))]+heads(u,c,('But there are a few','a few dramatic, single typos'),('A child with',''),('So could','could a typo give you superpowers?',62,GLD),('Next time','NEXT: SUPERPOWERS AND BROKEN WORDS',68,LILAC))
    return out(np.concatenate(P),[0,.2,19],ap=1.2,lab=lab)
S=dict(open=s_open,typos=s_typos,variants=s_variants,repair=s_repair,mitosis=s_mitosis,meiosis=s_meiosis,germline=s_germline,mendel=s_mendel,alleles=s_alleles,many=s_many,booklet=s_booklet,jumping=s_jumping,recap=s_recap)
if __name__=='__main__':main(S)
