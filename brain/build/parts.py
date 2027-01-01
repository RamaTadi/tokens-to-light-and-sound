"""Real anatomy -> work/parts/*.bin, in scene axes: +x = the person's LEFT, +y up, +z front; 1 unit = 1 cm."""
import numpy as np, nibabel as nib, trimesh, json, mz3, os, csv, struct
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from skimage.measure import marching_cubes
D='../work/dl/'; A9=D+'x/subcortex_visualization/atlases/MNI152NLin2009cAsym/'; OUT='../work/parts/'; os.makedirs(OUT,exist_ok=True)
sc=lambda v:np.stack([-v[:,0]/10,(v[:,2]-10)/10,(v[:,1]+18)/10],1)
def vol(p): i=nib.load(p); return np.asarray(i.dataobj),i.affine
dk,dA=vol(D+'x/atlasreader/data/atlases/atlas_desikan_killiany.nii.gz'); dk=dk.round().astype(int)
ci,cA=vol(A9+'CIT168_subcortex/CIT168_subcortex.nii.gz'); ci=ci.round().astype(int)
asg,aA=vol(A9+'aseg_subcortex/aseg_subcortex.nii.gz'); asg=asg.round().astype(int)
th,tA=vol(A9+'Thalamus_THOMAS/Thalamus_THOMAS.nii.gz'); th=th.round().astype(int)
def nav(*n,f=.35):
    d=None
    for k in n: v,a=vol(A9+f'Brainstem_Navigator/{k}.nii.gz'); m=v>f*v.max(); d=m if d is None else d|m
    return d,a
def smesh(mask,A,sig=.9,up=2,lam=10,lv=.45):
    idx=np.argwhere(mask); lo=np.maximum(idx.min(0)-5,0); hi=idx.max(0)+6
    m=np.pad(mask[tuple(slice(a,b) for a,b in zip(lo,hi))].astype(float),3); m=nd.gaussian_filter(nd.zoom(m,up,order=1,grid_mode=True,mode='nearest'),sig*up)
    v,f,_,_=marching_cubes(m,min(lv,m.max()*.5)); v=((v+.5)/up-.5-3+lo)@A[:3,:3].T+A[:3,3]; t=trimesh.Trimesh(v,f); cs=t.split(only_watertight=False)
    t=trimesh.util.concatenate([c for c in cs if len(c.faces)>.15*max(len(c.faces) for c in cs)]); trimesh.smoothing.filter_taubin(t,iterations=lam); return t
def blob(c,r,bump=None):
    t=trimesh.creation.icosphere(4); v=t.vertices.copy(); 
    if bump: v=bump(v)
    return trimesh.Trimesh(v*np.array(r)+np.array(c),t.faces)
P={}
for s,o,k in(('L',0,0),('R',1,100)):
    for n,(a,b) in dict(thalamus=(10,49),caudate=(11,50),putamen=(12,51),pallidum=(13,52),hippocampus=(17,53),amygdala=(18,54),accumbens=(26,58)).items(): P[f'{n}_{s}']=smesh(asg==(b if o else a),aA)
    P[f'hypothalamus_{s}']=smesh((ci==14+k)|(ci==15+k),cA,.8); P[f'nigra_{s}']=smesh((ci==9+k),cA,.8)
    l=s.lower(); P[f'vta_{s}']=smesh(*nav(f'VTA_PBP_{l}'),.6); P[f'coeruleus_{s}']=smesh(*nav(f'LC_{l}'),.7); P[f'colliculi_{s}']=smesh(*nav(f'SC_{l}',f'IC_{l}'),.7); P[f'habenula_{s}']=smesh(th==(27 if o else 13),tA,.7)
