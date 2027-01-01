// The Anatomist's Notebook: draws the film at any time t from work/timeline.json (cues) and work/{parts,ink,text}.
import * as THREE from 'three'; import * as S from './shaders.js';
const Q_=new URLSearchParams(location.search), K=+(Q_.get('k')||1), W=1280,H=720,FOV=20,foc=H/2/Math.tan(FOV*Math.PI/360),LEAD=.15;
const V3=(...a)=>new THREE.Vector3(...a),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},sss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*x*(x*(6*x-15)+10)},mix=(a,b,k)=>a+(b-a)*k,out3=(a,b,x)=>1-Math.pow(1-cl((x-a)/(b-a)),3);
const PN=Q=>THREE.Quaternion; const Quat=THREE.Quaternion,Eu=THREE.Euler;
// ---------- colours: each part keeps one colour for the whole film
const C={frontal:[.20,.36,.72],parietal:[.28,.58,.42],temporal:[.90,.62,.16],occipital:[.66,.28,.52],insula:[.10,.55,.58],prefrontal:[.16,.34,.78],dlpfc:[.16,.34,.78],ofc:[.36,.50,.86],vmpfc:[.10,.50,.72],mpfc:[.16,.34,.78],motor:[.82,.26,.16],somato:[.28,.58,.42],visual:[.66,.28,.52],auditory:[.92,.58,.14],broca:[.84,.30,.20],wernicke:[.90,.62,.16],fusiform:[.80,.42,.20],tpj:[.44,.34,.72],acc:[.84,.34,.30],pcc:[.48,.38,.74],entorhinal:[.22,.58,.66],premotor:[.8,.4,.3],
 thalamus:[.85,.60,.15],hypothalamus:[.84,.36,.22],hippocampus:[.20,.33,.76],amygdala:[.86,.22,.12],caudate:[.22,.56,.50],putamen:[.80,.52,.24],pallidum:[.90,.80,.56],accumbens:[.90,.44,.14],nigra:[.20,.17,.22],vta:[.90,.66,.10],callosum:[.88,.72,.38],cerebellum:[.25,.55,.46],brainstem:[.78,.58,.26],midbrain:[.80,.46,.26],pons:[.78,.64,.24],medulla:[.66,.34,.30],pituitary:[.62,.30,.56],pineal:[.46,.52,.30],habenula:[.56,.24,.40],pag:[.50,.50,.54],coeruleus:[.14,.30,.80],raphe:[.62,.28,.62],colliculi:[.34,.60,.36],cortex:[.88,.56,.46],frontal_L:[.30,.46,.78],frontal_R:[.86,.42,.30]};
