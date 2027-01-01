export const COMMON=`
float h1(float n){return fract(sin(n*127.1)*43758.5453);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);float n=dot(i,vec3(1.,57.,113.));
 return mix(mix(mix(h1(n),h1(n+1.),f.x),mix(h1(n+57.),h1(n+58.),f.x),f.y),mix(mix(h1(n+113.),h1(n+114.),f.x),mix(h1(n+170.),h1(n+171.),f.x),f.y),f.z);}
`;
// shared per-object uniforms: draw-in sweep, dissection window, morph rig
export const OBJ=`
uniform float uDraw; uniform vec3 uSweep; uniform float uOpen; uniform vec3 uOpenC; uniform float uSeed; uniform float uPeek; uniform vec3 uPeekC;
// 0..1+ : how long ago the pen reached this point
float penAt(vec3 p){return uDraw-(dot(p,uSweep)+.5)-.16*(vn(p*.9+uSeed)-.5)*length(uSweep)*8.;}
float openAt(vec3 p){float j=1.1*(vn(p*.75+3.)-.5)+.22*(vn(p*2.6)-.5); return min(distance(p,uOpenC)+j-uOpen,distance(p,uPeekC)+.5*j-uPeek);}
`;
export const MORPH=`
uniform float uM; uniform mat3 uR0; uniform float uSA; uniform vec3 uCB;
float mAt(vec3 a){float d=clamp(.5-a.y,0.,1.);float x=clamp(uM*1.45-d*.45,0.,1.);return x*x*(3.-2.*x);}
`;
// mo: 'part' (brain), 'prop' (name-picture on the page), 'morph' (picture that becomes the organ); sl: cortex / brainstem areas
export const MESH_V=(mo,sl)=>`
precision highp float; ${COMMON} uniform float uBias; uniform vec3 uRigP; uniform mat3 uRigR; uniform float uRigS;
${mo==='morph'?'attribute vec3 pb; attribute vec4 na; attribute vec4 nb;'+MORPH:mo==='prop'?'attribute vec4 n4; attribute vec4 c4; varying vec3 vC;':'attribute float ao;'}
${sl?'attribute vec4 sl0; attribute vec4 sl1; varying vec4 vS0,vS1;':''}
varying vec3 vN,vV,vP; varying float vAo;
void main(){ ${sl?'vS0=sl0;vS1=sl1;':''}
${mo==='morph'?`float m=mAt(position); vec3 q=mix(uR0*(position*uSA),pb-uCB,m); vec3 n=normalize(mix(uR0*na.xyz,nb.xyz,m)); vAo=mix(na.w,nb.w,m);
 vP=position*8.; vec3 w=uRigP+uRigR*(q*uRigS); n=uRigR*n;`:mo==='prop'?`vec3 w=uRigP+uRigR*(position*uRigS); vec3 n=uRigR*n4.xyz; vAo=n4.w; vP=position; vC=c4.rgb;`:`vec3 w=position; vec3 n=normal; vAo=ao; vP=w;`}
 vN=mat3(viewMatrix)*n; vec4 v=viewMatrix*vec4(w,1.); vV=v.xyz; gl_Position=projectionMatrix*v; vec4 zb=projectionMatrix*vec4(v.xy,v.z+uBias,1.); gl_Position.z=zb.z/zb.w*gl_Position.w; }`;
