"""Generic people with faces, hair, clothes and poses, and a sleeping baby. Nobody here is a likeness of a real person.
person(base, kind, tint, s, ...) picks a stable look from kind, tint and v; any part of the look can be set by name."""
import numpy as np,zlib
from functools import lru_cache
from shapes import rgb,cone,ell,hem,smin,mesh,_noise
SKIN=dict(fair='efb690',light='e3ab86',olive='cf9468',tan='b87a50',brown='8f5636',deep='6b3d28')
HAIR=dict(black='1c1614',dark='35221a',brown='5e3a24',red='8c4524',blond='c09a58',grey='a5a2a6')
STYLE=dict(man=('short','side','curly','crop','beard'),woman=('bob','long','bun','curls','tail'),boy=('side','curly','short'),toddler=('curly',),girl=('tail','bob','curls'))
FIT=dict(man=('jumper','shirt','jacket'),woman=('jumper','shirt','dress'),boy=('tee','jumper'),toddler=('jumper',),girl=('dress','tee'))
POSE=('rest','hip','clasp','talk')
def _mix(a,b,k):return a+(b-a)*np.asarray(k)[...,None]
def _carve(shape,cut):
    f,lo,hi=shape;g=cut[0];return (lambda p:np.maximum(f(p),-g(p))),lo,hi
def _yaw(P,a,c=(0,0,0)):
    if not a:return P
    M=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]],np.float32);c=np.array(c,np.float32)
    P=P.copy();P[:,1:4]=(P[:,1:4]-c)@M.T+c;P[:,4:7]=P[:,4:7]@M.T;return P
