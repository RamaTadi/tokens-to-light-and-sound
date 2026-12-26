#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
#include <omp.h>
using std::vector;
struct V{float x,y,z;V(float a=0,float b=0,float c=0):x(a),y(b),z(c){}V operator+(V o)const{return{x+o.x,y+o.y,z+o.z};}V operator-(V o)const{return{x-o.x,y-o.y,z-o.z};}V operator*(float s)const{return{x*s,y*s,z*s};}V operator*(V o)const{return{x*o.x,y*o.y,z*o.z};}};
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline V norm(V a){float l=std::sqrt(dot(a,a))+1e-9f;return a*(1/l);}
static inline float cl(float x,float a=0,float b=1){return x<a?a:x>b?b:x;}
static const int W=2880,H=1620,OW=1920,OH=1080,HW=W/2,HH=H/2;
struct Prim{float type;V a,b;float r;V c;float em,al;};
static float hsh(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*1440662683u;h=(h^(h>>13))*1274126177u;return((h^(h>>16))&0xffffff)/16777215.f;}
static float noise(V p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);float fx=p.x-x,fy=p.y-y,fz=p.z-z;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz);
 auto L=[](float a,float b,float t){return a+(b-a)*t;};
 return L(L(L(hsh(x,y,z),hsh(x+1,y,z),fx),L(hsh(x,y+1,z),hsh(x+1,y+1,z),fx),fy),L(L(hsh(x,y,z+1),hsh(x+1,y,z+1),fx),L(hsh(x,y+1,z+1),hsh(x+1,y+1,z+1),fx),fy),fz);}
