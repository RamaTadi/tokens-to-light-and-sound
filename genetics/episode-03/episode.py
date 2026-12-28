"""Episode 3: the reader (transcription, splicing, the genetic code, translation, folding, enzymes)."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','common'))
from kit import *
import rooms,sets
from mini import torus,lathe,blocks
NTS={(l,f):nt_simple(l,f,0) for l in 'ATCGU' for f in (0,1)}
EX=[rgb(h) for h in ('3fe0c8','ffd25e','ff7ac0','7ab8ff')];EXT=[(90,240,215),(255,214,110),(255,150,200),(150,200,255)]
@lru_cache(None)
def page():
    """a loose photocopied sheet"""
    r=np.random.default_rng(2);x=np.linspace(-1.1,1.1,16);y=np.linspace(-1.5,1.5,16);X,Y=np.meshgrid(x,y);Z=.12*np.sin(X*1.6+Y*.8);o=[surf(np.stack([X,Y,Z],-1),rgb('d6fff6'),.1,.05)]
    for i in range(11):
        p=-.9;yy=1.25-i*.25
        while p<.85:
            q=min(p+.07+r.random()*.13,.9);f=lambda v_:[v_,yy,.12*np.sin(v_*1.6+yy*.8)+.035];o.append(cap(f(p),f(q),.03,BASE['AUCG'[r.integers(4)]]*.8,.15));p=q+.1
    return np.concatenate(o)
# Idea: the book stays in, a copy goes out. Subject: the master book on its lectern, then one page landing in the kitchen.
def s_open(u,d,t,c):
    lib=c('But the master');kt=c('And the kitchen');ask=c('If you had');cp=c('You would photocopy');go=c('That is exactly');fol=c('Today we');ph=K(u,cp,1.6);P=[]
    if u<kt or ask<=u<go+2.2:
        room,light=sets.library(u,False,False);P=[room];g=K(u,go,2.4);k=K(u,lib,1.6)*(1-K(u,ask,1.2))
        P+=[rooms.stand(0,-1.25,1.5,1.25,-4.0),place(open_book(hl=(1,3,8)),(0,.35,1.6),.92,rot('x',-.10)@rot('y',.06*np.sin(u*.4)))]
        if k>0:
            a=np.linspace(0,1,44);q=np.stack([-2.6+5.2*a,-.1-1.5*np.sin(a*np.pi)*.55,np.full(44,3.0)],1)[:max(2,int(44*k))];P.append(sph(q[::2],.13,rgb('d8b45a'),.12));P.append(tube(q,.05,rgb('d8b45a'),.1))
        if ph>0:q=lerp(v3(1.1,.4,3.),v3(4.6,.7,3.6),ph)+v3(6*g**1.6,g*1.6,0);P+=[glow(q,2.0,MRNA,.30*ph),place(page(),q,.62*ph+.001,rot('y',np.sin(u*1.4)*.3)@rot('z',.1*np.sin(u)))]
        P+=[lamp((-4,3.,6),rgb('ffc58a')*1.6,9.),lamp((4,3.,6),rgb('ffc58a')*1.2,9.)];eye=[np.sin(u*.15)*1.1,.7,lerp(17,14.5,min(1,u/ask))];tg=[0,.3,0]
    else:
        room,light=rooms.kitchen_room(u);P=[room,rooms.table(-1.2,8.6,-1.35,1.4,'8a5a36',2.4)];eye=[np.sin(u*.15)*.8,.6,18.5];tg=[0,.2,0]
        P+=[mat(place(lathe([(0,0),(.4,.02),(.95,.10),(1.0,.15),(.6,.10),(0,.09)],rgb('efe2c4')*.9,(0,0,0),40,gloss=.7),(4.6,-1.34,1.5),1.25),'paint')]
        if u>=go:
            g=K(u,fol-.6,2.2);q=lerp(v3(-9,4,4),v3(1.5,.15,1.9),g)+v3(0,np.sin(g*np.pi)*.8,0);P+=[glow(q,1.8,MRNA,.22),place(page(),q,.72,rot('y',.25*(1-g)+.12)@rot('x',-.2*g)@rot('z',(1-g)*.3*np.sin(u*2)))]
            f=K(u,fol+1.8,1.6)
            if f>0:P.append(protein(1,(4.6,-.45,1.5),u*.5,None,.8*f))
    lab=heads(u,c,('Somewhere in','an order comes in'),('The recipe is','the recipe: one page of the master book'),('But the master','the book never leaves the library'),('And the kitchen','proteins are made outside'),('If you had','so… what would you do?'),('You would photocopy','photocopy the page',68,MINT),('That is exactly','the copy goes out, the book stays',58,MINT),('Today we','THE READER',100))+[L('Episode 3',215,fol+.6,u,44,SOFT)]
    return rooms.frame(P,(np.zeros((0,13),np.float32),light),eye,tg,ap=2.,bloom=.2,lab=lab)
TSEQ='GCATGCCGTAAGCTTGACGA'
def s_copyout(u,d,t,c):
    P=[dust(t)];n=len(TSEQ);xs=(np.arange(n)-(n-1)/2)*1.05;t0=c('It settles');t1=c('Behind the reader')
    s0=K(u,t0-.3,1.6);px=lerp(-8.3,8.7,np.clip((u-t0-1.6)/(t1+1.5-t0-1.6),0,1));gone=K(u,t1+2,2)
    opened=lambda x:ease((2.9-abs(x-px))/1.1)*s0*(1-gone);top=[];bot=[];m=[]
    start=1
    for i,l in enumerate(TSEQ):
        x=xs[i];o=opened(x);g=lerp(1.45,2.75,o);P+=[xf(NTS[l,1],I3,(x,g+.3,0)),xf(NTS[PAIR[l],0],I3,(x,-g+.3,0))];top.append([x,g+.3,0]);bot.append([x,-g+.3,0])
        if i>=start and x<px+.2 and s0>=1:
            r='U' if l=='T' else l;pe=max(ease((px-1.7-x)/2.2),gone);k=ease((px+.2-x)/.8);y=lerp(-g+.3+2.9,-3.55,pe);z=lerp(0,2.2,pe)
            p=np.array([x+(1-k)*1.0-pe*.0,y-gone*.2,z+(1-k)*2.5]);w=NTS[r,1]
            if pe>.5:w=NTS[r,0]
            P.append(xf(w,rot('x',(-1 if pe<=.5 else 1)*np.pi*min(pe,1-pe)*.9),p));m.append(p)
    for q in (top,bot):q=np.array(q);P.append(cap(q[:-1],q[1:],.13,BACK,.15))
    if len(m)>1:q=np.array(m);P.append(cap(q[:-1],q[1:],.16,MRNA,.5))
    if gone<1:P+=[memb([px,.3,-.2],3.0*max(s0,.02),rgb('b48cff'),.45*(1-gone),[[3,3,3]]),glow([px,.3,-1],4,rgb('a060ff'),.25*s0*(1-gone))]
    sw=A(u,c('Wherever you'),.5,c('Copying a'))
    if sw>0:
        for i,l in enumerate(TSEQ):
            if l=='T' and i>0 and xs[i]<px-4.2:P.append(glow([xs[i],-3.0,2.6],.9,BASE['U'],.8*sw*(.7+.3*np.sin(u*5))))
    lab=heads(u,c,('First, the reader','the reader'),('It settles','it opens the two strands'),('Then it moves','and builds its partner'),('The copy is not','not DNA…'),('It is a close','RNA: a close cousin',72,MINT),('RNA has one','one strand, not two'),('And it uses','four letters, one swap'),('Wherever you','T in DNA becomes U in RNA',62,(215,150,255)),('So A, T, G','A T G  becomes  A U G',66),('Copying a','copying a gene into RNA'),('Transcription','TRANSCRIPTION',88,GLD),('It means','“writing across”',62,GLD),('Behind the','the master book is untouched',58,MINT))
    lab+=tag('the book: DNA',250,215,A(u,t0+1),32,color=SKY)+tag('the copy: RNA',250,905,A(u,c('The copy is not'),.6,c('Copying a')),32,color=MINT)
    return out(np.concatenate(P),[np.sin(u*.1)*1.2,.4,20],ap=1.4,lab=lab)
def msg(x0,x1,y,z,k,cut,t,lens=(2.4,3.0,1.8,2.6),keep=(0,1,2,3),em=.3):
    """a message with coloured exons; k joins them, cut lets the introns float off"""
    o=[];cen=[];tot=sum(lens);n=len(lens);gap=((x1-x0)-tot)/(n-1);xa=x0;xb=-(tot)/2+(x0+x1)/2
    seg_=[]
    for i,l in enumerate(lens):seg_.append((lerp(xa,xb,k),lerp(xa+l,xb+l,k)));xa+=l+gap;xb+=l
    for i,(a,b) in enumerate(seg_):o.append(cap([a+.3,y,z],[b-.3,y,z],.42,EX[i],em));cen.append((a+b)/2)
    for i in range(n-1):
        a=seg_[i][1]-.05;b=seg_[i+1][0]+.05;f=np.linspace(0,1,46);h=lerp(.45,2.3,max(k,cut*.0));w=max(b-a,.02)
        loop=np.stack([(a+b)/2+(f-.5)*w+np.sin(f*2*np.pi)*-.75*k,y+np.sin(f*np.pi)**.8*h+np.sin(f*20)*.07,np.full(46,z)],1);loop+=v3((i-1)*2.2*cut,cut*7,cut*2)
        o.append(tube(loop,.13,rgb('9a94b8'),.12))
    return np.concatenate(o),cen
def s_splice(u,d,t,c):
    P=[dust(t)];lab=[];sn=c('It snips');k=K(u,sn+.6,2.2);cut=K(u,sn+2.6,2.4);mi=c('Do not be too');sw=c('The switch that')
    e0=c('The useful paragraphs are called');i0=c('The adverts are')
    if u<mi:
        M,cen=msg(-10,10,-.4,0,k,cut,t);P.append(M);g=K(u,c('So the cell'),1.2)
        if g>0 and cut<1:
            for i,x in enumerate((-5.5,.9,6.1)):
                xx=lerp(x,(-2.5,.5,2.3)[i],k)+(-.4);P.append(scissors((xx+cut*0,-2.35-(1-g)*5-cut*5,1.0),0,.12+.3*abs(np.sin((u-sn)*5)) if u>sn-.5 else .4,.9))
        for i,x in enumerate(cen):
            X,Y=scr(x,-.4,0,18);lab+=[T(f'exon {i+1}',X,Y+75,34,EXT[i],A(u,e0+.2*i,.5,sn))]
        for i in range(3):
            X,Y=scr((-5.9,.5,5.7)[i],-.4,0,18);lab+=[T('intron',X,Y-100,34,(190,184,220),A(u,i0+.2*i,.5,sn))]
        if u>c('Messenger RNA'):P.append(glow([0,-.4,-1],6,MRNA,.18*A(u,c('Messenger RNA'))))
    else:
        s=A(u,c('Some of them hide'));P.append(helixH(24,-.4,0,r=.75,spin=0,hl=[(.06,.14,EX[0],.3),(.14,.42,rgb('9a94b8'),.25),(.42,.5,EX[1],.3),(.26,.32,rgb('7cf05a'),1.0*s+.001),(.68,.94,GOLD,.45*A(u,sw)+.001)]))
        P.append(glow([-5.0,-.4,.3],1.9,rgb('7cf05a'),.6*s))
        if u>sw:
            a=A(u,sw+1.2);f=np.linspace(0,1,40)[:,None];q=lerp(v3(-5,.6,0),v3(3.8,.6,0),f)+np.sin(f*np.pi)*v3(0,2.3,0);P.append(tube(q[:max(2,int(40*a))],.07,rgb('7cf05a'),.8))
        X=scr(-5.0,0,0,18)[0];lab+=[T('a switch inside an intron',X,745,38,MINT,s),T('the milk-digesting gene',scr(3.75,0,0,18)[0],745,38,GLD,A(u,sw+.6)),T('the gene next door',X,800,32,SOFT,A(u,sw+.6))]
    lab+=heads(u,c,('But this first','a rough draft'),('In our recipes','paragraphs… and long interruptions'),('A bit like','like a magazine full of adverts'),('The useful paragraphs are called','EXONS  =  paragraphs we keep',66,GLD),('The adverts are','INTRONS  =  the adverts',66,LILAC),('So the cell','out come the scissors'),('It snips','cut the adverts, join the paragraphs'),('This is called splicing','SPLICING',88,GLD),('Messenger RNA','messenger RNA  (mRNA)',80,MINT),('It carries','the message for the kitchen'),('Do not be too','don’t be too rude about adverts'),('Some of them hide','some hide switches',62,MINT),('The switch that','a milk switch, in the recipe next door',56,MINT))
    return out(np.concatenate(P),[0,0,18],ap=1.3,lab=lab)
def s_choices(u,d,t,c):
    P=[dust(t)];lab=[];L_=(2.3,2.3,2.3,2.3);r1=c('In one cell');r2=c('In another cell');pr=c('Two different messages');end=c('So twenty thousand')
    if u<end:
        for i in range(4):
            x=(i-1.5)*3.3;P+=[cap([x-.75,3.0,0],[x+.75,3.0,0],.42,EX[i],.3)]+([tube(np.stack([np.linspace(x+1.1,x+2.2,14),3.0+.25*np.sin(np.linspace(0,np.pi,14)),np.zeros(14)],1),.1,rgb('9a94b8'),.1)] if i<3 else [])
            X,Y=scr(x,3.0,.4);lab.append(T(str(i+1),X,Y,44,(20,24,40),1,'ExtraBold',True))
        for y,t0,keep,j in ((.2,r1,(0,1,3),1),(-2.5,r2,(0,2,3),4)):
            for m,i in enumerate(keep):
                k=K(u,t0+.6+.7*m,1.0)
                if k>0:
                    p=lerp(v3((i-1.5)*3.3,3.0,0),v3(-6.3+m*2.25,y,0),k)+v3(0,0,np.sin(k*np.pi)*1.5);P.append(cap(p-[.75,0,0],p+[.75,0,0],.42,EX[i],.3));X,Y=scr(p[0],p[1],p[2]+.4);lab.append(T(str(i+1),X,Y,44,(20,24,40),A(k,.45,.3),'ExtraBold',True))
            a=K(u,pr+(.8 if j==1 else 1.6),1.2)
            if a>0:P.append(protein(j,(6.6,y-.1,0),u*.5,AMINO[j],.95*a));lab.append(seg(1010,scr(0,y)[1],1340,scr(0,y)[1],(230,238,255,255),6,A(u,pr+.3),head=26))
            lab.append(T('one cell' if j==1 else 'another cell',scr(-9.6,0)[0],scr(0,y)[1],34,SOFT,A(u,t0)))
    else:
        for i in range(60):
            a=i*2.39996;r=1.05*np.sqrt(i+.5);k=K(u,end+i*.05,.8)
            if k>0:P.append(protein(i%8,(np.cos(a)*r*1.25,np.sin(a)*r*.62-.4,-2),u*.4+i,AMINO[i%10],.42*k))
    lab+=heads(u,c,('Splicing hides','a clever trick'),('The cell does','which paragraphs to join?'),('Say a recipe','a recipe with four paragraphs'),('In one cell','one cell keeps 1, 2, 4'),('In another cell','another keeps 1, 3, 4'),('Two different','one gene, two proteins',68),('This is called','ALTERNATIVE SPLICING',80,GLD),('Nearly all','about 95% of our multi-piece genes do it',52),('So twenty','20,000 recipes, many more dishes',62,GLD),y=80)
    return out(np.concatenate(P),[0,0,19],ap=1.2,lab=lab)
SZ=[.42,.55,.5,.62,.38,.58,.48,.66,.44,.52,.6,.4,.56,.47,.64,.43,.53,.59,.45,.5]
def abead(p,i,s=1.):
    """one of twenty distinguishable beads"""
    q=AMINO[i%10];p=np.array(p,float);o=[sph(p,SZ[i]*s,q*(1 if i<10 else .7),.22)]
    r=np.random.default_rng(i);d=fib(6)[r.permutation(6)][:1+i%4];o.append(sph(p+d*SZ[i]*s*.95,.2*s,q*.6+.25,.2));return np.concatenate(o)
def s_amino(u,d,t,c):
    P=[];lab=[];b0=c('What is the kitchen');g0=c('Those beads');f0=c('Many of them')
    if u<b0:
        k=u/b0;P+=[dust(t),place(nucleus(),(-6.5,0,-3),3.2,rot('y',.5+u*.03))];s=np.linspace(0,1,70);hd=lerp(-7,9,k);x=hd-7*(1-s);P.append(mrna(np.stack([x,.3+np.sin(x*.8+u)*.35,.9+np.cos(x*.7)*.3],1),.15,.5));P.append(glow([hd,.3,1],1.6,MRNA,.4))
        eye=[lerp(-1,3,k),.5,17]
    elif u<f0:
        P.append(dust(t));k=K(u,g0,1.2)
        ln=np.stack([(np.arange(20)-9.5)*1.0,np.sin(np.arange(20)*.7+u)*.5,np.zeros(20)],1);gr=np.array([((i%7)-3+(.5 if i//7==2 else 0),0,0) for i in range(20)])*2.7;gr[:,1]=[1.9,-.35,-2.6][0];gr[:,1]=np.array([[1.9,-.35,-2.6][i//7] for i in range(20)])
        pt=lerp(ln,gr,k)
        if k<1:P.append(cap(pt[:-1],pt[1:],.12*(1-k)+.001,BACK,.05))
        hl=None
        if u>c('Some are big'):hl=lambda i:SZ[i]>.55
        if u>c('Some love'):hl=lambda i:i%3==0
        if u>c('Some carry'):hl=lambda i:i in(4,9,13)
        for i in range(20):
            on=hl(i) if hl else False;P.append(abead(pt[i],i,1.12+(.22 if on else 0)))
            if on:P.append(glow(pt[i],1.25,(rgb('ffe08a') if u<c('Some love') else rgb('4fb8ff') if u<c('Some carry') else rgb('ff5a5a')),.45))
        eye=[np.sin(u*.2)*1,.2,18.5]
    else:
        room=rooms.kitchen_room(u);P+=[rooms.table(-9.4,9.4,-1.45,2.,'8a5a36',4.2)];b=c('When you digest');k=K(u,b+2.2,1.8);m=K(u,b+4.6,2.4);r=np.random.default_rng(7);n=20
        FX=v3(-6,0,6);A0=np.array([[FX[i%3],.2,.2] for i in range(n)])+(r.random((n,3))-.5)*[1.7,.8,.5];sc=(r.random((n,3))-.5)*[17,7,3];o_=r.permutation(n);ln=np.stack([(o_-9.5)*.78,np.sin(o_*.9)*.8,np.cos(o_*.9)*.8],1)
        pt=lerp(lerp(A0,sc,k),ln,m)
        for j,q in enumerate(('beans','fish','egg')):
            g=K(u,f0+.2+.35*j,.7)*(1-K(u,b+2.0+.15*j,.9))
            if g>0:P.append(place(food(q),(FX[j],.2,0),1.55*g,rot('y',.35*np.sin(u*.8+j))@rot('x',-.15)))
        for i in range(n):P.append(abead(pt[i],i,.95*K(u,b+1.9+.15*(i%3),.6)+.001))
        if m>.8:q=pt[np.argsort(o_)];P.append(cap(q[:-1],q[1:],.12,BACK,.05))
        for i,s in enumerate(('beans','fish','egg')):lab+=tag(s,(465,960,1455)[i],800,A(u,f0+.5+i*.35,.4,b+2.0),40)
        eye=[np.sin(u*.2)*1,.2,18.5]
    lab+=heads(u,c,('Now the message','out through a pore, to the kitchen'),('What is the','what does the kitchen build with?'),('Remember that','a chain of small beads'),('Those beads','AMINO ACIDS  =  the beads',76,GLD),('There are twenty','20 standard kinds',68),('Some are big','big and small'),('Some love','some love water, some hide from it',56,SKY),('Some carry','some carry a tiny charge',58,ROSE),('Many of them','many come from your food'),('When you digest','old beads, new order',62,MINT))
    if u>=f0:return rooms.frame(P,room,[np.sin(u*.2)*.8,1.1,18.5],[0,.1,0],ap=2.4,lab=lab)
    return out(np.concatenate(P),eye,ap=1.6,lab=lab,bg=TEAL)
def s_codon(u,d,t,c):
    P=[dust(t)];lab=[];one=c('One letter each');two=c('Two letters at');three=c('But three at');tab=c('Most codons')
    if u<one:
        for i,l in enumerate('AUCG'):P+=[sph([-6.4+(i%2)*2,1.2-(i//2)*2.2,0],.8,BASE[l]*.8,.2),glyph([-6.4+(i%2)*2,1.2-(i//2)*2.2,.9],.75,l)]
        for i in range(20):P.append(abead((2.2+(i%5)*1.75,2.6-(i//5)*1.75,0),i,.95))
        lab+=[T('4 letters',scr(-5.4,0)[0],800,50,WHT,A(u,c('The message has'))),T('20 beads',scr(5.7,0)[0],850,50,WHT,A(u,c('The kitchen has')))]
        lab.append(seg(780,540,960,540,(230,238,255,255),7,A(u,c('How do four')),dash=14,head=30))
    elif u<tab:
        k=1 if u<two else 2 if u<three else 3;tk=(one,two,three)[k-1]
        for j in range(k):
            x=(j-(k-1)/2)*3.0-3.4
            for i in range(4):
                sp=((u*(1.1+j*.35)+i)%4)-1.5;y=sp*1.9;f=float(np.clip(2.2-abs(y),0,1));P+=[sph([x,y,-abs(y)*.4],.72*f+.01,BASE['AUCG'[i]]*.8,.2),glyph([x,y,.8-abs(y)*.4],.66*f+.01,'AUCG'[i])]
        n=4**k;ok=n>=20;lab+=[T(' × '.join(['4']*k) if k>1 else '',1370,420,70,SOFT,A(u,tk+.3)),T(str(n),1370,580,190,MINT if ok else ROSE,A(u,tk+.8),'ExtraBold'),T('enough for 20' if ok else 'not enough for 20',1370,730,48,MINT if ok else ROSE,A(u,tk+1.4))]
    else:
        for r in range(4):
            for q in range(16):
                a_='UCAG'[r]+'UCAG'[q//4]+'UCAG'[q%4];aa=CODE[a_];x=135+q*110;y=290+r*150;col=(40,52,104,255);tc=WHT;li=None
                if aa=='*' and u>c('Three of them'):col=(190,52,70,255)
                if a_=='AUG' and u>c('And A, U, G'):col=(40,150,96,255)
                if aa=='L' and u>c('Several words'):col=(196,150,36,255)
                al=A(u,tab+.03*q+.08*r);lab+=[box(x,y,102,128,col,al,14),T(a_,x,y-22,36,tc,al),T('stop' if aa=='*' else 'start' if a_=='AUG' else '•',x,y+30,26 if aa=='*' or a_=='AUG' else 40,SOFT if aa=='*' or a_=='AUG' else tuple(int(255*v**(1/1.6)) for v in AMINO['FLSYCWPHQRIMTNKVADEG'.index(aa)%10]),al)]
    lab+=heads(u,c,('So here is','the translation problem'),('How do four','4 letters, 20 beads?',64),('One letter each','one letter at a time'),('Two letters at','two at a time'),('But three at','three at a time'),('So the message is','CODON  =  a three-letter word',76,GLD),('Most codons','most codons name one bead'),('Three of them','three mean stop',62,ROSE),('And A, U, G','AUG  =  start, and a bead too',62,MINT),('Several words','six different words, same bead (leucine)',54,GLD),('Remember that','remember this for the typos',54,GLD))
    return out(np.concatenate(P),[np.sin(u*.15)*.6,0,19],ap=1.0,lab=lab)
def tube_glass(x,y,z,liquid,em=.2):
    a=np.linspace(0,2*np.pi,20);rim=np.stack([x+np.cos(a)*.27,np.full(20,y+1.25),z+np.sin(a)*.27],1)
    return np.concatenate([cap([x,y-.75,z],[x,y+.1,z],.275,liquid,em),cap([x,y+.1,z],[x,y+1.0,z],.265,rgb('9fb4d0'),.05),tube(rim,.06,rgb('e8f1ff'),.2)])
def s_nirenberg(u,d,t,c):
    P=[];lab=[];idea=c('Make a nonsense');tubes=c('There are twenty');hit=c('At about three');nm=c('The bead is called');dic=c('By nineteen')
    P+=[rooms.table(-3.6,8.8,-2.85,.2,'8a5a36',3.4)]
    if u<tubes:P+=[person(-8.7,'man','8fd0ff',1.4,-3.8,1.,skin='fair',hair='dark',style='short',fit='jacket',pose='talk',turn=.25)]
    P+=[person(-6.1,'man','ffd38a',1.4,-3.8,1.,skin='fair',hair='brown',style='side',fit='coat',pose='point' if idea<u<tubes or u>hit else 'hold',turn=.4)]
    if u>=idea and u<tubes:
        k=K(u,idea,1.0);n=16;dr=K(u,c('Drop it'),2.2);x=(np.arange(n)-7.5)*.72;ln=np.stack([x+2.8,np.full(n,1.8)+np.sin(x+u)*.2,np.zeros(n)],1);inn=np.stack([np.full(n,2.8),np.linspace(1.0,-1.6,n),np.zeros(n)],1);q=lerp(ln,inn,dr)
        P.append(tube(q,.12,MRNA,.4))
        for p in q[:max(1,int(n*k))]:P+=[sph(p+[0,-.0,.1],.3*(1-.5*dr),BASE['U']*.8,.25),glyph(p+[0,0,.5],.32*(1-.5*dr),'U')]
        P.append(place(tube_glass(0,0,0,rgb('c8b27a'),.15),(2.8,-1.75,0),1.7))
    if u>=tubes:
        k=np.clip((u-tubes-.6)/(hit-tubes-.2),0,1);cur=int(k*20)
        for i in range(20):
            x=-1.9+(i%10)*1.0;z=.45-(i//10)*1.5;y=-2.1+(i//10)*.25;on=i==3 and u>c('At about three',4.2);P.append(tube_glass(x,y,z,rgb('ffe26a') if on else rgb('6f86b8') if (i*7+18)%20<cur else rgb('48557e'),1.2 if on else .12))
            if on:P.append(glow([x,y,z+.2],2.6,rgb('ffe26a'),.8))
    if u>=nm and u<dic:
        k=K(u,nm,1.0);n=max(1,int(7*k));q=np.stack([-1.5+np.arange(7)*1.15,1.9+np.sin(np.arange(7)*.8+u)*.25,np.zeros(7)],1)[:n];P.append(sph(q,.55,AMINO[4],.3))
        if n>1:P.append(cap(q[:-1],q[1:],.14,BACK,.1))
    a=A(u,hit,.6,dic-.6)
    if a>0:
        X,Y=1700,250;lab+=[disc(X,Y,92,(236,232,218,255),a,(90,70,50,255),8),seg(X,Y,X+50,Y,(40,34,30,255),11,a),seg(X,Y,X,Y-70,(40,34,30,255),8,a),T('27 May 1961',X,390,38,GLD,a)]
    lab+=[L('Marshall Nirenberg',scr(-8.6,1.9)[1]-50,c('Marshall Nirenberg'),u,34,SKY,300,tubes),L('Heinrich Matthaei',250,c('Marshall Nirenberg')+1.6,u,34,GLD,470,tubes),L('Heinrich Matthaei',340,tubes+.3,u,34,GLD,scr(-6,0)[0],dic)]
    lab+=[L('UUU  =  phenylalanine',230,c('UUU means')-.1,u,64,GLD,1100,dic)]
    lab+=heads(u,c,('How did anyone','who cracked the code?'),('It is May','May 1961, near Washington'),('Marshall Nirenberg',''),('Make a nonsense','a message with only one letter',58),('Then see which','which bead gets used?'),('There are twenty','20 beads to test, one by one'),('At about three','about 3 in the morning',62,GLD),('The bead is called','phenylalanine',66,GLD),('The first word','the first word, cracked',66),('By nineteen','1966: the whole dictionary',64),('And nearly every','nearly all life shares this code',62,MINT),x=1010)
    if u>=dic:
        for i in range(64):lab.append(box(620+(i%16)*66,250+(i//16)*66,56,56,tuple(int(255*v**(1/1.6)) for v in AMINO['FLSYCWPHQRIMTNKVADEG*'.index(CODE['UCAG'[i//16]+'UCAG'[i%16//4]+'UCAG'[i%4]])%10])+(255,),A(u,dic+i*.03),8))
    return rooms.frame(P,rooms.night_lab(u,.9,1.),[np.sin(u*.08)*.8,.4,19],[0,.2,0],ap=2.2,lab=lab)
@lru_cache(None)
def _adaptor(col,dev):
    """travel plug seen from the side: two metal pins on the left; dev adds a cable instead of holes"""
    q=rgb(col);g=rgb('d8b45a');box_=lambda c,h,r:((lambda p:(lambda a:np.linalg.norm(np.maximum(a,0),axis=1)+np.minimum(a.max(1),0)-r)(np.abs(p-np.array(c,np.float32))-np.array(h,np.float32))),np.array(c)-np.array(h)-r,np.array(c)+np.array(h)+r)
    o=[shapes.mesh([(box_((0,0,0),(.75,.75,.6),.25),q,.01),(box_((-.85,0,0),(.06,.95,.8),.08),q*.8,.05)]+([(shapes.cone((.9,0,0),(1.6,0,0),.42,.2),q,.15)] if dev else [(box_((1.0,0,0),(.02,.62,.5),.06),q*.8,.02)]),.045,.06,None,.35)]
    for z in ((-.35,.35) if not dev else (-.25,.25)):o.append(cap([-.9,0,z],[-1.95,0,z],.13,g,.15))
    return np.concatenate(o)
@lru_cache(None)
def _socket():
    w=rgb('7d8fc0')*.7;o=[slab((-.6,0,0),(1.2,9.5,7.5),w),slab((.06,0,0),(.12,3.0,2.8),rgb('f2f4fa')*.8,gloss=.5),slab((.13,0,0),(.05,2.2,2.0),rgb('c9d0e4')*.7)]
    return np.concatenate(o+[cap([.05,0,z],[.14,0,z],.17,rgb('0c0f1a'),.0) for z in (-.52,.52)])
def s_trna(u,d,t,c):
    P=[dust(t)];lab=[];a0=c('Small adaptors');e1=c('One end has');e2=c('The other end');tp=c('Think of them');pr=c('And the pairing')
    if u<tp or u>=pr:
        k=K(u,a0,1.4);seq='GCUUUUGAA';cod=[seq[i:i+3] for i in (0,3,6)]
        x=np.linspace(-8.2,8.2,60);ln=np.stack([x,np.full(60,-3.4),np.zeros(60)],1);P.append(tube(ln,.16,MRNA,.4))
        for i,w in enumerate(cod):
            cx=(i-1)*4.4
            for j,l in enumerate(w):p=v3(cx+(j-1)*.93,-2.9,0);P+=[sph(p,.42,BASE[l]*.75,.2),glyph(p+[0,0,.55],.42,l)]
            b=AMINO[(2,4,7)[i]]
            if u<pr:off=v3(0,(1-k)*9+.5+.12*np.sin(u*1.5+i),0)
            else:off=v3(0,lerp(.9,0,K(u,pr+.5+i*.7,1.0)),0)
            P.append(trna(v3(cx,-.1,0)+off,[RP[l] for l in w],b,1.5))
            if u<a0+.4:P.append(abead((cx,2.2,0),(2,4,7)[i],1.4))
            g1=A(u,e1,.5,e2);g2=A(u,e2,.5,tp)
            if g1>0:P.append(glow(v3(cx,-2.0,0)+off,1.7,rgb('8fd0ff'),.35*g1))
            if g2>0:P.append(glow(v3(cx-.2,2.5,0)+off,1.4,GOLD,.5*g2))
        eye=[np.sin(u*.2)*1.2,.4,18.5]
    else:
        k=K(u,c('One side fits'),1.4);k2=K(u,c('The other side fits'),1.2)
        x=lerp(1.5,-3.9,k);xd=lerp(9,1.15,k2)-(0 if k2<1 else 0);a=np.linspace(0,1,40);P+=[place(_socket(),(-7.2,0,0),1.),place(_adaptor('f2ead8',False),(x,0,0),1.45)]
        px=x+1.45*1.0+1.25*1.95-lerp(0,.1,k2) if k2>=1 else lerp(9,x+1.45+1.25*.95,k2);P+=[place(_adaptor('ff8f5a',True),(px,0,0),1.25),tube(np.stack([lerp(px+1.9,7.2,a),-1.6*np.sin(a*np.pi)+1.4*a**2,0*a],1),.13,rgb('ff8f5a')*.8,.1)]
        P+=[slab((7.6,2.3,0),(1.9,3.5,.25),rgb('20263c'),rot('y',-.35),gloss=.6),slab((7.6,2.3,.16),(1.65,3.1,.06),lerp(rgb('26345c'),rgb('8affc0'),A(u,c('The other side fits')+1.2)),rot('y',-.35),em=.5)] if k2>.02 else []
        eye=[6.5+np.sin(u*.3)*.6,2.2,15.5]
    lab+=heads(u,c,('There is still','a gap'),('A codon does','a word looks nothing like a bead'),('So who','who does the matching?'),('Small adaptors','small adaptors',66,GLD),('One end has','one end: three letters',60,SKY),('The other end','other end: the right bead',60,GLD),('They are called','TRANSFER RNA  (tRNA)',80,GLD),('Think of them','like a travel plug'),('One side fits','one side fits the wall'),('The other side fits','the other fits your device'),('And the pairing','A with U,  C with G',66),y=90)
    return out(np.concatenate(P),eye,ap=1.3,lab=lab)
RSEQ='GGCAAUGGCUUUUGAAACUCCUUAAGCA';RST=4
# Idea: the cook reads three letters and adds one bead. Subject: the ribosome at work on a kitchen table. Place: the kitchen by day, soft behind it.
def s_ribosome(u,d,t,c):
    P=[rooms.table(-13,13,-3.0,.4,'8a5a36',5.5)];lab=[];cl=K(u,c('It clamps'),1.6);t0=c('An adaptor');ts=c('Then it reaches');n=6;st=(ts+.6-t0)/n;s=np.clip((u-t0)/st,0,n);e=int(min(s,n));f=s-e;hp=K(u,c('A helper steps in'),1.0);rel=K(u,c('A helper steps in')+1.3,2.0)
    sp=.95;sh=ease((f-.62)/.34) if e<n else 0;slide=lerp(4,0,K(u,c('It clamps')+1.0,2.2));pos=e+sh-1
    X=lambda j:(j-RST-1-3*(pos+0))*sp+slide*sp
    x=np.linspace(-13,13,50);P.append(tube(np.stack([x,np.full(50,-1.62),np.full(50,1.2)],1),.15,MRNA,.45))
    for j,l in enumerate(RSEQ):
        q=X(j)
        if abs(q)<12.5:P+=[sph([q,-1.2,1.2],.4,BASE[l]*.75,.2),glyph([q,-1.2,1.75],.4,l)]
    P.append(place(ribosome(),(0,lerp(13,.2,K(u,c('And here is')-.6,2.2)),-1.2),1.35))
    cod=[RSEQ[RST+3*i:RST+3*i+3] for i in range(n)]
    for i in range(max(0,e-1),min(e+1,n)):
        cx=X(RST+1+3*i)
        if i==e:k=ease(f/.4);p=v3(cx+(1-k)*6,1.55+(1-k)*2.5,1.2+(1-k)*2)
        else:
            k=ease((f-.62)/.36);p=v3(cx-k*9,1.55-k*.6,1.2+k*1.5)
        if u>=t0:P.append(trna(p,[RP[l] for l in cod[i]],None,1.45*(1-.75*k if i<e else 1),gap=.655,stem=.75))
    if u>=t0:
        m=int(e+(1 if f>.5 else 0));hx=X(RST+1+3*(min(e,n-1) if f>.5 or e>=n else e-1))
        for q in range(m):
            b=m-1-q;up=v3(hx-.2-.66*b,3.2+.42*np.sin(b*1.1),1.25);up=up+v3(rel*7.5,-rel*1.0,rel*1);P.append(sph(up,.42,AMINO[(q*3+1)%10],.25))
            if q<m-1:b2=b-1;w=v3(hx-.2-.66*b2,3.2+.42*np.sin(b2*1.1),1.25)+v3(rel*7.5,-rel,rel*1);P.append(cap(up,w,.13,BACK,.1))
        if e<n and f<.5:
            k=ease(f/.4);cx=X(RST+1+3*e);P.append(sph(v3(cx+(1-k)*6-.2,.1+1.55+(1-k)*2.5+1.57,1.2+(1-k)*2),.42,AMINO[(e*3+1)%10],.25))
    if hp>0:P.append(blob(lerp(v3(9,5,4),v3(X(RST+1+18),.75,1.5),hp)+[0,rel*.2,0],.85,'c98a2e',12,n=7))
    zz=A(u,ts);P.append(glow([X(RST+1+18),-1.2,1.6],2.0,rgb('ff4050'),.5*zz))
    lab+=heads(u,c,('And here is','the cook'),('A huge machine','RIBOSOME',84,GLD),('It clamps','find the start word: AUG',60,MINT),('An adaptor','match, bring a bead'),('The two beads','join the beads'),('The ribosome shifts','move along three letters'),('Next word','next word, next bead',60,GLD),('In cells like','about 5 to 6 beads a second',60),('Then it reaches','stop word: UAA',62,ROSE),('No adaptor fits','no adaptor fits',60,ROSE),('A helper steps in','a helper lets the chain go',60,MINT),('Turning the','TRANSLATION',88,GLD),('From the language','letters into beads',62,GLD),y=80)
    return rooms.frame(P,rooms.kitchen_room(u),[np.sin(u*.12)*1.0,1.3,20.5],[0,.8,0],ap=2.6,lab=lab)
def s_fold(u,d,t,c):
    P=[dust(t)];lab=[];k=K(u,c('Some beads hide'),6.5);n=46;gr=c('A long groove');po=c('A pocket');ms=c('Get the fold');od=c('The order of')
    core=np.linalg.norm(FOLDS[3],axis=1)<np.median(np.linalg.norm(FOLDS[3],axis=1));col=np.where(core[:,None],rgb('ffb03d'),rgb('4fb0ff'))
    if u<gr:
        ln=np.stack([(np.arange(n)-22.5)*.42,np.sin(np.arange(n)*.5+u)*.35,np.cos(np.arange(n)*.4)*.3],1);q=lerp(ln,FOLDS[3]*1.75@rot('y',u*.35).T,k)+np.sin(np.arange(n)[:,None]*1.7+u*3+np.arange(3))*.18*np.sin(k*np.pi)
        P+=[sph(q,.4,col,.22),cap(q[:-1],q[1:],.17,BACK,.08)];lab+=tag('hides from water',540,860,A(u,c('Some beads hide')),34,color=(255,195,110))+tag('likes water',1380,860,A(u,c('Some beads hide')+.6),34,color=SKY)
    elif u<ms:
        a=K(u,gr,.8);P+=[place(np.concatenate([pocket(.95,'4fc3a1'),cap([0,0,-3.6],[0,0,3.6],.55,rgb('ffd25e'),.3)]),(-4.8,-.3,0),.95*a+.001,rot('y',.75+np.sin(u*.5)*.2))]
        b=K(u,po,.8);P+=[place(pocket(.95,'5aa8ff'),(4.8,-.3,0),.95*b+.001)]+([sph([4.8,lerp(3.6,-.3,K(u,po+.4,1.0)),.5],.7,rgb('ff8ac0'),.35)] if b>0 else [])
    elif u<od:
        for i in range(9):P.append(protein(i%8,v3((i%3-1)*1.75,(i//3-1)*1.6-.2,(i%2)*.8)*lerp(2.0,1,K(u,ms+1.6,2.2)),i*1.3,rgb('b0555f')*(.8+.05*i),1.0))
    else:
        n2=30;f=K(u,od+.4,2.4)*(1 if u<c('Working out') else 1-K(u,c('Working out'),1.0)+K(u,c('We will come'),1.5));q=lerp(np.stack([(np.arange(n)-22.5)*.42,np.sin(np.arange(n)*.5)*.35,np.zeros(n)],1),FOLDS[1]*1.75@rot('y',u*.35).T,min(1,f));P.append(beads(q,1.55))
    lab+=heads(u,c,('But a chain','not a machine yet'),('Now it folds','now it folds',68),('Some beads hide','water-haters tuck inside'),('Others attract','some attract, some push apart'),('In moments','its own particular shape'),('And the shape','the shape does the work',64,GLD),('A long groove','a groove can grip'),('A pocket','a pocket can hold'),('Get the fold','a wrong fold can clump',60,ROSE),('The order of','order of beads decides the fold',60,GLD),('Working out','predicting it: a famously hard puzzle'),('We will come','AI returns to this later',58,LILAC))
    return out(np.concatenate(P),[np.sin(u*.15)*1.2,.3,18],ap=1.4,lab=lab)
def s_enzyme(u,d,t,c):
    P=[dust(t)];lab=[];p0=c('An enzyme has');g=c('It grips');sn=c('It snips');lg=c('It lets go');ag=c('Then it does it')
    def one(x,y,s,ph):
        """ph 0..1: approach, grip, snip, release"""
        k=ease(ph/.3);cut=ease((ph-.5)/.12);go=ease((ph-.65)/.35);gp=.98-.22*k*(1-go);o=[place(pocket(round(gp,2)),(x,y-.5*s,0),1.25*s)]
        for sx,cl_ in ((-1,'ff8ac0'),(1,'ffd25e')):
            q=v3(x+sx*(.42+.2*cut+3.4*go)*s,y+(lerp(7.5,-.5,k)+np.sin(go*np.pi*.8)*4.4)*s,1.6*s*(1-k)+.4+2*go);o.append(sph(q,.5*s,rgb(cl_),.35))
        if cut<.5:o.append(cap([x-.42*s,y+lerp(7.5,-.5,k)*s,1.6*s*(1-k)+.4],[x+.42*s,y+lerp(7.5,-.5,k)*s,1.6*s*(1-k)+.4],.16*s,WHITE,.3))
        if .5<ph<.68:o.append(glow([x,y-.5*s,1],1.8*s,WHITE,.8*(1-abs(ph-.58)/.1) if abs(ph-.58)<.1 else 0))
        return np.concatenate(o)
    if u<ag:
        ph=0 if u<p0 else np.interp(u,[p0,g+.6,sn,sn+1.0,lg,ag],[.05,.3,.5,.62,.68,1.0]);P.append(one(0,-.3,1.05,ph))
    elif u<c('Without help'):P.append(one(0,-.3,1.05,((u-ag)/1.5)%1))
    else:
        sl=A(u,c('Without help'),.5,c('One enzyme in'));
        if u<c('One enzyme in'):
            P.append(place(np.concatenate([sph([-.42,0,0],.5,rgb('ff8ac0'),.3),sph([.42,0,0],.5,rgb('ffd25e'),.3),cap([-.42,0,0],[.42,0,0],.16,WHITE,.2)]),(0,0,0),1.8,rot('z',np.sin(u*2)*.2)))
        else:
            for i in range(6):P.append(one((i%3-1)*6.2,(1.7 if i<3 else -1.9),.46,((u*1.3+i*.37)%1)))
    for i,s in enumerate(('digesting lunch','copying DNA','making energy')):lab+=tag(s,500+i*460,855,A(u,c('Digesting lunch')+i*.7),40)
    lab+=heads(u,c,('What can a',''),('One big family','ENZYMES',88,GLD),('An enzyme has','a pocket that fits one molecule'),('It grips','grip',70),('It snips','snip, or join',70),('It lets go','let go',70),('Then it does','…and again',70),('Without help','alone: hopelessly slow',60,ROSE),('One enzyme in','up to a million times faster',66,MINT),('Digesting lunch','behind almost everything a cell does',56))
    return out(np.concatenate(P),[np.sin(u*.2)*.8,.3,18.5],ap=1.3,lab=lab)
def s_recap(u,d,t,c):
    P=[dust(t)];lab=[];n=c('Now a made-up');v=c('But look at')
    if u<n:
        ts=[c('In the library'),c('Splicing cuts'),c('The ribosome reads'),c('The chain folds')];nm=[('transcription','DNA to RNA'),('splicing','introns out'),('translation','RNA to beads'),('folding','ready to work')]
        ks=[K(u,x,1.0) for x in ts];X=(-7.8,-2.7,2.7,7.8)
        if ks[0]>0:P+=[place(np.concatenate([helixH(4.6,1.1,0,r=.5,spin=u*.5),tube(np.stack([np.linspace(-1.8,1.8,30),-1.0+np.sin(np.linspace(0,8,30)+u)*.2,np.zeros(30)],1),.12,MRNA,.4),blob((.0,.6,.5),.75,'b48cff',3)]),(X[0],.6,0),ks[0])]
        if ks[1]>0:
            for i in range(3):P.append(place(cap([-1.0,0,0],[.0,0,0],.36,EX[i],.3),(X[1]-.75+i*1.3,.8,0),ks[1]))
            P.append(scissors((X[1],-.35,.5),0,.2+.15*np.sin(u*5),.62*ks[1]))
        if ks[2]>0:P+=[place(ribosome(),(X[2],.6,-.6),.56*ks[2]),place(mrna(line3((-1.75,0,0),(1.75,0,0)),.15,.4,'AUGGCU',.3,.0),(X[2],.1,1.2),.95*ks[2])]
        if ks[3]>0:P.append(protein(2,(X[3],.5,0),u*.6,None,1.15*ks[3]))
        for i,(a,b) in enumerate(nm):x=scr(X[i],0)[0];lab+=[T(a,x,755,46,GLD,ks[i]),T(b,x,815,34,SOFT,ks[i])]+([seg(scr(X[i]+1.95,0)[0]+8,490,scr(X[i]+1.95,0)[0]+88,490,(230,238,255,255),6,ks[i+1],head=24)] if i<3 else [])
        lab+=[L('DNA  →  RNA  →  protein',130,c('DNA, to RNA'),u,86)]
    elif u<v:lab=news(u,n,'New messenger RNA medicine teaches cells to make a missing protein',290)+decode(u,[(c('It is a photocopy'),'messenger RNA','a photocopy of a recipe'),(c('The master book'),'not changed','the master book (DNA)'),(c('And a photocopy'),'photocopies fade','it would have to be given again')],560)
    else:
        s='GCATTGACCGTAAGCTGACCATTGACGT';bad=17;k=K(u,c('One letter has'),.8)
        for r in range(3):
            for i in range(14):
                l=s[(r*9+i*5)%28];x,y=(i-6.5)*1.35,1.9-r*1.75;hot=r==1 and i==7
                if hot and k>0:l='A' if np.sin(u*9)>-.2 or u>c('One letter has')+1.6 else 'G'
                elif hot:l='G'
                P.append(glyph([x,y,0],.6*(1+.35*k if hot else 1),l,(rgb('ff3a4a')*1.6 if hot and k>0 else BASE[l]*(1.4-.8*k))))
                if hot:P.append(glow([x,y,-.2],1.8,rgb('ff3040'),.6*k))
        lab=heads(u,c,('But look at',''),('One letter has','one letter has changed',62,ROSE),('Is that a','a harmless smudge?'),('Or does it','or a different dish?',62),('Next time','NEXT: TYPOS AND FAMILY',76,LILAC))
    return out(np.concatenate(P),[0,.2,19],ap=1.2,lab=lab)
S=dict(open=s_open,copyout=s_copyout,splice=s_splice,choices=s_choices,amino=s_amino,codon=s_codon,nirenberg=s_nirenberg,trna=s_trna,ribosome=s_ribosome,fold=s_fold,enzyme=s_enzyme,recap=s_recap)
if __name__=='__main__':main(S)
