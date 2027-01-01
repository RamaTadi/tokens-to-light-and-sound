"""script.txt -> work/audio.wav and work/timeline.json (`draft`: estimated timings, no voice model)."""
import json,os,re,sys,numpy as np
from cues import parse,SAY
from pron import phon
def say(s):
    for a,b in SAY: s=s.replace(a,b+('.' if s.endswith(a) else ''))
    return s
def cap(s):
    for a,b in SAY: s=s.replace(a,b.replace(' ','')+('.' if s.endswith(a) else ''))
    return s
def chunks(s,t,d):
    """captions of at most two lines, broken where a reader would pause"""
    def cut(w):
        s=' '.join(w)
        if len(s)<=88: return [s]
        best=None
        for i in range(2,len(w)-1):
            a=len(' '.join(w[:i])); k=abs(a/len(s)-.5)*(1 if len(s)<176 else .6)-(.34 if w[i-1][-1] in ',;:' else .12 if w[i] in('and','but','or','because','that','which','to','in','on','of','so','when','while','as') else 0)
            if best is None or k<best[0]: best=(k,i)
        return cut(w[:best[1]])+cut(w[best[1]:])
    o=cut(s.split(' ')); L=sum(map(len,o)); r=[];a=t
    for c in o: e=d*len(c)/L; r.append([round(a,3),round(e,3),c]); a+=e
    return r
def main(draft):
    sr=24000;audio=[];tl=[];T=0.
    if not draft:
        import soundfile as sf
        from kokoro_onnx import Kokoro
        M=os.environ.get('MODELS','../work/models');k=Kokoro(M+'/kokoro-v1.0.onnx',M+'/voices-v1.0.bin')
    for name,items in parse():
        segs=[];pos=0.;caps=[];cues=[]
        def add(a): nonlocal pos; segs.append(a); pos+=len(a)/sr
        add(np.zeros(int(sr*.5)))
        for it in items:
            if it[0]=='wait': add(np.zeros(int(sr*it[1])))
            elif it[0]=='cue': cues+=[[round(pos,3),c] for c in it[1]]; add(np.zeros(int(sr*(1.3 if any(c.startswith('card') for c in it[1]) else 0))))
            else:
                s=it[1]; a=np.zeros(int(sr*(.25+.0615*len(say(s)))),np.float32) if draft else k.create(phon(k.tokenizer,say(s)),voice='af_heart',speed=.95,is_phonemes=True)[0]
                d=len(a)/sr; caps+=chunks(cap(s),round(T+pos,3),d); cues+=[[round(pos+d*p/max(len(s),1),3),c] for p,c in it[2]]; add(a); add(np.zeros(int(sr*(.3 if len(s)<45 else .42))))
        add(np.zeros(int(sr*.7))); seg=np.concatenate(segs); D=np.ceil(len(seg)/sr*30)/30; seg=np.pad(seg,(0,int(round(D*sr))-len(seg))); tl.append(dict(name=name,start=round(T,4),dur=float(D),caps=caps,cues=[[round(T+t,3),c] for t,c in cues])); T+=float(D); audio.append(seg); print(name,round(D,1),flush=True)
    json.dump(tl,open('../work/timeline.json','w')); print('total',round(T,1),'s')
    if draft: return
    v=np.concatenate(audio); x=np.arange(len(v),dtype=np.float32)/sr; m=np.zeros(len(v),np.float32); ch=[[110,164.8,220,277.2],[98,146.8,196,246.9],[87.3,130.8,174.6,220],[98,146.8,196,293.7]];L=8
    for j in range(int(x[-1]//L)+1):
        a0=max(0,int((j*L-1)*sr));a1=min(len(v),int(((j+1)*L+1)*sr));u=x[a0:a1]-j*L;env=np.clip((u+1)/2,0,1)*np.clip((L+1-u)/2,0,1)
        for f in ch[j%4]: m[a0:a1]+=env*(np.sin(2*np.pi*f*u)+.5*np.sin(2*np.pi*f*1.003*u))
    m/=np.abs(m).max(); sf.write('../work/audio.wav',np.clip(v*.95+m*.055*np.clip(x/2,0,1)*np.clip((x[-1]-x)/4,0,1),-1,1),sr)
if __name__=='__main__': main('draft' in sys.argv[1:])