# ---------- head, centred on the skull, about .7 tall ----------
@lru_cache(None)
def head(skin,hair,style,child=False,asleep=False,h=.0125):
    sk,hr=rgb(SKIN.get(skin,skin)),rgb(HAIR.get(hair,hair));w=style in STYLE['woman'];ey=-.045 if child else .015;ex=.122 if child else .115
    jaw=(.25,.2,.235) if child else ((.215,.235,.225) if w else (.24,.25,.235))
    P=[(ell((0,.03,0),(.30,.335,.32)),sk,.01),(ell((0,-.15 if child else -.135,.045),jaw),sk,.09)]
    for q in (-1,1):
        P+=[(ell((q*.135,-.115,.17),(.105,.085,.1) if child else (.085,.075,.085)),sk,.08),(ell((q*.3,-.03,-.01),(.035,.085,.055)),sk,.03),
            (ell((q*ex,ey,.262),(.068,.052,.045)),sk,.025)]
    ny=ey-.085;P+=[(ell((0,ny,.315),(.036,.03,.036)),sk,.035)] if child else [(cone((0,.02,.285),(0,ny,.325),.022,.036),sk,.035),(ell((-.028,ny-.008,.3),(.022,.02,.025)),sk,.02),(ell((.028,ny-.008,.3),(.022,.02,.025)),sk,.02)]
    my=ny-.095
    P+=[(ell((0,my,.262 if not child else .262),(.062,.026,.03)),sk,.03)]
    face=ell((0,-.13,.36),(.262,.33,.30));cap_=lambda r=(.33,.36,.35),c=(0,.065,-.03):_carve(ell(c,r),face)
    if style in ('short','side','crop','beard'):
        P+=[(cap_((.318,.345,.34)) if style!='crop' else cap_((.308,.33,.332),(0,.055,-.02)),hr,.004)]
        if style!='crop':P+=[(ell((.07 if style=='side' else 0,.315,.09),(.22,.075,.15)),hr,.09)]
        if style=='side':P+=[(ell((-.17,.27,.12),(.13,.08,.15)),hr,.05)]
        if style=='beard':P+=[(_carve(ell((0,-.19,.06),(.245,.225,.235)),ell((0,-.06,.34),(.175,.125,.2))),hr,.012)]
    elif style=='baby':
        P+=[(_carve(ell((0,.075,-.03),(.312,.325,.325)),ell((0,-.2,.36),(.34,.42,.30))),hr*1.25,.02),(cone((-.03,.37,.13),(.06,.30,.245),.035,.012),hr*1.25,.05)]
    elif style in ('curly','curls'):
        big=style=='curls';d=np.array([[np.cos(a)*np.sqrt(1-z*z),z,np.sin(a)*np.sqrt(1-z*z)] for z,a in zip(np.linspace(1,-.55 if big else -.1,46),np.arange(46)*2.39996)])
        d=d[~((d[:,2]>.35)&(d[:,1]<.55))];R=np.array([.36,.37,.37] if big else [.315,.335,.32]);P+=[(cap_(),hr,.004)]
        P+=[(ell(q*R+[0,.06,-.03],(.095,)*3 if big else (.07,)*3),hr,.02) for q in d]
    else:
        P+=[(cap_((.335,.36,.355)),hr,.004),(_carve(ell((.07,.215,.16),(.25,.15,.16)),face),hr,.05),(_carve(ell((-.17,.2,.13),(.15,.15,.15)),face),hr,.03)]
        if style=='bob':P+=[(ell((q*.285,-.13,-.03),(.085,.27,.2)),hr,.05) for q in (-1,1)]+[(ell((0,-.1,-.2),(.28,.3,.16)),hr,.06)]
        if style=='long':P+=[(cone((q*.265,.02,-.05),(q*.27,-.5,.0),.115,.085),hr,.08) for q in (-1,1)]+[(ell((0,-.22,-.19),(.33,.44,.16)),hr,.09)]
        if style=='bun':P+=[(ell((0,.38,-.2),(.16,.15,.15)),hr,.03)]
        if style=='tail':P+=[(ell((.0,.16,-.37),(.1,.1,.1)),hr,.03),(cone((0,.12,-.42),(.2,-.42,-.3),.1,.05),hr,.04)]
    lip=_mix(sk*.72,rgb('c4414c'),np.array(.55 if w else .22));iris=rgb('4a2f1c' if skin not in('fair','light') or hair in('black','dark') else '3f6f8f');lum=sk.mean()
    def paint(p,n,col):
        x,y,z=p.T;f=(z>.16);ax=np.abs(x);isskin=np.exp(-np.linalg.norm(col-sk,axis=1)*(9/max(lum,.1))*.5)
        blush=np.exp(-((ax-.15)/.06)**2-((y-(ey-.11))/.045)**2)*f*isskin;col=_mix(col,col*np.array([1.12,.74,.72]),blush*(.8 if child else .45))
        sx=np.where(x<0,-1,1);u=(x-sx*ex);v=y-ey;hw=.06 if not child else .062;hh=.036 if not child else .046
        S=lambda d,e=.006:np.clip(.5-d/e,0,1)
        if asleep:
            arc=np.abs(v+.012-.55*(u/hw)**2*.03)-.008;col=_mix(col,rgb('3a2018'),S(arc)*(np.abs(u)<hw)*f)
            for o in (-.035,0,.035):col=_mix(col,rgb('3a2018'),S(np.abs(u-o*1.1+ (v+.02)*o*8)-.004)*(v<-.012)*(v>-.036)*f*.8)
        else:
            up=hh*(1-(u/hw)**2);lo=-hh*.8*(1-(u/hw)**2);inside=np.minimum(up-v,v-lo);m=S(-inside)*(np.abs(u)<hw)*f
            r=np.hypot(u,v-.002);ir=.031 if not child else .037
            eye=_mix(np.broadcast_to(rgb('f7f4f2'),col.shape),iris,S(r-ir));eye=_mix(eye,rgb('0a0708'),S(r-ir*.52));eye=_mix(eye,np.array([1.3,1.3,1.3]),S(np.hypot(u-.012,v-.014)-.0085))
            eye=eye*(1-.35*np.clip((v-up+.016)/.016,0,1))[:,None];col=_mix(col,eye,m)
            lash=np.abs(v-up-.003)-(.0085 if w or child else .006);col=_mix(col,rgb('1a0f0c'),S(lash)*(np.abs(u)<hw*1.06)*f)
            col=_mix(col,col*.72,S(np.abs(v-up-.022)-.003)*(np.abs(u)<hw)*f*.6)
        by=ey+(.092 if child else .088);bw=.07;arch=by+.012-.03*(u/bw)**2;t=(.008 if child or w else .0125)*(1.1-.5*(u*sx/bw).clip(-1,1))
        col=_mix(col,_mix(hr,sk*.45,np.array(.35)),S(np.abs(y-arch)-t)*(np.abs(u)<bw)*f*isskin*(.45 if asleep else .95))
        mw=.05 if child else .078;ml=my+.35*x*x/mw*(1.0);on=(ax<mw)*f*(z>.2);th=(.02 if w or child else .014)*np.sqrt(np.clip(1-(x/mw)**2,0,1))
        col=_mix(col,lip,S(np.abs(y-ml+.002)-th)*on*.9);col=_mix(col,sk*np.array([.3,.16,.15]),S(np.abs(y-ml)-.0042)*on)
        nost=S(np.hypot((ax-.019)/1.3,y-(ny-.02))-.006)*(z>.28);col=_mix(col,sk*.35,nost*.8)
        strand=1+.35*(_noise(p*[1,.35,1],34)-.5);dark=np.linalg.norm(col-hr,axis=1)<np.linalg.norm(sk-hr)*.35
        return np.where((dark&~(f&(y<.12)&(ax<.2)))[:,None],col*strand[:,None],col)
    return mesh(P,h,.07,paint,.12,.003)
