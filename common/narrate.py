import json,os,re,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
M=os.environ.get('MODELS','models')
k=Kokoro(M+'/kokoro-v1.0.onnx',M+'/voices-v1.0.bin')
def say(s):
    s=s.replace('DNA','D N A')
    names={'A':'Ay','T':'Tee','C':'See','G':'Gee'}
    # standalone base letters only, never the article "A"
    s=re.sub(r'\bA(?=(,| pairs| and T| matched| fitted|, a T))',names['A'],s)
    s=re.sub(r'(?<=\ban )A\b',names['A'],s);s=re.sub(r'(?<=amount of )A\b',names['A'],s)
    s=re.sub(r'\b[TCG]\b',lambda m:names[m.group()],s)
    return s
sr=24000;audio=[];tl=[];t=0.0
for block in open('script.txt').read().split('# ')[1:]:
    name,text=block.strip().split('\n',1)
    sents=[x.strip() for x in re.findall(r'[^.?!]+[.?!]',text)]
    segs=[np.zeros(int(sr*0.7))];cues=[];pos=0.7
    for s in sents:
        a,sr=k.create(say(s),voice='af_heart',speed=0.95,lang='en-us')
        gap=0.3 if len(s)<45 else 0.4
        cues.append([round(pos,3),round(len(a)/sr,3),s]);segs+=[a,np.zeros(int(sr*gap))];pos+=len(a)/sr+int(sr*gap)/sr
    segs.append(np.zeros(int(sr*(2.5 if name=='recap' else 0.8))))
    seg=np.concatenate(segs);d=np.ceil(len(seg)/sr*30)/30;seg=np.pad(seg,(0,int(round(d*sr))-len(seg)))
    tl.append(dict(name=name,start=t,dur=float(d),cues=cues));t+=float(d);audio.append(seg);print(name,len(sents),round(d,1),flush=True)
v=np.concatenate(audio);x=np.arange(len(v),dtype=np.float32)/sr;m=np.zeros(len(v),np.float32)
chords=[[110,164.8,220,277.2],[98,146.8,196,246.9],[87.3,130.8,174.6,220],[98,146.8,196,293.7]];L=8
for j in range(int(x[-1]//L)+1):
    a0=max(0,int((j*L-1)*sr));a1=min(len(v),int(((j+1)*L+1)*sr));u=x[a0:a1]-j*L
    env=np.clip((u+1)/2,0,1)*np.clip((L+1-u)/2,0,1)
    for f in chords[j%4]: m[a0:a1]+=env*(np.sin(2*np.pi*f*u)+0.5*np.sin(2*np.pi*f*1.003*u))
m/=np.abs(m).max();fade=np.clip(x/2,0,1)*np.clip((x[-1]-x)/3,0,1)
sf.write('audio.wav',np.clip(v*0.95+m*0.065*fade,-1,1),sr);json.dump(tl,open('timeline.json','w'));print('total',t)