const GOLD=[.93,.66,.12],VERM=[.80,.20,.10];
const INNER=['vta','nigra','coeruleus','raphe','pag','colliculi','habenula','pineal','pituitary'];
const HIDDEN=new Set([...INNER,'putamen','pallidum']);
const MIDLINE=new Set(['cerebellum','brainstem','callosum','raphe','pag','pituitary','pineal']);
// ---------- views: az el dist  target  page position ; c=1: no text column
const VW={left:[86,7,57,0,-1.0,0,388,320],left6:[84,6,64,0,-2.6,.6,400,300],close:[76,16,31,2,2.2,1,380,330],three:[46,12,57,0,-1,0,405,322],front:[4,5,54,0,-.7,0,640,318,1],top:[176,80,66,0,0,-.4,388,312],under:[90,-66,50,0,-1,0,392,322],low:[38,-14,48,0,-.8,1.5,400,330],deep:[84,8,42,.8,-1.3,.1,388,332],vta:[86,4,20,.6,-2.0,.6,380,320],ganglia:[76,12,36,1.4,-1.2,1.0,390,330],stem:[97,5,32,0,-3.7,-1.0,386,330],stem2:[92,5,40,0,-2.5,0,386,335],back:[140,-2,44,0,-2,-2,390,320],circuit:[87,7,60,0,-1.3,.3,402,318],plate:[87,7,62,0,-.9,0,640,318,1],open0:[40,12,57,0,-1,0,405,322],leftw:[88,6,76,0,-1.2,0,640,322,1],frontw:[3,5,72,0,-1,0,640,318,1]};
window.ready=(async()=>{
 const J=async u=>(await fetch(u)).json(),AB=async u=>{const r=await fetch(u);if(!r.ok)throw Error('missing '+u);return r.arrayBuffer()};
 const TL=await J('/work/timeline.json'),meta=await J('/work/parts/meta.json'),TX=await J('/work/text/text.json'); const DUR=TL.at(-1).start+TL.at(-1).dur;
 window.CONFIG={w:W*K,h:H*K,fps:30,duration:DUR,scenes:TL.map(s=>[s.name,s.start,s.dur])};
 document.documentElement.style.setProperty('--k',K); const capEl=document.getElementById('cap'); await document.fonts.load('33px Cap'); await document.fonts.ready;
 // ---------- read the cues into tracks
 const cues=[];for(const s of TL)for(const[t,c]of s.cues){const i=c.indexOf(' ');cues.push({t:Math.max(0,t-LEAD),k:i<0?c:c.slice(0,i),a:i<0?'':c.slice(i+1),s:s.name})}
 const caps=TL.flatMap(s=>s.caps); const AREAS=meta.areas,FLOORS=meta.floors;
 const cam=[],vis={},wash={},open=[[-9,.1,0]],peek=[[-9,.1,0]],head=[[-9,.1,0]],page=[[-9,.1,1]],pics=[],names=[],cards=[],notes=[],tags=[],lines=[],sigs=[],asks=[],plate=[[-9,.1,0]];
 let isOpen=false,askOn=null; const close=(L,t,d=0)=>{const l=L.at(-1);if(l&&l.t1===undefined)l.t1=t+d}, closeAll=(L,t)=>L.forEach(l=>{if(l.t1===undefined)l.t1=t});
 const setW=(n,t,a)=>{(wash[n]??=[]).push([t,a])}, activeW=()=>Object.keys(wash).filter(n=>wash[n].at(-1)[1]>0);
 const unwash=(n,t)=>{for(const m of n==='all'?activeW():[n])if(wash[m]?.at(-1)[1]>0)setW(m,t,0)};
 const show=(n,t,v)=>{(vis[n]??=[[-9,.1,HIDDEN.has(n)?0:1]]);if(vis[n].at(-1)[2]!==v)vis[n].push([t,.9,v])};
 const SIDE=()=>isOpen?'_R':'_L';
 const ctr=(n,o=isOpen)=>{ if(n[0]==='@')return V3(...n.slice(1).split(',').map(Number)); const X={eye:V3(3.1,-4.3,7.7),ear:V3(5.6,-4.4,-.4)};if(X[n])return X[n]; const m=meta.centers; const c=m[n]||(AREAS.includes(n)?m[n+(o?'_R':'_L')]:m[n+'_L']); if(!c)throw Error('no centre '+n); return V3(...c)};
 for(const q of cues){const{t,k,a}=q;switch(k){
  case'view':{const[n,d]=a.split(',');const q=+(d||2.6);cam.push([q<.2?t+.75:t,q,VW[n],n]);break} // a cut waits until the page is blank
  case'open':isOpen=true;open.push([t,1.8,1]);break; case'close':isOpen=false;open.push([t,1.5,0]);break;
  case'peek':peek.push([t,1.6,1]);break; case'unpeek':peek.push([t,1.2,0]);break; case'head':head.push([t,1.6,a==='on'?1:0]);break;
  case'wash':{const[n,v]=a.split(',');setW(n,t,+(v||1));break} case'unwash':a.split(',').forEach(n=>unwash(n,t));break;
  case'show':a.split(',').forEach(n=>show(n,t,1));break; case'hide':a.split(',').forEach(n=>{show(n,t,0);unwash(n,t)});break;
  case'pic':close(pics,t);pics.push({n:a,t0:t+(pics.at(-1)?.t1===t&&!pics.at(-1).land?.35:0)});break; case'nopic':close(pics,t);break;
  case'land':{const p=pics.at(-1);if(!p||p.t1!==undefined)throw Error('land without pic at '+t);p.land=t;p.to=a;p.end=ctr(a);p.t1=t+1.5;if(!(wash[a]?.at(-1)[1]>=.9))setW(a,t+.9,1);break}
  case'name':close(names,t);names.push({t0:t,l:a.split('|'),open:isOpen});break; case'noname':close(names,t);break;
  case'card':close(names,t);close(pics,t);cards.push({t0:t+.25,l:a.split('|')});page.push([t,.7,0]);break; case'uncard':close(cards,t-.1);page.push([t-.1,1.1,1]);break;
  case'note':close(notes,t);notes.push({t0:t,a});break; case'nonote':close(notes,t);break;
  case'tag':{const[n,x,o]=a.split('|'),[dx,dy]=o.split(',').map(Number);tags.push({t0:t,p:ctr(n),l:x.split('/'),dx,dy});break} case'notag':closeAll(tags,t);break;
  case'line':{const[x,y]=a.split('>');lines.push({t0:t,P:[ctr(x),ctr(y)]});break} case'noline':closeAll(lines,t);break;
  case'sig':close(sigs,t);sigs.push({t0:t,P:a.split('>').map(n=>ctr(n))});break; case'nosig':close(sigs,t);break;
  case'ask':{if(askOn)unwash(askOn,t);close(asks,t);close(names,t);askOn=a==='none'?null:a;if(askOn){setW(askOn,t+.1,1);asks.push({t0:t+.3,n:askOn,open:isOpen})}break}
  case'plate':plate.push([t,2,1]);break; case'draw':break; default:throw Error('cue? '+k)}}
 for(const a of asks){const n=names.find(n=>n.t0>a.t0);if(n)a.q1=Math.min(a.t1??1e9,n.t0);else a.q1=a.t1}
 for(const L of[pics,names,cards,notes,tags,lines,sigs,asks])L.forEach(l=>l.t1??=1e9);
 // leader lines: a name points at the one thing being washed while it stands on the page
 for(const n of names){ const near=[];for(const w in wash)for(const[t,a]of wash[w])if(a>=.6&&t>=n.t0-.3&&t<Math.min(n.t1,n.t0+14)-.4)near.push([t,w]); near.sort((x,y)=>x[0]-y[0]); if(near.length&&near.filter(x=>x[0]<near[0][0]+.05).length===1&&near[0][1]!=='cortex'){const p=pics.find(p=>p.land&&p.land>=n.t0&&p.land<n.t1&&p.to===near[0][1]);n.lead=near[0][1];n.tl=Math.max(near[0][0]+.5,p?p.land+1.0:0)}
  if(tags.some(g=>Math.abs(g.t0-n.t0)<.3))n.lead=null; const a=asks.find(a=>a.t0<n.t0&&a.t1>n.t0);if(a){n.lead=a.n;n.tl=n.t0-.5;n.ask=1;n.open=a.open}
  n.pic=pics.some(p=>p.t0<n.t1-.2&&(p.land?p.land+.6:p.t1)>n.t0+.2)}
 { // a name keeps its height while its neighbours on the page do not change
  for(let i=1;i<names.length;i++)if(Math.abs(names[i].t0-names[i-1].t1)<.05&&names[i].lead===names[i-1].lead&&names[i].lead)names[i].pic=names[i-1].pic||names[i].pic }
 const ev=(L,t,f=sss)=>{let v=L[0][2];for(const[a,d,b]of L){if(t<a)break;v=mix(v,b,f(a,a+d,t))}return v};
 cam.sort((a,b)=>a[0]-b[0]); const sway=(v,n,t,t0)=>{const u=t-t0,o=v.slice(0,8);const A=n==='vta'?2.2:n==='top'||n==='under'?3:5;o[0]+=A*Math.sin(u*.21);o[1]+=1.3*Math.sin(u*.29+.4);o[2]*=1-.018*Math.sin(u*.17);o.push(v[8]||0);return o};
 const camAt=t=>{let v=sway(VW.open0,'open0',t,0);for(const[a,d,b,n]of cam){if(t<a)break;const e=sss(a,a+d,t),c=sway(b,n,t,a);if(e>=1){v=c;continue}let da=c[0]-v[0];v=v.map((x,i)=>mix(x,c[i],e))}return v};
 // ---------- renderer and targets
 const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setSize(W*K,H*K);R.autoClear=false;R.outputColorSpace=THREE.LinearSRGBColorSpace;document.body.prepend(R.domElement);
 const loader=new THREE.TextureLoader(),tex=async(u,o={})=>{const t=await loader.loadAsync(u);t.colorSpace=THREE.NoColorSpace;t.flipY=false;t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;Object.assign(t,o);return t};
 const paper=await tex('/work/text/paper.png'),noise=await tex('/work/text/noise.png',{wrapS:THREE.RepeatWrapping,wrapT:THREE.RepeatWrapping,premultiplyAlpha:false});
 const SS=Math.max(1.25,K),camera=new THREE.PerspectiveCamera(FOV,W/H,8,120),G={uRes:{value:new THREE.Vector2(W,H)},uStep:{value:0},uPx:{value:1}};
 const rtG=new THREE.WebGLRenderTarget(W*SS,H*SS,{count:3,type:THREE.HalfFloatType,depthBuffer:true});rtG.textures.forEach((t,i)=>{t.minFilter=t.magFilter=THREE.LinearFilter;if(i)t.type=THREE.UnsignedByteType;if(i===1){t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter}});
 const rtI=new THREE.WebGLRenderTarget(W*K,H*K,{samples:4}),rtH=new THREE.WebGLRenderTarget(W,H);
 const sG=new THREE.Scene(),sD=new THREE.Scene(),sS=new THREE.Scene(),sO=new THREE.Scene(),sH=new THREE.Scene(),OB={};
 const zero=n=>Array.from({length:n},()=>V3());
 const objU=()=>({...G,uDraw:{value:9},uSweep:{value:V3(0,0,-.055)},uOpen:{value:-9},uOpenC:{value:V3(7,-1.5,.5)},uPeek:{value:-9},uPeekC:{value:V3(6.9,-1.3,1.7)},uSeed:{value:1},uTint:{value:V3(1,1,1)},uAmt:{value:0},uBloom:{value:0},uBC:{value:V3()},uGold:{value:0},uCrease:{value:0},uFade:{value:1},uW:{value:1},uTone:{value:1},uBias:{value:0},uRigP:{value:V3()},uRigR:{value:new THREE.Matrix3()},uRigS:{value:1}});
 const mk=(geo,stk,U,mo,name,sl)=>{const m=(v,f,o)=>new THREE.ShaderMaterial({uniforms:U,vertexShader:v,fragmentShader:f,side:mo==='part'&&name!=='cerebellum'?THREE.FrontSide:THREE.DoubleSide,...o});
  const a=new THREE.Mesh(geo,m(S.MESH_V(mo,sl),S.G_F(mo,sl),{glslVersion:THREE.GLSL3})),b=new THREE.Mesh(geo,m(S.MESH_V(mo,sl),S.D_F,{polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:2})),c=new THREE.Mesh(stk,m(S.STROKE_V(mo),S.STROKE_F,{side:THREE.DoubleSide,depthWrite:false,blending:THREE.CustomBlending,blendEquation:THREE.MaxEquation,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor}));
  for(const x of[a,b,c]){x.frustumCulled=false;x.visible=false} sG.add(a);sD.add(b);sS.add(c);return OB[name]={U,geo,vis:v=>{a.visible=b.visible=c.visible=v}}};
 const inter=(ab,off,count,st,spec)=>{const g=new THREE.BufferGeometry(),f=new THREE.InterleavedBuffer(new Float32Array(ab,off,count*st/4),st/4),i8=new THREE.InterleavedBuffer(new Int8Array(ab,off,count*st),st),u8=new THREE.InterleavedBuffer(new Uint8Array(ab,off,count*st),st);for(const[k,ty,o,n]of spec)g.setAttribute(k,ty==='f'?new THREE.InterleavedBufferAttribute(f,n,o/4):new THREE.InterleavedBufferAttribute(ty==='i'?i8:u8,n,o,true));return g};
 const strokes=async n=>{const ab=await AB(`/work/ink/${n}.stk.bin`),[nv,ni]=new Uint32Array(ab,0,2),s=inter(ab,8,nv,24,[['position','f',0,3],['n4','i',12,4],['t4','i',16,4],['mi','u',20,4]]);s.setIndex(new THREE.BufferAttribute(new Uint32Array(ab,8+nv*24,ni),1));return s};
 const MASK={};
 const part=async n=>{const ab=await AB(`/work/parts/${n}.bin`),L=meta.parts[n].layout,g=new THREE.BufferGeometry();for(const[k,z]of[['position',3],['normal',3],['ao',1]])g.setAttribute(k,new THREE.BufferAttribute(new Float32Array(ab,...L[k]),z));g.setIndex(new THREE.BufferAttribute(new Uint32Array(ab,...L.index),1));
  const sl=!!L.masks;if(sl){MASK[n]=new Uint8Array(ab,...L.masks);const nv=L.ao[1];for(const k of['sl0','sl1'])g.setAttribute(k,new THREE.BufferAttribute(new Uint8Array(nv*4),4,true))}
  const U=objU();if(sl)Object.assign(U,{uSC:{value:zero(8)},uSA8:{value:new Float32Array(8)},uSB:{value:zero(8)},uSR:{value:new Float32Array(8)}});if(n.startsWith('cortex'))U.uSeed.value=2;else U.uTone.value=1.18;const b=n.replace(/_[LR]$/,'');if(INNER.includes(b)){U.uBias.value=b==='pineal'?4.5:b==='pituitary'?5.5:3.2;U.uTone.value=1.0;U.uCrease.value=0}else if(b==='accumbens')U.uBias.value=.9;
  mk(g,await strokes(n),U,'part',n,sl)};
 const PARTS=['cortex_L','cortex_R',...Object.keys(meta.parts).filter(n=>!n.startsWith('cortex')&&!n.endsWith('_R'))]; for(const n of PARTS)await part(n);
 const OBJ_OF=n=>OB[n]?n:OB[n+'_L']?n+'_L':null, SLOT=Object.fromEntries(['cortex_L','cortex_R','brainstem'].map(n=>[n,{sig:'',v:null}]));
 { const ab=await AB('/work/parts/head.bin'),[nv,ni]=new Uint32Array(ab,0,2),g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(ab,8,nv*3),3));g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(ab,8+nv*12,nv*3),3));g.setIndex(new THREE.BufferAttribute(new Uint32Array(ab,8+nv*24,ni),1));const m=new THREE.Mesh(g,new THREE.ShaderMaterial({vertexShader:S.HEAD_V,fragmentShader:S.HEAD_F}));m.frustumCulled=false;sH.add(m)}
 // ---------- name-pictures (loaded when first needed)
 const basis=(x,y,z)=>new THREE.Matrix3().set(x.x,y.x,z.x,x.y,y.y,z.y,x.z,y.z,z.z),sc=up=>{const z=V3(1,0,0),y=up.clone().sub(z.clone().multiplyScalar(up.dot(z))).normalize();return basis(V3().crossVectors(y,z),y,z)};
 const MO={seahorse:['hippocampus',sc(V3(0,-.66,.75)),5.2,0,.10,1.0],almond:['amygdala',sc(V3(0,-.45,.9)),2.5,0,-.28,.9],chamber:['thalamus',sc(V3(0,1,0)),3.6,1,0,.9]};
 const PO={book:[.75,-.35,0,1],bridge:[.22,-.5,0,1.05],letter:[.05,-.3,-.08,1],rope:[.1,-.4,.25,1],bark:[.3,.3,.06,1],neuron:[0,-.15,.1,1.15],wall:[.1,-.45,0,1],hourglass:[.16,.2,.08,1.05],eye:[0,-.35,0,1],island:[.3,.3,0,1.1],hand:[0,-.25,.08,1.05],horn:[.12,-.5,.12,1],mask:[0,-.4,.05,1.05],pawn:[.2,0,0,1],scales:[.1,-.35,0,1.05],iron:[0,.2,.0,1],belt:[.5,-.3,0,1],bell:[.12,0,.12,1],moon:[0,-.1,.1,1],thermometer:[0,-.1,.1,1.05],crown:[.32,.2,0,.8],pinecone:[.1,0,.14,1.05],compass:[.05,-.3,0,1.05],snake:[.35,-.15,0,1.1],stick:[.2,-.15,0,1.05],tadpole:[.15,-.45,.05,1],walnut:[.1,-.5,.15,1],column:[.16,.2,0,1.05],globe:[.1,.1,0,1.08],inkwell:[.22,.1,0,1.1],tower:[.14,0,0,1.1],rein:[.08,-.3,0,1],phone:[0,-.35,0,1],hills:[.42,.5,0,1],pipe:[.12,-2.75,0,1],bone:[0,-.3,0,1],net:[.1,-.3,0,1],drop:[.08,0,.05,1],seam:[.1,-.3,.06,1],metronome:[.16,-.35,0,1.05]};
 const loading={}; const needPic=n=>loading[n]??=(async()=>{
  if(MO[n]){const[org,R0,sA,gold]=MO[n],ab=await AB(`/work/ink/${org}.mor.bin`),[a,b,c,d]=new Uint32Array(ab,0,4);let o=16;const g=inter(ab,o,a,32,[['position','f',0,3],['pb','f',12,3],['na','i',24,4],['nb','i',28,4]]);o+=a*32;g.setIndex(new THREE.BufferAttribute(new Uint32Array(ab,o,b),1));o+=b*4;const s=inter(ab,o,c,48,[['position','f',0,3],['pb','f',12,3],['n4','i',24,4],['nb','i',28,4],['t4','i',32,4],['tb','i',36,4],['mi','u',40,4],['ki','u',44,4]]);o+=c*48;s.setIndex(new THREE.BufferAttribute(new Uint32Array(ab,o,d),1));
   const U={...objU(),uM:{value:0},uR0:{value:R0},uSA:{value:sA},uCB:{value:V3(...meta.centers[org+'_L'])}};U.uSweep.value.set(.02,-.085,0);U.uTint.value.set(...C[org]);U.uGold.value=gold;U.uCrease.value=n==='chamber'?1:.5;U.uSeed.value=5;mk(g,s,U,'morph','pic_'+n)}
  else{const ab=await AB(`/work/ink/prop_${n}.msh.bin`),[nv,ni]=new Uint32Array(ab,0,2),g=inter(ab,8,nv,20,[['position','f',0,3],['n4','i',12,4],['c4','u',16,4]]);g.setIndex(new THREE.BufferAttribute(new Uint32Array(ab,8+nv*20,ni),1));g.computeBoundingBox();const U=objU();U.uSweep.value.set(.03,-.10,0);U.uCrease.value=1;U.uSeed.value=7;const o=mk(g,await strokes('prop_'+n),U,'prop','pic_'+n);const s=g.boundingBox.getSize(V3());o.size=s}})();
 // ---------- page furniture
 const ribbon=(n,col,w,ro=0)=>{const g=new THREE.BufferGeometry(),p=new Float32Array(n*6),no=new Float32Array(n*6),d=new Float32Array(n*8),ix=[];g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('normal',new THREE.BufferAttribute(no,3));g.setAttribute('d',new THREE.BufferAttribute(d,4));for(let i=0;i<n-1;i++){const j=i*2;ix.push(j,j+1,j+2,j+2,j+1,j+3)}g.setIndex(ix);
  const set=(P,sd=0)=>{let L=[0];for(let i=1;i<n;i++)L.push(L[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));for(let i=0;i<n;i++){const a=P[Math.max(0,i-1)],b=P[Math.min(n-1,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,nx=-(b[1]-a[1])/l,ny=(b[0]-a[0])/l;for(const s of[0,1]){const k=i*2+s;p.set([P[i][0],P[i][1],0],k*3);no.set([nx,ny,0],k*3);d.set([s?1:-1,w+sd,L[i]/(L[n-1]||1),0],k*4)}}for(const k of['position','normal','d'])g.attributes[k].needsUpdate=true};
  const U={...G,uP:{value:0},uW:{value:w},uCol:{value:new THREE.Vector4(...col)}};const m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:U,vertexShader:S.LINE_V,fragmentShader:S.LINE_F,transparent:true,depthTest:false,depthWrite:false,side:THREE.DoubleSide}));m.frustumCulled=false;m.renderOrder=ro;m.visible=false;sO.add(m);return{U,set,m}};
 const INK=[.125,.072,.05],PAP=[.95,.89,.77,.88]; let pool={},used={}; const rib=(key,n,col,w,ro)=>{const a=pool[key]??=[],i=used[key]??=0;used[key]++;return a[i]??=ribbon(n,col,w,ro)};
 const line=(key,P,prog,col,w,halo=4.5)=>{const n=P.length,h=rib('h'+key,n,PAP,w+halo,1),r=rib(key,n,col,w,2);for(const x of[h,r]){x.set(P);x.U.uP.value=prog;x.m.visible=prog>0.001}r.U.uCol.value.set(...col);return r};
 const dot=(key,c,r,col,a=1)=>{const P=Array.from({length:26},(_,i)=>[c[0]+r*.5*Math.cos(i*.262),c[1]+r*.5*Math.sin(i*.262)]);const h=rib('dh'+key,26,PAP,r+5,1),x=rib('d'+key,26,col,r+1,3);for(const q of[h,x]){q.set(P);q.U.uP.value=1.2*a;q.m.visible=a>.01}x.U.uCol.value.set(...col)};
 const quad=new THREE.PlaneGeometry(2,2),TT={}; let tUse={};
 const needText=async k=>{if(!TX[k])throw Error('no lettering: '+k);return TT[k]??=await tex(`/work/text/${TX[k].f}.png`)}; const tPool=[];let tN=0;
 const write=async(k,x,y,p,o,col,halo=0)=>{if(p<=0||o<=0)return;const i=TX[k],t=await needText(k);const q=tPool[tN]??=(()=>{const U={...G,tT:{value:null},tNoise:{value:noise},uP:{value:0},uOut:{value:1},uHalo:{value:0},uRect:{value:new THREE.Vector4()},uCol:{value:V3()}},m=new THREE.Mesh(quad,new THREE.ShaderMaterial({uniforms:U,vertexShader:S.TXT_V,fragmentShader:S.TXT_F,transparent:true,depthTest:false,depthWrite:false}));m.frustumCulled=false;m.renderOrder=5;sO.add(m);return{U,m}})();tN++;
  q.m.visible=true;q.U.tT.value=t;q.U.uP.value=p*1.25;q.U.uOut.value=o;q.U.uHalo.value=halo;q.U.uCol.value.set(...col);q.U.uRect.value.set(x-i.pad,y,i.w,i.h)};
 const RED=[.56,.17,.09];
 const cU={...G,t0:{value:rtG.textures[0]},t1:{value:rtG.textures[1]},t2:{value:rtG.textures[2]},tInk:{value:rtI.texture},tPaper:{value:paper},tNoise:{value:noise},tHead:{value:rtH.texture},uHead:{value:0},uAll:{value:1},uT:{value:0},uGlint:{value:0},uLod:{value:Math.log2(SS)},uTextFade:{value:new THREE.Vector4(600,780,0,1)}};
 const comp=new THREE.Mesh(quad,new THREE.ShaderMaterial({uniforms:cU,vertexShader:S.QUAD_V,fragmentShader:S.COMP_F,depthTest:false,depthWrite:false}));comp.frustumCulled=false;const sC=new THREE.Scene();sC.add(comp);
 const m3q=m=>{const e=m.elements;return new Quat().setFromRotationMatrix(new THREE.Matrix4().set(e[0],e[3],e[6],0,e[1],e[4],e[7],0,e[2],e[5],e[8],0,0,0,0,1))},q3=(q,o)=>o.setFromMatrix4(new THREE.Matrix4().makeRotationFromQuaternion(q));
 let vw={sx:640,sy:360};const unproj=(x,y,z)=>V3((x-vw.sx)/foc*z,-(y-vw.sy)/foc*z,-z).applyMatrix4(camera.matrixWorld),proj=p=>{const q=p.clone().applyMatrix4(camera.matrixWorldInverse);return[vw.sx+q.x/-q.z*foc,vw.sy-q.y/-q.z*foc]};
 const WA=(n,t)=>{const L=wash[n];let a=0,tb=-9;for(const[t0,v]of L){if(t<t0)break;if(v>0&&a<.02)tb=t0;a=mix(a,v,ss(t0,t0+(v>a?.5:.7),t))}return[a,tb]};
 const curve=P=>{const c=[];const Z=V3(0,0,1).applyQuaternion(camera.quaternion);for(let i=0;i<P.length-1;i++){c.push(P[i]);const m=P[i].clone().lerp(P[i+1],.5),l=P[i].distanceTo(P[i+1]);m.y+=.13*l*(i%2?-1:1);m.addScaledVector(Z,.1*l);c.push(m)}c.push(P.at(-1));return new THREE.CatmullRomCurve3(c,false,'centripetal')};
 const PL={prefrontal:[40,90,'L','Prefrontal','not now'],acc:[300,30,'T','Cingulate','belt'],parietal:[880,26,'R','Parietal','wall, touch'],occipital:[985,128,'R','Occipital','seeing'],thalamus:[985,228,'R','Thalamus','inner chamber'],hippocampus:[985,330,'R','Hippocampus','seahorse, memory'],vta:[985,432,'R','VTA','source of wanting'],cerebellum:[985,534,'R','Cerebellum','little brain'],caudate:[40,192,'L','Caudate','has a tail'],accumbens:[40,294,'L','Accumbens','wanting into going'],hypothalamus:[40,396,'L','Hypothalamus','under the chamber'],amygdala:[40,498,'L','Amygdala','almond, alarm'],temporal:[330,545,'B','Temporal','hearing, meaning'],brainstem:[690,545,'B','Brainstem','breath, waking']};
 // how crowded the page is (two-line name, story heading): eased, so a picture never jumps
 const lay=(t,k)=>{if(k)return notes.some(n=>n.a.includes('|')&&t>n.t0&&t<n.t1)?1:0;const n=names.find(n=>t>=n.t0&&t<n.t1)||names.findLast(n=>n.t1<=t);return n&&n.l[0].includes('/')?1:0},soft=(t,k)=>{let s=0;for(let i=-6;i<=6;i++)s+=lay(t+i*.05,k);return ss(0,1,s/13)};
 window.pops=()=>{const old=t=>[!!names.find(n=>t>n.t0-.1&&t<n.t1+.3)?.l[0].includes('/'),notes.some(n=>n.a.includes('|')&&t>n.t0&&t<n.t1)],W=[];for(const P of pics){const e=(P.land?P.land+1.5:P.t1)+.45;for(let t=P.t0;t<e;t+=1/30){const o=old(t);if(Math.abs(o[0]-soft(t,0))+Math.abs(o[1]-soft(t,1))*(1-o[0])>.001){const i=Math.round(t*30);if(W.length&&W.at(-1)[1]>=i-20)W.at(-1)[1]=i+1;else W.push([i,i+1])}}}return W};
 window.info=t=>({cam:camAt(t),names:names.filter(n=>t>n.t0&&t<n.t1).map(n=>n.l[0]+(n.lead?'->'+n.lead:''))});
 window.seek=async t=>{
  t=cl(t,0,DUR-.001); const v=camAt(t),[az,el,dist,tx,ty,tz,sx,sy,wide]=v;vw={sx,sy};const A=az*Math.PI/180,E=el*Math.PI/180;
  camera.position.set(tx+Math.sin(A)*Math.cos(E)*dist,ty+Math.sin(E)*dist,tz+Math.cos(A)*Math.cos(E)*dist);camera.up.set(0,1,0);camera.lookAt(tx,ty,tz);camera.setViewOffset(W,H,W/2-sx,H/2-sy,W,H);camera.near=Math.max(3,dist*.3);camera.far=dist+26;camera.updateProjectionMatrix();camera.updateMatrixWorld();
  G.uStep.value=Math.floor(t*5+1e-4)%97;const zoom=43/dist,pl=ev(plate,t);
  const dr=mix(.30,1.5,out3(0,3.2,t)),op=mix(-3,15.5,ev(open,t,ss)),pk=mix(-3,3.0,ev(peek,t,ss));
  const act={};for(const n in wash){const[a,tb]=WA(n,t);if(a>.004)act[n]=[a,tb]} if(pl>0)for(const n in PL){const o=WA(n,t)[0];const was=wash[n]&&WA(n,plate.at(-1)[0])[0]>.5;act[n]=[Math.max(o,pl*(n==='brainstem'||n==='cerebellum'?.7:.9)),was?-9:plate.at(-1)[0]]}
  for(const n of PARTS){const b=n.replace(/_[LR]$/,''),U=OB[n].U;const vs=vis[b]?ev(vis[b],t,(a,b,x)=>cl((x-a)/(b-a))):(HIDDEN.has(b)?0:1);const on=vs>.001&&!(n==='cortex_L'&&op>14.8);OB[n].vis(on);if(!on)continue;
   U.uDraw.value=HIDDEN.has(b)||vis[b]?mix(-.25,1.7,vs):dr;U.uW.value=mix(1,1.14,cl(zoom-1))*(dist>56?.88:1);if(n==='cortex_L'){U.uOpen.value=op;U.uPeek.value=pk}
   if(SLOT[n]){const z=SLOT[n],ar=n==='brainstem'?FLOORS:AREAS,sfx=n.slice(-2);const L=Object.keys(act).filter(w=>ar.includes(w)||(n!=='brainstem'&&w.endsWith(sfx)&&ar.includes(w.slice(0,-2)))).sort((a,b)=>act[a][1]-act[b][1]).slice(-8),sig=L.join();
     if(sig!==z.sig){z.sig=sig;const M=MASK[n],nv=M.length/ar.length,a0=OB[n].geo.attributes.sl0,a1=OB[n].geo.attributes.sl1;a0.array.fill(0);a1.array.fill(0);L.forEach((w,i)=>{const j=ar.indexOf(ar.includes(w)?w:w.slice(0,-2)),d=i<4?a0.array:a1.array,o=i%4;for(let q=0;q<nv;q++)d[q*4+o]=M[q*ar.length+j]});a0.needsUpdate=a1.needsUpdate=true}
     for(let i=0;i<8;i++){const w=L[i];U.uSA8.value[i]=w?act[w][0]*.95:0;if(w){const c=C[w]||C[w.slice(0,-2)];U.uSC.value[i].set(...c);const k=ar.includes(w)?(n==='brainstem'?w:w+sfx):w;U.uSB.value[i].set(...meta.centers[k]);U.uSR.value[i]=mix(0,15,out3(act[w][1],act[w][1]+2.4,t))}}}
   const w=n.startsWith('cortex')?act.cortex:act[b];if(w){U.uTint.value.set(...C[n.startsWith('cortex')?'cortex':b]);U.uAmt.value=w[0]*(n.startsWith('cortex')?.55:.95);U.uBC.value.set(...meta.centers[n]);U.uBloom.value=mix(0,n.startsWith('cortex')?20:9,out3(w[1],w[1]+1.5,t));U.uGold.value=b==='thalamus'&&w[0]>.7?w[0]:0}else U.uAmt.value=0}
  // the picture on the page
  for(const k in OB)if(k.startsWith('pic_'))OB[k].vis(false);
  for(const P of pics)if(t>P.t0-1.5&&t<P.t1+.6)await needPic(P.n);
  for(const P of pics){const t1=P.land?P.land+1.5:P.t1;if(t<=P.t0||t>=t1+.45)continue;const O=OB['pic_'+P.n],U=O.U,M=MO[P.n],o=PO[P.n],u=t-P.t0,f=P.land?sss(P.land,P.land+1.15,t):0,zs=dist*.55;O.vis(true);
   const inn=1-out3(P.t0,P.t0+1.4,t),two=soft(t,0),story=soft(t,1);const px=1000+inn*70+3*Math.sin(u*1.1),py=mix(mix(190,222,story),146,two)+5*Math.sin(u*1.5),hp=mix(mix(285,215,story),218,two)*(M?M[5]:o[3]);
   const th=M?0:null,yaw=(M?-.42:o[1])+.34*Math.sin(u*.55),sw=new Quat().setFromEuler(new Eu(M?.08:o[0]+.05*Math.sin(u*.9),yaw,(M?M[4]:o[2])+.03*Math.sin(u*1.3)));const stP=unproj(px,py,zs),end=P.end;
   let stS,q;if(M){stS=hp*zs/foc/M[2];q=camera.quaternion.clone().multiply(sw).multiply(m3q(M[1]).invert()).slerp(new Quat(),sss(P.land??1e9,(P.land??1e9)+1.1,t))}else{const s=O.size;stS=Math.min(hp/s.y,400/Math.max(s.x,s.z*.8))*zs/foc;q=camera.quaternion.clone().multiply(sw)}
   const pos=stP.lerp(end||stP,f);pos.addScaledVector(V3(0,1,0).applyQuaternion(camera.quaternion),1.1*Math.sin(Math.PI*f));U.uRigP.value.copy(pos);q3(q,U.uRigR.value);const org=M?M[0]:null,same=M&&P.to===org;
   U.uRigS.value=Math.exp(mix(Math.log(stS),same?0:Math.log(stS*.16),f));U.uBias.value=P.land&&t>P.land?6:0;
   const outp=P.land?(same?1-ss(P.land+1.25,P.land+1.7,t):1-ss(P.land+.75,P.land+1.25,t)):1-ss(P.t1,P.t1+.4,t);U.uDraw.value=mix(0,1.75,ss(P.t0,P.t0+1.2,t));U.uFade.value=1;if(M){U.uM.value=same?sss(P.land+.3,P.land+1.35,t):0}
   if(outp<1)U.uDraw.value=Math.min(U.uDraw.value,mix(-.15,1.75,outp));U.uW.value=1.0;U.uTone.value=M?mix(1,1.3,f):.92;U.uAmt.value=.9;U.uBC.value.set(0,0,0);U.uBloom.value=mix(0,13,ss(P.t0+.35,P.t0+1.9,t))}
  // ---------- lettering, leaders, signals
  for(const k in pool)pool[k].forEach(r=>r.m.visible=false);used={};tPool.forEach(q=>q.m.visible=false);tN=0;
  const inked=[...INK,.92];
  const lead=(x0,y0,P,prog,key='L')=>{const c=proj(P),dx=x0-c[0],dy=y0-c[1],l=Math.hypot(dx,dy)||1;const e=[c[0]+dx/l*4,c[1]+dy/l*4];line(key,Array.from({length:30},(_,i)=>{const u=i/29;return[mix(x0,e[0],u),mix(y0,e[1],ss(0,1,u)*.35+u*.65)]}),prog,inked,2);if(prog>.9)dot(key,c,5,inked,ss(.9,1,prog))};
  for(const n of names){if(t<n.t0||t>n.t1+.4)continue;const o=1-ss(n.t1-.02,n.t1+.35,t),L=n.l[0].split('/').filter(Boolean),off=.12;const st=L.length>1?'M|':'N|';let y=n.pic?(L.length>1?276:348):226-(L.length-1)*40;const y0=y;let yl=0,a=n.t0+off;
   for(const s of L){const i=TX[st+s],w=Math.min(.95,.25+s.length*.045);await write(st+s,764,y-i.sz*.12,cl((t-a)/w),o,INK);if(!yl)yl=y+i.sz*.62;y+=i.sz*(L.length>1?1.0:1.12);a+=w*.8}
   y+=14;if(n.l[1]){const i=TX['O|'+n.l[1]];await write('O|'+n.l[1],770,y-6,cl((t-a)/(.2+n.l[1].length*.022)),o,RED);y+=i.sz*1.12+4;a+=.35}
   if(n.l[2]){await write('J|'+n.l[2],770,y-6,cl((t-a-.15)/(.2+n.l[2].length*.022)),o,INK)}
   if(n.lead&&t>n.tl)lead(750,yl,ctr(n.lead,n.open),out3(n.tl,n.tl+.7,t)*(1-ss(n.t1,n.t1+.3,t)))}
  for(const a of asks)if(t>a.t0&&t<a.q1+.4){const o=1-ss(a.q1,a.q1+.3,t);await write('N|?',790,214,cl((t-a.t0-.3)/.4),o,RED);lead(770,285,ctr(a.n,a.open),out3(a.t0+.2,a.t0+.8,t)*o)}
  const al=ev(page,t,ss);
  for(const c of cards)if(t>c.t0&&t<c.t1+.5){const o=1-ss(c.t1,c.t1+.4,t),i=TX['C|'+c.l[0]];await write('C|'+c.l[0],640-i.tw/2,236,cl((t-c.t0)/.85),o,INK);if(c.l[1]){const j=TX['S|'+c.l[1]];await write('S|'+c.l[1],640-j.tw/2,392,cl((t-c.t0-.6)/.6),o,RED)}line('cardl',Array.from({length:40},(_,i)=>[640+(i/39-.5)*360,384+3*Math.sin(i*.35)]),out3(c.t0+.4,c.t0+1.3,t)*o,[...RED,.8],2,0)}
  for(const n of notes)if(t>n.t0&&t<n.t1+.5){const o=1-ss(n.t1,n.t1+.4,t);if(n.a.includes('|')){const s=n.a.split('|')[1];await write('H|'+s,764,20,cl((t-n.t0-.1)/.8),o,RED,1)}else{const L={quote:['the amygdala signals','the hypothalamus, while','the prefrontal cortex','holds back…'],d1:['“Mesolimbic dopamine','rises in the','ventral striatum.”'],d2:['“Weaker dorsolateral','control over','the amygdala.”'],d3:['“Hippocampal volume,','and posterior','cingulate activity.”']}[n.a];let a=n.t0+.1;for(let i=0;i<L.length;i++){await write('Q|'+L[i],764,170+i*72,cl((t-a)/.8),o,INK);a+=.65}}}
  const pin=async(p,l,dx,dy,t0,t1,o)=>{const c=proj(p),T=TX['T|'+l[0]],U=l[1]?TX['U|'+l[1]]:null,w=Math.max(T.tw,U?U.tw:0),h=U?84:50;let x=c[0]+dx-(dx<-10?w:dx>10?0:w/2),y=c[1]+dy-h/2;x=cl(x,24,W-24-w);y=cl(y,16,612-h);await write('T|'+l[0],x,y-8,cl((t-t0)/.6),o,INK,1);if(U)await write('U|'+l[1],x,y+40,cl((t-t0-.35)/.5),o,RED,1)};
  for(const g of tags)if(t>g.t0&&t<g.t1+.4)await pin(g.p,g.l,g.dx,g.dy,g.t0+.1,g.t1,1-ss(g.t1,g.t1+.35,t));
  for(const g of lines)if(t>g.t0&&t<g.t1+.4){const o=1-ss(g.t1,g.t1+.3,t),a=proj(g.P[0]),b=proj(g.P[1]),pr=out3(g.t0,g.t0+1,t)*o;line('ax',Array.from({length:40},(_,i)=>[mix(a[0],b[0],i/39),mix(a[1],b[1],i/39)]),pr,[...RED,.9],3.2);const d=[b[0]-a[0],b[1]-a[1]],l=Math.hypot(...d);for(const[p,s]of[[a,1],[b,-1]])for(const r of[.5,-.5]){const c=Math.cos(r),e=Math.sin(r),x=d[0]/l*s,y=d[1]/l*s;line('ah',Array.from({length:8},(_,i)=>[p[0]+(x*c-y*e)*i*3,p[1]+(x*e+y*c)*i*3]),out3(g.t0+.6,g.t0+1.1,t)*o,[...RED,.9],3.2)}}
  for(const g of sigs)if(t>g.t0&&t<g.t1+.5){const o=1-ss(g.t1,g.t1+.45,t),n=g.P.length-1,d=.55+.5*n,cu=curve(g.P),pts=cu.getSpacedPoints(70).map(proj),pr=ss(g.t0,g.t0+d,t);line('sg',pts.slice(),pr*o,[...INK,.95],8.5,5);{const r=rib('sgi',71,[...GOLD,1],5.2,3);r.set(pts);r.U.uP.value=pr*o;r.m.visible=pr*o>.01}
   const run=(ph,s)=>{const q=Math.min(70,ph*70),i=Math.floor(q),k=q-i,a=pts[i],b=pts[Math.min(70,i+1)];dot('sg',[mix(a[0],b[0],k),mix(a[1],b[1],k)],s,[...VERM,1],1)};if(o>.6){if(pr<1)run(pr,13);else{const c=(t-g.t0-d)/1.15;run(c%1,11);if(c>.5)run((c+.5)%1,11)}}}
  if(pl>0){const t0=plate.at(-1)[0];let i=0;for(const n in PL){const[x,y,s,a,b]=PL[n],tt=t0+1.2+i*.38;i++;if(t<tt)continue;const T=TX['T|'+a],U=TX['U|'+b];await write('T|'+a,x,y-8,cl((t-tt)/.6),1,INK,1);await write('U|'+b,x,y+38,cl((t-tt-.3)/.5),1,RED,1);const P=n==='parietal'||n==='temporal'||n==='prefrontal'||n==='occipital'||n==='acc'?ctr(n,true):ctr(n);const ax=s==='L'?x+Math.max(T.tw,0)+10:s==='R'?x-10:x+T.tw/2,ay=s==='T'?y+84:s==='B'?y-4:y+24;lead(ax,ay,P,out3(tt+.3,tt+1,t),'P')}
   const fr=(a,w,c,k)=>{const P=[[a,a],[W-a,a],[W-a,H-a],[a,H-a],[a,a]],o=[];for(let i=0;i<4;i++)for(let k=0;k<50;k++)o.push([mix(P[i][0],P[i+1][0],k/50),mix(P[i][1],P[i+1][1],k/50)]);o.push(P[4]);const r=rib(k,201,c,w,0);r.set(o);r.U.uP.value=out3(t0+.5,t0+3,t);r.m.visible=true};fr(9,2.4,inked,'f1');fr(14,2.6,[.80,.57,.16,.95],'f2')}
  let wd=wide;cU.uTextFade.value.set(mix(620,1500,wd),mix(790,1700,wd),0,1);cU.uT.value=t;cU.uGlint.value=-.15+.6*Math.sin(t*.8);cU.uAll.value=al;const hd=ev(head,t,ss);cU.uHead.value=hd;
  const cp=caps.find(c=>t>=c[0]-.05&&t<c[0]+c[1]+.12);const two=s=>{if(s.length<54)return s;const m=s.length/2;let b=null;for(let i=s.indexOf(' ');i>0;i=s.indexOf(' ',i+1)){const w=Math.abs(i-m)-(',;:.'.includes(s[i-1])?7:0);if(!b||w<b.w)b={i,w}}return s.slice(0,b.i)+'<br>'+s.slice(b.i+1)};const html=cp?`<span>${two(cp[2].replace(/&/g,'&amp;'))}</span>`:'';if(capEl.innerHTML!==html)capEl.innerHTML=html;
  R.setRenderTarget(rtG);R.setClearColor(0,0);R.clear();R.render(sG,camera);R.setRenderTarget(rtI);R.clear();R.render(sD,camera);R.render(sS,camera);
  if(hd>.001){R.setRenderTarget(rtH);R.clear();R.render(sH,camera)}
  R.setRenderTarget(null);R.clear();R.render(sC,camera);R.render(sO,camera);R.getContext().finish()};
 await window.seek(0);
})();
