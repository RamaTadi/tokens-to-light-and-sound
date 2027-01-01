// node chunk.mjs <worker> <workers>: renders this worker's share of the frames (1080p). render-request.txt line 1: `full`, or scene names for a test.
import fs from 'fs';import {execFileSync} from 'child_process';
const [w,n]=process.argv.slice(2).map(Number),TL=JSON.parse(fs.readFileSync('work/timeline.json')),q=fs.readFileSync('render-request.txt','utf8').split('\n')[0].trim();
const S=q==='full'?TL:TL.filter(s=>q.split(/[ ,]+/).includes(s.name)),F=[];for(const s of S){const a=Math.round(s.start*30),b=Math.round((s.start+s.dur)*30);if(F.length&&F.at(-1)[1]===a)F.at(-1)[1]=b;else F.push([a,b])}
const total=F.reduce((x,[a,b])=>x+b-a,0),lo=Math.floor(total*w/n),hi=Math.floor(total*(w+1)/n);let o=0;
for(const[a,b]of F){const x=Math.max(lo,o),y=Math.min(hi,o+b-a);if(y>x){const f=a+x-o,g=a+y-o;for(let k=0;;k++){try{execFileSync('node',['render.mjs','clip',f,g,`work/seg_${String(f).padStart(6,'0')}.mp4`,'1.5'],{stdio:'inherit'});break}catch(e){if(k>=2)throw e;console.log('retry')}}}o+=b-a}