# ---------- body ----------
def _limbs(kind):
    if kind=='toddler':return dict(hs=2.35,hy=3.1,sy=1.98,sh=.5,ch=.44,wa=1.35,wr=.43,hp=.95,kn=.28,an=-.36,ar=.145,lr=.21,up=.42,fo=.4)
    if kind in('boy','girl'):return dict(hs=1.72,hy=3.36,sy=2.5,sh=.42,ch=.33,wa=1.75,wr=.29,hp=1.36,kn=.42,an=-.38,ar=.105,lr=.15,up=.52,fo=.5)
    if kind=='woman':return dict(hs=1.18,hy=3.6,sy=2.92,sh=.43,ch=.31,wa=2.2,wr=.235,hp=1.72,kn=.6,an=-.42,ar=.092,lr=.165,up=.72,fo=.66)
    return dict(hs=1.22,hy=3.64,sy=2.95,sh=.55,ch=.40,wa=2.15,wr=.325,hp=1.72,kn=.6,an=-.42,ar=.12,lr=.19,up=.76,fo=.7)
@lru_cache(None)
def _body(kind,skin,fit,pose,tint,build,h):
    b=_limbs(kind);sk=rgb(SKIN.get(skin,skin));tn=rgb(tint);w=kind in('woman','girl');sy,sh=b['sy'],b['sh'];g=1.45 if build=='strong' else 1.
    top=dict(jumper=tn*.42+.02,shirt=tn*.3+.32,tee=tn*.55+.03,dress=tn*.42+.02,jacket=tn*.1+rgb('343850')*.9,coat=rgb('eef1f6')*.85,habit=rgb('3a2e2a'))[fit]
    leg=rgb(('3b4668','4a4356','5a4a3c','2f4650')[zlib.crc32(tint.encode())%4]);shoe=rgb('2a1d1a') if fit!='tee' else rgb('e4e6ee');skirt=fit in('dress','habit') or (w and fit=='coat' and False)
    sh=sh*(1.14 if g>1 else 1);c1=.17;P=[(cone((0,b['hy']-.2*b['hs'],-.02),(0,sy+.02,-.02),.1*b['hs'],.125 if kind!='man' else .15),sk,.01)]
    fl=lambda r,y0,y1:(ell((0,(y0+y1)/2,0),(r,(y1-y0)/2,r*.72)))
    P+=[(cone((-sh+.17,sy,-.01),(sh-.17,sy,-.01),c1*(1+.25*(g-1)),c1*(1+.25*(g-1))),top,.05),(fl(b['ch']*(1.12 if g>1 else 1.05),b['wa']-.05,sy+.16),top,.14),(fl(b['wr'],b['hp']-.25,sy-.25),top,.12)]
    if w and kind=='woman':P+=[(ell((q*.13,sy-.33,.15),(.13,.13,.11)),top,.1) for q in (-1,1)]
    hipw=b['wr']*(1.22 if w else 1.0)
    if build=='expecting':P+=[(ell((0,b['wa']-.08,.2),(.29,.36,.33)),top,.12)]
    # arms: shoulder, elbow, wrist
    ps=dict(rest=[((.13,-1,-.06),(.03,-1,.22))]*2,hip=[((.13,-1,-.06),(.03,-1,.22)),((.62,-.8,-.12),(-.72,-.55,.42))],clasp=[((.14,-1,.08),(-.52,-.28,.72))]*2,talk=[((.12,-1,-.05),(.03,-1,.25)),((.2,-1,.12),(.22,.52,.8))],
            float=[((.75,-.15,.2),(.8,.35,.1))]*2,point=[((.12,-1,-.05),(.03,-1,.25)),((.75,-.45,.25),(.92,.32,.25))],hold=[((.14,-1,.1),(-.3,.12,.9))]*2,wave=[((.12,-1,-.05),(.03,-1,.25)),((.8,-.5,.1),(.2,1,.15))])['rest' if pose[:4]=='walk' else pose]
    step=int(pose[4:])/8*2*np.pi if pose[:4]=='walk' else None
    if step is not None:ps=[((.75,-.55,.1),(.35,.75,.35))]*2 if kind=='toddler' else [((.13,-1,-.5*q*np.sin(step)),(.03,-1,.35-.5*q*np.sin(step))) for q in(-1,1)]
    bare=fit=='tee' or(fit=='dress' and w);ar=b['ar']*(1.38 if g>1 else 1)
    for q,(d1,d2) in zip((-1,1),ps):
        n=lambda d:np.array(d)*[q,1,1]/np.linalg.norm(d);S_=np.array([q*(sh-.06),sy-.02,-.01]);E=S_+n(d1)*b['up'];W_=E+n(d2)*b['fo'];D=n(d2);cl=sk if bare else top
        if fit=='habit':P+=[(cone(S_,E,.15,.15),top,.1),(cone(E,W_-D*.05,.15,.2),top,.05)]
        else:
            P+=[(cone(S_,(S_+E)/2 if bare else E,ar*1.18,ar*.95),top,.08)]+([(cone((S_+E)/2,E,ar*.82,ar*.72),sk,.01)] if bare else [])
            if g>1:P+=[(ell((S_+E)/2+[0,.02,.04],(ar*1.25,.24,ar*1.25)),sk if bare else top,.06)]
            P+=[(cone(E,W_,ar*(.78 if bare else .92),ar*.64),cl,.03)]
            if not bare:P+=[(cone(W_-D*.05,W_-D*.01,ar*.74,ar*.74),top*1.15,.01)]
        z=ar/.12;side=np.cross(D,[0,0,1.]);side=side/(np.linalg.norm(side)+1e-6);z=z if g==1 else 1.05
        P+=[(cone(W_,W_+D*.05,.05*z,.055*z),sk,.02),(cone(W_+D*.07-side*.02,W_+D*.15,.066*z,.06*z),sk,.03)]
        for k in range(3):P.append((cone(W_+D*.15+side*(k-1)*.042*z,W_+D*(.29-.02*abs(k-1))+side*(k-1)*.045*z,.026*z,.021*z),sk,.012))
        P.append((cone(W_+D*.06+np.array([-q*.03,0,.035]),W_+D*.17+np.array([-q*.075,0,.06]),.028*z,.022*z),sk,.02))
    hem_y=None
    if skirt or fit=='coat':
        hem_y=-.42 if fit=='habit' else(b['kn']-.02 if fit=='dress' else b['kn']+.05);r1=.46 if fit=='habit' else(.44 if kind=='woman' and fit=='dress' else .42 if fit=='dress' else .37)
        P.append((hem(cone((0,b['wa']-.1,0),(0,hem_y-r1*.4,0),b['wr']*.95,r1),hem_y),top,.12))
    else:P.append((fl(hipw,b['hp']-.32,b['hp']+.3),leg,.03))
    for q in (-1,1):
        kx=q*(.17 if kind!='woman' else .14);ax_=q*(.2 if kind!='woman' else .15)+(.05 if q>0 else 0);kz=.05 if q>0 else 0;lr=b['lr'];c=sk if fit=='dress' else leg;az=0.;an=b['an'];kn=b['kn']
        if step is not None:w_=step+(q>0)*np.pi;L_=(b['hp']-b['an'])*.24;lift=max(0,np.cos(w_));kz=L_*(.55*np.sin(w_)+.35*lift);az=L_*np.sin(w_)-.05*lift;an+=.09*(b['hp']-b['an'])*lift;kn+=.03*lift
        if fit!='habit':
            if fit=='dress':P+=[(cone((kx,kn+.35,0),(kx,kn,kz),.12,.1),c,.02),(cone((kx,kn,kz),(ax_,an,az),.098,.058),c,.03),(ell((kx,b['kn']-.38,-.02),(.085,.24,.09)),c,.05)]
            else:P+=[(cone((q*.13,b['hp']-.05,0),(kx,kn,kz),lr,lr*.74),c,.08),(cone((kx,kn,kz),(ax_,an+.02,az),lr*.74,lr*.6),c,.06)]
        P+=[(ell((ax_+q*.02,an-.07,az+.09),((.088,.075,.19) if kind!='toddler' else (.13,.1,.21))),shoe,.02)]
    if fit=='habit':P+=[(ell((0,sy+.1,-.02),(.3,.13,.26)),top*1.25,.03),(ell((0,sy+.05,-.24),(.24,.24,.13)),top*1.2,.05)]
    if fit=='jumper':P.append((ell((0,sy+.135,-.02),(.17,.05,.16)),top*1.25,.015))
    def paint(p,n,col):
        x,y,z=p.T;front=(n[:,2]>.1)&(z>0);S=lambda d,e=.034:np.clip(.5-d/e,0,1);ax=np.abs(x)
        if fit in('jacket','coat'):
            low=b['wa']+(.12 if fit=='jacket' else -3);d=ax-(np.maximum(0,(y-low)*.27) if fit=='jacket' else .1);m=S(d)*front*(y<sy+.17)*(y>(b['wa']-.0 if fit=='jacket' else hem_y));under=rgb('e6e8f0')*.85 if fit=='jacket' else np.where((y>b['wa']-.12)[:,None],tn*.35+.05,leg)
            m=m*(np.linalg.norm(col-sk,axis=1)>.02)*(ax<sh-.12);col=_mix(col,under,m)
            if fit=='jacket' and kind=='man':col=_mix(col,tn*.45,S(ax-.035-.012*(sy-y))*front*(y<sy+.08)*(y>low))
            col=_mix(col,col*.55,S(np.abs(d-.012)-.006)*front*(y<sy+.12)*(y>(b['wa'] if fit=='jacket' else hem_y+.05)))
            col=_mix(col,col*.7,S(np.abs(d-.10)-.006)*front*(y<sy+.08)*(y>sy-.5)*(ax<.3))
            if fit=='coat':col=_mix(col,col*.7,S(np.abs(y-(b['wa']-.18))-.008)*front*(ax>.16)*(ax<.3))
        if fit=='shirt':
            col=_mix(col,sk,S(ax-(y-(sy-.03))*.7)*front*(y<sy+.17)*(y>sy-.03));col=_mix(col,col*.62,S(ax-.006)*front*(y<sy-.04)*(y>b['hp']))
            col=_mix(col,rgb('ffffff')*.9,S(np.abs(ax-(y-(sy-.03))*.7-.035)-.022)*front*(y<sy+.15)*(y>sy-.04)*.8)
            for k in range(5):col=_mix(col,rgb('fff6e8'),S(np.hypot(x,y-(sy-.17-.19*k))-.015)*front)
        if fit in('tee','dress'):col=_mix(col,sk,S(np.hypot(x/1.25,y-(sy+.18))-.15)*(z>-.05)*(y>sy-.05))
        if fit=='tee':col=_mix(col,rgb('fff3d6')*.8,S(np.abs(y-(sy-.36))-.05)*(np.linalg.norm(col-top,axis=1)<.03)*(ax<b['ch']+.02))
        if fit=='dress':col=_mix(col,top*.55,S(np.abs(y-(b['wa']-.02))-.035)*(ax<b['wr']+.1)*(np.linalg.norm(col-sk,axis=1)>.05))
        if fit=='habit':col=_mix(col,rgb('d9cdb0')*.8,S(np.abs(y-b['wa']+.06)-.03)*(ax<.42))
        fold=1+.16*(_noise(p*[1,.25,1],7)-.5)+.12*(_noise(p,3.2)-.5);rim=np.clip(1-np.abs(n[:,2]),0,1)**3*np.clip(n[:,0]*.7+n[:,1]*.4+.5,0,1)
        return col*fold[:,None]+tn*(rim*.45)[:,None]
    return mesh(P,h,.05,paint,.06,.004)
