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
# ---------- a sleeping newborn on its back, head at -x, face up (+z), about 3 long ----------
from mini import unit,grid,sweep,stitches,blocks,lathe,torus
from film import rgb as _rgb,prim,cap,sph
def _S(d,e=.004):return np.clip(.5-d/e,0,1)
@lru_cache(None)
def _babyhead(skin,hair):
    """newborn head: large round skull, low small features, full cheeks, closed eyes with lashes, fine hair"""
    sk=rgb(SKIN[skin]);hr=rgb(HAIR[hair])
    P=[(ell((0,.045,-.025),(.318,.312,.335)),sk,.01),(ell((0,-.105,.045),(.262,.19,.235)),sk,.11),(ell((0,.045,.19),(.21,.13,.13)),sk,.07),(ell((0,-.236,.178),(.066,.044,.062)),sk,.06)]
    for q in (-1,1):
        P+=[(ell((q*.145,-.118,.165),(.112,.092,.112)),sk,.07),
            (ell((q*.114,-.035,.283),(.060,.037,.040)),sk,.022),
            (ell((q*.316,-.055,-.03),(.042,.088,.064)),sk,.022),
            (ell((q*.016,-.162,.277),(.026,.010,.017)),sk,.022),
            (ell((q*.027,-.106,.307),(.023,.019,.021)),sk,.014)]
    P+=[(cone((0,-.015,.29),(0,-.086,.322),.017,.023),sk,.04),(ell((0,-.096,.323),(.033,.028,.030)),sk,.024),(ell((0,-.183,.268),(.030,.011,.018)),sk,.03)]
    base=mesh(P,.0088,.05,None,.28,.003)
    def paint(v):
        x,y,z=v.T;n=len(v);col=np.tile(sk,(n,1)).astype(np.float32);ax=np.abs(x);f=(z>.15)
        rosy=np.exp(-((ax-.168)/.062)**2-((y+.128)/.048)**2)*f;col=_mix(col,col*np.array([1.10,.66,.66]),rosy*.55)
        col=_mix(col,col*np.array([1.06,.80,.80]),np.exp(-(x/.035)**2-((y+.10)/.03)**2)*f*.5+np.exp(-(x/.06)**2-((y+.245)/.04)**2)*f*.4+np.exp(-((ax-.335)/.03)**2-((y+.05)/.06)**2)*.8)
        col=_mix(col,col*np.array([1.02,.86,.87]),np.exp(-((ax-.114)/.055)**2-((y+.032)/.03)**2)*f*.45)
        u=ax-.114;w=np.clip(u/.052,-1.2,1.2)
        lid=np.abs(y-(-.052+.019*w*w))-.0064*np.clip(1.15-w*w*.55,0,1);col=_mix(col,_rgb('6a3228'),_S(lid)*(np.abs(w)<1.05)*f)
        col=_mix(col,col*np.array([.86,.72,.72]),_S(np.abs(y-(-.012-.008*w*w))-.0028,.006)*(np.abs(w)<.95)*f*.55)
        brow=np.abs(y-(.035-.014*w*w))-.006;col=_mix(col,hr*.55+sk*.45,_S(brow,.014)*(np.abs(w)<1.05)*f*.6)
        lip=_rgb('cc5c68');up=np.exp(-((ax-.018)/.026)**2-((y+.163)/.007)**2);lo=np.exp(-(x/.028)**2-((y+.181)/.008)**2)
        col=_mix(col,lip,np.clip((up+lo)*1.3,0,1)*(z>.25)*.9)
        ml=-.1735+5.5*x*x;col=_mix(col,_rgb('8a3a3c'),_S(np.abs(y-ml)-.0030,.005)*(ax<.056)*(z>.24)*.9)
        col=_mix(col,_rgb('8a4038'),_S(np.hypot((ax-.017)/1.5,y+.119)-.0045,.006)*(z>.29)*.4)
        # a soft down of hair where the strands grow
        sc=np.clip((y-(.075+.55*np.clip(z-.05,0,1)-.3*np.clip(-z,0,1)))/.09,0,1)
        sc=sc*(1-.0*ax);col=_mix(col,hr*.6+sk*.35,sc*.7*(.75+.5*_noise(v*[1,.4,1],38)))
        return col*(1+.045*(_noise(v,26)-.5))[:,None]
    base[:,8:11]=paint(base[:,1:4]);base[:,11]=80+.045
    o=[base]
    # eyelashes
    r=np.random.default_rng(6)
    def front(x,y):
        v=base[:,1:4];k=((v[:,0]-x)**2+(v[:,1]-y)**2<.012**2)&(v[:,2]>.1);return v[k,2].max() if k.any() else .3
    for q in (-1,1):
        for w in np.linspace(-.7,1.0,9):
            x=q*(.114+.052*w);y=-.055+.019*w*w;z=front(x,y);tip=np.array([x+q*.012*w,y-.010-.003*r.random(),z+.004])
            h_=cap([x,y,z],tip,.0022,_rgb('5a2a20'),.02);h_[:,12]=0;o.append(h_)
    # fine newborn hair, swirling out from the crown
    crown=unit(np.array([.04,.75,-.65]));v=base[:,1:4];nr=base[:,4:7]
    scalp=np.where((v[:,1]>.095+.55*np.clip(v[:,2]-.05,0,1)-.3*np.clip(-v[:,2],0,1))&((np.abs(v[:,0])<.29)|(v[:,1]>.12)))[0]
    i=r.choice(scalp,7000);p=v[i]+(r.random((7000,3))-.5)*.006;n=nr[i];d=unit(p-crown*.34);d=d-n*(d*n).sum(1,keepdims=True)
    d=unit(d+np.cross(n,d)*.5+(r.random((7000,3))-.5)*.5);L=.03+.045*r.random((7000,1));mid=p+d*L*.55+n*.007;end=p+d*L+n*.004+np.cross(n,d)*L*.3
    col=(hr*.55+sk*.38)*(.75+.6*r.random((7000,1)))
    for a,b in ((p,mid),(mid,end)):
        h_=cap(a,b,.0021,(1,1,1),.06);h_[:,8:11]=col;h_[:,12]=.08;o.append(h_)
    t=np.linspace(0,1,26);curl=np.stack([.015+.05*np.sin(t*4.2)*(1-t*.3),.35+.045*np.sin(t*2.6),.06+.19*t-.06*t*t*2],1)
    for k in range(9):
        off=(r.random(3)-.5)*.028;c=curl+off*(1-t[:,None]*.5);h_=cap(c[:-1],c[1:],.0022,(hr*.6+sk*.3)*(.9+.4*r.random()),.05);h_[:,12]=.08;o.append(h_)
    return np.concatenate(o)
