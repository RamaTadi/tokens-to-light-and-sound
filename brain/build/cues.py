"""script.txt -> scenes of sentences with timed drawing cues. Cue syntax: {cmd args;cmd args}; {wait s} is silence."""
import re,os
HERE=os.path.dirname(os.path.abspath(__file__)); SCRIPT=os.path.join(HERE,'..','script.txt')
SAY=[('V.T.A.','V T A'),('T.P.J.','T P J'),('A.C.C.','A C C'),('H.M.','H M'),('P.F.C.','P F C')]
def parse():
    for block in open(SCRIPT).read().split('\n# '):
        name,text=block.lstrip('# ').strip().split('\n',1); text=text.replace('\n',' ')
        items=[];buf='';cues=[]
        def flush():
            nonlocal buf,cues
            if buf.strip(): items.append(('say',re.sub(r'\s+',' ',buf).strip(),cues)); buf='';cues=[]
        for tok in re.findall(r'\{[^}]*\}|[^{]+',text):
            if tok[0]=='{':
                cs=[c.strip() for c in tok[1:-1].split(';')]; w=[c for c in cs if c.startswith('wait')]; r=[c for c in cs if not c.startswith('wait')]
                if not buf.strip():
                    if w: items.append(('wait',float(w[0].split()[1]))) 
                    if r: items.append(('cue',r))
                else: cues+=[(len(re.sub(r'\s+',' ',buf).lstrip()),c) for c in r]; assert not w,tok
                continue
            while tok:
                m=re.search(r'(?:(?<![A-Z.])[.?!]+|(?<=\.[A-Z])\.(?=\s+[A-Z]|\s*$))(?=\s|$)',tok)
                if not m: buf+=tok; break
                buf+=tok[:m.end()]; flush(); tok=tok[m.end():]
        flush(); yield name.strip(),items
def allcues():
    for n,it in parse():
        for i in it:
            if i[0]=='cue': yield from i[1]
            elif i[0]=='say': yield from (c for _,c in i[2])
NOTES={'quote':('Q',['the amygdala signals','the hypothalamus, while','the prefrontal cortex','holds back…']),'d1':('Q',['“Mesolimbic dopamine','rises in the','ventral striatum.”']),'d2':('Q',['“Weaker dorsolateral','control over','the amygdala.”']),'d3':('Q',['“Hippocampal volume,','and posterior','cingulate activity.”'])}
PLATE=[('Prefrontal','not now'),('Cingulate','belt'),('Parietal','wall, touch'),('Occipital','seeing'),('Temporal','hearing, meaning'),('Thalamus','inner chamber'),('Hypothalamus','under the chamber'),('Accumbens','wanting into going'),('Caudate','has a tail'),('Amygdala','almond, alarm'),('Hippocampus','seahorse, memory'),('VTA','source of wanting'),('Cerebellum','little brain'),('Brainstem','breath, waking')]
GROUP={}
def texts():
    o={('J','?')}
    for c in allcues():
        k,_,a=c.partition(' ')
        if k in('name','card'):
            p=(a.split('|')+['',''])[:3]; L=[x for x in p[0].split('/') if x]; o|={('N' if k=='name' else 'C',x) for x in L} if len(L)<2 else {('M',x) for x in L}; GROUP.update({x:L for x in L} if len(L)>1 else {}); o|={('O' if k=='name' else 'S',p[1])} if p[1] else set(); o|={('J',p[2])} if p[2] else set()
        elif k=='tag': p=a.split('|'); q=p[1].split('/'); o.add(('T',q[0])); o|={('U',x) for x in q[1:]}
        elif k=='note':
            if '|' in a: o.add(('H',a.split('|')[1]))
            else: t,l=NOTES[a]; o|={(t,x) for x in l}
    o|={('T',a) for a,_ in PLATE}|{('U',b) for _,b in PLATE}|{('N','?')}
    return sorted(o)
