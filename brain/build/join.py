"""Joins the rendered chunks with the narration: one 1080p film with chapter marks, and 720p chapter files for a phone."""
import json,glob,os,subprocess as sp
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work'); os.chdir(W); TL=json.load(open('timeline.json')); q=open('../render-request.txt').readline().strip()
CH=[('1 The secret of the names','open key compass'),('2 The big picture','three bark'),('3 The map of the bark','lobes island workmap people'),('4 The prefrontal cortex','prefrontal gage cingulate'),('5 The inner chambers','chambers hypo'),('6 Memory and alarm','hippocampus entorhinal amygdala snake'),('7 Wanting and habit','ganglia vta accumbens buzz'),('8 The stalk and the little brain','stem taps little'),('9 Read the books, then test yourself','decoder quiz plate')]
seg=sorted(glob.glob('seg_*.mp4')); nf=lambda f:int(sp.check_output(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f]).decode().strip().strip(','))
pos=[int(s[4:10]) for s in seg]; L=[nf(s) for s in seg]; run=lambda *a:sp.run(['ffmpeg','-y','-loglevel','error',*map(str,a)],check=True)
open('list.txt','w').write(''.join(f"file '{s}'\n" for s in seg))
if q=='full':
    end=round((TL[-1]['start']+TL[-1]['dur'])*30)
    for i,s in enumerate(seg): assert pos[i]+L[i]==(pos[i+1] if i+1<len(seg) else end),('gap',s,pos[i],L[i])
run('-i','audio.wav','-af','loudnorm=I=-16:TP=-1.5','-ar',48000,'-c:a','aac','-b:a','128k','audio.m4a'); S={s['name']:s for s in TL}; chs=[(n,S[a.split()[0]]['start'],S[a.split()[-1]]['start']+S[a.split()[-1]]['dur']) for n,a in CH]
open('meta.txt','w').write(';FFMETADATA1\ntitle=The Anatomist’s Notebook: every brain word, a place, a picture and a job\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(a*1000)}\nEND={int(b*1000)}\ntitle={n}\n' for n,a,b in chs))
os.makedirs('phone',exist_ok=True)
if q=='full':
    run('-f','concat','-safe',0,'-i','list.txt','-i','audio.m4a','-i','meta.txt','-map','0:v','-map','1:a','-map_metadata',2,'-c','copy','-movflags','+faststart','film-1080p.mp4')
    V=['-vf','scale=1280:-2:flags=lanczos','-c:v','libx264','-preset','slow','-crf','25','-maxrate','1500k','-bufsize','4M','-pix_fmt','yuv420p','-movflags','+faststart']
    for n,a,b in chs: run('-ss',f'{a:.4f}','-t',f'{b-a:.4f}','-i','film-1080p.mp4','-map','0:v','-map','0:a','-map_metadata',-1,'-map_chapters',-1,*V,'-c:a','aac','-b:a','96k',f'phone/{n}.mp4')
else:
    a=pos[0]/30; run('-f','concat','-safe',0,'-i','list.txt','-ss',f'{a:.4f}','-i','audio.m4a','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-shortest','-movflags','+faststart','film-1080p.mp4'); os.system('cp film-1080p.mp4 phone/test.mp4')
os.system('ls -la film-1080p.mp4 phone')