def _fist(P,c,q,sk):
    """a tiny curled hand beside the head; q = side"""
    c=np.array(c,float);E=lambda o,r:ell(tuple(c+np.array(o)*[1,q,1]),r)
    C=lambda a,b,r1,r2:cone(tuple(c+np.array(a)*[1,q,1]),tuple(c+np.array(b)*[1,q,1]),r1,r2)
    P+=[(E((.0,0,0),(.125,.11,.085)),sk,.01)]
    for k in range(4):
        y=-.075+.052*k;l=1-.12*abs(k-1.4)/1.6
        P+=[(C((-.07,y,.03),(-.17*l,y,.062),.035,.03),sk,.012),(C((-.17*l,y,.062),(-.125*l,y+.004,.108),.03,.027),sk,.006),(C((-.125*l,y+.004,.108),(-.075*l,y+.006,.098),.027,.024),sk,.006)]
    P+=[(C((.02,-.095,.02),(-.075,-.115,.085),.045,.03),sk,.02),(C((-.075,-.115,.085),(-.12,-.06,.118),.03,.025),sk,.008)]
@lru_cache(None)
def _onesie(skin):
    sk=rgb(SKIN[skin]);on=rgb('ffe9ae')*1.0;P=[(ell((0,0,.02),(.56,.47,.39)),on,.01),(ell((.25,0,-.05),(.45,.43,.29)),on,.15)]
    hands=[];hands_at=((-.80,1,.30),(-.86,-1,.27))
    for hx,q,hz in hands_at:
        P+=[(cone((-.33,q*.33,.12),(-.24,q*.73,.14),.175,.15),on,.09),(cone((-.24,q*.73,.14),(hx+.2,q*.86,hz-.04),.15,.11),on,.045),(cone((hx+.22,q*.858,hz-.045),(hx+.19,q*.865,hz-.04),.122,.122),rgb('fff6e0'),.012)]
        _fist(hands,(hx,q*.875,hz),q,sk)
    def paint(p,n,col):
        x,y,z=p.T;m=(z>.2)*(np.abs(y)<.012)*(x<.3)*(x>-.33);col=_mix(col,col*.78,m*1.)
        for k in range(3):
            d=np.hypot(x+.25-.2*k,y-.045);col=_mix(col,rgb('fffdf6'),_S(d-.033,.012)*(z>.2));col=_mix(col,on*.6,_S(np.abs(d-.036)-.005,.008)*(z>.2))
        col=_mix(col,rgb('fff6e0'),_S(np.abs(np.hypot((x+.52)/1.1,y)-.24)-.032,.012)*(z>.12)*(x>-.54))
        return col*(1+.08*(_noise(p,9)-.5))[:,None]
    body=mesh(P,.019,.05,paint,.04,.004);body[:,11]=30+.05
    h=mesh(hands,.0085,.05,None,.22,.003);h[:,11]=80+.05
    return np.concatenate([body,h])