P['raphe']=smesh(*nav('DR','MnR','RMg','RPa','ROb'),.7); P['pag']=smesh(*nav('PAG'),.7)
P['callosum']=smesh(np.isin(dk,[251,252,253,254,255]),dA,1.0); P['brainstem']=smesh(dk==16,dA,1.0,lam=12)
# Two glands the atlases leave out, modelled at their usual place and size
hy=np.concatenate([P['hypothalamus_L'].vertices,P['hypothalamus_R'].vertices]); b=[0,hy[:,1].mean()+1.5,hy[:,2].min()]
stalk=trimesh.creation.cylinder(.9,7.5,sections=32).subdivide().subdivide(); stalk.apply_translation([0,b[1]-.3,b[2]-3]); P['pituitary']=trimesh.util.concatenate([blob([0,b[1],b[2]-9],[6,4.6,3.9]),stalk])
hb=np.concatenate([P['habenula_L'].vertices,P['habenula_R'].vertices]); P['pineal']=blob([0,hb[:,1].min()-4.5,hb[:,2].mean()-2.5],[2.8,4.2,2.7],lambda v:v*(1+.25*np.clip(v[:,1:2],0,1)))
v,f=mz3.load(D+'cereb.mz3'); P['cerebellum']=trimesh.intersections.slice_mesh_plane(trimesh.Trimesh(v,f,process=True),[0,-1,.16],[0,-38.5,-5])
nm={int(r[0]):r[1].split('-')[-1] for r in csv.reader(open(D+'x/atlasreader/data/atlases/labels_desikan_killiany.csv')) if r[0].isdigit()}
lab=sorted({n for k,n in nm.items() if 1000<k<1036 and k!=1004}); LX={}; G_={}
for s,h,base in(('L','lh',1000),('R','rh',2000)):
    v,f=mz3.load(D+f'icbm.{h}.mz3'); t=trimesh.Trimesh(v,f,process=False)
    if t.volume<0: t=trimesh.Trimesh(v,f[:,::-1],process=False)
    ids=np.argwhere((dk>base)&(dk<base+36)&(dk!=base+4)); q=dk[tuple(ids.T)]; xyz=ids@dA[:3,:3].T+dA[:3,3]; d,j=cKDTree(xyz).query(v,k=12); w=1/(d+.5); L=np.zeros((len(v),len(lab)))
    lut=np.array([lab.index(nm[x]) if x in nm and nm[x] in lab else 0 for x in range(base,base+36)]); c=lut[q-base][j]
    for i in range(12): np.add.at(L,(np.arange(len(v)),c[:,i]),w[:,i])
    e=t.edges_unique; n=len(v); G=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); G=G.multiply(1/np.maximum(np.asarray(G.sum(1)),1)).tocsr()
    L/=L.sum(1,keepdims=True)
    for _ in range(14): L=.5*L+.5*(G@L)
    P['cortex_'+s]=t; LX['cortex_'+s]=L; G_['cortex_'+s]=G
# ---- cortex areas as soft masks (label sets plus a cut along an axis, MNI mm)
S=lambda *a:set(' '.join(a).split())
PFC=S('superiorfrontal rostralmiddlefrontal parstriangularis parsorbitalis lateralorbitofrontal medialorbitofrontal frontalpole caudalmiddlefrontal parsopercularis')
sg=lambda x,w=3.:1/(1+np.exp(-np.clip(x/w*3,-50,50)))
AREAS=dict(
 frontal=(PFC|S('precentral paracentral'),None), parietal=(S('superiorparietal inferiorparietal supramarginal postcentral precuneus'),None),
 temporal=(S('superiortemporal middletemporal inferiortemporal bankssts fusiform transversetemporal entorhinal temporalpole parahippocampal'),None), occipital=(S('lateraloccipital lingual cuneus pericalcarine'),None), insula=(S('insula'),None),
 prefrontal=(PFC,lambda v:sg(v[:,1]-12)), motor=(S('precentral'),None), somato=(S('postcentral'),None), visual=(S('pericalcarine cuneus lingual lateraloccipital'),lambda v:sg(-80-v[:,1])),
 auditory=(S('transversetemporal superiortemporal'),lambda v:sg(v[:,1]+34)*sg(-6-v[:,1])*sg(v[:,2]+2)), broca=(S('parsopercularis parstriangularis'),None), wernicke=(S('superiortemporal bankssts supramarginal'),lambda v:sg(-32-v[:,1])*sg(24-v[:,2])),
 fusiform=(S('fusiform'),None), tpj=(S('inferiorparietal supramarginal superiortemporal bankssts'),lambda v:np.exp(-((v[:,1]+54)**2+(v[:,2]-24)**2)/2/12**2)*1.25),
 dlpfc=(S('rostralmiddlefrontal caudalmiddlefrontal superiorfrontal'),lambda v:sg(v[:,1]-10)*sg(np.abs(v[:,0])-20)*sg(v[:,2]-12)), ofc=(S('lateralorbitofrontal medialorbitofrontal parsorbitalis'),lambda v:sg(-6-v[:,2])),
 vmpfc=(S('medialorbitofrontal superiorfrontal rostralanteriorcingulate frontalpole'),lambda v:sg(16-np.abs(v[:,0]))*sg(4-v[:,2])*sg(v[:,1]-22)), acc=(S('rostralanteriorcingulate caudalanteriorcingulate'),None), pcc=(S('posteriorcingulate isthmuscingulate'),None),
 mpfc=(S('superiorfrontal medialorbitofrontal rostralanteriorcingulate frontalpole'),lambda v:sg(14-np.abs(v[:,0]))*sg(v[:,1]-40)*sg(38-v[:,2])),
 entorhinal=(S('entorhinal parahippocampal'),lambda v:sg(v[:,1]+28)), premotor=(S('caudalmiddlefrontal superiorfrontal'),lambda v:sg(14-v[:,1])))
