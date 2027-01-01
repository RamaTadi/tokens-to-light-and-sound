"""Outline of a head (MNE fsaverage scalp surface) -> work/parts/head.bin"""
import struct,numpy as np,trimesh
def fif(path):
    b=open(path,'rb').read(); i=0; T={}
    while i+16<=len(b):
        k,t,s,n=struct.unpack('>iiii',b[i:i+16]); d=b[i+16:i+16+s]; T.setdefault(k,(t,d)); i=i+16+s if n<=0 else n
        if n==-1: break
    return T
if __name__=='__main__':
    T=fif('../work/dl/x/mne/data/fsaverage/fsaverage-head.fif'); v=np.frombuffer(T[3105][1],'>f4',count=(len(T[3105][1])-12)//12*3).reshape(-1,3)*1000; f=np.frombuffer(T[3106][1],'>i4',count=(len(T[3106][1])-12)//12*3).reshape(-1,3)-1
    m=trimesh.Trimesh(v.astype(float),f.astype(int)); trimesh.smoothing.filter_taubin(m,iterations=6); v,f=trimesh.remesh.subdivide_loop(m.vertices,m.faces,iterations=2)
    m=trimesh.Trimesh(np.stack([-v[:,0]/10,(v[:,2]-10)/10,(v[:,1]+18)/10],1),f)
    if m.volume<0: m.invert()
    with open('../work/parts/head.bin','wb') as o: o.write(np.array([len(m.vertices),m.faces.size],'<u4').tobytes()); [o.write(np.ascontiguousarray(x).tobytes()) for x in(m.vertices.astype('<f4'),m.vertex_normals.astype('<f4'),m.faces.astype('<u4'))]
    print('head',m.vertices.shape,m.bounds.round(1).tolist())