@lru_cache(300)
def _person(kind,tint,v,far,look):
    o=dict(look);r=np.random.default_rng(zlib.crc32(f'{kind}{tint}{v}'.encode()));pick=lambda a:a[int(r.integers(len(a)))]
    skin,style,fit,pose=pick(list(SKIN)),pick(STYLE[kind]),pick(FIT[kind]),pick(POSE);hair=pick(('black','dark','brown') if skin in('tan','brown','deep') else ('black','dark','brown','red','blond','grey') if kind in('man','woman') else ('dark','brown','red','blond'))
    skin,hair,style,fit,pose=(o.get(k,d) for k,d in (('skin',skin),('hair',hair),('style',style),('fit',fit),('pose',pose)));turn=o.get('turn',(-.22,0,.18)[int(r.integers(3))])
    b=_limbs(kind);H=head(skin,hair,style,kind in('boy','girl','toddler'),False,(.0125,.016,.024)[far]).copy();H=_yaw(H,turn);H[:,1:4]=H[:,1:4]*b['hs']+np.array([0,b['hy'],.02],np.float32)
    return np.concatenate([_body(kind,skin,fit,pose,tint,o.get('build',''),(.02,.028,.045)[far]),H])
def person(base,kind,tint,s=1.0,v=0,detail=None,yaw=0.,**look):
    """kind: man, woman, boy, girl, toddler. look: skin, hair, style, fit, pose, turn (head), build. yaw turns the whole figure.
    detail 0 is the finest mesh, 2 the coarsest (chosen from the size when not given; set it when the size changes)."""
    P=_yaw(_person(kind,tint,v,(2 if s<.7 else 1 if s<1.05 else 0) if detail is None else detail,tuple(sorted(look.items()))),yaw).copy();P[:,1:4]=P[:,1:4]*s+np.array(base,np.float32);return P