@lru_cache(None)
def _blanket():
    """a knitted blanket drawn up to the chest, lying over tummy and legs and spreading onto the mattress"""
    x=np.linspace(-.12,2.75,150);y=np.linspace(-1.42,1.42,140);X,Y=np.meshgrid(x,y)
    def mound(cx,cy,rx,ry,h):
        q=((X-cx)/rx)**2+((Y-cy)/ry)**2;return h*np.clip(1-q,0,1)**.55
    def soft(a,b,k=.06):h=np.clip(.5+.5*(a-b)/k,0,1);return b+(a-b)*h+k*h*(1-h)
    base=-.445
    z=mound(.25,0,.95,.86,.86)
    for cy in (-.25,.25):
        z=soft(z,mound(1.05,cy*.7,1.0,.62,.66),.3);z=soft(z,mound(1.85,cy*.7,.55,.46,.42),.3)
    ay=np.abs(Y);drape=.06*np.sin(ay*7.5+1.7*np.sin(X*2.1))*np.clip((ay-.55)*2,0,1)*np.clip((1.45-ay)*3,0,1)
    wr=.022*np.sin(X*6.5+Y*3.2+2*np.sin(Y*2.4))*np.clip(z*2,0,1)
    Z=base+.045+z+drape+wr
    P3=np.stack([X,Y+.05*np.sin(X*2.3)*(ay/1.42),Z],-1);col=np.tile(rgb('5fa3a8')*.95,(len(y),len(x),1))
    for x0,w,c in ((.75,.07,'f2e6c8'),(.98,.035,'f2e6c8'),(1.9,.07,'f2e6c8'),(2.13,.035,'f2e6c8')):col[np.abs(X-x0)<w]=rgb(c)*.85
    top=grid(P3,col,.04,.03);top[:,4:7]*=np.where(top[:,6:7]<0,-1,1);top[:,11]=70+.04
    edge=sweep(P3[:,3]+[0,0,.025],.135,.07,rgb('f4ead2')*.93,k=14,gloss=.04);edge[:,11]=20+.045
    o=[top,edge,stitches(P3[:,8]+[0,0,.075],rgb('d98a5a'),.07,.06,.012)]
    for row in (P3[1],P3[-2],P3[:,-2]):
        o.append(sweep(row,.05,.04,rgb('f4ead2')*.9,k=10,gloss=.04));o.append(stitches(row+[0,0,.042],rgb('d98a5a'),.07,.06,.011))
    return np.concatenate(o)
@lru_cache(None)
def baby(skin='light',hair='brown'):
    H=_babyhead(skin,hair).copy()
    # head axes: up is -x, face is +z; the head rolls a little to one side as a sleeper's does
    a,b=-.50,.16
    Rz=np.array([[np.cos(b),-np.sin(b),0],[np.sin(b),np.cos(b),0],[0,0,1]]);Ry=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
    M=(np.array([[0,-1,0],[1,0,0],[0,0,1]])@Rz@Ry).astype(np.float32);S=1.66;off=np.array([-1.12,0,.22],np.float32)
    H[:,1:4]=(H[:,1:4]@M.T)*S+off
    m=H[:,0]==5;H[m,4:7]=H[m,4:7]@M.T
    c=H[:,0]==1;H[c,4:7]=(H[c,4:7]@M.T)*S+off;H[H[:,0]<5,7]*=S
    return np.concatenate([H,_onesie(skin),_blanket()])