export const G_F=(mo,sl)=>`
precision highp float; precision highp int;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2;
varying vec3 vN,vV,vP; varying float vAo; ${COMMON}${OBJ} ${mo==='prop'?'varying vec3 vC;':''} ${sl?'varying vec4 vS0,vS1; uniform vec3 uSC[8]; uniform float uSA8[8]; uniform vec3 uSB[8]; uniform float uSR[8];':''}
uniform vec3 uTint; uniform float uAmt,uBloom,uGold,uCrease,uFade; uniform vec3 uBC;
void main(){ float op=openAt(vP); if(op<0.)discard; vec3 n=normalize(vN); if(dot(n,vV)>0.)n=-n;
 float pen=smoothstep(.0,.10,penAt(vP)); if(pen<=0.)discard;
 float d=distance(vP,uBC)+.9*(vn(vP*1.7+9.)-.5)+.35*(vn(vP*5.)-.5); float jn=.9*(vn(vP*1.7+9.)-.5)+.35*(vn(vP*5.)-.5); float a=uAmt*smoothstep(0.,.55,uBloom-d); vec3 tc=uTint; ${mo==='prop'?'tc=vC;':''}
 ${sl?'for(int i=0;i<8;i++){ if(uSA8[i]<.004)continue; float k=i<4?vS0[i]:vS1[i-4]; float e=uSA8[i]*smoothstep(.40,.60,k+.10*(vn(vP*2.3+3.)-.5))*smoothstep(0.,.55,uSR[i]-distance(vP,uSB[i])-jn); float na=e+a*(1.-e/max(uSA8[i],.01)); tc=na>.001?mix(tc,uSC[i],e/max(na,e)):tc; a=na; }':''}
 o0=vec4(n.xy,100.+vV.z,vAo); o1=vec4(tc*a,a); o2=vec4(pen*uFade,uGold*a,uCrease,1.); }`;
export const D_F=`
precision highp float; varying vec3 vN,vV,vP; varying float vAo; ${COMMON}${OBJ}
void main(){ if(openAt(vP)<0.)discard; if(penAt(vP)<=0.)discard; gl_FragColor=vec4(0.,0.,0.,1.); }`;
export const STROKE_V=(mo)=>`
precision highp float; ${COMMON}${OBJ} uniform float uBias; uniform vec3 uRigP; uniform mat3 uRigR; uniform float uRigS;
attribute vec4 n4; attribute vec4 t4; attribute vec4 mi;
${mo==='morph'?'attribute vec3 pb; attribute vec4 nb; attribute vec4 tb; attribute vec4 ki;'+MORPH:''}
uniform vec2 uRes; uniform float uPx,uStep,uW,uTone,uFade; varying float vI;
void main(){
 float s=mi.x,pr=mi.y,r=mi.z,ao,kind,side=sign(n4.w),setw=1.; vec3 w,n,t,lp;
${mo==='morph'?`float m=mAt(position); vec3 q=mix(uR0*(position*uSA),pb-uCB,m); n=uRigR*normalize(mix(uR0*n4.xyz,nb.xyz,m)); t=uRigR*mix(uR0*t4.xyz*uSA*.12,tb.xyz*.8,m);
 w=uRigP+uRigR*(q*uRigS); lp=position*8.; ao=mix(ki.x,ki.y,m); kind=floor(t4.w*127.+.5); setw=mi.w<.5?1.-smoothstep(.35,.85,m):smoothstep(.3,.8,m);`
:mo==='prop'?`w=uRigP+uRigR*(position*uRigS);n=uRigR*n4.xyz;t=uRigR*t4.xyz*uRigS;lp=position;ao=mi.w;kind=floor(t4.w*127.+.5);`:`w=position;n=n4.xyz;t=t4.xyz;lp=w;ao=mi.w;kind=floor(t4.w*127.+.5);`}
 vec4 v=viewMatrix*vec4(w,1.); vec3 N=normalize(mat3(viewMatrix)*n),T=mat3(viewMatrix)*t; vec3 V=normalize(-v.xyz); float f=dot(N,V);
 vec3 L=normalize(vec3(-.52,.68,.52)); float nl=dot(N,L); 
 float dark=1.-smoothstep(-.55,.98,nl); dark=clamp(dark*.82+.80*pow(1.-ao,1.3)-.08+.14*pow(1.-max(f,0.),2.),0.,1.15)*uTone;
 float wd;
 if(kind<.5) wd=smoothstep(pr*.44+.06,pr*.44+.44,dark)*(.42+1.5*dark);
 else if(kind<1.5) wd=smoothstep(.68+pr*.28,1.0+pr*.25,dark)*1.05;
 else if(kind<2.5) wd=smoothstep(.25+.3*pr,.8+.2*pr,1.-ao+.25*dark)*2.3;
 else wd=1.55+.5*dark;
 float pen=penAt(lp)-.06-.10*r; float gr=clamp(pen/.16,0.,1.); float e=gr*1.02; // the stroke grows along its own length
 float tp=kind>2.5? smoothstep(0.,.10,s)*smoothstep(0.,.22,e-s) : pow(smoothstep(0.,.28,s),.7)*smoothstep(0.,.5,min(e,1.)-s+ (gr>=1.?.02:0.));
 wd*=tp*setw*smoothstep(.02,.25,f)*uFade*uW; wd*=smoothstep(.02,.30,openAt(lp));
 wd*=.86+.28*h1(r*91.+uStep*.37+floor(s*3.));
 vec4 c=projectionMatrix*v; vec4 zb=projectionMatrix*vec4(v.xy,v.z+uBias,1.); c.z=zb.z/zb.w*c.w; vec4 c2=projectionMatrix*(v+vec4(T*.02,0.)); vec2 dir=(c2.xy/c2.w-c.xy/c.w)*uRes; float l=length(dir); dir=l>1e-5?dir/l:vec2(1.,0.);
 vec2 nrm=vec2(-dir.y,dir.x); float wob=(vn(vec3(s*2.2+r*40.,r*77.,uStep*1.7))-.5)*1.1;
 if(wd<.05)wd=0.; c.xy+=(nrm*(side*max(wd,0.)*.5+wob)+dir*wob*.4)/uRes*2.*c.w; c.z-=.0022*c.w;
 vI=min(1.,wd/.95); gl_Position=c; }`;
