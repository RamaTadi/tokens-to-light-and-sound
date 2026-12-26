"""Episode 6: AI reads the book (sequencing, reference genome, AlphaFold, DNA language models, AI agents, testing)."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','common'))
from kit import *
RD=rgb('ff4a5a');GRN=rgb('46d98c');ICE=rgb('7ad0ff');TINTS=('8fb8ff','ffd38a','ff9fc0','9fe8c8','c9a8ff')
CONF=[rgb('1f5ae0'),rgb('5cc8f2'),rgb('ffd93b'),rgb('ff8438')]
HEXB={'A':(70,205,130),'T':(255,105,150),'C':(80,170,255),'G':(255,205,80)}
# ---------- props ----------
@lru_cache(None)
def smooth(i,n=260):
    """protein backbone as a smooth path"""
    F=FOLDS[i%8];x=np.linspace(0,len(F)-1,n);q=np.stack([np.interp(x,np.arange(len(F)),F[:,k]) for k in range(3)],1);w=np.hanning(15);w/=w.sum()
    return np.stack([np.convolve(np.pad(q[:,k],7,'edge'),w,'valid') for k in range(3)],1)
def ribbon(i,pos,s=1.,ang=0.,cols=None,k=1.,r=.19,em=.22):
    """folded chain as a smooth tube; k=0 is the straight chain; cols: one colour or one per point"""
    F=smooth(i);n=len(F);x=np.linspace(-6.5,6.5,n);L_=np.stack([x/s,.35*np.sin(x*1.6),.2*np.cos(x*1.6)],1);q=lerp(L_,F@rot('y',ang).T,k)*s+np.array(pos,float);c_=cols if cols is not None else rgb('b48cff')
    return cap(q[:-1],q[1:],r*s,np.broadcast_to(c_,(n,3))[:-1],em)
def conf(i,soft=(.36,.5)):
    n=260;f=np.linspace(0,1,n);d=np.minimum(np.abs(f-np.mean(soft))/((soft[1]-soft[0])/2),3);d=np.where(d<1,0,d-1);e=np.minimum(f,1-f)/.05;v=np.clip(np.minimum(d*1.5,e),0,1)
    return np.array([CONF[3 if a<.3 else 2 if a<.6 else 1 if a<.9 else 0] for a in v])
NL=(5,7,7,4)
def net(pos,u,s=1.,al=1.,out=None,speed=1.):
    """learning program: layers of dots joined by lines, with activity running through"""
    pos=np.array(pos,float);r=np.random.default_rng(5);X=[[v3((i-1.5)*1.9,(j-(n-1)/2)*.95,0) for j in range(n)] for i,n in enumerate(NL)];o=[]
    ph=(u*speed)%2.2
    for i,l in enumerate(X):
        lit=np.exp(-((ph-i*.45)/.28)**2)
        for j,p in enumerate(l):
            v=lit*(.35+.65*(np.sin(j*2.7+int(u*speed/2.2)*3+i)>-.2));o.append(sph(pos+p*s,.24*s*al+.005,lerp(rgb('4a62b8'),ICE,v),.15+.9*v))
        if i<len(X)-1:
            A_=np.repeat(np.array(l),len(X[i+1]),0);B=np.tile(np.array(X[i+1]),(len(l),1));w=r.random(len(A_));o.append(cap(pos+A_*s,pos+B*s,.012*s+.022*s*w,lerp(rgb('33447a'),rgb('6fb4ff'),w[:,None]*lit),.12+.5*lit))
    return np.concatenate(o)
def agent(pos,s=1.,col='7ad0ff',u=0.):
    """small floating helper: a soft shell, a bright core and a turning ring"""
    a=np.linspace(0,2*np.pi,40);R=rot('x',1.1)@rot('y',.3*np.sin(u));q=np.stack([1.25*np.cos(a),1.25*np.sin(a),0*a],1)@R.T;e=np.array([[1.25*np.cos(u*2),1.25*np.sin(u*2),0]])@R.T
    return place(np.concatenate([memb([0,0,0],.85,rgb(col),.55,[[2,2,1]]),sph([0,0,0],.38,rgb(col),1.0),tube(q,.05,rgb('dce8ff'),.5),sph(e,.14,GOLD,.9)]),np.array(pos,float)+[0,.12*np.sin(u*1.7+pos[0]),0],s)
def strip(s,x,y,al=1.,size=46,line=None,hot=()):
    """paper strip with letters; x is the centre of the first letter"""
    w=size*1.12;o=[box(x+(len(s)-1)*w/2,y,len(s)*w+16,size*1.5,(240,234,218,255),al,8,line,5)]
    return o+[T(l,x+i*w,y,size,(200,30,50) if i in hot else tuple(int(v*.62) for v in HEXB[l]),al,'ExtraBold',True) for i,l in enumerate(s)]
SEQ_='ATGGCTTTTGAAACTGCCATCAGG'
def shelves(z=0.,n=24):
    return place(_shelf(n),(0,0,z))
@lru_cache(None)
def _shelf(n):
    r=np.random.default_rng(4);o=[]
    for j in range(-3,2):
        for i in range(-n,n+1):
            h=1.6+.4*r.random();q=rgb(('7a4bd0','3a62c8','b0486a','2f8f86','c98a3a')[r.integers(5)])*(.3+.3*r.random());o.append(slab((i*.62,j*2.5+h/2,0),(.54,h,1.2),q,em=.05));o.append(slab((i*.62,j*2.5+h*.72,.62),(.3,.06,.02),GOLD,em=.2))
        o.append(slab((0,j*2.5-.1,0),(n*1.3,.16,1.5),rgb('5a3a24'),em=.03))
    return np.concatenate(o)
def screen(x,y,w,h,al=1.):return [box(x,y,w,h,(12,20,44,235),al,22,(110,150,235,255),4)]
# ---------- scenes ----------
def s_open(u,d,t,c):
    P=[dust(t)];lab=[];o=c('If you read one');pb=c('And that is one');fi=c('To find what');no=c('No person');sb=c('So people built');td=c('Today we ask')
    if u<fi:
        P.append(place(open_book(),(0,.0,0),2.15));k=(u*1.2)%1;row=int(u*1.2)%13;P.append(glow([-4.2+3.4*k,2.84-row*.473,1.6],.35,GOLD,1.2))
        lab+=[T('%d years'%int(95*K(u,o+1.0,5.5)),W/2,890,60,GLD,A(u,o+.6))]
    elif u<sb:
        P+=[shelves(-4),person(0,'woman','ffd38a',1.05,-3.4,1.0)]
    else:
        k=K(u,sb,1.5);P+=[place(open_book(),(-6.3,.2,0),1.15),net((1.4,.2,0),u,1.05,k)]
        for i in range(5):q=(u*.5+i*.2)%1;P.append(sph([lerp(-3.4,-1.8,q),.2+.8*np.sin(i*2.1)*(1-q),.4],.12,BASE['ATCGA'[i]],.6*k+.01))
        lab+=[T('can read',scr(8.0,1.2)[0],scr(0,1.2)[1],52,MINT,A(u,td+.8)),T('can only guess',scr(8.0,-.6)[0],scr(0,-.6)[1],52,ROSE,A(u,td+1.8)),L('Episode 6',205,td+.6,u,44,SOFT)]
    lab+=heads(u,c,('Three billion','3,000,000,000 letters',66,GLD),('If you read','one letter a second, day and night',56),('And that is','and that is one book'),('To find what','thousands of books to compare'),('No person','too much for any person',58,ROSE),('So people','a new kind of reader',60,MINT),('Today we ask','AI READS THE BOOK',96))
    return out(np.concatenate(P),[np.sin(u*.12)*.6,.2,19],ap=1.1,lab=lab,bg=ROOM if fi<=u<sb else BLUE)
def s_shred(u,d,t,c):
    P=[dust(t)];lab=[];sq=c('This is called seq');im=c('You might');mo=c('Most of them');tr=c('They take many');rd=c('The machine reads');ov=c('Then a computer');th=c('This one ends');so=c('So they belong');st=c('Strip by strip');asm=c('That is called ass')
    if u<tr:
        P.append(place(open_book(),(0,.0,0),2.1))
        if u>im and u<mo+.5:k=((u-im)*.5)%1;P.append(glow([-4.1+8.2*k,2.7-int((u-im)*.5)*.46,1.6],.45,GOLD,1.2))
        if u>mo:lab+=[seg(560,330,1360,760,(255,90,110,235),16,A(u,mo)),seg(560,760,1360,330,(255,90,110,235),16,A(u,mo))]
    elif u<ov:
        r=np.random.default_rng(2);k=K(u,tr+.6,1.5);g=K(u,tr+2.0,2.0)
        for b in range(3):P.append(place(open_book(('7a4bd0','2f8f86','b0486a')[b],b),((b-1)*7.0,.3,-1),1.15*(1-.999*g)*k+.001))
        if g>0:
            for i in range(26):
                n=r.integers(5,8);s=''.join('ATCG'[r.integers(4)] for _ in range(n));x0,y0=190+(i%5)*340+r.integers(-20,20),240+(i//5)*105+r.integers(-10,10)
                rdg=np.exp(-(((u-rd)*1.1-i*.09)/.25)**2) if u>rd else 0
                if i<25:lab+=strip(s,x0,y0,g,32,(255,214,110,255) if rdg>.3 else None)
        lab+=[T('millions of strips, read at the same time',W/2,890,46,GLD,A(u,rd+.6))]
    else:
        O=((0,9),(6,9),(12,9),(15,9));y=(320,450,580,710);w=52*1.12;x0=W/2-(24-1)*w/2;r=np.random.default_rng(8);sc=((-60,40),(300,-30),(-320,30),(120,-20))
        for i,((a,n),yy) in enumerate(zip(O,y)):
            k=K(u,ov+.6+(1.0*i if i<2 else 0)+(st-ov if i>1 else 0),1.4);on=th<u and i<2;h=tuple(range(6,9)) if i==0 else tuple(range(0,3)) if i==1 else ()
            lab+=strip(SEQ_[a:a+n],x0+a*w+sc[i][0]*(1-k),yy+sc[i][1]*(1-k),A(u,ov+.2*i),52,(120,235,170,255) if on and u<st+1 else None,h if on and u<st+1 else ())
        if u>th:lab.append(box(x0+7*w,385,3*w+30,240,(120,235,170,46),A(u,th,.5,st+1),16,(120,235,170,255),5))
        if u>st:lab+=strip(SEQ_,x0,840,A(u,st+1.6),52,(255,214,110,255))
    lab+=heads(u,c,('First, the','from DNA to a computer'),('This is called seq','SEQUENCING',88,GLD),('You might','read from start to end?'),('Most of them','most machines cannot'),('So they use','so they use a trick'),('They take many','many copies, torn into strips'),('The machine reads','read every strip'),('Then a computer','look for overlaps'),('This one ends','same ending, same beginning'),('So they belong','so they belong together',58,MINT),('Strip by strip','piece by piece, the text returns'),('That is called ass','ASSEMBLY',88,GLD))
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_reference(u,d,t,c):
    P=[dust(t)];lab=[];ev=c('Even then');lg=c('The last gaps');rf=c('The result is');nw=c('Now, when');bc=c('But be careful');np_=c('The reference is not');st=c('It was stitched');mp=c('It is a map');so=c('So different')
    if u<nw:
        k=.92*K(u,c('It ran'),4.0)+.08*K(u,lg,1.2);y=560
        lab+=[box(W/2,y,1500,120,(24,32,66,235),1,18,(110,140,220,255),3)]
        n=100
        gaps={7,8,21,34,35,49,63,64};r=np.random.default_rng(1)
        for i in range(n):
            if i/n<K(u,c('It ran'),4.0) and (i not in gaps or u>lg+.1*(i%8)):lab.append(box(210+(i+.5)*15,y,13,104,HEXB['ATCG'[r.integers(4)]]+(255,) if i not in gaps else (255,240,190,255),1,3))
            else:r.integers(4)
        lab+=[T('1990',230,y+110,46,SOFT,A(u,c('It ran'))),T('2003',W/2,y+110,46,SOFT,A(u,c('It ran')+2.6)),T('2022',1690,y+110,46,GLD,A(u,lg)),T('about $3 billion',W/2,y-120,50,GLD,A(u,c('It ran')+3.6,.5,ev-.3)),T('about 8% still missing',W/2,y-120,50,ROSE,A(u,ev,.5,lg)),T('complete',W/2,y-120,50,MINT,A(u,lg+.8))]
    elif u<st:
        r=np.random.default_rng(6);w=62;x0=W/2-11.5*w;hot=(5,13,18);seqs=[]
        lab+=[T('reference',210,330,40,SOFT,A(u,nw)),T('a person',210,560,40,PINK,A(u,nw+.6))]
        k=K(u,nw+.6,2.0)
        for i,l in enumerate(SEQ_):
            x=440+i*w*.95;lab+=[box(x,330,54,78,HEXB[l]+(255,),A(u,nw),8),T(l,x,330,42,(20,24,44),A(u,nw),'ExtraBold',True)]
            m={'A':'G','G':'A','C':'T','T':'C'}[l] if i in hot else l;yy=lerp(800,560,ease(np.clip(k*1.6-i*.02,0,1)));a=A(u,nw+.5);g=A(u,nw+3.0) if i in hot else 0
            lab+=[box(x,yy,54,78,HEXB[m]+(255,),a,8,(255,255,255,255) if g>.3 else None,6),T(m,x,yy,42,(20,24,44),a,'ExtraBold',True)]
            if g>0:lab.append(seg(x,382,x,508,(255,90,110,255),6,g,10))
        lab+=[T('differences light up',W/2,720,46,ROSE,A(u,nw+3.4,.5,bc)),T('not a perfect human',W/2,720,52,GLD,A(u,np_))]
    elif u<mp:
        for i in range(8):P.append(person((i-3.5)*2.5,('man','woman')[i%2],TINTS[i%5],.95,-3.4))
        k=K(u,st+.4,2.4);r=np.random.default_rng(3);x=250
        w_=[980,60,90,50,70,60,50,60];tot=0
        for i,v in enumerate(w_):lab.append(box(250+tot+v/2,285,v-6,90,tuple(int(255*min(1,q**.625)) for q in rgb(TINTS[i%5]))+(255,),float(np.clip(k*8-i,0,1)),8));tot+=v
        lab+=[T('stitched from several volunteers',W/2,390,44,SOFT,A(u,st+1.4))]
    else:
        for j in range(9):lab.append(seg(360+j*150,230,360+j*150,830,(90,120,200,120),2));
        for j in range(5):lab.append(seg(360,230+j*150,1560,230+j*150,(90,120,200,120),2))
        x=np.linspace(380,1540,90);y=530+130*np.sin((x-380)/190)+50*np.sin((x-380)/71);n=max(2,int(90*K(u,mp,2.0)));lab+=[poly(list(zip(x[:n],y[:n])),None,1,(255,214,110,255),10,False)]
        y2=y+90*np.exp(-((x-1050)/110)**2);m=max(2,int(90*K(u,so,1.6)));lab+=[poly(list(zip(x[:m],y2[:m]+16)),None,A(u,so),(255,150,195,255),7,False),T('different, not wrong',1130,745,48,PINK,A(u,so+1.2))]
    lab+=heads(u,c,('The first human','the first human book'),('It ran','the first human book, 1990 to 2003',56),('Even then','nearly finished'),('The last gaps','the last gaps, filled in 2022'),('The result is','REFERENCE GENOME',84,GLD),('Now, when','lay the strips over the reference'),('But be careful','careful with that word'),('The reference is not','the reference is not a perfect human',56),('It was stitched','a patchwork of people'),('It is a map','a map, not a standard',62,GLD),('So different','different does not mean wrong',62,PINK))
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_folding(u,d,t,c):
    P=[dust(t)];lab=[];rm=c('Remember, a recipe');sh=c('The shape does');so=c('So if you');bt=c('But a chain can');rl=c('A real one');fy=c('For about fifty');mt=c('In the meantime');sg=c('A single one')
    if u<bt:
        k=K(u,rm+2.2,2.6);P.append(beads(lerp(np.stack([np.linspace(-9,9,46),.5*np.sin(np.linspace(-9,9,46)*1.2),0*np.arange(46)],1),FOLDS[2]@rot('y',u*.4).T*2.3,k),lerp(1.0,2.0,k)))
        if u>so:
            for i,l in enumerate('ATGGCTTTT'):x=250;y=250+i*68;lab+=[box(x,y,60,60,HEXB[l]+(255,),A(u,so+.05*i),8),T(l,x,y,40,(20,24,44),A(u,so+.05*i),'ExtraBold',True)]
            lab+=[seg(330,520,560,520,(255,214,110,255),8,A(u,so+.6),0,26)]
    elif u<rl:
        for i in range(24):
            a=A(u,bt+.08*i,.4);x,y=((i%8)-3.5)*2.75,(1-(i//8))*2.75+.1;F=FOLDS[(i*3+int(u*1.5+i*.37))%8]
            if a>0:P.append(beads(F[:30]@rot('y',i+u*.5).T@rot('x',i*1.7).T*.62*a+[x,y,-.5],.62*a,[rgb('8a93c8'),rgb('b48cff'),rgb('6f86d6')]))
    elif u<mt:
        k=K(u,rl+.5,.9);w=(1-k)*.8;j=np.random.default_rng(int(u*12)).normal(0,.25*(1-k),(46,3));P.append(beads(lerp(np.stack([np.linspace(-8,8,46),.8*np.sin(np.linspace(-8,8,46)*1.4+u*3),0*np.arange(46)],1),FOLDS[2]@rot('y',u*.4).T*2.3,k)+j,lerp(1.0,2.0,k)));
        if k>.9:P.append(glow([0,0,-3],4.6,GOLD,.25))
        lab+=[T('letters  →  shape:  50 years of trying',W/2,890,48,SOFT,A(u,fy))]
    else:
        P+=[person(-7.4,'woman','8fb8ff',1.35,-3.4),person(7.4,'man','ffd38a',1.35,-3.4)];k=K(u,sg,3.5);P.append(ribbon(2,(0,.8,0),2.1,u*.4));lab+=[box(W/2,850,900,26,(40,50,90,255),1,12),box(W/2-450+450*max(.02,k),850,900*max(.02,k),26,(255,214,110,255),1,12),T('months, or years, for one shape',W/2,895,40,GLD,A(u,sg))]
    lab+=heads(u,c,('Now a harder','a harder kind of reading'),('Remember, a recipe','recipe, chain, shape'),('The shape does','the shape does the work'),('So if you','from letters to shape?',62,GLD),('But a chain can','more folds than anyone could try'),('A real one','a real chain finds it in a moment',58,MINT),('For about fifty','THE FOLDING PROBLEM',78,GLD),('In the mean','measured by hand, one at a time'),('A single one','slow, careful work'))
    return out(np.concatenate(P),[np.sin(u*.1)*.5,.2,19],ap=1.1,lab=lab)
def s_alphafold(u,d,t,c):
    P=[dust(t)];lab=[];al=c('It is called AlphaFold');ai=c('AI here does');me=c('It means a program');ex=c('The examples were');gs=c('It is shown');cm=c('It compares');ag=c('Then it does');en=c('In the end');dr=c('It draws');bl=c('Blue means');og=c('Orange means');hb=c('That is the honest');pr=c('A predicted')
    if u<gs:
        P.append(net((0,.2,0) if u<ex else (3.6,.2,0),u,1.2))
        if u>=ex:
            for i in range(9):a=A(u,ex+.15*i);P.append(ribbon(i,(-9.2+(i%3)*3.1,2.8-(i//3)*2.7,-.5),.62*a+.01,u*.4+i,rgb(('ffb03d','ff5fa8','38e08a','3ea6ff','d58cff')[i%5])))
            lab+=[T('shapes already measured',scr(-6.1,0)[0],880,42,SOFT,A(u,ex+.6))]
        lab+=[T('not a mind',W/2,890,50,ROSE,A(u,ai+.8,.5,me)),T('patterns, learned from examples',W/2,890,50,MINT,A(u,me+.4,.5,ex))]
    elif u<en:
        v=(u-gs)/3.2;rd=min(3,int((u-ag)/1.0)+2) if u>ag else 1;err=(1.0,.5,.2,.05)[rd if u>ag else 0] if u>cm else 1.0
        w=np.random.default_rng(3).normal(0,1,(7,3));x=np.linspace(0,6,260);W_=np.stack([np.interp(x,np.arange(7),w[:,k]) for k in range(3)],1);F=smooth(4);q=F@rot('y',.5+u*.2).T
        G=(F+W_*err*.6)@rot('y',.5+u*.2).T;s=1.35
        P+=[cap((G*s+[-5.4,.2,0])[:-1],(G*s+[-5.4,.2,0])[1:],.2,ICE,.3),cap((q*s+[5.4,.2,0])[:-1],(q*s+[5.4,.2,0])[1:],.2,rgb('ffb03d'),.25)]
        lab+=[T('its guess',scr(-5.4,0)[0],830,46,SKY,1),T('the real shape',scr(5.4,0)[0],830,46,GLD,A(u,cm)),seg(870,480,1050,480,(255,255,255,255),7,A(u,cm),0,24),seg(1050,520,870,520,(255,255,255,255),7,A(u,cm),0,24),T('compare, adjust',W/2,590,42,WHT,A(u,cm)),T('round %d'%(rd if u>ag else 1),W/2,660,40,SOFT,A(u,ag))]
    else:
        k=K(u,dr-.8,1.8);cl_=lerp(np.broadcast_to(rgb('8fa0d8'),(260,3)),conf(5),K(u,dr+1.2,1.4));P.append(ribbon(5,(-1.6*K(u,bl,1),.1,0),lerp(1.0,1.95,k),u*.35*k,cl_,k,.2))
        for i,(nm,cc,t0) in enumerate((('very confident',CONF[0],bl),('confident',CONF[1],bl+.3),('low',CONF[2],og-.3),('do not trust',CONF[3],og))):
            a=A(u,t0);rgbc=tuple(int(255*min(1,v**.625)) for v in cc);lab+=[box(1420,350+i*90,54,54,rgbc+(255,),a,10),T(nm,1640,350+i*90,42,WHT,a)]
    lab+=heads(u,c,('In twenty twenty','2020'),('It is called','ALPHAFOLD: artificial intelligence',68,GLD),('AI here does','what AI means here'),('It means a program','a program that learns from examples',56),('The examples','its examples'),('It is shown','shown a chain, it guesses'),('It compares','compare with the real answer, adjust',56),('Then it does','again, and again, and again'),('In the end','now, a chain nobody has measured'),('It draws','it draws a shape, coloured by confidence',54),('Blue means','blue: confident',62,SKY),('Orange means','orange: do not trust this part',60,(255,160,100)),('That is the honest','the bit headlines leave out'),('A predicted','a very good guess…',60,GLD),('It is not a photo','…not a photograph',60,GLD))
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_nobel(u,d,t,c):
    P=[dust(t,(1,.8,.5))];lab=[];on=c('One half');ot=c('The other half');he=c('He and his');rd=c('One reads');wr=c('The other starts');mo=c('More than two');bu=c('But remember');th=c('Thousands of')
    def medal(x,y,s):
        a=np.linspace(0,2*np.pi,60);r=np.linspace(0,1.7,8)[:,None];g=rgb('e8b33a');return place(np.concatenate([surf(np.stack(np.broadcast_arrays(r*np.cos(a),r*np.sin(a),.12-.05*r),-1),g,.12,.6),tube(np.stack([1.72*np.cos(a),1.72*np.sin(a),0*a],1),.14,rgb('ffe08a'),.3),tube(np.stack([1.25*np.cos(a),1.25*np.sin(a),0*a+.1],1),.04,rgb('ffe08a'),.4)]),(x,y,0),s,rot('y',.25*np.sin(u*.8)))
    if u<rd:
        P+=[medal(0,.7,1.25),person(-8.7,'man','8fb8ff',1.2*K(u,on,.8)+.01,-2.3),person(-4.7,'man','ffd38a',1.2*K(u,on+.6,.8)+.01,-2.3),person(6.8,'man','9fe8c8',1.2*K(u,ot,.8)+.01,-2.3)]
        X,Y=scr(0,.7);lab+=[T('2024',X,Y,80,(90,58,10),1,'ExtraBold',True),T('Demis Hassabis',scr(-8.7,0)[0],832,36,GLD,A(u,on+.3)),T('John Jumper',scr(-4.7,0)[0],832,36,GLD,A(u,on+.9)),T('predicting shapes',scr(-6.7,0)[0],888,42,SKY,A(u,on+1.6)),T('David Baker',scr(6.8,0)[0],832,36,GLD,A(u,ot+.3)),T('designing new proteins',scr(6.8,0)[0],888,42,MINT,A(u,ot+1.2))]
    elif u<mo:
        for y,t0,rev in ((2.2,rd,False),(-2.2,wr,True)):
            a=A(u,t0);yy=scr(0,y)[1]
            if a>0:P.append(ribbon(4 if not rev else 6,(5.2,y,0),.85*a,u*.5,ICE if not rev else rgb('5fe0b0')))
            for i,l in enumerate('ATGGCTTTT'):x=400+i*66;v=A(u,t0+(.1*i if not rev else 1.6+.1*i));lab+=[box(x,yy,58,72,HEXB[l]+(255,),v,8),T(l,x,yy,42,(20,24,44),v,'ExtraBold',True)]
            lab.append(seg(1010,yy,1190,yy,(255,214,110,255),8,A(u,t0+.9),0,28) if not rev else seg(1190,yy,1010,yy,(120,235,170,255),8,A(u,t0+.9),0,28))
        lab+=[T('recipe',scr(-5.3,0)[0],880,44,SOFT,1),T('shape',scr(5.2,0)[0],880,44,SOFT,1)]
    elif u<bu:
        for i in range(32):a=A(u,mo+.06*i);x,y=((i%8)-3.5)*2.7,(1.5-(i//8))*1.95+.15;P.append(ribbon(i,(x,y,-.5),.46*a+.005,u*.4+i,rgb(('ffb03d','ff5fa8','38e08a','3ea6ff','d58cff','4fd8e0')[i%6])))
    else:
        r=np.random.default_rng(3)
        for j in range(4):
            for i in range(12):
                a=A(u,bu+.6+.04*(j*12+i));P.append(person((i-5.5)*1.85+(j%2)*.6,('man','woman')[(i+j)%2],TINTS[(i*2+j)%5],.6*a+.01,-3.9+j*1.45,-j*1.5))
        P.append(ribbon(2,(0,3.4,-4),.7,u*.5,GOLD))
    lab+=heads(u,c,('In twenty twenty-four','Nobel Prize in Chemistry, shared',58,GLD),('One half','one half: predicting shapes'),('The other half','the other half: the opposite trick'),('He and his','new proteins, not found in nature'),('One reads','recipe to shape…',60,SKY),('The other starts','…and shape to recipe',60,MINT),('More than two','200 million predicted shapes, free to all',56,GLD),('But remember','whose examples did it learn from?'),('Thousands of','decades of work, one protein at a time',56,GLD))
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab,bg=ROOM if u<rd or u>=bu else BLUE)
def s_guess(u,d,t,c):
    P=[dust(t)];lab=[];rs=c('The cat sat');yg=c('You guessed');ch=c('Chat programs');hd=c('Hide a piece');gu=hd+1.6;dt=c('Do that billions');dn=c('Now do the same');hl=c('Hide a letter');tr=c('One of these');nb=c('Nobody taught');it=c('It learned')
    if u<ch:
        if u<rs-.4:P.append(net((0,.1,0),u,1.2,1-K(u,rs-1.0,.5)))
        w='THE CAT SAT ON THE'.split();x=230;a=A(u,rs-.5)
        for i,q in enumerate(w):b=len(q)*48+50;lab+=[box(x+b/2,450,b,110,(236,232,250,255),A(u,rs-.4+i*.22),12),T(q,x+b/2,450,62,(24,28,52),A(u,rs-.4+i*.22),'ExtraBold',True)];x+=b+18
        k=A(u,rs+1.3);lab+=[box(x+110,450,220,110,(60,46,120,255),k,12,(255,214,110,255),5),T('?' if u<yg+.5 else 'MAT',x+110,450,62,GLD,k,'ExtraBold',True)]
        for i,(q,p) in enumerate((('MAT',.62),('SOFA',.2),('BED',.12),('MOON',.01))):a=A(u,yg+.6+.2*i);lab+=[T(q,600,610+i*66,42,WHT,a),box(700+400*p,610+i*66,800*p,34,(255,214,110,255) if i==0 else (110,150,235,255),a,8)]
    elif u<tr:
        dna=u>=dn;P.append(net((5.2,.1,0),u,1.12,1,speed=1.4 if u<dt or dna else 3.0));w=('THE','OLD','DOG','RAN','OFF') if not dna else ('ATG','GCT','TTT','GAA','ACT')
        n0=hl if dna else hd;v=max(0,u-n0);cy=(v/3.0)%1 if u<dt or dna else (v*1.2)%1;hid=1+int(v/3.0)%4 if u<dt or dna else 1+int(v*1.2)%4;sh=cy>.55
        for i,q in enumerate(w):
            y=260+i*118;m=i==hid and u>n0;lab+=[box(420,y,330,92,(60,46,120,255) if m and not sh else (236,232,250,255),1,12,(255,214,110,255) if m else None,5)]
            if dna:
                for j,l in enumerate(q):h=m and j==1 and not sh;lab.append(T('?' if h else l,330+j*90,y,58,(255,214,110) if m and not sh else tuple(int(e*.62) for e in HEXB[l]),1,'ExtraBold',True))
            else:lab.append(T('?' if m and not sh else q,420,y,56,(255,214,110) if m and not sh else (24,28,52),1,'ExtraBold',True))
        lab+=[T(('hide','guess','check','adjust')[min(3,int(cy*4))],720,520,46,GLD,A(u,n0) if u<dt or dna else 0),T('billions of times',800,520,46,GLD,A(u,dt,.5,dn-.1))]
    else:
        r=np.random.default_rng(7);P.append(net((5.6,.1,0),u,1.1,1,speed=2.0))
        for i in range(24):q=(u*.22+i/24)%1;x=-12+q*13.2;P.append(place(closed_book(('7a4bd0','2f8f86','b0486a','3a62c8','c98a3a')[i%5]),(x,2.6*np.sin(i*2.4)*(1-q**2*.8),-1.5+r.random()),.42*(1-.5*q),rot('y',.5)@rot('z',.2*np.sin(i+u))))
        lab+=[T('9,000,000,000,000 letters',W/2,215,56,GLD,A(u,tr+.8)),T('128,000 living things',scr(-5.4,0)[0],880,44,SOFT,A(u,tr+3)),T('patterns, not explanations',scr(5.4,0)[0],880,44,MINT,A(u,it))]
    lab+=heads(u,c,('There is another','another kind of AI'),('Read this','read this sentence'),('You guessed','you guessed the next word'),('Chat programs','chat programs learn like this'),('Hide a piece','hide, guess, check, adjust',62,GLD),('Do that billions','it picks up the patterns of a language',56),('Now do the','now do the same with DNA',62,GLD),('Hide a letter','hide a letter, guess it'),('One of these','trained on more than 9 trillion letters',54),('Nobody taught','nobody taught it what a gene is'),('It learned','it learned which letters go together',56),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_species(u,d,t,c):
    P=[dust(t)];lab=[];tk=c('Take one');dl=c('Some places');sm=c('But some letters');bc=c('Because when');ev=c('Evolution');so=c('So a letter');mo=c('A model that');sh=c('Show it');sp=c('The surprise is')
    R=('ATGGCATTTGAAACT','ATGGCTTTCGAAACA','ATGGCCTTTGAGACT','ATGGCGTTCGAAACG');N=('human','mouse','chicken','fish');w=88;x0=430
    y0=lerp(270,240,1);same=[len({r[i] for r in R})==1 for i in range(15)];typo=u>sh
    for j,(s,nm) in enumerate(zip(R,N)):
        y=270+j*120;a=A(u,tk+.6+.6*j);lab.append(T(nm,210,y,46,SOFT,a))
        for i,l in enumerate(s):
            hot=same[i];f=1.;g=K(u,sm,1.0)
            if u>sm and not hot:f=1-.72*g
            tp=typo and j==0 and i==4;l2='T' if tp else l
            v=a*(1 if not(u>dl and u<sm and hot) else .35);lab+=[box(x0+i*w,y,76,96,HEXB[l2]+(255,),v*f,10,(255,255,255,255) if g>.5 and hot and not tp else (255,60,80,255) if tp else None,5 if not tp else 9),T(l2,x0+i*w,y,58,(20,24,44),v*f,'ExtraBold',True)]
    if u>bc and u<ev:
        lab+=[T('a typo here was not passed on',W/2,790,48,ROSE,A(u,bc+1))]
    if u>=mo:
        s=K(u,sh+1.2,.6);bar=.12+.8*s+.02*np.sin(u*6);lab+=[T('surprise',330,800,46,GLD,A(u,mo)),box(1020,800,1100,50,(30,38,76,255),A(u,mo),14,(110,140,220,255),3),box(470+550*bar,800,1100*bar,44,(255,90,110,255) if s>.5 else (110,190,255,255),A(u,mo),12)]
    lab+=[T('unchanged for hundreds of millions of years',W/2,790,48,MINT,A(u,sm+1.0,.5,bc)),T('never changes = probably important',W/2,790,50,GLD,A(u,so,.5,mo))]
    lab+=heads(u,c,('Why would','why would that be useful?'),('Take one','one recipe, four animals'),('Some places','some places differ'),('But some','some letters never change',60,MINT),('Because when','a typo there was usually fatal'),('Evolution','evolution has done the experiment',58,GLD),('So a letter','so those letters matter'),('A model that','a model picks up on this'),('Show it','show it a typo there: surprise',58,ROSE),('The surprise is','the surprise is the signal',62,GLD),y=90)
    if u<tk+.4:P.append(helixH(26,0,0,r=1.5*(1-K(u,tk-.3,.6))+.001,spin=u*.4))
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_flags(u,d,t,c):
    P=[dust(t)];lab=[];so=c('It sorted');bf=c('Before that');th=c('That sounds');no=c('It is not');mk=c('The makers');lk=c('Likely is not');wr=c('A model can be');gp=c('Some groups');fl=c('A flag from');it=c('It tells a')
    if u<mk:
        n=20*50//5;k=K(u,so,2.5);cols=25;r=np.random.default_rng(5);v=r.random(200);w0=200
        for i in range(200):
            x=330+(i%25)*52;y=250+(i//25)*62;q=v[i];cc=(80,205,140) if q<.57 else (255,90,110) if q<.89 else (110,118,150);on=k*200>i;a=A(u,.4+.006*i,.3);lab.append(disc(x,y,20,(cc if on else (96,112,176))+(255,),a))
        lab+=[T('likely harmless 57%',480,800,42,MINT,A(u,so+.8)),T('likely harmful 32%',W/2,800,42,ROSE,A(u,so+1.4)),T('not sure 11%',1420,800,42,SOFT,A(u,so+2)),T('confirmed by people before: about 0.1%',W/2,880,44,GLD,A(u,bf+.6))]
    elif u<gp:
        P+=[person(-6.2,'woman','8fb8ff',1.3,-3.2),person(6.2,'man','ffd38a',1.3,-3.2)];lab+=screen(W/2,500,760,420)+[T('likely harmful',W/2,420,64,ROSE,1),T('87% sure',W/2,520,52,WHT,1),T('not a diagnosis',W/2,625,48,GLD,A(u,mk+1.2)),T('can be wrong',W/2,790,46,SOFT,A(u,wr))]
    elif u<fl:
        r=np.random.default_rng(9)
        for i in range(40):
            j=i//10;x=((i%10)-4.5)*2.2+(j%2)*.5;m=(i*7)%10<3;p=person(x,('man','woman')[(i+j)%2],TINTS[(i*3)%5],.62,-3.9+j*1.5,-j*1.5)
            if m:p[:,8:11]*=lerp(1,.12,K(u,gp+.6,1.5));p[:,11]*=lerp(1,.1,K(u,gp+.6,1.5))
            P.append(p)
        lab+=[T('missing data makes a weaker guess',W/2,215,46,ROSE,A(u,gp+1.6))]
    else:
        P.append(helixH(25,-.3,0,r=1.5,spin=u*.3,hl=[(.48,.52,RD,.9)]));P.append(glow([0,-.3,1.8],1.5,RD,.7));k=K(u,fl+.3,.8)
        P+=[cap([0,1.2,1.2],[0,1.2+2.2*k,1.2],.07,rgb('e6ecff'),.3)];x=np.linspace(0,1.9,20);yy=np.linspace(-.5,.5,8);X,Y=np.meshgrid(x,yy);
        if k>.05:P.append(surf(np.stack([X,2.9*k+Y*k,1.2+.14*np.sin(X*3+u*5)*X],-1),RD,.35,.2))
        lab+=[T('look here first',W/2,850,54,GLD,A(u,it))]
    lab+=heads(u,c,('In twenty twenty-three','2023: 71 million possible changes scored',54),('It sorted','89 percent sorted'),('Before that','people had confirmed one in a thousand',56),('That sounds','the end of the story?'),('It is not','it is not',64,ROSE),('The makers','not for diagnosis on its own'),('Likely is','likely is not certain',62,GLD),('A model can be','it learned from data people collected',56),('Some groups','some people are missing from the data',56),('A flag from','a flag is a hint',64,GLD),('It tells a','it tells a scientist where to look',58),y=90)
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def s_agents(u,d,t,c):
    P=[dust(t)];lab=[];an=c('An agent is');gl=c('It is given');hu=c('There are huge');sr=c('An agent can search');st=c('In one project');dz=c('They designed');mk=c('Then people made');bn=c('But notice');pp=c('People did')
    if u<hu:
        P.append(agent((-6.4*K(u,gl-.6,1.0),.2,0),1.9,u=u));S_=('goal','plan','use tools','check')
        for i,s in enumerate(S_):a=A(u,gl+.6*i+.2);lab+=tag(s,960+0,300+i*140,a,50,color=GLD if i==0 else WHT)+([seg(960,348+i*140,960,392+i*140,(120,150,230,255),6,a,0,18)] if i<3 else [])
        if u>gl+3:lab.append(poly([(1130,720),(1290,720),(1290,440),(1130,440)],None,A(u,gl+3),(120,150,230,255),5,False));lab.append(seg(1180,440,1125,440,(120,150,230,255),5,A(u,gl+3),0,18));lab.append(T('again, until done',1500,580,40,SOFT,A(u,gl+3)))
    elif u<st:
        P.append(shelves(-4));
        for i in range(5):a=A(u,sr-1+.3*i);P.append(agent((-8+4*i+1.5*np.sin(u*.7+i*2),2.5*np.sin(u*.5+i*1.9),.5),.62*a+.01,('7ad0ff','8fe0b0','ffb0d0','c9a8ff','ffd38a')[i],u+i))
        lab+=[T('public libraries of DNA, proteins and studies',W/2,192,44,GLD,A(u,hu+.4))]
    elif u<mk:
        N=('leader','biologist','programmer','critic');k=K(u,dz,1.5)
        a_=np.linspace(0,2*np.pi,60);P.append(place(np.concatenate([surf(np.stack(np.broadcast_arrays(np.linspace(0,3.0,8)[:,None]*np.cos(a_),0*a_,np.linspace(0,3.0,8)[:,None]*np.sin(a_)*.8),-1),rgb('2c3a78'),.15,.4),tube(np.stack([3*np.cos(a_),0*a_,2.4*np.sin(a_)],1),.09,ICE,.5)]),(0,-1.5,0),1,rot('x',.35)))
        for i,(x,y) in enumerate(((-6.6,1.2),(-3.1,2.4),(3.1,2.4),(6.6,1.2))):a=A(u,st+1+.4*i);P.append(agent((x,y,0),.85*a+.01,('ffd38a','8fe0b0','7ad0ff','ffb0d0')[i],u+i));lab.append(T(N[i],scr(x,0)[0],scr(0,y)[1]+130,38,SOFT,a))
        if k>0:P.append(ribbon(6,(0,-.6,.6),.62*k,u*.6,rgb('5fe0b0')));lab+=[T('a design for a small protein',W/2,880,46,MINT,A(u,dz+.8))]
    else:
        P+=[person(-7.6,'woman','8fb8ff',1.3,-3.0),person(7.6,'man','ffd38a',1.3,-3.0)];d_=fib(26);P+=[memb([0,-.4,0],1.9,rgb('ffb84a'),.45,[[7,1,2]]),cap(d_*1.86+[0,-.4,0],d_*2.4+[0,-.4,0],.12,rgb('ff8a3a'),.2),sph(d_*2.45+[0,-.4,0],.25,rgb('ff6a4a'),.3)]
        k=K(u,mk+1.2,2.2);P.append(ribbon(6,lerp(v3(0,5.5,1),v3(.25,2.65,1),k),.42,u*.6 if k<1 else 0,rgb('5fe0b0')));
        if k>.95:P.append(glow([.25,2.65,.4],1.3,GRN,.5))
        lab+=[T('set the goal',scr(-7.6,0)[0],875,44,GLD,A(u,bn+.8)),T('did the test',scr(7.6,0)[0],875,44,GLD,A(u,bn+1.4)),T('made and tested in a real laboratory',W/2,890,42,MINT,A(u,mk+1.5,.5,bn))]
    lab+=heads(u,c,('The newest','AI AGENTS',92,GLD),('An agent is','not only answers'),('It is given','a goal, a plan, tools, checks'),('There are huge','huge public libraries'),('An agent can search','searching day and night'),('In one project','a team of agents, each with a role',56),('They designed','they designed small proteins'),('Then people','then people tested them',60,MINT),('But notice','who set the goal? who did the test?',56),('People did','people did',70,GLD))
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab,bg=ROOM if hu<=u<st else BLUE)
def s_funnel(u,d,t,c):
    P=[dust(t)];lab=[];im=c('Imagine a');tp=c('At the top');ce=c('Then tests on');mo=c('Most ideas');sf=c('Then more tests');tr=c('Then trials');ev=c('Even among');ys=c('From start');ai=c('AI can make');sk=c('It cannot skip');rt=c('In twenty twenty-five');er=c('The early');nx=c('The next step');bg=c('It was a bigger')
    if u<rt:
        wd=1+.32*K(u,ai,1.5);lv=((2.9,6.2*wd,'ideas',tp),(1.2,3.7,'cells in a dish',ce),(-.4,2.3,'safety',sf),(-2.0,1.25,'trials with people',tr));k=A(u,im)
        for (y,w,nm,t0),(y2,w2) in zip(lv,[(l[0],l[1]) for l in lv[1:]]+[(-3.3,.7)]):
            on=u>t0
            for sx in (-1,1):P.append(tube(line3((sx*w-2.2,y,0),(sx*w2-2.2,y2,0),12),.11*k+.005,ICE if on else rgb('44548c'),.45 if on else .1))
            a=np.linspace(0,2*np.pi,50);P.append(tube(np.stack([w*np.cos(a)-2.2,y+.16*np.sin(a),.6*np.sin(a)],1),.05*k+.005,ICE if on else rgb('44548c'),.5 if on else .1));lab.append(T(nm,1660,scr(0,(y+y2)/2)[1],44,WHT,A(u,t0)))
        r=np.random.default_rng(4)
        for i in range(70):
            if u<tp:break
            v=((u-tp)*.13+i/70)%1;stop=(0.28,.28,.28,.5,.5,.72,.28,.5,.28,1.0)[i%10]
            if u-tp<v/.13:continue
            y=lerp(3.4,-4.2,v);w=np.interp(-y,[-2.9,-1.2,.4,2.0,3.3],[6.2*wd,3.7,2.3,1.25,.7]);x=(r.random()*2-1)*w*.8;f=1 if v<stop else max(0,1-(v-stop)*9)
            if f>0:P.append(sph([x-2.2,y,.3*np.sin(i)],.15*f+.005,GOLD if stop==1 else lerp(ICE,RD,1-f),.6*f))
        lab+=[T('about 9 in 10 fail here',1660,scr(0,-2.65)[1]+64,40,ROSE,A(u,ev)),T('10 to 15 years',1660,scr(0,-2.65)[1]+124,48,GLD,A(u,ys))]
    else:
        for i in range(71):
            a=A(u,rt+1.5+.025*i,.4);j=i//18;P.append(person((i%18-8.5)*1.2+(j%2)*.4,('man','woman')[(i+j)%2],TINTS[(i*3)%5],.45*a+.005,-3.9+j*1.3,-j*1.2)) if a>0 else None
        lab+=[T('71 people, one lung disease',W/2,330,46,SOFT,A(u,rt+2)),T('early result: promising',W/2,215,50,MINT,A(u,er,.5,nx)),T('next: a bigger test, not a cure',W/2,215,50,GLD,A(u,nx+.6))]
    lab+=heads(u,c,('So what happens','what happens to an AI’s idea?'),('Imagine a','imagine a funnel'),('At the top','thousands of ideas'),('Then tests on','tests on cells'),('Most ideas','most ideas stop here',58,ROSE),('Then more','tests for safety'),('Then trials','trials with people'),('Even among','even then, most fail',58,ROSE),('From start','from idea to medicine'),('AI can make','AI widens the top, and sorts it better',56,MINT),('It cannot skip','it cannot skip the rest',62,GLD),('In twenty twenty-five','2025: a drug designed with AI’s help',56),('The early','an early trial'),('The next step','what comes next?'),('It was a bigger','a finding is a lead, until tested',58,GLD))
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
def pencil(pos,s=1.,ang=0.):
    return place(np.concatenate([cap([0,.9,0],[0,4.6,0],.3,rgb('ffb53a'),.12),cap([0,4.7,0],[0,4.9,0],.31,rgb('c9d2e8'),.2),cap([0,5.1,0],[0,5.4,0],.3,rgb('ff7a90'),.15)]+[cap([0,.75-.15*i,0],[0,.65-.15*i,0],.26-.05*i,rgb('f0d0a0') if i<4 else rgb('2a2a3a'),.1) for i in range(5)]),pos,s,rot('z',ang))
def s_recap(u,d,t,c):
    P=[dust(t)];lab=[];n=c('Now a made-up');b=c('Still, something');fi=c('For the first');so=c('So the next');q=c('If we can find')
    if u<n:
        P.append(duplex(line3((10.3,-8,-2),(10.3,8,-2)),.9,u*.5))
        lab=glossary(u,[(c('Sequencing turns'),'sequencing','turns DNA into text'),(c('The reference is a'),'reference','a map to compare with'),(c('AI here means'),'AI, here','learning patterns from examples'),(c('A prediction is'),'prediction','a guess, with a confidence'),(c('And a finding'),'finding','a lead, until it is tested')],210,118)
    elif u<b:lab=news(u,n,'AI discovers cure for heart disease',270)+decode(u,[(c('AI usually'),'“AI”','a program that sorted a very long list'),(c('Discovers means'),'“discovers”','put something at the top of that list'),(c('And cure means'),'“cure”','the testing has not started yet')],510)
    else:
        k=K(u,fi,3.0);r=lerp(.45,1.5,k);P+=[helixH(27,-.8,0,r=r,spin=u*.3,hl=[(.485,.515,RD,.9*k)]),glow([0,-.8,r],1.0+.5*k,RD,.8*k)]
        if u>so-.5:P.append(pencil((.25,lerp(5,.95,K(u,so-.5,1.8))+.12*np.sin(u*2.5),1.7),.85,-1.0));P.append(glow([.25,1.1,1.9],.6,GOLD,.6*A(u,q)))
        lab+=[T('found',W/2,850,50,ROSE,A(u,fi+2.5))]
    lab+=heads(u,c,('Still, some','still, something has changed'),('For the first','one typo among three billion letters',56),('So the next','the next question'),('If we can find','can we fix it?',84,GLD))
    return out(np.concatenate(P),[0,.2,19],ap=1.0,lab=lab)
S=dict(open=s_open,shred=s_shred,reference=s_reference,folding=s_folding,alphafold=s_alphafold,nobel=s_nobel,guess=s_guess,species=s_species,flags=s_flags,agents=s_agents,funnel=s_funnel,recap=s_recap)
if __name__=='__main__':main(S)
