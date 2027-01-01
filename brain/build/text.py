"""Lettering: every word is a texture with coverage (R), the moment the pen arrives (G) and a paper halo (B) -> work/text/"""
import numpy as np,json,os
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter,distance_transform_edt as edt
from skimage.graph import MCP_Geometric
from skimage.measure import label
from cues import texts,GROUP
OUT='../work/text/'; os.makedirs(OUT,exist_ok=True)
F='../web/fonts/im-fell-double-pica-latin-400-italic.ttf';G='../web/fonts/im-fell-great-primer-latin-400-italic.ttf'
ST={'N':(F,98,480),'M':(F,82,480),'O':(G,45,490),'J':(F,52,490),'C':(F,118,1060),'S':(G,58,900),'T':(F,50,400),'U':(G,38,400),'Q':(F,60,500),'H':(F,50,600)}
S=2; cache={}
def glyph(c,f,sz):
    k=(c,f,sz)
    if k in cache: return cache[k]
    ft=ImageFont.truetype(f,sz*S); P=sz; w=int(ft.getlength(c))+2*P; m=Image.new('L',(w,int(sz*1.6*S))); ImageDraw.Draw(m).text((P,int(sz*.2*S)),c,font=ft,fill=255); m=np.asarray(m)/255.; r=None
    if m.max()>0:
        a,b=np.nonzero(m>.02); y0,y1,x0,x1=a.min(),a.max()+1,b.min(),b.max()+1; sub=m[y0:y1,x0:x1]; lab=label(sub>.25,connectivity=2); tt=np.full(sub.shape,9.); off=0
        for l in sorted(range(1,lab.max()+1),key=lambda l:-(lab==l).sum()):
            M=lab==l; yy,xx=np.nonzero(M); j=np.argmin(xx+.45*yy); D,_=MCP_Geometric(np.where(M,1.,1e6)).find_costs([(yy[j],xx[j])]); tt=np.where(M,off+np.where(M,D,0),tt); off+=D[M].max()
        g=lab>0; tt[g]/=max(off,1); ix=edt(~g,return_distances=False,return_indices=True); r=(sub,tt[tuple(ix)],y0,x0-P)
    cache[k]=r; return r
meta={}
for i,(st,s) in enumerate(texts()):
    f,sz,mw=ST[st]; L=max(ImageFont.truetype(f,sz*S).getlength(x)/S for x in (GROUP[s] if st=='M' else [s]))
    if L>mw: sz=int(sz*mw/L); 
    ft=ImageFont.truetype(f,sz*S); pad=int(sz*.45*S); w=int(ft.getlength(s))+2*pad; h=int(sz*1.6*S); cov=np.zeros((h,w)); arr=np.full((h,w),9.); N=len(s)
    for j,c in enumerate(s):
        g=glyph(c,f,sz)
        if g is None: continue
        sub,tt,y0,dx=g; x=int(pad+ft.getlength(s[:j+1])-ft.getlength(c)+dx); a,b=sub.shape; y1=min(h,y0+a); x0=max(0,x); x1=min(w,x+b); sub=sub[:y1-y0,x0-x:x1-x]; tt=tt[:y1-y0,x0-x:x1-x]; R=(slice(y0,y1),slice(x0,x1))
        cov[R]=np.maximum(cov[R],sub); arr[R]=np.where(sub>.02,np.minimum(arr[R],(j+tt*1.25)/(N+.3)),arr[R])
    ix=edt(arr>5,return_distances=False,return_indices=True); arr=arr[tuple(ix)]; halo=np.clip(gaussian_filter(np.maximum(cov,0),sz*.10*S)*2.6,0,1)
    Image.fromarray((np.stack([cov,arr.clip(0,1),halo],-1)*255).round().astype(np.uint8)).save(f'{OUT}{i}.png'); meta[st+'|'+s]=dict(f=i,w=w/S,h=h/S,pad=pad/S,sz=sz,n=N,tw=(w-2*pad)/S)
json.dump(meta,open(OUT+'text.json','w')); print(len(meta),'texts')