export const STROKE_F=`precision highp float; varying float vI; void main(){gl_FragColor=vec4(vI,0.,0.,vI);}`;
export const QUAD_V=`varying vec2 vU; void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}`;
export const COMP_F=`
precision highp float; varying vec2 vU; uniform sampler2D t0,t1,t2,tInk,tPaper,tNoise; uniform vec2 uRes; uniform float uStep,uT,uGlint,uLod; uniform vec4 uTextFade; uniform sampler2D tHead; uniform float uHead,uAll;
float dz(vec2 u){return min(100.-texture2D(t0,u).z,72.);}
void main(){
 vec2 px=1./uRes, fc=vU*uRes; float so=uStep*.173; vec4 nz=texture2D(tNoise,fc/512.); vec4 nw=texture2D(tNoise,fc/512.*1.9+vec2(so,so*1.7));
 vec2 wob=(vec2(nw.y,nw.z)-.5)*1.5; vec2 u=vU+wob*px;
 vec4 g=texture2D(t0,u); vec4 m=texture2D(t2,u); float has=m.w; vec3 N=vec3(g.xy,sqrt(max(0.,1.-dot(g.xy,g.xy)))); float d0=min(100.-g.z,72.);
 // pen contours from depth curvature and creases, thicker on the shadow side and with pressure
 float press=.62+1.05*texture2D(tNoise,fc/512.*.55+.31).z; float r=1.5*press; float fr=0.,cr=0.,pen=m.x; vec2 gd=vec2(0.);
 for(int i=0;i<8;i++){float a=float(i)*.3927+.2; vec2 dr=vec2(cos(a),sin(a)),o=dr*px*(i%2==0?r:r*.5); vec4 A=texture2D(t0,u+o),B=texture2D(t0,u-o); float da=min(100.-A.z,72.),db=min(100.-B.z,72.); float s=da+db-2.*d0; float k=smoothstep(.15,.5,abs(s)); fr+=k; gd+=dr*clamp(da-db,-1.,1.)*k;
  if(i%2==0){vec3 na=vec3(A.xy,sqrt(max(0.,1.-dot(A.xy,A.xy)))),nb=vec3(B.xy,sqrt(max(0.,1.-dot(B.xy,B.xy)))); vec4 ca=textureLod(t1,u+o,0.),cb=textureLod(t1,u-o,0.); float cd=smoothstep(.35,.7,dot(abs(ca-cb),vec4(1.))); fr+=cd*(1.-k); gd+=vec2(.6,-.7)*cd; cr+=smoothstep(.25,.8,1.-dot(na,nb))*min(A.w*B.w*99.,1.); pen=max(pen,max(texture2D(t2,u+o).x,texture2D(t2,u-o).x));}}
 fr/=8.; cr/=4.; float sh0=smoothstep(-.25,.9,dot(normalize(gd+1e-5),normalize(vec2(.6,-.75))));
 float ex=smoothstep(.15,.4,m.z); float line=smoothstep(.10,mix(.95,.42,sh0),fr)*mix(.86,1.,sh0); line=max(line,step(.75,m.z)*smoothstep(.1,.6,cr)*.85); line*=pen;
 vec4 ik=texture2D(tInk,u); float tf=1.;
 if(uTextFade.w>0.){ float q=smoothstep(uTextFade.x,uTextFade.y,fc.x+ (nz.w-.5)*160.+(nz.z-.5)*60.); tf=1.-q*uTextFade.w*(1.-ex); line*=tf; }
 // light on the form
 vec3 L=normalize(vec3(-.52,.68,.52)); float nl=dot(N,L); float dark=clamp((1.-smoothstep(-.5,.95,nl))*.75+(1.-g.w)*.65,0.,1.)*has*pen; float lit=smoothstep(.75,1.,nl)*g.w*has*pen;
 vec3 col=texture2D(tPaper,vec2(vU.x,1.-vU.y)).rgb; float grain=nz.x;
 col*=mix(vec3(1.),vec3(.66,.52,.37),dark*.62*(.75+.5*nz.y)*tf); col=mix(col,vec3(.985,.955,.875),lit*.42*tf);
 // watercolour: bleeds past the line, pools at the edge, granulates in the paper tooth
 vec2 uw=vU+(nz.yz-.5)*vec2(11.,11.)*px; vec4 w1=textureLod(t1,uw,uLod+.9),w2=textureLod(t1,uw,uLod+3.2); float a1=smoothstep(.02,.75,w1.a); 
 if(w2.a>.03){ vec3 tint=clamp(w1.a>.06?w1.rgb/w1.a:w2.rgb/w2.a,0.,1.); float mx=max(w1.a,w2.a); float pool=smoothstep(.15,.5,w1.a)*(1.-smoothstep(.5,.98,w2.a)); float amt=w1.a*(.62+.55*nz.w+.25*(nz.z-.5))+pool*.5*w1.a; amt*=(.72+.56*grain)*mix(.5,1.05,clamp(dark*1.6-.1,0.,1.)); amt+=dark*w1.a*.35;
  float gold=texture2D(t2,uw).y; vec3 wc=pow(tint,vec3(amt*1.15));
  col*=mix(wc,vec3(1.),clamp(gold*1.1,0.,1.));
  // gold leaf: crinkled, catches the light as the form turns
  if(gold>.01){ float ck=texture2D(tNoise,fc/512.*.8).z+.5*texture2D(tNoise,fc/512.*2.1).y; float sh=dot(normalize(N+vec3(nz.y-.5,nz.z-.5,0.)*1.3),normalize(vec3(sin(uGlint)*.9,.45,.8))); float s1=pow(clamp(sh,0.,1.),5.);
   vec3 gc=mix(vec3(.66,.42,.10),vec3(.91,.69,.24),smoothstep(-.2,.7,sh+ (ck-.75)*.45)); gc=mix(gc,vec3(1.,.93,.62),s1*.9); gc*=1.-.35*dark; col=mix(col,gc,smoothstep(.15,.6,gold)*.94);} }
 // ink: sepia where thin, iron-gall where it pools
 float ink=max(line,ik.r*tf); ink=max(ink,smoothstep(.72,.95,1.-g.w)*has*pen*.96*tf); ink*=1.-.42*smoothstep(.55,.85,grain)*(1.-.6*ink); 
 vec3 inkc=mix(vec3(.44,.27,.145),vec3(.125,.072,.05),smoothstep(.25,.95,ink)); col=mix(col,inkc,ink*.95);
 col=mix(col,col*vec3(.86,.43,.30)*.95,ik.g*.8*mix(.3,1.,tf)*(.6+.7*(1.-grain)));
 if(uHead>.001){ vec2 hp=(1.6+.8*nw.y)*px; float e=0.; for(int i=0;i<4;i++){float a=float(i)*.785; vec2 o=vec2(cos(a),sin(a))*hp; vec4 A=texture2D(tHead,u+o),B=texture2D(tHead,u-o); e=max(e,abs(A.w-B.w)); e=max(e,(1.-smoothstep(.05,.30,min(A.z,B.z)))*.0+smoothstep(.55,1.1,distance(A.xyz,B.xyz))*.55*A.w*B.w);} float q=1.-smoothstep(uTextFade.x+60.,uTextFade.y+60.,fc.x+(nz.w-.5)*120.)*uTextFade.w; col=mix(col,vec3(.50,.20,.12),clamp(e,0.,1.)*uHead*q*(.75-.35*grain)); }
 vec3 pg=texture2D(tPaper,vec2(vU.x,1.-vU.y)).rgb; float al=smoothstep(0.,.45,uAll*1.45-nz.w*.6-(nz.z-.5)*.5); gl_FragColor=vec4(mix(pg,col,al),1.); }`;