# ---------- a sleeping baby on its back, head at -x, face up (+z), about 3 long ----------
@lru_cache(None)
def _onesie(skin):
    sk=rgb(SKIN[skin]);on=rgb('ffeeb8')*1.05;P=[(ell((0,0,.02),(.62,.5,.4)),on,.01),(ell((.2,0,-.05),(.4,.44,.27)),on,.15)]
    for q in (-1,1):
        P+=[(cone((-.36,q*.34,.12),(-.3,q*.72,.16),.17,.15),on,.08),(cone((-.3,q*.72,.16),(-.66,q*.86,.26),.15,.115),on,.05),(cone((-.66,q*.86,.26),(-.69,q*.87,.27),.125,.125),on*1.12,.01),
            (ell((-.83,q*.88,.3),(.135,.125,.12)),sk,.02)]+[(ell((-.9-.02*(k==1),q*(.80+.055*k),.375),(.05,.034,.045)),sk,.012) for k in range(4)]+[(ell((-.80,q*.755,.345),(.075,.036,.04)),sk,.015)]
    def paint(p,n,col):
        x,y,z=p.T;m=(z>.2)*(np.abs(y)<.02)*(x<.3);col=_mix(col,col*.72,m*1.)
        for k in range(3):col=_mix(col,rgb('ffffff')*.95,np.clip((.035-np.hypot(x+.28-.2*k,y-.045))/.01,0,1)*(z>.2))
        return col*(1+.1*(_noise(p,6)-.5))[:,None]
    return mesh(P,.02,.08,paint,.08,.004)