int main(){
 int aw,ah; if(fread(&aw,4,1,stdin)!=1||fread(&ah,4,1,stdin)!=1)return 1;
 vector<uint8_t> atlas(aw*ah); if(fread(atlas.data(),1,atlas.size(),stdin)!=atlas.size())return 1; // square glyphs side by side
 vector<V> col(W*H),nor(W*H);vector<float> spc(W*H),dep(W*H),emi(W*H),ao(HW*HH),ao2(HW*HH);
 vector<V> hdr(W*H),out(OW*OH);vector<float> zo(OW*OH);vector<uint8_t> px(OW*OH*3);
 int frame=0;
 for(;;){
  float h[18]; if(fread(h,4,18,stdin)!=18)break; // eye3 tgt3 fov focus aperture bgTop3 bgCen3 bloom n
  V eye(h[0],h[1],h[2]),tg(h[3],h[4],h[5]);float fov=h[6],focus=h[7],apert=h[8];V bgE(h[9],h[10],h[11]),bgC(h[12],h[13],h[14]);float bloomK=h[15],fogK=h[16];int n=(int)h[17];
  vector<Prim> P(n); if(n&&fread(P.data(),sizeof(Prim),n,stdin)!=(size_t)n)break;
  V f=norm(tg-eye),ri=norm(cross(f,V(0,1,0))),up=cross(ri,f);float F=(H*.5f)/tanf(fov*.5f*0.0174533f);
  auto toCam=[&](V p){V d=p-eye;return V(dot(d,ri),dot(d,up),dot(d,f));};
  for(auto&p:P){p.a=toCam(p.a);if(p.type==5){V d=p.b;p.b=V(dot(d,ri),dot(d,up),dot(d,f));}else p.b=toCam(p.b);}
  auto toView=[&](V d){return V(dot(d,ri),dot(d,up),dot(d,f));};
  V L1=norm(toView(V(.5f,.75f,.55f))),L2=norm(toView(V(-.8f,-.2f,-.5f)));
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;float u=(x-W*.5f)/(H*.75f),v=(y-H*.45f)/(H*.75f);float t=cl(sqrtf(u*u+v*v)*.8f);t=t*t*(3-2*t);
   float neb=noise(V(u*2.2f+frame*.002f,v*2.2f,.5f))*.6f+noise(V(u*5,v*5-frame*.003f,3))*.4f;
   col[i]=(bgC*(1-t)+bgE*t)*(.65f+.7f*neb);dep[i]=1e9f;nor[i]=V();emi[i]=-1;spc[i]=1;}
  // opaque impostors
  const int BANDS=54,BH=H/BANDS; vector<vector<int>> bins(BANDS);
  auto bounds=[&](const Prim&p,int&x0,int&x1,int&y0,int&y1){float r=p.r*(p.type==2?1.12f:1.f);float za=p.a.z,zb=(p.type==1)?p.b.z:p.a.z;if(std::min(za,zb)<r+.05f)return false;
   auto ext=[&](V c,float&ax,float&bx,float&ay,float&by){float s=F/(c.z-r*.9f);float sx=W*.5f+c.x*F/c.z,sy=H*.5f-c.y*F/c.z,sr=r*s*1.08f+2;ax=sx-sr;bx=sx+sr;ay=sy-sr;by=sy+sr;};
   float ax,bx,ay,by;ext(p.a,ax,bx,ay,by);if(p.type==1){float c,d,e,g;ext(p.b,c,d,e,g);ax=std::min(ax,c);bx=std::max(bx,d);ay=std::min(ay,e);by=std::max(by,g);}
   x0=std::max(0,(int)ax);x1=std::min(W-1,(int)bx);y0=std::max(0,(int)ay);y1=std::min(H-1,(int)by);return x0<=x1&&y0<=y1;};
  for(int k=0;k<n;k++){if(P[k].type>1)continue;int a,b,c,d;if(!bounds(P[k],a,b,c,d))continue;for(int j=c/BH;j<=d/BH;j++)bins[j].push_back(k);}
  #pragma omp parallel for schedule(dynamic,1)
  for(int band=0;band<BANDS;band++)for(int k:bins[band]){const Prim&p=P[k];int x0,x1,y0,y1;bounds(p,x0,x1,y0,y1);y0=std::max(y0,band*BH);y1=std::min(y1,band*BH+BH-1);
   for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){int i=y*W+x;V d((x+.5f-W*.5f)/F,-(y+.5f-H*.5f)/F,1);float t;V nn;
    if(p.type==0){float A=dot(d,d),B=dot(d,p.a),C=dot(p.a,p.a)-p.r*p.r,D=B*B-A*C;if(D<0)continue;t=(B-sqrtf(D))/A;if(t>=dep[i]||t<0)continue;nn=(d*t-p.a)*(1/p.r);}
    else{V rd=norm(d),ba=p.b-p.a,oa=V()-p.a;float baba=dot(ba,ba),bard=dot(ba,rd),baoa=dot(ba,oa),rdoa=dot(rd,oa),oaoa=dot(oa,oa);float A=baba-bard*bard,B=baba*rdoa-baoa*bard,C=baba*oaoa-baoa*baoa-p.r*p.r*baba,D=B*B-A*C;if(D<0)continue;float s=(-B-sqrtf(D))/A,yy=baoa+s*bard;
     if(!(yy>0&&yy<baba)){V oc=(yy<=0)?oa:V()-p.b;float b2=dot(rd,oc),c2=dot(oc,oc)-p.r*p.r,h2=b2*b2-c2;if(h2<0)continue;s=-b2-sqrtf(h2);}
     V hit=rd*s;t=hit.z;if(t>=dep[i]||t<0)continue;float q=cl(dot(hit-p.a,ba)/(baba+1e-9f));nn=(hit-p.a-ba*q)*(1/p.r);}
    dep[i]=t;nor[i]=nn;col[i]=p.c;emi[i]=p.em;spc[i]=1;}}
  // smooth triangle meshes (type 5: three consecutive records, a=vertex, b=normal)
  {vector<int> tri;for(int k=0;k+2<n;k++)if(P[k].type==5){tri.push_back(k);k+=2;}
   vector<vector<int>> tb(BANDS);
   auto proj=[&](V a){return V(W*.5f+a.x*F/a.z,H*.5f-a.y*F/a.z,a.z);};
   for(int k:tri){if(P[k].a.z<.1f||P[k+1].a.z<.1f||P[k+2].a.z<.1f)continue;V a=proj(P[k].a),b=proj(P[k+1].a),c=proj(P[k+2].a);
    int y0=std::max(0,(int)std::min(a.y,std::min(b.y,c.y))),y1=std::min(H-1,(int)std::max(a.y,std::max(b.y,c.y))+1);if(y0>y1)continue;for(int j=y0/BH;j<=y1/BH;j++)tb[j].push_back(k);}
   #pragma omp parallel for schedule(dynamic,1)
   for(int band=0;band<BANDS;band++)for(int k:tb[band]){const Prim&A=P[k],&B=P[k+1],&C=P[k+2];V a=proj(A.a),b=proj(B.a),c=proj(C.a);
    float area=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);if(std::fabs(area)<1e-6f)continue;
    int x0=std::max(0,(int)std::min(a.x,std::min(b.x,c.x))),x1=std::min(W-1,(int)std::max(a.x,std::max(b.x,c.x))+1);
    int y0=std::max(band*BH,(int)std::min(a.y,std::min(b.y,c.y))),y1=std::min(std::min(H-1,band*BH+BH-1),(int)std::max(a.y,std::max(b.y,c.y))+1);
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px_=x+.5f,py_=y+.5f;
     float w0=((b.x-px_)*(c.y-py_)-(b.y-py_)*(c.x-px_))/area,w1=((c.x-px_)*(a.y-py_)-(c.y-py_)*(a.x-px_))/area,w2=1-w0-w1;
     if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;float q0=w0/a.z,q1=w1/b.z,q2=w2/c.z,qs=q0+q1+q2,t=1/qs;int i=y*W+x;if(t>=dep[i])continue;
     q0*=t;q1*=t;q2*=t;dep[i]=t;nor[i]=norm(A.b*q0+B.b*q1+C.b*q2);col[i]=A.c*q0+B.c*q1+C.c*q2;emi[i]=A.em;spc[i]=A.al;}}}
  // ambient occlusion
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<HH;y++)for(int x=0;x<HW;x++){float z=dep[(y*2)*W+x*2];float occ=0;if(z<1e8f){float rad=cl(F*.35f/z/2,3,45),a0=hsh(x,y,0)*6.28f;for(int s=0;s<10;s++){float a=a0+s*2.39996f,rr=rad*sqrtf((s+.5f)/10);int sx=x+cosf(a)*rr,sy=y+sinf(a)*rr;if(sx<0||sy<0||sx>=HW||sy>=HH)continue;float dz=z-dep[(sy*2)*W+sx*2];if(dz>.04f&&dz<1.6f)occ+=1-dz/1.6f;}}ao[y*HW+x]=cl(1-occ/10*1.15f,.25f,1);}
  #pragma omp parallel for
  for(int y=0;y<HH;y++)for(int x=0;x<HW;x++){float s=0;int c=0;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){int X=x+i,Y=y+j;if(X<0||Y<0||X>=HW||Y>=HH)continue;s+=ao[Y*HW+X];c++;}ao2[y*HW+x]=s/c;}
  // shade
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;if(emi[i]<0)continue;V nn=nor[i],c=col[i];V vd=norm(V(-(x-W*.5f)/F,(y-H*.5f)/F,-1));
   float wrap=cl((dot(nn,L1)+.35f)/1.35f);V hv=norm(L1+vd);float s=powf(cl(dot(nn,hv)),22+38*spc[i])*.55f*spc[i];float nv=cl(dot(nn,vd));float fr=powf(1-nv,3);float back=cl(dot(nn,L2)*.5f+.5f);float a=ao2[std::min(HH-1,y/2)*HW+std::min(HW-1,x/2)];
   V lit=c*(V(1.0f,.94f,.86f)*(wrap*wrap*1.05f)+V(.20f,.24f,.42f))*a+V(s,s,s)*a+V(.35f,.55f,1.0f)*(fr*back*.9f*(.2f+.8f*spc[i]))+c*emi[i]+c*(fr*.5f);
   float fog=1-expf(-std::max(0.f,dep[i]-focus)*fogK);col[i]=lit*(1-fog)+bgC*fog;}
  // translucent, glyphs, glows (back to front)
  vector<int> tr;for(int k=0;k<n;k++)if(P[k].type>1&&P[k].type<5&&P[k].al>.003f)tr.push_back(k);
  std::stable_sort(tr.begin(),tr.end(),[&](int a,int b){return P[a].a.z>P[b].a.z;});
  for(int k:tr){const Prim&p=P[k];int x0,x1,y0,y1;if(!bounds(p,x0,x1,y0,y1))continue;float sx=W*.5f+p.a.x*F/p.a.z,sy=H*.5f-p.a.y*F/p.a.z,sr=p.r*F/p.a.z;
   #pragma omp parallel for if((y1-y0)>64)
   for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){int i=y*W+x;
    if(p.type==3){float q=((x-sx)*(x-sx)+(y-sy)*(y-sy))/(sr*sr);if(q>=1||dep[i]<p.a.z-p.r*.5f)continue;float g=(1-q)*(1-q);col[i]=col[i]+p.c*(g*p.al);}
    else if(p.type==4){float u=(x-sx)/sr*.5f+.5f,v=(y-sy)/sr*.5f+.5f;if(u<0||u>=1||v<0||v>=1||dep[i]<p.a.z-.3f)continue;int gw=ah,g=(int)p.em;float m=atlas[(int)(v*ah)*aw+g*gw+(int)(u*gw)]/255.f*p.al;col[i]=col[i]*(1-m)+p.c*m;if(m>.5f&&p.a.z<dep[i])dep[i]=p.a.z;}
    else{V d((x+.5f-W*.5f)/F,-(y+.5f-H*.5f)/F,1);float A=dot(d,d),B=dot(d,p.a),CC=dot(p.a,p.a);float tm=B/A;V cp=d*tm-p.a;V dir=norm(cp);float wob=1+.07f*(noise(dir*2.3f+V(p.b.x+frame*.015f,p.b.y,p.b.z))-.5f)*2;float R=p.r*wob;float D=B*B-A*(CC-R*R);if(D<0)continue;float sq=sqrtf(D),t=(B-sq)/A;if(t>dep[i]||t<0)continue;
     V nn=norm(d*t-p.a);V vd=norm(d*-1.f);float nv=cl(dot(nn,vd));float fr=powf(1-nv,2.2f);V hv=norm(L1+vd);float s=powf(cl(dot(nn,hv)),90);float tex=noise(nn*7.f+p.b);
     float al=cl(p.al*(.16f+1.0f*fr)+(tex>.62f?p.al*.12f:0));float edge=cl(sqrtf(D)/(R*R*.0+p.r)*6);al*=edge;
     V c=p.c*(.45f+.55f*cl(dot(nn,L1)*.5f+.5f)+.8f*fr)*(.85f+.3f*tex);col[i]=col[i]*(1-al)+c*al+V(s,s,s)*(.5f*edge);}}}
  // downsample
  #pragma omp parallel for
  for(int y=0;y<OH;y++)for(int x=0;x<OW;x++){float fx=(x+.5f)*1.5f,fy=(y+.5f)*1.5f;V s;float z=1e9f;for(int j=0;j<2;j++)for(int i=0;i<2;i++){int X=std::min(W-1,(int)(fx-.75f+i*.75f+.375f)),Y=std::min(H-1,(int)(fy-.75f+j*.75f+.375f));s=s+col[Y*W+X];z=std::min(z,dep[Y*W+X]);}out[y*OW+x]=s*.25f;zo[y*OW+x]=z;}
  // blur pyramid for depth of field and bloom
  auto down=[](const vector<V>&s,int w,int h){vector<V>d((w/2)*(h/2));
   #pragma omp parallel for
   for(int y=0;y<h/2;y++)for(int x=0;x<w/2;x++){V a;for(int j=-1;j<3;j++)for(int i=-1;i<3;i++){float wt=((i==0||i==1)?3:1)*((j==0||j==1)?3:1)/64.f;a=a+s[std::min(h-1,std::max(0,y*2+j))*w+std::min(w-1,std::max(0,x*2+i))]*wt;}d[y*(w/2)+x]=a;}return d;};
  auto samp=[](const vector<V>&s,int w,int h,float x,float y){x=cl(x-.5f,0,w-1.001f);y=cl(y-.5f,0,h-1.001f);int X=x,Y=y;float a=x-X,b=y-Y;const V*p=&s[Y*w+X];return(p[0]*(1-a)+p[1]*a)*(1-b)+(p[w]*(1-a)+p[w+1]*a)*b;};
  vector<V> m1=down(out,OW,OH),m2=down(m1,960,540),m3=down(m2,480,270),m4=down(m3,240,135);
  vector<V> br=m1;for(auto&c:br){float l=std::max(c.x,std::max(c.y,c.z));float k=std::max(0.f,l-.82f)/(l+1e-5f);c=c*k;}
  vector<V> b2=down(br,960,540),b3=down(b2,480,270),b4=down(b3,240,135),b5=down(b4,120,67);
  #pragma omp parallel for
  for(int y=0;y<OH;y++)for(int x=0;x<OW;x++){int i=y*OW+x;float z=zo[i]>1e8f?focus*3:zo[i];float coc=cl(fabsf(z-focus)/z*apert,0,3);V c=out[i];
   if(coc>.02f){V a=samp(m1,960,540,x/2.f,y/2.f),b=samp(m2,480,270,x/4.f,y/4.f),d=samp(m3,240,135,x/8.f,y/8.f);if(coc<1)c=c*(1-coc)+a*coc;else if(coc<2)c=a*(2-coc)+b*(coc-1);else c=b*(3-coc)+d*(coc-2);}
   V bl=samp(b2,480,270,x/4.f,y/4.f)*.5f+samp(b3,240,135,x/8.f,y/8.f)*.6f+samp(b4,120,67,x/16.f,y/16.f)*.7f+samp(b5,60,33,x/32.f,y/32.f)*.8f;c=c+bl*bloomK+samp(m4,120,67,x/16.f,y/16.f)*.06f;
   float u=(x-OW*.5f)/OW,v=(y-OH*.5f)/OW;float vig=1-.85f*(u*u+v*v);float gr=(hsh(x,y,frame)-.5f)*.018f;
   auto tm=[&](float q){q*=vig*.92f;q=(q*(2.51f*q+.03f))/(q*(2.43f*q+.59f)+.14f);return(uint8_t)(cl(powf(cl(q),1/1.55f)+gr)*255);};
   px[i*3]=tm(c.x);px[i*3+1]=tm(c.y);px[i*3+2]=tm(c.z);}
  fwrite(px.data(),1,px.size(),stdout);fflush(stdout);frame++;
 }
}