AN=list(AREAS)
def ao(t,others,n=96,far=40):
    import trimesh.ray.ray_pyembree as R
    I=R.RayMeshIntersector(trimesh.util.concatenate([t]+others)); N=t.vertex_normals; V=t.vertices+N*.25; r=np.random.default_rng(0); hit=np.zeros(len(V))
    for _ in range(n):
        d=r.normal(size=V.shape); d/=np.linalg.norm(d,axis=1,keepdims=True); d+=N*1.001; d/=np.linalg.norm(d,axis=1,keepdims=True); loc,ri,_=I.intersects_location(V,d,multiple_hits=False); hit[ri]+=np.clip(1-np.linalg.norm(loc-V[ri],axis=1)/far,0,1)**.5
    return 1-hit/n
FL=['midbrain','pons','medulla']
def anchor(n,p):
    """the point a label should touch: on the part itself"""
    c=p.mean(0); b=n.split('_')[0]
    if b=='callosum': return p[np.argmin(np.where(p[:,1]>1.35,np.abs(p[:,2]-.6),9))].round(3).tolist()
    if b=='caudate': c=c+[0,.1,1.2]
    if b in('cortex','cerebellum','brainstem'): c=(p.min(0)+p.max(0))/2
    if b in('thalamus','hippocampus','amygdala'): return ((p.min(0)+p.max(0))/2).round(3).tolist()
    return p[np.argmin(((p-c)**2).sum(1))].round(3).tolist()
meta=dict(areas=AN,floors=FL,parts={},centers={})
for n,t in P.items():
    if not n.startswith('cortex') and t.volume<0 and t.is_watertight: t.invert()
    a=ao(t,[P['cortex_R' if n[-1]=='L' else 'cortex_L']] if n.startswith('cortex') else []); p=sc(np.asarray(t.vertices)); m=np.asarray(t.vertex_normals); m=np.stack([-m[:,0],m[:,2],m[:,1]],1); f=np.asarray(t.faces)
    lay=[('position',p),('normal',m),('ao',a)]
    if n in LX:
        L=LX[n]; M=[]
        for k,(ls,fn) in AREAS.items():
            x=L[:,[lab.index(z) for z in ls]].sum(1)
            if fn: x=x*fn(np.asarray(t.vertices))
            for _ in range(5): x=.5*x+.5*(G_[n]@x)
            M.append(x); w=np.where(x>.5,x,0)
            if w.sum()==0: print('EMPTY',k,x.max())
            z=x.copy()
            for _ in range(60): z=.5*z+.5*(G_[n]@z)
            vis=np.where((x>.5)&(m[:,0]>.35),z,0) if k not in('fusiform','ofc') else np.where((x>.5)&(m[:,1]<-.2),z,0)
            if vis.max()<=0: vis=np.where(x>.5,z,0)
            c=(p*(vis**4)[:,None]).sum(0)/(vis**4).sum(); AT=dict(vmpfc=[0,-2.1,6.3],pcc=[0,2.8,-.8],acc=[0,1.2,5.5],entorhinal=[0,-3.6,2.2]).get(k); c=np.array([c[0],*AT[1:]]) if AT else c; vis=np.where(x>.5,np.maximum(vis,1.),0) if AT else vis; i=np.argmin(np.where(vis>.55*vis.max(),((p-c)**2).sum(1),9e9)); meta['centers'][k+'_'+n[-1]]=p[i].round(3).tolist()
        lay.append(('masks',(np.stack(M,1).clip(0,1)*255).round().astype(np.uint8)))
    if n=='brainstem':
        q=p[:,1]+.22*(p[:,2]+1.2); M=[sg(q+3.05,.35),sg(-3.05-q,.35)*sg(q+5.45,.35),sg(-5.45-q,.35)]; lay.append(('masks',(np.stack(M,1).clip(0,1)*255).round().astype(np.uint8)))
        for k,x in zip(FL,M): meta['centers'][k]=((p*x[:,None]).sum(0)/x.sum()).round(3).tolist()
    o=0; L_={}
    with open(OUT+n+'.bin','wb') as fh:
        for k,x in lay: x=np.ascontiguousarray(x,np.uint8 if k=='masks' else np.float32); fh.write(x.tobytes()); pad=-x.nbytes%4; fh.write(b'\0'*pad); L_[k]=[o,x.size]; o+=x.nbytes+pad
        ix=f.astype(np.uint32).ravel(); fh.write(ix.tobytes()); L_['index']=[o,ix.size]
    meta['parts'][n]=dict(layout=L_,nv=len(p)); meta['centers'][n]=anchor(n,p); print(n,len(p),meta['centers'][n],(p.max(0)-p.min(0)).round(1),flush=True)
json.dump(meta,open(OUT+'meta.json','w'))