@lru_cache(None)
def _blanket():
    """soft blanket over tummy, knees and feet, turned back at the top"""
    a,b=rgb('7fb4ee')*.85,rgb('f1f5ff')*.92;P=[(ell((.92,0,-.02),(1.32,.9,.57)),a,.01),(ell((.95,.24,.2),(.34,.24,.3)),a,.22),(ell((1.0,-.24,.2),(.34,.24,.3)),a,.22),(ell((1.85,.2,.12),(.17,.15,.26)),a,.2),(ell((1.85,-.2,.12),(.17,.15,.26)),a,.2),(ell((1.1,0,-.3),(1.3,1.12,.2)),a,.3)]
    P+=[(cone((-.02,y0,z0),(-.02,y1,z1),.12,.12),b,.05) for y0,z0,y1,z1 in ((-.72,.04,-.36,.31),(-.36,.31,0,.4),(0,.4,.36,.31),(.36,.31,.72,.04))]
    def paint(p,n,col):
        x,y,z=p.T;body=x>.14;g=np.clip((.06-np.abs(((x*2.6)%1)-.5))/.03,0,1)*body;col=_mix(col,rgb('dcebff')*.9,g*.75)
        f=.13*np.sin(y*9+2.4*np.sin(x*2.2)+x*4)*_noise(p,2.5);return col*(1+f+.08*(_noise(p,8)-.5))[:,None]
    q=lambda s:s;return mesh(P,.026,.08,paint,.05,.01)
@lru_cache(None)
def baby(skin='light',hair='brown'):
    H=head(skin,hair,'baby',True,True,.0125).copy();a=np.array(H[:,1:4]);n=np.array(H[:,4:7])
    # head axes: up is -x, face is +z
    f=lambda v:np.stack([-v[:,1],v[:,0],v[:,2]],1)
    H[:,1:4]=f(a)*1.62+np.array([-1.1,0,.24],np.float32);H[:,4:7]=f(n);return np.concatenate([H,_onesie(skin),_blanket()])
