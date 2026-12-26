"""Turn script.txt into audio.wav and timeline.json.
`narrate.py draft` only estimates the timings (no voice model needed), which is enough for still frames."""
import json,os,re,sys,numpy as np
# How to say things the voice would misread ('Eh' is spoken like the letter A; 'Ay' comes out as "eye"). Captions keep the written form.
SAY=[('mRNA','messenger RNA'),('tRNA','tee RNA'),('CAG','See, Eh, Gee'),('UUU','You, You, You'),('AUG','Eh, You, Gee'),('GAG','Gee, Eh, Gee'),('GTG','Gee, Tee, Gee'),
     ('HeLa','Heelah'),('SNPs','snips'),('SNP','snip'),('LRP5','L R P five'),('BCL11A','B C L eleven A'),('CCR5','C C R five'),('Cas9','Cass nine'),('Casgevy','Cass jevvy'),
     ('meiosis','myosis'),('Meiosis','Myosis'),('Brno','Burno'),('Charpentier','Sharpontyay'),('Jiankui','Jenkway')]
def say(s):
    for a,b in SAY:s=re.sub(rf'\b{a}\b',b,s)
    names={'A':'Eh','T':'Tee','C':'See','G':'Gee','U':'You'}
    # standalone base letters only, never the article "A"
    s=re.sub(r'\bA(?=(,| pairs| and T| matched| fitted|, a T| (?:to|with) [TCGU]\b|\.))',names['A'],s)
    s=re.sub(r'(?<=\b[Aa]n )A\b',names['A'],s);s=re.sub(r'(?<=amount of )A\b',names['A'],s)
    return re.sub(r'\b[TCGU]\b',lambda m:names[m.group()],s)
def scenes():
    for block in open('script.txt').read().split('# ')[1:]:
        name,text=block.strip().split('\n',1)
        yield name.strip(),[x.strip() for x in re.findall(r'[^.?!]+[.?!]',text)]
def main(draft):
    sr=24000;audio=[];tl=[];t=0.0
    if not draft:
        import soundfile as sf
        from kokoro_onnx import Kokoro
        M=os.environ.get('MODELS','models');k=Kokoro(M+'/kokoro-v1.0.onnx',M+'/voices-v1.0.bin')
    for name,sents in scenes():
        segs=[np.zeros(int(sr*0.7))];cues=[];pos=0.7
        for s in sents:
            if draft:a=np.zeros(int(sr*(.25+.0615*len(say(s)))),np.float32)
            else:a,sr=k.create(say(s),voice='af_heart',speed=0.95,lang='en-us')
            gap=0.3 if len(s)<45 else 0.4
            cues.append([round(pos,3),round(len(a)/sr,3),s]);segs+=[a,np.zeros(int(sr*gap))];pos+=len(a)/sr+int(sr*gap)/sr
        segs.append(np.zeros(int(sr*(2.5 if name=='recap' else 0.8))))
        seg=np.concatenate(segs);d=np.ceil(len(seg)/sr*30)/30;seg=np.pad(seg,(0,int(round(d*sr))-len(seg)))
        tl.append(dict(name=name,start=t,dur=float(d),cues=cues));t+=float(d);audio.append(seg);print(name,len(sents),round(d,1),flush=True)
    json.dump(tl,open('timeline.json','w'));print('total',round(t,1))
    if draft:return
    v=np.concatenate(audio);x=np.arange(len(v),dtype=np.float32)/sr;m=np.zeros(len(v),np.float32)
    chords=[[110,164.8,220,277.2],[98,146.8,196,246.9],[87.3,130.8,174.6,220],[98,146.8,196,293.7]];L=8
    for j in range(int(x[-1]//L)+1):
        a0=max(0,int((j*L-1)*sr));a1=min(len(v),int(((j+1)*L+1)*sr));u=x[a0:a1]-j*L
        env=np.clip((u+1)/2,0,1)*np.clip((L+1-u)/2,0,1)
        for f in chords[j%4]: m[a0:a1]+=env*(np.sin(2*np.pi*f*u)+0.5*np.sin(2*np.pi*f*1.003*u))
    m/=np.abs(m).max();fade=np.clip(x/2,0,1)*np.clip((x[-1]-x)/3,0,1)
    sf.write('audio.wav',np.clip(v*0.95+m*0.065*fade,-1,1),sr)
if __name__=='__main__':main('draft' in sys.argv[1:])
