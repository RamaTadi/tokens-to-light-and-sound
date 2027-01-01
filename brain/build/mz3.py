import gzip,struct,numpy as np
def load(p):
    b=open(p,'rb').read()
    if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
    m,a,nf,nv,sk=struct.unpack('<HHIII',b[:16]); o=16+sk
    f=np.frombuffer(b,'<i4',nf*3,o).reshape(-1,3) if a&1 else None; o+=nf*12 if a&1 else 0
    v=np.frombuffer(b,'<f4',nv*3,o).reshape(-1,3) if a&2 else None
    return v.copy(),f.copy()