export const HEAD_V=`varying vec3 n; void main(){n=normalMatrix*normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`;
export const HEAD_F=`varying vec3 n; void main(){gl_FragColor=vec4(normalize(n)*.5+.5,1.);}`;
export const TXT_V=`uniform vec4 uRect; uniform vec2 uRes; varying vec2 vU,vF; void main(){vU=vec2(uv.x,1.-uv.y); vec2 p=uRect.xy+vU*uRect.zw; vF=p; gl_Position=vec4(p.x/uRes.x*2.-1.,1.-p.y/uRes.y*2.,0.,1.);}`;
export const TXT_F=`precision highp float; varying vec2 vU,vF; uniform sampler2D tT,tNoise; uniform float uP,uOut,uStep,uHalo; uniform vec3 uCol;
void main(){ vec4 n=texture2D(tNoise,vF/512.*1.9+uStep*.173); vec2 o=(n.yz-.5)*.9/vec2(textureSize(tT,0))*2.; vec4 t=texture2D(tT,vU+o); float a=t.r*smoothstep(0.,.035,uP*1.05-t.g); float g=texture2D(tNoise,vF/512.).x;
 float wet=1.-smoothstep(0.,.35,uP*1.35-t.g); float fd=smoothstep(0.,.5,uOut*1.5-texture2D(tNoise,vF/512.*.7).z); a*=fd*(.97-.16*smoothstep(.55,.85,g)*(1.-wet)); float h=uHalo*t.b*fd*smoothstep(0.,.05,uP*1.05-t.g); float A=a+h*(1.-a); gl_FragColor=vec4(mix(vec3(.945,.895,.785),mix(uCol,uCol*.55,wet*.6),a/max(A,.001)),A);}`;
export const LINE_V=`attribute vec4 d; uniform vec2 uRes; uniform float uP,uStep,uW; varying float vA; ${COMMON}
void main(){ float s=d.z; float w=uW*smoothstep(0.,.03,uP*1.03-s)*(.75+.5*vn(vec3(s*14.,uStep*.9,2.))); vec2 n=normal.xy; vec2 p=position.xy+n*(d.x*(w*.5+.6)+(vn(vec3(s*23.,uStep*1.3,d.y))-.5)*.9); vA=w>.05?d.x*(w*.5+.6):99.; if(w<=.05)p=position.xy; gl_Position=vec4(p.x/uRes.x*2.-1.,1.-p.y/uRes.y*2.,0.,1.); }`;
export const LINE_F=`precision highp float; varying float vA; uniform vec4 uCol; uniform float uW; void main(){float a=1.-smoothstep(uW*.5-.3,uW*.5+.6,abs(vA)); gl_FragColor=vec4(uCol.rgb*(uCol.a<0.?a:1.),uCol.a<0.?-uCol.a*a:uCol.a*a);}`;
