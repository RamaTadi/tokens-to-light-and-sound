"""Aged laid paper and the grain used by ink and watercolour."""
import os; os.makedirs("../work/text",exist_ok=True)
import numpy as np, json
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates
from skimage.graph import MCP_Geometric
from skimage.measure import label
rs=np.random.default_rng(5)
W,H=1280,720
def g(s,sh=(H,W),wrap='reflect'): x=gaussian_filter(rs.standard_normal(sh),s,mode=wrap); return x/x.std()
y,x=np.mgrid[0:H,0:W]
base=np.array([243,230,202.])
fib=g((.6,2.6))*.5+g((2.2,.6))*.5; fib2=g(1.1); cloud=g(150); mot=g(34); 
warp=g(60)*2; laid=np.sin((y+warp)*2*np.pi/5.2)*.6; chain=np.exp(-(((x+warp*1.3+40)%104)-52)**2/3.)
L=1+.011*fib+.010*fib2+.016*mot+.009*cloud+.006*laid-.018*chain
# ageing toward the edges, a tide-mark, foxing
ex=np.minimum(np.minimum(x,W-1-x),np.minimum(y,H-1-y))+g(26)*16; edge=np.exp(-np.clip(ex,0,None)/70.); 
R=np.hypot((x-1300)/210,(y-740)/150)+g(40)*.035; tide=np.exp(-((R-1)/.012)**2)*.35+np.where(R<1,.16*np.clip(R,0,1)**3,0)
R2=np.hypot((x+60)/250,(y-90)/210)+g(36)*.04; tide+=np.exp(-((R2-1)/.014)**2)*.26+np.where(R2<1,.12*np.clip(R2,0,1)**3,0)
fox=np.zeros((H,W)); 
for _ in range(150): a,b,r=rs.random()*W,rs.random()*H,rs.gamma(1.4,1.1)+.5; fox+=np.exp(-((x-a)**2+(y-b)**2)/(2*r*r))*rs.uniform(.05,.28)
fox=fox*(.6+.4*g(3)).clip(0,2)
img=base*L[...,None]; age=np.array([.80,.66,.44])
k=(.42*edge+tide*.55+fox*.55)[...,None].clip(0,1); img=img*(1-k)+img*age*k
flk=np.zeros((H,W))
im=Image.fromarray(img.clip(0,255).astype(np.uint8)); im.save('../work/text/paper.png')
n=512; q=np.stack([g(s,(n,n),'wrap')*.17+.5 for s in(1.0,4,14,44)],-1); Image.fromarray((q.clip(0,1)*255).astype(np.uint8),'RGBA').save('../work/text/noise.png')
